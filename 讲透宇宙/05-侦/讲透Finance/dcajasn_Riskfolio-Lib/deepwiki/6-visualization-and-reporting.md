<!-- source: DeepWiki mcp.deepwiki.com · repo dcajasn/Riskfolio-Lib · page 6 Visualization and Reporting · fetched 2026-11-12 -->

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

