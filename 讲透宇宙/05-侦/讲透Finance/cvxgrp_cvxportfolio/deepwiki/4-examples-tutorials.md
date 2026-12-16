<!-- source: DeepWiki mcp.deepwiki.com · repo cvxgrp/cvxportfolio · page 4 Examples & Tutorials · fetched 2026-11-12 -->

# Examples & Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples.rst](docs/examples.rst)
- [docs/examples/case_shiller.rst](docs/examples/case_shiller.rst)
- [docs/examples/data_cleaning.rst](docs/examples/data_cleaning.rst)
- [docs/examples/dow30.rst](docs/examples/dow30.rst)
- [docs/examples/etfs.rst](docs/examples/etfs.rst)
- [docs/examples/market_neutral.rst](docs/examples/market_neutral.rst)
- [docs/examples/market_neutral_nocosts.rst](docs/examples/market_neutral_nocosts.rst)
- [docs/examples/timing.rst](docs/examples/timing.rst)
- [docs/examples/user_provided_forecasters.rst](docs/examples/user_provided_forecasters.rst)
- [examples/__init__.py](examples/__init__.py)
- [examples/case_shiller.py](examples/case_shiller.py)
- [examples/dow30.py](examples/dow30.py)
- [examples/hello_world.py](examples/hello_world.py)
- [examples/multiperiod_tcost.py](examples/multiperiod_tcost.py)
- [examples/paper_examples/common.py](examples/paper_examples/common.py)
- [examples/paper_examples/data_risk_model.py](examples/paper_examples/data_risk_model.py)
- [examples/paper_examples/hello_world.py](examples/paper_examples/hello_world.py)
- [examples/paper_examples/multi_period_opt.py](examples/paper_examples/multi_period_opt.py)
- [examples/paper_examples/portfolio_simulation.py](examples/paper_examples/portfolio_simulation.py)
- [examples/paper_examples/rank_and_spo.py](examples/paper_examples/rank_and_spo.py)
- [examples/paper_examples/real_time_optimization.py](examples/paper_examples/real_time_optimization.py)
- [examples/paper_examples/single_period_opt.py](examples/paper_examples/single_period_opt.py)
- [examples/paper_examples/single_period_opt_lin_tcost.py](examples/paper_examples/single_period_opt_lin_tcost.py)
- [examples/paper_examples/solution_time.py](examples/paper_examples/solution_time.py)
- [examples/regression_covariance.py](examples/regression_covariance.py)
- [examples/sp500_ndx100.py](examples/sp500_ndx100.py)
- [examples/timing.py](examples/timing.py)

</details>



This page provides a comprehensive guide to the practical application of the Cvxportfolio library through examples and tutorials. These resources demonstrate how to implement portfolio optimization strategies using the library's components for various use cases and market scenarios. For theoretical background on portfolio optimization concepts, see [Key Concepts & Terminology](#1.2).

## Example Structure Overview

```mermaid
flowchart TD
    subgraph "Example Categories"
        BE["Basic Examples"]
        AE["Advanced Examples"]
        PO["Performance Optimization"]
        CS["Case Studies"]
    end
    
    subgraph "Common Components Used"
        MD["MarketData"]
        POL["Policies"]
        OBJ["Objective Terms"]
        CON["Constraints"]
        SIM["Simulators"]
        RES["Results Analysis"]
    end
    
    BE --> MD
    BE --> POL
    BE --> SIM
    BE --> RES
    
    AE --> MD
    AE --> POL
    AE --> OBJ
    AE --> CON
    AE --> SIM
    AE --> RES
    
    PO --> MD
    PO --> POL
    PO --> SIM
    
    CS --> MD
    CS --> POL
    CS --> OBJ
    CS --> CON
    CS --> SIM
    CS --> RES
```

Sources: [examples/hello_world.py:17-76](), [examples/timing.py:17-147](), [examples/case_shiller.py:17-147](), [examples/dow30.py:17-147]()

## Basic Examples

### Hello World Example

The "Hello World" example demonstrates a basic portfolio optimization workflow using a multi-period optimization policy compared against a uniform allocation strategy.

```mermaid
flowchart LR
    subgraph "Hello World Example Flow"
        direction TB
        OBJ["Define Objective\n(Returns - Risk - Transaction Cost)"]
        CON["Define Constraints\n(Leverage Limit)"]
        POL["Create Policy\n(MultiPeriodOptimization)"]
        SIM["Create Simulator\n(StockMarketSimulator)"]
        BT["Run Backtest\n(backtest_many)"]
        RES["Analyze Results\n(print & plot)"]
        
        OBJ --> POL
        CON --> POL
        POL --> BT
        SIM --> BT
        BT --> RES
    end
```

Key components demonstrated:
- Creating objective functions with risk aversion parameters
- Adding constraints to the optimization problem
- Comparing multiple policies (multi-period optimization vs. uniform allocation)
- Backtesting portfolios and visualizing results

The example uses a simple universe of 10 stocks and demonstrates how to set up the optimization problem with risk terms and transaction costs.

Sample code: [examples/hello_world.py:41-48]()

Sources: [examples/hello_world.py:17-76]()

### Multi-Period Transaction Cost Example

This example showcases how multi-period optimization can be used to plan trades over time to minimize transaction costs when moving from one portfolio position to another.

Key features demonstrated:
- Setting up constraints at specific times
- Planning a gradual transition from one position to another
- Observing how the optimizer balances transaction costs against other objectives

Sources: [examples/multiperiod_tcost.py:18-54]()

## Advanced Portfolio Optimization

### Case-Shiller Real Estate Portfolio

This example demonstrates applying portfolio optimization to real estate investments using the Case-Shiller indices for various US metropolitan areas.

```mermaid
flowchart TD
    subgraph "Case-Shiller Example"
        direction TB
        DATA["Define Universe\n(20 US Metropolitan Areas)"]
        TCOST["Set Transaction Costs\n(5% Linear Cost)"]
        SIM["Create Simulator\n(with 'Fred' Datasource)"]
        UNI["Test Uniform Allocation"]
        MPO["Create Multi-Period Optimization\nPolicies (sweep risk aversion)"]
        BT["Run Parallel Backtests"]
        AN["Analyze Best Results\n(highest profit)"]
        EF["Plot Efficient Frontier"]
        
        DATA --> SIM
        TCOST --> SIM
        SIM --> UNI
        SIM --> BT
        MPO --> BT
        BT --> AN
        BT --> EF
    end
```

Key highlights:
- Using FRED as a data source for housing indices
- Applying realistic transaction costs for real estate (5%)
- Creating an efficient frontier by sweeping risk aversion parameters
- Comparing optimization results with uniform allocation

This example shows how Cvxportfolio can be applied to asset classes beyond stocks.

Sources: [examples/case_shiller.py:17-147]()

### Large Scale Portfolio (SP500 + NDX100)

Demonstrates Cvxportfolio's ability to handle large-scale optimization problems with hundreds of assets.

Key features:
- Working with ~600 stocks
- Using factor model covariance to manage computational complexity
- Handling multi-period optimization with a large universe
- Performance considerations for large portfolios

Sources: [examples/sp500_ndx100.py:17-49]()

## Performance Optimization

### Timing Analysis

This example analyzes the runtime performance of portfolio optimization backtests, showing how different factors affect execution speed.

```mermaid
flowchart TD
    subgraph "Timing Analysis Components"
        direction TB
        PARAMS["Define Parameters\n(Universe Size, Risk Factors, etc.)"]
        MODEL["Configure Optimization\n(SPO with Transaction Cost)"]
        RUN1["First Run\n(Compute & Cache Covariances)"]
        RUN2["Second Run\n(Load Cached Covariances)"]
        COMPARE["Compare Execution Times"]
        PLOT["Plot Timing Results"]
        
        PARAMS --> MODEL
        MODEL --> RUN1
        RUN1 --> RUN2
        RUN1 --> COMPARE
        RUN2 --> COMPARE
        COMPARE --> PLOT
    end
```

Key insights:
- Impact of risk model size on computation time
- Benefits of caching covariance matrices
- Solver choice and optimization parameters
- Detailed timing breakdown of different backtest components

This example is particularly useful for users working with large portfolios or those who need to execute backtests frequently.

Sources: [examples/timing.py:17-147]()

## Market-Specific Examples

### DOW30 Monthly Optimization

This example demonstrates portfolio optimization on the 30 components of the Dow Jones Industrial Average with monthly rebalancing.

Key features:
- Hyperparameter grid search for risk and transaction cost terms
- Identifying policies with the best Sharpe ratio and growth rate
- Automatic hyperparameter optimization using `cvx.Gamma()`
- Comparing optimized policies with uniform allocation

Sources: [examples/dow30.py:17-147]()

## Paper-Related Examples

The repository includes several examples that reproduce results from the original Cvxportfolio research paper:

```mermaid
flowchart LR
    subgraph "Paper Examples"
        HW["Hello World\n(Basic Backtest)"]
        RNK["Rank and SPO\n(Comparing Approaches)"]
        PS["Portfolio Simulation\n(Rebalancing Analysis)"]
        SPO["Single Period Optimization\n(Efficient Frontier)"]
    end
    
    subgraph "Common Components"
        DATA["Paper Market Data"]
        RISK["Paper Risk Model"]
        TCOST["Transaction Cost Models"]
        HCOST["Holding Cost Models"]
        RET["Returns Forecast"]
    end
    
    DATA --> HW
    DATA --> RNK
    DATA --> PS
    DATA --> SPO
    
    RISK --> RNK
    RISK --> SPO
    
    TCOST --> HW
    TCOST --> RNK
    TCOST --> PS
    TCOST --> SPO
    
    HCOST --> HW
    HCOST --> RNK
    HCOST --> PS
    HCOST --> SPO
    
    RET --> RNK
    RET --> SPO
```

These examples demonstrate how to reproduce research results and provide insights into different portfolio optimization strategies:

- Basic backtest comparisons
- Ranking vs. optimization approaches
- Impact of rebalancing frequency on performance
- Risk-reward efficient frontiers

Sources: [examples/paper_examples/hello_world.py:35-181](), [examples/paper_examples/rank_and_spo.py:35-200](), [examples/paper_examples/portfolio_simulation.py:35-161](), [examples/paper_examples/single_period_opt.py:35-128]()

## Running Examples

Most examples can be run directly from the repository using:

```
python -m examples.example_name
```

For instance, to run the hello world example:

```
python -m examples.hello_world
```

Many examples produce plots and print detailed statistics about the backtested portfolios.

## Example Workflow Pattern

Most examples in the Cvxportfolio library follow a similar pattern:

```mermaid
flowchart TD
    subgraph "Typical Example Workflow"
        direction TB
        UNIV["1. Define Universe"]
        OBJ["2. Define Objective Terms"]
        CON["3. Define Constraints"]
        POL["4. Create Policy"]
        SIM["5. Create Simulator"]
        BT["6. Run Backtest"]
        RES["7. Analyze Results"]
        
        UNIV --> SIM
        OBJ --> POL
        CON --> POL
        POL --> BT
        SIM --> BT
        BT --> RES
    end
```

1. **Define Universe**: Select the assets to include in the portfolio
2. **Define Objective Terms**: Combine return forecasts, risk models, and cost terms
3. **Define Constraints**: Add portfolio constraints (leverage limits, long-only, etc.)
4. **Create Policy**: Combine objectives and constraints into a policy
5. **Create Simulator**: Initialize a market simulator with the asset universe
6. **Run Backtest**: Execute the backtest with the defined policy
7. **Analyze Results**: Examine performance metrics and visualize results

This pattern is consistent across examples of varying complexity, making it easier to understand and adapt the examples to your own use cases.

Sources: [examples/hello_world.py:41-76](), [examples/dow30.py:66-138](), [examples/case_shiller.py:83-136]()

## Advanced Customization Examples

### User-Provided Forecasters

Cvxportfolio allows for custom forecasting components, as demonstrated in the user-provided forecasters example. This enables users to implement proprietary forecasting models while leveraging the library's optimization framework.

### Data Cleaning

The library includes examples demonstrating data cleaning processes for market data, which is a critical step in building reliable portfolio optimization models.

### Regression Covariance

The regression covariance example shows how to build custom risk models using regression techniques.

Sources: [examples/regression_covariance.py:17-273]()

## Conclusion

The examples and tutorials in Cvxportfolio provide a comprehensive guide to implementing portfolio optimization strategies using the library. From basic "hello world" examples to advanced multi-period optimization with large asset universes, these resources demonstrate the flexibility and power of the library for a wide range of portfolio management applications.

For more detailed information on the core components used in these examples, refer to the [Core Components](#2) section.

---

