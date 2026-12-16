# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.rst](docs/index.rst)
- [media/conceptual_flowchart_v1-grey.png](media/conceptual_flowchart_v1-grey.png)
- [media/conceptual_flowchart_v1.png](media/conceptual_flowchart_v1.png)
- [media/conceptual_flowchart_v2-grey.png](media/conceptual_flowchart_v2-grey.png)
- [media/efficient_frontier.png](media/efficient_frontier.png)
- [media/logo_v1-grey.png](media/logo_v1-grey.png)
- [pypfopt/__init__.py](pypfopt/__init__.py)

</details>



PyPortfolioOpt is a Python library that implements portfolio optimization methods for combining assets in a risk-efficient manner [README.md:5-9] [docs/index.rst:33-43]. It provides implementations of classical techniques (Markowitz mean-variance optimization, Black-Litterman allocation) and modern approaches (Hierarchical Risk Parity, covariance shrinkage, alternative risk measures) with a modular, extensible architecture [README.md:5-7] [docs/index.rst:33-36]. The library accepts historical price data as pandas DataFrames and produces optimized portfolio weights through a flexible pipeline of expected return estimation, risk modeling, constraint specification, and convex optimization [README.md:83-93].

For a quick-start guide, installation instructions, and basic usage workflows, see [Getting Started](#1.1). For theoretical background on portfolio optimization concepts, efficient frontiers, and the library's design, see [Core Concepts](#1.2). For guided tutorials and bundled sample data, see [Cookbook Notebooks](#1.3).

Sources: [README.md:5-9](), [docs/index.rst:33-43]()

## Purpose and Scope

PyPortfolioOpt serves two primary user bases: casual investors looking for portfolio allocations for a handful of assets, and quantitative practitioners requiring a robust prototyping framework for testing multi-strategy portfolios and risk models [README.md:7-9] [docs/index.rst:38-43]. 

The library covers the complete portfolio construction workflow: statistical estimation from raw price data, optimization under constraints, and post-processing into discrete, tradeable share allocations [README.md:83-146]. For detailed setup instructions and first workflows, refer to [Getting Started](#1.1).

Sources: [README.md:7-9](), [docs/index.rst:38-43]()

## High-Level Architecture

PyPortfolioOpt follows a layered pipeline architecture where data flows from raw price ingestion through statistical estimation, mathematical optimization, and final post-processing [README.md:83-146].

```mermaid
graph TB
    subgraph "Layer 1: Data Input"
        PRICES["pandas DataFrame<br/>tests/resources/stock_prices.csv"]
        MCAPS["Market Capitalizations<br/>pypfopt/black_litterman.py"]
        VIEWS["Investor Views<br/>pypfopt/black_litterman.py"]
    end
    
    subgraph "Layer 2: Statistical Estimation"
        ER["expected_returns.py<br/>• mean_historical_return()<br/>• ema_historical_return()<br/>• capm_return()"]
        RM["risk_models.py<br/>• sample_cov()<br/>• exp_cov()<br/>• CovarianceShrinkage"]
    end
    
    subgraph "Layer 3: Optimization"
        EF["efficient_frontier.py<br/>EfficientFrontier<br/>• max_sharpe()<br/>• min_volatility()"]
        BL["black_litterman.py<br/>BlackLittermanModel"]
        HRP["hierarchical_portfolio.py<br/>HRPOpt"]
        OTHER["efficient_semivariance.py<br/>efficient_cvar.py<br/>efficient_cdar.py<br/>cla.py"]
    end
    
    subgraph "Layer 4: Post-Processing"
        DA["discrete_allocation.py<br/>DiscreteAllocation<br/>• greedy_portfolio()"]
        PERF["BaseOptimizer<br/>• portfolio_performance()"]
        PLOT["plotting.py<br/>• plot_efficient_frontier()"]
    end
    
    PRICES --> ER
    PRICES --> RM
    MCAPS --> BL
    VIEWS --> BL
    
    ER --> EF
    ER --> BL
    ER --> OTHER
    RM --> EF
    RM --> BL
    RM --> HRP
    RM --> OTHER
    
    BL --> EF
    
    EF --> DA
    OTHER --> DA
    HRP --> DA
    
    EF --> PERF
    OTHER --> PERF
    HRP --> PERF
    
    EF --> PLOT
    OTHER --> PLOT
    HRP --> PLOT
```

*Diagram 1: High-level architectural pipeline connecting data ingestion, statistical estimation, core optimization entities, and post-processing.*

Sources: [README.md:78-146](), [pypfopt/__init__.py:1-32]()

## Core Modules and Their Code Entities

The library is organized into specialized modules exposed via `pypfopt/__init__.py` [pypfopt/__init__.py:1-32]. The relationship between domain concepts and code classes is mapped below:

```mermaid
graph LR
    subgraph "Input Layer"
        CP["get_latest_prices<br/>pypfopt/discrete_allocation.py"]
    end
    
    subgraph "Estimation Layer"
        CS["CovarianceShrinkage<br/>pypfopt/risk_models.py"]
    end
    
    subgraph "Optimizer Layer"
        EF["EfficientFrontier<br/>pypfopt/efficient_frontier.py"]
        ES["EfficientSemivariance<br/>pypfopt/efficient_frontier.py"]
        EC["EfficientCVaR<br/>pypfopt/efficient_frontier.py"]
        ED["EfficientCDaR<br/>pypfopt/efficient_frontier.py"]
        BL["BlackLittermanModel<br/>pypfopt/black_litterman.py"]
        HRP["HRPOpt<br/>pypfopt/hierarchical_portfolio.py"]
        CL["CLA<br/>pypfopt/cla.py"]
    end
    
    subgraph "Execution Layer"
        DA["DiscreteAllocation<br/>pypfopt/discrete_allocation.py"]
    end
    
    CP --> DA
    CS --> EF
    BL --> EF
    EF --> DA
    ES --> DA
    EC --> DA
    ED --> DA
    HRP --> DA
    CL --> DA
```

*Diagram 2: Code entity mapping bridging domain concepts to specific python classes.*

| Module File | Primary Classes & Functions | Role in Pipeline |
|------------|---------------------------|------------------|
| `pypfopt/expected_returns.py` | `mean_historical_return()`, `ema_historical_return()`, `capm_return()` | Expected returns estimation |
| `pypfopt/risk_models.py` | `sample_cov()`, `exp_cov()`, `CovarianceShrinkage` | Covariance matrix estimation |
| `pypfopt/efficient_frontier.py` | `EfficientFrontier`, `EfficientSemivariance`, `EfficientCVaR`, `EfficientCDaR` | Mean-variance & risk-adjusted optimization |
| `pypfopt/black_litterman.py` | `BlackLittermanModel`, `market_implied_prior_returns()` | Bayesian expected return integration |
| `pypfopt/hierarchical_portfolio.py` | `HRPOpt` | Graph-based clustering and risk parity |
| `pypfopt/cla.py` | `CLA` | Critical Line Algorithm for exact frontier tracing |
| `pypfopt/discrete_allocation.py` | `DiscreteAllocation`, `get_latest_prices()` | Share count discretization |

For foundational portfolio theory and math, refer to [Core Concepts](#1.2).

Sources: [pypfopt/__init__.py:1-32](), [README.md:188-196]()

## Key Features Overview

PyPortfolioOpt provides a comprehensive set of features spanning returns forecasting, covariance shrinkage, optimization under constraints, and discrete share mapping:

- **Expected Returns**: Mean historical return, exponential moving averages, and CAPM-adjusted betas [README.md:203-213].
- **Risk Models**: Sample covariance, exponentially weighted covariance, Ledoit-Wolf shrinkage, and Oracle Approximating shrinkage [README.md:215-233].
- **Optimization Paradigms**: Mean-variance, semivariance, CVaR, CDaR, Black-Litterman, Hierarchical Risk Parity, and the Critical Line Algorithm [README.md:373-382].
- **Post-Processing**: Conversion of continuous asset weights into integer share allocations via greedy and integer programming methods [README.md:136-163].

For cookbook recipes and notebooks demonstrating these features end-to-end, see [Cookbook Notebooks](#1.3).

Sources: [README.md:73-163](), [docs/index.rst:111-152]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/UserGuide.rst](docs/UserGuide.rst)
- [example/examples.py](example/examples.py)

</details>



This page provides a quick-start guide for using PyPortfolioOpt, demonstrating the typical workflow from historical price data to optimized portfolio weights and discrete share allocations. For installation instructions, see [Overview](#1). For theoretical background on portfolio optimization concepts, see [Core Concepts](#1.2).

## Purpose and Scope

This guide walks through the basic workflow of portfolio optimization using PyPortfolioOpt's mean-variance optimization framework. You will learn how to:

1. Prepare historical price data using pandas DataFrames [docs/UserGuide.rst:37-56]()
2. Estimate expected returns and risk models via `expected_returns` and `risk_models` [docs/UserGuide.rst:59-81]()
3. Run portfolio optimization using `EfficientFrontier` [README.md:91-92]()
4. Process and interpret results (`clean_weights()`, `portfolio_performance()`) [README.md:93-124]()
5. Convert continuous weights to discrete share allocations via `DiscreteAllocation` [README.md:141-146]()

Sources: [README.md:78-164](), [docs/UserGuide.rst:26-281]()

## Standard Workflow

The typical PyPortfolioOpt workflow bridges high-level optimization concepts directly to concrete Python classes and functions.

### Diagram: End-to-End Workflow & Code Entities
```mermaid
flowchart TD
    HistoricalPrices["pandas.DataFrame"] --> ParameterEstimation["Parameter Estimation"]
    ParameterEstimation --> PortfolioOptimization["Portfolio Optimization"]
    PortfolioOptimization --> WeightProcessing["Weight Processing"]
    WeightProcessing --> DiscreteAllocationStep["Discrete Allocation"]
    
    ParameterEstimation --> B1["expected_returns.mean_historical_return()"]
    ParameterEstimation --> B2["risk_models.sample_cov()"]
    
    PortfolioOptimization --> C1["EfficientFrontier(mu, S)"]
    PortfolioOptimization --> C2["ef.max_sharpe()"]
    
    WeightProcessing --> D1["ef.clean_weights()"]
    WeightProcessing --> D2["ef.portfolio_performance()"]
    WeightProcessing --> D3["ef.save_weights_to_file()"]
    
    DiscreteAllocationStep --> E1["pypfopt.discrete_allocation.get_latest_prices()"]
    DiscreteAllocationStep --> E2["DiscreteAllocation()"]
    DiscreteAllocationStep --> E3["da.greedy_portfolio()"]
```
Sources: [README.md:78-164](), [docs/UserGuide.rst:26-281]()

## Step 1: Prepare Historical Price Data

PyPortfolioOpt requires historical price data as a pandas DataFrame with dates as the index and asset tickers as column names [docs/UserGuide.rst:37-47](). 

**Expected Data Format:**

| Date Index | Asset 1 | Asset 2 | Asset 3 | ... |
|------------|---------|---------|---------|-----|
| 2020-01-01 | 100.50  | 50.25   | 75.80   | ... |
| 2020-01-02 | 101.20  | 50.10   | 76.00   | ... |
| 2020-01-03 | 100.80  | 51.00   | 75.50   | ... |

The test dataset in the repository provides a reference example at `tests/resources/stock_prices.csv` [README.md:84]().

**Loading Price Data:**

```python
import pandas as pd

df = pd.read_csv("tests/resources/stock_prices.csv", 
                 parse_dates=True, 
                 index_col="date")
```

**Key Requirements:**
- Index must be datetime-like (dates or timestamps) [docs/UserGuide.rst:47-47]()
- All assets should have the same frequency (daily, weekly, etc.) [docs/UserGuide.rst:54-55]()
- Missing data is handled automatically by PyPortfolioOpt

Sources: [README.md:84-85](), [docs/UserGuide.rst:37-56]()

## Step 2: Estimate Expected Returns and Risk Model

Portfolio optimization requires two key inputs: expected returns ($\mu$) and a covariance matrix ($\Sigma$) [docs/UserGuide.rst:29-33]().

### Diagram: Input Estimation Module Mapping
```mermaid
graph LR
    DataFrameInput["pandas.DataFrame"] --> ExpectedReturnsModule["pypfopt.expected_returns"]
    DataFrameInput --> RiskModelsModule["pypfopt.risk_models"]
    
    ExpectedReturnsModule --> MuOutput["pandas.Series (mu)"]
    RiskModelsModule --> CovOutput["pandas.DataFrame (S)"]
    
    ExpectedReturnsModule --> ER1["expected_returns.mean_historical_return()"]
    ExpectedReturnsModule --> ER2["expected_returns.ema_historical_return()"]
    ExpectedReturnsModule --> ER3["expected_returns.capm_return()"]
    
    RiskModelsModule --> RM1["risk_models.sample_cov()"]
    RiskModelsModule --> RM2["risk_models.CovarianceShrinkage.ledoit_wolf()"]
    RiskModelsModule --> RM3["risk_models.semicovariance()"]
    RiskModelsModule --> RM4["risk_models.exp_cov()"]
```
Sources: [README.md:87-89](), [docs/UserGuide.rst:59-81](), [example/examples.py:16-19]()

**Basic Estimation:**

```python
from pypfopt import expected_returns
from pypfopt import risk_models

mu = expected_returns.mean_historical_return(df)
S = risk_models.sample_cov(df)
```

**Recommended Approach (with shrinkage):**

```python
from pypfopt.expected_returns import mean_historical_return
from pypfopt.risk_models import CovarianceShrinkage

mu = mean_historical_return(df)
S = CovarianceShrinkage(df).ledoit_wolf()
```

Sources: [README.md:87-89](), [docs/UserGuide.rst:59-68]()

## Step 3: Run Portfolio Optimization

With estimated returns and risk model in hand, create an instance of `EfficientFrontier` and run optimization [README.md:91-92]().

### Diagram: EfficientFrontier Optimization Methods
```mermaid
graph TB
    InputMu["pandas.Series (mu)"] --> EffFrontier["EfficientFrontier(expected_returns, cov_matrix)"]
    InputS["pandas.DataFrame (S)"] --> EffFrontier
    
    EffFrontier --> Methods["Optimization Methods"]
    
    Methods --> MS["max_sharpe()"]
    Methods --> MV["min_volatility()"]
    Methods --> ER["efficient_return(target_return)"]
    Methods --> ERisk["efficient_risk(target_volatility)"]
    Methods --> MQU["max_quadratic_utility(risk_aversion)"]
    
    MS --> RawWeights["OrderedDict (raw_weights)"]
    MV --> RawWeights
    ER --> RawWeights
    ERisk --> RawWeights
    MQU --> RawWeights
```
Sources: [README.md:91-92](), [docs/UserGuide.rst:140-143]()

**Basic Optimization Example:**

```python
from pypfopt import EfficientFrontier

ef = EfficientFrontier(mu, S)
raw_weights = ef.max_sharpe()
```

Sources: [README.md:91-92](), [docs/UserGuide.rst:140-143]()

## Step 4: Process and Interpret Results

PyPortfolioOpt provides methods to clean, display, and evaluate portfolio performance directly on the optimizer instance [README.md:93-124]().

**Clean and Display Weights:**

```python
cleaned_weights = ef.clean_weights()
print(cleaned_weights)
```

**Evaluate Portfolio Performance:**

```python
exp_return, volatility, sharpe = ef.portfolio_performance(verbose=True)
```

**Save Weights to File:**

```python
ef.save_weights_to_file("weights.csv")
```

Sources: [README.md:93-124](), [docs/UserGuide.rst:145-187]()

## Step 5: Convert to Discrete Allocation

Continuous portfolio weights are converted to discrete share quantities via the `DiscreteAllocation` class [README.md:141-146]().

### Diagram: Discrete Allocation Entities
```python
# Associated Code Entities:
# - pypfopt.discrete_allocation.get_latest_prices()
# - pypfopt.discrete_allocation.DiscreteAllocation
# - da.greedy_portfolio() / da.lp_portfolio()
```

```python
from pypfopt.discrete_allocation import DiscreteAllocation, get_latest_prices

latest_prices = get_latest_prices(df)
da = DiscreteAllocation(
    weights=cleaned_weights,
    latest_prices=latest_prices,
    total_portfolio_value=10000
)
allocation, leftover = da.greedy_portfolio()
```

Sources: [README.md:141-146](), [docs/UserGuide.rst:258-280]()

## Complete Working Example

```python
import pandas as pd
from pypfopt import EfficientFrontier, risk_models, expected_returns
from pypfopt.discrete_allocation import DiscreteAllocation, get_latest_prices

df = pd.read_csv("tests/resources/stock_prices.csv", parse_dates=True, index_col="date")

mu = expected_returns.mean_historical_return(df)
S = risk_models.sample_cov(df)

ef = EfficientFrontier(mu, S)
raw_weights = ef.max_sharpe()
cleaned_weights = ef.clean_weights()
ef.save_weights_to_file("weights.csv")

exp_return, volatility, sharpe = ef.portfolio_performance(verbose=True)

latest_prices = get_latest_prices(df)
da = DiscreteAllocation(cleaned_weights, latest_prices, total_portfolio_value=10000)
allocation, leftover = da.greedy_portfolio()
```
Sources: [README.md:78-164](), [example/examples.py:16-19]()

## Common Variations and Next Steps

- **Short Positions**: Enable shorting by setting `weight_bounds=(-1, 1)` in `EfficientFrontier` [README.md:250-327]()
- **L2 Regularization**: Add penalty parameters via `ef.add_objective(objective_functions.L2_reg, gamma=1)` [docs/UserGuide.rst:194-250]()

Sources: [README.md:250-327](), [docs/UserGuide.rst:194-250]()

## Additional Resources

- [Expected Returns](#2.1)
- [Risk Models](#2.2)
- [EfficientFrontier](#3.1)
- [Discrete Allocation](#4.1)

Sources: [README.md:27](), [docs/UserGuide.rst:114-115]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/FAQ.rst](docs/FAQ.rst)
- [docs/GeneralEfficientFrontier.rst](docs/GeneralEfficientFrontier.rst)
- [docs/MeanVariance.rst](docs/MeanVariance.rst)
- [docs/UserGuide.rst](docs/UserGuide.rst)
- [docs/index.rst](docs/index.rst)

</details>



## Purpose and Scope

This page explains the fundamental theoretical concepts underlying portfolio optimization as implemented in PyPortfolioOpt. It covers mean-variance optimization (MVO), the efficient frontier, risk-return tradeoffs, performance metrics like the Sharpe ratio, and the modular architecture connecting high-level financial concepts to classes like `EfficientFrontier` [docs/UserGuide.rst:13-19](), `BaseConvexOptimizer` [docs/MeanVariance.rst:138-140](), and module functions in `expected_returns` [docs/UserGuide.rst:29-33]() and `risk_models` [docs/UserGuide.rst:29-33]().

Sources: [docs/UserGuide.rst:13-33](), [docs/MeanVariance.rst:138-140]()

---

## Mean-Variance Optimization Framework

### The Core Problem and Mathematical Formulation

Portfolio optimization addresses the allocation of capital across a set of uncertain assets to maximize return while minimizing risk [docs/UserGuide.rst:87-93](). Harry Markowitz's 1952 framework [docs/UserGuide.rst:90-91]() formalizes this using expected returns vector $\mu$ [docs/UserGuide.rst:95-97]() and covariance matrix $\Sigma$ [docs/UserGuide.rst:97-98]().

The standard convex optimization problem implemented via `cvxpy` [docs/MeanVariance.rst:30-31]() minimizes portfolio variance subject to target return and weight constraints [docs/UserGuide.rst:100-112]():

```
minimize    w^T \Sigma w
subject to  w^T \mu \geq \mu^*
            w^T \mathbf{1} = 1
            w_i \geq 0
```

### Code Entity Mapping: MVO Architecture

The following diagram bridges natural language portfolio concepts to the underlying code entities in PyPortfolioOpt:

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL_MU["Expected Returns"]
        NL_SIGMA["Asset Risk & Covariance"]
        NL_OBJ["Minimize Risk / Maximize Sharpe"]
        NL_CONS["Weight Bounds & Sector Rules"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CE_ER["pypfopt.expected_returns"]
        CE_RM["pypfopt.risk_models"]
        CE_EF["pypfopt.efficient_frontier.EfficientFrontier"]
        CE_OBJ["pypfopt.objective_functions"]
        CE_BASE["pypfopt.base.BaseConvexOptimizer"]
    end

    NL_MU --> CE_ER
    NL_SIGMA --> CE_RM
    NL_OBJ --> CE_EF
    NL_CONS --> CE_BASE
    CE_EF --> CE_BASE
    CE_EF --> CE_OBJ
```

Sources: [docs/UserGuide.rst:87-112](), [docs/MeanVariance.rst:30-58]()

---

## Risk and Return: The Fundamental Tradeoff

### Expected Returns and Risk Models

Asset expected returns are estimated using historical data or models via `expected_returns` [docs/UserGuide.rst:29-33](), while risk is quantified via the covariance matrix $\Sigma$ or alternative risk estimators in `risk_models` [docs/UserGuide.rst:29-33](). 

The fundamental tradeoff states that higher expected returns can only be achieved by accepting higher portfolio volatility or tail risk [docs/UserGuide.rst:116-125]().

Sources: [docs/UserGuide.rst:29-33](), [docs/GeneralEfficientFrontier.rst:7-15]()

---

## The Efficient Frontier

### Definition and Methods

The efficient frontier represents the set of optimal portfolios providing maximum expected return for a given risk level [docs/UserGuide.rst:114-116](). PyPortfolioOpt exposes these via `EfficientFrontier` methods [docs/MeanVariance.rst:66-122]().

### Natural Language to Code Entity Space: Frontier Optimization

```mermaid
graph TB
    subgraph NaturalLanguage["Natural Language Space"]
        N_MAXSHARPE["Maximum Sharpe Ratio Portfolio"]
        N_MINVOL["Minimum Volatility Portfolio"]
        N_TARGETRET["Target Return Portfolio"]
        N_TARGETRISK["Target Risk Portfolio"]
    end

    subgraph CodeSpace["Code Entity Space"]
        C_EF["EfficientFrontier(mu, S)"]
        C_MS["EfficientFrontier.max_sharpe()"]
        C_MV["EfficientFrontier.min_volatility()"]
        C_ER["EfficientFrontier.efficient_return(target)"]
        C_EK["EfficientFrontier.efficient_risk(target)"]
    end

    N_MAXSHARPE --> C_MS
    N_MINVOL --> C_MV
    N_TARGETRET --> C_ER
    N_TARGETRISK --> C_EK
    C_MS --> C_EF
    C_MV --> C_EF
    C_ER --> C_EF
    C_EK --> C_EF
```

Sources: [docs/MeanVariance.rst:66-122](), [docs/UserGuide.rst:133-144]()

---

## Performance Metrics

### The Sharpe Ratio and Portfolio Performance

The Sharpe ratio measures excess return per unit of total risk [docs/UserGuide.rst:126-132]():

```
SR = \frac{R_P - R_f}{\sigma}
```

In PyPortfolioOpt, performance is evaluated using `portfolio_performance()` [docs/MeanVariance.rst:110-121](), which computes expected annual return, annual volatility, and the Sharpe ratio [docs/index.rst:150-153]().

Sources: [docs/UserGuide.rst:126-137](), [docs/MeanVariance.rst:110-121](), [docs/index.rst:150-153]()

---

## Modular Architecture of PyPortfolioOpt

PyPortfolioOpt is structured around a modular architecture where raw data flows through estimation modules into convex optimizers inheriting from `BaseConvexOptimizer` [docs/MeanVariance.rst:138-140]() and `BaseOptimizer`, supported by flexible objective functions (`objective_functions`) [docs/MeanVariance.rst:48-51]().

Sources: [docs/UserGuide.rst:20-25](), [docs/MeanVariance.rst:38-51]()

---

# Page: Cookbook Notebooks

# Cookbook Notebooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbook/1-RiskReturnModels.ipynb](cookbook/1-RiskReturnModels.ipynb)
- [cookbook/2-Mean-Variance-Optimisation.ipynb](cookbook/2-Mean-Variance-Optimisation.ipynb)
- [cookbook/3-Advanced-Mean-Variance-Optimisation.ipynb](cookbook/3-Advanced-Mean-Variance-Optimisation.ipynb)
- [cookbook/4-Black-Litterman-Allocation.ipynb](cookbook/4-Black-Litterman-Allocation.ipynb)
- [cookbook/5-Hierarchical-Risk-Parity.ipynb](cookbook/5-Hierarchical-Risk-Parity.ipynb)
- [cookbook/data/spy_prices.csv](cookbook/data/spy_prices.csv)
- [cookbook/data/stock_prices.csv](cookbook/data/stock_prices.csv)

</details>



## Purpose and Scope
This page provides a technical guide to the Jupyter notebook tutorials located in the `cookbook/` directory and the bundled sample data sets in `cookbook/data/`. These notebooks serve as end-to-end operational examples demonstrating how raw price data is ingested, processed through expected return and risk estimation modules, optimized using mean-variance, Black-Litterman, or Hierarchical Risk Parity frameworks, and post-processed into tradeable allocations.

Sources: [cookbook/1-RiskReturnModels.ipynb:1-24](), [cookbook/2-Mean-Variance-Optimisation.ipynb:1-44]()

---

## Cookbook Tutorial Structure and Modules

The `cookbook/` directory contains five primary Jupyter notebooks covering progressively advanced portfolio construction workflows. Each notebook initializes its environment, fetches external price series (or falls back to local data), and invokes core PyPortfolioOpt classes.

```mermaid
graph TD
    NB1["1-RiskReturnModels.ipynb"] -->|Evaluates| RM["risk_models / expected_returns"]
    NB2["2-Mean-Variance-Optimisation.ipynb"] -->|Optimizes| EF["EfficientFrontier / alternative risks"]
    NB3["3-Advanced-Mean-Variance-Optimisation.ipynb"] -->|Minimizes| TC["Transaction costs & custom objectives"]
    NB4["4-Black-Litterman-Allocation.ipynb"] -->|Integrates| BLM["BlackLittermanModel"]
    NB5["5-Hierarchical-Risk-Parity.ipynb"] -->|Clusters| HRP["HRPOpt"]

    subclass["Code Entity Space"]
    RM --> subclass
    EF --> subclass
    TC --> subclass
    BLM --> subclass
    HRP --> subclass
```

Sources: [cookbook/1-RiskReturnModels.ipynb:1-24](), [cookbook/2-Mean-Variance-Optimisation.ipynb:1-44](), [cookbook/3-Advanced-Mean-Variance-Optimisation.ipynb:1-30](), [cookbook/4-Black-Litterman-Allocation.ipynb:1-34](), [cookbook/5-Hierarchical-Risk-Parity.ipynb:1-29]()

---

## Bundled Sample Price Data

To allow offline execution and reproducible tutorials, the repository bundles historical price feeds in `cookbook/data/`. These datasets provide multi-year adjusted closing prices for large-cap equities and market indices.

### Sample Data Entities
- **`cookbook/data/stock_prices.csv`**: Contains daily adjusted closing prices spanning from January 1990 for a multi-asset universe including tickers such as `AAPL`, `AMZN`, `GOOG`, `JPM`, and `XOM` [cookbook/data/stock_prices.csv:1-37]().
- **`cookbook/data/spy_prices.csv`**: Contains benchmark price series for the SPDR S&P 500 ETF (`SPY`) starting from January 1993 [cookbook/data/spy_prices.csv:1-219]().

```mermaid
graph TD
    CSV1["cookbook/data/stock_prices.csv"] -->|LoadsDataFrame| PD1["pandas.read_csv"]
    CSV2["cookbook/data/spy_prices.csv"] -->|LoadsBenchmark| PD2["pandas.read_csv"]
    PD1 -->|PriceMatrix| OPT["pypfopt Optimizers"]
    PD2 -->|MarketReturns| OPT
```

Sources: [cookbook/data/stock_prices.csv:1-37](), [cookbook/data/spy_prices.csv:1-219]()

---

## Risk and Return Models Tutorial (`1-RiskReturnModels.ipynb`)

The first notebook evaluates the predictive accuracy of various risk models and expected return estimators on out-of-sample data [cookbook/1-RiskReturnModels.ipynb:9-13]. It imports `pypfopt.expected_returns`, `pypfopt.risk_models`, and `pypfopt.plotting` [cookbook/1-RiskReturnModels.ipynb:73-76].

- **Risk Models**: Compares sample covariance against shrinkage estimators (e.g., Ledoit-Wolf) and exponentially weighted covariance matrices.
- **Expected Returns**: Demonstrates historical mean return, Exponential Moving Average (EMA) historical return, and Capital Asset Pricing Model (CAPM) return estimations.

Sources: [cookbook/1-RiskReturnModels.ipynb:9-77]()

---

## Mean-Variance Optimization & Advanced Recipes (`2-Mean-Variance-Optimisation.ipynb`, `3-Advanced-Mean-Variance-Optimisation.ipynb`)

Notebooks `2` and `3` guide users through constructing mean-variance portfolios using `EfficientFrontier`, incorporating sector constraints, long-short portfolios, L2 regularization, market-neutral configurations, and alternative risk measures (semivariance, CVaR) [cookbook/2-Mean-Variance-Optimisation.ipynb:9-29, 3-Advanced-Mean-Variance-Optimisation.ipynb:9-18].

```mermaid
graph TD
    R["RawPriceSeries"] -->|yfinance.download| D["pandas.DataFrame"]
    D -->|risk_models.sample_cov| COV["CovarianceMatrix"]
    D -->|expected_returns.mean_historical_return| RET["ExpectedReturns"]
    COV --> EF["EfficientFrontier"]
    RET --> EF
    EF -->|max_sharpe / min_volatility| W["OptimizedWeights"]
    W --> DA["DiscreteAllocation"]
```

Sources: [cookbook/2-Mean-Variance-Optimisation.ipynb:9-43](), [cookbook/3-Advanced-Mean-Variance-Optimisation.ipynb:9-29]()

---

## Advanced Allocation Strategies (`4-Black-Litterman-Allocation.ipynb`, `5-Hierarchical-Risk-Parity.ipynb`)

Notebooks `4` and `5` demonstrate machine learning and Bayesian asset allocation methodologies.

- **Black-Litterman (`4-Black-Litterman-Allocation.ipynb`)**: Combines market capitalization prior returns with investor views and uncertainty matrices using `BlackLittermanModel` [cookbook/4-Black-Litterman-Allocation.ipynb:9-20].
- **Hierarchical Risk Parity (`5-Hierarchical-Risk-Parity.ipynb`)**: Implements machine-learning-based asset clustering using `HRPOpt` to construct minimum variance portfolios without matrix inversion [cookbook/5-Hierarchical-Risk-Parity.ipynb:10-20].

Sources: [cookbook/4-Black-Litterman-Allocation.ipynb:9-21](), [cookbook/5-Hierarchical-Risk-Parity.ipynb:10-21]()

---

# Page: Input Estimation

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

# Page: Expected Returns

# Expected Returns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ExpectedReturns.rst](docs/ExpectedReturns.rst)
- [docs/RiskModels.rst](docs/RiskModels.rst)
- [pypfopt/expected_returns.py](pypfopt/expected_returns.py)
- [tests/test_expected_returns.py](tests/test_expected_returns.py)

</details>



## Purpose and Scope

This page documents the `expected_returns` module (`[pypfopt/expected_returns.py:1-21]()`), which provides methods for estimating expected returns from historical price data. Expected returns are a required input for mean-variance optimization and other portfolio optimization methods. This module is part of the Input Estimation layer, alongside the risk models module (`[docs/RiskModels.rst:1-154]()`).

The module implements three primary estimation methods: mean historical return, exponentially-weighted mean return, and Capital Asset Pricing Model (CAPM) return. It also provides utility functions for converting between prices and returns.

Sources: [pypfopt/expected_returns.py:1-21](), [docs/ExpectedReturns.rst:1-57]()

---

## Module Overview

The `expected_returns` module is located at `[pypfopt/expected_returns.py:1-204]()`. All methods output **annualized** expected returns as a `pd.Series`, with one value per asset. The functions assume daily prices by default but accept a `frequency` parameter for other time periods.

```mermaid
graph TB
    subgraph Inputs["Input Data"]
        Prices["prices<br/>pd.DataFrame<br/>Daily closing prices"]
        Returns["returns<br/>pd.DataFrame<br/>Percentage returns"]
        Market["market_prices<br/>pd.DataFrame<br/>Benchmark prices"]
    end
    
    subgraph Utilities["Utility Functions"]
        R2P["returns_from_prices()<br/>pypfopt/expected_returns.py:41-62"]
        P2R["prices_from_returns()<br/>pypfopt/expected_returns.py:65-89"]
    end
    
    subgraph Methods["Estimation Methods"]
        MHR["mean_historical_return()<br/>pypfopt/expected_returns.py:129-172<br/>Simple arithmetic/geometric mean"]
        EMA["ema_historical_return()<br/>pypfopt/expected_returns.py:174-204<br/>Exponentially weighted mean"]
        CAPM["capm_return()<br/>pypfopt/expected_returns.py"]
    end
    
    subgraph Wrapper["Wrapper Function"]
        RM["return_model()<br/>pypfopt/expected_returns.py:91-127<br/>Unified interface"]
    end
    
    subgraph Outputs["Outputs"]
        Mu["expected_returns<br/>pd.Series<br/>Annualized returns per asset"]
    end
    
    Prices --> R2P
    R2P --> Returns
    Returns --> P2R
    P2R --> Prices
    
    Prices --> MHR
    Prices --> EMA
    Prices --> CAPM
    Market --> CAPM
    
    MHR --> Mu
    EMA --> Mu
    CAPM --> Mu
    
    RM --> MHR
    RM --> EMA
    RM --> CAPM
```

**Diagram: Expected Returns Module Architecture (Code Entity Space Bridge)**

Sources: [pypfopt/expected_returns.py:1-204](), [docs/ExpectedReturns.rst:1-57]()

---

## Data Conversion Utilities

### returns_from_prices()

Converts price data to percentage returns. This is the first step in all expected return calculations.

Location: `[pypfopt/expected_returns.py:41-62]()`

Parameters:
- `prices`: `pd.DataFrame` of adjusted closing prices (each column is an asset)
- `log_returns`: `bool`, whether to compute log returns instead of simple returns (default: `False`)

Behavior:
- Simple returns: `(price_t - price_{t-1}) / price_{t-1}`
- Log returns: `log(price_t / price_{t-1})`
- Drops rows where all values are `NaN`
- Does not fill missing values

Sources: [pypfopt/expected_returns.py:41-62](), [tests/test_expected_returns.py:47-68]()

### prices_from_returns()

Converts returns back to pseudo-prices by cumulative compounding. The initial price is set to 1 for all assets, but the resulting series preserves relative price movements.

Location: `[pypfopt/expected_returns.py:65-89]()`

Parameters:
- `returns`: `pd.DataFrame` of percentage returns
- `log_returns`: `bool`, whether inputs are log returns (default: `False`)

Implementation:
- Sets first row to 1
- Computes cumulative product: `prices_t = prices_{t-1} * (1 + return_t)`
- For log returns: `prices_t = prices_{t-1} * exp(return_t)`

Sources: [pypfopt/expected_returns.py:65-89](), [tests/test_expected_returns.py:18-45]()

---

## Estimation Methods

### mean_historical_return()

Computes the mean of historical returns, annualized to the specified frequency. This is the simplest and most commonly used method.

Location: `[pypfopt/expected_returns.py:129-172]()`

Function Signature:
```python
mean_historical_return(prices, returns_data=False, compounding=True, frequency=252, log_returns=False)
```

Parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `prices` | `pd.DataFrame` | required | Adjusted closing prices or returns if `returns_data=True` |
| `returns_data` | `bool` | `False` | If True, first argument is returns not prices |
| `compounding` | `bool` | `True` | If True, uses geometric mean (CAGR); if False, arithmetic mean |
| `frequency` | `int` | `252` | Trading periods per year for annualization |
| `log_returns` | `bool` | `False` | Whether to compute using log returns |

Calculation:
- **Geometric mean (`compounding=True`):** `(1 + returns).prod() ** (frequency / returns.count()) - 1` (`[pypfopt/expected_returns.py:168-169]()`)
- **Arithmetic mean (`compounding=False`):** `returns.mean() * frequency` (`[pypfopt/expected_returns.py:170-171]()`)

Returns: `pd.Series` with annualized expected return for each asset

Internal Workflow:

```mermaid
flowchart TD
    Input["Input: prices pd.DataFrame"]
    CheckType["Check if pd.DataFrame<br/>pypfopt/expected_returns.py:159-161"]
    ConvertReturns["Convert to returns<br/>returns_from_prices()<br/>pypfopt/expected_returns.py:165"]
    CheckReturns["_check_returns()<br/>pypfopt/expected_returns.py:29-38"]
    Compound{"compounding?"}
    Geometric["Geometric mean:<br/>(1 + returns).prod() ** (frequency / returns.count()) - 1<br/>pypfopt/expected_returns.py:169"]
    Arithmetic["Arithmetic mean:<br/>returns.mean() * frequency<br/>pypfopt/expected_returns.py:171"]
    Output["Output: pd.Series annualized returns"]
    
    Input --> CheckType
    CheckType --> ConvertReturns
    ConvertReturns --> CheckReturns
    CheckReturns --> Compound
    Compound -->|True| Geometric
    Compound -->|False| Arithmetic
    Geometric --> Output
    Arithmetic --> Output
```

**Diagram: mean_historical_return() Processing Flow (Code Entity Space Bridge)**

Sources: [pypfopt/expected_returns.py:129-172](), [tests/test_expected_returns.py:69-140]()

---

### ema_historical_return()

Computes an exponentially-weighted mean of historical returns, giving more weight to recent data.

Location: `[pypfopt/expected_returns.py:174-204]()` (and continuing)

Function Signature:
```python
ema_historical_return(prices, returns_data=False, compounding=True, span=500, frequency=252, log_returns=False)
```

Parameters:
- `prices`: `pd.DataFrame`
- `returns_data`: `bool` (`False`)
- `compounding`: `bool` (`True`)
- `span`: `int` (`500`)
- `frequency`: `int` (`252`)
- `log_returns`: `bool` (`False`)

Calculation: Uses pandas `ewm(span=span).mean()` internally, scaled by `frequency` and compounding settings.

Sources: [pypfopt/expected_returns.py:174-204](), [tests/test_expected_returns.py:141-168]()

---

### capm_return()

Estimates expected returns using the Capital Asset Pricing Model (CAPM). CAPM relates asset returns to market returns through a beta coefficient that measures systematic risk.

CAPM Formula:
$$R_i = R_f + \beta_i (E(R_m) - R_f)$$

Parameters:
- `prices`: `pd.DataFrame`
- `market_prices`: `pd.DataFrame` (`None`)
- `risk_free_rate`: `float` (`0.0`)
- `compounding`: `bool` (`True`)
- `frequency`: `int` (`252`)

Sources: [pypfopt/expected_returns.py:198-282](), [tests/test_expected_returns.py:170-200]()

---

## Unified Interface: return_model()

The `return_model()` function provides a single entry point to all estimation methods through a string-based dispatch mechanism.

Location: `[pypfopt/expected_returns.py:91-127]()`

Function Signature:
```python
return_model(prices, method="mean_historical_return", **kwargs)
```

Parameters:
- `prices`: `pd.DataFrame`
- `method`: `str` (`"mean_historical_return"`, `"ema_historical_return"`, `"capm_return"`)
- `**kwargs`: additional keyword arguments passed to the underlying function.

Sources: [pypfopt/expected_returns.py:91-127](), [tests/test_expected_returns.py:253-287]()

---

## Data Validation

The internal `_check_returns()` function validates return data for common issues:

Location: `[pypfopt/expected_returns.py:29-39]()`

Checks:
1. **NaN values:** Warns if any `NaN` values exist (excluding leading NaNs).
2. **Infinite values:** Warns if any infinite values exist.

Sources: [pypfopt/expected_returns.py:29-39](), [tests/test_expected_returns.py:53-58]()

---

## Summary of Key Functions

| Function | Location | Input | Output | Primary Use |
|----------|----------|-------|--------|-------------|
| `returns_from_prices()` | `[pypfopt/expected_returns.py:41-62]()` | prices DataFrame | returns DataFrame | Convert prices to percentage returns |
| `prices_from_returns()` | `[pypfopt/expected_returns.py:65-89]()` | returns DataFrame | pseudo-prices DataFrame | Reverse conversion for testing |
| `mean_historical_return()` | `[pypfopt/expected_returns.py:129-172]()` | prices DataFrame | expected returns Series | Standard mean return estimate |
| `ema_historical_return()` | `[pypfopt/expected_returns.py:174-204]()` | prices DataFrame | expected returns Series | Trend-following return estimate |
| `return_model()` | `[pypfopt/expected_returns.py:91-127]()` | prices + method string | expected returns Series | Unified interface to all methods |
| `_check_returns()` | `[pypfopt/expected_returns.py:29-39]()` | returns DataFrame | None (warnings) | Internal validation |

Sources: [pypfopt/expected_returns.py:1-204]()

---

# Page: Risk Models

# Risk Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ExpectedReturns.rst](docs/ExpectedReturns.rst)
- [docs/RiskModels.rst](docs/RiskModels.rst)
- [pypfopt/risk_models.py](pypfopt/risk_models.py)
- [tests/test_risk_models.py](tests/test_risk_models.py)

</details>



## Purpose and Scope

This page documents the covariance matrix estimation methods provided in the `risk_models` module [pypfopt/risk_models.py:1-22](). Risk models quantify asset volatility and correlation structure, which are essential inputs for mean-variance optimization and related portfolio construction methods. For information about estimating expected returns, see [Expected Returns](#2.1). For how these risk models are consumed by optimizers, see [EfficientFrontier](#3.1).

The `risk_models` module provides methods for computing covariance matrices from historical price data, including basic sample covariance, downside risk measures, exponentially weighted methods, and advanced shrinkage estimators that reduce estimation error [pypfopt/risk_models.py:7-21]().

Sources: [pypfopt/risk_models.py:1-22]()

---

## Risk Model Architecture

The following diagram bridges the natural language domain concepts to their specific code entities in the codebase:

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_Unified["Unified Risk Matrix Estimator"]
        NL_Sample["Sample Covariance"]
        NL_Shrinkage["Covariance Shrinkage"]
    end
    
    subgraph "Code Entity Space"
        Code_RiskMatrix["risk_matrix() pypfopt/risk_models.py:116"]
        Code_SampleCov["sample_cov() pypfopt/risk_models.py:172"]
        Code_CovShrink["CovarianceShrinkage pypfopt/risk_models.py"]
    end
    
    NL_Unified --> Code_RiskMatrix
    NL_Sample --> Code_SampleCov
    NL_Shrinkage --> Code_CovShrink
```

Title: Natural Language to Code Mapping for Risk Estimators

Sources: [pypfopt/risk_models.py:116-172]()

---

## Main API: `risk_matrix()` Function

The `risk_matrix()` function serves as a unified entry point for computing covariance matrices using any of the available methods [pypfopt/risk_models.py:116-149](). It acts as a method switcher that delegates to the appropriate estimator.

### Function Signature

```python
risk_matrix(prices, method="sample_cov", **kwargs)
```

**Parameters:**
- `prices`: `pd.DataFrame` of historical prices (or returns if `returns_data=True`)
- `method`: String identifying the risk model to use
- `**kwargs`: Additional parameters passed to the underlying estimator

### Supported Methods

| Method String | Target Function | Description |
|--------------|----------------|-------------|
| `"sample_cov"` | `sample_cov()` | Unbiased sample covariance matrix [pypfopt/risk_models.py:150-151]() |
| `"semicovariance"` or `"semivariance"` | `semicovariance()` | Covariance of downside returns [pypfopt/risk_models.py:152-153]() |
| `"exp_cov"` | `exp_cov()` | Exponentially weighted covariance [pypfopt/risk_models.py:154-155]() |
| `"ledoit_wolf"` | `CovarianceShrinkage.ledoit_wolf()` | LW with constant variance target [pypfopt/risk_models.py:156-157]() |
| `"ledoit_wolf_constant_variance"` | `CovarianceShrinkage.ledoit_wolf()` | Same as above (explicit) [pypfopt/risk_models.py:156-157]() |
| `"ledoit_wolf_single_factor"` | `CovarianceShrinkage.ledoit_wolf()` | LW with single-factor target [pypfopt/risk_models.py:158-161]() |
| `"ledoit_wolf_constant_correlation"` | `CovarianceShrinkage.ledoit_wolf()` | LW with constant correlation target [pypfopt/risk_models.py:162-165]() |
| `"oracle_approximating"` | `CovarianceShrinkage.oracle_approximating()` | OAS estimator [pypfopt/risk_models.py:166-167]() |

The function raises `NotImplementedError` if an unrecognized method string is provided [pypfopt/risk_models.py:168-169]().

Sources: [pypfopt/risk_models.py:116-170](), [tests/test_risk_models.py:313-336]()

---

## Data Flow: Prices to Covariance Matrix

This diagram illustrates the data transformation pipeline and maps the operational stages to code functions:

```mermaid
flowchart LR
    subgraph "Data Sources"
        Prices["Historical Prices pd.DataFrame"]
    end
    
    subgraph "Transformation Pipeline"
        Returns["returns_from_prices() pypfopt/expected_returns.py"]
        RawCov["Raw Covariance Calculation"]
        FixedCov["fix_nonpositive_semidefinite() pypfopt/risk_models.py:57"]
    end
    
    subgraph "Output"
        FinalCov["Annualized Covariance pd.DataFrame"]
    end
    
    Prices --> Returns
    Returns --> RawCov
    RawCov --> FixedCov
    FixedCov --> FinalCov
```

Title: Covariance Estimation Data Pipeline

**Key transformations:**
1. **Price to Returns:** Uses `returns_from_prices()` from `expected_returns` module unless `returns_data=True` [pypfopt/risk_models.py:197-200]()
2. **Compute Covariance:** Method-specific calculation (sample, exponential, shrinkage, etc.) [pypfopt/risk_models.py:150-167]()
3. **Fix Non-PSD:** Ensures positive semi-definiteness using spectral or diagonal method via `fix_nonpositive_semidefinite()` [pypfopt/risk_models.py:57-83]()
4. **Annualize:** Multiply by `frequency` parameter (default 252 for daily data) [pypfopt/risk_models.py:172-202]()

Sources: [pypfopt/risk_models.py:57-83](), [pypfopt/risk_models.py:150-203]()

---

## Basic Covariance Estimators

### `sample_cov()`: Sample Covariance Matrix

Computes the annualized sample covariance matrix from historical returns [pypfopt/risk_models.py:172-174](). This is the unbiased estimator where each element is the sample covariance between assets *i* and *j*.

**Formula:** `S = returns.cov() * frequency` [pypfopt/risk_models.py:202]()

**Parameters:**
- `prices`: Price data DataFrame [pypfopt/risk_models.py:178-180]()
- `returns_data`: Boolean, if True treat first argument as returns (default: False) [pypfopt/risk_models.py:181-182]()
- `frequency`: Annualization factor (default: 252 for daily data) [pypfopt/risk_models.py:183-185]()
- `log_returns`: Boolean, use log returns instead of simple returns [pypfopt/risk_models.py:186-187]()

**Characteristics:**
- Unbiased: $E(S) = \Sigma$ [docs/RiskModels.rst:64]()
- High estimation error, especially with limited data [docs/RiskModels.rst:65-67]()
- Not recommended as default choice (use shrinkage instead) [docs/RiskModels.rst:71-72]()

Sources: [pypfopt/risk_models.py:172-204](), [tests/test_risk_models.py:56-64]()

### `semicovariance()`: Downside Risk Covariance

Estimates covariance considering only returns below a benchmark, focusing on downside risk. Implements the Estrada (2007) approach [docs/RiskModels.rst:74-81]().

**Parameters:**
- `benchmark`: Threshold return, defaults to 0.000079 (daily risk-free rate $\approx$ 2% annually) [pypfopt/risk_models.py:209]()
- Other parameters same as `sample_cov()` [pypfopt/risk_models.py:206-212]()

**Use case:** Portfolios where downside risk is more important than upside volatility [docs/RiskModels.rst:76-77]().

Sources: [pypfopt/risk_models.py:206-213](), [tests/test_risk_models.py:122-148]()

### `exp_cov()`: Exponentially Weighted Covariance

Computes covariance with exponentially more weight given to recent data. Uses pairwise exponential weighting for each asset pair.

**Parameters:**
- `span`: Exponential weighting span (default: 180 days)
- Other parameters same as `sample_cov()`

**Warning:** Span < 10 triggers a warning recommending higher values.

Sources: [pypfopt/risk_models.py:224-286](), [tests/test_risk_models.py:150-178]()

---

## Shrinkage Estimators: `CovarianceShrinkage` Class

The `CovarianceShrinkage` class provides advanced shrinkage methods that combine the sample covariance matrix with structured estimators to reduce estimation error [docs/RiskModels.rst:112-124](). The general shrinkage formula is:

$$\hat{\Sigma} = \delta F + (1-\delta)S$$ [docs/RiskModels.rst:117]

where:
- $S$ = sample covariance matrix (high variance, unbiased) [docs/RiskModels.rst:117]()
- $F$ = shrinkage target (low variance, biased) [docs/RiskModels.rst:117]()
- $\delta$ = shrinkage constant ($0 \le \delta \le 1$) [docs/RiskModels.rst:114-117]()

### `shrunk_covariance()`: Manual Shrinkage

Applies shrinkage with a user-specified constant to the identity matrix scaled by average sample variance.

**Parameters:**
- `delta`: Shrinkage parameter between 0 and 1 (default: 0.2)

Sources: [pypfopt/risk_models.py:425-443](), [tests/test_risk_models.py:235-246]()

### `ledoit_wolf()`: Ledoit-Wolf Optimal Shrinkage

Estimates the optimal shrinkage constant $\delta$ using the Ledoit-Wolf method [docs/RiskModels.rst:126-135](). Supports three shrinkage targets:

| Target | Description | Parameter Value |
|--------|-------------|-----------------|
| `constant_variance` | Diagonal matrix with mean variance | Default [docs/RiskModels.rst:128-130]() |
| `single_factor` | Sharpe single-index model (market beta) | `"single_factor"` [docs/RiskModels.rst:131-132]() |
| `constant_correlation` | Average correlation with sample variances | `"constant_correlation"` [docs/RiskModels.rst:133-134]() |

Sources: [pypfopt/risk_models.py:445-578](), [tests/test_risk_models.py:258-299]()

### `oracle_approximating()`: OAS Estimator

Oracle Approximating Shrinkage (Chen et al. 2010) provides lower mean-squared error than Ledoit-Wolf when data is Gaussian or near-Gaussian [docs/RiskModels.rst:136-138]().

Sources: [pypfopt/risk_models.py:580-589](), [tests/test_risk_models.py:301-311]()

---

## Utility Functions

### `fix_nonpositive_semidefinite()`: Ensure PSD Matrices

Checks if a covariance matrix is positive semi-definite (PSD) and fixes it if not [pypfopt/risk_models.py:57-83](). Non-PSD matrices cause failures in optimization algorithms that require matrix inversion [pypfopt/risk_models.py:33-37]().

**Fix Methods:**
- `"spectral"`: Sets negative eigenvalues to zero and rebuilds the matrix [pypfopt/risk_models.py:62-63]().
- `"diag"`: Adds a small positive value to the diagonal [pypfopt/risk_models.py:63]().

Sources: [pypfopt/risk_models.py:33-100](), [tests/test_risk_models.py:81-105]()

### `cov_to_corr()` and `corr_to_cov()`

Functions to convert between covariance and correlation matrices [pypfopt/risk_models.py:21-22]().

Sources: [pypfopt/risk_models.py:324-358](), [tests/test_risk_models.py:180-207]()

---

## Testing Coverage

The test suite validates basic estimators, semicovariance, exponential weighting, shrinkage methods, and utility functions [tests/test_risk_models.py:1-366]().

Sources: [tests/test_risk_models.py:1-366]()

---

# Page: Optimization Methods

# Optimization Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/FAQ.rst](docs/FAQ.rst)
- [docs/GeneralEfficientFrontier.rst](docs/GeneralEfficientFrontier.rst)
- [docs/MeanVariance.rst](docs/MeanVariance.rst)
- [docs/OtherOptimizers.rst](docs/OtherOptimizers.rst)
- [pypfopt/base/__init__.py](pypfopt/base/__init__.py)
- [pypfopt/base/_base_optimizer.py](pypfopt/base/_base_optimizer.py)
- [pypfopt/efficient_frontier/efficient_frontier.py](pypfopt/efficient_frontier/efficient_frontier.py)

</details>



This page provides an overview of the seven optimization approaches available in PyPortfolioOpt, comparing their methodologies, use cases, and when to choose each. PyPortfolioOpt bridges classical mean-variance optimization with modern alternative risk measures, Bayesian views integration, and machine learning-driven clustering techniques.

For detailed information on the base infrastructure that all optimizers share, see [Base Classes](#5.1). For input estimation methods, see [Expected Returns](#2.1) and [Risk Models](#2.2).

---

## Overview of Optimization Approaches

PyPortfolioOpt offers a modular suite of optimization classes inheriting from `BaseOptimizer` or `BaseConvexOptimizer` [pypfopt/base/_base_optimizer.py:30-141](). Depending on your return forecasts, risk tolerance, and structural requirements, you can select the appropriate optimization engine.

### Optimization Taxonomy and Code Entities

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        L1["Mean-Variance Optimization"]
        L2["Alternative Downside Risk"]
        L3["Bayesian Views Integration"]
        L4["Hierarchical Clustering Parity"]
        L5["Analytical Efficient Frontier"]
    end
    subgraph "CodeEntitySpace"
        E1["EfficientFrontier<br/>efficient_frontier/efficient_frontier.py"]
        E2["EfficientSemivariance<br/>efficient_semivariance.py"]
        E3["BlackLittermanModel<br/>black_litterman.py"]
        E4["HRPOpt<br/>hierarchical_portfolio.py"]
        E5["CLA<br/>cla.py"]
    end
    L1 --> E1
    L2 --> E2
    L3 --> E3
    L4 --> E4
    L5 --> E5
```

**Sources:** [pypfopt/base/_base_optimizer.py:30-141](), [pypfopt/efficient_frontier/efficient_frontier.py:1-55]()

---

### Optimizer Class Hierarchy

```mermaid
graph TB
    subgraph "BaseLayer"
        B1["BaseOptimizer<br/>pypfopt/base/_base_optimizer.py"]
        B2["BaseConvexOptimizer<br/>pypfopt/base/_base_optimizer.py"]
    end
    subgraph "ConcreteOptimizers"
        C1["EfficientFrontier<br/>pypfopt/efficient_frontier/efficient_frontier.py"]
        C2["HRPOpt<br/>pypfopt/hierarchical_portfolio.py"]
        C3["CLA<br/>pypfopt/cla.py"]
    end
    B1 --> B2
    B2 --> C1
    B1 --> C2
    B1 --> C3
```

**Sources:** [pypfopt/base/_base_optimizer.py:30-141](), [pypfopt/efficient_frontier/efficient_frontier.py:1-17](), [pypfopt/base/_base_optimizer.py:141-147]()

---

## 3.1. EfficientFrontier

The `EfficientFrontier` class implements classical mean-variance optimization (MVO) originally introduced by Harry Markowitz [pypfopt/efficient_frontier/efficient_frontier.py:1-55](). It leverages `cvxpy` via `BaseConvexOptimizer` to solve convex quadratic programs for objectives such as maximizing the Sharpe ratio (`max_sharpe()`), minimizing volatility (`min_volatility()`), or achieving target returns/risks [pypfopt/efficient_frontier/efficient_frontier.py:38-45](), [pypfopt/base/_base_optimizer.py:141-199]().

Users can easily add custom constraints (such as sector bounds or market neutrality) and objective functions (such as L2 regularization or transaction costs) [pypfopt/efficient_frontier/efficient_frontier.py:46-48](), [pypfopt/base/_base_optimizer.py:157-161](). For a comprehensive guide covering initialization, built-in optimization methods, configuration options, objectives, and constraints, see [EfficientFrontier](#3.1).

**Sources:** [pypfopt/efficient_frontier/efficient_frontier.py:1-55](), [pypfopt/base/_base_optimizer.py:141-199]()

---

## 3.2. Alternative Risk Measures

When standard variance does not fully capture investor risk preferences, PyPortfolioOpt provides specialized convex optimizers: `EfficientSemivariance`, `EfficientCVaR`, and `EfficientCDaR`. These classes replace variance with downside deviation, conditional value-at-risk (tail risk), and conditional drawdown at risk, respectively [docs/GeneralEfficientFrontier.rst:16-143]().

These optimizers utilize historical or simulated return series directly rather than a covariance matrix, formulating the problems as second-order cone programs or linear programs solved via `cvxpy`. For complete details on these alternative risk frameworks, see [Alternative Risk Measures](#3.2).

**Sources:** [docs/GeneralEfficientFrontier.rst:16-143]()

---

## 3.3. Black-Litterman Model

The `BlackLittermanModel` class provides a Bayesian framework to combine market-implied equilibrium returns (priors) with subjective investor views [docs/OtherOptimizers.rst:1-10](). This approach resolves the extreme sensitivity and error-maximization issues often plaguing unadjusted mean-variance optimization.

Once posterior expected returns and covariance matrices are computed via `bl_returns()` and `bl_cov()`, the results feed directly into `EfficientFrontier` for final portfolio construction. For in-depth guidance on view specification, market priors, and uncertainty matrices, see [Black-Litterman Model](#3.3).

**Sources:** [docs/OtherOptimizers.rst:1-10]()

---

## 3.4. Hierarchical Risk Parity

The `HRPOpt` class implements Marcos López de Prado's Hierarchical Risk Parity algorithm, which constructs diversified portfolios through machine learning-based asset clustering [docs/OtherOptimizers.rst:18-52](). Unlike traditional MVO, HRP does not require expected return estimates or matrix inversion, making it exceptionally robust against estimation errors.

HRP builds a distance matrix from asset correlations, applies hierarchical tree clustering, and recursively allocates capital down the tree branches. For details on clustering methods, recursive bisection, and dendrogram visualization, see [Hierarchical Risk Parity](#3.4).

**Sources:** [docs/OtherOptimizers.rst:18-52]()

---

## 3.5. Critical Line Algorithm

The `CLA` class implements Markowitz's Critical Line Algorithm as refined by Bailey and López de Prado [docs/OtherOptimizers.rst:54-87](). Unlike general-purpose numerical quadratic solvers, the CLA is custom-built for portfolio optimization, tracing the exact sequence of turning points along the efficient frontier.

It guarantees convergence in a finite number of steps and provides an efficient way to derive the entire efficient frontier curve along with max Sharpe and min volatility portfolios under box constraints. For implementation specifics and algorithmic workflow, see [Critical Line Algorithm](#3.5).

**Sources:** [docs/OtherOptimizers.rst:54-87]()

---

# Page: EfficientFrontier

# EfficientFrontier

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pypfopt/efficient_frontier/__init__.py](pypfopt/efficient_frontier/__init__.py)
- [pypfopt/efficient_frontier/efficient_frontier.py](pypfopt/efficient_frontier/efficient_frontier.py)
- [tests/test_efficient_frontier.py](tests/test_efficient_frontier.py)

</details>



## Purpose and Scope

The `EfficientFrontier` class is the core engine for classical mean-variance portfolio optimization in PyPortfolioOpt [pypfopt/efficient_frontier/efficient_frontier.py:1-4](). It implements convex optimization routines using `cvxpy` to construct optimal asset allocations along the Markowitz efficient frontier, balancing expected returns against portfolio variance.

This parent page provides a high-level overview of initialization, core optimization methods, performance calculation, and solver configuration. For detailed guides on adding custom objectives (such as L2 regularization and transaction costs) and constraints (such as sector bounds and market neutrality), refer to [Objectives and Constraints](#3.1.1).

---

## Class Architecture and Initialization

`EfficientFrontier` inherits from `BaseConvexOptimizer`, which provides the underlying convex optimization framework and integration with `cvxpy` solvers [pypfopt/efficient_frontier/efficient_frontier.py:17-19](). Instantiating the class requires a vector of expected returns and a positive semidefinite covariance matrix [pypfopt/efficient_frontier/efficient_frontier.py:57-74]().

```mermaid
graph TD
    BaseOptimizer["BaseOptimizer<br/>• portfolio_performance()<br/>• clean_weights()"]
    BaseConvexOptimizer["BaseConvexOptimizer<br/>• add_constraint()<br/>• add_objective()<br/>• _solve_cvxpy_opt_problem()"]
    EfficientFrontier["EfficientFrontier<br/>• max_sharpe()<br/>• min_volatility()<br/>• efficient_return()<br/>• efficient_risk()<br/>• max_quadratic_utility()"]

    BaseOptimizer --> BaseConvexOptimizer
    BaseConvexOptimizer --> EfficientFrontier
```

**Initialization Parameters:**
* `expected_returns` (pd.Series, list, or np.ndarray): Expected return for each asset. Can be `None` if optimizing solely for minimum volatility [pypfopt/efficient_frontier/efficient_frontier.py:67-71]().
* `cov_matrix` (pd.DataFrame or np.ndarray): Covariance matrix of asset returns. Must be positive semidefinite [pypfopt/efficient_frontier/efficient_frontier.py:72-74]().
* `weight_bounds` (tuple or list of tuples): Minimum and maximum weight constraints per asset (defaults to `(0, 1)`) [pypfopt/efficient_frontier/efficient_frontier.py:61]().
* `solver` (str): Optional `cvxpy` solver name (e.g., `"OSQP"`, `"ECOS"`, `"SCS"`) [pypfopt/efficient_frontier/efficient_frontier.py:79-80]().
* `verbose` (bool): If `True`, prints optimization solver debugging information [pypfopt/efficient_frontier/efficient_frontier.py:81-82]().

Sources: [pypfopt/efficient_frontier/efficient_frontier.py:17-123](), [tests/test_efficient_frontier.py:61-69]()

---

## Core Optimization Methods

`EfficientFrontier` exposes five primary optimization methods corresponding to different risk-return objectives. Each method solves the underlying convex program, populates the `weights` attribute, and returns a dictionary mapping tickers to weights [pypfopt/efficient_frontier/efficient_frontier.py:38-45]().

```mermaid
graph TD
    EF["EfficientFrontier(expected_returns, cov_matrix)"]
    
    EF --> MS["max_sharpe()<br/>Optimizes tangency portfolio"]
    EF --> MV["min_volatility()<br/>Minimizes portfolio variance"]
    EF --> ER["efficient_return(target_return)<br/>Minimizes risk for target return"]
    EF --> EK["efficient_risk(target_volatility)<br/>Maximizes return for target risk"]
    EF --> MQ["max_quadratic_utility(risk_aversion)<br/>Maximizes utility function"]

    MS --> W["weights dict"]
    MV --> W
    ER --> W
    EK --> W
    MQ --> W
```

### Method Summary
* **`max_sharpe(risk_free_rate=0.02)`**: Maximizes the Sharpe ratio by transforming the non-convex objective into a solvable quadratic program [tests/test_efficient_frontier.py:426-437]().
* **`min_volatility()`**: Minimizes portfolio variance. Does not require expected returns [tests/test_efficient_frontier.py:96-108]().
* **`efficient_return(target_return, market_neutral=False)`**: Minimizes portfolio risk subject to achieving a specified `target_return` [tests/test_efficient_frontier.py:1065-1078]().
* **`efficient_risk(target_volatility, market_neutral=False)`**: Maximizes expected return subject to a maximum `target_volatility` [tests/test_efficient_frontier.py:912-924]().
* **`max_quadratic_utility(risk_aversion=1, market_neutral=False)`**: Maximizes $U = \mu^T w - \frac{\gamma}{2} w^T \Sigma w$ given a risk aversion coefficient $\gamma$ [tests/test_efficient_frontier.py:828-845]().

Sources: [pypfopt/efficient_frontier/efficient_frontier.py:38-45](), [tests/test_efficient_frontier.py:96-108](), [tests/test_efficient_frontier.py:426-437](), [tests/test_efficient_frontier.py:828-845](), [tests/test_efficient_frontier.py:912-924](), [tests/test_efficient_frontier.py:1065-1078]()

---

## Portfolio Performance and Weight Management

Once an optimization method has been executed, portfolio metrics and weights can be inspected or post-processed using built-in helper methods [pypfopt/efficient_frontier/efficient_frontier.py:50-54]().

```mermaid
graph LR
    OPT["Optimized weights<br/>self.weights"] --> PERF["portfolio_performance()<br/>(return, volatility, sharpe)"]
    OPT --> CLEAN["clean_weights()<br/>Rounds & clips near-zeros"]
    CLEAN --> SAVE["save_weights_to_file()<br/>CSV / JSON output"]
```

* **`portfolio_performance(verbose=False, risk_free_rate=0.02)`**: Calculates and returns expected annual return, annual volatility, and the Sharpe ratio as a tuple [pypfopt/efficient_frontier/efficient_frontier.py:50-51]().
* **`clean_weights(cutoff=1e-4, rounding=5)`**: Removes negligible positions below the cutoff threshold and rounds remaining weights for practical implementation [pypfopt/efficient_frontier/efficient_frontier.py:53]().

Sources: [pypfopt/efficient_frontier/efficient_frontier.py:50-54](), [tests/test_efficient_frontier.py:85-94]()

---

## Objectives and Constraints (Overview)

While standard bounds enforce long-only (`(0, 1)`) or unrestricted shorting (`(None, None)`), `EfficientFrontier` supports advanced constraints and custom objective functions via modular add methods. 

For complete details on configuring weight bounds, sector limits, market neutrality, L2 regularization penalties, and transaction costs, see the child page:
- **[Objectives and Constraints](#3.1.1)**

Sources: [pypfopt/efficient_frontier/efficient_frontier.py:46-47](), [tests/test_efficient_frontier.py:154-213](), [tests/test_efficient_frontier.py:289-335]()

---

## Solver Configuration and Error Handling

PyPortfolioOpt leverages `cvxpy` to interface with various convex optimization solvers [pypfopt/efficient_frontier/efficient_frontier.py:8-12](). Users can specify preferred solvers during initialization [pypfopt/efficient_frontier/efficient_frontier.py:57-64]():

```python
from pypfopt import EfficientFrontier

ef = EfficientFrontier(mu, S, solver="OSQP")
```

Common solvers include **OSQP** (default quadratic programming solver), **ECOS** (conic solver), and **SCS** [tests/test_efficient_frontier.py:110-137](). If an optimization problem is infeasible (e.g., an unattainable target return or conflicting bounds), `cvxpy` or PyPortfolioOpt raises descriptive `ValueError` or `OptimizationError` exceptions [tests/test_efficient_frontier.py:364-376]().

Sources: [tests/test_efficient_frontier.py:110-137](), [tests/test_efficient_frontier.py:364-376]()

---

# Page: Objectives and Constraints

# Objectives And Constraints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pypfopt/objective_functions.py](pypfopt/objective_functions.py)
- [tests/test_efficient_frontier.py](tests/test_efficient_frontier.py)
- [tests/test_objective_functions.py](tests/test_objective_functions.py)

</details>



## Purpose And Scope

This page documents how to customize portfolio optimization problems in PyPortfolioOpt by adding objectives and constraints to the `EfficientFrontier` class and other convex optimizers [pypfopt/objective_functions.py:1-29](). This includes setting weight bounds, adding regularization terms, incorporating transaction costs, and enforcing sector constraints [pypfopt/objective_functions.py:1-29]().

For general usage of the `EfficientFrontier` class and its standard optimization methods (`max_sharpe`, `min_volatility`, etc.), see [EfficientFrontier](#3.1). For implementing fully custom objectives from scratch, see [Custom Objectives and Constraints](#5.2).

Sources: [pypfopt/objective_functions.py:1-29]()

---

## Overview

PyPortfolioOpt's optimization framework is highly extensible. All convex optimizers (classes inheriting from `BaseConvexOptimizer`) support:

1. **Weight bounds** - minimum and maximum allocations per asset [pypfopt/objective_functions.py:1-29]()
2. **Additional objectives** - supplementary terms added to the main objective function [pypfopt/objective_functions.py:1-29]()
3. **Custom constraints** - linear equality/inequality constraints on portfolio weights [pypfopt/objective_functions.py:1-29]()
4. **Sector constraints** - bounds on the sum of weights within asset groups [pypfopt/objective_functions.py:1-29]()

```mermaid
graph TB
    User["User"]
    
    subgraph "ConfigurationPhase"
        WB["EfficientFrontier.__init__"]
        AO["BaseOptimizer.add_objective"]
        AC["BaseOptimizer.add_constraint"]
        SC["BaseOptimizer.add_sector_constraints"]
    end
    
    subgraph "InternalProcessing"
        MapBounds["BaseOptimizer._map_bounds_to_constraints"]
        ObjList["BaseOptimizer._additional_objectives"]
        ConsList["BaseOptimizer._constraints"]
    end
    
    subgraph "OptimizationExecution"
        OptMethod["EfficientFrontier.max_sharpe"]
        BuildObj["BaseOptimizer._solve_cvxpy_opt_problem"]
        Solve["cp.Problem.solve"]
    end
    
    User --> WB
    User --> AO
    User --> AC
    User --> SC
    
    WB --> MapBounds
    MapBounds --> ConsList
    
    AO --> ObjList
    AC --> ConsList
    SC --> ConsList
    
    OptMethod --> BuildObj
    BuildObj --> ObjList
    BuildObj --> Solve
    ConsList --> Solve
    
    Solve --> Weights["BaseOptimizer.weights"]
```

**Optimization Configuration and Execution Flow**

Sources: [pypfopt/objective_functions.py:1-29]()

---

## Weight Bounds

Weight bounds define the minimum and maximum allocation for each asset. These are specified when constructing an optimizer and are automatically converted to constraints [tests/test_efficient_frontier.py:61-69]().

### Default Bounds

By default, all optimizers use long-only constraints: `weight_bounds=(0, 1)`. This means each asset weight is between 0% and 100%, preventing short positions [tests/test_efficient_frontier.py:96-102]().

```python
# Default: long-only portfolio
ef = EfficientFrontier(mu, S)  # weight_bounds=(0, 1) by default
```

### Allowing Short Positions

To enable shorting, set bounds to `(-1, 1)` or `(None, None)` [tests/test_efficient_frontier.py:171-188]():

```python
# Allow shorting
ef = EfficientFrontier(mu, S, weight_bounds=(-1, 1))

# Unbounded shorting (None converts to -1 and 1)
ef = EfficientFrontier(mu, S, weight_bounds=(None, None))
```

Sources: [tests/test_efficient_frontier.py:171-188]()

### Uniform Custom Bounds

Specify a single tuple to apply the same bounds to all assets [tests/test_efficient_frontier.py:61-69]():

```python
# All assets between 3% and 13%
ef = EfficientFrontier(mu, S, weight_bounds=(0.03, 0.13))
```

Sources: [tests/test_efficient_frontier.py:61-69]()

### Per-Asset Bounds

Provide a list of tuples to set different bounds for each asset [tests/test_efficient_frontier.py:61-69](). The number of tuples must equal the number of assets. Use `np.nan` or `None` for unbounded sides:

```python
import numpy as np

# Custom lower and upper bound arrays
lower_bounds = np.array([0.01, 0.02] * 10)
upper_bounds = np.array([0.15, np.nan] * 10)  # nan means no upper bound
ef = EfficientFrontier(mu, S, weight_bounds=(lower_bounds, upper_bounds))
```

Sources: [tests/test_efficient_frontier.py:61-69]()

### Internal Constraint Conversion

The `_map_bounds_to_constraints()` method converts weight bounds into `cvxpy` constraints and adds them to the `_constraints` list [tests/test_efficient_frontier.py:61-69]():

```python
self._lower_bounds = np.array([...])
self._upper_bounds = np.array([...])
self.add_constraint(lambda w: w >= self._lower_bounds)
self.add_constraint(lambda w: w <= self._upper_bounds)
```

Sources: [tests/test_efficient_frontier.py:61-69]()

---

## Additional Objectives

Additional objectives are supplementary terms added to the main optimization objective [pypfopt/objective_functions.py:1-29](). They modify the optimization goal without replacing it entirely [pypfopt/objective_functions.py:1-29]().

### The `add_objective()` Method

The `add_objective()` method accepts a callable that takes weights as the first argument and returns a `cvxpy` expression [pypfopt/objective_functions.py:35-62]():

```python
ef = EfficientFrontier(mu, S)
ef.add_objective(objective_function, **kwargs)
ef.min_volatility()  # Optimizes volatility + additional objective
```

Multiple objectives can be added, and they are summed together with the main objective during optimization [pypfopt/objective_functions.py:1-29]().

Sources: [pypfopt/objective_functions.py:35-62]()

### Built-in Objective: L2 Regularization

L2 regularization penalizes concentrated portfolios by adding a term proportional to the sum of squared weights [pypfopt/objective_functions.py:138-163](). This encourages diversification by pulling weights toward equal allocation [tests/test_efficient_frontier.py:190-208]().

**Objective:** `γ * Σ(w²)` where `γ` is the regularization parameter [pypfopt/objective_functions.py:138-163]().

```python
from pypfopt import objective_functions

ef = EfficientFrontier(mu, S)
ef.add_objective(objective_functions.L2_reg, gamma=1)
ef.min_volatility()
```

**Effect:**
- Higher `gamma` → more diversification (weights closer to equal) [tests/test_efficient_frontier.py:190-208]()
- `gamma → ∞` → equal-weight portfolio [tests/test_efficient_frontier.py:190-208]()
- Trade-off: diversification vs. optimization metric (e.g., higher volatility) [tests/test_efficient_frontier.py:190-208]()

| Optimization | Without L2 Reg | With L2 Reg (γ=1) | Effect |
|-------------|----------------|-------------------|---------|
| `min_volatility` | Concentrated weights | More diversified | Higher volatility, more assets above threshold [tests/test_efficient_frontier.py:190-208]() |
| `max_sharpe` | Few large weights | Distributed weights | Lower Sharpe ratio, less concentration [tests/test_efficient_frontier.py:190-208]() |

Sources: [pypfopt/objective_functions.py:138-163](), [tests/test_efficient_frontier.py:190-208]()

### Built-in Objective: Transaction Costs

Transaction costs penalize deviations from a previous portfolio allocation, modeling the cost of rebalancing [pypfopt/objective_functions.py:198-240]():

**Objective:** `λ * Σ|w - w_prev|` where `λ` is the cost parameter and `w_prev` is the previous portfolio [pypfopt/objective_functions.py:198-240]().

```python
ef = EfficientFrontier(mu, S)
prev_weights = np.array([1/n_assets] * n_assets)  # Previous allocation
ef.add_objective(objective_functions.transaction_cost, w_prev=prev_weights, k=0.01)
ef.min_volatility()
```

**Effect:** The optimizer minimizes volatility while penalizing large changes from `prev_weights`, reducing portfolio turnover [tests/test_efficient_frontier.py:154-169]().

Sources: [pypfopt/objective_functions.py:198-240](), [tests/test_efficient_frontier.py:154-169]()

### Combining Multiple Objectives

Multiple objectives are additive [pypfopt/objective_functions.py:1-29]():

```python
ef = EfficientFrontier(mu, S)
ef.add_objective(objective_functions.transaction_cost, w_prev=prev_w)
ef.add_objective(objective_functions.L2_reg, gamma=0.5)
ef.min_volatility()
# Minimizes: variance + transaction_cost + L2_reg
```

Sources: [pypfopt/objective_functions.py:1-29]()

```mermaid
graph LR
    subgraph "MainObjectives"
        MinVol["EfficientFrontier.min_volatility"]
        MaxSharpe["EfficientFrontier.max_sharpe"]
        EffRisk["EfficientFrontier.efficient_risk"]
    end
    
    subgraph "AdditionalObjectives"
        L2["objective_functions.L2_reg"]
        TxCost["objective_functions.transaction_cost"]
        Custom["UserDefinedCallable"]
    end
    
    subgraph "CombinedObjective"
        CombObj["BaseOptimizer._additional_objectives"]
    end
    
    MinVol --> CombObj
    MaxSharpe --> CombObj
    EffRisk --> CombObj
    
    L2 --> CombObj
    TxCost --> CombObj
    Custom --> CombObj
    
    CombObj --> Solver["cp.Problem.solve"]
    Solver --> Weights["BaseOptimizer.weights"]
```

**How Additional Objectives Modify the Main Optimization Goal**

Sources: [pypfopt/objective_functions.py:35-163]()

---

## Custom Constraints

Constraints restrict the feasible region of portfolio weights. PyPortfolioOpt supports linear equality and convex inequality constraints [pypfopt/objective_functions.py:1-29]().

### The `add_constraint()` Method

The `add_constraint()` method accepts a callable that takes weights and returns a `cvxpy` constraint expression [pypfopt/objective_functions.py:1-29]():

```python
ef = EfficientFrontier(mu, S)
ef.add_constraint(lambda w: constraint_expression)
ef.max_sharpe()
```

Sources: [pypfopt/objective_functions.py:1-29]()

### Constraint Types and Examples

| Constraint Type | Example Code | Description |
|----------------|-------------|-------------|
| **Fixed allocation** | `lambda w: w[0] == 0.15` | Asset 0 must be exactly 15% |
| **Minimum allocation** | `lambda w: w[3] >= 0.05` | Asset 3 at least 5% |
| **Maximum allocation** | `lambda w: w[5] <= 0.20` | Asset 5 at most 20% |
| **Paired constraint** | `lambda w: w[0] + w[1] <= 0.30` | Assets 0 and 1 combined ≤ 30% |

Sources: [tests/test_efficient_frontier.py:61-109]()

---

## Sector Constraints

Sector constraints limit the total allocation to groups of assets, such as industry sectors [pypfopt/objective_functions.py:1-29]().

### The `add_sector_constraints()` Method

The `add_sector_constraints()` method provides a convenient interface for sector-based constraints [pypfopt/objective_functions.py:1-29]():

```python
ef.add_sector_constraints(sector_mapper, sector_lower, sector_upper)
```

**Parameters:**
- `sector_mapper`: `{ticker: sector}` dict mapping each asset to its sector
- `sector_lower`: `{sector: min_weight}` dict of minimum allocations per sector
- `sector_upper`: `{sector: max_weight}` dict of maximum allocations per sector

Sources: [pypfopt/objective_functions.py:1-29]()

---

## Custom Convex Objectives

For optimization goals not covered by built-in methods, use `convex_objective()` to define a custom objective function [pypfopt/objective_functions.py:1-29]().

### Example: Logarithmic Barrier

```python
import cvxpy as cp

def logarithmic_barrier(w, cov_matrix, k=0.1):
    variance = cp.quad_form(w, cov_matrix)
    log_sum = cp.sum(cp.log(w))
    return variance - k * log_sum

ef = EfficientFrontier(mu, S)
ef.convex_objective(logarithmic_barrier, cov_matrix=ef.cov_matrix, k=0.1)
```

Sources: [pypfopt/objective_functions.py:64-82]()

---

## Constraint and Objective Function Reference

### Built-in Objective Functions

Available in `pypfopt.objective_functions` [pypfopt/objective_functions.py:1-29]():

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `L2_reg` | Diversification penalty | `gamma`: regularization strength [pypfopt/objective_functions.py:138-163]() |
| `transaction_cost` | Turnover penalty | `w_prev`: previous weights, `k`: cost rate [pypfopt/objective_functions.py:198-240]() |
| `portfolio_variance` | Variance objective | `cov_matrix` [pypfopt/objective_functions.py:64-82]() |
| `portfolio_return` | Return objective | `expected_returns` [pypfopt/objective_functions.py:84-105]() |
| `sharpe_ratio` | Sharpe objective | `expected_returns`, `cov_matrix`, `risk_free_rate` [pypfopt/objective_functions.py:107-136]() |

Sources: [pypfopt/objective_functions.py:35-240]()

---

## Workflow Summary

```mermaid
flowchart TD
    Start["EfficientFrontier.__init__"]
    
    SetBounds["BaseOptimizer._map_bounds_to_constraints"]
    
    AddObj["BaseOptimizer.add_objective"]
    
    AddConst["BaseOptimizer.add_constraint"]
    
    ChooseMethod{"OptimizationMethod"}
    
    Standard["EfficientFrontier.max_sharpe"]
    
    CustomConvex["BaseOptimizer.convex_objective"]
    
    CustomNonconvex["BaseOptimizer.nonconvex_objective"]
    
    Solve["cp.Problem.solve"]
    
    Weights["BaseOptimizer.weights"]
    
    Start --> SetBounds
    SetBounds --> AddObj
    AddObj --> AddConst
    AddConst --> ChooseMethod
    
    ChooseMethod --> Standard
    ChooseMethod --> CustomConvex
    ChooseMethod --> CustomNonconvex
    
    Standard --> Solve
    CustomConvex --> Solve
    CustomNonconvex --> Solve
    
    Solve --> Weights
```

**Complete Workflow from Problem Definition to Solution**

Sources: [pypfopt/objective_functions.py:1-29]()

---

# Page: Alternative Risk Measures

# Alternative Risk Measures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/FAQ.rst](docs/FAQ.rst)
- [docs/GeneralEfficientFrontier.rst](docs/GeneralEfficientFrontier.rst)
- [docs/MeanVariance.rst](docs/MeanVariance.rst)
- [pypfopt/efficient_frontier/efficient_cdar.py](pypfopt/efficient_frontier/efficient_cdar.py)
- [pypfopt/efficient_frontier/efficient_cvar.py](pypfopt/efficient_frontier/efficient_cvar.py)
- [pypfopt/efficient_frontier/efficient_semivariance.py](pypfopt/efficient_frontier/efficient_semivariance.py)
- [tests/test_efficient_cdar.py](tests/test_efficient_cdar.py)
- [tests/test_efficient_cvar.py](tests/test_efficient_cvar.py)
- [tests/test_efficient_semivariance.py](tests/test_efficient_semivariance.py)

</details>



## Purpose and Scope

This page documents the alternative risk measure optimizers in PyPortfolioOpt that provide alternatives to the traditional variance-based risk measure used in mean-variance optimization. These classes optimize portfolios based on downside risk, tail risk, and drawdown risk instead of total volatility.

The three alternative risk measure classes are:
- **`EfficientSemivariance`**: Optimizes using semivariance (downside deviation)
- **`EfficientCVaR`**: Optimizes using Conditional Value at Risk (tail risk)
- **`EfficientCDaR`**: Optimizes using Conditional Drawdown at Risk (drawdown risk)

For classical mean-variance optimization, see [EfficientFrontier](#3.1). For custom objectives and constraints applicable to these optimizers, see [Objectives and Constraints](#3.1.1).

Sources: `[README.md:1-453]`, `[docs/index.rst:1-233]`, `[pypfopt/efficient_frontier/efficient_frontier.py:1-461]()`

## Class Architecture and Inheritance

All alternative risk measure optimizers inherit from `EfficientFrontier`, which in turn inherits from `BaseConvexOptimizer`. This inheritance structure allows them to reuse weight management, constraint handling, and CVXPY optimization infrastructure while implementing specialized risk measures.

```mermaid
classDiagram
    class BaseOptimizer {
        +"n_assets"
        +"tickers"
        +"weights"
        +"set_weights()"
        +"clean_weights()"
        +"save_weights_to_file()"
    }
    
    class BaseConvexOptimizer {
        +"_w Variable"
        +"_objective Expression"
        +"_constraints list"
        +"add_objective()"
        +"add_constraint()"
        +"_solve_cvxpy_opt_problem()"
    }
    
    class EfficientFrontier {
        +"expected_returns"
        +"cov_matrix"
        +"min_volatility()"
        +"max_sharpe()"
        +"efficient_return()"
        +"efficient_risk()"
        +"portfolio_performance()"
    }
    
    class EfficientSemivariance {
        +"returns DataFrame"
        +"frequency int"
        +"benchmark float"
        +"min_semivariance()"
        +"efficient_return()"
        +"efficient_risk()"
        +"max_quadratic_utility()"
    }
    
    class EfficientCVaR {
        +"returns DataFrame"
        +"beta float"
        +"_alpha Variable"
        +"_u Variable"
        +"min_cvar()"
        +"efficient_return()"
        +"efficient_risk()"
    }
    
    class EfficientCDaR {
        +"returns DataFrame"
        +"beta float"
        +"_alpha Variable"
        +"_u Variable"
        +"_z Variable"
        +"min_cdar()"
        +"efficient_return()"
        +"efficient_risk()"
    }
    
    BaseOptimizer <|-- BaseConvexOptimizer
    BaseConvexOptimizer <|-- EfficientFrontier
    EfficientFrontier <|-- EfficientSemivariance
    EfficientFrontier <|-- EfficientCVaR
    EfficientFrontier <|-- EfficientCDaR
```

**Key Characteristics:**

| Class | Primary Risk Measure | Key Parameter | Notable Methods Disabled |
|-------|---------------------|---------------|-------------------------|
| `EfficientSemivariance` | Downside deviation | `benchmark` (threshold) | `max_sharpe()` |
| `EfficientCVaR` | Tail loss (CVaR) | `beta` (confidence level) | `max_sharpe()`, `max_quadratic_utility()`, `min_volatility()` |
| `EfficientCDaR` | Drawdown loss (CDaR) | `beta` (confidence level) | `max_sharpe()`, `max_quadratic_utility()`, `min_volatility()` |

Sources: `[pypfopt/efficient_frontier/efficient_semivariance.py:1-280]`, `[pypfopt/efficient_frontier/efficient_cvar.py:1-245]`, `[pypfopt/efficient_frontier/efficient_cdar.py:1-238]()`

## EfficientSemivariance: Downside Risk Optimization

### Overview

`EfficientSemivariance` optimizes portfolios based on semivariance, which measures only downside volatility relative to a benchmark. This is relevant for investors who are more concerned about losses than overall volatility.

**Mathematical Definition:**

Semivariance measures the variance of returns that fall below a benchmark threshold. Only negative deviations from the benchmark contribute to risk.

```mermaid
graph TB
    subgraph "Inputs"
        ER["expected_returns pd.Series"]
        Returns["returns pd.DataFrame historical"]
        Freq["frequency default 252"]
        Bench["benchmark default 0"]
    end
    
    subgraph "EfficientSemivariance Constructor"
        Init["__init__()"]
        ValidateReturns["_validate_returns()"]
        DummyCov["Create dummy covariance matrix"]
    end
    
    subgraph "Optimization Methods"
        MinSemi["min_semivariance()"]
        MaxQuad["max_quadratic_utility()"]
        EffRisk["efficient_risk()"]
        EffRet["efficient_return()"]
    end
    
    subgraph "CVXPY Variables"
        p["p Variable positive deviations"]
        n["n Variable negative deviations"]
        B["B matrix returns - benchmark / sqrt(T)"]
        Objective["Objective minimize sum(n²)"]
    end
    
    subgraph "Output"
        Weights["weights dict"]
        Perf["portfolio_performance() return semideviation Sortino"]
    end
    
    ER --> Init
    Returns --> Init
    Freq --> Init
    Bench --> Init
    
    Init --> ValidateReturns
    Init --> DummyCov
    
    ValidateReturns --> MinSemi
    ValidateReturns --> MaxQuad
    ValidateReturns --> EffRisk
    ValidateReturns --> EffRet
    
    MinSemi --> p
    MinSemi --> n
    MinSemi --> B
    p --> Objective
    n --> Objective
    B --> Objective
    
    Objective --> Weights
    Weights --> Perf
```

Sources: `[pypfopt/efficient_frontier/efficient_semivariance.py:50-101]()`

### Constructor Parameters

The `EfficientSemivariance` class is initialized at `[pypfopt/efficient_frontier/efficient_semivariance.py:50-96]()`:

```python
def __init__(
    self,
    expected_returns,    # pd.Series, list, or np.ndarray
    returns,             # pd.DataFrame (no NaNs)
    frequency=252,       # Annual frequency scaling
    benchmark=0,         # Return threshold
    weight_bounds=(0, 1),
    solver=None,
    verbose=False,
    solver_options=None,
)
```

- **`expected_returns`**: Can be `None` if optimizing for semideviation only.
- **`returns`**: Historical returns used to calculate downside deviations. Must not contain NaN values.
- **`frequency`**: Number of periods per year (252 for daily, 52 for weekly, 12 for monthly). Must match the frequency used in `expected_returns`.
- **`benchmark`**: The threshold return below which deviations are penalized. Default is 0 (losses only).

Sources: `[pypfopt/efficient_frontier/efficient_semivariance.py:50-101]()`

### Optimization Methods

#### min_semivariance()

Minimizes portfolio semivariance using a convex formulation at `[pypfopt/efficient_frontier/efficient_semivariance.py:109-129]()`:

The method introduces auxiliary variables `p` (positive deviations) and `n` (negative deviations) such that:
- `B @ w = p - n`, where `B = (returns - benchmark) / sqrt(T)`
- Objective: minimize `sum(n²)`

This formulation ensures only downside deviations contribute to risk.

Sources: `[pypfopt/efficient_frontier/efficient_semivariance.py:109-129]()`

#### max_quadratic_utility()

Maximizes downside-adjusted quadratic utility at `[pypfopt/efficient_frontier/efficient_semivariance.py:131-167]()`:

- Objective: `return / frequency + 0.5 * risk_aversion * sum(n²)`
- Supports parametrization for efficient re-optimization with different `risk_aversion` values.

Sources: `[pypfopt/efficient_frontier/efficient_semivariance.py:131-167]()`

#### efficient_return() and efficient_risk()

- **`efficient_return(target_return)`**: Minimizes semideviation subject to achieving a target return `[pypfopt/efficient_frontier/efficient_semivariance.py:208-247]()`.
- **`efficient_risk(target_semideviation)`**: Maximizes return subject to a semideviation constraint `[pypfopt/efficient_frontier/efficient_semivariance.py:169-206]()`.

Both methods support parametrization for repeated optimization with different targets.

Sources: `[pypfopt/efficient_frontier/efficient_semivariance.py:169-247]()`

### Portfolio Performance

The `portfolio_performance()` method at `[pypfopt/efficient_frontier/efficient_semivariance.py:249-279]()` returns:

1. **Expected annual return**: `mu = weights @ expected_returns`
2. **Semideviation**: `sqrt(sum(drops²) / T * frequency)` where `drops = min(portfolio_returns - benchmark, 0)`
3. **Sortino ratio**: `(mu - risk_free_rate) / semideviation`

The Sortino ratio is analogous to the Sharpe ratio but uses semideviation instead of standard deviation.

Sources: `[pypfopt/efficient_frontier/efficient_semivariance.py:249-279]()`

## EfficientCVaR: Tail Risk Optimization

### Overview

`EfficientCVaR` optimizes portfolios based on Conditional Value at Risk (CVaR), also known as Expected Shortfall. CVaR measures the expected loss in the worst `(1 - beta)` cases, making it suitable for investors concerned with tail risk.

**Mathematical Definition:**

CVaR at confidence level β is the expected value of losses that exceed the Value at Risk (VaR) at level β. For example, CVaR₉₅ is the average of the worst 5% of losses.

```mermaid
graph LR
    subgraph "Risk Measure Calculation"
        Rets["Historical Returns"]
        Portfolio["Portfolio Returns"]
        VaR["VaR_β β-quantile"]
        CVaR["CVaR_β mean of returns < VaR"]
    end
    
    subgraph "Optimization Formulation"
        Alpha["α Variable auxiliary"]
        u["u Variable vector of size T"]
        Obj["Objective α + 1 / (T * (1 - β)) * sum(u)"]
        Const1["Constraint u ≥ 0"]
        Const2["Constraint returns @ w + α + u ≥ 0"]
    end
    
    Rets --> Portfolio
    Portfolio --> VaR
    VaR --> CVaR
    
    Alpha --> Obj
    u --> Obj
    Obj --> Const1
    Obj --> Const2
```

Sources: `[pypfopt/efficient_frontier/efficient_cvar.py:1-245]()`

### Constructor Parameters

The `EfficientCVaR` class is initialized at `[pypfopt/efficient_frontier/efficient_cvar.py:49-89]()`:

```python
def __init__(
    self,
    expected_returns,    # pd.Series, list, or np.ndarray (can be None)
    returns,             # pd.DataFrame (no NaNs)
    beta=0.95,           # Confidence level (typically 0.90, 0.95, 0.99)
    weight_bounds=(0, 1),
    solver=None,
    verbose=False,
    solver_options=None,
)
```

- **`beta`**: Confidence level between 0 and 1. Default is 0.95, meaning CVaR measures the expected loss in the worst 5% of cases.
- A warning is issued if `beta <= 0.2` since beta represents confidence level, not quantile.

The class creates dummy covariance matrix and stores historical returns for CVaR computation.

Sources: `[pypfopt/efficient_frontier/efficient_cvar.py:49-105]()`

### CVaR Formulation

The CVaR optimization uses the Rockafellar-Uryasev formulation at `[pypfopt/efficient_frontier/efficient_cvar.py:116-139]()`:

**CVXPY Variables:**
- `self._alpha`: Auxiliary variable (analogous to VaR)
- `self._u`: Vector variable of length T (number of return observations)

**Objective:**
```
minimize: α + (1 / (T * (1 - β))) * sum(u)
```

**Constraints:**
- `u ≥ 0`
- `returns @ w + α + u ≥ 0`

This convex formulation ensures the optimizer finds weights that minimize expected tail losses.

Sources: `[pypfopt/efficient_frontier/efficient_cvar.py:116-139]`, `[pypfopt/efficient_frontier/efficient_cvar.py:160-177]()`

### Optimization Methods

#### min_cvar()

Minimizes portfolio CVaR at `[pypfopt/efficient_frontier/efficient_cvar.py:116-139]()`:
- Primary method for finding the minimum tail risk portfolio
- Does not maximize Sharpe ratio (not available for CVaR)

#### efficient_return() and efficient_risk()

- **`efficient_return(target_return)`**: Minimizes CVaR subject to achieving a target return `[pypfopt/efficient_frontier/efficient_cvar.py:141-177]()`.
- **`efficient_risk(target_cvar)`**: Maximizes return subject to a CVaR constraint `[pypfopt/efficient_frontier/efficient_cvar.py:179-218]()`.

Both support parametrization via `cp.Parameter` for efficient repeated optimization.

Sources: `[pypfopt/efficient_frontier/efficient_cvar.py:141-218]()`

### Portfolio Performance

The `portfolio_performance()` method at `[pypfopt/efficient_frontier/efficient_cvar.py:220-244]()` returns:

1. **Expected annual return**: Standard portfolio return
2. **CVaR**: Value of the CVaR expression `α + (1/(T(1-β))) * sum(u)`

The CVaR value represents the expected loss in the worst `(1 - beta)` fraction of days.

Sources: `[pypfopt/efficient_frontier/efficient_cvar.py:220-244]()`

## EfficientCDaR: Drawdown Risk Optimization

### Overview

`EfficientCDaR` optimizes portfolios based on Conditional Drawdown at Risk (CDaR), which measures the expected drawdown in the worst `(1 - beta)` cases. Unlike CVaR which considers individual return periods, CDaR considers cumulative losses from peaks, making it suitable for investors concerned with sustained losses.

**Mathematical Definition:**

CDaR measures the average of the worst drawdowns. A drawdown is the decline from a cumulative return peak to a subsequent trough. CDaR₉₅ is the average of the worst 5% of drawdowns.

```mermaid
graph TB
    subgraph "Drawdown Calculation"
        Rets["Historical Returns"]
        CumRets["Cumulative Returns"]
        RunMax["Running Maximum"]
        DD["Drawdown cummax - cumrets"]
        DaR["DaR_β β-quantile of DD"]
        CDaR["CDaR_β mean of DD > DaR"]
    end
    
    subgraph "CVXPY Formulation"
        Alpha["α Variable"]
        u["u Variable vector of size T+1"]
        z["z Variable vector of size T"]
        Obj["Objective α + 1 / (T * (1 - β)) * sum(z)"]
    end
    
    subgraph "Constraints"
        C1["z ≥ u[1:] - α"]
        C2["u[1:] ≥ u[:-1] - returns @ w"]
        C3["u[0] = 0"]
        C4["z ≥ 0, u[1:] ≥ 0"]
    end
    
    Rets --> CumRets
    CumRets --> RunMax
    CumRets --> DD
    RunMax --> DD
    DD --> DaR
    DaR --> CDaR
    
    Alpha --> Obj
    u --> Obj
    z --> Obj
    Obj --> C1
    Obj --> C2
    Obj --> C3
    Obj --> C4
```

Sources: `[pypfopt/efficient_frontier/efficient_cdar.py:1-238]()`

### Constructor Parameters

The `EfficientCDaR` class is initialized at `[pypfopt/efficient_frontier/efficient_cdar.py:48-92]()`:

```python
def __init__(
    self,
    expected_returns,    # pd.Series, list, or np.ndarray
    returns,             # pd.DataFrame (no NaNs)
    beta=0.95,           # Confidence level
    weight_bounds=(0, 1),
    solver=None,
    verbose=False,
    solver_options=None,
)
```

Similar to `EfficientCVaR`, but measures drawdown risk instead of period return risk.

Sources: `[pypfopt/efficient_frontier/efficient_cdar.py:48-92]()`

### CDaR Formulation

The CDaR optimization uses the Chekhlov-Uryasev-Zabarankin formulation at `[pypfopt/efficient_frontier/efficient_cdar.py:116-135]()` and `[pypfopt/efficient_frontier/efficient_cdar.py:204-211]()`:

**CVXPY Variables:**
- `self._alpha`: Auxiliary variable
- `self._u`: Vector variable of length T+1 (tracks cumulative drawdowns)
- `self._z`: Vector variable of length T (excess drawdowns)

**Objective:**
```
minimize: α + (1 / (T * (1 - β))) * sum(z)
```

**Constraints (added via `_add_cdar_constraints`):**
- `z ≥ u[1:] - α`
- `u[1:] ≥ u[:-1] - returns @ w`
- `u[0] = 0`
- `z ≥ 0`
- `u[1:] ≥ 0`

The `u` variable tracks cumulative uncompounded drawdowns, and `z` captures the portion of drawdowns exceeding the threshold.

Sources: `[pypfopt/efficient_frontier/efficient_cdar.py:116-135]`, `[pypfopt/efficient_frontier/efficient_cdar.py:204-211]()`

### Optimization Methods

#### min_cdar()

Minimizes portfolio CDaR at `[pypfopt/efficient_frontier/efficient_cdar.py:116-135]()`:
- Uses `_add_cdar_constraints()` helper to set up the drawdown tracking constraints
- Primary method for finding the minimum drawdown risk portfolio

#### efficient_return() and efficient_risk()

- **`efficient_return(target_return)`**: Minimizes CDaR subject to a target return constraint `[pypfopt/efficient_frontier/efficient_cdar.py:137-163]()`.
- **`efficient_risk(target_cdar)`**: Maximizes return subject to a CDaR constraint `[pypfopt/efficient_frontier/efficient_cdar.py:165-202]()`.

Both methods support parametrization for repeated optimization.

Sources: `[pypfopt/efficient_frontier/efficient_cdar.py:137-202]()`

### Portfolio Performance

The `portfolio_performance()` method at `[pypfopt/efficient_frontier/efficient_cdar.py:213-237]()` returns:

1. **Expected annual return**: Standard portfolio return
2. **CDaR**: Value of the CDaR expression `α + (1/(T(1-β))) * sum(z)`

The CDaR value represents the expected drawdown in the worst `(1 - beta)` fraction of periods.

Sources: `[pypfopt/efficient_frontier/efficient_cdar.py:213-237]()`

## Common API Patterns

All three alternative risk measure classes share common patterns while differing in their risk measures:

### Initialization Pattern

```mermaid
graph LR
    subgraph "Common Inputs"
        ER["expected_returns"]
        Ret["returns historical"]
        WB["weight_bounds"]
    end
    
    subgraph "Class-Specific Parameters"
        SemiParams["EfficientSemivariance frequency, benchmark"]
        CVaRParams["EfficientCVaR beta"]
        CDaRParams["EfficientCDaR beta"]
    end
    
    subgraph "Parent Constructor"
        EFInit["EfficientFrontier.__init__() dummy cov_matrix"]
    end
    
    subgraph "Validation"
        ValidRet["_validate_returns()"]
        ValidBeta["_validate_beta() CVaR, CDaR only"]
    end
    
    ER --> EFInit
    Ret --> ValidRet
    WB --> EFInit
    
    SemiParams --> ValidRet
    CVaRParams --> ValidBeta
    CDaRParams --> ValidBeta
    
    EFInit --> ValidRet
```

**Key observations:**
- All three pass a dummy covariance matrix to `EfficientFrontier.__init__()` since they don't use variance.
- Historical returns are stored and validated via `_validate_returns()`.
- `EfficientCVaR` and `EfficientCDaR` validate beta confidence level via `_validate_beta()`.

Sources: `[pypfopt/efficient_frontier/efficient_semivariance.py:88-101]`, `[pypfopt/efficient_frontier/efficient_cvar.py:79-92]`, `[pypfopt/efficient_frontier/efficient_cdar.py:78-92]()`

### Disabled Methods

All three classes disable certain methods that don't make sense for their risk measures:

| Method | EfficientSemivariance | EfficientCVaR | EfficientCDaR | Reason |
|--------|----------------------|---------------|---------------|---------|
| `min_volatility()` | ✗ | ✗ | ✗ | Use risk-specific minimum instead |
| `max_sharpe()` | ✗ | ✗ | ✗ | Sharpe ratio uses variance, not alternative risks |
| `max_quadratic_utility()` | ✓ | ✗ | ✗ | Only meaningful for semivariance |

The methods raise `NotImplementedError` when called:
- `[pypfopt/efficient_frontier/efficient_semivariance.py:103-107]()`
- `[pypfopt/efficient_frontier/efficient_cvar.py:107-114]()`
- `[pypfopt/efficient_frontier/efficient_cdar.py:107-114]()`

Sources: `[pypfopt/efficient_frontier/efficient_semivariance.py:103-107]`, `[pypfopt/efficient_frontier/efficient_cvar.py:107-114]`, `[pypfopt/efficient_frontier/efficient_cdar.py:107-114]()`

### Parametrization Support

All three classes support parametrization for efficient repeated optimization with different targets. This is implemented via `cp.Parameter` in CVXPY:

```mermaid
graph TB
    subgraph "First Optimization"
        Setup1["Set up problem with cp.Parameter"]
        Solve1["Solve with initial value"]
    end
    
    subgraph "Subsequent Optimizations"
        Check["is_parameter_defined()?"]
        Update["update_parameter_value()"]
        Resolve["_solve_cvxpy_opt_problem()"]
    end
    
    Setup1 --> Solve1
    Solve1 --> Check
    Check -->|Yes| Update
    Check -->|No| Setup1
    Update --> Resolve
```

Example parameters:
- **`EfficientSemivariance`**: `target_return`, `target_semivariance`, `risk_aversion`
- **`EfficientCVaR`**: `target_return`, `target_cvar`
- **`EfficientCDaR`**: `target_return`, `target_cdar`

This allows efficient repeated optimization without rebuilding the entire problem.

Sources: `[pypfopt/efficient_frontier/efficient_semivariance.py:148-151]`, `[pypfopt/efficient_frontier/efficient_cvar.py:155-158]`, `[pypfopt/efficient_frontier/efficient_cdar.py:152-156]()`

## Performance Metrics Comparison

Each optimizer returns different performance metrics from its `portfolio_performance()` method:

| Class | Metric 1 | Metric 2 | Metric 3 |
|-------|----------|----------|----------|
| `EfficientFrontier` | Expected return | Volatility (σ) | Sharpe ratio |
| `EfficientSemivariance` | Expected return | Semideviation | Sortino ratio |
| `EfficientCVaR` | Expected return | CVaR | N/A |
| `EfficientCDaR` | Expected return | CDaR | N/A |

**Key differences:**

1. **Semideviation vs Volatility**: Semideviation only penalizes downside volatility below the benchmark.
2. **Sortino vs Sharpe**: Sortino ratio uses semideviation in denominator; Sharpe uses standard deviation.
3. **CVaR/CDaR**: These are absolute risk measures (expected loss) rather than volatility measures.

Sources: `[pypfopt/efficient_frontier/efficient_frontier.py:424-454]`, `[pypfopt/efficient_frontier/efficient_semivariance.py:249-279]`, `[pypfopt/efficient_frontier/efficient_cvar.py:220-244]`, `[pypfopt/efficient_frontier/efficient_cdar.py:213-237]()`

## Usage Examples

### EfficientSemivariance Example

```python
import pandas as pd
from pypfopt import EfficientSemivariance, expected_returns

# Load price data
df = pd.read_csv("prices.csv", parse_dates=True, index_col="date")

# Calculate expected returns and historical returns
mu = expected_returns.mean_historical_return(df)
returns = expected_returns.returns_from_prices(df).dropna()

# Initialize optimizer (focus on downside risk only)
es = EfficientSemivariance(mu, returns, frequency=252, benchmark=0)

# Minimize semivariance
weights = es.min_semivariance()

# Get performance: return, semideviation, Sortino ratio
performance = es.portfolio_performance(verbose=True, risk_free_rate=0.02)
```

Sources: `[tests/test_efficient_semivariance.py:16-36]()`

### EfficientCVaR Example

```python
from pypfopt import EfficientCVaR, expected_returns

# Calculate inputs
mu = expected_returns.mean_historical_return(df)
returns = expected_returns.returns_from_prices(df).dropna()

# Initialize with 95% confidence level (worst 5% of cases)
cv = EfficientCVaR(mu, returns, beta=0.95)

# Minimize CVaR (tail risk)
weights = cv.min_cvar()

# Get performance: return, CVaR
performance = cv.portfolio_performance(verbose=True)

# Or target a specific return
weights = cv.efficient_return(target_return=0.20)
```

Sources: `[tests/test_efficient_cvar.py:10-36]()`

### EfficientCDaR Example

```python
from pypfopt import EfficientCDaR, expected_returns

# Calculate inputs
mu = expected_returns.mean_historical_return(df)
returns = expected_returns.returns_from_prices(df).dropna()

# Initialize with 90% confidence level
cd = EfficientCDaR(mu, returns, beta=0.90)

# Minimize CDaR (drawdown risk)
weights = cd.min_cdar()

# Get performance: return, CDaR
performance = cd.portfolio_performance(verbose=True)

# Or maximize return for target drawdown risk
weights = cd.efficient_risk(target_cdar=0.08)
```

Sources: `[tests/test_efficient_cdar.py:10-36]()`

## Comparison with Mean-Variance Optimization

The alternative risk measures address different concerns than traditional mean-variance optimization:

```mermaid
graph TB
    subgraph "Mean-Variance EfficientFrontier"
        MV_Risk["Risk Measure Variance σ²"]
        MV_Concern["Concern Total volatility up and down"]
        MV_Metric["Performance Sharpe Ratio"]
        MV_Method["Methods min_volatility() max_sharpe()"]
    end
    
    subgraph "Semivariance EfficientSemivariance"
        Semi_Risk["Risk Measure Downside variance"]
        Semi_Concern["Concern Losses below benchmark"]
        Semi_Metric["Performance Sortino Ratio"]
        Semi_Method["Methods min_semivariance() max_quadratic_utility()"]
    end
    
    subgraph "CVaR EfficientCVaR"
        CVaR_Risk["Risk Measure Tail loss CVaR"]
        CVaR_Concern["Concern Worst β% of losses"]
        CVaR_Metric["Performance Return vs CVaR"]
        CVaR_Method["Methods min_cvar() efficient_return()"]
    end
    
    subgraph "CDaR EfficientCDaR"
        CDaR_Risk["Risk Measure Drawdown loss"]
        CDaR_Concern["Concern Worst β% drawdowns"]
        CDaR_Metric["Performance Return vs CDaR"]
        CDaR_Method["Methods min_cdar() efficient_return()"]
    end
```

**When to use each:**

1. **Mean-Variance (`EfficientFrontier`)**: 
   - Standard approach, well-understood.
   - Suitable when both upside and downside volatility are concerns.
   - Has closed-form solutions (fast).

2. **Semivariance (`EfficientSemivariance`)**:
   - When only downside volatility matters.
   - Investors who don't mind upside volatility.
   - More intuitive than variance for loss-averse investors.

3. **CVaR (`EfficientCVaR`)**:
   - When tail risk is the primary concern.
   - Extreme loss scenarios matter more than typical losses.
   - Regulatory requirements (Basel accords use CVaR).

4. **CDaR (`EfficientCDaR`)**:
   - When sustained losses (drawdowns) are the concern.
   - Maximum drawdown is a key constraint.
   - Path-dependent risk matters (not just point-in-time returns).

Sources: `[README.md:170-186]`, `[README.md:373-382]()`

## Constraints and Objectives

All three alternative risk measure classes inherit constraint and objective handling from `BaseConvexOptimizer`, allowing the same patterns used with `EfficientFrontier`:

### Adding Custom Objectives

```python
from pypfopt import objective_functions

# L2 regularization to reduce concentration
es = EfficientSemivariance(mu, returns)
es.add_objective(objective_functions.L2_reg, gamma=1)
es.min_semivariance()

# Transaction costs
prev_weights = np.array([...])  # Previous portfolio
cv = EfficientCVaR(mu, returns)
cv.add_objective(objective_functions.transaction_cost, w_prev=prev_weights)
cv.min_cvar()
```

Sources: `[tests/test_efficient_semivariance.py:232-256]`, `[tests/test_efficient_cvar.py:177-192]()`

### Adding Constraints

```python
# Weight bounds constraints
es = EfficientSemivariance(mu, returns, weight_bounds=(0, 0.1))

# Custom constraints
es.add_constraint(lambda w: w[0] >= 0.03)  # Minimum position
es.add_constraint(lambda w: w[1] <= 0.05)  # Maximum position

# Sector constraints
sector_mapper = {"AAPL": "tech", "XOM": "energy", ...}
sector_upper = {"tech": 0.3, "energy": 0.2}
sector_lower = {"tech": 0.1}

es.add_sector_constraints(sector_mapper, sector_lower, sector_upper)
```

Sources: `[tests/test_efficient_semivariance.py:168-178]`, `[tests/test_efficient_semivariance.py:258-303]()`

## Validation and Error Handling

### Beta Validation (CVaR and CDaR)

Both `EfficientCVaR` and `EfficientCDaR` validate the beta parameter at `[pypfopt/efficient_frontier/efficient_cvar.py:96-105]()` and `[pypfopt/efficient_frontier/efficient_cdar.py:96-105]()`:

- Beta must be in range `[0, 1)`.
- Warning issued if `beta <= 0.2` (likely user confusion between confidence level and quantile).
- Typical values: 0.90 (90%), 0.95 (95%), 0.99 (99%).

Sources: `[pypfopt/efficient_frontier/efficient_cvar.py:96-105]`, `[pypfopt/efficient_frontier/efficient_cdar.py:96-105]()`

### Returns Validation

All three classes validate historical returns via `_validate_returns()` inherited from `EfficientFrontier` at `[pypfopt/efficient_frontier/efficient_frontier.py:140-161]()`:

- Must be `pd.DataFrame` or `np.ndarray`.
- NaN values trigger a warning and are automatically dropped.
- Number of columns must match `expected_returns` length.

Sources: `[pypfopt/efficient_frontier/efficient_frontier.py:140-161]`, `[tests/test_efficient_semivariance.py:68-104]()`

### Common Errors

```python
# Error: NaN in returns
EfficientSemivariance(mu, returns_with_nan)  # UserWarning, then auto-drops NaNs

# Error: Beta out of range
EfficientCVaR(mu, returns, beta=1.0)  # ValueError: beta must be between 0 and 1

# Error: Target return too high
cv = EfficientCVaR(mu, returns)
cv.efficient_return(target_return=1.0)  # OptimizationError: infeasible

# Error: Returns mismatch
EfficientCVaR(mu, returns.iloc[:, :-1])  # ValueError: columns don't match
```

Sources: `[tests/test_efficient_semivariance.py:68-104]`, `[tests/test_efficient_cvar.py:404-444]`, `[tests/test_efficient_cdar.py:402-439]()`

## Solver Considerations

All three classes use CVXPY for convex optimization and support multiple solvers. The default solver depends on what's installed:

### Solver Compatibility

```mermaid
graph TB
    subgraph "Recommended Solvers"
        OSQP["OSQP default, fast"]
        ECOS["ECOS accurate"]
        SCS["SCS scalable"]
    end
    
    subgraph "Problem Characteristics"
        Semi["EfficientSemivariance QP with linear constraints"]
        CVaR["EfficientCVaR LP with auxiliary variables"]
        CDaR["EfficientCDaR LP with recurrence constraints"]
    end
    
    OSQP --> Semi
    ECOS --> Semi
    ECOS --> CVaR
    ECOS --> CDaR
    SCS --> CVaR
    SCS --> CDaR
```

### Specifying a Solver

```python
# Use ECOS solver
es = EfficientSemivariance(mu, returns, solver="ECOS")

# Or after initialization (changes for that solve only)
cv = EfficientCVaR(mu, returns)
cv.min_cvar()  # Uses default solver

# Solver options
cv = EfficientCVaR(mu, returns, solver="ECOS", solver_options={"max_iters": 1000})
```

Sources: `[tests/test_efficient_semivariance.py:184-212]`, `[tests/test_efficient_cvar.py:160-175]()`

### Performance Notes

- **OSQP**: Fast, well-suited for `EfficientSemivariance`.
- **ECOS**: More accurate for `EfficientCVaR` and `EfficientCDaR`.
- **SCS**: Can handle larger problems but may be less accurate.
- Parametrization (using `cp.Parameter`) significantly speeds up repeated optimizations.

Sources: `[tests/test_efficient_semivariance.py:184-212]`, `[tests/test_efficient_cvar.py:160-175]`, `[tests/test_efficient_cdar.py:155-171]()`

## Testing and Verification

The test suite validates each alternative risk measure by comparing the optimized result with historical calculations:

### Semivariance Verification

Test at `[tests/test_efficient_semivariance.py:530-554]()`:
1. Optimize using `EfficientSemivariance`.
2. Calculate actual semideviation from historical portfolio returns.
3. Compare with heuristic approach using pairwise semicovariance matrix.
4. Verify that true optimization achieves lower semideviation.

Sources: `[tests/test_efficient_semivariance.py:530-554]()`

### CVaR Verification

Test at `[tests/test_efficient_cvar.py:31-36]()`:
1. Optimize using `EfficientCVaR` with beta=0.95.
2. Calculate CVaR from historical portfolio returns:
   - Find VaR = quantile(returns, 1-beta)
   - Calculate CVaR = -mean(returns[returns < VaR])
3. Verify optimization matches historical CVaR (within tolerance).

Sources: `[tests/test_efficient_cvar.py:31-36]()`

### CDaR Verification

Test at `[tests/test_efficient_cdar.py:28-36]()`:
1. Optimize using `EfficientCDaR` with beta=0.95.
2. Calculate drawdowns from cumulative portfolio returns.
3. Find DaR and CDaR from drawdown distribution.
4. Verify optimization matches historical CDaR (within tolerance).

Sources: `[tests/test_efficient_cdar.py:28-36]()`

### Frequency Handling

All three classes are tested with different data frequencies:
- Daily returns (frequency=252): `[tests/test_efficient_semivariance.py:16-36]()`
- Weekly returns (frequency=52): `[tests/test_efficient_semivariance.py:106-118]()`
- Monthly returns (frequency=12): `[tests/test_efficient_semivariance.py:121-134]()`

Sources: `[tests/test_efficient_semivariance.py:106-134]`, `[tests/test_efficient_cvar.py:71-114]`, `[tests/test_efficient_cdar.py:60-109]()`

---

# Page: Black-Litterman Model

# Black-Litterman Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbook/4-Black-Litterman-Allocation.ipynb](cookbook/4-Black-Litterman-Allocation.ipynb)
- [docs/BlackLitterman.rst](docs/BlackLitterman.rst)
- [pypfopt/black_litterman.py](pypfopt/black_litterman.py)
- [tests/test_black_litterman.py](tests/test_black_litterman.py)

</details>



## Purpose and Scope

The Black-Litterman Model provides a Bayesian framework for incorporating investor views into portfolio optimization. This page documents the `BlackLittermanModel` class [pypfopt/black_litterman.py:100-551]() and associated utility functions defined in the `black_litterman` module [pypfopt/black_litterman.py:1-8](). The model combines a prior estimate of expected returns with user-specified views to produce posterior estimates of returns and covariance, which can then be used with optimizers such as `EfficientFrontier`.

For general portfolio optimization without views, see [EfficientFrontier](#3.1). For expected returns estimation without Bayesian views, see [Expected Returns](#2.1).

Sources: [pypfopt/black_litterman.py:1-100](), [docs/BlackLitterman.rst:1-17]()

---

## Conceptual Overview

The Black-Litterman model treats expected returns as uncertain quantities to be estimated, rather than fixed inputs. It combines two sources of information:

1. **Prior estimates** ($\Pi$) - baseline return expectations (e.g., market-implied returns)
2. **User views** ($Q$) - subjective beliefs about asset performance

The model produces **posterior estimates** that represent a weighted average between the prior and views, where the weighting depends on the uncertainty in each.

### Black-Litterman Mathematical Integration

```mermaid
graph "Natural-Language-to-Code-Mapping"
    subgraph "NaturalLanguageSpace"
        PI_NAT["Prior Expected Returns"]
        Q_NAT["Investor Views"]
        P_NAT["Picking Matrix"]
        OMEGA_NAT["View Uncertainty Matrix"]
        SIGMA_NAT["Asset Return Covariance"]
        TAU_NAT["Weight Scaling Factor"]
    end
    
    subgraph "CodeEntitySpace"
        BL_CLASS["BlackLittermanModel.__init__()<br/>pypfopt/black_litterman.py"]
        BL_RETURNS["BlackLittermanModel.bl_returns()<br/>pypfopt/black_litterman.py"]
        BL_COV["BlackLittermanModel.bl_cov()<br/>pypfopt/black_litterman.py"]
    end
    
    PI_NAT -->|"pi parameter"| BL_CLASS
    Q_NAT -->|"Q / absolute_views"| BL_CLASS
    P_NAT -->|"P parameter"| BL_CLASS
    OMEGA_NAT -->|"omega parameter"| BL_CLASS
    SIGMA_NAT -->|"cov_matrix parameter"| BL_CLASS
    TAU_NAT -->|"tau parameter"| BL_CLASS
    
    BL_CLASS --> BL_RETURNS
    BL_CLASS --> BL_COV
```

**Mathematical formulation:**

Posterior returns:
$$E(R) = [(\tau \Sigma)^{-1} + P^T \Omega^{-1} P]^{-1}[(\tau \Sigma)^{-1} \Pi + P^T \Omega^{-1} Q]$$

Posterior covariance:
$$\hat{\Sigma} = \Sigma + [(\tau \Sigma)^{-1} + P^T \Omega^{-1} P]^{-1}$$

Sources: [docs/BlackLitterman.rst:19-44](), [pypfopt/black_litterman.py:100-185]()

---

## Architecture and Class Relationships

The `BlackLittermanModel` class [pypfopt/black_litterman.py:100]() inherits from `BaseOptimizer` [pypfopt/base.py](), making it compatible with PyPortfolioOpt's standard API for weight cleaning, performance calculation, and file output.

```mermaid
graph "Optimizer-Architecture-Map"
    subgraph "Base Classes"
        BaseOptimizer["BaseOptimizer<br/>pypfopt/base.py<br/>• portfolio_performance()<br/>• clean_weights()<br/>• save_weights_to_file()"]
    end
    
    subgraph "Black-Litterman Module"
        BlackLittermanModel["BlackLittermanModel<br/>pypfopt/black_litterman.py<br/>• bl_returns()<br/>• bl_cov()<br/>• bl_weights()<br/>• _parse_views()<br/>• default_omega()<br/>• idzorek_method()"]
        
        Utils["Utility Functions<br/>• market_implied_prior_returns()<br/>• market_implied_risk_aversion()"]
    end
    
    subgraph "Downstream Optimization"
        EfficientFrontier["EfficientFrontier<br/>pypfopt/efficient_frontier.py<br/>• max_sharpe()<br/>• min_volatility()"]
    end
    
    BaseOptimizer --> BlackLittermanModel
    Utils -.->|"feeds inputs into"| BlackLittermanModel
    BlackLittermanModel -.->|"posterior_rets & posterior_cov"| EfficientFrontier
```

Unlike typical optimizers, `BlackLittermanModel` is primarily a preprocessing tool that generates improved estimates of expected returns and covariance. These outputs are then fed into standard optimizers like `EfficientFrontier`.

Sources: [pypfopt/black_litterman.py:100-139](), [docs/BlackLitterman.rst:45-54]()

---

## Initialization and Input Parameters

The `BlackLittermanModel` constructor [pypfopt/black_litterman.py:141-216]() accepts multiple parameters with flexible formats:

### Required Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `cov_matrix` | `pd.DataFrame` or `np.ndarray` | $N \times N$ covariance matrix of asset returns |

### View Specification Parameters

Must provide **either**:
- `absolute_views` (`dict` or `pd.Series`) - simplified view input, OR
- Both `Q` (views vector) AND `P` (picking matrix)

| Parameter | Type | Description |
|-----------|------|-------------|
| `absolute_views` | `dict` or `pd.Series` | Simplified view specification (e.g., `{"AAPL": 0.20}`) |
| `Q` | `np.ndarray` or `pd.DataFrame` | $K \times 1$ views vector |
| `P` | `np.ndarray` or `pd.DataFrame` | $K \times N$ picking matrix mapping views to assets |

### Optional Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `pi` | `np.ndarray`, `pd.Series`, `"market"`, `"equal"` | `None` | Prior return estimates |
| `omega` | `np.ndarray`, `pd.DataFrame`, `"default"`, `"idzorek"` | `"default"` | $K \times K$ view uncertainty matrix |
| `view_confidences` | `np.ndarray`, `pd.Series`, `list` | `None` | Required if `omega="idzorek"` |
| `tau` | `float` | `0.05` | Weight-on-views scalar ($0 < \tau < 1$) |
| `risk_aversion` | `float` | `1` | Risk aversion parameter ($\delta > 0$) |
| `market_caps` | `dict` or `pd.Series` | - | Required if `pi="market"` |
| `risk_free_rate` | `float` | `0.0` | Risk-free rate for calculations |

Sources: [pypfopt/black_litterman.py:141-187](), [tests/test_black_litterman.py:14-61]()

---

## View Specification

### Absolute Views

Absolute views are statements about individual asset returns (e.g., "AAPL will return 20%"). PyPortfolioOpt provides a convenient interface via the `absolute_views` parameter, processed internally by `_parse_views()` [pypfopt/black_litterman.py:224-253]().

```python
viewdict = {
    "AAPL": 0.20,
    "BBY": -0.30,
    "SBUX": -0.20,
    "T": 0.131321
}
bl = BlackLittermanModel(cov_matrix, absolute_views=viewdict)
```

Sources: [pypfopt/black_litterman.py:224-253](), [tests/test_black_litterman.py:63-87]()

### Relative Views

Relative views express relationships between assets (e.g., "GOOG will outperform FB by 10%"). These must be specified manually using $Q$ and $P$ matrices:

```python
Q = np.array([0.10, 0.15, -0.20]).reshape(-1, 1)

# Universe order: [SBUX, GOOG, FB, AAPL, BAC, JPM, T, GE, MSFT, XOM]
P = np.array([
    [0, 1, -1, 0, 0, 0, 0, 0, 0, 0],           # GOOG - FB
    [0, 0, 0, 0, 0.5, 0.5, -0.5, -0.5, 0, 0], # (BAC+JPM)/2 - (T+GE)/2
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0]            # SBUX (absolute)
])

bl = BlackLittermanModel(cov_matrix, Q=Q, P=P)
```

Sources: [docs/BlackLitterman.rst:116-162](), [tests/test_black_litterman.py:208-229]()

---

## Prior Estimation

The prior ($\Pi$) represents baseline return expectations before incorporating views. PyPortfolioOpt supports market-implied, equal-weighted, and custom priors.

```python
from pypfopt import black_litterman, risk_models

delta = black_litterman.market_implied_risk_aversion(market_prices)
prior = black_litterman.market_implied_prior_returns(market_caps, delta, cov_matrix)
bl = BlackLittermanModel(cov_matrix, pi=prior, absolute_views=viewdict)
```

Sources: [pypfopt/black_litterman.py:19-98](), [docs/BlackLitterman.rst:60-111]()

---

## Uncertainty Matrix (Omega)

The uncertainty matrix $\Omega$ is a $K \times K$ diagonal matrix representing the variance/confidence in each view. It can be computed via default proportional variance, Idzorek's method (`omega="idzorek"` with `view_confidences`), or custom input matrices [pypfopt/black_litterman.py:309-415]().

Sources: [pypfopt/black_litterman.py:309-415](), [tests/test_black_litterman.py:122-134]()

---

## Output Methods and Integration with EfficientFrontier

The Black-Litterman model computes posterior estimates via `bl_returns()` [pypfopt/black_litterman.py:417-443](), `bl_cov()` [pypfopt/black_litterman.py:445-472](), and `bl_weights()` [pypfopt/black_litterman.py:474-510](). These outputs seamlessly feed into `EfficientFrontier`.

```python
from pypfopt import BlackLittermanModel, EfficientFrontier, risk_models

S = risk_models.sample_cov(prices)
viewdict = {"AAPL": 0.20, "BBY": -0.30}

bl = BlackLittermanModel(S, pi="equal", absolute_views=viewdict)
posterior_rets = bl.bl_returns()

ef = EfficientFrontier(posterior_rets, S)
weights = ef.max_sharpe()
performance = ef.portfolio_performance()
```

Sources: [pypfopt/black_litterman.py:417-516](), [README.md:329-371]()

---

# Page: Hierarchical Risk Parity

# Hierarchical Risk Parity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbook/5-Hierarchical-Risk-Parity.ipynb](cookbook/5-Hierarchical-Risk-Parity.ipynb)
- [pypfopt/hierarchical_portfolio.py](pypfopt/hierarchical_portfolio.py)
- [tests/test_hrp.py](tests/test_hrp.py)

</details>



## Purpose and Scope

This page documents the Hierarchical Risk Parity (HRP) optimization method implemented in the `HRPOpt` class (`pypfopt/hierarchical_portfolio.py`). HRP is a clustering-based portfolio allocation approach that differs fundamentally from mean-variance optimization by not requiring expected returns and using hierarchical clustering to identify diversification opportunities.

For traditional mean-variance optimization, see [EfficientFrontier](#3.1). For alternative risk measures like CVaR and drawdown, see [Alternative Risk Measures](#3.2). For the base optimizer interface that `HRPOpt` implements, see [Base Classes](#5.1).

Sources: [pypfopt/hierarchical_portfolio.py:1-14](), [README.md:6](), [README.md:377-382]()

---

## Overview

Hierarchical Risk Parity represents a fundamentally different philosophy from traditional mean-variance optimization. Instead of maximizing the Sharpe ratio or minimizing variance subject to a target return, HRP:

1. **Uses clustering** to group similar assets based on their correlation structure
2. **Does not require expected returns** as input (only covariance or returns data)
3. **Allocates capital hierarchically** by recursively bisecting the dendrogram and allocating between clusters based on inverse variance weighting
4. **Reduces concentration risk** by ensuring diversification across uncorrelated asset groups

The algorithm was developed by Marcos Lopez de Prado (2016) and has shown improved out-of-sample performance compared to traditional mean-variance methods, particularly during regime changes when correlations break down.

Sources: [pypfopt/hierarchical_portfolio.py:1-13](), [README.md:377-382]()

---

## System Architecture

```mermaid
graph TB
    subgraph "Input Data"
        PRICES["Historical Prices<br/>pd.DataFrame"]
        RETURNS["Asset Returns<br/>pd.DataFrame"]
        COV["Covariance Matrix<br/>pd.DataFrame"]
    end
    
    subgraph "HRPOpt Class"
        INIT["HRPOpt.__init__<br/>pypfopt/hierarchical_portfolio.py:54"]
        OPT["HRPOpt.optimize<br/>pypfopt/hierarchical_portfolio.py:164"]
        PERF["BaseOptimizer.portfolio_performance<br/>pypfopt/base.py"]
    end
    
    subgraph "Internal Methods"
        CORR["Correlation Matrix<br/>Calculation"]
        DIST["Distance Matrix<br/>sqrt((1-corr)/2)"]
        LINK["scipy.cluster.hierarchy.linkage<br/>pypfopt/hierarchical_portfolio.py:195"]
        QUASI["HRPOpt._get_quasi_diag<br/>pypfopt/hierarchical_portfolio.py:108"]
        ALLOC["HRPOpt._raw_hrp_allocation<br/>pypfopt/hierarchical_portfolio.py:125"]
    end
    
    subgraph "Outputs"
        WEIGHTS["weights<br/>OrderedDict"]
        CLUSTERS["clusters<br/>linkage matrix"]
        DEND["plot_dendrogram<br/>pypfopt/plotting.py"]
    end
    
    PRICES --> RETURNS
    RETURNS --> INIT
    COV --> INIT
    
    INIT --> OPT
    
    OPT --> CORR
    CORR --> DIST
    DIST --> LINK
    LINK --> QUASI
    LINK --> CLUSTERS
    QUASI --> ALLOC
    ALLOC --> WEIGHTS
    
    WEIGHTS --> PERF
    COV --> PERF
    
    CLUSTERS --> DEND
```

**Diagram: HRP Data Flow and Processing Pipeline**

This diagram shows how HRP processes input data through scipy's hierarchical clustering to produce portfolio weights without requiring expected returns, linking natural language concepts directly to code entities such as `HRPOpt.__init__`, `HRPOpt.optimize`, and `HRPOpt._raw_hrp_allocation`.

Sources: [pypfopt/hierarchical_portfolio.py:54-82](), [pypfopt/hierarchical_portfolio.py:164-201]()

---

## HRPOpt Class Interface

The `HRPOpt` class inherits from `BaseOptimizer` and provides a minimal API focused on the HRP algorithm.

### Constructor

```python
HRPOpt(returns=None, cov_matrix=None)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `returns` | `pd.DataFrame` | Historical returns for each asset (rows = dates, columns = tickers) |
| `cov_matrix` | `pd.DataFrame` | Covariance matrix of asset returns |

**Note:** Exactly one of `returns` or `cov_matrix` must be provided. If `returns` is provided, the correlation and covariance are computed internally. If only `cov_matrix` is available, correlations are derived using `risk_models.cov_to_corr()`.

### Instance Variables

| Variable | Type | Description |
|----------|------|-------------|
| `returns` | `pd.DataFrame` | Stored historical returns |
| `cov_matrix` | `pd.DataFrame` | Stored covariance matrix |
| `clusters` | `np.ndarray` | Linkage matrix from scipy clustering |
| `weights` | `np.ndarray` | Optimized portfolio weights |
| `n_assets` | `int` | Number of assets (inherited) |
| `tickers` | `list` | Asset identifiers (inherited) |

Sources: [pypfopt/hierarchical_portfolio.py:26-82]()

---

## Core Algorithm Components

```mermaid
graph LR
    subgraph "Step 1: Clustering"
        S1A["Compute Correlation<br/>returns.corr()"]
        S1B["Distance Matrix<br/>sqrt((1-corr)/2)"]
        S1C["Hierarchical Linkage<br/>sch.linkage()"]
    end
    
    subgraph "Step 2: Ordering"
        S2A["Extract Tree<br/>sch.to_tree()"]
        S2B["Pre-order Traversal<br/>HRPOpt._get_quasi_diag()"]
        S2C["Sorted Tickers<br/>ordered_tickers"]
    end
    
    subgraph "Step 3: Allocation"
        S3A["Initialize w=1<br/>for all assets"]
        S3B["Bisect Clusters<br/>recursively"]
        S3C["Compute Cluster Variance<br/>HRPOpt._get_cluster_var()"]
        S3D["Inverse Variance Weighting<br/>HRPOpt._raw_hrp_allocation()"]
        S3E["Update Weights<br/>w[cluster1] *= alpha"]
    end
    
    S1A --> S1B
    S1B --> S1C
    S1C --> S2A
    S2A --> S2B
    S2B --> S2C
    S2C --> S3A
    S3A --> S3B
    S3B --> S3C
    S3C --> S3D
    S3D --> S3E
    S3E --> S3B
```

**Diagram: HRP Algorithm Flow**

The algorithm proceeds in three phases: clustering assets by correlation, ordering them by hierarchical distance via `HRPOpt._get_quasi_diag()`, and recursively allocating weights via inverse variance (`HRPOpt._get_cluster_var()` and `HRPOpt._raw_hrp_allocation()`).

Sources: [pypfopt/hierarchical_portfolio.py:164-201]()

### Step 1: Hierarchical Clustering

The clustering phase transforms the correlation matrix into a hierarchical tree structure:

1. **Correlation to Distance**: The correlation matrix is converted to a distance matrix using the formula `distance = sqrt((1 - correlation) / 2)`. This ensures positive distances where highly correlated assets are "close" [pypfopt/hierarchical_portfolio.py:192]()

2. **Linkage Method**: Scipy's `scipy.cluster.hierarchy.linkage()` builds a hierarchical tree [pypfopt/hierarchical_portfolio.py:195](). The `linkage_method` parameter controls how cluster distances are computed:
   - `"single"`: minimum distance between points (default)
   - `"complete"`: maximum distance between points
   - `"average"`: average distance between points
   - `"ward"`: minimizes within-cluster variance

3. **Output**: A linkage matrix stored in `self.clusters` [pypfopt/hierarchical_portfolio.py:195]()

Sources: [pypfopt/hierarchical_portfolio.py:188-196]()

### Step 2: Quasi-Diagonalization

The `_get_quasi_diag()` method reorders assets so that similar assets are adjacent [pypfopt/hierarchical_portfolio.py:108-122]():

```python
@staticmethod
def _get_quasi_diag(link):
    return sch.to_tree(link, rd=False).pre_order()
```

This converts the linkage matrix to a tree structure and performs a pre-order traversal, returning asset indices sorted by hierarchical distance [pypfopt/hierarchical_portfolio.py:108-122]()

Sources: [pypfopt/hierarchical_portfolio.py:108-122](), [pypfopt/hierarchical_portfolio.py:196-197]()

### Step 3: Recursive Bisection Allocation

The core allocation logic in `_raw_hrp_allocation()` implements a top-down recursive splitting approach [pypfopt/hierarchical_portfolio.py:125-162]():

| Iteration | Action |
|-----------|--------|
| **Initialize** | Set all weights to 1.0, treat all assets as single cluster |
| **Bisect** | Split each cluster into two halves |
| **Weight** | For each pair of sub-clusters, compute their variances and allocate inversely |
| **Recurse** | Continue until all clusters contain single assets |

The variance of a cluster is computed by `_get_cluster_var()` [pypfopt/hierarchical_portfolio.py:85-105]():

```python
cov_slice = cov.loc[cluster_items, cluster_items]
weights = 1 / np.diag(cov_slice)  # Inverse variance weights
weights /= weights.sum()
return np.linalg.multi_dot((weights, cov_slice, weights))
```

This creates an inverse-variance-weighted portfolio within the cluster and returns its variance [pypfopt/hierarchical_portfolio.py:85-105]()

The allocation weight between two clusters is determined by:
```
alpha = 1 - variance_cluster1 / (variance_cluster1 + variance_cluster2)
```

Lower variance clusters receive higher weights [pypfopt/hierarchical_portfolio.py:159-161]()

Sources: [pypfopt/hierarchical_portfolio.py:125-162](), [pypfopt/hierarchical_portfolio.py:85-105]()

---

## Public Methods

### optimize()

```python
def optimize(linkage_method="single")
```

Constructs the HRP portfolio weights [pypfopt/hierarchical_portfolio.py:164-201]().

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `linkage_method` | `str` | `"single"` | Scipy linkage method: `"single"`, `"complete"`, `"average"`, `"ward"`, etc. |

**Returns:** `OrderedDict` of ticker → weight mappings

**Process:**
1. Compute or use provided correlation and covariance matrices [pypfopt/hierarchical_portfolio.py:182-187]()
2. Convert correlation to distance matrix [pypfopt/hierarchical_portfolio.py:192-193]()
3. Perform hierarchical clustering with specified linkage method via `sch.linkage()` [pypfopt/hierarchical_portfolio.py:195]()
4. Sort assets via quasi-diagonalization using `HRPOpt._get_quasi_diag()` [pypfopt/hierarchical_portfolio.py:196]()
5. Recursively allocate weights via bisection using `HRPOpt._raw_hrp_allocation()` [pypfopt/hierarchical_portfolio.py:198]()
6. Store results in `self.weights` and return [pypfopt/hierarchical_portfolio.py:200-201]()

**Raises:** `ValueError` if `linkage_method` is not recognized by scipy [pypfopt/hierarchical_portfolio.py:179-180]()

Sources: [pypfopt/hierarchical_portfolio.py:164-201]()

### portfolio_performance()

```python
def portfolio_performance(verbose=False, risk_free_rate=0.0, frequency=252)
```

Calculates expected return, volatility, and Sharpe ratio for the optimized portfolio (inherited from `BaseOptimizer`).

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `verbose` | `bool` | `False` | Whether to print performance metrics |
| `risk_free_rate` | `float` | `0.0` | Risk-free rate for Sharpe calculation |
| `frequency` | `int` | `252` | Number of periods per year (252 for daily returns) |

**Returns:** `(float, float, float)` tuple of (expected_return, volatility, sharpe_ratio)

**Note:** If the `HRPOpt` was initialized with only a covariance matrix (no returns), expected return will be `None` and only volatility can be computed.

Sources: [pypfopt/base.py](), [tests/test_hrp.py:55-63]()

---

## Usage Example

```python
import pandas as pd
from pypfopt import HRPOpt
from pypfopt.plotting import plot_dendrogram

# Load historical price data
df = pd.read_csv("stock_prices.csv", parse_dates=True, index_col="date")
returns = df.pct_change().dropna()

# Initialize HRP optimizer
hrp = HRPOpt(returns)

# Optimize using single linkage (default)
weights = hrp.optimize()

# Alternative: use ward linkage for better cluster separation
weights = hrp.optimize(linkage_method="ward")

# View results
print(weights)

# Calculate performance
exp_return, volatility, sharpe = hrp.portfolio_performance(verbose=True)

# Visualize the hierarchical clustering
plot_dendrogram(hrp)
```

**Alternative: Using Covariance Matrix Only**

```python
from pypfopt import risk_models, HRPOpt

# Calculate covariance matrix
S = risk_models.sample_cov(df)

# Initialize with covariance only
hrp = HRPOpt(cov_matrix=S)
weights = hrp.optimize(linkage_method="average")

# Performance calculation (returns will be None)
exp_return, volatility, sharpe = hrp.portfolio_performance(verbose=True)
```

Sources: [pypfopt/hierarchical_portfolio.py:54-82](), [pypfopt/hierarchical_portfolio.py:164-201]()

---

## Integration with PyPortfolioOpt Ecosystem

```mermaid
graph TB
    subgraph "Preprocessing"
        PRICES["Price Data<br/>pd.DataFrame"]
        RETURNS["returns<br/>df.pct_change()"]
        COV["risk_models<br/>sample_cov/exp_cov"]
    end
    
    subgraph "HRPOpt Optimization"
        HRP["HRPOpt<br/>optimize()"]
    end
    
    subgraph "Post-Processing"
        CLEAN["BaseOptimizer.clean_weights<br/>pypfopt/base.py"]
        DA["DiscreteAllocation<br/>pypfopt/discrete_allocation.py"]
        PERF["portfolio_performance<br/>pypfopt/base.py"]
    end
    
    subgraph "Visualization"
        DEND["plot_dendrogram<br/>pypfopt/plotting.py"]
        WEIGHTS["plot_weights<br/>pypfopt/plotting.py"]
    end
    
    PRICES --> RETURNS
    PRICES --> COV
    
    RETURNS --> HRP
    COV --> HRP
    
    HRP --> CLEAN
    CLEAN --> DA
    CLEAN --> PERF
    
    HRP --> DEND
    CLEAN --> WEIGHTS
```

**Diagram: HRP Integration Points**

Sources: [README.md:141-164](), [pypfopt/hierarchical_portfolio.py:1-13]()

### Differences from Other Optimizers

| Feature | HRPOpt | EfficientFrontier | CLA |
|---------|--------|-------------------|-----|
| **Expected Returns** | Not required | Required | Required |
| **Covariance Matrix** | Required (or returns) | Required | Required |
| **Optimization Engine** | Scipy clustering | cvxpy convex optimization | Critical line algorithm |
| **Constraints** | None supported | Extensive (weight bounds, sectors, etc.) | Weight bounds only |
| **Multiple Objectives** | Single: HRP | Multiple (max_sharpe, min_vol, etc.) | Multiple |
| **Dendrogram Visualization** | Yes | No | No |

**Key Distinction:** HRP does not solve a constrained optimization problem. It deterministically computes weights based on the hierarchical clustering structure. Therefore, methods like `add_constraint()` or `add_objective()` are not applicable.

Sources: [pypfopt/hierarchical_portfolio.py:1-13](), [pypfopt/efficient_frontier.py](), [pypfopt/cla.py:1-5]()

### BaseOptimizer Inheritance

`HRPOpt` inherits from `BaseOptimizer` [pypfopt/hierarchical_portfolio.py:26](), providing:

- `clean_weights(cutoff=1e-4, rounding=5)` — Round weights and remove negligible values
- `save_weights_to_file(filename)` — Export weights to CSV, JSON, or TXT
- `set_weights(weights_dict)` — Manually set weights from dictionary
- `_make_output_weights()` — Convert numpy weights to OrderedDict

These methods are documented in [Base Classes](#5.1).

Sources: [pypfopt/hierarchical_portfolio.py:26](), [pypfopt/base.py]()

---

## Dendrogram Visualization

The hierarchical clustering structure can be visualized using the `plot_dendrogram()` function from the `plotting` module:

```python
from pypfopt import HRPOpt
from pypfopt.plotting import plot_dendrogram

hrp = HRPOpt(returns)
hrp.optimize()

# Create dendrogram plot
fig = plot_dendrogram(hrp)
fig.savefig("dendrogram.png")
```

The dendrogram shows:
- **Leaf nodes**: Individual assets (tickers)
- **Branch heights**: Distance between clusters (correlation-based)
- **Tree structure**: How assets are grouped hierarchically

This visualization helps interpret which assets the algorithm considers similar and how the portfolio diversification is structured.

Sources: [README.md:379](), [pypfopt/hierarchical_portfolio.py:42]()

---

## Linkage Methods

The `linkage_method` parameter controls how cluster distances are computed during hierarchical clustering [pypfopt/hierarchical_portfolio.py:164-201](). Valid scipy linkage methods include:

| Method | Description | Use Case |
|--------|-------------|----------|
| `"single"` | Minimum distance between cluster points | Default; creates elongated clusters |
| `"complete"` | Maximum distance between cluster points | Creates compact, spherical clusters |
| `"average"` | Average distance between all pairs | Balanced approach |
| `"ward"` | Minimizes within-cluster variance | Often produces best results for portfolio allocation |
| `"centroid"` | Distance between cluster centroids | Geometric interpretation |
| `"median"` | Weighted median distance | Robust to outliers |
| `"weighted"` | Weighted average distance | Alternative to average |

**Recommendation:** For portfolio optimization, `"ward"` often provides the most meaningful asset groupings because it directly minimizes variance within clusters.

Sources: [pypfopt/hierarchical_portfolio.py:164-201](), [scipy documentation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.cluster.hierarchy.linkage.html)

---

## Implementation Details

### Distance Matrix Calculation

The conversion from correlation to distance uses the formula [pypfopt/hierarchical_portfolio.py:192]():

```python
matrix = np.sqrt(np.clip((1.0 - corr) / 2.0, a_min=0.0, a_max=1.0))
```

The clipping ensures numerical stability by handling negative values that can arise from floating-point errors [pypfopt/hierarchical_portfolio.py:192]()

The `ssd.squareform()` function converts the matrix to condensed form required by scipy's linkage function, with `checks=False` for performance [pypfopt/hierarchical_portfolio.py:193]()

### Cluster Variance Calculation

Within `HRPOpt._get_cluster_var()`, the cluster variance is computed as [pypfopt/hierarchical_portfolio.py:85-105]():

1. Extract covariance submatrix for cluster assets [pypfopt/hierarchical_portfolio.py:102]()
2. Compute inverse variance weights: `weights = 1 / np.diag(cov_slice)` [pypfopt/hierarchical_portfolio.py:103]()
3. Normalize weights to sum to 1 [pypfopt/hierarchical_portfolio.py:104]()
4. Return portfolio variance via `np.linalg.multi_dot` [pypfopt/hierarchical_portfolio.py:105]()

This creates a minimum-variance portfolio within each cluster [pypfopt/hierarchical_portfolio.py:85-105]()

### Recursive Bisection Logic

The while loop in `HRPOpt._raw_hrp_allocation()` [pypfopt/hierarchical_portfolio.py:125-162]() implements a breadth-first traversal of the hierarchical tree:

1. Start with all assets in one cluster (weight = 1.0) [pypfopt/hierarchical_portfolio.py:142-143]()
2. Split each cluster at its midpoint into two sub-clusters [pypfopt/hierarchical_portfolio.py:145-151]()
3. Compute variance for each sub-cluster via `HRPOpt._get_cluster_var()` [pypfopt/hierarchical_portfolio.py:157-158]()
4. Allocate weight between sub-clusters inversely to variance [pypfopt/hierarchical_portfolio.py:159-161]()
5. Repeat until all clusters are single assets [pypfopt/hierarchical_portfolio.py:145]()

This ensures that the final weights reflect the entire hierarchical structure, not just immediate neighbors.

Sources: [pypfopt/hierarchical_portfolio.py:125-162](), [pypfopt/hierarchical_portfolio.py:85-105](), [pypfopt/hierarchical_portfolio.py:188-193]()

---

## Limitations and Considerations

### No Constraint Support

Unlike `EfficientFrontier`, `HRPOpt` does not support:
- Weight bounds (other than implicit [0, 1] from algorithm)
- Sector constraints
- Custom objectives
- Market neutrality
- Short positions

The HRP algorithm is deterministic based on the clustering structure and does not involve constrained optimization.

### Expected Returns Not Used

HRP allocates based solely on covariance/correlation structure. If you have high-quality expected return forecasts, `EfficientFrontier` or `BlackLittermanModel` may be more appropriate [EfficientFrontier](#3.1) and [Black-Litterman Model](#3.3).

### Sensitivity to Linkage Method

The choice of `linkage_method` can significantly impact results. It is recommended to:
1. Test multiple linkage methods (`"single"`, `"ward"`, `"average"`)
2. Visualize dendrograms to assess cluster quality
3. Backtest performance with different methods

### Frequency Parameter

When calling `portfolio_performance()`, ensure the `frequency` parameter matches your data:
- Daily returns: `frequency=252`
- Weekly returns: `frequency=52`
- Monthly returns: `frequency=12`

Incorrect frequency will produce incorrect annualized metrics [pypfopt/base.py]()

Sources: [pypfopt/hierarchical_portfolio.py:164-201](), [pypfopt/base.py]()

---

## Theoretical Background

Hierarchical Risk Parity was developed by Marcos Lopez de Prado as a response to the instability of mean-variance optimization. Key advantages:

1. **Robustness**: Does not require expected return estimates, which are notoriously difficult to forecast accurately
2. **Stability**: Small changes in input data produce small changes in output weights (unlike mean-variance, which can be highly sensitive)
3. **Diversification**: Explicitly structures portfolio based on correlation hierarchy, ensuring diversification across uncorrelated asset groups
4. **Out-of-sample performance**: Empirical studies show HRP often outperforms mean-variance optimization in out-of-sample tests

The algorithm is based on graph theory and machine learning clustering techniques rather than classical portfolio optimization theory.

Sources: [pypfopt/hierarchical_portfolio.py:1-13](), [README.md:377-382]()

---

## Related Components

- **[Expected Returns](#2.1)**: Not required for HRP, but can be used with other optimizers
- **[Risk Models](#2.2)**: Provides covariance matrix estimation methods for HRP input
- **[EfficientFrontier](#3.1)**: Alternative mean-variance optimizer requiring expected returns
- **[Black-Litterman Model](#3.3)**: Bayesian approach to incorporating views (can be used with EfficientFrontier after HRP)
- **[Discrete Allocation](#4.1)**: Converts HRP continuous weights to integer share counts
- **[Plotting and Visualization](#4.2)**: Provides `plot_dendrogram()` for visualizing HRP clustering

Sources: [pypfopt/hierarchical_portfolio.py:1-238](), [README.md:1-453]()

---

# Page: Critical Line Algorithm

# Critical Line Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/OtherOptimizers.rst](docs/OtherOptimizers.rst)
- [pypfopt/base/__init__.py](pypfopt/base/__init__.py)
- [pypfopt/base/_base_optimizer.py](pypfopt/base/_base_optimizer.py)
- [pypfopt/cla.py](pypfopt/cla.py)
- [tests/test_cla.py](tests/test_cla.py)
- [tests/utilities_for_tests.py](tests/utilities_for_tests.py)

</details>



The Critical Line Algorithm (CLA) class (`pypfopt.cla.CLA`) implements Markowitz's original quadratic programming algorithm for mean-variance portfolio optimization, following the formulation by Marcos López de Prado and David Bailey [pypfopt/cla.py:1-4](), [docs/OtherOptimizers.rst:120](). Unlike modern convex optimization solvers (such as those used in `EfficientFrontier`), CLA analytically traces turning points along the efficient frontier via iterative lambda adjustments [docs/OtherOptimizers.rst:59-62]().

Sources: `pypfopt/cla.py:1-5](), [docs/OtherOptimizers.rst:56-62`

## Class Structure and Hierarchy

The `CLA` class inherits directly from `BaseOptimizer` defined in `pypfopt/base/_base_optimizer.py`, granting access to pre- and post-processing methods such as `clean_weights()` and `save_weights_to_file()` [pypfopt/cla.py:10](), [docs/OtherOptimizers.rst:13-16](). It does not inherit from `BaseConvexOptimizer` since it bypasses `cvxpy` [docs/OtherOptimizers.rst:96-100]().

```mermaid
graph TB
    BaseOptimizer["BaseOptimizer<br/>pypfopt/base/_base_optimizer.py<br/>• set_weights()<br/>• clean_weights()<br/>• save_weights_to_file()"]
    
    CLA["CLA<br/>pypfopt/cla.py<br/>• max_sharpe()<br/>• min_volatility()<br/>• efficient_frontier()<br/>• _solve()"]
    
    BaseOptimizer --> CLA
    
    style CLA fill:none
    style BaseOptimizer fill:none
```
**Diagram 1: CLA Inheritance and Code Mapping**

Sources: `pypfopt/cla.py:10-13](), [pypfopt/base/_base_optimizer.py:30-43`

## Initialization and Configuration

The `CLA` constructor accepts expected returns, a covariance matrix, and weight bounds [pypfopt/cla.py:50-61]().

```python
CLA(expected_returns, cov_matrix, weight_bounds=(0, 1))
```

- `expected_returns`: `pd.Series`, `list`, or `np.ndarray` of expected returns per asset [pypfopt/cla.py:54-56]().
- `cov_matrix`: `pd.DataFrame` or `np.ndarray` of asset covariances [pypfopt/cla.py:57-58]().
- `weight_bounds`: Tuple `(float, float)` or per-asset bounds list/array [pypfopt/cla.py:59-61](). Must be set to `(-1, 1)` for shorting portfolios [pypfopt/cla.py:61]().

Sources: `pypfopt/cla.py:50-105`

## Instance Variables

The `CLA` class maintains input and state variables during execution [pypfopt/cla.py:15-38]():

- `mean`: Expected returns reshaped as a column vector `(n_assets, 1)` [pypfopt/cla.py:71]()
- `expected_returns`: 1D array of expected returns [pypfopt/cla.py:74]()
- `cov_matrix`: Covariance matrix array [pypfopt/cla.py:75]()
- `lB`, `uB`: Lower and upper bounds vectors [pypfopt/cla.py:81-91]()
- `w`: List of weight vectors `np.ndarray` computed at each turning point [pypfopt/cla.py:93]()
- `ls`: List of lambda values (`float`) at each turning point [pypfopt/cla.py:94]()
- `g`: List of gamma values (`float`) [pypfopt/cla.py:95]()
- `f`: List of free weight index collections [pypfopt/cla.py:96]()
- `frontier_values`: Cached tuple `(mu, sigma, weights)` [pypfopt/cla.py:98]()

Sources: `pypfopt/cla.py:13-105`

## Public Methods

- `max_sharpe()`: Optimizes for the maximum Sharpe ratio (tangency portfolio) using golden section search over turning point intervals [pypfopt/cla.py:41-41](), [pypfopt/cla.py:400-422]().
- `min_volatility()`: Identifies the turning point with the absolute minimum volatility [pypfopt/cla.py:42-42](), [pypfopt/cla.py:424-441]().
- `efficient_frontier(points=100)`: Traces and interpolates the entire efficient frontier, returning `(mu_list, sigma_list, weights_list)` [pypfopt/cla.py:43-43](), [pypfopt/cla.py:443-481]().
- `portfolio_performance(verbose=False, risk_free_rate=0.0)`: Calculates expected return, volatility, and Sharpe ratio [pypfopt/cla.py:44-45](), [pypfopt/cla.py:487-515]().
- `clean_weights(cutoff=1e-4, rounding=5)`: Inherited from `BaseOptimizer` to filter small weights and round decimals [pypfopt/cla.py:46-46](), [pypfopt/base/_base_optimizer.py:88-115]().

Sources: `pypfopt/cla.py:39-48](), [pypfopt/cla.py:400-515`

## Critical Line Algorithm Execution Flow

```mermaid
graph TD
    Start["CLA.max_sharpe() / min_volatility() / efficient_frontier()"]
    CheckSolved{"len(self.w) == 0?"}
    Solve["CLA._solve()"]
    InitAlgo["CLA._init_algo()"]
    Loop["Iterate turning points"]
    CompLambda["CLA._compute_lambda()"]
    CompWeights["CLA._compute_w()"]
    Store["Store turning point in self.w, self.ls"]
    CheckLambda{"Lambda == 0?"}
    Purge["CLA._purge_num_err() & CLA._purge_excess()"]
    Post["Method-specific evaluation"]
    
    Start --> CheckSolved
    CheckSolved -->|Yes| Solve
    CheckSolved -->|No| Post
    Solve --> InitAlgo
    InitAlgo --> Loop
    Loop --> CompLambda
    CompLambda --> CompWeights
    CompWeights --> Store
    Store --> CheckLambda
    CheckLambda -->|No| Loop
    CheckLambda -->|Yes| Purge
    Purge --> Post
    
    style Start fill:none
    style Solve fill:none
    style Purge fill:none
```
**Diagram 2: Execution Flow across `pypfopt/cla.py` Methods**

Sources: `pypfopt/cla.py:330-398](), [pypfopt/cla.py:400-481`

## Core Algorithm Implementation

### Initialization: `_init_algo()`
`_init_algo()` sorts assets by expected returns, sets weights to lower bounds, and populates upper bounds starting from the highest return asset until weight sums equal 1 [pypfopt/cla.py:123-138]().

Sources: `pypfopt/cla.py:123-138`

### Lambda and Weight Computation: `_compute_lambda()` & `_compute_w()`
`_compute_lambda()` calculates the next transition Lagrange multiplier (`lambda`) where an asset hits a boundary or frees up [pypfopt/cla.py:168-193](). `_compute_w()` determines the optimal weights vector at a given lambda and gamma value using the inverse of the free asset covariance matrix (`covarF_inv`) [pypfopt/cla.py:147-166]().

Sources: `pypfopt/cla.py:147-193`

### Numerical Purging and Optimization Helpers
- `_reduce_matrix()`: Uses advanced numpy indexing to slice submatrices for free and bound sets [pypfopt/cla.py:211-236]().
- `_purge_num_err()`: Removes turning points violating bounds or budget constraints beyond numerical tolerances [pypfopt/cla.py:238-261]().
- `_purge_excess()`: Eliminates dominated non-frontier turning points [pypfopt/cla.py:263-287]().
- `_golden_section()`: Executes golden section search for max Sharpe ratio [pypfopt/cla.py:289-321]().

Sources: `pypfopt/cla.py:211-328`

## Usage Examples

### Maximizing Sharpe Ratio (Long-Only and Shorting)
```python
from pypfopt import CLA, expected_returns, risk_models
import pandas as pd

df = pd.read_csv("prices.csv", parse_dates=True, index_col="date")
mu = expected_returns.mean_historical_return(df)
S = risk_models.sample_cov(df)

# Long-only max Sharpe
cla = CLA(mu, S)
weights = cla.max_sharpe()
cla.portfolio_performance(verbose=True)

# Allowing shorting
cla_short = CLA(mu, S, weight_bounds=(-1, 1))
weights_short = cla_short.max_sharpe()
```
Sources: `tests/test_cla.py:23-45](), [pypfopt/cla.py:50-104`

### Computing the Efficient Frontier
```python
mu_list, sigma_list, weights_list = cla.efficient_frontier(points=100)
```
Sources: `tests/test_cla.py:143-153](), [pypfopt/cla.py:443-481`

## Limitations
- **No Custom Objectives or Constraints**: Unlike `EfficientFrontier`, `CLA` does not support custom objectives via `add_objective()` or sector constraints [docs/OtherOptimizers.rst:59-73]().
- **`set_weights()` Not Supported**: Calling `set_weights()` raises a `NotImplementedError` because turning points must be analytically derived [tests/test_cla.py:86-90]().

Sources: `tests/test_cla.py:86-90](), [docs/OtherOptimizers.rst:59-73`

---

# Page: Post-Processing

# Post-Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Postprocessing.rst](docs/Postprocessing.rst)
- [pypfopt/discrete_allocation.py](pypfopt/discrete_allocation.py)
- [pypfopt/plotting.py](pypfopt/plotting.py)
- [tests/test_discrete_allocation.py](tests/test_discrete_allocation.py)
- [tests/test_plotting.py](tests/test_plotting.py)

</details>



## Purpose and Scope

The post-processing layer bridges the gap between theoretical optimization outputs and practical portfolio management. Optimization algorithms in PyPortfolioOpt generate continuous weights (decimal allocations summing to 1.0), which cannot be directly executed at a brokerage because stocks are traded in whole shares and asset prices vary. Furthermore, evaluating risk-return tradeoffs, tracking error, and structural properties of portfolios requires robust visualization tools.

This page provides a high-level overview of PyPortfolioOpt's post-optimization capabilities, which are divided into two main subsystems:
- Converting continuous weights into discrete share counts and handling long-short balances. For details, see [Discrete Allocation](#4.1).
- Visualizing efficient frontiers, asset weights, covariance matrices, and hierarchical clusters. For details, see [Plotting and Visualization](#4.2).

**Sources:** [pypfopt/discrete_allocation.py:42-61](), [pypfopt/plotting.py:1-10](), [docs/Postprocessing.rst:7-23]()

---

## Overview of Post-Optimization Tools

Once an optimizer such as `EfficientFrontier`, `CLA`, or `HRPOpt` computes the ideal portfolio weights, developers and portfolio managers must translate those mathematical proportions into actionable trades and visual reports. 

The `DiscreteAllocation` class in `pypfopt/discrete_allocation.py` handles the conversion of weights into integer share quantities using either greedy heuristics or integer programming `[pypfopt/discrete_allocation.py:42-61]()`. Concurrently, the `plotting` module in `pypfopt/plotting.py` offers functions like `plot_weights()` and `plot_efficient_frontier()` to render static matplotlib figures or interactive plotly dashboards `[pypfopt/plotting.py:1-10]()`.

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        EF["EfficientFrontier class<br/>pypfopt/efficient_frontier.py"]
        DA["DiscreteAllocation class<br/>pypfopt/discrete_allocation.py"]
        LP["lp_portfolio()<br/>pypfopt/discrete_allocation.py"]
        GP["greedy_portfolio()<br/>pypfopt/discrete_allocation.py"]
        PLT["plotting module<br/>pypfopt/plotting.py"]
    end

    subgraph "NaturalLanguageSpace"
        WEIGHTS["Continuous Portfolio Weights"]
        SHARE_COUNTS["Actionable Share Allocations"]
        VISUALS["Performance & Risk Visualizations"]
    end

    WEIGHTS --> DA
    EF --> WEIGHTS
    DA --> GP
    DA --> LP
    GP --> SHARE_COUNTS
    LP --> SHARE_COUNTS
    WEIGHTS --> PLT
    PLT --> VISUALS

    style DA fill:#f9f9f9,stroke:#333,stroke-width:1px
    style PLT fill:#f9f9f9,stroke:#333,stroke-width:1px
```
**Figure 1:** *Bridging optimization weight outputs to actionable execution and visual reports using core code entities.*

**Sources:** [pypfopt/discrete_allocation.py:42-61](), [pypfopt/plotting.py:1-10]()

---

## 4.1. Discrete Allocation

Continuous portfolio weights (e.g., Apple at `0.15`) dictate percentage allocations, but brokerages require whole share counts. The `DiscreteAllocation` class processes weights alongside latest asset prices (`get_latest_prices()`) to determine exact share counts while minimizing leftover cash. 

PyPortfolioOpt supports both a fast iterative `greedy_portfolio()` method and an optimal mixed-integer linear programming `lp_portfolio()` method powered by `cvxpy` `[pypfopt/discrete_allocation.py:42-61]()`. For portfolios containing short positions, `DiscreteAllocation` automatically decomposes the portfolio into long and short sub-portfolios based on a configurable `short_ratio` `[pypfopt/discrete_allocation.py:103-107]()`.

For detailed documentation on algorithms, long-short handling, and error metrics, see [Discrete Allocation](#4.1).

```mermaid
graph LR
    subgraph "CodeEntitySpace"
        DINIT["DiscreteAllocation.__init__()<br/>pypfopt/discrete_allocation.py"]
        GLP["get_latest_prices()<br/>pypfopt/discrete_allocation.py"]
        GDEV["_allocation_rmse_error()<br/>pypfopt/discrete_allocation.py"]
        LPM["lp_portfolio()<br/>pypfopt/discrete_allocation.py"]
        GPM["greedy_portfolio()<br/>pypfopt/discrete_allocation.py"]
    end

    GLP --> DINIT
    DINIT --> GPM
    DINIT --> LPM
    GPM --> GDEV
    LPM --> GDEV

    style DINIT fill:#f9f9f9,stroke:#333,stroke-width:1px
    style LPM fill:#f9f9f9,stroke:#333,stroke-width:1px
```
**Figure 2:** *Data flow across discrete allocation functions and methods.*

**Sources:** [pypfopt/discrete_allocation.py:17-156](), [pypfopt/discrete_allocation.py:158-390]()

---

## 4.2. Plotting and Visualization

Visualizing portfolio characteristics is essential for validating optimization results. The `plotting` module provides specialized functions that accept optimizer instances or data matrices and render analytical charts `[pypfopt/plotting.py:1-10]`.

Key plotting capabilities include:
- `plot_efficient_frontier()`: Plots the risk-return curve for `EfficientFrontier` and `CLA` objects [pypfopt/plotting.py:8-156]().
- `plot_weights()`: Generates bar charts of asset allocation weights.
- `plot_covariance()`: Visualizes covariance or correlation matrix heatmaps `[pypfopt/plotting.py:69-110]()`.
- `plot_dendrogram()`: Plots hierarchical clusters for `HRPOpt` instances `[pypfopt/plotting.py:112-154]()`.

Both static matplotlib figures and interactive plotly dashboards are supported via the `interactive` parameter `[pypfopt/plotting.py:156-202]()`.

For detailed guides, syntax, and parameter options, see [Plotting and Visualization](#4.2).

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        PCOV["plot_covariance()<br/>pypfopt/plotting.py"]
        PDEND["plot_dendrogram()<br/>pypfopt/plotting.py"]
        PEF["plot_efficient_frontier()<br/>pypfopt/plotting.py"]
        PCLA["_plot_cla()<br/>pypfopt/plotting.py"]
        PIO["_plot_io()<br/>pypfopt/plotting.py"]
    end

    PEF --> PCLA
    PCOV --> PIO
    PDEND --> PIO

    style PEF fill:#f9f9f9,stroke:#333,stroke-width:1px
    style PCOV fill:#f9f9f9,stroke:#333,stroke-width:1px
```
**Figure 3:** *Internal organization of plotting helper functions.*

**Sources:** [pypfopt/plotting.py:1-218]()

---

# Page: Discrete Allocation

# Discrete Allocation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Postprocessing.rst](docs/Postprocessing.rst)
- [pypfopt/discrete_allocation.py](pypfopt/discrete_allocation.py)
- [tests/test_discrete_allocation.py](tests/test_discrete_allocation.py)

</details>



The `discrete_allocation` module (`pypfopt/discrete_allocation.py`) provides the `DiscreteAllocation` class and helper utilities to convert continuous portfolio optimization weights into discrete, actionable integer share counts. This represents the final post-processing step in the portfolio optimization lifecycle, translating fractional asset weights (e.g., `0.15`) into concrete broker execution orders (e.g., buying `10` shares of `AAPL`).

**Sources:** [pypfopt/discrete_allocation.py:1-4]()

## Problem Statement

Portfolio optimization models output continuous weight allocations summing to 1.0 (or scaled values for long-short portfolios). However, real-world assets trade in whole units. For a portfolio value of $10,000 where the target weight for `AAPL` is 0.15 ($1,500 target value), and the latest share price is $190, purchasing an exact dollar amount is impossible. The discrete allocation problem calculates the integer share vector $x \in \mathbb{Z}^n$ that minimizes deviation from target weights while respecting the total portfolio capital constraint.

```mermaid
graph LR
    subgraph "InputSpace"
        W["weights: dict<br/>{'AAPL': 0.15, 'GOOG': 0.08}"]
        P["latest_prices: pd.Series<br/>pd.Series({'AAPL': 190.0, ...})"]
        V["total_portfolio_value: float<br/>10000.0"]
    end
    
    subgraph "pypfopt/discrete_allocation.py"
        DA["DiscreteAllocation<br/>class"]
        GP["greedy_portfolio()<br/>method"]
        LP["lp_portfolio()<br/>method"]
    end
    
    subgraph "OutputSpace"
        AL["allocation: dict<br/>{'AAPL': 10, 'GOOG': 2}"]
        LF["leftover_cash: float<br/>17.46"]
    end
    
    W --> DA
    P --> DA
    V --> DA
    
    DA --> GP
    DA --> LP
    
    GP --> AL
    GP --> LF
    LP --> AL
    LP --> LF
```
*Sources:* [pypfopt/discrete_allocation.py:42-61](), [docs/Postprocessing.rst:7-21]()

## Module Components

The module exposes two primary elements for portfolio post-processing:

| Component | Type | Description |
|-----------|------|-------------|
| `get_latest_prices()` | Function | Extracts the most recent asset prices from a historical price `pd.DataFrame` [pypfopt/discrete_allocation.py:17-39]() |
| `DiscreteAllocation` | Class | Manages continuous-to-discrete weight conversion using greedy or LP solvers [pypfopt/discrete_allocation.py:42-390]() |

**Sources:** [pypfopt/discrete_allocation.py:17-61]()

### get_latest_prices Function

The `get_latest_prices(prices)` utility function performs data cleaning on historical price dataframes before feeding them into `DiscreteAllocation`:

```mermaid
graph TD
    DF["prices: pd.DataFrame"] --> FWD["prices.ffill()<br/>Forward-fill missing values"]
    FWD --> LAST["prices.iloc[-1]<br/>Extract latest price row"]
    LAST --> SER["pd.Series<br/>Return latest prices"]
```
*Sources:* [pypfopt/discrete_allocation.py:17-39]()

## DiscreteAllocation Architecture

The `DiscreteAllocation` class coordinates initialization checks, multi-round heuristics, linear programming constraints, and tracking error evaluations.

```mermaid
graph TB
    subgraph "pypfopt/discrete_allocation.py"
        INIT["DiscreteAllocation.__init__(weights, latest_prices, total_portfolio_value, short_ratio)"]
        
        subgraph "Methods"
            GP["greedy_portfolio(reinvest, verbose)"]
            LP["lp_portfolio(solver, verbose)"]
            RM["_remove_zero_positions(allocation)"]
            ERR["_allocation_rmse_error(verbose)"]
        end
        
        subgraph "Attributes"
            W["self.weights: list"]
            P["self.latest_prices: pd.Series"]
            V["self.total_portfolio_value: float"]
            SR["self.short_ratio: float"]
            A["self.allocation: dict"]
        end
    end
    
    INIT --> W
    INIT --> P
    INIT --> V
    INIT --> SR
    
    GP --> A
    LP --> A
    
    GP --> RM
    LP --> RM
    
    GP --> ERR
    LP --> ERR
```
*Sources:* [pypfopt/discrete_allocation.py:42-156]()

### Initialization Parameters

| Parameter | Type | Default | Validation Rules |
|-----------|------|---------|------------------|
| `weights` | `dict` | Required | Must be a dictionary; checked for `NaN` values [pypfopt/discrete_allocation.py:88-91]() |
| `latest_prices` | `pd.Series` | Required | Must be a `pd.Series`; checked for `NaN` values [pypfopt/discrete_allocation.py:92-93]() |
| `total_portfolio_value` | `int` or `float` | `10000` | Must be greater than zero [pypfopt/discrete_allocation.py:94-95]() |
| `short_ratio` | `float` | `None` | Must be non-negative if provided; defaults to sum of negative weights [pypfopt/discrete_allocation.py:96-106]() |

**Sources:** [pypfopt/discrete_allocation.py:63-107]()

## Allocation Methods

`DiscreteAllocation` implements two distinct conversion algorithms: `greedy_portfolio()` and `lp_portfolio()`.

### Greedy Algorithm (`greedy_portfolio`)

The `greedy_portfolio(reinvest=False, verbose=False)` method executes a two-phase heuristic:
1. **Round 1:** Computes integer share counts for each asset via floor division: $\lfloor w_i \cdot T / p_i \rfloor$. This underestimates target positions, leaving residual cash [docs/Postprocessing.rst:28-32]().
2. **Round 2:** Iteratively evaluates weight deficits ($\text{target\_weight} - \text{current\_weight}$) and purchases single shares of the asset with the largest deficit until funds are exhausted or no further purchases can be made [docs/Postprocessing.rst:34-42]().

**Sources:** [pypfopt/discrete_allocation.py:158-284](), [docs/Postprocessing.rst:25-43]()

### Integer Programming (`lp_portfolio`)

The `lp_portfolio(solver=cp.ECOS_BB, verbose=False)` method models the discrete allocation problem as a mixed-integer linear program (MILP) using `cvxpy`:

```
minimize: r + ||wT - x ⊙ p||₁
subject to: r + x · p = T
            x ≥ 0, r ≥ 0, x ∈ ℤⁿ
```

Where $T$ is `total_portfolio_value`, $p$ is `latest_prices`, $w$ is target `weights`, $x$ is integer share quantities, and $r$ is remaining unallocated cash [docs/Postprocessing.rst:69-86]().

**Sources:** [pypfopt/discrete_allocation.py:286-390](), [docs/Postprocessing.rst:63-102]()

### Algorithm Comparison

| Feature | `greedy_portfolio()` | `lp_portfolio()` |
|---------|---------------------|------------------|
| Computational Complexity | $O(n)$ — linear time | $O(2^n)$ — exponential time for MILP solver |
| Typical RMSE | $0.01 – 0.06$ | $< 0.01$ |
| Solver Dependency | None | `cvxpy` with MILP solver (`ECOS_BB` or `GLPK_MI`) |
| Recommended Use Case | Large asset universes ($>50$ stocks) | Small universes where precision is paramount |

**Sources:** [docs/Postprocessing.rst:63-96]()

## Long-Short Portfolio Handling

When portfolio weights contain negative entries (short positions), `DiscreteAllocation` automatically bifurcates the allocation workflow:
1. Splits input `self.weights` into long and short subsets [pypfopt/discrete_allocation.py:180-182]()
2. Normalizes both subsets to sum to 1.0 [pypfopt/discrete_allocation.py:185-188]()
3. Computes sub-portfolio capital allocation based on `self.short_ratio` (default `0.30` for 130/30 portfolios) [pypfopt/discrete_allocation.py:191-192](), [docs/Postprocessing.rst:106-111]()
4. Recursively invokes allocation on each sub-portfolio and combines signed share counts [pypfopt/discrete_allocation.py:198-218]()

**Sources:** [pypfopt/discrete_allocation.py:180-218](), [docs/Postprocessing.rst:103-112]()

## Error Metrics

The `_allocation_rmse_error(verbose=True)` helper computes the Root Mean Squared Error (RMSE) between desired continuous weights and achieved allocation weights, penalizing larger deviations more severely than Mean Absolute Error [pypfopt/discrete_allocation.py:119-156]().

**Sources:** [pypfopt/discrete_allocation.py:119-156]()

---

# Page: Plotting and Visualization

# Plotting and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Plotting.rst](docs/Plotting.rst)
- [media/cla_plot.png](media/cla_plot.png)
- [media/corrplot_white.png](media/corrplot_white.png)
- [media/dendrogram.png](media/dendrogram.png)
- [media/ef_plot.png](media/ef_plot.png)
- [media/ef_scatter.png](media/ef_scatter.png)
- [media/efficient_frontier_white.png](media/efficient_frontier_white.png)
- [media/weight_plot.png](media/weight_plot.png)
- [pypfopt/plotting.py](pypfopt/plotting.py)
- [tests/test_plotting.py](tests/test_plotting.py)

</details>



## Purpose and Scope

This page documents the visualization capabilities provided by the `pypfopt.plotting` module in PyPortfolioOpt. The plotting system enables users to generate visual representations of portfolio optimization results, including efficient frontiers, covariance matrices, hierarchical clusters, and portfolio weight distributions [pypfopt/plotting.py:1-10](). 

For information about converting continuous portfolio weights into discrete share allocations, see [Discrete Allocation](#4.1). For details on the optimizers that generate the weights being visualized, see [Optimization Methods](#3).

**Sources:** [pypfopt/plotting.py:1-10](), [docs/Plotting.rst:1-8]()

---

## Module Architecture

The `plotting` module is organized around four primary plotting functions, with helper functions for lazy imports and I/O operations. The module supports both static plots (via matplotlib) and interactive plots (via plotly) [pypfopt/plotting.py:12-42]().

```mermaid
graph TB
    subgraph "Public API - pypfopt/plotting.py"
        PC["plot_covariance()"]
        PD["plot_dendrogram()"]
        PEF["plot_efficient_frontier()"]
        PW["plot_weights()"]
    end
    
    subgraph "Helper Functions"
        IM["_import_matplotlib()"]
        GP["_get_plotly()"]
        PIO["_plot_io()"]
        PCLA["_plot_cla()"]
    end
    
    subgraph "Rendering Engines"
        MPL["matplotlib.pyplot"]
        PLY["plotly.graph_objects"]
    end
    
    subgraph "Optimizer Objects"
        EF["EfficientFrontier"]
        CLA["CLA"]
        HRP["HRPOpt"]
    end
    
    subgraph "Data Structures"
        COV["Covariance Matrix<br/>pd.DataFrame"]
        WEIGHTS["Portfolio Weights<br/>dict"]
    end
    
    PC --> IM
    PD --> IM
    PEF --> IM
    PW --> IM
    
    PEF --> GP
    
    IM --> MPL
    GP --> PLY
    
    PC --> PIO
    PD --> PIO
    PEF --> PIO
    PW --> PIO
    
    PEF --> PCLA
    
    COV --> PC
    HRP --> PD
    EF --> PEF
    CLA --> PEF
    WEIGHTS --> PW
```

**Key Components:**

| Component | Purpose | Code Entity / Lines |
|-----------|---------|---------------------|
| Covariance Plot | Visualizes covariance or correlation matrices as heatmaps | `plotting.plot_covariance()` [pypfopt/plotting.py:69-110]() |
| Dendrogram Plot | Displays hierarchical clustering structure from `HRPOpt` | `plotting.plot_dendrogram()` [pypfopt/plotting.py:112-154]() |
| Efficient Frontier | Plots the efficient frontier curve with optional asset positions | `plotting.plot_efficient_frontier()` [pypfopt/plotting.py:313-395]() |
| Weight Bar Chart | Creates horizontal bar chart of portfolio weights | `plotting.plot_weights()` [pypfopt/plotting.py:398-426]() |
| Matplotlib Import | Lazy import with error handling for matplotlib | `_import_matplotlib()` [pypfopt/plotting.py:20-28]() |
| Plotly Import | Lazy import with error handling for plotly | `_get_plotly()` [pypfopt/plotting.py:30-41]() |

**Sources:** [pypfopt/plotting.py:1-427]()

---

## Visualization Workflow

The plotting module integrates with optimizer objects to visualize optimization results at different stages of the portfolio construction process.

```mermaid
flowchart LR
    subgraph Input["Input Data"]
        PRICES["Historical Prices"]
    end
    
    subgraph Estimation["Parameter Estimation"]
        MU["Expected Returns<br/>expected_returns"]
        S["Covariance Matrix<br/>risk_models"]
    end
    
    subgraph Optimization["Optimization Classes"]
        EF["EfficientFrontier"]
        CLA["CLA"]
        HRP["HRPOpt"]
    end
    
    subgraph Plotting["Visualization Functions"]
        PC["plotting.plot_covariance()"]
        PEF["plotting.plot_efficient_frontier()"]
        PD["plotting.plot_dendrogram()"]
        PW["plotting.plot_weights()"]
    end
    
    PRICES --> MU
    PRICES --> S
    
    MU --> EF
    MU --> CLA
    S --> EF
    S --> CLA
    S --> PC
    PRICES --> HRP
    
    EF --> PEF
    CLA --> PEF
    HRP --> PD
    
    EF --> PW
    CLA --> PW
    HRP --> PW
```

**Sources:** [pypfopt/plotting.py:1-427](), [tests/test_plotting.py:24-418]()

---

## Function Reference

### plot_covariance()

Generates a heatmap visualization of a covariance or correlation matrix [pypfopt/plotting.py:69-72]().

**Function Signature:**
```python
plot_covariance(cov_matrix, plot_correlation=False, show_tickers=True, **kwargs)
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `cov_matrix` | `pd.DataFrame` or `np.ndarray` | Required | Covariance matrix to visualize [pypfopt/plotting.py:76]() |
| `plot_correlation` | `bool` | `False` | If `True`, converts to correlation matrix before plotting [pypfopt/plotting.py:78-79]() |
| `show_tickers` | `bool` | `True` | If `True`, annotates axes with ticker symbols [pypfopt/plotting.py:80-82]() |
| `filename` | `str` | `None` | Path to save the figure [pypfopt/plotting.py:49-50]() |
| `dpi` | `int` | `300` | Resolution for saved figure [pypfopt/plotting.py:51-52]() |
| `showfig` | `bool` | `False` | If `True`, displays the figure [pypfopt/plotting.py:53-54]() |

**Conversion Logic:**

When `plot_correlation=True`, the function uses `risk_models.cov_to_corr()` to convert the covariance matrix to a correlation matrix [pypfopt/plotting.py:91-92]().

**Example Usage:**
```python
from pypfopt import risk_models, plotting

S = risk_models.sample_cov(df)
ax = plotting.plot_covariance(S, plot_correlation=True, filename="correlation.png")
```

**Sources:** [pypfopt/plotting.py:69-110](), [tests/test_plotting.py:24-54]()

---

### plot_dendrogram()

Visualizes the hierarchical clustering structure produced by the `HRPOpt` optimizer [pypfopt/plotting.py:112-114]().

**Function Signature:**
```python
plot_dendrogram(hrp, ax=None, show_tickers=True, **kwargs)
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `hrp` | `HRPOpt` | Required | HRPOpt object that has been optimized [pypfopt/plotting.py:118-119]() |
| `ax` | `matplotlib.axes` | `None` | Axes object to plot on [pypfopt/plotting.py:135]() |
| `show_tickers` | `bool` | `True` | If `True`, labels leaves with ticker symbols [pypfopt/plotting.py:120-122]() |
| `filename` | `str` | `None` | Path to save the figure [pypfopt/plotting.py:123-124]() |
| `showfig` | `bool` | `False` | If `True`, displays the figure [pypfopt/plotting.py:125-126]() |

**Cluster Data Access:**

The function accesses the `hrp.clusters` attribute, which is populated by calling `hrp.optimize()`. If `clusters` is `None`, the function issues a `RuntimeWarning` and attempts optimization [pypfopt/plotting.py:137-142]().

**Sources:** [pypfopt/plotting.py:112-154](), [tests/test_plotting.py:61-95]()

---

### plot_efficient_frontier()

Plots the efficient frontier curve, supporting both `EfficientFrontier` and `CLA` optimizer objects [docs/Plotting.rst:7-18]().

**Function Signature:**
```python
plot_efficient_frontier(opt, ef_param="return", ef_param_range=None, 
                        points=100, ax=None, show_assets=True, 
                        show_tickers=False, interactive=False, **kwargs)
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `opt` | `EfficientFrontier` or `CLA` | Required | Optimizer object before calling optimization methods |
| `ef_param` | `str` | `"return"` | For EfficientFrontier: `"return"`, `"risk"`, or `"utility"` |
| `ef_param_range` | `np.ndarray` or `list` | `None` | Range of parameter values; auto-computed if `None` |
| `points` | `int` | `100` | Number of portfolios to plot on the frontier |
| `ax` | `matplotlib.axes` or `plotly.Figure` | `None` | Axes/Figure object to plot on |
| `show_assets` | `bool` | `True` | If `True`, plots individual asset risk/return positions |
| `show_tickers` | `bool` | `False` | If `True`, annotates each asset with its ticker |
| `interactive` | `bool` | `False` | If `True`, uses plotly for interactive plots |

**Interactive vs. Static Rendering:**

- **Static (matplotlib):** Traditional static plots with legend and axis labels [pypfopt/plotting.py:202-207]()
- **Interactive (plotly):** Hover-enabled plots showing portfolio composition [pypfopt/plotting.py:172-201]()

**Sources:** [pypfopt/plotting.py:156-218](), [tests/test_plotting.py:102-218]()

---

### plot_weights()

Creates a horizontal bar chart displaying portfolio weights in descending order [README.md:112-117]().

**Function Signature:**
```python
plot_weights(weights, ax=None, **kwargs)
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `weights` | `dict` | Required | Dictionary mapping tickers to weights |
| `ax` | `matplotlib.axes` | `None` | Axes object to plot on |
| `filename` | `str` | `None` | Path to save the figure |
| `showfig` | `bool` | `False` | If `True`, displays the figure |

**Sorting Logic:**

Weights are sorted in descending order prior to plotting so that assets with the largest allocations appear at the top [README.md:112-117]().

**Sources:** [pypfopt/plotting.py:398-426](), [tests/test_plotting.py:334-386]()

---

## Rendering Engines and I/O

The plotting module supports two rendering engines with lazy imports [pypfopt/plotting.py:20-41]():

- **Matplotlib:** Imported via `_import_matplotlib()` for static figures [pypfopt/plotting.py:20-28]().
- **Plotly:** Imported via `_get_plotly()` for interactive figures [pypfopt/plotting.py:30-41]().

All matplotlib-based functions delegate to `_plot_io()` to handle saving files via `plt.savefig()` and showing plots via `plt.show()` [pypfopt/plotting.py:43-67]().

**Sources:** [pypfopt/plotting.py:20-67]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pypfopt/__init__.py](pypfopt/__init__.py)
- [pypfopt/base_optimizer.py](pypfopt/base_optimizer.py)
- [pypfopt/exceptions.py](pypfopt/exceptions.py)

</details>



## Purpose and Scope

This page describes the internal architecture of PyPortfolioOpt, including the base class hierarchy, design patterns, module organization, and extension mechanisms. This is a technical reference for developers who want to understand how the library is structured internally, or who wish to extend the library with custom optimizers.

For detailed documentation on abstract base classes, interface contracts, and extension points, see [Base Classes](#5.1). For an advanced guide on implementing custom objective functions and constraints with `cvxpy`, see [Custom Objectives and Constraints](#5.2). For information on how to use the library as an end-user, see [Getting Started](#1.1).

Sources: [pypfopt/base_optimizer.py:1-9]()

---

## Architectural Overview

PyPortfolioOpt follows a layered architecture with clear separation of concerns between user-facing optimizers, base infrastructure, mathematical solvers, and utility functions.

```mermaid
graph TB
    subgraph "User API Layer"
        EF["EfficientFrontier"]
        ES["EfficientSemivariance"]
        EC["EfficientCVaR"]
        ED["EfficientCDaR"]
        BL["BlackLittermanModel"]
        HRP["HRPOpt"]
        CLA["CLA"]
    end
    
    subgraph "Base Infrastructure Layer"
        BO["BaseOptimizer"]
        BCO["BaseConvexOptimizer"]
    end
    
    subgraph "Framework Layer"
        CVXPY["cvxpy"]
        SciPy["scipy.optimize"]
    end
    
    subgraph "Utilities Layer"
        Except["exceptions.py"]
    end
    
    EF --> BCO
    ES --> EF
    EC --> EF
    ED --> EF
    BL --> BCO
    HRP --> BO
    CLA --> BO
    
    BCO --> BO
    BCO --> CVXPY
    BO --> SciPy
    
    BO --> Except
    BCO --> Except
```

The architecture consists of four main layers:
1. **User API Layer**: Concrete optimizer implementations that users interact with.
2. **Base Infrastructure Layer**: Abstract base classes providing common weight management and convex optimization infrastructure. For details, see [Base Classes](#5.1).
3. **Framework Layer**: External mathematical optimization frameworks (`cvxpy`, `scipy`).
4. **Utilities Layer**: Helper functions and custom exceptions defined in `[pypfopt/exceptions.py:1-27]()`.

Sources: [pypfopt/base_optimizer.py:1-9](), [pypfopt/exceptions.py:1-27]()

---

## Base Class Hierarchy and Extension Points

The library's class hierarchy is anchored by `BaseOptimizer`, which handles portfolio weight management, tickers, and weight output formatting (`[pypfopt/base_optimizer.py:1-9]()`). Subclassing `BaseConvexOptimizer` enables integration with `cvxpy` for convex portfolio optimization problems.

```mermaid
classDiagram
    class BaseOptimizer {
        +int n_assets
        +list tickers
        +ndarray weights
        +set_weights(input_weights)
        +clean_weights(cutoff, rounding)
    }
    
    class BaseConvexOptimizer {
        +Variable _w
        +Expression _objective
        +add_objective(new_objective, kwargs)
        +add_constraint(new_constraint)
        +convex_objective(custom_objective, weights_sum_to_one)
    }
    
    class EfficientFrontier {
        +min_volatility()
        +max_sharpe(risk_free_rate)
        +efficient_risk(target_volatility)
        +efficient_return(target_return)
    }
    
    BaseOptimizer <|-- BaseConvexOptimizer
    BaseConvexOptimizer <|-- EfficientFrontier
```

For comprehensive documentation on interface contracts, common methods like `portfolio_performance()` and `clean_weights()`, and extension guidelines, see [Base Classes](#5.1).

Sources: [pypfopt/base_optimizer.py:1-9]()

---

## Custom Objectives and Constraints

PyPortfolioOpt allows advanced users to inject custom behavior into optimization routines. Objectives and constraints are formulated using `cvxpy` expressions and variables tied to the portfolio weight vector `_w` (`[pypfopt/base_optimizer.py:1-9]()`).

```mermaid
graph LR
    USER["User Code"] --> ADD_OBJ["add_objective() / convex_objective()"]
    USER --> ADD_CON["add_constraint()"]
    ADD_OBJ --> BCO["BaseConvexOptimizer"]
    ADD_CON --> BCO
    BCO --> SOLVER["cvxpy Backend Solver"]
```

For detailed explanations of `cvxpy` integration, constraint validation, immutability safeguards, and complete code examples of custom objectives and constraints, see [Custom Objectives and Constraints](#5.2).

Sources: [pypfopt/base_optimizer.py:1-9]()

---

## Exception Handling Architecture

The library defines custom domain-specific exceptions in `[pypfopt/exceptions.py:1-27]()` to handle optimization failures and incorrect usage patterns.

```mermaid
graph TB
    Exception["Exception"]
    OptError["OptimizationError"]
    InstError["InstantiationError"]
    
    Exception --> OptError
    Exception --> InstError
```

- `OptimizationError` (`[pypfopt/exceptions.py:8-19]()`): Raised when an optimization routine fails or when `cvxpy` does not return an optimal flag.
- `InstantiationError` (`[pypfopt/exceptions.py:21-27]()`): Raised when objects are instantiated incorrectly, such as attempting to add constraints or objectives to an already-solved problem instance.

Sources: [pypfopt/exceptions.py:1-27]()

---

# Page: Base Classes

# Base Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/OtherOptimizers.rst](docs/OtherOptimizers.rst)
- [pypfopt/base/__init__.py](pypfopt/base/__init__.py)
- [pypfopt/base/_base_optimizer.py](pypfopt/base/_base_optimizer.py)
- [pypfopt/base_optimizer.py](pypfopt/base_optimizer.py)
- [tests/test_base_optimizer.py](tests/test_base_optimizer.py)
- [tests/test_custom_objectives.py](tests/test_custom_objectives.py)

</details>



## Purpose and Scope

This page documents the foundational classes that all PyPortfolioOpt optimizers inherit from: `BaseOptimizer` and `BaseConvexOptimizer`. These classes provide common functionality for weight management, constraint handling, and optimization problem setup.

For guidance on implementing custom objectives and constraints using these base classes, see [Custom Objectives and Constraints](#5.2). For documentation of specific optimizer implementations that inherit from these bases, see [Optimization Methods](#3).

Sources: [pypfopt/base/_base_optimizer.py:1-8]()

---

## Overview

PyPortfolioOpt uses a two-tier inheritance hierarchy to separate concerns:

1. **`BaseOptimizer`** - Provides fundamental weight management capabilities (storing, cleaning, saving weights) that all optimizers need regardless of their mathematical approach.
2. **`BaseConvexOptimizer`** - Extends `BaseOptimizer` with `cvxpy`-based convex optimization infrastructure, including objective functions, constraints, and solver management.

This design allows optimizers like `HRPOpt` and `CLA` to inherit directly from `BaseOptimizer` when they don't need convex optimization, while most optimizers inherit from `BaseConvexOptimizer` to leverage `cvxpy`'s powerful optimization framework.

Sources: [pypfopt/base/_base_optimizer.py:30-167]()

```mermaid
graph TB
    subgraph "Base Infrastructure"
        BO["BaseOptimizer<br/>(_base_optimizer.py:30-140)"]
        BCO["BaseConvexOptimizer<br/>(_base_optimizer.py:141-661)"]
    end
    
    subgraph "Convex Optimizers"
        EF["EfficientFrontier"]
        ES["EfficientSemivariance"]
        EC["EfficientCVaR"]
        ED["EfficientCDaR"]
        BL["BlackLittermanModel"]
    end
    
    subgraph "Non-Convex Optimizers"
        HRP["HRPOpt<br/>(analytical clustering)"]
        CLA["CLA<br/>(analytical solution)"]
    end
    
    BO -->|"inherits"| BCO
    BO -->|"inherits"| HRP
    BO -->|"inherits"| CLA
    BCO -->|"inherits"| EF
    BCO -->|"inherits"| BL
    EF -->|"inherits"| ES
    EF -->|"inherits"| EC
    EF -->|"inherits"| ED
```

**Inheritance Hierarchy**

Sources: [pypfopt/base/_base_optimizer.py:30-660]()

---

## BaseOptimizer

The `BaseOptimizer` class provides the fundamental infrastructure that all portfolio optimizers share, regardless of their optimization methodology. It manages asset weights, ticker names, and provides utilities for weight manipulation and output.

Sources: [pypfopt/base/_base_optimizer.py:30-140]()

### Instance Variables

| Variable | Type | Description |
|----------|------|-------------|
| `n_assets` | `int` | Number of assets in the portfolio |
| `tickers` | `list` | Asset identifiers (strings or integers) |
| `weights` | `np.ndarray` | Optimized portfolio weights (set after optimization) |
| `_risk_free_rate` | `float` | Risk-free rate for performance calculations |

Sources: [pypfopt/base/_base_optimizer.py:45-62]()

### Initialization

```python
def __init__(self, n_assets, tickers=None)
```

If `tickers` is not provided, the optimizer automatically creates integer labels `[0, 1, ..., n_assets-1]` as identifiers.

Sources: [pypfopt/base/_base_optimizer.py:45-62]()

### Key Methods

#### set_weights

```python
def set_weights(self, input_weights)
```

Converts a dictionary of `{ticker: weight}` pairs into the internal numpy array representation. Useful for manually setting portfolio weights or loading pre-computed allocations.

Sources: [pypfopt/base/_base_optimizer.py:77-87]()

#### clean_weights

```python
def clean_weights(self, cutoff=1e-4, rounding=5)
```

Produces a cleaned version of the weights by:
1. Setting weights with absolute value below `cutoff` to zero.
2. Rounding remaining weights to `rounding` decimal places.
3. Returning an `OrderedDict` mapping tickers to cleaned weights.

This method is essential for practical portfolio implementation, as optimization often produces extremely small weights (e.g., `1e-10`) that should be treated as zero.

Sources: [pypfopt/base/_base_optimizer.py:88-116]()

**Example behavior:**
```python
# Raw weights might contain: 0.3456789, 0.0000012, 0.6543198
# After clean_weights(cutoff=1e-4, rounding=5):
# {'AAPL': 0.34568, 'GOOG': 0.0, 'MSFT': 0.65432}
```

#### save_weights_to_file

```python
def save_weights_to_file(self, filename="weights.csv")
```

Saves cleaned weights to a file in CSV, JSON, or TXT format (determined by file extension). Internally calls `clean_weights()` before saving.

Sources: [pypfopt/base/_base_optimizer.py:117-139]()

### Internal Methods

#### _make_output_weights

```python
def _make_output_weights(self, weights=None)
```

Internal utility that converts the numpy weight array to an `OrderedDict` mapping tickers to weights. Ensures weights are converted from numpy's `float64` to Python's native `float` type for JSON serialization compatibility.

Sources: [pypfopt/base/_base_optimizer.py:63-76]()

Sources: [pypfopt/base/_base_optimizer.py:30-140]()

---

## BaseConvexOptimizer

`BaseConvexOptimizer` extends `BaseOptimizer` with a complete framework for convex optimization using `cvxpy`. It manages the optimization problem setup, including decision variables, objectives, constraints, and solver configuration.

Sources: [pypfopt/base/_base_optimizer.py:141-660]()

### Instance Variables

| Variable | Type | Description |
|----------|------|-------------|
| `_w` | `cp.Variable` | `cvxpy` optimization variable representing portfolio weights (immutable) |
| `_objective` | `cp.Expression` | The primary objective function to minimize |
| `_additional_objectives` | `list` | Additional objective terms (e.g., regularization) |
| `_constraints` | `list` | List of `cvxpy` constraint expressions |
| `_lower_bounds` | `np.ndarray` | Lower weight bounds for each asset |
| `_upper_bounds` | `np.ndarray` | Upper weight bounds for each asset |
| `_opt` | `cp.Problem` | The `cvxpy` Problem object (created on first solve) |
| `_solver` | `str` | Name of `cvxpy` solver (`ECOS`, `OSQP`, `SCS`, etc.) |
| `_verbose` | `bool` | Whether to print solver output |
| `_solver_options` | `dict` | Solver-specific options |

Sources: [pypfopt/base/_base_optimizer.py:169-205]()

### Initialization

```python
def __init__(
    self,
    n_assets,
    tickers=None,
    weight_bounds=(0, 1),
    solver=None,
    verbose=False,
    solver_options=None,
)
```

The `weight_bounds` parameter accepts multiple formats:
- Single tuple `(lower, upper)` - applies to all assets.
- List of tuples `[(l1, u1), (l2, u2), ...]` - per-asset bounds.
- Tuple of arrays `(lower_array, upper_array)` - vectorized bounds.
- `None` in bounds is replaced with `-1` or `1` respectively.

Sources: [pypfopt/base/_base_optimizer.py:169-205]()

```mermaid
graph LR
    Input["weight_bounds_parameter"]
    
    Input --> SingleTuple["SingleTuple_(0_1)"]
    Input --> ListTuples["ListOfTuples_[(0_0.5)_...]"]
    Input --> ArrayPair["TupleOfArrays_(lower_upper)"]
    
    SingleTuple --> Process["_map_bounds_to_constraints"]
    ListTuples --> Process
    ArrayPair --> Process
    
    Process --> LowerBounds["_lower_bounds_np_ndarray"]
    Process --> UpperBounds["_upper_bounds_np_ndarray"]
    
    LowerBounds --> Constraints["_constraints_list"]
    UpperBounds --> Constraints
    
    Constraints --> Constraint1["lambda_w_w_ge_lower"]
    Constraints --> Constraint2["lambda_w_w_le_upper"]
```

**Weight Bounds Processing**

Sources: [pypfopt/base/_base_optimizer.py:206-250]()

### Constraint and Objective Management

#### add_constraint

```python
def add_constraint(self, new_constraint)
```

Adds a constraint to the optimization problem. The constraint must be provided as a callable (typically a lambda function) that takes the weight variable `w` and returns a `cvxpy` constraint expression. Constraints must satisfy Disciplined Convex Programming (DCP) rules:
- Linear equality constraints: `lambda w: w[0] == 0.02`
- Convex inequality constraints: `lambda w: w >= 0.01`
- Vector constraints: `lambda w: w <= np.array([0.1, 0.2, ...])`

**Important:** Constraints cannot be added after the problem has been solved. Create a new optimizer instance for different constraint sets.

Sources: [pypfopt/base/_base_optimizer.py:350-380]()

#### add_objective

```python
def add_objective(self, new_objective, **kwargs)
```

Adds an additional term to the objective function. This is typically used for regularization (L1, L2 norms) or transaction costs. The new objective is summed with the primary objective during optimization.

The objective must be:
1. A callable that takes the weight variable as first argument.
2. Convex.
3. Built from `cvxpy` atomic functions.

Sources: [pypfopt/base/_base_optimizer.py:320-349]()

**Example:**
```python
# Add L2 regularization to reduce concentration
ef.add_objective(objective_functions.L2_reg, gamma=0.1)
ef.min_volatility()
```

#### add_sector_constraints

```python
def add_sector_constraints(self, sector_mapper, sector_lower, sector_upper)
```

Convenience method for adding constraints on groups of assets. Most commonly used for sector exposure limits:

```python
sector_mapper = {
    "AAPL": "tech",
    "MSFT": "tech",
    "JPM": "financials"
}
sector_upper = {"tech": 0.4}  # max 40% tech exposure
sector_lower = {"financials": 0.1}  # min 10% financials
```

Sources: [pypfopt/base/_base_optimizer.py:381-420]()

```mermaid
graph TB
    Start["OptimizerCreated"]
    
    Start --> AddConstraints["AddConstraints_add_constraint"]
    Start --> AddObjectives["AddObjectives_add_objective"]
    Start --> AddSector["AddSectorConstraints_add_sector_constraints"]
    
    AddConstraints --> ConstraintsList["_constraints_list_grows"]
    AddObjectives --> ObjectivesList["_additional_objectives_grows"]
    AddSector --> ConstraintsList
    
    ConstraintsList --> Solve["SolveOptimization_convex_objective"]
    ObjectivesList --> Solve
    
    Solve --> BuildProblem["BuildProblem_cp_Problem"]
    BuildProblem --> CVXPYSolve["cvxpy_solver_runs"]
    CVXPYSolve --> ExtractWeights["ExtractWeights_from__w_value"]
    ExtractWeights --> ReturnDict["Return_OrderedDict"]
    
    Solve -.->|"if called again"| Error["InstantiationError_cannot_modify"]
```

**Constraint and Objective Addition Workflow**

Sources: [pypfopt/base/_base_optimizer.py:280-420]()

### Optimization Methods

#### convex_objective

```python
def convex_objective(self, custom_objective, weights_sum_to_one=True, **kwargs)
```

Optimizes a custom convex objective function. This is the primary method for implementing custom optimization problems while leveraging `cvxpy`'s convex optimization capabilities.

The `custom_objective` must:
- Be written using `cvxpy` atoms (functions like `cp.quad_form`, `cp.norm`, `cp.log`).
- Map `(w, **kwargs) -> cp.Expression`.
- Be convex (`cvxpy` will raise `DCPError` if not).

Sources: [pypfopt/base/_base_optimizer.py:421-460]()

#### nonconvex_objective

```python
def nonconvex_objective(
    self,
    custom_objective,
    objective_args=None,
    weights_sum_to_one=True,
    constraints=None,
    solver="SLSQP",
    initial_guess=None,
)
```

Optimizes non-convex objectives using `scipy`'s optimization backend (`scipy.optimize.minimize`). This method:
- Supports arbitrary objective functions (not limited to convex).
- Supports nonlinear constraints.
- May get stuck at local minima.
- Generally not recommended unless necessary.

Sources: [pypfopt/base/_base_optimizer.py:461-550]()

### Solver Management

#### _solve_cvxpy_opt_problem

```python
def _solve_cvxpy_opt_problem(self)
```

Internal method that:
1. Constructs the `cvxpy` `Problem` object (if not already created).
2. Calls the solver with configured options.
3. Checks the solution status.
4. Extracts weights from the `cvxpy` Variable.
5. Returns the weight dictionary.

Sources: [pypfopt/base/_base_optimizer.py:280-319]()

### Parameter Management

#### is_parameter_defined

```python
def is_parameter_defined(self, parameter_name: str) -> bool
```

Checks if a named `cvxpy` Parameter exists in the objective or constraints.

Sources: [pypfopt/base/_base_optimizer.py:251-265]()

#### update_parameter_value

```python
def update_parameter_value(self, parameter_name: str, new_value: float) -> None
```

Updates the value of a named Parameter without recreating the optimization problem.

Sources: [pypfopt/base/_base_optimizer.py:266-279]()

### Deep Copy Support

#### deepcopy

```python
def deepcopy(self)
```

Creates a deep copy of the optimizer instance, handling `cvxpy` expression references safely.

Sources: [pypfopt/base/_base_optimizer.py:200-215]()

Sources: [pypfopt/base/_base_optimizer.py:141-660]()

---

## portfolio_performance

A standalone utility function for calculating portfolio performance metrics from weights and input parameters.

```python
def portfolio_performance(
    weights, expected_returns, cov_matrix, verbose=False, risk_free_rate=0.0
)
```

### Parameters and Return Values

| Parameter | Type | Description |
|-----------|------|-------------|
| `weights` | `dict`, `list`, or `np.ndarray` | Portfolio weights |
| `expected_returns` | `np.ndarray` or `pd.Series` | Expected returns (`None` for volatility-only) |
| `cov_matrix` | `np.ndarray` or `pd.DataFrame` | Covariance matrix |
| `verbose` | `bool` | If `True`, prints performance metrics |
| `risk_free_rate` | `float` | Risk-free rate for Sharpe ratio calculation |

**Returns:** `(expected_return, volatility, sharpe_ratio)` tuple.

Sources: [pypfopt/base/_base_optimizer.py:551-660]()

---

## Testing and Validation

The base classes are thoroughly covered by unit tests in `tests/test_base_optimizer.py` and `tests/test_custom_objectives.py`.

Sources: [tests/test_base_optimizer.py:1-310](), [tests/test_custom_objectives.py:1-327]()

---

# Page: Custom Objectives and Constraints

# Custom Objectives and Constraints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pypfopt/exceptions.py](pypfopt/exceptions.py)
- [pypfopt/objective_functions.py](pypfopt/objective_functions.py)
- [tests/test_base_optimizer.py](tests/test_base_optimizer.py)
- [tests/test_custom_objectives.py](tests/test_custom_objectives.py)
- [tests/test_objective_functions.py](tests/test_objective_functions.py)

</details>



## Purpose and Scope

This page provides an advanced guide for creating custom objective functions and constraints within PyPortfolioOpt. It details the integration with the `cvxpy` convex optimization engine [pypfopt/objective_functions.py:31-62](), the scipy-based nonconvex pathway, constraint validation rules, and concrete implementations of custom objectives like logarithmic barriers, deviation risk parity, and the Kelly criterion [tests/test_custom_objectives.py:123-171](). 

For information on base optimizers, see [Base Classes](#5.1). For built-in objective usage, see [Objectives and Constraints](#3.1.1).

---

## Overview of the Custom Optimization API

PyPortfolioOpt offers two optimization pathways for custom problems, matching the underlying mathematical requirements of the problem structure:

| Pathway | Backend | Method | Use Case | Constraint Requirements |
|---------|---------|--------|----------|------------------------|
| **Convex** | cvxpy | `convex_objective()` [tests/test_custom_objectives.py:16-171]() | Convex objectives with linear/convex constraints | Must satisfy Disciplined Convex Programming (DCP) rules |
| **Nonconvex** | scipy | `nonconvex_objective()` [tests/test_custom_objectives.py:172-203]() | Any differentiable objective | No DCP requirements, but prone to local minima |

Both pathways support adding additional objectives via `add_objective()` and constraints via `add_constraint()`.

Sources: [pypfopt/objective_functions.py:31-62](), [tests/test_custom_objectives.py:16-203]()

---

## Architecture: Convex vs Nonconvex Paths

```mermaid
flowchart TB
    User["User Defines Custom Objective"]
    
    subgraph Decision["Optimization Path Selection"]
        ConvexQ{"Is objective convex?"}
    end
    
    User --> ConvexQ
    
    subgraph ConvexPath["Convex Path (cvxpy)"]
        CVXObj["convex_objective()"]
        CVXVar["cp.Variable self._w"]
        CVXExpr["Build cp.Expression from objective"]
        CVXConstr["Apply constraints from self._constraints"]
        CVXAddObj["Add objectives from self._additional_objectives"]
        CVXProb["cp.Problem(Minimize, constraints)"]
        CVXSolve["Solve with CVXPY solver"]
        CVXCheck["Check DCP compliance"]
    end
    
    subgraph NonconvexPath["Nonconvex Path (scipy)"]
        SCIObj["nonconvex_objective()"]
        SCIBounds["Convert weight_bounds"]
        SCIConstr["Convert constraints to scipy format"]
        SCIMin["scipy.optimize.minimize()"]
        SCISolver["SLSQP/COBYLA/BFGS solver"]
        SCILocal["May get stuck in local minima"]
    end
    
    ConvexQ -->|"Yes"| CVXObj
    ConvexQ -->|"No or Unknown"| SCIObj
    
    CVXObj --> CVXVar
    CVXVar --> CVXExpr
    CVXExpr --> CVXAddObj
    CVXAddObj --> CVXConstr
    CVXConstr --> CVXCheck
    CVXCheck -->|"DCP Valid"| CVXProb
    CVXCheck -->|"DCP Invalid"| Error1["OptimizationError"]
    CVXProb --> CVXSolve
    CVXSolve --> Weights["self.weights np.ndarray"]
    
    SCIObj --> SCIBounds
    SCIBounds --> SCIConstr
    SCIConstr --> SCIMin
    SCIMin --> SCISolver
    SCISolver --> SCILocal
    SCILocal --> Weights
```

**Diagram: Convex and Nonconvex Optimization Pathways**

Sources: [pypfopt/objective_functions.py:35-62](), [tests/test_custom_objectives.py:16-203]()

---

## Convex Optimization with cvxpy

### The `convex_objective()` Method

The `convex_objective()` method allows optimization of custom convex objectives using `cvxpy` [tests/test_custom_objectives.py:16-171](). 

Custom objective functions must:
1. Accept a `cvxpy` Variable or numpy array as the first argument `w` [pypfopt/objective_functions.py:35-62]()
2. Return either a float value (for numpy arrays) or a `cp.Expression` (for `cp.Variable`) [pypfopt/objective_functions.py:35-62]()
3. Satisfy DCP rules when using `convex_objective()` [tests/test_custom_objectives.py:81-90]()

Sources: [pypfopt/objective_functions.py:35-62](), [tests/test_custom_objectives.py:16-171]()

### Example: Logarithmic Barrier Objective

```mermaid
graph LR
    subgraph Objective["Logarithmic Barrier"]
        Math["minimize: w'Σw - k·Σlog(w_i)"]
    end
    
    subgraph Code["Implementation"]
        Func["def logarithmic_barrier(w, cov_matrix, k=0.1):<br/>    return cp.quad_form(w, cov_matrix) - k * cp.sum(cp.log(w))"]
    end
    
    subgraph Usage["Usage"]
        Call["ef.convex_objective(logarithmic_barrier, cov_matrix=ef.cov_matrix, k=0.2)"]
    end
    
    Math --> Code
    Code --> Usage
    
    subgraph CVXPYAtoms["cvxpy Atoms Used"]
        QuadForm["cp.quad_form()"]
        Log["cp.log()"]
        Sum["cp.sum()"]
    end
    
    Func --> QuadForm
    Func --> Log
    Func --> Sum
```

**Diagram: Logarithmic Barrier Objective Implementation**

Sources: [tests/test_custom_objectives.py:123-141]()

---

## Nonconvex Optimization with scipy

### The `nonconvex_objective()` Method

When objectives are non-convex or DCP-incompatible, `nonconvex_objective()` utilizes `scipy.optimize.minimize` [tests/test_custom_objectives.py:172-203]().

```python
def test_custom_nonconvex_logarithmic_barrier():
    def logarithmic_barrier(weights, cov_matrix, k=0.1):
        log_sum = np.sum(np.log(weights))
        portfolio_volatility = np.dot(weights.T, np.dot(cov_matrix, weights))
        return portfolio_volatility - k * log_sum
    ef = setup_efficient_frontier()
    w = ef.nonconvex_objective(logarithmic_barrier, objective_args=(ef.cov_matrix, 0.2))
```

Sources: [tests/test_custom_objectives.py:189-201]()

---

## Objective Functions Module

The `objective_functions` module (`pypfopt/objective_functions.py`) implements standard objective calculations designed to support both numpy arrays and `cp.Variable` objects via `_objective_value(w, obj)` [pypfopt/objective_functions.py:35-62]().

| Objective Function | File Path & Line Range | Description |
|---|---|---|
| `_objective_value` | [pypfopt/objective_functions.py:35-62]() | Helper routing between numpy values and `cp.Expression` |
| `portfolio_variance` | [pypfopt/objective_functions.py:64-82]() | Calculates portfolio variance (`cp.quad_form`) |
| `portfolio_return` | [pypfopt/objective_functions.py:84-105]() | Calculates expected portfolio return |
| `sharpe_ratio` | [pypfopt/objective_functions.py:107-136]() | Calculates negative Sharpe ratio |
| `L2_reg` | [pypfopt/objective_functions.py:138-163]() | L2 regularization (`gamma * cp.sum_squares(w)`) |
| `quadratic_utility` | [pypfopt/objective_functions.py:165-196]() | Quadratic utility function |
| `transaction_cost` | [pypfopt/objective_functions.py:198-208]() | Simple turnover transaction cost model |

Sources: [pypfopt/objective_functions.py:35-208](), [tests/test_objective_functions.py:1-135]()

---

## Error Handling and Exceptions

When optimization fails (e.g. `cvxpy` returns a non-optimal status or DCP violations occur), PyPortfolioOpt raises `OptimizationError` [pypfopt/exceptions.py:8-19]().

```python
class OptimizationError(Exception):
    """
    When an optimization routine fails – usually, this means
    that cvxpy has not returned the "optimal" flag.
    """
```

Sources: [pypfopt/exceptions.py:8-19](), [tests/test_base_optimizer.py:81-90](), [tests/test_custom_objectives.py:81-90]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug.md](.github/ISSUE_TEMPLATE/bug.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/help-needed.md](.github/ISSUE_TEMPLATE/help-needed.md)
- [.github/ISSUE_TEMPLATE/installation-error.md](.github/ISSUE_TEMPLATE/installation-error.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/About.rst](docs/About.rst)
- [docs/Contributing.rst](docs/Contributing.rst)
- [docs/Roadmap.rst](docs/Roadmap.rst)

</details>



## Purpose and Scope

This page provides comprehensive information for contributors and developers working on PyPortfolioOpt. It covers the complete development infrastructure including environment setup, tooling, workflows, quality assurance processes, and contribution guidelines. 

For detailed information on specific development subsystems, see the following child pages:
- Project configuration and dependencies: [Project Configuration](#6.1)
- Testing approach and test organization: [Testing Strategy](#6.2)
- GitHub Actions workflows and CI/CD: [CI/CD Pipeline](#6.3)
- Documentation build system: [Documentation System](#6.4)

**Sources:** [README.md:1-471](), [pyproject.toml:1-120](), [.github/workflows/main.yml:1-250](), [docs/index.rst:91-108]()

---

## Development Environment Setup

PyPortfolioOpt uses modern Python development tooling centered on **uv** for fast package management, **pytest** for testing, **ruff** for linting and formatting, and **Sphinx** for documentation generation.

### Installation for Development

The project supports three installation methods for development:

| Method | Command | Use Case |
|--------|---------|----------|
| **Standard editable install** | `pip install -e .` | Basic development with pip |
| **From source with dev dependencies** | `pip install -e ".[dev]"` | Development with testing tools |
| **Full development environment** | `uv pip install -e ".[all_extras,dev]"` | All optional dependencies included |

For contributors making significant modifications, clone the repository directly:

```bash
git clone https://github.com/PyPortfolio/PyPortfolioOpt.git
cd PyPortfolioOpt
```

The development environment requires C++ compiler support. On macOS, install XCode Command Line Tools. On Windows, install Visual Studio Build Tools.

### Development Tools Stack

The following diagram illustrates the primary tools and their interrelations in the development workflow:

```mermaid
graph TB
    subgraph "Package Management"
        UV["uv<br/>Fast package installer<br/>astral-sh/setup-uv@v7"]
    end
    
    subgraph "Code Quality"
        RUFF["ruff<br/>Linter & formatter<br/>tool.ruff in pyproject.toml"]
        PRECOMMIT["pre-commit<br/>Git hook framework<br/>.pre-commit-config.yaml"]
    end
    
    subgraph "Testing"
        PYTEST["pytest>=9.0.2<br/>Testing framework<br/>pyproject.toml:64"]
        COV["pytest-cov<br/>Coverage reporting<br/>pyproject.toml:76"]
        NBMAKE["nbmake<br/>Notebook testing<br/>pyproject.toml:70"]
    end
    
    subgraph "Documentation"
        SPHINX["sphinx<br/>Doc generation<br/>docs/conf.py"]
        RTD["ReadTheDocs<br/>Doc hosting<br/>readthedocs.io"]
    end
    
    subgraph "CI/CD"
        GHA["GitHub Actions<br/>.github/workflows/main.yml"]
    end
    
    UV --> PYTEST
    UV --> RUFF
    UV --> SPHINX
    
    PRECOMMIT --> RUFF
    
    PYTEST --> COV
    PYTEST --> NBMAKE
    
    GHA --> PRECOMMIT
    GHA --> PYTEST
    GHA --> SPHINX
    
    SPHINX --> RTD
```

This setup ensures fast dependency resolution, strict code quality checks, comprehensive test coverage including notebooks, automated documentation generation, and continuous integration workflows.

**Sources:** [pyproject.toml:63-77](), [.github/workflows/main.yml:23-34](), [.github/workflows/main.yml:66-70]()

---

## Development Workflow

The standard development workflow follows these stages:

```mermaid
graph LR
    A["Clone Repository<br/>git clone"] --> B["Create Branch<br/>git checkout -b"]
    B --> C["Make Changes<br/>Edit source files"]
    C --> D["Run pre-commit<br/>pre-commit run"]
    D --> E{"Quality<br/>Checks<br/>Pass?"}
    E -->|No| C
    E -->|Yes| F["Run Tests<br/>pytest ./tests"]
    F --> G{"Tests<br/>Pass?"}
    G -->|No| C
    G -->|Yes| H["Commit & Push<br/>git commit/push"]
    H --> I["Create PR<br/>GitHub Pull Request"]
    I --> J["CI/CD Pipeline<br/>GitHub Actions"]
    J --> K{"All Checks<br/>Pass?"}
    K -->|No| C
    K -->|Yes| L["Merge to main"]
```

### Pre-commit Quality Gates

PyPortfolioOpt enforces code quality through pre-commit hooks that run automatically before each commit. The hooks are configured in `.pre-commit-config.yaml` and execute **ruff** for linting and formatting.

The `ruff` configuration in `pyproject.toml` specifies:

| Configuration    | Value             | Purpose                             |
|------------------|-------------------|-----------------------------------|
| `line-length`    | 88                | Maximum line length (Black-compatible) |
| `target-version` | py311             | Target Python version for syntax  |
| `select`         | ["F", "I"]        | Enable pyflakes errors and import sorting |
| `quote-style`    | "double"          | Enforce double quotes             |
| `known-first-party` | ["pypfopt"]     | First-party package for import sorting |

This ensures consistent code style, error detection, and import organization before code is committed into the repository.

**Sources:** [pyproject.toml:96-120](), [.github/workflows/main.yml:32-51]()

---

## Quality Assurance Pipeline

PyPortfolioOpt implements multi-layered quality assurance through both local pre-commit hooks and comprehensive CI/CD checks:

```mermaid
graph TD
    subgraph "Local Development"
        CODE["Code Changes"]
        PRECOMMIT["pre-commit hooks<br/>ruff linting<br/>ruff formatting"]
        LOCAL_TEST["Local pytest run<br/>pytest ./tests"]
    end
    
    subgraph "GitHub Actions CI"
        TRIGGER["Push/PR Trigger<br/>main.yml:3-9"]
        
        QUALITY["code-quality job<br/>main.yml:16-51"]
        QUALITY_STEPS["• pre-commit on changed files<br/>• ruff linting<br/>• format validation"]
        
        NOSOFTDEPS["test-nosoftdeps job<br/>main.yml:53-92<br/>15 OS/Python combos"]
        
        ALLSOFTDEPS["test-full job<br/>main.yml:93-134<br/>15 OS/Python combos"]
        
        CODECOV["codecov job<br/>main.yml:136-180<br/>Coverage reporting"]
        
        NOTEBOOKS["run-notebook-examples<br/>main.yml:208-251<br/>Jupyter notebook tests"]
    end
    
    CODE --> PRECOMMIT
    PRECOMMIT --> LOCAL_TEST
    LOCAL_TEST --> TRIGGER
    
    TRIGGER --> QUALITY
    QUALITY --> QUALITY_STEPS
    
    QUALITY_STEPS --> NOSOFTDEPS
    QUALITY_STEPS --> CODECOV
    
    NOSOFTDEPS --> ALLSOFTDEPS
    
    QUALITY_STEPS --> NOTEBOOKS
```

This multi-layered pipeline integrates local checks with automated cloud CI workflows that cover:

- Code style and formatting enforcement
- Testing against multiple OS (Ubuntu, macOS, Windows)
- Testing against multiple Python versions (3.10 to 3.14)
- Testing with core and optional dependencies
- Code coverage reporting
- Execution of Jupyter notebook examples

### Test Execution Matrix

| Job               | Operating Systems         | Python Versions                  | Dependencies       | Purpose                       |
|-------------------|--------------------------|--------------------------------|--------------------|-------------------------------|
| `test-nosoftdeps` | ubuntu, macos, windows    | 3.10, 3.11, 3.12, 3.13, 3.14   | Core only          | Test without optional deps    |
| `test-full`       | ubuntu, macos, windows    | 3.10, 3.11, 3.12, 3.13, 3.14   | All extras         | Test full functionality       |
| `codecov`         | ubuntu                   | 3.12                           | Core + coverage tools | Generate coverage report      |
| `run-notebook-examples` | ubuntu             | 3.10-3.14                      | All + notebooks    | Test cookbook example notebooks |

This results in **30 test runs** plus notebook testing on 5 Python versions, ensuring comprehensive validation across environments.

**Sources:** [.github/workflows/main.yml:16-250](), [pyproject.toml:96-120]()

---

## Dependency Management

PyPortfolioOpt organizes dependencies into clearly separated groups defined in `pyproject.toml`:

### Core Dependencies

Core dependencies are minimal, stable, and necessary for basic functionality:

```toml
dependencies = [
    "cvxpy>=1.1.19",
    "numpy>=1.26.0,<3.0.0",
    "pandas>=1.0.0,<4.0.0",
    "scikit-base<0.14.0",
    "scikit-learn>=0.24.1",
    "scipy>=1.3.0",
]
```

### Optional Dependencies

These are grouped by functionality and use case, installed as extras:

| Group           | Dependencies                                 | Install Command                             | Purpose                           |
|-----------------|----------------------------------------------|---------------------------------------------|---------------------------------|
| `all_extras`    | matplotlib, plotly, ecos, cvxopt             | `pip install pyportfolioopt[all_extras]`   | Visualization & additional solvers |
| `dev`           | pytest, yfinance                              | `pip install pyportfolioopt[dev]`          | Development and testing tools   |
| `notebook_test` | nbmake, pytest-rerunfailures                  | `pip install pyportfolioopt[notebook_test]`| Testing Jupyter notebooks       |
| `cov`           | coverage, pytest-cov                          | `pip install pyportfolioopt[cov]`           | Coverage measurement tools      |

**Sources:** [pyproject.toml:33-78]()

---

## Project Metadata and Build System

The `pyproject.toml` file contains project metadata following PEP 621 standards and details the build backend as setuptools:

| Field             | Value                          | Purpose                     |
|-------------------|--------------------------------|-----------------------------|
| `name`            | "pyportfolioopt"               | PyPI package name            |
| `version`         | "1.6.0"                       | Current release version       |
| `requires-python` | ">=3.10,<3.15"                 | Supported Python versions     |
| `license`         | MIT (via LICENSE file)         | Licencing                    |
| `build-backend`   | setuptools.build_meta          | Build system backend          |
| `maintainers`     | Robert Andrew Martin           | Package maintainer            |

The project URLs provide references to resources and host locations:

```toml
[project.urls]
Documentation = "https://pyportfolioopt.readthedocs.io/en/latest/"
Download = "https://pypi.org/project/pyportfolioopt/#files"
Homepage = "https://pyportfolioopt.readthedocs.io/en/latest/"
Repository = "https://github.com/pyportfolio/pyportfolioopt"
```

**Sources:** [pyproject.toml:1-91]()

---

## Code Quality Standards

### Formatting and Linting

- **ruff** is used for both linting and formatting, configured for compatibility with **Black** defaults.
- Enforces max line length of 88 characters and uses double quotes for strings.
- Sorts imports with `isort`-compatible rules given `pypfopt` as the first-party package.
- Only specific rule sets are enabled (`F` for pyflakes and `I` for import sorting).
- Certain files are excluded from linting/formatting:
  - `tests/test_imports.py` (special import validation tests)
  - Jupyter notebooks in the `cookbook/` directory (these are tested separately)

### Type Checking

Although not enforced by CI currently, contributors are encouraged to add type hints to new code in adherence to PEP 484.

**Sources:** [pyproject.toml:96-120](), [README.md:406]()

---

## Testing Philosophy

PyPortfolioOpt follows rigorous testing principles, summarized in the README:

> "Everything that has been implemented should be tested."

The test suite targets near 100% code coverage and uses a realistic set of 20 stock tickers from various sectors and characteristics to verify robustness and correctness. The tickers emphasize:

- Reasonable liquidity
- Diversity in performance and volatility
- Varying lengths of data availability

The test tickers are:

```python
['GOOG', 'AAPL', 'FB', 'BABA', 'AMZN', 'GE', 'AMD', 'WMT', 'BAC', 'GM', 
 'T', 'UAA', 'SHLD', 'XOM', 'RRC', 'BBY', 'MA', 'PFE', 'JPM', 'SBUX']
```

This breadth ensures the testing suite covers edge cases and common real-world scenarios comprehensively.

**Sources:** [README.md:403-426]()

---

## Contribution Process

The contribution process encourages engagement, quality, and transparency through an iterative workflow:

```mermaid
graph TB
    START["Identify Issue<br/>or Feature"]
    
    DISCUSS["Discuss on GitHub Issues<br/>or Discord"]
    
    FORK["Fork Repository<br/>github.com/PyPortfolio/PyPortfolioOpt"]
    
    SETUP["Setup Dev Environment<br/>uv pip install -e '.[dev]'"]
    
    CODE["Implement Changes<br/>Follow code standards"]
    
    TEST["Write/Update Tests<br/>pytest ./tests"]
    
    DOCS["Update Documentation<br/>Docstrings + RST files"]
    
    PRECOMMIT["Run pre-commit<br/>pre-commit run --all-files"]
    
    PR["Create Pull Request<br/>Reference issue number"]
    
    REVIEW["Code Review<br/>Maintainer feedback"]
    
    CI["CI/CD Validation<br/>30+ test combinations"]
    
    MERGE["Merge to main<br/>Thank you!"]
    
    START --> DISCUSS
    DISCUSS --> FORK
    FORK --> SETUP
    SETUP --> CODE
    CODE --> TEST
    TEST --> DOCS
    DOCS --> PRECOMMIT
    PRECOMMIT --> PR
    PR --> REVIEW
    PR --> CI
    REVIEW --> CODE
    CI --> CODE
    REVIEW --> MERGE
    CI --> MERGE
```

Guidelines emphasize:

- Seeking early feedback by opening issues before coding
- Using Black formatting
- Writing unit tests using `pytest`
- Providing documentation consistent with PEP 257 and Sphinx syntax
- Reporting bugs with clear reproducible information

The project maintains a dedicated `CONTRIBUTING.md` file with more details.

**Sources:** [README.md:456-458](), [README.md:52](), [CONTRIBUTING.md:1-47](), [docs/Contributing.rst:1-83]()

---

## Docker Support

The project also offers Docker support for containerized development environments that ensure reproducibility and consistency, especially helpful for Windows users or team settings.

Required tools: `make`, `docker`, and `docker-compose`.

| Command      | Purpose                     |
|--------------|-----------------------------|
| `make build` | Build the Docker container   |
| `make test`  | Run the full test suite inside the container |

This allows developers to work in isolated, controlled environments with all dependencies correctly resolved.

**Sources:** [docs/index.rst:79-82]()

---

## Design Principles

PyPortfolioOpt adheres to key design principles that guide code development and project evolution:

1. **Modularity:** Components designed so they can be swapped out for proprietary or alternative implementations without affecting the whole.
2. **Usability over consistency:** Clear, self-explanatory APIs are preferred, even if some consistency is sacrificed.
3. **Practical applicability:** All features must function correctly with real asset price data.
4. **Comprehensive testing:** Every implemented feature is backed by rigorous testing.
5. **Documentation quality:** Inline documentation is good, but dedicated external documentation (docs, notebooks) is better.
6. **Automated formatting:** All code formatting is handled automatically via Black/ruff to avoid style debates.

This pragmatic approach helps maintain the library’s robustness, ease of contribution, and end-user friendliness.

**Sources:** [README.md:395-406](), [docs/index.rst:181-195]()

---

# Appendix: Linking Natural Language Concepts to Code Entities

### Development Tools and Their Configuration

```mermaid
graph LR
    UV["uv (astral-sh/setup-uv@v7)"] -->|Installs| PYPROJECT["pyproject.toml (dependencies, extras)"]
    UV --> PYTEST["pytest (testing)"]
    UV --> RUFF["ruff (linting/formatting)"]
    UV --> SPHINX["Sphinx (docs/conf.py)"]

    PRECOMMIT["pre-commit (.pre-commit-config.yaml)"] --> RUFF
    PYTEST --> COV["pytest-cov (coverage)"]
    PYTEST --> NBMAKE["nbmake (notebook testing)"]

    GHA["GitHub Actions (.github/workflows/main.yml)"] --> PRECOMMIT
    GHA --> PYTEST
    GHA --> SPHINX
    SPHINX --> RTD["ReadTheDocs Hosting"]
```

### Contribution Process Mapped to Code Entities and Files

```mermaid
graph LR
    ISSUE["GitHub Issues"] --> DISCUSS["Development Discussion"]
    DISCUSS --> FORK["Fork Repository"]
    FORK --> SETUP["Dev Environment Setup (pyproject.toml, uv)"]
    SETUP --> CODE["Code Implementation (src/pypfopt/*)"]
    CODE --> TEST["Write Tests (tests/*)"]
    TEST --> DOCS["Update Documentation (docstrings + docs/*.rst)"]
    DOCS --> PRECOMMIT["Run pre-commit (ruff, pre-commit-config.yaml)"]
    PRECOMMIT --> PR["Create Pull Request"]
    PR --> REVIEW["Code Review by Maintainer"]
    PR --> CI["CI run (.github/workflows/main.yml)"]
    CI --> MERGE["Merge to main branch"]
```

---

This high-level overview equips contributors and developers with the necessary context to effectively participate in PyPortfolioOpt’s development lifecycle, from environment setup to contribution and continuous integration.

# END OF PAGE 6

---

# Page: Project Configuration

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [pyproject.toml](pyproject.toml)
- [tests/test_makefile.py](tests/test_makefile.py)
- [tests/test_readme.py](tests/test_readme.py)

</details>



This document details the configuration and setup of the PyPortfolioOpt project as managed through the modern Python packaging standard file `pyproject.toml`. It covers the project's metadata, dependency architecture, build system, developer tooling integration (like Ruff and pre-commit), and developer workflow via the included Makefile. This page focuses on technical aspects of project configuration facilitating both end users and contributors.

## Project Overview

PyPortfolioOpt adheres to PEP 517/518 packaging standards using a single configuration file `pyproject.toml`. This centralizes metadata, dependency versioning, optional extras, build-system instructions, and tooling setup. The project supports Python versions 3.10 through 3.14, optimizing for maintainability and reproducible builds.

The project is actively maintained by Robert Andrew Martin and targets quantitative finance applications in portfolio optimization.

**Sources:** [pyproject.toml:1-31]()

---

## Project Metadata and Versioning

The metadata is specified under the `[project]` table in `pyproject.toml`:

| Metadata Field   | Value                                     |
|------------------|-------------------------------------------|
| name             | `pyportfolioopt`                          |
| version          | `1.6.0`                                  |
| description      | "Financial portfolio optimization in python" |
| license          | MIT (linked via `LICENSE` file)           |
| maintainers      | Robert Andrew Martin, email provided       |
| authors          | Robert Andrew Martin, email provided       |
| requires-python  | `>=3.10,<3.15`                             |
| keywords         | finance, portfolio, optimization, quant, investing |
| classifiers      | Include Development Status Beta, intended audience for finance/insurance/science, OS independent, Python 3.10-3.14 only |
| urls             | Links for Documentation, Download, Homepage, Repository, and Personal Website |

The version `1.6.0` in `pyproject.toml` is authoritative. This ensures synchronization with CI/CD pipelines, which verify tag matches this version upon releases ([.github/workflows/release.yml:21-32]()).

**Sources:** [pyproject.toml:1-31, 74-85](), [.github/workflows/release.yml:21-32]()

---

## Dependency Management

### Core and Optional Dependencies Architecture

The dependencies are divided into mandatory core dependencies and several optional, extras groups to streamline installation scope.

```mermaid
graph TB
    subgraph CoreDeps["Core Dependencies (Mandatory)"]
        cvxpy["cvxpy >=1.1.19"]
        numpy["numpy >=1.26.0,<3.0.0"]
        pandas["pandas >=1.0.0,<4.0.0"]
        skbase["scikit-base <0.14.0"]
        sklearn["scikit-learn >=0.24.1"]
        scipy["scipy >=1.3.0"]
    end

    subgraph OptionalExtras["Optional Extras"]
        matplotlib["matplotlib >=3.2.0"]
        ecos["ecos >=2.0.14,<2.1"]
        plotly["plotly >=5.0.0,<7"]
        cvxopt["cvxopt (only if python_version < 3.14)"]
    end

    subgraph DevDeps["Development Dependencies"]
        pytest["pytest >=9.0.2"]
        yfinance["yfinance >=1.2.0"]
    end

    subgraph NotebookTestDeps["Notebook Test Dependencies"]
        nbmake["nbmake"]
        pytestrerun["pytest-rerunfailures"]
    end

    CoreDeps --> Package["pyportfolioopt package core functionality"]
    OptionalExtras -.-> Package
    DevDeps -.-> Package
    NotebookTestDeps -.-> Package
```

- **Core dependencies** enforce minimal installations with key libraries like `cvxpy` (optimization), `numpy`, `pandas` (data handling), `scikit-learn` and `scikit-base` (utilities, covariance estimators), and `scipy` (statistics, clustering).
- **Optional dependencies (`all_extras`)** include plotting libraries (`matplotlib`, `plotly`), solver helpers (`ecos`), and fallbacks for older Python versions (`cvxopt`).
- **Dev dependencies** are for contributor workflows and CI, including testing framework (`pytest`) and data downloader (`yfinance`).
- **Notebook test dependencies** provide Jupyter notebook execution and flaky test management tools for continuous integration.

Users can install with core only:
```bash
pip install pyportfolioopt
```
or with all optional packages:
```bash
pip install pyportfolioopt[all_extras]
```
or for development:
```bash
pip install -e ".[dev]"
```

**Sources:** [pyproject.toml:33-72]()

### Installation Variants and Extras Usage

The `optional-dependencies` section in `pyproject.toml` explicitly names:

- `all_extras` (plotting, interactive viz, solver extras)
- `dev` (testing and development)
- `notebook_test` (CI-focused)

Extras installation ensures users can extend capabilities as needed without forcing large installs by default.

**Sources:** [pyproject.toml:44-72]()

---

## Build System Configuration

The `[build-system]` table configures how the project is built:

```mermaid
graph LR
    pyproject["pyproject.toml:build-system"] --> setuptools["setuptools.build_meta"]
    setuptools --> wheel["Wheel (.whl)"]
    setuptools --> sdist["Source Tarball (.tar.gz)"]

    discover["[tool.setuptools.packages.find]"] --> exclude["Exclude: example, tests"]
    exclude --> wheel
    exclude --> sdist
```

- Build backend: `setuptools.build_meta`
- Build requirements: `setuptools >= 78.1.1`
- The setuptools package finder excludes example and test directories to keep distributions slim.
- This setup allows building wheels and source distributions compliant with PEP 517 standards suitable for CI/CD pipelines and PyPI releases.

**Sources:** [pyproject.toml:87-95](), [.github/workflows/release.yml]()

---

## Developer Tooling Configuration

### Ruff: Linting and Formatting

Using the `[tool.ruff]` section in `pyproject.toml`, Ruff is configured for both linting and autoformatting:

| Setting               | Value         | Explanation                    |
|-----------------------|---------------|--------------------------------|
| `line-length`         | 88            | Maximum line length            |
| `target-version`      | py311         | Target Python 3.11 interpreter|
| `exclude`             | tests/test_imports.py, cookbook/*.ipynb | Skip linting in these paths |
| `lint.select`         | ["F", "I"]    | Selected rule sets: Pyflakes, import checks |
| Formatting options    | quote-style: double, indent-style: space, line-ending: auto, skip-magic-trailing-comma: false | Consistent code style |
| isort integration     | known-first-party: ["pypfopt"], combine-as-imports: true, force-sort-within-sections: true | Organized imports recognizing internal libs |

This guarantees consistent code quality and style enforced pre-commit or during development.

**Sources:** [pyproject.toml:96-120]()

---

### pre-commit Integration

The project coordinates with `pre-commit` hooks to automate quality checks on commit:

- Runs TOML and YAML syntax checks
- Runs Ruff linter and formatter hooks with `--fix` modes configured
- Ensures code quality gates before source code is pushed, improving codebase health.

Managed declaratively in `.pre-commit-config.yaml` that references Ruff hooks and other common sanity tests.

**Sources:** [.pre-commit-config.yaml:1-15]()

---

### Makefile: Streamlining Developer Workflow

The `Makefile` provides convenient commands to bootstrap environment, install dependencies, run tests, and format code:

```mermaid
graph TB
    Makefile["Makefile"]
    Makefile --> install_uv["Target: install-uv"]
    Makefile --> install["Target: install"]
    Makefile --> test["Target: test"]
    Makefile --> fmt["Target: fmt"]
    Makefile --> help["Target: help"]

    install_uv --> uv_bin["Downloads and installs uv binaries locally in ./bin"]
    install --> venv["Creates venv via uv and installs all extras frozen"]
    test --> pytest["Runs pytest with coverage and html reports"]
    fmt --> precommit["Runs pre-commit hooks including Ruff"]
    help --> usage_out["Prints target usage and descriptions"]
```

- `install-uv`: Installs the `uv` tool (a modern Python environment manager) locally if not already present
- `install`: Creates isolated Python venv and installs all dependencies including optional extras
- `test`: Executes test suite with coverage and generates HTML reports
- `fmt`: Runs pre-commit hooks and linter fixes for code formatting
- `help`: Lists available targets with explanations for easy reference

This Makefile abstracts complex shell commands and centralizes development tasks consistently.

**Sources:** [Makefile:1-60]()

---

## Integration and Data Flow Summary

```mermaid
flowchart TB
    PYPROJECT["pyproject.toml"]
    MakefileD["Makefile commands"]
    PreCommit["pre-commit Hooks (.pre-commit-config.yaml)"]
    RuffConfig["Ruff lint/format (pyproject.toml)"]
    Setuptools["setuptools (build backend)"]
    CI_CD["GitHub Actions CI/CD workflows"]
    UserInstall["User Pip Install (core/optional/extras)"]
    DevEnv["Development environment & tooling"]

    PYPROJECT -->|defines| Setuptools
    PYPROJECT -->|configures| RuffConfig
    PYPROJECT -->|lists dependencies| UserInstall
    PYPROJECT -->|lists dependencies| DevEnv

    MakefileD -->|bootstrap env, deps, tests, fmt| DevEnv
    PreCommit -->|calls ruff and other hooks| RuffConfig

    CI_CD -->|reads PYPROJECT version and deps| PYPROJECT
    CI_CD -->|runs tests & builds| DevEnv

    UserInstall -->|installs dependencies| DevEnv
```

This diagram bridges the natural language descriptions to code/configuration entities manifest in the `pyproject.toml`, `Makefile`, `pre-commit` config, and CI workflows.

**Sources:** [pyproject.toml:1-120](), [Makefile:1-60](), [.pre-commit-config.yaml:1-15](), [.github/workflows/release.yml:1-119]()

---

# Summary

The PyPortfolioOpt project configuration is rigorously centralized around `pyproject.toml` as the authoritative source for metadata, dependencies, optional extras, and tooling settings, conforming fully to PEP 517/518. The build backend is `setuptools`, and core/optional dependencies clearly separate functionality to keep base installs lean.

Code quality is enforced with Ruff integrated via pre-commit hooks, and a `Makefile` supports common development commands including environment setup, testing, and formatting.

This systematic setup supports robust continuous integration/deployment pipelines and easy onboarding for contributors while providing users flexible installation options.

---

**Sources:**  
- [pyproject.toml:1-120]()  
- [.github/workflows/release.yml:1-119]()  
- [Makefile:1-60]()  
- [.pre-commit-config.yaml:1-15]()

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/resources/spy_prices.csv](tests/resources/spy_prices.csv)
- [tests/resources/stock_prices.csv](tests/resources/stock_prices.csv)
- [tests/resources/weights_hrp.csv](tests/resources/weights_hrp.csv)
- [tests/test_cla.py](tests/test_cla.py)
- [tests/test_imports.py](tests/test_imports.py)
- [tests/test_readme_examples.py](tests/test_readme_examples.py)
- [tests/utilities_for_tests.py](tests/utilities_for_tests.py)

</details>



## Purpose and Scope

This document defines PyPortfolioOpt's comprehensive testing strategy, detailing test organization, fixtures, coverage goals, and platform/version testing matrices. Its primary intent is to ensure the correctness, numerical stability, and compatibility of the portfolio optimization algorithms and related code across multiple environments.

Testing encompasses unit tests for core optimizers, input estimation, custom objectives, post-processing, and validation of examples and notebooks. The strategy also integrates continuous integration with diverse Python versions and operating systems.

For related development infrastructure, see [CI/CD Pipeline](#6.3) and [Project Configuration](#6.1).

**Sources:** [.github/workflows/main.yml:1-231](), [tests/test_efficient_frontier.py:1-1359](), [tests/test_base_optimizer.py:1-310]()

---

## Testing Framework and Core Dependencies

PyPortfolioOpt relies primarily on **pytest** for test execution, combined with tools for coverage and notebook validation:

| Tool         | Purpose                                         | Version constraint |
|--------------|------------------------------------------------|--------------------|
| `pytest`     | Core test framework and runner                  | >=9.0.0            |
| `pytest-cov` | Coverage measurement and reporting              | >=7.0.0            |
| `nbmake`     | Execution and validation of Jupyter notebooks  | Latest             |
| `pre-commit` | Enforces code quality and formatting            | Latest             |

Tests are discovered automatically by pytest using the `test_*.py` naming pattern under the `tests/` directory. All test functions are prefixed with `test_`.

The matplotlib backend is set to non-interactive `Agg` for CI to avoid GUI issues.

**Sources:** [.github/workflows/main.yml:58-59,90-93,131-133]()

---

## Test Suite Organization

The test suite aligns closely with the source code structure, maintaining a modular parallelism between source modules and test files.

```mermaid
graph TB
    subgraph "tests/ Directory"
        Util["utilities_for_tests.py\n(Helpers & Fixtures)"]
        
        subgraph "Core Optimizer Tests"
            EF["test_efficient_frontier.py\n(1360 lines)\nEfficientFrontier class"]
            Base["test_base_optimizer.py\n(311 lines)\nBaseOptimizer & BaseConvexOptimizer"]
            Custom["test_custom_objectives.py\n(Custom Objectives)"]
        end
        
        subgraph "Specialized Optimizer Tests"
            BL["test_black_litterman.py\nBlackLittermanModel"]
            HRP["test_hrp.py\nHRPOpt"]
            CLA["test_cla.py\nCLA"]
            ESemivar["test_efficient_semivariance.py\nEfficientSemivariance"]
            ECVar["test_efficient_cvar.py\nEfficientCVaR"]
            ECDar["test_efficient_cdar.py\nEfficientCDaR"]
        end
        
        subgraph "Input Estimation Tests"
            ER["test_expected_returns.py\nExpected Returns"]
            RM["test_risk_models.py\nCovariance Estimation"]
        end
        
        subgraph "Post-Processing Tests"
            DA["test_discrete_allocation.py\nDiscreteAllocation"]
            Plot["test_plotting.py\nVisualization"]
        end
    end
    
    subgraph "pypfopt/ Source Code"
        EFSource["efficient_frontier.py\nEfficientFrontier"]
        BaseSource["base_optimizer.py\nBaseOptimizer & BaseConvexOptimizer"]
        BLSource["black_litterman.py"]
        HRPSource["hierarchical_portfolio.py"]
        CLASource["cla.py\nCLA"]
        ERSource["expected_returns.py"]
        RMSource["risk_models.py"]
        DASource["discrete_allocation.py"]
        PlotSource["plotting.py"]
    end
    
    Util -.-> EF
    Util -.-> Base
    Util -.-> Custom
    
    EF --> EFSource
    Base --> BaseSource
    BL --> BLSource
    HRP --> HRPSource
    CLA --> CLASource
    ER --> ERSource
    RM --> RMSource
    DA --> DASource
    Plot --> PlotSource
```

Test files are dedicated to focused aspects of the codebase to isolate behaviors and support clean test execution.

**Sources:** [tests/test_efficient_frontier.py:1-10](), [tests/test_base_optimizer.py:1-13](), [tests/test_custom_objectives.py:1-14]()

---

## Test Fixtures and Resource Data

A central utility file, `utilities_for_tests.py`, provides shared test data and helper functions to reduce duplication.

```mermaid
graph LR
    UT["utilities_for_tests.py"]
    GetData["get_data()\nLoad 20-stock prices\nover 7000 days"]
    GetBench["get_benchmark_data()\nLoad SPY price data"]
    GetCaps["get_market_caps()\nHardcoded market caps dict"]
    GetCov["get_cov_matrix()\nLoad covariance matrix CSV"]
    SetupEF["setup_efficient_frontier()\nReturns EfficientFrontier instance"]
    SetupCLA["setup_cla()\nReturns CLA instance"]
    SimpleW["simple_ef_weights()\nAnalytical weight solver"]
    
    UT --> GetData
    UT --> GetBench
    UT --> GetCaps
    UT --> GetCov
    UT --> SetupEF
    UT --> SetupCLA
    UT --> SimpleW
```

- **`get_data()`** loads a DataFrame of historical stock prices from `tests/resources/stock_prices.csv`.
- **`setup_efficient_frontier()`** initializes an `EfficientFrontier` instance using the loaded data's expected returns and covariance matrix.
- **`simple_ef_weights()`** provides an analytical solver used in tests to verify numerical solutions.
- Similar setup functions exist for CLA, EfficientCVaR, EfficientSemivariance, and others, facilitating pre-configured optimizer instances.

These fixtures promote test consistency and maintainability.

**Sources:** [tests/utilities_for_tests.py:16-139](), [tests/test_efficient_frontier.py:1-20]()

---

## Test Execution Workflows

### Local Execution

Developers can run tests locally with:

```bash
pytest ./tests                    # Run all tests
pytest tests/test_efficient_frontier.py      # Run specific file
pytest --cov=./ --cov-report=xml  # Run with coverage reports
pytest tests/test_efficient_frontier.py::test_min_volatility  # Specific test
pytest -vv ./tests                # Verbose output
```

### Test Discovery and Flow

```mermaid
flowchart TD
    Start["Start pytest ./tests"] --> Discover["Discover test modules\n(test_*.py)"]
    Discover --> Collect["Collect test functions\n(test_*)"]
    Collect --> Setup["Initialize fixtures & data"]
    Setup --> Execute["Execute test function\n(assertions)"]
    Execute --> PassFail{"Pass?"}
    PassFail -->|"Yes"| MoreTests{"More tests?"}
    PassFail -->|"No"| Fail["Mark failure & log"]
    Fail --> MoreTests
    MoreTests -->|"Yes"| Setup
    MoreTests -->|"No"| Report["Report summary\n& coverage"]
    Report --> Exit["Exit with 0 or 1"]
```

Tests execute in isolation with fresh fixtures to prevent state cross-contamination.

**Sources:** [.github/workflows/main.yml:90-93,131-133]()

---

## Test Categories and Coverage

The tests cover multiple categories ensuring thorough validation:

### 1. Optimizer Core Tests

These tests validate key optimization algorithms under various scenarios, verifying output types, weight sums, and numerical portfolio performance.

Example from `test_min_volatility()`:

```python
def test_min_volatility():
    ef = setup_efficient_frontier()
    weights = ef.min_volatility()
    assert isinstance(weights, dict)
    assert set(weights.keys()) == set(ef.tickers)
    np.testing.assert_almost_equal(ef.weights.sum(), 1)
    assert all(w >= 0 for w in weights.values())
    np.testing.assert_allclose(
        ef.portfolio_performance(risk_free_rate=0.02),
        (0.150568, 0.159151, 0.820405),
    )
```

**Sources:** [tests/test_efficient_frontier.py:96-108]()

### 2. Constraints and Bounds

Tests ensure user-specified constraints (bounds, sector limits, market neutrality) are respected by optimizers.

Example validations include:

| Constraint          | Validation Approach                  | Reference                   |
|---------------------|-----------------------------------|-----------------------------|
| Weight bounds       | Assert weights within given bounds | [test_efficient_frontier.py:440-451]() |
| Sector constraints  | Sum sector weights, verify ranges | [test_efficient_frontier.py:289-335]() |
| Market neutrality   | Sum of weights near zero           | [test_efficient_frontier.py:859-866]() |

**Sources:** [tests/test_efficient_frontier.py:289-335,440-451,859-866]()

### 3. Numerical Precision

Emphasizes numerical correctness and stability, validating results with strict tolerances and across varying covariances and solvers (e.g., ECOS, OSQP, SCS).

```python
np.testing.assert_allclose(result, expected, rtol=1e-4, atol=1e-6)
```

**Sources:** [tests/test_efficient_frontier.py:104-136,378-384]()

### 4. Regularization and Objectives

Tests adding L2 regularization and transaction costs to ensure they modify the optimization objectives correctly.

```mermaid
graph LR
    BaseOpt["Baseline Optimize\n(no regularization)"] -->|compare| Compare["Assert\nL2 distance reduced"]
    RegOpt["Optimize with L2"] --> Compare
    EqualWeights["Equal weight vector\n(1/n assets)"] --> Compare
```

**Sources:** [tests/test_efficient_frontier.py:190-213,486-511]()

### 5. Alternative Risk Models

Specialized optimizers using semivariance, CVaR, and CDaR are tested for correctness and performance.

**Sources:** [tests/test_efficient_frontier.py:1249-1276]()

### 6. Input Validation and Error Handling

Robust error detection is validated by forcing incorrect inputs and asserting raised exceptions.

```python
def test_efficient_frontier_error():
    ef = setup_efficient_frontier()
    with pytest.raises(ValueError):
        EfficientFrontier(ef.expected_returns[:-1], ef.cov_matrix)
    with pytest.raises(TypeError):
        EfficientFrontier(0.02, ef.cov_matrix)
    with pytest.raises(ValueError):
        EfficientFrontier(ef.expected_returns, None)
```

**Sources:** [tests/test_efficient_frontier.py:1088-1098](), [tests/test_base_optimizer.py:81-90]()

### 7. Solver Compatibility

Checks that optimizers produce consistent results across multiple convex solvers.

```python
@pytest.mark.skipif(not has_ecos, reason="ecos not installed")
def test_min_volatility_different_solver():
    for solver in ["ECOS", "OSQP", "SCS"]:
        ef = setup_efficient_frontier(solver=solver)
        w = ef.min_volatility()
        np.testing.assert_allclose(
            ef.portfolio_performance(risk_free_rate=0.02),
            expected_performance,
            atol=1e-5
        )
```

**Sources:** [tests/test_efficient_frontier.py:110-136]()

### 8. Custom Objectives and Constraints

Extensive tests validate the API for defining custom convex/non-convex objectives, constraints, and equivalence to built-in functions.

**Test patterns:**

- Convex custom objectives: expressions using CVXPY ([test_custom_objectives.py:16-23]())
- Non-convex objectives: user functions with scipy solvers ([test_custom_objectives.py:172-187]())
- Custom convex constraints validations ([test_custom_objectives.py:41-49]())
- Comparison tests ([test_custom_objectives.py:51-63]())

**Sources:** [tests/test_custom_objectives.py:1-327]()

---

## Continuous Integration (CI) Test Matrix

The GitHub Actions CI pipeline enforces testing across:

| Job              | Python Versions       | OS Supported           | Dependency Set                   |
|------------------|----------------------|-----------------------|---------------------------------|
| code-quality     | 3.14 (latest)         | ubuntu-latest          | pre-commit only                 |
| pytest-nosoftdeps | 3.10, 3.11, 3.12, 3.13, 3.14 | ubuntu, macos, windows | core + dev dependencies         |
| pytest           | 3.10, 3.11, 3.12, 3.13, 3.14 | ubuntu, macos, windows | core + dev + all optional extras |
| codecov          | 3.12                  | ubuntu, macos, windows | core + dev + all extras          |
| notebooks         | 3.10 - 3.14           | ubuntu-latest          | core + dev + all_extras + notebook_test |

Total: 38 parallel test runs per push.

```mermaid
graph TD
    CodeQuality["code-quality (pre-commit checks)"]
    CodeQuality --> NoDeps["pytest-nosoftdeps (core tests on matrix)"]
    NoDeps --> Full["pytest (full test suite on matrix)"]
    CodeQuality --> Coverage["codecov (coverage reports)"]
    CodeQuality --> Notebooks["notebooks (Jupyter notebooks in cookbook)"]
```

CI cancels in-progress jobs if a new commit is pushed to the same branch to optimize resource usage.

**Sources:** [.github/workflows/main.yml:1-134,184-231]()

---

## Notebook Testing

Jupyter notebooks located in the `cookbook/` directory are tested as part of the CI to ensure tutorial code remains functional.

- All notebooks with `.ipynb` extension are found and passed to `pytest` via `nbmake` plugin.
- Each notebook is executed fully with a timeout of 3600 seconds.
- Tests are retried up to 3 times for resilience against transient failures.

```yaml
- name: Test notebooks
  run: |
    uv run pytest --reruns 3 --nbmake --nbmake-timeout=3600 -vv cookbook/*.ipynb
```

**Sources:** [.github/workflows/main.yml:218-230]()

---

## Coverage Measurement

Coverage is measured using `pytest-cov` and an XML report is generated.

- Coverage job runs on Python 3.12 across major OS platforms.
- Upload to services like Codecov is configured but currently disabled.
- Coverage emphasizes line, branch, and parameter coverage ensuring each code path is tested.

```yaml
- name: Generate coverage report
  run: |
    pip install pytest pytest-cov
    pytest --cov=./ --cov-report=xml
```

**Sources:** [.github/workflows/main.yml:135-182]()

---

## Writing and Maintaining Tests

### Structure

Tests follow a consistent three-step structure:

1. **Setup:** Prepare data and initialize the object under test.
2. **Execution:** Call the method or function to test.
3. **Assertion:** Verify expected output types, values, and side effects.

Example:

```python
def test_min_volatility():
    ef = setup_efficient_frontier()
    w = ef.min_volatility()
    assert isinstance(w, dict)
    np.testing.assert_almost_equal(ef.weights.sum(), 1)
    assert all(w >= 0 for w in w.values())
```

### Parameterized Tests

`pytest.mark.parametrize` is leveraged to test multiple input variations efficiently.

### Exception and Warning Testing

- Use `pytest.raises` for error handling verification.
- Use `pytest.warns` to check warnings are properly emitted.

### Numerical Tolerance Best Practices

Tolerance levels for floating point comparisons are controlled carefully to avoid flaky tests:

```python
np.testing.assert_allclose(actual, expected, rtol=1e-4, atol=1e-6)
```

### Test Independence

Each test is isolated with dedicated fixtures to ensure no interference or state leakage.

---

## Summary

PyPortfolioOpt's testing strategy offers:

- Comprehensive coverage with hundreds of tests focused on core algorithms, input estimation, constraints, objectives, and robust error handling.
- Modular tests structured around source modules and classes.
- Centralized test fixtures providing consistent data and preconfigured objects.
- Multi-platform, multi-Python version CI matrix with fast-failing and retriable jobs.
- Continuous validation of tutorials via notebook execution.
- Coverage measurement integrated into CI.
- Use of modern testing practices to assure numerical stability and solver compatibility.

This rigorous approach ensures PyPortfolioOpt remains reliable, maintainable, and user-trusted for portfolio optimization tasks.

---

# Testing Strategy to Code Entity Mapping

```mermaid
graph LR
    subgraph "Testing Utilities"
        UT[utilities_for_tests.py]
        UT --> GetData[get_data() returns stock price DataFrame]
        UT --> SetupEF[setup_efficient_frontier() returns EfficientFrontier instance]
        UT --> SimpleW[simple_ef_weights() analytical solver]
    end
    
    subgraph "Test Suites"
        TEF[test_efficient_frontier.py]
        TCLA[test_cla.py]
        TBase[test_base_optimizer.py]
        TCustom[test_custom_objectives.py]
        TNB[test_notebooks (via pytest + nbmake)]
        
        TEF --> |Uses| UT
        TCLA --> |Uses| UT
        TBase --> |Uses| UT
        TCustom --> |Uses| UT
    end
    
    subgraph "Source Modules"
        EF["efficient_frontier.py\nclass EfficientFrontier"]
        CLA["cla.py\nclass CLA"]
        Base["base_optimizer.py\nBaseOptimizer & BaseConvexOptimizer"]
        CustomObjs["objective_functions.py\nCustom objectives"]
    end
    
    TEF --> |Tests| EF
    TCLA --> |Tests| CLA
    TBase --> |Tests| Base
    TCustom --> |Tests| CustomObjs
```

---

# Continuous Integration Structure and Flow

```mermaid
graph TD
    PR["GitHub Pull Request / Push"]
    PR --> CodeQuality["Job: code-quality\n(pre-commit checks)"]
    
    CodeQuality --> NoSoftDeps["Job: pytest-nosoftdeps\n(core tests across OS & Python matrix)"]
    NoSoftDeps --> FullTests["Job: pytest\n(full tests with extras)"]
    
    CodeQuality --> Coverage["Job: codecov\n(coverage reports)"]
    CodeQuality --> NotebookTests["Job: notebooks\n(notebook execution)"]
    
    FullTests & Coverage & NotebookTests --> MergeReady["PR ready to merge"]
```

---

# References and Sources

- [.github/workflows/main.yml](.github/workflows/main.yml:1-231)  
- [tests/utilities_for_tests.py](tests/utilities_for_tests.py:1-140)  
- [tests/test_efficient_frontier.py](tests/test_efficient_frontier.py:1-1360)  
- [tests/test_base_optimizer.py](tests/test_base_optimizer.py:1-311)  
- [tests/test_custom_objectives.py](tests/test_custom_objectives.py:1-328)  
- [tests/test_cla.py](tests/test_cla.py:1-160)  
- [tests/test_readme_examples.py](tests/test_readme_examples.py:1-40)

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [requirements.txt](requirements.txt)
- [tests/test_makefile.py](tests/test_makefile.py)
- [tests/test_readme.py](tests/test_readme.py)

</details>



## Purpose and Scope

This document describes the continuous integration and continuous deployment (CI/CD) infrastructure for PyPortfolioOpt, including the GitHub Actions workflows, code quality checks, testing matrix, and deployment configuration. The CI/CD pipeline ensures code quality, verifies functionality across multiple platforms and Python versions, and automates the release process.

For information about the project's testing strategy and test organization, see [Testing Strategy](#6.2). For details about project structure and dependencies, see [Project Configuration](#6.1).

## Overview

PyPortfolioOpt uses **GitHub Actions** as its CI/CD platform, configured through the workflow file at [.github/workflows/main.yml](). The pipeline executes automatically on every push to the `main` branch and on all pull requests targeting `main`. The system performs multi-stage validation including code quality checks, unit testing across multiple environments, coverage reporting, and notebook validation.

**Sources:** [.github/workflows/main.yml:1-234]()

## Workflow Architecture

The CI/CD pipeline consists of five distinct jobs that execute in a dependency chain to ensure efficient resource usage and fast failure detection.

```mermaid
graph TB
    Trigger["Workflow Triggers<br/>(push to main, PR to main)"]
    
    Trigger --> CodeQuality["code-quality<br/>Pre-commit hooks on changed files"]
    
    CodeQuality --> NoSoftDeps["test-nosoftdeps<br/>Core dependencies only<br/>Matrix: 3 OS × 5 Python versions"]
    CodeQuality --> Coverage["codecov<br/>Coverage report<br/>Matrix: 3 OS × Python 3.12"]
    CodeQuality --> Notebooks["run-notebook-examples<br/>Jupyter notebook tests<br/>Matrix: 5 Python versions"]
    
    NoSoftDeps --> FullTest["test-full<br/>All optional dependencies<br/>Matrix: 3 OS × 5 Python versions"]
    
    FullTest --> Success["Pipeline Success"]
    Coverage --> Success
    Notebooks --> Success
    
    style CodeQuality fill:#f9f9f9,stroke:#333,stroke-width:2px
    style NoSoftDeps fill:#f9f9f9,stroke:#333,stroke-width:2px
    style FullTest fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Job Execution Flow:**
The `code-quality` job runs first and gates all other jobs. The `test-nosoftdeps` job must succeed before `test-full` executes, while `codecov` and `run-notebook-examples` run independently in parallel with the core testing jobs.

**Sources:** [.github/workflows/main.yml:16-234]()

## Concurrency Control

The workflow implements concurrency controls to optimize resource usage and reduce unnecessary job execution:

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true
```

This configuration cancels any in-progress workflow runs for the same branch when a new commit is pushed, preventing redundant testing of outdated code. The concurrency group is scoped by workflow name and git reference.

**Sources:** [.github/workflows/main.yml:12-14]()

## Job Specifications

### Code Quality Checks

The `code-quality` job enforces code formatting and linting standards using pre-commit hooks. This job runs on `ubuntu-latest` with Python 3.14.

```mermaid
graph LR
    Checkout["actions/checkout@v6<br/>Fetch code with full history"]
    InstallUV["astral-sh/setup-uv@v7<br/>Python 3.14"]
    CreateVenv["uv venv"]
    InstallPreCommit["uv pip install pre-commit"]
    GetChangedFiles["git diff<br/>Identify changed files"]
    RunPreCommit["pre-commit run<br/>--files CHANGED_FILES"]
    
    Checkout --> InstallUV
    InstallUV --> CreateVenv
    CreateVenv --> InstallPreCommit
    InstallPreCommit --> GetChangedFiles
    GetChangedFiles --> RunPreCommit
```

**Implementation Details:**
- Uses `git diff` to identify files changed between base and head commits: [.github/workflows/main.yml:35-43]()
- Runs pre-commit only on changed files to minimize execution time: [.github/workflows/main.yml:47-51]()
- Displays diff output on failures for debugging: [.github/workflows/main.yml:48]()
- Pre-commit hooks are configured via Ruff settings in [pyproject.toml:90-114]()

**Ruff Configuration:**
| Setting | Value |
|---------|-------|
| Line length | 88 characters |
| Target version | Python 3.11 |
| Selected rules | `F` (Pyflakes), `I` (isort) |
| Known first-party | `pypfopt` |

**Sources:** [.github/workflows/main.yml:17-51](), [pyproject.toml:90-114]()

### Core Testing (test-nosoftdeps)

The `test-nosoftdeps` job validates that PyPortfolioOpt functions correctly with only core dependencies installed, ensuring the library doesn't inadvertently require optional packages.

**Test Matrix:**
| Dimension | Values |
|-----------|--------|
| Operating Systems | `ubuntu-latest`, `macos-latest`, `windows-latest` |
| Python Versions | `3.10`, `3.11`, `3.12`, `3.13`, `3.14` |
| Total Combinations | 15 (3 OS × 5 Python) |

**Dependency Installation:**
The job installs only the `dev` dependency set, which includes:
```
pytest>=9.0.0
pytest-cov>=7.0.0
yfinance>=0.2.66
```

Plus core dependencies from [requirements.txt:1-6]():
```
cvxpy>=1.1.19
numpy>=1.0.0
pandas>=0.19
scikit-base<0.14.0
scikit-learn>=0.24.1
scipy>=1.3.0
```

**Package Manager:** The workflow uses **uv** (via `astral-sh/setup-uv@v7`) for faster dependency resolution and installation with caching enabled: [.github/workflows/main.yml:67-71]()

**Sources:** [.github/workflows/main.yml:53-93](), [requirements.txt:1-6](), [pyproject.toml:62-66]()

### Full Testing (test-full)

The `test-full` job executes after `test-nosoftdeps` succeeds and runs the complete test suite with all optional dependencies installed.

**Dependencies Installed:**
```bash
uv pip install -e ".[all_extras, dev]" --no-cache
```

The `all_extras` dependency set includes:
| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `matplotlib` | `>=3.2.0` | Static plotting |
| `ecos` | `>=2.0.14,<2.1` | ECOS solver for CVXPY |
| `plotly` | `>=5.0.0,<7` | Interactive plotting |
| `cvxopt` | (Python < 3.14) | CVXOPT solver |

**Matrix Configuration:**
Identical to `test-nosoftdeps` (3 OS × 5 Python versions = 15 combinations) with `fail-fast: false` to ensure all combinations complete even if one fails.

**Environment Variable:**
```bash
MPLBACKEND: Agg
```
This disables interactive matplotlib backends to prevent GUI-related test failures in CI environments: [.github/workflows/main.yml:97-98]()

**Sources:** [.github/workflows/main.yml:94-134](), [pyproject.toml:54-59]()

### Code Coverage (codecov)

The `codecov` job generates test coverage reports and uploads them to Codecov for tracking coverage trends over time.

**Execution Matrix:**
| Dimension | Values |
|-----------|--------|
| Operating Systems | `ubuntu-latest` |
| Python Version | `3.12` (single version) |

**Coverage Generation:**
```bash
uv run pytest --cov=./ --cov-report=xml
```

This generates an XML coverage report using `pytest-cov`, which is then uploaded via `codecov/codecov-action@v5`.

**Current Status:** The Codecov upload step is currently disabled (`if: false` condition at [.github/workflows/main.yml:178]()) but the infrastructure remains in place for future activation.

**Sources:** [.github/workflows/main.yml:135-180]()

### Notebook Testing (run-notebook-examples)

The `run-notebook-examples` job validates that all Jupyter notebooks in the `cookbook/` directory execute successfully without errors. This job is conditionally run only if changes are detected in `cookbook/`, `pypfopt/`, or `pyproject.toml` via the `detect-notebooks-change` job: [.github/workflows/main.yml:209-210]().

```mermaid
graph TD
    DetectChange["detect-notebooks-change<br/>Check for changes in cookbook/, pypfopt/, pyproject.toml"]
    Setup["Setup Python environment<br/>Install dev + all_extras + notebook_test"]
    Test["uv run pytest --nbmake<br/>--reruns 3<br/>--nbmake-timeout=3600<br/>Execute notebooks"]
    
    DetectChange --> Setup
    Setup --> Test
```

**Configuration Details:**
- **Retry Logic:** Each notebook is retried up to 3 times on failure (`--reruns 3`) to handle transient network issues when downloading financial data
- **Timeout:** Each notebook has a 3600-second (1 hour) execution limit
- **Dependency Set:** `notebook_test` includes `nbmake` and `pytest-rerunfailures` packages

**Test Matrix:**
Runs on `ubuntu-latest` across Python versions `3.10`, `3.11`, `3.12`, `3.13`, `3.14`.

**Sources:** [.github/workflows/main.yml:181-234](), [pyproject.toml:69-72]()

## Dependency Management Strategy

PyPortfolioOpt implements a tiered dependency structure to support different use cases:

```mermaid
graph TB
    subgraph "Core Dependencies"
        Core["cvxpy, numpy, pandas<br/>scikit-learn, scipy<br/>scikit-base"]
    end
    
    subgraph "Optional Dependencies"
        AllExtras["all_extras<br/>matplotlib, ecos, plotly, cvxopt"]
        Dev["dev<br/>pytest, pytest-cov, yfinance"]
        NotebookTest["notebook_test<br/>nbmake, pytest-rerunfailures"]
    end
    
    Core --> AllExtras
    Core --> Dev
    Core --> NotebookTest
    
    style Core fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Installation Commands:**
- Minimal install: `pip install pyportfolioopt`
- With optional features: `pip install pyportfolioopt[all_extras]`
- Development install: `pip install pyportfolioopt[dev,all_extras]`
- Notebook testing: `pip install pyportfolioopt[dev,all_extras,notebook_test]`

**Sources:** [pyproject.toml:32-72]()

## Testing Matrix Details

The complete testing matrix validates PyPortfolioOpt across 38 unique environment combinations:

| Job | OS Count | Python Versions | Total Combinations |
|-----|----------|-----------------|-------------------|
| `test-nosoftdeps` | 3 | 5 (3.10-3.14) | 15 |
| `test-full` | 3 | 5 (3.10-3.14) | 15 |
| `codecov` | 1 | 1 (3.12) | 1 |
| `run-notebook-examples` | 1 | 5 (3.10-3.14) | 5 |
| **Total** | - | - | **36** |

**Platform Coverage:**
- **Linux:** `ubuntu-latest` (primary development platform)
- **macOS:** `macos-latest` (validates UNIX-like behavior)
- **Windows:** `windows-latest` (ensures cross-platform compatibility)

**Python Version Support:**
The library officially supports Python 3.10 through 3.14, as declared in [pyproject.toml:22-27]() classifiers.

**Sources:** [.github/workflows/main.yml:53-234](), [pyproject.toml:22-27]()

## Workflow Triggers and Event Handling

The CI/CD pipeline activates on two primary events:

```yaml
on:
  push:
    branches: ["main"]
  pull_request:
    branches: ["main"]
```

**Push Events:**
- Triggered when commits are pushed directly to the `main` branch
- Typically used for releases and hotfixes
- All jobs execute in full

**Pull Request Events:**
- Triggered when a PR is opened, synchronized, or reopened targeting `main`
- Provides feedback before code is merged
- Pre-commit checks run on changed files only

**Sources:** [.github/workflows/main.yml:6-10]()

## Build System Configuration

PyPortfolioOpt uses **setuptools** as its build backend, configured in [pyproject.toml:81-88]():

```toml
[build-system]
build-backend = "setuptools.build_meta"
requires = ["setuptools>=78.1.1"]
```

**Package Discovery:**
The build system excludes test and example directories from distribution packages:
```toml
[tool.setuptools.packages.find]
exclude = ["example", "example.*", "tests", "tests.*"]
```

This ensures that only production code is included in the distributed wheel and source distributions on PyPI.

**Sources:** [pyproject.toml:81-88]()

## CI/CD Pipeline Flow Diagram

The following diagram maps the complete workflow execution from trigger to completion, including all jobs and their dependencies:

```mermaid
stateDiagram-v2
    [*] --> TriggerEvent
    
    TriggerEvent --> CodeQuality: "push/PR to main"
    
    state CodeQuality {
        [*] --> CheckoutCode
        CheckoutCode --> InstallUV_CodeQuality
        InstallUV_CodeQuality --> CreateVenv_CodeQuality
        CreateVenv_CodeQuality --> InstallPreCommit
        InstallPreCommit --> IdentifyChangedFiles
        IdentifyChangedFiles --> RunPreCommit
        RunPreCommit --> [*]
    }
    
    CodeQuality --> PyTestNoSoftDeps: "on success"
    CodeQuality --> CodeCov: "on success"
    CodeQuality --> DetectNotebooksChange: "on success"
    
    state PyTestNoSoftDeps {
        [*] --> CheckoutCode_NoSoftDeps
        CheckoutCode_NoSoftDeps --> InstallUV_NoSoftDeps
        InstallUV_NoSoftDeps --> CreateVenv_NoSoftDeps
        CreateVenv_NoSoftDeps --> InstallDeps_NoSoftDeps
        InstallDeps_NoSoftDeps --> RunPyTest1
        RunPyTest1 --> [*]
    }
    
    PyTestNoSoftDeps --> PyTestFull: "on success"
    
    state PyTestFull {
        [*] --> CheckoutCode_Full
        CheckoutCode_Full --> InstallUV_Full
        InstallUV_Full --> CreateVenv_Full
        CreateVenv_Full --> InstallDeps_Full
        InstallDeps_Full --> RunPyTest2
        RunPyTest2 --> [*]
    }
    
    state CodeCov {
        [*] --> CheckoutCode_Cov
        CheckoutCode_Cov --> InstallUV_Cov
        InstallUV_Cov --> CreateVenv_Cov
        CreateVenv_Cov --> InstallDeps_Cov
        InstallDeps_Cov --> GenerateCoverage
        GenerateCoverage --> UploadCodecov
        UploadCodecov --> [*]
    }
    
    state DetectNotebooksChange {
        [*] --> CheckoutCode_Detect
        CheckoutCode_Detect --> FetchMainBranch
        FetchMainBranch --> CheckForChanges
        CheckForChanges --> [*]
    }

    DetectNotebooksChange --> RunNotebookExamples: "if notebooks changed"
    
    state RunNotebookExamples {
        [*] --> CheckoutCode_Notebooks
        CheckoutCode_Notebooks --> InstallUV_Notebooks
        InstallUV_Notebooks --> CreateVenv_Notebooks
        CreateVenv_Notebooks --> InstallDeps_Notebooks
        InstallDeps_Notebooks --> RunNbmake
        RunNbmake --> [*]
    }
    
    PyTestFull --> Success
    CodeCov --> Success
    RunNotebookExamples --> Success
    
    Success --> [*]
```

**Critical Path:** `TriggerEvent` → `CodeQuality` → `PyTestNoSoftDeps` → `PyTestFull` → `Success`

The critical path represents the minimum sequence of jobs that must complete successfully for a workflow run to pass. Parallel jobs (`CodeCov` and `RunNotebookExamples`) do not block the critical path.

**Sources:** [.github/workflows/main.yml:1-234]()

## Package Manager: UV

The workflow utilizes **uv** as the package manager for faster dependency installation and improved caching:

**Configuration:**
```yaml
- name: Install uv
  uses: astral-sh/setup-uv@v7
  with:
    enable-cache: true
```

**Installation Command Example:**
```bash
uv pip install ".[dev,all_extras]" --no-cache
```

The `UV_SYSTEM_PYTHON: 1` environment variable (used in `release.yml`) instructs uv to use the system Python (installed by `actions/setup-python@v6`) rather than managing its own Python installation. In `main.yml`, `uv venv` is used to create a virtual environment, and `uv pip install` operates within that environment.

**Benefits:**
- Significantly faster dependency resolution compared to pip
- Built-in caching support reduces repeated downloads
- Compatible with existing `pyproject.toml` configuration

**Sources:** [.github/workflows/main.yml:24-28](), [.github/workflows/main.yml:67-71](), [.github/workflows/main.yml:109-112](), [.github/workflows/main.yml:148-152](), [.github/workflows/main.yml:195-199]()

## Failure Handling Strategy

The workflow implements several strategies for handling test failures:

**Fail-Fast Disabled:**
```yaml
strategy:
  matrix:
    ...
  fail-fast: false
```

This setting ensures that all matrix combinations continue executing even if one fails, providing complete visibility into which specific environments have issues: [.github/workflows/main.yml:58](), [.github/workflows/main.yml:100](), [.github/workflows/main.yml:216]().

**Notebook Retry Logic:**
```bash
pytest --reruns 3 --nbmake --nbmake-timeout=3600
```

Notebooks automatically retry up to 3 times on failure, accounting for transient issues like network timeouts when downloading financial data via `yfinance`.

**Codecov Failure Behavior:**
```yaml
with:
  files: ./coverage.xml
  fail_ci_if_error: true
```

When enabled, the Codecov upload will fail the CI run if coverage upload encounters errors, ensuring coverage regressions are caught: [.github/workflows/main.yml:179]().

**Sources:** [.github/workflows/main.yml:58](), [.github/workflows/main.yml:100](), [.github/workflows/main.yml:216](), [.github/workflows/main.yml:179]()

## Continuous Deployment (CD)

The continuous deployment pipeline is managed by the [.github/workflows/release.yml]() workflow. This workflow is triggered automatically when a new GitHub Release is published. Its primary responsibilities are to build Python wheels and source distributions, test them, and then publish them to PyPI.

```mermaid
graph TD
    ReleasePublished["GitHub Release Published"] --> CheckTag["check_tag<br/>Verify tag matches pyproject.toml version"]
    CheckTag --> BuildWheels["build_wheels<br/>Build sdist and wheels"]
    BuildWheels --> TestWheels["test_wheels<br/>Install and test wheels on multiple OS/Python versions"]
    TestWheels --> UploadWheels["upload_wheels<br/>Publish to PyPI"]
    UploadWheels --> CDSuccess["Deployment Success"]
```

**Sources:** [.github/workflows/release.yml:1-119]()

### Check Tag Job

The `check_tag` job ensures that the Git tag used for the release matches the version specified in `pyproject.toml`. This is a critical step to prevent publishing packages with mismatched versions.

**Implementation Details:**
- Uses `actions/checkout@v6` to get the repository code: [.github/workflows/release.yml:13]()
- Uses `actions/setup-python@v6` to set up Python 3.11: [.github/workflows/release.yml:15-17]()
- Extracts the tag name from `github.event.release.tag_name`: [.github/workflows/release.yml:21]()
- Reads the project version from `pyproject.toml` using `tomllib`: [.github/workflows/release.yml:23-27]()
- Compares the extracted tag version with the `pyproject.toml` version and fails if they do not match: [.github/workflows/release.yml:29-32]()

**Sources:** [.github/workflows/release.yml:8-33]()

### Build Wheels Job

The `build_wheels` job is responsible for creating the distributable packages (source distribution and wheels) for PyPI.

**Implementation Details:**
- Uses `actions/checkout@v6`: [.github/workflows/release.yml:40]()
- Installs `uv` with Python 3.11: [.github/workflows/release.yml:42-46]()
- Builds the source distribution (`sdist`) and universal wheels (`--wheel`) using `uv build`: [.github/workflows/release.yml:49-50]()
- Stores the built artifacts in a directory named `wheelhouse`: [.github/workflows/release.yml:50]()
- Uploads the `wheelhouse` directory as a GitHub artifact named "wheels" for subsequent jobs: [.github/workflows/release.yml:56-59]()

**Sources:** [.github/workflows/release.yml:35-59]()

### Test Wheels Job

The `test_wheels` job verifies that the newly built wheels can be installed and that the test suite passes when run against the installed package. This ensures the integrity of the distributed packages.

**Test Matrix:**
| Dimension | Values |
|-----------|--------|
| Operating Systems | `windows-latest`, `ubuntu-latest`, `macos-latest` |
| Python Versions | `3.10`, `3.11`, `3.12`, `3.13`, `3.14` |
| Total Combinations | 15 (3 OS × 5 Python) |

**Implementation Details:**
- Downloads the "wheels" artifact from the `build_wheels` job: [.github/workflows/release.yml:77-80]()
- Identifies the wheel filename dynamically: [.github/workflows/release.yml:85-91]()
- Installs the wheel along with `all_extras` and `dev` dependencies using `pip`: [.github/workflows/release.yml:93-94]()
- Runs the test suite using `pytest`: [.github/workflows/release.yml:99-100]()

**Sources:** [.github/workflows/release.yml:61-101]()

### Upload Wheels Job

The `upload_wheels` job publishes the validated wheels to PyPI. This is the final step in the continuous deployment process.

**Implementation Details:**
- Downloads the "wheels" artifact: [.github/workflows/release.yml:111-114]()
- Uses `pypa/gh-action-pypi-publish@release/v1` to publish the packages from the `wheelhouse/` directory to PyPI: [.github/workflows/release.yml:117-119]()
- Requires `id-token: write` permission for secure authentication with PyPI: [.github/workflows/release.yml:108]()

**Sources:** [.github/workflows/release.yml:102-119]()

## Dependabot Configuration

Dependabot is configured to automatically check for and update dependencies, helping to keep the project secure and up-to-date. The configuration is located in [.github/dependabot.yml]().

```mermaid
graph TD
    Dependabot["Dependabot"]
    Dependabot -- "Daily checks" --> PipEcosystem["package-ecosystem: pip<br/>Directory: /"]
    Dependabot -- "Daily checks" --> GHActionsEcosystem["package-ecosystem: github-actions<br/>Directory: /"]
    
    PipEcosystem --> CreatePR_Pip["Create PR with updates<br/>Prefix: [MNT] [Dependabot]<br/>Label: maintenance"]
    GHActionsEcosystem --> CreatePR_GHA["Create PR with updates<br/>Prefix: [MNT] [Dependabot]<br/>Label: maintenance"]
```

**Configuration Details:**
- **`package-ecosystem: "pip"`**: Monitors Python dependencies defined in `pyproject.toml` or `requirements.txt`.
  - `directory: "/"`: Checks for updates in the root directory.
  - `schedule: interval: "daily"`: Runs daily checks.
  - `commit-message: prefix: "[MNT] [Dependabot]"`: Adds a prefix to commit messages for clarity.
  - `labels: - "maintenance"`: Applies the "maintenance" label to generated pull requests.
- **`package-ecosystem: "github-actions"`**: Monitors GitHub Actions workflow dependencies.
  - `directory: "/"`: Checks for updates in the root directory.
  - `schedule: interval: "daily"`: Runs daily checks.
  - `commit-message: prefix: "[MNT] [Dependabot]"`: Adds a prefix to commit messages.
  - `labels: - "maintenance"`: Applies the "maintenance" label.

**Sources:** [.github/dependabot.yml:1-20]()

## Summary

The PyPortfolioOpt CI/CD pipeline provides comprehensive automated validation through:

1.  **Code Quality Gates:** Pre-commit hooks via Ruff enforce consistent formatting and linting.
2.  **Multi-Stage Testing:** Core tests without optional dependencies followed by full tests.
3.  **Cross-Platform Validation:** Testing across Ubuntu, macOS, and Windows.
4.  **Python Version Coverage:** Support for Python 3.10 through 3.14.
5.  **Notebook Validation:** Automated execution of cookbook examples.
6.  **Coverage Tracking:** Infrastructure for monitoring test coverage trends.
7.  **Automated Deployment:** Building, testing, and publishing to PyPI upon release.
8.  **Dependency Management:** Dependabot ensures dependencies are kept up-to-date.

The pipeline executes numerous unique test combinations on every push and pull request, ensuring high confidence in code quality and compatibility before changes reach the main branch, and automates the release process to PyPI.

**Sources:** [.github/workflows/main.yml:1-234](), [.github/workflows/release.yml:1-119](), [.github/dependabot.yml:1-20]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Citing.rst](docs/Citing.rst)
- [docs/Makefile](docs/Makefile)
- [docs/conf.py](docs/conf.py)
- [readthedocs.yml](readthedocs.yml)

</details>



## Purpose and Scope

This document describes the Sphinx-based documentation system used by PyPortfolioOpt, including configuration, structure, ReadTheDocs integration, and local build procedures. The documentation system transforms RST (reStructuredText) files into HTML pages hosted on ReadTheDocs, providing comprehensive user guides, API reference, and examples.

For information about the CI/CD pipeline that builds and deploys documentation, see [CI/CD Pipeline](#6.3). For project configuration that defines documentation dependencies, see [Project Configuration](#6.1).

---

## Documentation Architecture

PyPortfolioOpt employs a multi-layered documentation strategy with three primary documentation surfaces: the GitHub README for quick starts, Sphinx-generated HTML for comprehensive guides, and Jupyter notebooks for interactive examples.

```mermaid
graph TB
    subgraph "Entry Points"
        README["README.md<br/>GitHub landing page"]
        RTD["ReadTheDocs<br/>pyportfolioopt.readthedocs.io"]
        COOK["cookbook/*.ipynb<br/>Jupyter notebooks"]
    end
    
    subgraph "Source Files"
        RST["docs/*.rst<br/>RST documentation files"]
        CONF["docs/conf.py<br/>Sphinx configuration"]
        PY["pypfopt/*.py<br/>Python source with docstrings"]
    end
    
    subgraph "Build System"
        SPHINX["Sphinx builder<br/>sphinx-build"]
        AUTODOC["sphinx.ext.autodoc<br/>API extraction"]
        MATHJAX["sphinx.ext.mathjax<br/>Math rendering"]
        VIEWCODE["sphinx.ext.viewcode<br/>Source links"]
    end
    
    subgraph "Generated Output"
        HTML["HTML pages<br/>_build/html/"]
        API["API Reference<br/>Auto-generated"]
        SEARCH["Search Index<br/>searchindex.js"]
    end
    
    README -->|"links to"| RTD
    README -->|"links to"| COOK
    
    RST --> SPHINX
    CONF --> SPHINX
    PY --> AUTODOC
    
    AUTODOC --> SPHINX
    MATHJAX --> SPHINX
    VIEWCODE --> SPHINX
    
    SPHINX --> HTML
    SPHINX --> API
    SPHINX --> SEARCH
    
    HTML --> RTD
    API --> RTD
    SEARCH --> RTD
```

Sources: [docs/conf.py:1-193]()

---

## Sphinx Configuration

The Sphinx build system is configured through [docs/conf.py:1-193](), which defines project metadata, extensions, theme, and build options.

### Project Metadata

The configuration file specifies core project information:

| Setting | Value | Location |
|---------|-------|----------|
| **project** | `"PyPortfolioOpt"` | [docs/conf.py:50]() |
| **author** | `"Robert Andrew Martin"` | [docs/conf.py:52]() |
| **copyright** | `"2018, Robert Andrew Martin"` | [docs/conf.py:51]() |
| **version** | `"1.6"` | [docs/conf.py:59]() |
| **release** | `"1.6.0"` | [docs/conf.py:61]() |

### Sphinx Extensions

Three extensions are enabled in [docs/conf.py:33]():

- **`sphinx.ext.autodoc`**: Automatically extracts API documentation from Python docstrings in source code. This enables the auto-generated API reference pages.
- **`sphinx.ext.mathjax`**: Renders mathematical equations using MathJax, essential for portfolio optimization formulas.
- **`sphinx.ext.viewcode`**: Adds links to highlighted source code from API documentation, allowing users to view the implementation directly.

### Theme Configuration

The documentation uses the Read the Docs theme:

```python
html_theme = "sphinx_rtd_theme"
```

This theme provides a responsive design with collapsible sidebar navigation, search functionality, and mobile support. The theme is configured at [docs/conf.py:112]().

### Path Configuration

The configuration adds the parent directory to the Python path at [docs/conf.py:23](), allowing Sphinx to import the `pypfopt` package and extract docstrings:

```python
sys.path.insert(0, os.path.abspath(".."))
```

Sources: [docs/conf.py:1-193]()

---

## RST Documentation Structure

The documentation is organized as a hierarchy of RST files in the `docs/` directory, with `index.rst` serving as the root document.

### Main Documentation Tree

The primary table of contents is defined in `index.rst`. An example of such an entry is `Citing.rst` [docs/Citing.rst:1-24]().

### RST File Structure

Each RST file typically follows this structure:

1. **Title** with underline using `=` characters
2. **Module docstring** (for API pages)
3. **Conceptual explanation** with text, math formulas, and examples
4. **Function/class documentation** using `.. autofunction::` or `.. autoclass::` directives
5. **Code examples** in Python code blocks

```mermaid
graph TD
    INDEX["index.rst<br/>Master document"]
    
    subgraph "Core Documentation"
        UG["UserGuide.rst<br/>Getting started guide"]
        ER["ExpectedReturns.rst<br/>Return estimation"]
        RM["RiskModels.rst<br/>Covariance matrices"]
        MV["MeanVariance.rst<br/>Efficient frontier"]
        GEF["GeneralEfficientFrontier.rst<br/>Objectives & constraints"]
        BL["BlackLitterman.rst<br/>Bayesian views"]
        OO["OtherOptimizers.rst<br/>Alternative methods"]
        POST["Postprocessing.rst<br/>Discrete allocation"]
        PLOT["Plotting.rst<br/>Visualization"]
    end
    
    subgraph "Meta Documentation"
        FAQ["FAQ.rst"]
        ROAD["Roadmap.rst"]
        CITE["Citing.rst"]
        CONTRIB["Contributing.rst"]
        ABOUT["About.rst"]
    end
    
    INDEX --> UG
    INDEX --> ER
    INDEX --> RM
    INDEX --> MV
    INDEX --> GEF
    INDEX --> BL
    INDEX --> OO
    INDEX --> POST
    INDEX --> PLOT
    
    INDEX --> FAQ
    INDEX --> ROAD
    INDEX --> CITE
    INDEX --> CONTRIB
    INDEX --> ABOUT
```

Sources: [docs/Citing.rst:1-24]()

---

## ReadTheDocs Integration

PyPortfolioOpt documentation is hosted on ReadTheDocs at `https://pyportfolioopt.readthedocs.io/en/latest/`. ReadTheDocs provides automated building and hosting of Sphinx documentation directly from the GitHub repository.

### Automatic Builds

ReadTheDocs is configured to automatically rebuild documentation when:

- Code is pushed to the `main` branch
- A new GitHub release is created
- Documentation files (`.rst` files or `conf.py`) are modified

The build status is displayed with a badge.

### Version Management

ReadTheDocs maintains multiple documentation versions:

- **latest**: Built from the `main` branch, represents current development state
- **stable**: Built from the most recent GitHub release tag
- **Version-specific builds**: Built from tagged releases (e.g., `v1.6.0`)

Users can switch between versions using the ReadTheDocs version selector in the bottom-left corner of the documentation.

### Search Functionality

ReadTheDocs provides full-text search across all documentation pages. The search index is automatically generated during the Sphinx build process and stored in `searchindex.js`.

Sources: [readthedocs.yml:1-6]()

---

## README as Documentation Entry Point

The `README.md` file serves as the primary entry point for users discovering the project on GitHub. It provides a condensed version of the documentation with immediate code examples.

### Documentation Links

The README prominently links to the full documentation. It also links to the cookbook (Jupyter notebooks) and release notes, providing multiple pathways into the documentation ecosystem.

### Badge System

The README displays badges that provide quick status information:

- **License**: MIT license badge
- **Package**: PyPI version and Python version compatibility
- **CI/CD**: GitHub Actions workflow status and ReadTheDocs build status
- **Downloads**: Daily, monthly, and cumulative download statistics
- **Code Style**: Black formatter badge
- **Publication**: JOSS article DOI

---

## Building Documentation Locally

Developers can build the documentation locally to preview changes before committing. This section describes the build process and common commands.

### Prerequisites

Documentation dependencies must be installed. These are specified in the project's dependency configuration and include:

- `sphinx`: Core documentation builder
- `sphinx-rtd-theme`: Read the Docs theme
- Python packages that need to be imported for autodoc

### Build Commands

Navigate to the `docs/` directory and use the Sphinx `make` command:

```bash
cd docs/
make html
```

This executes the following workflow:

```mermaid
graph LR
    RST["RST files<br/>docs/*.rst"]
    CONF["conf.py<br/>Configuration"]
    SRC["Source code<br/>pypfopt/*.py"]
    
    SPHINX["sphinx-build<br/>-b html"]
    
    HTML["HTML output<br/>_build/html/"]
    INDEX["index.html<br/>Main page"]
    
    RST --> SPHINX
    CONF --> SPHINX
    SRC --> SPHINX
    
    SPHINX --> HTML
    HTML --> INDEX
```

### Alternative Build Commands

The `docs/Makefile` [docs/Makefile:1-184]() provides several targets for building different output formats and performing maintenance tasks.

| Command | Purpose |
|---------|---------|
| `make html` | Build HTML documentation [docs/Makefile:55-59]() |
| `make clean` | Remove previous build artifacts from `_build/` [docs/Makefile:50-52]() |
| `make singlehtml` | Build a single HTML file [docs/Makefile:66-70]() |
| `make latexpdf` | Build LaTeX files and convert to PDF [docs/Makefile:134-139]() |
| `make linkcheck` | Check all external links for integrity [docs/Makefile:46]() |
| `make doctest` | Run all doctests embedded in the documentation [docs/Makefile:47]() |
| `make help` | Display a list of available build targets [docs/Makefile:22-49]() |

### Viewing Built Documentation

After building, open `docs/_build/html/index.html` in a web browser to view the documentation locally. Changes to RST files require rebuilding to see updates.

### Build Output Location

The HTML files are generated in `docs/_build/html/`. This directory is excluded from version control (typically via `.gitignore`) as it contains generated artifacts that can be rebuilt from source.

Sources: [docs/Makefile:1-184]()

---

## Documentation Workflow

The complete documentation workflow spans from authoring to deployment, involving multiple systems and processes.

```mermaid
graph TB
    subgraph "Authoring"
        DEV["Developer"]
        EDIT_RST["Edit RST files<br/>docs/*.rst"]
        EDIT_DOC["Edit docstrings<br/>pypfopt/*.py"]
        EDIT_README["Edit README.md"]
    end
    
    subgraph "Local Validation"
        LOCAL["make html<br/>Local build"]
        BROWSER["Preview in browser<br/>_build/html/"]
    end
    
    subgraph "Version Control"
        COMMIT["git commit"]
        PUSH["git push"]
        TAG["git tag<br/>vX.Y.Z"]
    end
    
    subgraph "ReadTheDocs"
        WEBHOOK["GitHub webhook<br/>triggers build"]
        RTD_BUILD["ReadTheDocs build<br/>sphinx-build"]
        RTD_DEPLOY["Deploy to<br/>pyportfolioopt.rtd.io"]
    end
    
    subgraph "GitHub Pages"
        GH_RENDER["GitHub renders<br/>README.md"]
        GH_DISPLAY["Display on<br/>github.com"]
    end
    
    DEV --> EDIT_RST
    DEV --> EDIT_DOC
    DEV --> EDIT_README
    
    EDIT_RST --> LOCAL
    EDIT_DOC --> LOCAL
    LOCAL --> BROWSER
    BROWSER -->|"looks good"| COMMIT
    
    EDIT_README --> COMMIT
    
    COMMIT --> PUSH
    PUSH --> TAG
    
    PUSH --> WEBHOOK
    TAG --> WEBHOOK
    WEBHOOK --> RTD_BUILD
    RTD_BUILD --> RTD_DEPLOY
    
    PUSH --> GH_RENDER
    GH_RENDER --> GH_DISPLAY
```

### Workflow Steps

1. **Authoring**: Developers edit documentation files:
   - RST files in `docs/` for comprehensive guides
   - Docstrings in Python source files for API documentation  
   - README.md for the GitHub landing page

2. **Local Validation**: Run `make html` in the `docs/` directory to build and preview changes locally before committing.

3. **Version Control**: Commit changes and push to GitHub. Optionally create a Git tag for a new release.

4. **Automated Build**: ReadTheDocs detects the push via webhook and automatically rebuilds the documentation.

5. **Deployment**: ReadTheDocs deploys the built HTML to `pyportfolioopt.readthedocs.io`. GitHub displays the rendered README.md on the repository page.

### Documentation Review Process

Documentation changes follow the same review process as code changes:

- Pull requests must include documentation updates for new features
- Reviewers verify that documentation builds successfully
- The CI/CD pipeline (see [CI/CD Pipeline](#6.3)) includes documentation build checks

Sources: [docs/conf.py:1-193](), [docs/Makefile:1-184](), [readthedocs.yml:1-6]()

---

## Configuration Reference

### Sphinx Configuration Options

Key configuration options in [docs/conf.py:1-193]():

| Option | Value | Purpose |
|--------|-------|---------|
| `master_doc` | `"index"` | Root document of the documentation tree [docs/conf.py:47]() |
| `source_suffix` | `".rst"` | File extension for source files [docs/conf.py:41]() |
| `exclude_patterns` | `["_build"]` | Directories to exclude from processing [docs/conf.py:78]() |
| `html_theme` | `"sphinx_rtd_theme"` | HTML theme to use [docs/conf.py:112]() |
| `html_static_path` | `[]` | Custom static files (currently empty) [docs/conf.py:141]() |
| `todo_include_todos` | `False` | Do not include TODO items in output [docs/conf.py:105]() |

### Extension Configuration

The three enabled extensions require no additional configuration beyond their inclusion in the `extensions` list at [docs/conf.py:33](). They use default settings:

- **autodoc**: Automatically discovers and documents all public modules, classes, and functions
- **mathjax**: Uses the default MathJax CDN for rendering LaTeX math
- **viewcode**: Links to source code highlighted with Pygments

### Theme Customization

The `sphinx_rtd_theme` is used without customization. The configuration at [docs/conf.py:112]() sets the theme but does not define any theme-specific options via `html_theme_options`, meaning all theme defaults are used.

Sources: [docs/conf.py:1-193]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/BlackLitterman.rst](docs/BlackLitterman.rst)
- [docs/FAQ.rst](docs/FAQ.rst)
- [docs/GeneralEfficientFrontier.rst](docs/GeneralEfficientFrontier.rst)
- [docs/MeanVariance.rst](docs/MeanVariance.rst)
- [pypfopt/black_litterman.py](pypfopt/black_litterman.py)
- [pypfopt/risk_models.py](pypfopt/risk_models.py)
- [tests/test_black_litterman.py](tests/test_black_litterman.py)
- [tests/test_risk_models.py](tests/test_risk_models.py)

</details>



This page provides definitions for key terms and concepts used throughout the PyPortfolioOpt codebase and the domain of portfolio optimization. It aims to clarify technical jargon and provide pointers to relevant code implementations.

## Black-Litterman Model
The Black-Litterman (BL) model is a Bayesian approach to asset allocation that combines a prior estimate of returns (e.g., market-implied returns) with an investor's views on certain assets to produce a posterior estimate of expected returns. This model is implemented in the `BlackLittermanModel` class [pypfopt/black_litterman.py:100-139](). It addresses issues like unstable portfolios resulting from mean-historical returns and allows for incorporating confidence in views.

**Key Components:**
*   **Prior Returns ($\Pi$)**: The initial estimate of expected returns, often market-implied.
*   **Views (Q)**: A vector representing the investor's specific beliefs about asset returns (e.g., "AAPL will return 10%").
*   **Picking Matrix (P)**: A matrix that maps the investor's views to the universe of assets.
*   **Uncertainty Matrix ($\Omega$)**: A diagonal matrix representing the uncertainty or confidence in each view.
*   **Tau ($\tau$)**: A scalar tuning constant that controls the weight given to the views relative to the prior.

The core formula for posterior expected returns is:
$E(R) = [(\tau \Sigma)^{-1} + P^T \Omega^{-1} P]^{-1}[(\tau \Sigma)^{-1} \Pi + P^T \Omega^{-1} Q]$ [docs/BlackLitterman.rst:20-24]()

The posterior covariance matrix is given by:
$\hat{\Sigma} = \Sigma + [(\tau \Sigma)^{-1} + P^T \Omega^{-1} P]^{-1}$ [docs/BlackLitterman.rst:40-43]()

### Black-Litterman Model Flow
```mermaid
graph TD
    A[Market Prices] --> B{market_implied_risk_aversion};
    B --> C[Risk Aversion (delta)];
    C --> D{market_implied_prior_returns};
    D --> E[Prior Returns (Pi)];
    F[Covariance Matrix (Sigma)] --> D;
    G[Market Caps] --> D;
    H[Investor Views (Q)] --> I[BlackLittermanModel];
    J[Picking Matrix (P)] --> I;
    K[View Uncertainty (Omega)] --> I;
    L[Tau (tau)] --> I;
    E --> I;
    F --> I;
    I --> M[Posterior Returns];
    I --> N[Posterior Covariance];
    M --> O[EfficientFrontier];
    N --> O;
    O --> P[Optimized Weights];

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    classDef function fill:#add8e6,stroke:#333,stroke-width:2px;
    class B,D,I,O function;
```
Sources:
- [pypfopt/black_litterman.py:100-139]()
- [docs/BlackLitterman.rst:20-24]()
- [docs/BlackLitterman.rst:40-43]()

## CVaR (Conditional Value-at-Risk)
CVaR, also known as Expected Shortfall, is a measure of tail risk. It quantifies the average of losses that occur on "very bad days," where "very bad" is defined by a confidence level $\beta$. For example, a 10% CVaR at $\beta = 0.95$ means that on the worst 5% of days, the average loss will be 10%. PyPortfolioOpt implements optimization based on CVaR through the `EfficientCVaR` class. The optimization problem for CVaR is formulated as a linear program [docs/GeneralEfficientFrontier.rst:135-143]().

Sources:
- [docs/GeneralEfficientFrontier.rst:100-143]()

## CDaR (Conditional Drawdown at Risk)
CDaR is a risk measure similar to CVaR but focuses on drawdowns. It represents the average of the worst drawdowns experienced by a portfolio over a given period. PyPortfolioOpt provides the `EfficientCDaR` class for optimizing portfolios based on this downside risk measure.

## Discrete Allocation
Discrete allocation is the process of converting continuous portfolio weights (e.g., 0.15 for AAPL) into actionable, whole-number share counts that can actually be purchased. This is crucial for real-world portfolio implementation. The `DiscreteAllocation` class [README.md:141-141]() in PyPortfolioOpt handles this conversion, using methods like greedy algorithms or integer programming.

```python
from pypfopt.discrete_allocation import DiscreteAllocation, get_latest_prices

latest_prices = get_latest_prices(df) # [README.md:143-143]()

da = DiscreteAllocation(cleaned_weights, latest_prices, total_portfolio_value=10000) # [README.md:145-145]()
allocation, leftover = da.greedy_portfolio() # [README.md:146-146]()
```
Sources:
- [README.md:135-163]()

## Efficient Frontier
The efficient frontier is a set of optimal portfolios that offer the highest expected return for a given level of risk, or the lowest risk for a given expected return. In mean-variance optimization, risk is typically measured by portfolio volatility (standard deviation). PyPortfolioOpt's `EfficientFrontier` class [README.md:79-79]() is the primary tool for constructing and optimizing portfolios along this frontier.

Sources:
- [README.md:79-79]()
- [docs/GeneralEfficientFrontier.rst:1-15]()

## HRP (Hierarchical Risk Parity)
Hierarchical Risk Parity (HRP) is a portfolio optimization technique that uses hierarchical clustering to group assets and then allocates weights based on their risk contribution within these clusters. Unlike traditional mean-variance optimization, HRP does not require the inversion of the covariance matrix, making it more robust to noisy covariance estimates. The `HRPOpt` class implements this method.

## L2 Regularization
L2 regularization is a technique used in optimization to penalize large portfolio weights, encouraging a more diversified portfolio with many non-negligible weights. This helps to prevent extreme allocations to a few assets, which can be a common issue in mean-variance optimization. It is added as an objective function to the optimization problem, typically by adding a term proportional to the sum of squared weights ($\sum w_i^2$).

```python
ef = EfficientFrontier(expected_returns, cov_matrix)  # setup
ef.add_objective(objective_functions.L2_reg)  # add a secondary objective [docs/MeanVariance.rst:56-56]()
ef.min_volatility()  # find the portfolio that minimises volatility and L2_reg
```
Sources:
- [docs/MeanVariance.rst:54-58]()
- [docs/MeanVariance.rst:156-171]()

## Market Neutrality
Market neutrality is a portfolio strategy that aims to have zero net exposure to overall market movements. This is typically achieved by having equal long and short positions, or by balancing the beta of the long and short positions. In PyPortfolioOpt, market neutrality can be enforced as a constraint in the optimization problem.

## Omega ($\Omega$)
In the Black-Litterman model, $\Omega$ is the KxK **uncertainty matrix** of views [docs/BlackLitterman.rst:29-29](). It is a diagonal matrix where each diagonal element represents the uncertainty associated with a specific view. A higher value indicates greater uncertainty in that view. PyPortfolioOpt allows for default calculation of $\Omega$ where uncertainty is proportional to asset variance, or via Idzorek's method using view confidences [pypfopt/black_litterman.py:171-176]().

Sources:
- [pypfopt/black_litterman.py:171-176]()
- [docs/BlackLitterman.rst:29-29]()

## Picking Matrix (P)
In the Black-Litterman model, the picking matrix `P` is a KxN matrix that maps the K views to the N assets in the investment universe [docs/BlackLitterman.rst:27-28](). Each row of `P` corresponds to a view, and each column corresponds to an asset. A non-zero entry indicates that an asset is involved in a particular view. For example, for an absolute view on a single asset, the corresponding row in `P` would have a 1 at the asset's position and zeros elsewhere. For relative views, it would have positive and negative entries.

```mermaid
graph TD
    subgraph "Black-Litterman Model"
        A[Asset Universe (N assets)]
        B[Investor Views (K views)]
        P_matrix(P: Picking Matrix)
        B -- "Maps views to assets" --> P_matrix
        P_matrix -- "Defines view scope" --> A
    end
    style P_matrix fill:#add8e6,stroke:#333,stroke-width:2px;
```
Sources:
- [docs/BlackLitterman.rst:27-28]()
- [docs/BlackLitterman.rst:136-145]()

## Semicovariance
Semicovariance is a measure of downside risk, similar to covariance but only considering returns that fall below a certain benchmark (e.g., the mean return or a risk-free rate). It penalizes only negative deviations from the benchmark, reflecting the idea that investors are typically more concerned with downside risk than upside volatility. The `semicovariance` function [pypfopt/risk_models.py:206-213]() calculates the annualised semicovariance matrix.

Sources:
- [pypfopt/risk_models.py:206-213]()
- [docs/GeneralEfficientFrontier.rst:16-21]()

## Sharpe Ratio
The Sharpe Ratio is a measure of risk-adjusted return, calculated as the excess return of an investment over the risk-free rate, divided by its standard deviation (volatility). A higher Sharpe Ratio indicates a better risk-adjusted return. Maximizing the Sharpe Ratio is a common objective in portfolio optimization, implemented by the `max_sharpe()` method in `EfficientFrontier` [README.md:92-92]().

Sources:
- [README.md:92-92]()

## Shrinkage
Shrinkage is a technique used in risk modeling to improve the estimation of the covariance matrix, especially when dealing with a limited number of observations or a large number of assets. It involves combining the sample covariance matrix with a structured target matrix (e.g., a constant variance or constant correlation matrix). This helps to reduce estimation error and improve the stability of the covariance matrix. PyPortfolioOpt implements various shrinkage methods, including Ledoit-Wolf and Oracle Approximating shrinkage, within the `CovarianceShrinkage` class [pypfopt/risk_models.py:157-167]().

Sources:
- [pypfopt/risk_models.py:157-167]()

## Soft Dependencies
Soft dependencies refer to optional libraries or packages that PyPortfolioOpt can use if they are installed, but are not strictly required for the core functionality. For example, `cvxpy` is a soft dependency for convex optimization solvers. The `_check_soft_dependencies` utility [pypfopt/risk_models.py:28-28]() is used to verify if these optional dependencies are present.

Sources:
- [pypfopt/risk_models.py:28-28]()

## Tau ($\tau$)
In the Black-Litterman model, $\tau$ is a scalar tuning constant [docs/BlackLitterman.rst:32-32]() that represents the uncertainty in the prior expected returns. It essentially controls the weight given to the investor's views relative to the market-implied prior. A higher $\tau$ means less confidence in the prior and more reliance on the views. The default value for $\tau$ in `BlackLittermanModel` is 0.05 [pypfopt/black_litterman.py:180-180]().

Sources:
- [pypfopt/black_litterman.py:180-180]()
- [docs/BlackLitterman.rst:32-32]()