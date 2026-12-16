<!-- source: DeepWiki mcp.deepwiki.com · repo dcajasn/Riskfolio-Lib · page 3 Portfolio Optimization Models · fetched 2026-11-12 -->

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

