<!-- source: DeepWiki mcp.deepwiki.com · repo dcajasn/Riskfolio-Lib · page 2 System Architecture · fetched 2026-11-12 -->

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

