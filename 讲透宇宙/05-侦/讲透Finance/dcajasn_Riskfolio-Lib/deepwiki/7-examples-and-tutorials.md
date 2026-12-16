<!-- source: DeepWiki mcp.deepwiki.com · repo dcajasn/Riskfolio-Lib · page 7 Examples and Tutorials · fetched 2026-11-12 -->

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

