# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/costs.rst](docs/costs.rst)
- [docs/data.rst](docs/data.rst)
- [docs/estimators.rst](docs/estimators.rst)
- [docs/forecasts.rst](docs/forecasts.rst)
- [docs/index.rst](docs/index.rst)
- [docs/internals.rst](docs/internals.rst)
- [docs/manual.rst](docs/manual.rst)
- [docs/objective_terms.rst](docs/objective_terms.rst)
- [docs/policies.rst](docs/policies.rst)
- [docs/result.rst](docs/result.rst)
- [docs/returns.rst](docs/returns.rst)
- [docs/risks.rst](docs/risks.rst)
- [docs/simulator.rst](docs/simulator.rst)

</details>



Cvxportfolio is a Python library for portfolio optimization that enables users to quickly try optimization policies for asset management by back-testing their past performance with a sophisticated market simulator. This document provides a high-level understanding of the library's purpose, architecture, and components.

## Purpose and Scope

Cvxportfolio implements portfolio optimization models described in an accompanying research paper, providing an object-oriented framework that focuses on ease of use while maintaining flexibility and extensibility. The library allows users to:

- Define different trading policies (simple or optimization-based)
- Simulate these policies on historical market data
- Evaluate performance using various metrics
- Optimize hyperparameters for better results
- Access both historical and real-time market data

For detailed installation instructions, see [Installation & Setup](#1.1).

Sources: [docs/index.rst:22-33](), [docs/index.rst:40-47]()

## Core Components

The main architectural components of Cvxportfolio are organized as follows:

```mermaid
graph TD
    subgraph "Library Core"
        SIM["MarketSimulator"] --> BACK["backtest()"]
        SIM --> BACKM["backtest_many()"]
        SIM --> OPT["optimize_hyperparameters()"]
        
        POL["Policy"] --> SPOL["Simple Policies"]
        POL --> OPOL["Optimization Policies"]
        
        SPOL --> HOLD["Hold"]
        SPOL --> UNIF["Uniform"]
        SPOL --> AC["AllCash"]
        
        OPOL --> SPO["SinglePeriodOptimization"]
        OPOL --> MPO["MultiPeriodOptimization"]
        
        MD["MarketData"] --> UMD["UserProvidedMarketData"]
        MD --> DMD["DownloadedMarketData"]
        
        DMD --> YF["YahooFinance"]
        DMD --> FRED["Fred"]
        
        BR["BacktestResult"]
    end
    
    subgraph "Optimization Components"
        OBJ["Objective Terms"]
        CONS["Constraints"]
        
        OBJ --> RET["ReturnsForecast"]
        OBJ --> RISK["Risk Models"]
        OBJ --> TC["Transaction Costs"]
        OBJ --> HC["Holding Costs"]
        
        RISK --> FCOV["FullCovariance"]
        RISK --> DCOV["DiagonalCovariance"]
        RISK --> FMCOV["FactorModelCovariance"]
        
        CONS --> LO["LongOnly"]
        CONS --> LL["LeverageLimit"]
        CONS --> MN["MarketNeutral"]
    end
    
    OPOL --> OBJ
    OPOL --> CONS
    POL --> SIM
    MD --> SIM
    SIM --> BR
```

Sources: [docs/index.rst:49-73](), [docs/simulator.rst:27-44](), [docs/policies.rst:34-38]()

### Market Simulator

The `MarketSimulator` is the central component that faithfully mimics trading activity in a financial market. It allows users to:
- Run backtests with `backtest()` method
- Execute multiple policies in parallel with `backtest_many()`
- Optimize policy hyperparameters with `optimize_hyperparameters()`

The specialized implementation `StockMarketSimulator` is optimized for stock trading.

Sources: [docs/simulator.rst:27-63](), [docs/index.rst:49-52]()

### Policies

Policies define the logic for trading decisions. Cvxportfolio provides two main categories:

1. **Simple Policies**: Pre-defined rules-based strategies including:
   - `Hold`: Maintain current portfolio weights
   - `Uniform`: Equal allocation across all assets
   - `AllCash`: Convert everything to cash
   - `MarketBenchmark`: Follow a market index

2. **Optimization Policies**: Mathematical optimization-based strategies:
   - `SinglePeriodOptimization`: Optimizes over a single time period
   - `MultiPeriodOptimization`: Optimizes over multiple time periods using model predictive control

Users can also define custom policies by inheriting from the base `Policy` class.

Sources: [docs/policies.rst:20-38](), [docs/index.rst:52-55]()

### Market Data

The `MarketData` abstraction serves both historical data during backtests and real-time data in online usage. It has two main implementations:

1. **UserProvidedMarketData**: For user-supplied data
2. **DownloadedMarketData**: Automatically fetches data from public sources:
   - `YahooFinance`: For stock prices and volumes
   - `Fred`: For economic data like risk-free rates

Sources: [docs/data.rst:26-66](), [docs/index.rst:61-66]()

## Workflow Diagram

The typical workflow for using Cvxportfolio is illustrated below:

```mermaid
flowchart TD
    subgraph "1. Setup"
        D1["Define Market Data"]
        D2["Create Trading Policy"]
        D3["Configure Simulator"]
    end
    
    subgraph "2. Policy Definition"
        P1["Simple Policy"] --> P3["Policy object"]
        P2["Optimization Policy"] --> P3
        OBJ["Objective Terms"] --> P2
        CON["Constraints"] --> P2
    end
    
    subgraph "3. Execution"
        E1["Run Backtest"]
        E2["Analyze Results"]
        E3["Optimize Hyperparameters"]
        E4["Refine Strategy"]
    end
    
    D1 --> D3
    D2 --> D3
    P3 --> D2
    D3 --> E1
    E1 --> E2
    E2 --> E3
    E3 --> E4
    E4 -.-> P3
```

Sources: [docs/manual.rst:39-64](), [docs/index.rst:79-95]()

## Objective Components

For optimization-based policies, users define an objective function (to be maximized) and constraints. The objective function is typically composed of:

1. **Returns Forecast**: Expected future returns
2. **Risk Models**: Different ways to model risk, including:
   - `FullCovariance`: Complete covariance matrix
   - `DiagonalCovariance`: Simplified diagonal-only covariance
   - `FactorModelCovariance`: Factor-based risk model
3. **Transaction Costs**: Models trading costs
4. **Holding Costs**: Models costs for maintaining positions

A standard optimization formulation looks like:

```
objective = ReturnsForecast() - gamma_risk * FullCovariance() - gamma_hold * HoldingCost() - gamma_trade * TransactionCost()
constraints = [LongOnly(), LeverageLimit(1)]
strategy = SinglePeriodOptimization(objective, constraints)
```

Sources: [docs/manual.rst:57-64](), [docs/objective_terms.rst:20-27](), [docs/risks.rst:21-40](), [docs/costs.rst:21-41]()

## Results and Analysis

After running a backtest, Cvxportfolio returns a `BacktestResult` object that provides:

1. **Performance Metrics**:
   - Returns, growth rates, volatility
   - Sharpe ratio, information ratio
   - Drawdowns, turnover, leverage

2. **Visualization Methods**:
   - `plot()`: Creates a performance visualization
   - `times_plot()`: Shows execution timing information

3. **Time Series Data**:
   - Weights, holdings, cash positions
   - Trade history and portfolio value

Sources: [docs/result.rst:19-118](), [docs/index.rst:73-76]()

## Advanced Features

### Multi-Period Optimization

Cvxportfolio implements model-predictive control for portfolio optimization, allowing strategies to look multiple periods ahead when making decisions. This is a key differentiating feature that helps capture the temporal dimension of trading decisions.

Sources: [docs/manual.rst:297-407]()

### Parallel Backtesting

The library provides built-in support for running multiple backtests in parallel, either for different policies or for the same policy with different hyperparameters, improving computational efficiency.

Sources: [docs/manual.rst:489-516]()

### Market Data Caching

To improve reproducibility and performance, Cvxportfolio caches downloaded market data and expensive calculations (like covariance matrices) on disk.

Sources: [docs/manual.rst:408-456](), [docs/index.rst:67-72]()

## Where to Go Next

For more detailed information on specific components, refer to:
- [Core Components](#2) for details on the main system elements
- [Simulator](#2.1) for understanding the backtesting engine
- [Policies](#2.2) for details on trading strategy implementation
- [Market Data](#2.3) for information on data handling and sources
- [Strategy Implementation](#3) for guidance on implementing your own strategies
- [Examples & Tutorials](#4) for practical demonstrations

Sources: [docs/index.rst:79-95]()

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [AUTHORS](AUTHORS)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.rst](README.rst)
- [cvxportfolio/__init__.py](cvxportfolio/__init__.py)
- [docs/conf.py](docs/conf.py)
- [pyproject.toml](pyproject.toml)

</details>



This page provides detailed instructions for installing and setting up cvxportfolio, a Python library for portfolio optimization and back-testing. For information about key concepts and terminology used throughout the library, see [Key Concepts & Terminology](#1.2).

## System Requirements

Cvxportfolio is compatible with multiple Python versions and operating systems. Before installing, ensure your system meets the following requirements:

- **Python**: Versions 3.8, 3.9, 3.10, 3.11, 3.12, and 3.13 are supported
- **Operating Systems**: Windows, macOS (both Intel and Apple Silicon), and Linux
- **Disk Space**: Approximately 50MB including dependencies

Sources: [.github/workflows/test.yml:111-117](), [README.rst:91-93]()

## Installation Methods

There are three primary methods to install cvxportfolio, depending on your needs.

### Standard Installation (Recommended)

For most users, installing from PyPI using pip is the simplest method:

```bash
pip install -U cvxportfolio
```

The `-U` flag ensures you install the latest version if you already have cvxportfolio installed.

Sources: [README.rst:54-56]()

### Conda Installation

If you use the Anaconda Python distribution, you can install cvxportfolio from conda-forge:

```bash
conda install -c conda-forge cvxportfolio
```

Sources: [README.rst:59-61]()

### Development Version Installation

For users who want to use the latest development version with the most recent features (which may be less stable):

```bash
pip install --upgrade --force-reinstall git+https://github.com/cvxgrp/cvxportfolio@master
```

Sources: [README.rst:76-78]()

## Dependency Information

### Installation Process Diagram

```mermaid
flowchart TD
    A["User Installation\nRequest"] --> B{"Installation\nMethod?"}
    B -->|"pip"| C["pip install -U cvxportfolio"]
    B -->|"conda"| D["conda install -c conda-forge cvxportfolio"]
    B -->|"development"| E["pip install from github"]
    
    C --> F["Core Dependencies\nInstallation"]
    D --> F
    E --> F
    
    F --> G["Final Installation\nVerification"]
    G --> H["Run Tests\n(Optional)"]
```

Sources: [README.rst:54-78](), [pyproject.toml:29-36]()

### Core Dependencies

Cvxportfolio has several core dependencies that are automatically installed:

| Dependency | Purpose | Version Constraints |
|------------|---------|---------------------|
| pandas | Data handling | Not version-specific |
| numpy | Numerical operations | Not version-specific |
| matplotlib | Visualization | Not version-specific |
| requests | Data downloading | Not version-specific |
| cvxpy | Convex optimization | Not version-specific |
| scs | Fallback solver | Not version-specific |
| osqp | Solver | <1.0.0 |

The project is designed to work with a wide range of dependency versions rather than requiring specific pinned versions.

Sources: [pyproject.toml:29-36](), [README.rst:63-66]()

### Optional Dependencies

The following optional dependencies are available for specific use cases:

| Group | Command | Use Case |
|-------|---------|----------|
| docs | `pip install cvxportfolio[docs]` | Building documentation |
| dev | `pip install cvxportfolio[dev]` | Development tools |
| examples | `pip install cvxportfolio[examples]` | Running example scripts |
| test | `pip install cvxportfolio[test]` | Running test suite |

Sources: [pyproject.toml:38-43]()

## Dependency Relationship Diagram

```mermaid
graph TD
    subgraph "Core Dependencies"
        A["cvxportfolio"] --> B["pandas"]
        A --> C["numpy"] 
        A --> D["matplotlib"]
        A --> E["requests"]
        A --> F["cvxpy"]
        A --> G["scs"]
        A --> H["osqp < 1.0.0"]
    end
    
    subgraph "Optional Dependencies"
        A -.-> I["docs"]
        A -.-> J["dev"]
        A -.-> K["examples"]
        A -.-> L["test"]
        
        I -.-> I1["sphinx"]
        I -.-> I2["pydata_sphinx_theme"]
        
        J -.-> J1["build"]
        J -.-> J2["pylint"]
        
        K -.-> K1["beautifulsoup4"]
        K -.-> K2["clarabel"]
        
        L -.-> L1["ecos"]
        L -.-> L2["coverage[toml]"]
    end
```

Sources: [pyproject.toml:29-43]()

## Verifying Installation

After installation, you can verify that cvxportfolio is working correctly by running the test suite:

```bash
python -m cvxportfolio.tests
```

For environments without internet access, you can run the tests while ignoring download errors:

```bash
python -m cvxportfolio.tests --ignore-download-errors
```

Sources: [README.rst:86-102]()

### Import Verification

You can also verify your installation by importing the library in Python:

```python
import cvxportfolio as cvx
print(cvx.__version__)
```

Sources: [cvxportfolio/__init__.py:54-63]()

## Development Environment Setup

If you want to contribute to cvxportfolio or modify the codebase, you should set up a development environment.

### Cloning the Repository

First, clone the repository:

```bash
git clone https://github.com/cvxgrp/cvxportfolio.git
cd cvxportfolio
```

Sources: [README.rst:213-215]()

### Creating a Development Environment

The project includes a Makefile that simplifies the setup process:

```bash
make env     # Create a virtual environment with all dependencies
make test    # Run tests to verify setup
```

This creates a virtual environment in an `env` directory with all necessary dependencies installed in development mode.

Sources: [README.rst:227-234](), [Makefile:32-34]()

## Development Environment Structure

```mermaid
flowchart TD
    subgraph "Development Environment"
        A["Repository Root"] --> B["env/ Directory\n(Virtual Environment)"]
        A --> C["cvxportfolio/ Directory\n(Source Code)"]
        A --> D["examples/ Directory\n(Example Scripts)"]
        A --> E["docs/ Directory\n(Documentation)"]
        
        F["make env"] --> B
        G["make test"] --> H["Run Test Suite"]
        I["make lint"] --> J["Code Quality Checks"]
        K["make docs"] --> L["Build Documentation"]
    end
```

Sources: [Makefile:30-68](), [README.rst:223-245]()

### Activating the Environment

After creating the environment, you can activate it:

- **Linux/macOS**:
  ```bash
  source env/bin/activate
  ```

- **Windows**:
  ```bash
  env\Scripts\activate
  ```

Alternatively, you can run scripts directly using the Python interpreter in the virtual environment:

- **Linux/macOS**:
  ```bash
  env/bin/python script.py
  ```

- **Windows**:
  ```bash
  env\Scripts\python script.py
  ```

Sources: [README.rst:237-248]()

## Troubleshooting

### Common Installation Issues

| Issue | Solution |
|-------|----------|
| Missing compiler for CVXPY | Install appropriate C compiler for your system (GCC, MSVC, etc.) |
| Solver issues | Install additional solvers like `pip install ecos clarabel` |
| Dependency conflicts | Use a fresh virtual environment: `python -m venv env && source env/bin/activate` |
| Import errors after installation | Ensure Python path is correct and no conflicting packages are installed |

### Testing in Different Environments

If you're experiencing issues with specific Python versions or platforms, note that cvxportfolio is tested across multiple configurations:

- Python versions: 3.8, 3.9, 3.10, 3.11, 3.12, 3.13
- Operating systems: Ubuntu (Linux), Windows, macOS (both Intel and ARM)
- Various dependency versions dating back several years

Sources: [.github/workflows/test.yml:110-170]()

## Data Storage

By default, cvxportfolio uses a directory at `~/cvxportfolio_data` for storing downloaded market data. Ensure this location is writable or configure a custom location if needed.

Sources: [.github/workflows/test.yml:68-70]()

## Next Steps

After successful installation, you can:

1. Explore the basic examples in [Basic Examples](#4.1)
2. Learn about the core components in [Core Components](#2)
3. Run the included examples to understand portfolio optimization workflows

---

# Page: Key Concepts & Terminology

# Key Concepts & Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/costs.rst](docs/costs.rst)
- [docs/data.rst](docs/data.rst)
- [docs/estimators.rst](docs/estimators.rst)
- [docs/forecasts.rst](docs/forecasts.rst)
- [docs/index.rst](docs/index.rst)
- [docs/internals.rst](docs/internals.rst)
- [docs/manual.rst](docs/manual.rst)
- [docs/objective_terms.rst](docs/objective_terms.rst)
- [docs/policies.rst](docs/policies.rst)
- [docs/result.rst](docs/result.rst)
- [docs/returns.rst](docs/returns.rst)
- [docs/risks.rst](docs/risks.rst)
- [docs/simulator.rst](docs/simulator.rst)
- [examples/__init__.py](examples/__init__.py)
- [examples/case_shiller.py](examples/case_shiller.py)
- [examples/dow30.py](examples/dow30.py)
- [examples/hello_world.py](examples/hello_world.py)
- [examples/multiperiod_tcost.py](examples/multiperiod_tcost.py)
- [examples/sp500_ndx100.py](examples/sp500_ndx100.py)
- [examples/timing.py](examples/timing.py)

</details>



This document introduces the fundamental concepts and terminology used throughout the cvxportfolio library. Understanding these core concepts is essential for effectively using the library for portfolio optimization and backtesting. For implementation details of specific components, see the corresponding pages in [Core Components](#2).

## Portfolio Optimization Framework

Cvxportfolio provides an object-oriented framework for portfolio optimization and backtesting. The library's design centers around a few key abstractions that interact to create a complete optimization system.

```mermaid
graph TD
    subgraph "Optimization Framework"
        MS["MarketSimulator"] --> |"executes"| P["Policy"]
        P --> |"makes decisions using"| OT["Objective Terms"]
        P --> |"respects"| C["Constraints"]
        MS --> |"uses"| MD["MarketData"]
        MS --> |"produces"| BR["BacktestResult"]
        
        OT --> |"includes"| RF["Returns Forecasts"]
        OT --> |"includes"| RM["Risk Models"]
        OT --> |"includes"| TC["Transaction Costs"]
        OT --> |"includes"| HC["Holding Costs"]
        
        MD --> |"serves"| HIST["Historical Data"]
        MD --> |"serves"| RT["Real-time Data"]
    end
```

Sources: [docs/index.rst:42-59](https://github.com/cvxgrp/cvxportfolio/blob/master/docs/index.rst), [docs/manual.rst:24-87](https://github.com/cvxgrp/cvxportfolio/blob/master/docs/manual.rst)

### Core System Components

The cvxportfolio framework consists of several interacting components that create a coherent portfolio optimization system:

1. **MarketSimulator**: Simulates the behavior of financial markets and executes portfolio policies against historical or real-time data.

2. **Policies**: Define how portfolio weights are allocated across assets. Includes both simple policies (like Uniform) and optimization-based policies (SinglePeriodOptimization and MultiPeriodOptimization).

3. **MarketData**: Provides historical or real-time data for backtesting and live trading. Supports multiple data sources, including Yahoo Finance, FRED, and user-provided data.

4. **Objective Terms**: Define the optimization goal as a combination of terms to maximize returns while minimizing risk and costs.

5. **Constraints**: Limit the feasible solutions space by imposing restrictions on portfolio composition.

6. **BacktestResult**: Encapsulates the results of backtests, providing comprehensive metrics and visualization tools.

Sources: [docs/index.rst:49-77](https://github.com/cvxgrp/cvxportfolio/blob/master/docs/index.rst), [docs/simulator.rst:19-64](https://github.com/cvxgrp/cvxportfolio/blob/master/docs/simulator.rst)

## Policies: Trading Strategy Formulations

Policies are the core decision-making components in cvxportfolio. They define how portfolio weights should be allocated across assets at each time step.

```mermaid
classDiagram
    class Policy {
        <<abstract base class>>
        +execute(t, current_weights, market_data)
    }
    
    Policy <|-- SimplePolicy
    Policy <|-- OptimizationPolicy
    
    SimplePolicy <|-- Hold
    SimplePolicy <|-- Uniform
    SimplePolicy <|-- AllCash
    SimplePolicy <|-- MarketBenchmark
    SimplePolicy <|-- RankAndLongShort
    
    OptimizationPolicy <|-- SinglePeriodOptimization
    OptimizationPolicy <|-- MultiPeriodOptimization
    
    class SimplePolicy {
        Non-optimization based policies
    }
    
    class OptimizationPolicy {
        Convex optimization based policies
        +objective: List
        +constraints: List
    }
    
    class SinglePeriodOptimization {
        Optimization for one time step
    }
    
    class MultiPeriodOptimization {
        Optimization with planning horizon
        +planning_horizon: int
    }
```

Sources: [docs/policies.rst:20-38](https://github.com/cvxgrp/cvxportfolio/blob/master/docs/policies.rst), [docs/index.rst:52-59](https://github.com/cvxgrp/cvxportfolio/blob/master/docs/index.rst)

### Simple Policies

Simple policies implement basic portfolio allocation strategies without using optimization:

- **Hold**: Maintains current portfolio weights
- **Uniform**: Equal allocation across all assets (1/n strategy)
- **AllCash**: Allocates all wealth to cash
- **MarketBenchmark**: Tracks a market benchmark's weights

### Optimization Policies

Optimization-based policies use convex optimization to determine optimal portfolio weights:

- **SinglePeriodOptimization (SPO)**: Optimizes for a single time period
- **MultiPeriodOptimization (MPO)**: Optimizes over multiple time periods with a planning horizon, using model predictive control principles

Sources: [docs/index.rst:51-59](https://github.com/cvxgrp/cvxportfolio/blob/master/docs/index.rst), [docs/manual.rst:298-404](https://github.com/cvxgrp/cvxportfolio/blob/master/docs/manual.rst)

## Objective Terms

Objective terms define the optimization goal for optimization-based policies. The objective function is constructed as a linear combination of these terms, with each term typically multiplied by a weight parameter (gamma).

```mermaid
graph TD
    subgraph "Objective Terms"
        OF["Objective Function"] --> |"maximizes"| RF["Returns Forecast"]
        OF --> |"minimizes"| RM["Risk Models"]
        OF --> |"minimizes"| TC["Transaction Costs"]
        OF --> |"minimizes"| HC["Holding Costs"]
        
        RF --> HMR["HistoricalMeanReturn"]
        
        RM --> FCOV["FullCovariance"]
        RM --> DCOV["DiagonalCovariance"]
        RM --> FMC["FactorModelCovariance"]
        RM --> WCR["WorstCaseRisk"]
        RM --> RFE["RiskForecastError"]
        
        TC --> STC["StocksTransactionCost"]
        TC --> TC_GEN["TransactionCost"]
        
        HC --> SHC["StocksHoldingCost"]
        HC --> HC_GEN["HoldingCost"]
        
        STC --> |"parameters"| LIN["a: linear impact"]
        STC --> |"parameters"| NONLIN["b: nonlinear impact"]
        STC --> |"parameters"| EXP["exponent: power term"]
    end
```

Sources: [docs/objective_terms.rst:20-28](https://github.com/cvxgrp/cvxportfolio/blob/master/docs/objective_terms.rst), [docs/costs.rst:29-42](https://github.com/cvxgrp/cvxportfolio/blob/master/docs/costs.rst), [docs/returns.rst:21-31](https://github.com/cvxgrp/cvxportfolio/blob/master/docs/returns.rst), [docs/risks.rst:21-50](https://github.com/cvxgrp/cvxportfolio/blob/master/docs/risks.rst)

### Returns Models

Returns models forecast expected returns for assets:

- **ReturnsForecast**: Represents expected returns for the next time period
- **ReturnsForecastError**: Penalizes uncertainty in returns forecasts

### Risk Models

Risk models quantify and penalize portfolio risk:

- **FullCovariance**: Full covariance matrix of asset returns
- **DiagonalCovariance**: Diagonal approximation of the covariance matrix
- **FactorModelCovariance**: Low-rank factor model of the covariance matrix
- **WorstCaseRisk**: Robust optimization for worst-case scenarios
- **RiskForecastError**: Penalizes uncertainty in risk model forecasts

### Cost Models

Cost models account for expenses associated with portfolio management:

- **Transaction Costs**: Costs incurred when trading assets
  - **StocksTransactionCost**: Specialized for stocks with linear and nonlinear impact terms
  - **TransactionCost**: Generic transaction cost model

- **Holding Costs**: Ongoing costs for maintaining positions
  - **StocksHoldingCost**: Specialized for stocks, includes fees on short positions
  - **HoldingCost**: Generic holding cost model

Sources: [docs/returns.rst:21-31](https://github.com/cvxgrp/cvxportfolio/blob/master/docs/returns.rst), [docs/risks.rst:21-50](https://github.com/cvxgrp/cvxportfolio/blob/master/docs/risks.rst), [docs/costs.rst:29-42](https://github.com/cvxgrp/cvxportfolio/blob/master/docs/costs.rst)

## Constraints

Constraints limit the feasible space of portfolio allocations. They are used in optimization-based policies to impose restrictions on the solution.

```mermaid
graph TD
    subgraph "Constraint Types"
        C["Constraints"] --> LO["LongOnly"]
        C --> LL["LeverageLimit"]
        C --> MN["MarketNeutral"]
        C --> DN["DollarNeutral"]
        C --> FN["FactorNeutral"]
        C --> MW["MinWeights"]
        C --> MWAT["MinWeightsAtTimes"]
        C --> MAXW["MaxWeights"]
        C --> MAXWAT["MaxWeightsAtTimes"]
        
        LO --> |"restricts"| W["Portfolio Weights"]
        LL --> |"restricts"| W
        MN --> |"restricts"| W
        DN --> |"restricts"| W
        FN --> |"restricts"| W
        MW --> |"restricts"| W
        MWAT --> |"restricts"| W
        MAXW --> |"restricts"| W
        MAXWAT --> |"restricts"| W
    end
```

Common constraints include:

- **LongOnly**: Restricts portfolio weights to be non-negative
- **LeverageLimit**: Limits the sum of absolute weights
- **MarketNeutral**: Requires zero net exposure to the market
- **DollarNeutral**: Requires that long and short positions sum to zero
- **FactorNeutral**: Enforces neutrality with respect to specified risk factors
- **MinWeights/MaxWeights**: Sets lower/upper bounds on weights
- **MinWeightsAtTimes/MaxWeightsAtTimes**: Sets weight bounds at specific times

Sources: [docs/manual.rst:57-63](https://github.com/cvxgrp/cvxportfolio/blob/master/docs/manual.rst), [examples/multiperiod_tcost.py:36-41](https://github.com/cvxgrp/cvxportfolio/blob/master/examples/multiperiod_tcost.py)

## Market Simulator and Backtesting

The market simulator is responsible for backtesting policies against historical data. It models the real-world execution of trading strategies.

```mermaid
sequenceDiagram
    participant UI as "User Interface"
    participant MS as "MarketSimulator"
    participant MD as "MarketData"
    participant P as "Policy"
    participant BR as "BacktestResult"
    
    UI->>MS: backtest(policy, start_time, end_time)
    loop For each time step
        MS->>MD: serve(time, universe)
        MD-->>MS: returns market data
        MS->>P: execute(time, weights, market_data)
        P-->>MS: new weights
        MS->>MS: simulate trades and costs
        MS->>BR: log_trading(time, ...)
    end
    MS->>BR: log_final()
    MS-->>UI: return BacktestResult
```

The backtesting process simulates the execution of a policy over a historical time period:

1. For each time step, the market simulator obtains market data for the current universe of assets
2. The policy is executed to determine target weights
3. The simulator models trades, applies transaction costs, and updates portfolio values
4. Results are logged in a BacktestResult object for analysis

The simulator supports:
- Single policy backtesting with `backtest()`
- Multiple parallel backtests with `backtest_many()`
- Hyperparameter optimization with `optimize_hyperparameters()`

Sources: [docs/simulator.rst:27-64](https://github.com/cvxgrp/cvxportfolio/blob/master/docs/simulator.rst), [docs/index.rst:71-76](https://github.com/cvxgrp/cvxportfolio/blob/master/docs/index.rst)

## Market Data

The MarketData component provides historical or real-time market data for simulation and optimization.

```mermaid
graph TD
    subgraph "Market Data Hierarchy"
        MD["MarketData"] --> UPMD["UserProvidedMarketData"]
        MD --> DMD["DownloadedMarketData"]
        
        DMD --> |"downloads"| YF["YahooFinance"]
        DMD --> |"downloads"| FRED["Fred"]
        
        YF --> |"provides"| PRICE["Price Data"]
        YF --> |"provides"| VOL["Volume Data"]
        FRED --> |"provides"| RF["Risk-Free Rates"]
        
        MD --> |"serves"| RET["Returns"]
        MD --> |"serves"| PRC["Prices"]
        MD --> |"serves"| VOL2["Volumes"]
        MD --> |"serves"| UNI["Universe"]
    end
```

Key market data concepts:

1. **MarketData**: Base class for all data sources
   - **UserProvidedMarketData**: Uses user-supplied data for simulation
   - **DownloadedMarketData**: Downloads data from online sources

2. **Data Sources**:
   - **YahooFinance**: Downloads stock price and volume data
   - **Fred**: Downloads economic data, including risk-free rates

3. **Data Types**:
   - **Returns**: Asset returns between consecutive time periods
   - **Prices**: Asset prices at each time point
   - **Volumes**: Trading volumes at each time point
   - **Universe**: The set of available assets at each time point

Sources: [docs/data.rst:18-68](https://github.com/cvxgrp/cvxportfolio/blob/master/docs/data.rst), [docs/index.rst:61-66](https://github.com/cvxgrp/cvxportfolio/blob/master/docs/index.rst)

## Multi-Period Optimization

Multi-period optimization (MPO) is a key concept in cvxportfolio, based on model predictive control principles. It optimizes portfolio weights over a planning horizon, accounting for future expected returns, risks, and costs.

```mermaid
graph LR
    subgraph "Multi-Period Optimization"
        T0["Current Time t"] --> |"execute"| W0["Weights w_t"]
        T0 --> |"plan"| T1["Time t+1"]
        T0 --> |"plan"| T2["Time t+2"]
        T0 --> |"plan"| TH["Time t+H-1"]
        
        T1 --> |"plan"| W1["Weights w_t+1"]
        T2 --> |"plan"| W2["Weights w_t+2"]
        TH --> |"plan"| WH["Weights w_t+H-1"]
        
        W0 --> |"implement"| IMPL["Implementation"]
        W1 --> |"discard"| DISC["Discarded"]
        W2 --> |"discard"| DISC
        WH --> |"discard"| DISC
    end
```

The MPO model solves this optimization problem at each time t:

```
maximize ∑_{τ=t}^{t+H-1} [r^T_τ w_τ - γ_risk ψ_τ(w_τ) - γ_hold φ^hold_τ(w_τ) - γ_trade φ^trade_τ(w_τ - w_{τ-1})]
subject to 1^T w = 1, w_τ - w_{τ-1} ∈ Z_τ, w_τ ∈ W_τ, for τ = t, ..., t+H-1
```

Where:
- H is the planning horizon (number of periods to plan ahead)
- r_τ is the forecast returns at time τ
- ψ_τ(w_τ) is the risk model
- φ^hold_τ(w_τ) is the holding cost model
- φ^trade_τ(w_τ - w_{τ-1}) is the transaction cost model
- γ's are weight parameters (hyperparameters)
- Z_τ and W_τ are constraint sets for trades and weights

Only the first set of weights (w_t) is implemented, then the process repeats at the next time step (model predictive control).

Sources: [docs/manual.rst:297-404](https://github.com/cvxgrp/cvxportfolio/blob/master/docs/manual.rst), [examples/multiperiod_tcost.py:30-44](https://github.com/cvxgrp/cvxportfolio/blob/master/examples/multiperiod_tcost.py)

## Forecasting Models

Forecasters estimate parameters used in optimization, such as expected returns and covariance matrices, based on historical data.

```mermaid
graph TD
    subgraph "Forecasting System"
        BF["BaseForecast"] --> HMR["HistoricalMeanReturn"]
        BF --> HMV["HistoricalMeanVolume"]
        BF --> HV["HistoricalVariance"]
        BF --> HSD["HistoricalStandardDeviation"]
        BF --> HME["HistoricalMeanError"]
        BF --> HFC["HistoricalFactorizedCovariance"]
        BF --> HLRC["HistoricalLowRankCovarianceSVD"]
        
        HMR --> |"provides"| RF["Returns Forecast"]
        HV --> |"provides"| COV["Covariance Estimate"]
        HSD --> |"provides"| VOL["Volatility Estimate"]
        HFC --> |"provides"| FCOV["Factorized Covariance"]
        HLRC --> |"provides"| LRCOV["Low-Rank Covariance"]
    end
```

Key forecasters include:

- **HistoricalMeanReturn**: Estimates expected returns based on historical average returns
- **HistoricalVariance**: Estimates asset variance from historical returns
- **HistoricalStandardDeviation**: Estimates asset volatility from historical returns
- **HistoricalFactorizedCovariance**: Computes a factorized representation of the covariance matrix
- **HistoricalLowRankCovarianceSVD**: Creates a low-rank approximation of the covariance matrix using SVD

Forecasters can be used implicitly (as defaults for objective terms) or explicitly passed to objective terms.

Sources: [docs/forecasts.rst:18-64](https://github.com/cvxgrp/cvxportfolio/blob/master/docs/forecasts.rst), [docs/manual.rst:74-87](https://github.com/cvxgrp/cvxportfolio/blob/master/docs/manual.rst)

## Backtest Results

The BacktestResult class encapsulates the results of a backtest, providing comprehensive metrics and visualization tools.

| Property | Description |
|----------|-------------|
| `v` | Portfolio value over time |
| `w` | Portfolio weights over time |
| `h_plus` | Holdings (quantities) over time |
| `returns` | Portfolio returns over time |
| `growth_rates` | Portfolio growth rates over time |
| `leverage` | Portfolio leverage over time |
| `turnover` | Portfolio turnover over time |
| `volatility` | Portfolio return volatility |
| `sharpe_ratio` | Sharpe ratio (annualized excess return / annualized excess volatility) |
| `information_ratio` | Information ratio (annualized active return / annualized active volatility) |
| `drawdown` | Maximum portfolio drawdown |
| `policy_times` | Time spent in policy execution |
| `simulator_times` | Time spent in simulator calculations |

The BacktestResult provides methods for:
- Printing summary statistics with `print(result)`
- Visualizing portfolio performance with `result.plot()`
- Analyzing execution times with `result.times_plot()`

Sources: [docs/result.rst:19-118](https://github.com/cvxgrp/cvxportfolio/blob/master/docs/result.rst), [docs/index.rst:74-76](https://github.com/cvxgrp/cvxportfolio/blob/master/docs/index.rst)

## Data Passing Conventions

Cvxportfolio uses a flexible system for passing data to various components. Understanding these conventions is essential for effective use of the library.

| Data Format | Description | Use Case |
|-------------|-------------|----------|
| Python scalar | Value constant for all assets and times | Simple parameters like `LeverageLimit(3)` |
| Pandas Series (with asset index) | Values varying by asset, constant in time | Asset-specific parameters |
| Pandas Series (with datetime index) | Values varying in time, constant across assets | Time-varying parameters |
| Pandas DataFrame | Values varying by both asset and time | Complete historical data |
| Pandas DataFrame (multi-dimensional) | Multi-dimensional data for factor models | Factor exposures, factor covariances |
| Numpy arrays | Simple constant data | Basic parameters (limited use) |

Key concepts when passing data:
- Timestamps must match those used by the market data server
- Asset names should include all assets that appear in a backtest
- Missing values (`np.nan`) are not allowed in accessed data
- The cash account is typically included as the last element in many internal vectors

Sources: [docs/manual.rst:91-296](https://github.com/cvxgrp/cvxportfolio/blob/master/docs/manual.rst)

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cvxportfolio/costs.py](cvxportfolio/costs.py)
- [cvxportfolio/estimator.py](cvxportfolio/estimator.py)
- [cvxportfolio/policies.py](cvxportfolio/policies.py)
- [cvxportfolio/result.py](cvxportfolio/result.py)
- [cvxportfolio/returns.py](cvxportfolio/returns.py)
- [cvxportfolio/risks.py](cvxportfolio/risks.py)
- [cvxportfolio/simulator.py](cvxportfolio/simulator.py)
- [cvxportfolio/tests/test_simulator.py](cvxportfolio/tests/test_simulator.py)
- [docs/costs.rst](docs/costs.rst)
- [docs/data.rst](docs/data.rst)
- [docs/estimators.rst](docs/estimators.rst)
- [docs/forecasts.rst](docs/forecasts.rst)
- [docs/index.rst](docs/index.rst)
- [docs/internals.rst](docs/internals.rst)
- [docs/manual.rst](docs/manual.rst)
- [docs/objective_terms.rst](docs/objective_terms.rst)
- [docs/policies.rst](docs/policies.rst)
- [docs/result.rst](docs/result.rst)
- [docs/returns.rst](docs/returns.rst)
- [docs/risks.rst](docs/risks.rst)
- [docs/simulator.rst](docs/simulator.rst)

</details>



This page provides an overview of the core components that make up the cvxportfolio framework, explaining their purpose and how they interact to enable portfolio optimization and backtesting. For more detailed information on specific components, see the pages for [Simulator](#2.1), [Policies](#2.2), [Market Data](#2.3), [Objective Terms](#2.4), and [Constraints](#2.5).

## System Architecture Overview

The cvxportfolio library consists of several key components that work together to provide a comprehensive framework for portfolio optimization and backtesting:

```mermaid
graph TD
    subgraph "Core Components"
        S["Simulator"] --> P["Policies"]
        S --> MD["Market Data"]
        S --> R["Results"]
        P --> OT["Objective Terms"]
        P --> C["Constraints"]
        OT --> RM["Returns Models"]
        OT --> RK["Risk Models"]
        OT --> TC["Transaction Costs"]
        OT --> HC["Holding Costs"]
    end
```

Sources: [cvxportfolio/simulator.py:35-42](), [cvxportfolio/policies.py:35-36](), [cvxportfolio/risks.py:35-37](), [cvxportfolio/costs.py:35-48](), [cvxportfolio/returns.py:35-37](), [cvxportfolio/result.py:35-51]()

## Simulator

The simulator is the central component that orchestrates the backtesting process. It is responsible for loading historical market data, executing trading policies, applying trading costs, tracking portfolio performance, and generating results.

### Simulator Class Hierarchy

```mermaid
graph TD
    subgraph "Simulator Classes"
        MS["MarketSimulator"] --> SMS["StockMarketSimulator"]
    end
```

Sources: [cvxportfolio/simulator.py:70-803](), [cvxportfolio/simulator.py:803-866]()

- `MarketSimulator`: The base simulator class that implements the core simulation logic
- `StockMarketSimulator`: A specialized simulator for stock markets with realistic default costs and parameters

### Key Simulator Methods

```mermaid
graph LR
    subgraph "Simulator Methods"
        BT["backtest()"] --- "Run a single backtest"
        BTM["backtest_many()"] --- "Run multiple backtests (can be parallelized)"
        OH["optimize_hyperparameters()"] --- "Optimize policy hyperparameters"
        S["simulate()"] --- "Core simulation function for one time step"
    end
```

Sources: [cvxportfolio/simulator.py:652-680](), [cvxportfolio/simulator.py:690-797](), [cvxportfolio/simulator.py:548-649](), [cvxportfolio/simulator.py:232-367]()

The simulator processes a backtest through the following sequence:

```mermaid
flowchart TD
    Load["Load Market Data"] --> Init["Initialize Policy"]
    Init --> Loop["Loop Through Time"]
    Loop --> Exec["Execute Policy"]
    Exec --> Apply["Apply Costs"]
    Apply --> Update["Update Portfolio"]
    Update --> Next["Next Time Step"]
    Next --> |If more time steps|Loop
    Next --> |End of simulation|Result["Generate Results"]
```

Sources: [cvxportfolio/simulator.py:414-488](), [cvxportfolio/simulator.py:232-367]()

## Policies

Policies define the trading strategies that determine how to allocate a portfolio across different assets at each point in time.

### Policy Class Hierarchy

```mermaid
graph TD
    P["Policy (Base Class)"] --> SP["Simple Policies"]
    P --> OP["Optimization Policies"]
    
    SP --> Hold["Hold"]
    SP --> AC["AllCash"]
    SP --> Unif["Uniform"]
    SP --> MB["MarketBenchmark"]
    SP --> FW["FixedWeights"]
    SP --> PR["PeriodicRebalance"]
    
    OP --> SPO["SinglePeriodOptimization"]
    OP --> MPO["MultiPeriodOptimization"]
```

Sources: [cvxportfolio/policies.py:74-184](), [cvxportfolio/policies.py:186-202](), [cvxportfolio/policies.py:203-245](), [cvxportfolio/policies.py:246-317](), [cvxportfolio/policies.py:555-594](), [cvxportfolio/policies.py:673-776]()

#### Simple Policies
- `Hold`: Maintain the initial portfolio without trading
- `AllCash`: Allocate all capital to cash
- `Uniform`: Equal allocation across all assets
- `MarketBenchmark`: Market-weighted allocation
- `FixedWeights`: Rebalance to specified target weights
- `PeriodicRebalance`: Rebalance to target weights at specified intervals

#### Optimization-Based Policies
- `SinglePeriodOptimization`: Optimize portfolio for a single time period
- `MultiPeriodOptimization`: Optimize portfolio over multiple future time periods

For optimization-based policies, users specify:
- An objective function to maximize (constructed from objective terms)
- A list of constraints that must be satisfied

```mermaid
flowchart TD
    subgraph "Example Policy Construction"
        Obj["Objective = ReturnsForecast() - 0.5 * FullCovariance()"]
        Con["Constraints = [LongOnly(), LeverageLimit(1)]"]
        SPO["policy = SinglePeriodOptimization(Objective, Constraints)"]
        
        Obj --> SPO
        Con --> SPO
    end
```

Sources: [cvxportfolio/policies.py:673-776]()

## Market Data

Market data provides the historical data used for simulation and portfolio optimization.

### Market Data Class Hierarchy

```mermaid
graph TD
    MD["MarketData (Base Class)"] --> DMD["DownloadedMarketData"]
    MD --> UPMD["UserProvidedMarketData"]
    
    DMD --> YF["YahooFinance"]
    DMD --> FRED["FRED"]
```

Sources: [cvxportfolio/simulator.py:62-66]()

- `MarketData`: Abstract base class defining the interface for market data
- `DownloadedMarketData`: Data downloaded from public sources (Yahoo Finance, FRED)
- `UserProvidedMarketData`: Data provided by the user (custom dataframes)

The market data includes:
- Returns: Historical asset returns
- Volumes: Historical trading volumes
- Prices: Historical asset prices
- Cash Returns: Returns on cash (risk-free rate)

## Objective Terms

Objective terms are components used to build the objective function in optimization-based policies. All objective terms derive from the `Cost` base class.

### Objective Term Class Hierarchy

```mermaid
graph TD
    C["Cost (Base Class)"]
    
    C --> RM["Returns Models"]
    C --> RK["Risk Models"]
    C --> TC["Transaction Costs"]
    C --> HC["Holding Costs"]
    
    RM --> RF["ReturnsForecast"]
    RM --> CR["CashReturn"]
    
    RK --> FC["FullCovariance"]
    RK --> DC["DiagonalCovariance"]
    RK --> FMC["FactorModelCovariance"]
    RK --> WCR["WorstCaseRisk"]
    
    TC --> TCG["TransactionCost"]
    TC --> STCG["StocksTransactionCost"]
    
    HC --> HCG["HoldingCost"]
    HC --> SHCG["StocksHoldingCost"]
```

Sources: [cvxportfolio/costs.py:98-175](), [cvxportfolio/returns.py:115-237](), [cvxportfolio/returns.py:52-112](), [cvxportfolio/risks.py:66-150](), [cvxportfolio/risks.py:222-292](), [cvxportfolio/risks.py:294-437](), [cvxportfolio/costs.py:644-792](), [cvxportfolio/costs.py:515-643]()

#### Returns Models
- `ReturnsForecast`: Forecast future returns based on historical data or user-provided forecasts
- `CashReturn`: Model returns from cash/risk-free positions

#### Risk Models
- `FullCovariance`: Full covariance matrix for risk modeling
- `DiagonalCovariance`: Diagonal (variance-only) risk model
- `FactorModelCovariance`: Factor-based covariance model
- `WorstCaseRisk`: Worst-case risk modeling across multiple risk models

#### Transaction Costs
- `TransactionCost`: Generic transaction cost model
- `StocksTransactionCost`: Specialized transaction cost model for stock markets

#### Holding Costs
- `HoldingCost`: Generic holding cost model (e.g., borrowing fees, dividends)
- `StocksHoldingCost`: Specialized holding cost model for stock markets

## Results

The results of a simulation are stored in a `BacktestResult` object, which provides methods for analyzing and visualizing portfolio performance.

```mermaid
graph TD
    BR["BacktestResult"]
    
    BR --> Metrics["Performance Metrics"]
    BR --> Plots["Visualization Methods"]
    BR --> Data["Trading Data"]
    
    Metrics --> AR["annualized_average_return"]
    Metrics --> V["volatility"]
    Metrics --> SR["sharpe_ratio"]
    Metrics --> DD["drawdown"]
    
    Plots --> P["plot()"]
    Plots --> TP["times_plot()"]
    
    Data --> W["w (weights)"]
    Data --> H["h (holdings)"]
    Data --> U["u (trades)"]
    Data --> C["costs"]
```

Sources: [cvxportfolio/result.py:88-142](), [cvxportfolio/simulator.py:427-487]()

The `BacktestResult` provides:
- Performance metrics (returns, volatility, Sharpe ratio, drawdown)
- Visualization methods for portfolio performance
- Access to detailed trading data (weights, holdings, trades, costs)

## System Workflow

The following sequence diagram illustrates how the core components interact in a typical backtest:

```mermaid
sequenceDiagram
    participant User
    participant Simulator
    participant Policy
    participant MarketData
    participant Result
    
    User->>Simulator: Create Simulator with Market Data
    User->>Policy: Create Policy with Objectives and Constraints
    User->>Simulator: backtest(policy, start_time, end_time)
    
    Simulator->>MarketData: Load Data for time range
    
    loop For each time step
        Simulator->>MarketData: serve(t)
        MarketData-->>Simulator: past_returns, current_returns, etc.
        
        Simulator->>Policy: values_in_time(t, data)
        Policy-->>Simulator: trading weights
        
        Simulator->>Simulator: Execute trades and apply costs
        Simulator->>Simulator: Update portfolio
    end
    
    Simulator->>Result: Create BacktestResult
    Simulator-->>User: Return BacktestResult
    
    User->>Result: Compute metrics or plot results
```

Sources: [cvxportfolio/simulator.py:414-488](), [cvxportfolio/simulator.py:652-680]()

## Estimator Framework

The cvxportfolio library uses an estimator framework to manage component evaluation, data handling, and optimization.

```mermaid
graph TD
    E["Estimator"] --> DE["DataEstimator"]
    E --> SE["SimulatorEstimator"]
    E --> CE["CvxpyExpressionEstimator"]
    
    SE --> SC["SimulatorCost"]
    CE --> C["Cost"]
    
    C --> RF["ReturnsForecast"]
    C --> RK["Risk Models"]
    C --> TC["Transaction Costs"]
    C --> HC["Holding Costs"]
```

Sources: [cvxportfolio/estimator.py:32-269](), [cvxportfolio/estimator.py:272-349](), [cvxportfolio/costs.py:98-175]()

The estimator framework enables:
- Recursive evaluation of nested components
- Consistent data handling across different components
- Translation between optimization and simulation contexts
- Time-consistent evaluation across multiple periods

This unified framework is what allows the various components to work together seamlessly, with each component able to focus on its specific task while relying on the consistent interface provided by the estimator framework.

---

# Page: Simulator

# Simulator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cvxportfolio/costs.py](cvxportfolio/costs.py)
- [cvxportfolio/estimator.py](cvxportfolio/estimator.py)
- [cvxportfolio/policies.py](cvxportfolio/policies.py)
- [cvxportfolio/result.py](cvxportfolio/result.py)
- [cvxportfolio/returns.py](cvxportfolio/returns.py)
- [cvxportfolio/risks.py](cvxportfolio/risks.py)
- [cvxportfolio/simulator.py](cvxportfolio/simulator.py)
- [cvxportfolio/tests/__main__.py](cvxportfolio/tests/__main__.py)
- [cvxportfolio/tests/test_result.py](cvxportfolio/tests/test_result.py)
- [cvxportfolio/tests/test_simulator.py](cvxportfolio/tests/test_simulator.py)
- [examples/__init__.py](examples/__init__.py)
- [examples/case_shiller.py](examples/case_shiller.py)
- [examples/dow30.py](examples/dow30.py)
- [examples/hello_world.py](examples/hello_world.py)
- [examples/multiperiod_tcost.py](examples/multiperiod_tcost.py)
- [examples/sp500_ndx100.py](examples/sp500_ndx100.py)
- [examples/strategies/marketneutral_daily.py](examples/strategies/marketneutral_daily.py)
- [examples/strategies/marketneutral_daily_hyper_parameters.json](examples/strategies/marketneutral_daily_hyper_parameters.json)
- [examples/timing.py](examples/timing.py)

</details>



The Simulator system in cvxportfolio is responsible for backtesting trading policies against historical market data. It models trading activity on financial markets, simulating what would have been the realized performance of a trading policy if it had been run in the market in the past. This page explains the simulator's architecture, functionality, and usage.

For information about trading policies, see [Policies](#2.2). For details on market data, see [Market Data](#2.3).

## Overview

The simulator system, implemented primarily through the `MarketSimulator` and specialized `StockMarketSimulator` classes, sits at the center of the cvxportfolio framework. It connects market data, trading policies, and the various costs associated with trading to produce realistic backtest results.

```mermaid
graph TD
    subgraph "Simulator System"
        MS["MarketSimulator"] --> SMS["StockMarketSimulator"]
        MS --> BT["backtest()"]
        MS --> BTM["backtest_many()"]
        MS --> OHP["optimize_hyperparameters()"]
        MS --> SIM["simulate()"]
    end

    subgraph "Inputs"
        MD["MarketData"] --> MS
        P["Policy"] --> MS
        H["Initial Holdings"] --> MS
        C["Cost Models"] --> MS
    end

    subgraph "Outputs"
        MS --> BR["BacktestResult"]
    end
```

Sources: [cvxportfolio/simulator.py:65-802](). This encompasses the main `MarketSimulator` class and its key methods.

## Key Classes

### MarketSimulator

`MarketSimulator` is the base class for financial market simulation. It provides the core functionality for simulating trading, backtesting policies, and optimizing hyperparameters.

```mermaid
classDiagram
    class MarketSimulator {
        +market_data
        +costs
        +round_trades
        +max_fraction_liquidity
        +reject_trades_below
        +simulate()
        +backtest()
        +backtest_many()
        +optimize_hyperparameters()
    }
    class StockMarketSimulator {
        +universe
        +costs
        +round_trades
        +max_fraction_liquidity
    }
    MarketSimulator <|-- StockMarketSimulator
```

Sources: [cvxportfolio/simulator.py:70-169](). This shows the `MarketSimulator` class definition and its parameters.

### StockMarketSimulator

`StockMarketSimulator` is a specialized version of `MarketSimulator` for stock markets. It has stock-specific default costs and parameters that make it easier to use for stock market simulations.

Sources: [cvxportfolio/simulator.py:803-865](). This shows the `StockMarketSimulator` class definition and its specialized parameters.

## Simulation Process

The simulator's core functionality is implemented in the `simulate` method, which simulates one trading period. This method is then used by `backtest` and `backtest_many` to run full simulations over a time period.

```mermaid
sequenceDiagram
    participant S as Simulator
    participant MD as MarketData
    participant P as Policy
    participant C as Costs
    participant BR as BacktestResult
    
    S->>MD: Get trading universe and calendar
    S->>P: Initialize policy with universe and calendar
    S->>BR: Create BacktestResult
    
    loop For each trading period
        S->>MD: serve(t) ← Get returns, volumes, prices
        S->>P: Get target weights
        S->>S: Compute trades (u)
        S->>S: Apply constraints (rounding, liquidity)
        S->>S: Calculate post-trade holdings (h_plus)
        S->>C: Calculate realized costs
        S->>S: Update holdings with costs and returns
        S->>BR: Log trading results
    end
    
    S->>BR: Log final results
    S->>S: Return BacktestResult
```

Sources: [cvxportfolio/simulator.py:232-367](). The `simulate` method showing one trading period's logic.
[cvxportfolio/simulator.py:414-488](). The `_backtest` method showing the full backtesting loop.

### The `simulate` Method

The `simulate` method is the core of the simulation process. It takes the current time, holdings, policy, and market data for one trading period and simulates the trading activity:

1. Get the current portfolio value and weights
2. Evaluate the policy to get target weights
3. Calculate trade weights (z) and trade values (u)
4. Apply trade constraints (rounding, liquidity)
5. Calculate post-trade holdings
6. Apply costs to the holdings
7. Update the holdings with market returns
8. Return the updated holdings and trading information

Sources: [cvxportfolio/simulator.py:232-367](). The `simulate` method implementation.

### The Backtesting Process

The backtesting process, implemented in the `backtest` and `_backtest` methods, runs the simulation over a time period:

1. Initialize the policy with the universe and trading calendar
2. For each period in the trading calendar:
   - Get market data for the period
   - Run the simulation for one period
   - Log the trading results
   - If the portfolio goes bankrupt, end the simulation
3. Return the BacktestResult with all trading data and metrics

Sources: [cvxportfolio/simulator.py:414-488](). The `_backtest` method showing the full backtesting logic.
[cvxportfolio/simulator.py:652-684](). The `backtest` method which is the public API for running a backtest.

## Features and Options

### Cost Models

The simulator applies cost models to make the simulation more realistic. These costs include:

1. **Transaction Costs**: Costs associated with trading, like bid-ask spreads and market impact
2. **Holding Costs**: Costs of holding positions, like borrow fees for short positions

The simulator applies these costs in each trading period, deducting them from the cash account.

Sources: [cvxportfolio/costs.py:284-879](). The various cost models implemented for simulation.

### Trading Constraints

The simulator enforces several trading constraints for realism:

1. **Rounding Trades**: Round trades to integer numbers of shares
2. **Liquidity Limits**: Cap trades to a fraction of available market liquidity
3. **Minimum Trade Size**: Reject trades below a certain size

Sources: [cvxportfolio/simulator.py:206-231](). The `_round_trade_vector` method.
[cvxportfolio/simulator.py:289-331](). The code that applies trade constraints.

### Universe Changes

The simulator can handle changing universes during a backtest, such as when assets are added or removed from the market:

```mermaid
graph TD
    subgraph "Universe Change Handling"
        DU["Detect Universe Change"] --> FP["Finalize Policy with Old Universe"]
        FP --> AH["Adjust Holdings for New Universe"]
        AH --> IP["Initialize Policy with New Universe"]
    end
```

When the universe changes:
1. Finalize policy with the old universe
2. Adjust holdings for the new universe (add new assets with 0 holdings, liquidate removed assets to cash)
3. Initialize policy with the new universe

Sources: [cvxportfolio/simulator.py:490-540](). The `_adjust_h_new_universe` method.

## Advanced Features

### Parallel Backtesting

The `backtest_many` method runs multiple backtests in parallel, which is useful for comparing different policies or running hyperparameter optimization:

```mermaid
graph TD
    subgraph "Parallel Backtesting"
        BTM["backtest_many()"] --> CB["Create Worker Pool"]
        CB --> MB["Map _worker to policies"]
        MB --> WBT["_worker runs _backtest"]
        WBT --> CR["Collect Results"]
    end
```

Sources: [cvxportfolio/simulator.py:690-796](). The `backtest_many` method implementation.

### Hyperparameter Optimization

The `optimize_hyperparameters` method automatically tunes policy hyperparameters to maximize a backtest objective:

```mermaid
flowchart TD
    subgraph "Hyperparameter Optimization"
        OHP["optimize_hyperparameters()"] --> IBT["Initial Backtest"]
        IBT --> EO["Evaluate Objective"]
        EO --> loop["Loop until convergence"]
        loop --> TP["Try Parameter Changes"]
        TP --> BTP["Backtest Parameter Combinations"]
        BTP --> CO["Compare Objectives"]
        CO --> BO["Select Best Parameters"]
        BO --> loop
    end
```

Sources: [cvxportfolio/simulator.py:547-649](). The `optimize_hyperparameters` method implementation.

## Usage Examples

Here's how to use the simulator for a simple backtest:

```python
# Create a simulator with stock market settings
simulator = cvx.StockMarketSimulator(['AAPL', 'MSFT', 'GOOG'])

# Create a policy
policy = cvx.SinglePeriodOptimization(
    cvx.ReturnsForecast() - 0.5 * cvx.FullCovariance(),
    [cvx.LongOnly(), cvx.LeverageLimit(1)]
)

# Run the backtest
result = simulator.backtest(policy, start_time='2020-01-01', end_time='2021-01-01')

# Analyze the results
print(result)
result.plot()
```

Sources: [examples/hello_world.py:30-76](). Example usage of the simulator with a policy.
[examples/timing.py:109-147](). Example showing simulator performance characteristics.

## Integration with Other Components

The simulator integrates closely with other core components of the cvxportfolio system:

```mermaid
graph TD
    subgraph "System Integration"
        S["Simulator"] -->|"Uses"| MD["MarketData"]
        S -->|"Evaluates"| P["Policy"]
        S -->|"Applies"| C["Costs"]
        S -->|"Produces"| BR["BacktestResult"]
        
        MD -->|"Returns, Volumes, Prices"| S
        P -->|"Target Weights"| S
        C -->|"Trading and Holding Costs"| S
        S -->|"Trading History, Metrics"| BR
    end
```

Sources: [cvxportfolio/simulator.py:65-802](). The `MarketSimulator` class showing interactions with other components.

## Conclusion

The Simulator system is the core engine of cvxportfolio's backtesting functionality. It provides a realistic environment for testing trading policies against historical market data, including realistic costs and constraints. The flexible architecture allows for various extensions and customizations to meet specific research and trading needs.

---

# Page: Policies

# Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cvxportfolio/costs.py](cvxportfolio/costs.py)
- [cvxportfolio/estimator.py](cvxportfolio/estimator.py)
- [cvxportfolio/policies.py](cvxportfolio/policies.py)
- [cvxportfolio/result.py](cvxportfolio/result.py)
- [cvxportfolio/returns.py](cvxportfolio/returns.py)
- [cvxportfolio/risks.py](cvxportfolio/risks.py)
- [cvxportfolio/simulator.py](cvxportfolio/simulator.py)
- [cvxportfolio/tests/test_simulator.py](cvxportfolio/tests/test_simulator.py)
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

</details>



Policies are at the heart of the cvxportfolio framework, representing trading strategies that determine how a portfolio should be allocated over time. This page documents the different types of policies available in cvxportfolio, their structure, and how to use them. For information about executing these policies in backtests, see [Simulator](#2.1).

## Policy Architecture

In cvxportfolio, all policies inherit from the `Policy` base class, which defines the common interface for trading strategies. Policies make decisions based on market data, current portfolio state, and their internal algorithms to generate trading instructions.

```mermaid
classDiagram
    class Policy {
        +execute(h, market_data, t=None)
        +values_in_time(current_weights, ...)
        +values_in_time_recursive(...)
    }
    
    Policy <|-- Hold
    Policy <|-- AllCash
    Policy <|-- MarketBenchmark
    Policy <|-- RankAndLongShort
    Policy <|-- FixedTrades
    Policy <|-- ProportionalTradeToTargets
    Policy <|-- FixedWeights
    Policy <|-- AdaptiveRebalance
    Policy <|-- SinglePeriodOptimization
    Policy <|-- MultiPeriodOptimization
    
    FixedWeights <|-- Uniform
    FixedWeights <|-- PeriodicRebalance
    ProportionalTradeToTargets <|-- ProportionalRebalance
    
    class Hold {
        +values_in_time(current_weights, ...)
    }
    
    class AllCash {
        +initialize_estimator(universe, ...)
        +values_in_time(...)
        +finalize_estimator(...)
    }
    
    class SinglePeriodOptimization {
        +__init__(objective, constraints=(), ...)
        +initialize_estimator(universe, trading_calendar, ...)
        +values_in_time(t, ...)
    }
    
    class MultiPeriodOptimization {
        +__init__(objective, constraints=(), planning_horizon=None, ...)
        +initialize_estimator(universe, trading_calendar, ...)
        +values_in_time(t, ...)
    }
```

Sources: [cvxportfolio/policies.py:74-184](), [cvxportfolio/estimator.py:32-270]()

### Core Policy Interface

The `Policy` base class defines the interface that all policies must implement:

```mermaid
sequenceDiagram
    participant User
    participant Policy
    participant MarketSimulator
    
    User->>Policy: Create policy
    User->>MarketSimulator: Create simulator
    User->>MarketSimulator: backtest(policy, ...)
    
    MarketSimulator->>Policy: initialize_estimator_recursive(universe, trading_calendar)
    loop For each timestamp t
        MarketSimulator->>Policy: values_in_time_recursive(t, current_weights, ...)
        Policy-->>MarketSimulator: target weights
        MarketSimulator->>MarketSimulator: simulate(t, h, policy, ...)
    end
    MarketSimulator->>Policy: finalize_estimator_recursive()
    MarketSimulator-->>User: BacktestResult
    
    User->>Policy: execute(h, market_data, t)
    Policy-->>User: u, t, shares_traded
```

Sources: [cvxportfolio/policies.py:74-184](), [cvxportfolio/simulator.py:232-367](), [cvxportfolio/simulator.py:369-414](), [cvxportfolio/simulator.py:414-488]()

## Simple Policies

Simple policies implement straightforward strategies without optimization.

### Hold

The `Hold` policy simply maintains the current portfolio weights without trading.

```python
# Example usage
policy = cvx.Hold()
```

Sources: [cvxportfolio/policies.py:186-202]()

### AllCash

The `AllCash` policy liquidates all positions and holds only cash.

```python
# Example usage
policy = cvx.AllCash()
```

Sources: [cvxportfolio/policies.py:203-245]()

### Uniform

The `Uniform` policy allocates wealth equally among all non-cash assets.

```python
# Example usage 
policy = cvx.Uniform(leverage=1)  # Default leverage=1 for standard 1/n allocation
```

Sources: [cvxportfolio/policies.py:555-594]()

### MarketBenchmark

The `MarketBenchmark` policy allocates according to market weights, approximated by average traded volumes.

```python
# Example usage
policy = cvx.MarketBenchmark()
```

Sources: [cvxportfolio/policies.py:246-317]()

## Trade Execution Policies

These policies focus on specific trade execution strategies.

### FixedTrades

Executes a predefined set of trades at each period.

```python
# Example usage
trades_weights = pd.Series([0.1, -0.1, 0], index=['AAPL', 'MSFT', 'USDOLLAR'])
policy = cvx.FixedTrades(trades_weights)
```

Sources: [cvxportfolio/policies.py:450-500]()

### FixedWeights

Trades to achieve predefined target weights.

```python
# Example usage
target_weights = pd.Series([0.5, 0.3, 0.2], index=['AAPL', 'MSFT', 'USDOLLAR'])
policy = cvx.FixedWeights(target_weights)
```

Sources: [cvxportfolio/policies.py:502-552]()

## Rebalancing Policies

These policies implement different rebalancing strategies.

### PeriodicRebalance

Rebalances the portfolio to a target weight vector at specified times.

```python
# Example usage
target = pd.Series([0.5, 0.3, 0.2], index=['AAPL', 'MSFT', 'USDOLLAR'])
rebalancing_times = pd.DatetimeIndex(['2023-01-01', '2023-04-01', '2023-07-01', '2023-10-01'])
policy = cvx.PeriodicRebalance(target, rebalancing_times)
```

Sources: [cvxportfolio/policies.py:595-611]()

### ProportionalRebalance

Trades proportionally over time to reach a target at specified dates.

```python
# Example usage
target = pd.Series([0.5, 0.3, 0.2], index=['AAPL', 'MSFT', 'USDOLLAR'])
target_times = pd.DatetimeIndex(['2023-01-31', '2023-04-30', '2023-07-31', '2023-10-31'])
policy = cvx.ProportionalRebalance(target, target_times)
```

Sources: [cvxportfolio/policies.py:613-628]()

### AdaptiveRebalance

Rebalances only when portfolio weights deviate significantly from targets.

```python
# Example usage
target = pd.Series([0.5, 0.3, 0.2], index=['AAPL', 'MSFT', 'USDOLLAR'])
policy = cvx.AdaptiveRebalance(target, tracking_error=0.05)
```

Sources: [cvxportfolio/policies.py:630-671]()

## Ranking Policy

### RankAndLongShort

Ranks assets by a signal, goes long on the highest-ranked assets and short on the lowest-ranked.

```python
# Example usage
signal = pd.DataFrame(...)  # Signal values for each asset over time
policy = cvx.RankAndLongShort(signal, num_long=5, num_short=5, target_leverage=1)
```

Sources: [cvxportfolio/policies.py:318-377]()

## Optimization-Based Policies

These advanced policies use convex optimization to determine optimal portfolio weights.

```mermaid
graph TD
    subgraph "Optimization Policies"
        SPO["SinglePeriodOptimization"]
        MPO["MultiPeriodOptimization"]
    end
    
    subgraph "Objective Components"
        RF["ReturnsForecast"]
        RE["ReturnsForecastError"]
        RM["Risk Models"]
        TC["Transaction Costs"]
        HC["Holding Costs"]
        
        RM --> FC["FullCovariance"]
        RM --> DC["DiagonalCovariance"]
        RM --> FMC["FactorModelCovariance"]
        
        TC --> TCM["TransactionCost"]
        TC --> STCM["StocksTransactionCost"]
        
        HC --> HCM["HoldingCost"]
        HC --> SHCM["StocksHoldingCost"]
    end
    
    subgraph "Constraints"
        CON["Constraints"]
        CON --> LO["LongOnly"]
        CON --> LL["LeverageLimit"]
        CON --> MN["MarketNeutral"]
        CON --> DN["DollarNeutral"]
    end
    
    SPO --> |"uses"| RF
    SPO --> |"uses"| RM
    SPO --> |"uses"| TC
    SPO --> |"uses"| HC
    SPO --> |"applies"| CON
    
    MPO --> |"uses"| RF
    MPO --> |"uses"| RM
    MPO --> |"uses"| TC
    MPO --> |"uses"| HC
    MPO --> |"applies"| CON
```

Sources: [cvxportfolio/policies.py:672-1407](), [cvxportfolio/risks.py:35-364](), [cvxportfolio/costs.py:35-108](), [cvxportfolio/returns.py:35-151]()

### SinglePeriodOptimization

Optimizes portfolio weights for a single period, considering returns forecasts, risk models, transaction costs, and holding costs.

```python
# Example usage
policy = cvx.SinglePeriodOptimization(
    objective = cvx.ReturnsForecast() - 0.5 * cvx.FullCovariance() - cvx.StocksTransactionCost(),
    constraints = [cvx.LongOnly(), cvx.LeverageLimit(1.5)]
)
```

Key components:
- **Objective**: Combination of returns forecasts, risk models, and costs
- **Constraints**: Restrictions on the portfolio weights

Sources: [cvxportfolio/policies.py:1408-1586]()

### MultiPeriodOptimization

Optimizes over multiple future periods, considering the impact of current decisions on future performance.

```python
# Example usage
policy = cvx.MultiPeriodOptimization(
    objective = cvx.ReturnsForecast() - 0.5 * cvx.FullCovariance() - cvx.StocksTransactionCost(),
    constraints = [cvx.LongOnly(), cvx.LeverageLimit(1.5)],
    planning_horizon = 5
)
```

Key components:
- **Objective**: Similar to SinglePeriodOptimization
- **Constraints**: Applied at each step in the planning horizon
- **Planning Horizon**: Number of future periods to consider

Sources: [cvxportfolio/policies.py:672-1407]()

## Policy Execution Process

When a policy is used in a backtest or executed in real-time, it follows this process:

1. **Initialization**: The policy's `initialize_estimator_recursive` method is called with the universe and trading calendar.
2. **Evaluation**: At each timestep, the policy's `values_in_time_recursive` method is called to determine the target weights.
3. **Execution**: The simulator applies these weights, converts them to trades, and simulates execution.
4. **Finalization**: When the backtest is complete, the policy's `finalize_estimator_recursive` method is called.

```mermaid
graph TB
    subgraph "Policy Execution"
        A["Create Policy"] --> B["Initialize"]
        B --> C["Evaluate at time t"]
        C --> D["Convert to trades"]
        D --> E["Apply costs"]
        E --> F["Update portfolio"]
        F -->|"Next timestamp"| C
        F -->|"End of backtest"| G["Finalize"]
    end
    
    subgraph "Policy Methods"
        I["initialize_estimator_recursive"]
        J["values_in_time_recursive"]
        K["finalize_estimator_recursive"]
    end
    
    B -.->|"Calls"| I
    C -.->|"Calls"| J
    G -.->|"Calls"| K
```

Sources: [cvxportfolio/policies.py:74-184](), [cvxportfolio/simulator.py:232-367](), [cvxportfolio/simulator.py:414-488]()

## Direct Policy Execution

In addition to backtest simulations, policies can be executed directly with the `execute` method:

```python
# Example of direct policy execution
policy = cvx.SinglePeriodOptimization(...)
market_data = cvx.DownloadedMarketData(universe=['AAPL', 'MSFT', 'GOOG'])
h = pd.Series([10000, 20000, 30000, 40000], index=['AAPL', 'MSFT', 'GOOG', 'USDOLLAR'])
u, t, shares = policy.execute(h, market_data)
```

This allows for using cvxportfolio policies in live trading systems or custom simulation environments.

Sources: [cvxportfolio/policies.py:77-184]()

## Creating Custom Policies

To create a custom policy, inherit from the `Policy` class and implement at minimum the `values_in_time` method:

```python
class MyCustomPolicy(cvx.Policy):
    def __init__(self, parameter1, parameter2):
        self.parameter1 = parameter1
        self.parameter2 = parameter2
        
    def values_in_time(self, current_weights, **kwargs):
        # Implement your strategy logic here
        # Return target weights
        return new_weights
```

For more complex policies, you might also need to implement:
- `initialize_estimator`: Set up resources needed by your policy
- `finalize_estimator`: Clean up resources

Sources: [cvxportfolio/policies.py:74-184](), [cvxportfolio/estimator.py:32-270]()

## Comparing Policy Performance

The `MarketSimulator` allows running multiple policies in parallel for comparison:

```python
# Compare multiple policies
policies = [
    cvx.Hold(),
    cvx.AllCash(),
    cvx.Uniform(),
    cvx.SinglePeriodOptimization(...)
]
results = simulator.backtest_many(policies, start_time, end_time)
```

This enables systematic comparison of different strategies on the same historical data.

Sources: [cvxportfolio/simulator.py:689-797]()

---

# Page: Market Data

# Market Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cvxportfolio/cache.py](cvxportfolio/cache.py)
- [cvxportfolio/data/__init__.py](cvxportfolio/data/__init__.py)
- [cvxportfolio/data/market_data.py](cvxportfolio/data/market_data.py)
- [cvxportfolio/data/symbol_data.py](cvxportfolio/data/symbol_data.py)
- [cvxportfolio/tests/test_data.py](cvxportfolio/tests/test_data.py)
- [docs/examples.rst](docs/examples.rst)
- [docs/examples/case_shiller.rst](docs/examples/case_shiller.rst)
- [docs/examples/data_cleaning.rst](docs/examples/data_cleaning.rst)
- [docs/examples/dow30.rst](docs/examples/dow30.rst)
- [docs/examples/etfs.rst](docs/examples/etfs.rst)
- [docs/examples/market_neutral.rst](docs/examples/market_neutral.rst)
- [docs/examples/market_neutral_nocosts.rst](docs/examples/market_neutral_nocosts.rst)
- [docs/examples/timing.rst](docs/examples/timing.rst)
- [docs/examples/user_provided_forecasters.rst](docs/examples/user_provided_forecasters.rst)
- [examples/data_cleaning.py](examples/data_cleaning.py)

</details>



## Purpose and Scope

This page documents the Market Data system in cvxportfolio, which is responsible for acquiring, processing, storing, and serving financial market data to other components of the library. The Market Data system provides a unified interface for working with various data sources, including downloaded data from external services (like Yahoo Finance and FRED) and user-provided data. This document explains the architecture of the Market Data system, its key components, and how they interact with each other.

For information about using this data in policies, see [Policies](#2.2). For information about objective terms that consume this data, see [Objective Terms](#2.4).

## Architecture Overview

The Market Data system has two primary layers:

1. **Symbol Data Layer**: Handles individual financial instruments' time series data
2. **Market Data Layer**: Aggregates multiple symbols into a complete market dataset and serves it to other components

```mermaid
flowchart TD
    subgraph "Market Data Layer"
        MD["MarketData"] --> MDI["MarketDataInMemory"]
        MDI --> UPMD["UserProvidedMarketData"]
        MDI --> DMD["DownloadedMarketData"]
    end
    
    subgraph "Symbol Data Layer"
        SD["SymbolData"] --> OLHCV["OLHCV"]
        SD --> Fred["Fred"]
        OLHCV --> YF["YahooFinance"]
    end
    
    subgraph "Consumers"
        Policy["Policy"]
        Simulator["MarketSimulator"]
    end
    
    DMD --> YF
    DMD --> Fred
    MD --> Policy
    MD --> Simulator
```

Sources: [cvxportfolio/data/market_data.py:37-125](), [cvxportfolio/data/symbol_data.py:62-272](), [cvxportfolio/data/symbol_data.py:307-690](), [cvxportfolio/data/symbol_data.py:693-3652]()

## Symbol Data Layer

The Symbol Data layer focuses on handling time series data for individual financial instruments. It provides interfaces for downloading, cleaning, storing, and retrieving data for a single symbol.

### Data Flow in Symbol Data

```mermaid
flowchart LR
    subgraph "External Sources"
        YahooAPI["Yahoo Finance API"]
        FREDAPI["FRED API"]
    end
    
    subgraph "Symbol Data Components"
        YF["YahooFinance"]
        Fred["Fred"]
        SD["SymbolData"]
    end
    
    subgraph "Storage"
        Database[("Local Storage\n(pickle/csv/sqlite)")]
    end
    
    YahooAPI -->|"download"| YF
    FREDAPI -->|"download"| Fred
    YF -->|"_process\nclean data"| YF
    YF -->|"_store"| Database
    Fred -->|"_store"| Database
    Database -->|"_load_raw"| YF
    Database -->|"_load_raw"| Fred
    YF -->|"data property"| Consumer["Consumers"]
    Fred -->|"data property"| Consumer
```

Sources: [cvxportfolio/data/symbol_data.py:62-272](), [cvxportfolio/data/symbol_data.py:307-690](), [cvxportfolio/data/symbol_data.py:693-3652]()

### Key Classes in Symbol Data Layer

#### SymbolData

`SymbolData` is the base class for handling single symbol time series data. It provides a framework for downloading, storing, and retrieving data.

- **Location**: [cvxportfolio/data/symbol_data.py:62-272]()
- **Key attributes**:
  - `_symbol`: The symbol identifier
  - `_storage_backend`: Storage backend ('pickle', 'csv', or 'sqlite')
  - `_base_location`: Base location for storage
  - `data`: The downloaded data for the symbol
- **Key methods**:
  - `update(grace_period)`: Updates the stored data if needed
  - `_download(symbol, current, grace_period, **kwargs)`: Downloads data from external source
  - `_preload(data)`: Prepares data to serve to the user
  - `load()`: Loads data from storage
  - `_store(data)`: Stores data in storage

#### OLHCV

`OLHCV` extends `SymbolData` to handle Open-Low-High-Close-Volume data format typically used for stock market data.

- **Location**: [cvxportfolio/data/symbol_data.py:307-690]()
- **Key functionality**: 
  - Extensive data cleaning and processing
  - Handling of anomalous values
  - Conversion between raw data and formatted returns

#### YahooFinance

`YahooFinance` is an implementation of `OLHCV` that downloads data from Yahoo Finance.

- **Location**: [cvxportfolio/data/symbol_data.py:693-3652]()
- **Key features**:
  - Downloads historical stock data
  - Advanced data cleaning for Yahoo Finance-specific issues
  - Handling of dividends and splits

#### Fred

`Fred` extends `SymbolData` to download data from the Federal Reserve Economic Data (FRED) service.

- **Location**: [cvxportfolio/data/symbol_data.py:273-306]() (Not fully visible in provided code snippets)
- **Used for**: Retrieving risk-free rates and other economic indicators

## Market Data Layer

The Market Data layer aggregates data from multiple symbols and serves it to other components of the system. It handles universe selection, data resampling, and provides a unified interface for policies and simulators.

### Data Flow in Market Data

```mermaid
flowchart LR
    subgraph "Data Sources"
        UPSD["User Provided\nDataFrames"]
        SD["Symbol Data\nInstances"]
    end
    
    subgraph "Market Data Components"
        UPMD["UserProvidedMarketData"]
        DMD["DownloadedMarketData"]
    end
    
    subgraph "Consumers"
        Policy["Policy"]
        Simulator["MarketSimulator"]
    end
    
    UPSD -->|"returns, volumes, prices"| UPMD
    SD -->|"aggregated data"| DMD
    UPMD -->|"serve(t)"| Policy
    UPMD -->|"serve(t)"| Simulator
    DMD -->|"serve(t)"| Policy
    DMD -->|"serve(t)"| Simulator
```

Sources: [cvxportfolio/data/market_data.py:37-125](), [cvxportfolio/data/market_data.py:136-494](), [cvxportfolio/data/market_data.py:496-693]()

### Key Classes in Market Data Layer

#### MarketData

`MarketData` is the abstract base class that defines the interface for market data providers.

- **Location**: [cvxportfolio/data/market_data.py:37-125]()
- **Key methods**:
  - `serve(t)`: Serves data for policy and simulator at time t
  - `universe_at_time(t)`: Returns trading universe at given time
  - `trading_calendar(start_time, end_time, include_end)`: Gets trading calendar between times
  - `periods_per_year`: Average trading periods per year
  - `full_universe`: Full universe of assets
  - `partial_universe_signature(partial_universe)`: Signature for caching

#### MarketDataInMemory

`MarketDataInMemory` extends `MarketData` to provide an implementation that stores data in memory.

- **Location**: [cvxportfolio/data/market_data.py:136-494]()
- **Key attributes**:
  - `returns`: Historical returns data
  - `volumes`: Historical volume data
  - `prices`: Historical price data
  - `_masked_returns`, `_masked_volumes`, `_masked_prices`: Masked dataframes for serving
- **Key methods**:
  - `serve(t)`: Implementation of data serving
  - `_mask_dataframes(mask)`: Masks internal dataframes based on universe selection
  - `_universe_mask_at_time(t)`: Returns valid universe mask at time t
  - `_downsample(interval)`: Downsamples market data to lower frequency

#### UserProvidedMarketData

`UserProvidedMarketData` extends `MarketDataInMemory` to handle user-provided market data.

- **Location**: [cvxportfolio/data/market_data.py:496-693]()
- **Key features**:
  - Accepts user-provided pandas DataFrames
  - Validates and processes input data
  - Optionally adds cash returns column
  - Supports universe selection over time

#### DownloadedMarketData

`DownloadedMarketData` extends `MarketDataInMemory` to handle data downloaded from external sources via `SymbolData` instances.

- **Note**: Full implementation not visible in provided code snippets

## Data Format and Processing

### Standard Data Structure

The Market Data system works with several key data structures:

```mermaid
graph TD
    subgraph "Data Structures"
        returns["returns DataFrame\n- Index: datetime\n- Columns: assets + cash\n- Values: returns"]
        volumes["volumes DataFrame\n- Index: datetime\n- Columns: assets\n- Values: trading volumes"]
        prices["prices DataFrame\n- Index: datetime\n- Columns: assets\n- Values: open prices"]
    end
```

Sources: [cvxportfolio/data/market_data.py:460-474]()

### Returns Data Format

The returns DataFrame contains historical returns for all assets, including cash. The return at time t is defined as r_t = p_{t+1}/p_t - 1, where p_t is the open price at time t.

### Data Cleaning Process

The data cleaning process is extensive, particularly for data from Yahoo Finance. The cleaning includes:

1. Handling of non-positive prices
2. Removal of infinity values
3. Forward-filling missing close prices
4. Handling of negative volumes
5. Cleaning anomalous open, low, high prices
6. Detecting and fixing extreme returns

```mermaid
flowchart TD
    Raw["Raw Data"] --> Positive["Remove Non-positive\nPrices"]
    Positive --> Infinity["Remove Infinity\nValues"]
    Infinity --> Close["Process Close\nPrices"]
    Close --> Volumes["Process\nVolumes"]
    Volumes --> Open["Process Open\nPrices"]
    Open --> Low["Process Low\nPrices"]
    Low --> High["Process High\nPrices"]
    High --> Returns["Compute\nReturns"]
    Returns --> Clean["Clean Data"]
```

Sources: [cvxportfolio/data/symbol_data.py:347-454](), [cvxportfolio/examples/data_cleaning.py:31-140]()

## Using the Market Data System

### UserProvidedMarketData

This class allows users to provide their own market data in the form of pandas DataFrames.

Key parameters:
- `returns`: Historical open-to-open returns (required)
- `volumes`: Historical market volumes (optional)
- `prices`: Historical open prices (optional)
- `trading_frequency`: Optional downsampling frequency
- `min_history`: Minimum data history required
- `cash_key`: Name of the cash account
- `universe_selection_in_time`: Boolean DataFrame for universe selection over time

Example usage (conceptual):
```python
# Create user-provided market data
market_data = cvx.UserProvidedMarketData(
    returns=my_returns_df,
    volumes=my_volumes_df,
    prices=my_prices_df,
    cash_key='USDOLLAR'
)
```

Sources: [cvxportfolio/data/market_data.py:496-565]()

### DownloadedMarketData

This class downloads market data from external sources like Yahoo Finance and FRED.

Key parameters:
- `symbols`: List of symbols to download
- `cash_key`: Name of the cash account
- `min_history`: Minimum data history required

Example usage (conceptual):
```python
# Create downloaded market data
market_data = cvx.DownloadedMarketData(
    symbols=['AAPL', 'MSFT', 'GOOG'],
    cash_key='USDOLLAR'
)
```

## Caching System

The Market Data system includes a caching mechanism to improve performance when working with the same data repeatedly.

```mermaid
flowchart LR
    subgraph "Market Data"
        MD["MarketData"]
        PUS["partial_universe_signature()"]
    end
    
    subgraph "Cache Module"
        CN["cache_name()"]
        LC["_load_cache()"]
        SC["_store_cache()"]
    end
    
    subgraph "Storage"
        BTC[("backtest_cache/\n{signature}.pkl")]
    end
    
    MD -->|"generates"| PUS
    PUS -->|"signature"| CN
    CN -->|"file path"| LC
    LC -->|"read"| BTC
    SC -->|"write"| BTC
```

Sources: [cvxportfolio/cache.py:36-94](), [cvxportfolio/data/market_data.py:108-124]()

## Integration with Other Components

The Market Data system integrates with other components of cvxportfolio through the `serve(t)` method, which provides data to policies and simulators at a specific time point.

```mermaid
sequenceDiagram
    participant Simulator as "MarketSimulator"
    participant Policy as "Policy"
    participant MD as "MarketData"
    
    Simulator->>MD: universe_at_time(t)
    MD-->>Simulator: universe
    Simulator->>MD: serve(t)
    MD-->>Simulator: past_returns, current_returns, past_volumes, current_volumes, current_prices
    Simulator->>Policy: step(t, w, ...)
    Policy->>MD: serve(t)
    MD-->>Policy: past_returns, current_returns, past_volumes, current_volumes, current_prices
    Policy-->>Simulator: new_weights
```

Sources: [cvxportfolio/data/market_data.py:43-54](), [cvxportfolio/data/market_data.py:232-271]()

## Summary

The Market Data system in cvxportfolio provides a flexible and robust framework for handling financial market data from various sources. It encompasses both individual symbol data management and aggregated market data service, with advanced features for data cleaning, universe selection, and caching. This system forms the foundation for effective portfolio optimization by providing clean, reliable data to policies and simulators.

---

# Page: Objective Terms

# Objective Terms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cvxportfolio/costs.py](cvxportfolio/costs.py)
- [cvxportfolio/estimator.py](cvxportfolio/estimator.py)
- [cvxportfolio/policies.py](cvxportfolio/policies.py)
- [cvxportfolio/result.py](cvxportfolio/result.py)
- [cvxportfolio/returns.py](cvxportfolio/returns.py)
- [cvxportfolio/risks.py](cvxportfolio/risks.py)
- [cvxportfolio/simulator.py](cvxportfolio/simulator.py)
- [cvxportfolio/tests/test_simulator.py](cvxportfolio/tests/test_simulator.py)
- [docs/costs.rst](docs/costs.rst)
- [docs/data.rst](docs/data.rst)
- [docs/estimators.rst](docs/estimators.rst)
- [docs/forecasts.rst](docs/forecasts.rst)
- [docs/index.rst](docs/index.rst)
- [docs/internals.rst](docs/internals.rst)
- [docs/manual.rst](docs/manual.rst)
- [docs/objective_terms.rst](docs/objective_terms.rst)
- [docs/policies.rst](docs/policies.rst)
- [docs/result.rst](docs/result.rst)
- [docs/returns.rst](docs/returns.rst)
- [docs/risks.rst](docs/risks.rst)
- [docs/simulator.rst](docs/simulator.rst)

</details>



Objective Terms in cvxportfolio are essential components used to construct the objective function in optimization-based portfolio policies. These terms define what is being maximized during portfolio optimization, typically representing a balance between expected returns, risk considerations, and trading costs. This page provides an overview of the available objective terms and how they are combined to create effective portfolio strategies.

For information about specific portfolio constraints, see [Constraints](#2.5). For details about trading policies that use these objective terms, see [Policies](#2.2).

## Overview of Objective Terms System

Objective terms serve as mathematical expressions that can be algebraically combined to form the complete objective function in optimization-based policies like `SinglePeriodOptimization` and `MultiPeriodOptimization`. Each term derives from the base `Cost` class, which provides methods for algebraic operations, evaluation at different points in time, and compilation to CVXPY expressions.

```mermaid
graph TD
    subgraph "Objective Term Categories"
        RT["Returns Terms"] --> RF["ReturnsForecast"]
        RT --> CR["CashReturn"]
        RT --> RFE["ReturnsForecastError"]
        
        RM["Risk Models"] --> FC["FullCovariance"]
        RM --> DC["DiagonalCovariance"]
        RM --> FMC["FactorModelCovariance"]
        RM --> WCR["WorstCaseRisk"]
        
        CT["Cost Terms"] --> TC["TransactionCost"]
        CT --> HC["HoldingCost"]
        CT --> STC["StocksTransactionCost"]
        CT --> SHC["StocksHoldingCost"]
    end
    
    subgraph "Optimization Policies"
        SPO["SinglePeriodOptimization"] --> OBJ["Objective Function"]
        MPO["MultiPeriodOptimization"] --> OBJ
    end
    
    RT --> OBJ
    RM --> OBJ
    CT --> OBJ
```

Sources: [cvxportfolio/costs.py:35-48](cvxportfolio/costs.py:35-48), [cvxportfolio/returns.py:35-37](cvxportfolio/returns.py:35-37), [cvxportfolio/risks.py:35-37](cvxportfolio/risks.py:35-37)

## Objective Term Hierarchy and Base Class

All objective terms in cvxportfolio derive from the `Cost` base class which provides methods for algebraic operations through operator overloading.

```mermaid
classDiagram
    class Cost {
        +compile_to_cvxpy()
        +values_in_time()
        +__add__()
        +__mul__()
        +__sub__()
    }
    
    Cost <|-- ReturnsForecast
    Cost <|-- CashReturn
    Cost <|-- ReturnsForecastError
    
    Cost <|-- FullCovariance
    Cost <|-- DiagonalCovariance
    Cost <|-- FactorModelCovariance
    Cost <|-- WorstCaseRisk
    
    Cost <|-- TransactionCost
    Cost <|-- HoldingCost
    Cost <|-- StocksTransactionCost
    Cost <|-- StocksHoldingCost
    
    note for Cost "Base class with algebraic operations\nAllows combining terms with +, -, *"
```

Sources: [cvxportfolio/costs.py:99-175](cvxportfolio/costs.py:99-175)

## Types of Objective Terms

### 1. Returns Models

Returns models represent expected returns for assets in the portfolio.

#### ReturnsForecast

`ReturnsForecast` represents expected returns for non-cash assets. It implements the objective term: 

```
hat{r}_t^T w_t^+
```

where `hat{r}_t` represents forecasted returns and `w_t^+` represents post-trade portfolio weights.

By default, it uses historical mean returns as forecasts, but you can also provide your own forecasts.

#### CashReturn

`CashReturn` represents returns for the cash account. This term is automatically included in optimization-based policies by default. It can use the last observed cash return or a user-provided forecast.

#### ReturnsForecastError

`ReturnsForecastError` penalizes uncertainty in return forecasts, making the optimization more conservative for assets with less reliable forecasts.

Sources: [cvxportfolio/returns.py:52-311](cvxportfolio/returns.py:52-311)

### 2. Risk Models

Risk models represent the uncertainty in portfolio returns, typically through covariance matrices.

#### FullCovariance

`FullCovariance` uses the complete covariance matrix of asset returns to model risk:

```
(w_t^+ - w_t^b)^T Σ_t (w_t^+ - w_t^b)
```

where `w_t^+` are post-trade weights, `w_t^b` are benchmark weights, and `Σ_t` is the covariance matrix.

#### DiagonalCovariance

`DiagonalCovariance` uses only the diagonal elements of the covariance matrix (the variances), ignoring correlations between assets.

#### FactorModelCovariance

`FactorModelCovariance` implements a factor model approach for covariance:

```
(w_t^+ - w_t^b)^T (F Σ_F F^T + diag(d)) (w_t^+ - w_t^b)
```

where `F` is the factor exposure matrix, `Σ_F` is the factor covariance, and `d` is idiosyncratic variance.

#### WorstCaseRisk

`WorstCaseRisk` takes the worst case across multiple risk models, useful for robust optimization.

Sources: [cvxportfolio/risks.py:66-395](cvxportfolio/risks.py:66-395)

### 3. Cost Models

Cost models represent costs associated with trading and holding positions.

#### TransactionCost

`TransactionCost` models costs associated with trading:

```
a^T |u| + b^T |u|^{3/2} + c^T |u|^2
```

where `u` represents trades and `a`, `b`, `c` are coefficient vectors.

#### HoldingCost

`HoldingCost` models costs associated with holding positions:

```
s^T (h^+_t)_- + l^T (h^+_t)_+ - d^T h^+_t
```

where `s` are short fees, `l` are long fees, and `d` are dividend rates.

#### StocksTransactionCost and StocksHoldingCost

These are specialized versions of transaction and holding costs with default parameters appropriate for US stock markets.

Sources: [cvxportfolio/costs.py:515-1293](cvxportfolio/costs.py:515-1293)

## Using and Combining Objective Terms

One of the powerful features of cvxportfolio is the ability to combine objective terms algebraically to create complex objectives:

```python
# Maximize returns while penalizing risk and transaction costs
objective = cvx.ReturnsForecast() - 0.5 * cvx.FullCovariance() - cvx.TransactionCost()

# Create a policy using this objective
policy = cvx.SinglePeriodOptimization(objective, [cvx.LongOnly(), cvx.LeverageLimit(1)])
```

This algebraic approach makes it intuitive to express complex portfolio objectives.

## Implementation Flow

When used in an optimization-based policy, objective terms follow this flow:

```mermaid
sequenceDiagram
    participant P as Policy
    participant OT as Objective Terms
    participant CVXPY as CVXPY Solver

    P->>OT: initialize_estimator(universe, trading_calendar)
    Note over OT: Set up parameters based on universe
    
    loop For each time step
        P->>OT: values_in_time(t, past_returns, ...)
        Note over OT: Update parameters based on current data
        
        P->>OT: compile_to_cvxpy(w_plus, z, ...)
        OT->>CVXPY: Construct CVXPY expressions
        
        CVXPY->>P: Optimal solution
    end
```

Sources: [cvxportfolio/policies.py:673-796](cvxportfolio/policies.py:673-796), [cvxportfolio/estimator.py:144-216](cvxportfolio/estimator.py:144-216)

## Objective Terms in Simulator and Optimization

An important feature of objective terms in cvxportfolio is that they serve dual purposes:

1. In **optimization mode**, they define components of the objective function that determines portfolio weights
2. In **simulation mode**, the same terms can calculate realized costs in backtests

This dual functionality ensures consistency between the optimization model and the backtest simulation.

```mermaid
graph TD
    OT["Objective Term"]
    
    subgraph "Optimization"
        OF["Objective Function"]
        CP["CVXPY Problem"]
        SOL["Optimal Weights"]
    end
    
    subgraph "Simulation"
        SIM["Simulator"]
        COST["Realized Costs"]
        PNL["Portfolio P&L"]
    end
    
    OT --> OF
    OF --> CP
    CP --> SOL
    
    OT --> SIM
    SIM --> COST
    COST --> PNL
```

Sources: [cvxportfolio/simulator.py:343-367](cvxportfolio/simulator.py:343-367), [cvxportfolio/costs.py:370-452](cvxportfolio/costs.py:370-452)

## Example: Complete Objective Specification

Here's an example of how to construct a complete objective function for portfolio optimization:

```python
# Define returns forecast component
returns = cvx.ReturnsForecast()  # Historical means by default

# Define risk model
risk = 0.5 * cvx.FullCovariance()  # Full covariance with weight 0.5

# Define transaction costs
tcost = cvx.StocksTransactionCost()  # Default parameters for stocks

# Define holding costs
hcost = cvx.StocksHoldingCost(short_fees=5)  # 5% annual fee on shorts

# Combine into a complete objective
objective = returns - risk - tcost - hcost

# Use in optimization policy
policy = cvx.SinglePeriodOptimization(objective, constraints=[...])
```

This creates a policy that maximizes expected returns while penalizing risk, transaction costs, and holding costs.

## Conclusion

Objective terms are the core building blocks of portfolio optimization in cvxportfolio. They provide a flexible and intuitive way to express complex portfolio objectives by combining expected returns, risk models, and cost considerations.

For more detailed information on specific objective terms, see the following pages:
- [Returns Models](#2.4.1)
- [Risk Models](#2.4.2)
- [Transaction Costs](#2.4.3)
- [Holding Costs](#2.4.4)

Sources: [cvxportfolio/policies.py:673-685](cvxportfolio/policies.py:673-685), [cvxportfolio/costs.py:35-48](cvxportfolio/costs.py:35-48)

---

# Page: Returns Models

# Returns Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cvxportfolio/costs.py](cvxportfolio/costs.py)
- [cvxportfolio/estimator.py](cvxportfolio/estimator.py)
- [cvxportfolio/forecast.py](cvxportfolio/forecast.py)
- [cvxportfolio/hyperparameters.py](cvxportfolio/hyperparameters.py)
- [cvxportfolio/policies.py](cvxportfolio/policies.py)
- [cvxportfolio/result.py](cvxportfolio/result.py)
- [cvxportfolio/returns.py](cvxportfolio/returns.py)
- [cvxportfolio/risks.py](cvxportfolio/risks.py)
- [cvxportfolio/simulator.py](cvxportfolio/simulator.py)
- [cvxportfolio/tests/test_constraints.py](cvxportfolio/tests/test_constraints.py)
- [cvxportfolio/tests/test_costs.py](cvxportfolio/tests/test_costs.py)
- [cvxportfolio/tests/test_estimator.py](cvxportfolio/tests/test_estimator.py)
- [cvxportfolio/tests/test_forecast.py](cvxportfolio/tests/test_forecast.py)
- [cvxportfolio/tests/test_hyperparameters.py](cvxportfolio/tests/test_hyperparameters.py)
- [cvxportfolio/tests/test_policies.py](cvxportfolio/tests/test_policies.py)
- [cvxportfolio/tests/test_returns.py](cvxportfolio/tests/test_returns.py)
- [cvxportfolio/tests/test_risks.py](cvxportfolio/tests/test_risks.py)
- [cvxportfolio/tests/test_simulator.py](cvxportfolio/tests/test_simulator.py)
- [examples/user_provided_forecasters.py](examples/user_provided_forecasters.py)

</details>



Returns models in cvxportfolio are essential components that predict future asset returns for portfolio optimization. These models form the foundation of the expected return term in optimization objectives and are typically the primary factor driving portfolio allocation decisions. This page explains the returns modeling system in cvxportfolio, including built-in forecasting methods and how to use custom forecasters. For information about risk modeling, see [Risk Models](#2.4.2).

## Core Returns Model Classes

The cvxportfolio library provides three main classes for returns modeling:

```mermaid
classDiagram
    class Cost {
        +compile_to_cvxpy()
    }
    class ReturnsForecast {
        +r_hat
        +decay
        +initialize_estimator()
        +values_in_time()
        +compile_to_cvxpy()
    }
    class ReturnsForecastError {
        +error_model
        +initialize_estimator()
        +values_in_time()
        +compile_to_cvxpy()
    }
    class CashReturn {
        +cash_returns
        +initialize_estimator()
        +values_in_time()
        +compile_to_cvxpy()
    }
    
    Cost <|-- ReturnsForecast
    Cost <|-- ReturnsForecastError
    Cost <|-- CashReturn
```

Sources: [cvxportfolio/returns.py:115-196](), [cvxportfolio/returns.py:52-114](), [cvxportfolio/returns.py:197-257](), [cvxportfolio/costs.py:99-141]()

### ReturnsForecast

`ReturnsForecast` is the primary class for modeling expected returns of non-cash assets. It represents the objective term:

$$\hat{r}_t^T z_t$$

Where $\hat{r}_t$ represents the forecasted returns at time $t$, and $z_t$ represents the trade weight vector.

Key features:
- Can use historical data to compute forecasts automatically
- Accepts user-provided forecasts
- Has a decay parameter for multi-period optimization
- Default forecaster is `HistoricalMeanReturn`

Example usage:
```python
# Default usage (historical mean returns)
returns_model = cvx.ReturnsForecast()

# With custom forecaster parameters
from cvxportfolio.forecast import HistoricalMeanReturn
returns_model = cvx.ReturnsForecast(
    r_hat=HistoricalMeanReturn(rolling=pd.Timedelta('365d')))

# With user-provided forecasts
returns_model = cvx.ReturnsForecast(r_hat=my_forecasts_dataframe)
```

Sources: [cvxportfolio/returns.py:115-196]()

### ReturnsForecastError

`ReturnsForecastError` models uncertainty in returns forecasts. It's used to penalize positions in assets with higher forecast uncertainty, which is a form of robust optimization. By default, it uses the root-mean-squared error of historical returns around their mean.

Sources: [cvxportfolio/returns.py:197-257]()

### CashReturn

`CashReturn` models the return of the cash account. By default, the forecast of cash return is the observed value from the last period.

This component is automatically included in `SinglePeriodOptimization` and `MultiPeriodOptimization` policies unless explicitly disabled with `include_cash_return=False`.

Sources: [cvxportfolio/returns.py:52-114]()

## Returns Forecasting System

The returns forecasting system in cvxportfolio is built on a flexible architecture that allows using built-in forecasters or custom user-defined ones.

```mermaid
flowchart TB
    subgraph "Forecaster Types"
        HMR["HistoricalMeanReturn"]
        RMR["RegressionMeanReturn"]
        UPF["UserProvidedForecasts"]
        CF["CustomForecaster"]
    end
    
    subgraph "ReturnsForecast Workflow"
        RF["ReturnsForecast(r_hat)"]
        PD["Past Data\n(past_returns)"]
        RF --> FO["Forecast\nOperation"]
        PD --> FO
        FO --> CV["Current\nValue"]
        CV --> OT["Objective\nTerm"]
    end
    
    HMR --> RF
    RMR --> RF
    UPF --> RF
    CF --> RF
```

Sources: [cvxportfolio/returns.py:115-196](), [cvxportfolio/forecast.py:380-465]()

### Built-in Forecasters

The main built-in forecaster for returns is `HistoricalMeanReturn`, which computes the mean of historical returns. It supports:

1. **Full historical mean**: Uses all available past returns data (default)
2. **Rolling window**: Specifies a time window for computing means (e.g., last year only)
3. **Exponential smoothing**: Weights recent returns more heavily

```python
# Full historical mean (default)
forecaster = HistoricalMeanReturn()

# Rolling window of 1 year
forecaster = HistoricalMeanReturn(rolling=pd.Timedelta('365d'))

# Exponential smoothing with half-life of 30 days
forecaster = HistoricalMeanReturn(half_life=pd.Timedelta('30d'))

# Combination of both
forecaster = HistoricalMeanReturn(
    rolling=pd.Timedelta('365d'),
    half_life=pd.Timedelta('30d'))
```

Sources: [cvxportfolio/forecast.py:380-465](), [cvxportfolio/forecast.py:233-254](), [cvxportfolio/forecast.py:356-378]()

### Custom Forecasters

You can create custom forecasters by either:

1. Providing pre-computed forecasts as a DataFrame
2. Implementing a class with a `values_in_time` method

For example, a simple custom forecaster might look like:

```python
class WindowMeanReturns:
    def __init__(self, window=20):
        self.window = window
        
    def values_in_time(self, past_returns, **kwargs):
        # Use only the most recent window periods
        recent_returns = past_returns.iloc[-self.window:, :-1]
        return recent_returns.mean()
```

This can then be used in a `ReturnsForecast`:

```python
returns_model = cvx.ReturnsForecast(r_hat=WindowMeanReturns(window=10))
```

Sources: [examples/user_provided_forecasters.py:57-85]()

## Integration with Optimization Policies

Returns models are integrated with optimization policies as terms in the objective function.

```mermaid
flowchart TB
    RF["ReturnsForecast"]
    RM["Risk Models"]
    TC["Transaction Costs"]
    HC["Holding Costs"]
    
    subgraph "SinglePeriodOptimization"
        RF --> OBJ["Objective Function"]
        RM --> OBJ
        TC --> OBJ
        HC --> OBJ
        OBJ --> OPT["Optimization"]
        CON["Constraints"] --> OPT
        OPT --> W["Optimal Weights"]
    end
```

### In SinglePeriodOptimization

Returns forecast is typically the first term in the objective, representing the expected return to maximize:

```python
policy = cvx.SinglePeriodOptimization(
    cvx.ReturnsForecast() - 0.5 * cvx.FullCovariance(),
    [cvx.LongOnly(), cvx.LeverageLimit(1)]
)
```

The negative sign before risk terms reflects that we want to maximize returns while minimizing risk.

Sources: [cvxportfolio/policies.py:671-758](), [cvxportfolio/tests/test_policies.py:686-696]()

### In MultiPeriodOptimization

For multi-period optimization, the `decay` parameter in `ReturnsForecast` becomes important. It determines how quickly the return forecasts decay in future periods:

- `decay=1.0` (default): No decay, same forecast used for all periods
- `decay=0.5`: Forecast halves each period
- `decay=0.0`: Only the current period's forecast is considered

```python
returns_model = cvx.ReturnsForecast(decay=0.8)  # Mild decay
```

At step τ of the MPO policy (where τ=0 is the initial step), the return predictions are multiplied by `decay^τ`.

Sources: [cvxportfolio/returns.py:146-157](), [cvxportfolio/returns.py:258-280]()

## Implementation and Performance Considerations

### Caching Mechanism

The forecasting system implements caching to avoid redundant calculations:

1. **On-line caching**: If multiple components need the same forecast (e.g., in multi-period optimization), it's computed only once
2. **Persistent caching**: Forecasted values can be saved to disk and reused in subsequent back-tests on the same market data

This is particularly useful for expensive computations like large covariance matrices.

Sources: [cvxportfolio/forecast.py:117-167]()

### Efficient Sequential Evaluation

Forecasters are optimized for sequential evaluation in time-series:

```mermaid
flowchart LR
    INIT["Initialize\nForecaster"] --> t1["Evaluate\nat t=1"]
    t1 --> t2["Evaluate\nat t=2"]
    t2 --> t3["Evaluate\nat t=3"]
    t3 --> "..."
    
    subgraph "Sequential Evaluation"
        direction TB
        FROM["From Scratch\n(first time)"] --> EF["_initial_compute()"]
        UPDATE["Update\n(subsequent times)"] --> EU["_online_update()"]
    end
    
    t1 --> FROM
    t2 --> UPDATE
    t3 --> UPDATE
```

At each time point, forecasters determine whether to:
1. Compute from scratch (first evaluation or after significant changes)
2. Update the previous value with new observations (more efficient)

This approach is much more efficient than recomputing from scratch for each time step, especially for covariance matrices.

Sources: [cvxportfolio/forecast.py:248-312]()

### Kelly Criterion

Variance, covariance, and standard deviation forecasters implement a `kelly` parameter (True by default) which implements a simplification related to the Kelly criterion for optimization.

For covariance matrices, using `kelly=True` means:
- Σᵏᵉˡˡʸ = E[rₜrₜᵀ] = Σ + μμᵀ

This results in the Markowitz optimization corresponding to a second-order Taylor approximation of a risk-constrained Kelly objective.

Sources: [cvxportfolio/forecast.py:38-58]()

## Examples and Practical Usage

### Basic Usage with Default Parameters

```python
# Simple mean-variance optimization with default returns forecaster
policy = cvx.SinglePeriodOptimization(
    cvx.ReturnsForecast() - 0.5 * cvx.FullCovariance(),
    [cvx.LongOnly()]
)

# Run a backtest with this policy
result = cvx.StockMarketSimulator(['AAPL', 'MSFT', 'GOOG']).backtest(policy)
```

### Using Custom Rolling Windows

```python
from cvxportfolio.forecast import HistoricalMeanReturn

# Use only returns from the last 60 days
policy = cvx.SinglePeriodOptimization(
    cvx.ReturnsForecast(
        r_hat=HistoricalMeanReturn(rolling=pd.Timedelta('60d'))
    ) - 0.5 * cvx.FullCovariance(),
    [cvx.LongOnly()]
)
```

### Providing Your Own Forecasts

```python
# Assuming my_forecasts is a DataFrame with your return predictions
# It should have datetime index and stocks as columns
policy = cvx.SinglePeriodOptimization(
    cvx.ReturnsForecast(r_hat=my_forecasts) - 0.5 * cvx.FullCovariance(),
    [cvx.LongOnly()]
)
```

Sources: [cvxportfolio/returns.py:160-187](), [examples/user_provided_forecasters.py:55-130]()

## Conclusion

Returns models are a fundamental component of portfolio optimization in cvxportfolio. They drive the asset allocation decisions by providing forecasts of expected returns. The library offers flexibility in how these forecasts are generated:

1. Using historical means with various parameters
2. Implementing custom forecasting methods
3. Providing externally generated forecasts

When developing a portfolio strategy, careful consideration of the returns model is essential, as it directly impacts the resulting asset allocations and portfolio performance.

---

# Page: Risk Models

# Risk Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TODOs_ROADMAP.rst](TODOs_ROADMAP.rst)
- [cvxportfolio/costs.py](cvxportfolio/costs.py)
- [cvxportfolio/estimator.py](cvxportfolio/estimator.py)
- [cvxportfolio/policies.py](cvxportfolio/policies.py)
- [cvxportfolio/result.py](cvxportfolio/result.py)
- [cvxportfolio/returns.py](cvxportfolio/returns.py)
- [cvxportfolio/risks.py](cvxportfolio/risks.py)
- [cvxportfolio/simulator.py](cvxportfolio/simulator.py)
- [cvxportfolio/tests/test_simulator.py](cvxportfolio/tests/test_simulator.py)
- [examples/etfs.py](examples/etfs.py)
- [examples/market_neutral.py](examples/market_neutral.py)
- [examples/market_neutral_nocosts.py](examples/market_neutral_nocosts.py)
- [examples/risk_models.py](examples/risk_models.py)
- [examples/strategies/sp500_targetvol_daily.py](examples/strategies/sp500_targetvol_daily.py)

</details>



Risk models in cvxportfolio are objective terms that quantify and penalize potential volatility and losses in a portfolio. They play a crucial role in balancing expected returns against risk in optimization-based portfolio management. This page covers the different types of risk models available, how they work, and how to use them effectively in portfolio optimization.

For information about transaction costs and holding costs, which are sometimes combined with risk models in the objective function, see [Transaction Costs](#2.4.3) and [Holding Costs](#2.4.4). For information about returns forecasting, see [Returns Models](#2.4.1).

## Risk Model Architecture

Risk models in cvxportfolio inherit from the `Cost` base class, which allows them to be combined with other objective terms and constraints. The risk models are typically used in the objective function of optimization policies as penalty terms.

```mermaid
classDiagram
    class Cost {
        +__mul__(other)
        +__add__(other)
        +__sub__(other)
        +__le__(other)
        +__ge__(other)
        +compile_to_cvxpy()
    }
    
    class FullCovariance {
        -Sigma
        -_sigma_sqrt
        +initialize_estimator()
        +values_in_time()
        +compile_to_cvxpy()
    }
    
    class DiagonalCovariance {
        -sigma_squares
        -_sigmas_parameter
        +initialize_estimator()
        +values_in_time()
        +compile_to_cvxpy()
    }
    
    class FactorModelCovariance {
        -F
        -d
        -Sigma_F
        -num_factors
        +initialize_estimator()
        +values_in_time()
        +compile_to_cvxpy()
    }
    
    class RiskForecastError {
        -sigma_squares
        -_sigmas_parameter
        +initialize_estimator()
        +values_in_time()
        +compile_to_cvxpy()
    }
    
    class WorstCaseRisk {
        -risks
        +initialize_estimator()
        +values_in_time()
        +compile_to_cvxpy()
    }
    
    Cost <|-- FullCovariance
    Cost <|-- DiagonalCovariance
    Cost <|-- FactorModelCovariance
    Cost <|-- RiskForecastError
    Cost <|-- WorstCaseRisk
```

Sources: [cvxportfolio/risks.py:35-368](), [cvxportfolio/costs.py:98-175]()

## Risk Model Integration in the System

Risk models integrate with the broader system architecture as components of policy optimization and constraints.

```mermaid
flowchart TD
    subgraph "Data Flow"
        MD["MarketData"]
        HR["Historical Returns"]
        HV["Historical Volumes"]
        CP["Current Prices"]
        MD --> HR
        MD --> HV
        MD --> CP
    end

    subgraph "Risk Model Estimation"
        RM["Risk Models"]
        FC["FullCovariance"]
        DC["DiagonalCovariance"]
        FMC["FactorModelCovariance"]
        RFE["RiskForecastError"]
        WCR["WorstCaseRisk"]
        
        RM --> FC
        RM --> DC
        RM --> FMC
        RM --> RFE
        RM --> WCR
        
        HR --> FC
        HR --> DC
        HR --> FMC
        HR --> RFE
    end

    subgraph "Policy Components"
        RF["ReturnsForecast"]
        TC["Transaction Costs"]
        HC["Holding Costs"]
        CON["Constraints"]
    end

    subgraph "Optimization Policy"
        SPO["SinglePeriodOptimization"]
        MPO["MultiPeriodOptimization"]
        
        RF --> SPO & MPO
        RM --> SPO & MPO
        TC --> SPO & MPO
        HC --> SPO & MPO
        CON --> SPO & MPO
    end

    subgraph "Simulation"
        SIM["MarketSimulator"]
        
        SPO --> SIM
        MPO --> SIM
        MD --> SIM
    end

    subgraph "Results"
        BR["BacktestResult"]
        SIM --> BR
    end
```

Sources: [cvxportfolio/simulator.py:35-80](), [cvxportfolio/policies.py:672-796]()

## Types of Risk Models

### FullCovariance

The `FullCovariance` class implements a quadratic risk model using the full covariance matrix of asset returns. This is represented mathematically as:

$$(w^+_t - w^b_t)^T \Sigma_t (w^+_t - w^b_t)$$

where $w^+_t$ are the post-trade weights, $w^b_t$ are the benchmark weights, and $\Sigma_t$ is the covariance matrix.

```python
# Basic usage
risk_model = cvx.FullCovariance()

# With custom covariance forecaster
from cvxportfolio.forecast import HistoricalFactorizedCovariance
forecaster = HistoricalFactorizedCovariance(rolling=pd.Timedelta('365d'))
risk_model = cvx.FullCovariance(Sigma=forecaster)
```

By default, `FullCovariance` uses `HistoricalFactorizedCovariance` to compute the full covariance matrix from past returns at each point in time and factorizes it for computational efficiency.

Sources: [cvxportfolio/risks.py:66-150]()

### DiagonalCovariance

The `DiagonalCovariance` class implements a simplified risk model using only the diagonal elements of the covariance matrix (the variances):

$$(w^+_t - w^b_t)^T \mathbf{diag}(\sigma_t^2) (w^+_t - w^b_t)$$

This model ignores correlations between assets, focusing only on individual asset volatilities.

```python
# Basic usage
risk_model = cvx.DiagonalCovariance()

# With custom variance forecaster
from cvxportfolio.forecast import HistoricalVariance
forecaster = HistoricalVariance(half_life=pd.Timedelta('30d'))
risk_model = cvx.DiagonalCovariance(sigma_squares=forecaster)
```

`DiagonalCovariance` is computationally more efficient than `FullCovariance` and can be more stable when correlations are difficult to estimate accurately.

Sources: [cvxportfolio/risks.py:222-291]()

### FactorModelCovariance

The `FactorModelCovariance` class implements a factor model representation of the covariance matrix:

$$(w^+_t - w^b_t)^T (F \Sigma_F F^T + \mathbf{diag}(d)) (w^+_t - w^b_t)$$

where:
- $F$ is the factor exposure matrix
- $\Sigma_F$ is the factor covariance matrix
- $d$ is the vector of idiosyncratic variances

```python
# Basic usage with automatic factor extraction
risk_model = cvx.FactorModelCovariance(num_factors=5)

# With user-provided factors
F = pd.DataFrame(...) # Factor exposures
Sigma_F = pd.DataFrame(...) # Factor covariance
d = pd.Series(...) # Idiosyncratic variances
risk_model = cvx.FactorModelCovariance(F=F, Sigma_F=Sigma_F, d=d)
```

`FactorModelCovariance` provides a good balance between accuracy and computational efficiency, especially for large asset universes.

Sources: [cvxportfolio/risks.py:294-436]()

### RiskForecastError

The `RiskForecastError` class implements a risk model that accounts for the uncertainty in return forecasts:

$$\delta^T |w^+_t - w^b_t|$$

where $\delta$ represents the standard errors of the return estimates.

```python
# Basic usage
risk_model = cvx.RiskForecastError()

# With custom error forecaster
from cvxportfolio.forecast import HistoricalMeanError
forecaster = HistoricalMeanError(rolling=pd.Timedelta('180d'))
risk_model = cvx.RiskForecastError(deltas=forecaster)
```

This model can make portfolios more robust to estimation errors.

Sources: [cvxportfolio/risks.py:153-219]()

### WorstCaseRisk

The `WorstCaseRisk` class considers the worst-case risk across multiple risk models for robust optimization:

```python
# Combining multiple risk models
risk_models = [
    cvx.FullCovariance(),
    cvx.DiagonalCovariance() + 0.25 * cvx.DiagonalCovariance()
]
worst_case_risk = cvx.WorstCaseRisk(risk_models)
```

This approach helps create portfolios that are robust to model uncertainty.

Sources: [cvxportfolio/risks.py:474-531]()

## Using Risk Models

### In Optimization Policies

Risk models are most commonly used as penalty terms in optimization policies:

```python
# Basic mean-variance optimization
policy = cvx.SinglePeriodOptimization(
    cvx.ReturnsForecast() - 0.5 * cvx.FullCovariance(), 
    [cvx.LongOnly(), cvx.LeverageLimit(1)]
)

# Multi-period optimization with factor model
policy = cvx.MultiPeriodOptimization(
    cvx.ReturnsForecast() - 0.5 * cvx.FactorModelCovariance(num_factors=5),
    [cvx.LongOnly(), cvx.LeverageLimit(1)],
    planning_horizon=3
)
```

The coefficient before the risk model (0.5 in the examples) controls the risk aversion level.

Sources: [cvxportfolio/policies.py:672-796](), [examples/risk_models.py:142-149]()

### As Constraints

Risk models can also be used as constraints to enforce volatility limits:

```python
# Target volatility constraint
target_volatility = 0.05 / np.sqrt(252)  # 5% annualized volatility
constraints = [
    cvx.FullCovariance() <= target_volatility**2,
    cvx.LongOnly(),
    cvx.LeverageLimit(1)
]

policy = cvx.SinglePeriodOptimization(
    cvx.ReturnsForecast(),
    constraints
)
```

This constraint ensures that the portfolio's estimated volatility does not exceed the target.

Sources: [examples/market_neutral_nocosts.py:66-75]()

### Combining Risk Models

Risk models can be combined for more robust risk management:

```python
# Weighted combination of risk models
risk_model = 0.6 * cvx.FullCovariance() + 0.4 * cvx.DiagonalCovariance()

# Combined with transaction costs and holding costs
objective = cvx.ReturnsForecast() \
    - gamma_risk * risk_model \
    - gamma_trade * cvx.TransactionCost() \
    - cvx.HoldingCost()
```

Combining different risk models can provide more stable estimates and better out-of-sample performance.

Sources: [examples/market_neutral.py:78-83]()

## Performance Considerations

Risk models vary significantly in computational cost:

| Risk Model | Performance | Memory Usage | Appropriate Universe Size |
|------------|-------------|--------------|---------------------------|
| DiagonalCovariance | Very fast | Low | Any size |
| FactorModelCovariance | Fast with few factors | Medium | Up to thousands of assets |
| FullCovariance | Slowest | High | Up to hundreds of assets |
| RiskForecastError | Fast | Low | Any size |
| WorstCaseRisk | Depends on component models | Depends on component models | Depends on component models |

For large universes (500+ assets):
- Consider using `FactorModelCovariance` with a small number of factors
- Set `ignore_dpp=True` in policy constructors to disable DPP caching for large problems
- Use appropriate solvers (ECOS for smaller problems, CLARABEL for larger ones)

```python
# Efficient setup for large universes
policy = cvx.SinglePeriodOptimization(
    cvx.ReturnsForecast() - cvx.FactorModelCovariance(num_factors=5),
    [cvx.LongOnly(), cvx.LeverageLimit(1)],
    ignore_dpp=True,
    solver='CLARABEL'
)
```

Sources: [examples/market_neutral.py:83-92](), [examples/market_neutral_nocosts.py:80-83]()

## Common Pitfalls

1. **Non-convexity issues**: Ensure combinations of risk models remain convex. For example, using a negative coefficient with a risk model can create non-convex objectives, which will raise `ConvexityError`.

2. **Estimation errors**: Historical covariance matrices can be poorly estimated with limited data. Consider:
   - Using longer history
   - Applying exponential smoothing (set `half_life` parameter)
   - Using factor models with a small number of factors

3. **Computational challenges**: Full covariance models with large universes can be computationally intensive:
   - First-time calculations may be slow but are cached for future use
   - Consider using simpler models for initial testing

4. **Risk constraint feasibility**: When using risk models as constraints, ensure the constraint is feasible. An overly tight risk constraint may result in infeasible optimization problems.

Sources: [cvxportfolio/tests/test_simulator.py:554-568]()

## Examples

### Basic Mean-Variance Optimization

```python
import cvxportfolio as cvx

# Create a policy with full covariance risk model
policy = cvx.SinglePeriodOptimization(
    cvx.ReturnsForecast() - 0.5 * cvx.FullCovariance(),
    [cvx.LongOnly(), cvx.LeverageLimit(1)]
)

# Backtest the policy
simulator = cvx.StockMarketSimulator(['AAPL', 'MSFT', 'GOOG', 'AMZN'])
result = simulator.backtest(policy)
```

### Market Neutral Strategy with Target Volatility

```python
import cvxportfolio as cvx
import numpy as np

# Target volatility (5% annualized)
target_volatility = 0.05 / np.sqrt(252)

# Create a policy with volatility constraint
policy = cvx.SinglePeriodOptimization(
    cvx.ReturnsForecast(),
    [
        cvx.FullCovariance() <= target_volatility**2,
        cvx.DollarNeutral(),
        cvx.MarketNeutral(),
        cvx.LeverageLimit(7)
    ]
)
```

### Multi-Factor Risk Model for Large Universe

```python
import cvxportfolio as cvx

# Create a policy with factor model risk
policy = cvx.SinglePeriodOptimization(
    cvx.ReturnsForecast() - cvx.FactorModelCovariance(num_factors=5),
    [cvx.LongOnly(), cvx.LeverageLimit(1)],
    ignore_dpp=True,
    solver='CLARABEL'
)

# Backtest with a large universe
simulator = cvx.StockMarketSimulator(large_universe_list)
result = simulator.backtest(policy)
```

Sources: [examples/market_neutral_nocosts.py:62-83](), [examples/strategies/sp500_targetvol_daily.py:28-46]()

---

# Page: Transaction Costs

# Transaction Costs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cvxportfolio/costs.py](cvxportfolio/costs.py)
- [cvxportfolio/estimator.py](cvxportfolio/estimator.py)
- [cvxportfolio/policies.py](cvxportfolio/policies.py)
- [cvxportfolio/result.py](cvxportfolio/result.py)
- [cvxportfolio/returns.py](cvxportfolio/returns.py)
- [cvxportfolio/risks.py](cvxportfolio/risks.py)
- [cvxportfolio/simulator.py](cvxportfolio/simulator.py)
- [cvxportfolio/tests/test_simulator.py](cvxportfolio/tests/test_simulator.py)
- [examples/__init__.py](examples/__init__.py)
- [examples/case_shiller.py](examples/case_shiller.py)
- [examples/dow30.py](examples/dow30.py)
- [examples/hello_world.py](examples/hello_world.py)
- [examples/multiperiod_tcost.py](examples/multiperiod_tcost.py)
- [examples/sp500_ndx100.py](examples/sp500_ndx100.py)
- [examples/timing.py](examples/timing.py)

</details>



## Purpose and Scope

This page documents the transaction cost modeling system in Cvxportfolio. Transaction costs are expenses incurred when executing trades in financial markets, and they can significantly impact portfolio performance. This page explains how transaction costs are modeled, implemented, and used in both simulation and optimization within the Cvxportfolio framework. For information about holding costs, which are separate costs associated with maintaining positions, see [Holding Costs](#2.4.4).

## Transaction Cost Model

The transaction cost model in Cvxportfolio represents trade execution costs through a mathematical formulation that incorporates several real-world factors affecting trading costs.

### Mathematical Formulation

The transaction cost model is defined as:

```math
\phi_t(z_t) = \sum_i a_i |z_{t,i}| + \sum_i b_i \frac{|\sigma_i z_{t,i}|^{1+d/2}}{\mathcal{V}_i^{1/2}}
```

Where:
- $z_t$ is the vector of trade weights at time $t$
- $a_i$ is the linear cost coefficient for asset $i$ (half-spread)
- $b_i$ is the non-linear market impact coefficient for asset $i$
- $\sigma_i$ is the asset's volatility
- $\mathcal{V}_i$ is the asset's trading volume
- $d$ is the exponent parameter (typically 1.5)

This formula has two main components:
1. **Linear costs**: Proportional to trade size, representing fixed costs like bid-ask spread
2. **Non-linear market impact**: Costs that increase superlinearly with trade size, representing price impact

### Transaction Cost Components

Transaction costs diagram:

```mermaid
graph TD
    subgraph "Transaction Cost Model"
        TC["Transaction Cost"] --> LC["Linear Cost Component"]
        TC --> NLC["Non-linear Market Impact Component"]
        
        LC --> |"Fixed percentage of trade value"| SP["Spread Parameter (a)"]
        
        NLC --> VOL["Asset Volatility (sigma)"]
        NLC --> EXP["Impact Exponent (default=1.5)"]
        NLC --> TVOL["Trading Volume (V)"]
        NLC --> IMP["Impact Parameter (b)"]
    end
    
    subgraph "Input Parameters"
        TW["Trade Weights (z)"] --> TC
        PP["Current Prices"] --> TC
        MV["Market Volumes"] --> TC
        H["Current Holdings"] --> TC
    end
    
    subgraph "Cost Application"
        TC --> SIM["Simulation (Realized Costs)"]
        TC --> OPT["Optimization (Cost Penalty)"]
    end
```

Sources: [cvxportfolio/costs.py:645-728]()

## Implementation in Cvxportfolio

Cvxportfolio provides two main classes for transaction costs:

1. **`TransactionCost`** - The general transaction cost class
2. **`StocksTransactionCost`** - A specialized subclass with defaults for stock markets

### Class Structure

```mermaid
classDiagram
    Cost <|-- SimulatorCost
    SimulatorCost <|-- TransactionCost
    TransactionCost <|-- StocksTransactionCost
    
    class Cost {
      +compile_to_cvxpy()
    }
    
    class SimulatorCost {
      +simulate()
      +initialize_estimator()
    }
    
    class TransactionCost {
      +a: spread parameter
      +b: price impact parameter
      +sigma_hat: volatility estimate
      +volume_hat: volume estimate
      +exponent: impact exponent
      +compile_to_cvxpy()
      +simulate_recursive()
    }
    
    class StocksTransactionCost {
      +Default parameters for stocks
    }
```

Sources: [cvxportfolio/costs.py:515-750]()

### Key Parameters

The `TransactionCost` class takes the following parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `a` | Linear cost coefficient (half-spread) | 0.0025 (StocksTransactionCost) |
| `b` | Non-linear market impact coefficient | 0.1 (StocksTransactionCost) |
| `sigma_hat` | Volatility estimate | HistoricalStandardDeviation |
| `volume_hat` | Volume estimate | HistoricalMeanVolume |
| `exponent` | Price impact exponent | 1.5 |

Sources: [cvxportfolio/costs.py:645-728](), [cvxportfolio/costs.py:945-968]()

### StocksTransactionCost

The `StocksTransactionCost` class provides default parameters that are typical for liquid US stocks:

```python
StocksTransactionCost(
    a=0.0025,  # Half-spread of 25 basis points
    b=0.1,     # Non-linear impact coefficient
    sigma_hat=HistoricalStandardDeviation,  # Volatility forecast 
    volume_hat=HistoricalMeanVolume,        # Volume forecast
    exponent=1.5  # Standard exponent for price impact
)
```

Sources: [cvxportfolio/costs.py:945-968]()

## Transaction Costs in Simulation

Transaction costs are a critical component of the simulation process in backtest scenarios.

### Integration with MarketSimulator

The `MarketSimulator` class applies transaction costs at each step of a backtest. The simulator:

1. Gets trade decisions from a policy
2. Computes the transaction costs
3. Deducts the costs from the cash account
4. Updates portfolio holdings

```mermaid
sequenceDiagram
    participant P as Policy
    participant S as MarketSimulator
    participant TC as TransactionCost
    
    S->>P: Request trade decision
    P->>S: Return trade weights (z)
    S->>S: Convert weights to dollar trades (u)
    S->>TC: Compute cost for trades
    TC->>S: Return cost value
    S->>S: Deduct cost from cash account
    S->>S: Update holdings with new positions
```

Sources: [cvxportfolio/simulator.py:344-361](), [cvxportfolio/simulator.py:232-367]()

### Cost Calculation in Simulation

During simulation, transaction costs are calculated for realized trades using:

```python
realized_costs = {cost.__class__.__name__: getattr(cost,
        'simulate_recursive' if hasattr(cost, 'simulate_recursive')
        else 'simulate')(
            t=t, u=u, h_plus=h_plus, past_volumes=past_volumes,
            current_volumes=current_volumes, past_returns=past_returns,
            current_returns=current_returns, current_prices=current_prices,
            current_weights=current_weights, 
            current_portfolio_value=current_portfolio_value,
            t_next=t_next)
        for cost in self.costs}
```

Sources: [cvxportfolio/simulator.py:344-355]()

## Transaction Costs in Optimization

Transaction costs are included in optimization-based policies as penalty terms in the objective function.

### Single-Period Optimization

In single-period optimization, transaction costs are added to the objective function:

```python
policy = cvx.SinglePeriodOptimization(
    cvx.ReturnsForecast() - gamma_risk * cvx.FullCovariance() 
    - gamma_trade * cvx.StocksTransactionCost(),
    constraints=[cvx.LongOnly(), cvx.LeverageLimit(1)]
)
```

Sources: [examples/dow30.py:77-81]()

### Multi-Period Optimization

Multi-period optimization considers transaction costs over multiple time periods, which can lead to trade splitting strategies:

```mermaid
graph LR
    subgraph "Multi-Period Optimization"
        PH["Planning Horizon"]
        TC["Transaction Costs"]
        RS["Risk and Return"]
        
        PH --> |"Enables"| TS["Trade Splitting"]
        TC --> |"Encourages"| TS
        TS --> |"Reduces"| MI["Market Impact"]
        TS --> |"Improves"| NR["Net Return"]
        RS --> |"Balances"| NR
    end
```

Multi-period optimization allows the policy to trade gradually over time rather than all at once, which can reduce overall transaction costs when the market impact component is significant.

Sources: [examples/multiperiod_tcost.py:30-44](), [cvxportfolio/policies.py:673-796]()

## Examples and Best Practices

### Example: Basic Usage

```python
# Basic transaction cost in a single-period optimization policy
policy = cvx.SinglePeriodOptimization(
    cvx.ReturnsForecast() - 0.5 * cvx.FullCovariance() 
    - cvx.StocksTransactionCost(),
    [cvx.LongOnly(), cvx.LeverageLimit(1)]
)
```

### Example: Real Estate Portfolio with High Transaction Costs

For asset classes with high transaction costs, like real estate, transaction costs become especially important:

```python
# Real estate transaction cost example
LINEAR_TCOST = 0.05  # 5% transaction cost
policy = cvx.MultiPeriodOptimization(
    cvx.ReturnsForecast() - gamma_risk * cvx.FactorModelCovariance() 
    - cvx.TransactionCost(a=LINEAR_TCOST, b=None),
    [cvx.LongOnly(applies_to_cash=True)],
    planning_horizon=6
)
```

Sources: [examples/case_shiller.py:101-108]()

### Example: Custom Transaction Cost Parameters

```python
# Custom transaction cost parameters
custom_tcost = cvx.TransactionCost(
    a=0.001,         # 10 basis points half-spread
    b=0.05,          # Lower market impact
    exponent=2.0,    # Quadratic impact model
    sigma_hat=my_custom_volatility_forecast,
    volume_hat=my_custom_volume_forecast
)
```

### Best Practices

1. **Choose appropriate parameters**: Calibrate transaction cost parameters to your specific market and asset class
2. **Consider multi-period optimization**: For large trades or illiquid assets, multi-period optimization can reduce overall costs
3. **Balance with other objectives**: Transaction costs should be balanced with expected returns and risk
4. **Account for market conditions**: Market impact increases during times of low liquidity
5. **Validate through backtesting**: Compare realized transaction costs with modeled costs

## Transaction Costs in the System Architecture

The following diagram shows how transaction costs fit into the overall Cvxportfolio system:

```mermaid
graph TD
    subgraph "Optimization Framework"
        SPO["SinglePeriodOptimization"]
        MPO["MultiPeriodOptimization"]
        
        OBJ["Objective Function"]
        CON["Constraints"]
        
        OBJ --> RET["ReturnsForecast"]
        OBJ --> RISK["Risk Models"]
        OBJ --> TC["TransactionCost"]
        OBJ --> HC["HoldingCost"]
        
        SPO --> OBJ
        SPO --> CON
        MPO --> OBJ
        MPO --> CON
    end
    
    subgraph "Simulation Framework"
        SIM["MarketSimulator"]
        SS["StockMarketSimulator"]
        
        COSTS["Simulator Costs"]
        COSTS --> STC["StocksTransactionCost"]
        COSTS --> SHC["StocksHoldingCost"]
        
        SIM --> COSTS
        SS --> COSTS
    end
    
    subgraph "Execution Process"
        POLICY["Policy"]
        MD["MarketData"]
        POLICY --> TRADE["Trading Decision"]
        MD --> SIM
        POLICY --> SIM
        
        SIM --> RESULT["BacktestResult"]
    end
    
    TC --> STC
```

Sources: [cvxportfolio/simulator.py:60-65](), [cvxportfolio/costs.py:35-74](), [cvxportfolio/policies.py:740-742]()

## Conclusion

Transaction costs are a fundamental component of portfolio optimization and simulation in Cvxportfolio. The implementation allows for flexible modeling of both linear and non-linear costs, which can significantly impact portfolio performance. By understanding and properly configuring transaction cost parameters, users can develop more realistic and effective investment strategies.

Sources: [cvxportfolio/costs.py:35-74](), [cvxportfolio/simulator.py:60-65](), [examples/hello_world.py:42-43]()

---

# Page: Holding Costs

# Holding Costs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cvxportfolio/costs.py](cvxportfolio/costs.py)
- [cvxportfolio/estimator.py](cvxportfolio/estimator.py)
- [cvxportfolio/policies.py](cvxportfolio/policies.py)
- [cvxportfolio/result.py](cvxportfolio/result.py)
- [cvxportfolio/returns.py](cvxportfolio/returns.py)
- [cvxportfolio/risks.py](cvxportfolio/risks.py)
- [cvxportfolio/simulator.py](cvxportfolio/simulator.py)
- [cvxportfolio/tests/__main__.py](cvxportfolio/tests/__main__.py)
- [cvxportfolio/tests/test_result.py](cvxportfolio/tests/test_result.py)
- [cvxportfolio/tests/test_simulator.py](cvxportfolio/tests/test_simulator.py)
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
- [examples/strategies/marketneutral_daily.py](examples/strategies/marketneutral_daily.py)
- [examples/strategies/marketneutral_daily_hyper_parameters.json](examples/strategies/marketneutral_daily_hyper_parameters.json)

</details>



Holding costs represent the expenses associated with maintaining positions in a portfolio over time. In cvxportfolio, these costs include borrowing fees for short positions, potential fees for long positions, and dividend income from assets. This page documents how holding costs are modeled and implemented in the library for both simulation and optimization purposes.

For information about transaction costs that occur when trading, see [Transaction Costs](#2.4.3).

## 1. Overview

Holding costs are a critical component of portfolio management, particularly for strategies involving short positions or leveraged portfolios. These costs directly impact portfolio performance and can significantly influence optimal asset allocation decisions.

In cvxportfolio, holding costs are represented mathematically as:

$$s^T_t {(h^+_t)}_- + l^T_t {(h^+_t)}_+ - d^T_t h^+_t$$

Where:
- $s_t$ represents the short borrowing fees
- $l_t$ represents fees on long positions
- $d_t$ represents dividend rates
- ${(h^+_t)}_-$ denotes the negative (short) components of the post-trade holdings
- ${(h^+_t)}_+$ denotes the positive (long) components of the post-trade holdings

The holding costs are deducted from the portfolio value at each time step in a simulation, and they are included as a penalty term in the objective function for optimization-based policies.

```mermaid
graph TD
    subgraph "Holding Cost Components"
        SF["Short Fees"] --> HC["Holding Costs"]
        LF["Long Fees"] --> HC
        DIV["Dividends"] --> HC
    end
    
    subgraph "Usage Contexts"
        HC --> SIM["Simulation"]
        HC --> OPT["Optimization"]
    end
    
    subgraph "Simulation"
        SIM --> SMC["StockMarketSimulator"]
        SIM --> BT["Backtest Results"]
    end
    
    subgraph "Optimization"
        OPT --> SPO["SinglePeriodOptimization"]
        OPT --> MPO["MultiPeriodOptimization"]
    end
```

Sources: [cvxportfolio/costs.py:515-564](). 

## 2. Holding Cost Classes

The cvxportfolio library provides two main classes for holding costs:

### 2.1 Base HoldingCost Class

The `HoldingCost` class is the generic implementation that can be used for any type of assets. It allows for flexible specification of short fees, long fees, dividends, and other parameters.

```mermaid
classDiagram
    class SimulatorCost {
        +simulate()
    }
    class Cost {
        +compile_to_cvxpy()
    }
    Cost <|-- SimulatorCost
    SimulatorCost <|-- HoldingCost
    HoldingCost <|-- StocksHoldingCost
    
    class HoldingCost {
        +short_fees
        +long_fees
        +dividends
        +periods_per_year
        +__init__(short_fees, long_fees, dividends, periods_per_year)
        +values_in_time()
        +compile_to_cvxpy()
    }
    
    class StocksHoldingCost {
        +__init__(short_fees=5.0, long_fees=None, dividends=None)
    }
```

Sources: [cvxportfolio/costs.py:515-613](), [cvxportfolio/costs.py:95-111]()

#### Key Parameters

The `HoldingCost` class accepts the following parameters:

- **short_fees**: Annual percentage fees applied to short positions. These represent the cost of borrowing securities for short sales.
- **long_fees**: Annual percentage fees applied to long positions. These could represent management fees or other costs of maintaining long positions.
- **dividends**: Dividend rates per period that provide income from assets.
- **periods_per_year**: Number of trading periods per year, used to convert annual fee percentages to per-period fees.

In optimization, the `periods_per_year` parameter is estimated from historical data by default. In simulation, the actual time length between trading periods is used to calculate the holding cost, which means weekend periods will have higher holding costs than weekday periods.

Sources: [cvxportfolio/costs.py:515-564](), [cvxportfolio/costs.py:455-513]()

### 2.2 StocksHoldingCost Class

The `StocksHoldingCost` class is a specialized version of `HoldingCost` with default values suitable for liquid stocks in the US market.

```python
# Default parameters for StocksHoldingCost
short_fees = 5.0  # 5% annual borrowing fee for short positions
long_fees = None  # No fees on long positions by default
dividends = None  # No dividend modeling by default
```

This class provides a convenient way to include realistic holding costs for stock portfolios without needing to specify all parameters individually.

Sources: [cvxportfolio/costs.py:866-885]()

## 3. Using Holding Costs in Simulation

### 3.1 Default Inclusion in StockMarketSimulator

The `StocksHoldingCost` class is included by default in the `StockMarketSimulator`, which means that backtest results automatically account for the cost of borrowing securities for short positions.

```mermaid
graph LR
    subgraph "MarketSimulator"
        MS["MarketSimulator"]
        SMS["StockMarketSimulator"]
        MS --> SMS
    end
    
    subgraph "Default Costs"
        STC["StocksTransactionCost"]
        SHC["StocksHoldingCost"]
    end
    
    SMS --> STC
    SMS --> SHC
    
    SHC --> SHORT["short_fees: 5.0%"]
    
    subgraph "Backtest"
        BT["backtest()"]
        RES["BacktestResult"]
    end
    
    SMS --> BT
    BT --> RES
    RES --> COSTS["costs['StocksHoldingCost']"]
```

Sources: [cvxportfolio/simulator.py:803-865](), [cvxportfolio/result.py:234-242]()

### 3.2 Custom Holding Costs in Simulation

You can provide custom holding costs to the simulator by specifying them in the `costs` parameter:

```python
simulator = cvx.MarketSimulator(
    universe, 
    costs=[cvx.HoldingCost(short_fees=10)]  # Custom 10% annual borrowing fee
)
backtest_result = simulator.backtest(policy)
```

The holding costs are applied at each time step in the simulation, directly reducing the portfolio's cash balance.

Sources: [cvxportfolio/simulator.py:344-366](), [cvxportfolio/simulator.py:803-865]()

## 4. Using Holding Costs in Optimization

### 4.1 Including Holding Costs in Policy Objectives

Holding costs can be included in the objective of optimization-based policies to make the optimizer aware of these costs when determining the optimal allocation:

```python
policy = cvx.SinglePeriodOptimization(
    objective = cvx.ReturnsForecast() 
        - 0.5 * cvx.FullCovariance() 
        - cvx.HoldingCost(short_fees=10),  # 10% annual borrowing fee
    constraints = [cvx.LeverageLimit(3)]
)
```

By including holding costs in the objective, the optimizer will balance expected returns against risk and the cost of maintaining positions, potentially reducing the allocation to assets with high borrowing fees.

Sources: [cvxportfolio/costs.py:55-71](), [examples/strategies/marketneutral_daily.py:58-71]()

### 4.2 Balancing Holding Costs with Other Objectives

The impact of holding costs on the optimization can be controlled by multiplying the holding cost term by a coefficient:

```python
gamma_hold = 2.0  # Increase importance of holding costs

policy = cvx.SinglePeriodOptimization(
    cvx.ReturnsForecast() 
    - 0.5 * cvx.FullCovariance() 
    - gamma_hold * cvx.StocksHoldingCost(),
    constraints = [cvx.LeverageLimit(3)]
)
```

The coefficient `gamma_hold` determines how much the optimizer should prioritize minimizing holding costs relative to other objectives like maximizing expected returns or minimizing risk.

Sources: [examples/strategies/marketneutral_daily.py:58-71](), [cvxportfolio/costs.py:110-142]()

## 5. Implementation Details

### 5.1 Conversion of Annual Fees to Per-Period Fees

Holding costs are typically specified as annual percentages, but they need to be applied on a per-period basis in both simulation and optimization. The library handles this conversion internally:

```mermaid
graph TD
    subgraph "Annual Fees"
        AF["Annual Fee (e.g., 5%)"]
    end
    
    subgraph "Conversion Logic"
        PPY["Periods Per Year Calculation"]
        CONV["Annual to Per-Period Conversion"]
    end
    
    subgraph "Applied Fees"
        OP["Optimization: Estimated Average Period Length"]
        SIM["Simulation: Actual Period Length"]
    end
    
    AF --> CONV
    PPY --> CONV
    CONV --> OP
    CONV --> SIM
    
    subgraph "Special Case"
        WE["Weekend Periods: Higher Per-Period Fee"]
        WD["Weekday Periods: Lower Per-Period Fee"]
    end
    
    SIM --> WE
    SIM --> WD
```

In optimization, the average period length is estimated from historical data. In simulation, the actual time difference between consecutive trading timestamps is used, which means that holding costs over weekends or holidays will be higher than on normal trading days.

Sources: [cvxportfolio/costs.py:455-513](), [cvxportfolio/costs.py:333-345]()

### 5.2 Handling in Simulation vs. Optimization

The `HoldingCost` class behaves differently in simulation and optimization contexts:

**In Simulation**:
- Applied to post-trade holdings for each period
- Uses actual period length for fee calculation
- Directly reduces the portfolio's cash balance

**In Optimization**:
- Included as a penalty term in the objective function
- Uses estimated average period length
- Influences the optimizer's allocation decisions

The `YearDividedByTradingPeriod` helper class is used to handle this difference in behavior.

Sources: [cvxportfolio/costs.py:455-513](), [cvxportfolio/simulator.py:344-366]()

## 6. Practical Examples

### 6.1 Market Neutral Strategy with Holding Costs

Here's an example from the codebase that shows a market neutral strategy that incorporates holding costs:

```python
# Define strategy with holding costs
TARGET_LEVERAGE = 7
ANNUAL_SHORT_FEE = 0.5  # percent

policy = cvx.SinglePeriodOptimization(
    cvx.ReturnsForecast()
    - gamma_hold_hp * cvx.StocksHoldingCost(short_fees=ANNUAL_SHORT_FEE)
    - gamma_trade_hp * cvx.StocksTransactionCost(),
    [
        cvx.LeverageLimit(TARGET_LEVERAGE),
        cvx.MarketNeutral(),
        cvx.DollarNeutral(),
        cvx.FullCovariance() <= cvx.AnnualizedVolatility(TARGET_ANNUAL_VOL),
    ]
)
```

This strategy uses optimization to balance expected returns against transaction costs and holding costs within constraints like leverage limits and market neutrality.

Sources: [examples/strategies/marketneutral_daily.py:58-71]()

### 6.2 Impact of Holding Costs on Portfolio Allocation

The impact of holding costs is particularly relevant for strategies that involve:

1. **Short positions**: Borrowing fees for short positions can significantly impact returns, especially for hard-to-borrow securities.
2. **Leveraged portfolios**: Higher leverage means more exposure to holding costs.
3. **Long-term positions**: The longer positions are held, the more impact holding costs have on cumulative returns.

By including holding costs in optimization, the policy will tend to:
- Reduce allocation to assets with high borrowing fees
- Potentially prefer long positions over short positions
- Consider the trade-off between expected returns and ongoing costs

Sources: [cvxportfolio/costs.py:515-564](), [cvxportfolio/simulator.py:344-366]()

## 7. Summary

Holding costs are an essential component of portfolio management that can significantly impact performance over time. The cvxportfolio library provides flexible tools for modeling these costs in both simulation and optimization contexts:

- The `HoldingCost` class provides a generic implementation for any asset type
- The `StocksHoldingCost` class offers convenient defaults for stock portfolios
- Holding costs can be included both in simulation (for accurate backtesting) and in optimization (for cost-aware allocation decisions)
- The system handles the conversion between annual percentage fees and per-period fees automatically

Understanding and properly accounting for holding costs is crucial for developing realistic trading strategies, especially those involving short positions or leveraged portfolios.

---

# Page: Constraints

# Constraints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cvxportfolio/constraints/__init__.py](cvxportfolio/constraints/__init__.py)
- [cvxportfolio/constraints/base_constraints.py](cvxportfolio/constraints/base_constraints.py)
- [cvxportfolio/constraints/constraints.py](cvxportfolio/constraints/constraints.py)
- [cvxportfolio/tests/test_integration.py](cvxportfolio/tests/test_integration.py)
- [docs/constraints.rst](docs/constraints.rst)
- [docs/examples.rst](docs/examples.rst)
- [docs/examples/case_shiller.rst](docs/examples/case_shiller.rst)
- [docs/examples/data_cleaning.rst](docs/examples/data_cleaning.rst)
- [docs/examples/dow30.rst](docs/examples/dow30.rst)
- [docs/examples/etfs.rst](docs/examples/etfs.rst)
- [docs/examples/market_neutral.rst](docs/examples/market_neutral.rst)
- [docs/examples/market_neutral_nocosts.rst](docs/examples/market_neutral_nocosts.rst)
- [docs/examples/timing.rst](docs/examples/timing.rst)
- [docs/examples/user_provided_forecasters.rst](docs/examples/user_provided_forecasters.rst)

</details>



This page documents the constraints system in cvxportfolio, which enables users to impose specific limitations on portfolio optimization. Constraints are essential for creating realistic portfolio strategies by enforcing conditions such as leverage limits, long-only positions, or market neutrality.

## Overview of Constraints

In cvxportfolio, constraints are mathematical expressions that limit the possible values of optimization variables. They are applied to the portfolio weights or trades when using optimization-based policies such as `SinglePeriodOptimization` or `MultiPeriodOptimization`.

```mermaid
flowchart TD
    subgraph "Portfolio Optimization"
        OBJ["Objective Function"]
        CON["Constraints"]
        OPT["Optimizer"]
        
        OBJ --> OPT
        CON --> OPT
        OPT --> RES["Optimal Portfolio Weights"]
    end
    
    subgraph "Constraint Types"
        BC["Base Constraints"]
        EC["Equality Constraints"]
        IC["Inequality Constraints"]
        
        BC --> EC
        BC --> IC
        
        EC --> E1["DollarNeutral"]
        EC --> E2["MarketNeutral"]
        EC --> E3["FixedImbalance"]
        
        IC --> I1["LongOnly"]
        IC --> I2["LeverageLimit"]
        IC --> I3["MaxWeights"]
        IC --> I4["MinWeights"]
    end
```

Sources: [cvxportfolio/constraints/constraints.py:35-78](), [cvxportfolio/constraints/base_constraints.py:19-34]()

Constraints can be either equality constraints (e.g., "sum of weights equals 1") or inequality constraints (e.g., "weights must be non-negative"). The library provides a comprehensive set of pre-defined constraints that cover most common portfolio requirements.

## Constraint Class Hierarchy

The constraints in cvxportfolio follow a clear class hierarchy that allows for a consistent interface and easy extension.

```mermaid
classDiagram
    class Constraint {
        +compile_to_cvxpy()
    }
    
    class EqualityConstraint {
        +compile_to_cvxpy()
        #_compile_constr_to_cvxpy()
        #_rhs()
    }
    
    class InequalityConstraint {
        +compile_to_cvxpy()
        #_compile_constr_to_cvxpy()
        #_rhs()
    }
    
    class CostInequalityConstraint {
        -cost
        -value
        +_compile_constr_to_cvxpy()
        +_rhs()
    }
    
    Constraint <|-- EqualityConstraint
    Constraint <|-- InequalityConstraint
    InequalityConstraint <|-- CostInequalityConstraint
    
    EqualityConstraint <|-- DollarNeutral
    EqualityConstraint <|-- MarketNeutral
    EqualityConstraint <|-- FixedImbalance
    
    InequalityConstraint <|-- LongOnly
    InequalityConstraint <|-- LeverageLimit
    InequalityConstraint <|-- MaxWeights
    InequalityConstraint <|-- MinWeights
```

Sources: [cvxportfolio/constraints/base_constraints.py:25-136](), [cvxportfolio/constraints/constraints.py:37-77]()

The three base classes are:

1. **`Constraint`**: The top-level abstract base class that defines the interface for all constraints.
2. **`EqualityConstraint`**: Base class for constraints that require equality (=).
3. **`InequalityConstraint`**: Base class for constraints that impose an upper or lower bound (≤ or ≥).

The `CostInequalityConstraint` is a specialized class that allows using objective function terms as constraints, enabling expressions like `cvx.FullCovariance() <= target_volatility**2`.

## Available Constraint Types

Cvxportfolio provides a wide range of constraint implementations for different portfolio strategy requirements. Below is a summary of key constraint types:

### Weight-Based Constraints

| Constraint | Description | Type | Mathematics |
|------------|-------------|------|-------------|
| `LongOnly` | Requires all weights to be non-negative | Inequality | w_t + z_t ≥ 0 |
| `LeverageLimit` | Limits the sum of absolute weights | Inequality | ‖(w_t + z_t)_{1:n}‖₁ ≤ L^max |
| `MaxWeights` | Sets upper limits on asset weights | Inequality | (w_t + z_t)_{1:n} ≤ w^max |
| `MinWeights` | Sets lower limits on asset weights | Inequality | (w_t + z_t)_{1:n} ≥ w^min |
| `MaxHoldings` | Limits on holdings in value units | Inequality | (h_t + u_t)_{1:n} ≤ h^max |
| `MinHoldings` | Minimum holdings in value units | Inequality | (h_t + u_t)_{1:n} ≥ h^min |

Sources: [cvxportfolio/constraints/constraints.py:305-331](), [cvxportfolio/constraints/constraints.py:403-426](), [cvxportfolio/constraints/constraints.py:698-737](), [cvxportfolio/constraints/constraints.py:780-866]()

### Trade-Based Constraints

| Constraint | Description | Type | Mathematics |
|------------|-------------|------|-------------|
| `MaxTradeWeights` | Maximum trade in weight units | Inequality | (z_t)_{1:n} ≤ z^max |
| `MinTradeWeights` | Minimum trade in weight units | Inequality | (z_t)_{1:n} ≥ z^min |
| `MaxTrades` | Maximum trade in value units | Inequality | (u_t)_{1:n} ≤ u^max |
| `MinTrades` | Minimum trade in value units | Inequality | (u_t)_{1:n} ≥ u^min |
| `TurnoverLimit` | Limits total turnover as fraction | Inequality | ‖(z_t)_{1:n}‖₁/2 ≤ δ |
| `ParticipationRateLimit` | Limits trades as fraction of volumes | Inequality | |

Sources: [cvxportfolio/constraints/constraints.py:522-696](), [cvxportfolio/constraints/constraints.py:195-223](), [cvxportfolio/constraints/constraints.py:226-302]()

### Market Exposure Constraints

| Constraint | Description | Type | Mathematics |
|------------|-------------|------|-------------|
| `DollarNeutral` | Equal long and short exposures | Equality | (w_t + z_t)_{n+1} = 1 |
| `MarketNeutral` | Zero beta to market | Equality | (w_t^b)^T Σ_t (w_t + z_t) = 0 |
| `FixedImbalance` | Control long-short imbalance | Equality | (w_t + z_t)_{n+1} = 1 - imbalance |
| `NoCash` | Zero cash balance | Equality | (w_t + z_t)_{n+1} = 0 |
| `LongCash` | Non-negative cash balance | Inequality | (w_t + z_t)_{n+1} ≥ 0 |

Sources: [cvxportfolio/constraints/constraints.py:505-520](), [cvxportfolio/constraints/constraints.py:120-191](), [cvxportfolio/constraints/constraints.py:80-118](), [cvxportfolio/constraints/constraints.py:487-502]()

### Benchmark-Relative Constraints

| Constraint | Description | Type | Mathematics |
|------------|-------------|------|-------------|
| `MaxBenchmarkDeviation` | Maximum weight deviation from benchmark | Inequality | (w_t + z_t - w_t^bm)_{1:n} ≤ w^max |
| `MinBenchmarkDeviation` | Minimum weight deviation from benchmark | Inequality | (w_t + z_t - w_t^bm)_{1:n} ≥ w^min |

Sources: [cvxportfolio/constraints/constraints.py:868-943]()

## Using Constraints in Policies

Constraints are provided as a list to optimization policies. Here's how they are typically used:

```python
import cvxportfolio as cvx

# Define constraints
constraints = [
    cvx.LongOnly(),                 # All weights must be positive
    cvx.LeverageLimit(1.5),         # Total leverage <= 1.5
    cvx.MaxWeights(0.1)             # No asset can exceed 10% weight
]

# Create policy with constraints
policy = cvx.SinglePeriodOptimization(
    objective=cvx.ReturnsForecast() - 0.5 * cvx.FullCovariance(),
    constraints=constraints
)

# Run backtest
result = cvx.MarketSimulator(universe).backtest(policy)
```

Constraints can be combined to create complex portfolio requirements. The optimization solver will find the best portfolio that satisfies all constraints simultaneously.

Sources: [cvxportfolio/constraints/__init__.py:35-62]()

## Time-Varying Constraints

Many constraints can accept time-varying parameters, allowing constraints to change over time based on market conditions or other factors:

```python
# Time-varying leverage limit
time_series_limits = pd.Series({
    pd.Timestamp('2020-01-01'): 1.2,
    pd.Timestamp('2020-06-01'): 1.5,
    pd.Timestamp('2021-01-01'): 1.0
})
leverage_constraint = cvx.LeverageLimit(time_series_limits)

# Asset-specific and time-varying weight limits
weight_df = pd.DataFrame({
    'AAPL': [0.05, 0.08, 0.10],
    'MSFT': [0.06, 0.07, 0.09]
}, index=[pd.Timestamp('2020-01-01'), pd.Timestamp('2020-06-01'), pd.Timestamp('2021-01-01')])
max_weights = cvx.MaxWeights(weight_df)
```

The library handles interpolation between dates and missing values appropriately during simulation.

Sources: [cvxportfolio/constraints/constraints.py:709-723](), [cvxportfolio/constraints/constraints.py:421-423]()

## Soft Constraints

In addition to hard constraints, cvxportfolio supports soft constraints, which are implemented as penalty terms in the objective function rather than strict requirements:

```python
policy = cvx.SinglePeriodOptimization(
    objective=cvx.ReturnsForecast() - 0.5 * cvx.FullCovariance() 
              - 10 * cvx.SoftConstraint(cvx.LeverageLimit(3))
)
```

Soft constraints allow for flexibility in satisfying constraints, with the penalty weight controlling how strictly the constraint is enforced.

Sources: [docs/constraints.rst:77-127]()

## Cost Inequality as Constraint

Since version 0.4.6, you can use objective function terms as constraints, which enables expressing things like risk budgets:

```python
# Limit portfolio volatility
risk_limit = cvx.FullCovariance() <= target_volatility**2

# Or in annualized terms
risk_limit_annualized = cvx.FullCovariance() <= cvx.AnnualizedVolatility(0.05)  # 5% annualized

policy = cvx.SinglePeriodOptimization(cvx.ReturnsForecast(), [risk_limit])
```

This allows for more expressive portfolio constraints based on risk and cost models.

Sources: [docs/constraints.rst:128-154](), [cvxportfolio/tests/test_integration.py:131-151]()

## Example: Market Neutral Portfolio

One of the more advanced constraints is `MarketNeutral`, which ensures the portfolio maintains zero exposure to market movements:

```mermaid
flowchart LR
    subgraph "Market Neutral Implementation"
        BM["Benchmark Policy\n(MarketBenchmark)"]
        COV["Covariance Forecaster\n(HistoricalFactorizedCovariance)"]
        MN["MarketNeutral Constraint"]
        
        BM --> |"benchmark weights"| MN
        COV --> |"covariance matrix"| MN
        MN --> |"enforce constraint"| OPT["Optimization"]
    end
    
    subgraph "Mathematical Expression"
        EQ["(w_t^b)^T Σ_t (w_t + z_t) = 0"]
    end
    
    MN --> EQ
```

Sources: [cvxportfolio/constraints/constraints.py:120-191](), [docs/examples/market_neutral.rst:1-51](), [docs/examples/market_neutral_nocosts.rst:1-41]()

The `MarketNeutral` constraint uses a covariance matrix and benchmark weights to ensure that the portfolio has zero beta with respect to the benchmark (typically the market). This is particularly useful for creating hedge fund-like strategies that aim to be uncorrelated with market movements.

## Additional Resources

For more examples of constraints in action, see:
- Market Neutral Strategy examples
- DOW30 and ETF portfolio examples
- Case-Shiller multi-period optimization

These examples show how constraints can be combined to create sophisticated portfolio strategies that meet specific investment objectives.

Sources: [docs/examples/market_neutral.rst:1-51](), [docs/examples/market_neutral_nocosts.rst:1-41](), [docs/examples/dow30.rst:1-71](), [docs/examples/case_shiller.rst:1-64](), [docs/examples/etfs.rst:1-54]()

---

# Page: Forecasting Models

# Forecasting Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cvxportfolio/forecast.py](cvxportfolio/forecast.py)
- [cvxportfolio/hyperparameters.py](cvxportfolio/hyperparameters.py)
- [cvxportfolio/tests/test_constraints.py](cvxportfolio/tests/test_constraints.py)
- [cvxportfolio/tests/test_costs.py](cvxportfolio/tests/test_costs.py)
- [cvxportfolio/tests/test_estimator.py](cvxportfolio/tests/test_estimator.py)
- [cvxportfolio/tests/test_forecast.py](cvxportfolio/tests/test_forecast.py)
- [cvxportfolio/tests/test_hyperparameters.py](cvxportfolio/tests/test_hyperparameters.py)
- [cvxportfolio/tests/test_policies.py](cvxportfolio/tests/test_policies.py)
- [cvxportfolio/tests/test_returns.py](cvxportfolio/tests/test_returns.py)
- [cvxportfolio/tests/test_risks.py](cvxportfolio/tests/test_risks.py)
- [docs/estimators.rst](docs/estimators.rst)
- [docs/forecasts.rst](docs/forecasts.rst)
- [docs/internals.rst](docs/internals.rst)
- [docs/manual.rst](docs/manual.rst)
- [examples/user_provided_forecasters.py](examples/user_provided_forecasters.py)

</details>



## Introduction

The forecasting system in cvxportfolio provides mechanisms for estimating financial metrics based on historical market data. These forecasting models are critical components that estimate expected returns, risk (as variances or covariances), and traded volumes, which are then used by optimization policies to make trading decisions.

This page describes the forecasting architecture and available forecasting models. For information about specific objective terms that use these forecasters, see [Objective Terms](#2.4).

## Core Forecasting Architecture

The forecasting system is built on a hierarchical class structure that enables efficient computation, particularly in sequential backtesting scenarios where forecasts need to be updated at each time step.

```mermaid
classDiagram
    class BaseForecast {
        +values_in_time_recursive()
        +estimate()
        -_CACHED
    }
    
    class UpdatingForecaster {
        +initialize_estimator()
        +finalize_estimator()
        +values_in_time()
        -_initial_compute()
        -_online_update()
    }
    
    class SumForecaster {
        +half_life
        +rolling
        -_batch_compute()
        -_single_compute()
        -_emw_weights()
    }
    
    BaseForecast <|-- UpdatingForecaster
    UpdatingForecaster <|-- SumForecaster
    
    class OnPastReturns {
        -_dataframe_selector()
    }
    
    class OnPastVolumes {
        -_dataframe_selector()
    }
    
    SumForecaster <|-- OnPastReturns
    SumForecaster <|-- OnPastVolumes
    
    class VectorSum
    class VectorCount
    class JointSum
    class JointCount
    
    SumForecaster <|-- VectorSum
    SumForecaster <|-- VectorCount
    SumForecaster <|-- JointSum
    SumForecaster <|-- JointCount
    
    class HistoricalMeanReturn
    class HistoricalVariance
    class HistoricalStandardDeviation
    class HistoricalMeanVolume
    class HistoricalCovariance
    
    BaseForecast <|-- HistoricalMeanReturn
    BaseForecast <|-- HistoricalVariance
    HistoricalVariance <|-- HistoricalStandardDeviation
    BaseForecast <|-- HistoricalMeanVolume
    BaseForecast <|-- HistoricalCovariance
```

Sources: [cvxportfolio/forecast.py:114-924]()

### Key Components

- **BaseForecast**: Base class with caching support and estimation interface
- **UpdatingForecaster**: Supports incremental updates over time
- **SumForecaster**: Provides rolling window and exponential weighting capabilities
- **Specialized Forecasters**: Implementation of specific forecasting models

## Working with Forecasters

Forecasters in cvxportfolio are designed to work efficiently in a backtesting environment where they:

1. Read historical data up to the current point in time 
2. Make a forecast for the next period
3. Update their state as time progresses

```mermaid
sequenceDiagram
    participant P as "Policy/Optimizer"
    participant F as "Forecaster"
    participant MD as "MarketData"
    
    P->>F: initialize_estimator()
    
    loop For each time step t
        P->>MD: serve(t)
        MD-->>P: past_returns, past_volumes, current_prices
        P->>F: values_in_time_recursive(t, past_returns, ...)
        
        alt First time forecasting
            F->>F: _initial_compute()
        else Updating previous forecast
            F->>F: _online_update()
        end
        
        F-->>P: forecast for time t
    end
    
    P->>F: finalize_estimator()
```

Sources: [cvxportfolio/forecast.py:246-304](), [cvxportfolio/forecast.py:169-232]()

### Rolling Windows and Exponential Smoothing

Most forecasters support two key parameters that control how historical data is weighted:

- **rolling**: A time window (as `pd.Timedelta` or `np.inf`) that defines how far back to look
- **half_life**: Controls exponential decay of older observations (as `pd.Timedelta` or `np.inf`)

These parameters allow users to control the balance between long-term and short-term trends in their forecasts.

Sources: [cvxportfolio/forecast.py:313-432]()

## Available Forecasting Models

### Return Forecasters

```mermaid
graph TD
    subgraph "Return Forecasters"
        HMR["HistoricalMeanReturn"]
        RMR["RegressionMeanReturn"]
    end
    
    subgraph "Components"
        SumPR["SumPastReturns"]
        CPR["CountPastReturns"]
    end
    
    HMR --> SumPR
    HMR --> CPR
    RMR --> Regressors["UserProvidedRegressor"]
```

Sources: [cvxportfolio/forecast.py:556-602](), [cvxportfolio/forecast.py:925-989]()

**HistoricalMeanReturn**: Calculates the mean of historical returns, optionally with a rolling window and/or exponential decay.

```python
# Example usage
from cvxportfolio.forecast import HistoricalMeanReturn
import pandas as pd

# Use 1-year half-life exponential weighting with 5-year lookback
returns_forecast = HistoricalMeanReturn(
    half_life=pd.Timedelta(days=365),
    rolling=pd.Timedelta(days=365*5))
```

### Risk Forecasters

```mermaid
graph TD
    subgraph "Risk Forecasters"
        HV["HistoricalVariance"]
        HS["HistoricalStandardDeviation"]
        HME["HistoricalMeanError"]
        HC["HistoricalCovariance"]
        HFC["HistoricalFactorizedCovariance"]
        HLRC["HistoricalLowRankCovarianceSVD"]
    end
    
    HV --> SRPS["SumPastReturnsSquared"]
    HV --> CPR["CountPastReturns"]
    
    HS --> HV
    HME --> HV
    
    HC --> JSR["JointSumPastReturns"]
    HC --> JCR["JointCountPastReturns"]
```

Sources: [cvxportfolio/forecast.py:603-754](), [cvxportfolio/forecast.py:811-924]()

**HistoricalVariance**: Computes the variance of historical returns, with optional Kelly adjustment.

**HistoricalCovariance**: Estimates the full covariance matrix of asset returns.

The `kelly` parameter (default=True) controls whether to compute:
- `kelly=True`: E[r^2] (used in Kelly gambling objective)
- `kelly=False`: E[r^2] - E[r]^2 (classical variance definition)

### Volume Forecasters

```mermaid
graph TD
    subgraph "Volume Forecasters"
        HMV["HistoricalMeanVolume"]
    end
    
    HMV --> SPV["SumPastVolumes"]
    HMV --> CPV["CountPastVolumes"]
```

Sources: [cvxportfolio/forecast.py:777-809]()

**HistoricalMeanVolume**: Estimates the average trading volume for each asset, which is useful for transaction cost modeling.

## Custom Forecasters

Users can create custom forecasters by implementing either:

1. A simple callable with a `values_in_time` method that returns forecasts
2. A full forecaster class that inherits from `BaseForecast`

Example of a simple custom forecaster:

```python
class WindowMeanReturns:
    def __init__(self, window=20):
        self.window = window
        
    def values_in_time(self, past_returns, **kwargs):
        # Skip cash returns (last column)
        return past_returns.iloc[-self.window:, :-1].mean()
```

Sources: [examples/user_provided_forecasters.py:47-94]()

## Key Implementation Features

### Efficient Recursive Updates

Forecasters optimize computation by only updating with new data rather than recomputing from scratch at each time step.

```mermaid
graph TD
    subgraph "Recursive Update Flow"
        Start["New time step"] --> Check{"Is first call?"}
        Check -->|Yes| Initial["_initial_compute()"]
        Check -->|No| Update["_online_update()"]
        
        Initial --> Store["Store result"]
        Update --> Store
        
        Store --> Next["Return forecast"]
    end
```

Sources: [cvxportfolio/forecast.py:276-304]()

### Caching Mechanism

Forecasters implement an optional caching system to avoid redundant computations:

1. **Online caching**: When multiple terms need the same forecast within a time step
2. **Offline caching**: Storing forecasts on disk for reuse across multiple backtests

This is particularly valuable for computationally expensive operations like estimating large covariance matrices.

Sources: [cvxportfolio/forecast.py:148-167]()

### Handling of Missing Data

Forecasters carefully handle missing data (`np.nan` values) to ensure robust estimates:

- Count non-NaN values for proper normalization
- Skip over NaN values in computations 
- Raise appropriate errors when there are insufficient observations

Sources: [cvxportfolio/forecast.py:482-526]()

## Forecaster Integration in Portfolio Optimization

```mermaid
graph TD
    subgraph "Portfolio Optimization"
        RF["ReturnsForecast"]
        FC["FullCovariance"]
        DC["DiagonalCovariance"]
        TC["TransactionCost"]
    end
    
    subgraph "Forecasters"
        HMR["HistoricalMeanReturn"]
        HC["HistoricalCovariance"]
        HV["HistoricalVariance"]
        HMV["HistoricalMeanVolume"]
        HS["HistoricalStandardDeviation"]
    end
    
    RF -->|default| HMR
    FC -->|default| HC
    DC -->|default| HV
    TC -->|volume estimation| HMV
    TC -->|volatility estimation| HS
    
    subgraph "Policy"
        SPO["SinglePeriodOptimization"]
    end
    
    RF --> SPO
    FC --> SPO
    TC --> SPO
```

Sources: [cvxportfolio/forecast.py:93-101](), [cvxportfolio/tests/test_policies.py:345-377]()

Forecasters are typically used as parameters to objective terms in optimization policies:

```python
import cvxportfolio as cvx
import pandas as pd

# Define forecasters with custom parameters
returns_forecast = cvx.ReturnsForecast(
    r_hat=cvx.forecast.HistoricalMeanReturn(
        half_life=pd.Timedelta(days=90)))
        
risk_model = cvx.FullCovariance(
    Sigma=cvx.forecast.HistoricalCovariance(
        half_life=pd.Timedelta(days=90),
        rolling=pd.Timedelta(days=365*3)))

# Use forecasters in a policy
policy = cvx.SinglePeriodOptimization(
    returns_forecast - 2 * risk_model - cvx.TransactionCost(),
    constraints=[cvx.LongOnly(), cvx.LeverageLimit(1)])
```

Sources: [cvxportfolio/tests/test_forecast.py:89-100](), [cvxportfolio/forecast.py:85-97]()

## Conclusion

The forecasting system in cvxportfolio provides a flexible and efficient framework for estimating financial metrics needed in portfolio optimization. By supporting various forecasting models with features like rolling windows, exponential weighting, and efficient recursive updates, it helps users create realistic and computationally practical trading strategies.

---

# Page: Strategy Implementation

# Strategy Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/strategies/dow30_daily.py](examples/strategies/dow30_daily.py)
- [examples/strategies/dow30_daily_initial_holdings.json](examples/strategies/dow30_daily_initial_holdings.json)
- [examples/strategies/dow30_daily_target_weights.json](examples/strategies/dow30_daily_target_weights.json)
- [examples/strategies/ftse100_daily.py](examples/strategies/ftse100_daily.py)
- [examples/strategies/ftse100_daily_hyper_parameters.json](examples/strategies/ftse100_daily_hyper_parameters.json)
- [examples/strategies/ftse100_daily_initial_holdings.json](examples/strategies/ftse100_daily_initial_holdings.json)
- [examples/strategies/ftse100_daily_target_weights.json](examples/strategies/ftse100_daily_target_weights.json)
- [examples/strategies/ndx100_daily.py](examples/strategies/ndx100_daily.py)
- [examples/strategies/ndx100_daily_hyper_parameters.json](examples/strategies/ndx100_daily_hyper_parameters.json)
- [examples/strategies/ndx100_daily_initial_holdings.json](examples/strategies/ndx100_daily_initial_holdings.json)
- [examples/strategies/ndx100_daily_target_weights.json](examples/strategies/ndx100_daily_target_weights.json)
- [examples/strategies/sp500_daily.py](examples/strategies/sp500_daily.py)
- [examples/strategies/sp500_daily_hyper_parameters.json](examples/strategies/sp500_daily_hyper_parameters.json)
- [examples/strategies/sp500_daily_initial_holdings.json](examples/strategies/sp500_daily_initial_holdings.json)
- [examples/strategies/sp500_daily_target_weights.json](examples/strategies/sp500_daily_target_weights.json)
- [examples/strategies/strategy_executor.py](examples/strategies/strategy_executor.py)
- [examples/universes.py](examples/universes.py)
- [strategies_runner.sh](strategies_runner.sh)

</details>



## Purpose and Scope

This document describes how trading strategies are implemented and executed in the cvxportfolio library. It focuses on the operational aspects of defining, optimizing, and automatically running portfolio optimization strategies on different market indices on a regular schedule. This page covers the strategy execution framework, hyperparameter optimization system, and the structure of market-specific strategy implementations.

For information on the core simulation components used by strategies, see [Simulator](#2.1). For details on policy definition, see [Policies](#2.2). For information on specific objective terms used in strategies, see [Objective Terms](#2.4).

## Strategy Implementation Overview

The strategy implementation framework enables automated daily execution of portfolio optimization policies. The system handles:

1. Regular execution of strategies at specific market times
2. Hyperparameter optimization to tune strategy performance
3. Persistence of strategy weights and holdings in JSON files
4. Coordinated execution through a cron-based scheduler

### Strategy Implementation Architecture

```mermaid
flowchart TD
    subgraph "Strategy Definition Layer"
        SD[Strategy Definitions]
        SD --> S1["dow30_daily.py"]
        SD --> S2["ndx100_daily.py"]
        SD --> S3["ftse100_daily.py"]
        SD --> S4["sp500_daily.py"]
        
        S1 --> |"define"| PF1["policy()"]
        S2 --> |"define"| PF2["policy()"]
        S3 --> |"define"| PF3["policy()"] 
        S4 --> |"define"| PF4["policy()"]
    end
    
    subgraph "Strategy Execution Layer"
        SE["strategy_executor.py"]
        SE --> EXEC["execute_strategy()"]
        SE --> HPO["optimize_hyperparameters()"]
        CRON["strategies_runner.sh"]
        CRON --> |"runs"| SE
    end
    
    subgraph "Persistence Layer"
        TW["*_target_weights.json"]
        IH["*_initial_holdings.json"]
        HP["*_hyper_parameters.json"]
        EXEC --> TW
        EXEC --> IH
        HPO --> HP
    end
    
    subgraph "Core Library Layer"
        PO["Policy Objects"]
        MD["Market Data"]
        SIM["Simulator"]
    end
    
    PF1 --> |"creates"| PO
    PF2 --> |"creates"| PO
    PF3 --> |"creates"| PO
    PF4 --> |"creates"| PO
    
    PO --> |"used by"| EXEC
    MD --> |"feeds"| EXEC
    SIM --> |"powers"| EXEC
```

Sources: [examples/strategies/strategy_executor.py], [strategies_runner.sh], [examples/strategies/dow30_daily.py], [examples/strategies/ndx100_daily.py], [examples/strategies/ftse100_daily.py], [examples/strategies/sp500_daily.py]

## Strategy Definition

Strategies in cvxportfolio are defined as Python modules that specify:

1. A trading universe (list of ticker symbols)
2. A policy function that creates a portfolio optimization policy
3. Hyperparameter optimization parameters (objective function, time period)
4. Any strategy-specific constraints or objectives

### Strategy Components

Each strategy file follows a common pattern:

```mermaid
classDiagram
    class "Strategy Module" {
        UNIVERSE: list
        HYPERPARAMETER_OPTIMIZATION_START: datetime
        OBJECTIVE_FUNCTION: function
        policy(gamma_risk, gamma_trade, data): Policy
    }
    
    class "Policy Function" {
        +Creates optimization policy
        +Defines objectives
        +Sets constraints
        +Configures market data
    }
    
    class "SinglePeriodOptimization" {
        +objective: terms
        +constraints: list
        +market_data: MarketData
    }
    
    class "StrategyExecutor" {
        +execute_strategy()
        +optimize_hyperparameters()
        +get_data()
        +save_target_weights()
        +save_initial_holdings()
        +save_hyper_parameters()
    }
    
    "Strategy Module" --> "Policy Function" : defines
    "Policy Function" --> "SinglePeriodOptimization" : creates
    "StrategyExecutor" --> "Strategy Module" : loads
    "StrategyExecutor" --> "Policy Function" : calls
```

Sources: [examples/strategies/dow30_daily.py], [examples/strategies/ndx100_daily.py], [examples/strategies/ftse100_daily.py], [examples/strategies/sp500_daily.py], [examples/strategies/strategy_executor.py]

### Policy Function Structure

The core of each strategy is the `policy()` function, which constructs a cvxportfolio policy object. This function typically:

1. Creates or uses provided market data
2. Defines optimization objectives (return forecasts, risk models, transaction costs)
3. Sets constraints (long-only, leverage limits, etc.)
4. Returns a `SinglePeriodOptimization` policy with the configured components

Example policy function structure:

```
def policy(gamma_risk=15.0, gamma_trade=0.5, data=None):
    # Configure market data if not provided
    if data is None:
        data = cvx.UserProvidedMarketData(...)
    
    # Create optimization policy
    policy = cvx.SinglePeriodOptimization(
        objective=cvx.ReturnsForecast(...) 
            - gamma_risk * cvx.FullCovariance(...) 
            - gamma_trade * cvx.StocksTransactionCost(),
        constraints=[cvx.LongOnly(), cvx.LeverageLimit(1)],
        market_data=data)
    
    return policy
```

Sources: [examples/strategies/dow30_daily.py:31-71](), [examples/strategies/ndx100_daily.py:41-81](), [examples/strategies/ftse100_daily.py:32-72]()

## Strategy Execution Framework

Strategy execution is handled by the `StrategyExecutor` class in `strategy_executor.py`. This class provides methods for loading market data, executing strategies, and saving results.

### Execution Flow

```mermaid
sequenceDiagram
    participant CR as "Cron Job"
    participant SR as "strategies_runner.sh"
    participant SM as "Strategy Module"
    participant SE as "StrategyExecutor"
    participant PF as "policy function"
    participant MD as "Market Data"
    participant JS as "JSON Files"
    participant GIT as "Git Repository"
    
    CR->>SR: Run at scheduled time
    SR->>SM: Import strategy module
    SR->>SE: Create StrategyExecutor
    
    alt Hyperparameter Optimization
        SE->>MD: Load historical data
        SE->>SE: Grid search optimal parameters
        SE->>JS: Save hyper_parameters.json
    else Normal Execution
        SE->>JS: Load hyper_parameters.json
        SE->>MD: Load market data
        SE->>PF: Call with hyperparameters
        PF->>SE: Return policy
        SE->>SE: Execute policy
        SE->>JS: Save target_weights.json
        SE->>JS: Save initial_holdings.json
    end
    
    SR->>GIT: Commit and push changes
```

Sources: [examples/strategies/strategy_executor.py:124-196](), [strategies_runner.sh:20-43]()

### Automatic Scheduling

Strategies are executed by a cron job that runs the `strategies_runner.sh` script at specific times:

- FTSE 100 strategy: 8:30 AM London time (30 minutes after market open)
- Dow 30, NASDAQ 100, S&P 500 strategies: 10:00 AM New York time (30 minutes after market open)

This timing gives data providers sufficient time to update open prices, while still executing near market open.

Sources: [strategies_runner.sh:21-25]()

## Hyperparameter Optimization

Strategies use hyperparameter optimization to tune performance. The main parameters optimized are:

- `gamma_risk`: Controls risk aversion (higher values reduce volatility)
- `gamma_trade`: Controls trading aversion (higher values reduce turnover)

### Optimization Process

```mermaid
flowchart LR
    subgraph "Optimization Process"
        direction TB
        HP["hyperparameter_grid"] --> GS["Grid Search"]
        HPOS["HYPERPARAMETER_OPTIMIZATION_START"] --> BD["Backtest Data Period"]
        
        GS --> |"Evaluates"| OBJ["OBJECTIVE_FUNCTION"]
        BD --> |"Provides"| BT["Backtest"]
        
        BT --> |"Feeds"| OBJ
        OBJ --> |"Evaluates"| SR["Sharpe Ratio/Growth Rate"]
        
        SR --> |"Determines"| BP["Best Parameters"]
        BP --> |"Saved to"| HPF["hyper_parameters.json"]
    end
```

Sources: [examples/strategies/strategy_executor.py:198-252](), [examples/strategies/ndx100_daily_hyper_parameters.json], [examples/strategies/dow30_daily.py:73-84]()

### Parameter Storage

Optimized hyperparameters are stored in JSON files with timestamps, allowing the system to use appropriate parameters for each strategy execution date.

Example hyperparameter storage format:

```json
{
    "2024-01-11 14:30:00+00:00": {
        "gamma_risk": 0.9090909090909091,
        "gamma_trade": 0.6209213230591549
    },
    "2024-02-16 14:30:00+00:00": {
        "gamma_risk": 32.21020000000002,
        "gamma_trade": 0.0922959981770640
    }
}
```

Sources: [examples/strategies/ndx100_daily_hyper_parameters.json], [examples/strategies/ftse100_daily_hyper_parameters.json]

## Strategy Outputs and Persistence

Each strategy execution produces two main outputs saved as JSON files:

1. Target weights: Desired portfolio allocations for the current trading day
2. Initial holdings: Current portfolio holdings before trading

### Target Weights

Target weights represent the desired portfolio allocations calculated by the strategy for the current trading day. These are stored in JSON files with timestamp keys.

Example structure:

```json
{
    "2024-01-25 14:30:00+00:00": {
        "AAPL": 0.23948629917016848,
        "AMGN": 0.03168476054999264,
        "AXP": 9.330616661660874e-10,
        "MSFT": 0.2949673134511626,
        "USDOLLAR": 7.320025293539294e-09,
        "V": 0.074253433218071,
        "WMT": 0.00834701000719241
    }
}
```

Sources: [examples/strategies/dow30_daily_target_weights.json], [examples/strategies/ndx100_daily_target_weights.json]

### Initial Holdings

Initial holdings represent the portfolio state before execution of the current strategy. These are also stored in JSON files with timestamp keys.

Example structure:

```json
{
    "2024-01-25 14:30:00+00:00": {
        "AAPL": 247343.74154663077,
        "AMGN": 32724.3201293945,
        "AXP": 0.0,
        "MSFT": 306070.24554443365,
        "USDOLLAR": -171.00540332195985,
        "V": 76689.90344238284,
        "WMT": 8715.599670410153
    }
}
```

Sources: [examples/strategies/dow30_daily_initial_holdings.json], [examples/strategies/ndx100_daily_initial_holdings.json]

## Market-Specific Strategies

The framework includes implementations for several market indices, each with specific characteristics.

### Implemented Strategy Types

| Strategy | Universe | File | Description |
|----------|----------|------|-------------|
| Dow 30 | 30 stocks + USD | dow30_daily.py | Long-only portfolio on Dow Jones Industrial Average components |
| NASDAQ 100 | 100 stocks + USD | ndx100_daily.py | Long-only portfolio on NASDAQ 100 components |
| FTSE 100 | 100 stocks + GBP | ftse100_daily.py | Long-only portfolio on FTSE 100 components |
| S&P 500 | 500 stocks + USD | sp500_daily.py | Long-only portfolio on S&P 500 components |

Sources: [examples/strategies/dow30_daily.py], [examples/strategies/ndx100_daily.py], [examples/strategies/ftse100_daily.py], [examples/strategies/sp500_daily.py]

### Common Strategy Features

Despite differences in market universes, all implemented strategies share common features:

1. Long-only constraint (no short selling)
2. Unit leverage limit (no borrowing)
3. Mean-variance objective with transaction costs
4. Hyperparameter optimization for risk and trading aversion
5. Daily execution near market open

Source code for defining the universe is managed in `examples/universes.py`, which contains updated ticker lists for each market index.

Sources: [examples/universes.py]

## Integration with Core Library

The strategy implementation system integrates with several core components of the cvxportfolio library:

```mermaid
flowchart TD
    subgraph "Strategy Implementation"
        SE["StrategyExecutor"]
        SM["Strategy Modules"]
        PF["Policy Functions"]
    end
    
    subgraph "Core Library Components"
        PO["Policy Objects"]
        MD["MarketData"]
        OBJ["Objective Terms"]
        CON["Constraints"]
        SIM["MarketSimulator"]
    end
    
    SE --> |"uses"| SIM
    SM --> |"defines"| PF
    PF --> |"creates"| PO
    
    PO --> |"includes"| OBJ
    PO --> |"includes"| CON
    PO --> |"uses"| MD
    
    SE --> |"provides"| MD
    SE --> |"evaluates"| PO
```

Sources: [examples/strategies/strategy_executor.py], [examples/strategies/dow30_daily.py]

Each strategy module defines a policy function that creates a `SinglePeriodOptimization` policy, which is then executed by the `StrategyExecutor`. The policy uses objective terms (return forecasts, risk models, transaction costs) and constraints (long-only, leverage limits) from the core library.

---

# Page: Strategy Executor

# Strategy Executor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/strategies/dow30_daily.py](examples/strategies/dow30_daily.py)
- [examples/strategies/dow30_daily_initial_holdings.json](examples/strategies/dow30_daily_initial_holdings.json)
- [examples/strategies/dow30_daily_target_weights.json](examples/strategies/dow30_daily_target_weights.json)
- [examples/strategies/ndx100_daily.py](examples/strategies/ndx100_daily.py)
- [examples/strategies/ndx100_daily_hyper_parameters.json](examples/strategies/ndx100_daily_hyper_parameters.json)
- [examples/strategies/ndx100_daily_initial_holdings.json](examples/strategies/ndx100_daily_initial_holdings.json)
- [examples/strategies/ndx100_daily_target_weights.json](examples/strategies/ndx100_daily_target_weights.json)
- [examples/strategies/sp500_daily.py](examples/strategies/sp500_daily.py)
- [examples/strategies/sp500_daily_hyper_parameters.json](examples/strategies/sp500_daily_hyper_parameters.json)
- [examples/strategies/sp500_daily_initial_holdings.json](examples/strategies/sp500_daily_initial_holdings.json)
- [examples/strategies/sp500_daily_target_weights.json](examples/strategies/sp500_daily_target_weights.json)
- [examples/strategies/strategy_executor.py](examples/strategies/strategy_executor.py)
- [strategies_runner.sh](strategies_runner.sh)

</details>



The Strategy Executor is a core component in the cvxportfolio framework responsible for running trading strategies, optimizing hyperparameters, and managing the execution workflow. This document describes the architecture, components, and execution flow of the Strategy Executor system.

For information about specific trading strategies that use this executor, see [Market-Specific Strategies](#3.3).

## 1. Purpose and Overview

The Strategy Executor provides a standardized framework for executing portfolio optimization strategies with the following key functions:

1. **Hyperparameter Optimization**: Automatically finds optimal values for strategy parameters using historical data
2. **Strategy Execution**: Runs strategies with optimized parameters to generate target portfolio weights 
3. **Results Management**: Stores results in JSON files and can integrate with version control

The executor is designed to run both as a one-time execution tool and as part of an automated trading system through scheduled cron jobs.

```mermaid
flowchart TD
    subgraph "Strategy Executor System"
        SE["strategy_executor.py"]
        SR["strategies_runner.sh"]
        SF["Strategy Files (e.g., dow30_daily.py)"]
        
        SR -->|executes| SF
        SF -->|imports & calls| SE
    end
    
    subgraph "Outputs"
        TWF["Target Weights JSON"]
        IHF["Initial Holdings JSON"]
        HPF["Hyperparameters JSON"]
    end
    
    subgraph "Inputs"
        MD["Market Data"]
        HP["Hyperparameters"]
        UNI["Trading Universe"]
    end
    
    MD --> SE
    HP --> SE
    UNI --> SF
    
    SE --> TWF
    SE --> IHF
    SE --> HPF
    
    GIT[("Git Repository")]
    
    TWF --> GIT
    IHF --> GIT
    HPF --> GIT
    SR -->|commits changes to| GIT
```

Sources: [examples/strategies/strategy_executor.py:17-33](), [strategies_runner.sh:20-35]()

## 2. Architecture Components

The Strategy Executor framework consists of several key components:

### 2.1 Core Components

```mermaid
classDiagram
    class strategy_executor {
        +main()
        +hyperparameter_optimize()
        -_Runner class
    }
    
    class _Runner {
        -policy
        -universe
        -cash_key
        -objective
        -hyperparameter_opt_start
        -initial_values
        -costs
        +run_hyperparameters()
        +run_execute_strategy()
        -serialize_dict()
        -write_json_file()
    }
    
    class StrategyFile {
        +policy()
        +HYPERPAR_OPTIMIZE_START
        +OBJECTIVE
        +UNIVERSE
    }
    
    class strategies_runner {
        +run strategies
        +commit to git
        +retry on failure
    }
    
    strategy_executor --> _Runner : contains
    StrategyFile --> strategy_executor : calls main()
    strategies_runner --> StrategyFile : executes
```

The key components include:

1. **Strategy Files** - Define specific trading strategies by implementing:
   - A `policy()` function that returns the policy object and hyperparameter mapping
   - Constants for hyperparameter optimization start date, objective function, and universe

2. **strategy_executor.py** - The core executor that provides:
   - `main()` - Entry point processing command-line arguments
   - `hyperparameter_optimize()` - Function to find optimal hyperparameters
   - `_Runner` class - Handles the execution flow and file management

3. **strategies_runner.sh** - Shell script that:
   - Runs as a cron job at specific times
   - Executes strategies with retries in case of failures
   - Commits results to git for version control

Sources: [examples/strategies/strategy_executor.py:53-105](), [examples/strategies/dow30_daily.py:48-69](), [strategies_runner.sh:36-52]()

### 2.2 File Structure

The Strategy Executor operates with the following file organization:

| File Type | Description | Naming Convention | Example |
|-----------|-------------|-------------------|---------|
| Strategy Files | Define policy and parameters | `{name}.py` | `dow30_daily.py` |
| Target Weights | Store calculated weights | `{name}_target_weights.json` | `dow30_daily_target_weights.json` |
| Initial Holdings | Store portfolio holdings | `{name}_initial_holdings.json` | `dow30_daily_initial_holdings.json` |
| Hyperparameters | Store optimized parameters | `{name}_hyper_parameters.json` | `ndx100_daily_hyper_parameters.json` |

Sources: [examples/strategies/strategy_executor.py:633-693](), [examples/strategies/dow30_daily_target_weights.json:1-5]()

## 3. Strategy Configuration

Each strategy file follows a standard pattern and must define:

1. **Policy Function**: Creates and returns a policy object with hyperparameters
2. **Hyperparameter Start Date**: When to begin historical data for optimization
3. **Objective Function**: What metric to optimize (e.g., Sharpe ratio)
4. **Universe**: The set of securities to trade

```python
# Example from dow30_daily.py
def policy(gamma_risk, gamma_trade):
    """Create fresh policy object, also return handles to hyper-parameters."""
    gamma_risk_hp = cvx.Gamma(initial_value=gamma_risk)
    gamma_trade_hp = cvx.Gamma(initial_value=gamma_trade)
    return cvx.SinglePeriodOptimization(
        cvx.ReturnsForecast()
        - gamma_risk_hp * cvx.FullCovariance()
        - gamma_trade_hp * cvx.StocksTransactionCost(),
        [cvx.LongOnly(), cvx.LeverageLimit(1)],
        benchmark=cvx.MarketBenchmark(),
    ), {'gamma_risk': gamma_risk_hp, 'gamma_trade': gamma_trade_hp}
```

The policy function must return both the policy object and a dictionary mapping hyperparameter names to their respective objects. This allows the Strategy Executor to manipulate these parameters during optimization.

Sources: [examples/strategies/dow30_daily.py:48-69](), [examples/strategies/ndx100_daily.py:45-68](), [examples/strategies/sp500_daily.py:43-66]()

## 4. Execution Flow

The Strategy Executor supports two main execution paths:

### 4.1 Hyperparameter Optimization

```mermaid
sequenceDiagram
    participant User/Cron
    participant StrategyFile as "Strategy File"
    participant main as "main()"
    participant Runner as "_Runner"
    participant Optimizer as "hyperparameter_optimize()"
    participant MarketSim as "Market Simulator"
    
    User/Cron->>StrategyFile: python -m strategy hyperparameters
    StrategyFile->>main: Call with 'hyperparameters' argument
    main->>Runner: Create _Runner instance
    main->>Runner: Call run_hyperparameters()
    Runner->>Optimizer: Call with strategy, universe, objective
    Optimizer->>MarketSim: Create simulator
    Optimizer->>MarketSim: Call optimize_hyperparameters()
    MarketSim-->>Optimizer: Return optimal parameter values
    Optimizer-->>Runner: Return optimal parameter dict
    Runner->>Runner: Serialize to JSON
    Runner->>File: Write to {name}_hyper_parameters.json
```

When run with the "hyperparameters" argument, the system:
1. Loads historical market data
2. Creates a simulator with the strategy's universe
3. Calls the optimize_hyperparameters method
4. Saves the optimized parameters to a JSON file

Sources: [examples/strategies/strategy_executor.py:107-131](), [examples/strategies/strategy_executor.py:472-553]()

### 4.2 Strategy Execution

```mermaid
sequenceDiagram
    participant Cron as "Cron Job"
    participant Runner as "strategies_runner.sh"
    participant StrategyFile as "Strategy File"
    participant main as "main()"
    participant RunnerClass as "_Runner"
    participant Policy as "Policy Function"
    
    Cron->>Runner: Run at scheduled time
    Runner->>StrategyFile: python -m strategy strategy
    StrategyFile->>main: Call with 'strategy' argument
    main->>RunnerClass: Create _Runner instance
    main->>RunnerClass: Call run_execute_strategy()
    RunnerClass->>RunnerClass: Load latest hyperparameters
    RunnerClass->>Policy: Create policy with hyperparameters
    RunnerClass->>RunnerClass: Compute target weights
    RunnerClass->>File: Write target weights to JSON
    RunnerClass->>File: Write initial holdings to JSON
    Runner->>Git: Commit and push changes
```

When run with the "strategy" argument, the system:
1. Loads the latest hyperparameter values
2. Creates a policy with these parameters
3. Computes target weights for the current trading day
4. Saves the target weights and updated holdings to JSON files
5. Commits changes to version control through the runner script

Sources: [examples/strategies/strategy_executor.py:555-693](), [strategies_runner.sh:36-52]()

## 5. Automated Execution with Cron

The Strategy Executor is designed to run automatically through cron jobs using the `strategies_runner.sh` script:

```mermaid
flowchart TD
    subgraph "Scheduled Execution"
        CRON["Cron Job"]
        SR["strategies_runner.sh"]
        
        subgraph "Individual Strategies"
            DOW["dow30_daily.py"]
            NDX["ndx100_daily.py"]
            SP5["sp500_daily.py"]
            FTSE["ftse100_daily.py"]
        end
        
        CRON -->|"8:30 London time"| SR
        CRON -->|"10:00 New York time"| SR
        
        SR -->|runs| DOW
        SR -->|runs| NDX
        SR -->|runs| SP5
        SR -->|runs| FTSE
    end
    
    subgraph "Output Files"
        TWF["Target Weights JSON Files"]
        IHF["Initial Holdings JSON Files"]
    end
    
    DOW & NDX & SP5 & FTSE --> TWF
    DOW & NDX & SP5 & FTSE --> IHF
    
    GIT[("Git Repository")]
    
    TWF & IHF --> GIT
    SR -->|"commits & pushes"| GIT
```

The current implementation runs:
- FTSE 100 strategy at 8:30 London time (after London market opens)
- Dow 30, NASDAQ 100, and S&P 500 strategies at 10:00 New York time (after US markets open)

The runner script handles:
- Running each strategy with the "strategy" argument
- Retrying up to 10 times if execution fails
- Committing results to git with date-stamped commit messages
- Pushing changes to the remote repository

Sources: [strategies_runner.sh:20-52]()

## 6. Output Format

### 6.1 Target Weights JSON

The target weights file contains a mapping from timestamps to portfolio allocations:

```json
{
  "2023-12-29 14:30:00+00:00": {
    "AAPL": 0.24535137632451373,
    "AMGN": 0.030145223065459685,
    "AXP": 6.792331213902676e-10,
    // ... other securities
    "WMT": 0.011409990487734063
  },
  // ... other timestamps
}
```

Each entry represents the target portfolio allocation for a specific date, with securities as keys and their target weight (as a percentage of portfolio value) as values. Very small values (near zero) indicate securities that should not be held.

Sources: [examples/strategies/dow30_daily_target_weights.json:101-133]()

### 6.2 Initial Holdings JSON

The initial holdings file tracks the actual portfolio positions:

```json
{
  "2023-12-29 14:30:00+00:00": {
    "AAPL": 246446.89224243152,
    "AMGN": 30225.298461914044,
    "AXP": 0.0,
    // ... other securities
    "USDOLLAR": -199.73287651834698,
    "WMT": 12444.869903564448
  },
  // ... other timestamps
}
```

Each entry represents the actual positions in the portfolio at a specific date, with values in currency units (e.g., dollars). These are used as initial conditions for the next day's optimization.

Sources: [examples/strategies/dow30_daily_initial_holdings.json:101-133]()

## 7. Defining a New Strategy

To create a new strategy:

1. **Create a Strategy File**: Define your policy function and constants

```python
# my_strategy.py
import cvxportfolio as cvx
from ..universes import MY_UNIVERSE

HYPERPAR_OPTIMIZE_START = '2020-01-01'
OBJECTIVE = 'sharpe_ratio'

def policy(gamma_risk, gamma_trade):
    gamma_risk_hp = cvx.Gamma(initial_value=gamma_risk)
    gamma_trade_hp = cvx.Gamma(initial_value=gamma_trade)
    return cvx.SinglePeriodOptimization(
        # Define your objective terms here
    ), {'gamma_risk': gamma_risk_hp, 'gamma_trade': gamma_trade_hp}

if __name__ == '__main__':
    from .strategy_executor import main
    main(policy=policy, hyperparameter_opt_start=HYPERPAR_OPTIMIZE_START,
         objective=OBJECTIVE, universe=MY_UNIVERSE)
```

2. **Run Hyperparameter Optimization**:
```bash
python -m examples.strategies.my_strategy hyperparameters
```

3. **Test Strategy Execution**:
```bash
python -m examples.strategies.my_strategy strategy
```

4. **Add to Cron Job**: Include your strategy in the `strategies_runner.sh` invocation

Sources: [examples/strategies/dow30_daily.py:75-78](), [examples/strategies/ndx100_daily.py:69-126](), [examples/strategies/sp500_daily.py:93-97]()

## 8. Integration with cvxportfolio

The Strategy Executor integrates with the core cvxportfolio library components:

```mermaid
flowchart TD
    subgraph "Strategy Executor Framework"
        SE["strategy_executor.py"]
        SF["Strategy Files"]
    end
    
    subgraph "cvxportfolio Core Components"
        SS["StockMarketSimulator"]
        PL["Policies (SinglePeriodOptimization)"]
        TC["Transaction Costs"]
        RC["Risk Models"]
        FR["Returns Forecast"]
        CN["Constraints"]
    end
    
    subgraph "Market Data Management"
        MD["MarketData"]
        YF["Yahoo Finance"]
        FRED["FRED Data"]
    end
    
    SF -->|defines| PL
    SE -->|uses| SS
    SS -->|uses| MD
    MD -->|sources from| YF
    MD -->|sources from| FRED
    
    PL -->|includes| FR
    PL -->|includes| RC  
    PL -->|includes| TC
    PL -->|includes| CN
```

The Strategy Executor serves as a high-level workflow orchestrator that leverages the core cvxportfolio components:

- **Policies**: Created by strategy files to define optimization objectives
- **StockMarketSimulator**: Used for backtesting and hyperparameter optimization
- **Constraints**: Applied to ensure portfolio meets specific requirements
- **Market Data**: Sourced automatically by the simulator

Sources: [examples/strategies/strategy_executor.py:96-104](), [examples/strategies/dow30_daily.py:62-68]()

## 9. Conclusion

The Strategy Executor provides a standardized framework for defining, optimizing, and automatically executing portfolio optimization strategies. It handles the workflow from hyperparameter optimization to daily execution and result management, enabling automated trading systems with cvxportfolio.

The framework is designed for extensibility, allowing users to define custom strategies by implementing a policy function and a few constants, while the executor handles the complex workflow of optimization, execution, and data management.

Sources: [examples/strategies/strategy_executor.py:17-33]()

---

# Page: Hyperparameter Optimization

# Hyperparameter Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cvxportfolio/forecast.py](cvxportfolio/forecast.py)
- [cvxportfolio/hyperparameters.py](cvxportfolio/hyperparameters.py)
- [cvxportfolio/tests/__main__.py](cvxportfolio/tests/__main__.py)
- [cvxportfolio/tests/test_constraints.py](cvxportfolio/tests/test_constraints.py)
- [cvxportfolio/tests/test_costs.py](cvxportfolio/tests/test_costs.py)
- [cvxportfolio/tests/test_estimator.py](cvxportfolio/tests/test_estimator.py)
- [cvxportfolio/tests/test_forecast.py](cvxportfolio/tests/test_forecast.py)
- [cvxportfolio/tests/test_hyperparameters.py](cvxportfolio/tests/test_hyperparameters.py)
- [cvxportfolio/tests/test_policies.py](cvxportfolio/tests/test_policies.py)
- [cvxportfolio/tests/test_result.py](cvxportfolio/tests/test_result.py)
- [cvxportfolio/tests/test_returns.py](cvxportfolio/tests/test_returns.py)
- [cvxportfolio/tests/test_risks.py](cvxportfolio/tests/test_risks.py)
- [examples/strategies/dow30_daily.py](examples/strategies/dow30_daily.py)
- [examples/strategies/marketneutral_daily.py](examples/strategies/marketneutral_daily.py)
- [examples/strategies/marketneutral_daily_hyper_parameters.json](examples/strategies/marketneutral_daily_hyper_parameters.json)
- [examples/strategies/ndx100_daily.py](examples/strategies/ndx100_daily.py)
- [examples/strategies/ndx100_daily_hyper_parameters.json](examples/strategies/ndx100_daily_hyper_parameters.json)
- [examples/strategies/ndx100_daily_initial_holdings.json](examples/strategies/ndx100_daily_initial_holdings.json)
- [examples/strategies/ndx100_daily_target_weights.json](examples/strategies/ndx100_daily_target_weights.json)
- [examples/strategies/sp500_daily_initial_holdings.json](examples/strategies/sp500_daily_initial_holdings.json)
- [examples/strategies/sp500_daily_target_weights.json](examples/strategies/sp500_daily_target_weights.json)
- [examples/strategies/strategy_executor.py](examples/strategies/strategy_executor.py)

</details>



This page documents the hyperparameter optimization system in cvxportfolio. It explains how to optimize parameters for portfolio policies to achieve better performance according to various objectives. For information about implementing specific strategies, see [Strategy Implementation](#3).

## Overview

Hyperparameter optimization is a critical component of portfolio policy design in cvxportfolio. It allows automatic tuning of parameters like risk aversion coefficients and transaction cost weights to maximize objectives such as Sharpe ratio or growth rate. The system provides infrastructure to search through parameter spaces efficiently and evaluate policy performance under different parameter combinations.

Sources: [examples/strategies/strategy_executor.py:284-350](), [cvxportfolio/hyperparameters.py:31-125]()

## Key Components

```mermaid
flowchart TD
    subgraph "Hyperparameter System"
        HP["HyperParameter Classes"]
        HP --> RHP["RangeHyperParameter"]
        HP --> GAMMA["Gamma"]
        
        OPT["Hyperparameter Optimizer"]
        OPT --> GRID["Grid Search"]
        OPT --> RANDOM["Random Search"]
        
        STORAGE["Parameter Storage"]
        STORAGE --> JSON["JSON Files"]
    end
    
    subgraph "Portfolio System"
        POLICY["Policy Definition"]
        POLICY --> SPO["SinglePeriodOptimization"]
        POLICY --> OBJ["Objective Terms"]
        OBJ --> RISK["Risk Models"]
        OBJ --> TCOST["Transaction Costs"]
        
        BT["Backtesting Engine"]
    end
    
    HP -.-> POLICY
    OPT --> BT
    BT --> OPT
    OPT --> STORAGE
    STORAGE --> POLICY
```

Sources: [cvxportfolio/hyperparameters.py:31-125](), [examples/strategies/strategy_executor.py:55-150]()

## Hyperparameter Classes

The hyperparameter system is built around several key classes:

- **HyperParameter**: Base class for all hyperparameters
- **RangeHyperParameter**: Represents a parameter that can take values from a predefined range
- **Gamma**: A specific type of range hyperparameter commonly used as a multiplier for risk and cost terms

These classes provide a framework for defining parameters that can be optimized and support arithmetic operations to be incorporated into policy definitions.

```mermaid
classDiagram
    class HyperParameter {
        +current_value
        +__mul__(other)
        +__add__(other)
        +__str__()
    }
    
    class RangeHyperParameter {
        +values_range
        +current_value
        +__init__(values_range, current_value)
    }
    
    class Gamma {
        +__init__(current_value=1.0)
    }
    
    HyperParameter <|-- RangeHyperParameter
    RangeHyperParameter <|-- Gamma
```

Sources: [cvxportfolio/hyperparameters.py:42-126](), [cvxportfolio/tests/test_hyperparameters.py:27-39]()

## Optimization Process

The hyperparameter optimization process involves these steps:

1. **Define Parameter Space**: Specify the hyperparameters and their possible values
2. **Run Backtests**: Evaluate policy performance using different hyperparameter combinations
3. **Select Optimal Parameters**: Choose the parameters that maximize the objective function
4. **Save Results**: Store optimized parameters for future use

```mermaid
flowchart TD
    start["Start Optimization"] --> define["Define Parameter Space"]
    define --> initial["Set Initial Values"]
    initial --> backtest["Run Backtest with Parameters"]
    backtest --> evaluate["Evaluate Objective Function"]
    evaluate --> optimal{Is Optimal?}
    optimal -- No --> update["Update Parameters"]
    update --> backtest
    optimal -- Yes --> save["Save Optimal Parameters"]
    save --> end["End Optimization"]
```

Sources: [examples/strategies/strategy_executor.py:284-350](), [examples/strategies/ndx100_daily_hyper_parameters.json:1-18]()

## Integration with Policies

Hyperparameters are integrated into policy definitions as multipliers for objective terms. For example:

```
policy = ReturnsForecast() - Gamma() * FullCovariance() - Gamma() * StocksTransactionCost()
```

This allows the optimization process to adjust the relative weights of different components in the policy.

The system automatically collects all hyperparameters used in a policy definition and includes them in the optimization process.

Sources: [cvxportfolio/tests/test_hyperparameters.py:44-58](), [examples/strategies/ndx100_daily.py:30-50]()

## Parameter Storage

Optimized hyperparameters are stored in JSON files with timestamp-indexed entries. This allows for:

1. Persistence of optimized parameters between runs
2. History tracking of parameter changes over time
3. Periodic re-optimization as market conditions change

Example hyperparameter storage format:

| Timestamp | Parameter Values |
|-----------|------------------|
| 2023-12-27 | `{"gamma_risk": 21.11, "gamma_trade": 0.38}` |
| 2024-01-11 | `{"gamma_risk": 0.90, "gamma_trade": 0.62}` |
| 2024-01-12 | `{"gamma_risk": 51.87, "gamma_trade": 0.38}` |

Sources: [examples/strategies/ndx100_daily_hyper_parameters.json:1-18](), [examples/strategies/strategy_executor.py:168-200]()

## Optimization Strategy

The default optimization strategy is a grid search over the parameter space. For each parameter combination:

1. A backtest is run using historical data
2. The objective function (e.g., Sharpe ratio) is evaluated
3. The parameter set with the best objective value is selected

For policies with multiple hyperparameters, the search can be computationally intensive, but the system implements various optimizations to make it efficient.

```mermaid
flowchart TD
    subgraph "Hyperparameter Optimization"
        init["Initialize Search"]
        grid["Generate Parameter Grid"]
        cache["Cache Setup"]
        
        search["For Each Parameter Set"]
        backtest["Run Backtest"]
        obj["Evaluate Objective"]
        compare["Compare to Best"]
        update["Update Best Parameters"]
        
        save["Save Optimal Parameters"]
    end
    
    init --> grid
    grid --> cache
    cache --> search
    search --> backtest
    backtest --> obj
    obj --> compare
    compare -- Better --> update
    compare -- Worse --> search
    update --> search
    search -- Complete --> save
```

Sources: [examples/strategies/strategy_executor.py:284-350](), [cvxportfolio/forecast.py:134-167]()

## Using Hyperparameter Optimization

To use hyperparameter optimization in your strategies:

1. Define a policy with hyperparameters (usually `Gamma()` objects)
2. Specify the parameter ranges and initial values 
3. Define an objective function (like "sharpe_ratio" or "growth_rate")
4. Run the optimization process
5. Use the optimized parameters in your strategy execution

This process is handled by the strategy executor framework, which manages both optimization and execution of strategies.

Sources: [examples/strategies/strategy_executor.py:55-150](), [examples/strategies/ndx100_daily.py:30-50]()

## Implementation Details

### Parameter Resolution

The system uses the `_resolve_hyperpar` function to resolve hyperparameters to their current values during policy evaluation:

```python
def _resolve_hyperpar(possible_hyperpar):
    """Return current value if input is hyper-parameter, or input itself."""
    if isinstance(possible_hyperpar, HyperParameter):
        return possible_hyperpar.current_value
    return possible_hyperpar
```

This allows hyperparameters to be transparently used in objective term calculations.

### Caching Mechanism

To improve performance during optimization, the system implements caching for expensive computations like covariance matrix estimation. This ensures that when evaluating multiple parameter combinations, redundant calculations are avoided.

### Collecting Hyperparameters

Policies have a `collect_hyperparameters` method that recursively finds all hyperparameter instances within the policy definition. This allows the optimization system to automatically identify which parameters need to be optimized.

Sources: [cvxportfolio/hyperparameters.py:36-40](), [cvxportfolio/forecast.py:134-167](), [cvxportfolio/tests/test_hyperparameters.py:44-58]()

## Example Strategy with Hyperparameters

Below is an example of a strategy definition with hyperparameters:

```python
def policy(gamma_risk=Gamma(values_range=[0.5, 1, 2, 5, 10, 20, 50], current_value=1),
          gamma_trade=Gamma(values_range=[0, 0.1, 0.2, 0.5, 1, 2, 5], current_value=1)):
    """Create a policy with hyperparameters."""
    return cvx.SinglePeriodOptimization(
        cvx.ReturnsForecast() - gamma_risk * cvx.FullCovariance() - 
        gamma_trade * cvx.StocksTransactionCost(),
        constraints=[cvx.LongOnly()])
```

The hyperparameters `gamma_risk` and `gamma_trade` control the weights of the risk model and transaction costs in the objective function, and can be automatically optimized by the system.

Sources: [examples/strategies/ndx100_daily.py:30-50](), [examples/strategies/dow30_daily.py:30-50]()

## Conclusion

Hyperparameter optimization is a powerful feature of cvxportfolio that enables automated tuning of trading policies. By systematically exploring the parameter space and evaluating performance, the system can find parameter values that maximize the desired objective function like Sharpe ratio or growth rate. The optimized parameters are then stored for use in actual trading strategy execution.

---

# Page: Market-Specific Strategies

# Market-Specific Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/strategies/dow30_daily.py](examples/strategies/dow30_daily.py)
- [examples/strategies/dow30_daily_initial_holdings.json](examples/strategies/dow30_daily_initial_holdings.json)
- [examples/strategies/dow30_daily_target_weights.json](examples/strategies/dow30_daily_target_weights.json)
- [examples/strategies/ftse100_daily.py](examples/strategies/ftse100_daily.py)
- [examples/strategies/ftse100_daily_hyper_parameters.json](examples/strategies/ftse100_daily_hyper_parameters.json)
- [examples/strategies/ftse100_daily_initial_holdings.json](examples/strategies/ftse100_daily_initial_holdings.json)
- [examples/strategies/ftse100_daily_target_weights.json](examples/strategies/ftse100_daily_target_weights.json)
- [examples/strategies/ndx100_daily.py](examples/strategies/ndx100_daily.py)
- [examples/strategies/ndx100_daily_hyper_parameters.json](examples/strategies/ndx100_daily_hyper_parameters.json)
- [examples/strategies/ndx100_daily_initial_holdings.json](examples/strategies/ndx100_daily_initial_holdings.json)
- [examples/strategies/ndx100_daily_target_weights.json](examples/strategies/ndx100_daily_target_weights.json)
- [examples/strategies/sp500_daily.py](examples/strategies/sp500_daily.py)
- [examples/strategies/sp500_daily_hyper_parameters.json](examples/strategies/sp500_daily_hyper_parameters.json)
- [examples/strategies/sp500_daily_initial_holdings.json](examples/strategies/sp500_daily_initial_holdings.json)
- [examples/strategies/sp500_daily_target_weights.json](examples/strategies/sp500_daily_target_weights.json)
- [examples/strategies/strategy_executor.py](examples/strategies/strategy_executor.py)
- [examples/universes.py](examples/universes.py)
- [strategies_runner.sh](strategies_runner.sh)

</details>



## Purpose and Scope

This document describes the market-specific strategy implementations available in the cvxportfolio framework. These are pre-configured trading strategies designed for specific market indices that can be executed on a regular schedule. The document covers the structure, configuration, and execution process of these strategies, which currently include implementations for:

- Dow Jones Industrial Average (DOW 30)
- NASDAQ 100
- FTSE 100
- S&P 500

For information about the core strategy executor framework that powers these implementations, see [Strategy Executor](#3.1). For details on hyperparameter optimization techniques used with these strategies, see [Hyperparameter Optimization](#3.2).

## Strategy Architecture

The market-specific strategies follow a common architectural pattern while adapting to the characteristics of each market index. Each strategy is built using the core components of cvxportfolio but configured for a specific universe of securities.

```mermaid
graph TD
    subgraph "Strategy Definition"
        SD[Strategy Module<br>e.g., ndx100_daily.py] --> Universe["Trading Universe<br>(Index Components)"]
        SD --> Policy["Policy Definition<br>(SinglePeriodOptimization)"]
        SD --> Hyperparams["Hyperparameters<br>(gamma_risk, gamma_trade)"]
        SD --> Objective["Objective Function<br>(Sharpe Ratio)"]
        
        Policy --> RF["ReturnsForecast"]
        Policy --> RM["Risk Model<br>(FullCovariance)"]
        Policy --> TC["Transaction Costs"]
        
        subgraph "Constraints"
            LOC["LongOnly"]
            LL["LeverageLimit"]
        end
        
        Policy --> Constraints
    end
    
    subgraph "Execution Framework"
        SE["Strategy Executor"] --> HPO["Hyperparameter<br>Optimization"]
        SE --> Execution["Strategy Execution"]
        
        SD --> SE
        
        HPO --> Hyperparams
        Execution --> TW["Target Weights<br>(JSON)"]
        Execution --> IH["Initial Holdings<br>(JSON)"]
    end
    
    subgraph "Scheduling"
        Cron["Cron Job"] --> Runner["strategies_runner.sh"]
        Runner --> SE
    end
```

Sources:
- [examples/strategies/strategy_executor.py]()
- [examples/strategies/ndx100_daily.py]()
- [examples/strategies/dow30_daily.py]()
- [examples/strategies/ftse100_daily.py]()
- [examples/strategies/sp500_daily.py]()

## Implemented Market Strategies

The following market-specific strategies are implemented in the framework:

| Strategy | Universe | Execution Time | Key Characteristics |
|----------|----------|----------------|---------------------|
| DOW 30   | 30 Dow Jones Industrial Average stocks + USD | 10:00 AM NY time | Long-only, unit leverage, mean-variance with transaction costs |
| NASDAQ 100 | 100 NASDAQ stocks + USD | 10:00 AM NY time | Similar to Dow 30 but with NASDAQ universe |
| FTSE 100 | 100 FTSE stocks + GBP | 8:30 AM London time | Long-only, UK market focused |
| S&P 500 | 500 S&P stocks + USD | 10:00 AM NY time | Long-only, unit leverage, with benchmark closeness constraints |

### Strategy Components Structure

Each market strategy consists of the following key components:

```mermaid
classDiagram
    class "Market Strategy" {
        +trading_universe: list
        +hp_start_time: datetime
        +objective: ObjectiveFunction
        +policy(): Policy
    }
    
    class "Policy Function" {
        +ReturnsForecast
        +RiskModel
        +TransactionCost
        +Constraints
        +gamma_risk
        +gamma_trade
    }
    
    class "Execution Output" {
        +target_weights.json
        +initial_holdings.json
        +hyper_parameters.json
    }
    
    "Market Strategy" --> "Policy Function" : defines
    "Market Strategy" --> "Execution Output" : produces
```

Sources:
- [examples/strategies/dow30_daily.py]()
- [examples/strategies/ndx100_daily.py]()
- [examples/strategies/ftse100_daily.py]()
- [examples/strategies/sp500_daily.py]()
- [strategies_runner.sh]()

## Strategy Implementation Details

### DOW 30 Strategy

The Dow 30 strategy ([examples/strategies/dow30_daily.py]()) implements a long-only, unit leverage allocation on the Dow Jones Industrial Average universe. The strategy uses:

- `SinglePeriodOptimization` policy
- Historical data for returns forecasting
- Full covariance matrix for risk modeling
- Transaction cost modeling

The policy function is defined as:

```python
def policy(universe, **kwargs):
    """Policy function for the strategy."""
    w_b = kwargs.get('w_b', None)  # Previous weights
    
    # Define objective terms
    gamma_risk = kwargs.get('gamma_risk', 5.)
    gamma_trade = kwargs.get('gamma_trade', 0.1)
    
    # Create policy with objective terms and constraints
    return cvx.SinglePeriodOptimization(
        cvx.ReturnsForecast(returns_estimator),
        gamma_risk * cvx.FullCovariance(),
        gamma_trade * cvx.StocksTransactionCost(a=0.1, b=0.1),
        cvx.LongOnly(),
        cvx.LeverageLimit(1)
    )
```

### NASDAQ 100 Strategy

The NASDAQ 100 strategy ([examples/strategies/ndx100_daily.py]()) is similar to the Dow 30 strategy but operates on the NASDAQ 100 universe. It has shown good performance compared to the QQQ ETF benchmark.

### FTSE 100 Strategy

The FTSE 100 strategy ([examples/strategies/ftse100_daily.py]()) applies the approach to the London Stock Exchange's primary index. It uses GBP as the base currency and runs 30 minutes after the London market opens.

### S&P 500 Strategy

The S&P 500 strategy ([examples/strategies/sp500_daily.py]()) has an additional constraint that keeps the allocation close to a market benchmark, making it more suitable for the broader S&P 500 market.

Sources:
- [examples/strategies/dow30_daily.py]()
- [examples/strategies/ndx100_daily.py]()
- [examples/strategies/ftse100_daily.py]()
- [examples/strategies/sp500_daily.py]()

## Execution Flow

The execution of market-specific strategies follows a daily process that is managed through a cron job:

```mermaid
flowchart TD
    subgraph "Daily Execution Process"
        direction LR
        Cron["Cron Job"] --> Runner["strategies_runner.sh"]
        Runner --> Strategy["Market Strategy<br>(e.g., ndx100_daily.py)"]
        Strategy --> Executor["strategy_executor.py"]
        
        Executor --> HPO["Hyperparameter<br>Optimization"]
        Executor --> Execution["Strategy<br>Execution"]
        
        HPO --> HP_JSON["hyper_parameters.json"]
        Execution --> TW_JSON["target_weights.json"]
        Execution --> IH_JSON["initial_holdings.json"]
        
        HP_JSON --> Git["Git Commit & Push"]
        TW_JSON --> Git
        IH_JSON --> Git
    end
```

The strategies are scheduled to run:
- FTSE 100: 8:30 AM London time (30 minutes after London market opens)
- DOW 30, NASDAQ 100, S&P 500: 10:00 AM New York time (30 minutes after US markets open)

Sources:
- [strategies_runner.sh]()
- [examples/strategies/strategy_executor.py]()

## Target Weights and Holdings Output

### Target Weights Format

The strategy generates target portfolio weights that are stored in JSON files with timestamps as keys:

```json
{
    "2023-12-28 14:30:00+00:00": {
        "AAPL": 0.06612813385611992,
        "ABNB": 5.010231657788411e-11,
        "ADBE": 0.012454568997242076,
        ...
        "USDOLLAR": 4.601471657915759e-09
    }
}
```

This represents the target allocation for each asset in the universe.

### Initial Holdings Format

The actual holdings after execution are stored in a similar format, but with values in currency units:

```json
{
    "2023-12-28 14:30:00+00:00": {
        "AAPL": 66784.15979003906,
        "ABNB": 0.0,
        "ADBE": 12546.240051269526,
        ...
        "USDOLLAR": 1309.1837550239634
    }
}
```

These JSON files serve as the interface between the strategy and any execution system.

Sources:
- [examples/strategies/dow30_daily_target_weights.json]()
- [examples/strategies/ndx100_daily_target_weights.json]()
- [examples/strategies/dow30_daily_initial_holdings.json]()
- [examples/strategies/ndx100_daily_initial_holdings.json]()

## Hyperparameter Optimization

Each strategy uses hyperparameter optimization to find optimal values for:

- `gamma_risk`: Controls the trade-off between expected return and risk
- `gamma_trade`: Controls the penalty for trading (transaction costs)

These parameters are stored in JSON files and updated periodically:

```json
{
    "2023-12-27 14:30:00+00:00": {
        "gamma_risk": 21.113776745352606,
        "gamma_trade": 0.3855432894295314
    }
}
```

The optimization process aims to maximize a specified objective function (typically Sharpe ratio) over a historical period.

Sources:
- [examples/strategies/ndx100_daily_hyper_parameters.json]()
- [examples/strategies/ftse100_daily_hyper_parameters.json]()
- [examples/strategies/sp500_daily_hyper_parameters.json]()

## Trading Universe Management

The trading universes for each market strategy are defined in the strategy modules and are based on standard market indices:

```python
# Example from ndx100_daily.py
UNIVERSE = cvx.USDOLLAR + cvx.universes.NDX100
```

The available universes are defined in [examples/universes.py](), which contains up-to-date lists of stock tickers for major indices.

Sources:
- [examples/universes.py]()

## Creating New Market Strategies

To create a new market-specific strategy:

1. Create a new Python module following the pattern of existing strategies
2. Define the trading universe
3. Configure the policy function with appropriate objective terms and constraints
4. Set the hyperparameter optimization period
5. Define the objective function (e.g., Sharpe ratio)
6. Add the strategy to the cron schedule in [strategies_runner.sh]()

The strategy will then be automatically executed and the results stored in JSON files and committed to git.

Sources:
- [examples/strategies/strategy_executor.py]()
- [strategies_runner.sh]()

## Performance Monitoring

The performance of market-specific strategies can be monitored by tracking the changes in the target weights and initial holdings JSON files over time. The git history provides a complete record of the strategy's decisions and performance.

The hyperparameter optimization process periodically updates the strategy parameters to adapt to changing market conditions.

---

# Page: NASDAQ 100 Strategy

# NASDAQ 100 Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TODOs_ROADMAP.rst](TODOs_ROADMAP.rst)
- [examples/etfs.py](examples/etfs.py)
- [examples/market_neutral.py](examples/market_neutral.py)
- [examples/market_neutral_nocosts.py](examples/market_neutral_nocosts.py)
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
- [examples/risk_models.py](examples/risk_models.py)
- [examples/strategies/dow30_daily.py](examples/strategies/dow30_daily.py)
- [examples/strategies/ndx100_daily.py](examples/strategies/ndx100_daily.py)
- [examples/strategies/ndx100_daily_hyper_parameters.json](examples/strategies/ndx100_daily_hyper_parameters.json)
- [examples/strategies/ndx100_daily_initial_holdings.json](examples/strategies/ndx100_daily_initial_holdings.json)
- [examples/strategies/ndx100_daily_target_weights.json](examples/strategies/ndx100_daily_target_weights.json)
- [examples/strategies/sp500_daily_initial_holdings.json](examples/strategies/sp500_daily_initial_holdings.json)
- [examples/strategies/sp500_daily_target_weights.json](examples/strategies/sp500_daily_target_weights.json)
- [examples/strategies/sp500_targetvol_daily.py](examples/strategies/sp500_targetvol_daily.py)
- [examples/strategies/strategy_executor.py](examples/strategies/strategy_executor.py)

</details>



The NASDAQ 100 Strategy is a daily trading strategy implemented within the cvxportfolio framework that focuses on optimizing portfolio allocation across the NASDAQ 100 stock universe. This strategy aims to outperform benchmark indices like the QQQ ETF through a convex optimization approach that balances expected returns against risk and transaction costs.

For information about other market-specific strategies, see the Market-Specific Strategies overview [Market-Specific Strategies](#3.3).

## 1. Strategy Overview

The NASDAQ 100 Strategy implements a single-period optimization policy that trades daily on the NASDAQ 100 universe. It uses historical data to forecast returns and estimate covariance, applies risk and transaction cost constraints, and optimizes for the Sharpe ratio.

```mermaid
flowchart TD
    subgraph "Strategy Configuration"
        Config["NDX100 Configuration"] --> OptStart["Optimization Start: 2012-01-01"]
        Config --> Objective["Objective: Sharpe Ratio"]
        Config --> InitValues["Initial Values: 
        gamma_risk=20, gamma_trade=1"]
    end

    subgraph "Policy Components"
        Policy["NDX100 Policy"] --> RetForecast["ReturnsForecast"]
        Policy --> RiskModel["FullCovariance Risk Model"]
        Policy --> TCost["StocksTransactionCost"]
        Policy --> Constraints["Constraints:
        - LongOnly
        - LeverageLimit(1)"]
        Policy --> Benchmark["Benchmark: Uniform"]
        Policy --> Solver["Solver: CLARABEL"]
    end

    Config --> Policy
    Policy --> Execution["Strategy Execution"]
    Execution --> Results["Trading Decisions"]
```

Sources: [examples/strategies/ndx100_daily.py:35-68](), [examples/strategies/strategy_executor.py:16-33]()

## 2. Policy Implementation

The NASDAQ 100 Strategy is implemented as a `SinglePeriodOptimization` policy, which formulates and solves a convex optimization problem at each trading interval. The policy function creates the optimization model with specific hyperparameters that are tuned to maximize the Sharpe ratio.

### 2.1 Core Policy Components

The policy combines three main components:
- **Returns Forecast**: Predicts expected returns for the securities
- **Risk Model**: Uses a full covariance matrix to model risk
- **Transaction Cost Model**: Accounts for the costs of trading

These components are weighted by hyperparameters that control the trade-off between expected returns, risk aversion, and transaction cost aversion.

```mermaid
classDiagram
    class SinglePeriodOptimization {
        +objective terms
        +constraints
        +benchmark
        +solver
    }
    
    class ReturnsForecast {
        +forecast expected returns
    }
    
    class FullCovariance {
        +estimate risk
    }
    
    class StocksTransactionCost {
        +model trading costs
    }
    
    class Constraints {
        +LongOnly()
        +LeverageLimit(1)
    }
    
    class Hyperparameters {
        +gamma_risk
        +gamma_trade
    }
    
    SinglePeriodOptimization o-- ReturnsForecast
    SinglePeriodOptimization o-- FullCovariance
    SinglePeriodOptimization o-- StocksTransactionCost
    SinglePeriodOptimization o-- Constraints
    Hyperparameters --> SinglePeriodOptimization
```

Sources: [examples/strategies/ndx100_daily.py:45-67]()

### 2.2 Policy Function

The policy function returns both the policy object and handles to its hyperparameters, which is essential for hyperparameter optimization:

```python
def policy(gamma_risk, gamma_trade):
    gamma_risk_hp = cvx.Gamma(initial_value=gamma_risk)
    gamma_trade_hp = cvx.Gamma(initial_value=gamma_trade)
    return cvx.SinglePeriodOptimization(
        cvx.ReturnsForecast()
        - gamma_risk_hp * cvx.FullCovariance()
        - gamma_trade_hp * cvx.StocksTransactionCost(),
        [cvx.LongOnly(), cvx.LeverageLimit(1)],
        benchmark=cvx.Uniform(),
        ignore_dpp=True,
        solver='CLARABEL',
    ), {'gamma_risk': gamma_risk_hp, 'gamma_trade': gamma_trade_hp}
```

Sources: [examples/strategies/ndx100_daily.py:45-67]()

## 3. Strategy Execution Process

The NASDAQ 100 Strategy is executed through the `strategy_executor.py` module, which handles both hyperparameter optimization and daily strategy execution.

### 3.1 Execution Flow

```mermaid
flowchart TD
    Start[Start Execution] --> Mode{Execution Mode}
    
    Mode -->|"hyperparameters"| HyperOpt[Run Hyperparameter Optimization]
    Mode -->|"strategy"| Strategy[Run Strategy]
    
    HyperOpt --> LoadHP[Load Existing Hyperparameters]
    LoadHP --> CheckHP{Already ran today?}
    CheckHP -->|Yes| End
    CheckHP -->|No| OptimizeHP[Optimize Hyperparameters]
    OptimizeHP --> StoreHP[Store Optimized Parameters]
    
    Strategy --> LoadData[Load Market Data]
    Strategy --> LoadCurrentHP[Load Current Hyperparameters]
    Strategy --> LoadHoldings[Load Current Holdings]
    LoadData & LoadCurrentHP & LoadHoldings --> Execute[Execute Strategy]
    Execute --> ComputeWeights[Compute Target Weights]
    ComputeWeights --> StoreWeights[Store Target Weights]
    ComputeWeights --> StoreHoldings[Store Updated Holdings]
    
    StoreHP --> End
    StoreWeights --> End
    StoreHoldings --> End
    
    End[End Execution]
```

Sources: [examples/strategies/strategy_executor.py:52-277]()

### 3.2 Hyperparameter Optimization

The strategy optimizes the `gamma_risk` and `gamma_trade` hyperparameters to maximize the Sharpe ratio. The optimization is performed over historical data starting from January 1, 2012.

Recent hyperparameter values:

| Date | gamma_risk | gamma_trade |
|------|------------|-------------|
| 2023-12-27 | 21.11 | 0.39 |
| 2024-01-11 | 0.91 | 0.62 |
| 2024-01-12 | 51.87 | 0.39 |
| 2024-02-16 | 32.21 | 0.09 |

Sources: [examples/strategies/ndx100_daily_hyper_parameters.json:1-18]()

### 3.3 Data Management

The strategy maintains three key files:
- **Initial Holdings**: Tracks current portfolio allocation
- **Target Weights**: Stores target allocation weights
- **Hyperparameters**: Records optimized hyperparameter values

These files are updated on each execution of the strategy.

## 4. Integration with Cvxportfolio Framework

The NASDAQ 100 Strategy leverages the broader cvxportfolio framework for portfolio optimization and execution.

```mermaid
flowchart LR
    subgraph "Strategy Definition"
        NDX["NASDAQ 100 Strategy"]
        Universe["NDX100 Universe"]
        HP["Hyperparameters"]
        Policy["Policy Function"]
    end
    
    subgraph "Cvxportfolio Framework"
        Executor["Strategy Executor"]
        Simulator["MarketSimulator"]
        Data["MarketData"]
        Optimizer["Hyperparameter Optimizer"]
    end
    
    NDX --> Executor
    Universe --> Simulator
    HP --> Optimizer
    Policy --> Executor
    
    Executor --> Simulator
    Simulator --> Data
    Optimizer --> Simulator
    
    subgraph "Output"
        Weights["Target Weights"]
        Holdings["Current Holdings"]
        Performance["Performance Metrics"]
    end
    
    Executor --> Weights
    Executor --> Holdings
    Simulator --> Performance
```

Sources: [examples/strategies/strategy_executor.py:16-33](), [examples/strategies/ndx100_daily.py:97-118]()

## 5. Performance and Holdings

### 5.1 Current Holdings

The strategy maintains a portfolio of NASDAQ 100 stocks with varying allocations. Initially, the strategy starts with all cash (USDOLLAR) and gradually builds positions across the NASDAQ 100 universe.

Sample of recent holdings (partial list):

| Ticker | Allocation (USD) |
|--------|------------------|
| AAPL   | 64,542.84        |
| AMZN   | 66,202.08        |
| NVDA   | 146,847.33       |
| TSLA   | 213,046.69       |
| META   | 29,026.14        |
| MSFT   | 51,724.00        |

Sources: [examples/strategies/ndx100_daily_initial_holdings.json:1042-1144]()

### 5.2 Target Weights

The strategy computes target weights for each security in the NASDAQ 100 universe. These weights represent the ideal allocation that maximizes the strategy's objective.

Sample of recent target weights (partial list):

| Ticker | Target Weight |
|--------|---------------|
| AAPL   | 0.0655        |
| AMZN   | 0.0662        |
| NVDA   | 0.1439        |
| TSLA   | 0.2225        |
| META   | 0.0281        |
| MSFT   | 0.0514        |

Sources: [examples/strategies/ndx100_daily_target_weights.json:1042-1144]()

## 6. Running the Strategy

The NASDAQ 100 Strategy can be run in two modes:
- **Hyperparameter Optimization Mode**: Optimizes the strategy's hyperparameters
- **Strategy Execution Mode**: Executes the strategy with the current hyperparameters

To run the strategy from the command line:

```
# For hyperparameter optimization
python -m examples.strategies.ndx100_daily hyperparameters

# For strategy execution
python -m examples.strategies.ndx100_daily strategy
```

Sources: [examples/strategies/ndx100_daily.py:115-118](), [examples/strategies/strategy_executor.py:79-94]()

## 7. Comparison with Other Strategies

The NASDAQ 100 Strategy is similar in structure to other market-specific strategies like the Dow 30 Strategy, but with a different universe and potentially different hyperparameter values. The strategy has shown promising results in backtests, outperforming benchmark indices like the QQQ ETF.

Sources: [examples/strategies/ndx100_daily.py:17-34](), [examples/strategies/dow30_daily.py:17-37]()

---

# Page: Dow 30 Strategy

# Dow 30 Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/__init__.py](examples/__init__.py)
- [examples/case_shiller.py](examples/case_shiller.py)
- [examples/dow30.py](examples/dow30.py)
- [examples/hello_world.py](examples/hello_world.py)
- [examples/multiperiod_tcost.py](examples/multiperiod_tcost.py)
- [examples/sp500_ndx100.py](examples/sp500_ndx100.py)
- [examples/strategies/dow30_daily.py](examples/strategies/dow30_daily.py)
- [examples/strategies/dow30_daily_initial_holdings.json](examples/strategies/dow30_daily_initial_holdings.json)
- [examples/strategies/dow30_daily_target_weights.json](examples/strategies/dow30_daily_target_weights.json)
- [examples/strategies/ndx100_daily.py](examples/strategies/ndx100_daily.py)
- [examples/strategies/ndx100_daily_hyper_parameters.json](examples/strategies/ndx100_daily_hyper_parameters.json)
- [examples/strategies/ndx100_daily_initial_holdings.json](examples/strategies/ndx100_daily_initial_holdings.json)
- [examples/strategies/ndx100_daily_target_weights.json](examples/strategies/ndx100_daily_target_weights.json)
- [examples/strategies/sp500_daily.py](examples/strategies/sp500_daily.py)
- [examples/strategies/sp500_daily_hyper_parameters.json](examples/strategies/sp500_daily_hyper_parameters.json)
- [examples/strategies/sp500_daily_initial_holdings.json](examples/strategies/sp500_daily_initial_holdings.json)
- [examples/strategies/sp500_daily_target_weights.json](examples/strategies/sp500_daily_target_weights.json)
- [examples/strategies/strategy_executor.py](examples/strategies/strategy_executor.py)
- [examples/timing.py](examples/timing.py)
- [strategies_runner.sh](strategies_runner.sh)

</details>



## Introduction

The Dow 30 Strategy is a daily portfolio optimization strategy implementing a long-only allocation among the components of the Dow Jones Industrial Average. It uses Cvxportfolio's optimization framework to generate target weights based on a combination of returns forecasts, risk models, and transaction costs. The strategy is executed daily, shortly after market open, to rebalance the portfolio according to optimized target weights.

Sources: [examples/strategies/dow30_daily.py](), [strategies_runner.sh:21-35]()

## Strategy Overview

The Dow 30 Strategy employs a `SinglePeriodOptimization` policy that balances expected returns against risk and trading costs. It is a long-only, unit leverage allocation that optimizes a portfolio of the 30 Dow Jones Industrial Average components plus a cash position (referenced as "USDOLLAR").

The strategy uses hyperparameter optimization to determine the optimal risk aversion and transaction cost aversion multipliers. The optimization aims to maximize the Sharpe ratio over a historical period. The system executes daily around 10:00 AM New York time, after the market opens, allowing time for obtaining accurate opening prices.

### Strategy Flow Diagram

```mermaid
flowchart TB
    subgraph "Strategy Definition"
        PF["policy function"]
        GR["gamma_risk parameter"]
        GT["gamma_trade parameter"]
        PF --> |uses| GR
        PF --> |uses| GT
        PF --> SPO["SinglePeriodOptimization"]
    end

    subgraph "Objective Components"
        RF["ReturnsForecast"]
        RM["FullCovariance"]
        TC["StocksTransactionCost"]
        HC["StocksHoldingCost"]
        SPO --> |includes| RF
        SPO --> |includes| RM
        SPO --> |includes| TC
        SPO --> |includes| HC
    end

    subgraph "Constraints"
        LO["LongOnly"]
        LL["LeverageLimit(1)"]
        SPO --> |applies| LO
        SPO --> |applies| LL
    end

    subgraph "Daily Execution"
        SE["strategy_executor.py"]
        HP["Hyperparameter\nOptimization"]
        TW["Target Weights\n(dow30_daily_target_weights.json)"]
        IH["Initial Holdings\n(dow30_daily_initial_holdings.json)"]
        SE --> |optimizes| HP
        HP --> |optimizes| GR
        HP --> |optimizes| GT
        SE --> |executes| PF
        PF --> |generates| TW
        TW --> |updates| IH
    end
    
    subgraph "Automation"
        CRON["Cron Job"]
        SH["strategies_runner.sh"]
        CRON --> |triggers| SH
        SH --> |runs| SE
    end
```

Sources: [examples/strategies/dow30_daily.py](), [examples/strategies/strategy_executor.py:52-105](), [strategies_runner.sh:36-52]()

## Implementation Details

### Policy Structure

The Dow 30 Strategy is implemented using a function that creates a `SinglePeriodOptimization` policy with tunable hyperparameters. The core of the strategy is defined by:

1. An objective function that combines:
   - Returns forecast (positive component)
   - Risk model (negative component, scaled by gamma_risk)
   - Transaction costs (negative component, scaled by gamma_trade)
   - Holding costs (negative component)

2. Constraints that ensure:
   - Long-only positions (no short selling)
   - Unit leverage (fully invested portfolio)

### Portfolio Composition

The strategy invests in the 30 components of the Dow Jones Industrial Average, which includes major companies like Apple, Microsoft, and Nike. Looking at the target weights JSON file, we can see that the strategy tends to allocate most capital to a subset of stocks, with MSFT, AAPL, and UNH typically receiving the largest allocations.

For example, on January 26, 2024, the top allocations were:
- MSFT: 29.45%
- AAPL: 23.85%
- UNH: 9.58%
- CRM: 9.38%
- HD: 11.55%

While many other stocks received negligible allocations (effectively zero).

### Component Diagram

```mermaid
graph TD
    subgraph "Strategy Files"
        DOW["dow30_daily.py"]
        TW["dow30_daily_target_weights.json"]
        IH["dow30_daily_initial_holdings.json"]
        HP["dow30_daily_hyper_parameters.json"]
        DOW --> |generates| TW
        DOW --> |uses| IH
        DOW --> |uses| HP
    end
    
    subgraph "Policy Components"
        POL["policy(gamma_risk, gamma_trade)"]
        OBJ["Objective Terms"]
        CON["Constraints"]
        DOW --> |defines| POL
        POL --> |configures| OBJ
        POL --> |configures| CON
        
        OBJ --> RF["ReturnsForecast()"]
        OBJ --> RM["FullCovariance()"]
        OBJ --> TC["StocksTransactionCost()"]
        OBJ --> HC["StocksHoldingCost()"]
        
        CON --> LO["LongOnly()"]
        CON --> LL["LeverageLimit(1)"]
    end
    
    subgraph "Execution Framework"
        SE["strategy_executor.py"]
        MAIN["main() function"]
        RHP["run_hyperparameters()"]
        RES["run_execute_strategy()"]
        SE --> |defines| MAIN
        MAIN --> |calls| RHP
        MAIN --> |calls| RES
        DOW --> |invokes| SE
    end
```

Sources: [examples/strategies/dow30_daily.py](), [examples/strategies/strategy_executor.py:52-105](), [examples/strategies/dow30_daily_target_weights.json:1-34]()

## Execution Process

The Dow 30 Strategy operates on a daily basis, with the following execution flow:

1. **Scheduling**: A cron job triggers the `strategies_runner.sh` script at 10:00 AM New York time (shortly after market open).

2. **Data Acquisition**: The strategy uses market data including:
   - Opening prices from the previous trading session
   - Historical prices for returns and covariance estimation
   - Volume data for market benchmarking

3. **Optimization**:
   - Periodically runs hyperparameter optimization (not every day)
   - Uses optimal parameters to create the policy
   - Applies the policy to current market data and holdings

4. **Execution**:
   - Generates target weights for the current trading day
   - Stores these weights in `dow30_daily_target_weights.json`
   - Updates and maintains the holdings in `dow30_daily_initial_holdings.json`

5. **Version Control**:
   - The script commits the updated JSON files to the git repository
   - This creates an audit trail and history of the strategy's decisions

### Execution Timeline

```mermaid
sequenceDiagram
    participant CJ as "Cron Job"
    participant SR as "strategies_runner.sh"
    participant SE as "strategy_executor.py"
    participant DP as "dow30_daily.py"
    participant MD as "Market Data"
    participant JS as "JSON Storage"
    participant GR as "Git Repository"
    
    CJ->>SR: Trigger at 10:00 AM NY time
    SR->>GR: Pull latest changes
    SR->>DP: Execute strategy
    DP->>MD: Request market data
    MD->>DP: Return prices, volumes, etc.
    DP->>SE: Invoke strategy executor
    
    Note over SE: Create policy with optimal parameters
    SE->>MD: Get current market state
    MD->>SE: Return market data
    SE->>SE: Apply policy to generate target weights
    
    SE->>JS: Store target weights
    SE->>JS: Update holdings
    SR->>GR: Add JSON files
    SR->>GR: Commit changes
    SR->>GR: Push to repository
```

Sources: [strategies_runner.sh:36-52](), [examples/strategies/strategy_executor.py:107-337]()

## Hyperparameter Optimization

The Dow 30 Strategy optimizes two key hyperparameters:

1. **gamma_risk**: Controls the risk aversion of the strategy. Higher values make the strategy more conservative.
2. **gamma_trade**: Controls the transaction cost aversion. Higher values result in less frequent trading.

These parameters are optimized to maximize the Sharpe ratio of the strategy over a historical period. The optimization process:

1. Defines a range of values for each parameter
2. Backtests the strategy with different parameter combinations
3. Selects the combination that maximizes the objective (Sharpe ratio)
4. Stores the optimal parameters in a JSON file for use in live trading

The optimization isn't run daily but periodically to adapt to changing market conditions.

Sources: [examples/strategies/strategy_executor.py:107-169](), [examples/strategies/dow30_daily.py]()

## Portfolio Management

The strategy maintains two key files for tracking:

1. **Target Weights** (`dow30_daily_target_weights.json`): Contains the optimal portfolio weights calculated for each trading day. These represent the desired allocation of capital across the Dow 30 stocks.

2. **Initial Holdings** (`dow30_daily_initial_holdings.json`): Tracks the actual portfolio holdings at the beginning of each trading day, reflecting the results of previous executions.

By comparing these files over time, we can analyze how the strategy evolves and adapts to market conditions. The weights file shows that the strategy typically concentrates positions in a subset of stocks, while maintaining smaller or zero positions in others.

Examining the target weights over time shows that the strategy maintains relatively stable allocations to key holdings like AAPL, MSFT, and UNH, with more variation in smaller positions.

Sources: [examples/strategies/dow30_daily_target_weights.json:1-34](), [examples/strategies/dow30_daily_initial_holdings.json:1-34]()

## Integration with Cvxportfolio Framework

The Dow 30 Strategy integrates with the broader Cvxportfolio framework as shown in the relationship diagram below:

```mermaid
graph TD
    subgraph "Cvxportfolio Core"
        POL["Policy"]
        SPO["SinglePeriodOptimization"]
        MPO["MultiPeriodOptimization"]
        POL --> SPO
        POL --> MPO
    end
    
    subgraph "Strategy-Specific"
        DOW["dow30_daily.py"]
        DOW --> |uses| SPO
    end
    
    subgraph "Objective Terms"
        RF["ReturnsForecast"]
        RM["Risk Models"]
        TC["Transaction Costs"]
        HC["Holding Costs"]
        
        RM --> FCOV["FullCovariance"]
        RM --> DCOV["DiagonalCovariance"]
        RM --> FMC["FactorModelCovariance"]
        
        TC --> STC["StocksTransactionCost"]
        HC --> SHC["StocksHoldingCost"]
        
        SPO --> |uses| RF
        SPO --> |uses| RM
        SPO --> |uses| TC
        SPO --> |uses| HC
    end
    
    subgraph "Constraints"
        CON["Constraints"]
        CON --> LO["LongOnly"]
        CON --> LL["LeverageLimit"]
        CON --> MN["MarketNeutral"]
        
        SPO --> |applies| CON
    end
    
    subgraph "Execution"
        SE["strategy_executor.py"]
        SE --> DOW
        SE --> |runs| BT["Backtesting"]
        SE --> |optimizes| HP["Hyperparameters"]
        SE --> |produces| JS["JSON Files"]
    end
```

Sources: [examples/strategies/strategy_executor.py:52-105](), [examples/strategies/dow30_daily.py]()

## Conclusion

The Dow 30 Strategy demonstrates a practical application of portfolio optimization using the Cvxportfolio framework. It implements a long-only allocation strategy for the Dow Jones Industrial Average components, using single-period optimization with custom hyperparameters for risk and transaction cost aversion.

The daily execution process is automated through a cron job, ensuring consistent application of the strategy after market open. The target weights and actual holdings are stored in JSON files and version-controlled in a git repository, providing a transparent record of the strategy's decisions over time.

The strategy's implementation showcases key features of the Cvxportfolio framework, including policy definition, objective component configuration, constraint application, and hyperparameter optimization.

---

# Page: FTSE 100 Strategy

# FTSE 100 Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/strategies/ftse100_daily.py](examples/strategies/ftse100_daily.py)
- [examples/strategies/ftse100_daily_hyper_parameters.json](examples/strategies/ftse100_daily_hyper_parameters.json)
- [examples/strategies/ftse100_daily_initial_holdings.json](examples/strategies/ftse100_daily_initial_holdings.json)
- [examples/strategies/ftse100_daily_target_weights.json](examples/strategies/ftse100_daily_target_weights.json)
- [examples/universes.py](examples/universes.py)

</details>



The FTSE 100 Strategy is a daily portfolio optimization strategy implemented in the cvxportfolio framework, focused on trading stocks within the FTSE 100 index. This page documents the strategy's purpose, components, implementation details, and execution flow.

For information about other market-specific strategies, see [Market-Specific Strategies](#3.3).

## Overview

The FTSE 100 Strategy is a long-only, unit leverage allocation strategy that operates on the FTSE 100 universe, which comprises the 100 largest companies listed on the London Stock Exchange. The strategy uses single-period optimization to determine optimal portfolio weights, balancing expected returns against risk and transaction costs.

The strategy is designed to be executed daily with hyperparameters that are periodically optimized to maximize the Sharpe ratio.

Sources: 
- [examples/strategies/ftse100_daily.py:17-28]()
- [examples/universes.py:96-109]()

## Strategy Components

### FTSE 100 Universe

The strategy operates on the FTSE 100 universe defined in `examples/universes.py`. The universe consists of stock tickers from the 100 largest companies on the London Stock Exchange, with suffix '.L' appended to match Yahoo Finance's ticker format. The cash key is set to 'GBPOUND' for British pound sterling.

```
FTSE100 = ['AAF.L', 'AAL.L', 'ABF.L', ..., 'WPP.L', 'WTB.L']
```

Sources:
- [examples/universes.py:96-109]()

### Policy Function

The strategy is implemented through a `policy` function that creates a `SinglePeriodOptimization` object. This function defines the optimization objective and constraints, and handles the hyperparameters.

```python
def policy(gamma_risk, gamma_trade):
    gamma_risk_hp = cvx.Gamma(initial_value=gamma_risk)
    gamma_trade_hp = cvx.Gamma(initial_value=gamma_trade)
    return cvx.SinglePeriodOptimization(
        cvx.ReturnsForecast()
        - gamma_risk_hp * (
            cvx.FullCovariance() + 0.05 * cvx.RiskForecastError())
        - gamma_trade_hp * cvx.StocksTransactionCost(),
        [cvx.LongOnly(),  cvx.LeverageLimit(1)],
        benchmark=cvx.Uniform(),
        ignore_dpp=True,
        solver='CLARABEL'
    ), {'gamma_risk': gamma_risk_hp, 'gamma_trade': gamma_trade_hp}
```

Sources:
- [examples/strategies/ftse100_daily.py:41-64]()

### Objective Function Components

The objective function consists of three main components:

1. **Returns Forecast**: `cvx.ReturnsForecast()` - Maximizes expected returns based on historical data
2. **Risk Model**: `cvx.FullCovariance() + 0.05 * cvx.RiskForecastError()` - Minimizes portfolio variance and accounts for forecast error
3. **Transaction Costs**: `cvx.StocksTransactionCost()` - Minimizes the costs of trading

Each component is weighted by hyperparameters (`gamma_risk` and `gamma_trade`) that are optimized to maximize the Sharpe ratio.

Sources:
- [examples/strategies/ftse100_daily.py:55-59]()

### Constraints

The strategy imposes two key constraints:
- **Long Only**: `cvx.LongOnly()` - No short positions allowed
- **Leverage Limit**: `cvx.LeverageLimit(1)` - Total investment limited to 100% of capital

Sources:
- [examples/strategies/ftse100_daily.py:60]()

## Strategy Components Diagram

```mermaid
graph TD
    ftse100_strategy["FTSE 100 Strategy"] --> ftse100_universe["FTSE100 Universe"]
    ftse100_strategy --> policy_function["policy() Function"]
    policy_function --> single_period_opt["cvx.SinglePeriodOptimization"]
    single_period_opt --> objective_function["Objective Function"]
    single_period_opt --> constraints["Constraints"]
    single_period_opt --> benchmark["cvx.Uniform() Benchmark"]
    objective_function --> returns_forecast["cvx.ReturnsForecast()"]
    objective_function --> risk_model["Risk Model"]
    objective_function --> transaction_costs["cvx.StocksTransactionCost()"]
    risk_model --> full_covariance["cvx.FullCovariance()"]
    risk_model --> risk_forecast_error["cvx.RiskForecastError()"]
    constraints --> long_only["cvx.LongOnly()"]
    constraints --> leverage_limit["cvx.LeverageLimit(1)"]
```

Sources:
- [examples/strategies/ftse100_daily.py:41-64]()

## Configuration and Parameters

### Hyperparameters

The strategy uses two key hyperparameters that control the trade-offs in the objective function:

- `gamma_risk`: Risk aversion multiplier (initial value: 10.0)
- `gamma_trade`: Transaction cost aversion multiplier (initial value: 1.0)

These hyperparameters are stored in `ftse100_daily_hyper_parameters.json` and are periodically optimized based on historical performance.

| Timestamp | gamma_risk | gamma_trade |
|-----------|------------|-------------|
| 2024-02-16 | 2.357947691 | 1.21 |
| 2024-02-19 | 10.0 | 1.1 |

Sources:
- [examples/strategies/ftse100_daily.py:38]()
- [examples/strategies/ftse100_daily_hyper_parameters.json:1-10]()

### Initial Holdings and Target Weights

The strategy manages two key data files:

1. **Initial Holdings**: Stored in `ftse100_daily_initial_holdings.json`, contains current positions in each stock and cash
2. **Target Weights**: Stored in `ftse100_daily_target_weights.json`, contains the optimized allocation weights for each asset

Both files are structured as JSON objects with timestamps as keys, and assets/weights as nested key-value pairs.

Sources:
- [examples/strategies/ftse100_daily_initial_holdings.json:1-619]()
- [examples/strategies/ftse100_daily_target_weights.json:1-104]()

## Execution Flow

### Production Execution

When executed in production mode (`RESEARCH = False`), the strategy follows these steps:

1. The `policy` function creates a `SinglePeriodOptimization` object with configured hyperparameters
2. The `main` function from `strategy_executor.py` is called with the policy function, universe, and other parameters
3. The simulator loads market data for the FTSE 100 universe
4. Hyperparameters may be optimized based on historical data starting from `HYPERPAR_OPTIMIZE_START`
5. The strategy computes optimal target weights for the portfolio
6. Results are saved to the JSON output files

### Research Mode

In research mode (`RESEARCH = True`), the strategy:

1. Creates a market simulator with the FTSE 100 universe
2. Performs backtests against benchmark strategies (Uniform, Market, ETF)
3. Optimizes hyperparameters to maximize the Sharpe ratio
4. Visualizes performance through plots of cumulative returns and growth rates

## Execution Flow Diagram

```mermaid
graph TD
    run_script["Run ftse100_daily.py"] --> research_mode{"RESEARCH?"}
    research_mode -->|"False"| call_main["main() from strategy_executor.py"]
    research_mode -->|"True"| perform_research["Research Mode"]
    
    call_main --> create_policy["Create policy with Hyperparameters"]
    create_policy --> single_period_opt["cvx.SinglePeriodOptimization"]
    call_main --> optimize_hyperparams["Optimize Hyperparameters"]
    optimize_hyperparams --> objective["OBJECTIVE='sharpe_ratio'"]
    call_main --> backtest["Backtest Strategy"]
    backtest --> simulator["cvx.StockMarketSimulator"]
    simulator --> market_data["Market Data"]
    simulator --> universe["FTSE100 Universe"]
    simulator --> cash_key["cash_key='GBPOUND'"]
    backtest --> save_results["Save Results"]
    save_results --> target_weights["ftse100_daily_target_weights.json"]
    save_results --> initial_holdings["ftse100_daily_initial_holdings.json"]
    save_results --> hyper_params_json["ftse100_daily_hyper_parameters.json"]
    
    perform_research --> research_sim["cvx.StockMarketSimulator"]
    perform_research --> backtest_benchmarks["Backtest Benchmarks"]
    backtest_benchmarks --> uniform["cvx.Uniform()"]
    backtest_benchmarks --> market["cvx.MarketBenchmark()"]
    backtest_benchmarks --> etf["ETF (VUKE.L)"]
    perform_research --> research_optimize["Optimize Hyperparameters"]
    perform_research --> plot["Plot Results"]
```

Sources:
- [examples/strategies/ftse100_daily.py:66-122]()

## Integration with Cvxportfolio Ecosystem

```mermaid
graph TD
    subgraph "FTSE 100 Strategy Implementation"
        ftse100_daily["ftse100_daily.py"] --> policy_function["policy() Function"]
        ftse100_daily --> strategy_executor["strategy_executor.py"]
        ftse100_daily --> initial_values["INITIAL_VALUES"]
        initial_values --> gamma_risk["gamma_risk = 10.0"]
        initial_values --> gamma_trade["gamma_trade = 1.0"]
        policy_function --> single_period_opt["cvx.SinglePeriodOptimization"]
        policy_function --> hyper_params["Hyperparameters"]
        hyper_params --> gamma_risk_hp["gamma_risk"]
        hyper_params --> gamma_trade_hp["gamma_trade"]
    end
    
    subgraph "Cvxportfolio Framework"
        single_period_opt --> market_simulator["cvx.StockMarketSimulator"]
        single_period_opt --> objective_terms["Objective Terms"]
        single_period_opt --> constraint_terms["Constraint Terms"]
        market_simulator --> backtest["backtest()"]
        market_simulator --> optimize_hyperparameters["optimize_hyperparameters()"]
        objective_terms --> returns_forecast["cvx.ReturnsForecast()"]
        objective_terms --> risk_model["cvx.FullCovariance()"]
        objective_terms --> transaction_costs["cvx.StocksTransactionCost()"]
        constraint_terms --> long_only["cvx.LongOnly()"]
        constraint_terms --> leverage_limit["cvx.LeverageLimit(1)"]
    end
    
    ftse100_daily --> universes["examples/universes.py"]
    universes --> ftse100["FTSE100"]
    strategy_executor --> save_outputs["Save Outputs"]
    save_outputs --> target_weights["ftse100_daily_target_weights.json"]
    save_outputs --> initial_holdings["ftse100_daily_initial_holdings.json"]
    save_outputs --> hyper_params_json["ftse100_daily_hyper_parameters.json"]
```

Sources:
- [examples/strategies/ftse100_daily.py:1-122]()
- [examples/universes.py:96-109]()
- [examples/strategies/ftse100_daily_initial_holdings.json:1-619]()
- [examples/strategies/ftse100_daily_target_weights.json:1-104]()
- [examples/strategies/ftse100_daily_hyper_parameters.json:1-10]()

## Performance Evaluation

The FTSE 100 Strategy's performance is measured using the Sharpe ratio (excess return per unit of risk). The objective function for hyperparameter optimization is set to `'sharpe_ratio'`, which aims to maximize risk-adjusted returns.

In research mode, the strategy's performance is benchmarked against:
- Uniform allocation across the FTSE 100 stocks
- Market benchmark allocation
- VUKE.L ETF (which tracks the FTSE 100 index)

Performance metrics and visualizations show the cumulative returns and growth rates over the backtest period.

Sources:
- [examples/strategies/ftse100_daily.py:36]()
- [examples/strategies/ftse100_daily.py:76-122]()

---

# Page: Market Neutral Strategy

# Market Neutral Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cvxportfolio/constraints/__init__.py](cvxportfolio/constraints/__init__.py)
- [cvxportfolio/constraints/base_constraints.py](cvxportfolio/constraints/base_constraints.py)
- [cvxportfolio/constraints/constraints.py](cvxportfolio/constraints/constraints.py)
- [cvxportfolio/tests/__main__.py](cvxportfolio/tests/__main__.py)
- [cvxportfolio/tests/test_integration.py](cvxportfolio/tests/test_integration.py)
- [cvxportfolio/tests/test_result.py](cvxportfolio/tests/test_result.py)
- [docs/constraints.rst](docs/constraints.rst)
- [examples/strategies/marketneutral_daily.py](examples/strategies/marketneutral_daily.py)
- [examples/strategies/marketneutral_daily_hyper_parameters.json](examples/strategies/marketneutral_daily_hyper_parameters.json)
- [examples/strategies/marketneutral_daily_initial_holdings.json](examples/strategies/marketneutral_daily_initial_holdings.json)
- [examples/strategies/marketneutral_daily_target_weights.json](examples/strategies/marketneutral_daily_target_weights.json)

</details>



## Purpose and Overview

This document describes the implementation and configuration of market neutral trading strategies using the cvxportfolio library. A market neutral strategy seeks to generate returns independent of market movements by neutralizing exposure to market risk factors. The library provides specialized constraints and implementation patterns to create such strategies efficiently.

This page focuses specifically on implementing market neutrality using constraints and optimization frameworks. For information about other strategy types, see [Market-Specific Strategies](#3.3).

## What is Market Neutrality?

Market neutrality refers to portfolio construction techniques that aim to eliminate or significantly reduce exposure to overall market movements. There are two primary approaches to achieving market neutrality in cvxportfolio:

1. **Beta Neutrality**: Ensuring the portfolio has zero exposure to market beta (implemented through the `MarketNeutral` constraint)
2. **Dollar Neutrality**: Ensuring equal dollar amounts in long and short positions (implemented through the `DollarNeutral` constraint)

These approaches help create portfolios that should theoretically deliver returns independent of broad market movements, isolating returns from specific asset selection.

```mermaid
graph TD
    subgraph "Market Neutral Approaches"
        BN["Beta Neutrality"] --> MNC["MarketNeutral Constraint"]
        DN["Dollar Neutrality"] --> DNC["DollarNeutral Constraint"]
    end
    
    subgraph "Implementation"
        MNC --> SPO["SinglePeriodOptimization"]
        DNC --> SPO
        SPO --> MS["MarketSimulator"]
        
        SPO --> OT["Objective Terms"]
        SPO --> AC["Additional Constraints"]
        
        OT --> RF["ReturnsForecast"]
        OT --> RM["Risk Models"]
        OT --> TC["Transaction Costs"]
        OT --> HC["Holding Costs"]
        
        AC --> LL["LeverageLimit"]
        AC --> RLC["Risk Limit Constraint"]
    end
```

Sources: [cvxportfolio/constraints/constraints.py:120-192](), [cvxportfolio/constraints/constraints.py:505-520]()

## Key Constraints for Market Neutrality

### MarketNeutral Constraint

The `MarketNeutral` constraint implements β-neutrality by ensuring the portfolio has no exposure to market movements. This is expressed mathematically as:

$$(w_t^b)^T \Sigma_t (w_t + z_t) = 0$$

Where $w_t^b$ represents benchmark weights, $\Sigma_t$ is the covariance matrix, and $(w_t + z_t)$ represents the post-trade portfolio weights.

```python
# Example of using the MarketNeutral constraint
import cvxportfolio as cvx

policy = cvx.SinglePeriodOptimization(
    objective_terms,
    [cvx.MarketNeutral(), other_constraints]
)
```

The `MarketNeutral` constraint accepts a benchmark policy (defaulting to `MarketBenchmark`, which uses weights proportional to market volumes) and optional parameters for covariance estimation. It leverages the `HistoricalFactorizedCovariance` forecaster internally to estimate the covariance matrix.

Sources: [cvxportfolio/constraints/constraints.py:120-192](), [examples/strategies/marketneutral_daily.py:59-71]()

### DollarNeutral Constraint

The `DollarNeutral` constraint enforces that the sum of long positions equals the sum of short positions, effectively setting the cash weight to 1. This is mathematically expressed as:

$$\mathbf{1}^T \max((w_t + z_t)_{1:n}, 0) = -\mathbf{1}^T \min((w_t + z_t)_{1:n}, 0)$$

Which simplifies to $(w_t + z_t)_{n+1} = 1$ (the cash weight equals 1).

```python
# Example of using the DollarNeutral constraint
import cvxportfolio as cvx

policy = cvx.SinglePeriodOptimization(
    objective_terms,
    [cvx.DollarNeutral(), other_constraints]
)
```

The `DollarNeutral` constraint is implemented as a special case of the `FixedImbalance` constraint with imbalance set to 0.

Sources: [cvxportfolio/constraints/constraints.py:505-520](), [cvxportfolio/constraints/constraints.py:80-108](), [examples/strategies/marketneutral_daily.py:59-71]()

### Constraint Implementation Comparison

```mermaid
classDiagram
    class Constraint {
        <<abstract>>
        +compile_to_cvxpy()
    }
    
    class EqualityConstraint {
        <<abstract>>
        +_compile_constr_to_cvxpy()
        +_rhs()
    }
    
    class FixedImbalance {
        +imbalance
        +_compile_constr_to_cvxpy()
        +_rhs()
    }
    
    class DollarNeutral {
        +__init__()
    }
    
    class MarketNeutral {
        +benchmark
        +covariance_forecaster
        +_market_vector
        +initialize_estimator()
        +values_in_time()
        +_compile_constr_to_cvxpy()
        +_rhs()
    }
    
    Constraint <|-- EqualityConstraint
    EqualityConstraint <|-- FixedImbalance
    EqualityConstraint <|-- MarketNeutral
    FixedImbalance <|-- DollarNeutral
```

Sources: [cvxportfolio/constraints/constraints.py:80-192](), [cvxportfolio/constraints/base_constraints.py:25-86]()

## Implementing a Market Neutral Strategy

### Core Components

A typical market neutral strategy implementation in cvxportfolio includes:

1. **Optimization Policy**: Using `SinglePeriodOptimization` with appropriate objective terms
2. **Neutrality Constraints**: Including one or both of `MarketNeutral` and `DollarNeutral`
3. **Risk Management**: Incorporating risk controls and leverage limits
4. **Transaction and Holding Costs**: Accounting for costs associated with trading and maintaining positions

The example below illustrates these components:

```mermaid
flowchart TD
    subgraph "Market Neutral Strategy Implementation"
        RF["ReturnsForecast"] --> |"Expected returns"| OBJ["Objective Function"]
        HC["StocksHoldingCost"] --> |"Short fees"| OBJ
        TC["StocksTransactionCost"] --> |"Trading costs"| OBJ
        
        OBJ --> POL["SinglePeriodOptimization Policy"]
        
        MN["MarketNeutral"] --> |"Beta neutrality"| CON["Constraints"]
        DN["DollarNeutral"] --> |"Equal long/short"| CON
        LL["LeverageLimit"] --> |"Max leverage"| CON
        RISK["Risk Constraint"] --> |"Vol target"| CON
        
        CON --> POL
        
        POL --> SIM["StockMarketSimulator"]
        SIM --> RESULT["Backtest Results"]
    end
```

Sources: [examples/strategies/marketneutral_daily.py:44-71]()

### Example Strategy Implementation

The file `examples/strategies/marketneutral_daily.py` demonstrates a comprehensive market neutral strategy implementation. Let's break down its key components:

1. **Strategy Configuration**:
   - Target leverage: 7x
   - Target annualized volatility: 10%
   - Annual short fee: 0.5%
   - Universe: Combination of DOW30, NDX100, and SP500

2. **Policy Implementation**:
   - Returns forecast with default parameters
   - Holding costs accounting for short fees
   - Transaction costs model
   - Market and dollar neutrality
   - Risk targeting through covariance constraint
   - Leverage limit

The core policy function is defined as:

```python
def policy(gamma_hold, gamma_trade):
    gamma_hold_hp = cvx.Gamma(initial_value=gamma_hold)
    gamma_trade_hp = cvx.Gamma(initial_value=gamma_trade)
    return cvx.SinglePeriodOptimization(
        cvx.ReturnsForecast()
        - gamma_hold_hp * cvx.StocksHoldingCost(short_fees=ANNUAL_SHORT_FEE)
        - gamma_trade_hp * cvx.StocksTransactionCost(),
        [
            cvx.LeverageLimit(TARGET_LEVERAGE),
            cvx.MarketNeutral(),
            cvx.DollarNeutral(),
            cvx.FullCovariance() <= cvx.AnnualizedVolatility(TARGET_ANNUAL_VOL),
        ],
        ignore_dpp=True,
        solver='ECOS',
    ), {'gamma_hold': gamma_hold_hp, 'gamma_trade': gamma_trade_hp}
```

Sources: [examples/strategies/marketneutral_daily.py:35-71]()

## Strategy Configuration and Execution

### Hyperparameter Optimization

The strategy executor framework handles hyperparameter optimization, tuning the relative weights assigned to holding costs (`gamma_hold`) and transaction costs (`gamma_trade`). The hyperparameters are tuned to maximize the Sharpe ratio or growth rate, as specified in the configuration.

```mermaid
flowchart LR
    subgraph "Strategy Execution Flow"
        HP["Hyperparameter Optimization"] --> |"Optimized parameters"| SE["Strategy Execution"]
        
        HP --> |"Tunes"| GH["gamma_hold"]
        HP --> |"Tunes"| GT["gamma_trade"]
        
        SE --> |"Generates"| TW["target_weights.json"]
        SE --> |"Updates"| IH["initial_holdings.json"]
        
        MD["Market Data"] --> SE
        MD --> HP
        
        GH --> POL["Policy Instantiation"]
        GT --> POL
        POL --> SE
    end
```

Sources: [examples/strategies/marketneutral_daily.py:74-117](), [examples/strategies/marketneutral_daily_hyper_parameters.json:1-6]()

### Strategy Output and Deployment

The strategy execution generates:

1. **Target Weights**: The optimized portfolio weights for the next trading period
2. **Initial Holdings**: Updated portfolio positions after trading
3. **Hyperparameters**: Optimized hyperparameter values

The target weights file shows the typical structure of a market neutral portfolio, with a balance of long and short positions that sum to zero (excluding cash). The cash position remains at 1.0, confirming dollar neutrality.

The strategy is designed to be executed daily, with the hyperparameter optimization beginning from a specified date (default: '2000-01-01').

Sources: [examples/strategies/marketneutral_daily_target_weights.json:1-522](), [examples/strategies/marketneutral_daily_initial_holdings.json:1-1044]()

## Strategy Behavior and Characteristics

### Expected Performance Characteristics

A market neutral strategy implemented with both `MarketNeutral` and `DollarNeutral` constraints should exhibit:

1. **Low correlation to market movements**: Returns should be largely independent of broad market trends
2. **Volatility control**: The risk targeting constraint limits portfolio volatility
3. **Balanced exposures**: Equal dollar amounts in long and short positions
4. **Zero market beta**: No exposure to market systematic risk
5. **Leverage utilization**: Employs leverage to amplify alpha while maintaining neutrality

### Portfolio Weight Distribution

The target weights typically show:

1. A cash position of exactly 1.0 (100% of the portfolio value)
2. Long positions approximately equal to TARGET_LEVERAGE/2
3. Short positions approximately equal to -TARGET_LEVERAGE/2
4. Net market value of positions (excluding cash) equal to 0

| Position Type | Expected Weight |
|--------------|-----------------|
| Cash         | 1.0 (100%)      |
| Long         | ~TARGET_LEVERAGE/2 |
| Short        | ~-TARGET_LEVERAGE/2 |
| Net (ex-cash)| 0.0             |

Sources: [examples/strategies/marketneutral_daily.py:36-37](), [examples/strategies/marketneutral_daily_target_weights.json:1-522]()

## Implementation Considerations

### Risk Management

While market neutrality reduces exposure to market movements, other risk factors should be considered:

1. **Factor exposures**: Unintended exposures to style factors (value, growth, momentum, etc.)
2. **Sector neutrality**: Consider adding sector neutrality constraints
3. **Liquidity**: High leverage requires careful monitoring of position liquidity
4. **Financing costs**: Short positions incur borrowing costs that vary by asset

### Computational Considerations

The implementation uses:

1. **ECOS solver**: Efficient for convex optimization problems
2. **Disable DPP**: `ignore_dpp=True` setting bypasses disciplined parametrized programming checks for performance
3. **Hyperparameter optimization**: Tuning cost parameters periodically to adapt to changing market conditions

Sources: [examples/strategies/marketneutral_daily.py:69-70](), [examples/strategies/marketneutral_daily.py:79-83]()

## Extending the Strategy

The base market neutral strategy can be extended with:

1. **Alternative risk models**: Beyond `FullCovariance` for more sophisticated risk modeling
2. **Additional constraints**: Sector neutrality, position size limits, etc.
3. **Custom returns forecasts**: Replace the default `ReturnsForecast` with proprietary alpha signals
4. **Transaction cost models**: More sophisticated trading cost models for large portfolios

```mermaid
flowchart TD
    subgraph "Strategy Extension Points"
        BASE["Base Market Neutral Strategy"]
        
        BASE --> RF["Returns Forecasting"]
        BASE --> RM["Risk Modeling"]
        BASE --> CON["Additional Constraints"]
        BASE --> OBJ["Objective Terms"]
        
        RF --> |"Enhance with"| CRF["Custom Returns Models"]
        RM --> |"Replace with"| CRM["Alternative Risk Models"]
        CON --> |"Add"| SC["Sector Constraints"]
        CON --> |"Add"| PC["Position Constraints"]
        OBJ --> |"Add"| CT["Custom Trading Costs"]
    end
```

Sources: [examples/strategies/marketneutral_daily.py:44-71]()

## Conclusion

The market neutral strategy implementation in cvxportfolio provides a robust framework for creating portfolios with reduced market exposure. By combining `MarketNeutral` and `DollarNeutral` constraints with appropriate risk management, the strategy aims to deliver returns independent of market movements.

The example implementation demonstrates how to configure such a strategy, optimize its hyperparameters, and deploy it for daily trading. The flexibility of the framework allows for customization and extension to meet specific requirements while maintaining the core market neutrality principle.

---

# Page: Examples & Tutorials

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

# Page: Basic Examples

# Basic Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/__init__.py](examples/__init__.py)
- [examples/case_shiller.py](examples/case_shiller.py)
- [examples/dow30.py](examples/dow30.py)
- [examples/hello_world.py](examples/hello_world.py)
- [examples/multiperiod_tcost.py](examples/multiperiod_tcost.py)
- [examples/sp500_ndx100.py](examples/sp500_ndx100.py)
- [examples/timing.py](examples/timing.py)

</details>



This page provides straightforward demonstrations of cvxportfolio's capabilities to help users quickly understand how to implement portfolio optimization and backtesting. These examples serve as practical starting points for working with the library. For advanced usage patterns and more complex scenarios, see [Advanced Examples](#4.2).

## Overview of Example Structure

The examples in cvxportfolio follow a consistent pattern that reflects the library's architecture:

```mermaid
flowchart TD
    subgraph "Setup Phase"
        A["Define Universe"] --> B["Create Objective Terms"]
        B --> C["Define Constraints"]
        C --> D["Create Policy"]
    end
    
    subgraph "Execution Phase"
        D --> E["Initialize Simulator"]
        E --> F["Run Backtest"]
        F --> G["Analyze Results"]
    end
    
    subgraph "Visualization"
        G --> H["Plot Performance"]
        G --> I["Print Statistics"]
    end
```

Sources: [examples/hello_world.py](), [examples/multiperiod_tcost.py]()

## Hello World Example

The simplest starting point is the "hello world" example, which demonstrates a multi-period optimization policy compared to a uniform allocation strategy.

```mermaid
flowchart LR
    subgraph "Policy Definition"
        A["ReturnsForecast"] --> D["Objective"]
        B["FullCovariance + RiskForecastError"] --> D
        C["StocksTransactionCost"] --> D
        D --> E["MultiPeriodOptimization"]
        F["LeverageLimit"] --> E
    end
    
    subgraph "Simulation"
        E --> G["StockMarketSimulator"]
        H["Uniform Policy"] --> G
        G --> I["backtest_many"]
    end
    
    subgraph "Results Analysis"
        I --> J["Print Statistics"]
        I --> K["Plot Results"]
    end
```

Key elements in this example:
- Defines a simple universe of 10 stocks
- Creates an objective function with returns forecast, risk management, and transaction costs
- Applies a leverage limit constraint
- Compares the optimized policy against a simple uniform allocation
- Visualizes and analyzes the results

Sources: [examples/hello_world.py:32-43](), [examples/hello_world.py:47-76]()

### Code Walkthrough

The hello world example demonstrates these key steps:

1. Define risk aversion parameter (`GAMMA = 2.5`) to balance return and risk
2. Set up the objective function with:
   - Returns forecast to estimate future returns
   - Full covariance and risk forecast error terms to manage risk
   - Transaction cost term to account for trading expenses
3. Create a simple leverage constraint
4. Initialize the multi-period optimization policy
5. Set up a stock market simulator with a selection of 10 stocks
6. Run a backtest comparing the optimized policy against a uniform allocation
7. Print and plot the results

Sources: [examples/hello_world.py:32-76]()

## Transaction Costs with Multi-Period Optimization

This example demonstrates how transaction costs influence multi-period planning, showing how cvxportfolio optimizes trading over multiple time periods.

```mermaid
flowchart TD
    subgraph "Initial Setup"
        A["Define Universe"] --> B["Set Initial Portfolio"]
        B --> C["Create Objective"]
    end
    
    subgraph "Constraints"
        D["MarketNeutral"] --> F["Constraint Set"]
        E["Weight Constraints at Specific Times"] --> F
    end
    
    subgraph "Optimization"
        C --> G["MultiPeriodOptimization"]
        F --> G
        G --> H["planning_horizon=25"]
    end
    
    subgraph "Execution"
        H --> I["StockMarketSimulator"]
        I --> J["backtest"]
    end
```

Key features:
- Initialized with a concentrated portfolio (single position in AMZN)
- Uses a market-neutral strategy that maintains zero net exposure
- Adds time-specific weight constraints to enforce positions on a specific date
- Demonstrates how the multi-period optimization plans trades over time to minimize costs

Sources: [examples/multiperiod_tcost.py:22-54]()

## Case-Shiller Real Estate Portfolio

This example showcases cvxportfolio's flexibility by applying it to real estate investments using the Case-Shiller metropolitan area indices.

```mermaid
flowchart LR
    subgraph "Data Source"
        A["Fred API"] --> B["Case-Shiller Indices"]
    end
    
    subgraph "Market Setup"
        B --> C["MarketSimulator"]
        D["TransactionCost (5%)"] --> C
    end
    
    subgraph "Policy Comparison"
        E["Uniform Allocation"] --> G["backtest"]
        F["MultiPeriodOptimization"] --> G
        G --> H["Compare Results"]
    end
    
    subgraph "Analysis"
        H --> I["Plot Efficient Frontier"]
        H --> J["Plot Performance"]
    end
```

Key insights:
- Uses FRED (Federal Reserve Economic Data) as the data source
- Applies realistic transaction costs for real estate (5%)
- Creates an efficient frontier by varying risk aversion parameters
- Demonstrates cvxportfolio's applicability beyond equity markets

Sources: [examples/case_shiller.py:41-135]()

## DOW30 Portfolio Optimization

This example demonstrates parameter sweeping and hyperparameter optimization using the DOW30 index components.

```mermaid
flowchart TD
    subgraph "Parameter Space"
        A["gamma_trade values"] --> C["Parameter Combinations"]
        B["gamma_risk values"] --> C
    end
    
    subgraph "Policy Creation"
        C --> D["make_policy function"]
        D --> E["MultiPeriodOptimization"]
    end
    
    subgraph "Parallel Testing"
        E --> F["backtest_many"]
        F --> G["Multiple Results"]
    end
    
    subgraph "Result Analysis"
        G --> H["Find Best Sharpe Ratio"]
        G --> I["Find Best Growth Rate"]
        G --> J["Compare to Uniform"]
    end
    
    subgraph "Hyperparameter Optimization"
        K["Policy with Gamma()"] --> L["optimize_hyperparameters"]
        L --> M["Optimized Policy"]
    end
```

Key features:
- Creates multiple policies with different risk and transaction cost parameters
- Runs parallel backtests to evaluate parameter combinations
- Shows how to select the best policy based on different metrics (Sharpe ratio, growth rate)
- Demonstrates automatic hyperparameter optimization

Sources: [examples/dow30.py:64-145]()

## Large-Scale Backtesting

The SP500/NDX100 example shows how cvxportfolio scales to large universes with hundreds of stocks.

```mermaid
flowchart LR
    subgraph "Universe Setup"
        A["SP500 Tickers"] --> C["Merge Universes"]
        B["NDX100 Tickers"] --> C
    end
    
    subgraph "Policy Configuration"
        D["ReturnsForecast"] --> F["Objective"]
        E["FactorModelCovariance"] --> F
        F --> G["MultiPeriodOptimization"]
    end
    
    subgraph "Large-Scale Simulation"
        C --> H["StockMarketSimulator"]
        G --> H
        H --> I["backtest"]
    end
```

Key points:
- Combines SP500 and NDX100 universes for approximately 600 stocks
- Uses factor model covariance to efficiently handle the large universe
- Demonstrates cvxportfolio's ability to scale to large problems

Sources: [examples/sp500_ndx100.py:29-48]()

## Performance Considerations

The timing example demonstrates performance aspects of the backtesting process:

```mermaid
flowchart TD
    subgraph "Performance Factors"
        A["Universe Size"] --> D["Runtime"]
        B["Risk Model Complexity"] --> D
        C["Solver Selection"] --> D
    end
    
    subgraph "Caching Impact"
        E["First Run"] --> F["Compute & Cache Covariance"]
        F --> G["Execution Time"]
        H["Second Run"] --> I["Load Cached Covariance"]
        I --> J["Reduced Execution Time"]
    end
    
    subgraph "Timing Analysis"
        K["BacktestResult"] --> L["times_plot()"]
        L --> M["Execution Time Breakdown"]
    end
```

Key insights from the timing example:
- The size of risk models significantly affects performance
- Different numerical solvers have varying performance characteristics
- Cvxportfolio provides automatic caching of expensive calculations
- The `BacktestResult` provides detailed timing information

Sources: [examples/timing.py:52-141]()

## Running the Examples

To run these examples:

1. Ensure cvxportfolio is installed: `pip install cvxportfolio`
2. Clone the repository to access the examples
3. Run an example using Python: `python -m examples.hello_world`

The examples can be modified to:
- Use different asset universes
- Adjust risk parameters and constraints
- Change the time period of the backtest
- Implement custom objective terms

Sources: [examples/__init__.py](), [examples/hello_world.py]()

## Example Code Structure Diagram

```mermaid
classDiagram
    class Policy {
        +get_trades()
    }
    
    class SinglePeriodOptimization {
        +objective
        +constraints
        +get_trades()
    }
    
    class MultiPeriodOptimization {
        +objective
        +constraints
        +planning_horizon
        +get_trades()
    }
    
    class ObjectiveTerms {
        +ReturnsForecast
        +FullCovariance
        +FactorModelCovariance
        +StocksTransactionCost
        +StocksHoldingCost
    }
    
    class Constraints {
        +LongOnly
        +LeverageLimit
        +MarketNeutral
    }
    
    class StockMarketSimulator {
        +universe
        +backtest()
        +backtest_many()
    }
    
    class BacktestResult {
        +plot()
        +print_metrics()
    }
    
    Policy <|-- SinglePeriodOptimization
    Policy <|-- MultiPeriodOptimization
    Policy <|-- Uniform
    SinglePeriodOptimization --> ObjectiveTerms
    SinglePeriodOptimization --> Constraints
    MultiPeriodOptimization --> ObjectiveTerms 
    MultiPeriodOptimization --> Constraints
    StockMarketSimulator --> Policy
    StockMarketSimulator --> BacktestResult
```

Sources: [examples/hello_world.py](), [examples/multiperiod_tcost.py](), [examples/case_shiller.py]()

---

# Page: Advanced Examples

# Advanced Examples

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



This page covers advanced usage patterns and sophisticated examples of the cvxportfolio library, demonstrating how to tackle complex portfolio optimization challenges. For basic examples to help you get started, see [Basic Examples](#4.1).

## Overview of Advanced Use Cases

Cvxportfolio supports a wide range of advanced portfolio optimization scenarios beyond simple stock portfolios. This page explores several categories of advanced examples:

1. Large-scale portfolio optimization (hundreds of assets)
2. Multi-period optimization with complex constraints
3. Alternative asset classes
4. Performance optimization and benchmarking
5. Hyperparameter tuning techniques
6. Academic research replication

```mermaid
flowchart TD
    subgraph "Advanced Example Categories"
        A["Large-Scale Portfolio<br>Optimization"] --> A1["SP500 + NDX100<br>(600 assets)"]
        
        B["Multi-Period<br>Optimization"] --> B1["Transaction Cost<br>Optimization"]
        B --> B2["Scheduled<br>Position Changes"]
        
        C["Alternative<br>Asset Classes"] --> C1["Real Estate<br>(Case-Shiller)"]
        C --> C2["ETFs for Asset<br>Class Exposure"]
        
        D["Performance<br>Optimization"] --> D1["Execution Time<br>Analysis"]
        D --> D2["Caching and<br>Solver Selection"]
        
        E["Hyperparameter<br>Tuning"] --> E1["Manual Parameter<br>Sweeps"]
        E --> E2["Automated<br>Optimization"]
        
        F["Academic Research<br>Replication"] --> F1["Paper Strategy<br>Implementation"]
        F --> F2["Benchmark<br>Comparisons"]
    end
```

Sources: [examples/sp500_ndx100.py](), [examples/multiperiod_tcost.py](), [examples/case_shiller.py](), [examples/timing.py](), [examples/dow30.py](), [examples/paper_examples/]()

## Large-Scale Portfolio Optimization

### SP500 and NASDAQ 100 Combined Universe

The example in [examples/sp500_ndx100.py]() demonstrates how to handle a very large universe of approximately 600 stocks (combined SP500 and NASDAQ 100 indices) over 6000 trading days using multi-period optimization.

```python
objective = cvx.ReturnsForecast() - .05 * cvx.ReturnsForecastError() \
     - 5 * (cvx.FactorModelCovariance(num_factors=50)
          + 0.1 * cvx.RiskForecastError()) \
     - cvx.StocksTransactionCost(exponent=2) - cvx.StocksHoldingCost()

constraints = [cvx.LeverageLimit(3)]

policy = cvx.MultiPeriodOptimization(
     objective, constraints, planning_horizon=3, ignore_dpp=True)

universe = sorted(set(SP500 + NDX100))
simulator = cvx.StockMarketSimulator(universe)
```

Key techniques demonstrated:
- Using `FactorModelCovariance` with 50 factors to reduce computational complexity while capturing essential risk characteristics
- Setting appropriate planning horizons for large universes (shorter horizon of 3 periods)
- Using `ignore_dpp=True` to optimize compilation for large problems
- Combining multiple indices while removing duplicates with `sorted(set(SP500 + NDX100))`

Sources: [examples/sp500_ndx100.py:28-42]()

### Scaling Considerations for Large Portfolios

When working with large universes, consider the following optimizations:

| Optimization Technique | Description | When to Use |
|---|---|---|
| Factor models | Reduces covariance matrix dimensionality | For universes >100 assets |
| Shorter planning horizons | Reduces computational complexity | For very large universes |
| `ignore_dpp=True` | Optimizes CVXPY compilation | For large optimization problems |
| Efficient solvers | Different solvers have different performance characteristics | CLARABEL for cone programs, ECOS for smaller problems |
| Caching risk models | Saves computation time in subsequent runs | For repeated backtests with same data |

Sources: [examples/timing.py:69-108](), [examples/sp500_ndx100.py:28-42]()

## Multi-Period Optimization with Complex Constraints

### Transaction Cost Optimization with Scheduled Position Changes

Multi-period optimization allows planning trades across several time periods, significantly reducing transaction costs while achieving desired portfolio characteristics. The example in [examples/multiperiod_tcost.py]() demonstrates how to schedule a position liquidation:

```python
# Initialize the portfolio with a single long position in AMZN
h_init = pd.Series(0., UNIVERSE)
h_init["AMZN"] = 1E9
h_init['USDOLLAR'] = 0.

# Impose constraints on portfolio weights at a specific future date
constraints += [cvx.MinWeightsAtTimes(0., [pd.Timestamp('2023-04-19')])]
constraints += [cvx.MaxWeightsAtTimes(0., [pd.Timestamp('2023-04-19')])]

policy = cvx.MultiPeriodOptimization(
    objective, constraints, planning_horizon=25)
```

In this example, the portfolio begins with a large position in AMZN and no cash, and is constrained to have zero weight in that position by a specific future date. The multi-period optimizer plans the optimal liquidation schedule over 25 periods.

Sources: [examples/multiperiod_tcost.py:25-44]()

### Multi-Period Optimization Structure

The following diagram illustrates how multi-period optimization works:

```mermaid
flowchart TD
    subgraph "Multi-Period Optimization Structure"
        Init["Initial Portfolio<br>State"] --> MPO["MultiPeriodOptimization"]
        MPO --> |"Period 1"| W1["Optimal Weights t+1"]
        MPO --> |"Period 2"| W2["Optimal Weights t+2"]
        MPO --> |"..."| W3["..."]
        MPO --> |"Period H"| WH["Optimal Weights t+H"]
        
        W1 --> Trade1["Execute Trade<br>for t+1 Only"]
        
        subgraph "Planning Horizon H"
            W1
            W2
            W3
            WH
        end
        
        Trade1 --> |"Market Returns"| NewState["New Portfolio<br>State at t+1"]
        NewState --> |"Repeat Process"| MPO
    end
```

Sources: [examples/multiperiod_tcost.py](), [examples/hello_world.py:47-48]()

## Alternative Asset Classes

### Real Estate Portfolio (Case-Shiller Index)

The example in [examples/case_shiller.py]() applies the optimization framework to real estate investments using the Case-Shiller index from FRED:

```python
# Transaction cost for real estate (approximately 5%)
LINEAR_TCOST = 0.05

simulator = cvx.MarketSimulator(
    universe = UNIVERSE,  # Case-Shiller indices for different metro areas
    datasource='Fred',    # Using Federal Reserve Economic Data
    costs = [cvx.TransactionCost(
        a=LINEAR_TCOST,
        b=None,  # No market impact term for real estate
        )]
    )

# Multi-period optimization with monthly data
policies.append(cvx.MultiPeriodOptimization(
    cvx.ReturnsForecast() - gamma_risk * (
    cvx.FactorModelCovariance(num_factors=NUM_FACTORS)
    + KAPPA * cvx.RiskForecastError())
        - cvx.TransactionCost(a=LINEAR_TCOST, b=None),
            [cvx.LongOnly(applies_to_cash=True)],
                planning_horizon=HORIZON,
        )
    )
```

This example showcases:
- Using FRED as a data source for alternative assets
- Adapting transaction cost models for real estate (higher fixed costs, no market impact)
- Running efficient frontier analysis with alternative assets
- Using `LongOnly(applies_to_cash=True)` to prevent borrowing

Sources: [examples/case_shiller.py:41-77](), [examples/case_shiller.py:99-110]()

### Efficient Frontier for Alternative Assets

The case_shiller example also demonstrates how to create an efficient frontier by sweeping over the risk aversion parameter:

```python
# Sweep over risk aversion
for gamma_risk in np.logspace(0, 3, 10):
    policies.append(cvx.MultiPeriodOptimization(
        cvx.ReturnsForecast() - gamma_risk * (
        cvx.FactorModelCovariance(num_factors=NUM_FACTORS)
        + KAPPA * cvx.RiskForecastError())
            - cvx.TransactionCost(a=LINEAR_TCOST, b=None),
                [cvx.LongOnly(applies_to_cash=True)],
                    planning_horizon=HORIZON,
            )
        )

# Create efficient frontier plot
efficient_frontier_figure = plt.figure()
plt.plot(
    [result.excess_returns.std() * np.sqrt(12) for result in results],
    [result.excess_returns.mean() * 12 for result in results],
    'r*-',
    label='Multi-period optimization frontier'
    )
```

Sources: [examples/case_shiller.py:99-127]()

## Performance Optimization

### Execution Time Analysis

The [examples/timing.py]() example analyzes the runtime of backtests and demonstrates techniques to improve performance:

```mermaid
flowchart TD
    subgraph "Optimization Performance Factors"
        A["Risk Model<br>Complexity"] --> |"Affects"| PT["Policy<br>Execution Time"]
        B["Universe Size"] --> |"Affects"| PT
        C["Planning Horizon"] --> |"Affects"| PT
        D["Solver Choice"] --> |"Affects"| PT
        E["CVXPY Flags"] --> |"Affects"| PT
        F["Risk Model<br>Caching"] --> |"Affects"| PT
        
        PT --> BT["Backtest<br>Runtime"]
        G["Simulation<br>Overhead"] --> |"Affects"| BT
        H["Data Loading<br>& Cleaning"] --> |"Affects"| BT
    end
```

Key performance considerations:

| Factor | Impact | Optimization Strategy |
|---|---|---|
| Risk model complexity | Higher factors = slower computation | Use factor models with appropriate number of factors |
| Universe size | Larger universe = slower computation | Consider subset selection for very large universes |
| Planning horizon | Longer horizon = slower computation | Use horizon appropriate for problem scale |
| Solver choice | Different solvers have different performance profiles | Benchmark different solvers for your specific problem |
| Risk model caching | First run computes and caches, subsequent runs load from cache | Use caching for repeated backtests with same data |
| CVXPY flags | `ignore_dpp=True` can speed up large problems | Enable for large problems (>100 assets) |

Sources: [examples/timing.py:67-146]()

### Caching and Solver Selection

The timing example also demonstrates the impact of caching and solver selection:

```python
# You can select any CVXPY-interfaced solver here to see how it affects
# execution time of your particular program. Different solvers apply
# different roundings and other numerical heuristics; their solutions
# may also have (small) differences in other back-test statistics, such
# as Sharpe Ratio. This solver is the default one for this
# type of programs, as of CVXPY 1.5.0. Other freely available solvers
# that work well for this type of programs are for example CVXOPT, ECOS
# and SCS. There are numerous commercial ones as well.
solver='CLARABEL',

# This is a CVXPY compilation flag, it is recommended for large
# optimization programs (like this one) but not for small ones
ignore_dpp=True,
```

The example demonstrates how to compare first-run vs. subsequent runs to measure the impact of caching, and how to evaluate different solvers.

Sources: [examples/timing.py:91-109]()

## Hyperparameter Tuning

### Manual Parameter Sweeps

The example in [examples/dow30.py]() demonstrates how to perform a grid search over hyperparameters:

```python
# Define combinations of hyper-parameters
keys = [(gamma_trade, gamma_risk)
    for gamma_trade in np.array(range(10))/10
        for gamma_risk in [.5, 1, 2, 5, 10]]

# Define many policies and back-test them in parallel
ress = sim.backtest_many([make_policy(*key) for key in keys])

# Pick the result with the largest Sharpe ratio
idx = np.argmax([el.sharpe_ratio for el in ress])
```

This approach allows systematic exploration of the parameter space to find optimal values for risk aversion and transaction cost sensitivity.

Sources: [examples/dow30.py:84-94]()

### Automated Hyperparameter Optimization

The same example also demonstrates automatic tuning of policy parameters:

```python
# Run automatic hyper-parameter optimization
policy = cvx.MultiPeriodOptimization(cvx.ReturnsForecast()
        - cvx.Gamma() * cvx.FactorModelCovariance(num_factors=10)
        - cvx.Gamma() * cvx.StocksTransactionCost(),
        [cvx.LongOnly(), cvx.LeverageLimit(1)],
        planning_horizon=6, solver='ECOS')
sim.optimize_hyperparameters(policy, objective='profit')
```

This uses symbolic parameters (`cvx.Gamma()`) as placeholders that are automatically optimized to maximize a chosen metric.

```mermaid
flowchart TD
    subgraph "Hyperparameter Optimization Process"
        A["Define Policy with<br>Symbolic Parameters<br>(cvx.Gamma())"] --> B["Choose Objective<br>Function"]
        B --> |"e.g., profit, sharpe_ratio"| C["Call optimize_hyperparameters()"]
        C --> D["Internal Grid<br>Search"]
        D --> E["Local<br>Optimization"]
        E --> F["Optimal<br>Parameters Found"]
        F --> G["Final Policy<br>with Tuned Parameters"]
    end
```

Sources: [examples/dow30.py:126-131]()

## Reproducing Academic Research

### Ranking vs. Optimization Strategies

The example in [examples/paper_examples/rank_and_spo.py]() implements and compares ranking-based versus optimization-based strategies:

```python
class PaperRankAndLongShort(cvx.policies.Policy):
    """Policy that reproduces the behavior of the original RankAndLongShort."""
    
    def __init__(self, return_forecast, num_long, num_short, target_turnover):
        self.target_turnover = target_turnover
        self.num_long = num_long
        self.num_short = num_short
        self.return_forecast = cvx.estimator.DataEstimator(return_forecast)
```

This demonstrates:
- Creating custom policy classes that inherit from `cvx.policies.Policy`
- Implementing the `values_in_time` method to define policy behavior
- Comparing simple heuristics to optimization-based approaches
- Reproducing published research results

Sources: [examples/paper_examples/rank_and_spo.py:101-147]()

### Portfolio Simulation with Periodic Rebalancing

The example in [examples/paper_examples/portfolio_simulation.py]() examines transaction costs associated with different rebalancing frequencies:

```python
# Rebalancing times
periodicities = ['day', 'week', 'month', 'quarter', 'year']
rebalancing_times_per_periodicity = {}

# Create policies with different rebalancing frequencies
policies = [
    cvx.PeriodicRebalance(
        target=w_b, rebalancing_times=rebalancing_times_per_periodicity[p])
    for p in periodicities]

# Run back-tests with different portfolio sizes
for label, fund_val in [(r'\$100M', 1E8), (r'\$10B', 1E10)]:
    res[label] = simulator.run_multiple_backtest(
        h=[fund_val*w_b] * 6, # number of policies
        policies=policies, parallel=True)
```

This example analyzes how rebalancing frequency and portfolio size affect transaction costs and performance.

Sources: [examples/paper_examples/portfolio_simulation.py:90-120]()

## Performance Benchmarking

The hello_world and timing examples provide convenient methods for comparing different policies and measuring their performance:

```python
# Run multiple backtests and compare results
results = simulator.backtest_many(
    [policy, cvx.Uniform()], start_time='2020-01-01')

# Print multi-period result
print("\n# MULTI-PERIOD OPTIMIZATION\n")
print(results[0])

# Print uniform allocation result
print("\n# UNIFORM ALLOCATION:\n")
print(results[1])
```

The `BacktestResult` object provides comprehensive performance metrics and visualization capabilities:

```python
# Plot value and weights of the portfolio in time for MPO
mpo_figure = results[0].plot()

# Plot value and weights of the portfolio in time for uniform
uniform_figure = results[1].plot()
```

Sources: [examples/hello_world.py:54-76](), [examples/timing.py:119-141]()

## Conclusion

The advanced examples covered in this page demonstrate the flexibility and power of the cvxportfolio library for tackling sophisticated portfolio optimization challenges. From large-scale optimization with hundreds of assets to multi-period planning, alternative asset classes, and academic research replication, the library provides the tools needed for professional portfolio management.

Key techniques to remember:
- Use factor models and appropriate planning horizons for large-scale optimization
- Leverage multi-period optimization for transaction cost management
- Consider performance optimizations for large universes
- Implement systematic hyperparameter tuning for policy optimization
- Use appropriate data sources and model adaptations for alternative asset classes

For examples of performance optimization techniques, see [Performance Optimization](#4.3).

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cvxportfolio/tests/test_utils.py](cvxportfolio/tests/test_utils.py)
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



This page documents techniques and strategies for optimizing the performance of cvxportfolio. It covers methods to improve computational efficiency, reduce execution time, and scale to larger portfolios and longer backtests. The focus is on practical approaches to speed up optimization and simulation without compromising accuracy.

For information about optimizing portfolio performance metrics such as Sharpe ratio or returns, see [Advanced Examples](#4.2).

## Overview of Performance Considerations

Portfolio optimization problems can be computationally intensive, especially when dealing with:

1. Large asset universes (hundreds or thousands of securities)
2. Long backtesting periods (many trading days)
3. Complex objective functions and constraints
4. Multi-period optimization with long planning horizons

Cvxportfolio provides several techniques to improve computational performance in these scenarios.

Sources: [examples/timing.py:17-42](), [examples/sp500_ndx100.py:17-23]()

## Covariance Matrix Computation and Caching

One of the most computationally expensive operations in portfolio optimization is computing large covariance matrices. Cvxportfolio implements automatic caching to improve performance in this area.

```mermaid
flowchart TD
    subgraph "Covariance Matrix Workflow"
        A["First Run"] --> B["Estimate Covariance Matrix"]
        B --> C["Cache to Disk"]
        C --> D["Use in Optimization"]
        
        E["Subsequent Runs"] --> F["Check Cache"]
        F --> G{Cache exists?}
        G -->|Yes| H["Load from Cache"]
        G -->|No| B
        H --> D
    end
```

When running a backtest that requires covariance estimation:
- First run: Covariance matrices are computed and saved to disk (typically in `~/cvxportfolio_data`)
- Subsequent runs: Previously computed matrices are loaded from disk, significantly reducing execution time
- This is particularly beneficial during hyperparameter optimization, where the same market data is used repeatedly

Sources: [examples/timing.py:27-33](), [examples/timing.py:118-140]()

## Solver Selection and Configuration

The choice of solver and its configuration can significantly impact execution time.

### Available Solvers

```mermaid
flowchart LR
    subgraph "Solver Selection"
        A["Problem Type"] --> B{Exponent?}
        B -->|"Exponent=2\n(Quadratic Program)"| C["OSQP\nCLARABEL\nECOS\nCVXOPT"]
        B -->|"Exponent≠2\n(Non-Quadratic Program)"| D["CLARABEL\nSCS\nECOS\nCVXOPT"]
    end
```

- For quadratic transaction cost models (`exponent=2`), you can use any QP solver
- For non-quadratic transaction cost models (e.g., `exponent=1.5`), you need solvers that support more general convex programs

Sources: [examples/timing.py:75-78](), [examples/timing.py:95-106]()

### Solver Configuration Example

You can specify the solver and additional options when creating optimization policies:

```python
policy = cvx.SinglePeriodOptimization(
    objective = objective,
    constraints = constraints,
    solver = 'CLARABEL',  # Select specific solver
    ignore_dpp = True,    # CVXPY compilation flag for large programs
    # Any other cvxpy.Problem.solve options can be added here
)
```

The `ignore_dpp` flag is particularly useful for large optimization problems, as it can improve compilation time in CVXPY.

Sources: [examples/timing.py:82-109]()

## Risk Model Optimization

Risk models are a critical component that impact both performance and accuracy. Several techniques can optimize their computation:

### Factor Model Covariance

Using factor models instead of full covariance matrices can significantly reduce computation time, especially for large asset universes:

```mermaid
flowchart TD
    subgraph "Risk Model Selection"
        A["Portfolio Size"] --> B{Size?}
        B -->|"Small\n(<50 assets)"| C["FullCovariance()"]
        B -->|"Medium\n(50-500 assets)"| D["FactorModelCovariance(num_factors=15-50)"]
        B -->|"Large\n(>500 assets)"| E["DiagonalCovariance() or\nFactorModelCovariance(num_factors=small)"]
    end
```

The appropriate choice depends on:
- Number of assets in the universe
- Required accuracy of risk estimation
- Available computational resources

Sources: [examples/sp500_ndx100.py:30-31](), [examples/hello_world.py:41-42]()

### Regularization Parameters

Regularization parameters can improve both numerical stability and performance:

```python
# Risk aversion parameter
GAMMA = 2.5

# Covariance forecast error risk parameter
KAPPA = 0.05  # Helps regularize a noisy covariance estimate

objective = cvx.ReturnsForecast() - GAMMA * (
    cvx.FullCovariance() + KAPPA * cvx.RiskForecastError()
)
```

The `KAPPA` parameter adds regularization to help handle noisy covariance estimates, which can improve solver convergence.

Sources: [examples/hello_world.py:32-43]()

## Transaction Cost Model Selection

The transaction cost model's exponent parameter affects both the type of optimization problem and its solution time:

| Exponent | Problem Type | Typical Solvers | Relative Speed |
|----------|--------------|-----------------|----------------|
| 1.0      | LP           | CLARABEL, ECOS  | Fastest        |
| 1.5      | CP           | CLARABEL, SCS   | Moderate       |
| 2.0      | QP           | OSQP, CLARABEL  | Fast           |
| >2.0     | CP           | CLARABEL, SCS   | Slower         |

Quadratic transaction costs (`exponent=2`) often provide a good balance between model realism and computational efficiency.

Sources: [examples/timing.py:75-78](), [examples/sp500_ndx100.py:32]()

## Multi-Period Optimization Tuning

Multi-period optimization can provide superior results by planning ahead for transaction costs, but requires careful tuning:

### Planning Horizon Selection

```mermaid
flowchart LR
    subgraph "Planning Horizon Selection"
        A["Transaction\nCost Impact"] --> B{Impact Level?}
        B -->|"Low"| C["planning_horizon=1-3"]
        B -->|"Medium"| D["planning_horizon=5-10"]
        B -->|"High"| E["planning_horizon=15-30"]
    end
```

- Shorter horizons (1-3 periods): Faster execution but limited ability to plan for future costs
- Medium horizons (5-10 periods): Good balance between planning ability and performance
- Longer horizons (15+ periods): Better for portfolios where transaction costs have high impact, but significantly slower

Sources: [examples/multiperiod_tcost.py:43-44](), [examples/hello_world.py:47-48](), [examples/sp500_ndx100.py:36-37]()

## Execution Time Analysis

Cvxportfolio provides tools to analyze and understand execution times:

```mermaid
flowchart TD
    subgraph "Execution Time Analysis"
        A["BacktestResult"] --> B["simulator_times"]
        A --> C["policy_times"]
        B --> D["Total Simulation Time"]
        C --> E["Total Policy Execution Time"]
        A --> F["times_plot()"]
        F --> G["Visualization of Time Breakdown"]
    end
```

You can access timing information from the `BacktestResult` object:

```python
result = simulator.backtest(policy)

# Overall execution times
print('Average time per iteration:', 
      result.simulator_times.mean() + result.policy_times.mean())

# Visualize timing breakdown
result.times_plot()
```

This helps identify bottlenecks in your optimization process.

Sources: [examples/timing.py:121-140]()

## Scaling to Large Universes

For very large portfolios (hundreds or thousands of assets), specific techniques can improve performance:

### Large Portfolio Optimization Techniques

| Technique | Implementation | Impact |
|-----------|---------------|--------|
| Factor model covariance | `FactorModelCovariance(num_factors=10-50)` | Reduces matrix size from O(n²) to O(n·k) where k is number of factors |
| Ignore DPP flag | `ignore_dpp=True` | Improves CVXPY compilation for large problems |
| Monthly resampling | `trading_frequency='monthly'` | Reduces number of simulation steps |
| Efficient solver | `solver='CLARABEL'` or `solver='ECOS'` | Different solvers perform better for different problem sizes |
| Quadratic transaction costs | `exponent=2` | Creates QP problems that solvers handle efficiently |

For extremely large portfolios (500+ assets), consider:
- Reducing the planning horizon
- Using a simpler risk model
- Implementing sparse constraints

Sources: [examples/sp500_ndx100.py:17-37](), [examples/dow30.py:64-81]()

## Parallelization for Multiple Backtests

When running multiple backtests (e.g., for hyperparameter optimization), cvxportfolio automatically parallelizes execution:

```python
# Define multiple policies with different hyperparameters
policies = []
for gamma_risk in np.logspace(0, 3, 10):
    policies.append(cvx.MultiPeriodOptimization(...))

# Automatically runs in parallel across available CPU cores
results = simulator.backtest_many(policies)
```

This can significantly reduce total execution time when exploring multiple parameter configurations.

Sources: [examples/dow30.py:84-89]()

## Memory Optimization

For very large backtests, memory usage can become a bottleneck. Consider:

1. Using factor model covariance instead of full covariance
2. Running shorter backtests or with fewer assets if facing memory issues
3. Ensuring your machine has sufficient RAM for the size of your portfolio and backtest period

Sources: [examples/sp500_ndx100.py:17-42]()

## Summary of Performance Optimization Techniques

| Target Area | Technique | Implementation | 
|-------------|-----------|----------------|
| Covariance Computation | Caching | Automatic in cvxportfolio |
| Risk Model | Factor models | `FactorModelCovariance(num_factors=k)` |
| Risk Model | Regularization | Add `KAPPA * cvx.RiskForecastError()` |
| Solver | Selection | `solver='SOLVER_NAME'` parameter |
| Solver | CVXPY flags | `ignore_dpp=True` for large problems |
| Transaction Costs | Quadratic model | `exponent=2` in transaction cost model |
| Multi-period | Horizon tuning | Select appropriate `planning_horizon` |
| Multiple Backtests | Parallelization | Use `simulator.backtest_many()` |
| Analysis | Timing breakdown | `result.times_plot()` |

By applying these techniques appropriately, you can significantly improve the performance of portfolio optimization and backtesting in cvxportfolio while maintaining accuracy.

Sources: [examples/timing.py](), [examples/hello_world.py](), [examples/sp500_ndx100.py](), [examples/dow30.py]()

---

# Page: Development & Contributing

# Development & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [AUTHORS](AUTHORS)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.rst](README.rst)
- [cvxportfolio/__init__.py](cvxportfolio/__init__.py)
- [docs/conf.py](docs/conf.py)
- [pyproject.toml](pyproject.toml)

</details>



This page provides information for developers who want to contribute to the cvxportfolio project. It covers setting up a development environment, code quality standards, testing framework, CI/CD pipeline, and contribution workflow. For information about planned features and improvements, see [Roadmap & Future Development](#5.3).

## Setting Up a Development Environment

To set up a local development environment for cvxportfolio, follow these steps:

1. **Clone the repository**:
   ```bash
   git clone https://github.com/cvxgrp/cvxportfolio.git
   cd cvxportfolio
   ```

2. **Set up a development environment** using the provided Makefile:
   ```bash
   make env
   ```

   This creates a virtual environment (`env` directory) with all the necessary dependencies installed in development mode.

3. **Activate the environment**:
   - On Unix/macOS: `source env/bin/activate`
   - On Windows: `env\Scripts\activate`

4. **Run tests** to verify your setup:
   ```bash
   make test
   ```

The Makefile provides several useful targets for development:

| Target | Description |
|--------|-------------|
| `env` | Create a development environment |
| `clean` | Clean build artifacts and environment |
| `update` | Update development environment |
| `test` | Run tests with coverage report |
| `lint` | Run linter (pylint) |
| `docs` | Build documentation |
| `opendocs` | Open built documentation |
| `coverage` | Generate and open coverage report |
| `fix` | Auto-fix code style issues |
| `release` | Tag a new release |
| `publish` | Publish to PyPI |

Sources: [Makefile:1-92](), [README.rst:204-246](), [pyproject.toml:38-43]()

## Development Workflow

The following diagram illustrates the typical development workflow for contributing to cvxportfolio:

```mermaid
flowchart TD
    subgraph "Development Workflow"
        FORK["Fork Repository"] --> CLONE["Clone Repository"]
        CLONE --> ENV["Set Up Environment <br> make env"]
        ENV --> CHANGE["Make Changes"]
        CHANGE --> TEST["Run Tests <br> make test"]
        TEST -->|"Tests Pass"| LINT["Run Linter <br> make lint"]
        TEST -->|"Tests Fail"| CHANGE
        LINT -->|"Linting OK"| PR["Submit Pull Request"]
        LINT -->|"Linting Errors"| FIX["Fix Code <br> make fix"]
        FIX --> TEST
        PR --> REVIEW["Code Review"]
        REVIEW -->|"Approved"| MERGE["Merge to Master"]
        REVIEW -->|"Changes Requested"| CHANGE
    end
```

Sources: [README.rst:195-202](), [Makefile:30-84]()

## Code Style and Quality

Cvxportfolio follows strict code quality standards enforced through automated tools:

1. **Code Style**: The project follows [PEP 8](https://peps.python.org/pep-0008/) guidelines
2. **Linting**: Uses [pylint](https://pylint.readthedocs.io/) with a minimum score requirement (9.75/10)
3. **Documentation**: Follows Sphinx style for docstrings
4. **Auto-formatting**: Several tools are configured to help maintain code style:
   - `autopep8` for PEP 8 compliance
   - `isort` for proper import ordering
   - `docformatter` for documentation formatting

```mermaid
flowchart LR
    subgraph "Code Quality Tools"
        CODE["Code Changes"] --> PYLINT["pylint <br> Code Quality Check"]
        CODE --> AUTOPEP["autopep8 <br> PEP8 Formatting"]
        CODE --> ISORT["isort <br> Import Ordering"]
        CODE --> DOCFMT["docformatter <br> Docstring Formatting"]
        PYLINT --> SCORE["Score >= 9.75"]
        AUTOPEP --> FIXED["Fixed Code"]
        ISORT --> FIXED
        DOCFMT --> FIXED
    end
```

Run code quality checks using:
```bash
make lint
```

Fix style issues automatically with:
```bash
make fix
```

Sources: [pyproject.toml:64-118](), [README.rst:261-275](), [Makefile:50-51](), [Makefile:63-68]()

## Testing Framework

The cvxportfolio package includes a comprehensive test suite to ensure functionality works correctly across different environments.

### Running Tests

The test suite can be run with:
```bash
make test
```

Or directly with:
```bash
python -m cvxportfolio.tests
```

For environments without internet access, use:
```bash
python -m cvxportfolio.tests --ignore-download-errors
```

### Test Coverage

The project maintains high test coverage (>99%) which is verified in the CI pipeline. Coverage reports can be generated with:
```bash
make coverage
```

```mermaid
flowchart TD
    subgraph "Testing System"
        RUN["Run Tests"] --> COV["Generate Coverage Report"]
        COV --> DIFF["Check Coverage Diff <br> Against Master"]
        DIFF --> CHECK["Ensure >= 99% Coverage"]
    end
```

Sources: [pyproject.toml:93-102](), [README.rst:80-103](), [.github/workflows/test.yml:72-107]()

## CI/CD Pipeline

Cvxportfolio uses GitHub Actions for continuous integration and deployment. The CI/CD pipeline runs on every push to the master branch and on pull requests.

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline"
        TRIGGER["Push/PR to Master"] --> JOBS["GitHub Actions Jobs"]
        
        JOBS --> PYLINT["pylint <br> Code Quality Check"]
        JOBS --> TESTPKG["Test Packaging <br> Build & Test Installation"]
        JOBS --> COVER["Coverage <br> Test Coverage Report"]
        JOBS --> MATRIX["Matrix Tests <br> Multiple Python Versions & OS"]
        
        PYLINT --> PKG["Package Job"]
        TESTPKG --> PKG
        COVER --> PKG 
        MATRIX --> PKG
        
        PKG -->|"Tagged Release"| PYPI["Publish to PyPI"]
        PKG -->|"Not Tagged"| END["End"]
    end
```

The pipeline includes:

1. **Code Quality**: Runs pylint to ensure code meets quality standards
2. **Test Packaging**: Verifies the package can be built and installed correctly
3. **Test Coverage**: Ensures code coverage remains high
4. **Matrix Testing**: Tests across multiple operating systems and Python versions (3.8-3.13)
5. **Automatic Publishing**: When a version tag is pushed, the package is automatically published to PyPI

The matrix test configuration ensures compatibility across:

| Python Versions | Operating Systems |
|-----------------|-------------------|
| 3.8, 3.9, 3.10, 3.11, 3.12, 3.13 | Ubuntu, Windows, macOS (amd64, aarch64) |

Sources: [.github/workflows/test.yml:1-213](), [README.rst:91-94]()

## Documentation

Cvxportfolio uses Sphinx for documentation, hosted on Read the Docs.

### Building Documentation

To build the documentation locally:
```bash
make docs
```

To view the built documentation:
```bash
make opendocs
```

### Documentation Structure

The documentation is configured in `docs/conf.py` and uses the PyData Sphinx theme with GitHub integration for editing.

```mermaid
flowchart TD
    subgraph "Documentation System"
        RST["ReStructuredText Files"] --> SPHINX["Sphinx Build"]
        SPHINX --> HTML["HTML Output"]
        SPHINX --> RTD["ReadTheDocs <br> www.cvxportfolio.com"]
        
        CODE["Code Docstrings"] --> API["API Documentation"]
        API --> SPHINX
    end
```

Sources: [docs/conf.py:1-221](), [.readthedocs.yaml:1-37]()

## Release Process

Cvxportfolio follows semantic versioning (MAJOR.MINOR.PATCH) and uses git tags for releases.

### Creating a Release

1. Ensure all tests pass and documentation is up-to-date
2. Run the release process:
   ```bash
   make release
   ```
3. Enter the version tag when prompted (e.g., v1.2.0)
4. The CI pipeline will build and publish the package to PyPI automatically

```mermaid
flowchart LR
    subgraph "Release Process"
        PREP["Prepare Release"] --> TESTS["Run Tests <br> make test"]
        TESTS --> LINT["Run Linter <br> make lint"]
        LINT --> REL["make release"]
        REL --> TAG["Enter Version Tag <br> vX.Y.Z"]
        TAG --> PUSH["Git Tag Pushed"]
        PUSH --> CI["CI Pipeline Triggered"]
        CI --> PYPI["Published to PyPI"]
    end
```

Sources: [Makefile:70-78](), [README.rst:278-293](), [.github/workflows/test.yml:172-214]()

## Contributing Guidelines

Contributions to cvxportfolio are welcome and don't require a CLA (Contributor License Agreement).

### Types of Contributions

Good contributions include:
- Bug fixes
- Documentation improvements
- New constraints or cost objects
- Examples
- Performance optimizations

### Pull Request Process

1. Fork the repository
2. Create a branch for your changes
3. Make your changes
4. Ensure tests pass (`make test`)
5. Ensure code quality (`make lint`)
6. Submit a pull request to the master branch

### Git Hooks (Optional)

To match the CI/CD pipeline locally, you can set up git hooks:

```bash
echo "make lint" > .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
echo "make test" > .git/hooks/pre-push
chmod +x .git/hooks/pre-push
```

Sources: [README.rst:195-259]()

## License

Cvxportfolio is licensed under the GNU General Public License v3.0 (GPLv3), which is a free software license. This means:

- You can use, modify, and distribute the software
- If you distribute modified versions, they must also be under GPLv3
- You must include the original copyright notice
- There is no warranty for the software

Sources: [LICENSE:1-676](), [cvxportfolio/__init__.py:1-34](), [README.rst:341-347]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [Makefile](Makefile)
- [README.rst](README.rst)
- [cvxportfolio/__init__.py](cvxportfolio/__init__.py)
- [cvxportfolio/tests/__main__.py](cvxportfolio/tests/__main__.py)
- [cvxportfolio/tests/test_result.py](cvxportfolio/tests/test_result.py)
- [cvxportfolio/tests/test_utils.py](cvxportfolio/tests/test_utils.py)
- [docs/conf.py](docs/conf.py)
- [examples/strategies/marketneutral_daily.py](examples/strategies/marketneutral_daily.py)
- [examples/strategies/marketneutral_daily_hyper_parameters.json](examples/strategies/marketneutral_daily_hyper_parameters.json)
- [pyproject.toml](pyproject.toml)

</details>



This document describes the testing framework for the cvxportfolio library, including how tests are organized, how to run them, and how they are integrated into the continuous integration pipeline. For information about the CI/CD pipeline itself, see [CI/CD Pipeline](#5.2).

## Overview

The cvxportfolio testing framework is built on Python's `unittest` module with custom extensions to handle specific requirements of the library. It provides comprehensive testing of all components with high code coverage (>99%) and supports running tests locally or as part of the automated CI pipeline.

```mermaid
flowchart TD
    subgraph "Test Structure"
        TestMain["__main__.py\nTest Runner"] --> TestModules["Individual Test Modules"]
        TestModules --> TestConstraints["test_constraints.py"]
        TestModules --> TestCosts["test_costs.py"]
        TestModules --> TestData["test_data.py"]
        TestModules --> TestPolicies["test_policies.py"]
        TestModules --> TestResult["test_result.py"]
        TestModules --> TestRisks["test_risks.py"]
        TestModules --> TestSim["test_simulator.py"]
        TestModules --> OtherTests["Other Test Modules..."]
    end
    
    subgraph "Test Execution"
        CLI["Command-line Interface"] --> Options["Command Options\n--ignore-download-errors"]
        Options --> CustomRunner["Custom Test Runner"]
        CustomRunner --> TestDiscovery["Test Discovery"]
        TestDiscovery --> RunTests["Test Execution"]
    end
    
    subgraph "CI Integration"
        GHA["GitHub Actions"] --> Lint["Pylint Check"]
        GHA --> TestMatrix["Test Matrix\n(Python, OS, Dependencies)"]
        GHA --> Coverage["Coverage Report"]
        GHA --> Package["Package Building"]
    end
    
    CLI --> GHA
    RunTests --> Coverage
```

Sources: [cvxportfolio/tests/__main__.py:1-106](), [.github/workflows/test.yml:1-214](), [pyproject.toml:1-118]()

## Test Organization

The cvxportfolio tests are organized into several modules, each focusing on a specific component of the library. All tests inherit from a base test class `CvxportfolioTest` which provides common utilities and fixtures.

### Test Modules Structure

```mermaid
classDiagram
    class unittest.TestCase {
        +setUp()
        +tearDown()
        +assertEqual()
        +assertRaises()
        +...()
    }
    
    class CvxportfolioTest {
        +setUp()
        +datadir: Path
        +market_data: MarketData
        +returns: DataFrame
        +volumes: DataFrame
        +prices: DataFrame
        +_difficult_market_data()
        +default_qp_solver: str
        +default_socp_solver: str
    }
    
    class TestConstraints {
        +test_constraint_methods()
        +test_leverage_limit()
        +test_long_only()
        +...()
    }
    
    class TestPolicies {
        +test_uniform()
        +test_hold()
        +test_single_period_opt()
        +...()
    }
    
    class TestSimulator {
        +test_market_simulator()
        +test_backtest()
        +test_parallel_backtest()
        +...()
    }
    
    unittest.TestCase <|-- CvxportfolioTest
    CvxportfolioTest <|-- TestConstraints
    CvxportfolioTest <|-- TestPolicies
    CvxportfolioTest <|-- TestSimulator
    CvxportfolioTest <|-- TestOthers
```

Each test module contains multiple test cases focused on a specific component:

| Test Module | Purpose |
|-------------|---------|
| test_constraints.py | Tests for portfolio constraints |
| test_costs.py | Tests for transaction and holding costs |
| test_data.py | Tests for market data handling |
| test_estimator.py | Tests for parameter estimation |
| test_forecast.py | Tests for return forecasting |
| test_hyperparameters.py | Tests for hyperparameter handling |
| test_integration.py | Integration tests for the whole system |
| test_policies.py | Tests for policy objects |
| test_result.py | Tests for backtest result objects |
| test_returns.py | Tests for returns models |
| test_risks.py | Tests for risk models |
| test_simulator.py | Tests for the simulation engine |
| test_utils.py | Tests for utility functions |

Sources: [cvxportfolio/tests/__main__.py:46-59](), [cvxportfolio/tests/test_result.py:1-269](), [cvxportfolio/tests/test_utils.py:1-101]()

## Custom Test Runner

A key feature of cvxportfolio's testing framework is its custom test runner that can optionally ignore `DownloadError` exceptions. This is particularly useful when running tests in environments without internet access.

```mermaid
flowchart TD
    Start["Test Execution"] --> ParseArgs["Parse Command Args"]
    ParseArgs --> IgnoreFlag{"--ignore-download-errors?"}
    
    IgnoreFlag -- "Yes" --> CustomRunner["Use TextTestRunnerAllowDownloadError"]
    IgnoreFlag -- "No" --> StandardRunner["Use unittest.TextTestRunner"]
    
    CustomRunner --> RunTests["Run Tests"]
    StandardRunner --> RunTests
    
    RunTests --> Exception{"Exception?"}
    Exception -- "No" --> Success["Test Success"]
    Exception -- "Yes" --> CheckType{"Is DownloadError?"}
    
    CheckType -- "Yes" --> CheckRunner{"Using Custom Runner?"}
    CheckType -- "No" --> FailTest["Fail Test"]
    
    CheckRunner -- "Yes" --> IgnoreError["Ignore Error & Continue"]
    CheckRunner -- "No" --> FailTest
    
    IgnoreError --> PrintWarning["Print Warning Message"]
    PrintWarning --> Success
    FailTest --> End["Test Failed"]
    Success --> End2["Test Completed"]
```

The custom test runner is implemented in three classes:

1. `TextTestResultAllowDownloadError` - A custom test result class that ignores `DownloadError` exceptions
2. `TextTestRunnerAllowDownloadError` - A custom test runner that uses the above result class
3. `mainOptionallyAllowDownloadError` - A custom main class that adds the `--ignore-download-errors` command-line option

Sources: [cvxportfolio/tests/__main__.py:62-105]()

## Running Tests

There are several ways to run the tests for cvxportfolio:

### Command-line Interface

The most direct way to run tests is using Python's module execution:

```
python -m cvxportfolio.tests
```

To ignore download errors:

```
python -m cvxportfolio.tests --ignore-download-errors
```

### Using Make

The repository includes a Makefile with targets for running tests:

```
make test       # Run tests with coverage report
make coverage   # Generate HTML coverage report
```

The `make test` command runs the tests with coverage analysis and generates a coverage report, ensuring that code changes maintain high test coverage.

Sources: [Makefile:43-47](), [Makefile:59-61](), [README.rst:85-103]()

## CI Pipeline Integration

The testing framework is tightly integrated with the GitHub Actions CI pipeline, which runs tests on every push to the master branch and every pull request.

### CI Testing Workflow

```mermaid
flowchart TD
    Push["Push/PR to master"] --> Workflow["GitHub Actions Workflow"]
    
    Workflow --> Pylint["Lint with pylint"]
    Workflow --> TestPackaging["Test Packaging"]
    Workflow --> Coveralls["Run with Coverage"]
    Workflow --> TestMatrix["Test Matrix"]
    
    TestMatrix --> PythonVersions["Python Versions\n3.8, 3.9, 3.10, 3.11, 3.12, 3.13"]
    TestMatrix --> OSs["Operating Systems\nUbuntu, Windows, macOS (amd64/aarch64)"]
    TestMatrix --> Dependencies["Dependency Versions\n(from ~2021 to present)"]
    
    Pylint --> QualityCheck{"Quality Check\n(score > 9.75)"}
    Coveralls --> CoverageCheck{"Coverage Check\n(> 99%)"}
    TestPackaging --> PackageCheck{"Package Check"}
    TestMatrix --> TestsCheck{"Tests Pass"}
    
    QualityCheck -- "Pass" --> AllChecks["All Checks"]
    CoverageCheck -- "Pass" --> AllChecks
    PackageCheck -- "Pass" --> AllChecks
    TestsCheck -- "Pass" --> AllChecks
    
    AllChecks --> Package["Package Build"]
    Package --> Tag{"Tagged Release?"}
    Tag -- "Yes" --> Publish["Publish to PyPI"]
    Tag -- "No" --> End["End Workflow"]
    Publish --> End
    
    QualityCheck -- "Fail" --> FailBuild["Fail Build"]
    CoverageCheck -- "Fail" --> FailBuild
    PackageCheck -- "Fail" --> FailBuild
    TestsCheck -- "Fail" --> FailBuild
    FailBuild --> End
```

The CI pipeline includes several key steps:

1. **Linting**: Checks code quality with pylint (minimum score: 9.75)
2. **Test Packaging**: Ensures the package can be built and installed correctly
3. **Coverage**: Runs tests and measures code coverage (minimum: 99%)
4. **Test Matrix**: Runs tests on multiple combinations of:
   - Python versions (3.8 to 3.13)
   - Operating systems (Ubuntu, Windows, macOS on both amd64 and aarch64)
   - Dependency versions (from ~2021 to current)

The test matrix ensures that cvxportfolio works correctly across different environments and with different versions of its dependencies.

Sources: [.github/workflows/test.yml:1-214](), [pyproject.toml:63-96]()

## Test Coverage Requirements

Cvxportfolio maintains high test coverage standards:

| Metric | Requirement |
|--------|-------------|
| Overall Coverage | ≥ 99% |
| Diff Coverage | ≥ 99% for changes |
| Pylint Score | ≥ 9.75 |

These requirements are enforced by the CI pipeline and help maintain code quality.

Sources: [pyproject.toml:93-101]()

## Dependencies Testing Strategy

The testing framework includes a comprehensive strategy for testing against different versions of dependencies:

```mermaid
flowchart LR
    subgraph "Dependency Version Testing"
        direction TB
        Python["Python Versions"] --> Py38["3.8: ~2020 deps"]
        Python --> Py39["3.9: ~2021 deps"]
        Python --> Py310["3.10: ~2022 deps"]
        Python --> Py311["3.11: ~2023 deps"]
        Python --> Py312["3.12: current deps"]
        Python --> Py313["3.13: current deps"]
    end
    
    subgraph "Key Dependencies"
        direction TB
        Pandas["pandas"]
        NumPy["numpy"]
        SciPy["scipy"]
        CVXPY["cvxpy"]
        Matplotlib["matplotlib"]
        OSQP["osqp"]
        ECOS["ecos"]
        SCS["scs"]
    end
    
    Py38 --- KeyDeps38["Oldest Supported Deps"]
    Py39 --- KeyDeps39["~2021 Deps"]
    Py310 --- KeyDeps310["~2022 Deps"]
    Py311 --- KeyDeps311["~2023 Deps"]
    Py312 --- KeyDeps312["Current Deps"]
    Py313 --- KeyDeps313["Current Deps"]
    
    KeyDeps38 --> Pandas
    KeyDeps38 --> NumPy
    KeyDeps38 --> CVXPY
    KeyDeps39 --> SciPy
    KeyDeps39 --> Matplotlib
    KeyDeps310 --> OSQP
    KeyDeps311 --> ECOS
    KeyDeps312 --> SCS
```

This approach ensures compatibility with a wide range of dependency versions and environments, while focusing testing resources on realistic combinations.

Sources: [.github/workflows/test.yml:135-162](), [pyproject.toml:14-37]()

## Documentation Testing

The testing framework also verifies documentation consistency through:

1. **Sphinx Documentation Build**: Ensures documentation builds correctly
2. **Docstring Validation**: Uses pylint to check docstring format and content
3. **API Documentation Checks**: Ensures public API is properly documented

This helps maintain documentation quality alongside code quality.

Sources: [pyproject.toml:66-88](), [docs/conf.py:1-221](), [.readthedocs.yaml:1-37]()

## Best Practices for Writing Tests

When adding new functionality to cvxportfolio, follow these test practices:

1. Write tests for all new features
2. Use the `CvxportfolioTest` base class for access to test fixtures
3. Keep tests deterministic (avoid random failures)
4. Ensure tests run in reasonable time
5. Minimize external dependencies in tests
6. For tests requiring data downloads, handle potential connection failures

Sources: [cvxportfolio/tests/test_result.py:47-269](), [cvxportfolio/tests/test_utils.py:28-100]()

## Common Testing Patterns

Several common testing patterns are used throughout the codebase:

1. **Object initialization tests**: Ensure objects can be created with various parameters
2. **Edge case handling**: Test behavior with extreme or invalid inputs
3. **Integration tests**: Verify interaction between components
4. **Comparison with known results**: Validate outputs against known correct results
5. **Exception testing**: Verify appropriate exceptions are raised for invalid inputs

These patterns help ensure the library behaves as expected in a variety of scenarios.

Sources: [cvxportfolio/tests/test_result.py:50-172](), [cvxportfolio/tests/test_utils.py:31-95]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [AUTHORS](AUTHORS)
- [Makefile](Makefile)
- [README.rst](README.rst)
- [cvxportfolio/__init__.py](cvxportfolio/__init__.py)
- [docs/conf.py](docs/conf.py)
- [pyproject.toml](pyproject.toml)

</details>



This page documents the Continuous Integration and Continuous Deployment (CI/CD) pipeline for cvxportfolio. It covers the automated processes that verify code quality, run tests, and deploy releases to PyPI. For information about the testing framework itself, see [Testing Framework](#5.1).

## Overview

The cvxportfolio project employs a comprehensive CI/CD pipeline using GitHub Actions to ensure code quality, compatibility across multiple environments, and streamlined release processes. The pipeline automatically activates when code is pushed to the master branch or when pull requests targeting the master branch are opened.

### CI/CD Workflow Diagram

```mermaid
flowchart TD
    subgraph "Triggers"
        PUSH["Push to master"]
        PR["Pull Request to master"]
    end

    subgraph "Quality Assurance"
        LINT["Pylint"]
        PKG_TEST["Test Packaging"]
        COVERAGE["Coverage Reporting"]
        TESTS["Matrix Testing"]
    end

    subgraph "Deployment"
        PKG["Build Package"]
        UPLOAD["Upload Artifacts"]
        PYPI["Publish to PyPI"]
    end

    PUSH --> LINT
    PR --> LINT
    
    LINT --> PKG_TEST
    LINT --> COVERAGE
    LINT --> TESTS
    
    PKG_TEST --> PKG
    COVERAGE --> PKG
    TESTS --> PKG
    
    PKG --> UPLOAD
    UPLOAD --> PYPI
    
    TAG["Tag starting with v"] --> PYPI
```

Sources: [.github/workflows/test.yml:1-213]()

## Linting Process

The linting job ensures code quality by running pylint against the codebase. The project maintains strict code quality standards with a required minimum score of 9.75/10.

```mermaid
flowchart LR
    subgraph "Linting Process"
        CHECKOUT["Checkout Repository"]
        SETUP["Setup Python 3.11"]
        INSTALL["Install Pylint & Dependencies"]
        RUN["Run Pylint"]
    end
    
    CHECKOUT --> SETUP
    SETUP --> INSTALL
    INSTALL --> RUN
```

Key aspects of the linting configuration:
- Uses Python 3.11 (avoiding 3.12 due to pylint compatibility issues)
- Runs pylint on the main cvxportfolio package
- Enforces docstring style and parameter documentation
- Configured in pyproject.toml with specific rules and score thresholds

Sources: [.github/workflows/test.yml:15-34](), [pyproject.toml:64-91]()

## Testing Strategy

The project employs a comprehensive matrix testing strategy to ensure compatibility across different operating systems, Python versions, and dependency versions.

### Matrix Testing Configuration

```mermaid
flowchart TD
    subgraph "Operating Systems"
        UBUNTU["ubuntu-latest"]
        WINDOWS["windows-latest"]
        MACOS_AMD["macos-latest (amd64)"]
        MACOS_ARM["macos-13 (aarch64)"]
    end
    
    subgraph "Python Versions"
        PY38["Python 3.8"]
        PY39["Python 3.9"]
        PY310["Python 3.10"]
        PY311["Python 3.11"]
        PY312["Python 3.12"]
        PY313["Python 3.13"]
    end
    
    subgraph "Dependency Versions"
        DEP38["Python 3.8 deps"]
        DEP39["Python 3.9 deps (ca. 2021)"]
        DEP310["Python 3.10 deps (ca. 2022)"]
        DEP311["Python 3.11 deps (ca. 2023)"]
        DEP312["Python 3.12 deps (current)"]
        DEP313["Python 3.13 deps (current)"]
    end
    
    UBUNTU --> PY38
    UBUNTU --> PY39
    UBUNTU --> PY310
    UBUNTU --> PY311
    UBUNTU --> PY312
    UBUNTU --> PY313
    
    WINDOWS --> PY38
    WINDOWS --> PY39
    WINDOWS --> PY310
    WINDOWS --> PY311
    WINDOWS --> PY312
    WINDOWS --> PY313
    
    MACOS_AMD --> PY310
    MACOS_AMD --> PY311
    MACOS_AMD --> PY312
    MACOS_AMD --> PY313
    
    MACOS_ARM --> PY38
    MACOS_ARM --> PY39
    MACOS_ARM --> PY310
    MACOS_ARM --> PY311
    MACOS_ARM --> PY312
    MACOS_ARM --> PY313
    
    PY38 --> DEP38
    PY39 --> DEP39
    PY310 --> DEP310
    PY311 --> DEP311
    PY312 --> DEP312
    PY313 --> DEP313
```

The matrix configuration includes:
- 4 operating systems (Ubuntu, Windows, macOS AMD64, macOS ARM64)
- 6 Python versions (3.8 through 3.13)
- Different dependency versions for backward compatibility testing
- Strategic exclusions (e.g., Python 3.8 and 3.9 on macOS ARM64)

Sources: [.github/workflows/test.yml:109-170](), [pyproject.toml:13-37]()

## Package Testing

Before releasing a new version, the pipeline tests the actual built package to ensure it works correctly when installed from PyPI:

1. Builds a wheel package
2. Installs the wheel on a fresh environment
3. Runs the tests that are shipped with the package
4. Verifies no unexpected files/folders are created during installation

This process ensures that the actual distributed package functions as expected in a clean environment.

Sources: [.github/workflows/test.yml:36-70]()

## Coverage Reporting

Code coverage is maintained at a high level (99% minimum for new code) using the coverage.py tool and is reported to Coveralls:

```mermaid
flowchart LR
    subgraph "Coverage Process"
        CHECKOUT["Checkout Repository"]
        SETUP["Setup Python 3.13"]
        INSTALL["Install in Development Mode"]
        RUN["Run Tests with Coverage"]
        REPORT["Generate Coverage Report"]
        UPLOAD["Upload to Coveralls"]
    end
    
    CHECKOUT --> SETUP
    SETUP --> INSTALL
    INSTALL --> RUN
    RUN --> REPORT
    REPORT --> UPLOAD
```

Important coverage settings:
- Required coverage minimum: 99% overall
- Reports are sent to Coveralls only for pushes to master (not PRs)
- Special considerations for tests that involve data downloads

Sources: [.github/workflows/test.yml:72-107](), [pyproject.toml:93-103]()

## Release Process

The release process is automated through the pipeline and triggered by version tags:

```mermaid
flowchart TD
    subgraph "Manual Actions"
        TAG["Create Version Tag"]
        PUSH["Push Tag"]
    end
    
    subgraph "Automated Release"
        DETECT["Detect Tag Starting with 'v'"]
        BUILD["Build Package"]
        ARTIFACT["Upload Build Artifacts"]
        PUBLISH["Publish to PyPI"]
    end
    
    TAG --> PUSH
    PUSH --> DETECT
    DETECT --> BUILD
    BUILD --> ARTIFACT
    ARTIFACT --> PUBLISH
```

The release workflow:
1. Developers create and push a tag starting with 'v' (e.g., v1.2.3)
2. The pipeline detects the tag and builds source and wheel distributions
3. Artifacts are uploaded and retained for 7 days
4. The package is automatically published to PyPI

The repository uses setuptools-scm for automatic version management based on git tags.

Sources: [.github/workflows/test.yml:172-214](), [pyproject.toml:1-63](), [Makefile:70-83]()

## Local Development Integration

Developers can run the same checks locally that are performed in the CI pipeline:

| Makefile Command | Purpose | CI/CD Equivalent |
|-----------------|---------|------------------|
| `make lint` | Run pylint | pylint job |
| `make test` | Run tests with coverage | test job |
| `make release` | Tag new release and trigger CI deployment | package job |
| `make publish` | Publish to PyPI (if using token locally) | PyPI publish step |

The Makefile can be used to set up git hooks that automatically run linting before commits and tests before pushing, matching the CI pipeline's checks:

```bash
echo "make lint" > .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
echo "make test" > .git/hooks/pre-push
chmod +x .git/hooks/pre-push
```

Sources: [Makefile:1-92](), [README.rst:254-258]()

## Documentation Deployment

The documentation is automatically built and deployed to Read the Docs when changes are pushed to the repository:

```mermaid
flowchart LR
    subgraph "Documentation CI/CD"
        PUSH["Push to Repository"]
        RTD["Read the Docs Webhook"]
        BUILD["Build Documentation"]
        DEPLOY["Deploy to readthedocs.io"]
    end
    
    PUSH --> RTD
    RTD --> BUILD
    BUILD --> DEPLOY
```

The documentation build process:
1. Uses Python 3.11 on Ubuntu 22.04
2. Configuration defined in .readthedocs.yaml
3. Installs the package with docs extras
4. Builds documentation using Sphinx
5. Deploys to cvxportfolio.com and readthedocs.io

Sources: [.readthedocs.yaml:1-37](), [docs/conf.py:1-222]()

## Conclusion

The CI/CD pipeline ensures that cvxportfolio maintains high standards of code quality, test coverage, and compatibility across multiple environments. It automates testing and deployment tasks to streamline the development process and provides a robust foundation for ongoing development.

---

# Page: Roadmap & Future Development

# Roadmap & Future Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TODOs_ROADMAP.rst](TODOs_ROADMAP.rst)
- [examples/etfs.py](examples/etfs.py)
- [examples/market_neutral.py](examples/market_neutral.py)
- [examples/market_neutral_nocosts.py](examples/market_neutral_nocosts.py)
- [examples/risk_models.py](examples/risk_models.py)
- [examples/strategies/sp500_targetvol_daily.py](examples/strategies/sp500_targetvol_daily.py)

</details>



This page documents the planned features, improvements, and changes for the cvxportfolio library. It serves as a reference for developers and users to understand the project's direction and upcoming changes. For information about contributing to the project, see [Development & Contributing](#5).

## Semantic Versioning & Public API

Cvxportfolio follows the [semantic versioning](https://semver.org) specification for changes in its public API. Understanding what constitutes the public API is important for tracking breaking changes:

- Public methods (without a leading underscore `_`)
- Methods and objects clearly documented and/or used in examples

Internal methods that communicate between Cvxportfolio objects without a leading underscore are considered public if they are exposed through documentation or used in examples.

## Module Roadmap Overview

**Planned Roadmap Visualization**

```mermaid
flowchart TD
    subgraph "Current Version"
        CV["cvxportfolio 1.x"]
    end
    
    subgraph "Near-term Improvements"
        NI1["Cache System Refactoring"]
        NI2["Forecast Module Enhancements"]
        NI3["Data Module Refinements"]
        NI4["Simulator Interface Improvements"]
        NI5["Cost Models Rationalization"]
    end
    
    subgraph "Medium-term Goals"
        MT1["Risk Models Expansion"]
        MT2["Hyperparameter Optimization Improvements"]
        MT3["New Constraints Implementation"]
        MT4["Policy Interface Enhancements"]
        MT5["Results Reporting Improvements"]
    end
    
    subgraph "Long-term Vision"
        LT1["Machine Learning Integration"]
        LT2["Examples as Installable Package"]
        LT3["Memory Safety Improvements"]
        LT4["Pylint Checkers for Code Complexity"]
    end
    
    CV --> NI1
    CV --> NI2
    CV --> NI3
    CV --> NI4
    CV --> NI5
    
    NI1 --> MT1
    NI2 --> MT2
    NI3 --> MT3
    NI4 --> MT4
    NI5 --> MT5
    
    MT1 --> LT1
    MT2 --> LT1
    MT3 --> LT2
    MT4 --> LT3
    MT5 --> LT4
```

Sources: [TODOs_ROADMAP.rst:1-232]()

## Cache and Forecasting Improvements

### Cache System Refactoring

The current cache system in cvxportfolio has several planned improvements:

- `cvxportfolio.cache` is not considered part of the public API and will be redesigned, possibly dropped
- The system will use `_loader_*` and `_storer_*` from `cvxportfolio.data` instead
- Cache I/O logic will be managed by forecasters rather than simulators
- Implementation will leverage `initialize_estimator` method

```mermaid
flowchart TD
    subgraph "Current Cache System"
        CC["cvxportfolio.cache"]
        DC["DataClass.__hash__"]
    end
    
    subgraph "Planned Cache System"
        LD["_loader_*/_storer_* from data module"]
        FC["Forecaster-managed caching"]
        IE["initialize_estimator"]
        FE["finalize_estimator"]
    end
    
    CC --> LD
    DC --> FC
    FC --> IE
    FC --> FE
```

Sources: [TODOs_ROADMAP.rst:20-25](), [TODOs_ROADMAP.rst:29-35]()

### Forecasting Module Enhancements

The forecasting module has several completed and planned improvements:

- ✅ Generalized mean estimator
- ✅ Code reuse for various past metrics (returns, returns^2, volumes)
- ✅ Rolling window option in `pd.Timedelta`
- ✅ Exponential moving average with half-life in `pd.Timedelta`
- ✅ Same enhancements for covariance estimators
- ❌ Drop decorator approach
- ❌ Drop dataclass (PR #133)
- ❌ Improve cache logic to be more exposable to third parties

The goal is to make the forecasting module clear and accessible for third-party ML models to use, at least for caching purposes.

Sources: [TODOs_ROADMAP.rst:26-41]()

## Data and Estimator Improvements

### Data Module Developments

The data module has several completed and planned enhancements:

- ✅ Handle user-defined, time-varying investable universes in both `UserProvidedMarketData` and `DownloadedMarketData`
- ✅ Improve `YahooFinance` data cleaning
- ✅ Factor `data.py` into a `data/` submodule
- ❌ Consider factoring cleaning methods for use by `UserProvidedMarketData`

```mermaid
flowchart TD
    subgraph "Data Module Components"
        MD["MarketData"]
        MD --> UPMD["UserProvidedMarketData"]
        MD --> DMD["DownloadedMarketData"]
        DMD --> YF["YahooFinance"]
        DMD --> FRED["Fred"]
    end
    
    subgraph "Planned Improvements"
        TIU["Time-varying investable universes"]
        DC["Data cleaning improvements"]
        FM["Factoring into submodule"]
        SC["Shared cleaning methods"]
    end
    
    TIU --> UPMD
    TIU --> DMD
    DC --> YF
    FM --> MD
    SC --> UPMD
```

Sources: [TODOs_ROADMAP.rst:61-82]()

### Estimator Refactoring

The estimator module has several planned changes:

- Refactor `DataEstimator` to reduce complexity of methods
- `Estimator` could define base logic for on-disk caching
- `initialize_estimator` could get optional market data partial signature for caching
- ✅ Implement `finalize_estimator` method for storing data
- Leverage `finalize_estimator` in `CvxpyExpressionEstimator` to delete cvxpy parameters
- Set internal variables to None as necessary to improve memory management

Sources: [TODOs_ROADMAP.rst:42-60]()

## Simulator and Results Improvements

### Simulator Refinements

The simulator module has several planned improvements:

- Make `BackTestResult` interface methods with `MarketSimulator` public
- Move caching logic out to forecasters
- Ensure methods aren't specific to Cvxpy policies
- Clarify subclassing points for changing simulation logic
- Simplify backtest logic flow
- Remove all `copy.deepcopy` usage to improve performance

```mermaid
flowchart TD
    subgraph "Simulator Components"
        MS["MarketSimulator"]
        BT["backtest"]
        BTM["backtest_many"]
        OHP["optimize_hyperparameters"]
        BR["BackTestResult"]
    end
    
    subgraph "Planned Improvements"
        PI1["Public BackTestResult interface"]
        PI2["Move caching to forecasters"]
        PI3["Policy-agnostic methods"]
        PI4["Clearer subclassing points"]
        PI5["Simplified backtest flow"]
        PI6["Remove copy.deepcopy"]
    end
    
    MS --> BT
    BT --> BTM
    BTM --> OHP
    BT --> BR
    
    PI1 -.-> BR
    PI2 -.-> MS
    PI3 -.-> MS
    PI4 -.-> MS
    PI5 -.-> BT
    PI5 -.-> BTM
    PI6 -.-> MS
```

Sources: [TODOs_ROADMAP.rst:84-99]()

### Results and Analysis

The results module has several completed and planned enhancements:

- Add a `bankruptcy` property with appropriate handling in statistics
- ✅ Capture logs from the back-test and add a `logs` property
- ✅ Make log level changeable by a module constant
- ✅ Improve logs throughout to be more informative

Sources: [TODOs_ROADMAP.rst:186-199]()

## Policy and Cost Model Improvements

### Policy Enhancements

Several improvements are planned for policies:

- Add an `AllIn` policy that allocates all to a single name (similar to `AllCash`)
- Improve behavior for infeasibility/unboundedness/solver error in optimization policies
- ✅ Improve `__repr__` method for policies, especially with symbolic hyperparameters
- Leverage `finalize_estimator` to delete cvxpy problem object for better memory management
- Rationalize usage of various validation methods like `is_dcp`, `is_convex`, etc.

The optimization policy improvements will help handle edge cases and provide better error reporting to users.

```mermaid
flowchart TD
    subgraph "Policy Types"
        POL["Policy"]
        POL --> SPO["SinglePeriodOptimization"]
        POL --> MPO["MultiPeriodOptimization"]
        POL --> SP["Simple Policies"]
        SP --> HOLD["Hold"]
        SP --> UNIF["Uniform"]
        SP --> AC["AllCash"]
        SP --> MB["MarketBenchmark"]
    end
    
    subgraph "Planned Improvements"
        PI1["Add AllIn policy"]
        PI2["Infeasibility handling"]
        PI3["Improved __repr__"]
        PI4["Memory management"]
        PI5["Validation rationalization"]
    end
    
    PI1 -.-> SP
    PI2 -.-> SPO
    PI2 -.-> MPO
    PI3 -.-> POL
    PI4 -.-> SPO
    PI4 -.-> MPO
    PI5 -.-> SPO
    PI5 -.-> MPO
```

Sources: [TODOs_ROADMAP.rst:128-153]()

### Cost Models Rationalization

Cost models have several planned improvements:

- Remove `CombinedCost` in favor of `SumCosts` and `MulCosts` with better magic method logic
- Implement recursive resolution using Python's arithmetic operators
- Simplify expression of cost combinations (e.g., `cvx.FullCovariance() / 2.`)
- Rethink convexity check logic in combined costs

Sources: [TODOs_ROADMAP.rst:155-164]()

## Constraints and Risk Models

### Constraint Additions

Several missing constraints from the original paper need to be implemented:

- Limits relative to asset capitalization
- No-hold constraint
- Stress constraints
- Liquidation loss constraint
- Concentration limit
- Limits relative to trading volume
- No buy/sell/trade constraints
- ✅ Make `MarketNeutral` accept arbitrary benchmark (policy object)

```mermaid
flowchart TD
    subgraph "Current Constraints"
        CON["Constraints"]
        CON --> LO["LongOnly"]
        CON --> LL["LeverageLimit"]
        CON --> MN["MarketNeutral"]
        CON --> DN["DollarNeutral"]
        CON --> MW["MaxWeights"]
        CON --> MI["MinWeights"]
    end
    
    subgraph "Planned Constraints"
        PC1["Asset capitalization limits"]
        PC2["No-hold constraint"]
        PC3["Stress constraints"]
        PC4["Liquidation loss constraint"]
        PC5["Concentration limit"]
        PC6["Trading volume limits"]
        PC7["No buy/sell/trade"]
    end
    
    CON --> PC1
    CON --> PC2
    CON --> PC3
    CON --> PC4
    CON --> PC5
    CON --> PC6
    CON --> PC7
```

Sources: [TODOs_ROADMAP.rst:166-185]()

### Risk Models

Risk models have limited planned enhancements:

- Consider adding user-specified benchmark (policy) object that supersedes the one defined by the S/MPO policy

This enhancement would provide more flexibility in risk model configuration, as seen in examples like [examples/risk_models.py:114-131]() where various risk models are tested.

Sources: [TODOs_ROADMAP.rst:101-106]()

## Hyperparameter Optimization and Exceptions

### Hyperparameter Optimization Improvements

The hyperparameter optimization module has several planned enhancements:

- Clean up interface with `MarketSimulator` (currently calls private methods)
- Add risk/fine default `GammaTrade`, `GammaRisk` modeled after original examples
- ✅ Add `Constant` internal object throughout the library
- Distinguish integer and positive hyperparameters
- Consider changing the increment/decrement model to a "neighbors" approach
- Rationalize magic methods for hyperparameters

```mermaid
flowchart TD
    subgraph "Hyperparameter Components"
        HP["Hyperparameter"]
        HP --> RHP["RangeHyperParameter"]
        HP --> Gamma["Gamma"]
        RHP --> GT["GammaTrade"]
        RHP --> GR["GammaRisk"]
        OHP["optimize_hyperparameters"]
    end
    
    subgraph "Planned Improvements"
        PI1["Clean MarketSimulator interface"]
        PI2["Add default GammaTrade/GammaRisk"]
        PI3["Constant internal object"]
        PI4["Integer/positive hyperparameters"]
        PI5["Neighbors-based model"]
        PI6["Rationalize magic methods"]
    end
    
    PI1 -.-> OHP
    PI2 -.-> GT
    PI2 -.-> GR
    PI3 -.-> HP
    PI4 -.-> HP
    PI5 -.-> RHP
    PI6 -.-> HP
```

Examples of hyperparameter use can be seen in files like [examples/risk_models.py:76-110]() and [examples/market_neutral.py:78-83]().

Sources: [TODOs_ROADMAP.rst:107-126]()

### Exception Handling

Improvements to exception handling are planned:

- ✅ Review exceptions to determine if they should derive from built-in types
- For example, `cvxportfolio.DataError` could derive from `ValueError`

Sources: [TODOs_ROADMAP.rst:200-206]()

## Development, Testing and Documentation

### Development & Testing

Several improvements are planned for development and testing:

- Add extra pylint checkers for code complexity
- Consider removing downloaded data from `test_simulator.py` to reduce internet dependency

Sources: [TODOs_ROADMAP.rst:208-213]()

### Documentation & Examples

Several documentation improvements are planned:

- ✅ Create manual (PR #124)
- ✅ Create quickstart, probably merged into manual (PR #124)
- Add plots and words to more examples
- Finish restoring examples from paper
- Consider making examples a package that can be pip installed
- Clarify that many examples need to be run with `python -m examples...`

Examples of current and planned example implementations can be seen in files like [examples/market_neutral_nocosts.py](), [examples/etfs.py](), and [examples/strategies/sp500_targetvol_daily.py]().

Sources: [TODOs_ROADMAP.rst:215-231]()

## Feature Implementation Roadmap

The following table summarizes key features and their implementation status:

| Feature | Status | Target Version | Notes |
|---------|--------|----------------|-------|
| Generalized Mean Estimator | ✅ Completed | 1.2.0 | PR #126 |
| Rolling Window Option | ✅ Completed | 1.2.0 | PR #126 |
| Exponential Moving Average | ✅ Completed | 1.2.0 | PR #126 |
| Covariance Estimator Enhancements | ✅ Completed | 1.2.0 | PR #126 |
| Time-varying Investable Universes | ✅ Completed | - | PR #137 |
| YahooFinance Data Cleaning | ✅ Completed | - | PR #127 |
| Factoring data.py into Submodule | ✅ Completed | - | PR #127 |
| finalize_estimator Method | ✅ Completed | - | - |
| Bankruptcy Property | ❌ Planned | 1.1.1 | For BacktestResult |
| improved __repr__ for Policies | ✅ Completed | 1.1.0 | - |
| Log Capture | ✅ Completed | - | - |
| AllIn Policy | ❌ Planned | - | Like AllCash but for single asset |
| Drop Forecaster Decorator | ❌ Planned | - | PR #133 |
| Missing Constraints from Paper | ❌ Planned | - | - |
| Example as Installable Package | ❌ Planned | - | - |
| Manual & Quickstart | ✅ Completed | - | PR #124 |

Sources: [TODOs_ROADMAP.rst:1-232]()

## Mapping to Code Entities

The following diagram maps natural language roadmap concepts to their associated code entities:

```mermaid
flowchart TD
    subgraph "Natural Language Concepts"
        NL1["Cache Improvements"]
        NL2["Forecasting Enhancements"]
        NL3["Data Handling"]
        NL4["Simulation"]
        NL5["Risk Management"]
        NL6["Cost Modeling"]
        NL7["Portfolio Constraints"]
        NL8["Hyperparameter Tuning"]
    end
    
    subgraph "Code Entities"
        CE1["cvxportfolio.cache"]
        CE2["cvxportfolio.forecast"]
        CE3["cvxportfolio.data"]
        CE4["cvxportfolio.simulator.MarketSimulator"]
        CE5["cvxportfolio.risks"]
        CE6["cvxportfolio.costs.CombinedCost"]
        CE7["cvxportfolio.constraints"]
        CE8["cvxportfolio.hyperparameters"]
    end
    
    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4
    NL5 --> CE5
    NL6 --> CE6
    NL7 --> CE7
    NL8 --> CE8
```

This mapping illustrates how the roadmap's natural language concepts correspond to specific code entities within the cvxportfolio codebase, helping developers understand where changes will occur.

## Implementation Strategy Examples

The following diagram illustrates how some of the roadmap features are being implemented in examples:

```mermaid
flowchart TD
    subgraph "Feature Implementation"
        FI1["Risk Models"]
        FI2["Market Neutral Strategies"]
        FI3["Hyperparameter Optimization"]
        FI4["Multi-Asset ETF Strategies"]
        FI5["Target Volatility Approaches"]
    end
    
    subgraph "Example Code Implementations"
        EI1["examples/risk_models.py"]
        EI2["examples/market_neutral.py"]
        EI3["examples/market_neutral_nocosts.py"]
        EI4["examples/etfs.py"]
        EI5["examples/strategies/sp500_targetvol_daily.py"]
    end
    
    FI1 --> EI1
    FI2 --> EI2
    FI2 --> EI3
    FI3 --> EI1
    FI3 --> EI2
    FI4 --> EI4
    FI5 --> EI5
```

These examples demonstrate how the roadmap features are being tested and implemented in practical portfolio strategies, providing users with concrete implementations to learn from.

Sources: [examples/risk_models.py](), [examples/market_neutral.py](), [examples/market_neutral_nocosts.py](), [examples/etfs.py](), [examples/strategies/sp500_targetvol_daily.py]()