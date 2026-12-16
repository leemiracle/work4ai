# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/install.rst](docs/source/install.rst)
- [examples/Tutorial 12 - Worst Case Mean Variance Portfolio Optimization.ipynb](examples/Tutorial 12 - Worst Case Mean Variance Portfolio Optimization.ipynb)
- [examples/Tutorial 19 - Mean Entropic Drawdown at Risk (EDaR) Optimization.ipynb](examples/Tutorial 19 - Mean Entropic Drawdown at Risk (EDaR) Optimization.ipynb)
- [requirements.txt](requirements.txt)

</details>



This guide provides an introduction to Riskfolio-Lib, a Python library for making quantitative strategic asset allocation and portfolio optimization. You'll learn how to install the library, set up your environment, and create your first portfolio optimization model.

Riskfolio-Lib is designed to help students, academics, and practitioners build investment portfolios based on mathematically complex models with minimal effort. Built on top of CVXPY and closely integrated with Pandas data structures, it offers a comprehensive suite of portfolio optimization techniques.

## Installation Requirements

Before installing Riskfolio-Lib, ensure your system meets the following requirements:

- Python 3.9 or higher
- Scientific Python distribution recommended (Anaconda or WinPython)

```mermaid
flowchart TD
    A["Prerequisites"] --> B["Python 3.9+"]
    A --> C["Scientific Python Distribution<br>(recommended)"]
    B --> D["Install Riskfolio-Lib"]
    C --> D
    D --> E["Verify Installation"]
```

Sources: [README.md:252-268](), [docs/source/install.rst:29-32]()

## Dependencies

Riskfolio-Lib requires the following dependencies:

| Package | Minimum Version |
|---------|----------------|
| numpy | 1.24.0 |
| scipy | 1.10.0 |
| pandas | 2.0.0 |
| matplotlib | 3.8.0 |
| clarabel | 0.6.0 |
| cvxpy | 1.5.2 |
| scikit-learn | 1.3.0 |
| statsmodels | 0.13.5 |
| arch | 7.0 |
| xlsxwriter | 3.1.2 |
| networkx | 3.0 |
| astropy | 5.1 |
| pybind11 | 2.10.1 |

Sources: [README.md:255-268](), [requirements.txt:1-13](), [docs/source/install.rst:80-93]()

## Installation Steps

Follow these steps to install Riskfolio-Lib:

1. Install Pybind11 first:
   ```
   pip install pybind11
   ```

2. If you don't have CVXPY installed, follow [CVXPY's installation instructions](https://www.cvxpy.org/install/index.html) or install using pip:
   ```
   pip install cvxpy
   ```

3. For Windows users, install Visual Studio Build Tools.

4. Install Riskfolio-Lib:
   ```
   pip install riskfolio-lib
   ```

5. For running examples that use financial data, install yfinance:
   ```
   pip install yfinance
   ```

6. For advanced optimization, you may want to install MOSEK:
   ```
   pip install mosek
   ```
   (Requires a license - academic licenses available at MOSEK's website)

```mermaid
flowchart TD
    A["Install Pybind11"] --> B["Install CVXPY"]
    B --> C["Install Visual Studio Build Tools (Windows only)"]
    C --> D["Install Riskfolio-Lib"]
    D --> E["Install Optional Dependencies<br>(yfinance, MOSEK)"]
```

Sources: [README.md:270-275](), [docs/source/install.rst:38-76]()

## Basic Workflow

The following diagram illustrates the basic workflow for portfolio optimization using Riskfolio-Lib:

```mermaid
flowchart LR
    A["Input Data<br>(Asset Returns)"] --> B["Portfolio Object"]
    B --> C["Asset Statistics<br>Estimation"]
    C --> D["Portfolio Optimization"]
    D --> E["Optimal Weights"]
    E --> F["Risk Analysis<br>& Visualization"]
```

Sources: [examples/Tutorial 12 - Worst Case Mean Variance Portfolio Optimization.ipynb:40-62](), [examples/Tutorial 12 - Worst Case Mean Variance Portfolio Optimization.ipynb:408-421]()

## Your First Portfolio Optimization

Let's walk through a simple example of portfolio optimization:

### 1. Import Required Libraries

```python
import numpy as np
import pandas as pd
import riskfolio as rp
```

### 2. Prepare Your Data

You'll need a DataFrame with asset returns. In this example, we'll download data from Yahoo Finance using yfinance:

```python
import yfinance as yf

# Date range
start = '2016-01-01'
end = '2019-12-30'

# Tickers of assets
assets = ['JCI', 'TGT', 'CMCSA', 'CPB', 'MO', 'APA', 'MMC', 'JPM',
          'ZION', 'PSA', 'BAX', 'BMY', 'LUV', 'PCAR', 'TXT', 'TMO',
          'DE', 'MSFT', 'HPQ', 'SEE', 'VZ', 'CNP', 'NI', 'T', 'BA']

# Downloading data
data = yf.download(assets, start=start, end=end)
data = data.loc[:,('Adj Close', slice(None))]
data.columns = assets

# Calculating returns
Y = data[assets].pct_change().dropna()
```

### 3. Create a Portfolio Object

The core of Riskfolio-Lib is the `Portfolio` class, which you'll use to build and optimize your portfolio:

```python
# Building the portfolio object
port = rp.Portfolio(returns=Y)

# Select methods to estimate input parameters
method_mu = 'hist'  # Method to estimate expected returns based on historical data
method_cov = 'hist'  # Method to estimate covariance matrix based on historical data

# Estimate input parameters
port.assets_stats(method_mu=method_mu, method_cov=method_cov)
```

### 4. Optimize Your Portfolio

Once your portfolio is set up, you can optimize it using various models and risk measures:

```python
# Define optimization parameters
model = 'Classic'  # Classic (historical), BL (Black Litterman) or FM (Factor Model)
rm = 'MV'          # Risk measure: Variance (MV), Semi Variance, CVaR, etc.
obj = 'Sharpe'     # Objective function: MinRisk, MaxRet, Utility or Sharpe
hist = True        # Use historical scenarios for risk measures
rf = 0             # Risk free rate
l = 0              # Risk aversion factor (only for 'Utility' objective)

# Perform the optimization
w = port.optimization(model=model, rm=rm, obj=obj, rf=rf, l=l, hist=hist)

# Display optimal weights
print(w.T)
```

### 5. Visualize Your Results

Riskfolio-Lib provides various visualization functions to analyze your portfolio:

```python
# Plotting portfolio composition
import matplotlib.pyplot as plt
ax = rp.plot_pie(w=w, title='Optimal Portfolio Weights', others=0.05, nrow=25, cmap='tab20')
plt.show()
```

```mermaid
graph TD
    subgraph "Core Optimization Flow"
        A["rp.Portfolio"] --> B["port.assets_stats"]
        B --> C["port.optimization"]
        C --> D["Optimal Weights"]
    end
    
    subgraph "Parameters"
        E["method_mu (return estimation)"] --> B
        F["method_cov (covariance estimation)"] --> B
        G["model (optimization model)"] --> C
        H["rm (risk measure)"] --> C
        I["obj (objective function)"] --> C
    end
    
    subgraph "Visualization"
        D --> J["rp.plot_pie"]
        D --> K["rp.plot_risk_con"]
        D --> L["rp.plot_frontier"]
    end
```

Sources: [examples/Tutorial 12 - Worst Case Mean Variance Portfolio Optimization.ipynb:40-299](), [examples/Tutorial 12 - Worst Case Mean Variance Portfolio Optimization.ipynb:408-433]()

## Key Components of Riskfolio-Lib

The library offers several key components for portfolio optimization:

```mermaid
graph TD
    subgraph "Main Classes"
        A["Portfolio"] --> B["HCPortfolio"]
        
        A --> E["Risk Measures"]
        B --> E
        A --> F["Parameter Estimation"]
        B --> F
        A --> G["Constraints Functions"]
        B --> G
        A --> H["Plotting Functions"]
        B --> H
    end
    
    subgraph "Risk Measures"
        E --> I["Dispersion (MV, MAD, GMD)"]
        E --> J["Downside (CVaR, EVaR, etc.)"]
        E --> K["Drawdown (MDD, CDaR, etc.)"]
    end
    
    subgraph "Portfolio Models"
        L["Mean-Risk"] --> A
        M["Risk Parity"] --> A
        N["Hierarchical"] --> B
        O["Robust"] --> A
    end
```

Sources: [README.md:37-192]()

## Choosing a Solver

Since Riskfolio-Lib is built on top of CVXPY, you can use various solvers for optimization problems. The table below shows which solvers are appropriate for different risk measures:

| Risk Measure | LP | QP | SOCP | SDP | EXP | POW |
|--------------|---|---|------|-----|-----|-----|
| Variance (MV) | | | X | X* | | |
| Mean Absolute Deviation (MAD) | X | | | | | |
| Semi Variance (MSV) | | | X | | | |
| Conditional Value at Risk (CVaR) | X | | | | | |
| Entropic Value at Risk (EVaR) | | | | | X | |
| Maximum Drawdown (MDD) | X | | | | | |

*When SDP graph theory constraints are included

For risk measures that use power cone constraints (marked with POW), it's recommended to use MOSEK as the solver.

Sources: [README.md:203-249]()

## Next Steps

Now that you've installed Riskfolio-Lib and learned the basics, you might want to explore:

1. **Documentation**: Visit the [official documentation](https://riskfolio-lib.readthedocs.io/) for in-depth information.

2. **Tutorials**: Check the examples directory in the repository for more advanced use cases.

3. **Risk Measures**: Explore the various risk measures available in Riskfolio-Lib. For more information, see [Risk Functions](#4).

4. **Portfolio Models**: Try different portfolio optimization models. For more details, see [Portfolio Models](#3).

5. **Parameter Estimation**: Learn about different methods for estimating expected returns and covariance matrices. See [Parameters Estimation](#5.3).

6. **Visualization**: Discover the various visualization tools available. See [Plot Functions](#6.1).

Sources: [README.md:195-201](), [docs/source/index.rst:538-556]()

---

# Page: Feature History

# Feature History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.rst](CHANGELOG.rst)
- [docs/source/biblio.bib](docs/source/biblio.bib)
- [docs/source/portfolio.rst](docs/source/portfolio.rst)

</details>



This page documents the chronological evolution of Riskfolio-Lib's features and capabilities from its initial release through its major versions. It highlights key additions, significant enhancements, and the overall development trajectory of the library. For information about getting started with the latest version, see [Getting Started](#1.1).

## Evolution Timeline

The following diagram illustrates the major version releases of Riskfolio-Lib and their key feature additions:

```mermaid
timeline
    title Riskfolio-Lib Feature Evolution Timeline
    section Initial Releases
        v0.0.1 : Mean-risk optimization
               : 10 risk measures
               : Black-Litterman model
        v0.0.5 : Risk Parity optimization
        v0.0.6-v0.0.7 : Worst Case optimization
                       : Uncertainty sets
                       : Ulcer Index
    section Early Development
        v0.1.0-v0.1.5 : Entropic VaR
                       : Reports module
                       : Return constraints
        v0.2.0 : Kelly Criterion optimization
               : Dollar neutral portfolios
        v0.3.0-v0.4.0 : Hierarchical Risk Parity (HRP)
                       : Hierarchical Equal Risk Contribution (HERC)
                       : Clustering visualization
    section Major Redesign
        v1.0.0 : Interface redesign
               : HRP with constraints
               : Network visualization
    section Advanced Features
        v2.0.0 : Nested Clustered Optimization
               : Relaxed Risk Parity
        v3.0.0 : OWA Portfolio optimization
               : Additional risk measures
        v4.0.0-v4.4.0 : Kurtosis optimization
                       : Relativistic measures
                       : L-moments
    section Performance & Networks
        v5.0.0 : Network constraints
               : C++ performance enhancements
        v6.0.0-v6.3.0 : Risk factor optimization
                       : NEA calculations
                       : Clustering enhancements
        v7.0.0 : Risk contribution constraints
               : Range risk measures
               : Brinson Attribution
```

Sources: [CHANGELOG.rst:1-289]()

## Portfolio Optimization Models

Riskfolio-Lib has significantly expanded its portfolio optimization capabilities across versions. The following table shows the evolution of major optimization models:

| Version | Portfolio Model | Description |
|---------|----------------|-------------|
| v0.0.1 | Mean-Risk Optimization | Initial implementation with 10 risk measures |
| v0.0.5 | Risk Parity | Optimization for 7 convex risk measures |
| v0.0.6 | Worst Case Mean-Variance | Using box and elliptical uncertainty sets |
| v0.2.0 | Kelly Criterion (Log-Optimal) | Logarithmic Mean Risk optimization |
| v0.3.0 | Hierarchical Risk Parity (HRP) | Tree-based portfolios using hierarchical clustering |
| v0.3.0 | Hierarchical Equal Risk Contribution (HERC) | Risk contribution equalization within clusters |
| v0.4.0 | HERC2 | HERC with equal weights within clusters |
| v1.0.0 | Constrained HRP | Added weight constraints to HRP |
| v2.0.0 | Nested Clustered Optimization (NCO) | Four objective functions with clustering |
| v2.0.0 | Relaxed Risk Parity | Risk parity with additional flexibility |
| v3.0.0 | OWA Portfolio | Ordered Weighted Averaging portfolios |
| v4.0.0 | Kurtosis and Semi-Kurtosis | Parametric approach for higher moments |
| v6.0.0 | Risk Factor Parity | Based on explicit risk factors and principal components |

Sources: [CHANGELOG.rst:26-189](), [docs/source/portfolio.rst:25-432]()

The following diagram shows the evolution of portfolio optimization models in Riskfolio-Lib:

```mermaid
graph TD
    subgraph "Initial Methods (v0.0.1-v0.0.7)"
        MeanRisk["Mean-Risk Models"]
        RiskParity["Risk Parity"]
        WC["Worst Case Optimization"]
    end
    
    subgraph "Logarithmic Models (v0.2.0)"
        Kelly["Kelly Criterion"]
    end
    
    subgraph "Hierarchical Methods (v0.3.0+)"
        HRP["Hierarchical Risk Parity"]
        HERC["Hierarchical Equal Risk Contribution"]
        HERC2["HERC with Equal Weights"]
        HRPConst["HRP with Constraints"]
        NCO["Nested Clustered Optimization"]
    end
    
    subgraph "Advanced Models (v2.0.0+)"
        RRP["Relaxed Risk Parity"]
        OWA["OWA Portfolio"]
        Kurt["Kurtosis Optimization"]
        RF["Risk Factor Parity"]
    end
    
    MeanRisk --> Kelly
    MeanRisk --> HRP
    RiskParity --> HERC
    RiskParity --> RRP
    HRP --> HRPConst
    HRP --> NCO
    HERC --> HERC2
    WC --> OWA
    MeanRisk --> Kurt
    RiskParity --> RF
```

Sources: [CHANGELOG.rst:96-164](), [docs/source/portfolio.rst:141-189]()

## Risk Measures Evolution

The library began with 10 risk measures and has continually expanded to include more sophisticated measures. The following diagram shows this evolution:

```mermaid
graph TD
    subgraph "Initial Risk Measures (v0.0.1)"
        StdDev["Standard Deviation"]
        MAD["Mean Absolute Deviation"]
        SemiDev["Semi Deviation"]
        VaR["Value at Risk"]
        CVaR["Conditional VaR"]
        WR["Worst Realization"]
        ADD["Average Drawdown"]
        CDaR["Conditional Drawdown at Risk"]
        MaxDD["Maximum Drawdown"]
        LPMM["Lower Partial Moments"]
    end
    
    subgraph "Added in v0.0.7"
        UI["Ulcer Index"]
    end
    
    subgraph "Added in v0.1.0-v0.1.2"
        EVaR["Entropic Value at Risk"]
        EDaR["Entropic Drawdown at Risk"]
    end
    
    subgraph "Added in v3.0.0"
        GMD["Gini Mean Difference"]
        TG["Tail Gini"]
        Range["Range"]
        CVaRR["CVaR Range"]
        TGR["Tail Gini Range"]
    end
    
    subgraph "Added in v4.0.0-v4.1.0"
        Kurt["Kurtosis"]
        SKurt["Semi Kurtosis"]
        RVaR["Relativistic VaR"]
        RDaR["Relativistic Drawdown at Risk"]
        LMom["Higher L-moments"]
    end
    
    subgraph "Added in v7.0.0"
        EVaRR["EVaR Range"]
        RLVaRR["RLVaR Range"]
    end
    
    StdDev --> GMD
    CVaR --> TG
    CVaR --> EVaR
    CVaR --> RVaR
    CVaR --> CVaRR
    TG --> TGR
    EVaR --> EVaRR
    RVaR --> RLVaRR
    CDaR --> EDaR
    CDaR --> RDaR
    StdDev --> Kurt
```

Sources: [CHANGELOG.rst:26-33](), [CHANGELOG.rst:139-145](), [docs/source/portfolio.rst:105-131]()

## Performance Enhancements

Throughout its development, Riskfolio-Lib has introduced various performance optimizations to improve computational efficiency:

| Version | Enhancement | Description |
|---------|-------------|-------------|
| v3.1.0 | OWA Reformulation | Faster calculations for OWA portfolio optimization |
| v3.2.0 | Drawdown Reformulations | Speed improvements for drawdown-based models |
| v4.0.0 | C++ Kurtosis Functions | Faster kurtosis model calculations |
| v5.0.0 | C++ Linear Algebra | Using Eigen and Spectra libraries for speed improvements |
| v6.0.0 | Risk Measure Reformulations | New formulations of GMD, Tail Gini, Range, etc. |
| v6.2.0 | Vectorized Matrix Operations | Improved calculation speed for matrix functions |

Sources: [CHANGELOG.rst:52-56](), [CHANGELOG.rst:68-71](), [CHANGELOG.rst:115-130]()

```mermaid
graph TD
    subgraph "Computational Improvements"
        direction LR
        CPP["C++ Implementation<br>(v4.0.0, v5.0.0)"]
        Reformulations["Mathematical<br>Reformulations<br>(v3.1.0, v3.2.0, v6.0.0)"]
        Vectorization["Vectorized<br>Operations<br>(v6.2.0)"]
        
        CPP --> Performance["Improved<br>Performance"]
        Reformulations --> Performance
        Vectorization --> Performance
    end
    
    subgraph "Implementation Areas"
        Kurtosis["Kurtosis<br>Calculations"]
        Linear["Linear<br>Algebra"]
        RiskMeasures["Risk<br>Measures"]
        Matrix["Matrix<br>Operations"]
        
        CPP --> Kurtosis
        CPP --> Linear
        Reformulations --> RiskMeasures
        Vectorization --> Matrix
    end
```

Sources: [CHANGELOG.rst:52-56](), [CHANGELOG.rst:77-82](), [CHANGELOG.rst:115-118]()

## Hierarchical and Network Methods

A significant development trend in Riskfolio-Lib has been the incorporation of hierarchical clustering and network theory into portfolio optimization:

```mermaid
graph TD
    subgraph "Hierarchical Methods"
        HRP["Hierarchical Risk Parity<br>(v0.3.0)"]
        HERC["Hierarchical Equal Risk<br>Contribution (v0.3.0)"]
        Constraints["Hierarchical Methods<br>with Constraints (v1.0.0, v4.2.0)"]
    end
    
    subgraph "Network Methods"
        MST["Minimum Spanning Tree<br>(v1.0.0)"]
        PMFG["Planar Maximally<br>Filtered Graph (v1.0.0)"]
        NetworkConst["Network Constraints<br>(v5.0.0)"]
        DendConst["Dendrogram Constraints<br>(v5.0.0)"]
        NEA["Number of Effective Assets<br>& Average Centrality (v6.3.0)"]
    end
    
    subgraph "Clustering Enhancements"
        Codependence["Codependence Measures<br>(Kendall, Gerber, etc.)"]
        Silhouette["Standardized Silhouette<br>Score (v6.1.0)"]
    end
    
    HRP --> Constraints
    HERC --> Constraints
    MST --> NetworkConst
    PMFG --> NetworkConst
    NetworkConst --> NEA
    Codependence --> Silhouette
```

Sources: [CHANGELOG.rst:162-164](), [CHANGELOG.rst:76-82](), [CHANGELOG.rst:42-48](), [CHANGELOG.rst:60-62]()

## Visualization and Reporting

The library's visualization capabilities have evolved significantly:

| Version | Feature | Description |
|---------|---------|-------------|
| v0.1.0 | Reports Module | For Jupyter Notebook and Excel reports |
| v0.1.0 | plot_table | Function to display portfolio indicators |
| v0.2.0 | plot_bar | For portfolios with negative weights |
| v0.3.0 | plot_clusters & plot_dendrogram | Visualization of hierarchical clusters |
| v1.0.0 | Network Plots | MST and PMFG network visualization |
| v5.0.0 | Graph-Asset Relationship | Visualize network constraints |
| v6.0.0 | Risk Factor Contribution | Visualization for risk factors |

Sources: [CHANGELOG.rst:228-235](), [CHANGELOG.rst:176-186](), [CHANGELOG.rst:80-81](), [CHANGELOG.rst:70-71]()

## Key Milestones

Throughout its development, Riskfolio-Lib has reached several significant milestones:

1. **Initial Release (v0.0.1)** - Mean-risk optimization with 10 risk measures, Black-Litterman model, and risk factor models.

2. **Interface Redesign (v1.0.0)** - Major redesign of the library interface, making it more consistent with `import riskfolio` for all functions.

3. **Hierarchical Methods (v0.3.0-v2.0.0)** - Introduction and expansion of hierarchical portfolio construction techniques (HRP, HERC, NCO).

4. **Advanced Risk Measures (v3.0.0)** - Significant expansion of risk measures including Gini Mean Difference, Tail Gini, Range measures.

5. **Higher Moments (v4.0.0)** - Introduction of portfolio optimization based on higher statistical moments (Kurtosis).

6. **Network Integration (v5.0.0)** - Incorporation of network theory into portfolio construction with network constraints.

7. **Performance Optimization (v5.0.0-v6.2.0)** - Major speed improvements using C++ and reformulated algorithms.

8. **Risk Factor Models (v6.0.0)** - Implementation of risk parity based on explicit risk factors and principal components.

9. **Risk Contribution Constraints (v7.0.0)** - Generalization of risk parity through inequality constraints on risk contributions.

Sources: [CHANGELOG.rst:26-289]()

## Version Feature Table

The following table summarizes key features added in each major version:

| Version | Year | Key Features |
|---------|------|-------------|
| v0.0.1 | - | Mean-risk optimization, Black-Litterman model, 10 risk measures |
| v0.0.5 | - | Risk Parity for 7 convex risk measures |
| v0.1.0 | - | Reports module, Entropic Value at Risk |
| v0.2.0 | - | Kelly Criterion optimization, Dollar neutral portfolios |
| v0.3.0 | - | HRP and HERC, Cluster visualization |
| v1.0.0 | - | Interface redesign, Constrained HRP, Network visualization |
| v2.0.0 | - | NCO, Relaxed Risk Parity, Risk Budgeting with constraints |
| v3.0.0 | - | 5 additional risk measures, OWA portfolio optimization |
| v4.0.0 | - | Kurtosis optimization, C++ performance enhancements |
| v5.0.0 | - | Network constraints, Dendrogram constraints, C++ speed improvements |
| v6.0.0 | - | Risk factor parity, New risk measure formulations |
| v7.0.0 | - | Risk contribution constraints, Range risk measures, Brinson Attribution |

Sources: [CHANGELOG.rst:26-289]()

The development of Riskfolio-Lib has shown consistent expansion of portfolio optimization methods, risk measures, and computational efficiency, while maintaining a focus on practical applicability for portfolio managers and financial researchers.

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/index.rst](docs/source/index.rst)
- [riskfolio/__init__.py](riskfolio/__init__.py)
- [setup.py](setup.py)

</details>



This document describes the high-level architecture of Riskfolio-Lib, including its core components, module organization, and the relationships between them. It provides a technical overview of how the library is structured to deliver portfolio optimization capabilities through a well-organized codebase.

For information about the specific portfolio optimization models implemented within this architecture, see [Portfolio Optimization Models](#3).

## Core Architectural Overview

Riskfolio-Lib implements a modular design that separates core portfolio optimization functionality from supporting utilities and visualization capabilities. The system is built on top of CVXPY for optimization modeling and integrates closely with Pandas for data handling.

```mermaid
graph TD
    subgraph "riskfolio Package Structure"
        RF["riskfolio"] --> SRC["riskfolio.src"]
        RF --> EXT["riskfolio.external"]

        SRC --> Portfolio["Portfolio.py<br>(Main portfolio class)"]
        SRC --> HCPortfolio["HCPortfolio.py<br>(Hierarchical clustering)"]
        SRC --> RiskFunctions["RiskFunctions.py<br>(Risk measures)"]
        SRC --> ParamsEstimation["ParamsEstimation.py<br>(Parameter estimation)"]
        SRC --> ConstraintsFunctions["ConstraintsFunctions.py<br>(Portfolio constraints)"]
        SRC --> PlotFunctions["PlotFunctions.py<br>(Visualization)"]
        SRC --> Reports["Reports.py<br>(Reporting tools)"]
        SRC --> AuxFunctions["AuxFunctions.py<br>(Utility functions)"]
        SRC --> DBHT["DBHT.py<br>(Clustering algorithms)"]
        
        EXT --> CPP["C++ Optimized Functions<br>(Performance-critical code)"]
    end
    
    subgraph "External Dependencies"
        RF --> numpy["NumPy"]
        RF --> scipy["SciPy"]
        RF --> pandas["Pandas"]
        RF --> matplotlib["Matplotlib"]
        RF --> cvxpy["CVXPY"]
        RF --> clarabel["CLARABEL"]
        RF --> sklearn["scikit-learn"]
        RF --> statsmodels["statsmodels"]
        RF --> networkx["NetworkX"]
    end
    
    Users["User Applications"] --> RF
```

Sources: [riskfolio/__init__.py:10-14](), [setup.py:57-61](), [setup.py:41-55]()

## Module Organization

The codebase is organized into two main packages:

1. **riskfolio.src**: Contains the core Python implementation of portfolio optimization algorithms and supporting functions.
2. **riskfolio.external**: Contains performance-critical functions implemented in C++ with Python bindings using pybind11.

### Source Module Structure

The `riskfolio.src` package follows a functional separation approach, with each module having a clear, focused responsibility:

| Module | Primary Responsibility |
|--------|------------------------|
| Portfolio.py | Main interface for portfolio optimization with various risk measures |
| HCPortfolio.py | Hierarchical clustering portfolio optimization methods (HRP, HERC, NCO) |
| RiskFunctions.py | Implementation of 26+ risk measures across dispersion, downside, and drawdown categories |
| ParamsEstimation.py | Methods for estimating expected returns, covariance matrices, and Black-Litterman models |
| ConstraintsFunctions.py | Functions to build constraints for optimization problems |
| PlotFunctions.py | Visualization utilities for portfolios and risk measures |
| Reports.py | Generation of reports in Jupyter and Excel formats |
| AuxFunctions.py | Mathematical and utility functions supporting other modules |
| DBHT.py | Distance-based hierarchical clustering algorithms |

Sources: [setup.py:57-61](), [README.md:30-193]()

### External Module and Performance Optimization

Critical numerical operations are implemented in C++ for superior performance. This design decision enables the library to handle large-scale portfolio optimization problems efficiently.

```mermaid
flowchart LR
    subgraph "Performance Critical Path"
        Py["Python Code"] --> Pybind["Pybind11 Interface"] --> CPP["C++ Optimized Functions"]
    end
    
    subgraph "External Dependencies"
        CPP --> eigen["Eigen 3.4.0<br>Linear Algebra"]
        CPP --> spectra["Spectra 1.0.1<br>Large Sparse Matrix Eigensolvers"]
    end
    
    subgraph "Integration"
        Py <--> numpy["NumPy Arrays"]
        CPP <--> numpy
    end
```

Sources: [setup.py:94-115]()

## Portfolio Optimization Core Components

At the center of Riskfolio-Lib's architecture are two primary classes that handle different approaches to portfolio optimization:

1. **Portfolio Class**: Manages traditional portfolio optimization including mean-risk, risk parity, and robust optimization methods.
2. **HCPortfolio Class**: Specializes in hierarchical clustering-based portfolio optimization methods like HRP, HERC, and NCO.

Both classes interact with a common set of risk measures and supporting functions:

```mermaid
classDiagram
    class Portfolio {
        +assets: DataFrame
        +returns: DataFrame
        +optimize(model, rm, obj, hist, rf, l, ...)
        +riskParity(model, rm, rf, b, ...)
        +wc_optimization(model, obj, hist, ...)
        +owa_optimization(model, obj, hist, ...)
        +rl_optimization(model, obj, hist, ...)
        +hc_optimization(model, obj, hist, ...)
        +blacklitterman_optimization(model, obj, ...)
        +riskparity_with_var_constraint(model, ...)
    }
    
    class HCPortfolio {
        +assets: DataFrame
        +returns: DataFrame
        +optimization(model, correlation, ...)
        +riskParity(model, correlation, ...)
        +HERC(model, correlation, ...)
        +HRP(model, correlation, ...)
        +NCO(model, correlation, obj, ...)
    }
    
    class RiskFunctions {
        <<utility>>
        +Sharpe_Risk(w, cov, returns, rf, ...)
        +Risk_Contribution(w, cov)
        +Sharpe(w, mu, cov, rf)
        +Risk(w, cov, returns, rm, rf, ...)
        +RiskTarget(weights, cov, target)
        +PortfolioVar(w, cov)
        +MDD_Abs(X, ...)
        +ADD_Abs(X, ...)
        +UCI_Abs(X, ...)
    }
    
    Portfolio --> RiskFunctions : uses
    HCPortfolio --> RiskFunctions : uses
    
    class ConstraintsFunctions {
        <<utility>>
        +MV_ConstraintEqual(...)
        +MV_ConstraintEquality(...)
        +MV_LowerBound(...)
        +MV_UpperBound(...)
        +MV_LowerLimit(...)
        +MV_UpperLimit(...)
        +MV_Card(...)
        +turnover(...)
        +risk_constraint(...)
        +assets_constraints(...)
        +factors_constraints(...)
    }
    
    Portfolio --> ConstraintsFunctions : uses
    HCPortfolio --> ConstraintsFunctions : uses
```

Sources: [README.md:81-116](), [README.md:31-81](), [README.md:116-162]()

## Optimization Methods and Risk Measures

The architecture supports multiple optimization objectives and a wide range of risk measures. The design allows users to select from:

1. **Optimization Objectives**:
   - Minimum Risk
   - Maximum Return
   - Maximum Utility Function
   - Maximum Risk-Adjusted Return Ratio
   - Equal Risk Contribution (Risk Parity)

2. **Risk Measure Categories**:
   - Dispersion Risk Measures (standard deviation, MAD, GMD, etc.)
   - Downside Risk Measures (CVaR, semi-deviation, EVaR, etc.)
   - Drawdown Risk Measures (maximum drawdown, CDaR, EDaR, etc.)

This modular approach to risk measures and optimization objectives allows flexible portfolio construction strategies without modifying the core architecture.

```mermaid
graph TD
    subgraph "Optimization Methods"
        MR["Mean-Risk Models"] --> OBJ["Optimization Objectives"]
        RP["Risk Parity Models"] --> OBJ
        HC["Hierarchical Methods"] --> OBJ
        RO["Robust Optimization"] --> OBJ
        
        OBJ --> MinRisk["Minimum Risk"]
        OBJ --> MaxRet["Maximum Return"]
        OBJ --> MaxUtil["Maximum Utility"]
        OBJ --> MaxRatio["Max Risk-Adjusted Return"]
        OBJ --> ERC["Equal Risk Contribution"]
    end
    
    subgraph "Risk Measures"
        RM["Risk Measures"] --> Disp["Dispersion Measures"]
        RM --> Down["Downside Measures"]
        RM --> Draw["Drawdown Measures"]
        
        Disp --> MV["Variance"]
        Disp --> MAD["Mean Absolute Deviation"]
        Disp --> GMD["Gini Mean Difference"]
        
        Down --> CVaR["Conditional Value at Risk"]
        Down --> EVaR["Entropic Value at Risk"]
        Down --> SLPM["Lower Partial Moments"]
        
        Draw --> MDD["Maximum Drawdown"]
        Draw --> CDaR["Conditional Drawdown at Risk"]
        Draw --> EDaR["Entropic Drawdown at Risk"]
    end
    
    MR --> RM
    RP --> RM
    HC --> RM
    RO --> RM
```

Sources: [README.md:39-81](), [README.md:81-116](), [README.md:116-156]()

## Workflow and Data Flow

The portfolio optimization workflow in Riskfolio-Lib follows a systematic process, with data flowing through several components:

```mermaid
flowchart LR
    subgraph "Input Data"
        returns["Asset Returns Data"]
        views["Views (Optional)"]
        factors["Risk Factors (Optional)"]
    end
    
    subgraph "Processing"
        returns --> estimation["Parameter Estimation"]
        views --> estimation
        factors --> estimation
        
        estimation --> optimization["Portfolio Optimization"]
        
        constraints["Constraints Functions"] --> optimization
        riskfn["Risk Functions"] --> optimization
    end
    
    subgraph "Output"
        optimization --> weights["Portfolio Weights"]
        weights --> risk_contrib["Risk Contributions"]
        weights --> perf["Performance Metrics"]
        weights --> viz["Visualizations"]
        weights --> reports["Reports"]
    end
```

Sources: [README.md:175-191]()

## Build System and External Dependencies

Riskfolio-Lib uses a custom build system leveraging pybind11 to compile and integrate C++ performance-critical code with Python. The library also has specific version dependencies to ensure compatibility.

```mermaid
graph LR
    subgraph "Build Process"
        setup["setup.py"] --> extension["Pybind11 Extensions"]
        extension --> compile["C++ Compilation"]
        compile --> pypi["PyPI Package"]
    end
    
    subgraph "Dependencies"
        numpy["NumPy >=1.24.0"]
        scipy["SciPy >=1.10.0"]
        pandas["Pandas >=2.0.0"]
        matplotlib["Matplotlib >=3.8.0"]
        clarabel["CLARABEL >=0.6.0"]
        cvxpy["CVXPY >=1.5.2"]
        sklearn["scikit-learn >=1.3.0"]
        statsmodels["statsmodels >=0.13.5"]
        arch["arch >=7.0"]
        xlsxwriter["xlsxwriter >=3.1.2"]
        networkx["networkx >=3.0"]
        astropy["astropy >=5.1"]
        pybind11["pybind11 >=2.10.1"]
    end
    
    setup --> Dependencies
```

Sources: [setup.py:41-55](), [setup.py:94-115](), [setup.py:117-140]()

## Documentation System

The documentation is built using Sphinx with multiple extensions to provide comprehensive documentation of the library's features:

```mermaid
graph TD
    subgraph "Documentation System"
        sphinx["Sphinx"] --> autodoc["autodoc<br>(API Documentation)"]
        sphinx --> napoleon["napoleon<br>(Docstring Parsing)"]
        sphinx --> mathjax["mathjax<br>(Mathematical Formulas)"]
        sphinx --> bibtex["sphinxcontrib.bibtex<br>(Citations)"]
        
        sphinx --> html["HTML Documentation"]
        sphinx --> rtd["ReadTheDocs Integration"]
    end
    
    subgraph "Documentation Content"
        source["RST Source Files"] --> sphinx
        examples["Jupyter Notebook Examples"] --> sphinx
        bib["Bibliography"] --> sphinx
    end
```

Sources: [docs/source/conf.py:39-57](), [docs/source/conf.py:19-22]()

## Solver Integration

Riskfolio-Lib leverages CVXPY's optimization capabilities and supports multiple solvers for different types of optimization problems. The system is designed to adapt the optimization formulation based on the selected risk measure:

| Programming Technique | Risk Measures | Recommended Solvers |
|-----------------------|---------------|---------------------|
| Linear Programming (LP) | MAD, FLPM, CVaR, WR, CVRG, ADD, CDaR, MDD | CLARABEL, MOSEK, GUROBI |
| Second Order Cone Programming (SOCP) | MV, MSV, SLPM, UCI | CLARABEL, MOSEK, ECOS |
| Semidefinite Programming (SDP) | MV with graph theory, KT, SKT | MOSEK, SCS |
| Exponential Programming | EVaR, EVRG, EDaR | MOSEK, SCS |
| Power Cone Programming | GMD, TG, RLVaR, TGRG, RVRG, RLDaR | MOSEK |

Sources: [README.md:203-248]()

## Summary

Riskfolio-Lib's architecture is built around modular components that enable flexible portfolio optimization with a comprehensive set of risk measures. The system leverages high-performance C++ code for critical operations while providing a user-friendly Python interface. This design allows for complex financial optimization with minimal coding effort while maintaining the ability to handle large-scale problems efficiently.

The library's layered structure separates concerns between optimization modeling, risk calculation, parameter estimation, and visualization, allowing each component to evolve independently while maintaining clear interfaces between them.

Sources: [README.md:30-38](), [setup.py:27]()

---

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/conf.py](docs/source/conf.py)
- [riskfolio/__init__.py](riskfolio/__init__.py)
- [setup.py](setup.py)

</details>



This document details the organization of the Riskfolio-Lib package, including its modules, subpackages, and their respective purposes. For information about external dependencies, see [External Dependencies](#2.2).

## Overview of Package Organization

Riskfolio-Lib is organized into a main package with two primary subpackages, providing a clean separation between user-facing Python modules and performance-critical C++ implementations.

```mermaid
graph TD
    subgraph "Riskfolio-Lib Package"
        A["riskfolio/"]
        A --> B["__init__.py"]
        A --> C["version.py"]
        A --> D["src/"]
        A --> E["external/"]
        
        D --> D1["Portfolio.py"]
        D --> D2["HCPortfolio.py"]
        D --> D3["RiskFunctions.py"]
        D --> D4["AuxFunctions.py"]
        D --> D5["ConstraintsFunctions.py"]
        D --> D6["ParamsEstimation.py"]
        D --> D7["PlotFunctions.py"]
        D --> D8["Reports.py"]
        D --> D9["DBHT.py"]
        
        E --> E1["__init__.py"]
        E --> E2["cpp_functions_bindings.cpp"]
        E --> E3["functions.so/dll"]
    end
```

Sources: [setup.py:57-61](), [riskfolio/__init__.py:10-14](), [docs/source/conf.py:17-22]()

## Main Package Components

The Riskfolio-Lib package is structured around three main components:

1. **Root Package (`riskfolio/`)**: Contains initialization files that import and expose the functionality from subpackages.
2. **Source Package (`riskfolio.src`)**: Contains Python modules that implement portfolio optimization algorithms and supporting functionality.
3. **External Package (`riskfolio.external`)**: Contains C++ performance-optimized implementations of computationally intensive operations.

The main package exposes all submodules via the top-level `__init__.py` file, making them directly accessible when importing the package.

Sources: [riskfolio/__init__.py:10-14](), [setup.py:57-61]()

## Source Package (`riskfolio.src`)

The `src` subpackage contains all the main Python modules of the library:

| Module | Purpose |
|--------|---------|
| `Portfolio.py` | Core class for portfolio optimization using various methods |
| `HCPortfolio.py` | Implements hierarchical clustering-based portfolio optimization |
| `RiskFunctions.py` | Implementations of various risk measures |
| `AuxFunctions.py` | Mathematical and statistical utility functions |
| `ConstraintsFunctions.py` | Functions for creating and managing portfolio constraints |
| `ParamsEstimation.py` | Methods for estimating expected returns and covariance matrices |
| `PlotFunctions.py` | Visualization functions for portfolio analysis |
| `Reports.py` | Tools for generating portfolio reports |
| `DBHT.py` | Implements distance-based hierarchical tree methodologies |

These modules implement the primary functionality that users interact with when using the library.

Sources: [setup.py:57-61](), [docs/source/conf.py:17-22]()

## Functional Organization

The following diagram shows how the modules within Riskfolio-Lib are organized functionally:

```mermaid
graph LR
    subgraph "Core Optimization"
        Portfolio["Portfolio Class"]
        HCPortfolio["HCPortfolio Class"]
    end
    
    subgraph "Risk Measurement"
        RiskFunctions["RiskFunctions"]
        RiskFunctions --> Dispersion["Dispersion Measures"]
        RiskFunctions --> Downside["Downside Measures"]
        RiskFunctions --> Drawdown["Drawdown Measures"]
    end
    
    subgraph "Support Functionality"
        AuxFunctions["AuxFunctions"]
        ConstraintsFunctions["ConstraintsFunctions"]
        ParamsEstimation["ParamsEstimation"]
        DBHT["DBHT"]
    end
    
    subgraph "Output & Visualization"
        PlotFunctions["PlotFunctions"]
        Reports["Reports"]
    end
    
    subgraph "Performance-Critical Operations"
        CppFunctions["external.functions"]
    end
    
    Portfolio --> RiskFunctions
    Portfolio --> AuxFunctions
    Portfolio --> ConstraintsFunctions
    Portfolio --> ParamsEstimation
    
    HCPortfolio --> RiskFunctions
    HCPortfolio --> AuxFunctions
    HCPortfolio --> ConstraintsFunctions
    HCPortfolio --> ParamsEstimation
    HCPortfolio --> DBHT
    
    Portfolio --> PlotFunctions
    HCPortfolio --> PlotFunctions
    Portfolio --> Reports
    HCPortfolio --> Reports
    
    RiskFunctions --> CppFunctions
    AuxFunctions --> CppFunctions
```

Sources: [setup.py:57-61](), [docs/source/conf.py:17-22]()

## External Package (`riskfolio.external`)

The `external` subpackage contains C++ implementations of performance-critical numerical operations:

1. **C++ Bindings**: The package uses `pybind11` to provide Python bindings to C++ implementations.
2. **Numerical Libraries**: The C++ code leverages external libraries like Eigen and Spectra for efficient linear algebra operations.
3. **Compiled Extensions**: The package compiles the C++ code into platform-specific binary files (`.so` for Unix/Mac, `.dll` for Windows).

The implementation of these functions is in `cpp_functions_bindings.cpp`, which is compiled during package installation. The compiled binary is accessible through `riskfolio.external.functions`.

Sources: [setup.py:95-115](), [docs/source/conf.py:59]()

## Package Integration and Entry Points

Users typically interact with Riskfolio-Lib through its main classes and functions. The entry point is structured to provide a clean API while abstracting away implementation details:

```mermaid
graph TD
    subgraph "User Interaction"
        User["User Code"]
        User --> Import["import riskfolio as rp"]
        Import --> UseClasses["rp.Portfolio(...)"]
    end
    
    subgraph "Riskfolio Internal Flow"
        UseClasses --> Portfolio["Portfolio Class"]
        Portfolio --> Methods["Optimization Methods"]
        Methods --> RiskFunctions["Risk Functions"]
        RiskFunctions --> CppFunctions["C++ Functions"]
        Methods --> AuxFunctions["Auxiliary Functions"]
        AuxFunctions --> CppFunctions
    end
```

When a user imports the package (`import riskfolio as rp`), all modules from both `src` and `external` subpackages are made available through the top-level namespace. This allows users to directly access classes like `Portfolio` and `HCPortfolio` without having to import specific submodules.

Sources: [riskfolio/__init__.py:10-14]()

## Build and Deployment Structure

Riskfolio-Lib's setup process ensures the correct compilation and installation of its components:

1. **Version Management**: The package version is defined in `setup.py` and written to `riskfolio/version.py` during build.
2. **C++ Extension Building**: The build process compiles the C++ extensions with appropriate compiler flags for optimization.
3. **Package Installation**: The setup process installs all required packages and dependencies.

The package is configured to support Python 3.9 and newer, with platform-specific optimizations for Windows, Unix, and MacOS systems.

Sources: [setup.py:1-141]()

## Summary

Riskfolio-Lib's package structure is designed to provide a clean separation between:

1. High-level portfolio optimization algorithms (`Portfolio`, `HCPortfolio`)
2. Supporting mathematical and financial functions (`RiskFunctions`, `AuxFunctions`, etc.)
3. Performance-critical numerical operations (C++ extensions)
4. Visualization and reporting tools (`PlotFunctions`, `Reports`)

This architecture enables the library to provide both user-friendly APIs and computationally efficient implementations for portfolio optimization and quantitative strategic asset allocation.

---

# Page: External Dependencies

# External Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/install.rst](docs/source/install.rst)
- [examples/Tutorial 12 - Worst Case Mean Variance Portfolio Optimization.ipynb](examples/Tutorial 12 - Worst Case Mean Variance Portfolio Optimization.ipynb)
- [examples/Tutorial 19 - Mean Entropic Drawdown at Risk (EDaR) Optimization.ipynb](examples/Tutorial 19 - Mean Entropic Drawdown at Risk (EDaR) Optimization.ipynb)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page provides an overview of the external libraries and tools that Riskfolio-Lib depends on. Understanding these dependencies is crucial for users who want to install, deploy, or contribute to the Riskfolio-Lib ecosystem. For information about the package structure and internal architecture, see [Package Structure](#2.1).

## Core Python Dependencies

Riskfolio-Lib relies on several well-established Python libraries for scientific computing, data manipulation, and visualization. These dependencies form the foundation of the library's functionality.

```mermaid
graph TD
    subgraph "Core Scientific Computing"
        numpy["NumPy (≥1.24.0)"]
        scipy["SciPy (≥1.10.0)"]
        pandas["Pandas (≥2.0.0)"]
    end
    
    subgraph "Data Visualization"
        matplotlib["Matplotlib (≥3.8.0)"]
    end
    
    subgraph "Machine Learning & Statistics"
        sklearn["scikit-learn (≥1.3.0)"]
        statsmodels["statsmodels (≥0.13.5)"]
        arch["arch (≥7.0)"]
    end
    
    subgraph "Network Analysis"
        networkx["NetworkX (≥3.0)"]
    end
    
    subgraph "Reporting"
        xlsxwriter["XlsxWriter (≥3.1.2)"]
    end
    
    subgraph "Scientific Tools"
        astropy["Astropy (≥5.1)"]
    end
    
    riskfolio["Riskfolio-Lib"] --> numpy
    riskfolio --> scipy
    riskfolio --> pandas
    riskfolio --> matplotlib
    riskfolio --> sklearn
    riskfolio --> statsmodels
    riskfolio --> arch
    riskfolio --> networkx
    riskfolio --> xlsxwriter
    riskfolio --> astropy
```

Sources: [setup.py:41-55](), [requirements.txt:1-13](), [docs/source/install.rst:80-93]()

### Scientific Computing and Data Manipulation

- **NumPy (≥1.24.0)**: Fundamental package for numerical computation in Python. Used throughout Riskfolio-Lib for array operations, linear algebra, and statistical functions.

- **SciPy (≥1.10.0)**: Builds on NumPy with additional scientific algorithms. Used for optimization, statistics, and other mathematical operations.

- **Pandas (≥2.0.0)**: Provides data structures and data analysis tools. Used for handling financial time series data and asset returns.

### Machine Learning and Statistics

- **scikit-learn (≥1.3.0)**: Machine learning library used for clustering algorithms (particularly in hierarchical risk parity methods) and other statistical functions.

- **statsmodels (≥0.13.5)**: Statistical models package used for time series analysis and parameter estimation.

- **arch (≥7.0)**: Package for autoregressive conditional heteroskedasticity models, used for volatility modeling and time series analysis in parameter estimation.

### Visualization and Reporting

- **Matplotlib (≥3.8.0)**: Comprehensive plotting library used for creating visualizations of efficient frontiers, risk contributions, and other portfolio metrics.

- **XlsxWriter (≥3.1.2)**: Library for creating Excel files, used in the reporting functionality to export portfolio analysis results.

### Network Analysis

- **NetworkX (≥3.0)**: Library for the creation, manipulation, and study of complex networks. Used for network graphs in hierarchical clustering methods and visualization of asset relationships.

### Other Scientific Tools

- **Astropy (≥5.1)**: Astronomy package that contains useful scientific utilities. In Riskfolio-Lib, specific mathematical functions from this package are utilized.

Sources: [setup.py:41-55](), [requirements.txt:1-13](), [docs/source/install.rst:80-93]()

## Optimization Libraries

Optimization is at the core of portfolio construction. Riskfolio-Lib employs several specialized optimization libraries to solve complex portfolio allocation problems.

```mermaid
graph TD
    subgraph "Optimization Framework"
        cvxpy["CVXPY (≥1.5.2)"]
    end
    
    subgraph "Optimization Solvers"
        clarabel["CLARABEL (≥0.6.0)"]
        mosek["MOSEK (Optional)"]
        otherSolvers["Other CVXPY-Compatible Solvers"]
    end
    
    riskfolio["Riskfolio-Lib"] --> cvxpy
    cvxpy --> clarabel
    cvxpy --> mosek
    cvxpy --> otherSolvers
    
    Portfolio["Portfolio Class"] --> cvxpy
    HCPortfolio["Hierarchical Clustering Portfolio"] --> cvxpy
```

Sources: [setup.py:41-55](), [requirements.txt:1-13](), [docs/source/install.rst:80-93](), [docs/source/install.rst:69-76]()

### Convex Optimization Framework

- **CVXPY (≥1.5.2)**: A Python-embedded modeling language for convex optimization problems. Riskfolio-Lib uses CVXPY to formulate various portfolio optimization problems, including mean-risk, risk parity, and constrained optimization models.

### Optimization Solvers

- **CLARABEL (≥0.6.0)**: A conic optimization solver that is used as the default solver in recent versions of Riskfolio-Lib.

- **MOSEK (Optional)**: A commercial optimization solver that can be used for more complex optimization problems. While not required, some examples in the Riskfolio-Lib documentation use MOSEK for better performance.

- **Other CVXPY-Compatible Solvers**: CVXPY supports many other solvers that can be used with Riskfolio-Lib, such as SCS, ECOS, and OSQP.

Sources: [setup.py:41-55](), [requirements.txt:1-13](), [docs/source/install.rst:80-93](), [docs/source/install.rst:69-76]()

## C++ Performance Extensions

Riskfolio-Lib utilizes C++ extensions to accelerate critical numerical operations, providing significant performance improvements for computationally intensive tasks.

```mermaid
graph TD
    subgraph "C++ Integration"
        pybind11["pybind11 (≥2.10.1)"]
        eigen["Eigen (3.4.0)"]
        spectra["Spectra (1.0.1)"]
    end
    
    subgraph "Riskfolio C++ Extensions"
        cppFunctions["cpp_functions_bindings.cpp"]
        functions["riskfolio.external.functions"]
    end
    
    riskfolio["Riskfolio-Lib"] --> pybind11
    pybind11 --> functions
    cppFunctions --> functions
    eigen --> cppFunctions
    spectra --> cppFunctions
    
    functions --> RiskFunctions["Risk Measures"]
    functions --> AuxFunctions["Mathematical Utilities"]
```

Sources: [setup.py:95-115](), [requirements.txt:13](), [docs/source/install.rst:34-38]()

### C++ Libraries

- **pybind11 (≥2.10.1)**: A lightweight header-only library that exposes C++ types in Python and vice versa. Used to create Python bindings for the C++ optimized functions.

- **Eigen (3.4.0)**: A C++ template library for linear algebra used in the C++ extensions for high-performance matrix operations.

- **Spectra (1.0.1)**: A C++ library for large scale eigenvalue problems, used for efficient spectral decomposition in the C++ extensions.

### Integration with Riskfolio-Lib

The C++ extensions are compiled into a module named `riskfolio.external.functions`, which is then used by the Python code to accelerate critical operations, particularly in risk calculations and mathematical utilities.

The setup process includes platform-specific optimizations with compilation flags like `-O2` and `-Ofast` to maximize performance.

Sources: [setup.py:95-115](), [requirements.txt:13](), [docs/source/install.rst:34-38]()

## Optional Dependencies

In addition to the required dependencies, Riskfolio-Lib can leverage several optional packages for specific functionality or examples.

```mermaid
graph TD
    subgraph "Optional Dependencies"
        yfinance["yfinance"]
        mosek["MOSEK"]
    end
    
    subgraph "Usage in Riskfolio-Lib"
        examples["Example Notebooks"]
        advancedOpt["Advanced Optimization"]
    end
    
    yfinance --> examples
    mosek --> advancedOpt
```

Sources: [docs/source/install.rst:64-76](), [examples/Tutorial 12 - Worst Case Mean Variance Portfolio Optimization.ipynb:40-61]()

### Data Acquisition

- **yfinance**: A library to download market data from Yahoo Finance. Used in example notebooks to obtain historical price data for portfolio optimization demonstrations.

### Advanced Optimization Solvers

- **MOSEK**: A commercial optimization solver with academic licenses available. Some advanced examples in the Riskfolio-Lib documentation use MOSEK for better performance or handling more complex optimization problems.

Sources: [docs/source/install.rst:64-76](), [examples/Tutorial 12 - Worst Case Mean Variance Portfolio Optimization.ipynb:40-61]()

## Dependency Relationship to Functionality

The following diagram illustrates how the external dependencies relate to the main functional components of Riskfolio-Lib.

```mermaid
graph TD
    subgraph "Riskfolio-Lib Core Components"
        Portfolio["Portfolio Class"]
        HCPortfolio["Hierarchical Clustering Portfolio"]
        RiskFunctions["Risk Measures"]
        Constraints["Constraint Functions"]
        ParamsEstimation["Parameter Estimation"]
        Plotting["Visualization Functions"]
        Reports["Reporting Functions"]
    end
    
    subgraph "External Dependencies"
        numpy["NumPy"]
        scipy["SciPy"]
        pandas["Pandas"]
        matplotlib["Matplotlib"]
        cvxpy["CVXPY"]
        sklearn["scikit-learn"]
        statsmodels["statsmodels"]
        arch["arch"]
        networkx["NetworkX"]
        xlsxwriter["XlsxWriter"]
        cppext["C++ Extensions"]
    end
    
    numpy --> Portfolio
    numpy --> HCPortfolio
    numpy --> RiskFunctions
    numpy --> Constraints
    numpy --> ParamsEstimation
    
    scipy --> Portfolio
    scipy --> RiskFunctions
    scipy --> ParamsEstimation
    
    pandas --> Portfolio
    pandas --> HCPortfolio
    pandas --> ParamsEstimation
    pandas --> Reports
    
    matplotlib --> Plotting
    
    cvxpy --> Portfolio
    cvxpy --> HCPortfolio
    
    sklearn --> HCPortfolio
    sklearn --> ParamsEstimation
    
    statsmodels --> ParamsEstimation
    
    arch --> ParamsEstimation
    
    networkx --> HCPortfolio
    networkx --> Plotting
    
    xlsxwriter --> Reports
    
    cppext --> RiskFunctions
    cppext --> Portfolio
```

Sources: [setup.py:41-55](), [setup.py:95-115]()

### Key Dependency Relationships

- **NumPy, SciPy, and Pandas**: Form the foundation for almost all numerical operations and data handling across the library.

- **CVXPY**: Specifically used in the optimization methods of the Portfolio and HCPortfolio classes.

- **scikit-learn**: Primarily used for clustering algorithms in hierarchical portfolio methods and certain parameter estimation techniques.

- **Matplotlib and NetworkX**: Drive the visualization capabilities, including efficient frontier plots, risk contribution charts, and network graphs.

- **C++ Extensions**: Accelerate critical operations in risk calculations and mathematical utilities.

- **statsmodels and arch**: Specialized for time series analysis in parameter estimation.

- **XlsxWriter**: Used specifically for the Excel report generation functionality.

Sources: [setup.py:41-55](), [setup.py:95-115]()

## Python Version Compatibility

Riskfolio-Lib is compatible with Python 3.9 and above. The CI/CD pipeline tests the library against multiple Python versions:

```mermaid
graph TD
    subgraph "Python Version Compatibility"
        py39["Python 3.9"]
        py310["Python 3.10"]
        py311["Python 3.11"]
        py312["Python 3.12"]
        py313["Python 3.13"]
    end
    
    riskfolio["Riskfolio-Lib"] --> py39
    riskfolio --> py310
    riskfolio --> py311
    riskfolio --> py312
    riskfolio --> py313
```

Sources: [setup.py:39](), [setup.py:63-77]()

## Platform Compatibility

The library is designed to work across major operating systems:

```mermaid
graph TD
    subgraph "Platform Compatibility"
        windows["Windows"]
        macos["macOS"]
        linux["Linux"]
    end
    
    riskfolio["Riskfolio-Lib"] --> windows
    riskfolio --> macos
    riskfolio --> linux
```

Sources: [setup.py:72-76](), [docs/source/install.rst:26-27]()

## Installation Notes

Riskfolio-Lib can be installed via pip, with some considerations for specific dependencies:

1. It is recommended to install Riskfolio-Lib in a scientific Python distribution like Anaconda or WinPython.

2. Pybind11 must be installed before installing Riskfolio-Lib, as it's required for compiling the C++ extensions.

3. On Windows, Visual Studio Build Tools are required for compiling the C++ extensions.

4. For users experiencing issues with CVXPY installation, unofficial Windows binaries are available.

5. To run certain examples, additional packages like yfinance and MOSEK may be needed.

Sources: [docs/source/install.rst:29-76]()

## Dependency Management

When upgrading Riskfolio-Lib or deploying it in different environments, be aware of:

1. **Version Constraints**: All dependencies have minimum version requirements, which may change as Riskfolio-Lib evolves.

2. **C++ Extensions**: These are compiled during installation, so a proper build environment is necessary.

3. **Solver Selection**: Different optimization solvers may give slightly different results or performance characteristics.

4. **Memory Requirements**: Some operations, particularly with large datasets, may require significant memory due to the numerical nature of the computations.

Sources: [setup.py:41-55](), [docs/source/install.rst:80-93]()

---

# Page: Portfolio Optimization Models

# Portfolio Optimization Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.rst](CHANGELOG.rst)
- [README.md](README.md)
- [docs/source/biblio.bib](docs/source/biblio.bib)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/portfolio.rst](docs/source/portfolio.rst)

</details>



## Purpose and Scope

This document describes the portfolio optimization models implemented in Riskfolio-Lib. These models form the core functionality of the library, allowing users to construct optimized investment portfolios using various risk measures and optimization objectives. The models presented here provide a mathematical framework for finding optimal asset allocations based on different criteria such as risk minimization, return maximization, and risk-adjusted return optimization.

For hierarchical clustering-based portfolio construction approaches, see [Hierarchical Clustering Models](#3.3). For parameter estimation methods used in these models, see [Parameter Estimation](#5.3).

## Portfolio Optimization Architecture

The following diagram illustrates how portfolio optimization models fit within the Riskfolio-Lib system architecture:

```mermaid
flowchart TB
    subgraph "Portfolio Optimization Models"
        MeanRisk["Mean Risk Models"]
        RiskParity["Risk Parity Models"]
        RelaxedRP["Relaxed Risk Parity"]
        HierarchicalModels["Hierarchical Clustering Models"]
        WorstCase["Worst Case Optimization"]
        OWA["Ordered Weighted Averaging"]
    end

    subgraph "Risk Measures"
        Dispersion["Dispersion Measures<br>MV, MAD, GMD, etc."]
        Downside["Downside Measures<br>CVaR, EVaR, etc."]
        Drawdown["Drawdown Measures<br>MDD, CDaR, etc."]
    end

    subgraph "Core Components"
        Portfolio["Portfolio Class"]
        HCPortfolio["HCPortfolio Class"]
        RiskFunctions["Risk Functions"]
        AuxFunctions["Auxiliary Functions"]
    end

    subgraph "User Interface"
        OptimizationMethods["Optimization Methods"]
        ConstraintFunctions["Constraint Functions"]
        VisualizationTools["Visualization Tools"]
    end

    MeanRisk & RiskParity & RelaxedRP & WorstCase & OWA --> Portfolio
    HierarchicalModels --> HCPortfolio
    
    Portfolio & HCPortfolio --> RiskFunctions
    Portfolio & HCPortfolio --> AuxFunctions

    RiskFunctions --> Dispersion
    RiskFunctions --> Downside
    RiskFunctions --> Drawdown

    Portfolio & HCPortfolio --> OptimizationMethods
    Portfolio & HCPortfolio --> ConstraintFunctions
    Portfolio & HCPortfolio --> VisualizationTools
```

Sources: [docs/source/portfolio.rst:29-213](). This diagram shows how the portfolio optimization models are organized within the Riskfolio-Lib framework, with the Portfolio and HCPortfolio classes serving as the main interfaces for different optimization methods.

## Portfolio Optimization Models Overview

The following diagram illustrates the main portfolio optimization approaches and their relationships:

```mermaid
graph TD
    subgraph "Optimization Models"
        MeanRisk["Mean-Risk Models"]
        RiskParity["Risk Parity Models"]
        RelaxedRP["Relaxed Risk Parity"]
        WorstCase["Worst Case Optimization"]
        OWA["Ordered Weighted Averaging"]
        HCM["Hierarchical Clustering Models"]
    end

    subgraph "Mean-Risk Objective Functions"
        MaxReturn["maximumReturn"]
        MinRisk["minimumRisk"]
        MaxRARatio["maximumSharpe"]
        MaxUtility["maximumUtility"]
    end

    subgraph "Risk Parity Variants"
        VanillaRP["Vanilla Risk Parity"]
        RPWC["Risk Parity with Constraints"]
        RPCF["Risk Parity with Factor Models"]
        RPIneq["Risk Parity with Inequality Constraints"]
    end

    subgraph "Hierarchical Models"
        HRP["HRP - Hierarchical Risk Parity"]
        HERC["HERC - Hierarchical Equal Risk Contribution"]
        NCO["NCO - Nested Clustered Optimization"]
    end

    MeanRisk --> MaxReturn & MinRisk & MaxRARatio & MaxUtility
    RiskParity --> VanillaRP & RPWC & RPCF & RPIneq
    HCM --> HRP & HERC & NCO

    classDef modelClass fill:#f9f9f9,stroke:#333,stroke-width:1px
    class MeanRisk,RiskParity,RelaxedRP,WorstCase,OWA,HCM modelClass
```

Sources: [README.md:32-192](), [docs/source/portfolio.rst:29-442]()

## Mean-Risk Portfolio Optimization

Mean-Risk portfolio optimization models are centered around optimizing the trade-off between portfolio return and risk. These models implement four different objective functions:

1. **Maximum Return Portfolio**: Maximizes the expected return of the portfolio subject to constraints.
2. **Minimum Risk Portfolio**: Minimizes the risk measure of the portfolio subject to constraints.
3. **Maximum Risk Adjusted Return Ratio Portfolio**: Maximizes the ratio of excess return to risk (e.g., Sharpe ratio).
4. **Maximum Utility Portfolio**: Maximizes a utility function combining return and risk.

The mathematical formulation of these models is shown in the table below:

| Objective | Mathematical Formulation |
|-----------|--------------------------|
| Maximum Return | max R(w) subject to constraints |
| Minimum Risk | min ρₖ(w) subject to constraints |
| Maximum Risk Adjusted Return Ratio | max (R(w) - rₑ)/ρₖ(w) subject to constraints |
| Maximum Utility | max R(w) - λρₖ(w) subject to constraints |

Where:
- w is the vector of portfolio weights
- R(w) is the portfolio return function
- ρₖ(w) is the chosen risk measure
- rₑ is the risk-free rate
- λ is the risk aversion coefficient

The implementation allows for three different return functions:
- Arithmetic return: μw
- Approximate logarithmic return: μw - 0.5w'Σw
- Exact logarithmic return: (1/T)∑log(1+rᵢw)

```mermaid
graph LR
    subgraph "Mean-Risk Optimization"
        direction TB
        InputData["Asset Returns Data"]
        RiskMeasure["Risk Measure Selection"]
        Objective["Objective Function"]
        Constraints["Optional Constraints"]
        Optimization["Portfolio.optimization()"]
        Result["Optimal Portfolio Weights"]
        
        InputData --> Optimization
        RiskMeasure --> Optimization
        Objective --> Optimization
        Constraints --> Optimization
        Optimization --> Result
    end
    
    subgraph "Risk Measures"
        direction TB
        Dispersion["Dispersion Measures"]
        Downside["Downside Measures"]
        Drawdown["Drawdown Measures"]
        
        Dispersion --> RiskMeasure
        Downside --> RiskMeasure
        Drawdown --> RiskMeasure
    end
    
    subgraph "Objectives"
        direction TB
        MaxRet["'Maximum Return'"]
        MinRisk["'Minimum Risk'"]
        MaxSharpe["'Sharpe Ratio'"]
        MaxUtil["'Utility Function'"]
        
        MaxRet & MinRisk & MaxSharpe & MaxUtil --> Objective
    end
```

Sources: [docs/source/portfolio.rst:29-137]()

## Risk Parity Portfolio Optimization

Risk Parity models focus on equalizing risk contributions across assets rather than traditional portfolio optimization. The primary objective is to allocate capital in a way that achieves equal risk contribution from each asset or according to predefined risk budgets.

### Vanilla Risk Parity

The general vanilla risk parity model is formulated as:

```
min ρ(w)
s.t. b'log(w) ≥ c
     μw ≥ μ̄
     Aw ≤ b
     w ≥ 0
```

Where:
- w is the vector of portfolio weights
- ρ(w) is the chosen risk measure
- b is a vector of risk contribution targets
- μ is the vector of expected returns
- μ̄ is the minimum acceptable return

### Relaxed Risk Parity

The relaxed risk parity approach allows for some violation of the strict risk parity condition to potentially improve performance:

```
min ψ - γ
s.t. ζ = Σw
     w'Σw ≤ (ψ² - ρ²)
     wᵢζᵢ ≥ γ²bᵢ ∀i=1,...,N
     λw'Θw ≤ ρ²
     μw ≥ μ̄
     Aw ≤ b
     Σwᵢ = 1
     ψ, γ, ρ, w ≥ 0
```

Where additional parameters include:
- ψ: average risk of the portfolio
- γ: lower bound of each asset risk contribution
- ζᵢ: marginal risk of asset i
- ρ: regularization variable
- λ: penalty parameter of ρ
- Θ = diag(Σ)

```mermaid
graph TD
    subgraph "Risk Parity Models"
        direction TB
        Vanilla["Vanilla Risk Parity"]
        Relaxed["Relaxed Risk Parity"]
        WithFactors["Risk Parity with Factors"]
        WithConstraints["Risk Parity with Inequality Constraints"]

        RiskMeasure["Risk Measure Selection"]
        RiskBudget["Risk Budget Allocation"]
        Optimization["Portfolio.riskparity() / Portfolio.rrp()"]
        Result["Optimal Portfolio Weights"]
        
        Vanilla & Relaxed & WithFactors & WithConstraints --> Optimization
        RiskMeasure --> Optimization
        RiskBudget --> Optimization
        Optimization --> Result
    end
```

Sources: [docs/source/portfolio.rst:141-234]()

## Worst Case Mean Variance Portfolio Optimization

Worst Case optimization takes into account uncertainty in input parameters by optimizing for the worst-case scenario within a defined uncertainty set. This robust approach helps create portfolios that are less sensitive to estimation errors.

The Worst Case Mean Variance models support four objective functions similar to regular Mean-Risk models, but with an added robustness against parameter uncertainty:

1. **Worst Case Maximum Return Portfolio**
2. **Worst Case Minimum Risk Portfolio**
3. **Worst Case Maximum Risk Adjusted Return Ratio Portfolio**
4. **Worst Case Maximum Utility Portfolio**

The mathematical formulation includes uncertainty sets for both the mean vector (μ) and covariance matrix (Σ):

```
Uncertainty Set for μ:
U^box_μ = {μ | |μ - μ̂| ≤ δ}
U^ellip_μ = {μ | (μ - μ̂)Σ⁻¹_μ(μ - μ̂)' ≤ k²_μ}

Uncertainty Set for Σ:
U^box_Σ = {Σ | Σ_lower ≤ Σ ≤ Σ_upper, Σ ≻ 0}
U^ellip_Σ = {Σ | (vec(Σ) - vec(Σ̂))Σ⁻¹_Σ(vec(Σ) - vec(Σ̂))' ≤ k²_Σ, Σ ≻ 0}
```

```mermaid
graph TD
    subgraph "Worst Case Optimization"
        direction TB
        RetData["Asset Returns Data"]
        UncertaintySet["Uncertainty Set Definition"]
        Objective["Objective Function"]
        Constraints["Optional Constraints"]
        Optimization["Portfolio.wc_optimization()"]
        Result["Robust Portfolio Weights"]
        
        RetData --> Optimization
        UncertaintySet --> Optimization
        Objective --> Optimization
        Constraints --> Optimization
        Optimization --> Result
    end
    
    subgraph "Uncertainty Sets"
        direction TB
        BoxMu["Box Uncertainty for μ"]
        EllipMu["Elliptical Uncertainty for μ"]
        BoxSigma["Box Uncertainty for Σ"]
        EllipSigma["Elliptical Uncertainty for Σ"]
        
        BoxMu & EllipMu & BoxSigma & EllipSigma --> UncertaintySet
    end
```

Sources: [docs/source/portfolio.rst:238-317]()

## Mean Variance Portfolio with Factor Risk Contribution Constraints

This model extends the traditional mean-variance optimization by incorporating factor risk contributions. It uses a factor model structure where portfolio weights are expressed in terms of factor weights.

Key features:
- Portfolio weights are derived from factor weights: w = (B')⁺w_f
- Uses a semidefinite formulation with matrix variables
- Allows for constraints on factor risk contributions

The model supports the same four objective functions as the standard Mean-Risk models but reformulated to work with factors.

```mermaid
graph TD
    subgraph "Factor Risk Contribution Model"
        direction TB
        RetData["Asset Returns Data"]
        FactorModel["Factor Model Definition"]
        Objective["Objective Function"]
        FactorConstraints["Factor Risk Constraints"]
        Optimization["Portfolio optimization with factor constraints"]
        Result["Optimal Portfolio Weights"]
        
        RetData --> Optimization
        FactorModel --> Optimization
        Objective --> Optimization
        FactorConstraints --> Optimization
        Optimization --> Result
    end
```

Sources: [docs/source/portfolio.rst:320-407]()

## Ordered Weighted Averaging (OWA) Portfolio

The OWA portfolio model uses a different approach to risk measurement, based on ordered weighted averaging operators. This model allows for the flexible construction of various risk measures, including Higher L-Moment portfolio optimization.

Three objective functions are supported:
1. **Minimum Risk Portfolio**
2. **Maximum Risk Adjusted Return Ratio Portfolio**
3. **Maximum Utility Portfolio**

The OWA approach applies weights to the ordered returns of the portfolio, providing a flexible framework for creating different risk measures.

```mermaid
graph TD
    subgraph "OWA Portfolio Optimization"
        direction TB
        RetData["Asset Returns Data"]
        OWAWeights["OWA Weight Vector"]
        Objective["Objective Function"]
        Constraints["Optional Constraints"]
        Optimization["Portfolio.owa_optimization()"]
        Result["Optimal Portfolio Weights"]
        
        RetData --> Optimization
        OWAWeights --> Optimization
        Objective --> Optimization
        Constraints --> Optimization
        Optimization --> Result
    end
```

Sources: [docs/source/portfolio.rst:408-443]()

## Risk Measures

Risk measures are central to portfolio optimization. Riskfolio-Lib supports numerous risk measures across three categories:

```mermaid
graph TD
    subgraph "Risk Measures in Portfolio Optimization"
        RiskMeasures["Risk Measures"] --- DispersionMeasures["Dispersion Risk Measures"]
        RiskMeasures --- DownsideMeasures["Downside Risk Measures"]
        RiskMeasures --- DrawdownMeasures["Drawdown Risk Measures"]
        
        DispersionMeasures --- SD["Standard Deviation"]
        DispersionMeasures --- MAD["Mean Absolute Deviation"] 
        DispersionMeasures --- GMD["Gini Mean Difference"]
        DispersionMeasures --- KT["Square Root Kurtosis"]
        DispersionMeasures --- CVRG["CVaR Range"]
        DispersionMeasures --- TGR["Tail Gini Range"]
        DispersionMeasures --- EVRG["EVaR Range"]
        DispersionMeasures --- RVRG["RLVaR Range"]
        DispersionMeasures --- RG["Range"]
        
        DownsideMeasures --- SSD["Semi Standard Deviation"]
        DownsideMeasures --- SKT["Square Root Semi Kurtosis"]
        DownsideMeasures --- FLPM["First Lower Partial Moment"]
        DownsideMeasures --- SLPM["Second Lower Partial Moment"]
        DownsideMeasures --- CVaR["Conditional Value at Risk"]
        DownsideMeasures --- TG["Tail Gini"]
        DownsideMeasures --- EVaR["Entropic Value at Risk"]
        DownsideMeasures --- RLVaR["Relativistic Value at Risk"]
        DownsideMeasures --- WR["Worst Realization"]
        
        DrawdownMeasures --- ADD["Average Drawdown"]
        DrawdownMeasures --- UCI["Ulcer Index"]
        DrawdownMeasures --- CDaR["Conditional Drawdown at Risk"]
        DrawdownMeasures --- EDaR["Entropic Drawdown at Risk"]
        DrawdownMeasures --- RLDaR["Relativistic Drawdown at Risk"]
        DrawdownMeasures --- MDD["Maximum Drawdown"]
    end
```

The availability of risk measures varies by model:
- Mean-Risk Models: Support all 24 risk measures
- Risk Parity Models: Support 20 risk measures (excluding Worst Realization, Average Drawdown, Maximum Drawdown, and Range)
- Hierarchical Clustering Models: Support 35 risk measures using naive risk parity

Sources: [README.md:46-156](), [docs/source/portfolio.rst:106-131](), [docs/source/portfolio.rst:166-188]()

## Implementation Structure

The Portfolio Optimization Models are primarily implemented in the `Portfolio` class, with hierarchical clustering-based models implemented in the `HCPortfolio` class. The main optimization methods include:

| Method | Description | Class |
|--------|-------------|-------|
| `optimization()` | Core method for mean-risk portfolio optimization | Portfolio |
| `riskparity()` | Method for risk parity portfolio optimization | Portfolio |
| `rrp()` | Method for relaxed risk parity optimization | Portfolio |
| `wc_optimization()` | Method for worst case mean-variance optimization | Portfolio |
| `owa_optimization()` | Method for ordered weighted averaging optimization | Portfolio |
| `optimization()` | Method for hierarchical portfolio optimization | HCPortfolio |

Each optimization method accepts parameters for:
- Objective function selection
- Risk measure selection
- Constraints specification
- Model-specific parameters

```mermaid
classDiagram
    class Portfolio {
        +optimization(model, rm, obj, rf, l, hist, constraints)
        +riskparity(model, rm, rf, b, hist, constraints)
        +rrp(model, rf, b, hist, constraints)
        +wc_optimization(model, obj, rf, l, hist, constraints)
        +owa_optimization(model, obj, w_owa, rf, l, hist, constraints)
    }
    
    class HCPortfolio {
        +optimization(model, codependence, rm, rf, linkage, k, max_k, bins_info)
    }
    
    class RiskFunctions {
        +Sharpe_Risk(w, mu, cov, returns, rm)
        +Risk_Contribution(w, cov, rm, returns)
        +Risk_Components(w, cov)
        +Limits_Risk_Parity(mu, cov, rm, rf, b)
    }
    
    Portfolio --> RiskFunctions : uses
    HCPortfolio --> RiskFunctions : uses
```

Sources: [docs/source/portfolio.rst]()

## Model Selection and Usage

Selecting the appropriate portfolio optimization model depends on your investment goals, constraints, and assumptions about market data:

1. **Mean-Risk Models**: Traditional approach, suitable when you have confidence in your estimates of expected returns and risks.

2. **Risk Parity Models**: Focus on risk allocation rather than return expectations, useful when you have limited confidence in return forecasts.

3. **Hierarchical Clustering Models**: Provide better diversification by accounting for the hierarchical structure of asset relationships. Useful for large asset universes.

4. **Worst Case Optimization**: Suitable when you want to be conservative and protect against estimation errors.

5. **OWA Models**: Provide flexibility in defining custom risk measures, particularly useful for addressing higher moments of the return distribution.

The implementation follows a consistent API pattern, making it easy to switch between different optimization approaches while maintaining the same interface for constraints and parameters.

Sources: [README.md:31-193](), [docs/source/portfolio.rst]()

---

# Page: Mean-Risk Models

# Mean-Risk Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.rst](CHANGELOG.rst)
- [README.md](README.md)
- [docs/source/biblio.bib](docs/source/biblio.bib)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/portfolio.rst](docs/source/portfolio.rst)

</details>



## Purpose and Scope

Mean-Risk models form the cornerstone of portfolio optimization in Riskfolio-Lib, providing a framework for balancing portfolio returns against various risk measures. This documentation explains the mathematical formulation, available risk measures, and implementation details of Mean-Risk models within the library. These models support four distinct optimization objectives with 24 different risk measures and three types of return functions.

For hierarchical portfolio optimization approaches, see [Hierarchical Clustering Models](#3.3). For optimization focused specifically on risk parity, see [Risk Parity Models](#3.2).

Sources: [README.md:39-45](), [docs/source/portfolio.rst:29-31]()

## Mathematical Formulation

Mean-Risk portfolio optimization in Riskfolio-Lib allows optimization of four distinct objective functions, each with its own mathematical formulation and purpose.

```mermaid
flowchart TD
    subgraph "Mean-Risk Model Objectives"
        A["Portfolio Returns"] --> B1["Maximum Return Portfolio"]
        A --> B2["Minimum Risk Portfolio"]
        C["Risk Measures"] --> B2
        A --> B3["Maximum Risk Adjusted Return Ratio Portfolio"]
        C --> B3
        A --> B4["Maximum Utility Portfolio"]
        C --> B4
        D["Risk Aversion Parameter λ"] --> B4
    end
    
    subgraph "Constraints"
        E["Linear Constraints"]
        F["Return Constraints"]
        G["Risk Constraints"]
        H["Risk Contribution Constraints"]
    end
    
    B1 & B2 & B3 & B4 --> I["Optimal Portfolio Weights"]
    E & F & G & H --> I
```

### Optimization Objectives

The four main optimization objectives supported by Mean-Risk models are:

#### 1. Maximum Return Portfolio
Maximizes the portfolio's expected return subject to risk and other constraints.

```
max R(w)
s.t. Aw ≤ b
     A_RC RC(w) ≤ b_RC Tr(ΣW)
     ϱ_i(w) ≤ c_i ∀ i ∈ [1,24]
     R(w) ≥ μ̄
```

#### 2. Minimum Risk Portfolio
Minimizes a selected risk measure subject to return and other constraints.

```
min ϱ_k(w)
s.t. Aw ≤ b
     A_RC RC(w) ≤ b_RC Tr(ΣW)
     ϱ_i(w) ≤ c_i ∀ i ∈ [1,24]
     R(w) ≥ μ̄
```

#### 3. Maximum Risk Adjusted Return Ratio Portfolio
Maximizes the ratio of excess return to risk (similar to Sharpe ratio).

```
max (R(w) - r_f) / ϱ_k(w)
s.t. Aw ≤ b
     A_RC RC(w) ≤ b_RC Tr(ΣW)
     ϱ_i(w) ≤ c_i ∀ i ∈ [1,24]
     R(w) ≥ μ̄
```

#### 4. Maximum Utility Portfolio
Maximizes a utility function that considers both return and risk with a risk aversion parameter.

```
max R(w) - λϱ_k(w)
s.t. Aw ≤ b
     A_RC RC(w) ≤ b_RC Tr(ΣW)
     ϱ_i(w) ≤ c_i ∀ i ∈ [1,24]
     R(w) ≥ μ̄
```

Where:
- `w` is the vector of portfolio weights
- `W` is the symmetric matrix variable approximating `ww'`
- `R(w)` is the return function
- `ϱ_k(w)` is the selected risk measure
- `λ` is the risk aversion coefficient
- `r_f` is the risk-free rate
- `Aw ≤ b` represents linear constraints
- `A_RC RC(w) ≤ b_RC Tr(ΣW)` represents risk contribution constraints
- `ϱ_i(w) ≤ c_i` represents constraints on other risk measures

Sources: [docs/source/portfolio.rst:32-80]()

### Return Functions

Riskfolio-Lib supports three return functions (`R(w)`) for Mean-Risk models:

1. **Arithmetic Return**: `μw` - The standard weighted average of expected returns
2. **Approximate Logarithmic Return**: `μw - 0.5w'Σw` - Kelly Criterion approximation
3. **Exact Logarithmic Return**: `(1/T)∑log(1+r_iw)` - Precise Kelly Criterion

The choice of return function depends on the investment strategy and time horizon.

Sources: [docs/source/portfolio.rst:85-89]()

## Risk Measures

Riskfolio-Lib implements 24 convex risk measures across three categories that can be used in Mean-Risk portfolio optimization.

```mermaid
flowchart LR
    RM["Risk Measures"] --> D["Dispersion Measures"]
    RM --> DS["Downside Measures"]
    RM --> DD["Drawdown Measures"]
    
    subgraph "Dispersion Risk Measures"
        D --> D1["Standard Deviation"]
        D --> D2["Square Root Kurtosis"]
        D --> D3["Mean Absolute Deviation (MAD)"]
        D --> D4["Gini Mean Difference (GMD)"]
        D --> D5["Conditional Value at Risk Range"]
        D --> D6["Tail Gini Range"]
        D --> D7["Entropic Value at Risk Range"]
        D --> D8["Relativistic Value at Risk Range"]
        D --> D9["Range"]
    end
    
    subgraph "Downside Risk Measures"
        DS --> DS1["Semi Standard Deviation"]
        DS --> DS2["Square Root Semi Kurtosis"]
        DS --> DS3["First Lower Partial Moment (Omega)"]
        DS --> DS4["Second Lower Partial Moment (Sortino)"]
        DS --> DS5["Conditional Value at Risk (CVaR)"]
        DS --> DS6["Tail Gini"]
        DS --> DS7["Entropic Value at Risk (EVaR)"]
        DS --> DS8["Relativistic Value at Risk (RLVaR)"]
        DS --> DS9["Worst Realization (Minimax)"]
    end
    
    subgraph "Drawdown Risk Measures"
        DD --> DD1["Average Drawdown"]
        DD --> DD2["Ulcer Index"]
        DD --> DD3["Conditional Drawdown at Risk (CDaR)"]
        DD --> DD4["Entropic Drawdown at Risk (EDaR)"]
        DD --> DD5["Relativistic Drawdown at Risk (RLDaR)"]
        DD --> DD6["Maximum Drawdown (Calmar Ratio)"]
    end
```

### Risk Measure Solver Requirements

Different risk measures require different types of optimization solvers. The table below shows the programming techniques used for each risk measure:

| Risk Measure                          | LP | QP | SOCP | SDP | EXP | POW |
|---------------------------------------|----|----|------|-----|-----|-----|
| Variance (MV)                         |    |    | X    | X*  |     |     |
| Mean Absolute Deviation (MAD)         | X  |    |      |     |     |     |
| Gini Mean Difference (GMD)            |    |    |      |     |     | X** |
| Semi Variance (MSV)                   |    |    | X    |     |     |     |
| Kurtosis (KT)                         |    |    |      | X   |     |     |
| Semi Kurtosis (SKT)                   |    |    |      | X   |     |     |
| First Lower Partial Moment (FLPM)     | X  |    |      |     |     |     |
| Second Lower Partial Moment (SLPM)    |    |    | X    |     |     |     |
| Conditional Value at Risk (CVaR)      | X  |    |      |     |     |     |
| Tail Gini (TG)                        |    |    |      |     |     | X** |
| Entropic Value at Risk (EVaR)         |    |    |      |     | X   |     |
| Relativistic Value at Risk (RLVaR)    |    |    |      |     |     | X** |
| Worst Realization (WR)                | X  |    |      |     |     |     |
| CVaR Range (CVRG)                     | X  |    |      |     |     |     |
| Tail Gini Range (TGRG)                |    |    |      |     |     | X** |
| EVaR Range (EVRG)                     |    |    |      |     | X   |     |
| RLVaR Range (RVRG)                    |    |    |      |     |     | X** |
| Range (RG)                            | X  |    |      |     |     |     |
| Average Drawdown (ADD)                | X  |    |      |     |     |     |
| Ulcer Index (UCI)                     |    |    | X    |     |     |     |
| Conditional Drawdown at Risk (CDaR)   | X  |    |      |     |     |     |
| Entropic Drawdown at Risk (EDaR)      |    |    |      |     | X   |     |
| Relativistic Drawdown at Risk (RLDaR) |    |    |      |     |     | X** |
| Maximum Drawdown (MDD)                | X  |    |      |     |     |     |

* When SDP graph theory constraints are included. In the case of integer programming graph theory constraints, the model assumes the SOCP formulation.
** For these models it's highly recommended to use MOSEK as solver, as CLARABEL may not find a solution and SCS can take too much time.

- LP: Linear Programming (linear objective function and constraints)
- QP: Quadratic Programming (quadratic objective function and linear constraints)
- SOCP: Second Order Cone Programming (second-order cone constraints)
- SDP: Semidefinite Programming (positive semidefinite constraints)
- EXP: Exponential cone constraints
- POW: 3-dimensional power cone constraints

Sources: [README.md:47-231](), [docs/source/portfolio.rst:106-132](), [docs/source/index.rst:219-482]()

## Implementation in Riskfolio-Lib

### Code Structure

The Mean-Risk models are primarily implemented in the `Portfolio` class, which contains methods for different optimization objectives. Here's how the code structure relates to the Mean-Risk models:

```mermaid
classDiagram
    class Portfolio {
        +assets: pandas.Series
        +returns: pandas.DataFrame
        +mu: pandas.Series
        +cov: pandas.DataFrame
        +meanRisk(model, rm, obj, rf, l, hist, constraints)
        +optimization(model, rm, obj, rf, l, hist)
        +riskBudgeting(model, rm, rf, b, hist, constraints)
        +rrp(model, rf, b, hist, constraints)
        +owa(w, owa_w, obj, constraints)
        +wc(model, obj, rf, l, hist, constraints)
    }
    
    class RiskFunctions {
        +Sharpe(mu, cov, weights, rf)
        +MV_Risk(cov, weights)
        +MAD_Risk(X, weights)
        +GMD_Risk(X, weights)
        +SemiDeviation(X, weights, rf)
        +Kurtosis(X, weights)
        +SemiKurtosis(X, weights, rf)
        +VaR_Hist(X, weights, alpha)
        +CVaR_Hist(X, weights, alpha)
        +TG(X, weights, alpha)
        +EVaR_Hist(X, weights, alpha)
        +RLVaR_Hist(X, weights, alpha)
        +WR_Hist(X, weights)
        +LPM(X, weights, rf, p)
        +Drawdown(X, weights)
        +UCI_Hist(X, weights)
        +ADD_Hist(X, weights)
        +CDaR_Hist(X, weights, alpha)
        +EDaR_Hist(X, weights, alpha)
        +RLDaR_Hist(X, weights, alpha)
        +MDD_Hist(X, weights)
    }
    
    class AuxFunctions {
        +constraints_matrices(constraints, asset_classes, rm)
        +factor_clusters(factor_cov, correlation, linkage, k)
        +is_pos_def(x)
        +l1_norm(x)
        +l2_norm(x)
        +vector_maxdrawdown(X)
        +gaussian_returns(mu, cov, n_samples)
    }
    
    Portfolio --> RiskFunctions : Uses
    Portfolio --> AuxFunctions : Uses
```

The `Portfolio` class's `meanRisk` method is the primary entry point for Mean-Risk optimization. This method accepts parameters to specify the optimization model, risk measure, objective function, and various constraints.

Sources: [docs/source/portfolio.rst:458-459]()

### Key Parameters

The `meanRisk` method in the `Portfolio` class accepts the following key parameters:

- `model`: Specifies the mean-risk model type ('Classic' or 'FM')
- `rm`: The risk measure to be used ('MV', 'MAD', 'MSV', etc.)
- `obj`: The objective function ('MinRisk', 'MaxRet', 'Utility' or 'Sharpe')
- `rf`: Risk-free rate or minimum acceptable return
- `l`: Risk aversion parameter (used in 'Utility' objective)
- `hist`: Method to estimate risk measures ('historical' or 'CF')
- `constraints`: Portfolio constraints such as weight bounds, group constraints, etc.

### Risk Measure to Function Mapping

The table below shows how risk measure codes map to the actual risk functions in Riskfolio-Lib:

| Risk Measure Code | Risk Function                   | Class                |
|-------------------|--------------------------------|----------------------|
| 'MV'              | MV_Risk                        | RiskFunctions        |
| 'MAD'             | MAD_Risk                       | RiskFunctions        |
| 'MSV'             | SemiDeviation                  | RiskFunctions        |
| 'FLPM'            | LPM(p=1)                      | RiskFunctions        |
| 'SLPM'            | LPM(p=2)                      | RiskFunctions        |
| 'CVaR'            | CVaR_Hist                     | RiskFunctions        |
| 'TG'              | TG                            | RiskFunctions        |
| 'EVaR'            | EVaR_Hist                     | RiskFunctions        |
| 'RLVaR'           | RLVaR_Hist                    | RiskFunctions        |
| 'WR'              | WR_Hist                       | RiskFunctions        |
| 'MDD'             | MDD_Hist                      | RiskFunctions        |
| 'ADD'             | ADD_Hist                      | RiskFunctions        |
| 'CDaR'            | CDaR_Hist                     | RiskFunctions        |
| 'EDaR'            | EDaR_Hist                     | RiskFunctions        |
| 'RLDaR'           | RLDaR_Hist                    | RiskFunctions        |
| 'UCI'             | UCI_Hist                      | RiskFunctions        |

Sources: [docs/source/portfolio.rst:458-459]()

## Portfolio Optimization Workflow

The typical workflow for Mean-Risk portfolio optimization in Riskfolio-Lib follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant Portfolio_Class
    participant RiskFunctions
    participant CVXPY
    participant Solver as "Optimization Solver"
    
    User->>Portfolio_Class: Create Portfolio instance
    User->>Portfolio_Class: Set returns data
    User->>Portfolio_Class: Call meanRisk method
    Portfolio_Class->>RiskFunctions: Calculate risk measure
    Portfolio_Class->>Portfolio_Class: Formulate optimization problem
    Portfolio_Class->>CVXPY: Build optimization model
    CVXPY->>Solver: Solve optimization problem
    Solver->>CVXPY: Return optimal solution
    CVXPY->>Portfolio_Class: Return optimal weights
    Portfolio_Class->>User: Return optimization results
    User->>Portfolio_Class: Access portfolio properties
```

This workflow illustrates how the user interacts with the `Portfolio` class to perform Mean-Risk optimization. The class handles the construction of the optimization problem based on the selected risk measure and objective function, then uses CVXPY to solve it with an appropriate solver.

Sources: [docs/source/portfolio.rst:32-182]()

## Integration with Other Components

Mean-Risk models integrate with various other components of the Riskfolio-Lib ecosystem:

```mermaid
flowchart TD
    MRM["Mean-Risk Models"] --> P["Portfolio Class"]
    
    subgraph "Parameter Estimation"
        BL["Black-Litterman Models"]
        RF["Risk Factor Models"]
        RE["Robust Estimation"]
    end
    
    subgraph "Constraints"
        AC["Asset Constraints"]
        FC["Factor Constraints"]
        NC["Network Constraints"]
        RC["Risk Contribution Constraints"]
    end
    
    subgraph "Visualization"
        EF["Efficient Frontier"]
        RCP["Risk Contribution Plots"]
        PR["Performance Reports"]
    end
    
    BL & RF & RE --> P
    P --> AC & FC & NC & RC
    P --> EF & RCP & PR
```

Mean-Risk models can be enhanced by using different parameter estimation techniques like Black-Litterman or factor models. They support various constraint types and can be analyzed through different visualization tools provided in the library.

Sources: [docs/source/portfolio.rst:187-210]()

## Related Topics

- For in-depth information on risk measures, see [Risk Functions](#4)
- For details on parameter estimation techniques, see [Parameters Estimation](#5.3)
- For constraint formulation, see [Constraints Functions](#5.2)
- For visualization options, see [Plot Functions](#6.1)

Sources: [docs/source/portfolio.rst:458-459]()

---

# Page: Risk Parity Models

# Risk Parity Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.rst](CHANGELOG.rst)
- [README.md](README.md)
- [docs/source/biblio.bib](docs/source/biblio.bib)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/portfolio.rst](docs/source/portfolio.rst)

</details>



## Purpose and Scope

This document describes the Risk Parity (RP) portfolio optimization methodologies implemented in the Riskfolio-Lib library. Risk parity is a portfolio construction technique that aims to allocate portfolio weights such that each asset (or factor) contributes equally to the total portfolio risk. 

For information about Mean-Risk portfolio construction approaches, see [Mean-Risk Models](#3.1). For hierarchical clustering-based portfolio construction techniques, see [Hierarchical Clustering Models](#3.3).

## Risk Parity Concept

Risk parity is fundamentally different from traditional mean-variance optimization. Instead of focusing on the trade-off between risk and return, risk parity focuses on risk allocation. The central idea is that each asset should contribute equally to the total portfolio risk, regardless of its individual risk profile.

For a portfolio with weights vector $w$, the risk contribution of asset $i$ is defined as:

$$RC_i = w_i \cdot \frac{\partial \varrho(w)}{\partial w_i}$$

Where $\varrho(w)$ is the chosen risk measure. For variance as the risk measure, this becomes:

$$RC_i = w_i \cdot \frac{(\Sigma w)_i}{\sqrt{w^T \Sigma w}}$$

Where $\Sigma$ is the covariance matrix and $(\Sigma w)_i$ is the $i$-th element of the vector $\Sigma w$.

Sources: [docs/source/portfolio.rst:141-144](), [docs/source/portfolio.rst:156-165]()

## Risk Parity Models in Riskfolio-Lib

```mermaid
graph TD
    subgraph "Risk Parity Models"
        RP["Risk Parity"]
        VRP["Vanilla Risk Parity"]
        RRP["Relaxed Risk Parity"]
        RPFM["Risk Parity with Factors"]
        RPC["Risk Parity with Constraints"]
        
        RP --> VRP
        RP --> RRP
        RP --> RPFM
        RP --> RPC
    end
    
    subgraph "Risk Measures"
        RM["Risk Measures"]
        DRM["Dispersion Measures"]
        DSRM["Downside Measures"]
        DDRM["Drawdown Measures"]
        
        RM --> DRM
        RM --> DSRM
        RM --> DDRM
        
        DRM --> SD["Standard Deviation"]
        DRM --> SRK["Square Root Kurtosis"]
        DRM --> MAD["Mean Absolute Deviation"]
        DRM --> GMD["Gini Mean Difference"]
        DRM --> CVRR["CVaR Range"]
        DRM --> TGR["Tail Gini Range"]
        DRM --> EVRR["EVaR Range"]
        DRM --> RLVRR["RLVaR Range"]
        
        DSRM --> SSD["Semi Standard Deviation"]
        DSRM --> SRSK["Square Root Semi Kurtosis"]
        DSRM --> FLPM["First Lower Partial Moment"]
        DSRM --> SLPM["Second Lower Partial Moment"]
        DSRM --> CVaR["Conditional Value at Risk"]
        DSRM --> TG["Tail Gini"]
        DSRM --> EVaR["Entropic Value at Risk"]
        DSRM --> RLVaR["Relativistic Value at Risk"]
        
        DDRM --> UCI["Ulcer Index"]
        DDRM --> CDaR["Conditional Drawdown at Risk"]
        DDRM --> EDaR["Entropic Drawdown at Risk"]
        DDRM --> RLDaR["Relativistic Drawdown at Risk"]
    end
    
    VRP --> RM
    RRP --> RM
    RPFM --> RM
    RPC --> RM
```

Sources: [README.md:83-114](), [docs/source/index.rst:107-136](), [docs/source/portfolio.rst:141-191]()

### Vanilla Risk Parity

The basic vanilla risk parity model in Riskfolio-Lib is formulated as:

$$
\begin{aligned}
&\underset{w}{\min} & & \varrho(w) \\
&\text{s.t.} & & \mathbf{b}^{\prime} \log(w) \geq c \\
& & & \mu w \geq \overline{\mu} \\
& & & Aw \leq b \\
& & & w \geq 0 \\
\end{aligned}
$$

Where:
- $w$ is the vector of portfolio weights
- $\mu$ is the vector of expected returns
- $\mathbf{b}$ is a vector of risk contribution targets (typically all equal for equal risk contribution)
- $Aw \leq b$ represents linear constraints
- $\varrho(w)$ is the chosen risk measure
- $c$ is an arbitrary constant

Sources: [docs/source/portfolio.rst:145-155]()

### Relaxed Risk Parity

The Relaxed Risk Parity (RRP) model allows for some deviation from perfect risk parity to potentially achieve better returns. The mathematical formulation is:

$$
\begin{aligned}
&\underset{w}{\min} & & \psi - \gamma \\
&\text{s.t.} & & \zeta = \Sigma w \\
& & & w^{T} \Sigma w \leq \left ( \psi^{2} - \rho^{2} \right )  \\
& & & w_{i} \zeta_{i} \geq \gamma^{2} b_{i} & \forall i=1 , \ldots , N \\
& & & \lambda w^{T} \Theta w \leq \rho^{2} \\
& & & \mu w \geq \overline{\mu} \\
& & & Aw \leq b \\
& & & \sum^{N}_{i=1} w_{i} = 1 \\
& & & \psi, \gamma, \rho, w  \geq 0 \\
\end{aligned}
$$

Where additional parameters are:
- $\psi$ is the average risk of the portfolio
- $\gamma$ is the lower bound of each asset risk contribution
- $\zeta_i$ is the marginal risk of asset $i$
- $\rho$ is a regularization variable
- $\lambda$ is a penalty parameter of $\rho$
- $\Theta = \text{diag}(\Sigma)$

Sources: [docs/source/portfolio.rst:193-236]()

### Risk Parity with Factor Models

Risk Parity with Factor Models applies the risk parity principle to risk factors rather than individual assets. This approach is especially useful when assets have complex risk structures driven by common factors.

Factor Risk Parity helps in:
1. Understanding risk sources at a deeper level
2. Achieving balanced exposure to systematic risk factors
3. Creating more robust portfolios across various market regimes

Sources: [CHANGELOG.rst:67](), [docs/source/portfolio.rst:317-407](), [README.md:67-69]()

### Risk Parity with Constraints

Risk Parity with Constraints allows for additional requirements to be imposed on the portfolio, such as:
- Minimum/maximum weight constraints
- Group constraints (sector, country, etc.)
- Minimum return constraints
- Tracking error constraints
- Risk contribution inequality constraints

The latest version of Riskfolio-Lib includes inequality constraints on risk contributions, allowing for more flexible risk budgeting.

Sources: [CHANGELOG.rst:32-33](), [README.md:179]()

## Supported Risk Measures

Riskfolio-Lib supports 20 different risk measures for risk parity portfolio optimization:

### Dispersion Risk Measures
- Standard Deviation
- Square Root Kurtosis
- Mean Absolute Deviation (MAD)
- Gini Mean Difference (GMD)
- Conditional Value at Risk Range
- Tail Gini Range
- Entropic Value at Risk Range (added in version 7.0.0)
- Relativistic Value at Risk Range (added in version 7.0.0)

### Downside Risk Measures
- Semi Standard Deviation
- Square Root Semi Kurtosis
- First Lower Partial Moment (Omega Ratio)
- Second Lower Partial Moment (Sortino Ratio)
- Conditional Value at Risk (CVaR)
- Tail Gini
- Entropic Value at Risk (EVaR)
- Relativistic Value at Risk (RLVaR)

### Drawdown Risk Measures
- Ulcer Index for uncompounded cumulative returns
- Conditional Drawdown at Risk (CDaR) for uncompounded cumulative returns
- Entropic Drawdown at Risk (EDaR) for uncompounded cumulative returns
- Relativistic Drawdown at Risk (RLDaR) for uncompounded cumulative returns

Sources: [README.md:83-114](), [docs/source/portfolio.rst:166-188]()

## Implementation Architecture

```mermaid
flowchart TB
    subgraph "Portfolio Risk Parity Implementation"
        Portfolio["Portfolio Class"] --> RP["riskparity_portfolio()\nMethod"]
        Portfolio --> RRP["relaxed_riskparity_portfolio()\nMethod"]
        Portfolio --> FRP["factor_riskparity_portfolio()\nMethod"]
        
        RP --> CVXPY["CVXPY Optimizer"]
        RRP --> CVXPY
        FRP --> CVXPY
        
        CVXPY --> Solvers["Optimization Solvers\n(CLARABEL, MOSEK, etc.)"]
        
        RP --> RiskMeasures["RiskFunctions.py\nRisk Measure Implementations"]
        RRP --> RiskMeasures
        FRP --> RiskMeasures
        
        RP --> ConstraintsFuncs["ConstraintsFunctions.py\nConstraint Utilities"]
        RRP --> ConstraintsFuncs
        FRP --> ConstraintsFuncs
    end
    
    subgraph "Visualization and Analysis"
        Results["Portfolio Weights"] --> RC["Risk Contributions\nCalculation"]
        Results --> PlotFunctions["PlotFunctions.py"]
        
        RC --> RCPlot["plot_risk_con()\nRisk Contribution Plot"]
        PlotFunctions --> PiePlot["plot_pie()\nPortfolio Composition"]
        PlotFunctions --> BarPlot["plot_bar()\nPortfolio Weights"]
        PlotFunctions --> RiskReturnPlot["plot_risk_return()\nRisk-Return Profile"]
    end
    
    RP --> Results
    RRP --> Results
    FRP --> Results
```

Sources: [docs/source/portfolio.rst:141-188](), [README.md:182-186]()

## Solver Requirements

Different risk measures require different types of convex programming solvers:

| Risk Measure                        | LP | QP | SOCP | SDP | EXP | POW |
|-------------------------------------|----|----|------|-----|-----|-----|
| Standard Deviation                  |    |    | X    | X*  |     |     |
| Mean Absolute Deviation (MAD)       | X  |    |      |     |     |     |
| Gini Mean Difference (GMD)          |    |    |      |     |     | X** |
| Semi Standard Deviation             |    |    | X    |     |     |     |
| Square Root Kurtosis                |    |    |      | X   |     |     |
| Square Root Semi Kurtosis           |    |    |      | X   |     |     |
| First Lower Partial Moment          | X  |    |      |     |     |     |
| Second Lower Partial Moment         |    |    | X    |     |     |     |
| Conditional Value at Risk (CVaR)    | X  |    |      |     |     |     |
| Tail Gini                           |    |    |      |     |     | X** |
| Entropic Value at Risk (EVaR)       |    |    |      |     | X   |     |
| Relativistic Value at Risk (RLVaR)  |    |    |      |     |     | X** |
| CVaR Range                          | X  |    |      |     |     |     |
| Tail Gini Range                     |    |    |      |     |     | X** |
| EVaR Range                          |    |    |      |     | X   |     |
| RLVaR Range                         |    |    |      |     |     | X** |
| Ulcer Index                         |    |    | X    |     |     |     |
| Conditional Drawdown at Risk (CDaR) | X  |    |      |     |     |     |
| Entropic Drawdown at Risk (EDaR)    |    |    |      |     | X   |     |
| Relativistic Drawdown at Risk       |    |    |      |     |     | X** |

*When SDP graph theory constraints are included.  
**For these models, MOSEK is recommended as solver, as CLARABEL may not find a solution and SCS can be very slow.

- LP: Linear Programming
- QP: Quadratic Programming
- SOCP: Second Order Cone Programming
- SDP: Semidefinite Programming
- EXP: Exponential cone constraints
- POW: 3-dimensional power cone constraints

Sources: [README.md:204-248](), [docs/source/index.rst:219-483]()

## Evolution of Risk Parity in Riskfolio-Lib

The Risk Parity implementation in Riskfolio-Lib has evolved significantly across versions:

- **Initial Version**: Basic risk parity with 7 convex risk measures (v0.0.5)
- **Enhancements**: Added Relaxed Risk Parity model (v2.0.0)
- **Custom Constraints**: Added support for custom constraints in Relaxed Risk Parity (v4.3.0)
- **Factor Models**: Implemented risk parity based on explicit risk factors and principal components (v6.0.0)
- **Advanced Risk Measures**: Added two new risk measures (EVaR Range and RLVaR Range) (v7.0.0)
- **Inequality Constraints**: Added inequality constraints on risk contributions for variance (v7.0.0)

Sources: [CHANGELOG.rst:26-37](), [CHANGELOG.rst:62-71](), [CHANGELOG.rst:93-95](), [CHANGELOG.rst:142-144](), [CHANGELOG.rst:254-260]()

## Practical Considerations

When implementing risk parity portfolios, consider the following:

1. **Risk Measure Selection**: Different risk measures may lead to significantly different portfolios. Choose based on your investment objectives and market views.

2. **Solver Selection**: Some risk measures (especially those using POW constraints) require specific solvers like MOSEK for reliable results.

3. **Constraints**: Adding constraints can significantly affect the portfolio's properties. Risk parity with too many constraints may deviate from the risk parity principle.

4. **Factor Models**: For large portfolios or portfolios with clear factor exposures, consider using factor-based risk parity for more efficient optimization.

5. **Parameter Estimation**: Risk parity is sensitive to the quality of risk estimates. Robust covariance estimation methods are recommended.

Sources: [README.md:204-248](), [docs/source/portfolio.rst:141-188]()

---

# Page: Hierarchical Clustering Models

# Hierarchical Clustering Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/index.rst](docs/source/index.rst)
- [examples/Tutorial 24 - Hierarchical Risk Parity (HRP) Portfolio Optimization.ipynb](examples/Tutorial 24 - Hierarchical Risk Parity (HRP) Portfolio Optimization.ipynb)
- [examples/Tutorial 27 - HERC with Equal Weights within Clusters (HERC2).ipynb](examples/Tutorial 27 - HERC with Equal Weights within Clusters (HERC2).ipynb)
- [examples/Tutorial 28 - Hierarchical Clustering and Networks.ipynb](examples/Tutorial 28 - Hierarchical Clustering and Networks.ipynb)
- [examples/Tutorial 29 - Hierarchical Risk Parity (HRP) Portfolio Optimization with Constraints.ipynb](examples/Tutorial 29 - Hierarchical Risk Parity (HRP) Portfolio Optimization with Constraints.ipynb)
- [examples/Tutorial 30 - Nested Clustered Optimization (NCO).ipynb](examples/Tutorial 30 - Nested Clustered Optimization (NCO).ipynb)
- [examples/Tutorial 31 - Hierarchical Portfolios with Custom Covariance.ipynb](examples/Tutorial 31 - Hierarchical Portfolios with Custom Covariance.ipynb)
- [riskfolio/src/HCPortfolio.py](riskfolio/src/HCPortfolio.py)
- [riskfolio/src/PlotFunctions.py](riskfolio/src/PlotFunctions.py)

</details>



Hierarchical Clustering Models in Riskfolio-Lib provide robust methods for portfolio optimization based on hierarchical clustering techniques. These models address limitations in traditional optimization methods by leveraging the hierarchical structure of asset relationships to create more stable and diversified portfolios.

This document covers the implementation and usage of hierarchical clustering models within Riskfolio-Lib, including Hierarchical Risk Parity (HRP), Hierarchical Equal Risk Contribution (HERC), and Nested Clustered Optimization (NCO) approaches. For traditional portfolio optimization methods, see [Mean-Risk Models](#3.1) and [Risk Parity Models](#3.2).

## Hierarchical Clustering Portfolio Architecture

The hierarchical clustering portfolio optimization in Riskfolio-Lib is built around the `HCPortfolio` class which extends portfolio construction techniques using hierarchical clustering algorithms.

```mermaid
flowchart TD
    subgraph "HCPortfolio Architecture"
        HCP["HCPortfolio Class"] --> HC["_hierarchical_clustering()"]
        HCP --> RB["_recursive_bisection()"]
        HCP --> HRB["_hierarchical_recursive_bisection()"]
        HCP --> IW["_intra_weights()"]
        HCP --> IEW["_inter_weights()"]
        
        HC --> CLUSTER["Clustering Algorithms"]
        CLUSTER --> WARD["Ward Linkage"]
        CLUSTER --> SL["Single Linkage"]
        CLUSTER --> CL["Complete Linkage"]
        CLUSTER --> DBHT["DBHT Method"]
        
        RB --> HRP["Hierarchical Risk Parity"]
        HRB --> HERC["Hierarchical Equal Risk Contribution"]
        HRB --> HERC2["HERC with Equal Weights"]
        IW --> NCO1["NCO Intra-Cluster"]
        IEW --> NCO2["NCO Inter-Cluster"]
    end
```

Sources: [riskfolio/src/HCPortfolio.py:27-294](), [riskfolio/src/HCPortfolio.py:294-362](), [riskfolio/src/HCPortfolio.py:364-473](), [riskfolio/src/HCPortfolio.py:476-636]()

## HCPortfolio Class

The `HCPortfolio` class is the main implementation of hierarchical clustering models for portfolio optimization. It provides methods to create hierarchical clustering models and compute optimal portfolio weights based on these hierarchies.

### Class Initialization

```python
class HCPortfolio(object):
    def __init__(
        self,
        returns=None,
        alpha=0.05,
        a_sim=100,
        beta=None,
        b_sim=None,
        kappa=0.30,
        kappa_g=None,
        solver_rl="CLARABEL",
        solvers=["CLARABEL", "SCS", "ECOS"],
        w_max=None,
        w_min=None,
    ):
        # Class initialization code
```

Key parameters:
- `returns`: DataFrame of asset returns
- `alpha`: Significance level for risk measures (default: 0.05)
- `kappa`: Deformation parameter for RLVaR and RLDaR (default: 0.30)
- `solver_rl`: Solver for power cone programming (default: "CLARABEL")
- `solvers`: List of solvers for NCO (default: ["CLARABEL", "SCS", "ECOS"])
- `w_max`/`w_min`: Upper/lower bound constraints for weights

Sources: [riskfolio/src/HCPortfolio.py:27-99]()

## Portfolio Construction Methods

The `HCPortfolio` class implements several methods for portfolio construction based on hierarchical clustering.

```mermaid
flowchart TB
    subgraph "Hierarchical Clustering Portfolio Methods"
        direction TB
        
        DATA["Asset Returns Data"] --> HC["Hierarchical Clustering"]
        HC --> HRP["Hierarchical Risk Parity<br>(HRP)"]
        HC --> HERC["Hierarchical Equal Risk<br>Contribution (HERC)"]
        HC --> HERC2["HERC with Equal Weights<br>(HERC2)"]
        HC --> NCO["Nested Clustered<br>Optimization (NCO)"]
        
        HRP --> RB["Recursive Bisection"]
        HERC --> HRB["Hierarchical Recursive Bisection"]
        HERC2 --> HRB
        NCO --> INTRA["Intra-Cluster Optimization"]
        NCO --> INTER["Inter-Cluster Optimization"]
        
        RB --> WEIGHTS["Portfolio Weights"]
        HRB --> WEIGHTS
        INTRA --> OPT["Optimized Portfolio"]
        INTER --> OPT
    end
```

Sources: [riskfolio/src/HCPortfolio.py:160-214](), [riskfolio/src/HCPortfolio.py:364-473](), [riskfolio/src/HCPortfolio.py:476-636](), [riskfolio/src/HCPortfolio.py:641-726]()

### Hierarchical Risk Parity (HRP)

HRP is a portfolio optimization method that leverages hierarchical clustering to allocate assets based on their risk contribution. It constructs a hierarchical tree of assets based on their correlation/distance and then allocates weights through a top-down approach.

The main components of HRP implementation:

1. Hierarchical clustering creation with the `_hierarchical_clustering` method
2. Tree ordering using the `_seriation` method
3. Weight allocation using the `_recursive_bisection` method

The recursive bisection algorithm follows these steps:
1. Start with the entire cluster having a weight of 1
2. Divide the cluster into two sub-clusters
3. Compute the risk of each sub-cluster
4. Allocate weights inversely proportional to risk
5. Repeat the process recursively until reaching individual assets

```python
def _recursive_bisection(
    self,
    sort_order,
    rm="MV",
    rf=0,
    upper_bound=None,
    lower_bound=None,
):
    # Implementation of recursive bisection algorithm
```

Sources: [riskfolio/src/HCPortfolio.py:364-473]()

### Hierarchical Equal Risk Contribution (HERC)

HERC extends the HRP methodology by focusing on equal risk contribution across clusters. It uses a predefined number of clusters (determined by silhouette score or gap statistic) and allocates weights to ensure equal risk contribution between clusters and within each cluster.

There are two HERC variants:
1. **HERC**: Uses risk-based allocation within clusters
2. **HERC2**: Uses equal weights within clusters

The implementation centers on the `_hierarchical_recursive_bisection` method:

```python
def _hierarchical_recursive_bisection(
    self,
    Z,
    rm="MV",
    rf=0,
    linkage="ward",
    model="HERC",
    upper_bound=None,
    lower_bound=None,
):
    # Implementation of hierarchical recursive bisection
```

Key differences between HERC and HERC2:
- HERC uses risk-based weighting within clusters
- HERC2 uses equal weighting within clusters

Sources: [riskfolio/src/HCPortfolio.py:476-636]()

### Nested Clustered Optimization (NCO)

NCO is a two-level optimization approach that:
1. Performs optimization within each cluster (intra-cluster)
2. Performs optimization across clusters (inter-cluster)

The implementation uses two key methods:
- `_intra_weights`: Computes weights within each cluster
- `_inter_weights`: Computes weights between clusters

```python
def _intra_weights(self, Z, obj="MinRisk", rm="MV", rf=0, l=2):
    # Compute intra-cluster weights
    
def _inter_weights(self, intra_weights, obj="MinRisk", rm="MV", rf=0, l=2):
    # Compute inter-cluster weights
```

NCO supports multiple objective functions:
- `MinRisk`: Minimum Risk
- `MaxRet`: Maximum Return
- `Utility`: Maximum Utility Function
- `ERC`: Equal Risk Contribution

Sources: [riskfolio/src/HCPortfolio.py:641-726]()

## Clustering Methods

The `HCPortfolio` class supports several methods for hierarchical clustering.

```mermaid
flowchart LR
    subgraph "Hierarchical Clustering Process"
        RETURNS["Asset Returns"] --> CODEP["Codependence Matrix"]
        CODEP --> DIST["Distance Matrix"]
        DIST --> LINKAGE["Linkage Method"]
        LINKAGE --> CLUSTERS["Asset Clusters"]
        
        LINKAGE --> WARD["Ward"]
        LINKAGE --> SINGLE["Single"]
        LINKAGE --> COMPLETE["Complete"]
        LINKAGE --> AVERAGE["Average"]
        LINKAGE --> DBHT["DBHT Algorithm"]
        
        CODEP --> PEARSON["Pearson Correlation"]
        CODEP --> SPEARMAN["Spearman Correlation"]
        CODEP --> KENDALL["Kendall Correlation"]
        CODEP --> TAIL["Tail Dependency"]
        CODEP --> MI["Mutual Information"]
    end
```

Sources: [riskfolio/src/HCPortfolio.py:294-361]()

### Codependence Metrics

Codependence metrics determine how distances between assets are measured:

| Codependence Type | Description |
|-------------------|-------------|
| `pearson` | Pearson correlation coefficient |
| `spearman` | Spearman's rank correlation |
| `kendall` | Kendall's tau correlation |
| `abs_pearson` | Absolute Pearson correlation |
| `abs_spearman` | Absolute Spearman correlation |
| `abs_kendall` | Absolute Kendall correlation |
| `distance` | Distance correlation |
| `mutual_info` | Mutual information |
| `tail` | Tail dependency |
| `gerber1` | Gerber statistic 1 |
| `gerber2` | Gerber statistic 2 |

Sources: [riskfolio/src/HCPortfolio.py:303-320]()

### Linkage Methods

Linkage methods determine how clusters are formed:

| Linkage Method | Description |
|----------------|-------------|
| `ward` | Minimizes variance within clusters |
| `single` | Nearest neighbor distance |
| `complete` | Furthest neighbor distance |
| `average` | Average distance between all pairs |
| `DBHT` | Direct Bubble Hierarchical Tree algorithm |

The DBHT method is particularly useful for financial time series as it often produces more meaningful clusters.

Sources: [riskfolio/src/HCPortfolio.py:326-361]()

## Optimal Number of Clusters

For HERC, HERC2, and NCO, which require a predefined number of clusters, the library provides methods to determine the optimal number:

1. `two_diff_gap_stat`: Two difference gap statistic
2. `std_silhouette_score`: Standardized silhouette score

```python
if model in {"HERC", "HERC2", "NCO"}:
    # optimal number of clusters
    if k is None:
        if opt_k_method == "twodiff":
            k, _ = af.two_diff_gap_stat(dist, clustering, max_k)
        elif opt_k_method == "stdsil":
            k, _ = af.std_silhouette_score(dist, clustering, max_k)
        else:
            raise ValueError(
                "The only opt_k_method available are twodiff and stdsil"
            )
```

Sources: [riskfolio/src/HCPortfolio.py:347-360]()

## Visualization Tools

Riskfolio-Lib provides extensive visualization tools for hierarchical clustering models through the `PlotFunctions` module.

### Dendrogram Visualization

Dendrograms visualize the hierarchical structure of asset clusters:

```python
# Example usage
ax = rp.plot_dendrogram(returns=Y, 
                         codependence='pearson',
                         linkage='ward',
                         k=None, 
                         max_k=10,
                         leaf_order=True,
                         ax=None)
```

Sources: [riskfolio/src/PlotFunctions.py:3996-4147]()

### Network Visualization

Network graphs show the relationships between assets:

```python
# Example usage
ax = rp.plot_network(returns=Y,
                      codependence='pearson',
                      linkage='ward',
                      k=None,
                      max_k=10,
                      alpha_tail=0.05,
                      leaf_order=True,
                      kind='spring',
                      ax=None)
```

Sources: [riskfolio/src/PlotFunctions.py:4149-4376]()

### Cluster Network Visualization

This combines hierarchical clustering with network visualization:

```python
# Example usage
ax = rp.plot_clusters_network(returns=Y,
                              codependence='pearson',
                              linkage='ward',
                              k=None,
                              max_k=10,
                              leaf_order=True,
                              kind='spring',
                              ax=None)
```

Sources: [riskfolio/src/PlotFunctions.py:4531-4753]()

## Risk Measures Compatibility

Hierarchical clustering models in Riskfolio-Lib support a wide range of risk measures:

### Dispersion Risk Measures
- Standard Deviation (MV)
- Variance
- Square Root Kurtosis (KT)
- Mean Absolute Deviation (MAD)
- Gini Mean Difference (GMD)
- Range and range-based measures

### Downside Risk Measures
- Semi Standard Deviation (MSV)
- Square Root Semi Kurtosis (SKT)
- Lower Partial Moments (FLPM, SLPM)
- Value at Risk (VaR)
- Conditional Value at Risk (CVaR)
- Tail Gini (TG)
- Entropic Value at Risk (EVaR)
- Relativistic Value at Risk (RLVaR)

### Drawdown Risk Measures
- Average Drawdown
- Ulcer Index
- Drawdown at Risk (DaR)
- Conditional Drawdown at Risk (CDaR)
- Entropic Drawdown at Risk (EDaR)
- Relativistic Drawdown at Risk (RLDaR)
- Maximum Drawdown (MDD)

Sources: [README.md:116-156]()

## Usage Example

Below is a simplified example of how to use hierarchical clustering models in Riskfolio-Lib:

```python
import riskfolio as rp
import pandas as pd

# Asset returns data
Y = pd.DataFrame(...)  # Your returns data

# Initialize HCPortfolio object
port = rp.HCPortfolio(returns=Y)

# For HRP
w_hrp = port.optimization(model='HRP',
                           codependence='pearson',
                           linkage='ward',
                           rm='MV')

# For HERC
w_herc = port.optimization(model='HERC',
                            codependence='pearson',
                            linkage='ward',
                            rm='MV')

# For HERC2
w_herc2 = port.optimization(model='HERC2',
                             codependence='pearson',
                             linkage='ward',
                             rm='MV')

# For NCO
w_nco = port.optimization(model='NCO',
                           codependence='pearson',
                           linkage='ward',
                           rm='MV',
                           obj='MinRisk')
```

Sources: [examples/Tutorial 24 - Hierarchical Risk Parity (HRP) Portfolio Optimization.ipynb](), [examples/Tutorial 27 - HERC with Equal Weights within Clusters (HERC2).ipynb](), [examples/Tutorial 30 - Nested Clustered Optimization (NCO).ipynb]()

## Constraints in Hierarchical Models

While traditional hierarchical clustering models like HRP don't naturally accommodate constraints, Riskfolio-Lib extends these methods to support upper and lower bounds on weights.

```python
# Example: HRP with constraints
w_max = pd.Series(0.10, index=assets)  # maximum weight of 10% per asset
w_min = pd.Series(0.01, index=assets)  # minimum weight of 1% per asset

port = rp.HCPortfolio(returns=Y, w_max=w_max, w_min=w_min)
w_hrp = port.optimization(model='HRP', 
                          codependence='pearson',
                          linkage='ward',
                          rm='MV')
```

Sources: [examples/Tutorial 29 - Hierarchical Risk Parity (HRP) Portfolio Optimization with Constraints.ipynb](), [riskfolio/src/HCPortfolio.py:78-99]()

## Performance Comparison

Hierarchical clustering models often provide more stable portfolios compared to traditional optimization approaches, especially in cases of estimation error and non-normal returns. These methods are particularly useful for:

1. High-dimensional portfolios with many assets
2. Scenarios with limited historical data
3. Markets with high volatility or regime changes
4. When seeking improved diversification

The table below summarizes key characteristics of hierarchical clustering models compared to traditional approaches:

| Feature | Mean-Variance | Risk Parity | HRP | HERC/HERC2 | NCO |
|---------|---------------|-------------|-----|------------|-----|
| Complexity | Medium | Low | Low | Medium | High |
| Stability | Low | Medium | High | High | High |
| Parameter sensitivity | High | Medium | Low | Low | Medium |
| Diversification | Variable | High | High | High | High |
| Flexibility | High | Medium | Low | Medium | High |
| Constraints support | Full | Full | Limited | Limited | Full |

Sources: [README.md:116-176]()

---

# Page: Robust Optimization Models

# Robust Optimization Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.rst](CHANGELOG.rst)
- [README.md](README.md)
- [docs/source/biblio.bib](docs/source/biblio.bib)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/portfolio.rst](docs/source/portfolio.rst)
- [examples/Tutorial 38 - Mean Kurtosis Optimization.ipynb](examples/Tutorial 38 - Mean Kurtosis Optimization.ipynb)
- [examples/Tutorial 39 - Mean Semi Kurtosis Optimization.ipynb](examples/Tutorial 39 - Mean Semi Kurtosis Optimization.ipynb)

</details>



This page covers the robust optimization approaches implemented in Riskfolio-Lib for handling uncertainty in input parameters when constructing portfolios. Robust optimization models are designed to address the sensitivity of portfolio optimization to estimation errors in expected returns and covariance matrices.

For information about other portfolio optimization approaches like Mean-Risk models, see [Mean-Risk Models](#3.1), or for Risk Parity models, see [Risk Parity Models](#3.2).

## Introduction to Robust Optimization

Robust optimization addresses the challenge of parameter uncertainty in portfolio construction. While traditional Markowitz optimization assumes perfect knowledge of expected returns and covariances, robust optimization acknowledges that these parameters are estimates subject to error. By explicitly accounting for uncertainty, robust optimization produces portfolios that are less sensitive to estimation errors and potentially more stable out-of-sample.

In Riskfolio-Lib, robust optimization is implemented primarily through the Worst Case Mean Variance approach, which finds portfolios that perform best under the worst-case scenario within defined uncertainty sets.

Sources: [README.md:164-177](), [docs/source/portfolio.rst:238-246]()

## Theoretical Framework

Robust optimization in portfolio management addresses parameter uncertainty by defining uncertainty sets for expected returns (μ) and/or the covariance matrix (Σ). The optimization then seeks to maximize performance under the worst-case scenario within these uncertainty sets.

### Uncertainty Sets

Riskfolio-Lib implements two types of uncertainty sets:

1. **Box Uncertainty Sets**: Define bounds around the estimated parameters
   - For mean vector: U<sup>box</sup><sub>μ</sub> = {μ | |μ - μ̂| ≤ δ}
   - For covariance matrix: U<sup>box</sup><sub>Σ</sub> = {Σ | Σ<sub>lower</sub> ≤ Σ ≤ Σ<sub>upper</sub>, Σ ≽ 0}

2. **Elliptical Uncertainty Sets**: Define ellipsoids around the estimated parameters
   - For mean vector: U<sup>ellip</sup><sub>μ</sub> = {μ | (μ - μ̂)Σ<sup>-1</sup><sub>μ</sub>(μ - μ̂)<sup>T</sup> ≤ k<sup>2</sup><sub>μ</sub>}
   - For covariance matrix: U<sup>ellip</sup><sub>Σ</sub> = {Σ | (vec(Σ) - vec(Σ̂))Σ<sup>-1</sup><sub>Σ</sub>(vec(Σ) - vec(Σ̂))<sup>T</sup> ≤ k<sup>2</sup><sub>Σ</sub>, Σ ≽ 0}

Sources: [docs/source/portfolio.rst:292-307]()

### Objective Functions

Riskfolio-Lib implements four types of objective functions for worst-case optimization:

```mermaid
graph TD
    subgraph "Worst Case Objective Functions"
        A["Worst Case Maximum Return"]
        B["Worst Case Minimum Risk"]
        C["Worst Case Maximum Risk Adjusted Return Ratio"]
        D["Worst Case Maximum Utility"]
    end

    A --> "max min(μw)"
    B --> "min max(w'Σw)"
    C --> "max min(μw-rf)/max(√w'Σw)"
    D --> "max min(μw)-λ·max(w'Σw)"
```

Sources: [docs/source/portfolio.rst:246-282]()

## Implementation in Riskfolio-Lib

Robust optimization is implemented in Riskfolio-Lib through the `Portfolio` class, which provides methods to estimate the required parameters and run the optimization.

### Architecture and Component Interaction

```mermaid
graph TD
    subgraph "Robust Optimization Components"
        PO["Portfolio Object"] --> EP["Estimation of Parameters"]
        EP --> WMPVO["Worst Case Mean Variance Portfolio Optimization"]
        EP --> UE["Uncertainty Estimation"]
        UE --> BUS["Box Uncertainty Sets"]
        UE --> EUS["Elliptical Uncertainty Sets"]
        WMPVO --> OF["Objective Functions"]
        OF --> WCMR["Worst Case Maximum Return"]
        OF --> WCMIR["Worst Case Minimum Risk"]
        OF --> WCMRAR["Worst Case Maximum Risk Adjusted Return"]
        OF --> WCMU["Worst Case Maximum Utility"]
    end
```

Sources: [README.md:164-172](), [docs/source/portfolio.rst:238-282]()

### Key Parameters and Methods

The primary interface for robust optimization in Riskfolio-Lib is through the `Portfolio` class's `optimization` method with the model set to 'RMDP' (Robust Mean Deviation Portfolio).

#### Estimating Uncertainty Sets

Uncertainty sets in Riskfolio-Lib can be estimated using two approaches:

1. **Bootstrapping methods**: Generate multiple samples from the historical data to estimate parameter uncertainty
2. **Normal assumption method**: Assume parameters follow a normal distribution and estimate uncertainty analytically

Sources: [README.md:164-172](), [CHANGELOG.rst:251-252]()

## Working with Robust Optimization Models

### Basic Usage Pattern

The typical workflow for robust optimization in Riskfolio-Lib follows these steps:

```mermaid
flowchart TD
    A["1. Create Portfolio Object"] --> B["2. Estimate Input Parameters"]
    B --> C["3. Define Uncertainty Sets"]
    C --> D["4. Select Objective Function"]
    D --> E["5. Set Constraints"]
    E --> F["6. Run Optimization"]
    F --> G["7. Analyze Results"]
```

Sources: [examples/Tutorial 39 - Mean Semi Kurtosis Optimization.ipynb:432-464]()

### Code Example Structure

While not directly showing robust optimization, the structure of optimization code in Riskfolio-Lib follows this pattern:

1. Create portfolio object with returns data
2. Estimate parameters using appropriate methods
3. Set the model to 'RMDP' for robust optimization
4. Choose objective function (e.g., 'MinRisk', 'MaxRet', 'Utility', 'Sharpe')
5. Run optimization with appropriate parameters for uncertainty sets
6. Analyze and visualize the results

Sources: [examples/Tutorial 39 - Mean Semi Kurtosis Optimization.ipynb:432-464]()

## Comparison with Other Optimization Approaches

Robust optimization differs from other portfolio optimization approaches in Riskfolio-Lib in how it handles parameter uncertainty:

| Approach | Parameter Handling | Key Advantage | Best Used When |
|----------|-------------------|---------------|----------------|
| Mean-Risk Models | Point estimates | Simple, intuitive | High confidence in estimates |
| Risk Parity | Focuses only on risk | Less sensitive to return estimates | Return forecasting is difficult |
| Hierarchical Methods | Data-driven clustering | Diversification based on correlations | Complex dependency structures |
| Robust Optimization | Explicit uncertainty modeling | Stability to estimation errors | Parameter uncertainty is high |

Sources: [README.md:39-172](), [docs/source/portfolio.rst:238-315]()

## Advanced Topics

### Ordered Weighted Averaging (OWA)

Another approach to handle uncertainty in Riskfolio-Lib is the Ordered Weighted Averaging (OWA) portfolio, which can be viewed as a generalization of robust optimization. It assigns weights to ordered returns to control the influence of extreme observations.

### Uncertainty Set Calibration

The performance of robust optimization heavily depends on the calibration of uncertainty sets. Riskfolio-Lib provides tools to calculate uncertainty sets based on:

1. Historical data
2. User-defined parameters
3. Bootstrapping methods

Sources: [README.md:166-167](), [CHANGELOG.rst:251-252]()

## Example Applications

Robust optimization is particularly useful in the following scenarios:

1. When historical data is limited or noisy
2. During periods of market stress or regime changes
3. For portfolios with long investment horizons where parameter uncertainty accumulates
4. When investors have asymmetric preferences regarding estimation errors (e.g., more concerned with overestimation of returns)

Sources: [README.md:164-172](), [docs/source/portfolio.rst:238-315]()

## Integration with Riskfolio-Lib Ecosystem

Robust optimization in Riskfolio-Lib integrates with other components of the library, such as:

1. Constraints functions for building linear constraints
2. Risk measures for evaluating portfolio risk
3. Visualization tools for analyzing optimization results
4. Parameter estimation methods for generating initial estimates

```mermaid
graph TD
    subgraph "Riskfolio-Lib Ecosystem"
        RO["Robust Optimization"] <--> PE["Parameter Estimation"]
        RO <--> CF["Constraints Functions"]
        RO <--> RM["Risk Measures"]
        RO <--> VT["Visualization Tools"]
        RO <--> RP["Reports Generation"]
    end
```

Sources: [README.md:164-193]()

## Solver Selection

Robust optimization problems in Riskfolio-Lib typically involve Second Order Cone Programming (SOCP) or Semidefinite Programming (SDP). Selecting an appropriate solver is important for efficiency:

| Problem Type | Recommended Solvers |
|--------------|---------------------|
| Box uncertainty for mean vector | CLARABEL, MOSEK, OSQP |
| Elliptical uncertainty for mean vector | CLARABEL, MOSEK |
| Box uncertainty for covariance matrix | MOSEK, SCS |
| Elliptical uncertainty for covariance matrix | MOSEK |

Sources: [README.md:203-249]()

This page provides an overview of robust optimization models in Riskfolio-Lib. For practical implementation, it's recommended to consult the documentation and examples provided with the library.

---

# Page: Risk Measures

# Risk Measures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/index.rst](docs/source/index.rst)
- [riskfolio/src/OwaWeights.py](riskfolio/src/OwaWeights.py)
- [riskfolio/src/ParamsEstimation.py](riskfolio/src/ParamsEstimation.py)
- [riskfolio/src/Reports.py](riskfolio/src/Reports.py)
- [riskfolio/src/RiskFunctions.py](riskfolio/src/RiskFunctions.py)

</details>



## Purpose and Scope

This document provides an overview of the risk measures implemented in Riskfolio-Lib. Risk measures are a fundamental component of portfolio optimization, quantifying the risk associated with a portfolio or individual assets. Riskfolio-Lib implements 24+ risk measures across three main categories, allowing users to select the most appropriate one for their specific optimization goals. For information about using these risk measures in portfolio optimization models, see [Portfolio Optimization Models](#3).

## Risk Measure Categories

Riskfolio-Lib organizes risk measures into three distinct categories, each offering different approaches to measuring investment risk:

```mermaid
graph TD
    subgraph "Risk Measure Categories"
        RM["Risk Measures"] --> Disp["Dispersion Risk Measures"]
        RM --> Down["Downside Risk Measures"]
        RM --> Draw["Drawdown Risk Measures"]
    end
    
    Disp --> |"captures spread of<br>all returns"| DispEx["Examples: Standard Deviation,<br>MAD, GMD, Range measures"]
    Down --> |"focuses on<br>negative returns"| DownEx["Examples: Semi Deviation,<br>CVaR, EVaR, Worst Realization"]
    Draw --> |"measures declines<br>from peaks"| DrawEx["Examples: Maximum Drawdown,<br>CDaR, EDaR, Ulcer Index"]
```

Sources: [README.md:45-156](), [riskfolio/src/RiskFunctions.py:24-67]()

### Dispersion Risk Measures

Dispersion risk measures quantify the spread or variation of returns around a central value, considering both positive and negative deviations:

| Risk Measure | Abbreviation | Description |
|--------------|--------------|-------------|
| Standard Deviation | MV | Square root of variance; classical measure of dispersion |
| Square Root Kurtosis | KT | Measures the "tailedness" of the returns distribution |
| Mean Absolute Deviation | MAD | Average absolute deviation from the mean |
| Gini Mean Difference | GMD | Average absolute difference between all pairs of returns |
| Conditional Value at Risk Range | CVRG | Range between the CVaR of losses and gains |
| Tail Gini Range | TGRG | Range between the Tail Gini of losses and gains |
| Entropic Value at Risk Range | EVRG | Range between the EVaR of losses and gains |
| Relativistic Value at Risk Range | RVRG | Range between the RLVaR of losses and gains |
| Range | RG | Difference between the maximum and minimum returns |

Sources: [README.md:48-59](), [docs/source/index.rst:74-85](), [riskfolio/src/RiskFunctions.py:70-103](), [riskfolio/src/RiskFunctions.py:1441-1717]()

### Downside Risk Measures

Downside risk measures focus on the potential for losses, considering only negative deviations from the expected return or a target:

| Risk Measure | Abbreviation | Description |
|--------------|--------------|-------------|
| Semi Standard Deviation | MSV | Standard deviation of returns below the mean |
| Square Root Semi Kurtosis | SKT | Measures the "tailedness" of the distribution below the mean |
| First Lower Partial Moment | FLPM | Average of returns below a target (Omega Ratio) |
| Second Lower Partial Moment | SLPM | Square root of average squared returns below a target (Sortino Ratio) |
| Conditional Value at Risk | CVaR | Expected loss exceeding Value at Risk |
| Tail Gini | TG | Risk measure considering the shape of tail distributions |
| Entropic Value at Risk | EVaR | Risk measure based on entropy theory |
| Relativistic Value at Risk | RLVaR | Risk measure inspired by relativistic theory |
| Worst Realization | WR | Worst observed return (Minimax) |

Sources: [README.md:62-72](), [docs/source/index.rst:86-97](), [riskfolio/src/RiskFunctions.py:106-578]()

### Drawdown Risk Measures

Drawdown risk measures focus on the decline from historical peaks, capturing the potential for large losses from previous high points:

| Risk Measure | Abbreviation | Description |
|--------------|--------------|-------------|
| Average Drawdown | ADD | Average of all drawdowns |
| Ulcer Index | UCI | Square root of average squared drawdowns |
| Drawdown at Risk | DaR | Drawdown at specified significance level |
| Conditional Drawdown at Risk | CDaR | Expected drawdown exceeding DaR |
| Entropic Drawdown at Risk | EDaR | Drawdown risk measure based on entropy theory |
| Relativistic Drawdown at Risk | RLDaR | Drawdown risk measure inspired by relativistic theory |
| Maximum Drawdown | MDD | Maximum observed drawdown (Calmar Ratio) |

Sources: [README.md:74-81](), [docs/source/index.rst:98-105](), [riskfolio/src/RiskFunctions.py:681-1438]()

## Mathematical Formulations

Each risk measure has its own mathematical formulation. Here are examples of core risk measures from each category:

### Mean Absolute Deviation (MAD)

The MAD measures the average absolute deviation from the mean:

$$\text{MAD}(X) = \frac{1}{T}\sum_{t=1}^{T} | X_{t} - \mathbb{E}(X_{t}) |$$

Implementation: [riskfolio/src/RiskFunctions.py:70-103]()

### Conditional Value at Risk (CVaR)

The CVaR measures the expected loss exceeding the Value at Risk:

$$\text{CVaR}_{\alpha}(X) = \text{VaR}_{\alpha}(X) + \frac{1}{\alpha T} \sum_{t=1}^{T} \max(-X_{t} - \text{VaR}_{\alpha}(X), 0)$$

Implementation: [riskfolio/src/RiskFunctions.py:265-307]()

### Maximum Drawdown (MDD)

The MDD measures the maximum observed decline from a historical peak:

$$\text{MDD}(X) = \max_{j \in (0,T)} \left[\max_{t \in (0,j)} \left ( \sum_{i=0}^{t}X_{i} \right ) - \sum_{i=0}^{j}X_{i} \right]$$

Implementation: [riskfolio/src/RiskFunctions.py:681-727]()

Sources: [riskfolio/src/RiskFunctions.py:70-1717]()

## Programming Techniques for Risk Measures

Different risk measures require different programming techniques for implementation, which affects solver selection and optimization performance:

| Risk Measure | Programming Technique | Description |
|--------------|------------------------|-------------|
| Variance (MV) | SOCP, SDP* | Second-order cone or semidefinite programming |
| Mean Absolute Deviation (MAD) | LP | Linear programming |
| Gini Mean Difference (GMD) | POW** | Power cone programming |
| Semi Variance (MSV) | SOCP | Second-order cone programming |
| Kurtosis (KT) | SDP | Semidefinite programming |
| CVaR, CVRG | LP | Linear programming |
| EVaR, EVRG, EDaR | EXP | Exponential cone programming |
| RLVaR, RVRG, RLDaR | POW** | Power cone programming |
| Maximum Drawdown (MDD) | LP | Linear programming |

*SDP when graph theory constraints are included. With integer programming graph theory constraints, the model uses SOCP formulation.

**For POW models, MOSEK solver is highly recommended as CLARABEL may not find solutions and SCS can be computationally intensive.

```mermaid
flowchart LR
    subgraph "Programming Techniques"
        LP["Linear Programming<br>(Linear objective and constraints)"]
        QP["Quadratic Programming<br>(Quadratic objective, linear constraints)"]
        SOCP["Second Order Cone Programming<br>(Second-order cone constraints)"]
        SDP["Semidefinite Programming<br>(Positive semidefinite constraints)"]
        EXP["Exponential Cone Programming<br>(Exponential cone constraints)"]
        POW["Power Cone Programming<br>(3D power cone constraints)"]
    end
    
    subgraph "Risk Measures Examples"
        MAD["MAD, CVaR, CVRG, MDD"]
        MV["Variance (MV), MSV, SLPM"]
        KT["Kurtosis (KT), SKT"]
        EVaR["EVaR, EVRG, EDaR"]
        RLVaR["RLVaR, RVRG, RLDaR"]
        GMD["GMD, TG, TGRG"]
    end
    
    LP --> MAD
    SOCP --> MV
    SDP --> KT
    EXP --> EVaR
    POW --> RLVaR
    POW --> GMD
```

Sources: [README.md:207-249](), [docs/source/index.rst:222-467]()

## Integration with Portfolio Optimization

Risk measures serve as the foundation for portfolio optimization in Riskfolio-Lib. They're primarily used in:

1. **Risk Minimization**: Finding portfolios with the lowest possible risk
2. **Risk-Return Optimization**: Balancing risk against expected returns
3. **Risk Parity**: Equalizing risk contributions across assets
4. **Risk-Adjusted Performance**: Maximizing risk-adjusted return ratios

```mermaid
graph TD
    subgraph "Portfolio Optimization Flow"
        RM["Risk Measures"] --> |"objective"| Opt["Portfolio Optimization"]
        Data["Asset Returns Data"] --> |"input"| Opt
        Const["Constraints"] --> |"restrictions"| Opt
        Opt --> Weights["Portfolio Weights"]
        Weights --> RC["Risk Contributions"]
        Weights --> PM["Performance Metrics"]
        Weights --> Reports["Portfolio Reports"]
    end
    
    subgraph "Risk Functions Integration"
        RiskFunctions["RiskFunctions.py"] --> |"calculates"| RM
        RiskFunctions --> |"calculates"| RC
        RC --> Reports
        Portfolio["Portfolio.py"] --> |"uses"| RiskFunctions
        HCPortfolio["HCPortfolio.py"] --> |"uses"| RiskFunctions
        Reports["Reports.py"] --> |"includes"| RiskFunctions
    end
```

Sources: [README.md:39-45](), [riskfolio/src/Reports.py:216-270]()

## Risk Measure Selection

When selecting a risk measure for portfolio optimization, consider:

1. **Portfolio Objectives**: Different measures align with different investment goals
2. **Return Distribution**: Some measures are better suited for non-normal distributions
3. **Time Horizon**: Drawdown measures may be more appropriate for longer horizons
4. **Computational Complexity**: More complex measures may require specialized solvers
5. **Interpretability**: Some measures are more intuitive for stakeholders

For complex portfolio optimization problems, the choice of risk measure can significantly impact:
- Portfolio composition and diversification
- Robustness to market shocks
- Out-of-sample performance
- Computational efficiency of the optimization process

Sources: [README.md:45-191](), [riskfolio/src/Reports.py:36-191]()

## Risk Measure Calculation and Reporting

Riskfolio-Lib provides tools to calculate risk measures directly and include them in portfolio reports:

```mermaid
graph TD
    subgraph "Risk Calculation and Reporting"
        RF["RiskFunctions.py"] --> |"implements"| Disp["Dispersion Measures"]
        RF --> |"implements"| Down["Downside Measures"]
        RF --> |"implements"| Draw["Drawdown Measures"]
        
        OW["OwaWeights.py"] --> |"supports"| GMD["GMD()"]
        OW --> |"supports"| TG["TG()"]
        OW --> |"supports"| CVRG["CVRG()"]
        OW --> |"supports"| TGRG["TGRG()"]
        
        RF --> |"used by"| Rep["Reports.py"]
        Rep --> |"generates"| JR["jupyter_report()"]
        Rep --> |"generates"| ER["excel_report()"]
    end
```

The `jupyter_report()` and `excel_report()` functions in Reports.py automatically calculate and display risk metrics for a given portfolio:

```python
# Example: Creating a portfolio report with risk measures
rp.jupyter_report(returns,
                 w,
                 rm='MV',  # Risk measure: Mean-Variance
                 rf=0,
                 alpha=0.05,
                 height=6,
                 width=14)
```

Sources: [riskfolio/src/Reports.py:36-356](), [riskfolio/src/OwaWeights.py:16-27](), [riskfolio/src/RiskFunctions.py:24-67]()

## Risk Contributions

Beyond measuring portfolio risk, Riskfolio-Lib can calculate the contribution of each asset to the total portfolio risk using the `Risk_Contribution()` function in `RiskFunctions.py`:

```python
# Example: Calculating risk contributions
rc = rp.Risk_Contribution(w, cov=cov, returns=returns, rm='CVaR', alpha=0.05)
```

This helps investors understand which assets are driving portfolio risk and is essential for risk parity strategies.

Sources: [README.md:177-186](), [riskfolio/src/Reports.py:254-270]()

## Solver Compatibility

When working with different risk measures, it's important to select compatible solvers:

| Risk Measure Type | Recommended Solvers |
|-------------------|---------------------|
| LP (MAD, CVaR, MDD) | CLARABEL, MOSEK, SCS, ECOS |
| SOCP (MV, MSV, UCI) | CLARABEL, MOSEK, SCS, ECOS |
| SDP (KT, SKT) | MOSEK, SCS |
| EXP (EVaR, EDaR, EVRG) | CLARABEL, MOSEK, SCS |
| POW (GMD, TG, RLVaR) | MOSEK (strongly recommended), CLARABEL, SCS |

For power cone programming models (GMD, TG, TGRG, RLVaR, RVRG, RLDaR), MOSEK is highly recommended as other solvers may struggle to find solutions or take excessive time.

Sources: [README.md:207-248](), [docs/source/index.rst:215-483]()

## Summary

Riskfolio-Lib offers a comprehensive suite of risk measures that form the foundation of its portfolio optimization capabilities. From traditional dispersion measures to advanced drawdown and entropic risk metrics, the library provides tools for sophisticated risk management across diverse market conditions and investment objectives.

---

# Page: Dispersion Risk Measures

# Dispersion Risk Measures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/index.rst](docs/source/index.rst)
- [riskfolio/src/OwaWeights.py](riskfolio/src/OwaWeights.py)
- [riskfolio/src/ParamsEstimation.py](riskfolio/src/ParamsEstimation.py)
- [riskfolio/src/Reports.py](riskfolio/src/Reports.py)
- [riskfolio/src/RiskFunctions.py](riskfolio/src/RiskFunctions.py)

</details>



This page provides a comprehensive overview of dispersion risk measures implemented in Riskfolio-Lib. Dispersion risk measures quantify the spread or variability of returns around a central value (typically the mean). These measures are fundamental components in portfolio optimization as they help evaluate investment risk from the perspective of return deviation.

For information about other categories of risk measures, see [Downside Risk Measures](#4.2) and [Drawdown Risk Measures](#4.3).

## Overview of Dispersion Risk Measures

Dispersion risk measures differ from other risk measures in that they consider both positive and negative deviations from the expected return. This contrasts with downside risk measures that focus only on negative deviations, and drawdown risk measures that focus on declines from peak values.

```mermaid
flowchart TD
    subgraph "Risk Measures in Riskfolio-Lib"
        direction TB
        RM["Risk Measures"] --> DIS["Dispersion Measures"]
        RM --> DOWN["Downside Measures"]
        RM --> DRAW["Drawdown Measures"]
        
        DIS --> STD["Standard Deviation"]
        DIS --> MAD["Mean Absolute Deviation"]
        DIS --> GMD["Gini Mean Difference"]
        DIS --> KURT["Square Root Kurtosis"]
        DIS --> RNG["Range Measures"]
        
        RNG --> RG["Range"]
        RNG --> CVRG["CVaR Range"]
        RNG --> TGRG["Tail Gini Range"]
        RNG --> EVRG["Entropic VaR Range"]
        RNG --> RVRG["Relativistic VaR Range"]
    end
```

Sources: [README.md:47-59](), [riskfolio/src/RiskFunctions.py:24-67]()

## Mathematical Definitions

### Standard Deviation

Standard deviation measures the average deviation of returns from their mean. It's the most commonly used risk measure in finance:

$$\sigma(X) = \sqrt{\frac{1}{T-1}\sum_{t=1}^{T} (X_t - \mathbb{E}[X])^2}$$

Where $X$ is the returns series, $T$ is the number of observations, and $\mathbb{E}[X]$ is the expected return.

### Mean Absolute Deviation (MAD)

Mean Absolute Deviation calculates the average absolute deviation from the mean:

$$\text{MAD}(X) = \frac{1}{T}\sum_{t=1}^{T} |X_t - \mathbb{E}[X]|$$

This measure is implemented in the `MAD(X)` function:

Sources: [riskfolio/src/RiskFunctions.py:70-103]()

### Gini Mean Difference (GMD)

The Gini Mean Difference measures the expected absolute difference between two randomly selected returns:

$$\text{GMD}(X) = \frac{1}{T(T-1)}\sum_{i=1}^{T}\sum_{j=1}^{T} |X_i - X_j|$$

This can be calculated using Ordered Weighted Averaging (OWA) weights:

$$\text{GMD}(X) = \sum_{i=1}^{T} w_i X_{(i)}$$

Where $X_{(i)}$ are the ordered returns and $w_i$ are specific weights.

Sources: [riskfolio/src/RiskFunctions.py:1441-1472](), [riskfolio/src/OwaWeights.py:60-83]()

### Square Root Kurtosis

Square Root Kurtosis measures the "tailedness" of the return distribution:

$$\text{Kurt}(X) = \left[\frac{1}{T}\sum_{t=1}^{T} (X_t - \mathbb{E}[X])^4\right]^{1/2}$$

Unlike the traditional kurtosis, this measure has the same unit as the returns.

Sources: [riskfolio/src/RiskFunctions.py:146-183]()

### Range Measures

Range measures evaluate the spread between the worst and best scenarios, or between specific quantiles.

#### Range (RG)

The range is the difference between the maximum and minimum returns:

$$\text{RG}(X) = \max(X) - \min(X)$$

This can be calculated using OWA weights.

Sources: [riskfolio/src/RiskFunctions.py:1513-1543](), [riskfolio/src/OwaWeights.py:195-216]()

#### Conditional Value at Risk Range (CVRG)

The CVaR Range combines the CVaR of losses and CVaR of gains:

$$\text{CVRG}(X) = \text{CVaR}_{\alpha}(X) + \text{CVaR}_{\beta}(-X)$$

Where $\alpha$ is the significance level for losses and $\beta$ is the significance level for gains.

Sources: [riskfolio/src/RiskFunctions.py:1590-1626](), [riskfolio/src/OwaWeights.py:219-246]()

#### Tail Gini Range (TGRG)

The Tail Gini Range combines the Tail Gini of losses and Tail Gini of gains:

$$\text{TGRG}(X) = \text{TG}_{\alpha}(X) + \text{TG}_{\beta}(-X)$$

It considers a more comprehensive view of the tail risk.

Sources: [riskfolio/src/RiskFunctions.py:1629-1670](), [riskfolio/src/OwaWeights.py:285-322]()

#### Entropic Value at Risk Range (EVRG)

The EVaR Range combines the Entropic Value at Risk of losses and gains:

$$\text{EVRG}(X) = \text{EVaR}_{\alpha}(X) + \text{EVaR}_{\beta}(-X)$$

This measure relies on exponential cone programming for calculation.

Sources: [riskfolio/src/RiskFunctions.py:1673-1715]()

#### Relativistic Value at Risk Range (RVRG)

The RLVaR Range combines the Relativistic Value at Risk of losses and gains:

$$\text{RVRG}(X) = \text{RLVaR}_{\alpha}^{\kappa}(X) + \text{RLVaR}_{\beta}^{\kappa_g}(-X)$$

This measure uses power cone programming and includes deformation parameters $\kappa$ and $\kappa_g$.

Sources: [riskfolio/src/RiskFunctions.py:1718-1752]()

## Implementation Architecture

The following diagram illustrates how the dispersion risk measures are implemented in Riskfolio-Lib:

```mermaid
graph TB
    subgraph "API Layer"
        PORT["Portfolio Class"]
        HCP["HCPortfolio Class"]
    end
    
    subgraph "Risk Functions Layer"
        RF["RiskFunctions.py"]
        OW["OwaWeights.py"]
    end
    
    subgraph "Dispersion Risk Measures"
        MAD_F["MAD(X)"]
        GMD_F["GMD(X)"]
        KURT_F["Kurtosis(X)"]
        RG_F["RG(X)"]
        CVRG_F["CVRG(X, alpha, beta)"]
        TGRG_F["TGRG(X, alpha, a_sim, beta, b_sim)"]
        EVRG_F["EVRG(X, alpha, beta, solver)"]
        RVRG_F["RVRG(X, alpha, beta, kappa, kappa_g, solver)"]
    end
    
    subgraph "OWA Weights Functions"
        OWA_GMD["owa_gmd(T)"]
        OWA_RG["owa_rg(T)"]
        OWA_CVRG["owa_cvrg(T, alpha, beta)"]
        OWA_TGRG["owa_tgrg(T, alpha, a_sim, beta, b_sim)"]
    end
    
    PORT --> RF
    HCP --> RF
    RF --> MAD_F
    RF --> GMD_F
    RF --> KURT_F
    RF --> RG_F
    RF --> CVRG_F
    RF --> TGRG_F
    RF --> EVRG_F
    RF --> RVRG_F
    
    GMD_F --> OW
    RG_F --> OW
    CVRG_F --> OW
    TGRG_F --> OW
    
    OW --> OWA_GMD
    OW --> OWA_RG
    OW --> OWA_CVRG
    OW --> OWA_TGRG
```

Sources: [riskfolio/src/RiskFunctions.py:24-67](), [riskfolio/src/OwaWeights.py:15-27]()

## Calculation Process for OWA-based Measures

Many dispersion risk measures use Ordered Weighted Averaging (OWA) for their calculation. The process is as follows:

```mermaid
flowchart LR
    Returns["Asset Returns\nX"] --> Sort["Sort Returns\nX_{(1)} ≤ ... ≤ X_{(T)}"]
    Sort --> OWA["Multiply by OWA Weights\nw_1, ..., w_T"]
    OWA --> Sum["Sum Products\nΣ w_i·X_{(i)}"]
    Sum --> Risk["Risk Measure Value"]
    
    OWACalc["OWA Weights Calculation"] --> OWA
    
    subgraph "OWA Weight Types"
        GMDw["GMD Weights"]
        RGw["Range Weights"]
        CVRGw["CVaR Range Weights"]
        TGRGw["Tail Gini Range Weights"]
    end
    
    OWACalc --> GMDw
    OWACalc --> RGw
    OWACalc --> CVRGw
    OWACalc --> TGRGw
```

Sources: [riskfolio/src/OwaWeights.py:60-322]()

## Usage in Portfolio Optimization

Dispersion risk measures are used in portfolio optimization models to find portfolios with minimal risk or with an optimal risk-return tradeoff. The choice of risk measure affects the resulting portfolio weights.

### Comparative Characteristics

| Risk Measure | Sensitivity to Outliers | Computational Complexity | Programming Technique | Solver Requirement |
|--------------|-------------------------|--------------------------|------------------------|---------------------|
| Standard Deviation | Moderate | Low | SOCP/SDP | General |
| MAD | Low | Low | LP | General |
| GMD | Low | Moderate | POW | MOSEK recommended |
| Square Root Kurtosis | High | Moderate | SDP | General |
| Range | High | Low | LP | General |
| CVaR Range | Moderate | Moderate | LP | General |
| Tail Gini Range | Moderate | High | POW | MOSEK recommended |
| EVaR Range | High | High | EXP | CLARABEL/MOSEK/SCS |
| RLVaR Range | High | Very High | POW | MOSEK recommended |

Sources: [README.md:207-233]()

## Implementation Details

### Mean Absolute Deviation

The MAD function takes a returns series as input and calculates the average absolute deviation from the mean:

```python
def MAD(X):
    a = np.array(X, ndmin=2)
    if a.shape[0] == 1 and a.shape[1] > 1:
        a = a.T
    if a.shape[0] > 1 and a.shape[1] > 1:
        raise ValueError("returns must have Tx1 size")

    T, N = a.shape
    mu = np.mean(a, axis=0).reshape(1, -1)
    mu = np.repeat(mu, T, axis=0)
    value = a - mu
    value = np.mean(np.absolute(value), axis=0)
    value = np.array(value).item()

    return value
```

Sources: [riskfolio/src/RiskFunctions.py:70-103]()

### Gini Mean Difference

The GMD function uses OWA weights to calculate the Gini Mean Difference:

```python
def GMD(X):
    a = np.array(X, ndmin=2)
    if a.shape[0] == 1 and a.shape[1] > 1:
        a = a.T
    if a.shape[0] > 1 and a.shape[1] > 1:
        raise ValueError("returns must have Tx1 size")

    T = a.shape[0]
    w_ = owa.owa_gmd(T)
    value = (w_.T @ np.sort(a, axis=0)).item()

    return value
```

The OWA weights for GMD are calculated as:

```python
def owa_gmd(T):
    w_ = []
    T_ = int(T)
    for i in range(1, T_ + 1):
        w_.append(2 * i - 1 - T_)
    w_ = 2 * np.array(w_) / (T_ * (T_ - 1))
    w_ = w_.reshape(-1, 1)

    return w_
```

Sources: [riskfolio/src/RiskFunctions.py:1441-1472](), [riskfolio/src/OwaWeights.py:60-83]()

## Integration with Portfolio Optimization

Dispersion risk measures are integrated into Riskfolio-Lib's portfolio optimization framework. When creating a portfolio optimization model, the user can select which risk measure to use:

```python
# Example (pseudocode)
port = rp.Portfolio(returns)
port.optimization(model='Classic', rm='MV')  # Standard Deviation
port.optimization(model='Classic', rm='MAD')  # Mean Absolute Deviation
port.optimization(model='Classic', rm='GMD')  # Gini Mean Difference
port.optimization(model='Classic', rm='KT')   # Square Root Kurtosis
port.optimization(model='Classic', rm='CVRG') # CVaR Range
```

The risk measure choice affects the mathematical formulation of the optimization problem, which can be LP, QP, SOCP, SDP, EXP, or POW depending on the selected measure.

Sources: [README.md:207-248]()

## Practical Considerations

When selecting a dispersion risk measure for portfolio optimization, consider:

1. **Sensitivity to outliers**: Standard deviation and kurtosis are more sensitive to outliers than MAD and GMD.
2. **Computational complexity**: Range-based measures like RLVaR Range are computationally more intensive.
3. **Solver requirements**: Some measures (GMD, TGRG, RVRG) work better with specific solvers like MOSEK.
4. **Asset class characteristics**: Different asset classes may be better evaluated using different risk measures.

For large-scale optimization problems with dispersion risk measures, use commercial solvers like MOSEK or GUROBI for better performance and reliability.

Sources: [README.md:193-248]()

## Summary

Dispersion risk measures are essential tools in portfolio optimization that quantify the variability of returns. Riskfolio-Lib provides a comprehensive set of dispersion measures, from traditional ones like standard deviation to more advanced ones like range-based measures.

The choice of risk measure should be based on the specific requirements of the portfolio optimization task, computational resources available, and the characteristics of the asset universe being considered.

---

# Page: Downside Risk Measures

# Downside Risk Measures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/index.rst](docs/source/index.rst)
- [riskfolio/src/OwaWeights.py](riskfolio/src/OwaWeights.py)
- [riskfolio/src/ParamsEstimation.py](riskfolio/src/ParamsEstimation.py)
- [riskfolio/src/Reports.py](riskfolio/src/Reports.py)
- [riskfolio/src/RiskFunctions.py](riskfolio/src/RiskFunctions.py)

</details>



## Purpose and Scope

This page details the downside risk measures implemented in Riskfolio-Lib. Downside risk measures focus specifically on negative returns or deviations below a target return, capturing the risk that investors are typically most concerned about - the risk of losses. These measures are widely used in portfolio optimization, risk management, and performance evaluation.

For dispersion-based risk measures that consider both upside and downside deviations, see [Dispersion Risk Measures](#4.1). For measures specifically focused on drawdowns, see [Drawdown Risk Measures](#4.3).

## Introduction to Downside Risk Measures

Downside risk measures differ fundamentally from traditional risk measures by focusing exclusively on negative outcomes. While traditional measures like standard deviation treat upside and downside deviations equally, downside risk measures recognize that investors are typically more concerned with downside potential than upside variability.

```mermaid
flowchart LR
    subgraph "Risk Measures"
        Traditional["Traditional Risk Measures"]
        Downside["Downside Risk Measures"]
    end
    
    subgraph "Characteristics"
        SymDeviation["Symmetric Deviation\nConsiders ALL returns"]
        AsymDeviation["Asymmetric Deviation\nOnly considers NEGATIVE returns"]
        Target["Target Return\nor Threshold"]
    end
    
    Traditional --- SymDeviation
    Downside --- AsymDeviation
    Downside --- Target
```

Sources: [riskfolio/src/RiskFunctions.py:106-143](), [README.md:61-71]()

## Implemented Downside Risk Measures

Riskfolio-Lib implements the following downside risk measures:

| Measure | Description | Function | Mathematical Formulation |
|---------|-------------|----------|--------------------------|
| Semi Standard Deviation | Square root of the average squared deviations below the mean | `SemiDeviation()` | √[1/(T-1) ∑ min(Xₜ - E(Xₜ), 0)²] |
| Square Root Semi Kurtosis | Fourth root of the average of the fourth power of deviations below the mean | `SemiKurtosis()` | √[1/T ∑ min(Xₜ - E(Xₜ), 0)⁴] |
| First Lower Partial Moment (FLPM) | Average of deviations below a minimum acceptable return | `LPM()` with p=1 | 1/T ∑ max(MAR - Xₜ, 0) |
| Second Lower Partial Moment (SLPM) | Square root of the average squared deviations below a minimum acceptable return | `LPM()` with p=2 | √[1/(T-1) ∑ max(MAR - Xₜ, 0)²] |
| Value at Risk (VaR) | Loss that will not be exceeded with a given confidence level | `VaR_Hist()` | -inf{x ∈ ℝ: F_X(x) > α} |
| Conditional Value at Risk (CVaR) | Expected loss exceeding VaR | `CVaR_Hist()` | VaR_α(X) + 1/(αT) ∑ max(-Xₜ - VaR_α(X), 0) |
| Tail Gini | Measure based on Ordered Weighted Averaging of CVaRs | `TG()` | Weighted average of CVaRs with significance levels between α and near 0 |
| Entropic Value at Risk (EVaR) | Based on the Chernoff inequality | `EVaR_Hist()` | inf_{z>0} {z ln(M_X(z⁻¹)/α)} |
| Relativistic Value at Risk (RLVaR) | Based on relativistic entropy | `RLVaR_Hist()` | Complex formulation using power cone programming |
| Worst Realization (WR) | Maximum loss observed | `WR()` | max(-X) |

Sources: [riskfolio/src/RiskFunctions.py:106-678](), [README.md:61-71]()

## Core Implementation Architecture

The downside risk measures in Riskfolio-Lib are implemented through a series of functions in the RiskFunctions module. These are used in portfolio optimization and for risk contribution analysis.

```mermaid
flowchart TD
    subgraph "Downside Risk Functions"
        SemiDev["SemiDeviation()"]
        SemiKurt["SemiKurtosis()"]
        LPM["LPM()"]
        VaR["VaR_Hist()"]
        CVaR["CVaR_Hist()"]
        TG["TG()"]
        EVaR["EVaR_Hist()"]
        RLVaR["RLVaR_Hist()"]
        WR["WR()"]
    end

    subgraph "Ordered Weighted Averaging"
        OWA["OwaWeights.py"]
        OWA_TG["owa_tg()"]
        OWA_CVAR["owa_cvar()"]
    end
    
    subgraph "Portfolio Optimization"
        Portfolio["Portfolio Class"]
        Risk["Risk Measure Selection"]
        Optimization["Optimization Models"]
    end

    OWA_TG --> TG
    OWA_CVAR --> CVaR
    
    SemiDev --> Risk
    SemiKurt --> Risk
    LPM --> Risk
    VaR --> Risk
    CVaR --> Risk
    TG --> Risk
    EVaR --> Risk
    RLVaR --> Risk
    WR --> Risk
    
    Risk --> Optimization
    Optimization --> Portfolio
```

Sources: [riskfolio/src/RiskFunctions.py](), [riskfolio/src/OwaWeights.py:141-169]()

## Key Downside Risk Measures in Detail

### Semi-Deviation and Semi-Kurtosis

Semi-Deviation captures the downside variability of returns, focusing only on returns below the mean. Semi-Kurtosis measures the "tailedness" of the downside distribution.

```python
# Semi-Deviation
def SemiDeviation(X):
    # Calculate deviation below the mean
    mu = np.mean(X)
    value = mu - X
    # Keep only positive values (returns below mean)
    value = np.sum(np.power(value[np.where(value >= 0)], 2)) / (T - 1)
    value = np.power(value, 0.5)
    return value
    
# Semi-Kurtosis
def SemiKurtosis(X):
    # Calculate deviation below the mean
    mu = np.mean(X)
    value = mu - X
    # Keep only positive values (returns below mean)
    value = np.sum(np.power(value[np.where(value >= 0)], 4)) / T
    value = np.power(value, 0.5)
    return value
```

Sources: [riskfolio/src/RiskFunctions.py:106-222]()

### Lower Partial Moments

Lower Partial Moments (LPM) measure the expected deviation below a target return, raised to a power p.

```mermaid
flowchart LR
    subgraph "LPM Types"
        FLPM["First Lower Partial Moment (p=1)\nBasis for Omega Ratio"]
        SLPM["Second Lower Partial Moment (p=2)\nBasis for Sortino Ratio"]
    end
    
    subgraph "Parameters"
        MAR["MAR: Minimum Acceptable Return\n(Target threshold)"]
        Power["p: Power Parameter\n(Order of the moment)"]
    end
    
    FLPM --> "Average of Downside Deviations"
    SLPM --> "Root of Average Squared Downside Deviations"
    
    MAR --> FLPM
    MAR --> SLPM
    Power --> FLPM
    Power --> SLPM
```

Sources: [riskfolio/src/RiskFunctions.py:347-402]()

### Value at Risk (VaR) and Conditional Value at Risk (CVaR)

VaR represents a threshold loss value that won't be exceeded with a given confidence level. CVaR (also known as Expected Shortfall) measures the expected loss in the worst scenarios beyond VaR.

```mermaid
flowchart TD
    subgraph "Return Distribution"
        Returns["Asset Returns"]
        Sorted["Sorted Returns (Ascending)"]
        Threshold["α-quantile Threshold"]
        TailReturns["Tail Returns < Threshold"]
    end
    
    subgraph "Risk Measures"
        VaR["VaR = -Returns at α percentile"]
        CVaR["CVaR = Average of Tail Returns"]
    end
    
    Returns --> Sorted
    Sorted --> Threshold
    Threshold --> VaR
    Threshold --> TailReturns
    TailReturns --> CVaR
```

Sources: [riskfolio/src/RiskFunctions.py:226-307]()

### Advanced Tail Risk Measures

Riskfolio-Lib implements several sophisticated tail risk measures that provide enhanced modeling of extreme losses:

1. **Tail Gini (TG)**: An extension of CVaR that incorporates a weighted average of multiple CVaRs with different confidence levels.

2. **Entropic Value at Risk (EVaR)**: A coherent risk measure based on the Chernoff inequality and exponential cones.

3. **Relativistic Value at Risk (RLVaR)**: A risk measure that uses relativistic entropy and power cone programming.

```mermaid
flowchart LR
    subgraph "Advanced Calculation Methods"
        TG_Method["TG: Weighted Average of CVaRs"]
        EVaR_Method["EVaR: Moment Generating Function"]
        RLVaR_Method["RLVaR: Power Cone Programming"]
    end
    
    subgraph "Implementation Requirements"
        OWA["OWA Weights for TG"]
        ExpCone["Exponential Cone for EVaR"]
        PowerCone["Power Cone for RLVaR"]
    end
    
    subgraph "Recommended Solvers"
        CLARABEL["CLARABEL (Default)"]
        MOSEK["MOSEK (Recommended for RLVaR)"]
    end
    
    TG_Method --> OWA
    EVaR_Method --> ExpCone
    RLVaR_Method --> PowerCone
    
    ExpCone --> CLARABEL
    PowerCone --> MOSEK
```

Sources: [riskfolio/src/RiskFunctions.py:447-678](), [riskfolio/src/OwaWeights.py:141-169]()

## Implementation Details

### Calculation Methods

Riskfolio-Lib implements both historical and optimization-based methods for calculating downside risk measures:

1. **Historical Method**: Used for VaR, CVaR, and WR, directly based on empirical distributions of returns.

2. **Optimization Methods**: Used for EVaR and RLVaR, which require solving convex optimization problems.

3. **OWA-based Method**: Used for Tail Gini, which requires ordered weighted averaging of sorted returns.

### Solver Requirements

Different risk measures require different types of optimization solvers:

| Risk Measure | Programming Technique | Recommended Solvers |
|--------------|----------------------|---------------------|
| Semi Variance (MSV) | SOCP (Second Order Cone Programming) | CLARABEL, MOSEK, SCS |
| First Lower Partial Moment (FLPM) | LP (Linear Programming) | CLARABEL, MOSEK, ECOS |
| Second Lower Partial Moment (SLPM) | SOCP | CLARABEL, MOSEK, SCS |
| Conditional Value at Risk (CVaR) | LP | CLARABEL, MOSEK, ECOS |
| Tail Gini (TG) | POW (Power Cone Programming) | MOSEK (preferred), CLARABEL |
| Entropic Value at Risk (EVaR) | EXP (Exponential Cone Programming) | CLARABEL, MOSEK, SCS |
| Relativistic Value at Risk (RLVaR) | POW | MOSEK (preferred), CLARABEL |
| Worst Realization (WR) | LP | CLARABEL, MOSEK, ECOS |

Sources: [README.md:205-248]()

## Usage in Portfolio Optimization

Downside risk measures are key components in portfolio optimization. They can be used with different objective functions:

```mermaid
flowchart TD
    subgraph "Risk Measure Selection"
        direction LR
        SemiSD["Semi Standard Deviation"]
        SLPM["Second Lower Partial Moment"]
        CVaR["Conditional Value at Risk"]
        TG["Tail Gini"]
        EVaR["Entropic Value at Risk"]
        RLVaR["Relativistic Value at Risk"]
    end
    
    subgraph "Objective Functions"
        MinRisk["Minimize Risk"]
        MaxRet["Maximize Return"]
        MaxUtil["Maximize Utility"]
        MaxRARatio["Maximize Risk-Adjusted Return Ratio"]
    end
    
    subgraph "Portfolio Construction"
        MeanRiskModel["Mean-Risk Model"]
        RiskParity["Risk Parity Model"]
        HRP["Hierarchical Risk Parity"]
        HERC["Hierarchical Equal Risk Contribution"]
    end
    
    Risk["Downside Risk Selection"] --> SemiSD
    Risk --> SLPM
    Risk --> CVaR
    Risk --> TG
    Risk --> EVaR
    Risk --> RLVaR
    
    SemiSD & SLPM & CVaR & TG & EVaR & RLVaR --> Objective["Objective Selection"]
    
    Objective --> MinRisk
    Objective --> MaxRet
    Objective --> MaxUtil
    Objective --> MaxRARatio
    
    MinRisk & MaxRet & MaxUtil & MaxRARatio --> Model["Portfolio Model Selection"]
    
    Model --> MeanRiskModel
    Model --> RiskParity
    Model --> HRP
    Model --> HERC
```

Sources: [README.md:39-155]()

## Risk Contributions and Attribution

Downside risk measures can be used to calculate the risk contribution of each asset in a portfolio, which is essential for risk budgeting and equal risk contribution portfolios.

```python
# Example of using a downside risk measure in risk contribution calculation
def Risk_Contribution(w, cov=None, returns=None, rm="MV", rf=0, alpha=0.05):
    # If using a downside risk measure like CVaR
    if rm == "CVaR":
        VaR = VaR_Hist(returns @ w, alpha)
        RC = []
        for i in range(len(w)):
            w_new = w.copy()
            w_new[i] = w_new[i] + 0.0001
            w_new = w_new / np.sum(w_new)
            VaR_new = VaR_Hist(returns @ w_new, alpha)
            RC.append((VaR_new - VaR) / 0.0001)
        RC = np.array(RC)
    # Handling other risk measures...
```

Sources: [riskfolio/src/Reports.py:254-270]()

## Practical Considerations

### When to Use Each Measure

Different downside risk measures are appropriate in different contexts:

1. **Semi Standard Deviation**: When you want to penalize only downside variance.

2. **Lower Partial Moments**: When you have a specific minimum return threshold that you do not want to fall below.

3. **VaR and CVaR**: When you are concerned with tail risk and want to measure potential losses in extreme scenarios.

4. **EVaR and RLVaR**: When you need a more conservative estimate of tail risk than CVaR, particularly in non-normal return distributions.

5. **Tail Gini**: When you want a coherent risk measure that provides a balance between CVaR and more pessimistic tail risk measures.

### Computational Considerations

1. **Historical methods** like VaR and CVaR are computationally efficient but rely heavily on historical data quality.

2. **Optimization-based methods** like EVaR and RLVaR require solving convex optimization problems, which can be computationally intensive but potentially more accurate for tail risk.

3. **Solver selection** is crucial for EVaR (which uses exponential cone programming) and RLVaR (which uses power cone programming). MOSEK is particularly recommended for RLVaR due to its efficient power cone implementation.

Sources: [README.md:205-248]()

## Conclusion

Downside risk measures provide a more intuitive approach to risk management by focusing exclusively on the potential for losses. Riskfolio-Lib implements a comprehensive set of downside risk measures, from classic measures like Semi-Deviation to advanced measures like Entropic Value at Risk and Relativistic Value at Risk.

These measures can be used in various portfolio optimization models, including mean-risk optimization, risk parity, and hierarchical clustering-based methods. The choice of measure depends on the specific risk preferences, the characteristics of the assets, and the computational resources available.

---

# Page: Drawdown Risk Measures

# Drawdown Risk Measures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/index.rst](docs/source/index.rst)
- [riskfolio/src/OwaWeights.py](riskfolio/src/OwaWeights.py)
- [riskfolio/src/ParamsEstimation.py](riskfolio/src/ParamsEstimation.py)
- [riskfolio/src/Reports.py](riskfolio/src/Reports.py)
- [riskfolio/src/RiskFunctions.py](riskfolio/src/RiskFunctions.py)

</details>



## Purpose and Scope

This document provides detailed information about the drawdown risk measures implemented in Riskfolio-Lib. Drawdown risk measures quantify portfolio risk based on the magnitude and duration of declines from historical peak values. Unlike traditional dispersion measures (covered in [Dispersion Risk Measures](#4.1)) or downside measures (covered in [Downside Risk Measures](#4.2)), drawdown measures specifically focus on sequential losses and the path dependency of returns, making them particularly relevant for investors concerned with capital preservation over time horizons.

## Introduction to Drawdown Risk Measures

Drawdown risk measures calculate the risk of a portfolio based on drawdowns, which are declines in portfolio value from a previous peak. These measures are particularly important because they account for the sequential nature of returns, providing insights into potential sustained losses that can occur over time. 

```mermaid
graph TD
    subgraph "Drawdown Concept"
        A["Portfolio Value"] --> B["Peak Value"]
        B --> C["Current Value"]
        B --> D["Drawdown = Peak - Current"]
        D --> E["Drawdown % = (Peak - Current)/Peak"]
    end
```

Sources: [README.md:75-81](), [riskfolio/src/RiskFunctions.py:681-1438]()

Riskfolio-Lib implements drawdown risk measures in two variants:

1. **Absolute Drawdown** - Based on uncompounded cumulative returns
2. **Relative Drawdown** - Based on compounded cumulative returns

Each measure has both variants implemented, with function names ending in `_Abs` for absolute drawdown measures and `_Rel` for relative drawdown measures.

## Types of Drawdown Risk Measures

Riskfolio-Lib provides six distinct drawdown risk measures, each capturing different aspects of drawdown risk:

| Measure | Description | Python Function (Absolute) | Python Function (Relative) |
|---------|-------------|----------------------------|----------------------------|
| Average Drawdown (ADD) | Mean of all drawdowns | `ADD_Abs()` | `ADD_Rel()` |
| Ulcer Index (UCI) | Square root of the mean of squared drawdowns | `UCI_Abs()` | `UCI_Rel()` |
| Drawdown at Risk (DaR) | Drawdown value at specified confidence level | `DaR_Abs()` | `DaR_Rel()` |
| Conditional Drawdown at Risk (CDaR) | Expected drawdown exceeding DaR | `CDaR_Abs()` | `CDaR_Rel()` |
| Entropic Drawdown at Risk (EDaR) | Risk measure using exponential weighting of drawdowns | `EDaR_Abs()` | `EDaR_Rel()` |
| Relativistic Drawdown at Risk (RLDaR) | Relativistic extension of drawdown risk | `RLDaR_Abs()` | `RLDaR_Rel()` |
| Maximum Drawdown (MDD) | Largest drawdown in the series | `MDD_Abs()` | `MDD_Rel()` |

Sources: [riskfolio/src/RiskFunctions.py:681-1438](), [README.md:75-81]()

## Mathematical Formulations

### Absolute Drawdown Measures

Absolute drawdown measures are based on uncompounded cumulative returns, which means they use simple addition of returns rather than compounding.

#### Maximum Drawdown (MDD)

```
MDD(X) = max[max(sum(X_i from i=0 to t)) - sum(X_i from i=0 to j)]
```

Where the maximum is taken over all possible `j` from 0 to T, and for each `j`, the inner maximum is taken over all `t` from 0 to `j`.

#### Average Drawdown (ADD)

```
ADD(X) = (1/T) * sum[max(sum(X_i from i=0 to t)) - sum(X_i from i=0 to j)]
```

Where the sum is taken over all `j` from 0 to T, and for each `j`, the maximum is taken over all `t` from 0 to `j`.

#### Conditional Drawdown at Risk (CDaR)

```
CDaR_α(X) = DaR_α(X) + (1/αT) * sum[max(DD(X,j) - DaR_α(X), 0)]
```

Where:
- `DaR_α(X)` is the Drawdown at Risk at significance level α
- `DD(X,j)` is the drawdown at time j

Sources: [riskfolio/src/RiskFunctions.py:681-895]()

### Relative Drawdown Measures

Relative drawdown measures are based on compounded cumulative returns, which use multiplication of (1+return) for each period rather than simple addition.

#### Maximum Drawdown (MDD)

```
MDD(X) = max[max(prod(1+X_i from i=0 to t)) - prod(1+X_i from i=0 to j)]
```

#### Conditional Drawdown at Risk (CDaR)

```
CDaR_α(X) = DaR_α(X) + (1/αT) * sum[max(DD(X,j) - DaR_α(X), 0)]
```

Where the drawdowns are calculated using compounded returns.

Sources: [riskfolio/src/RiskFunctions.py:1060-1383]()

### Advanced Drawdown Measures

Riskfolio-Lib also implements more sophisticated drawdown measures:

#### Entropic Drawdown at Risk (EDaR)

```
EDaR_α(X) = inf[z ln(M_DD(X)(z^-1)/α)]
```

Where `M_DD(X)` is the moment generating function of the drawdowns.

#### Relativistic Drawdown at Risk (RLDaR)

A drawdown extension of Relativistic Value at Risk that requires power cone programming for computation.

Sources: [riskfolio/src/RiskFunctions.py:898-1002](), [riskfolio/src/RiskFunctions.py:1310-1382]()

## Implementation Architecture

The drawdown risk measures are implemented in the `RiskFunctions.py` module and follow a consistent structure. The implementations use NumPy for efficient numerical operations.

```mermaid
graph TD
    subgraph "Drawdown Risk Measures Architecture"
        RFModule["RiskFunctions.py"]
        
        AbsDD["Absolute Drawdown Functions"]
        RelDD["Relative Drawdown Functions"]
        
        RFModule --> AbsDD
        RFModule --> RelDD
        
        AbsDD --> MDD_Abs["MDD_Abs()"]
        AbsDD --> ADD_Abs["ADD_Abs()"]
        AbsDD --> DaR_Abs["DaR_Abs()"]
        AbsDD --> CDaR_Abs["CDaR_Abs()"]
        AbsDD --> EDaR_Abs["EDaR_Abs()"]
        AbsDD --> RLDaR_Abs["RLDaR_Abs()"]
        AbsDD --> UCI_Abs["UCI_Abs()"]
        
        RelDD --> MDD_Rel["MDD_Rel()"]
        RelDD --> ADD_Rel["ADD_Rel()"]
        RelDD --> DaR_Rel["DaR_Rel()"]
        RelDD --> CDaR_Rel["CDaR_Rel()"]
        RelDD --> EDaR_Rel["EDaR_Rel()"]
        RelDD --> RLDaR_Rel["RLDaR_Rel()"]
        RelDD --> UCI_Rel["UCI_Rel()"]
    end
```

Sources: [riskfolio/src/RiskFunctions.py:24-67](), [riskfolio/src/RiskFunctions.py:681-1438]()

## Integration with Portfolio Optimization

Drawdown risk measures are integrated into the portfolio optimization framework of Riskfolio-Lib and can be used in various optimization models.

```mermaid
flowchart LR
    subgraph "Portfolio Optimization with Drawdown Risk Measures"
        Returns["Asset Returns Data"] --> PortfolioObj["Portfolio Object"]
        
        PortfolioObj --> MeanRisk["Mean-Risk Optimization"]
        PortfolioObj --> RP["Risk Parity"]
        PortfolioObj --> Hierarchical["Hierarchical Methods"]
        
        MeanRisk --> rmParam["rm parameter selection:\nMDD, ADD, CDaR, EDaR, RLDaR, UCI"]
        RP --> rpParam["rm parameter selection:\nUCI, CDaR, EDaR, RLDaR"]
        Hierarchical --> hrpParam["rm parameter selection:\nMultiple Drawdown Measures"]
        
        rmParam --> Optimization["Portfolio Optimization"]
        rpParam --> Optimization
        hrpParam --> Optimization
        
        Optimization --> Weights["Optimal Weights"]
        Optimization --> RiskContrib["Risk Contributions"]
    end
```

Sources: [README.md:75-81](), [README.md:109-114](), [README.md:149-155]()

## Technical Implementation Details

### Computing Drawdowns

All drawdown measures follow a similar pattern for calculation:

1. Convert returns to prices/cumulative returns (either by summation for absolute or multiplication for relative)
2. Track the peak value over time
3. Calculate drawdowns as the difference between peak and current value
4. Apply the specific formula for each measure

For example, the implementation for `MDD_Abs()` follows this pattern:

```python
def MDD_Abs(X):
    # Convert to numpy array
    a = np.array(X, ndmin=2)
    
    # Create price series (uncompounded)
    prices = np.insert(np.array(a), 0, 1, axis=0)
    NAV = np.cumsum(np.array(prices), axis=0)
    
    # Calculate maximum drawdown
    value = 0
    peak = -99999
    for i in NAV:
        if i > peak:
            peak = i
        DD = peak - i
        if DD > value:
            value = DD
            
    return value
```

Sources: [riskfolio/src/RiskFunctions.py:681-726]()

### Advanced Measures and Solver Requirements

Some of the drawdown measures require specialized solvers for optimization:

- **EDaR** (Entropic Drawdown at Risk) uses exponential cone programming and requires solvers like CLARABEL, MOSEK, or SCS.
- **RLDaR** (Relativistic Drawdown at Risk) uses power cone programming and specifically benefits from MOSEK solver.

These requirements align with the broader solver requirement table in the README:

| Risk Measure | Programming Technique |
|--------------|------------------------|
| ADD          | LP                     |
| UCI          | SOCP                   |
| CDaR         | LP                     |
| EDaR         | EXP                    |
| RLDaR        | POW                    |
| MDD          | LP                     |

Sources: [README.md:229-232](), [riskfolio/src/RiskFunctions.py:898-1002]()

## Reporting and Visualization

Drawdown risk measures are included in the reporting capabilities of Riskfolio-Lib. The `jupyter_report()` function in `Reports.py` includes functionality to visualize drawdowns:

```python
ax3 = plf.plot_drawdown(returns=returns, w=w, alpha=alpha, kappa=kappa, solver=solver, ax=ax3)
```

This allows users to visualize the drawdown behavior of their portfolios.

Sources: [riskfolio/src/Reports.py:215-271]()

## Usage in Portfolio Optimization Models

### Mean-Risk Models

In mean-risk models, drawdown risk measures can be specified using the `rm` parameter:

```python
# Using MDD in mean-risk optimization
portfolio.optimization(model='Classic', rm='MDD', obj='Sharpe', rf=0.0, l=2)

# Using CDaR in mean-risk optimization
portfolio.optimization(model='Classic', rm='CDaR', obj='Sharpe', rf=0.0, l=2, alpha=0.05)
```

### Risk Parity Models

For risk parity, several drawdown measures are available:

```python
# Using UCI in risk parity
portfolio.riskparity(model='Classic', rm='UCI', rf=0.0, b=None, w_rp=None)

# Using CDaR in risk parity
portfolio.riskparity(model='Classic', rm='CDaR', alpha=0.05, rf=0.0)
```

### Hierarchical Clustering Models

Hierarchical clustering methods (like HRP, HERC, and NCO) support both compounded and uncompounded drawdown measures:

```python
# Using MDD in HRP
portfolio.optimization(model='HRP', rm='MDD', rf=0.0, linkage='single')

# Using CDaR in HERC
portfolio.optimization(model='HERC', rm='CDaR', alpha=0.05, rf=0.0)
```

Sources: [README.md:75-81](), [README.md:109-114](), [README.md:149-155]()

## Performance Considerations

When working with drawdown risk measures, especially with large datasets, there are some performance considerations:

1. **Computational Complexity**: Drawdown calculations require tracking peaks, which has O(n) time complexity where n is the number of periods.

2. **Solver Selection**: For EDaR and RLDaR, using the recommended solvers (CLARABEL or MOSEK) can significantly improve performance.

3. **Memory Usage**: Tracking cumulative returns and drawdowns requires additional memory compared to dispersion measures.

4. **Advanced Measures**: The EDaR and RLDaR measures are more computationally intensive than MDD, ADD, and CDaR.

For portfolios with a large number of assets or with long historical data, these considerations may impact performance.

Sources: [README.md:234-248](), [riskfolio/src/RiskFunctions.py:898-1002]()

## Summary

Drawdown risk measures are an important category of risk metrics in Riskfolio-Lib, focused on quantifying the risk associated with sequential losses in investment portfolios. They capture path dependency and sustained declines, which is crucial for risk management.

The library provides a comprehensive suite of drawdown measures, from basic ones like Maximum Drawdown to more sophisticated ones like Entropic Drawdown at Risk, all implemented with both absolute (uncompounded) and relative (compounded) variants. These measures can be used across all optimization models in Riskfolio-Lib.

---

# Page: Mathematical Utilities

# Mathematical Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [riskfolio/external/__init__.py](riskfolio/external/__init__.py)
- [riskfolio/external/cpp_functions_bindings.cpp](riskfolio/external/cpp_functions_bindings.cpp)
- [riskfolio/external/cppfunctions.py](riskfolio/external/cppfunctions.py)
- [riskfolio/external/matrix_functions.cpp](riskfolio/external/matrix_functions.cpp)
- [riskfolio/src/AuxFunctions.py](riskfolio/src/AuxFunctions.py)
- [riskfolio/src/ConstraintsFunctions.py](riskfolio/src/ConstraintsFunctions.py)
- [riskfolio/src/DBHT.py](riskfolio/src/DBHT.py)

</details>



## Purpose and Scope

The Mathematical Utilities module in Riskfolio-Lib provides essential mathematical functions that support portfolio optimization, risk analysis, and asset allocation throughout the library. These utilities include matrix operations, codependence measures, denoising techniques, and clustering support functions. This page documents the key components and functions available in this module.

For constraint-related mathematical functions, see [Constraints Functions](#5.2). For parameter estimation methodologies, see [Parameter Estimation](#5.3).

## Structure of Mathematical Utilities

The mathematical utilities in Riskfolio-Lib consist of both Python implementations and optimized C++ functions for performance-critical operations. 

```mermaid
flowchart TD
    subgraph "Mathematical Utilities"
        AF["AuxFunctions.py"]
        CPP["C++ Optimized Functions"]
        CPPB["cppfunctions.py"]
        
        AF --> CPP
        CPP --> CPPB
        CPPB --> AF
    end
    
    subgraph "External Dependencies"
        NP["NumPy"]
        SP["SciPy"]
        LA["Linear Algebra"]
        ST["Statistics"]
        SKL["scikit-learn"]
        
        NP --- AF
        SP --- AF
        LA --- CPP
        ST --- AF
        SKL --- AF
    end
    
    subgraph "Portfolio Optimization"
        PORT["Portfolio Class"]
        HCP["HCPortfolio Class"]
        RF["Risk Functions"]
        
        PORT --> AF
        HCP --> AF
        RF --> AF
    end
```

Sources: [riskfolio/src/AuxFunctions.py:1-58](), [riskfolio/external/cppfunctions.py:1-26](), [riskfolio/external/matrix_functions.cpp:1-22]()

## Matrix Operations

The Mathematical Utilities module provides various functions for matrix manipulation that are essential for portfolio optimization calculations.

### Core Matrix Functions

```mermaid
flowchart LR
    subgraph "Matrix Operations"
        direction LR
        IS["is_pos_def()"]
        C2C["cov2corr()"]
        C2CV["corr2cov()"]
        CF["cov_fix()"]
        CR["cov_returns()"]
        BV["block_vec_pq()"]
    end
    
    subgraph "Use Cases"
        direction LR
        COVCHECK["Covariance Matrix Validation"]
        CORRCALC["Correlation Calculation"]
        MATRIXREP["Matrix Representation"]
        MATRIXFIX["Matrix Regularization"]
        SIMU["Simulation"]
    end
    
    IS --> COVCHECK
    C2C --> CORRCALC
    C2CV --> CORRCALC
    CF --> MATRIXFIX
    CR --> SIMU
    BV --> MATRIXREP
```

Sources: [riskfolio/src/AuxFunctions.py:60-291]()

Key matrix functions include:

| Function | Description | Mathematical Background |
|----------|-------------|-------------------------|
| `is_pos_def(cov, threshold=1e-8)` | Checks if a matrix is positive (semi)definite | Computes eigenvalues and checks if they're positive |
| `cov2corr(cov)` | Converts covariance matrix to correlation matrix | Uses standard deviations to normalize covariance |
| `corr2cov(corr, std)` | Converts correlation matrix to covariance matrix | Uses std vector to scale correlation coefficients |
| `cov_fix(cov, method="clipped", threshold=1e-8)` | Fixes a covariance matrix to make it positive definite | Uses nearest positive definite matrix algorithms |
| `cov_returns(cov, seed=0)` | Generates a matrix of returns with given covariance | Uses Cholesky decomposition for sampling |
| `block_vec_pq(A, p, q)` | Calculates block vectorization operator | Based on Van Loan (1993) and Ojeda (2015) |

Sources: [riskfolio/src/AuxFunctions.py:65-291]()

### Advanced Matrix Operations with C++

For performance-critical operations, Riskfolio-Lib implements several matrix functions in C++ with Python bindings.

| C++ Function | Description | Performance Benefit |
|--------------|-------------|---------------------|
| `duplication_matrix` | Creates a duplication matrix for vectorization | Efficient sparse implementation |
| `duplication_elimination_matrix` | Creates an elimination matrix for vectorization | Efficient sparse implementation |
| `duplication_summation_matrix` | Creates a summation matrix for vectorization | Efficient sparse implementation |
| `commutation_matrix` | Creates a commutation matrix for matrix operations | Efficient sparse implementation |

Sources: [riskfolio/external/matrix_functions.cpp:29-310](), [riskfolio/external/cppfunctions.py:16-84]()

## Codependence Measures

The module provides various measures of statistical dependence between variables, essential for understanding relationships between assets.

```mermaid
flowchart TD
    subgraph "Codependence Measures"
        DC["Distance Correlation<br>dcorr(), dcorr_matrix()"]
        MI["Mutual Information<br>mutual_info_matrix()"]
        VI["Variation of Information<br>var_info_matrix()"]
        LT["Lower Tail Dependence<br>ltdi_matrix()"]
        CD["Codependence Distance<br>codep_dist()"]
    end
    
    subgraph "Applications"
        CLUST["Hierarchical Clustering"]
        NETS["Network Analysis"]
        RISK["Risk Assessment"]
        DIVER["Diversification"]
    end
    
    DC --> CLUST
    DC --> NETS
    MI --> CLUST
    MI --> DIVER
    VI --> CLUST
    LT --> RISK
    CD --> CLUST
```

Sources: [riskfolio/src/AuxFunctions.py:294-933](), [riskfolio/external/cppfunctions.py:251-300]()

Key codependence functions include:

| Function | Description | Mathematical Foundation |
|----------|-------------|-------------------------|
| `dcorr(X, Y)` | Calculates distance correlation between two variables | Székely's distance correlation theory |
| `dcorr_matrix(X)` | Calculates distance correlation matrix of n variables | Extension of distance correlation to matrix form |
| `mutual_info_matrix(X, bins_info="KN", normalize=True)` | Calculates mutual information matrix | Information theory, entropy-based measure |
| `var_info_matrix(X, bins_info="KN", normalize=True)` | Calculates variation of information matrix | Information theory, based on mutual information |
| `ltdi_matrix(X, alpha=0.05)` | Calculates lower tail dependence index matrix | Extreme value theory for tail risks |
| `codep_dist(returns, codependence="pearson", ...)` | Calculates codependence and distance matrices | Converts various dependence measures to distances |

Sources: [riskfolio/src/AuxFunctions.py:299-933]()

## Denoising Functions

The module provides functions for denoising correlation/covariance matrices, which are critical for robust portfolio optimization.

```mermaid
flowchart LR
    subgraph "Random Matrix Theory"
        MPDF["mpPDF()<br>Marchenko-Pastur Distribution"]
        FITK["fitKDE()<br>Kernel Density Estimation"]
        ERRP["errPDFs()<br>Empirical PDF Error"]
        FMEV["findMaxEval()<br>Max Random Eigenvalue"]
    end
    
    subgraph "Denoising Methods"
        PCA["getPCA()<br>Eigendecomposition"]
        DCO["denoisedCorr()<br>Correlation Denoising"]
        DCO2["denoiseCov()<br>Covariance Denoising"]
        SHC["shrinkCorr()<br>Correlation Shrinkage"]
    end
    
    MPDF --> ERRP
    FITK --> ERRP
    ERRP --> FMEV
    FMEV --> DCO
    PCA --> DCO
    PCA --> DCO2
    PCA --> SHC
    
    subgraph "Portfolio Optimization"
        COV["Improved Covariance Estimation"]
        RISK["Better Risk Estimates"]
        PERF["Enhanced Performance"]
        STAB["Numerical Stability"]
    end
    
    DCO --> COV
    DCO2 --> COV
    SHC --> COV
    COV --> RISK
    RISK --> PERF
    COV --> STAB
```

Sources: [riskfolio/src/AuxFunctions.py:936-1330]()

Key denoising functions include:

| Function | Description | Theoretical Background |
|----------|-------------|------------------------|
| `fitKDE(obs, bWidth=0.01, kernel="gaussian", x=None)` | Fits kernel to observations, deriving probability | Kernel Density Estimation |
| `mpPDF(var, q, pts)` | Creates Marchenko-Pastur PDF | Random Matrix Theory |
| `errPDFs(var, eVal, q, bWidth=0.01, pts=1000)` | Fit error of Empirical PDF | Compares empirical to theoretical PDF |
| `findMaxEval(eVal, q, bWidth=0.01)` | Finds max random eigenvalue | Signal-noise separation |
| `getPCA(matrix)` | Gets eigenvalues and eigenvectors | Principal Component Analysis |
| `denoisedCorr(eVal, eVec, nFacts, kind="fixed")` | Removes noise from correlation matrix | Random Matrix Theory |
| `denoiseCov(cov, q=None, kind="fixed")` | Removes noise from covariance matrix | Based on correlation denoising |
| `shrinkCorr(cov, k=10, q=None)` | Shrinks correlation matrix | Eigenvalue shrinkage approach |

Sources: [riskfolio/src/AuxFunctions.py:941-1330]()

## Clustering Support Functions

These functions provide statistical measures and utilities that support hierarchical clustering methods in the library.

```mermaid
flowchart TD
    subgraph "Clustering Support Functions"
        TDG["two_diff_gap_stat()<br>Gap Statistic"]
        SSS["std_silhouette_score()<br>Silhouette Score"]
        NBF["numBins()<br>Optimal Bin Count"]
    end
    
    subgraph "Hierarchical Clustering"
        DBHT["DBHT<br>Direct Bubble Hierarchical Tree"]
        HRP["HRP<br>Hierarchical Risk Parity"]
        HERC["HERC<br>Hierarchical Equal Risk Contribution"]
        NCO["NCO<br>Nested Clustered Optimization"]
    end
    
    TDG --> DBHT
    TDG --> HRP
    TDG --> HERC
    TDG --> NCO
    SSS --> HRP
    SSS --> HERC
    SSS --> NCO
    NBF --> TDG
    NBF --> SSS
```

Sources: [riskfolio/src/AuxFunctions.py:379-933](), [riskfolio/src/DBHT.py:40-97]()

Key clustering support functions include:

| Function | Description | Application |
|----------|-------------|-------------|
| `numBins(n_samples, corr=None)` | Calculates optimal number of bins for discretization | Used in information-theoretic measures |
| `two_diff_gap_stat(dist, clustering, max_k=10)` | Calculates optimal clusters using two difference gap statistic | Automatic determination of cluster count |
| `std_silhouette_score(dist, clustering, max_k=10)` | Calculates optimal clusters using standardized silhouette score | Alternative cluster count determination |

Sources: [riskfolio/src/AuxFunctions.py:379-839]()

## Utility Functions

The module also includes several smaller utility functions that support other operations in the library.

| Function | Description | Use Case |
|----------|-------------|----------|
| `round_values(w, n=4)` | Rounds values to n decimals and clips small values to zero | Clean results presentation |
| `weights_discretizetion(w0, bins=50, price=100)` | Discretizes portfolio weights | Practical implementation of solutions |
| `color_list(n=8)` | Provides a list of colors for plotting | Visualization functions |

Sources: [riskfolio/src/AuxFunctions.py:1332-1440]()

## C++ Optimized Implementations

For performance-critical operations, particularly those involving large matrices, Riskfolio-Lib implements C++ versions with Python bindings.

```mermaid
flowchart TD
    subgraph "C++ Functions"
        DUP["cpp_duplication_matrix()"]
        ELI["cpp_duplication_elimination_matrix()"]
        SUM["cpp_duplication_summation_matrix()"]
        COM["cpp_commutation_matrix()"]
        CSK["cpp_coskewness_matrix()"]
        CKT["cpp_cokurtosis_matrix()"]
        KEI["cpp_k_eigh()"]
        DCR["cpp_dcorr()"]
        DCM["cpp_dcorr_matrix()"]
    end
    
    subgraph "Python Interface"
        PYF["cppfunctions.py"]
    end
    
    subgraph "Integration"
        AUX["AuxFunctions.py"]
    end
    
    DUP --> PYF
    ELI --> PYF
    SUM --> PYF
    COM --> PYF
    CSK --> PYF
    CKT --> PYF
    KEI --> PYF
    DCR --> PYF
    DCM --> PYF
    
    PYF --> AUX
```

Sources: [riskfolio/external/matrix_functions.cpp:38-655](), [riskfolio/external/cppfunctions.py:1-300](), [riskfolio/external/cpp_functions_bindings.cpp:1-25]()

Key C++ optimized functions include:

| C++ Function | Python Function | Performance Improvement |
|--------------|-----------------|-------------------------|
| `cpp_duplication_matrix` | `duplication_matrix` | Efficient sparse implementation for matrix vectorization |
| `cpp_coskewness_matrix` | `coskewness_matrix` | Fast calculation of coskewness tensor |
| `cpp_cokurtosis_matrix` | `cokurtosis_matrix` | Fast calculation of cokurtosis tensor |
| `cpp_dcorr` | `d_corr` | Optimized distance correlation calculation |
| `cpp_dcorr_matrix` | `d_corr_matrix` | Efficient distance correlation matrix calculation |

Sources: [riskfolio/external/matrix_functions.cpp:38-655](), [riskfolio/external/cppfunctions.py:16-300]()

## Integration with Portfolio Optimization

The mathematical utilities module provides fundamental building blocks for portfolio optimization techniques throughout Riskfolio-Lib.

```mermaid
flowchart LR
    subgraph "Mathematical Utilities"
        MAT["Matrix Operations"]
        COD["Codependence Measures"]
        DEN["Denoising Methods"]
        CLU["Clustering Support"]
    end
    
    subgraph "Portfolio Optimization"
        MR["Mean-Risk Models"]
        RP["Risk Parity"]
        HC["Hierarchical Methods"]
        RO["Robust Optimization"]
    end
    
    MAT -->|"Covariance/Correlation"| MR
    MAT -->|"Matrix Regularization"| RP
    MAT -->|"Random Matrices"| RO
    COD -->|"Distance Metrics"| HC
    COD -->|"Similarity Measures"| RO
    DEN -->|"Noise Filtering"| MR
    DEN -->|"Improved Estimation"| RO
    CLU -->|"Optimal Clusters"| HC
```

Sources: [riskfolio/src/AuxFunctions.py:1-1440]()

## Mathematical Foundations

The Mathematical Utilities module builds upon several key scientific papers and methodologies:

1. **Random Matrix Theory**: Techniques for denoising correlation/covariance matrices
2. **Distance Correlation**: Székely's method for measuring dependence between random variables
3. **Information Theory**: Mutual information and variation of information as dependence measures
4. **Hierarchical Clustering**: Gap statistics and silhouette scores for optimal clustering
5. **Matrix Operations**: Magnus & Neudecker (1980) duplication matrix and other specialized matrices

These theoretical foundations provide the mathematical rigor behind Riskfolio-Lib's portfolio optimization methods.

Sources: [riskfolio/src/AuxFunctions.py:241-247](), [riskfolio/external/matrix_functions.cpp:29-45]()

## Summary

The Mathematical Utilities module serves as the mathematical backbone of Riskfolio-Lib, providing essential functions for:

1. Matrix operations and transformations
2. Statistical codependence measures
3. Denoising techniques for correlation/covariance matrices
4. Clustering support functions
5. High-performance C++ implementations for critical operations

These utilities enable the advanced portfolio optimization techniques that make Riskfolio-Lib a powerful tool for quantitative finance.

---

# Page: Matrix Operations

# Matrix Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [riskfolio/external/__init__.py](riskfolio/external/__init__.py)
- [riskfolio/external/cpp_functions_bindings.cpp](riskfolio/external/cpp_functions_bindings.cpp)
- [riskfolio/external/cppfunctions.py](riskfolio/external/cppfunctions.py)
- [riskfolio/external/matrix_functions.cpp](riskfolio/external/matrix_functions.cpp)
- [riskfolio/src/AuxFunctions.py](riskfolio/src/AuxFunctions.py)
- [riskfolio/src/ConstraintsFunctions.py](riskfolio/src/ConstraintsFunctions.py)
- [riskfolio/src/DBHT.py](riskfolio/src/DBHT.py)

</details>



## Purpose and Scope

This page documents the matrix operations implemented in Riskfolio-Lib that serve as fundamental building blocks for portfolio optimization techniques. These operations include basic matrix transformations, statistical matrix computations, and specialized operations for higher-order moments. The library implements these operations in both Python and C++ (with Python bindings for performance).

For information about constraints applied to matrices, see [Constraints Functions](#5.2). For parameter estimation methods, see [Parameter Estimation](#5.3).

## Overview of Matrix Operations

Riskfolio-Lib provides a comprehensive set of matrix operations that support various portfolio optimization methods. These operations range from basic covariance-correlation transformations to advanced operations for computing higher-order moments like co-skewness and co-kurtosis.

```mermaid
graph TD
    subgraph "Matrix Operations Categories"
        A["Basic Matrix Operations"] --> A1["Covariance-Correlation Transformations"]
        A --> A2["Positive Definiteness Checking"]
        A --> A3["Statistical Simulations"]

        B["Advanced Matrix Operations"] --> B1["Block Vectorization"]
        B --> B2["Distance Correlation"]
        
        C["Statistical Matrices"] --> C1["Co-skewness Matrix"]
        C --> C2["Co-kurtosis Matrix"]
        
        D["C++ Optimized Functions"] --> D1["Duplication Matrices"]
        D --> D2["Commutation Matrix"]
        D --> D3["Eigendecomposition"]
    end
```

Sources: [riskfolio/src/AuxFunctions.py:60-162](), [riskfolio/external/matrix_functions.cpp:23-440](), [riskfolio/external/cppfunctions.py:16-300]()

## Basic Matrix Operations

### Covariance and Correlation Transformations

Riskfolio-Lib provides functions to convert between covariance and correlation matrices, which are essential for portfolio optimization.

#### cov2corr

Converts a covariance matrix to a correlation matrix:

```
corr = cov2corr(cov)
```

The formula used is: 
- For each element (i,j): `corr[i,j] = cov[i,j] / (std[i] * std[j])`
- Where `std` is the vector of standard deviations

#### corr2cov

Converts a correlation matrix to a covariance matrix given a standard deviation vector:

```
cov = corr2cov(corr, std)
```

The formula used is:
- For each element (i,j): `cov[i,j] = corr[i,j] * std[i] * std[j]`

Sources: [riskfolio/src/AuxFunctions.py:91-161]()

### Positive Definiteness Checking and Fixing

#### is_pos_def

Checks if a matrix is positive (semi)definite by examining its eigenvalues:

```
is_pos_def(cov, threshold=1e-8)
```

A matrix is positive definite if all eigenvalues are greater than a threshold (default: 1e-8).

#### cov_fix

Fixes a non-positive definite covariance matrix to make it positive definite:

```
cov_fix(cov, method="clipped", threshold=1e-8)
```

This function uses `statsmodels.stats.correlation_tools.cov_nearest` to find the nearest positive definite matrix.

Sources: [riskfolio/src/AuxFunctions.py:65-199]()

### Statistical Simulations

#### cov_returns

Generates a matrix of returns that have a specified covariance matrix:

```
returns = cov_returns(cov, seed=0)
```

This function is useful for simulation and testing purposes. It generates random returns that exhibit the desired covariance structure.

Sources: [riskfolio/src/AuxFunctions.py:202-237]()

## Advanced Matrix Operations

### Block Vectorization

```mermaid
flowchart LR
    subgraph "block_vec_pq Function"
        A["Matrix A\n(mp×nq)"] --> B["Block Vectorization"]
        B --> C["bvec_A\n(mn×pq)"]
    end

    subgraph "Parameters"
        P["p: Order p of\nblock vectorization"]
        Q["q: Order q of\nblock vectorization"]
    end
    
    P --> B
    Q --> B
```

The `block_vec_pq` function calculates the block vectorization operator as described in academic literature:

```
bvec_A = block_vec_pq(A, p, q)
```

Block vectorization rearranges a matrix into a specific block structure, which is useful for higher-order moment calculations in portfolio optimization.

Sources: [riskfolio/src/AuxFunctions.py:240-291]()

### Distance Correlation

Distance correlation is a measure of dependence between random vectors that can detect nonlinear relationships that Pearson correlation might miss.

#### dcorr

Calculates the distance correlation between two variables:

```
value = dcorr(X, Y)
```

#### dcorr_matrix

Calculates the distance correlation matrix of n variables:

```
corr = dcorr_matrix(X)
```

The implementation leverages C++ for performance, with Python wrappers for ease of use.

Sources: [riskfolio/src/AuxFunctions.py:299-376](), [riskfolio/external/matrix_functions.cpp:384-440](), [riskfolio/external/cppfunctions.py:251-300]()

## Statistical Matrices for Higher-Order Moments

### Mutual Information and Variation of Information

Riskfolio-Lib provides functions to compute mutual information and variation of information matrices, which capture nonlinear dependencies between variables:

#### mutual_info_matrix

```
info_matrix = mutual_info_matrix(X, bins_info="KN", normalize=True)
```

#### var_info_matrix

```
var_info = var_info_matrix(X, bins_info="KN", normalize=True)
```

Both functions allow different binning methods including:
- `KN`: Knuth's choice method
- `FD`: Freedman–Diaconis' choice method
- `SC`: Scotts' choice method
- `HGR`: Hacine-Gharbi and Ravier' choice method

Sources: [riskfolio/src/AuxFunctions.py:379-605]()

### Tail Dependence

Lower tail dependence captures the relationships between variables during extreme downside movements:

#### ltdi_matrix

```
tail_matrix = ltdi_matrix(X, alpha=0.05)
```

This function calculates the lower tail dependence index matrix using an empirical approach, with `alpha` specifying the significance level (default: 0.05).

Sources: [riskfolio/src/AuxFunctions.py:608-676]()

## C++ Optimized Matrix Functions

Riskfolio-Lib implements several computationally intensive matrix operations in C++ for better performance, with Python bindings for ease of use.

```mermaid
flowchart TD
    subgraph "C++ Optimized Functions"
        A["User Python Code"] --> B["cppfunctions.py wrappers"]
        B --> C["cpp_functions_bindings.cpp"]
        C --> D["matrix_functions.cpp"]
        D --> E["Eigen C++ Library"]
    end
    
    subgraph "Key Functions"
        F1["duplication_matrix"]
        F2["duplication_elimination_matrix"]
        F3["duplication_summation_matrix"]
        F4["commutation_matrix"]
        F5["coskewness_matrix"]
        F6["cokurtosis_matrix"]
        F7["k_eigh (Eigendecomposition)"]
    end
    
    B --- F1
    B --- F2
    B --- F3
    B --- F4
    B --- F5
    B --- F6
    B --- F7
```

Sources: [riskfolio/external/cppfunctions.py:10-300](), [riskfolio/external/matrix_functions.cpp:38-655](), [riskfolio/external/cpp_functions_bindings.cpp:1-26]()

### Matrix Duplication Operators

#### duplication_matrix

```
D = duplication_matrix(n, diag=True)
```

Calculates the duplication matrix of size `n` as described in Magnus & Neudecker (1980). The duplication matrix is used to convert vech(A) to vec(A) for a symmetric matrix A.

#### duplication_elimination_matrix

```
L = duplication_elimination_matrix(n, diag=True)
```

Calculates the duplication elimination matrix, which is essentially the pseudo-inverse of the duplication matrix.

#### duplication_summation_matrix

```
S = duplication_summation_matrix(n, diag=True)
```

Calculates the duplication summation matrix as described in Cajas (2022).

Sources: [riskfolio/external/cppfunctions.py:16-64](), [riskfolio/external/matrix_functions.cpp:38-289]()

### Commutation Matrix

```
K = commutation_matrix(T, n)
```

Calculates the commutation matrix for a matrix of size T×n. The commutation matrix K has the property that K·vec(A) = vec(A^T) for any matrix A.

Sources: [riskfolio/external/cppfunctions.py:67-84](), [riskfolio/external/matrix_functions.cpp:297-311]()

### Co-Skewness and Co-Kurtosis Matrices

These functions compute higher-order moment tensors which are crucial for portfolio optimization when considering skewness and kurtosis.

#### coskewness_matrix

```
M3 = coskewness_matrix(Y)
```

Calculates the co-skewness rectangular matrix.

#### semi_coskewness_matrix

```
s_M3 = semi_coskewness_matrix(Y)
```

Calculates the lower semi co-skewness rectangular matrix.

#### cokurtosis_matrix

```
S4 = cokurtosis_matrix(Y)
```

Calculates the co-kurtosis square matrix.

#### semi_cokurtosis_matrix

```
s_S4 = semi_cokurtosis_matrix(Y)
```

Calculates the lower semi co-kurtosis square matrix.

Sources: [riskfolio/external/cppfunctions.py:87-224](), [riskfolio/external/matrix_functions.cpp:321-357]()

### Eigendecomposition

```
eigvalues, eigvectors = k_eigh(matrix, k)
```

Efficiently calculates the first `k` largest eigenvalues and eigenvectors of a symmetric matrix. This is optimized for performance, which is crucial for large matrices.

Sources: [riskfolio/external/cppfunctions.py:227-248](), [riskfolio/external/matrix_functions.cpp:365-377]()

## Denoising Matrix Functions

Riskfolio-Lib includes several functions for denoising correlation matrices, particularly useful for reducing estimation error in financial covariance matrices:

### Marchenko-Pastur Law

```
pdf = mpPDF(var, q, pts)
```

Creates a Marchenko-Pastur Probability Density Function (PDF).

### Eigenvalue Thresholding

```
eMax, var = findMaxEval(eVal, q, bWidth=0.01)
```

Finds the maximum random eigenvalue by fitting Marchenko's distribution - everything larger than this is considered a signal eigenvalue.

### Denoised Correlation

```
corr = denoisedCorr(eVal, eVec, nFacts, kind="fixed")
```

Removes noise from correlation matrix using random eigenvalue fixing and spectral method.

Sources: [riskfolio/src/AuxFunctions.py:941-1260]()

## Applications in Portfolio Optimization

The matrix operations in Riskfolio-Lib serve as building blocks for implementing various portfolio optimization techniques:

1. **Mean-Variance Optimization**: Uses covariance matrices and their transformations
2. **Higher-Moment Optimization**: Uses co-skewness and co-kurtosis matrices for optimizing skewness and kurtosis
3. **Robust Optimization**: Employs matrix denoising techniques to reduce estimation error
4. **Hierarchical Portfolio Construction**: Utilizes distance correlation and other dependency measures

These matrix operations allow for sophisticated portfolio optimization approaches beyond traditional mean-variance optimization, enabling better risk management and portfolio performance.

## Usage Examples

Here are some common usage patterns for the matrix operations in Riskfolio-Lib:

| Function | Common Usage |
|----------|--------------|
| `cov2corr` | Convert covariance matrix to correlation matrix for risk analysis |
| `is_pos_def` | Check if covariance matrix is valid before optimization |
| `cov_fix` | Ensure covariance matrix is positive definite for numerical stability |
| `dcorr_matrix` | Compute nonlinear dependencies for hierarchical clustering |
| `coskewness_matrix` | Compute higher-order moments for skewness optimization |
| `denoisedCorr` | Clean correlation matrices from estimation noise |

## Implementation Note

The matrix operations in Riskfolio-Lib are implemented with considerations for:

1. **Performance**: Computationally intensive operations are implemented in C++ using the Eigen library
2. **Numerical Stability**: Functions include safeguards to ensure valid results
3. **Compatibility**: Support for both NumPy arrays and pandas DataFrames
4. **Interface Consistency**: Similar input/output format across functions

These design choices facilitate integration with the broader portfolio optimization framework while ensuring computational efficiency for large-scale portfolio optimization tasks.

---

# Page: Constraints Functions

# Constraints Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/Python_for_Finance_2025_II.pdf](docs/source/_static/Python_for_Finance_2025_II.pdf)
- [docs/source/_static/Python_for_Finance_2025_III.pdf](docs/source/_static/Python_for_Finance_2025_III.pdf)
- [docs/source/constraints.rst](docs/source/constraints.rst)
- [docs/source/course.rst](docs/source/course.rst)
- [riskfolio/src/AuxFunctions.py](riskfolio/src/AuxFunctions.py)
- [riskfolio/src/ConstraintsFunctions.py](riskfolio/src/ConstraintsFunctions.py)

</details>



This document covers the constraint functions in Riskfolio-Lib that enable you to incorporate various investment restrictions, regulatory requirements, and investment views into the portfolio optimization process. These constraints help create realistic portfolios that satisfy practical investment mandates and risk management guidelines.

For information about risk measures used in optimization, see [Risk Measures](#4). For details on mathematical utilities that support these constraint functions, see [Mathematical Utilities](#5.1).

## Overview

The Constraints Functions module provides a comprehensive framework for creating linear constraints for portfolio optimization. These constraints can be applied to:

- **Asset weights**: Limit minimum or maximum exposure to individual assets or asset classes
- **Factor exposures**: Control the portfolio's sensitivity to specific risk factors
- **Black-Litterman views**: Incorporate investor views on expected returns
- **Network relationships**: Enforce constraints based on the interconnectedness of assets
- **Clustering information**: Create constraints based on hierarchical clustering of assets

All constraints are transformed into the standard form `Aw ≤ B` or `Cw ≤ D` for optimization algorithms.

```mermaid
graph LR
    subgraph "Constraints Transformation"
        direction TB
        Input["Input Specifications"] --> Transform["Constraint Functions"]
        Transform --> Output["Linear Constraint Matrices"]
    end
    
    subgraph "Input Specifications"
        direction TB
        AF["Asset Constraints\nDataFrame"] --> Input
        FF["Factor Constraints\nDataFrame"] --> Input
        AV["Asset Views\nDataFrame"] --> Input
        FV["Factor Views\nDataFrame"] --> Input
        NT["Network/Clustering\nInformation"] --> Input
    end
    
    subgraph "Linear Constraint Matrices"
        direction TB
        Output --> AB["A, B: Asset Weight\nConstraints"]
        Output --> CD["C, D: Factor Exposure\nConstraints"]
        Output --> PQ["P, Q: Black-Litterman\nViews"]
        Output --> NC["Network/Clustering\nConstraints"]
    end
```

Sources: [riskfolio/src/ConstraintsFunctions.py:19-33](riskfolio/src/ConstraintsFunctions.py:19-33)

## Asset Constraints

The `assets_constraints()` function creates linear constraints for asset weights, allowing you to specify various types of investment restrictions. These constraints are converted to the form `Aw ≤ B` for use in optimization problems.

### Types of Asset Constraints

- **Asset-specific**: Constraints on individual assets (e.g., max weight of 5% in AAPL)
- **Asset class**: Constraints on groups of assets (e.g., max 30% in Technology sector)
- **Relative**: Constraints relating assets to each other (e.g., Asset A ≤ 1.5 × Asset B)
- **Global**: Constraints applying to all assets (e.g., all assets ≥ 1%)

```mermaid
graph TD
    subgraph "assets_constraints() Function"
        AC["assets_constraints(constraints, asset_classes)"]
        AC --> A["A Matrix"]
        AC --> B["B Matrix"]
    end
    
    subgraph "Input Parameters"
        C["Constraints DataFrame\n- Disabled: boolean flag\n- Type: 'Assets'/'Classes'/'All Assets'/etc.\n- Set: Class set name\n- Position: Asset or class name\n- Sign: '>='/'<='\n- Weight: Limit value\n- Type Relative: For relative constraints\n- Relative/Factor: Relative components"]
        AC_DF["Asset Classes DataFrame\n- Assets column: Asset names\n- Other columns: Class assignments"]
    end
    
    C --> AC
    AC_DF --> AC
    
    subgraph "Optimization"
        A --> OPT["Portfolio Optimization\nConstraint: Aw ≤ B"]
        B --> OPT
    end
```

Sources: [riskfolio/src/ConstraintsFunctions.py:36-292](riskfolio/src/ConstraintsFunctions.py:36-292)

### Example Constraint DataFrame

| Disabled | Type       | Set      | Position     | Sign | Weight | Type Relative | Relative Set | Relative     | Factor |
|----------|------------|----------|--------------|------|--------|---------------|--------------|--------------|--------|
| False    | Assets     |          | AAPL         | <=   | 0.05   |               |              |              |        |
| False    | Classes    | Sector   | Technology   | <=   | 0.30   |               |              |              |        |
| False    | Assets     |          | MSFT         | <=   |        | Assets        |              | AAPL         | 1.2    |
| False    | All Assets |          |              | >=   | 0.01   |               |              |              |        |

Each row in the constraints DataFrame defines a specific constraint. The function processes these definitions and converts them into the linear constraint matrices A and B.

## Factor Constraints

The `factors_constraints()` function creates linear constraints for factor exposures, allowing you to control the portfolio's sensitivity to specific risk factors. These constraints are converted to the form `Cw ≤ D`.

```mermaid
graph TD
    subgraph "factors_constraints() Function"
        FC["factors_constraints(constraints, loadings)"]
        FC --> C["C Matrix"]
        FC --> D["D Matrix"]
    end
    
    subgraph "Input Parameters"
        FC_DF["Factor Constraints DataFrame\n- Disabled: boolean flag\n- Factor: Factor name\n- Sign: '>='/'<='\n- Value: Limit value\n- Relative Factor: For relative constraints"]
        L["Loadings DataFrame\n- Rows: Assets\n- Columns: Factors\n- Values: Factor exposures"]
    end
    
    FC_DF --> FC
    L --> FC
    
    subgraph "Optimization"
        C --> OPT["Portfolio Optimization\nConstraint: Cw ≤ D"]
        D --> OPT
    end
```

Sources: [riskfolio/src/ConstraintsFunctions.py:295-400](riskfolio/src/ConstraintsFunctions.py:295-400)

### Example Factor Constraints

| Disabled | Factor | Sign | Value | Relative Factor |
|----------|--------|------|-------|-----------------|
| False    | MTUM   | <=   | 0.9   | USMV            |
| False    | USMV   | <=   | -1.2  |                 |
| False    | VLUE   | >=   | 0.3   |                 |

This example constrains the portfolio's exposure to momentum, low volatility, and value factors.

## Black-Litterman Views

The Black-Litterman model allows incorporating investor views into the optimization process. Riskfolio-Lib provides two functions to create the necessary view matrices:

1. `assets_views()`: Creates view matrices for assets or asset classes
2. `factors_views()`: Creates view matrices for factor exposures

These views are converted to the form `Pw = Q` for use in the Black-Litterman model.

```mermaid
graph TD
    subgraph "Black-Litterman Views Functions"
        AV["assets_views(views, asset_classes)"]
        AV --> P1["P Matrix (Assets)"]
        AV --> Q1["Q Matrix (Assets)"]
        
        FV["factors_views(views, loadings, const)"]
        FV --> P2["P Matrix (Factors)"]
        FV --> Q2["Q Matrix (Factors)"]
    end
    
    subgraph "Input Parameters"
        V1["Views DataFrame (Assets)\n- Disabled: boolean flag\n- Type: 'Assets'/'Classes'\n- Set: Class set name\n- Position: Asset or class name\n- Sign: '>='/'<='\n- Return: Expected return\n- Type Relative/Relative Set/Relative: For relative views"]
        
        V2["Views DataFrame (Factors)\n- Disabled: boolean flag\n- Factor: Factor name\n- Sign: '>='/'<='\n- Value: Expected value\n- Relative Factor: For relative views"]
        
        AC["Asset Classes DataFrame"]
        L["Loadings DataFrame"]
    end
    
    V1 --> AV
    AC --> AV
    V2 --> FV
    L --> FV
    
    subgraph "Black-Litterman Model"
        P1 --> BL["Black-Litterman Model\nPw = Q"]
        Q1 --> BL
        P2 --> BL
        Q2 --> BL
        BL --> ER["Adjusted Expected Returns"]
    end
```

Sources: [riskfolio/src/ConstraintsFunctions.py:403-690](riskfolio/src/ConstraintsFunctions.py:403-690)

### Example Asset Views

| Disabled | Type    | Set      | Position   | Sign | Return | Type Relative | Relative Set | Relative     |
|----------|---------|----------|------------|------|--------|---------------|--------------|--------------|
| False    | Assets  |          | MSFT       | >=   | 0.08   |               |              |              |
| False    | Classes | Sector   | Technology | >=   | 0.06   | Classes       | Sector       | Financials   |

This example expresses views that Microsoft will have at least 8% return, and that Technology sector will outperform Financials sector by at least 6%.

## Network and Clustering Constraints

Riskfolio-Lib provides functions to create constraints based on network relationships and hierarchical clustering of assets. These constraints can help control diversification based on the interconnectedness of assets.

```mermaid
graph TD
    subgraph "Network and Clustering Functions"
        CM["clusters_matrix(clusters)\nCreates cluster membership matrix"]
        CON["connection_matrix(graph)\nCreates asset connection matrix"]
        CV["centrality_vector(graph, kind)\nCalculates centrality measures"]
        AC["average_centrality(graph)\nCalculates average centrality"]
        CA["connected_assets(graph)\nIdentifies connected assets"]
        RA["related_assets(graph)\nIdentifies related assets"]
    end
    
    subgraph "Input Data"
        Returns["Asset Returns"]
        Returns --> Corr["Correlation Matrix"]
        Corr --> Graph["Network Graph\n(NetworkX Graph object)"]
        Corr --> Clusters["Hierarchical Clusters"]
    end
    
    Graph --> CON
    Graph --> CV
    Graph --> AC
    Graph --> CA
    Graph --> RA
    Clusters --> CM
    
    subgraph "Optimization Constraints"
        CM --> OptC["Cluster Constraints"]
        CON --> OptN["Connection Constraints"]
        CV --> OptV["Centrality Constraints"]
        AC --> OptA["Avg Centrality Constraints"]
        CA --> OptCA["Connected Assets Constraints"]
        RA --> OptRA["Related Assets Constraints"]
        
        OptC & OptN & OptV & OptA & OptCA & OptRA --> Portfolio["Portfolio Optimization"]
    end
```

Sources: [riskfolio/src/ConstraintsFunctions.py:693-2300](riskfolio/src/ConstraintsFunctions.py:693-2300)

### Key Network and Clustering Functions

- `connection_matrix()`: Creates a matrix representing connections between assets in a network
- `centrality_vector()`: Calculates centrality measures for assets in a network
- `clusters_matrix()`: Creates a matrix representing cluster memberships
- `average_centrality()`: Creates constraints based on average network centrality
- `connected_assets()`: Creates constraints for connected assets in a network
- `related_assets()`: Creates constraints for related assets based on network characteristics

These functions leverage graph theory to create constraints that account for the complex relationships between assets, helping to build more diversified portfolios.

## Integration with Portfolio Optimization

The constraints created by the functions in this module are used in the portfolio optimization process through the Portfolio and HCPortfolio classes:

```mermaid
graph TD
    subgraph "Input Data"
        Returns["Asset Returns"]
        Cov["Covariance Matrix"]
        AssetClasses["Asset Classes"]
        Loadings["Factor Loadings"]
        NetworkData["Network/Clustering Data"]
    end
    
    subgraph "Constraints Functions"
        AC["assets_constraints()"]
        FC["factors_constraints()"]
        AV["assets_views()"]
        FV["factors_views()"]
        NC["Network Constraints Functions"]
    end
    
    AssetClasses --> AC
    AssetClasses --> AV
    Loadings --> FC
    Loadings --> FV
    NetworkData --> NC
    
    subgraph "Optimization Process"
        Portfolio["Portfolio Class"]
        HCPortfolio["HCPortfolio Class"]
        
        AC -- "A, B matrices" --> Portfolio
        FC -- "C, D matrices" --> Portfolio
        AV -- "P, Q matrices" --> Portfolio
        FV -- "P, Q matrices" --> Portfolio
        NC -- "Network constraints" --> Portfolio
        
        NC -- "Hierarchical constraints" --> HCPortfolio
        
        Returns --> Portfolio
        Returns --> HCPortfolio
        Cov --> Portfolio
        Cov --> HCPortfolio
        
        Portfolio --> Weights["Optimized Portfolio Weights"]
        HCPortfolio --> HWeights["Hierarchical Portfolio Weights"]
    end
```

Sources: [riskfolio/src/ConstraintsFunctions.py:1-33](riskfolio/src/ConstraintsFunctions.py:1-33)

## Practical Examples

### Basic Asset Constraints

To create basic asset constraints:

1. Create a DataFrame with your constraint specifications
2. Create an asset classes DataFrame if needed
3. Call `assets_constraints()` to generate the A and B matrices

```python
import riskfolio as rp
import pandas as pd

# Asset classes DataFrame
asset_classes = {'Assets': ['AAPL', 'MSFT', 'AMZN', 'JPM', 'BAC', 'TLT', 'SHY'],
                 'Sector': ['Technology', 'Technology', 'Technology', 
                           'Financial', 'Financial', 'Treasury', 'Treasury']}
asset_classes = pd.DataFrame(asset_classes)

# Constraints DataFrame
constraints = {'Disabled': [False, False, False],
               'Type': ['Assets', 'Classes', 'All Assets'],
               'Set': ['', 'Sector', ''],
               'Position': ['AAPL', 'Technology', ''],
               'Sign': ['<=', '<=', '>='],
               'Weight': [0.1, 0.4, 0.01],
               'Type Relative': ['', '', ''],
               'Relative Set': ['', '', ''],
               'Relative': ['', '', ''],
               'Factor': ['', '', '']}
constraints = pd.DataFrame(constraints)

# Generate constraint matrices
A, B = rp.assets_constraints(constraints, asset_classes)
```

### Factor Constraints

To create factor constraints:

```python
# Factor loadings DataFrame
loadings = {'const': [0.0004, 0.0002, 0.0000, 0.0006, 0.0001, 0.0003, -0.0003],
            'MTUM': [0.1916, 1.0061, 0.8695, 1.9996, 0.0000, 0.0000, 0.0000],
            'QUAL': [0.0000, 2.0129, 1.4301, 0.0000, 0.0000, 0.0000, 0.0000],
            'SIZE': [0.0000, 0.0000, 0.0000, 0.4717, 0.0000, -0.1857, 0.0000]}
loadings = pd.DataFrame(loadings)

# Factor constraints DataFrame
factor_constraints = {'Disabled': [False, False],
                      'Factor': ['MTUM', 'QUAL'],
                      'Sign': ['<=', '>='],
                      'Value': [1.5, 0.8],
                      'Relative Factor': ['', '']}
factor_constraints = pd.DataFrame(factor_constraints)

# Generate constraint matrices
C, D = rp.factors_constraints(factor_constraints, loadings)
```

Sources: [riskfolio/src/ConstraintsFunctions.py:300-366](riskfolio/src/ConstraintsFunctions.py:300-366)

## Conclusion

The Constraints Functions module in Riskfolio-Lib provides a comprehensive framework for creating and managing constraints in portfolio optimization. These functions allow you to incorporate practical investment restrictions, regulatory requirements, factor exposures, and network relationships into the optimization process, resulting in more realistic and implementable portfolios.

For more detailed information about specific functions, refer to the source code or the official documentation.

Sources: [riskfolio/src/ConstraintsFunctions.py:1-33](riskfolio/src/ConstraintsFunctions.py:1-33), [docs/source/constraints.rst:1-53](docs/source/constraints.rst:1-53)

---

# Page: Parameter Estimation

# Parameter Estimation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/hcportfolio.rst](docs/source/hcportfolio.rst)
- [docs/source/parameters.rst](docs/source/parameters.rst)
- [riskfolio/src/OwaWeights.py](riskfolio/src/OwaWeights.py)
- [riskfolio/src/ParamsEstimation.py](riskfolio/src/ParamsEstimation.py)
- [riskfolio/src/Reports.py](riskfolio/src/Reports.py)
- [riskfolio/src/RiskFunctions.py](riskfolio/src/RiskFunctions.py)

</details>



## Purpose and Scope

This page documents the parameter estimation system in Riskfolio-Lib, which provides a comprehensive set of tools for estimating critical input parameters required for portfolio optimization. These parameters include expected returns vectors, covariance matrices, cokurtosis matrices, and other statistical measures used in risk models and optimization processes. For information about constraints used in optimization, see [Constraints Functions](#5.2), and for details on risk measures, see [Risk Measures](#4).

Parameter estimation is a crucial step in the portfolio optimization process, as the accuracy of the estimated parameters directly affects the quality of the portfolio allocation. Riskfolio-Lib implements various estimation techniques to handle different market conditions, data characteristics, and user requirements.

```mermaid
flowchart LR
    subgraph "Portfolio Optimization Pipeline"
        direction LR
        A["Asset Returns Data"] --> B["Parameter Estimation"]
        B --> C["Portfolio Optimization"]
        B --> D["Risk Analysis"]
        C --> E["Portfolio Weights"]
        D --> E
    end
    
    subgraph "Parameter Estimation Methods"
        direction TB
        B -.-> F["Expected Returns Estimation"]
        B -.-> G["Covariance Estimation"]
        B -.-> H["Risk Factor Models"]
        B -.-> I["Black-Litterman Models"]
        B -.-> J["Bootstrapping"]
    end
```

Sources: [riskfolio/src/ParamsEstimation.py:43-44]()

## Core Parameter Estimation Functions

Riskfolio-Lib provides three primary functions for parameter estimation:

1. **Mean Vector Estimation** - Calculates expected returns using various methods
2. **Covariance Matrix Estimation** - Estimates covariance matrix with multiple approaches
3. **Cokurtosis Matrix Estimation** - Computes higher-moment relationships between assets

### Expected Returns Estimation

The function `mean_vector` calculates expected returns using different methods, allowing users to select the approach that best fits their data and investment objectives.

```mermaid
graph TD
    subgraph "mean_vector Function"
        direction LR
        A["Asset Returns Data"] --> B{"Method Selection"}
        B -->|"hist"| C["Historical Mean"]
        B -->|"ewma1"| D["EWMA with adjust=True"]
        B -->|"ewma2"| E["EWMA with adjust=False"]
        B -->|"JS"| F["James-Stein Estimator"]
        B -->|"BS"| G["Bayes-Stein Estimator"]
        B -->|"BOP"| H["BOP Estimator"]
        
        C & D & E & F & G & H --> I["Expected Returns Vector"]
    end
```

Sources: [riskfolio/src/ParamsEstimation.py:45-143]()

The `mean_vector` function supports the following methods:

| Method | Description | Reference |
|--------|-------------|-----------|
| `hist` | Historical estimator using simple arithmetic mean | - |
| `ewma1` | Exponentially weighted moving average with adjust=True | Pandas EWM documentation |
| `ewma2` | Exponentially weighted moving average with adjust=False | Pandas EWM documentation |
| `JS` | James-Stein estimator | Meucci (2005), Feng (2016) |
| `BS` | Bayes-Stein estimator | Jorion (1986) |
| `BOP` | BOP estimator | Bodnar (2019) |

For James-Stein, Bayes-Stein, and BOP methods, users can select different target vectors (`b1`, `b2`, or `b3`):

- `b1`: Grand mean
- `b2`: Volatility weighted grand mean
- `b3`: Mean square error of sample mean

Example usage:

```python
# Estimate expected returns using historical data
mu = rp.ParamsEstimation.mean_vector(returns, method='hist')

# Estimate expected returns using EWMA with smoothing factor 0.94
mu = rp.ParamsEstimation.mean_vector(returns, method='ewma1', d=0.94)

# Estimate expected returns using Bayes-Stein with target b2
mu = rp.ParamsEstimation.mean_vector(returns, method='BS', target='b2')
```

Sources: [riskfolio/src/ParamsEstimation.py:45-143]()

### Covariance Matrix Estimation

The `covar_matrix` function implements multiple methods for estimating the covariance matrix, ranging from traditional approaches to advanced robust estimators.

```mermaid
graph TD
    subgraph "covar_matrix Function"
        A["Asset Returns Data"] --> B{"Method Selection"}
        B -->|"hist"| C["Historical Covariance"]
        B -->|"semi"| D["Semi-Covariance"]
        B -->|"ewma1/ewma2"| E["EWMA Covariance"]
        B -->|"ledoit/oas/shrunk"| F["Shrinkage Methods"]
        B -->|"gl"| G["Graphical Lasso"]
        B -->|"jlogo"| H["j-LoGo"]
        B -->|"fixed/spectral/shrink"| I["Denoising Methods"]
        B -->|"gerber1/gerber2"| J["Gerber Statistics"]
        
        C & D & E & F & G & H & I & J --> K["Covariance Matrix"]
    end
```

Sources: [riskfolio/src/ParamsEstimation.py:146-274]()

The `covar_matrix` function supports the following methods:

| Method | Description | Robustness | Computational Complexity |
|--------|-------------|------------|--------------------------|
| `hist` | Historical sample covariance | Low | Low |
| `semi` | Semi lower covariance | Medium | Low |
| `ewma1/ewma2` | Exponentially weighted methods | Medium | Low |
| `ledoit` | Ledoit and Wolf shrinkage | High | Medium |
| `oas` | Oracle Approximation Shrinkage | High | Medium |
| `shrunk` | Basic Shrunk Covariance | Medium | Low |
| `gl` | Graphical Lasso Covariance | High | High |
| `jlogo` | j-LoGo Covariance | High | High |
| `fixed/spectral/shrink` | Denoising methods | High | High |
| `gerber1/gerber2` | Gerber statistical methods | High | Medium |

Example usage:

```python
# Estimate covariance matrix using historical data
cov = rp.ParamsEstimation.covar_matrix(returns, method='hist')

# Estimate covariance matrix using Ledoit-Wolf shrinkage
cov = rp.ParamsEstimation.covar_matrix(returns, method='ledoit')

# Estimate covariance matrix using j-LoGo method
cov = rp.ParamsEstimation.covar_matrix(returns, method='jlogo')

# Estimate covariance matrix using denoised method with detoning
cov = rp.ParamsEstimation.covar_matrix(returns, method='fixed', detone=True, mkt_comp=1)
```

Sources: [riskfolio/src/ParamsEstimation.py:146-274]()

### Cokurtosis Matrix Estimation

The `cokurt_matrix` function estimates the cokurtosis square matrix, which captures the 4th moment interactions between assets. This is useful for portfolio optimization methods that consider higher moments.

```mermaid
graph TD
    subgraph "cokurt_matrix Function"
        A["Asset Returns Data"] --> B{"Method Selection"}
        B -->|"hist"| C["Historical Cokurtosis"]
        B -->|"semi"| D["Semi Cokurtosis"]
        B -->|"fixed/spectral/shrink"| E["Denoising Methods"]
        
        C & D & E --> F["Cokurtosis Square Matrix"]
    end
```

Sources: [riskfolio/src/ParamsEstimation.py:277-350]()

Example usage:

```python
# Estimate cokurtosis matrix using historical data
kurt = rp.ParamsEstimation.cokurt_matrix(returns, method='hist')

# Estimate cokurtosis matrix using semi method
kurt = rp.ParamsEstimation.cokurt_matrix(returns, method='semi')
```

## Regression and Feature Selection Methods

Riskfolio-Lib provides feature selection and regression techniques that help identify significant risk factors and build parsimonious models for asset returns.

### Forward and Backward Regression

The library implements both forward and backward stepwise regression methods to select the most relevant factors:

```mermaid
graph TD
    subgraph "Feature Selection Methods"
        A["Risk Factors & Asset Returns"] --> B{"Selection Method"}
        B -->|"forward_regression"| C["Forward Stepwise"]
        B -->|"backward_regression"| D["Backward Stepwise"]
        
        C & D --> E{"Selection Criterion"}
        E -->|"pvalue"| F["p-value Threshold"]
        E -->|"AIC"| G["Akaike Information Criterion"]
        E -->|"SIC"| H["Schwarz Information Criterion"]
        E -->|"R2"| I["R-squared"]
        E -->|"R2_A"| J["Adjusted R-squared"]
        
        F & G & H & I & J --> K["Selected Risk Factors"]
    end
```

Sources: [riskfolio/src/ParamsEstimation.py:353-705]()

The stepwise regression functions select variables based on several criteria:

| Criterion | Description | Goal |
|-----------|-------------|------|
| `pvalue` | Selects factors based on p-values | Minimize p-values below threshold |
| `AIC` | Akaike Information Criterion | Minimize AIC |
| `SIC` | Schwarz Information Criterion | Minimize SIC |
| `R2` | R-squared | Maximize R² |
| `R2_A` | Adjusted R-squared | Maximize adjusted R² |

Example usage:

```python
# Select factors using forward stepwise regression with p-value criterion
factors = rp.ParamsEstimation.forward_regression(X=factors_returns, 
                                                y=asset_returns, 
                                                criterion='pvalue', 
                                                threshold=0.05)

# Select factors using backward stepwise regression with AIC criterion
factors = rp.ParamsEstimation.backward_regression(X=factors_returns, 
                                                 y=asset_returns, 
                                                 criterion='AIC')
```

Sources: [riskfolio/src/ParamsEstimation.py:353-705]()

### Principal Component Regression (PCR)

The `PCR` function implements Principal Component Regression, which combines principal component analysis (PCA) with regression to reduce dimensionality while capturing the most important variability in the data.

```mermaid
graph TD
    subgraph "Principal Component Regression"
        A["Risk Factors & Asset Returns"] --> B["Standardize Risk Factors"]
        B --> C["Apply PCA"]
        C --> D["Select Principal Components"]
        D --> E["Regression on Principal Components"]
        E --> F["Transform Back to Original Space"]
        F --> G["Regression Coefficients"]
    end
```

Sources: [riskfolio/src/ParamsEstimation.py:708-775]()

Example usage:

```python
# Estimate coefficients using PCR with 95% variance explained
beta = rp.ParamsEstimation.PCR(X=factors_returns, 
                              y=asset_returns, 
                              n_components=0.95)

# Estimate coefficients using PCR with 3 components
beta = rp.ParamsEstimation.PCR(X=factors_returns, 
                              y=asset_returns, 
                              n_components=3)
```

## Factor Models

### Loadings Matrix Estimation

The `loadings_matrix` function combines the feature selection and PCR methods to estimate the factor loadings matrix for multiple assets simultaneously.

```mermaid
graph TD
    subgraph "loadings_matrix Function"
        A["Factor & Asset Returns"] --> B{"Feature Selection Method"}
        B -->|"stepwise"| C["Stepwise Regression"]
        C --> D{"Stepwise Approach"}
        D -->|"Forward"| E["Forward Selection"]
        D -->|"Backward"| F["Backward Elimination"]
        
        B -->|"PCR"| G["Principal Component Regression"]
        
        E & F & G --> H["Factor Loadings Matrix"]
    end
```

Sources: [riskfolio/src/ParamsEstimation.py:778-872]()

Example usage:

```python
# Estimate loadings matrix using forward stepwise regression
B = rp.ParamsEstimation.loadings_matrix(X=factors_returns, 
                                       Y=assets_returns,
                                       feature_selection='stepwise',
                                       stepwise='Forward')

# Estimate loadings matrix using PCR
B = rp.ParamsEstimation.loadings_matrix(X=factors_returns, 
                                       Y=assets_returns,
                                       feature_selection='PCR',
                                       n_components=0.95)
```

### Risk Factor Models

The `risk_factors` function implements risk factor models to estimate expected returns and covariance matrices based on fundamental or statistical factors.

```mermaid
graph TD
    subgraph "risk_factors Function Flow"
        A["Factor & Asset Returns"] --> B{"Loadings Matrix Provided?"}
        B -->|"Yes"| C["Use Provided Matrix"]
        B -->|"No"| D["Estimate Loadings Matrix"]
        D --> E["Apply Feature Selection"]
        
        C & E --> F["Estimate Factor Expected Returns"]
        F --> G["Estimate Factor Covariance Matrix"]
        G --> H["Compute Asset Expected Returns"]
        H --> I["Compute Asset Covariance Matrix"]
        I --> J["Return Parameters"]
    end
```

Sources: [riskfolio/src/ParamsEstimation.py:875-1134]()

The risk factor model follows the equation:

```
R = α + B·F + ε
μf = α + B·E(F)
Σf = B·ΣF·B^T + Σε
```

Where:
- R: asset returns
- α: intercept
- B: loadings matrix
- F: factor returns
- ε: error terms
- μf: factor-based expected returns
- Σf: factor-based covariance matrix

Example usage:

```python
# Estimate parameters using risk factor model with estimated loadings
params = rp.ParamsEstimation.risk_factors(X=factors_returns, 
                                         Y=assets_returns)

# Estimate parameters using risk factor model with provided loadings matrix
params = rp.ParamsEstimation.risk_factors(X=factors_returns, 
                                         Y=assets_returns,
                                         B=loadings_matrix)
```

## Black-Litterman Models

Riskfolio-Lib implements three variants of the Black-Litterman model, which allows incorporating investor views into the estimation process.

```mermaid
graph TD
    subgraph "Black-Litterman Models"
        A["Market Data & Investor Views"] --> B{"Model Variant"}
        
        B -->|"black_litterman"| C["Classic Black-Litterman"]
        B -->|"augmented_black_litterman"| D["Augmented Black-Litterman"]
        B -->|"black_litterman_bayesian"| E["Bayesian Black-Litterman"]
        
        C & D & E --> F["Prior Distribution"]
        F --> G["Posterior Distribution"]
        G --> H["Expected Returns & Covariance"]
    end
```

Sources: [riskfolio/src/ParamsEstimation.py:1135-1917]()

### Classic Black-Litterman Model

The `black_litterman` function implements the traditional Black-Litterman model that combines market equilibrium returns with investor views.

```mermaid
graph LR
    subgraph "black_litterman Function Components"
        A["Market Equilibrium Returns"] --> C["Prior Distribution"]
        B["Investor Views"] --> D["View Distribution"]
        C & D --> E["Posterior Distribution"]
        E --> F["Black-Litterman Returns"]
        E --> G["Black-Litterman Covariance"]
    end
```

Sources: [riskfolio/src/ParamsEstimation.py:1135-1335]()

Example usage:

```python
# Apply Black-Litterman model with investor views
bl = rp.ParamsEstimation.black_litterman(returns, 
                                        W=market_weights, 
                                        P=view_matrix, 
                                        Q=view_returns)
```

### Augmented Black-Litterman Model

The `augmented_black_litterman` function extends the classic model to incorporate views on risk factors instead of directly on asset returns.

Example usage:

```python
# Apply Augmented Black-Litterman model with factor views
abl = rp.ParamsEstimation.augmented_black_litterman(returns, 
                                                   F=factor_returns,
                                                   W=market_weights, 
                                                   P=factor_view_matrix, 
                                                   Q=factor_view_returns)
```

Sources: [riskfolio/src/ParamsEstimation.py:1337-1640]()

### Bayesian Black-Litterman Model

The `black_litterman_bayesian` function implements a fully Bayesian approach to the Black-Litterman model.

Example usage:

```python
# Apply Bayesian Black-Litterman model
blb = rp.ParamsEstimation.black_litterman_bayesian(returns, 
                                                  W=market_weights, 
                                                  P=view_matrix, 
                                                  Q=view_returns)
```

Sources: [riskfolio/src/ParamsEstimation.py:1642-1917]()

## Simulation Methods

Riskfolio-Lib provides simulation methods to generate samples that can be used for uncertainty sets in robust optimization.

### Bootstrapping

The `bootstrapping` function implements bootstrap methods to generate samples from historical returns.

```mermaid
graph TD
    subgraph "bootstrapping Function"
        A["Historical Returns"] --> B{"Bootstrap Method"}
        B -->|"circular"| C["Circular Block Bootstrap"]
        B -->|"stationary"| D["Stationary Block Bootstrap"]
        B -->|"pairs"| E["Pairs Bootstrap"]
        
        C & D & E --> F["Bootstrap Samples"]
        F --> G["Sample Mean & Covariance"]
    end
```

Sources: [riskfolio/src/ParamsEstimation.py:1919-2055]()

Example usage:

```python
# Generate bootstrap samples using circular block bootstrap
samples = rp.ParamsEstimation.bootstrapping(returns, 
                                          method='circular',
                                          n_samples=1000,
                                          window_size=20)
```

### Normal Simulation

The `normal_simulation` function generates samples from a multivariate normal distribution based on the estimated mean and covariance.

Example usage:

```python
# Generate samples from multivariate normal distribution
samples = rp.ParamsEstimation.normal_simulation(mu=expected_returns, 
                                              cov=covariance_matrix,
                                              n_samples=1000)
```

Sources: [riskfolio/src/ParamsEstimation.py:2058-2102]()

## Integration with Portfolio Optimization

The parameter estimation functions in Riskfolio-Lib are designed to work seamlessly with the portfolio optimization modules. Here's how the parameter estimation system integrates with the broader portfolio optimization pipeline:

```mermaid
flowchart TD
    subgraph "Portfolio Optimization Process"
        A["Asset Returns Data"] --> B["Parameter Estimation"]
        B -->|"Expected Returns"| C["Portfolio Optimization"]
        B -->|"Covariance Matrix"| C
        B -->|"Risk Factors"| C
        C --> D["Optimal Portfolio Weights"]
        D --> E["Performance Analysis"]
        D --> F["Risk Analysis"]
    end
    
    subgraph "Parameter Estimation Methods"
        B -.-> G["mean_vector()"]
        B -.-> H["covar_matrix()"]
        B -.-> I["risk_factors()"]
        B -.-> J["black_litterman()"]
    end
```

Sources: [riskfolio/src/ParamsEstimation.py:1-44]()

## Considerations for Parameter Estimation

When choosing parameter estimation methods, consider the following factors:

1. **Sample Size**: For small samples, shrinkage methods like Ledoit-Wolf tend to perform better
2. **Market Conditions**: During periods of market stress, robust methods are preferable
3. **Asset Characteristics**: For highly correlated assets, factor models can be beneficial
4. **Investment Horizon**: Short-term strategies may benefit from EWMA methods
5. **Computational Resources**: Some methods (like j-LoGo or GL) are computationally intensive

## Common Parameter Estimation Workflow

A typical workflow for parameter estimation in Riskfolio-Lib looks like this:

```mermaid
flowchart LR
    A["Import Data"] --> B["Clean Data"]
    B --> C["Select Estimation Methods"]
    C --> D["Calculate Parameters"]
    D --> E["Validate Parameters"]
    E -->|"Issues Found"| C
    E -->|"Parameters Valid"| F["Use in Portfolio Optimization"]
```

Sources: [riskfolio/src/ParamsEstimation.py:1-44](), [riskfolio/src/Reports.py:10-17]()

Example of a complete parameter estimation workflow:

```python
# 1. Import and prepare returns data
# 2. Estimate expected returns using EWMA
mu = rp.ParamsEstimation.mean_vector(returns, method='ewma1', d=0.94)

# 3. Estimate covariance matrix using Ledoit-Wolf shrinkage
cov = rp.ParamsEstimation.covar_matrix(returns, method='ledoit')

# 4. Apply Black-Litterman model to incorporate views
bl = rp.ParamsEstimation.black_litterman(returns, W=market_cap_weights, 
                                        P=view_matrix, Q=view_returns)
mu_bl = bl[0]  # Black-Litterman expected returns
cov_bl = bl[1]  # Black-Litterman covariance matrix

# 5. Use parameters in portfolio optimization
portfolio = rp.Portfolio(returns=returns)
portfolio.assets_stats(method_mu='custom', method_cov='custom', 
                      mu=mu_bl, cov=cov_bl)
weights = portfolio.optimization(model='Classic', rm='MV', obj='Sharpe', 
                                rf=0.02, hist=True)
```

Sources: [riskfolio/src/ParamsEstimation.py:1-44](), [riskfolio/src/Reports.py:194-195]()

---

# Page: Visualization and Reporting

# Visualization and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/plot.rst](docs/source/plot.rst)
- [docs/source/reports.rst](docs/source/reports.rst)
- [riskfolio/src/HCPortfolio.py](riskfolio/src/HCPortfolio.py)
- [riskfolio/src/OwaWeights.py](riskfolio/src/OwaWeights.py)
- [riskfolio/src/ParamsEstimation.py](riskfolio/src/ParamsEstimation.py)
- [riskfolio/src/PlotFunctions.py](riskfolio/src/PlotFunctions.py)
- [riskfolio/src/Reports.py](riskfolio/src/Reports.py)
- [riskfolio/src/RiskFunctions.py](riskfolio/src/RiskFunctions.py)

</details>



This page documents the visualization and reporting capabilities of Riskfolio-Lib. These tools enable users to analyze portfolio characteristics, visualize optimization results, and generate comprehensive reports to aid in decision-making processes.

## Overview

Riskfolio-Lib provides an extensive set of visualization functions to help users understand portfolio properties, risk profiles, and optimization results. The library also offers reporting tools that aggregate multiple visualizations into cohesive reports in both Jupyter Notebook and Excel formats.

## Visualization Architecture

The visualization system in Riskfolio-Lib is primarily built on top of Matplotlib, with additional support from NetworkX for network visualizations. The system is designed to visualize the outputs of portfolio optimization processes, enabling intuitive interpretation of complex financial data.

```mermaid
flowchart TD
    subgraph "Visualization System"
        PF["PlotFunctions Module"]
        
        subgraph "Portfolio Visualization"
            Composition["Composition Plots"]
            Performance["Performance Plots"]
            Risk["Risk Metrics Plots"]
            Statistical["Statistical Plots"]
        end
        
        subgraph "Advanced Visualization"
            Network["Network Plots"]
            Clustering["Clustering Plots"]
        end
    end
    
    subgraph "Reporting System"
        RF["Reports Module"]
        JPR["Jupyter Reports"]
        EXR["Excel Reports"]
    end
    
    subgraph "Core Portfolio System"
        Portfolio["Portfolio Class"]
        HCPortfolio["HCPortfolio Class"]
        Optimization["Optimization Methods"]
        RiskMeasures["Risk Measures"]
    end
    
    Portfolio -->|"Input Data"| PF
    HCPortfolio -->|"Input Data"| PF
    PF -->|"Generates"| Composition
    PF -->|"Generates"| Performance
    PF -->|"Generates"| Risk
    PF -->|"Generates"| Statistical
    PF -->|"Generates"| Network
    PF -->|"Generates"| Clustering
    
    PF -->|"Used by"| RF
    RF -->|"Creates"| JPR
    RF -->|"Creates"| EXR
```

Sources: [riskfolio/src/PlotFunctions.py:26-46](), [riskfolio/src/Reports.py:19-22]()

## Portfolio Visualization Functions

Riskfolio-Lib's visualization capabilities are consolidated in the `PlotFunctions` module, which offers 17 main visualization functions. Each function is designed to illustrate specific aspects of portfolio analysis.

### Function Categories

```mermaid
classDiagram
    class "PlotFunctions" {
        +plot_series()
        +plot_frontier()
        +plot_pie()
        +plot_bar()
        +plot_frontier_area()
        +plot_risk_con()
        +plot_factor_risk_con()
        +plot_hist()
        +plot_range()
        +plot_drawdown()
        +plot_table()
        +plot_clusters()
        +plot_dendrogram()
        +plot_network()
        +plot_network_allocation()
        +plot_clusters_network()
        +plot_clusters_network_allocation()
        +plot_BrinsonAttribution()
    }
    
    "Composition Visualizations" <|-- "PlotFunctions" : Contains
    "Performance Visualizations" <|-- "PlotFunctions" : Contains
    "Risk Visualizations" <|-- "PlotFunctions" : Contains
    "Statistical Visualizations" <|-- "PlotFunctions" : Contains
    "Network Visualizations" <|-- "PlotFunctions" : Contains
    "Clustering Visualizations" <|-- "PlotFunctions" : Contains
    
    class "Composition Visualizations" {
        +plot_pie()
        +plot_bar()
    }
    
    class "Performance Visualizations" {
        +plot_series()
        +plot_drawdown()
        +plot_BrinsonAttribution()
    }
    
    class "Risk Visualizations" {
        +plot_frontier()
        +plot_frontier_area()
        +plot_risk_con()
        +plot_factor_risk_con()
    }
    
    class "Statistical Visualizations" {
        +plot_hist()
        +plot_range()
        +plot_table()
    }
    
    class "Network Visualizations" {
        +plot_network()
        +plot_network_allocation()
    }
    
    class "Clustering Visualizations" {
        +plot_clusters()
        +plot_dendrogram()
        +plot_clusters_network()
        +plot_clusters_network_allocation()
    }
```

Sources: [riskfolio/src/PlotFunctions.py:28-47]()

### Composition Visualizations

These functions help visualize portfolio composition and asset weights:

1. **Pie Charts (`plot_pie`)**: Creates a pie chart showing portfolio composition, with optional settings to handle numerous assets by grouping small allocations into an "Others" category.

2. **Bar Charts (`plot_bar`)**: Creates a bar chart displaying portfolio weights, with options for vertical or horizontal bars and highlighting positive and negative weights with different colors.

Example usage:
```python
# Create a pie chart showing portfolio composition
ax = rp.plot_pie(w=portfolio_weights,
                 title='Portfolio Composition',
                 others=0.05,  # Group assets with <5% allocation into "Others"
                 nrow=25,      # Maximum number of rows in legend
                 cmap='tab20', # Color map
                 height=6,
                 width=10)

# Create a bar chart showing portfolio weights
ax = rp.plot_bar(w=portfolio_weights,
                 title='Portfolio Weights',
                 kind="v",     # Vertical bars
                 others=0.05,  # Group assets with <5% allocation into "Others"
                 nrow=25)      # Maximum number of rows to display
```

Sources: [riskfolio/src/PlotFunctions.py:659-840](), [riskfolio/src/PlotFunctions.py:842-1087]()

### Performance Visualizations

These functions visualize portfolio performance metrics:

1. **Time Series (`plot_series`)**: Plots the compounded cumulative returns of portfolios over time.

2. **Drawdown Charts (`plot_drawdown`)**: Visualizes portfolio drawdowns over time, highlighting periods of decline from peak values.

3. **Brinson Attribution (`plot_BrinsonAttribution`)**: Provides visualization of performance attribution using the Brinson model.

Example usage:
```python
# Plot cumulative returns over time
ax = rp.plot_series(returns=asset_returns,
                    w=portfolio_weights,
                    cmap='tab20',
                    height=6,
                    width=10)

# Plot drawdowns
ax = rp.plot_drawdown(returns=asset_returns,
                      w=portfolio_weights,
                      alpha=0.05,  # Significance level
                      solver="CLARABEL")
```

Sources: [riskfolio/src/PlotFunctions.py:108-221]()

### Risk Visualizations

These functions help visualize risk characteristics:

1. **Efficient Frontier (`plot_frontier`)**: Plots the efficient frontier for a selected risk measure, showing the risk-return tradeoff.

2. **Efficient Frontier Area (`plot_frontier_area`)**: Creates a chart showing the asset composition across the efficient frontier.

3. **Risk Contribution (`plot_risk_con`)**: Visualizes how each asset contributes to the overall portfolio risk.

4. **Factor Risk Contribution (`plot_factor_risk_con`)**: Visualizes how each risk factor contributes to the overall portfolio risk.

Example usage:
```python
# Plot the efficient frontier
ax = rp.plot_frontier(w_frontier=frontier_weights,
                      mu=expected_returns,
                      cov=covariance_matrix,
                      returns=asset_returns,
                      rm="MV",        # Risk measure (Standard Deviation)
                      rf=0,           # Risk-free rate
                      alpha=0.05,     # Significance level
                      cmap='viridis',
                      w=optimal_weights,
                      label="Optimal Portfolio",
                      marker='*',
                      s=16,
                      c='r')

# Plot risk contributions
ax = rp.plot_risk_con(w=portfolio_weights,
                      cov=covariance_matrix,
                      returns=asset_returns,
                      rm="MV",         # Risk measure
                      rf=0,            # Risk-free rate
                      alpha=0.05,      # Significance level
                      t_factor=252)    # Annualization factor
```

Sources: [riskfolio/src/PlotFunctions.py:224-656]()

### Statistical Visualizations

These functions provide statistical insights into portfolio returns:

1. **Histograms (`plot_hist`)**: Creates a histogram of portfolio returns with statistical metrics.

2. **Range Charts (`plot_range`)**: Visualizes the range of portfolio returns.

3. **Tables (`plot_table`)**: Creates a table with key performance and risk metrics for the portfolio.

Example usage:
```python
# Plot histogram of returns
ax = rp.plot_hist(returns=asset_returns,
                  w=portfolio_weights,
                  alpha=0.05,    # Significance level
                  bins=50)       # Number of histogram bins

# Plot performance and risk metrics table
ax = rp.plot_table(returns=asset_returns,
                   w=portfolio_weights,
                   MAR=0,          # Minimum Acceptable Return
                   alpha=0.05,     # Significance level
                   t_factor=252)   # Annualization factor
```

Sources: [riskfolio/src/PlotFunctions.py]()

## Network and Clustering Visualization

Riskfolio-Lib provides specialized functions for visualizing hierarchical clustering and network structures of portfolios:

1. **Clusters (`plot_clusters`)**: Visualizes asset clusters based on hierarchical clustering.

2. **Dendrograms (`plot_dendrogram`)**: Creates a dendrogram visualization of the hierarchical clustering of assets.

3. **Network (`plot_network`)**: Visualizes the network of assets based on correlation or other similarity measures.

4. **Network Allocation (`plot_network_allocation`)**: Combines network visualization with asset allocation information.

5. **Combined Visualizations**: 
   - `plot_clusters_network`: Combines clustering and network visualizations
   - `plot_clusters_network_allocation`: Combines clustering, network, and allocation visualizations

Example usage:
```python
# Plot a dendrogram of asset clustering
ax = rp.plot_dendrogram(returns=asset_returns,
                        codependence="pearson",  # Codependence measure
                        linkage="ward",          # Linkage method
                        k=None,                  # Number of clusters
                        max_k=10,                # Max number of clusters
                        leaf_order=True)         # Order leaves by distance

# Plot network of assets
ax = rp.plot_network(returns=asset_returns,
                     codependence="pearson",     # Codependence measure
                     linkage="ward",             # Linkage method
                     k=None,                     # Number of clusters
                     max_k=10,                   # Max number of clusters
                     leaf_order=True)            # Order leaves by distance
```

Sources: [riskfolio/src/PlotFunctions.py]()

## Reporting Tools

Riskfolio-Lib provides two main reporting functions in the `Reports` module:

### Reporting Functions Overview

```mermaid
flowchart TD
    subgraph "Reports Module"
        JR["jupyter_report()"]
        ER["excel_report()"]
    end
    
    subgraph "Input Data"
        Returns["Asset Returns"]
        Weights["Portfolio Weights"]
        RiskParams["Risk Parameters"]
    end
    
    subgraph "Visualization Functions"
        PT["plot_table()"]
        PP["plot_pie()"]
        PH["plot_hist()"]
        PD["plot_drawdown()"]
        PRC["plot_risk_con()"]
    end
    
    subgraph "Output Formats"
        JupyterOutput["Jupyter Notebook\nMulti-panel Report"]
        ExcelOutput["Excel Workbook\nMulti-sheet Report"]
    end
    
    Returns --> JR
    Weights --> JR
    RiskParams --> JR
    
    Returns --> ER
    Weights --> ER
    RiskParams --> ER
    
    JR -->|"Uses"| PT
    JR -->|"Uses"| PP
    JR -->|"Uses"| PH
    JR -->|"Uses"| PD
    JR -->|"Uses"| PRC
    
    JR --> JupyterOutput
    ER --> ExcelOutput
```

Sources: [riskfolio/src/Reports.py:36-281](), [riskfolio/src/Reports.py:284-692]()

### Jupyter Notebook Reports

The `jupyter_report` function creates a matplotlib-based report with five panels:

1. **Performance Metrics Table**: A table with key portfolio metrics
2. **Portfolio Composition**: Pie chart showing asset allocation
3. **Returns Distribution**: Histogram of portfolio returns
4. **Drawdown Analysis**: Chart showing portfolio drawdowns over time
5. **Risk Contribution**: Chart showing how each asset contributes to portfolio risk

Example usage:
```python
# Generate a Jupyter notebook report
ax = rp.jupyter_report(returns=asset_returns,
                       w=portfolio_weights,
                       rm="MV",            # Risk measure
                       rf=0,               # Risk-free rate
                       alpha=0.05,         # Significance level
                       height=6,           # Chart height
                       width=14,           # Chart width
                       t_factor=252)       # Annualization factor
```

Sources: [riskfolio/src/Reports.py:36-281]()

### Excel Reports

The `excel_report` function creates a comprehensive Excel workbook with multiple sheets:

1. **Resume**: Contains portfolio performance and risk metrics
2. **Returns**: The input returns data
3. **Portfolios**: Calculated portfolio returns
4. **Absdev**: Absolute deviations of returns
5. **CumRet**: Cumulative returns
6. **Drawdown**: Drawdown calculations
7. **devBelowTarget**: Deviations below target return
8. **devBelowMean**: Deviations below mean return

The Excel report includes formulas that allow for interactive analysis of the portfolio.

Example usage:
```python
# Generate an Excel report
rp.excel_report(returns=asset_returns,
                w=portfolio_weights,
                rf=0,               # Risk-free rate
                alpha=0.05,         # Significance level
                t_factor=252,       # Annualization factor
                name="portfolio_report")  # Output filename
```

Sources: [riskfolio/src/Reports.py:284-692]()

## Integration with Portfolio Models

The visualization and reporting functions are designed to work seamlessly with both core portfolio optimization models in Riskfolio-Lib:

1. **Portfolio Class**: The main class for portfolio optimization
2. **HCPortfolio Class**: Specialized class for hierarchical clustering portfolio optimization

```mermaid
sequenceDiagram
    participant User
    participant Portfolio as "Portfolio/HCPortfolio Class"
    participant Optimization as "Optimization Functions"
    participant PlotFunctions as "PlotFunctions Module"
    participant Reports as "Reports Module"
    
    User->>Portfolio: Create portfolio object
    User->>Portfolio: Set parameters
    User->>Optimization: Run optimization
    Optimization-->>User: Return optimal weights
    
    User->>PlotFunctions: Visualize portfolio properties
    PlotFunctions-->>User: Display charts
    
    User->>Reports: Generate comprehensive report
    Reports->>PlotFunctions: Use multiple visualization functions
    Reports-->>User: Return complete portfolio report
```

Sources: [riskfolio/src/PlotFunctions.py](), [riskfolio/src/Reports.py](), [riskfolio/src/HCPortfolio.py:27-65]()

## Customization Options

Most visualization functions in Riskfolio-Lib accept parameters for customizing the appearance of the plots:

| Parameter | Description | Used In |
|-----------|-------------|---------|
| `height` | Height of the plot in inches | Most plot functions |
| `width` | Width of the plot in inches | Most plot functions |
| `ax` | Matplotlib axis object for plotting on existing figures | All plot functions |
| `cmap` | Colormap for the plot | Many plot functions |
| `title` | Title of the plot | Most plot functions |
| `alpha` | Significance level for risk measures | Risk-related plots |
| `t_factor` | Annualization factor | Performance and risk plots |

Additional customization is possible through the returned matplotlib axis object, which allows for further modifications using standard matplotlib methods.

Sources: [riskfolio/src/PlotFunctions.py]()

## Supported Risk Measures

Riskfolio-Lib supports various risk measures in its visualization and reporting functions:

| Risk Measure ID | Description |
|-----------------|-------------|
| `MV` | Standard Deviation |
| `KT` | Square Root Kurtosis |
| `MAD` | Mean Absolute Deviation |
| `GMD` | Gini Mean Difference |
| `MSV` | Semi Standard Deviation |
| `SKT` | Square Root Semi Kurtosis |
| `FLPM` | First Lower Partial Moment (Omega Ratio) |
| `SLPM` | Second Lower Partial Moment (Sortino Ratio) |
| `VaR` | Value at Risk |
| `CVaR` | Conditional Value at Risk |
| `TG` | Tail Gini |
| `EVaR` | Entropic Value at Risk |
| `RLVaR` | Relativistic Value at Risk |
| `WR` | Worst Realization |
| `MDD` | Maximum Drawdown |
| `ADD` | Average Drawdown |
| `CDaR` | Conditional Drawdown at Risk |
| `EDaR` | Entropic Drawdown at Risk |
| `RLDaR` | Relativistic Drawdown at Risk |
| `UCI` | Ulcer Index |

Sources: [riskfolio/src/PlotFunctions.py:49-105](), [riskfolio/src/Reports.py:72-98]()

## Example Workflow

A typical workflow for portfolio analysis using Riskfolio-Lib's visualization and reporting capabilities might look like this:

1. Create a portfolio object and run optimization
2. Visualize specific aspects of the portfolio using individual plot functions
3. Generate a comprehensive report for a holistic view of the portfolio

```python
# 1. Create portfolio and optimize
port = rp.Portfolio(returns=asset_returns)
port.assets_stats(method_mu='hist', method_cov='hist')
weights = port.optimization(model='Classic', rm='MV', obj='Sharpe', rf=0)

# 2. Visualize specific aspects
# Plot the efficient frontier
ax1 = rp.plot_frontier(w_frontier=frontier_weights, 
                       mu=port.mu, 
                       cov=port.cov,
                       returns=asset_returns,
                       rm='MV',
                       w=weights,
                       label='Optimal Portfolio')

# Plot portfolio composition
ax2 = rp.plot_pie(w=weights, title='Portfolio Composition')

# 3. Generate comprehensive report
# Jupyter Notebook report
ax3 = rp.jupyter_report(returns=asset_returns, 
                         w=weights,
                         rm='MV')

# Excel report
rp.excel_report(returns=asset_returns, 
                w=weights,
                name='portfolio_report')
```

Sources: [riskfolio/src/PlotFunctions.py](), [riskfolio/src/Reports.py]()

---

# Page: Portfolio Visualization

# Portfolio Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/plot.rst](docs/source/plot.rst)
- [docs/source/reports.rst](docs/source/reports.rst)
- [riskfolio/src/HCPortfolio.py](riskfolio/src/HCPortfolio.py)
- [riskfolio/src/PlotFunctions.py](riskfolio/src/PlotFunctions.py)

</details>



## Purpose and Scope

This document describes the portfolio visualization capabilities provided by Riskfolio-Lib, which allow users to create visual representations of portfolio characteristics, performance, and risk metrics. These visualizations help investors and analysts to better understand portfolio properties, compare different optimization strategies, and communicate results effectively.

For network and hierarchical clustering visualization, see [Network and Clustering Visualization](#6.2). For reporting tools that generate comprehensive portfolio analysis summaries, see [Reporting Tools](#6.3).

## Overview of Visualization Functions

Riskfolio-Lib provides a comprehensive set of visualization functions through the `PlotFunctions` module to analyze portfolio properties. These functions are designed to work with both the `Portfolio` and `HCPortfolio` classes.

```mermaid
flowchart TD
    subgraph "Portfolio Visualization Functions"
        PF["PlotFunctions Module"]
        
        PF --> EF["Efficient Frontier Plots"]
        PF --> PC["Portfolio Composition"]
        PF --> RC["Risk Contribution"]
        PF --> PM["Performance Metrics"]
    end
    
    subgraph "Efficient Frontier Plots"
        EF --> plot_frontier["plot_frontier()"]
        EF --> plot_frontier_area["plot_frontier_area()"]
    end
    
    subgraph "Portfolio Composition"
        PC --> plot_pie["plot_pie()"]
        PC --> plot_bar["plot_bar()"]
    end
    
    subgraph "Risk Contribution"
        RC --> plot_risk_con["plot_risk_con()"]
        RC --> plot_factor_risk_con["plot_factor_risk_con()"]
    end
    
    subgraph "Performance Metrics"
        PM --> plot_series["plot_series()"]
        PM --> plot_hist["plot_hist()"]
        PM --> plot_drawdown["plot_drawdown()"]
        PM --> plot_range["plot_range()"]
    end
    
    subgraph "Portfolio Classes"
        Portfolio["Portfolio Class"]
        HCPortfolio["HCPortfolio Class"]
    end
    
    Portfolio --> PF
    HCPortfolio --> PF
```

Sources: [riskfolio/src/PlotFunctions.py:27-47]()

## Efficient Frontier Visualization

Riskfolio-Lib provides functions to visualize the efficient frontier, which represents the set of optimal portfolios that offer the highest expected return for a defined level of risk.

### `plot_frontier()`

The `plot_frontier()` function creates a scatter plot of the efficient frontier, with risk on the x-axis and expected return on the y-axis. Points on the frontier are colored according to their risk-adjusted return ratio.

```mermaid
flowchart LR
    Input["Inputs:
    - w_frontier (portfolio weights)
    - returns (asset returns)
    - mu (expected returns)
    - cov (covariance matrix)
    - rm (risk measure)"]
    
    Process["Process:
    1. Calculate risk for each portfolio
    2. Calculate returns for each portfolio
    3. Calculate risk-adjusted return ratios
    4. Plot points with color scale"]
    
    Output["Output:
    Scatter plot of efficient frontier
    with risk-adjusted return colorbar"]
    
    Input --> Process --> Output
```

Sources: [riskfolio/src/PlotFunctions.py:224-656]()

Key parameters:
- `w_frontier`: DataFrame of portfolio weights along the frontier
- `returns`: DataFrame of asset returns
- `mu`: Expected returns vector (optional)
- `cov`: Covariance matrix (optional)
- `rm`: Risk measure (e.g., 'MV', 'CVaR', 'MAD', etc.)
- `rf`: Risk-free rate (default is 0)
- `alpha`: Significance level for risk measures (default is 0.05)

The function also allows plotting additional portfolios (like a user-specified portfolio) on the same chart for comparison.

### `plot_frontier_area()`

This function shows the asset composition of portfolios along the efficient frontier as a stacked area chart, helping visualize how asset weights change as you move along the frontier.

```mermaid
flowchart LR
    Input["Inputs:
    - w_frontier (portfolio weights)"]
    
    Process["Process:
    1. Sort and organize asset weights
    2. Create stacked area chart"]
    
    Output["Output:
    Area chart showing asset weights
    across efficient frontier"]
    
    Input --> Process --> Output
```

Sources: [riskfolio/src/PlotFunctions.py:1090-1204]()

Key parameters:
- `w_frontier`: DataFrame of portfolio weights along the frontier
- `nrow`: Number of rows in the legend
- `cmap`: Colormap for assets
- `n_colors`: Number of distinct colors

## Portfolio Composition Visualization

### `plot_pie()`

The `plot_pie()` function creates a pie chart to visualize the composition of a portfolio, making it easy to see the relative allocation to different assets.

```mermaid
flowchart LR
    Input["Inputs:
    - w (portfolio weights)"]
    
    Process["Process:
    1. Sort weights by absolute value
    2. Group small weights into 'Others'
    3. Create pie chart with labels"]
    
    Output["Output:
    Pie chart of portfolio weights"]
    
    Input --> Process --> Output
```

Sources: [riskfolio/src/PlotFunctions.py:659-840]()

Key parameters:
- `w`: Portfolio weights (DataFrame or Series)
- `title`: Chart title
- `others`: Threshold for grouping small weights into an 'Others' section
- `nrow`: Number of rows in the legend

### `plot_bar()`

The `plot_bar()` function creates a bar chart showing the weights of assets in a portfolio, providing a clear visualization of both positive and negative allocations.

```mermaid
flowchart LR
    Input["Inputs:
    - w (portfolio weights)
    - kind ('v' for vertical, 'h' for horizontal)"]
    
    Process["Process:
    1. Sort weights by absolute value
    2. Group small weights into 'Others'
    3. Create bar chart with positive/negative colors"]
    
    Output["Output:
    Bar chart of portfolio weights"]
    
    Input --> Process --> Output
```

Sources: [riskfolio/src/PlotFunctions.py:842-1088]()

Key parameters:
- `w`: Portfolio weights (DataFrame or Series)
- `title`: Chart title
- `kind`: Type of bar chart ('v' for vertical, 'h' for horizontal)
- `others`: Threshold for grouping small weights into an 'Others' section
- `nrow`: Maximum number of bars to display

## Risk Contribution Visualization

### `plot_risk_con()`

The `plot_risk_con()` function creates a bar chart showing the risk contribution of each asset to the total portfolio risk, helping identify which assets are the primary risk drivers.

```mermaid
flowchart LR
    Input["Inputs:
    - w (portfolio weights)
    - returns (asset returns)
    - cov (covariance matrix)
    - rm (risk measure)"]
    
    Process["Process:
    1. Calculate total risk
    2. Calculate risk contribution per asset
    3. Create bar chart showing contributions"]
    
    Output["Output:
    Bar chart of risk contributions"]
    
    Input --> Process --> Output
```

Sources: [riskfolio/src/PlotFunctions.py:1206-1579]()

Key parameters:
- `w`: Portfolio weights (DataFrame or Series)
- `returns`: DataFrame of asset returns
- `cov`: Covariance matrix (optional)
- `rm`: Risk measure (e.g., 'MV', 'CVaR', 'MAD', etc.)
- `percentage`: Whether to express risk contribution as percentage (True) or value (False)
- `erc_line`: Whether to show equal risk contribution line

### `plot_factor_risk_con()`

This function visualizes the risk contribution of factors to the total portfolio risk when using factor models.

```mermaid
flowchart LR
    Input["Inputs:
    - w (portfolio weights)
    - returns (asset returns)
    - factors (factor returns)
    - loadings (factor loadings)
    - rm (risk measure)"]
    
    Process["Process:
    1. Calculate factor contribution to risk
    2. Calculate specific risk contribution
    3. Create visualization"]
    
    Output["Output:
    Bar chart of factor risk contributions"]
    
    Input --> Process --> Output
```

Sources: [riskfolio/src/PlotFunctions.py:1580-1845]()

Key parameters:
- `w`: Portfolio weights
- `returns`: Asset returns
- `factors`: Factor returns
- `loadings`: Factor loadings matrix
- `rm`: Risk measure
- `kind`: Visualization type ('bar' or 'area')

## Performance Visualization

### `plot_series()`

The `plot_series()` function plots the historical compounded cumulative returns of portfolios, allowing for comparative performance analysis over time.

```mermaid
flowchart LR
    Input["Inputs:
    - returns (asset returns)
    - w (portfolio weights)"]
    
    Process["Process:
    1. Calculate cumulative returns for each portfolio
    2. Plot time series of returns"]
    
    Output["Output:
    Line chart of cumulative returns"]
    
    Input --> Process --> Output
```

Sources: [riskfolio/src/PlotFunctions.py:108-221]()

Key parameters:
- `returns`: DataFrame of asset returns
- `w`: Portfolio weights (DataFrame or Series for multiple portfolios)
- `cmap`: Colormap
- `n_colors`: Number of distinct colors

### `plot_hist()`

Creates a histogram of portfolio returns, which helps visualize the distribution of returns.

### `plot_drawdown()`

Visualizes the historical drawdowns of a portfolio, showing periods of decline from previous peaks.

```mermaid
flowchart LR
    Input["Inputs:
    - returns (portfolio returns)"]
    
    Process["Process:
    1. Calculate cumulative returns
    2. Calculate drawdowns
    3. Plot time series of drawdowns"]
    
    Output["Output:
    Line chart of drawdowns over time"]
    
    Input --> Process --> Output
```

Key parameters:
- `returns`: Portfolio returns
- `w`: Portfolio weights
- `kind`: Type of plot ('time' for time series, 'hist' for histogram)

### `plot_range()`

Plots the range of returns (minimum and maximum) for different time periods, helping to understand return dispersion over varying horizons.

## Integration with Portfolio Classes

The visualization functions in Riskfolio-Lib are designed to work seamlessly with the `Portfolio` and `HCPortfolio` classes. The following diagram shows how these functions integrate with the portfolio optimization workflow:

```mermaid
flowchart TD
    subgraph "Portfolio Optimization Workflow"
        Returns["Asset Returns Data"]
        Stats["Asset Statistics Calculation"]
        Optimization["Portfolio Optimization"]
        Weights["Optimal Portfolio Weights"]
        Visualization["Portfolio Visualization"]
        
        Returns --> Stats
        Stats --> Optimization
        Optimization --> Weights
        Weights --> Visualization
        Returns --> Visualization
    end
    
    subgraph "Portfolio Class Methods"
        port_assets_stats["portfolio.assets_stats()"]
        port_optimization["portfolio.optimization()"]
        port_ef["portfolio.efficient_frontier()"]
        port_rp["portfolio.rp_optimization()"]
    end
    
    subgraph "Visualization Functions"
        viz_frontier["plot_frontier()"]
        viz_area["plot_frontier_area()"]
        viz_pie["plot_pie()"]
        viz_bar["plot_bar()"]
        viz_risk["plot_risk_con()"]
        viz_series["plot_series()"]
    end
    
    Stats --> port_assets_stats
    Optimization --> port_optimization
    Optimization --> port_ef
    Optimization --> port_rp
    
    Visualization --> viz_frontier
    Visualization --> viz_area
    Visualization --> viz_pie
    Visualization --> viz_bar
    Visualization --> viz_risk
    Visualization --> viz_series
```

Sources: [riskfolio/src/PlotFunctions.py](), [riskfolio/src/HCPortfolio.py:26-65]()

## Example Usage

Here's a table summarizing the main visualization functions and their primary use cases:

| Function | Purpose | Primary Use Cases |
|----------|---------|------------------|
| `plot_frontier()` | Visualize efficient frontier | Portfolio optimization analysis, risk-return tradeoff evaluation |
| `plot_frontier_area()` | Show asset composition along frontier | Analyzing asset allocation changes across risk levels |
| `plot_pie()` | Display portfolio composition as pie | Simple portfolio allocation visualization |
| `plot_bar()` | Display portfolio composition as bars | Analyzing positive/negative asset weights |
| `plot_risk_con()` | Show risk contributions by asset | Risk allocation analysis, identifying risk drivers |
| `plot_factor_risk_con()` | Show risk contributions by factor | Factor model analysis, factor risk allocation |
| `plot_series()` | Plot cumulative returns over time | Performance tracking, comparative analysis |
| `plot_hist()` | Show distribution of returns | Return distribution analysis, volatility assessment |
| `plot_drawdown()` | Show portfolio drawdowns | Downside risk analysis, capital preservation |
| `plot_range()` | Show return ranges by time period | Time horizon analysis, return dispersion assessment |

Sources: [riskfolio/src/PlotFunctions.py:27-47]()

## Visualization Parameters

Most visualization functions in Riskfolio-Lib share common parameters for customizing the appearance of plots:

- `height` and `width`: Dimensions of the plot in inches
- `ax`: Matplotlib axis object for plotting (if provided)
- `cmap` and `n_colors`: Color map and number of colors for plots with multiple series
- Title parameters: Options for setting and formatting chart titles

These parameters allow for flexible customization of visualizations to meet specific reporting and analysis needs.

Sources: [riskfolio/src/PlotFunctions.py]()

---

# Page: Network and Clustering Visualization

# Network and Clustering Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [riskfolio/src/HCPortfolio.py](riskfolio/src/HCPortfolio.py)
- [riskfolio/src/PlotFunctions.py](riskfolio/src/PlotFunctions.py)

</details>



## Overview

This page documents the visualization tools in Riskfolio-Lib designed for displaying asset networks and hierarchical clusters. These visualizations are essential for understanding the underlying structure of investment portfolios and are particularly valuable when working with hierarchical portfolio optimization methods like Hierarchical Risk Parity (HRP), Hierarchical Equal Risk Contribution (HERC), and Nested Clustered Optimization (NCO).

For information about general portfolio visualization (efficient frontiers, risk contributions, etc.), see [Portfolio Visualization](#6.1). For reporting tools, see [Reporting Tools](#6.3).

Sources: [riskfolio/src/PlotFunctions.py:27-46]()

## Hierarchical Clustering in Portfolio Analysis

Hierarchical clustering is a cornerstone of modern portfolio optimization techniques, allowing investors to identify groups of assets with similar behavior and better diversify their portfolios. Riskfolio-Lib implements several hierarchical methods, with visualization tools to support them.

```mermaid
flowchart TD
    subgraph "Hierarchical Portfolio Methods"
        HRP["Hierarchical Risk Parity (HRP)"]
        HERC["Hierarchical Equal Risk Contribution (HERC)"]
        HERC2["HERC with Equal Weights"]
        NCO["Nested Clustered Optimization (NCO)"]
    end
    
    subgraph "Clustering Process"
        step1["1. Calculate Distance Matrix"]
        step2["2. Hierarchical Clustering"]
        step3["3. Quasi-Diagonalization"]
        step4["4. Recursive Bisection/Optimization"]
    end
    
    subgraph "Visualization Tools"
        dendrogram["plot_dendrogram()"]
        clusters["plot_clusters()"]
        network["plot_network()"]
        network_alloc["plot_network_allocation()"]
        clusters_network["plot_clusters_network()"]
        clusters_network_alloc["plot_clusters_network_allocation()"]
    end
    
    step1 --> step2
    step2 --> step3
    step3 --> step4
    
    step2 -.-> dendrogram
    step2 -.-> clusters
    step1 -.-> network
    step1 -.-> network_alloc
    step2 -.-> clusters_network
    step2 -.-> clusters_network_alloc
```

Sources: [riskfolio/src/HCPortfolio.py:27-65](), [riskfolio/src/HCPortfolio.py:294-362]()

## Cluster Visualization Functions

Riskfolio-Lib provides specialized functions for visualizing hierarchical clusters of assets and their relationships. These tools help analyze the structure of portfolios and inform allocation decisions.

### Cluster Maps (plot_clusters)

The `plot_clusters` function creates a clustermap visualization based on the selected codependence measure. It shows how assets are grouped based on their similarity, using color intensity to represent the strength of relationships.

```python
plot_clusters(returns, custom_cov=None, codependence="pearson", 
              linkage="ward", opt_k_method="twodiff", k=None, 
              max_k=10, bins_info="KN", alpha_tail=0.05, 
              gs_threshold=0.5, leaf_order=True, 
              show_clusters=True, dendrogram=True, 
              cmap="RdYlBu", linecolor="fuchsia", 
              title="", height=11, width=12, ax=None)
```

Key parameters:
- `returns`: Assets returns DataFrame
- `codependence`: Similarity/codependence measure (e.g., "pearson", "spearman", "distance", "mutual_info", "tail")
- `linkage`: Hierarchical clustering linkage method
- `show_clusters`: Whether to show cluster boundaries
- `dendrogram`: Whether to show dendrogram alongside the heatmap

Sources: [riskfolio/src/PlotFunctions.py:2828-2848]()

### Dendrograms (plot_dendrogram)

The `plot_dendrogram` function creates a dendrogram visualization of the hierarchical clustering structure. Dendrograms are tree diagrams showing the hierarchical relationship between assets.

This visualization helps investors understand:
- Which assets are most closely related
- The hierarchical structure of the portfolio
- Natural groupings that can inform diversification decisions

Sources: [riskfolio/src/PlotFunctions.py:42]()

## Network Visualizations

Network visualizations represent assets as nodes and their relationships (correlations or other codependence measures) as edges, providing an intuitive way to visualize portfolio structure.

### Basic Network Plot (plot_network)

The `plot_network` function creates a network graph where assets are represented as nodes and their relationships as edges. The thickness and presence of edges are determined by the selected codependence measure and threshold.

Key features:
- Assets displayed as nodes
- Relationships displayed as connecting edges
- Thickness of edges represents strength of relationship
- Filtering of weak relationships based on threshold

Sources: [riskfolio/src/PlotFunctions.py:43]()

### Network with Allocations (plot_network_allocation)

The `plot_network_allocation` function enhances the basic network graph by incorporating portfolio allocation information. Node sizes represent the weight of each asset in the portfolio.

Key features:
- Assets displayed as nodes with size proportional to allocation
- Relationships displayed as connecting edges
- Visual representation of both correlations and allocations
- Helps identify potential concentration risks

Sources: [riskfolio/src/PlotFunctions.py:44]()

## Combined Visualizations

Riskfolio-Lib provides advanced visualization functions that combine network and clustering information for a more comprehensive view of portfolio structure.

### Clusters with Network (plot_clusters_network)

The `plot_clusters_network` function combines hierarchical clustering with network visualization. Assets are grouped into clusters based on the hierarchical clustering algorithm, and relationships between assets are shown as network edges.

```mermaid
graph TD
    subgraph "plot_clusters_network Components"
        clustering["Hierarchical Clustering"]
        network["Network Connections"]
        nodes["Asset Nodes"]
        clusters["Cluster Boundaries"]
    end
    
    subgraph "Visualization Flow"
        dist["Distance Matrix<br>(from Codependence)"]
        hier["Hierarchical Clustering<br>(linkage method)"]
        optimal["Optimal Clusters<br>(k determination)"]
        draw["Draw Network with<br>Cluster Boundaries"]
    end
    
    dist --> hier
    hier --> optimal
    optimal --> draw
    
    clustering --> draw
    network --> draw
    nodes --> draw
    clusters --> draw
```

Sources: [riskfolio/src/PlotFunctions.py:45]()

### Clusters with Network Allocation (plot_clusters_network_allocation)

The `plot_clusters_network_allocation` function is the most comprehensive visualization, combining:
- Hierarchical clustering of assets
- Network visualization of asset relationships
- Portfolio allocation information (node sizes)
- Cluster boundaries

This visualization provides a complete picture of portfolio structure, showing both the hierarchical organization and the allocation weights in a single view.

Sources: [riskfolio/src/PlotFunctions.py:46]()

## Under the Hood: Clustering Implementation

The visualization functions rely on the hierarchical clustering implementation in the `HCPortfolio` class. Let's examine how this works:

```mermaid
flowchart TD
    subgraph "HCPortfolio Methods"
        direction LR
        hierarchical["_hierarchical_clustering()"]
        seriation["_seriation()"]
        bisection["_recursive_bisection()"]
        opt["optimization()"]
    end
    
    subgraph "Clustering Process"
        codep["Calculate Codependence Matrix"]
        dist["Calculate Distance Matrix"]
        cluster["Perform Hierarchical Clustering"]
        sort["Sort Cluster Items (Seriation)"]
        allocate["Allocate Weights"]
    end
    
    subgraph "Visualization Functions"
        plot_clusters["plot_clusters()"]
        plot_dendrogram["plot_dendrogram()"]
        plot_network["plot_network()"]
        plot_clusters_network["plot_clusters_network()"]
    end
    
    codep --> dist
    dist --> cluster
    cluster --> sort
    sort --> allocate
    
    hierarchical --> cluster
    seriation --> sort
    bisection --> allocate
    opt --> |"Orchestrates Process"| codep
    
    cluster --> plot_clusters
    cluster --> plot_dendrogram
    dist --> plot_network
    cluster --> plot_clusters_network
```

Sources: [riskfolio/src/HCPortfolio.py:294-362](), [riskfolio/src/HCPortfolio.py:364-366](), [riskfolio/src/HCPortfolio.py:368-473](), [riskfolio/src/HCPortfolio.py:717-1102]()

## Codependence Measures

The network and clustering visualizations in Riskfolio-Lib support various codependence measures to quantify the relationships between assets:

| Codependence Measure | Description | Distance Formula | Use Case |
|----------------------|-------------|------------------|----------|
| "pearson" | Pearson correlation | √(0.5(1-ρᵖᵉᵃʳˢᵒⁿ)) | Linear relationships |
| "spearman" | Spearman rank correlation | √(0.5(1-ρˢᵖᵉᵃʳᵐᵃⁿ)) | Monotonic relationships |
| "kendall" | Kendall's tau | √(0.5(1-ρᵏᵉⁿᵈᵃˡˡ)) | Ordinal relationships |
| "abs_pearson" | Absolute Pearson correlation | √(1-\|ρᵖᵉᵃʳˢᵒⁿ\|) | Strength regardless of direction |
| "distance" | Distance correlation | √(1-ρᵈⁱˢᵗᵃⁿᶜᵉ) | Non-linear relationships |
| "mutual_info" | Mutual information | Variation information | Complex dependencies |
| "tail" | Lower tail dependence | -log(λ) | Extreme events correlation |

Sources: [riskfolio/src/HCPortfolio.py:717-990]()

## Linkage Methods

The hierarchical clustering algorithms use different linkage methods to determine how clusters are formed:

| Linkage Method | Description | Best For |
|----------------|-------------|----------|
| "single" | Nearest point algorithm | Identifying outliers |
| "complete" | Farthest point algorithm | Compact, equal-sized clusters |
| "average" | UPGMA algorithm | General-purpose clustering |
| "weighted" | WPGMA algorithm | When cluster sizes vary |
| "ward" | Minimizes variance within clusters | Financial data (default) |
| "DBHT" | Direct Bubble Hierarchical Tree | Noisy financial data |

Sources: [riskfolio/src/HCPortfolio.py:342-345]()

## Application to Portfolio Optimization Methods

The network and clustering visualizations support the following hierarchical portfolio optimization methods:

1. **Hierarchical Risk Parity (HRP)**
   - Uses hierarchical clustering to build diversified portfolios
   - Visualize with dendrograms and cluster maps to understand asset groupings

2. **Hierarchical Equal Risk Contribution (HERC)**
   - Extension of HRP that combines hierarchical clusters with risk parity principles
   - Network visualization shows relationships between clusters and assets

3. **Nested Clustered Optimization (NCO)**
   - Uses clusters for a two-step optimization process
   - Combined visualizations help understand both intra-cluster and inter-cluster allocations

Sources: [riskfolio/src/HCPortfolio.py:716-1102]()

## Best Practices

When working with network and clustering visualizations in Riskfolio-Lib:

1. **Select appropriate codependence measures:**
   - For most financial data, "pearson" is a good starting point
   - For non-linear relationships, consider "distance" or "mutual_info"
   - For tail risk, use "tail" codependence

2. **Choose effective linkage methods:**
   - "ward" is generally recommended for financial data
   - "DBHT" can be useful for noisy financial data

3. **Determine optimal number of clusters:**
   - Let the algorithm determine (`opt_k_method="twodiff"` or `"stdsil"`)
   - Or specify manually with the `k` parameter based on domain knowledge

4. **Combine visualizations for deeper insights:**
   - Use dendrograms for hierarchical structure
   - Use network plots for relationship strength
   - Use combined plots for comprehensive understanding

Sources: [riskfolio/src/HCPortfolio.py:294-362](), [riskfolio/src/PlotFunctions.py:2828-2848]()

## Usage Examples

Here's a basic workflow for using network and clustering visualizations:

1. **Prepare your returns data**
2. **Create visualizations to understand portfolio structure:**

```python
# Create a cluster map
ax = rp.plot_clusters(returns=returns,
                      codependence='pearson',
                      linkage='ward',
                      k=None,  # Let algorithm determine optimal clusters
                      show_clusters=True,
                      dendrogram=True)

# Create a network visualization
ax = rp.plot_network(returns=returns,
                     codependence='pearson',
                     linkage='ward',
                     k=None,
                     threshold=0.5)  # Show edges with correlation > 0.5

# Create a combined visualization with allocation
ax = rp.plot_clusters_network_allocation(returns=returns,
                                         w=weights,  # Portfolio weights
                                         codependence='pearson',
                                         linkage='ward',
                                         k=None)
```

3. **Use insights to inform portfolio optimization with HRP, HERC, or NCO methods**

Sources: [riskfolio/src/PlotFunctions.py:2828-2848](), [riskfolio/src/PlotFunctions.py:41-46]()

---

# Page: Reporting Tools

# Reporting Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/Book_index.pdf](docs/source/_static/Book_index.pdf)
- [docs/source/book.rst](docs/source/book.rst)
- [docs/source/excel.rst](docs/source/excel.rst)
- [examples/Tutorial 16 - Riskfolio-Lib Reports in Jupyter Notebook and Excel.ipynb](examples/Tutorial 16 - Riskfolio-Lib Reports in Jupyter Notebook and Excel.ipynb)
- [examples/report.xlsx](examples/report.xlsx)
- [riskfolio/src/OwaWeights.py](riskfolio/src/OwaWeights.py)
- [riskfolio/src/ParamsEstimation.py](riskfolio/src/ParamsEstimation.py)
- [riskfolio/src/Reports.py](riskfolio/src/Reports.py)
- [riskfolio/src/RiskFunctions.py](riskfolio/src/RiskFunctions.py)

</details>



The Reporting Tools module in Riskfolio-Lib provides functionality for generating comprehensive visual and interactive reports for portfolio analysis. These tools allow users to create detailed reports in two formats: interactive visualizations within Jupyter Notebooks and detailed Excel workbooks with embedded formulas. For information about visualizing individual portfolio properties, see [Portfolio Visualization](#6.1) or for network and clustering visualization, see [Network and Clustering Visualization](#6.2).

## Overview

The Reporting Tools module consists of two primary functions that serve different reporting needs:

```mermaid
graph TD
    subgraph "Riskfolio-Lib Reporting Tools"
        jupyter["jupyter_report()"] --- excel["excel_report()"]
    end
    
    returns["Portfolio Returns"] --> jupyter
    weights["Portfolio Weights"] --> jupyter
    
    returns --> excel
    weights --> excel
    
    jupyter --> matplotlib["Matplotlib Figure\nMultiple Portfolio Charts"]
    excel --> excelfile["Excel Workbook\nMultiple Sheets with Formulas"]
    
    subgraph "Dependencies"
        plot["PlotFunctions.py"] --> jupyter
        risk["RiskFunctions.py"] --> excel
        risk --> jupyter
    end
```

The reporting tools integrate with the core portfolio optimization capabilities of Riskfolio-Lib to provide a complete workflow from portfolio construction to performance analysis and reporting.

Sources: [riskfolio/src/Reports.py:19-22](), [riskfolio/src/Reports.py:25-33]()

## Jupyter Notebook Reports

The `jupyter_report()` function creates a comprehensive matplotlib visualization with multiple charts for analyzing portfolio performance and risk. This report is designed to be displayed directly in Jupyter notebooks.

### Architecture and Components

```mermaid
graph TD
    subgraph "jupyter_report Function"
        input["Input Parameters:
        - Returns DataFrame
        - Portfolio Weights
        - Risk Measure
        - Other Configuration"]
        
        fig["Create Figure with GridSpec"]
        
        subgraph "Portfolio Analysis Components"
            table["plot_table()\nPortfolio Metrics"]
            pie["plot_pie()\nPortfolio Composition"]
            hist["plot_hist()\nReturns Distribution"]
            drawdown["plot_drawdown()\nDrawdown Analysis"]
            risk["plot_risk_con()\nRisk Contribution"]
        end
        
        title["Add Title and Subtitle"]
        
        output["Return Matplotlib Axes"]
    end
    
    input --> fig
    fig --> table
    fig --> pie
    fig --> hist
    fig --> drawdown
    fig --> risk
    table & pie & hist & drawdown & risk --> title
    title --> output
```

### Key Parameters

The `jupyter_report()` function accepts numerous parameters to customize the analysis:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `returns` | Assets returns DataFrame | Required |
| `w` | Portfolio weights | Required |
| `rm` | Risk measure for risk contribution | 'MV' |
| `rf` | Risk-free rate | 0 |
| `alpha` | Significance level for risk measures | 0.05 |
| `t_factor` | Annualization factor | 252 |
| `height` | Figure height in inches | 6 |
| `width` | Figure width in inches | 14 |
| `others` | Threshold for "others" section in pie chart | 0.05 |
| `bins` | Number of bins in histogram | 50 |

### Report Content

The Jupyter report includes five key visualizations:

1. **Portfolio Metrics Table**: Summary of key performance and risk metrics
2. **Portfolio Composition**: Pie chart showing asset allocation
3. **Returns Distribution**: Histogram of portfolio returns with risk measure markers
4. **Drawdown Analysis**: Historical drawdown chart
5. **Risk Contribution**: Bar chart showing each asset's contribution to total portfolio risk

### Usage Example

```python
ax = rp.jupyter_report(returns,
                       w,
                       rm='MV',
                       rf=0,
                       alpha=0.05,
                       height=6,
                       width=14,
                       others=0.05,
                       nrow=25)
```

Sources: [riskfolio/src/Reports.py:36-192](). [examples/Tutorial 16 - Riskfolio-Lib Reports in Jupyter Notebook and Excel.ipynb:36-53](), [examples/Tutorial 16 - Riskfolio-Lib Reports in Jupyter Notebook and Excel.ipynb:451-456]()

## Excel Reports

The `excel_report()` function creates a comprehensive Excel workbook with multiple sheets containing portfolio analysis data and formulas. This allows users to perform additional analysis and customization within Excel.

### Architecture and Components

```mermaid
graph TD
    subgraph "excel_report Function"
        input["Input Parameters:
        - Returns DataFrame
        - Portfolio Weights
        - Risk-free Rate
        - Other Configuration"]
        
        workbook["Create Excel Workbook"]
        
        subgraph "Excel Sheets"
            resume["Resume Sheet\nPortfolio Metrics"]
            returns["Returns Sheet\nHistorical Returns"]
            portfolios["Portfolios Sheet\nPortfolio Returns"]
            absdev["Absdev Sheet\nAbsolute Deviations"]
            cumret["CumRet Sheet\nCumulative Returns"]
            drawdown["Drawdown Sheet\nDrawdowns"]
            dev_target["devBelowTarget Sheet\nDeviations Below MAR"]
            dev_mean["devBelowMean Sheet\nDeviations Below Mean"]
        end
        
        formulas["Add Excel Formulas"]
        formatting["Add Cell Formatting"]
        
        output["Save Excel File"]
    end
    
    input --> workbook
    workbook --> resume & returns & portfolios & absdev & cumret & drawdown & dev_target & dev_mean
    resume & returns & portfolios & absdev & cumret & drawdown & dev_target & dev_mean --> formulas
    formulas --> formatting
    formatting --> output
```

### Key Parameters

The `excel_report()` function accepts the following parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `returns` | Assets returns DataFrame | Required |
| `w` | Portfolio weights | Required |
| `rf` | Risk-free rate | 0 |
| `alpha` | Significance level for risk measures | 0.05 |
| `solver` | Solver for exponential cone programming | 'CLARABEL' |
| `t_factor` | Annualization factor | 252 |
| `ini_days` | Initial days for CAGR calculation | 1 |
| `days_per_year` | Trading days per year | 252 |
| `name` | Output file name | 'report' |

### Excel Sheets Structure

The Excel report contains multiple sheets with different purposes:

| Sheet Name | Description |
|------------|-------------|
| Resume | Summary of portfolio metrics including risk and return measures |
| Returns | Historical returns of individual assets |
| Portfolios | Portfolio returns calculated using weights |
| Absdev | Absolute deviations from the mean |
| CumRet | Cumulative returns over time |
| Drawdown | Drawdown calculations |
| devBelowTarget | Deviations below minimum acceptable return (MAR) |
| devBelowMean | Deviations below mean return |

### Formula Implementation

The Excel report implements numerous formulas for dynamic analysis:

1. **Profitability Metrics**: Average return, CAGR
2. **Risk Measures Based on Returns**: Standard deviation, MAD, Semi-deviation, VaR, CVaR, EVaR
3. **Risk Measures Based on Drawdowns**: Ulcer Index, Average Drawdown, DaR, CDaR, EDaR, Maximum Drawdown

### Usage Example

```python
rp.excel_report(returns,
                w,
                rf=0,
                alpha=0.05,
                t_factor=252,
                ini_days=1,
                days_per_year=252,
                name="report")
```

Sources: [riskfolio/src/Reports.py:284-692](), [examples/Tutorial 16 - Riskfolio-Lib Reports in Jupyter Notebook and Excel.ipynb:468-477]()

## Integration with Portfolio Optimization

The reporting tools integrate with the portfolio optimization capabilities of Riskfolio-Lib to create a complete workflow from portfolio construction to performance analysis and reporting.

```mermaid
flowchart TD
    subgraph "Portfolio Construction"
        returns["Asset Returns Data"]
        port["rp.Portfolio Class"]
        opt["port.optimization()"]
        weights["Portfolio Weights"]
    end
    
    subgraph "Portfolio Analysis & Reporting"
        jupyter["jupyter_report()"]
        excel["excel_report()"]
        
        visual["Matplotlib Visualization\n- Portfolio Metrics\n- Portfolio Composition\n- Returns Distribution\n- Drawdown Analysis\n- Risk Contribution"]
        
        excelfile["Excel Workbook\n- Multiple Analysis Sheets\n- Dynamic Formulas\n- Risk and Return Metrics"]
    end
    
    returns --> port
    port --> opt
    opt --> weights
    
    weights --> jupyter
    weights --> excel
    returns --> jupyter
    returns --> excel
    
    jupyter --> visual
    excel --> excelfile
```

The reporting tools use the outputs of the portfolio optimization process (returns and weights) to generate comprehensive reports that help users analyze and understand the characteristics of their optimized portfolios.

Sources: [riskfolio/src/Reports.py:25-33](), [examples/Tutorial 16 - Riskfolio-Lib Reports in Jupyter Notebook and Excel.ipynb:427-439]()

## Calculated Metrics

Both reporting tools calculate and display a comprehensive set of portfolio metrics:

### Risk and Return Metrics

| Category | Metrics |
|----------|---------|
| Profitability | Mean Return, Compound Annual Growth Rate (CAGR) |
| Risk Measures based on Returns | Standard Deviation, Mean Absolute Deviation (MAD), Semi-Standard Deviation, First/Second Lower Partial Moment, Value at Risk (VaR), Conditional Value at Risk (CVaR), Entropic Value at Risk (EVaR), Worst Realization, Skewness, Kurtosis |
| Risk Measures based on Drawdowns | Ulcer Index (UCI), Average Drawdown (ADD), Drawdown at Risk (DaR), Conditional Drawdown at Risk (CDaR), Entropic Drawdown at Risk (EDaR), Maximum Drawdown (MDD) |

The Excel report calculates these metrics using Excel formulas, allowing users to modify inputs and see updated results dynamically. The Jupyter report displays these metrics in a formatted table.

Sources: [riskfolio/src/Reports.py:440-472](), [riskfolio/src/Reports.py:640-672]()

## Implementation Details

### Jupyter Report Implementation

The `jupyter_report()` function creates a matplotlib figure with multiple subplots arranged in a grid using GridSpec. Each subplot displays a different aspect of portfolio analysis:

1. The function first calculates the covariance matrix from returns
2. Creates a figure and sets up a grid with 5 subplots
3. Calls various plotting functions from `PlotFunctions.py` to create each visualization
4. Adds a title and subtitle to the figure
5. Returns the matplotlib axes object for further customization

Key plotting functions used:
- `plot_table()`: Creates a table with portfolio metrics
- `plot_pie()`: Creates a pie chart of portfolio composition
- `plot_hist()`: Creates a histogram of returns
- `plot_drawdown()`: Creates a drawdown chart
- `plot_risk_con()`: Creates a risk contribution chart

Sources: [riskfolio/src/Reports.py:196-281]()

### Excel Report Implementation

The `excel_report()` function creates an Excel workbook with multiple sheets and formulas:

1. The function first processes the returns and weights data
2. Creates a Pandas Excel writer using XlsxWriter as the engine
3. Creates multiple sheets for different types of analysis
4. Adds cell formats for proper display of data
5. Writes formulas to calculate various metrics
6. Adds documentation and styling
7. Saves the Excel file

The Excel report includes numerous formulas for calculating metrics, such as:
- Average return and CAGR
- Various risk measures (Standard Deviation, VaR, CVaR, etc.)
- Drawdown calculations

Sources: [riskfolio/src/Reports.py:369-692]()

## Performance Considerations

When generating reports for large portfolios or with extensive historical data, consider the following:

1. **Jupyter Reports**: Large figures with many data points may slow down notebook rendering. Consider reducing the figure size or limiting the number of assets displayed.

2. **Excel Reports**: Complex formulas across multiple sheets may cause large file sizes and slower calculations in Excel. For very large portfolios, consider filtering to focus on the most significant assets.

Both reporting functions accept parameters to customize the output, allowing users to balance detail with performance.

Sources: [riskfolio/src/Reports.py:36-192](), [riskfolio/src/Reports.py:284-357]()

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/examples.rst](docs/source/examples.rst)
- [examples/README.md](examples/README.md)
- [examples/Tutorial 25 - Hierarchical Equal Risk Contribution (HERC) Portfolio Optimization.ipynb](examples/Tutorial 25 - Hierarchical Equal Risk Contribution (HERC) Portfolio Optimization.ipynb)
- [examples/Tutorial 44 - Hierarchical Equal Risk Contribution (HERC) Portfolio Optimization with Constraints.ipynb](examples/Tutorial 44 - Hierarchical Equal Risk Contribution (HERC) Portfolio Optimization with Constraints.ipynb)
- [examples/Tutorial 45 - Nested Clustered Optimization (NCO) Portfolio Optimization with Constraints.ipynb](examples/Tutorial 45 - Nested Clustered Optimization (NCO) Portfolio Optimization with Constraints.ipynb)

</details>



This page provides guidance on using the extensive collection of example notebooks and tutorials available in the Riskfolio-Lib repository. These examples demonstrate practical applications of the library's functionality and serve as both learning resources and implementation references for users.

Riskfolio-Lib includes over 50 detailed tutorial notebooks covering various aspects of portfolio optimization, from basic mean-risk models to advanced hierarchical clustering techniques with constraints. These examples are designed to help users understand how to implement different portfolio optimization strategies using the library.

## Organization of Examples

The examples in Riskfolio-Lib are organized into several categories, each focusing on specific portfolio optimization approaches or techniques:

```mermaid
flowchart TD
    A["Examples & Tutorials"] --> B["Return Risk Portfolio<br>Optimization Models"]
    A --> C["Special Constraints"]
    A --> D["Risk Factors Models"]
    A --> E["Black Litterman Models"]
    A --> F["Risk Parity Models"]
    A --> G["Hierarchical Clustering<br>Portfolio Optimization"]
    A --> H["Graph Theory Constraints"]
    A --> I["Backtesting"]
    A --> J["Excel and Reporting"]
    
    B --> B1["Mean Risk<br>Optimization"]
    B --> B2["Risk Measure<br>Variations"]
    B --> B3["Worst Case<br>Optimization"]
    
    C --> C1["Index Tracking"]
    C --> C2["Leverage & Short<br>Constraints"]
    C --> C3["Dollar Neutral"]
    
    D --> D1["Factor Models with<br>Stepwise Regression"]
    D --> D2["Factor Models with<br>Principal Components"]
    
    E --> E1["Basic Black<br>Litterman"]
    E --> E2["Black Litterman<br>with Factors"]
    
    F --> F1["Vanilla Risk Parity"]
    F --> F2["Relaxed Risk Parity"]
    F --> F3["Risk Parity<br>with Constraints"]
    
    G --> G1["HRP Models"]
    G --> G2["HERC Models"]
    G --> G3["NCO Models"]
    
    H --> H1["Clustering and<br>Networks"]
    H --> H2["Network Constraints"]
    
    I --> I1["Backtrader"]
    I --> I2["Vectorbt"]
    
    J --> J1["Xlwings"]
    J --> J2["Reporting"]
```

Sources: [docs/source/examples.rst:27-112](), [examples/README.md:1-51]()

## Getting Started with Examples

To get the most out of the example notebooks, follow these steps:

1. **Setup Environment**: Ensure you have Riskfolio-Lib installed along with its dependencies
2. **Choose an Example**: Select a notebook based on your needs (from simple to complex)
3. **Run the Examples**: Execute the notebooks in a Jupyter environment
4. **Adapt the Code**: Modify the examples to work with your own data

Most examples follow a similar structure:

```mermaid
flowchart LR
    A["1. Data Import"] --> B["2. Return<br>Calculation"]
    B --> C["3. Portfolio<br>Initialization"]
    C --> D["4. Parameter<br>Configuration"]
    D --> E["5. Optimization<br>Execution"]
    E --> F["6. Results<br>Visualization"]
```

Sources: [examples/Tutorial 44 - Hierarchical Equal Risk Contribution (HERC) Portfolio Optimization with Constraints.ipynb:1-310](), [examples/Tutorial 45 - Nested Clustered Optimization (NCO) Portfolio Optimization with Constraints.ipynb:1-310]()

## Example Categories and Use Cases

### Mean-Risk Portfolio Optimization

These examples demonstrate classic portfolio optimization techniques based on mean-return and risk measures.

| Tutorial | Description | Key Features |
|----------|-------------|------------|
| Tutorial 1 | Classic Mean Risk Optimization | Basic mean-variance, mean-CVaR models |
| Tutorial 15 | Mean Entropic Value at Risk | EVaR risk measure implementation |
| Tutorial 19 | Mean Entropic Drawdown at Risk | EDaR risk measure implementation |
| Tutorial 22 | Logarithmic Mean Risk (Kelly Criterion) | Kelly criterion optimization |
| Tutorial 38 | Mean Kurtosis Optimization | Higher-moment risk measures |

Sources: [docs/source/examples.rst:29-49]()

### Special Constraints

Examples showing how to implement various constraints in portfolio optimization.

| Tutorial | Description | Key Features |
|----------|-------------|------------|
| Tutorial 7 | Index Tracking/Replicating | Matching index performance |
| Tutorial 8 | Short and Leveraged Portfolios | Allowing short selling and leverage |
| Tutorial 21 | Constraints on Return and Risk | Setting minimum return/maximum risk |
| Tutorial 23 | Dollar Neutral Portfolios | Zero net exposure implementation |
| Tutorial 26 | Constraints on Number of Assets | Controlling portfolio concentration |

Sources: [docs/source/examples.rst:51-57]()

### Risk Factor Models

These examples show how to incorporate risk factor models into portfolio optimization.

| Tutorial | Description | Key Features |
|----------|-------------|------------|
| Tutorial 2 | Risk Factors with Stepwise Regression | Factor model implementation |
| Tutorial 9 | Risk Factors with Principal Components | PCA based factor analysis |
| Tutorial 4 | Fixed Income Portfolio Optimization | Bond portfolio immunization |
| Tutorial 11 | Risk Parity with Risk Factors | Factor-based risk parity |

Sources: [docs/source/examples.rst:60-66]()

### Black Litterman Models

Examples implementing the Black-Litterman approach for integrating views with market equilibrium.

| Tutorial | Description | Key Features |
|----------|-------------|------------|
| Tutorial 3 | Black Litterman Mean Risk | Basic Black-Litterman implementation |
| Tutorial 20 | Black Litterman with Factors | Integrating factors into BL model |

Sources: [docs/source/examples.rst:69-72]()

### Risk Parity Models

Examples focused on risk parity portfolio construction.

| Tutorial | Description | Key Features |
|----------|-------------|------------|
| Tutorial 10 | Vanilla Risk Parity | Basic risk parity implementation |
| Tutorial 32 | Relaxed Risk Parity | Alternative risk parity approach |
| Tutorial 33 | Risk Parity with Constraints | Adding constraints to risk parity |
| Tutorial 43 | Risk Parity with Risk Constraint per Classes | Class-based constraints |
| Tutorial 47 | Risk Parity with Risk Factors | Factor-based risk parity |

Sources: [docs/source/examples.rst:74-82]()

### Hierarchical Clustering Portfolio Optimization

These examples demonstrate hierarchical approaches to portfolio optimization.

| Tutorial | Description | Key Features |
|----------|-------------|------------|
| Tutorial 24 | Hierarchical Risk Parity (HRP) | Implementation of HRP approach |
| Tutorial 25 | Hierarchical Equal Risk Contribution (HERC) | HERC implementation |
| Tutorial 27 | HERC with Equal Weights (HERC2) | Modified HERC approach |
| Tutorial 29 | HRP with Constraints | Adding constraints to HRP |
| Tutorial 30 | Nested Clustered Optimization (NCO) | Implementation of NCO approach |
| Tutorial 44 | HERC with Constraints | Adding constraints to HERC |
| Tutorial 45 | NCO with Constraints | Adding constraints to NCO |

Sources: [docs/source/examples.rst:85-95](), [examples/Tutorial 44 - Hierarchical Equal Risk Contribution (HERC) Portfolio Optimization with Constraints.ipynb:1-310](), [examples/Tutorial 45 - Nested Clustered Optimization (NCO) Portfolio Optimization with Constraints.ipynb:1-310]()

### Graph Theory Constraints

Examples showcasing network analysis and graph-based constraints.

| Tutorial | Description | Key Features |
|----------|-------------|------------|
| Tutorial 28 | Hierarchical Clustering and Networks | Network visualization |
| Tutorial 46 | Mean Risk with Network and Dendrogram Constraints | Network-based constraints |

Sources: [docs/source/examples.rst:98-101]()

### Backtesting

Examples demonstrating how to backtest portfolio strategies.

| Tutorial | Description | Key Features |
|----------|-------------|------------|
| Tutorial 5 | Backtesting with Backtrader | Multi-asset algorithmic trading |
| Tutorial 18 | Backtesting with Vectorbt | Alternative backtesting approach |

Sources: [docs/source/examples.rst:103-107]()

### Excel and Reporting

Examples showing integration with Excel and reporting capabilities.

| Tutorial | Description | Key Features |
|----------|-------------|------------|
| Tutorial 13 | Riskfolio-Lib and Xlwings | Excel integration |
| Tutorial 16 | Reports in Jupyter and Excel | Creating portfolio reports |

Sources: [docs/source/examples.rst:109-112]()

## Learning Paths

Depending on your background and objectives, different learning paths can be followed:

```mermaid
flowchart TD
    start["Start Here"] --> basics["Basic Portfolio<br>Optimization"]
    basics --> advanced["Advanced<br>Techniques"]
    basics --> specialized["Specialized<br>Applications"]
    
    basics --> b1["Tutorial 1:<br>Classic Mean-Risk"]
    basics --> b2["Tutorial 6:<br>Custom Parameters"]
    basics --> b3["Tutorial 10:<br>Risk Parity"]
    
    advanced --> a1["Tutorial 24:<br>HRP"]
    advanced --> a2["Tutorial 25:<br>HERC"]
    advanced --> a3["Tutorial 30:<br>NCO"]
    advanced --> a4["Tutorial 12:<br>Worst Case<br>Optimization"]
    
    specialized --> s1["Tutorial 3:<br>Black Litterman"]
    specialized --> s2["Tutorial 4:<br>Fixed Income"]
    specialized --> s3["Tutorial 18:<br>Backtesting"]
    specialized --> s4["Tutorial 16:<br>Reporting"]
    
    constraints["Constraints<br>Track"] --> c1["Tutorial 7:<br>Index Tracking"]
    constraints --> c2["Tutorial 8:<br>Short & Leverage"]
    constraints --> c3["Tutorial 21:<br>Return/Risk<br>Constraints"]
    
    risk["Risk Measures<br>Track"] --> r1["Tutorial 15:<br>EVaR"]
    risk --> r2["Tutorial 19:<br>EDaR"]
    risk --> r3["Tutorial 38:<br>Kurtosis"]
    risk --> r4["Tutorial 40:<br>RLVaR"]
    
    start --> constraints
    start --> risk
```

Sources: [docs/source/examples.rst:27-112](), [examples/README.md:1-51]()

## Relationship Between Examples and Codebase Components

The following diagram illustrates how the example notebooks relate to the main components of the Riskfolio-Lib codebase:

```mermaid
flowchart TD
    subgraph "Portfolio Optimization Examples"
        meanrisk["Mean-Risk Examples<br>Tutorials 1, 6, 15, 19, 22, 38"]
        riskparity["Risk Parity Examples<br>Tutorials 10, 32, 33, 43, 47"]
        hierarchical["Hierarchical Examples<br>Tutorials 24, 25, 27, 29, 30, 44, 45"]
        factors["Risk Factor Examples<br>Tutorials 2, 9, 4, 11"]
        blacklitt["Black-Litterman Examples<br>Tutorials 3, 20"]
        constraints["Constraints Examples<br>Tutorials 7, 8, 21, 23, 26"]
        network["Network Examples<br>Tutorials 28, 46"]
        backtest["Backtesting Examples<br>Tutorials 5, 18"]
        reporting["Reporting Examples<br>Tutorials 13, 16"]
    end
    
    subgraph "Riskfolio-Lib Core"
        portfolio["Portfolio.py<br>Core Portfolio Class"]
        hcportfolio["HCPortfolio.py<br>Hierarchical Portfolio Class"]
        riskfunc["RiskFunctions.py<br>Risk Measures"]
        paramest["ParamsEstimation.py<br>Parameter Estimation"]
        constraints_mod["ConstraintsFunctions.py<br>Constraint Functions"]
        plot["PlotFunctions.py<br>Visualization"]
        reports["Reports.py<br>Reporting"]
    end
    
    meanrisk --> portfolio
    meanrisk --> riskfunc
    
    riskparity --> portfolio
    riskparity --> riskfunc
    
    hierarchical --> hcportfolio
    hierarchical --> portfolio
    
    factors --> paramest
    factors --> portfolio
    
    blacklitt --> paramest
    blacklitt --> portfolio
    
    constraints --> constraints_mod
    constraints --> portfolio
    
    network --> constraints_mod
    network --> hcportfolio
    
    backtest -.-> portfolio
    
    reporting --> reports
    reporting --> plot
    
    meanrisk --> plot
    riskparity --> plot
    hierarchical --> plot
    factors --> plot
    blacklitt --> plot
```

Sources: [docs/source/examples.rst:27-112](), [examples/README.md:1-51]()

## Tips for Working with Examples

1. **Data Sources**: Most examples use Yahoo Finance data through `yfinance` library. You can substitute your own data sources by modifying the data loading section.

2. **Risk Measures**: If you want to try different risk measures, most examples can be adapted by changing the `model` and `rm` parameters when initializing the portfolio.

3. **Constraints**: Constraints can be added to most optimization models by defining constraint functions and passing them to the `constraints` parameter during optimization.

4. **Visualization**: After running optimizations, you can generate additional visualizations using the `PlotFunctions` module.

5. **Customization**: The examples show typical use cases, but parameters can be adjusted to meet specific requirements.

## Advanced Example Applications

### Hierarchical Portfolio Optimization with Constraints

Tutorials 44 (HERC) and 45 (NCO) demonstrate how to implement hierarchical portfolio optimization techniques with constraints:

1. Data preparation and portfolio initialization
2. Setting up constraints (asset bounds, group constraints)
3. Running hierarchical clustering
4. Executing portfolio optimization with constraints
5. Analyzing and visualizing the results

These examples show the integration of multiple Riskfolio-Lib components: hierarchical clustering, optimization, constraints, and visualization.

Sources: [examples/Tutorial 44 - Hierarchical Equal Risk Contribution (HERC) Portfolio Optimization with Constraints.ipynb:1-310](), [examples/Tutorial 45 - Nested Clustered Optimization (NCO) Portfolio Optimization with Constraints.ipynb:1-310]()

### Risk Parity with Advanced Constraints

Tutorials 33 and 43 show how to implement risk parity portfolios with various constraints:

1. Risk budgeting approach for constrained risk parity
2. Risk constraints per asset classes
3. Risk factor contribution constraints

These examples demonstrate how to maintain risk parity principles while satisfying real-world portfolio constraints.

Sources: [docs/source/examples.rst:74-82]()

## Example Extension and Modification

The examples are designed to be modular and adaptable. To modify them for your needs:

1. **Data Sources**: Replace the data loading section with your own data source
2. **Asset Universe**: Change the list of assets to your investment universe
3. **Time Periods**: Adjust the date ranges to relevant periods
4. **Risk Parameters**: Modify the risk measures and parameters
5. **Constraints**: Add or remove constraints as needed
6. **Visualization**: Customize the visualization outputs

By understanding the structure of the examples, you can adapt them to solve specific portfolio optimization problems in your context.

---

# Page: Basic Portfolio Construction

# Basic Portfolio Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/examples.rst](docs/source/examples.rst)
- [examples/README.md](examples/README.md)
- [examples/Tutorial 38 - Mean Kurtosis Optimization.ipynb](examples/Tutorial 38 - Mean Kurtosis Optimization.ipynb)
- [examples/Tutorial 39 - Mean Semi Kurtosis Optimization.ipynb](examples/Tutorial 39 - Mean Semi Kurtosis Optimization.ipynb)

</details>



## Purpose and Scope

This document provides a comprehensive guide to building investment portfolios using Riskfolio-Lib. It covers the fundamental workflow for constructing optimized portfolios, from data preparation to optimization and analysis. This page focuses on the basic portfolio construction process, explaining how to use the core functionality of the library to create well-diversified portfolios based on various risk measures and optimization models.

For more advanced optimization techniques, see [Advanced Optimization Techniques](#7.2). For details on specific risk measures, refer to the [Risk Measures](#4) section.

## Portfolio Construction Workflow

The general workflow for portfolio construction in Riskfolio-Lib follows these key steps:

```mermaid
flowchart TD
    A["Asset Returns Data"] --> B["Create Portfolio Object"]
    B --> C["Set Parameters & Estimates"]
    C --> D["Choose Optimization Model"]
    D --> E["Run Optimization"]
    E --> F["Analyze Results"]
    F --> G["Visualize Portfolio"]
    
    classDef highlight fill:#f9f,stroke:#333,stroke-width:2px
    class B,D,E highlight
```

Sources:
- examples/Tutorial 39 - Mean Semi Kurtosis Optimization.ipynb
- examples/README.md
- docs/source/examples.rst

### 1. Data Preparation

The first step is to prepare your assets' returns data. Riskfolio-Lib works with returns rather than prices, typically in a pandas DataFrame with assets as columns and dates as the index.

```python
import numpy as np
import pandas as pd
import riskfolio as rp

# Load your returns data
# Either from a CSV file:
# returns = pd.read_csv('returns.csv', index_col=0, parse_dates=True)

# Or from an API (example using yfinance):
import yfinance as yf
assets = ['AAPL', 'MSFT', 'AMZN', 'BRK-B', 'JNJ']
returns = yf.download(assets, start='2018-01-01', end='2023-01-01')['Adj Close'].pct_change().dropna()
```

Sources:
- examples/Tutorial 39 - Mean Semi Kurtosis Optimization.ipynb:1-62

### 2. Creating the Portfolio Object

The core class in Riskfolio-Lib is the `Portfolio` class, which encapsulates all the functionality needed for portfolio optimization.

```python
# Create the Portfolio object with your returns data
port = rp.Portfolio(returns=returns)
```

The `Portfolio` class serves as the main interface for implementing different portfolio optimization methods.

Sources:
- examples/Tutorial 39 - Mean Semi Kurtosis Optimization.ipynb:432-436

### 3. Parameter Estimation

Before optimization, you need to estimate the parameters for your portfolio model:

```python
# Estimate inputs according to the selected method
port.assets_stats(method_mu='hist',    # Method to estimate expected returns
                  method_cov='hist',    # Method to estimate covariance matrix
                  d=0.94)               # Exponential decay factor for covariance
```

Common methods for expected returns estimation:
- `hist`: Historical mean of returns
- `ewma1`: Exponentially weighted mean of returns
- `ewma2`: Exponentially weighted mean with exponential decay

Common methods for covariance estimation:
- `hist`: Historical covariance matrix
- `ewma1`: Exponentially weighted covariance matrix
- `ewma2`: Exponentially weighted covariance with exponential decay
- `ledoit`: Ledoit and Wolf shrinkage estimator
- `oracle`: Oracle approximating shrinkage

Sources:
- examples/Tutorial 39 - Mean Semi Kurtosis Optimization.ipynb:437-450

### 4. Running the Optimization

The key step is to run the optimization process using the `optimization` method:

```python
# Set optimization parameters
model = 'Classic'       # Portfolio model (Classic, BL, FM)
rm = 'MV'               # Risk measure (MV, MAD, MSV, CVaR, etc.)
obj = 'Sharpe'          # Objective function (MinRisk, MaxRet, Utility, Sharpe)
hist = True             # Use historical scenarios for risk measures
rf = 0                  # Risk-free rate
l = 0                   # Risk aversion coefficient (only for 'Utility' objective)

# Run the optimization
weights = port.optimization(model=model, rm=rm, obj=obj, rf=rf, l=l, hist=hist)
```

Sources:
- examples/Tutorial 39 - Mean Semi Kurtosis Optimization.ipynb:452-464

## Portfolio Optimization Models

Riskfolio-Lib supports several portfolio optimization approaches, which can be categorized into four main groups:

```mermaid
flowchart LR
    A["Portfolio Optimization<br>Methods"] --> B["Mean-Risk<br>Models"]
    A --> C["Risk Parity<br>Models"]
    A --> D["Hierarchical<br>Models"]
    A --> E["Robust<br>Optimization"]
    
    B --> B1["Mean-Variance"]
    B --> B2["Mean-CVaR"]
    B --> B3["Mean-Kurtosis"]
    
    C --> C1["Vanilla Risk Parity"]
    C --> C2["Relaxed Risk Parity"]
    
    D --> D1["Hierarchical Risk Parity (HRP)"]
    D --> D2["Hierarchical Equal Risk Contribution (HERC)"]
    D --> D3["Nested Clustered Optimization (NCO)"]
    
    E --> E1["Worst-Case Optimization"]
    E --> E2["Black-Litterman Models"]
```

Sources:
- docs/source/examples.rst:29-48
- docs/source/examples.rst:74-82
- docs/source/examples.rst:86-94

### Mean-Risk Models

Mean-risk models balance expected returns against various risk measures. These are implemented through the `optimization` method in the `Portfolio` class:

```python
# Example of Mean-Variance optimization
weights = port.optimization(model='Classic', rm='MV', obj='Sharpe')

# Example of Mean-CVaR optimization
weights = port.optimization(model='Classic', rm='CVaR', obj='Sharpe')
```

Sources:
- docs/source/examples.rst:31-49

### Risk Parity Models

Risk Parity focuses on allocating risk rather than capital. It aims to equalize risk contribution from different assets:

```python
# Vanilla Risk Parity optimization
weights = port.rp_optimization(model='Classic', rm='MV', rf=0, b=None)
```

Sources:
- docs/source/examples.rst:76-82

### Hierarchical Portfolio Models

Hierarchical methods use clustering techniques to build portfolios:

```python
# Import hierarchical portfolio classes
import riskfolio as rp

# Hierarchical Risk Parity
port_hrp = rp.HCPortfolio(returns=returns)
weights_hrp = port_hrp.optimization(model='HRP', linkage='single')

# Hierarchical Equal Risk Contribution
port_herc = rp.HCPortfolio(returns=returns)
weights_herc = port_herc.optimization(model='HERC', linkage='single', risk_measure='MV')

# Nested Clustered Optimization
port_nco = rp.HCPortfolio(returns=returns)
weights_nco = port_nco.optimization(model='NCO', linkage='single', risk_measure='MV', obj='MinRisk')
```

Sources:
- docs/source/examples.rst:87-94

## Risk Measures

Riskfolio-Lib provides an extensive set of risk measures that can be used as criteria for portfolio optimization:

```mermaid
flowchart TD
    A["Risk Measures in Riskfolio-Lib"] --> B["Dispersion Measures"]
    A --> C["Downside Measures"]
    A --> D["Drawdown Measures"]
    
    B --> B1["Standard Deviation (MV)"]
    B --> B2["Mean Absolute Deviation (MAD)"]
    B --> B3["Gini Mean Difference (GMD)"]
    
    C --> C1["Value at Risk (VaR)"]
    C --> C2["Conditional VaR (CVaR)"]
    C --> C3["Entropic VaR (EVaR)"]
    C --> C4["Relativistic VaR (RLVaR)"]
    
    D --> D1["Maximum Drawdown (MDD)"]
    D --> D2["Conditional Drawdown at Risk (CDaR)"]
    D --> D3["Entropic Drawdown at Risk (EDaR)"]
    D --> D4["Relativistic Drawdown at Risk (RLDaR)"]
```

When selecting a risk measure for optimization, specify it using the `rm` parameter:

```python
# Mean-Variance optimization
weights_mv = port.optimization(model='Classic', rm='MV', obj='Sharpe')

# Mean-CVaR optimization
weights_cvar = port.optimization(model='Classic', rm='CVaR', obj='Sharpe')

# Mean-CDaR optimization
weights_cdar = port.optimization(model='Classic', rm='CDaR', obj='Sharpe')
```

Sources:
- docs/source/examples.rst:31-49

## Constraints in Portfolio Optimization

Riskfolio-Lib allows you to set various constraints on the portfolio optimization process:

### Budget Constraint

By default, all portfolio optimization methods apply a budget constraint (sum of weights equals 1):

```python
# Budget constraint (default)
weights = port.optimization(model='Classic', rm='MV', obj='Sharpe')
```

### Bounds Constraints

You can set lower and upper bounds for asset weights:

```python
# Set bounds constraints (example: long-only portfolio)
lb = 0  # Lower bound
ub = 1  # Upper bound
weights = port.optimization(model='Classic', rm='MV', obj='Sharpe', lb=lb, ub=ub)
```

### Additional Constraints

For more complex constraints, such as group constraints or constraints on risk contribution, refer to the [Constraints Functions](#5.2) section.

Sources:
- docs/source/examples.rst:52-57

## Example Workflow

Let's put everything together with an example of a basic portfolio construction workflow:

```python
import numpy as np
import pandas as pd
import riskfolio as rp
import yfinance as yf

# 1. Prepare data
assets = ['AAPL', 'MSFT', 'AMZN', 'BRK-B', 'JNJ', 'JPM', 'V', 'PG', 'UNH', 'HD']
returns = yf.download(assets, start='2018-01-01', end='2023-01-01')['Adj Close'].pct_change().dropna()

# 2. Create Portfolio object
port = rp.Portfolio(returns=returns)

# 3. Estimate input parameters
port.assets_stats(method_mu='hist', method_cov='hist')

# 4. Run optimization
weights = port.optimization(model='Classic', rm='MV', obj='Sharpe', rf=0, hist=True)

# 5. Display results
print(weights.T)

# 6. Calculate portfolio metrics
returns_port = port.portfolio_return(weights=weights, returns_type='annualized')
risk_port = port.portfolio_risk(weights=weights, risk_measure='MV', returns_type='annualized')
sharpe_port = port.portfolio_performance(weights=weights, risk_measure='MV', returns_type='annualized')[2]

# 7. Visualize results (if desired)
import matplotlib.pyplot as plt
ax = rp.plot_pie(weights=weights, title='Portfolio Weights', others=0.05, nrow=25, cmap='tab20')
plt.show()
```

Sources:
- examples/Tutorial 39 - Mean Semi Kurtosis Optimization.ipynb

## Code to Concept Mapping

The following diagram illustrates how key concepts in portfolio theory map to code entities in Riskfolio-Lib:

```mermaid
flowchart LR
    subgraph "Input Data"
        A["Asset Returns<br>pandas.DataFrame"]
    end
    
    subgraph "Core Classes"
        B["rp.Portfolio<br>Main optimization class"]
        C["rp.HCPortfolio<br>Hierarchical methods"]
    end
    
    subgraph "Optimization Methods"
        D["port.optimization()<br>Mean-Risk methods"]
        E["port.rp_optimization()<br>Risk Parity methods"]
        F["port_hrp.optimization()<br>Hierarchical methods"]
    end
    
    subgraph "Risk Measures"
        G["RiskFunctions.py<br>Risk measure implementations"]
        H["rm='MV'<br>Mean Variance"]
        I["rm='CVaR'<br>Conditional Value at Risk"]
        J["rm='CDaR'<br>Conditional Drawdown at Risk"]
    end
    
    subgraph "Visualization"
        K["rp.PlotFunctions<br>Visualization tools"]
        L["rp.plot_pie()<br>Pie chart of weights"]
        M["rp.plot_frontier()<br>Efficient frontier"]
        N["rp.plot_risk_con()<br>Risk contributions"]
    end
    
    A --> B
    A --> C
    B --> D
    B --> E
    C --> F
    D --> G
    E --> G
    F --> G
    G --> H
    G --> I
    G --> J
    B --> K
    K --> L
    K --> M
    K --> N
```

Sources:
- examples/Tutorial 39 - Mean Semi Kurtosis Optimization.ipynb
- docs/source/examples.rst

## Common Workflow Patterns

Different portfolio construction approaches require slightly different workflows. Here are the key patterns:

### 1. Mean-Risk Portfolio Construction

```python
# Create and set up portfolio
port = rp.Portfolio(returns)
port.assets_stats(method_mu='hist', method_cov='hist')

# Optimize (example: Mean-Variance with Sharpe ratio objective)
weights = port.optimization(model='Classic', rm='MV', obj='Sharpe', rf=0)
```

### 2. Risk Parity Portfolio Construction

```python
# Create and set up portfolio
port = rp.Portfolio(returns)
port.assets_stats(method_mu='hist', method_cov='hist')

# Optimize with risk parity approach
weights = port.rp_optimization(model='Classic', rm='MV', rf=0)
```

### 3. Hierarchical Portfolio Construction

```python
# Create hierarchical portfolio
port_hrp = rp.HCPortfolio(returns)

# HRP optimization
weights_hrp = port_hrp.optimization(model='HRP', linkage='single')

# HERC optimization
weights_herc = port_hrp.optimization(model='HERC', linkage='single', risk_measure='MV')

# NCO optimization
weights_nco = port_hrp.optimization(model='NCO', linkage='single', risk_measure='MV', obj='MinRisk')
```

Sources:
- docs/source/examples.rst:31-94

## Summary

Basic portfolio construction in Riskfolio-Lib follows a straightforward workflow:

1. Prepare your returns data
2. Create a Portfolio object
3. Estimate input parameters
4. Choose an optimization model and risk measure
5. Run the optimization
6. Analyze and visualize the results

Riskfolio-Lib provides a wide range of optimization methods (Mean-Risk, Risk Parity, Hierarchical) and risk measures (Dispersion, Downside, Drawdown) that can be combined to create portfolios suited to different investment objectives and constraints.

For more advanced portfolio construction techniques and specialized optimization approaches, refer to the other sections of this documentation.

---

# Page: Advanced Optimization Techniques

# Advanced Optimization Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/examples.rst](docs/source/examples.rst)
- [examples/README.md](examples/README.md)
- [examples/Tutorial 25 - Hierarchical Equal Risk Contribution (HERC) Portfolio Optimization.ipynb](examples/Tutorial 25 - Hierarchical Equal Risk Contribution (HERC) Portfolio Optimization.ipynb)
- [examples/Tutorial 27 - HERC with Equal Weights within Clusters (HERC2).ipynb](examples/Tutorial 27 - HERC with Equal Weights within Clusters (HERC2).ipynb)
- [examples/Tutorial 30 - Nested Clustered Optimization (NCO).ipynb](examples/Tutorial 30 - Nested Clustered Optimization (NCO).ipynb)
- [examples/Tutorial 31 - Hierarchical Portfolios with Custom Covariance.ipynb](examples/Tutorial 31 - Hierarchical Portfolios with Custom Covariance.ipynb)
- [examples/Tutorial 44 - Hierarchical Equal Risk Contribution (HERC) Portfolio Optimization with Constraints.ipynb](examples/Tutorial 44 - Hierarchical Equal Risk Contribution (HERC) Portfolio Optimization with Constraints.ipynb)
- [examples/Tutorial 45 - Nested Clustered Optimization (NCO) Portfolio Optimization with Constraints.ipynb](examples/Tutorial 45 - Nested Clustered Optimization (NCO) Portfolio Optimization with Constraints.ipynb)

</details>



This page covers the advanced portfolio optimization methods implemented in Riskfolio-Lib beyond traditional mean-variance optimization. These techniques offer sophisticated approaches to portfolio construction that can provide more robust, diversified, and stable allocations under various market conditions. 

For information about basic portfolio construction and classical optimization approaches, see [Basic Portfolio Construction](#7.1).

## Hierarchical Portfolio Optimization Methods

Hierarchical methods represent a significant advancement in portfolio construction by incorporating asset relationships through clustering techniques. These methods can provide more diversified and stable portfolios than traditional optimization approaches.

### Overview of Hierarchical Methods

Riskfolio-Lib implements three main hierarchical optimization techniques:

1. **Hierarchical Risk Parity (HRP)** - Uses hierarchical clustering to allocate weights based on risk parity principles
2. **Hierarchical Equal Risk Contribution (HERC)** - Extends HRP by allocating risk equally within and across clusters
3. **Nested Clustered Optimization (NCO)** - Combines hierarchical clustering with traditional optimization methods

```mermaid
flowchart LR
    subgraph "Hierarchical Methods"
        HRP["Hierarchical Risk Parity (HRP)"]
        HERC["Hierarchical Equal Risk Contribution (HERC)"]
        HERC2["HERC with Equal Weights (HERC2)"]
        NCO["Nested Clustered Optimization (NCO)"]
    end
    
    Data["Asset Returns Data"] --> Clustering["Hierarchical Clustering"]
    Clustering --> HRP
    Clustering --> HERC
    Clustering --> HERC2
    Clustering --> NCO
    
    subgraph "Implementation"
        HCPortfolio["HCPortfolio Class"]
    end
    
    HRP --> HCPortfolio
    HERC --> HCPortfolio
    HERC2 --> HCPortfolio
    NCO --> HCPortfolio
    
    HCPortfolio --> Results["Portfolio Weights"]
```

Sources: `examples/Tutorial 25 - Hierarchical Equal Risk Contribution (HERC) Portfolio Optimization.ipynb`, `examples/Tutorial 27 - HERC with Equal Weights within Clusters (HERC2).ipynb`, `examples/Tutorial 30 - Nested Clustered Optimization (NCO).ipynb`

### Hierarchical Equal Risk Contribution (HERC)

HERC is an extension of HRP that allocates risk equally within and across clusters. The method first performs hierarchical clustering on assets, then allocates weights to ensure equal risk contribution at different hierarchical levels.

The implementation follows these steps:
1. Hierarchical clustering of assets based on correlation/distance metrics
2. Recursive bisection of the hierarchical tree
3. Risk allocation within each cluster following equal risk contribution principles
4. Final weight calculation based on the risk allocation

```mermaid
flowchart TD
    Returns["Asset Returns"] --> Corr["Correlation Matrix"]
    Corr --> Distance["Distance Matrix"]
    Distance --> Clustering["Hierarchical Clustering"]
    Clustering --> Dendrogram["Cluster Dendrogram"]
    Dendrogram --> Allocation["Risk Allocation"]
    Allocation --> Weights["Portfolio Weights"]
    
    subgraph "Implementation"
        direction LR
        HCPort["HCPortfolio.optimization"] --> HERCMethod["optimize_method='HERC'"]
        HERCMethod --> RiskMeasure["risk measure (e.g. 'MV', 'CVaR')"]
        HERCMethod --> LinkageMethod["linkage='single'/'ward'"]
    end
```

Sources: `examples/Tutorial 25 - Hierarchical Equal Risk Contribution (HERC) Portfolio Optimization.ipynb`, `examples/Tutorial 44 - Hierarchical Equal Risk Contribution (HERC) Portfolio Optimization with Constraints.ipynb`

### HERC with Equal Weights (HERC2)

HERC2 is a variant of HERC that assigns equal weights to assets within the same cluster while maintaining the equal risk contribution principle across clusters. This can be useful for simplifying implementation and reducing turnover.

```mermaid
flowchart LR
    subgraph "HERC"
        HERC1["Risk Parity within clusters"]
    end
    
    subgraph "HERC2"
        HERC2["Equal weights within clusters"]
    end
    
    Clustering["Hierarchical Clustering"] --> HERC
    Clustering --> HERC2
    
    HERC1 --> Risk1["Equal risk contribution across different levels"]
    HERC2 --> Risk2["Equal weights within same cluster, equal risk across clusters"]
```

Sources: `examples/Tutorial 27 - HERC with Equal Weights within Clusters (HERC2).ipynb`

### Nested Clustered Optimization (NCO)

NCO combines hierarchical clustering with traditional optimization methods. It first clusters assets, then applies a conventional optimization method (like mean-variance) within each cluster, and finally allocates across clusters.

The method provides flexibility by allowing different optimization techniques at different hierarchical levels:

```mermaid
flowchart TD
    Returns["Asset Returns"] --> Clustering["Hierarchical Clustering"]
    Clustering --> Clusters["Asset Clusters"]
    
    Clusters --> IntraOpt["Within-Cluster Optimization"]
    IntraOpt --> IntraWeights["Intra-Cluster Weights"]
    
    Clusters --> InterOpt["Across-Cluster Optimization"]
    InterOpt --> InterWeights["Inter-Cluster Weights"]
    
    IntraWeights --> FinalWeights["Final Portfolio Weights"]
    InterWeights --> FinalWeights
    
    subgraph "Optimization Options"
        direction LR
        MV["Mean-Variance"]
        MinVar["Minimum Variance"]
        MaxRet["Maximum Return"]
        RP["Risk Parity"]
        Equal["Equal Weights"]
    end
    
    IntraOpt --> Optimization Options
    InterOpt --> Optimization Options
```

Sources: `examples/Tutorial 30 - Nested Clustered Optimization (NCO).ipynb`, `examples/Tutorial 45 - Nested Clustered Optimization (NCO) Portfolio Optimization with Constraints.ipynb`

### Adding Constraints to Hierarchical Methods

Riskfolio-Lib allows adding various constraints to hierarchical optimization methods:

1. **Budget constraints** - Sum of weights equals a target value
2. **Bounds constraints** - Asset weights within specified ranges
3. **Group constraints** - Restrictions on asset groups
4. **Linear constraints** - General linear equality/inequality constraints

```mermaid
flowchart LR
    subgraph "Constraints"
        Budget["Budget Constraints"]
        Bounds["Bounds Constraints"]
        Group["Group Constraints"]
        Linear["Linear Constraints"]
    end
    
    subgraph "Hierarchical Methods"
        HRP["Hierarchical Risk Parity"]
        HERC["Hierarchical Equal Risk Contribution"]
        NCO["Nested Clustered Optimization"]
    end
    
    Constraints --> HRP
    Constraints --> HERC
    Constraints --> NCO
    
    HRP --> PortfolioWeights["Constrained Portfolio Weights"]
    HERC --> PortfolioWeights
    NCO --> PortfolioWeights
```

Sources: `examples/Tutorial 44 - Hierarchical Equal Risk Contribution (HERC) Portfolio Optimization with Constraints.ipynb`, `examples/Tutorial 45 - Nested Clustered Optimization (NCO) Portfolio Optimization with Constraints.ipynb`

## Advanced Risk Measures

Riskfolio-Lib supports numerous advanced risk measures that go beyond traditional variance:

### Types of Risk Measures

```mermaid
flowchart TD
    subgraph "Dispersion Measures"
        Variance["Standard Deviation"]
        MAD["Mean Absolute Deviation"]
        GMD["Gini Mean Difference"]
        MSV["Semi Variance"]
        Kurtosis["Kurtosis"]
        SemiKurtosis["Semi Kurtosis"]
    end
    
    subgraph "Downside Risk Measures"
        CVaR["Conditional Value at Risk"]
        EVaR["Entropic Value at Risk"]
        EVRG["Entropic Value at Risk Range"]
        RLVaR["Relativistic Value at Risk"]
        RVRG["Relativistic Value at Risk Range"]
        TailGini["Tail Gini"]
    end
    
    subgraph "Drawdown Risk Measures"
        MDD["Maximum Drawdown"]
        ADD["Average Drawdown"]
        CDaR["Conditional Drawdown at Risk"]
        EDaR["Entropic Drawdown at Risk"]
        RLDaR["Relativistic Drawdown at Risk"]
        Ulcer["Ulcer Index"]
    end
    
    RiskMeasures["Risk Measures"] --> Dispersion Measures
    RiskMeasures --> Downside Risk Measures
    RiskMeasures --> Drawdown Risk Measures
```

These risk measures can be used with various optimization methods:

1. **Mean-risk optimization**: Optimizes the trade-off between expected return and risk
2. **Risk parity**: Allocates equal risk contribution to each asset
3. **Minimum risk**: Minimizes the portfolio risk

Sources: `docs/source/examples.rst`

### Entropic Risk Measures

Entropic risk measures (EVaR and EDaR) provide an alternative to traditional risk measures with favorable mathematical properties:

```mermaid
flowchart LR
    subgraph "Entropic Risk Measures"
        EVaR["Entropic Value at Risk (EVaR)"]
        EDaR["Entropic Drawdown at Risk (EDaR)"]
        EVRG["Entropic Value at Risk Range (EVRG)"]
    end
    
    subgraph "Optimization Methods"
        MeanRisk["Mean-Risk Optimization"]
        RiskParity["Risk Parity"]
    end
    
    Entropic Risk Measures --> Optimization Methods
    Optimization Methods --> Portfolio["Optimized Portfolio"]
```

Sources: `docs/source/examples.rst`

### Relativistic Risk Measures

Relativistic risk measures (RLVaR and RLDaR) are another family of advanced risk measures:

```mermaid
flowchart LR
    subgraph "Relativistic Risk Measures"
        RLVaR["Relativistic Value at Risk (RLVaR)"]
        RLDaR["Relativistic Drawdown at Risk (RLDaR)"]
        RVRG["Relativistic Value at Risk Range (RVRG)"]
    end
    
    subgraph "Optimization Methods"
        MeanRisk["Mean-Risk Optimization"]
        RiskParity["Risk Parity"]
    end
    
    Relativistic Risk Measures --> Optimization Methods
    Optimization Methods --> Portfolio["Optimized Portfolio"]
```

Sources: `docs/source/examples.rst`

## Robust Optimization Techniques

Robust optimization techniques address the uncertainty in parameter estimation and provide solutions that perform well under various scenarios.

### Worst-Case Mean-Variance Optimization

Worst-case optimization considers the worst-case scenario for uncertain parameters within a defined uncertainty set:

```mermaid
flowchart LR
    subgraph "Uncertainty Sets"
        Box["Box Uncertainty Set"]
        Elliptical["Elliptical Uncertainty Set"]
    end
    
    subgraph "Parameters with Uncertainty"
        Expected["Expected Returns"]
        Covariance["Covariance Matrix"]
    end
    
    Parameters with Uncertainty --> Uncertainty Sets
    Uncertainty Sets --> WCOptimization["Worst-Case Optimization"]
    WCOptimization --> Portfolio["Robust Portfolio"]
```

Sources: `docs/source/examples.rst`

### Ordered Weighted Averaging (OWA)

OWA is a parametric family of risk measures that includes several well-known risk measures:

```mermaid
flowchart TD
    OWA["Ordered Weighted Averaging"] --> Weights["OWA Weights Assignment"]
    Weights --> Optimization["OWA Portfolio Optimization"]
    
    subgraph "Special Cases"
        Maximum["Maximum Loss"]
        Minimum["Minimum Loss"]
        Mean["Mean Loss"]
        CVaR["Conditional Value at Risk"]
        Median["Median Loss"]
        Gini["Tail Gini Measure"]
    end
    
    OWA --> Special Cases
```

Sources: `docs/source/examples.rst`

### Higher L-Moments OWA

An extension of OWA using higher-order L-moments for more detailed distribution characterization:

```mermaid
flowchart LR
    Returns["Asset Returns"] --> LMoments["L-Moments Calculation"]
    LMoments --> OWA["Higher L-Moments OWA"]
    OWA --> Optimization["Portfolio Optimization"]
    Optimization --> Weights["Portfolio Weights"]
```

Sources: `docs/source/examples.rst`

## Graph Theory and Network Constraints

Riskfolio-Lib allows incorporating network and dendrogram relationships as constraints in portfolio optimization.

### Network and Dendrogram Constraints

These constraints ensure that assets that are closely related in the network or dendrogram receive similar weights:

```mermaid
flowchart TD
    Returns["Asset Returns"] --> Correlation["Correlation Matrix"]
    Correlation --> Network["Asset Network"]
    Correlation --> Clustering["Hierarchical Clustering"]
    Clustering --> Dendrogram["Dendrogram"]
    
    Network --> NetworkConstraints["Network Constraints"]
    Dendrogram --> DendrogramConstraints["Dendrogram Constraints"]
    
    NetworkConstraints --> Optimization["Portfolio Optimization"]
    DendrogramConstraints --> Optimization
    
    Optimization --> Weights["Portfolio Weights"]
```

Sources: `docs/source/examples.rst`

## Implementation Considerations

### Code Structure for Advanced Optimization

The advanced optimization techniques in Riskfolio-Lib are primarily implemented through two main classes:

```mermaid
classDiagram
    class Portfolio {
        +optimization(model, rm, obj, rf, l, hist)
        +riskParity(model, rm, rf, b, hist)
        +riskBudgeting(model, rm, rf, b, hist)
    }
    
    class HCPortfolio {
        +optimization(model, linkage, rm, rf, hist)
        +riskParity(model, linkage, rm, rf, hist)
        +HERC(model, linkage, rm, rf, hist)
        +HERC2(model, linkage, rm, rf, hist)
        +NCO(model, linkage, rm, obj, rf, l, hist)
    }
    
    Portfolio <|-- HCPortfolio
    
    note for HCPortfolio "Hierarchical methods implementation"
```

### Typical Usage Pattern

A typical workflow for using advanced optimization techniques follows this pattern:

```mermaid
flowchart LR
    Data["Load Asset Returns"] --> PreProcess["Preprocess Data"]
    PreProcess --> Portfolio["Create Portfolio Object"]
    Portfolio --> Parameters["Set Parameters"]
    Parameters --> Method["Choose Optimization Method"]
    Method --> Optimize["Run Optimization"]
    Optimize --> Weights["Get Portfolio Weights"]
    Weights --> Analysis["Performance Analysis"]
```

### Performance Considerations

Advanced optimization techniques have different computational requirements:

1. **HRP and HERC** - Faster but less customizable
2. **NCO** - More flexible but computationally more intensive
3. **Robust optimization** - Most computationally demanding

For large portfolios (>100 assets), consider:
- Using faster linkage methods ('single' instead of 'ward')
- Simplifying constraints when possible
- Using HERC2 instead of HERC for reduced complexity

Sources: `examples/Tutorial 25 - Hierarchical Equal Risk Contribution (HERC) Portfolio Optimization.ipynb`, `examples/Tutorial 27 - HERC with Equal Weights within Clusters (HERC2).ipynb`, `examples/Tutorial 30 - Nested Clustered Optimization (NCO).ipynb`, `examples/Tutorial 44 - Hierarchical Equal Risk Contribution (HERC) Portfolio Optimization with Constraints.ipynb`, `examples/Tutorial 45 - Nested Clustered Optimization (NCO) Portfolio Optimization with Constraints.ipynb`

## Comparison of Advanced Optimization Methods

This table summarizes the key characteristics of the advanced optimization methods:

| Method | Clustering-Based | Risk Allocation | Optimization Objective | Constraints Support | Computational Complexity |
|--------|------------------|-----------------|------------------------|---------------------|--------------------------|
| HRP | Yes | Risk parity | None | Limited | Low |
| HERC | Yes | Equal risk contribution | None | Yes | Medium |
| HERC2 | Yes | Equal weights within clusters | None | Yes | Medium |
| NCO | Yes | Custom | Custom | Yes | High |
| Worst-Case | No | N/A | Robust mean-variance | Yes | High |
| OWA | No | N/A | Advanced risk measures | Yes | High |

Sources: `examples/Tutorial 25 - Hierarchical Equal Risk Contribution (HERC) Portfolio Optimization.ipynb`, `examples/Tutorial 27 - HERC with Equal Weights within Clusters (HERC2).ipynb`, `examples/Tutorial 30 - Nested Clustered Optimization (NCO).ipynb`, `examples/Tutorial 44 - Hierarchical Equal Risk Contribution (HERC) Portfolio Optimization with Constraints.ipynb`, `examples/Tutorial 45 - Nested Clustered Optimization (NCO) Portfolio Optimization with Constraints.ipynb`, `docs/source/examples.rst`

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [LICENSE-XL.txt](LICENSE-XL.txt)
- [_config.yml](_config.yml)
- [continuous_integration/install_dependencies.sh](continuous_integration/install_dependencies.sh)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/Makefile](docs/source/Makefile)
- [docs/source/conf.py](docs/source/conf.py)
- [pyproject.toml](pyproject.toml)
- [riskfolio/src/GerberStatistic.py](riskfolio/src/GerberStatistic.py)
- [setup.py](setup.py)

</details>



This document outlines the processes and tools for developers who want to contribute to Riskfolio-Lib, a Python library for portfolio optimization and quantitative strategic asset allocation. It covers the development environment setup, build system, continuous integration pipeline, documentation system, and contribution guidelines. For information about the library's features and usage, see [Overview](#1).

## Table of Contents

1. [Development Environment Setup](#development-environment-setup)
2. [Build System](#build-system)
3. [Continuous Integration and Deployment](#continuous-integration-and-deployment)
4. [Documentation System](#documentation-system)
5. [Contributing Guidelines](#contributing-guidelines)

## Development Environment Setup

### Python Compatibility

Riskfolio-Lib supports Python 3.9 and newer versions. The library is regularly tested on Python 3.9, 3.10, 3.11, 3.12, and 3.13.

### Dependencies

To set up a development environment, you'll need to install the following dependencies:

```bash
# Core dependencies
pip install numpy>=1.24.0 scipy>=1.10.0 pandas>=2.0.0 matplotlib>=3.8.0
pip install clarabel>=0.6.0 cvxpy>=1.5.2
pip install scikit-learn>=1.3.0 statsmodels>=0.13.5 arch>=7.0
pip install xlsxwriter>=3.1.2 networkx>=3.0 astropy>=5.1 pybind11>=2.10.1

# Development dependencies
pip install pytest pytest-cov hypothesis
```

For building documentation locally, additional dependencies are required:

```bash
pip install -r docs/requirements.txt
```

Sources: [setup.py:41-55](), [docs/requirements.txt:1-26](), [continuous_integration/install_dependencies.sh:12-21]()

### Development Workflow

```mermaid
flowchart TD
    subgraph "Developer Workflow"
        A["Fork Repository"] --> B["Clone Repository"]
        B --> C["Setup Environment"]
        C --> D["Create Branch"]
        D --> E["Implement Changes"]
        E --> F["Run Tests"]
        F --> G{Tests Pass?}
        G -->|No| E
        G -->|Yes| H["Create Pull Request"]
        H --> I["CI Runs Tests"]
        I --> J{CI Passes?}
        J -->|No| E
        J -->|Yes| K["Review Process"]
        K --> L{Approved?}
        L -->|No| E
        L -->|Yes| M["Merge to Master"]
    end
```

Sources: [.github/workflows/build.yml:1-17]()

## Build System

Riskfolio-Lib uses a hybrid Python/C++ build system leveraging pybind11 for performance-critical operations. The build process compiles C++ extensions and creates Python packages.

### Package Structure

```mermaid
graph TD
    subgraph "Riskfolio-Lib Package Structure"
        A["riskfolio/"] --> B["riskfolio/src/"]
        A --> C["riskfolio/external/"]
        B --> D["Core Python Modules<br>Portfolio.py, HCPortfolio.py, etc."]
        C --> E["C++ Extensions<br>cpp_functions_bindings.cpp"]
    end
```

Sources: [setup.py:57-61](), [setup.py:101-115]()

### Building from Source

The package can be built from source using setuptools:

```bash
# Clone the repository
git clone https://github.com/dcajasn/Riskfolio-Lib.git
cd Riskfolio-Lib

# Install in development mode
pip install -e .
```

The build system automatically compiles the C++ extensions during installation. The `setup.py` file handles the compilation process, using Eigen and Spectra C++ libraries for performance optimization.

Sources: [setup.py:80-141](), [pyproject.toml:18-25]()

## Continuous Integration and Deployment

Riskfolio-Lib uses GitHub Actions for continuous integration and deployment, ensuring code quality and compatibility across multiple platforms and Python versions.

### CI/CD Pipeline

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline"
        A["Pull Request/Push"] --> B["GitHub Actions Workflow"]
        B --> C["Build & Test Matrix"]
        C --> D["Ubuntu 20.04"]
        C --> E["macOS 13"]
        C --> F["Windows 2022"]
        D & E & F --> G["Python 3.9"]
        D & E & F --> H["Python 3.10"]
        D & E & F --> I["Python 3.11"]
        D & E & F --> J["Python 3.12"]
        D & E & F --> K["Python 3.13"]
        G & H & I & J & K --> L["Build Wheels"]
        L --> M{Is Tagged Release?}
        M -->|No| N["Store Artifacts"]
        M -->|Yes| O["Deploy to PyPI"]
    end
```

Sources: [.github/workflows/build.yml:28-38](), [.github/workflows/build.yml:72-141]()

### Testing Across Platforms

The CI system tests the codebase on three major operating systems (Linux, macOS, Windows) and five Python versions (3.9-3.13). This comprehensive testing ensures that the library works consistently across different environments.

For each platform and Python version combination, the CI process:
1. Sets up the environment
2. Installs dependencies
3. Builds the package
4. Creates distribution packages (wheels)
5. For tagged releases, automatically publishes to PyPI

Sources: [.github/workflows/build.yml:28-68](), [continuous_integration/install_dependencies.sh:1-64]()

## Documentation System

Riskfolio-Lib uses Sphinx to generate its documentation, which is hosted on ReadTheDocs.

### Documentation Structure

```mermaid
graph TD
    subgraph "Documentation System"
        A["docs/source/"] --> B["conf.py<br>Sphinx Configuration"]
        A --> C["RST Files<br>Documentation Content"]
        A --> D["API Reference<br>Auto-generated"]
        B & C & D --> E["Sphinx Build Process"]
        E --> F["HTML Documentation"]
        E --> G["PDF Documentation"]
        F & G --> H["ReadTheDocs Hosting"]
    end
```

Sources: [docs/source/conf.py:1-57](), [.readthedocs.yaml:1-22](), [docs/source/Makefile:1-194]()

### Building Documentation Locally

To build the documentation locally:

```bash
# Navigate to the docs directory
cd docs/source

# Build HTML documentation
make html

# The built documentation will be in ../build/sphinx/html/
```

The documentation system uses several Sphinx extensions to enhance the output, including:
- `sphinx.ext.autodoc` and `sphinx.ext.autosummary` for API documentation
- `sphinx.ext.mathjax` for mathematical equations
- `sphinx.ext.napoleon` for Google-style docstrings
- `sphinxcontrib.bibtex` for bibliography and citations

Sources: [docs/source/conf.py:39-57](), [docs/source/Makefile:62-66]()

### ReadTheDocs Integration

The documentation is automatically built and published to ReadTheDocs when changes are pushed to the repository. The configuration is controlled by the `.readthedocs.yaml` file.

Sources: [.readthedocs.yaml:1-22](), [docs/source/conf.py:95-114]()

## Contributing Guidelines

### Code Style and Standards

Riskfolio-Lib uses the following tools for code quality:
- `ruff` for linting and code formatting

Python code should follow standard Python conventions with the specific configurations defined in `pyproject.toml`.

Sources: [pyproject.toml:1-16]()

### Pull Request Process

1. Fork the repository and create a branch for your feature or bugfix
2. Implement your changes, ensuring all tests pass
3. Add new tests for any new functionality
4. Create a pull request to the `master` branch
5. Wait for the CI process to complete and for maintainers to review your changes

All pull requests undergo automated testing on multiple platforms and Python versions through the GitHub Actions workflow.

Sources: [.github/workflows/build.yml:4-16]()

### Versioning

Riskfolio-Lib follows a semantic versioning approach (MAJOR.MINOR.MICRO):

```python
MAJOR = 7
MINOR = 0
MICRO = 0
VERSION = '%d.%d.%d' % (MAJOR, MINOR, MICRO)
```

When contributing, be aware of the impact your changes might have on version increments:
- MAJOR: Incompatible API changes
- MINOR: Added functionality in a backward-compatible manner
- MICRO: Backward-compatible bug fixes

Sources: [setup.py:9-12]()

### C++ Extensions

When contributing to C++ extensions:

1. Understand the binding mechanism using pybind11
2. Ensure your code is optimized and works across platforms
3. Test on all supported operating systems if possible

The C++ code uses the Eigen library for linear algebra and the Spectra library for eigenvalue computations.

Sources: [setup.py:95-115]()

## Community and Support

For questions and support:
- Open an issue on GitHub: https://github.com/dcajasn/Riskfolio-Lib/issues
- Refer to the documentation: https://riskfolio-lib.readthedocs.io/

For more detailed information about the build system, documentation system, and testing framework, refer to the specific Wiki sections [Build System](#8.1), [Documentation System](#8.2), and [Testing and Quality Assurance](#8.3).

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [LICENSE-XL.txt](LICENSE-XL.txt)
- [continuous_integration/install_dependencies.sh](continuous_integration/install_dependencies.sh)
- [docs/source/conf.py](docs/source/conf.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This document describes the build system used in Riskfolio-Lib, covering the package configuration, version management, C++ extension compilation, and continuous integration/continuous deployment (CI/CD) pipeline. For information about the documentation system, see [Documentation System](#8.2). For testing procedures, see [Testing and Quality Assurance](#8.3).

## Overview

Riskfolio-Lib uses a Python-based build system centered around `setup.py` with C++ extensions for performance-critical operations. The project employs GitHub Actions for CI/CD, supporting multiple operating systems and Python versions.

```mermaid
graph TD
    subgraph "Build System Components"
        Setup["setup.py<br>Main Build Script"] --> Version["Version Management"]
        Setup --> CppExt["C++ Extensions"]
        Setup --> PyPI["PyPI Packaging"]
        
        CI["GitHub Actions CI/CD"] --> Build["Building"]
        CI --> Test["Testing"]
        CI --> Deploy["Deployment"]
        
        Config["Configuration Files"] --> Pyproject["pyproject.toml"]
        Config --> Requirements["requirements.txt"]
    end
```

Sources: [setup.py:1-141](), [.github/workflows/build.yml:1-142](), [pyproject.toml:1-25]()

## Package Structure

Riskfolio-Lib is organized into several packages, with the main functionality in the `src` subpackage and performance-critical operations in the `external` subpackage implemented in C++.

```mermaid
graph TD
    RiskfolioLib["Riskfolio-Lib Package"] --> MainPkg["riskfolio"]
    MainPkg --> SrcPkg["riskfolio.src<br>Core Python Modules"]
    MainPkg --> ExtPkg["riskfolio.external<br>C++ Extensions"]
    
    SrcPkg --> Portfolio["Portfolio.py"]
    SrcPkg --> HCPortfolio["HCPortfolio.py"]
    SrcPkg --> RiskFunctions["RiskFunctions.py"]
    SrcPkg --> OtherModules["Other Python Modules..."]
    
    ExtPkg --> CppBindings["cpp_functions_bindings.cpp"]
    ExtPkg --> CompiledModule["functions.so/pyd<br>Compiled Extension"]
```

Sources: [setup.py:57-61]()

## Version Management

The version number is defined in `setup.py` and automatically written to `riskfolio/version.py` during the build process.

```python
MAJOR = 7
MINOR = 0
MICRO = 0
VERSION = '%d.%d.%d' % (MAJOR, MINOR, MICRO)
```

The `write_version_py()` function creates the version file with this information, making the version accessible within the package.

Sources: [setup.py:9-25]()

## C++ Extensions

Riskfolio-Lib uses C++ extensions for performance-critical numerical operations, compiled using pybind11.

### External Libraries

The C++ code depends on several external libraries:

1. **Eigen (3.4.0)** - Template library for linear algebra
2. **Spectra (1.0.1)** - Library for large-scale eigenvalue problems
3. **pybind11** - For creating Python bindings for C++ code

### Extension Configuration

The extension is configured differently based on the platform:

```mermaid
flowchart TD
    Start["Extension Configuration"] --> Platform{"Platform Check"}
    Platform -->|Windows| WinCompile["Windows Configuration<br>- Extra compile args: -O2, -Ofast, -msse2"]
    Platform -->|Linux/macOS| UnixCompile["Unix Configuration<br>- Extra compile args: -O2, -Ofast"]
    
    WinCompile & UnixCompile --> CompileExt["Compile C++ Extension<br>functions.so/pyd"]
    CompileExt --> InstallExt["Install in<br>riskfolio.external.functions"]
```

Sources: [setup.py:94-115]()

## Dependencies

The build system manages several types of dependencies:

### Runtime Dependencies

Core libraries required for Riskfolio-Lib functionality:

| Category | Dependencies |
|----------|--------------|
| Core Scientific | numpy (≥1.24.0), scipy (≥1.10.0), pandas (≥2.0.0) |
| Optimization | clarabel (≥0.6.0), cvxpy (≥1.5.2) |
| Machine Learning | scikit-learn (≥1.3.0), statsmodels (≥0.13.5) |
| Visualization | matplotlib (≥3.8.0) |
| Other | arch (≥7.0), xlsxwriter (≥3.1.2), networkx (≥3.0), astropy (≥5.1) |
| C++ Bindings | pybind11 (≥2.10.1) |

### Build Dependencies

Libraries required for building the package:

| Dependency | Minimum Version |
|------------|-----------------|
| numpy | 2.0.0 |
| scipy | 1.13.0 |
| setuptools | 68.1.0 |
| wheel | - |
| pybind11 | 2.10.1 |

Sources: [setup.py:41-55](), [pyproject.toml:18-25]()

## Continuous Integration/Continuous Deployment (CI/CD)

Riskfolio-Lib uses GitHub Actions for its CI/CD pipeline, defined in `.github/workflows/build.yml`.

### CI/CD Workflow

```mermaid
flowchart TD
    Trigger["Trigger:<br>- PR<br>- Push to master<br>- Release tag"] --> Lint["Linters Job"]
    Trigger --> BuildJob["Build Job"]
    
    BuildJob --> Matrix{"Build Matrix:<br>OS × Python Version"}
    Matrix --> Ubuntu["Ubuntu 20.04"]
    Matrix --> MacOS["macOS 13"]
    Matrix --> Windows["Windows 2022"]
    
    Ubuntu & MacOS & Windows --> PyVersions["Python Versions:<br>3.9, 3.10, 3.11, 3.12, 3.13"]
    
    PyVersions --> SetupEnv["Setup Environment"]
    SetupEnv --> InstallDeps["Install Dependencies"]
    InstallDeps --> BuildWheels["Build Wheels Job"]
    
    BuildWheels --> IsRelease{"Is Release Tag?"}
    IsRelease -->|Yes| DeployPyPI["Deploy to PyPI"]
    IsRelease -->|No| UploadArtifacts["Upload Artifacts"]
```

Sources: [.github/workflows/build.yml:1-142]()

### Platform Support

The CI/CD pipeline tests Riskfolio-Lib on multiple platforms and Python versions:

| Operating Systems | Python Versions |
|-------------------|-----------------|
| Ubuntu 20.04 | 3.9, 3.10, 3.11, 3.12, 3.13 |
| macOS 13 | 3.9, 3.10, 3.11, 3.12, 3.13 |
| Windows 2022 | 3.9, 3.10, 3.11, 3.12, 3.13 |

### Dependency Installation Process

The CI/CD pipeline installs dependencies using a dedicated script:

1. Configures conda for reliable connectivity
2. Installs common dependencies (mkl, pip, pytest, openblas, setuptools)
3. Installs optimization solvers based on Python version
4. Installs numeric libraries (scipy, numpy)
5. Installs specialized solvers based on platform and Python version

Sources: [continuous_integration/install_dependencies.sh:1-65]()

## Wheel Building

The CI/CD pipeline builds wheels for multiple platforms and architectures:

### Wheel Building Process

1. Builds wheels for all supported Python versions
2. Skips 32-bit Windows, i686 Linux, and musl Linux platforms
3. For macOS, builds both x86_64 and universal2 (Intel + ARM) architectures
4. For Linux, builds both x86_64 and aarch64 (ARM) architectures
5. Source distribution is built using the Python build module

Sources: [.github/workflows/build.yml:72-141]()

## Distribution to PyPI

When a release tag is pushed, the CI/CD pipeline:

1. Verifies wheels with twine
2. Uploads wheels and source distribution to PyPI
3. Skips uploads for builds with OpenMP enabled

Sources: [.github/workflows/build.yml:130-134]()

## Documentation Build Configuration

The documentation build is configured in `docs/source/conf.py` using Sphinx with multiple extensions. For more details, see [Documentation System](#8.2).

Sources: [docs/source/conf.py:1-145]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yaml](.readthedocs.yaml)
- [_config.yml](_config.yml)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/Makefile](docs/source/Makefile)
- [docs/source/conf.py](docs/source/conf.py)
- [riskfolio/src/GerberStatistic.py](riskfolio/src/GerberStatistic.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document describes the documentation system used in Riskfolio-Lib, including its structure, build process, and deployment. The documentation system ensures that users and contributors can effectively understand and utilize the library's portfolio optimization capabilities. For information about the build system used for creating the Python package itself, see [Build System](#8.1).

## Documentation Technology Stack

Riskfolio-Lib uses a modern documentation stack centered around Sphinx, with deployment through ReadTheDocs.

```mermaid
flowchart TB
    subgraph "Documentation System"
        SphinxEngine["Sphinx Documentation Engine"]
        RST["ReStructuredText Files"]
        ExtensionModules["Sphinx Extensions"]
        ThemeEngine["Theme (sphinx_immaterial)"]
        APIDocGen["API Documentation Generator"]
        BuildProcess["Documentation Build Process"]
        
        RST --> SphinxEngine
        ExtensionModules --> SphinxEngine
        ThemeEngine --> SphinxEngine
        SphinxEngine --> BuildProcess
        APIDocGen --> SphinxEngine
    end
    
    subgraph "Deployment"
        ReadTheDocs["ReadTheDocs Service"]
        GitHub["GitHub Repository"]
        PublishedDocs["Published Documentation"]
        
        GitHub --> ReadTheDocs
        BuildProcess --> ReadTheDocs
        ReadTheDocs --> PublishedDocs
    end
    
    subgraph "Source Code"
        PythonModules["Python Modules"]
        DocstringsNumpyStyle["NumPy-Style Docstrings"]
        
        DocstringsNumpyStyle --> PythonModules
        PythonModules --> APIDocGen
    end
```

Sources: [docs/source/conf.py:1-145](), [.readthedocs.yaml:1-22](), [docs/requirements.txt:1-26]()

## Documentation Structure

The documentation is organized into several key components, stored in specific locations within the repository.

```mermaid
flowchart LR
    subgraph "Repository Structure"
        direction TB
        RootDir["Riskfolio-Lib Repository"]
        DocsDir["docs/"]
        SourceDir["docs/source/"]
        BuildDir["docs/build/"]
        ConfigFiles["Configuration Files"]
        SourceCode["riskfolio/"]
        
        RootDir --> DocsDir
        RootDir --> SourceCode
        RootDir --> ConfigFiles
        DocsDir --> SourceDir
        DocsDir --> BuildDir
    end
    
    subgraph "Documentation Files"
        direction TB
        RSTFiles["*.rst (ReStructuredText)"]
        ConfPy["conf.py"]
        Static["_static/"]
        Templates["_templates/"]
        BibliographyFile["biblio.bib"]
        
        SourceDir --> RSTFiles
        SourceDir --> ConfPy
        SourceDir --> Static
        SourceDir --> Templates
        SourceDir --> BibliographyFile
    end
    
    subgraph "Configuration Files"
        ReadTheDocsYAML[".readthedocs.yaml"]
        RequirementsTXT["docs/requirements.txt"]
    end
    
    SourceCode --> |"Docstrings"|RSTFiles
```

Sources: [docs/source/conf.py:1-145](), [.readthedocs.yaml:1-22]()

## Sphinx Configuration

The heart of the documentation system is the Sphinx configuration file (`conf.py`), which defines how the documentation is built, styled, and connected to external references.

### Key Components

| Component | Description | Configuration File Location |
|-----------|-------------|------------------------------|
| Core Settings | Project name, version, author | [docs/source/conf.py:24-32]() |
| Extensions | Enables features like mathematical equations, bibliography | [docs/source/conf.py:39-57]() |
| Theme | Uses sphinx_immaterial for modern look and feel | [docs/source/conf.py:86-87]() |
| Intersphinx | Connects with external library docs | [docs/source/conf.py:126-140]() |
| Bibliography | BibTeX integration for citations | [docs/source/conf.py:71-72]() |

The configuration also sets up paths to the source code to enable API documentation generation:

```python
sys.path.insert(0, os.path.abspath('../..'))
sys.path.insert(1, os.path.abspath('../../riskfolio'))
sys.path.insert(2, os.path.abspath('../../riskfolio/src'))
sys.path.insert(3, os.path.abspath('../../riskfolio/external'))
```

Sources: [docs/source/conf.py:13-22]()

### Enabled Extensions

Riskfolio-Lib's documentation leverages several Sphinx extensions to enhance functionality:

1. `sphinx.ext.autodoc` - Automatic documentation from docstrings
2. `sphinx.ext.autosummary` - Generating summaries of functions/classes
3. `sphinx.ext.intersphinx` - Cross-referencing external documentation
4. `sphinx.ext.mathjax` - Mathematical formula rendering
5. `sphinx.ext.viewcode` - Linking to source code from documentation
6. `sphinx.ext.napoleon` - Support for NumPy and Google style docstrings
7. `sphinxcontrib.bibtex` - BibTeX bibliography support
8. `sphinxemoji.sphinxemoji` - Emoji support in documentation

Sources: [docs/source/conf.py:39-57]()

## Documentation Style and Format

### Docstring Format

Riskfolio-Lib uses NumPy-style docstrings for documenting functions, classes, and methods. This format is particularly well-suited for mathematical functions with multiple parameters. An example of this format can be seen in the `GerberStatistic.py` file:

```python
def gerber_cov_stat0(X, threshold=0.5):
    r"""
    Compute Gerber covariance Statistics 0 or original Gerber statistics
    :cite:`d-Gerber2021`, not always PSD, however this function fixes the
    covariance matrix finding the nearest covariance matrix that is positive
    semidefinite.

    Parameters
    ----------
    X : DataFrame of shape (n_samples, n_assets), optional
        Assets returns DataFrame, where n_samples is the number of
        observations and n_assets is the number of assets.

    threshold : float
        Threshold is between 0 and 1.

    Returns
    -------
    value : bool
        Gerber covariance matrix of shape (n_features, n_features), where
        n_features is the number of features.

    Raises
    ------
        ValueError when the value cannot be calculated.
    """
```

The docstrings support:
- Function descriptions
- Parameter documentation
- Return value descriptions
- Citation references using the `:cite:` directive
- Mathematical formulas with LaTeX syntax

Sources: [riskfolio/src/GerberStatistic.py:20-46]()

## Documentation Build Process

The documentation is built using a Makefile that provides commands for different output formats. The process follows these steps:

```mermaid
flowchart TD
    CodeDocstrings["Source Code Docstrings"] --> AutodocExtraction["Autodoc Extraction"]
    RSTFiles["ReStructuredText Files"] --> SphinxBuild["Sphinx Build Process"]
    AutodocExtraction --> SphinxBuild
    BibTeX["Bibliography (biblio.bib)"] --> SphinxBuild
    ConfigPy["conf.py Settings"] --> SphinxBuild
    SphinxBuild --> |"make html"| HTMLOutput["HTML Documentation"]
    SphinxBuild --> |"make latexpdf"| PDFOutput["PDF Documentation"]
    SphinxBuild --> |"other formats"| OtherFormats["Other Output Formats"]
```

The Makefile provides targets for different output formats:

| Target | Description |
|--------|-------------|
| `html` | Generate HTML documentation |
| `latexpdf` | Generate PDF documentation via LaTeX |
| `epub` | Generate EPUB e-book |
| `dirhtml` | Generate HTML with directory structure |
| `linkcheck` | Check for broken links |
| `doctest` | Run doctests embedded in documentation |

Sources: [docs/source/Makefile:1-194]()

## ReadTheDocs Integration

Riskfolio-Lib uses ReadTheDocs for hosting its documentation. This service automatically builds and publishes documentation when changes are pushed to the GitHub repository.

The `.readthedocs.yaml` file configures this integration:

```yaml
# Required
version: 2

# Set the version of Python and other tools
build:
  os: ubuntu-22.04
  tools:
    python: "3.11"

# Build documentation in the docs/ directory with Sphinx
sphinx:
  builder: html
  configuration: docs/source/conf.py

# Dependencies installation
python:
  install:
    - method: pip
      path: .
    - requirements: docs/requirements.txt
    - requirements: requirements.txt
```

This configuration specifies:
1. The OS for the build environment (Ubuntu 22.04)
2. Python version (3.11)
3. Sphinx builder type (HTML)
4. Location of the Sphinx configuration file
5. How to install dependencies, including the package itself

Sources: [.readthedocs.yaml:1-22]()

## Documentation Dependencies

The documentation system requires several dependencies defined in `docs/requirements.txt`:

| Category | Key Dependencies |
|----------|------------------|
| Sphinx Core | `sphinx>=7.4.6` |
| Extensions | `sphinxcontrib-napoleon`, `sphinxcontrib-bibtex`, `sphinxemoji` |
| Theme | `sphinx-immaterial` |
| Package Dependencies | `numpy`, `scipy`, `pandas`, `matplotlib`, etc. |

These dependencies ensure that the documentation can be properly built and that the autodoc extension can import and document all parts of the package.

Sources: [docs/requirements.txt:1-26](), [setup.py:41-55]()

## Managing Documentation Versions

The documentation's version is automatically derived from the package version in `setup.py`:

```python
MAJOR = 7
MINOR = 0
MICRO = 0
VERSION = '%d.%d.%d' % (MAJOR, MINOR, MICRO)
```

This version is then extracted in the Sphinx configuration:

```python
release = '.'.join(rp.__version__.split('.')[:2])
```

This ensures that the documentation version always matches the package version.

Sources: [setup.py:9-12](), [docs/source/conf.py:32]()

---

# Page: Testing and Quality Assurance

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [LICENSE-XL.txt](LICENSE-XL.txt)
- [continuous_integration/install_dependencies.sh](continuous_integration/install_dependencies.sh)
- [pyproject.toml](pyproject.toml)

</details>



This page documents the testing approach and quality standards for Riskfolio-Lib. It covers the automated testing frameworks, continuous integration processes, and contribution guidelines related to code quality. For information about the build process and CI/CD pipeline, see [Build System](#8.1). For documentation practices, see [Documentation System](#8.2).

## Testing Infrastructure

Riskfolio-Lib uses a comprehensive testing infrastructure to ensure code reliability across multiple operating systems and Python versions.

### Testing Frameworks and Tools

The project primarily uses the following testing tools:

| Tool | Purpose |
|------|---------|
| pytest | Main testing framework |
| pytest-cov | Code coverage reporting |
| hypothesis | Property-based testing |
| GitHub Actions | Continuous integration |

```mermaid
graph TD
    subgraph "Testing Framework"
        A["pytest"] --> B["Unit Tests"]
        A --> C["Integration Tests"]
        A --> D["Functional Tests"]
        E["pytest-cov"] --> F["Coverage Reports"]
        G["hypothesis"] --> H["Property-based Tests"]
    end

    subgraph "Test Validation"
        I["Multiple Operating Systems<br>Ubuntu, macOS, Windows"] --> J["Multi-environment Validation"]
        K["Multiple Python Versions<br>3.9, 3.10, 3.11, 3.12, 3.13"] --> J
    end
```

Sources: [.github/workflows/build.yml:35-37](), [continuous_integration/install_dependencies.sh:12]()

### Test Dependencies

Tests require specific dependencies to validate optimization functionality across various solvers:

```mermaid
flowchart LR
    subgraph "Test Dependencies"
        A["Core Dependencies"] --> B["NumPy/SciPy"]
        A --> C["Testing Tools"]
        A --> D["Optimization Solvers"]
        
        C --> C1["pytest"]
        C --> C2["pytest-cov"]
        C --> C3["hypothesis"]
        
        D --> D1["SCS"]
        D --> D2["CLARABEL"]
        D --> D3["OSQP"]
        D --> D4["ECOS"]
        D --> D5["Optional Solvers<br>(MOSEK, Gurobi, etc.)"]
    end
```

Sources: [continuous_integration/install_dependencies.sh:12-60]()

## Continuous Integration Pipeline

Riskfolio-Lib uses GitHub Actions to automate testing across multiple environments and Python versions.

### CI Workflow

```mermaid
flowchart TD
    A["Code Commit/PR"] --> B["GitHub Actions Trigger"]
    B --> C["Linting Checks"]
    B --> D["Matrix Build Tests"]
    
    D --> D1["Ubuntu + Python 3.9-3.13"]
    D --> D2["macOS + Python 3.9-3.13"]
    D --> D3["Windows + Python 3.9-3.13"]
    
    C --> E{"Pass?"}
    D1 --> E
    D2 --> E
    D3 --> E
    
    E -->|"Yes"| F["Build Wheels"]
    E -->|"No"| G["Fail Build"]
    
    F --> H["Deploy to PyPI (if tag)"]
```

Sources: [.github/workflows/build.yml:20-141]()

### Environment Matrix Testing

Riskfolio-Lib is tested against a comprehensive matrix of environments to ensure broad compatibility:

| Operating System | Python Versions |
|-----------------|-----------------|
| Ubuntu 20.04    | 3.9, 3.10, 3.11, 3.12, 3.13 |
| macOS 13        | 3.9, 3.10, 3.11, 3.12, 3.13 |
| Windows 2022    | 3.9, 3.10, 3.11, 3.12, 3.13 |

Sources: [.github/workflows/build.yml:35-37]()

## Testing Strategy

The testing strategy in Riskfolio-Lib is designed to validate both the correctness of mathematical implementations and the reliability of the API.

### Test Categories

```mermaid
graph TD
    subgraph "Riskfolio-Lib Testing Categories"
        A["Portfolio Class Tests"] --> A1["Optimization Models Validation"]
        A --> A2["Risk Measures Correctness"]
        A --> A3["API Functionality"]
        
        B["Risk Function Tests"] --> B1["Mathematical Properties"]
        B --> B2["Edge Cases"]
        B --> B3["Numerical Stability"]
        
        C["Integration Tests"] --> C1["End-to-End Workflows"]
        C --> C2["Cross-module Interaction"]
        
        D["Property Tests"] --> D1["Mathematical Invariants"]
        D --> D2["Randomized Inputs"]
    end
```

Sources: [continuous_integration/install_dependencies.sh:12]()

### Test Coverage

While the specific test files aren't provided, the CI configuration shows that coverage reporting is implemented through pytest-cov, and coverage reports are uploaded as artifacts in the GitHub Actions workflow.

Sources: [.github/workflows/build.yml:65-70]()

## Code Quality Tools

Riskfolio-Lib employs several tools to maintain code quality beyond functional testing.

### Linting and Static Analysis

The project uses Ruff for linting, configured to enforce several rule sets:

```mermaid
flowchart LR
    subgraph "Code Quality Tools"
        A["Ruff Linter"] --> B["pycodestyle (E)"]
        A --> C["pyflakes (F)"]
        A --> D["isort (I)"]
        A --> E["NumPy Rules (NPY201)"]
        A --> F["Docstring Escapes (W605)"]
    end
```

The configuration in `pyproject.toml` sets the minimum supported Python version as 3.9 and ignores some specific rules:

| Ignored Rules | Description |
|---------------|-------------|
| E721          | "Do not compare types, use 'isinstance()'" |

Sources: [pyproject.toml:1-17]()

### CI Linting Job

The CI pipeline includes a dedicated linting job that runs before the build jobs, ensuring style issues are caught early:

```mermaid
flowchart LR
    A["Pull Request/Push"] --> B["linters Job"]
    B --> C["Install Requirements"]
    C --> D["Run Linting Checks"]
    D --> E{"Pass?"}
    E -->|"Yes"| F["Continue to Build Jobs"]
    E -->|"No"| G["Fail CI"]
```

Sources: [.github/workflows/build.yml:20-25]()

## Contributing Guidelines for Testing

When contributing to Riskfolio-Lib, the following testing guidelines should be followed:

1. **Test Coverage**: New features should be accompanied by relevant tests
2. **Environment Compatibility**: Tests should pass across all supported environments (OS/Python versions)
3. **Code Style**: Code should pass the linting rules configured in pyproject.toml
4. **Performance**: Tests for optimization routines should consider performance implications

### Contribution Testing Workflow

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Create Feature Branch"]
    B --> C["Implement Feature/Fix"]
    C --> D["Add Tests"]
    D --> E["Run Tests Locally"]
    E --> F{"Tests Pass?"}
    F -->|"No"| D
    F -->|"Yes"| G["Submit Pull Request"]
    G --> H["CI Runs Tests"]
    H --> I{"CI Passes?"}
    I -->|"No"| J["Address CI Issues"]
    J --> H
    I -->|"Yes"| K["Code Review"]
    K --> L["Merge"]
```

Sources: [.github/workflows/build.yml:3-16]()

## Integration with External Systems

Riskfolio-Lib testing integrates with several external systems for a comprehensive quality assurance process.

### Solver Integration Testing

The library extensively tests compatibility with various optimization solvers:

```mermaid
flowchart TD
    subgraph "Riskfolio-Lib"
        A["Portfolio Optimization Code"]
        B["Tests"]
    end
    
    subgraph "External Solvers"
        C1["CVXPY"]
        C2["SCS"]
        C3["CLARABEL"]
        C4["OSQP"]
        C5["ECOS"]
        C6["MOSEK (if license available)"]
        C7["Gurobi"]
        C8["Other Solvers"]
    end
    
    A --> B
    B --> C1
    C1 --> C2
    C1 --> C3
    C1 --> C4
    C1 --> C5
    C1 --> C6
    C1 --> C7
    C1 --> C8
```

Sources: [continuous_integration/install_dependencies.sh:14-60]()

### Cross-Platform Testing Components

```mermaid
flowchart LR
    subgraph "Testing Components"
        A["Core Component Tests"]
        B["Solver-Specific Tests"]
        C["Platform-Specific Tests"]
    end
    
    A --> D["RiskFunctions.py Tests"]
    A --> E["Portfolio.py Tests"]
    A --> F["HCPortfolio.py Tests"]
    A --> G["Mathematical Utilities Tests"]
    
    B --> H["Open Source Solver Tests"]
    B --> I["Commercial Solver Tests"]
    
    C --> J["OS-Specific Implementations"]
    C --> K["Python Version Compatibility"]
```

Sources: [.github/workflows/build.yml:28-44](), [continuous_integration/install_dependencies.sh:34-60]()

## Build Verification and Distribution

The CI process includes steps to verify and distribute builds across platforms:

```mermaid
flowchart TD
    A["Tests Pass"] --> B["Build Wheels"]
    B --> C["Windows Wheels"]
    B --> D["macOS Wheels<br>(x86_64, universal2)"]
    B --> E["Linux Wheels<br>(x86_64, aarch64)"]
    B --> F["Source Distribution"]
    
    C & D & E & F --> G["Check Wheels with Twine"]
    G --> H{"Tagged Release?"}
    H -->|"Yes"| I["Upload to PyPI"]
    H -->|"No"| J["Upload as Artifacts"]
```

Sources: [.github/workflows/build.yml:72-141]()