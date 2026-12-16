<!-- source: DeepWiki mcp.deepwiki.com · repo quantopian/empyrical · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [empyrical/__init__.py](empyrical/__init__.py)
- [setup.py](setup.py)

</details>



Empyrical is a Python library that provides common financial risk and performance metrics used in quantitative finance. Developed by Quantopian Inc., the library offers a comprehensive suite of functions for calculating investment returns, measuring risk, evaluating performance, and conducting factor analysis.

## Purpose and Scope

This document provides an overview of the empyrical library, including its architecture, core functionality, and integration patterns. Empyrical focuses specifically on statistical calculations for financial analysis, allowing users to evaluate investment strategies with standard industry metrics.

For detailed information about specific categories of functions, see:
- [Core Statistical Functions](#2)
- [Utility Functions](#3)
- [Performance Attribution](#4)

Sources: [setup.py:20-23](), [README.md:5-7]()

## Architecture Overview

Empyrical is organized into several core modules, each with distinct responsibilities:

```mermaid
graph TD
    subgraph "Main Package Structure"
        A["empyrical/__init__.py"] --> B["empyrical/stats.py"]
        A --> C["empyrical/utils.py"]
        A --> D["empyrical/perf_attrib.py"]
        A --> E["empyrical/periods.py"]
    end
    
    B --> |"exports"| F["Statistical Functions"]
    E --> |"exports"| G["Time Period Constants"]
    D --> |"exports"| H["Performance Attribution"]
    C --> |"provides"| I["Utility Functions"]
```

The library's architecture follows a modular design:

- **stats.py**: Core module containing the majority of financial metrics functions
- **periods.py**: Defines time period constants (DAILY, WEEKLY, MONTHLY, etc.)
- **perf_attrib.py**: Contains functions for performance attribution analysis
- **utils.py**: Provides utility functions (note: some data reading utilities are deprecated)

Sources: [empyrical/__init__.py:21-84](), [setup.py:87-88]()

## Core Functionality

Empyrical provides the following categories of financial metrics:

| Category | Description | Key Functions |
|----------|-------------|---------------|
| Return Calculations | Functions for calculating and transforming investment returns | `simple_returns`, `cum_returns`, `annual_return`, `cagr` |
| Risk Metrics | Measurements of investment risk | `annual_volatility`, `max_drawdown`, `downside_risk`, `value_at_risk` |
| Performance Ratios | Risk-adjusted performance metrics | `sharpe_ratio`, `sortino_ratio`, `calmar_ratio`, `omega_ratio` |
| Factor Analysis | Metrics for evaluating against benchmarks | `alpha`, `beta`, `alpha_beta` |
| Capture Ratios | Performance analysis in up/down markets | `capture`, `up_capture`, `down_capture`, `up_down_capture` |
| Rolling Metrics | Moving window calculations | `roll_max_drawdown`, `roll_sharpe_ratio`, `roll_beta` |
| Performance Attribution | Breaking down returns by factors | `perf_attrib`, `compute_exposures` |

Sources: [empyrical/__init__.py:21-70](), [empyrical/__init__.py:81-84](), [README.md:24-64]()

## Data Flow Architecture

The library processes financial data through a consistent flow pattern:

```mermaid
flowchart TD
    A["Input Data"] --> B["Price Series"]
    A --> C["Returns Series"]
    
    B --> |"simple_returns()"| C
    
    C --> D["Statistical Functions"]
    
    D --> E["Single-Period Metrics"]
    D --> F["Rolling Metrics"]
    
    subgraph "Performance Attribution Flow"
        G["Portfolio Returns"] --> J["Performance Attribution"]
        H["Factor Returns"] --> J
        I["Factor Loadings"] --> J
        J --> K["Performance Breakdown"]
    end
```

Key aspects of data flow:
- Accepts either price series or returns series as input
- Converts prices to returns when needed using `simple_returns`
- Processes returns through various statistical functions
- Returns metrics as NumPy arrays or pandas objects (matching input type)

Sources: [README.md:24-64]()

## Supported Data Types

Empyrical is designed to work with different numerical data structures:

```mermaid
graph TD
    subgraph "Input Data Types"
        A["NumPy Arrays"] --> C["Empyrical Functions"]
        B["pandas Series/DataFrames"] --> C
    end
    
    C --> D["Matching Output Types"]
    D --> E["NumPy Arrays"]
    D --> F["pandas Series/DataFrames"]
```

The library intelligently handles both NumPy arrays and pandas objects, returning results in the same format as the inputs. This makes the library flexible for integration with different data analysis workflows.

Sources: [README.md:52-64]()

## Dependencies

Empyrical relies on the following core Python libraries:

- **NumPy** (≥1.9.2): For numerical computations
- **pandas** (≥0.16.1): For data manipulation and time series functionality
- **SciPy** (≥0.15.1): For advanced statistical functions
- **Six**: For Python 2/3 compatibility
- **pandas-datareader** (≥0.2): For data retrieval (note: some functionality is deprecated)

Sources: [setup.py:59-64]()

## Basic Usage Examples

Empyrical can be used for both simple calculations and rolling window analysis:

**Simple Statistics:**
```python
import numpy as np
from empyrical import max_drawdown, alpha_beta

returns = np.array([.01, .02, .03, -.4, -.06, -.02])
benchmark_returns = np.array([.02, .02, .03, -.35, -.05, -.01])

# Calculate the max drawdown
max_drawdown(returns)

# Calculate alpha and beta
alpha, beta = alpha_beta(returns, benchmark_returns)
```

**Rolling Metrics:**
```python
import numpy as np
from empyrical import roll_max_drawdown

returns = np.array([.01, .02, .03, -.4, -.06, -.02])

# Calculate the rolling max drawdown
roll_max_drawdown(returns, window=3)
```

**With pandas:**
```python
import pandas as pd
from empyrical import roll_up_capture, capture

returns = pd.Series([.01, .02, .03, -.4, -.06, -.02])

# Calculate a capture ratio
capture(returns)

# Calculate capture for up markets on a rolling 60 day basis
roll_up_capture(returns, window=60)
```

Sources: [README.md:24-64]()

## Installation

Empyrical can be installed via pip:

```
pip install empyrical
```

For development installations, additional requirements can be installed using:

```
pip install empyrical[dev]
```

Sources: [README.md:17-20](), [setup.py:67-73]()

---

