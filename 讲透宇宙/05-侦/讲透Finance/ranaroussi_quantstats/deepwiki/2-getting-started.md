<!-- source: DeepWiki mcp.deepwiki.com · repo ranaroussi/quantstats · page 2 Getting Started · fetched 2026-11-12 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [quantstats/__init__.py](quantstats/__init__.py)
- [requirements.txt](requirements.txt)

</details>



This page guides you through installation, basic setup, and first steps with QuantStats. For detailed installation instructions, see [Installation](#2.1). For more comprehensive examples, see [Quick Start Examples](#2.2).

## Prerequisites and Installation

QuantStats requires Python 3.10 or higher and works on all major operating systems (Windows, macOS, Linux). The library depends on modern versions of pandas (≥2.0.0), numpy (≥1.24.0), and other scientific Python packages.

### Quick Installation

Install QuantStats using pip:

```bash
pip install quantstats
```

This installs QuantStats and all required dependencies. For detailed installation instructions, dependency information, and troubleshooting, see [Installation](#2.1).

**Required Dependencies:**

| Package | Minimum Version | Purpose |
|---------|----------------|---------|
| pandas | 2.0.0 | Data structures and time series operations |
| numpy | 1.24.0 | Numerical computations |
| scipy | 1.11.0 | Statistical functions |
| matplotlib | 3.7.0 | Plotting backend |
| seaborn | 0.13.0 | Statistical visualizations |
| tabulate | 0.9.0 | Console table formatting |
| yfinance | 0.2.40 | Market data downloads |

Sources: [requirements.txt:1-11]()

## First Steps: Verifying Installation

After installation, verify QuantStats is working by importing it and checking the version:

```python
import quantstats as qs

# Display version
print(qs.__version__)

# Verify main modules are accessible
print("Available modules:", qs.__all__)
# Output: ['stats', 'plots', 'reports', 'utils', 'extend_pandas']
```

The library exposes four main modules (`stats`, `plots`, `reports`, `utils`) plus the `extend_pandas()` function.

Sources: [quantstats/__init__.py:20-27]()

## Understanding QuantStats Modules

**Module Structure and Code Entities**

```mermaid
graph TB
    User["User Code"] --> Import["import quantstats as qs"]
    
    Import --> Stats["qs.stats<br/>50+ performance metrics"]
    Import --> Plots["qs.plots<br/>visualization functions"]
    Import --> Reports["qs.reports<br/>HTML/console tearsheets"]
    Import --> Utils["qs.utils<br/>data preparation"]
    Import --> ExtendPandas["qs.extend_pandas()<br/>add methods to pandas"]
    
    subgraph "stats module functions"
        Stats --> StatsMetrics["sharpe(), cagr(),<br/>max_drawdown(), volatility(),<br/>sortino(), calmar(), ..."]
    end
    
    subgraph "plots module functions"
        Plots --> PlotsFuncs["snapshot(), returns(),<br/>drawdown(), histogram(),<br/>monthly_heatmap(), ..."]
    end
    
    subgraph "reports module functions"
        Reports --> ReportsFuncs["html(), full(), basic(),<br/>metrics()"]
    end
    
    subgraph "utils module functions"
        Utils --> UtilsFuncs["to_returns(), to_prices(),<br/>download_returns(),<br/>aggregate_returns(), ..."]
    end
    
    ExtendPandas --> PandasExt["df.sharpe()<br/>df.cagr()<br/>df.plot_returns()<br/>df.max_drawdown()<br/>..."]
    
    style Stats fill:#ffe1e1
    style Plots fill:#e1ffe1
    style Reports fill:#e1f5ff
    style Utils fill:#fff4e1
```

**Module Descriptions:**

| Module | Primary Functions | Purpose |
|--------|-------------------|---------|
| `qs.stats` | `sharpe()`, `cagr()`, `max_drawdown()`, `volatility()`, `sortino()`, `calmar()`, `omega()`, `var()`, `cvar()`, `rolling_sharpe()`, `rolling_volatility()`, `greeks()`, `information_ratio()` | Calculate 50+ performance and risk metrics |
| `qs.plots` | `snapshot()`, `returns()`, `log_returns()`, `drawdown()`, `histogram()`, `yearly_returns()`, `monthly_heatmap()`, `rolling_beta()`, `montecarlo()` | Generate visualizations of returns, risk, and performance |
| `qs.reports` | `html()`, `full()`, `basic()`, `metrics()` | Generate comprehensive HTML tearsheets or console output |
| `qs.utils` | `to_returns()`, `to_prices()`, `download_returns()`, `aggregate_returns()`, `to_excess_returns()` | Prepare and transform data for analysis |

Sources: [quantstats/__init__.py:25-27](), [quantstats/__init__.py:33-158]()

## Basic Usage Pattern

**Typical QuantStats Workflow**

```mermaid
graph LR
    subgraph "1. Data Preparation"
        RawData["Raw Price Data<br/>or Returns"] --> UtilsPrep["qs.utils.to_returns()<br/>or download_returns()"]
    end
    
    subgraph "2. Analysis"
        UtilsPrep --> CleanReturns["Clean Returns<br/>pandas Series/DataFrame"]
        CleanReturns --> StatsCalc["qs.stats.sharpe()<br/>qs.stats.max_drawdown()<br/>etc."]
        CleanReturns --> PlotsGen["qs.plots.snapshot()<br/>qs.plots.returns()<br/>etc."]
    end
    
    subgraph "3. Reporting"
        CleanReturns --> ReportsGen["qs.reports.html()<br/>qs.reports.full()"]
        StatsCalc -.-> ReportsGen
        PlotsGen -.-> ReportsGen
    end
    
    ReportsGen --> Output["HTML file or<br/>Console output"]
```

The standard workflow involves three steps:

1. **Data Preparation**: Convert price data to returns using `qs.utils.to_returns()` or download data directly with `qs.utils.download_returns()`
2. **Analysis**: Calculate individual metrics with `qs.stats.*` functions or generate visualizations with `qs.plots.*` functions
3. **Reporting**: Generate comprehensive reports with `qs.reports.html()` or `qs.reports.full()`

Sources: [quantstats/__init__.py:25-27]()

## Simple Usage Example

Here is a minimal example demonstrating core QuantStats functionality:

```python
import quantstats as qs

# Download sample data (daily returns for SPY)
returns = qs.utils.download_returns('SPY', period='1y')

# Calculate individual metrics
print(f"Sharpe Ratio: {qs.stats.sharpe(returns):.2f}")
print(f"Max Drawdown: {qs.stats.max_drawdown(returns):.2%}")
print(f"CAGR: {qs.stats.cagr(returns):.2%}")

# Generate a basic performance report (console output)
qs.reports.basic(returns)

# Generate an HTML tearsheet (saved to file)
qs.reports.html(returns, output='report.html')
```

This example:
1. Downloads 1 year of SPY returns via `qs.utils.download_returns()`
2. Calculates individual metrics via `qs.stats.*` functions
3. Generates a console report via `qs.reports.basic()`
4. Generates an HTML tearsheet via `qs.reports.html()`

For more comprehensive examples including benchmark comparison, custom data sources, and advanced visualizations, see [Quick Start Examples](#2.2).

Sources: [quantstats/__init__.py:25-27]()

## Using the Pandas Extension

QuantStats can extend pandas DataFrame and Series objects to add analysis methods directly:

```python
import quantstats as qs

# Enable pandas extension
qs.extend_pandas()

# Now you can call QuantStats methods on pandas objects
import pandas as pd

returns = qs.utils.download_returns('AAPL', period='1y')

# Call QuantStats functions as DataFrame/Series methods
sharpe = returns.sharpe()
max_dd = returns.max_drawdown()
cagr = returns.cagr()

# Generate plots using pandas method syntax
returns.plot_returns()
returns.plot_histogram()
returns.plot_snapshot()
```

The `extend_pandas()` function adds 80+ methods from `qs.stats`, `qs.utils`, `qs.plots`, and `qs.reports` directly to pandas objects. This allows using methods like `df.sharpe()`, `df.cagr()`, `df.plot_returns()` instead of `qs.stats.sharpe(df)`, `qs.stats.cagr(df)`, `qs.plots.returns(df)`.

**Extended Methods by Category:**

| Category | Example Methods | Count |
|----------|----------------|-------|
| Return Metrics | `compsum()`, `cagr()`, `expected_return()`, `best()`, `worst()` | 15+ |
| Risk Metrics | `volatility()`, `max_drawdown()`, `var()`, `cvar()`, `ulcer_index()` | 12+ |
| Risk-Adjusted Ratios | `sharpe()`, `sortino()`, `calmar()`, `omega()`, `probabilistic_sharpe_ratio()` | 10+ |
| Rolling Calculations | `rolling_sharpe()`, `rolling_sortino()`, `rolling_volatility()` | 5+ |
| Benchmark Analysis | `greeks()`, `r_squared()`, `information_ratio()`, `treynor_ratio()` | 5+ |
| Transformations | `to_returns()`, `to_prices()`, `to_log_returns()`, `aggregate_returns()` | 8+ |
| Plotting | `plot_snapshot()`, `plot_returns()`, `plot_drawdown()`, `plot_histogram()` | 15+ |
| Monte Carlo | `montecarlo()`, `montecarlo_sharpe()`, `montecarlo_drawdown()` | 4+ |

Sources: [quantstats/__init__.py:33-158]()

## QuantStats Component Integration

The following diagram illustrates how the installation components relate to the main functional modules within QuantStats:

```mermaid
graph TD
    Setup["setup.py<br>Package Configuration"] --> Install["Package Installation"]
    Requirements["requirements.txt<br>Dependencies"] --> Install
    
    Install --> QS["quantstats<br>Main Package"]
    
    QS --> Stats["stats.py<br>Performance Metrics"]
    QS --> Reports["reports.py<br>Report Generation"]
    QS --> Utils["utils.py<br>Data Preparation"]
    QS --> Plots["plots.py<br>Visualization"]
    
    Plots --> PlotCore["_plotting Module<br>Plotting Implementation"]
    
    subgraph "External Dependencies"
        Pandas["pandas"] --> QS
        NumPy["numpy"] --> QS
        Seaborn["seaborn"] --> PlotCore
        Matplotlib["matplotlib"] --> PlotCore
        SciPy["scipy"] --> Stats
        YFinance["yfinance"] --> Demos["Example Data"]
    end
```

Sources: [setup.py:1-85](), [requirements.txt:1-8](), [meta.yaml:1-64]()

## Troubleshooting

### Common Installation Issues

1. **Dependency Conflicts**: If you encounter dependency conflicts, consider using a virtual environment:
   ```
   python -m venv quantstats-env
   source quantstats-env/bin/activate  # On Windows: quantstats-env\Scripts\activate
   pip install QuantStats
   ```

2. **Matplotlib Backend Errors**: On some systems, matplotlib may have issues with the default backend:
   ```python
   import matplotlib
   matplotlib.use('Agg')  # Use non-interactive backend
   import quantstats as qs
   ```

3. **Version Incompatibilities**: If you experience issues with newer versions of dependencies, you can install specific versions:
   ```
   pip install pandas==1.1.5 numpy==1.19.5 seaborn==0.11.2 matplotlib==3.3.4
   pip install QuantStats
   ```

### Checking Installed Versions

To check the versions of installed packages:

```python
import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib as mpl
import scipy as sp
import quantstats as qs

print(f"pandas: {pd.__version__}")
print(f"numpy: {np.__version__}")
print(f"seaborn: {sns.__version__}")
print(f"matplotlib: {mpl.__version__}")
print(f"scipy: {sp.__version__}")
print(f"quantstats: {qs.__version__}")
```

This information is useful when reporting issues or ensuring compatibility with specific examples.

## Related Resources

For more information after installation:
- To understand the library architecture, see [Architecture](#2)
- For data preparation techniques, see [Data Preparation](#4)
- To learn about generating performance reports, see [Report Generation](#6)

---

