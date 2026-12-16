<!-- source: DeepWiki mcp.deepwiki.com · repo dcajasn/Riskfolio-Lib · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.rst](CHANGELOG.rst)
- [README.md](README.md)
- [docs/source/biblio.bib](docs/source/biblio.bib)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/portfolio.rst](docs/source/portfolio.rst)

</details>



Riskfolio-Lib is a Python library designed for quantitative strategic asset allocation and portfolio optimization. It provides a comprehensive framework for implementing mathematically complex portfolio construction models with low effort. The library is built on top of CVXPY and tightly integrated with Pandas data structures, making it suitable for students, academics, and practitioners in the field of financial portfolio management.

This page introduces the core components, architecture, and main capabilities of Riskfolio-Lib, providing a foundation for understanding how its various modules work together to enable sophisticated portfolio optimization strategies.

Sources: [README.md:30-35](), [docs/source/index.rst:55-61]()

## Core Architecture

Riskfolio-Lib is organized into a set of specialized modules that work together to support various portfolio optimization approaches.

### System Architecture Diagram

```mermaid
graph TD
    User["User Application"] --> RiskfolioLib["riskfolio-lib Package"]
    
    subgraph "Core Modules"
        RiskfolioLib --> Portfolio["Portfolio.py<br>Main optimization interface"]
        RiskfolioLib --> HCPortfolio["HCPortfolio.py<br>Hierarchical optimization"]
        RiskfolioLib --> RiskFunctions["RiskFunctions.py<br>Risk measures implementation"]
        RiskfolioLib --> ParamsEstimation["ParamsEstimation.py<br>Statistical estimators"]
        RiskfolioLib --> ConstraintsFunctions["ConstraintsFunctions.py<br>Portfolio constraints"]
        RiskfolioLib --> AuxFunctions["AuxFunctions.py<br>Mathematical utilities"]
    end
    
    subgraph "Visualization and Reporting"
        RiskfolioLib --> PlotFunctions["PlotFunctions.py<br>Visualization tools"]
        RiskfolioLib --> Reports["Reports.py<br>Reporting tools"]
    end
    
    Portfolio --> RiskFunctions: "uses"
    HCPortfolio --> RiskFunctions: "uses"
    Portfolio --> ParamsEstimation: "uses"
    HCPortfolio --> ParamsEstimation: "uses"
    Portfolio --> ConstraintsFunctions: "uses"
    HCPortfolio --> ConstraintsFunctions: "uses"
    Portfolio --> AuxFunctions: "uses"
    RiskFunctions --> AuxFunctions: "uses"
    
    subgraph "External Dependencies"
        RiskfolioLib --> CVXPY["CVXPY<br>Convex optimization"]
        RiskfolioLib --> Pandas["Pandas<br>Data manipulation"]
        RiskfolioLib --> NumPy["NumPy<br>Numerical computation"]
        RiskfolioLib --> Scipy["SciPy<br>Scientific computation"]
        RiskfolioLib --> Matplotlib["Matplotlib<br>Visualization"]
        RiskfolioLib --> Solvers["Optimization Solvers<br>(CLARABEL, MOSEK, etc.)"]
    end
```

Sources: [README.md:36-45](), [README.md:251-268](), [docs/source/index.rst:214-221]()

## Portfolio Optimization Methods

Riskfolio-Lib implements a diverse set of portfolio optimization approaches, each with multiple variations and risk measures.

### Portfolio Optimization Models Diagram

```mermaid
graph TD
    PortfolioOpt["Portfolio Optimization Methods"] --> MeanRisk["Mean-Risk Models<br>Portfolio.optimize()"]
    PortfolioOpt --> RiskParity["Risk Parity Models<br>Portfolio.rp_optimization()"]
    PortfolioOpt --> Hierarchical["Hierarchical Methods<br>HCPortfolio.optimization()"]
    PortfolioOpt --> RobustOpt["Robust Optimization<br>Portfolio.wc_optimization()"]
    
    MeanRisk --> MV["Mean-Variance<br>model='MV'"]
    MeanRisk --> MVaR["Mean-CVaR<br>model='CVaR'"]
    MeanRisk --> MEVaR["Mean-EVaR<br>model='EVaR'"]
    MeanRisk --> MMDD["Mean-MDD<br>model='MDD'"]
    
    RiskParity --> VRP["Vanilla Risk Parity<br>model='Classic'"]
    RiskParity --> RRP["Relaxed Risk Parity<br>model='Relaxed'"]
    RiskParity --> RPCF["Risk Parity with Factor Models"]
    
    Hierarchical --> HRP["Hierarchical Risk Parity<br>HCPortfolio.hrp()"]
    Hierarchical --> HERC["Hierarchical Equal Risk Contribution<br>HCPortfolio.herc()"]
    Hierarchical --> NCO["Nested Clustered Optimization<br>HCPortfolio.nco()"]
    
    RobustOpt --> WCM["Worst-Case Mean-Variance<br>uncertainty parameter"]
    RobustOpt --> BLM["Black-Litterman Models<br>via ParamsEstimation"]
    RobustOpt --> OWA["Ordered Weighted Averaging<br>Portfolio.owa_optimization()"]
```

Sources: [README.md:46-193](), [docs/source/portfolio.rst:29-443](), [CHANGELOG.rst:26-188]()

## Risk Measures

One of Riskfolio-Lib's key strengths is its support for a wide range of risk measures across different categories.

### Risk Measures Taxonomy

```mermaid
graph TD
    RiskFunctions["RiskFunctions.py<br>Implements all risk measures"] --> DispersionRisks["Dispersion Risk Measures"]
    RiskFunctions --> DownsideRisks["Downside Risk Measures"] 
    RiskFunctions --> DrawdownRisks["Drawdown Risk Measures"]
    
    DispersionRisks --> Variance["Standard Deviation<br>model='MV'"]
    DispersionRisks --> MAD["Mean Absolute Deviation<br>model='MAD'"]
    DispersionRisks --> GMD["Gini Mean Difference<br>model='GMD'"]
    DispersionRisks --> KT["Square Root Kurtosis<br>model='SKT'"]
    DispersionRisks --> CVRG["CVaR Range<br>model='CVRG'"]
    DispersionRisks --> TGRG["Tail Gini Range<br>model='TGRG'"]
    DispersionRisks --> EVRG["EVaR Range<br>model='EVRG'"]
    DispersionRisks --> RLVRG["RLVaR Range<br>model='RLVRG'"]
    DispersionRisks --> RG["Range<br>model='RG'"]
    
    DownsideRisks --> SemiDev["Semi Standard Deviation<br>model='MSV'"]
    DownsideRisks --> SemiKurt["Square Root Semi Kurtosis<br>model='SKURT'"]
    DownsideRisks --> FLPM["First Lower Partial Moment<br>model='FLPM'"]
    DownsideRisks --> SLPM["Second Lower Partial Moment<br>model='SLPM'"]
    DownsideRisks --> CVaR["Conditional Value at Risk<br>model='CVaR'"]
    DownsideRisks --> TG["Tail Gini<br>model='TG'"]
    DownsideRisks --> EVaR["Entropic Value at Risk<br>model='EVaR'"]
    DownsideRisks --> RLVaR["Relativistic Value at Risk<br>model='RLVaR'"]
    DownsideRisks --> WR["Worst Realization<br>model='WR'"]
    
    DrawdownRisks --> ADD["Average Drawdown<br>model='ADD'"]
    DrawdownRisks --> UCI["Ulcer Index<br>model='UCI'"]
    DrawdownRisks --> CDaR["Conditional Drawdown at Risk<br>model='CDaR'"]
    DrawdownRisks --> EDaR["Entropic Drawdown at Risk<br>model='EDaR'"]
    DrawdownRisks --> RLDaR["Relativistic Drawdown at Risk<br>model='RLDaR'"]
    DrawdownRisks --> MDD["Maximum Drawdown<br>model='MDD'"]
```

Sources: [README.md:46-81](), [README.md:83-107](), [README.md:116-156](), [docs/source/index.rst:72-105](), [docs/source/index.rst:107-136](), [docs/source/index.rst:138-175]()

## Portfolio Optimization Workflow

The typical workflow for using Riskfolio-Lib involves several steps, from data preparation to final portfolio analysis.

### Optimization Workflow Diagram

```mermaid
flowchart LR
    Returns["Asset Returns DataFrame"] --> PortfolioClass["Portfolio(returns)<br>or HCPortfolio(returns)"]
    PortfolioClass --> ParamEstimation["Parameter Estimation<br>method='hist'/'ewma'/'ledoit'/'bayes'"]
    ParamEstimation --> ConstraintsDef["Define Constraints<br>ConstraintsFunctions module"]
    ConstraintsDef --> OptimizationModel["Select Optimization Model<br>optimize(), rp_optimization(), etc."]
    OptimizationModel --> OptimalWeights["Optimal Portfolio Weights<br>.weights attribute"]
    OptimalWeights --> Analysis["Analysis & Visualization<br>PlotFunctions.plot_frontier(), plot_risk_contrib()"]
```

Sources: [README.md:194-200](), [docs/source/portfolio.rst:29-443]()

## Key Features and Capabilities

Riskfolio-Lib offers a comprehensive set of features for portfolio optimization:

| Feature Category | Key Capabilities |
|-----------------|------------------|
| **Optimization Models** | Mean-Risk Portfolio, Risk Parity, Hierarchical Clustering (HRP/HERC/NCO), Worst-Case Optimization, OWA Portfolio, and more |
| **Risk Measures** | 24+ convex risk measures across dispersion, downside, and drawdown categories |
| **Parameter Estimation** | Historical, EWMA, robust estimation, shrinkage methods (Ledoit-Wolf), Black-Litterman models, Factor models |
| **Constraints** | Linear constraints on assets, tracking error, turnover, number of assets, network-based constraints, risk factor constraints |
| **Visualization** | Efficient frontier, risk contribution, cluster visualization, network plots |
| **Reporting** | Jupyter notebook and Excel reports with performance metrics and portfolio characteristics |
| **Special Features** | Support for short positions, leveraged portfolios, graph-based constraints, and risk contribution constraints |

Sources: [README.md:36-193](), [docs/source/portfolio.rst:29-443](), [docs/source/index.rst:61-212]()

## Programming Model

The Riskfolio-Lib API is centered around two main classes:

1. `Portfolio`: The primary class for portfolio optimization using traditional methods.
2. `HCPortfolio`: A specialized class for hierarchical clustering-based portfolio construction.

### Example Usage Pattern

The typical usage pattern involves creating an instance of `Portfolio` or `HCPortfolio`, setting parameters and constraints, running the optimization, and analyzing the results:

```python
# Create a Portfolio object from asset returns
port = rp.Portfolio(returns=returns)

# Set asset statistics (expected returns and covariance matrix)
port.assets_stats(method='hist')

# Set the optimization model parameters (e.g., mean-variance, minimum risk)
weights = port.optimize(model='MV', rm='MV', obj='MinRisk')

# Visualize the results
rp.PlotFunctions.plot_pie(weights=weights, title='Minimum Variance Portfolio')
```

Each optimization method supports various parameters to customize the model's behavior, risk measures, and constraints.

Sources: [README.md:194-200](), [docs/source/portfolio.rst:456-458]()

## Solver Selection

Since Riskfolio-Lib uses CVXPY for formulating optimization problems, it can leverage various optimization solvers. The choice of solver depends on the mathematical programming technique used to model each risk measure:

| Programming Type | Applicable Risk Measures | Recommended Solvers |
|------------------|--------------------------|---------------------|
| Linear Programming (LP) | MAD, FLPM, CVaR, WR, Range, ADD, CDaR, MDD | CLARABEL, ECOS, MOSEK |
| Second Order Cone Programming (SOCP) | MV, MSV, SLPM, UCI | CLARABEL, ECOS, SCS, MOSEK |
| Semidefinite Programming (SDP) | MV with graph theory, KT, SKT | MOSEK, SCS |
| Exponential Cone Programming (EXP) | EVaR, EVRG, EDaR | CLARABEL, SCS, MOSEK |
| Power Cone Programming (POW) | GMD, TG, TGRG, RLVaR, RLVRG, RLDaR | MOSEK (recommended) |

Sources: [README.md:203-248](), [docs/source/index.rst:215-482]()

## Dependencies and Compatibility

Riskfolio-Lib supports Python 3.9 or higher and depends on several key libraries:

- numpy (≥ 1.24.0)
- scipy (≥ 1.10.0)
- pandas (≥ 2.0.0)
- matplotlib (≥ 3.8.0)
- clarabel (≥ 0.6.0)
- cvxpy (≥ 1.5.2)
- scikit-learn (≥ 1.3.0)
- statsmodels (≥ 0.13.5)
- arch (≥ 7.0)
- xlsxwriter (≥ 3.1.2)
- networkx (≥ 3.0)
- astropy (≥ 5.1)
- pybind11 (≥ 2.10.1)

Sources: [README.md:252-268](), [README.md:270-274]()

## Further Reading

For more details on specific aspects of Riskfolio-Lib, refer to the following pages:

- For installation instructions, see [Getting Started](#1.1)
- For historical development of features, see [Feature History](#1.2)
- For details about individual optimization models, see [Portfolio Optimization Models](#3)
- For information about risk measures, see [Risk Measures](#4)
- For visualization capabilities, see [Visualization and Reporting](#6)

---

