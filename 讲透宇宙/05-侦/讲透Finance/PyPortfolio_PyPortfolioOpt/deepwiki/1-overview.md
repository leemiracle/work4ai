<!-- source: DeepWiki mcp.deepwiki.com · repo PyPortfolio/PyPortfolioOpt · page 1 Overview · fetched 2026-11-12 -->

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

