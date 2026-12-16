# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [alphalens/__init__.py](alphalens/__init__.py)
- [alphalens/examples/alphalens_tutorial_on_quantopian.ipynb](alphalens/examples/alphalens_tutorial_on_quantopian.ipynb)
- [setup.py](setup.py)
- [tox.ini](tox.ini)

</details>



This document provides a technical introduction to the alphalens library, its architecture, and key components. Alphalens is a Python library for analyzing and evaluating the performance of alpha factors (predictive signals) used in quantitative trading strategies. For installation instructions, see [Installation and Setup](#2).

## What is Alphalens?

Alphalens is a specialized Python library designed for performance analysis of predictive alpha factors in quantitative trading. It provides a systematic framework to evaluate whether a factor has genuine predictive power by analyzing its relationship with future returns.

The library was developed by Quantopian Inc. and integrates with other quantitative finance tools such as Zipline (backtesting) and Pyfolio (portfolio analysis) to form a comprehensive ecosystem for quantitative trading research.

Sources: [README.rst:10-14](), [setup.py:37-38]()

## Core Analysis Capabilities

Alphalens evaluates alpha factors through four primary types of analysis:

1. **Returns Analysis**: Examines how assets perform when sorted by factor values
2. **Information Coefficient Analysis**: Measures correlation between factor values and future returns
3. **Turnover Analysis**: Evaluates factor stability over time
4. **Grouped Analysis**: Analyzes factor performance within categories (e.g., sectors)

Sources: [README.rst:20-27]()

## System Architecture

Alphalens consists of four core modules that form a data processing pipeline:

```mermaid
graph TD
    A["Raw Factor Data"] --> B["utils.py"]
    C["Price Data"] --> B
    D["Optional Group Data"] --> B
    
    B -->|"get_clean_factor_and_forward_returns()"| E["Cleaned Factor Data"]
    
    E --> F["performance.py"]
    F -->|"Calculate Metrics"| G["Performance Metrics"]
    
    G --> H["plotting.py"]
    H -->|"Create Visualizations"| I["Performance Plots"]
    
    G --> J["tears.py"]
    I --> J
    J -->|"Generate Reports"| K["Factor Tear Sheets"]
```

Title: Alphalens Data Processing Pipeline

Sources: [alphalens/__init__.py:1-4](), [README.rst:37-45]()

## Core Components

### utils.py

The `utils` module handles data preparation and cleaning. Its primary function, `get_clean_factor_and_forward_returns()`, processes raw factor data and price series to calculate forward returns and categorize factors into quantiles. This module establishes the foundation for all subsequent analysis. For details, see [Data Preparation with utils.py](#3.1).

### performance.py

The `performance` module calculates metrics that quantify factor effectiveness, including:
- Information coefficients (correlation with future returns)
- Mean returns by quantile
- Factor returns (long-short portfolio returns)
- Alpha/beta characteristics
- Turnover statistics

For details, see [Performance Metrics Calculation](#3.2).

### plotting.py

The `plotting` module creates visualizations of performance metrics, including:
- Returns tables and charts
- Information coefficient plots
- Turnover analysis graphs
- Group comparison visualizations

For details, see [Visualization Functions](#3.3).

### tears.py

The `tears` module generates comprehensive tear sheets that combine multiple analyses into cohesive reports. It offers several specialized tear sheet types:
- `create_full_tear_sheet()`: Comprehensive analysis
- `create_returns_tear_sheet()`: Returns-focused analysis
- `create_information_tear_sheet()`: Information coefficient analysis
- `create_turnover_tear_sheet()`: Turnover analysis
- `create_event_study_tear_sheet()`: Event study analysis

For details, see [Tear Sheet Generation](#3.4).

```mermaid
classDiagram
    class utils {
        +get_clean_factor_and_forward_returns()
        +compute_forward_returns()
        +quantize_factor()
        +demean_forward_returns()
    }
    
    class performance {
        +factor_information_coefficient()
        +mean_return_by_quantile()
        +factor_returns()
        +factor_alpha_beta()
        +quantile_turnover()
    }
    
    class plotting {
        +plot_returns_table()
        +plot_quantile_returns()
        +plot_information_coefficient()
        +plot_turnover()
    }
    
    class tears {
        +create_full_tear_sheet()
        +create_returns_tear_sheet()
        +create_information_tear_sheet()
        +create_turnover_tear_sheet()
    }
    
    utils <-- performance : "Uses"
    performance <-- plotting : "Uses"
    performance <-- tears : "Uses"
    plotting <-- tears : "Uses"
```

Title: Alphalens Module Relationships and Key Functions

Sources: [alphalens/__init__.py:1-12]()

## Typical Workflow

The standard workflow for using alphalens follows these steps:

```mermaid
graph TD
    A["Create Alpha Factor"] --> B["Prepare Data"]
    B --> C["Clean Data with utils.py"]
    C --> D["Generate Tear Sheet with tears.py"]
    D --> E["Analyze Results"]
    E --> F["Refine Factor"] --> A
    
    subgraph "Key Analysis Types"
        D1["Returns Analysis"] --> D
        D2["Information Coefficient Analysis"] --> D
        D3["Turnover Analysis"] --> D
        D4["Grouped Analysis"] --> D
    end
```

Title: Alphalens Typical User Workflow

A basic implementation typically looks like:

```python
import alphalens

# Prepare data
factor_data = alphalens.utils.get_clean_factor_and_forward_returns(
    factor=my_alpha_factor,
    prices=asset_prices,
    quantiles=5,
    periods=(1, 5, 10),
    groupby=sector_codes,
    groupby_labels=sector_names
)

# Generate comprehensive tear sheet
alphalens.tears.create_full_tear_sheet(factor_data)
```

For more detailed usage examples, see [Basic Usage Workflow](#4.1).

Sources: [README.rst:31-45]()

## System Dependencies

Alphalens relies on several Python libraries:

| Library | Purpose |
|---------|---------|
| matplotlib | Visualization |
| numpy | Numerical computing |
| pandas | Data manipulation |
| scipy | Scientific computing |
| seaborn | Statistical visualization |
| statsmodels | Statistical models |
| empyrical | Financial analytics |

Sources: [setup.py:12-21](), [README.rst:75-82]()

## Integration with Other Tools

Alphalens integrates with other quantitative finance tools:

1. **Zipline**: Open-source backtesting library for trading algorithms
2. **Pyfolio**: Portfolio and risk analytics library

Together, these tools create a comprehensive ecosystem for quantitative trading research:
- Zipline for backtesting strategies
- Alphalens for evaluating alpha factors
- Pyfolio for analyzing portfolio performance and risk

Sources: [README.rst:12-14]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [alphalens/plotting.py](alphalens/plotting.py)
- [alphalens/tests/__init__.py](alphalens/tests/__init__.py)
- [alphalens/tests/matplotlibrc](alphalens/tests/matplotlibrc)
- [setup.py](setup.py)
- [tox.ini](tox.ini)

</details>



This document provides comprehensive instructions for installing and setting up Alphalens, a Python library designed for analyzing the performance of alpha factors in quantitative trading strategies. For information about using Alphalens after installation, see [Basic Usage Workflow](#4.1).

## Prerequisites

Before installing Alphalens, ensure your system meets the following requirements:

- Python (supported versions: 2.7, 3.4, 3.5, 3.7, 3.8)
- Pip package manager (latest version recommended)

```mermaid
flowchart TD
    A["Python Environment"]
    B["Compatible Python Version"]
    C["Package Manager"]
    
    A --> B
    A --> C
    
    B --> B1["Python 2.7"]
    B --> B2["Python 3.4/3.5"]
    B --> B3["Python 3.7/3.8"]
    
    C --> C1["pip"]
    C --> C2["conda (alternative)"]
```

Sources: [.github/workflows/main.yml:19-40](), [setup.py:51-54]()

## Installation Methods

### Method 1: Installing with pip

The recommended method for installing Alphalens is using pip:

```bash
pip install alphalens
```

For development purposes, you can install the testing requirements as well:

```bash
pip install alphalens[test]
```

### Method 2: Installing from source

To install from source, clone the repository and install using pip:

```bash
git clone https://github.com/quantopian/alphalens.git
cd alphalens
pip install -e .
```

To include test dependencies:

```bash
pip install -e .[test]
```

```mermaid
flowchart TD
    A["Installation Methods"]
    A --> B["Method 1: Using pip"]
    A --> C["Method 2: From Source"]
    
    B --> B1["pip install alphalens"]
    B --> B2["pip install alphalens[test]"]
    
    C --> C1["git clone repository"]
    C1 --> C2["cd alphalens"]
    C2 --> C3["pip install -e ."]
    C2 --> C4["pip install -e .[test]"]
```

Sources: [setup.py:32-62]()

## Dependencies

Alphalens requires the following dependencies, which will be automatically installed by pip:

| Package | Minimum Version | Purpose |
|---------|----------------|---------|
| matplotlib | 1.4.0 | Data visualization |
| numpy | 1.9.1 | Numerical computations |
| pandas | 0.18.0 | Data manipulation and analysis |
| scipy | 0.14.0 | Scientific computing |
| seaborn | 0.6.0 | Statistical data visualization |
| statsmodels | 0.6.1 | Statistical models |
| IPython | 3.2.3 | Interactive computing |
| empyrical | 0.5.0 | Financial risk and performance analytics |

### Dependency Version Compatibility

For optimal compatibility, specific version combinations are recommended:

```mermaid
flowchart TD
    subgraph "Python2.7/3.5"
        A1["pandas 0.18.1"]
        B1["numpy 1.11.3"]
        C1["scipy 0.17.1"]
        D1["statsmodels 0.6.1"]
    end
    
    subgraph "Python3.7/3.8"
        A2["pandas 1.0.1"]
        B2["numpy 1.18.1"]
        C2["scipy 1.4.1"]
        D2["statsmodels 0.11.1"]
    end
    
    E["Python Version"]
    E --> F["Python 2.7/3.5"]
    E --> G["Python 3.7/3.8"]
    
    F --> A1
    F --> B1
    F --> C1
    F --> D1
    
    G --> A2
    G --> B2
    G --> C2
    G --> D2
```

Sources: [setup.py:12-21](), [.github/workflows/main.yml:21-40]()

## Environment Setup

### Setting Up for Development

To set up a development environment for Alphalens:

1. Install the package with development dependencies:
   ```bash
   pip install -e .[test]
   ```

2. Configure your environment for testing:
   ```bash
   export MATPLOTLIBRC=alphalens/tests/matplotlibrc
   ```

### Testing Your Installation

To run tests and ensure your installation is working correctly:

```bash
nosetests alphalens/tests
```

For linting:

```bash
flake8
```

```mermaid
flowchart TD
    A["Development Environment Setup"]
    A --> B["Install with Development Dependencies"]
    B --> B1["pip install -e .[test]"]
    
    A --> C["Configure Testing Environment"]
    C --> C1["Set MATPLOTLIBRC"]
    
    A --> D["Verification"]
    D --> D1["Run Tests (nosetests)"]
    D --> D2["Run Linting (flake8)"]
    
    subgraph "Test Dependencies"
        E1["nose >= 1.3.7"]
        E2["parameterized >= 0.5.0"]
        E3["tox >= 2.3.1"]
        E4["flake8 >= 3.7.9"]
    end
```

Sources: [.github/workflows/main.yml:48-61](), [setup.py:23-30](), [tox.ini:5-15]()

## Using Plotting Features

Alphalens includes extensive plotting capabilities through its integration with matplotlib and seaborn. To use these features effectively, you may want to customize the plotting context:

```python
import alphalens as al

# Use default plotting context
al.create_full_tear_sheet(factor_data)

# Use custom plotting context
with al.plotting.plotting_context(font_scale=2):
    al.create_full_tear_sheet(factor_data, set_context=False)

# Use custom axes style
with al.plotting.axes_style(style='whitegrid'):
    al.create_full_tear_sheet(factor_data, set_context=False)
```

```mermaid
flowchart TD
    A["Alphalens Plotting Setup"]
    
    A --> B["Default Plotting Context"]
    A --> C["Custom Plotting Context"]
    A --> D["Custom Axes Style"]
    
    B --> B1["create_full_tear_sheet(factor_data)"]
    
    C --> C1["plotting_context()"]
    C1 --> C2["context parameter"]
    C1 --> C3["font_scale parameter"]
    C1 --> C4["rc parameter"]
    
    D --> D1["axes_style()"]
    D1 --> D2["style parameter"]
    D1 --> D3["rc parameter"]
```

Sources: [alphalens/plotting.py:34-131]()

## Troubleshooting

### Common Installation Issues

1. **Dependency Conflicts**: If you encounter dependency conflicts, try creating a fresh virtual environment:
   ```bash
   python -m venv alphalens_env
   source alphalens_env/bin/activate  # On Windows: alphalens_env\Scripts\activate
   pip install alphalens
   ```

2. **Matplotlib Backend Issues**: If you encounter matplotlib backend errors, particularly in headless environments, set the backend to 'Agg':
   ```bash
   export MATPLOTLIBRC=alphalens/tests/matplotlibrc
   ```

3. **Python Version Compatibility**: Ensure you're using a compatible Python version. For the best experience:
   - Use Python 2.7 or 3.5 with pandas 0.18.1, numpy 1.11.3, scipy 0.17.1
   - Use Python 3.7 or 3.8 with pandas 1.0.1, numpy 1.18.1, scipy 1.4.1

Sources: [alphalens/tests/matplotlibrc:1](), [.github/workflows/main.yml:21-40]()

## Next Steps

After successfully installing Alphalens, you can proceed to learn about the core components of the library and how to use them for alpha factor analysis. Refer to [Core Components](#3) for an overview of the main functional modules that make up Alphalens.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [alphalens/performance.py](alphalens/performance.py)
- [alphalens/plotting.py](alphalens/plotting.py)
- [alphalens/tears.py](alphalens/tears.py)
- [alphalens/utils.py](alphalens/utils.py)

</details>



This page provides an overview of the main functional components that make up the Alphalens library. It covers the purpose, structure, and interrelationships of the core modules that enable factor analysis for quantitative trading.

## Purpose and Scope

Alphalens is structured around four core modules that work together to process financial data, compute performance metrics, visualize results, and generate comprehensive tear sheets for alpha factor analysis. This page explains these modules and their relationships, focusing on their functional roles rather than implementation details. For specific implementation details, refer to the respective API reference pages ([utils Module API](#5.1), [performance Module API](#5.2), [plotting Module API](#5.3), [tears Module API](#5.4)).

## Core Modules Overview

Alphalens is built around four primary modules, each responsible for a specific aspect of the factor analysis workflow:

```mermaid
graph TB
    subgraph "Alphalens Core Components"
        A["utils.py"] --> B["performance.py"]
        B --> C["plotting.py"] 
        C --> D["tears.py"]
        A --> C
        A --> D
        B --> D
    end

    classDef module font-weight:bold;
    class A,B,C,D module;
```

1. **utils.py**: Handles data preparation and cleaning, including computing forward returns and factor quantization
2. **performance.py**: Calculates various performance metrics for factor evaluation
3. **plotting.py**: Provides visualization functions for factor analysis
4. **tears.py**: Generates comprehensive tear sheets that combine metrics and visualizations

Sources: [alphalens/utils.py:1-835](), [alphalens/performance.py:1-1166](), [alphalens/plotting.py:1-934](), [alphalens/tears.py:1-733]()

## Data Flow in Alphalens

The following diagram illustrates the typical data flow through the Alphalens library components:

```mermaid
graph TD
    subgraph "Input Data"
        A["Raw Factor Data"]
        B["Price Data"]
        C["Optional Group Data"]
    end

    subgraph "Data Preparation (utils.py)"
        D["get_clean_factor_and_forward_returns()"]
        E["quantize_factor()"]
        F["compute_forward_returns()"]
    end

    subgraph "Performance Analysis (performance.py)"
        G["factor_information_coefficient()"]
        H["mean_return_by_quantile()"]
        I["factor_returns()"]
        J["cumulative_returns()"]
    end

    subgraph "Visualization (plotting.py)"
        K["plot_quantile_returns_bar()"]
        L["plot_ic_ts()"]
        M["plot_cumulative_returns()"]
    end

    subgraph "Reporting (tears.py)"
        N["create_full_tear_sheet()"]
        O["create_returns_tear_sheet()"]
        P["create_information_tear_sheet()"]
        Q["create_turnover_tear_sheet()"]
    end

    A --> D
    B --> D
    C --> D
    
    D --> E
    D --> F
    
    D --> G
    D --> H
    D --> I
    I --> J
    
    G --> L
    H --> K
    J --> M
    
    G --> N
    H --> N
    I --> N
    J --> N
    K --> N
    L --> N
    M --> N
    
    G --> P
    H --> O
    I --> O
    J --> O
```

Sources: [alphalens/utils.py:666-841](), [alphalens/performance.py:28-165](), [alphalens/tears.py:489-527]()

## Key Components in Detail

### 1. Data Preparation (utils.py)

The `utils.py` module provides functions for cleaning and preparing factor data for analysis. The central function is `get_clean_factor_and_forward_returns()`, which handles:

- Computing forward returns for specified periods
- Organizing data into a standardized MultiIndex DataFrame format
- Quantizing factor values into discrete buckets
- Optionally grouping assets

```mermaid
graph TD
    A["get_clean_factor_and_forward_returns()"] --> B["compute_forward_returns()"]
    A --> C["get_clean_factor()"]
    C --> D["quantize_factor()"]
    
    subgraph "Input Parameters"
        E["factor (pd.Series)"]
        F["prices (pd.DataFrame)"]
        G["periods (e.g., 1, 5, 10 days)"]
        H["quantiles (int or sequence)"]
    end
    
    E --> A
    F --> A
    G --> A
    H --> A
    
    subgraph "Output"
        I["MultiIndex DataFrame with:
        - factor values
        - forward returns
        - factor quantiles
        - optional groups"]
    end
    
    A --> I
```

Sources: [alphalens/utils.py:666-841](), [alphalens/utils.py:84-170](), [alphalens/utils.py:216-343]()

### 2. Performance Metrics (performance.py)

The `performance.py` module contains functions for calculating various metrics that evaluate factor performance:

| Function Name | Description |
|---------------|-------------|
| `factor_information_coefficient()` | Computes Spearman rank correlation between factor values and future returns |
| `mean_return_by_quantile()` | Calculates mean returns for each factor quantile |
| `factor_returns()` | Computes period-wise returns for portfolios weighted by factor values |
| `factor_alpha_beta()` | Calculates alpha and beta of factor returns relative to universe returns |
| `cumulative_returns()` | Computes cumulative returns from simple period returns |
| `factor_rank_autocorrelation()` | Measures factor turnover via autocorrelation of factor ranks |

```mermaid
graph TD
    A["performance.py"] --> B["Information Analysis"]
    A --> C["Returns Analysis"]
    A --> D["Turnover Analysis"]

    B --> B1["factor_information_coefficient()"]
    B --> B2["mean_information_coefficient()"]
    
    C --> C1["mean_return_by_quantile()"]
    C --> C2["factor_returns()"]
    C --> C3["factor_alpha_beta()"]
    C --> C4["cumulative_returns()"]
    
    D --> D1["quantile_turnover()"]
    D --> D2["factor_rank_autocorrelation()"]
```

Sources: [alphalens/performance.py:28-126](), [alphalens/performance.py:453-518](), [alphalens/performance.py:208-255](), [alphalens/performance.py:258-330](), [alphalens/performance.py:333-352](), [alphalens/performance.py:568-639]()

### 3. Visualization (plotting.py)

The `plotting.py` module provides numerous functions for visualizing factor performance. It works closely with the metrics calculated in `performance.py`. Key visualization functions include:

| Category | Functions |
|----------|-----------|
| Information Coefficient | `plot_ic_ts()`, `plot_ic_hist()`, `plot_ic_qq()`, `plot_monthly_ic_heatmap()` |
| Returns Analysis | `plot_quantile_returns_bar()`, `plot_quantile_returns_violin()`, `plot_cumulative_returns()` |
| Turnover Analysis | `plot_factor_rank_auto_correlation()`, `plot_top_bottom_quantile_turnover()` |
| Table Displays | `plot_information_table()`, `plot_returns_table()`, `plot_turnover_table()` |

```mermaid
graph TD
    A["plotting.py"] --> B["IC Visualizations"]
    A --> C["Returns Visualizations"]
    A --> D["Turnover Visualizations"]
    A --> E["Table Displays"]

    B --> B1["plot_ic_ts()"]
    B --> B2["plot_ic_hist()"]
    B --> B3["plot_ic_qq()"]
    B --> B4["plot_monthly_ic_heatmap()"]
    
    C --> C1["plot_quantile_returns_bar()"]
    C --> C2["plot_quantile_returns_violin()"]
    C --> C3["plot_cumulative_returns()"]
    C --> C4["plot_mean_quantile_returns_spread_time_series()"]
    
    D --> D1["plot_factor_rank_auto_correlation()"]
    D --> D2["plot_top_bottom_quantile_turnover()"]
    
    E --> E1["plot_information_table()"]
    E --> E2["plot_returns_table()"]
    E --> E3["plot_turnover_table()"]
    E --> E4["plot_quantile_statistics_table()"]
```

Sources: [alphalens/plotting.py:192-245](), [alphalens/plotting.py:248-289](), [alphalens/plotting.py:341-409](), [alphalens/plotting.py:714-758](), [alphalens/plotting.py:134-147](), [alphalens/plotting.py:150-163](), [alphalens/plotting.py:166-179](), [alphalens/plotting.py:182-190]()

### 4. Tear Sheet Generation (tears.py)

The `tears.py` module integrates the functionality of the other modules to generate comprehensive reports (tear sheets) for factor analysis. The most commonly used tear sheets include:

| Tear Sheet | Description | Key Components |
|------------|-------------|----------------|
| `create_full_tear_sheet()` | Complete factor analysis | Returns, information coefficient, and turnover analysis |
| `create_returns_tear_sheet()` | Analysis of factor returns | Mean returns, cumulative returns by quantile |
| `create_information_tear_sheet()` | Analysis of information coefficient | IC time series, histograms, heatmaps |
| `create_turnover_tear_sheet()` | Analysis of factor turnover | Turnover metrics, autocorrelation |
| `create_summary_tear_sheet()` | Brief overview of factor performance | Key statistics, returns, IC, turnover |
| `create_event_study_tear_sheet()` | Analysis of factor around specific events | Average returns around events |

```mermaid
graph TD
    A["tears.py"] --> B["create_full_tear_sheet()"]
    
    B --> C["create_returns_tear_sheet()"]
    B --> D["create_information_tear_sheet()"]
    B --> E["create_turnover_tear_sheet()"]
    
    A --> F["create_summary_tear_sheet()"]
    A --> G["create_event_returns_tear_sheet()"]
    A --> H["create_event_study_tear_sheet()"]
    
    C --> C1["plot_quantile_returns_bar()"]
    C --> C2["plot_cumulative_returns()"]
    C --> C3["plot_quantile_returns_violin()"]
    
    D --> D1["plot_ic_ts()"]
    D --> D2["plot_ic_hist()"]
    D --> D3["plot_monthly_ic_heatmap()"]
    
    E --> E1["plot_turnover_table()"]
    E --> E2["plot_top_bottom_quantile_turnover()"]
    E --> E3["plot_factor_rank_auto_correlation()"]
    
    subgraph "Performance Metrics Used"
        I["factor_information_coefficient()"]
        J["mean_return_by_quantile()"]
        K["factor_returns()"]
        L["factor_alpha_beta()"]
        M["cumulative_returns()"]
        N["quantile_turnover()"]
        O["factor_rank_autocorrelation()"]
    end
    
    C -.-> J
    C -.-> K
    C -.-> L
    C -.-> M
    
    D -.-> I
    
    E -.-> N
    E -.-> O
```

Sources: [alphalens/tears.py:489-527](), [alphalens/tears.py:178-345](), [alphalens/tears.py:348-406](), [alphalens/tears.py:410-485](), [alphalens/tears.py:62-176]()

## Integration Pattern

The modules in Alphalens follow a clear integration pattern:

```mermaid
graph LR
    A["utils.py"] --> B["Cleaned Factor Data"]
    B --> C["performance.py"]
    C --> D["Performance Metrics"]
    D --> E["plotting.py"]
    E --> F["Visualizations"]
    F --> G["tears.py"]
    D --> G
    G --> H["Factor Analysis Reports"]
```

1. `utils.py` processes raw data into a standardized format
2. `performance.py` computes performance metrics from the cleaned data
3. `plotting.py` creates visualizations based on the computed metrics
4. `tears.py` combines metrics and visualizations into comprehensive reports

The output of each component serves as input to the next, creating a clear dataflow through the library.

Sources: [alphalens/utils.py:666-841](), [alphalens/performance.py:28-126](), [alphalens/tears.py:489-527]()

## GridFigure Class

The `tears.py` module utilizes a helper class called `GridFigure` to organize plots in the tear sheets:

```mermaid
classDiagram
    class GridFigure {
        +int rows
        +int cols
        +Figure fig
        +GridSpec gs
        +int curr_row
        +int curr_col
        +next_row()
        +next_cell()
        +close()
    }
```

This class provides a convenient way to arrange multiple plots in a grid layout, which is essential for creating comprehensive tear sheets with multiple visualizations.

Sources: [alphalens/tears.py:26-59]()

## Summary

The core components of Alphalens work together to provide a comprehensive framework for alpha factor analysis:

1. **utils.py**: Prepares and cleans data for analysis
2. **performance.py**: Calculates performance metrics for factor evaluation
3. **plotting.py**: Visualizes factor performance metrics
4. **tears.py**: Generates comprehensive reports combining metrics and visualizations

Understanding these core components and their interactions provides the foundation for effectively using Alphalens for factor research and quantitative trading strategy development. For detailed usage examples, see [Basic Usage Workflow](#4.1), and for implementation details, refer to the API Reference pages.

---

# Page: Data Preparation with utils.py

# Data Preparation with utils.py

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [alphalens/tests/test_utils.py](alphalens/tests/test_utils.py)
- [alphalens/utils.py](alphalens/utils.py)

</details>



This page documents the data preparation functionality in Alphalens provided by the `utils.py` module. Data preparation is the first essential step in the alpha factor analysis workflow, converting raw factor values and price data into a format suitable for performance analysis and visualization.

For information about how to calculate performance metrics using the prepared data, see [Performance Metrics Calculation](#3.2).

## Purpose and Overview

The `utils.py` module serves as the gateway for data processing in Alphalens, responsible for:

1. Cleaning and formatting factor data
2. Computing forward returns for assets
3. Quantizing factor values into bins or quantiles
4. Handling calendar-aware time calculations
5. Preparing a unified DataFrame structure that other Alphalens modules can process

This module handles the critical first step in the Alphalens analysis pipeline, transforming raw user inputs into standardized, analysis-ready data.

Sources: [alphalens/utils.py:666-841]()

## Data Flow Process

The following diagram illustrates the primary data flow through the utils.py module:

```mermaid
flowchart TD
    subgraph "Inputs"
        A["Raw Factor Data"] 
        B["Price Data"]
        C["Optional Group Data"]
    end
    
    subgraph "utils.py Processing Pipeline"
        D["get_clean_factor_and_forward_returns"]
        E["compute_forward_returns"]
        F["get_clean_factor"]
        G["quantize_factor"]
        H["infer_trading_calendar"]
    end
    
    subgraph "Output"
        I["Analysis-Ready DataFrame"]
    end
    
    A --> D
    B --> D
    C --> D
    
    D --> E
    E --> F
    F --> G
    E --> H
    
    G --> I
    
    classDef processing fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class D,E,F,G,H processing;
```

Sources: [alphalens/utils.py:666-841](), [alphalens/utils.py:216-343](), [alphalens/utils.py:453-663](), [alphalens/utils.py:84-170](), [alphalens/utils.py:173-213]()

## Core Functions

### get_clean_factor_and_forward_returns

This is the primary entry point function for preparing data in Alphalens. It takes raw factor data and price data, computes forward returns, and formats everything into a standardized DataFrame.

```mermaid
flowchart LR
    A["get_clean_factor_and_forward_returns"] --> B["compute_forward_returns"]
    B --> C["Forward Returns DataFrame"]
    A --> D["get_clean_factor"]
    C --> D
    D --> E["factor_data\nMultiIndex DataFrame"]
    
    subgraph "Input Parameters"
        F["factor: MultiIndex Series"]
        G["prices: DataFrame"]
        H["periods: sequence[int]"]
        I["quantiles/bins"]
        J["groupby: Series/dict"]
    end
    
    F --> A
    G --> A
    H --> A
    I --> A
    J --> A
```

#### Parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| factor | pd.Series - MultiIndex | Alpha factor values indexed by date and asset |
| prices | pd.DataFrame | Wide-form pricing data with timestamps as index and assets as columns |
| groupby | pd.Series/dict | Group mappings for assets (optional) |
| periods | sequence[int] | Periods for forward return calculation (e.g., [1, 5, 10]) |
| quantiles/bins | int or sequence | For categorizing factor values |
| filter_zscore | float | For filtering outlier returns |
| max_loss | float | Maximum acceptable data loss (0.0-1.0) |

#### Return Value:

A MultiIndex DataFrame containing:
- Forward returns for specified periods
- Original factor values
- Factor quantile/bin assignments
- Group information (if provided)

Sources: [alphalens/utils.py:666-841]()

### compute_forward_returns

Calculates forward returns for assets based on factor data and price information.

```mermaid
flowchart LR
    A["compute_forward_returns"] --> B["infer_trading_calendar"]
    A --> C["Calculate Raw Returns"]
    C --> D["Filter Outliers"]
    D --> E["Format Output DataFrame"]
    B --> E
    
    subgraph "Parameters"
        F["factor: MultiIndex Series"]
        G["prices: DataFrame"]
        H["periods: sequence[int]"]
        I["filter_zscore: float"]
        J["cumulative_returns: bool"]
    end
    
    F --> A
    G --> A
    H --> A
    I --> D
    J --> C
```

This function:
1. Infers the trading calendar from input data
2. Calculates returns for specified periods
3. Optionally filters outlier returns
4. Returns a properly formatted DataFrame with forward returns

Sources: [alphalens/utils.py:216-343]()

### quantize_factor

Assigns factor values to quantile buckets or bins.

```mermaid
flowchart TD
    A["quantize_factor"] --> B{"quantiles or bins?"}
    B -->|"quantiles"| C{"zero_aware?"}
    B -->|"bins"| G{"zero_aware?"}
    
    C -->|"Yes"| D["Separate calculations for positive and negative values"]
    C -->|"No"| E["Single calculation for all values"]
    
    G -->|"Yes"| H["Separate binning for positive and negative values"]
    G -->|"No"| I["Single binning for all values"]
    
    D --> F["Combine results"]
    E --> F
    H --> J["Combine results"]
    I --> J
    
    F --> K["factor_quantile Series"]
    J --> K
```

This function supports several bucketing approaches:
- Equal-sized quantiles (same number of assets per bucket)
- Equal-width bins (bins with equal factor value ranges)
- Zero-aware bucketing (separate calculations for positive/negative values)
- Group-aware bucketing (separate calculations for each group)

Sources: [alphalens/utils.py:84-170]()

### infer_trading_calendar

Determines the appropriate trading calendar based on the provided date indices.

```mermaid
flowchart TD
    A["infer_trading_calendar"] --> B["Combine factor and price indices"]
    B --> C["Analyze trading days"]
    C --> D["Identify weekday patterns"]
    D --> E["Detect holidays"]
    E --> F["Create CustomBusinessDay calendar"]
```

This function:
1. Examines the combined factor and price indices
2. Determines which days of the week are trading days
3. Identifies holidays (non-trading days that would normally be trading days)
4. Creates a CustomBusinessDay object with the appropriate trading schedule

Sources: [alphalens/utils.py:173-213]()

## Input Data Format Requirements

### Factor Data Format

```
MultiIndex Series indexed by:
- Level 0: date (timestamps)
- Level 1: asset (security identifiers)

Values: Alpha factor values
```

Example factor data input structure:

| date       | asset | factor value |
|------------|-------|--------------|
| 2014-01-01 | AAPL  | 0.5          |
| 2014-01-01 | BA    | -1.1         |
| 2014-01-01 | CMG   | 1.7          |
| 2014-01-01 | DAL   | -0.1         |
| 2014-01-01 | LULU  | 2.7          |

Sources: [alphalens/utils.py:689-705]()

### Price Data Format

```
DataFrame with:
- Index: timestamps
- Columns: assets
- Values: price data
```

Example price data input structure:

| date       | AAPL   | BA     | CMG    | DAL    | LULU   |
|------------|--------|--------|--------|--------|--------|
| 2014-01-01 | 605.12 | 24.58  | 11.72  | 54.43  | 37.14  |
| 2014-01-02 | 604.35 | 22.23  | 12.21  | 52.78  | 33.63  |
| 2014-01-03 | 607.94 | 21.68  | 14.36  | 53.94  | 29.37  |

Sources: [alphalens/utils.py:707-740]()

## Output Data Format

After processing, `get_clean_factor_and_forward_returns` produces a standardized MultiIndex DataFrame with the following structure:

```
MultiIndex DataFrame indexed by:
- Level 0: date (timestamps)
- Level 1: asset (security identifiers)

Columns:
- Forward return columns (e.g., '1D', '5D', '10D')
- 'factor': original factor values
- 'group': group assignments (if provided)
- 'factor_quantile': quantile/bin assignments
```

Example output structure:

| date       | asset | 1D    | 5D     | 10D     | factor | group | factor_quantile |
|------------|-------|-------|--------|---------|--------|-------|-----------------|
| 2014-01-01 | AAPL  | 0.09  | -0.01  | -0.079  | 0.5    | G1    | 3               |
| 2014-01-01 | BA    | 0.02  | 0.06   | 0.020   | -1.1   | G2    | 5               |
| 2014-01-01 | CMG   | 0.03  | 0.09   | 0.036   | 1.7    | G2    | 1               |
| 2014-01-01 | DAL   | -0.02 | -0.06  | -0.029  | -0.1   | G3    | 5               |
| 2014-01-01 | LULU  | -0.03 | 0.05   | -0.009  | 2.7    | G1    | 2               |

Sources: [alphalens/utils.py:794-820]()

## Quantization Options

Alphalens offers multiple approaches for categorizing factor values:

### Quantiles vs. Bins

```mermaid
flowchart TD
    A["Factor Values"] --> B{"Quantile or Bin?"}
    
    B -->|"Quantiles"| C["Equal-sized groups\n(same number of assets)"]
    B -->|"Bins"| D["Equal-width ranges\n(same factor value range)"]
    
    C --> E["Quantile buckets\n1, 2, 3, 4, 5"]
    D --> F["Bin assignments\n1, 2, 3, 4, 5"]
    
    subgraph "Examples"
        G["quantiles=5\n(quintiles)"]
        H["bins=[-3, -1, 0, 1, 3]\n(custom ranges)"]
    end
    
    G --> C
    H --> D
```

### Special Quantization Options

| Option | Description | Use Case |
|--------|-------------|----------|
| by_group=True | Compute quantiles separately for each group | When factor ranges vary significantly by group |
| zero_aware=True | Compute quantiles separately for positive and negative values | When 0 is a meaningful separator (e.g., long vs. short signals) |
| bins=[custom ranges] | Define specific bin edges | For factors with discrete values or known thresholds |
| quantiles=[0, .1, .5, .9, 1.] | Define custom quantile points | For non-equal sized buckets |

Sources: [alphalens/utils.py:84-170](), [alphalens/utils.py:104-123]()

## Error Handling

The utils module implements several error handling mechanisms:

1. **MaxLossExceededError**: Raised when too much factor data is lost during processing
2. **NonMatchingTimezoneError**: Raised when factor and price data have different timezones
3. **Non-unique bin edges error**: Special error handling for cases where quantization fails due to too many identical values

Sources: [alphalens/utils.py:26-31](), [alphalens/utils.py:49-81]()

## Helper Functions

The module contains several utility functions that support the main data preparation process:

| Function | Purpose |
|----------|---------|
| diff_custom_calendar_timedeltas | Calculate time differences respecting trading calendars |
| timedelta_to_string | Convert pandas Timedelta to string representation |
| demean_forward_returns | Adjust returns relative to group or universe means |
| get_forward_returns_columns | Identify forward return columns in a DataFrame |
| add_custom_calendar_timedelta | Add time deltas while respecting custom calendars |

Sources: [alphalens/utils.py:994-1039](), [alphalens/utils.py:921-951](), [alphalens/utils.py:379-416](), [alphalens/utils.py:898-918](), [alphalens/utils.py:971-991]()

## Relationship to Other Alphalens Components

```mermaid
flowchart TD
    A["Raw Data"] --> B["utils.py"]
    B --> C["Prepared Data"]
    
    C --> D["performance.py"]
    C --> E["tears.py"]
    C --> F["plotting.py"]
    
    D --> G["Performance Metrics"]
    F --> H["Visualizations"]
    
    G --> E
    H --> E
    
    E --> I["Tear Sheets"]
```

The prepared data from `utils.py` serves as the foundation for all subsequent analysis in Alphalens:

1. Performance metrics are calculated using the prepared data
2. Visualizations are created based on the data structure
3. Tear sheets combine metrics and visualizations into comprehensive reports

Sources: [alphalens/utils.py:666-841]()

## Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| Non-unique bin edges error | Decrease number of quantiles or use bins instead |
| Timezone mismatch | Ensure factor and price data have matching timezones |
| Excessive data loss | Check for NaN values in factor data or missing price data |
| Calendar inference problems | Provide explicit calendar or check data for consistency |
| Forward returns calculation errors | Ensure sufficient price data exists after factor dates |

Sources: [alphalens/utils.py:49-81](), [alphalens/utils.py:264-267]()

---

# Page: Performance Metrics Calculation

# Performance Metrics Calculation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [alphalens/performance.py](alphalens/performance.py)
- [alphalens/tests/test_performance.py](alphalens/tests/test_performance.py)

</details>



## Purpose and Scope

This document details the performance metrics calculation system within Alphalens, which is responsible for evaluating the predictive power and performance characteristics of alpha factors in quantitative trading strategies. This system provides a comprehensive suite of metrics to assess factor quality across multiple dimensions, including predictive ability, returns generation, stability, and portfolio construction implications.

For information about how to prepare data for these calculations, see [Data Preparation with utils.py](#3.1). For visualization of these metrics, see [Visualization Functions](#3.3).

## Core Metrics Categories

The performance metrics in Alphalens are organized into several functional categories:

```mermaid
graph TD
    A["Cleaned Factor Data"] --> B["Performance Metrics"]
    
    B --> C["Information Coefficient Metrics"]
    C --> C1["factor_information_coefficient()"]
    C --> C2["mean_information_coefficient()"]
    
    B --> D["Returns-based Metrics"]
    D --> D1["factor_returns()"]
    D --> D2["mean_return_by_quantile()"]
    D --> D3["compute_mean_returns_spread()"]
    D --> D4["cumulative_returns()"]
    D --> D5["factor_alpha_beta()"]
    
    B --> E["Turnover Metrics"]
    E --> E1["quantile_turnover()"]
    E --> E2["factor_rank_autocorrelation()"]
    
    B --> F["Portfolio Construction"]
    F --> F1["factor_weights()"]
    F --> F2["positions()"]
    F --> F3["factor_positions()"]
    F --> F4["create_pyfolio_input()"]
    
    B --> G["Event Analysis"]
    G --> G1["common_start_returns()"]
    G --> G2["average_cumulative_return_by_quantile()"]
```

Sources: [alphalens/performance.py:28-863]()

## Information Coefficient (IC) Metrics

Information coefficient metrics measure the correlation between factor values and subsequent returns, indicating the factor's predictive power.

### Key Functions

1. **factor_information_coefficient**: Computes the Spearman Rank Correlation between factor values and forward returns for each period in the factor data.

2. **mean_information_coefficient**: Calculates the mean IC across specified time windows or groups.

```mermaid
graph TD
    A["Cleaned Factor Data"] --> B["factor_information_coefficient()"]
    B --> C["Group by date (and group if specified)"]
    C --> D["Calculate Spearman Rank Correlation"]
    D --> E["IC Values by period"]
    
    E --> F["mean_information_coefficient()"]
    F --> G["Group by time and/or group"]
    G --> H["Calculate Mean IC"]
    H --> I["Mean IC values"]
```

Sources: [alphalens/performance.py:28-126]()

### Implementation Details

The IC calculation uses Spearman rank correlation, which measures the monotonic relationship between factor values and forward returns:

```python
def src_ic(group):
    f = group['factor']
    _ic = group[utils.get_forward_returns_columns(factor_data.columns)] \
        .apply(lambda x: stats.spearmanr(x, f)[0])
    return _ic
```

Parameters for IC calculations include:
- `group_adjust`: Demeaning forward returns by group before calculation
- `by_group`: Computing IC separately for each group
- `by_time`: Time window for mean IC calculation

Sources: [alphalens/performance.py:28-60](), [alphalens/performance.py:77-126]()

## Returns-Based Metrics

Returns-based metrics analyze the actual returns generated by portfolios formed based on factor values.

### Key Functions

1. **factor_returns**: Computes period-wise returns for portfolios weighted by factor values.

2. **mean_return_by_quantile**: Calculates mean returns for each factor quantile.

3. **compute_mean_returns_spread**: Measures the difference in returns between top and bottom quantiles.

4. **cumulative_returns**: Converts simple returns into cumulative returns series.

5. **factor_alpha_beta**: Calculates the alpha (excess return) and beta (market exposure) of factor-based portfolios.

```mermaid
graph TD
    A["Cleaned Factor Data"] --> B["mean_return_by_quantile()"]
    B --> C["Group by quantile and date/group"]
    C --> D["Calculate mean and std of returns"]
    D --> E["Mean returns by quantile"]
    
    E --> F["compute_mean_returns_spread()"]
    F --> G["Calculate difference between top and bottom quantiles"]
    G --> H["Quantile return spread"]
    
    A --> I["factor_returns()"]
    I --> J["factor_weights()"]
    J --> K["Calculate asset weights from factor values"]
    K --> L["Multiply weights by forward returns"]
    L --> M["Period-wise factor returns"]
    
    M --> N["cumulative_returns()"]
    N --> O["Compute cumulative product of (1+return)"]
    O --> P["Cumulative return series"]
    
    M --> Q["factor_alpha_beta()"]
    Q --> R["Regress factor returns on universe returns"]
    R --> S["Alpha and beta values"]
```

Sources: [alphalens/performance.py:129-330](), [alphalens/performance.py:453-565]()

### Implementation Highlights

- **mean_return_by_quantile**: Groups factor data by quantile (and optionally by date and group) to calculate average returns.
- **factor_returns**: Uses factor weights to create long/short or long-only portfolios and calculates their returns.
- **factor_alpha_beta**: Performs a regression of factor returns against universe returns to determine alpha and beta.

```python
# Calculating mean returns by quantile
group_stats = factor_data.groupby(grouper)[
    utils.get_forward_returns_columns(factor_data.columns)] \
    .agg(['mean', 'std', 'count'])

mean_ret = group_stats.T.xs('mean', level=1).T
```

Sources: [alphalens/performance.py:453-517](), [alphalens/performance.py:208-255](), [alphalens/performance.py:258-330]()

## Turnover and Stability Metrics

These metrics assess the stability and turnover of factor values over time, which affects transaction costs and factor implementation.

### Key Functions

1. **quantile_turnover**: Measures how frequently assets move in and out of a given factor quantile.

2. **factor_rank_autocorrelation**: Evaluates the correlation of factor ranks across different time periods.

```mermaid
graph TD
    A["Cleaned Factor Data"] --> B["quantile_turnover()"]
    B --> C["Extract assets in specified quantile"]
    C --> D["Compare asset sets between periods"]
    D --> E["Calculate proportion of new assets"]
    E --> F["Quantile turnover by period"]
    
    A --> G["factor_rank_autocorrelation()"]
    G --> H["Rank factor values within each period"]
    H --> I["Calculate correlation between current and lagged ranks"]
    I --> J["Rank autocorrelation by period"]
```

Sources: [alphalens/performance.py:568-639]()

### Implementation Details

**quantile_turnover** tracks changes in quantile membership:

```python
quant_names = quantile_factor[quantile_factor == quantile]
quant_name_sets = quant_names.groupby(level=['date']).apply(
    lambda x: set(x.index.get_level_values('asset')))

name_shifted = quant_name_sets.shift(period)
new_names = (quant_name_sets - name_shifted).dropna()
quant_turnover = new_names.apply(
    lambda x: len(x)) / quant_name_sets.apply(lambda x: len(x))
```

**factor_rank_autocorrelation** measures rank stability:

```python
ranks = factor_data.groupby(grouper)['factor'].rank()
asset_factor_rank = ranks.reset_index().pivot(index='date',
                                              columns='asset',
                                              values='factor')
asset_shifted = asset_factor_rank.shift(period)
autocorr = asset_factor_rank.corrwith(asset_shifted, axis=1)
```

Sources: [alphalens/performance.py:568-598](), [alphalens/performance.py:601-639]()

## Portfolio Construction Metrics

These functions help simulate portfolios based on factor values to evaluate real-world performance.

### Key Functions

1. **factor_weights**: Computes asset weights based on factor values.

2. **positions**: Builds time series of position values.

3. **factor_positions**: Simulates portfolio positions based on factor values.

4. **create_pyfolio_input**: Generates inputs compatible with the Pyfolio portfolio analysis library.

```mermaid
graph TD
    A["Cleaned Factor Data"] --> B["factor_weights()"]
    B --> C["Calculate weights based on factor values"]
    B1["Demeaned"]
    B2["Group Neutral"]
    B3["Equal Weight"]
    B1 & B2 & B3 --> B
    C --> D["Asset weights"]
    
    D --> E["positions()"]
    E --> F["Build time series of position values"]
    F --> G["Portfolio positions over time"]
    
    A --> H["factor_positions()"]
    H --> I["Calculate factor weights"]
    I --> J["Generate positions from weights"]
    J --> K["Factor-based portfolio positions"]
    
    K --> L["create_pyfolio_input()"]
    L --> M["Format returns, positions, and benchmark"]
    M --> N["Pyfolio-compatible data"]
```

Sources: [alphalens/performance.py:129-205](), [alphalens/performance.py:355-450](), [alphalens/performance.py:936-1005](), [alphalens/performance.py:1008-1165]()

### Implementation Highlights

**factor_weights** supports various portfolio construction approaches:

```python
def to_weights(group, _demeaned, _equal_weight):
    if _equal_weight:
        group = group.copy()
        if _demeaned:
            group = group - group.median()
        negative_mask = group < 0
        group[negative_mask] = -1.0
        positive_mask = group > 0
        group[positive_mask] = 1.0
        # ...
    elif _demeaned:
        group = group - group.mean()
    return group / group.abs().sum()
```

**create_pyfolio_input** generates comprehensive portfolio analysis inputs:

- Returns: Daily returns of the factor-based strategy
- Positions: Time series of dollar amount invested in each position
- Benchmark: Factor universe mean returns for comparison

Sources: [alphalens/performance.py:129-205](), [alphalens/performance.py:1008-1165]()

## Event Analysis Metrics

These metrics examine factor performance around specific events or time periods.

### Key Functions

1. **common_start_returns**: Aligns return series around specific dates for event analysis.

2. **average_cumulative_return_by_quantile**: Computes average cumulative returns by factor quantile around events.

```mermaid
graph TD
    A["Cleaned Factor Data"] --> B["common_start_returns()"]
    B --> C["Extract date and equity pairs"]
    C --> D["Build return series around each date"]
    D --> E["Align return series to common index"]
    E --> F["Returns aligned around events"]
    
    A --> G["average_cumulative_return_by_quantile()"]
    G --> H["Group by quantile"]
    H --> I["common_start_returns() for each quantile"]
    I --> J["Calculate mean and std of aligned returns"]
    J --> K["Average cumulative returns by quantile"]
```

Sources: [alphalens/performance.py:642-863]()

### Implementation Details

**average_cumulative_return_by_quantile** supports several analysis options:

- `periods_before/after`: How many periods before/after the event to analyze
- `demeaned`: Whether to compute demeaned returns (long-short portfolio)
- `group_adjust`: Whether to make returns group-neutral
- `by_group`: Whether to compute returns separately by group

The core calculation involves:

```python
def average_cumulative_return(q_fact, demean_by):
    q_returns = cumulative_return_around_event(q_fact, demean_by)
    q_returns.replace([np.inf, -np.inf], np.nan, inplace=True)
    return pd.DataFrame({'mean': q_returns.mean(skipna=True, axis=1),
                         'std': q_returns.std(skipna=True, axis=1)}).T
```

Sources: [alphalens/performance.py:730-863]()

## Data Flow and Integration

The performance metrics calculation system is integrated with other Alphalens components in a cohesive workflow:

```mermaid
graph TD
    A["Raw Factor Data"] --> B["utils.get_clean_factor_and_forward_returns()"]
    Z["Price Data"] --> B
    B --> C["Cleaned Factor Data with Forward Returns"]
    
    C --> D["performance.py Metrics Calculation"]
    D --> E["Information Coefficient Metrics"]
    D --> F["Returns-based Metrics"]
    D --> G["Turnover Metrics"]
    D --> H["Portfolio Construction Metrics"]
    D --> I["Event Analysis Metrics"]
    
    E & F & G & H & I --> J["plotting.py Visualization"]
    J --> K["Factor Performance Plots"]
    
    E & F & G & H & I --> L["tears.py Tear Sheet Generation"]
    K --> L
    L --> M["Comprehensive Factor Analysis Reports"]
```

Sources: [alphalens/performance.py:1-1165]()

## Usage Considerations

When using the performance metrics calculation system, consider these important aspects:

1. **Metric Selection**: Different metrics evaluate different aspects of factor performance:
   - Information coefficient: Predictive power
   - Returns-based metrics: Potential profitability
   - Turnover metrics: Implementation costs
   - Portfolio metrics: Realistic performance

2. **Parameter Configuration**: Many functions support parameters that affect their behavior:
   - `demeaned`: Controls whether to build long-short (demeaned) or long-only portfolios
   - `group_adjust`: Enables group-neutral analysis
   - Time periods: Affects the horizons over which metrics are calculated

3. **Interpretation Context**: Metrics should be interpreted in context:
   - Higher IC doesn't necessarily translate to higher returns after costs
   - Turnover affects the practical implementability of a factor
   - Alpha and beta help understand if returns are from market exposure or factor insight

## Key Implementation Files

The performance metrics calculation system is primarily implemented in:

1. **performance.py**: Contains all metric calculation functions
   - Information coefficient metrics [alphalens/performance.py:28-126]()
   - Returns-based metrics [alphalens/performance.py:208-565]()
   - Turnover metrics [alphalens/performance.py:568-639]()
   - Portfolio construction metrics [alphalens/performance.py:129-205](), [alphalens/performance.py:355-450](), [alphalens/performance.py:936-1165]()
   - Event analysis metrics [alphalens/performance.py:642-863]()

2. **test_performance.py**: Contains tests validating the correct behavior of metric calculations

Sources: [alphalens/performance.py:1-1165](), [alphalens/tests/test_performance.py:1-1043]()

---

# Page: Visualization Functions

# Visualization Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [alphalens/plotting.py](alphalens/plotting.py)

</details>



## Purpose and Scope

This document describes the visualization capabilities provided by Alphalens for analyzing alpha factor performance. The plotting functions in Alphalens allow users to create visual representations of various metrics such as information coefficients, returns analysis, factor autocorrelation, and turnover statistics. These visualizations are essential for understanding factor behavior and evaluating performance characteristics.

For information about performance metric calculations that are visualized, see [Performance Metrics Calculation](#3.2). For information about combining these visualizations into comprehensive reports, see [Tear Sheet Generation](#3.4).

## Visualization Architecture

The visualization system in Alphalens is primarily implemented in the `plotting.py` module. This module provides functions for creating various plots that visualize the performance metrics calculated by the performance module.

### Visualization System Overview

```mermaid
flowchart TD
    A["Performance Metrics"]
    B["plotting.py"]
    C["Visualization Output"]
    D["tears.py"]
    
    A -->|"Input data"| B
    B -->|"Creates individual plots"| C
    B -->|"Provides plotting functions"| D
    D -->|"Combines plots"| E["Tear Sheets"]
    
    subgraph "Core Components"
        B
    end
    
    subgraph "Visualization Types"
        F["Returns Plots"]
        G["Information Coefficient Plots"]
        H["Factor Characteristics Plots"]
        I["Tabular Visualizations"]
    end
    
    B --> F
    B --> G
    B --> H
    B --> I
```

Sources: [alphalens/plotting.py:1-934]()

### Key Visualization Function Categories

```mermaid
classDiagram
    class "Style Functions" {
        customize()
        plotting_context()
        axes_style()
    }
    
    class "IC Visualizations" {
        plot_ic_ts()
        plot_ic_hist()
        plot_ic_qq()
        plot_monthly_ic_heatmap()
        plot_ic_by_group()
    }
    
    class "Returns Visualizations" {
        plot_quantile_returns_bar()
        plot_quantile_returns_violin()
        plot_mean_quantile_returns_spread_time_series()
        plot_cumulative_returns()
        plot_cumulative_returns_by_quantile()
        plot_quantile_average_cumulative_return()
    }
    
    class "Factor Characteristic Visualizations" {
        plot_factor_rank_auto_correlation()
        plot_top_bottom_quantile_turnover()
        plot_events_distribution()
    }
    
    class "Table Visualizations" {
        plot_returns_table()
        plot_turnover_table()
        plot_information_table()
        plot_quantile_statistics_table()
    }
    
    "Style Functions" --> "IC Visualizations" : applies styling
    "Style Functions" --> "Returns Visualizations" : applies styling
    "Style Functions" --> "Factor Characteristic Visualizations" : applies styling
    "Style Functions" --> "Table Visualizations" : applies styling
```

Sources: [alphalens/plotting.py:34-131](), [alphalens/plotting.py:134-190](), [alphalens/plotting.py:192-339](), [alphalens/plotting.py:341-585](), [alphalens/plotting.py:585-933]()

## Style Functions and Customization

Alphalens includes several functions to maintain a consistent visual style across all plots and to allow for customization.

### Core Style Functions

- **`customize`**: A decorator that sets plotting context and axes style during function call
- **`plotting_context`**: Creates Alphalens default plotting style context
- **`axes_style`**: Creates Alphalens default axes style

These functions rely on seaborn's styling capabilities and provide a consistent look and feel for all Alphalens visualizations.

Example usage:
```python
with alphalens.plotting.plotting_context(font_scale=2):
    alphalens.create_full_tear_sheet(..., set_context=False)
```

Sources: [alphalens/plotting.py:34-131]()

## Information Coefficient Visualizations

Information Coefficient (IC) visualizations help assess the predictive power of a factor.

### Available IC Visualization Functions

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `plot_ic_ts` | Plot IC time series | Shows IC over time with moving average |
| `plot_ic_hist` | Plot IC histogram | Displays distribution of IC values |
| `plot_ic_qq` | Plot IC Q-Q plot | Compares IC distribution to theoretical distribution |
| `plot_monthly_ic_heatmap` | Plot IC heatmap by month | Shows monthly IC patterns |
| `plot_ic_by_group` | Plot IC by group | Shows IC values across different groups |

### Information Coefficient Visualization Flow

```mermaid
flowchart LR
    A["Factor Data"] --> B["performance.factor_information_coefficient()"]
    B --> C["IC DataFrame"]
    
    C --> D["plot_ic_ts()"]
    C --> E["plot_ic_hist()"]
    C --> F["plot_ic_qq()"]
    C --> G["plot_monthly_ic_heatmap()"]
    C --> H["plot_ic_by_group()"]
    
    D --> I["IC Time Series Plot"]
    E --> J["IC Histogram"]
    F --> K["IC Q-Q Plot"]
    G --> L["Monthly IC Heatmap"]
    H --> M["IC by Group Plot"]
```

Sources: [alphalens/plotting.py:192-339](), [alphalens/plotting.py:558-582](), [alphalens/plotting.py:656-711]()

## Returns Analysis Visualizations

Returns visualizations help understand how factor values relate to forward returns.

### Available Returns Visualization Functions

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `plot_quantile_returns_bar` | Plot returns by quantile | Bar chart of returns across quantiles |
| `plot_quantile_returns_violin` | Plot return distributions | Violin plot showing return distribution by quantile |
| `plot_mean_quantile_returns_spread_time_series` | Plot returns spread | Time series of top minus bottom quantile returns |
| `plot_cumulative_returns` | Plot cumulative returns | Cumulative returns of factor-weighted portfolio |
| `plot_cumulative_returns_by_quantile` | Plot returns by quantile | Cumulative returns for each factor quantile |
| `plot_quantile_average_cumulative_return` | Plot average cumulative returns | Average cumulative returns by quantile |

### Returns Visualization Flow

```mermaid
flowchart TD
    A["Factor Data"] --> B["performance.mean_return_by_quantile()"]
    A --> C["performance.factor_returns()"]
    
    B --> D["Mean Returns by Quantile"]
    C --> E["Factor Returns"]
    
    D --> F["plot_quantile_returns_bar()"]
    D --> G["plot_quantile_returns_violin()"]
    D --> H["plot_mean_quantile_returns_spread_time_series()"]
    
    E --> I["plot_cumulative_returns()"]
    E --> J["plot_cumulative_returns_by_quantile()"]
    E --> K["plot_quantile_average_cumulative_return()"]
    
    F --> L["Quantile Returns Bar Chart"]
    G --> M["Quantile Returns Violin Plot"]
    H --> N["Returns Spread Time Series"]
    I --> O["Cumulative Returns Plot"]
    J --> P["Cumulative Returns by Quantile"]
    K --> Q["Average Cumulative Returns"]
```

Sources: [alphalens/plotting.py:341-556](), [alphalens/plotting.py:714-900]()

## Factor Characteristics Visualizations

These visualizations help understand the stability and turnover characteristics of a factor.

### Available Factor Characteristic Visualization Functions

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `plot_factor_rank_auto_correlation` | Plot factor autocorrelation | Shows factor stability over time |
| `plot_top_bottom_quantile_turnover` | Plot quantile turnover | Shows turnover of names in top/bottom quantiles |
| `plot_events_distribution` | Plot event distribution | Shows distribution of events over time |

### Factor Characteristics Flow

```mermaid
flowchart LR
    A["Factor Data"] --> B["performance.factor_rank_autocorrelation()"]
    A --> C["performance.quantile_turnover()"]
    
    B --> D["Autocorrelation Data"]
    C --> E["Turnover Data"]
    
    D --> F["plot_factor_rank_auto_correlation()"]
    E --> G["plot_top_bottom_quantile_turnover()"]
    A --> H["plot_events_distribution()"]
    
    F --> I["Autocorrelation Plot"]
    G --> J["Quantile Turnover Plot"]
    H --> K["Events Distribution Plot"]
```

Sources: [alphalens/plotting.py:585-654](), [alphalens/plotting.py:903-933]()

## Table Visualizations

Alphalens provides functions to create tabular summaries of factor performance.

### Available Table Visualizations

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `plot_returns_table` | Display returns statistics | Shows alpha, beta, and mean returns |
| `plot_turnover_table` | Display turnover statistics | Shows quantile turnover and factor autocorrelation |
| `plot_information_table` | Display information statistics | Shows IC mean, standard deviation, t-stats, etc. |
| `plot_quantile_statistics_table` | Display quantile statistics | Shows factor distribution across quantiles |

These tabular visualizations provide concise summaries of key metrics that complement the graphical visualizations.

Sources: [alphalens/plotting.py:134-190]()

## Implementation Details

### Plotting Function Structure

Most plotting functions in Alphalens follow a similar pattern:

1. Take input data (usually from performance calculations)
2. Optionally take an `ax` parameter for plotting on existing axes
3. If `ax` is None, create a new figure and axes
4. Create the visualization on the axes
5. Set appropriate labels, titles, and styling
6. Return the axes object

This consistent structure allows the functions to be used both individually and as part of larger tear sheets.

### Common Parameters

Many plotting functions share common parameters:

- `ax`: Optional matplotlib axes to plot on
- Period parameters: For time-based visualizations
- Formatting parameters: For controlling the appearance of plots

### Constants

The module defines `DECIMAL_TO_BPS = 10000` to convert decimal returns to basis points (1 basis point = 0.01%) for improved readability in plots.

Sources: [alphalens/plotting.py:31]()

## Dependencies

The visualization system in Alphalens relies on several key libraries:

- **matplotlib**: Core plotting functionality
- **seaborn**: Enhanced matplotlib styling and specialized plots
- **pandas**: Data manipulation
- **numpy**: Numerical operations
- **scipy.stats**: Statistical functions
- **statsmodels**: For Q-Q plots and statistical modeling

Sources: [alphalens/plotting.py:16-29]()

---

# Page: Tear Sheet Generation

# Tear Sheet Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [alphalens/tears.py](alphalens/tears.py)
- [alphalens/tests/test_tears.py](alphalens/tests/test_tears.py)

</details>



## Purpose and Scope

This document explains Alphalens' tear sheet generation system, which creates comprehensive visual reports for alpha factor analysis. Tear sheets compile performance metrics, visualizations, and statistical tables into unified reports that help quantitative researchers evaluate factor effectiveness. For underlying performance metric calculations, see [Performance Metrics Calculation](#3.2). For details on the individual plotting functions, see [Visualization Functions](#3.3).

## Tear Sheet Generation System Overview

The tear sheet generation system in Alphalens provides specialized functions for creating different types of factor analysis reports. These tear sheets combine various performance metrics and visualization components to offer a comprehensive view of factor performance.

### Tear Sheet Types and Workflow

```mermaid
flowchart TD
    A["Cleaned Factor Data"] --> B["tears.py"]
    
    B --> C["create_returns_tear_sheet"]
    B --> D["create_information_tear_sheet"]
    B --> E["create_turnover_tear_sheet"]
    B --> F["create_summary_tear_sheet"]
    
    C & D & E --> G["create_full_tear_sheet"]
    
    B --> H["create_event_returns_tear_sheet"]
    B --> I["create_event_study_tear_sheet"]
    
    subgraph "Regular Tear Sheets"
        C["create_returns_tear_sheet"]
        D["create_information_tear_sheet"]
        E["create_turnover_tear_sheet"]
        F["create_summary_tear_sheet"]
        G["create_full_tear_sheet"]
    end
    
    subgraph "Event-Based Tear Sheets"
        H["create_event_returns_tear_sheet"]
        I["create_event_study_tear_sheet"]
    end
    
    F --> J["Summary Analysis<br>(Returns, IC, Turnover)"]
    C --> K["Returns Analysis"]
    D --> L["Information Coefficient Analysis"]
    E --> M["Turnover Analysis"]
    G --> N["Comprehensive Analysis<br>(Returns + IC + Turnover)"]
    H --> O["Event Returns Analysis"]
    I --> P["Event Study Analysis"]
    
    J & K & L & M & N & O & P --> Q["Visual Reports"]
```

Sources: [alphalens/tears.py:62-175](), [alphalens/tears.py:179-344](), [alphalens/tears.py:348-406](), [alphalens/tears.py:410-485](), [alphalens/tears.py:489-526](), [alphalens/tears.py:530-632](), [alphalens/tears.py:636-732]()

## Key Components

### GridFigure Class

The `GridFigure` class provides a convenient way to manage complex grid layouts for tear sheets. It handles the creation and organization of subplots in a structured grid format.

```mermaid
classDiagram
    class GridFigure {
        +int rows
        +int cols
        +Figure fig
        +GridSpec gs
        +int curr_row
        +int curr_col
        +__init__(rows, cols)
        +next_row()
        +next_cell()
        +close()
    }

    GridFigure -- Matplotlib_Figure : creates
    GridFigure -- GridSpec : uses
    
    class Matplotlib_Figure {
        +figsize
    }
    
    class GridSpec {
        +wspace
        +hspace
    }
```

Sources: [alphalens/tears.py:26-59]()

Key methods:
- `next_row()`: Returns a subplot spanning the entire row and advances to the next row
- `next_cell()`: Returns the next cell in the grid and advances the position
- `close()`: Closes the figure and releases resources

## Standard Tear Sheet Functions

### Summary Tear Sheet

The summary tear sheet provides a concise overview of factor performance, including returns, information coefficients, and turnover metrics.

```python
create_summary_tear_sheet(factor_data, long_short=True, group_neutral=False)
```

Key components:
- Quantile statistics table
- Returns table with alpha/beta metrics
- Quantile returns bar chart
- Information coefficient table
- Turnover analysis table

Sources: [alphalens/tears.py:62-175]()

### Returns Tear Sheet

The returns tear sheet focuses on the predictive power of a factor through returns analysis.

```python
create_returns_tear_sheet(factor_data, long_short=True, group_neutral=False, by_group=False)
```

Key components:
- Returns table with alpha/beta metrics
- Quantile returns bar chart
- Quantile returns violin plot
- Cumulative returns plot (for daily returns)
- Mean quantile returns spread time series

Sources: [alphalens/tears.py:179-344]()

### Information Tear Sheet

The information tear sheet focuses on the information coefficient (IC) analysis of a factor.

```python
create_information_tear_sheet(factor_data, group_neutral=False, by_group=False)
```

Key components:
- Information coefficient table
- IC time series plots
- IC histograms and QQ plots
- Monthly IC heatmap
- IC by group analysis (if by_group=True)

Sources: [alphalens/tears.py:348-406]()

### Turnover Tear Sheet

The turnover tear sheet analyzes the turnover properties of a factor, which is important for understanding trading costs.

```python
create_turnover_tear_sheet(factor_data, turnover_periods=None)
```

Key components:
- Turnover analysis table
- Top/bottom quantile turnover plots
- Factor rank auto-correlation plots

Sources: [alphalens/tears.py:410-485]()

### Full Tear Sheet

The full tear sheet combines returns, information, and turnover analysis into a comprehensive report.

```python
create_full_tear_sheet(factor_data, long_short=True, group_neutral=False, by_group=False)
```

This function calls the other tear sheet functions in sequence:
1. `plot_quantile_statistics_table`
2. `create_returns_tear_sheet`
3. `create_information_tear_sheet`
4. `create_turnover_tear_sheet`

Sources: [alphalens/tears.py:489-526]()

## Event Study Tear Sheets

### Event Returns Tear Sheet

The event returns tear sheet analyzes factor performance around specific events, showing average cumulative returns within a window before and after events.

```python
create_event_returns_tear_sheet(factor_data, returns, avgretplot=(5, 15), 
                               long_short=True, group_neutral=False, 
                               std_bar=True, by_group=False)
```

Key components:
- Quantile average cumulative return plots
- Optional per-quantile cumulative return plots with standard deviation bars
- Optional group-wise analysis

Sources: [alphalens/tears.py:530-632]()

### Event Study Tear Sheet

The event study tear sheet provides specialized analysis for studying the impact of specific events.

```python
create_event_study_tear_sheet(factor_data, returns, avgretplot=(5, 15), 
                             rate_of_ret=True, n_bars=50)
```

Key components:
- Event distribution plot
- Event returns analysis
- Quantile returns bar chart
- Quantile returns violin plot

Sources: [alphalens/tears.py:636-732]()

## Tear Sheet Implementation Details

```mermaid
flowchart TD
    A["Cleaned Factor Data"] --> B["Tear Sheet Function"]
    
    B --> C["Calculate<br>Performance Metrics"]
    C --> D["Generate<br>Statistical Tables"]
    C --> E["Create<br>Visualizations"]
    
    D --> F["GridFigure<br>Layout Management"]
    E --> F
    
    F --> G["Compose<br>Final Tear Sheet"]
    
    subgraph "Performance Calculations"
        C1["mean_return_by_quantile"]
        C2["factor_information_coefficient"]
        C3["factor_alpha_beta"]
        C4["quantile_turnover"]
        C5["factor_rank_autocorrelation"]
        C1 & C2 & C3 & C4 & C5 --> C
    end
    
    subgraph "Visualization Components"
        E1["plot_quantile_returns_bar"]
        E2["plot_information_table"]
        E3["plot_turnover_table"]
        E4["plot_quantile_returns_violin"]
        E5["plot_cumulative_returns"]
        E6["plot_ic_ts"]
        E1 & E2 & E3 & E4 & E5 & E6 --> E
    end
```

Sources: [alphalens/tears.py:62-732]()

## Common Parameters

The tear sheet functions share many common parameters that control the analysis and presentation:

| Parameter | Description | Used in |
|-----------|-------------|---------|
| `factor_data` | A MultiIndex DataFrame with factor values and forward returns | All tear sheets |
| `long_short` | Whether to compute metrics on a long-short portfolio basis | Most tear sheets |
| `group_neutral` | Whether to compute metrics on a group-neutral basis | Most tear sheets |
| `by_group` | Whether to display analyses separately for each group | Most tear sheets |
| `returns` | DataFrame with asset returns data | Event tear sheets |
| `avgretplot` | Tuple specifying pre and post event window size | Event tear sheets |
| `turnover_periods` | Periods to compute turnover analysis on | Turnover tear sheet |

Sources: [alphalens/tears.py:62-732]()

## Integration with Other Alphalens Components

```mermaid
flowchart TD
    A["utils.py<br>get_clean_factor_and_forward_returns"] --> B["Cleaned Factor Data"]
    
    B --> C["performance.py<br>Performance Metrics"]
    C --> D["tears.py<br>Tear Sheet Generation"]
    
    E["plotting.py<br>Visualization Functions"] --> D
    
    D --> F["Visual Reports"]
    
    subgraph "Tear Sheet Generation Process"
        B
        C
        D
        E
    end
    
    subgraph "Tear Sheet Types"
        G1["Summary Tear Sheet"]
        G2["Returns Tear Sheet"]
        G3["Information Tear Sheet"]
        G4["Turnover Tear Sheet"]
        G5["Full Tear Sheet"]
        G6["Event Returns Tear Sheet"]
        G7["Event Study Tear Sheet"]
        D --> G1 & G2 & G3 & G4 & G5 & G6 & G7
    end
```

Sources: [alphalens/tears.py:16-24](), [alphalens/tears.py:62-732]()

## Customization with Decorators

All tear sheet functions are decorated with `@plotting.customize`, which handles figure styling and ensures consistent visual presentation across all tear sheets.

Sources: [alphalens/tears.py:61](), [alphalens/tears.py:178](), [alphalens/tears.py:347](), [alphalens/tears.py:409](), [alphalens/tears.py:488](), [alphalens/tears.py:529](), [alphalens/tears.py:635]()

## Usage Example

To generate a comprehensive analysis of a factor:

```python
# First, prepare factor data using utils.get_clean_factor_and_forward_returns
factor_data = alphalens.utils.get_clean_factor_and_forward_returns(
    factor=factor_values,
    prices=price_data,
    periods=(1, 5, 10)
)

# Generate a full tear sheet
alphalens.tears.create_full_tear_sheet(
    factor_data,
    long_short=True,
    group_neutral=False,
    by_group=True
)
```

For event-specific analysis, use the event tear sheets:

```python
# For event analysis
alphalens.tears.create_event_study_tear_sheet(
    factor_data,
    returns=price_data,
    avgretplot=(5, 15)
)
```

Sources: [alphalens/tests/test_tears.py:242-268](), [alphalens/tests/test_tears.py:311-326]()

---

# Page: Usage Guides

# Usage Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [alphalens/examples/alphalens_tutorial_on_quantopian.ipynb](alphalens/examples/alphalens_tutorial_on_quantopian.ipynb)
- [alphalens/examples/tear_sheet_walk_through.ipynb](alphalens/examples/tear_sheet_walk_through.ipynb)

</details>



This guide provides practical instructions and workflows for using Alphalens to analyze alpha factors. It covers the complete process from data preparation through analysis and interpretation. The Usage Guides focus on practical application of Alphalens for factor research.

For API details about specific Alphalens modules, see the [API Reference](#5).

## Basic Workflow

The basic workflow for analyzing factors with Alphalens consists of three main steps:

1. **Data preparation**: Format factor and pricing data for analysis
2. **Analysis**: Generate various performance metrics and visualizations
3. **Interpretation**: Review results to evaluate factor effectiveness

```mermaid
flowchart TD
    A["Prepare Data"] --> B["Run Analysis"]
    B --> C["Interpret Results"]
    
    subgraph "Step 1: Data Preparation"
        A1["Factor Values"]
        A2["Price Data"]
        A3["Optional Group Data"]
        A1 --> A
        A2 --> A
        A3 --> A
    end
    
    subgraph "Step 2: Analysis"
        B1["Returns Analysis"]
        B2["Information Coefficient Analysis"]
        B3["Turnover Analysis"]
        B4["Group Analysis"]
        B --> B1
        B --> B2
        B --> B3
        B --> B4
    end
    
    subgraph "Step 3: Interpretation"
        C1["Factor Efficacy"]
        C2["Holding Period"]
        C3["Universe Segments"]
        C4["Implementation Strategy"]
        C --> C1
        C --> C2
        C --> C3
        C --> C4
    end
```

Sources: [README.rst:29-45](). [tear_sheet_walk_through.ipynb:416-436]()

## Data Preparation

### Required Inputs

Alphalens requires two primary inputs:

1. **Factor values**: A pandas Series with MultiIndex (timestamp, asset)
2. **Price data**: A pandas DataFrame with assets as columns and timestamps as index

An optional third input is **group data**, which allows for grouped analysis (e.g., by sector).

### Using get_clean_factor_and_forward_returns

The main data preparation function is `get_clean_factor_and_forward_returns`:

```mermaid
flowchart TD
    Input1["Factor Values"] --> Prep["get_clean_factor_and_forward_returns()"]
    Input2["Price Data"] --> Prep
    Input3["Optional Group Data"] --> Prep
    
    Prep --> Output["Processed Data"]
    
    subgraph "Important Parameters"
        P1["quantiles: Number of quantile buckets"]
        P2["periods: Forward return horizons"]
        P3["bins: Custom factor bins"]
        P4["groupby: Group identifier"]
        P5["binning_by_group: Apply binning within groups"]
    end
    
    Output --> Analysis["Tear Sheet Generation"]
```

Sources: [tear_sheet_walk_through.ipynb:434-476](). [alphalens_tutorial_on_quantopian.ipynb:226-251]()

### Key Parameters

- **quantiles**: Number of buckets to sort factor values into (default: 5)
- **periods**: Periods for computing forward returns (default: 1, 5, 10 days)
- **bins**: Alternative to quantiles, custom bin edges
- **groupby**: Group identifier for grouped analysis
- **binning_by_group**: Whether to compute quantiles for each group separately

### Expected Data Formats

```
# Example factor values format (MultiIndex Series):
                                factor_value
date       asset               
2020-01-02 Equity(24 [AAPL])   0.5
           Equity(62 [ABT])    1.2
           Equity(67 [ADSK])   -0.3
2020-01-03 Equity(24 [AAPL])   0.7
           Equity(62 [ABT])    0.9
           Equity(67 [ADSK])   -0.1

# Example price data format (DataFrame):
           Equity(24 [AAPL])  Equity(62 [ABT])  Equity(67 [ADSK])
2020-01-02            150.1             86.2              185.5
2020-01-03            151.2             85.7              186.1
2020-01-04            149.8             87.3              187.2
```

Sources: [tear_sheet_walk_through.ipynb:92-140](). [alphalens_tutorial_on_quantopian.ipynb:386-425]()

## Analysis Methods

Alphalens provides several tear sheet functions to analyze different aspects of a factor's performance.

### Tear Sheet Functions

```mermaid
flowchart TD
    Data["Processed Data"] --> CFTS["create_full_tear_sheet()"]
    
    CFTS --> ReturnsTS["create_returns_tear_sheet()"]
    CFTS --> InfoTS["create_information_tear_sheet()"]
    CFTS --> TurnoverTS["create_turnover_tear_sheet()"]
    CFTS --> SummaryTS["create_summary_tear_sheet()"]
    
    Data --> EventReturnsTS["create_event_returns_tear_sheet()"]
    Data --> EventStudyTS["create_event_study_tear_sheet()"]
    
    subgraph "Specific Analysis Functions"
        ReturnsTS --> ReturnAnalysis["- Quantile analysis\n- Average/cumulative returns\n- Return spread"]
        InfoTS --> ICAnalysis["- Information coefficient\n- Turnover analysis\n- Autocorrelation"]
        TurnoverTS --> TurnoverAnalysis["- Quantile turnover\n- Factor rank autocorrelation"]
        EventReturnsTS --> EventAnalysis["- Average event returns\n- Cumulative returns"]
    end
```

Sources: [README.rst:19-27](). [tear_sheet_walk_through.ipynb:599-607]()

### Core Tear Sheet Functions

1. **create_full_tear_sheet**: Generates a comprehensive analysis including returns, information coefficient, and turnover analysis
2. **create_returns_tear_sheet**: Analyzes factor returns by quantile
3. **create_information_tear_sheet**: Examines information coefficient and factor auto-correlation
4. **create_turnover_tear_sheet**: Analyzes factor stability and turnover
5. **create_summary_tear_sheet**: Provides a high-level summary of factor performance

### Event Study Functions

1. **create_event_returns_tear_sheet**: Analyzes returns around factor value events
2. **create_event_study_tear_sheet**: Performs detailed event studies around factor events

Sources: [tear_sheet_walk_through.ipynb:608-619]()

## Working with Results

### Returns Analysis

The returns analysis examines how assets in different factor quantiles perform over time, answering the question: "Does the factor effectively predict returns?"

Key metrics and visualizations:

1. **Mean Return by Quantile**: Shows average returns for each factor quantile
2. **Cumulative Returns**: Displays cumulative returns of factor quantiles over time
3. **Return Spread Plots**: Visualizes the spread between top and bottom quantiles

```
# Example interpretation:
- If higher factor values predict higher returns, top quantiles should show higher returns
- The spread between top and bottom quantiles indicates factor efficacy
- Consistent performance across time periods suggests factor stability
```

Sources: [tear_sheet_walk_through.ipynb:642-747]()

### Information Coefficient Analysis

Information Coefficient (IC) measures the correlation between factor values and forward returns, answering: "How well does the factor predict returns?"

Key metrics and visualizations:

1. **IC Mean**: Average correlation across time periods
2. **IC Time Series**: Shows how predictive power varies over time
3. **IC Histogram**: Distribution of Information Coefficient values

```
# Example interpretation:
- Consistent positive IC values indicate a predictive factor
- Higher absolute IC values suggest stronger predictive power
- IC volatility provides insight into factor stability
```

Sources: [tear_sheet_walk_through.ipynb:812-841]()

### Turnover Analysis

Turnover analysis examines how stable factor values are over time, helping to estimate trading costs.

Key metrics and visualizations:

1. **Quantile Turnover**: How often assets move between quantiles
2. **Factor Rank Autocorrelation**: Stability of factor ranks over time

```
# Example interpretation:
- Lower turnover suggests lower trading costs
- High autocorrelation indicates a more stable factor
- Turnover should be considered alongside returns when evaluating factors
```

Sources: [tear_sheet_walk_through.ipynb:859-880]()

## Advanced Usage

### Sector/Group Analysis

Alphalens can analyze factor performance within specific sectors or custom groups, which helps identify where a factor works best.

To enable sector analysis:

1. Provide a groupby parameter with sector data
2. Optionally provide group labels for easier interpretation

```python
# Example sector grouping
factor_data = alphalens.utils.get_clean_factor_and_forward_returns(
    factor=factor_values,
    prices=asset_prices,
    groupby=sector_values,  # Sector information
    groupby_labels=sector_names  # Optional sector names
)
```

Sources: [tear_sheet_walk_through.ipynb:60-84](). [alphalens_tutorial_on_quantopian.ipynb:332-356]()

### Custom Factor Analysis

For advanced factor analysis, you can use Alphalens' underlying functions directly for custom analysis.

Key functions for custom analysis:

1. **mean_return_by_quantile**: Calculate returns for each factor quantile
2. **compute_mean_returns_spread**: Calculate return spread between quantiles
3. **factor_information_coefficient**: Calculate information coefficient

```python
# Example custom analysis
import alphalens as al

# Calculate mean return by quantile
mean_ret_by_q, std_err = al.performance.mean_return_by_quantile(factor_data)

# Calculate quantile return spread
return_spread, spread_std = al.performance.compute_mean_returns_spread(
    mean_ret_by_q, top_quant=5, bottom_quant=1
)

# Calculate information coefficient
ic = al.performance.factor_information_coefficient(factor_data)
```

Sources: [tear_sheet_walk_through.ipynb:712-732](). [alphalens_tutorial_on_quantopian.ipynb:797-820]()

### Performance Considerations

For large datasets or long time periods, consider these performance optimizations:

1. **Use smaller time periods**: Analyze factor in smaller chunks
2. **Optimize universe**: Restrict analysis to relevant securities
3. **Use binning instead of quantiles**: Can be faster for large datasets
4. **Adjust forward return periods**: Fewer periods means faster computation

```python
# Example with optimizations
factor_data = alphalens.utils.get_clean_factor_and_forward_returns(
    factor=factor_values,
    prices=asset_prices,
    periods=(1, 5),  # Fewer periods
    quantiles=3,     # Fewer quantiles
    filter_zscore=10 # Filter extreme values
)
```

Sources: [alphalens_tutorial_on_quantopian.ipynb:375-390]()

## Practical Examples

### Example 1: Basic Factor Analysis

```mermaid
sequenceDiagram
    participant User
    participant Data as "Data Preparation"
    participant Alphalens as "Alphalens"
    participant Visualization as "Visualization"
    
    User->>Data: Prepare factor values
    User->>Data: Collect price data
    Data->>Alphalens: get_clean_factor_and_forward_returns()
    Alphalens->>Alphalens: Process data
    Alphalens->>Visualization: create_full_tear_sheet()
    Visualization->>User: Display analysis results
    User->>User: Evaluate factor effectiveness
```

Example workflow:

1. Prepare factor and price data
2. Use `get_clean_factor_and_forward_returns` to format data
3. Use `create_full_tear_sheet` to generate comprehensive analysis
4. Evaluate returns, IC, and turnover metrics to assess factor

Sources: [README.rst:32-45](). [tear_sheet_walk_through.ipynb:32-40]()

### Example 2: Sector Analysis

For analyzing how a factor performs across different sectors:

```mermaid
flowchart TD
    Factor["Factor Values"] --> Clean["get_clean_factor_and_forward_returns()"]
    Prices["Price Data"] --> Clean
    Sectors["Sector Data"] --> Clean
    
    Clean --> Tear["create_full_tear_sheet()"]
    
    Tear --> SectorReturns["Returns by Sector"]
    Tear --> SectorIC["IC by Sector"]
    
    subgraph "Interpretation"
        I1["Identify strongest sectors"]
        I2["Compare performance across sectors"]
        I3["Determine sector neutrality needs"]
    end
    
    SectorReturns --> I1
    SectorIC --> I2
    I1 --> I3
    I2 --> I3
```

Example workflow:

1. Prepare factor, price, and sector data
2. Include sector data when formatting with `get_clean_factor_and_forward_returns`
3. Generate tear sheets with sector analysis enabled
4. Identify sectors where the factor performs best
5. Decide whether to use sector neutralization in implementation

Sources: [tear_sheet_walk_through.ipynb:60-84](). [alphalens_tutorial_on_quantopian.ipynb:332-356]()

## Troubleshooting

### Common Issues

1. **Missing data warnings**: Ensure price data covers all factor dates plus the longest forward period
2. **NaN values in factor data**: Filter or handle missing values before analysis
3. **Memory issues with large datasets**: Use smaller date ranges or filter universe
4. **Unexpected factor behavior**: Check for look-ahead bias in factor calculation

### Data Quality Checks

Before running Alphalens, verify that:

- Factor values don't contain look-ahead bias
- Price data aligns with factor timestamps
- Group data (if used) covers all assets in factor data
- Forward return periods are appropriate for the factor

Sources: [tear_sheet_walk_through.ipynb:155-162](). [alphalens_tutorial_on_quantopian.ipynb:472-476]()

### Interpreting Warning Messages

| Warning Message | Likely Cause | Resolution |
|-----------------|--------------|------------|
| "X% entries from factor data were dropped" | Missing price data or NaN values | Ensure price data covers factor period plus max forward return |
| "max_loss exceeded" | Too many entries dropped | Adjust date range or increase max_loss parameter |
| "Factor is not monotonic in quantiles" | Factor values don't increase/decrease with quantiles | Check factor calculation logic |

Sources: [tear_sheet_walk_through.ipynb:446-474]()

## Best Practices

1. **Start simple**: Begin with `create_full_tear_sheet` before diving into specific analyses
2. **Use appropriate periods**: Choose forward return periods that match your intended holding period
3. **Compare multiple factors**: Use the same analysis parameters when comparing different factors
4. **Check for biases**: Examine performance across different market regimes and sectors
5. **Examine both returns and IC**: A good factor should show consistent positive IC and return spread
6. **Consider turnover**: Factor efficacy should be balanced against implementation costs

Sources: [tear_sheet_walk_through.ipynb:590-618](). [alphalens_tutorial_on_quantopian.ipynb:66-79]()

---

# Page: Basic Usage Workflow

# Basic Usage Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.rst](README.rst)
- [alphalens/examples/alphalens_tutorial_on_quantopian.ipynb](alphalens/examples/alphalens_tutorial_on_quantopian.ipynb)
- [alphalens/examples/tear_sheet_walk_through.ipynb](alphalens/examples/tear_sheet_walk_through.ipynb)

</details>



This page provides a step-by-step guide to using Alphalens for alpha factor analysis. Alphalens offers a streamlined workflow for evaluating predictive signals (alpha factors) in quantitative trading. This guide covers the basic workflow from data preparation to generating comprehensive factor tear sheets. For more detailed API information, see [API Reference](#5).

## Overview of the Workflow

The Alphalens workflow consists of five main steps:

1. **Prepare input data** - Format your factor values, pricing data, and optional grouping data
2. **Clean and process data** - Use Alphalens to compute forward returns and prepare analysis-ready data
3. **Calculate performance metrics** - Analyze factor effectiveness using various statistical measures
4. **Visualize results** - Generate plots to understand factor behavior
5. **Create tear sheets** - Generate comprehensive reports combining metrics and visualizations

Below is a visual representation of the basic workflow:

```mermaid
flowchart TD
    A["Raw Factor Data"] --> B["Data Preparation"]
    C["Price Data"] --> B
    D["Optional Group Data"] --> B
    
    B --> E["Clean and Process Data<br/>(get_clean_factor_and_forward_returns)"]
    E --> F["Calculate Performance Metrics<br/>(performance.py functions)"]
    
    F --> G["Visualize Results<br/>(plotting.py functions)"]
    F --> H["Generate Tear Sheets<br/>(tears.py functions)"]
    G --> H
```

Sources: [README.rst:31-46](), [alphalens/examples/tear_sheet_walk_through.ipynb:434-437]()

## Step 1: Prepare Input Data

Before using Alphalens, you need to prepare three types of data:

### Factor Data

This is your alpha factor or predictive signal that you want to evaluate. It should be in the form of a pandas Series indexed by date and asset:

- **Format**: `pd.Series` with MultiIndex (date, asset)
- **Values**: Numeric values representing the strength of your signal

### Price Data

This is the asset pricing data used to compute returns:

- **Format**: `pd.DataFrame` indexed by date with assets as columns
- **Values**: Asset prices (open, close, etc.)
- **Important**: The prices must represent the entry price available after factor observation and exit prices for forward return windows

### Optional Group Data (Sectors, Industries, etc.)

- **Format**: Dictionary mapping assets to group IDs or a Series with the same index as factor data
- **Purpose**: Enables group-based analysis to identify factor performance across different segments

Sources: [README.rst:31-42](), [alphalens/examples/tear_sheet_walk_through.ipynb:88-129](), [alphalens/examples/tear_sheet_walk_through.ipynb:400-429]()

## Step 2: Clean and Process Data

The key function for preparing data is `get_clean_factor_and_forward_returns()`:

```mermaid
flowchart LR
    A["Raw Factor<br/>Data"] --> D["get_clean_factor_and_forward_returns()"]
    B["Price<br/>Data"] --> D
    C["Group<br/>Data (Optional)"] --> D
    
    D --> E["Clean Factor Data<br/>with Forward Returns"]
    
    subgraph "Key Parameters"
    F["quantiles - # of factor buckets"]
    G["periods - forward return horizons"]
    H["bins - alternative to quantiles"]
    I["groupby - group mappings"]
    end
    
    F & G & H & I -.-> D
```

The output DataFrame contains:

| Column | Description |
|--------|-------------|
| `1D`, `5D`, `10D`, etc. | Forward returns for different periods |
| `factor` | Original factor value |
| `group` | Asset group if provided |
| `factor_quantile` | Quantile assignment of factor value |

Sources: [alphalens/examples/tear_sheet_walk_through.ipynb:434-437](), [alphalens/examples/tear_sheet_walk_through.ipynb:440-473]()

## Step 3: Calculate Performance Metrics

Once you have prepared your data, you can calculate various performance metrics using functions from `alphalens.performance`:

### Key Metrics

1. **Mean Return by Quantile**: Measures average returns for each factor quantile
   ```python
   mean_return_by_q, std_err = alphalens.performance.mean_return_by_quantile(factor_data)
   ```

2. **Factor Information Coefficient**: Measures correlation between factor values and subsequent returns
   ```python
   ic = alphalens.performance.factor_information_coefficient(factor_data)
   ```

3. **Factor Returns**: Simulates portfolio returns based on factor values
   ```python
   factor_returns = alphalens.performance.factor_returns(factor_data)
   ```

4. **Turnover Analysis**: Assesses factor stability over time
   ```python
   quantile_turnover = alphalens.performance.quantile_turnover(factor_data)
   ```

```mermaid
flowchart TD
    A["Cleaned Factor Data<br/>(from Step 2)"] --> B["Performance Metrics Calculation"]
    
    B --> C["Mean Returns by Quantile<br/>(mean_return_by_quantile)"]
    B --> D["Information Coefficient<br/>(factor_information_coefficient)"]
    B --> E["Cumulative Returns<br/>(cumulative_returns)"]
    B --> F["Quantile Turnover<br/>(quantile_turnover)"]
    B --> G["Factor Rank Autocorrelation<br/>(factor_rank_autocorrelation)"]
    
    C & D & E & F & G --> H["Analysis Results"]
```

Sources: [alphalens/examples/tear_sheet_walk_through.ipynb:599-621](), [alphalens/examples/tear_sheet_walk_through.ipynb:620-791]()

## Step 4: Visualize Results

Alphalens provides numerous plotting functions to visualize your factor's performance:

### Main Visualization Functions

1. **Quantile returns plots**: Show performance of different factor quantiles
   ```python
   alphalens.plotting.plot_quantile_returns_bar(mean_return_by_q)
   ```

2. **Information coefficient plots**: Visualize factor predictive power over time
   ```python
   alphalens.plotting.plot_information_coefficient(ic)
   ```

3. **Cumulative returns plots**: Show cumulative performance of the factor
   ```python
   alphalens.plotting.plot_cumulative_returns(factor_returns)
   ```

4. **Turnover plots**: Visualize factor stability
   ```python
   alphalens.plotting.plot_turnover_table(quantile_turnover)
   ```

```mermaid
flowchart LR
    A["Performance Metrics<br/>(from Step 3)"] --> B["Visualization Functions"]
    
    B --> C["Returns Plots"]
    B --> D["Information Coefficient Plots"]
    B --> E["Cumulative Returns Plots"]
    B --> F["Turnover Plots"]
    B --> G["Return Dispersion Plots"]
    
    C & D & E & F & G --> H["Visual Analysis"]
```

Sources: [alphalens/examples/tear_sheet_walk_through.ipynb:794-811]()

## Step 5: Generate Tear Sheets

For comprehensive analysis, Alphalens provides tear sheet functions that combine multiple metrics and visualizations:

### Main Tear Sheet Functions

1. **Full tear sheet**: Comprehensive analysis combining returns, IC, and turnover
   ```python
   alphalens.tears.create_full_tear_sheet(factor_data)
   ```

2. **Returns tear sheet**: Focus on factor returns analysis
   ```python
   alphalens.tears.create_returns_tear_sheet(factor_data)
   ```

3. **Information tear sheet**: Focus on information coefficient analysis
   ```python
   alphalens.tears.create_information_tear_sheet(factor_data)
   ```

4. **Turnover tear sheet**: Focus on factor turnover analysis
   ```python
   alphalens.tears.create_turnover_tear_sheet(factor_data)
   ```

```mermaid
flowchart TD
    A["Cleaned Factor Data<br/>(from Step 2)"] --> B["Tear Sheet Generation"]
    
    B --> C["create_returns_tear_sheet"]
    B --> D["create_information_tear_sheet"]
    B --> E["create_turnover_tear_sheet"]
    B --> F["create_summary_tear_sheet"]
    
    C & D & E & F --> G["create_full_tear_sheet"]
    
    G --> H["Factor Analysis Report"]
```

Sources: [README.rst:37-45]()

## Complete Example: Basic Workflow

Here's an end-to-end example of the basic Alphalens workflow:

1. **Import libraries**
   ```python
   import alphalens
   import pandas as pd
   import numpy as np
   ```

2. **Prepare data**
   - Obtain factor values as a Series with (date, asset) MultiIndex
   - Prepare pricing data as a DataFrame with dates as index and assets as columns
   - Optional: Prepare group/sector mappings

3. **Clean and process data**
   ```python
   factor_data = alphalens.utils.get_clean_factor_and_forward_returns(
       factor,              # Your factor values
       prices,              # Asset prices
       quantiles=5,         # Split factors into quintiles
       periods=(1, 5, 10),  # 1, 5, and 10 day forward returns
       groupby=groups,      # Optional group/sector data
       groupby_labels=group_names  # Optional group/sector names
   )
   ```

4. **Generate a comprehensive tear sheet**
   ```python
   alphalens.tears.create_full_tear_sheet(factor_data)
   ```

This simple workflow will provide a comprehensive analysis of your alpha factor, including:
- Returns analysis across factor quantiles
- Information coefficient analysis
- Turnover analysis
- Group-based analysis (if group data provided)

Sources: [README.rst:31-46](), [alphalens/examples/tear_sheet_walk_through.ipynb:452-460]()

## Common Pitfalls and Best Practices

Here are some common issues to watch out for:

1. **Lookahead bias**: Ensure your factor values don't incorporate future information. Factor values at time t should only use information available at time t.

2. **Price-factor alignment**: Make sure the prices used for computing returns are properly aligned with factor observation times. The price at index t should be the first available price after observing the factor at time t.

3. **Data quality**: Missing data, outliers, or inconsistent data can significantly impact your analysis. Always check for and handle these issues before analysis.

4. **Factor normalization**: Consider normalizing your factor values (e.g., by cross-sectional z-scoring) to make the analysis more robust and comparable across time.

5. **Group analysis**: When analyzing factors across different groups (sectors, industries), be mindful of the varying number of assets in each group, which can affect statistical significance.

Sources: [alphalens/examples/tear_sheet_walk_through.ipynb:105-162]()

## Next Steps

After mastering the basic workflow, you might want to explore:

- [Event Studies](#4.2) - Analysis of factor performance around specific events
- [Comparing Predictive Factors](#4.3) - Techniques for comparing different factors
- [Pyfolio Integration](#4.4) - Integrating Alphalens with portfolio analysis

For complete API reference, see the [API Reference](#5) section.

---

# Page: Event Studies

# Event Studies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [alphalens/examples/daily_factor_synthetic_data.ipynb](alphalens/examples/daily_factor_synthetic_data.ipynb)
- [alphalens/examples/event_study.ipynb](alphalens/examples/event_study.ipynb)
- [alphalens/examples/event_study_synthetic_data.ipynb](alphalens/examples/event_study_synthetic_data.ipynb)

</details>



Event studies in alphalens provide a powerful methodology to evaluate the impact of specific events on security prices. Unlike traditional cross-sectional factor analysis, event studies focus on analyzing the performance of securities following specific events, regardless of their relative ranking. This page explains how to conduct event studies using alphalens, including data preparation, analysis, and interpretation.

## Introduction to Event Studies

While alphalens is primarily designed to evaluate cross-sectional signals that rank multiple securities, it can also analyze how securities perform after specific events occur. An event study examines the price impact of events like price drops below a threshold, earnings announcements, or specific market conditions.

The key difference between an event study and standard factor analysis is:
- **Factor Analysis**: Evaluates a signal's ability to rank securities relative to each other
- **Event Study**: Examines absolute performance following specific events

```mermaid
flowchart TB
    A["Data Collection"] --> B["Event Definition"]
    B --> C["Data Preparation"]
    C --> D["Event Analysis"]
    D --> E["Result Interpretation"]
    
    subgraph "Event Study Process"
        B
        C
        D
    end
```

Sources: [alphalens/examples/event_study.ipynb:19-22]()

## Data Structure for Event Studies

For event studies, you need to prepare two main datasets:

1. **Events DataFrame**: Contains the event occurrences (marked with non-NaN values)
2. **Pricing DataFrame**: Contains the security prices used to calculate returns

The events DataFrame requires a specific structure:

```mermaid
flowchart TD
    A["Events DataFrame"] --> B["Date/Security Index"]
    A --> C["Non-NaN Values Only\nWhere Events Occur"]
    A --> D["Positive Values for Long\nNegative Values for Short"]
    
    E["Pricing DataFrame"] --> F["Contains Price Data\nfor All Securities"]
    E --> G["Must Include Prices for\nEntry and Exit Points"]
    
    H["get_clean_factor_and_forward_returns()"] --> I["Clean Factor Data\nwith Forward Returns"]
```

Sources: [alphalens/examples/event_study.ipynb:155-161](), [alphalens/examples/event_study.ipynb:215-222]()

## Setting Up an Event Study

To conduct an event study in alphalens, follow these steps:

1. **Define your event**: Determine the specific event you want to study
2. **Prepare your data**: Create events and pricing DataFrames
3. **Configure analysis parameters**: Set appropriate parameters for event studies
4. **Run the analysis**: Use alphalens functions to analyze event returns

### Data Preparation

The events DataFrame should be structured with dates as index and securities as columns. Mark events with non-NaN values and leave all other entries as NaN.

Example structure from the sample code:

```
date        asset
2015-06-02  ETFC     29.32
2015-06-03  CA       29.96
2015-06-04  LNT      29.64
            PWR      29.85
```

Sources: [alphalens/examples/event_study.ipynb:247-253]()

### Important Configuration Settings

For event studies, use these specific settings:

```python
# Don't filter events
filter_zscore = None

# Use only one bin/quantile
quantiles = None
bins = 1  # or bins = [-1000000, 1000000]

# Set long_short to False for event studies
long_short = False
```

Sources: [alphalens/examples/event_study.ipynb:314-317](), [alphalens/examples/event_study.ipynb:329-341](), [alphalens/examples/event_study.ipynb:352-360]()

## Analysis Pipeline

The following diagram illustrates the alphalens event study pipeline:

```mermaid
flowchart TB
    A["Events DataFrame"] --> C["get_clean_factor_and_forward_returns()"]
    B["Pricing DataFrame"] --> C
    C --> D["Clean Factor Data"]
    D --> E["create_event_study_tear_sheet()"]
    D --> F["create_event_returns_tear_sheet()"]
    E --> G["Visualization\nand Analysis"]
    F --> G
    
    subgraph "Key Parameters"
        H["quantiles=None\nbins=1\nfilter_zscore=None\nlong_short=False"]
    end
    
    C -.-> H
```

Sources: [alphalens/examples/event_study.ipynb:381-386](), [alphalens/examples/event_study_synthetic_data.ipynb:328-330]()

## Key Components for Event Studies

The following components are critical for event studies in alphalens:

| Component | Purpose | Key Parameters |
|-----------|---------|----------------|
| `get_clean_factor_and_forward_returns()` | Prepares data for analysis | `quantiles=None`, `bins=1`, `filter_zscore=None` |
| `create_event_returns_tear_sheet()` | Creates visualizations for event returns | `long_short=False` |
| `create_event_study_tear_sheet()` | Comprehensive event study analysis | `long_short=False` |

Sources: [alphalens/examples/event_study.ipynb:381-386](), [alphalens/examples/event_study.ipynb:397-466]()

## Example: Price Drop Event Study

The main example in the codebase shows a study of what happens to stocks whose price falls below $30. This illustrates a typical event study workflow:

1. Define the event (price falls below $30)
2. Create an events DataFrame marking these occurrences
3. Prepare pricing data for analysis
4. Run the event study analysis

```mermaid
flowchart LR
    A["1. Price Data"] --> B["2. Identify Events\n(price < $30)"]
    B --> C["3. Create Events DataFrame"]
    D["4. Pricing DataFrame\n(next day open prices)"] --> E["5. get_clean_factor_and_forward_returns()"]
    C --> E
    E --> F["6. create_event_study_tear_sheet()"]
    F --> G["Analysis Results"]
```

Sources: [alphalens/examples/event_study.ipynb:19-22](), [alphalens/examples/event_study.ipynb:247-253](), [alphalens/examples/event_study.ipynb:381-386]()

## Special Considerations for Event Studies

When conducting event studies with alphalens, remember these important considerations:

1. **Entry Timing**: The pricing data should reflect the next available price after an event is observed
2. **Look-Ahead Bias**: Ensure that prices used to calculate events are not used for returns calculation
3. **Single Bin/Quantile**: Always use a single bin or quantile (`bins=1` or `quantiles=1`) for event studies
4. **No Demeaning**: Set `long_short=False` to prevent return demeaning, which only makes sense for dollar-neutral portfolios
5. **Parameter Sensitivity**: Results may vary based on selected periods and other parameters

Sources: [alphalens/examples/event_study.ipynb:263-268](), [alphalens/examples/event_study.ipynb:329-341](), [alphalens/examples/event_study.ipynb:352-360]()

## Event Study Data Flow

This diagram shows the data flow for an event study in alphalens:

```mermaid
flowchart TD
    A["Raw Data"] --> B["Event Identification"]
    B --> C["Events DataFrame\n(only events marked)"]
    D["Price Data"] --> E["get_clean_factor_and_forward_returns()"]
    C --> E
    E --> F["factor_data"]
    F --> G1["create_event_returns_tear_sheet()"]
    F --> G2["create_event_study_tear_sheet()"]
    G1 --> H["Average Cumulative Return\nby Quantile"]
    G2 --> I["Comprehensive Event Analysis"]
```

Sources: [alphalens/examples/event_study.ipynb:381-386](), [alphalens/examples/event_study.ipynb:397-466]()

## Using Synthetic Data for Testing

For testing and understanding event studies, you can create synthetic data:

1. Generate synthetic price data with known patterns
2. Create an events DataFrame with marked events
3. Run the analysis to verify the expected behavior

This approach helps understand the library's functionality and validate your methodology before applying it to real data.

Sources: [alphalens/examples/event_study_synthetic_data.ipynb:20-21](), [alphalens/examples/event_study_synthetic_data.ipynb:234-271]()

## Relationship to Other Alphalens Components

Event studies leverage specific components of the alphalens library but with parameters tuned for event analysis rather than factor ranking.

```mermaid
flowchart TD
    A["alphalens Library"] --> B["Standard Factor Analysis"]
    A --> C["Event Studies"]
    
    B --> D["utils.get_clean_factor_and_forward_returns()"]
    C --> D
    
    D --> E["performance.py\n(Returns Calculation)"]
    E --> F1["tears.create_full_tear_sheet()"]
    E --> F2["tears.create_event_study_tear_sheet()"]
    
    F1 --> G["Standard Factor Analysis\n(Cross-sectional)"]
    F2 --> H["Event Study Analysis\n(Event-based)"]
    
    I["Key Differences"] --> J["quantiles/bins\nlong_short\nfilter_zscore"]
```

Sources: [alphalens/examples/event_study.ipynb:352-360](), [alphalens/examples/event_study.ipynb:381-386]()

## Common Pitfalls and Best Practices

### Pitfalls to Avoid

1. **Look-ahead bias**: Ensure events don't use future information
2. **Insufficient data**: Event studies need enough events for statistical significance
3. **Incorrect binning**: Using multiple bins in event studies can distort results
4. **Demeaning returns**: Setting `long_short=True` incorrectly applies demeaning

### Best Practices

1. Double-check event definitions to avoid biases
2. Use appropriate forward-looking periods based on the expected event impact
3. For small sample sizes, be cautious about interpreting results
4. Consider creating custom event studies for specific research questions

Sources: [alphalens/examples/event_study.ipynb:301-302](), [alphalens/examples/event_study.ipynb:352-360]()

## Conclusion

Event studies in alphalens provide a powerful way to analyze the impact of specific events on security prices. By using the appropriate configuration and understanding the data requirements, you can gain valuable insights into how markets react to particular conditions or events.

For more general information about factor analysis, see the [Basic Usage Workflow](#4.1) section. For comparing predictive factors, refer to the [Comparing Predictive Factors](#4.3) page.

---

# Page: Comparing Predictive Factors

# Comparing Predictive Factors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [alphalens/examples/predictive_vs_non-predictive_factor.ipynb](alphalens/examples/predictive_vs_non-predictive_factor.ipynb)

</details>



## Purpose and Scope

This document demonstrates how to use Alphalens to compare predictive and non-predictive factors in quantitative trading strategies. Understanding the differences between factors with genuine predictive power and those without is essential for building effective investment strategies. This guide shows how to set up comparisons, which metrics to analyze, and how to interpret the results.

For information about the basic Alphalens workflow, see [Basic Usage Workflow](#4.1). For specialized event-based analysis, see [Event Studies](#4.2).

## Understanding Factor Predictiveness

In quantitative finance, a factor is considered predictive if it consistently demonstrates a statistically significant relationship with future security returns. The ability to distinguish truly predictive factors from non-predictive ones (random noise) is fundamental for quantitative researchers.

### Characteristics of Predictive vs. Non-Predictive Factors

| Characteristic | Predictive Factors | Non-Predictive Factors |
|----------------|-------------------|------------------------|
| Information Coefficient (IC) | Statistically significant, consistently non-zero | Inconsistent, often near zero |
| Quantile Returns | Monotonic relationship with factor values | Random, non-monotonic pattern |
| Performance Consistency | Consistent across time periods | Highly variable, regime-dependent |
| Turnover Impact | Returns compensate for turnover costs | Returns insufficient for turnover costs |
| Factor Decay | Gradual decay in predictive power | Rapid or immediate decay |

## Comparison Workflow

The process for comparing predictive and non-predictive factors involves preparing both types of factors, analyzing them with identical metrics, and visually comparing the results.

```mermaid
graph TD
    A["Create Predictive Factor"] --> C["Data Preparation"]
    B["Create Non-Predictive Factor"] --> C
    C -->|"get_clean_factor_and_forward_returns()"| D["Cleaned Factor Data"]
    D --> E["Compute Performance Metrics"]
    E -->|"performance module functions"| F["Performance Results"]
    F --> G["Visualize Comparisons"]
    G -->|"plotting module functions"| H["Comparative Visualizations"]
    H --> I["Generate Tear Sheets"]
    I -->|"tears module functions"| J["Factor Comparison Report"]
```

## Key Metrics for Comparison

### Information Coefficient Analysis

The Information Coefficient (IC) measures the correlation between factor values and future returns. Alphalens provides several functions to analyze IC:

```mermaid
graph TD
    A["Factor Data"] --> B["Information Coefficient Analysis"]
    B -->|"factor_information_coefficient()"| C["Raw IC Values"]
    C --> D["Mean IC"]
    C --> E["IC Time Series"]
    C --> F["IC by Group"]
    
    D -->|"plot_ic_bar()"| G["Mean IC Bar Chart"]
    E -->|"plot_ic_ts()"| H["IC Time Series Plot"]
    F -->|"plot_ic_by_group()"| I["Group IC Heatmap"]
```

### Returns by Factor Quantile

Quantile analysis helps visualize whether higher factor values consistently lead to higher returns:

```mermaid
graph TD
    A["Factor Data"] --> B["Quantile Returns Analysis"]
    B -->|"mean_return_by_quantile()"| C["Quantile Return Data"]
    
    C -->|"plot_quantile_returns_bar()"| D["Quantile Returns Bar Chart"]
    C -->|"plot_quantile_returns_violin()"| E["Returns Distribution Violin Plot"]
    C -->|"plot_mean_quantile_returns_spread_time_series()"| F["Top-Bottom Quantile Spread"]
```

### Cumulative Factor Returns

Cumulative returns show how factor-based portfolios perform over time:

```mermaid
graph TD
    A["Factor Data"] --> B["Cumulative Returns Analysis"]
    B -->|"factor_returns()"| C["Factor Returns Data"]
    C -->|"plot_cumulative_returns()"| D["Cumulative Returns Plot"]
    B -->|"cumulative_returns_by_quantile()"| E["Quantile Returns Data"]
    E -->|"plot_cumulative_returns_by_quantile()"| F["Cumulative Returns by Quantile"]
```

## Visual Comparison of Predictive vs. Non-Predictive Factors

The following diagram illustrates typical visual differences between predictive and non-predictive factors:

```mermaid
graph TD
    subgraph "Predictive Factor Results"
        P1["IC: Consistently non-zero, p < 0.05"] 
        P2["Quantile Returns: Monotonic pattern"]
        P3["Cumulative Returns: Upward trend"]
        P4["IC Time Series: Consistent sign"]
        P5["Turnover vs Returns: Returns > Costs"]
    end
    
    subgraph "Non-Predictive Factor Results"
        N1["IC: Inconsistent, p > 0.05"]
        N2["Quantile Returns: Random pattern"]
        N3["Cumulative Returns: Flat/random walk"]
        N4["IC Time Series: Random sign changes"]
        N5["Turnover vs Returns: Returns < Costs"]
    end
```

## Implementation with Alphalens

### Step 1: Create Test Factors

To effectively compare predictive and non-predictive factors, create both a factor you believe has predictive power and a deliberately non-predictive factor (such as a random signal).

### Step 2: Process Factors with Identical Parameters

Use the same data preparation parameters to ensure a fair comparison:

```python
# Process both factors with identical parameters
pred_factor_data = alphalens.utils.get_clean_factor_and_forward_returns(
    factor=predictive_factor,
    prices=prices,
    quantiles=5,
    periods=(1, 5, 10)
)

non_pred_factor_data = alphalens.utils.get_clean_factor_and_forward_returns(
    factor=non_predictive_factor,
    prices=prices,
    quantiles=5,
    periods=(1, 5, 10)
)
```

### Step 3: Generate Tear Sheets for Both Factors

```python
# Generate tear sheets for comparative analysis
alphalens.tears.create_full_tear_sheet(pred_factor_data)
alphalens.tears.create_full_tear_sheet(non_pred_factor_data)
```

### Step 4: Compare Specific Metrics

For more targeted comparisons, analyze specific metrics:

```python
# Compare Information Coefficients
pred_ic = alphalens.performance.factor_information_coefficient(pred_factor_data)
non_pred_ic = alphalens.performance.factor_information_coefficient(non_pred_factor_data)

# Compare mean returns by quantile
pred_returns = alphalens.performance.mean_return_by_quantile(pred_factor_data)
non_pred_returns = alphalens.performance.mean_return_by_quantile(non_pred_factor_data)
```

## Interpreting Comparison Results

### Information Coefficient Analysis

- **Predictive Factor**: Shows consistent, statistically significant IC values over time with relatively tight confidence intervals
- **Non-Predictive Factor**: IC values hover around zero with wide confidence intervals and frequently changes sign

### Quantile Returns Analysis

- **Predictive Factor**: Demonstrates a clear monotonic relationship between quantiles and returns
- **Non-Predictive Factor**: Shows random or flat pattern across quantiles

### Cumulative Returns Interpretation

- **Predictive Factor**: Displays consistent upward trend in cumulative returns for long-short portfolios
- **Non-Predictive Factor**: Cumulative returns resemble a random walk with no clear trend

### Turnover Analysis

- **Predictive Factor**: Signal persists long enough that returns outweigh transaction costs
- **Non-Predictive Factor**: High turnover relative to returns, making implementation economically unfeasible

## Best Practices for Factor Comparison

1. **Use consistent time periods**: Compare factors over identical time periods to control for market regime effects
2. **Include a random factor baseline**: Always include a purely random factor as a control to benchmark against
3. **Test across different market regimes**: Factors that work only in specific regimes may not be genuinely predictive
4. **Consider transaction costs**: A factor might appear predictive until transaction costs are included
5. **Examine multiple metrics**: Don't rely on a single measurement; look at the complete picture
6. **Statistical significance**: Ensure your factor's performance is statistically significant relative to a non-predictive benchmark

## Example Notebook

The Alphalens repository includes an example notebook called `predictive_vs_non-predictive_factor.ipynb` that demonstrates this comparison process in detail. This notebook provides practical examples of how to implement the techniques described in this guide.

## Summary

Comparing predictive and non-predictive factors is an essential step in factor development and validation. By using Alphalens to analyze information coefficients, returns by quantile, cumulative returns, and turnover metrics, researchers can determine whether a factor has genuine predictive power or is merely capturing noise. This process helps allocate research resources efficiently and improves the overall quality of quantitative trading strategies.

---

# Page: Pyfolio Integration

# Pyfolio Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [alphalens/examples/intraday_factor.ipynb](alphalens/examples/intraday_factor.ipynb)
- [alphalens/examples/pyfolio_integration.ipynb](alphalens/examples/pyfolio_integration.ipynb)

</details>



This document explains how Alphalens integrates with Pyfolio to enable comprehensive factor and portfolio analysis. Alphalens provides functionality to simulate portfolio performance based on alpha factors and then transform those results into a format that can be analyzed with Pyfolio, a portfolio performance and risk analysis library.

## Overview

Alphalens can simulate the performance of a portfolio where alpha factor values are used to weight stocks. Once this portfolio is constructed, the simulation results can be exported to Pyfolio for further portfolio-level analysis, allowing users to evaluate their alpha factors in a realistic portfolio context.

The integration between these two libraries creates a powerful workflow:
1. Use Alphalens to analyze and validate alpha factors
2. Simulate factor-based portfolio performance in Alphalens
3. Export the results to Pyfolio for detailed portfolio analytics

Sources: [alphalens/examples/pyfolio_integration.ipynb:19-23]()

## Data Flow Architecture

```mermaid
flowchart TB
    subgraph "Alphalens Processing"
        A["Factor Data"] --> B["Clean Factor Data\n(get_clean_factor_and_forward_returns)"]
        B --> C["Factor Analysis\n(Alphalens Functions)"]
        C --> D["Portfolio Simulation\n(factor_returns, cumulative_returns)"]
        D --> E["Pyfolio Input Preparation\n(create_pyfolio_input)"]
    end
    
    subgraph "Pyfolio Analysis"
        E --> F["Portfolio Performance Metrics"]
        E --> G["Risk Analysis"]
        E --> H["Drawdown Analysis"]
    end
    
    style A fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
```

Sources: [alphalens/examples/pyfolio_integration.ipynb:19-23](), [alphalens/examples/pyfolio_integration.ipynb:646-655]()

## Key Integration Function

The main function that facilitates integration with Pyfolio is `create_pyfolio_input()` from the `alphalens.performance` module. This function takes the output of Alphalens' factor analysis and transforms it into the specific format required by Pyfolio.

```mermaid
flowchart TD
    A["create_pyfolio_input()"] --> B["Portfolio Returns"]
    A --> C["Portfolio Positions"]
    A --> D["Benchmark Returns"]
    
    subgraph "Input Parameters"
        E["factor_data"] --> A
        F["period"] --> A
        G["capital"] --> A
        H["long_short"] --> A
        I["group_neutral"] --> A
        J["equal_weight"] --> A
        K["quantiles"] --> A
        L["groups"] --> A
        M["benchmark_period"] --> A
    end
    
    B --> N["Pyfolio Analysis Functions"]
    C --> N
    D --> N
```

Sources: [alphalens/examples/pyfolio_integration.ipynb:646-655]()

### Function Parameters

The `create_pyfolio_input()` function accepts the following key parameters:

| Parameter | Description |
|-----------|-------------|
| `factor_data` | Processed factor data from `get_clean_factor_and_forward_returns()` |
| `period` | String representing the time period for returns calculation |
| `capital` | Initial capital for the portfolio simulation |
| `long_short` | Boolean indicating if the portfolio should be long-short |
| `group_neutral` | Boolean indicating if the portfolio should be sector/group neutral |
| `equal_weight` | Boolean indicating if the portfolio should be equal-weighted |
| `quantiles` | List of quantiles to use for the portfolio |
| `benchmark_period` | String representing the time period for benchmark returns |

Sources: [alphalens/examples/pyfolio_integration.ipynb:646-655]()

### Return Values

The function returns a tuple of three elements:

1. **Portfolio Returns**: Daily returns of the simulated portfolio
2. **Portfolio Positions**: Daily record of portfolio positions
3. **Benchmark Returns**: Daily returns of the benchmark (if specified)

These outputs are specifically formatted to be directly usable by Pyfolio's analysis functions.

## Integration Workflow

### 1. Prepare Factor Data

First, clean and process your factor data using Alphalens:

```
factor_data = alphalens.utils.get_clean_factor_and_forward_returns(
    factor,
    pricing,
    periods=(1, 3, 5),
    quantiles=5
)
```

### 2. Analyze Factor in Alphalens

Conduct initial factor analysis using Alphalens' functions to validate the factor's predictive power:

```
alphalens.tears.create_summary_tear_sheet(factor_data)
```

### 3. Prepare Data for Pyfolio

Transform the factor analysis results into Pyfolio-compatible format:

```
returns, positions, benchmark = alphalens.performance.create_pyfolio_input(
    factor_data,
    period='1D',
    capital=100000,
    long_short=True,
    equal_weight=True,
    quantiles=[1, 5]
)
```

### 4. Analyze in Pyfolio

Use the prepared data with Pyfolio's functions to analyze portfolio performance:

```
pyfolio.tears.create_returns_tear_sheet(returns)
```

Sources: [alphalens/examples/pyfolio_integration.ipynb:609-614](), [alphalens/examples/pyfolio_integration.ipynb:646-655](), [alphalens/examples/pyfolio_integration.ipynb:670-765]()

## Important Considerations

### Data Alignment

The pricing data passed to Alphalens must meet specific requirements to ensure valid analysis:

1. **Entry Price Requirement**: The pricing data must contain the entry price for assets, reflecting the next available price after a factor value was observed at a given timestamp.

2. **Lookahead Bias Prevention**: These prices must not be used in the calculation of the factor values for that time to prevent lookahead bias.

3. **Exit Price Requirement**: The pricing data must also contain the exit price for assets - for period 1, the price at the next timestamp will be used; for period 2, the price after 2 timestamps, and so on.

Sources: [alphalens/examples/pyfolio_integration.ipynb:143-150]()

### Timezone Handling

Pyfolio requires timestamps to be set to UTC timezone; otherwise, it will refuse to work:

```
pricing.index = pricing.index.tz_localize('UTC')
```

Sources: [alphalens/examples/pyfolio_integration.ipynb:184-196]()

## Sample Integration Implementation

Below is a diagram illustrating a complete workflow for integrating Alphalens with Pyfolio:

```mermaid
flowchart TD
    A["Raw Factor Data"] --> B["Data Preparation"]
    B --> C["Alphalens Analysis"]
    C --> D["Portfolio Simulation"]
    D --> E["Pyfolio Export"]
    E --> F["Portfolio Metrics Analysis"]
    
    subgraph "Data Preparation"
        B1["Load Price Data"] --> B2["Load Factor Data"]
        B2 --> B3["Localize Timezone to UTC"]
        B3 --> B4["get_clean_factor_and_forward_returns()"]
    end
    
    subgraph "Portfolio Simulation"
        D1["Select Top/Bottom Quantiles"] --> D2["create_pyfolio_input()"]
    end
    
    subgraph "Pyfolio Analysis"
        F1["Performance Metrics"] --> F2["Risk Metrics"]
        F2 --> F3["Drawdown Analysis"]
    end
    
    B ----> B1
    C ----> C1["create_summary_tear_sheet()"]
    D ----> D1
    E ----> E1["returns, positions, benchmark"]
    F ----> F1
```

Sources: [alphalens/examples/pyfolio_integration.ipynb:35-108](), [alphalens/examples/pyfolio_integration.ipynb:184-212](), [alphalens/examples/pyfolio_integration.ipynb:646-655](), [alphalens/examples/pyfolio_integration.ipynb:670-765]()

## Example Use Case: Mean Reversion Strategy

The example in the Alphalens documentation demonstrates analyzing a simple mean reversion factor (stocks that performed poorly in the last 5 days will have high rankings and vice versa). The workflow shows:

1. Creating the mean reversion factor based on 5-day price changes
2. Analyzing the factor with Alphalens
3. Creating Pyfolio inputs
4. Analyzing portfolio performance in Pyfolio

This analysis reveals useful metrics like:
- Annual returns
- Volatility 
- Sharpe ratio
- Drawdown periods
- Risk metrics

Sources: [alphalens/examples/pyfolio_integration.ipynb:119-132](), [alphalens/examples/pyfolio_integration.ipynb:670-765]()

## Related Functions

The integration between Alphalens and Pyfolio relies on three key functions in the Alphalens performance module:

1. `factor_returns()`: Simulates portfolio returns based on factor values
2. `cumulative_returns()`: Calculates cumulative returns from period returns
3. `create_pyfolio_input()`: Transforms the above into Pyfolio-compatible format

Understanding these functions is essential for effective integration between the two libraries.

Sources: [alphalens/examples/pyfolio_integration.ipynb:19-23]()

## Summary

Integrating Alphalens with Pyfolio provides a powerful workflow for factor development and portfolio analysis:

1. Develop and test alpha factors with Alphalens
2. Simulate portfolio performance based on those factors
3. Export to Pyfolio for comprehensive portfolio analysis

This integration bridges the gap between factor analysis and portfolio management, allowing researchers and practitioners to evaluate their factors in a realistic portfolio context.

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [alphalens/performance.py](alphalens/performance.py)
- [alphalens/plotting.py](alphalens/plotting.py)
- [alphalens/tears.py](alphalens/tears.py)
- [alphalens/utils.py](alphalens/utils.py)

</details>



## Overview

This page documents the main functions and classes that make up the Alphalens API. Alphalens is a Python library for analyzing and evaluating alpha factors (predictive signals) in quantitative trading strategies. This reference covers the key functionality provided by each module.

For a general overview of Alphalens, see [Overview](#1). For details on installation, see [Installation and Setup](#2).

## Module Structure

```mermaid
graph TD
    subgraph "Alphalens API"
        U["utils.py"]
        P["performance.py"]
        PL["plotting.py"]
        T["tears.py"]
        
        U --> P
        U --> PL
        P --> PL
        P --> T
        PL --> T
    end
    
    U -->|"Data preparation\nand cleaning"| D["Clean factor data"]
    P -->|"Compute performance\nmetrics"| M["Performance metrics"]
    PL -->|"Create visualizations"| V["Plots and charts"]
    T -->|"Generate comprehensive\nreports"| R["Tear sheets"]
```

Sources: [alphalens/utils.py:1-842](), [alphalens/performance.py:1-1166](), [alphalens/plotting.py:1-934](), [alphalens/tears.py:1-733]()

## Utils Module API

The `utils` module provides functions for data preparation, cleaning, and basic data manipulation required for alpha factor analysis.

### Key Functions

#### `get_clean_factor_and_forward_returns()`

```python
get_clean_factor_and_forward_returns(factor, prices, groupby=None, 
                                    binning_by_group=False, quantiles=5, 
                                    bins=None, periods=(1, 5, 10), 
                                    filter_zscore=20, groupby_labels=None, 
                                    max_loss=0.35, zero_aware=False, 
                                    cumulative_returns=True)
```

Formats factor data, pricing data, and group mappings into a MultiIndex DataFrame suitable for Alphalens analysis.

**Parameters:**
- `factor`: Factor values MultiIndex Series (date, asset)
- `prices`: Asset pricing DataFrame
- `groupby`: Group mappings for assets
- `binning_by_group`: Whether to compute quantile buckets separately by group
- `quantiles`: Number of quantile buckets or custom quantile values
- `bins`: Number of equal-width bins or custom bin edges
- `periods`: Periods to compute forward returns
- `filter_zscore`: Removes outliers beyond specified z-score
- `groupby_labels`: Display names for groups
- `max_loss`: Maximum allowable data loss
- `zero_aware`: Whether to compute quantiles separately for positive/negative values
- `cumulative_returns`: Whether to compute cumulative or single-period returns

**Returns:**
- MultiIndex DataFrame with factor data, forward returns, quantile assignments, and optional group info

Sources: [alphalens/utils.py:665-841]()

#### `compute_forward_returns()`

```python
compute_forward_returns(factor, prices, periods=(1, 5, 10), 
                       filter_zscore=None, cumulative_returns=True)
```

Computes N-period forward returns for each asset in the factor data.

**Parameters:**
- `factor`: Factor values MultiIndex Series
- `prices`: Asset pricing DataFrame
- `periods`: Periods to compute forward returns
- `filter_zscore`: Removes outliers
- `cumulative_returns`: Whether to compute cumulative or single-period returns

**Returns:**
- DataFrame with forward returns columns

Sources: [alphalens/utils.py:216-343]()

#### `quantize_factor()`

```python
quantize_factor(factor_data, quantiles=5, bins=None, by_group=False, 
               no_raise=False, zero_aware=False)
```

Assigns quantile or bin labels to factor values.

**Parameters:**
- `factor_data`: Factor data DataFrame
- `quantiles`: Number of quantile buckets or custom quantile values
- `bins`: Number of equal-width bins or custom bin edges
- `by_group`: Whether to compute quantiles separately for each group
- `no_raise`: Suppress exceptions
- `zero_aware`: Whether to compute quantiles separately for positive/negative values

**Returns:**
- Series with factor quantile/bin assignments

Sources: [alphalens/utils.py:84-170]()

## Performance Module API

The `performance` module provides functions for calculating various performance metrics for alpha factors.

### Information Coefficient Functions

#### `factor_information_coefficient()`

```python
factor_information_coefficient(factor_data, group_adjust=False, by_group=False)
```

Computes the Spearman Rank Correlation between factor values and forward returns.

**Parameters:**
- `factor_data`: Factor data DataFrame
- `group_adjust`: Whether to demean returns by group
- `by_group`: Whether to compute IC separately by group

**Returns:**
- DataFrame with Information Coefficient values

Sources: [alphalens/performance.py:28-74]()

#### `mean_information_coefficient()`

```python
mean_information_coefficient(factor_data, group_adjust=False, 
                            by_group=False, by_time=None)
```

Computes mean IC values by specified groupings.

**Parameters:**
- `factor_data`: Factor data DataFrame
- `group_adjust`: Whether to demean returns by group
- `by_group`: Whether to compute IC separately by group
- `by_time`: Time window for aggregation

**Returns:**
- DataFrame with mean IC values

Sources: [alphalens/performance.py:77-126]()

### Returns Analysis Functions

#### `mean_return_by_quantile()`

```python
mean_return_by_quantile(factor_data, by_date=False, by_group=False, 
                       demeaned=True, group_adjust=False)
```

Computes mean returns for factor quantiles.

**Parameters:**
- `factor_data`: Factor data DataFrame
- `by_date`: Whether to compute returns separately by date
- `by_group`: Whether to compute returns separately by group
- `demeaned`: Whether to compute demeaned returns
- `group_adjust`: Whether to demean returns by group

**Returns:**
- Mean returns and standard error by quantile

Sources: [alphalens/performance.py:453-517]()

#### `factor_returns()`

```python
factor_returns(factor_data, demeaned=True, group_adjust=False, 
              equal_weight=False, by_asset=False)
```

Computes returns for a portfolio weighted by factor values.

**Parameters:**
- `factor_data`: Factor data DataFrame
- `demeaned`: Whether to demean factor weights
- `group_adjust`: Whether to neutralize by group
- `equal_weight`: Whether to equal-weight positions
- `by_asset`: Whether to return asset-level returns

**Returns:**
- DataFrame with portfolio returns

Sources: [alphalens/performance.py:208-255]()

### Turnover Analysis Functions

#### `quantile_turnover()`

```python
quantile_turnover(quantile_factor, quantile, period=1)
```

Computes proportion of assets that moved into or out of a factor quantile.

**Parameters:**
- `quantile_factor`: Series with factor quantile assignments
- `quantile`: Quantile to analyze
- `period`: Number of periods over which to calculate turnover

**Returns:**
- Series with turnover values for the quantile

Sources: [alphalens/performance.py:568-598]()

#### `factor_rank_autocorrelation()`

```python
factor_rank_autocorrelation(factor_data, period=1)
```

Computes autocorrelation of factor ranks over time.

**Parameters:**
- `factor_data`: Factor data DataFrame
- `period`: Periods to lag for autocorrelation calculation

**Returns:**
- Series with autocorrelation values

Sources: [alphalens/performance.py:601-639]()

### Portfolio Simulation Functions

#### `create_pyfolio_input()`

```python
create_pyfolio_input(factor_data, period, capital=None, long_short=True, 
                    group_neutral=False, equal_weight=False, quantiles=None, 
                    groups=None, benchmark_period='1D')
```

Creates portfolio performance data for analysis with Pyfolio.

**Parameters:**
- `factor_data`: Factor data DataFrame
- `period`: Forward return period to use
- `capital`: Portfolio capital amount
- `long_short`: Whether to create a dollar-neutral portfolio
- `group_neutral`: Whether to create a group-neutral portfolio
- `equal_weight`: Whether to equal-weight positions
- `quantiles`: Specific quantiles to include
- `groups`: Specific groups to include
- `benchmark_period`: Period for benchmark returns

**Returns:**
- Returns, positions, and benchmark data for Pyfolio

Sources: [alphalens/performance.py:1008-1166]()

## Data Flow Process

```mermaid
flowchart TD
    F["Raw Factor Data"] --> U["utils.get_clean_factor_and_forward_returns()"]
    P["Asset Prices"] --> U
    G["Optional Group Data"] --> U
    
    U --> C["Clean Factor Data"]
    
    C --> IC["performance.factor_information_coefficient()"]
    C --> R["performance.mean_return_by_quantile()"]
    C --> FR["performance.factor_returns()"]
    C --> TO["performance.quantile_turnover()"]
    
    IC --> PIC["plotting.plot_ic_ts()"]
    R --> PR["plotting.plot_quantile_returns_bar()"]
    FR --> PFR["plotting.plot_cumulative_returns()"]
    TO --> PTO["plotting.plot_top_bottom_quantile_turnover()"]
    
    PIC & PR & PFR & PTO --> TF["tears.create_full_tear_sheet()"]
```

Sources: [alphalens/utils.py:665-841](), [alphalens/performance.py:28-1166](), [alphalens/plotting.py:133-933](), [alphalens/tears.py:488-527]()

## Plotting Module API

The `plotting` module provides functions for visualizing alpha factor performance.

### Plot Customization Functions

#### `customize()`

```python
@customize
def plot_function():
    ...
```

Decorator that sets plotting context and style during function call.

Sources: [alphalens/plotting.py:34-48]()

#### `plotting_context()`

```python
plotting_context(context='notebook', font_scale=1.5, rc=None)
```

Creates Alphalens default plotting style context.

**Parameters:**
- `context`: Seaborn context name
- `font_scale`: Font scaling factor
- `rc`: Config flags

**Returns:**
- Seaborn plotting context

Sources: [alphalens/plotting.py:51-92]()

### Visualization Functions

#### `plot_returns_table()`

```python
plot_returns_table(alpha_beta, mean_ret_quantile, mean_ret_spread_quantile)
```

Plots a table of returns analysis.

Sources: [alphalens/plotting.py:134-147]()

#### `plot_quantile_returns_bar()`

```python
plot_quantile_returns_bar(mean_ret_by_q, by_group=False, ylim_percentiles=None, ax=None)
```

Plots mean returns for factor quantiles.

Sources: [alphalens/plotting.py:341-409]()

#### `plot_cumulative_returns()`

```python
plot_cumulative_returns(factor_returns, period, freq=None, title=None, ax=None)
```

Plots cumulative returns of a factor-weighted portfolio.

Sources: [alphalens/plotting.py:714-757]()

#### `plot_information_table()`

```python
plot_information_table(ic_data)
```

Plots a table of information coefficient statistics.

Sources: [alphalens/plotting.py:166-179]()

## Tears Module API

The `tears` module provides functions for generating comprehensive factor analysis tear sheets.

### Tear Sheet Functions

#### `create_full_tear_sheet()`

```python
create_full_tear_sheet(factor_data, long_short=True, group_neutral=False, by_group=False)
```

Creates a comprehensive tear sheet for analyzing a factor.

**Parameters:**
- `factor_data`: Factor data DataFrame
- `long_short`: Whether to analyze as a long-short portfolio
- `group_neutral`: Whether to analyze as group-neutral
- `by_group`: Whether to display analysis by group

Sources: [alphalens/tears.py:488-527]()

#### `create_returns_tear_sheet()`

```python
create_returns_tear_sheet(factor_data, long_short=True, group_neutral=False, by_group=False)
```

Creates a tear sheet focused on returns analysis.

Sources: [alphalens/tears.py:178-345]()

#### `create_information_tear_sheet()`

```python
create_information_tear_sheet(factor_data, group_neutral=False, by_group=False)
```

Creates a tear sheet focused on information analysis.

Sources: [alphalens/tears.py:347-406]()

#### `create_turnover_tear_sheet()`

```python
create_turnover_tear_sheet(factor_data, turnover_periods=None)
```

Creates a tear sheet for turnover analysis.

Sources: [alphalens/tears.py:409-485]()

#### `create_summary_tear_sheet()`

```python
create_summary_tear_sheet(factor_data, long_short=True, group_neutral=False)
```

Creates a small summary tear sheet with key metrics.

Sources: [alphalens/tears.py:61-176]()

## Helper Classes

### `GridFigure`

```python
class GridFigure(object)
```

Helper class for creating grid plots in tear sheets.

**Methods:**
- `__init__(rows, cols)`: Initialize with grid dimensions
- `next_row()`: Get the next row for plotting
- `next_cell()`: Get the next cell for plotting
- `close()`: Close the figure

Sources: [alphalens/tears.py:26-59]()

## Common Parameter Patterns

Many functions in Alphalens share common parameters:

| Parameter | Description |
|-----------|-------------|
| `factor_data` | MultiIndex DataFrame containing factor values, forward returns, quantile assignments |
| `long_short` | Whether to analyze as a dollar-neutral long-short portfolio |
| `group_neutral` | Whether to analyze with group neutralization |
| `by_group` | Whether to compute metrics separately for each group |
| `periods` | Forward return periods to analyze (e.g., '1D', '5D', '10D') |
| `quantiles` | Number of equal-sized quantile buckets or custom quantile values |
| `bins` | Number of equal-width bins or custom bin edges |

Sources: [alphalens/utils.py:665-841](), [alphalens/performance.py:28-1166](), [alphalens/tears.py:488-527]()

## Tear Sheet Generation Process

```mermaid
flowchart TD
    F["Clean Factor Data"] --> TS["tears.py"]
    
    TS --> RT["create_returns_tear_sheet()"]
    TS --> IT["create_information_tear_sheet()"] 
    TS --> TT["create_turnover_tear_sheet()"]
    
    RT --> QS["Plot Quantile Statistics"]
    RT --> CR["Plot Cumulative Returns"]
    RT --> QR["Plot Quantile Returns"]
    
    IT --> IC["Plot Information Coefficient"]
    IT --> ICH["Plot IC Histograms"]
    IT --> ICM["Plot Monthly IC Heatmap"]
    
    TT --> AT["Plot Autocorrelation"]
    TT --> QT["Plot Quantile Turnover"]
    
    QS & CR & QR & IC & ICH & ICM & AT & QT --> FT["create_full_tear_sheet()"]
```

Sources: [alphalens/tears.py:61-733]()

## Example Usage

The typical workflow using the Alphalens API follows these steps:

1. Prepare factor and price data
2. Use `get_clean_factor_and_forward_returns()` to create analysis data
3. Either:
   - Call individual performance and plotting functions to analyze specific aspects
   - Use one of the tear sheet functions to generate comprehensive reports

```python
# Example workflow (pseudocode)
factor_data = alphalens.utils.get_clean_factor_and_forward_returns(
    factor=factor_values,
    prices=asset_prices,
    periods=(1, 5, 10),
    quantiles=5
)

# For comprehensive analysis
alphalens.tears.create_full_tear_sheet(factor_data)

# For specific metrics
ic = alphalens.performance.factor_information_coefficient(factor_data)
alphalens.plotting.plot_ic_ts(ic)
```

Sources: [alphalens/utils.py:665-841](), [alphalens/tears.py:488-527]()

---

# Page: utils Module API

# utils Module API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [alphalens/utils.py](alphalens/utils.py)

</details>



## Overview

The `utils` module is a foundational component of the Alphalens library, providing essential functionality for alpha factor data preparation, cleaning, and transformation. This module serves as the entry point for the factor analysis pipeline, converting raw factor and price data into a structured format that can be used by other Alphalens components.

For detailed information on how the prepared data is used for performance metrics calculation, see [Performance Metrics Calculation](#3.2). For understanding how the entire factor analysis pipeline works, see [Basic Usage Workflow](#4.1).

## Module Structure

```mermaid
graph TD
    A["Raw Inputs"] --> B["Data Preparation"]
    A --> |"factor data"| C["get_clean_factor_and_forward_returns()"]
    A --> |"price data"| C
    A --> |"groupby data"| C
    
    C --> D["compute_forward_returns()"]
    C --> E["get_clean_factor()"]
    
    E --> F["quantize_factor()"]
    
    D --> G["Timing Utilities"]
    G --> G1["infer_trading_calendar()"]
    G --> G2["diff_custom_calendar_timedeltas()"]
    G --> G3["add_custom_calendar_timedelta()"]
    
    C --> H["Cleaned Factor Data"]
    H --> |"Used by"| I["performance.py"]
    H --> |"Used by"| J["tears.py"]
    
    K["Helper Functions"] --> K1["demean_forward_returns()"]
    K --> K2["print_table()"]
    K --> K3["get_forward_returns_columns()"]
    K --> K4["rate_of_return()"]
    K --> K5["std_conversion()"]
    K --> K6["timedelta_to_string()"]
```

Sources: [alphalens/utils.py:665-841](), [alphalens/utils.py:215-343](), [alphalens/utils.py:84-170](), [alphalens/utils.py:173-213]()

## Key Components

### 1. Data Preparation Functions

The core function in the utils module is `get_clean_factor_and_forward_returns()`, which prepares and processes factor and price data for analysis.

```mermaid
graph TD
    A["get_clean_factor_and_forward_returns()"] --> B["compute_forward_returns()"]
    A --> C["get_clean_factor()"]
    
    B --> D["Calculate forward returns"]
    B --> E["Handle outliers"]
    B --> F["Format returns data"]
    
    C --> G["Merge factor and returns"]
    C --> H["Add groupby information"]
    C --> I["quantize_factor()"]
    I --> J["Bin factor values into quantiles"]
    
    A --> K["Cleaned Factor Data with Forward Returns"]
```

Sources: [alphalens/utils.py:665-841](), [alphalens/utils.py:215-343](), [alphalens/utils.py:453-663]()

#### get_clean_factor_and_forward_returns

**Purpose**: Formats factor data, pricing data, and group mappings into a DataFrame suitable for Alphalens analysis.

**Parameters**:
- `factor`: MultiIndex Series with factor values
- `prices`: DataFrame with pricing data
- `groupby`: Optional group mappings
- `binning_by_group`: Whether to compute quantiles by group
- `quantiles`: Number of quantile buckets
- `bins`: Number of bins for factor bucketing
- `periods`: Periods for forward returns calculation
- `filter_zscore`: Filter for outlier returns
- `groupby_labels`: Display names for groups
- `max_loss`: Maximum factor data loss allowed
- `zero_aware`: Whether to handle positive/negative signals separately
- `cumulative_returns`: Whether to use cumulative returns

**Returns**: DataFrame with factor values, forward returns, quantiles, and groups.

Sources: [alphalens/utils.py:665-841]()

#### compute_forward_returns

**Purpose**: Calculates forward returns for specified periods for each asset.

**Parameters**:
- `factor`: MultiIndex Series with factor values
- `prices`: DataFrame with pricing data
- `periods`: Periods to compute returns for
- `filter_zscore`: Filter for outlier returns
- `cumulative_returns`: Whether to use cumulative returns

**Returns**: DataFrame with forward returns for each period.

Sources: [alphalens/utils.py:215-343]()

#### get_clean_factor

**Purpose**: Formats factor data, forward returns, and group mappings into a structured DataFrame.

**Parameters**: Similar to `get_clean_factor_and_forward_returns` but requires pre-computed forward returns.

**Returns**: DataFrame with factor values, forward returns, quantiles, and groups.

Sources: [alphalens/utils.py:453-663]()

### 2. Factor Quantization Function

#### quantize_factor

**Purpose**: Converts continuous factor values into discrete quantiles or bins.

**Parameters**:
- `factor_data`: DataFrame with factor data
- `quantiles`: Number of quantile buckets
- `bins`: Number of bins for factor bucketing
- `by_group`: Whether to compute quantiles by group
- `no_raise`: Whether to suppress exceptions
- `zero_aware`: Whether to handle positive/negative signals separately

**Returns**: Series with factor quantile values.

Sources: [alphalens/utils.py:84-170]()

### 3. Trading Calendar Functions

#### infer_trading_calendar

**Purpose**: Determines the trading calendar from factor and price data.

**Parameters**:
- `factor_idx`: DatetimeIndex of factor data
- `prices_idx`: DatetimeIndex of price data

**Returns**: Custom business day calendar object.

Sources: [alphalens/utils.py:173-213]()

#### diff_custom_calendar_timedeltas

**Purpose**: Computes the difference between two timestamps considering a custom calendar.

**Parameters**:
- `start`: Starting timestamp
- `end`: Ending timestamp
- `freq`: Calendar frequency (CustomBusinessDay, Day, or BusinessDay)

**Returns**: Timedelta between timestamps.

Sources: [alphalens/utils.py:994-1039]()

### 4. Data Transformation Functions

#### demean_forward_returns

**Purpose**: Normalizes returns relative to mean period-wise returns.

**Parameters**:
- `factor_data`: DataFrame with factor data and returns
- `grouper`: Optional grouping for normalization

**Returns**: DataFrame with normalized returns.

Sources: [alphalens/utils.py:379-416]()

#### rate_of_return

**Purpose**: Converts returns to a standardized rate for the specified base period.

**Parameters**:
- `period_ret`: DataFrame with returns
- `base_period`: Base period for standardization

**Returns**: DataFrame with standardized returns.

Sources: [alphalens/utils.py:844-869]()

#### std_conversion

**Purpose**: Standardizes standard deviation or error values.

**Parameters**:
- `period_std`: DataFrame with standard deviations
- `base_period`: Base period for standardization

**Returns**: DataFrame with standardized values.

Sources: [alphalens/utils.py:872-895]()

### 5. Helper and Miscellaneous Functions

#### print_table

**Purpose**: Pretty-prints a pandas DataFrame or Series.

**Parameters**:
- `table`: DataFrame or Series to print
- `name`: Optional table name
- `fmt`: Optional formatting string

Sources: [alphalens/utils.py:419-450]()

#### get_forward_returns_columns

**Purpose**: Identifies columns containing forward returns.

**Parameters**:
- `columns`: Column names to check
- `require_exact_day_multiple`: Whether to require exact day multiples

**Returns**: Filtered list of forward returns columns.

Sources: [alphalens/utils.py:898-918]()

#### timedelta_to_string

**Purpose**: Converts a pandas Timedelta to a string format.

**Parameters**:
- `timedelta`: Timedelta to convert

**Returns**: String representation of the timedelta.

Sources: [alphalens/utils.py:921-951]()

## Data Flow and Usage

The following diagram illustrates how data flows through the `utils` module and how it interfaces with other components of Alphalens:

```mermaid
flowchart TD
    A["Raw Factor Data"] --> B["get_clean_factor_and_forward_returns()"]
    C["Price Data"] --> B
    D["Optional Group Data"] --> B
    
    B --> E["compute_forward_returns()"]
    B --> F["get_clean_factor()"]
    F --> G["quantize_factor()"]
    
    E --> H["Cleaned Factor Data"]
    G --> H
    
    H --> I["Performance Analysis"]
    I --> I1["factor_information_coefficient()"]
    I --> I2["mean_return_by_quantile()"]
    
    H --> J["Plotting"]
    J --> J1["plot_quantile_returns()"]
    J --> J2["plot_ic_ts()"]
    
    H --> K["Tears"]
    K --> K1["create_full_tear_sheet()"]
    K --> K2["create_returns_tear_sheet()"]
```

Sources: [alphalens/utils.py:665-841](), [alphalens/utils.py:215-343](), [alphalens/utils.py:84-170]()

## Input and Output Data Format

The `utils` module expects input data in specific formats and produces a consistent output format used throughout Alphalens.

### Input Format Requirements

#### Factor Data
```
-----------------------------------
    date    |    asset   |
-----------------------------------
            |   AAPL     |   0.5
            -----------------------
            |   BA       |  -1.1
            -----------------------
2014-01-01  |   CMG      |   1.7
            -----------------------
            |   DAL      |  -0.1
            -----------------------
            |   LULU     |   2.7
            -----------------------
```

#### Price Data
```
----------------------------------------------------
            | AAPL |  BA  |  CMG  |  DAL  |  LULU  |
----------------------------------------------------
   Date     |      |      |       |       |        |
----------------------------------------------------
2014-01-01  |605.12| 24.58|  11.72| 54.43 |  37.14 |
----------------------------------------------------
2014-01-02  |604.35| 22.23|  12.21| 52.78 |  33.63 |
----------------------------------------------------
2014-01-03  |607.94| 21.68|  14.36| 53.94 |  29.37 |
----------------------------------------------------
```

### Output Format

```
-------------------------------------------------------------------
          |       | 1D  | 5D  | 10D  |factor|group|factor_quantile
-------------------------------------------------------------------
   date   | asset |     |     |      |      |     |
-------------------------------------------------------------------
          | AAPL  | 0.09|-0.01|-0.079|  0.5 |  G1 |      3
          --------------------------------------------------------
          | BA    | 0.02| 0.06| 0.020| -1.1 |  G2 |      5
          --------------------------------------------------------
2014-01-01| CMG   | 0.03| 0.09| 0.036|  1.7 |  G2 |      1
          --------------------------------------------------------
          | DAL   |-0.02|-0.06|-0.029| -0.1 |  G3 |      5
          --------------------------------------------------------
          | LULU  |-0.03| 0.05|-0.009|  2.7 |  G1 |      2
          --------------------------------------------------------
```

Sources: [alphalens/utils.py:665-841]()

## Common Usage Patterns

1. **Basic Factor Analysis**:
   ```python
   factor_data = alphalens.utils.get_clean_factor_and_forward_returns(
       factor=factor_values,
       prices=asset_prices,
       periods=(1, 5, 10)
   )
   ```

2. **Group-based Analysis**:
   ```python
   factor_data = alphalens.utils.get_clean_factor_and_forward_returns(
       factor=factor_values,
       prices=asset_prices,
       groupby=sector_codes,
       binning_by_group=True,
       periods=(1, 5, 10)
   )
   ```

3. **Custom Binning**:
   ```python
   factor_data = alphalens.utils.get_clean_factor_and_forward_returns(
       factor=factor_values,
       prices=asset_prices,
       bins=[-5, -2, 0, 2, 5],
       periods=(1, 5, 10)
   )
   ```

4. **Zero-Aware Analysis** (for long-short signals):
   ```python
   factor_data = alphalens.utils.get_clean_factor_and_forward_returns(
       factor=factor_values,
       prices=asset_prices,
       quantiles=6,
       zero_aware=True,
       periods=(1, 5, 10)
   )
   ```

## Error Handling

The module provides custom exceptions and detailed error messages to help diagnose issues:

1. **NonMatchingTimezoneError**: Raised when factor and prices have different timezones
2. **MaxLossExceededError**: Raised when the percentage of dropped data exceeds the specified threshold
3. **Non-Unique Bin Edges Error**: Provides guidance when quantile binning fails due to duplicate values

Sources: [alphalens/utils.py:26-31](), [alphalens/utils.py:49-81]()

## Performance Considerations

1. **Data Volume**: Processing large datasets may require significant memory
2. **Lookback Bias**: Care should be taken to prevent future information from leaking into factor values
3. **Filtering**: The `filter_zscore` parameter can introduce lookback bias but helps remove outliers
4. **Calendar Inference**: Trading calendar inference can be time-consuming for large datasets

---

# Page: performance Module API

# performance Module API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [alphalens/performance.py](alphalens/performance.py)

</details>



The `performance` module is a core component of Alphalens, providing functions to calculate performance metrics for alpha factors in quantitative trading strategies. This module enables users to evaluate the efficacy of alpha factors through metrics such as information coefficients, returns analysis, turnover measurements, and event studies.

For details on preparing data for performance analysis, see [utils Module API](#5.1). For visualization of performance metrics, see [plotting Module API](#5.3).

## Module Overview

```mermaid
graph TD
    A["performance.py Module"] --> B["Information Coefficient Functions"]
    A --> C["Returns Analysis Functions"]
    A --> D["Portfolio Construction Functions"]
    A --> E["Turnover Analysis Functions"]
    A --> F["Event Study Functions"]
    A --> G["Pyfolio Integration"]
    
    B --> B1["factor_information_coefficient"]
    B --> B2["mean_information_coefficient"]
    
    C --> C1["factor_returns"]
    C --> C2["mean_return_by_quantile"]
    C --> C3["compute_mean_returns_spread"]
    C --> C4["cumulative_returns"]
    C --> C5["factor_alpha_beta"]
    
    D --> D1["factor_weights"]
    D --> D2["positions"]
    D --> D3["factor_positions"]
    
    E --> E1["quantile_turnover"]
    E --> E2["factor_rank_autocorrelation"]
    
    F --> F1["common_start_returns"]
    F --> F2["average_cumulative_return_by_quantile"]
    
    G --> G1["create_pyfolio_input"]
```

Sources: [alphalens/performance.py:28-1165]()

## Data Flow and Function Relationships

```mermaid
graph LR
    A["Cleaned Factor Data"] --> B["factor_information_coefficient"]
    A --> C["factor_weights"]
    A --> D["mean_return_by_quantile"]
    A --> E["factor_rank_autocorrelation"]
    
    B --> F["mean_information_coefficient"]
    
    C --> G["factor_returns"]
    G --> H["factor_alpha_beta"]
    G --> I["cumulative_returns"]
    
    A --> J["quantile_turnover"]
    
    A --> K["common_start_returns"]
    K --> L["average_cumulative_return_by_quantile"]
    
    G --> M["factor_positions"]
    M --> N["create_pyfolio_input"]
```

Sources: [alphalens/performance.py:28-1165]()

## Information Coefficient Functions

### factor_information_coefficient

```python
factor_information_coefficient(factor_data, group_adjust=False, by_group=False)
```

Computes the Spearman Rank Correlation based Information Coefficient (IC) between factor values and forward returns for each period in the factor index.

**Parameters:**
- `factor_data`: MultiIndex DataFrame containing factor values and forward returns
- `group_adjust`: If True, demean forward returns by group before computing IC
- `by_group`: If True, compute IC separately for each group

**Returns:**
- DataFrame with Spearman Rank correlation between factor and forward returns

Sources: [alphalens/performance.py:28-74]()

### mean_information_coefficient

```python
mean_information_coefficient(factor_data, group_adjust=False, by_group=False, by_time=None)
```

Calculates mean information coefficient across specified groups.

**Parameters:**
- `factor_data`: MultiIndex DataFrame containing factor values and forward returns
- `group_adjust`: If True, demean forward returns by group before computing IC
- `by_group`: If True, take the mean IC for each group
- `by_time`: Time window for taking mean IC (e.g., 'W' for weekly)

**Returns:**
- DataFrame with mean Spearman Rank correlation

Sources: [alphalens/performance.py:77-126]()

## Portfolio Construction Functions

### factor_weights

```python
factor_weights(factor_data, demeaned=True, group_adjust=False, equal_weight=False)
```

Computes asset weights based on factor values, dividing by the sum of their absolute value to achieve gross leverage of 1.

**Parameters:**
- `factor_data`: MultiIndex DataFrame containing factor values and forward returns
- `demeaned`: If True, creates a dollar neutral long-short portfolio
- `group_adjust`: If True, creates a group neutral portfolio
- `equal_weight`: If True, assets are equal-weighted instead of factor-weighted

**Returns:**
- Series with assets weighted by factor value

Sources: [alphalens/performance.py:129-205]()

### positions

```python
positions(weights, period, freq=None)
```

Builds net position values time series, showing the portfolio percentage invested in each position.

**Parameters:**
- `weights`: Series containing factor weights
- `period`: Assets holding period (e.g., '1D', '30m', '3h')
- `freq`: Trading calendar frequency

**Returns:**
- DataFrame with assets positions series over time

Sources: [alphalens/performance.py:355-450]()

### factor_positions

```python
factor_positions(factor_data, period, long_short=True, group_neutral=False, equal_weight=False, quantiles=None, groups=None)
```

Simulates portfolio positions using the factor values as input.

**Parameters:**
- `factor_data`: MultiIndex DataFrame containing factor values and forward returns
- `period`: 'factor_data' column name for the returns period to use
- `long_short`: If True, simulates a dollar neutral long-short portfolio
- `group_neutral`: If True, simulates a group neutral portfolio
- `equal_weight`: If True, assets are equal-weighted
- `quantiles`: Specific quantiles to use in computation
- `groups`: Specific groups to use in computation

**Returns:**
- DataFrame with asset positions as percentage of total portfolio

Sources: [alphalens/performance.py:936-1005]()

## Returns Analysis Functions

### factor_returns

```python
factor_returns(factor_data, demeaned=True, group_adjust=False, equal_weight=False, by_asset=False)
```

Computes period-wise returns for a portfolio weighted by factor values.

**Parameters:**
- `factor_data`: MultiIndex DataFrame containing factor values and forward returns
- `demeaned`: Controls factor weight calculation method
- `group_adjust`: Controls factor weight calculation method
- `equal_weight`: Controls factor weight calculation method
- `by_asset`: If True, returns are reported separately for each asset

**Returns:**
- DataFrame with period-wise factor returns

Sources: [alphalens/performance.py:208-255]()

### factor_alpha_beta

```python
factor_alpha_beta(factor_data, returns=None, demeaned=True, group_adjust=False, equal_weight=False)
```

Computes alpha (excess returns), alpha t-stat (significance), and beta (market exposure) of a factor.

**Parameters:**
- `factor_data`: MultiIndex DataFrame containing factor values and forward returns
- `returns`: Optional pre-computed factor returns
- `demeaned`: Controls factor returns calculation
- `group_adjust`: Controls factor returns calculation
- `equal_weight`: Controls factor returns calculation

**Returns:**
- DataFrame with alpha, beta, and t-stat values for the factor

Sources: [alphalens/performance.py:258-330]()

### mean_return_by_quantile

```python
mean_return_by_quantile(factor_data, by_date=False, by_group=False, demeaned=True, group_adjust=False)
```

Computes mean returns for factor quantiles across provided forward returns columns.

**Parameters:**
- `factor_data`: MultiIndex DataFrame containing factor values and forward returns
- `by_date`: If True, compute returns separately for each date
- `by_group`: If True, compute returns separately for each group
- `demeaned`: If True, compute demeaned mean returns
- `group_adjust`: If True, demeaning occurs at group level

**Returns:**
- Tuple with (mean returns DataFrame, standard error DataFrame)

Sources: [alphalens/performance.py:453-517]()

### compute_mean_returns_spread

```python
compute_mean_returns_spread(mean_returns, upper_quant, lower_quant, std_err=None)
```

Computes the difference between mean returns of two quantiles.

**Parameters:**
- `mean_returns`: DataFrame of mean period-wise returns by quantile
- `upper_quant`: Upper quantile for the spread calculation
- `lower_quant`: Lower quantile for the spread calculation
- `std_err`: Optional standard error of mean returns by quantile

**Returns:**
- Tuple with (mean return difference, joint standard error)

Sources: [alphalens/performance.py:520-565]()

### cumulative_returns

```python
cumulative_returns(returns)
```

Computes cumulative returns from simple daily returns.

**Parameters:**
- `returns`: Series containing daily factor returns

**Returns:**
- Series with cumulative returns over time

Sources: [alphalens/performance.py:333-352]()

## Turnover Analysis Functions

### quantile_turnover

```python
quantile_turnover(quantile_factor, quantile, period=1)
```

Computes the proportion of names in a factor quantile that were not in that quantile in the previous period.

**Parameters:**
- `quantile_factor`: Series with date, asset and factor quantile
- `quantile`: Quantile to analyze for turnover
- `period`: Number of days for turnover calculation

**Returns:**
- Series with period-by-period turnover for specified quantile

Sources: [alphalens/performance.py:568-598]()

### factor_rank_autocorrelation

```python
factor_rank_autocorrelation(factor_data, period=1)
```

Computes autocorrelation of mean factor ranks over time to measure factor stability.

**Parameters:**
- `factor_data`: MultiIndex DataFrame containing factor values and forward returns
- `period`: Number of days for autocorrelation calculation

**Returns:**
- Series with rolling autocorrelation of factor values

Sources: [alphalens/performance.py:601-639]()

## Event Study Functions

### common_start_returns

```python
common_start_returns(factor, returns, before, after, cumulative=False, mean_by_date=False, demean_by=None)
```

Aligns return series around specified dates for event study analysis.

**Parameters:**
- `factor`: DataFrame with date and equity index
- `returns`: DataFrame with asset returns
- `before`: How many returns to load before factor date
- `after`: How many returns to load after factor date
- `cumulative`: If True, returns are treated as cumulative
- `mean_by_date`: If True, compute mean returns by date
- `demean_by`: Optional reference universe for demeaning

**Returns:**
- DataFrame with aligned returns series for each factor date

Sources: [alphalens/performance.py:642-727]()

### average_cumulative_return_by_quantile

```python
average_cumulative_return_by_quantile(factor_data, returns, periods_before=10, periods_after=15, demeaned=True, group_adjust=False, by_group=False)
```

Calculates average cumulative returns by factor quantile in the period range defined.

**Parameters:**
- `factor_data`: MultiIndex DataFrame containing factor values and forward returns
- `returns`: DataFrame with asset returns
- `periods_before`: How many periods before factor to analyze
- `periods_after`: How many periods after factor to analyze
- `demeaned`: If True, compute demeaned mean returns
- `group_adjust`: If True, demeaning occurs at group level
- `by_group`: If True, compute returns separately by group

**Returns:**
- MultiIndex DataFrame with average cumulative returns by quantile

Sources: [alphalens/performance.py:730-863]()

## Pyfolio Integration

### create_pyfolio_input

```python
create_pyfolio_input(factor_data, period, capital=None, long_short=True, group_neutral=False, equal_weight=False, quantiles=None, groups=None, benchmark_period='1D')
```

Formats factor performance data for use with the Pyfolio portfolio analysis library.

**Parameters:**
- `factor_data`: MultiIndex DataFrame containing factor values and forward returns
- `period`: Forward returns period to use
- `capital`: Optional initial capital amount
- `long_short`: If True, creates dollar neutral long-short portfolio
- `group_neutral`: If True, creates group neutral portfolio
- `equal_weight`: If True, assets are equal-weighted
- `quantiles`: Specific quantiles to use in computation
- `groups`: Specific groups to use in computation
- `benchmark_period`: Period for benchmark returns calculation

**Returns:**
- Tuple with (daily returns series, positions DataFrame, benchmark returns)

Sources: [alphalens/performance.py:1008-1165]()

## Usage Pattern

The typical workflow when using the performance module follows this pattern:

```mermaid
graph TD
    A["Clean Factor Data<br>(from utils module)"] --> B["Calculate Performance Metrics"]
    B --> C["Analyze Factor Returns<br>(factor_returns, mean_return_by_quantile)"]
    B --> D["Analyze Information Content<br>(factor_information_coefficient)"]
    B --> E["Analyze Stability<br>(factor_rank_autocorrelation, quantile_turnover)"]
    B --> F["Conduct Event Studies<br>(average_cumulative_return_by_quantile)"]
    B --> G["Portfolio Construction<br>(factor_weights, factor_positions)"]
    G --> H["Pyfolio Integration<br>(create_pyfolio_input)"]
```

Sources: [alphalens/performance.py:28-1165]()

## Dependencies

The performance module relies on the following external libraries:
- pandas (pd): For data manipulation and analysis
- numpy (np): For numerical operations
- scipy.stats: For statistical calculations
- statsmodels: For regression analysis
- empyrical: For financial calculations

Sources: [alphalens/performance.py:16-25]()

---

# Page: plotting Module API

# plotting Module API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [alphalens/plotting.py](alphalens/plotting.py)

</details>



## Purpose and Scope

The `plotting` module provides a comprehensive set of visualization functions for analyzing alpha factor performance within the Alphalens library. These functions create various plots that help quantitative analysts understand factor behavior, returns patterns, information coefficients, and other metrics critical for factor evaluation. This API reference documents all the plotting functions available in the Alphalens `plotting.py` module.

For information about calculating performance metrics that feed into these visualizations, see [Performance Metrics Calculation](#3.2). For documentation on the high-level tear sheet functions that utilize these plotting functions, see [Tear Sheet Generation](#3.4).

## Module Overview

```mermaid
graph TD
    A["plotting.py"] --> B["Styling Functions"]
    A --> C["Information Coefficient Plots"]
    A --> D["Returns Analysis Plots"]
    A --> E["Factor Analysis Plots"]
    A --> F["Table Functions"]
    A --> G["Event Analysis"]
    
    B --> B1["customize"]
    B --> B2["plotting_context"]
    B --> B3["axes_style"]
    
    C --> C1["plot_ic_ts"]
    C --> C2["plot_ic_hist"]
    C --> C3["plot_ic_qq"]
    C --> C4["plot_ic_by_group"]
    C --> C5["plot_monthly_ic_heatmap"]
    
    D --> D1["plot_quantile_returns_bar"]
    D --> D2["plot_quantile_returns_violin"]
    D --> D3["plot_mean_quantile_returns_spread_time_series"]
    D --> D4["plot_cumulative_returns"]
    D --> D5["plot_cumulative_returns_by_quantile"]
    D --> D6["plot_quantile_average_cumulative_return"]
    
    E --> E1["plot_factor_rank_auto_correlation"]
    E --> E2["plot_top_bottom_quantile_turnover"]
    
    F --> F1["plot_returns_table"]
    F --> F2["plot_turnover_table"]
    F --> F3["plot_information_table"]
    F --> F4["plot_quantile_statistics_table"]
    
    G --> G1["plot_events_distribution"]
```

Sources: [alphalens/plotting.py:16-934]()

## Core Plotting Infrastructure

The plotting module provides several utility functions that control the style and appearance of generated plots.

### Styling Decorator and Context Functions

#### `customize` Decorator

A decorator that provides consistent styling for all Alphalens plots. It sets the plotting context and axes style during function calls.

**Parameters:**
- None directly, but controls whether `set_context` is applied in the decorated function

**Usage:**
The decorator is applied to all plotting functions in the module to ensure consistent style.

Sources: [alphalens/plotting.py:34-48]()

#### `plotting_context`

Creates the default Alphalens plotting style context using seaborn's functionality.

**Parameters:**
- `context`: String specifying the context ('notebook' by default)
- `font_scale`: Scale factor for fonts (1.5 by default)
- `rc`: Dictionary of configuration flags

**Returns:**
- Seaborn plotting context

Sources: [alphalens/plotting.py:51-92]()

#### `axes_style`

Creates the default Alphalens axes style context.

**Parameters:**
- `style`: String specifying the style ('darkgrid' by default)
- `rc`: Dictionary of configuration flags

**Returns:**
- Seaborn axes style

Sources: [alphalens/plotting.py:95-131]()

## Plot Functions Workflow

```mermaid
flowchart TD
    A["Data from performance.py"] --> B["Information Coefficient Plots"]
    A --> C["Returns Analysis Plots"]
    A --> D["Factor Analysis Plots"]
    A --> E["Table Functions"]
    A --> F["Event Analysis Plots"]
    
    B --> B1["plot_ic_ts"]
    B --> B2["plot_ic_hist"]
    B --> B3["plot_ic_qq"]
    B --> B4["plot_ic_by_group"]
    B --> B5["plot_monthly_ic_heatmap"]
    
    C --> C1["plot_quantile_returns_bar"]
    C --> C2["plot_quantile_returns_violin"]
    C --> C3["plot_mean_quantile_returns_spread_time_series"]
    C --> C4["plot_cumulative_returns"]
    C --> C5["plot_cumulative_returns_by_quantile"]
    C --> C6["plot_quantile_average_cumulative_return"]
    
    D --> D1["plot_factor_rank_auto_correlation"]
    D --> D2["plot_top_bottom_quantile_turnover"]
    
    E --> E1["plot_returns_table"]
    E --> E2["plot_turnover_table"]
    E --> E3["plot_information_table"]
    E --> E4["plot_quantile_statistics_table"]
    
    F --> F1["plot_events_distribution"]
    
    G["tears.py functions"] --> B1
    G --> B2
    G --> B3
    G --> B4
    G --> B5
    G --> C1
    G --> C2
    G --> C3
    G --> C4
    G --> C5
    G --> C6
    G --> D1
    G --> D2
    G --> E1
    G --> E2
    G --> E3
    G --> E4
    G --> F1
```

Sources: [alphalens/plotting.py:192-933]()

## Information Coefficient Plots

### `plot_ic_ts`

Plots the Spearman Rank Information Coefficient time series and a moving average.

**Parameters:**
- `ic`: DataFrame indexed by date, with IC for each forward return
- `ax`: Matplotlib axes (optional)

**Returns:**
- Matplotlib axes

Sources: [alphalens/plotting.py:192-245]()

### `plot_ic_hist`

Plots a histogram of Information Coefficient values.

**Parameters:**
- `ic`: DataFrame indexed by date, with IC for each forward return
- `ax`: Matplotlib axes (optional)

**Returns:**
- Matplotlib axes

Sources: [alphalens/plotting.py:248-289]()

### `plot_ic_qq`

Plots a Q-Q plot of IC values against a theoretical distribution.

**Parameters:**
- `ic`: DataFrame indexed by date, with IC for each forward return
- `theoretical_dist`: Theoretical distribution (default: `stats.norm`)
- `ax`: Matplotlib axes (optional)

**Returns:**
- Matplotlib axes

Sources: [alphalens/plotting.py:292-338]()

### `plot_ic_by_group`

Plots Information Coefficient values grouped by a categorical variable.

**Parameters:**
- `ic_group`: DataFrame with group-wise mean period returns
- `ax`: Matplotlib axes (optional)

**Returns:**
- Matplotlib axes

Sources: [alphalens/plotting.py:558-582]()

### `plot_monthly_ic_heatmap`

Creates a heatmap showing IC values by month.

**Parameters:**
- `mean_monthly_ic`: DataFrame with mean monthly IC for different periods
- `ax`: Matplotlib axes (optional)

**Returns:**
- Matplotlib axes

Sources: [alphalens/plotting.py:656-711]()

## Returns Analysis Plots

### `plot_quantile_returns_bar`

Creates a bar plot of mean returns for different factor quantiles.

**Parameters:**
- `mean_ret_by_q`: DataFrame with quantile, (group) and mean returns
- `by_group`: Boolean to disaggregate by group
- `ylim_percentiles`: Tuple of integers for y-axis limits
- `ax`: Matplotlib axes (optional)

**Returns:**
- Matplotlib axes

Sources: [alphalens/plotting.py:341-409]()

### `plot_quantile_returns_violin`

Creates a violin plot of returns distribution by factor quantile.

**Parameters:**
- `return_by_q`: DataFrame with date and quantile MultiIndex, forward returns as columns
- `ylim_percentiles`: Tuple of integers for y-axis limits
- `ax`: Matplotlib axes (optional)

**Returns:**
- Matplotlib axes

Sources: [alphalens/plotting.py:412-469]()

### `plot_mean_quantile_returns_spread_time_series`

Plots the time series of returns spread between top and bottom quantiles.

**Parameters:**
- `mean_returns_spread`: Series with difference between quantile mean returns
- `std_err`: Series with standard error of the difference
- `bandwidth`: Width of error bands in standard deviations
- `ax`: Matplotlib axes (optional)

**Returns:**
- Matplotlib axes

Sources: [alphalens/plotting.py:472-555]()

### `plot_cumulative_returns`

Plots the cumulative returns of a factor-based portfolio.

**Parameters:**
- `factor_returns`: Series of period-wise returns
- `period`: Timedelta or string representing the period length
- `freq`: Optional DateOffset to specify trading calendar
- `title`: Custom title
- `ax`: Matplotlib axes (optional)

**Returns:**
- Matplotlib axes

Sources: [alphalens/plotting.py:714-758]()

### `plot_cumulative_returns_by_quantile`

Plots cumulative returns for each factor quantile.

**Parameters:**
- `quantile_returns`: DataFrame with returns by factor quantile
- `period`: Timedelta or string representing the period length
- `freq`: Optional DateOffset to specify trading calendar
- `ax`: Matplotlib axes (optional)

**Returns:**
- Matplotlib axes

Sources: [alphalens/plotting.py:761-812]()

### `plot_quantile_average_cumulative_return`

Plots average cumulative returns by quantile.

**Parameters:**
- `avg_cumulative_returns`: DataFrame returned by `performance.average_cumulative_return_by_quantile`
- `by_quantile`: Boolean to disaggregate figures by quantile
- `std_bar`: Boolean to plot standard deviation bars
- `title`: Custom title
- `ax`: Matplotlib axes (optional)

**Returns:**
- Matplotlib axes

Sources: [alphalens/plotting.py:815-901]()

## Factor Analysis Plots

### `plot_factor_rank_auto_correlation`

Visualizes factor rank autocorrelation over time.

**Parameters:**
- `factor_autocorrelation`: Series with rolling autocorrelation values
- `period`: Period over which autocorrelation is calculated
- `ax`: Matplotlib axes (optional)

**Returns:**
- Matplotlib axes

Sources: [alphalens/plotting.py:585-620]()

### `plot_top_bottom_quantile_turnover`

Plots turnover for top and bottom quantiles.

**Parameters:**
- `quantile_turnover`: DataFrame of quantile turnover values
- `period`: Period over which turnover is calculated
- `ax`: Matplotlib axes (optional)

**Returns:**
- Matplotlib axes

Sources: [alphalens/plotting.py:623-653]()

## Table Plotting Functions

These functions generate formatted tables for various metrics:

### `plot_returns_table`

Prints a formatted table of returns analysis.

**Parameters:**
- `alpha_beta`: DataFrame with alpha and beta values
- `mean_ret_quantile`: Series with mean returns by quantile
- `mean_ret_spread_quantile`: Series with return spreads between quantiles

Sources: [alphalens/plotting.py:134-147]()

### `plot_turnover_table`

Prints a formatted table of turnover analysis.

**Parameters:**
- `autocorrelation_data`: Dictionary with autocorrelation data by period
- `quantile_turnover`: Dictionary with turnover data by period and quantile

Sources: [alphalens/plotting.py:150-164]()

### `plot_information_table`

Prints a formatted table of information coefficient statistics.

**Parameters:**
- `ic_data`: Series or DataFrame with IC values

Sources: [alphalens/plotting.py:166-179]()

### `plot_quantile_statistics_table`

Prints basic statistics for factor values within each quantile.

**Parameters:**
- `factor_data`: DataFrame with factor data

Sources: [alphalens/plotting.py:182-189]()

## Event Analysis

### `plot_events_distribution`

Visualizes the distribution of events over time.

**Parameters:**
- `events`: Series with event data
- `num_bars`: Number of bars to display
- `ax`: Matplotlib axes (optional)

**Returns:**
- Matplotlib axes

Sources: [alphalens/plotting.py:903-933]()

## Function Parameters and Return Types

The following table summarizes the key parameters and return types for major plotting functions:

| Function Name | Key Parameters | Return Type |
|---------------|----------------|-------------|
| `plot_ic_ts` | `ic`: DataFrame, `ax`: Axes | Matplotlib Axes |
| `plot_ic_hist` | `ic`: DataFrame, `ax`: Axes | Matplotlib Axes |
| `plot_ic_qq` | `ic`: DataFrame, `theoretical_dist`: scipy.stats, `ax`: Axes | Matplotlib Axes |
| `plot_quantile_returns_bar` | `mean_ret_by_q`: DataFrame, `by_group`: bool, `ax`: Axes | Matplotlib Axes |
| `plot_quantile_returns_violin` | `return_by_q`: DataFrame, `ax`: Axes | Matplotlib Axes |
| `plot_mean_quantile_returns_spread_time_series` | `mean_returns_spread`: Series, `std_err`: Series, `ax`: Axes | Matplotlib Axes |
| `plot_cumulative_returns` | `factor_returns`: Series, `period`: Timedelta, `ax`: Axes | Matplotlib Axes |
| `plot_cumulative_returns_by_quantile` | `quantile_returns`: DataFrame, `period`: Timedelta, `ax`: Axes | Matplotlib Axes |
| `plot_factor_rank_auto_correlation` | `factor_autocorrelation`: Series, `period`: int, `ax`: Axes | Matplotlib Axes |
| `plot_top_bottom_quantile_turnover` | `quantile_turnover`: DataFrame, `period`: int, `ax`: Axes | Matplotlib Axes |
| `plot_events_distribution` | `events`: Series, `num_bars`: int, `ax`: Axes | Matplotlib Axes |

Sources: [alphalens/plotting.py:192-933]()

## Integration with Other Modules

```mermaid
flowchart LR
    A["utils.py"] --> B["performance.py"]
    B --> C["plotting.py"]
    C --> D["tears.py"]
    
    subgraph "Data Preparation"
        A
    end
    
    subgraph "Metrics Calculation"
        B
    end
    
    subgraph "Visualization"
        C
    end
    
    subgraph "Report Generation"
        D
    end
    
    B1["factor_information_coefficient"] --> C1["plot_ic_ts"]
    B1 --> C2["plot_ic_hist"]
    B1 --> C3["plot_ic_qq"]
    
    B2["mean_return_by_quantile"] --> C4["plot_quantile_returns_bar"]
    
    B3["factor_returns"] --> C5["plot_cumulative_returns"]
    
    B4["factor_rank_autocorrelation"] --> C6["plot_factor_rank_auto_correlation"]
    
    B5["quantile_turnover"] --> C7["plot_top_bottom_quantile_turnover"]
    
    C1 --> D1["create_information_tear_sheet"]
    C2 --> D1
    C3 --> D1
    
    C4 --> D2["create_returns_tear_sheet"]
    C5 --> D2
    
    C6 --> D3["create_turnover_tear_sheet"]
    C7 --> D3
    
    D1 --> D4["create_full_tear_sheet"]
    D2 --> D4
    D3 --> D4
```

Sources: [alphalens/plotting.py:28-29](), [alphalens/plotting.py:749-749]()

## Constants

The module defines one main constant:

- `DECIMAL_TO_BPS`: Conversion factor (10000) to convert decimal returns to basis points

Sources: [alphalens/plotting.py:31-31]()

This constant is used throughout the module to convert decimal values to basis points for more intuitive visualization.

---

# Page: tears Module API

# tears Module API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [alphalens/tears.py](alphalens/tears.py)

</details>



## Purpose and Scope

The `tears` module in Alphalens provides functions for generating comprehensive factor analysis reports known as "tear sheets". These tear sheets combine performance metrics, visualizations, and statistics to help quantitative analysts evaluate alpha factors used in trading strategies. This document covers the API for the `tears.py` module, including the `GridFigure` utility class and various tear sheet generation functions.

For information about factor performance metrics calculation, see [Performance Module API](#5.2).
For information about plotting functions used in tear sheets, see [Plotting Module API](#5.3).

## Module Overview

```mermaid
graph TD
    A["tears.py"] --> B["GridFigure Class"]
    A --> C["Tear Sheet Functions"]
    
    C --> D["create_summary_tear_sheet()"]
    C --> E["create_returns_tear_sheet()"]
    C --> F["create_information_tear_sheet()"]
    C --> G["create_turnover_tear_sheet()"]
    C --> H["create_full_tear_sheet()"]
    C --> I["create_event_returns_tear_sheet()"]
    C --> J["create_event_study_tear_sheet()"]
    
    H --> E
    H --> F
    H --> G
    
    J --> I
    
    K["External Dependencies"] --> L["plotting module"]
    K --> M["performance module"]
    K --> N["utils module"]
    
    A --> K
```

Sources: [alphalens/tears.py:16-24](alphalens/tears.py:16-24)

## GridFigure Class

A utility class for managing grid layouts in matplotlib plots. This facilitates the creation of complex multi-panel visualizations in tear sheets.

### Class Methods

| Method | Description |
|--------|-------------|
| `__init__(rows, cols)` | Constructor that initializes a grid figure with specified rows and columns |
| `next_row()` | Returns a subplot that spans an entire row |
| `next_cell()` | Returns the next individual cell in the grid |
| `close()` | Closes the figure and cleans up resources |

Sources: [alphalens/tears.py:26-59](alphalens/tears.py:26-59)

## Tear Sheet Functions

```mermaid
graph TD
    A["Factor Data"] --> B["create_full_tear_sheet()"]
    
    B --> C["create_returns_tear_sheet()"]
    B --> D["create_information_tear_sheet()"]
    B --> E["create_turnover_tear_sheet()"]
    
    F["Factor Data"] --> G["create_summary_tear_sheet()"]
    
    H["Factor Data + Returns"] --> I["create_event_returns_tear_sheet()"]
    
    J["Factor Data + Returns"] --> K["create_event_study_tear_sheet()"]
    K --> I
    
    C --> L["Returns Analysis"]
    D --> M["Information Coefficient Analysis"]
    E --> N["Turnover Analysis"]
    G --> O["Summary Analysis"]
    I --> P["Event Returns Analysis"]
    K --> Q["Event Study Analysis"]
```

Sources: [alphalens/tears.py:61-732](alphalens/tears.py:61-732)

### create_summary_tear_sheet

Creates a small summary tear sheet with returns, information, and turnover analysis.

**Parameters:**
- `factor_data`: MultiIndex DataFrame with factor data and forward returns
- `long_short`: Boolean indicating if computation should happen on a long-short portfolio
- `group_neutral`: Boolean indicating if computation should happen on a group-neutral portfolio

**Example Signature:**
```python
create_summary_tear_sheet(factor_data, long_short=True, group_neutral=False)
```

Sources: [alphalens/tears.py:61-175](alphalens/tears.py:61-175)

### create_returns_tear_sheet

Creates a tear sheet focused on returns analysis of a factor.

**Parameters:**
- `factor_data`: MultiIndex DataFrame with factor data and forward returns
- `long_short`: Boolean indicating if computation should happen on a long-short portfolio
- `group_neutral`: Boolean indicating if computation should happen on a group-neutral portfolio
- `by_group`: Boolean indicating whether to display graphs separately for each group

**Example Signature:**
```python
create_returns_tear_sheet(factor_data, long_short=True, group_neutral=False, by_group=False)
```

Sources: [alphalens/tears.py:178-344](alphalens/tears.py:178-344)

### create_information_tear_sheet

Creates a tear sheet focusing on information analysis of a factor, particularly on information coefficient metrics.

**Parameters:**
- `factor_data`: MultiIndex DataFrame with factor data and forward returns
- `group_neutral`: Boolean indicating if forward returns should be demeaned by group before computing IC
- `by_group`: Boolean indicating whether to display graphs separately for each group

**Example Signature:**
```python
create_information_tear_sheet(factor_data, group_neutral=False, by_group=False)
```

Sources: [alphalens/tears.py:347-406](alphalens/tears.py:347-406)

### create_turnover_tear_sheet

Creates a tear sheet for analyzing the turnover properties of a factor.

**Parameters:**
- `factor_data`: MultiIndex DataFrame with factor data and forward returns
- `turnover_periods`: Sequence of strings indicating periods for turnover analysis

**Example Signature:**
```python
create_turnover_tear_sheet(factor_data, turnover_periods=None)
```

Sources: [alphalens/tears.py:409-485](alphalens/tears.py:409-485)

### create_full_tear_sheet

Creates a comprehensive tear sheet combining returns, information, and turnover analysis.

**Parameters:**
- `factor_data`: MultiIndex DataFrame with factor data and forward returns
- `long_short`: Boolean indicating if computation should happen on a long-short portfolio
- `group_neutral`: Boolean indicating if computation should happen on a group-neutral portfolio
- `by_group`: Boolean indicating whether to display graphs separately for each group

**Example Signature:**
```python
create_full_tear_sheet(factor_data, long_short=True, group_neutral=False, by_group=False)
```

**Function Workflow:**
1. Displays quantile statistics table
2. Calls `create_returns_tear_sheet`
3. Calls `create_information_tear_sheet`
4. Calls `create_turnover_tear_sheet`

Sources: [alphalens/tears.py:488-527](alphalens/tears.py:488-527)

### create_event_returns_tear_sheet

Creates a tear sheet to view the average cumulative returns for a factor within a window (pre and post event).

**Parameters:**
- `factor_data`: MultiIndex DataFrame with factor data and forward returns
- `returns`: DataFrame with asset returns
- `avgretplot`: Tuple (before, after) specifying number of periods before and after event
- `long_short`: Boolean indicating if computation should happen on a long-short portfolio
- `group_neutral`: Boolean indicating if computation should happen on a group-neutral portfolio
- `std_bar`: Boolean indicating whether to show plots with standard deviation bars
- `by_group`: Boolean indicating whether to display graphs separately for each group

**Example Signature:**
```python
create_event_returns_tear_sheet(factor_data, returns, avgretplot=(5, 15), long_short=True, group_neutral=False, std_bar=True, by_group=False)
```

Sources: [alphalens/tears.py:529-632](alphalens/tears.py:529-632)

### create_event_study_tear_sheet

Creates an event study tear sheet for analysis of a specific event.

**Parameters:**
- `factor_data`: MultiIndex DataFrame with factor data and forward returns
- `returns`: DataFrame with asset returns
- `avgretplot`: Tuple (before, after) specifying number of periods before and after event
- `rate_of_ret`: Boolean indicating whether to display rate of return instead of simple return
- `n_bars`: Integer specifying number of bars in event distribution plot

**Example Signature:**
```python
create_event_study_tear_sheet(factor_data, returns, avgretplot=(5, 15), rate_of_ret=True, n_bars=50)
```

Sources: [alphalens/tears.py:635-732](alphalens/tears.py:635-732)

## Tear Sheet Dependencies and Functionality

```mermaid
flowchart TD
    subgraph "Tear Sheet Creation"
        A["create_full_tear_sheet()"] --> B["create_returns_tear_sheet()"]
        A --> C["create_information_tear_sheet()"]
        A --> D["create_turnover_tear_sheet()"]
        
        E["create_event_study_tear_sheet()"] --> F["create_event_returns_tear_sheet()"]
    end
    
    subgraph "Performance Functions"
        B --> G["perf.factor_returns()"]
        B --> H["perf.mean_return_by_quantile()"]
        B --> I["perf.factor_alpha_beta()"]
        
        C --> J["perf.factor_information_coefficient()"]
        C --> K["perf.mean_information_coefficient()"]
        
        D --> L["perf.quantile_turnover()"]
        D --> M["perf.factor_rank_autocorrelation()"]
        
        F --> N["perf.average_cumulative_return_by_quantile()"]
    end
    
    subgraph "Plotting Functions"
        B --> O["plotting.plot_returns_table()"]
        B --> P["plotting.plot_quantile_returns_bar()"]
        B --> Q["plotting.plot_cumulative_returns()"]
        
        C --> R["plotting.plot_information_table()"]
        C --> S["plotting.plot_ic_ts()"]
        
        D --> T["plotting.plot_turnover_table()"]
        D --> U["plotting.plot_top_bottom_quantile_turnover()"]
        
        F --> V["plotting.plot_quantile_average_cumulative_return()"]
    end
```

Sources: [alphalens/tears.py:488-527](alphalens/tears.py:488-527), [alphalens/tears.py:529-732](alphalens/tears.py:529-732)

## Factor Data Structure

All tear sheet functions require `factor_data` as their primary input, which must follow a specific structure. This MultiIndex DataFrame is typically created using the `utils.get_clean_factor_and_forward_returns()` function.

**factor_data structure:**
- MultiIndex DataFrame indexed by date (level 0) and asset (level 1)
- Contains columns:
  - `factor`: The alpha factor values
  - `factor_quantile`: The quantile each factor value belongs to
  - Forward returns for each period (e.g., `1D`, `5D`, `10D`)
  - (Optional) `group`: The group each asset belongs to

This structure ensures consistent analysis across all tear sheet functions.

Sources: [alphalens/tears.py:61-83](alphalens/tears.py:61-83), [alphalens/tears.py:178-205](alphalens/tears.py:178-205)

## Common Parameters

| Parameter | Description | Used In |
|-----------|-------------|---------|
| `factor_data` | MultiIndex DataFrame with factor data and forward returns | All tear sheet functions |
| `long_short` | Whether to analyze a long-short portfolio | Most tear sheet functions |
| `group_neutral` | Whether to analyze a group-neutral portfolio | Most tear sheet functions |
| `by_group` | Whether to display separate graphs for each group | Most tear sheet functions |
| `returns` | DataFrame with asset returns (separate from `factor_data`) | Event-related tear sheets |

Sources: [alphalens/tears.py:61-732](alphalens/tears.py:61-732)