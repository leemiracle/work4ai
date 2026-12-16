<!-- source: DeepWiki mcp.deepwiki.com · repo dcajasn/Riskfolio-Lib · page 4 Risk Measures · fetched 2026-11-12 -->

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

