<!-- source: DeepWiki mcp.deepwiki.com · repo PyPortfolio/PyPortfolioOpt · page 4 Post-Processing · fetched 2026-11-12 -->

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

