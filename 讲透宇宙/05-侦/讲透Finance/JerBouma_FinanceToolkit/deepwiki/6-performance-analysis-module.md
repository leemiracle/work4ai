<!-- source: DeepWiki mcp.deepwiki.com · repo JerBouma/FinanceToolkit · page 6 Performance Analysis Module · fetched 2026-11-12 -->

# Performance Analysis Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/models/models_controller.py](financetoolkit/models/models_controller.py)
- [financetoolkit/performance/performance_controller.py](financetoolkit/performance/performance_controller.py)
- [financetoolkit/performance/performance_model.py](financetoolkit/performance/performance_model.py)
- [financetoolkit/ratios/ratios_controller.py](financetoolkit/ratios/ratios_controller.py)
- [financetoolkit/risk/cvar_model.py](financetoolkit/risk/cvar_model.py)
- [financetoolkit/risk/evar_model.py](financetoolkit/risk/evar_model.py)
- [financetoolkit/risk/garch_model.py](financetoolkit/risk/garch_model.py)
- [financetoolkit/risk/risk_controller.py](financetoolkit/risk/risk_controller.py)
- [financetoolkit/risk/risk_model.py](financetoolkit/risk/risk_model.py)
- [financetoolkit/risk/var_model.py](financetoolkit/risk/var_model.py)
- [tests/performance/csv/test_performance_controller/test_collect_all_metrics.csv](tests/performance/csv/test_performance_controller/test_collect_all_metrics.csv)
- [tests/performance/csv/test_performance_controller/test_collect_all_metrics_1.csv](tests/performance/csv/test_performance_controller/test_collect_all_metrics_1.csv)
- [tests/performance/csv/test_performance_controller/test_collect_all_metrics_2.csv](tests/performance/csv/test_performance_controller/test_collect_all_metrics_2.csv)

</details>



## Purpose and Scope

The Performance Analysis Module is a core component of the `FinanceToolkit` library that provides comprehensive functionality for calculating and analyzing financial asset performance metrics. This module focuses on risk-adjusted performance measurements, factor models, and comparative analysis between assets and benchmarks.

The module enables users to calculate over 15+ key performance metrics such as Alpha, Beta, Sharpe Ratio, and implement advanced models like the Capital Asset Pricing Model (CAPM) and Fama-French Factor Models. These metrics help investors and analysts evaluate investment performance relative to risk, benchmark indices, and market factors [financetoolkit/performance/performance_controller.py:40-45]().

For details on specific metric categories, see:
- [Alpha, Beta, and CAPM](#6.1)
- [Risk-Adjusted Performance Ratios](#6.2)
- [Fama-French Factor Models](#6.3)

Sources: [financetoolkit/performance/performance_controller.py:1-45](), [financetoolkit/performance/performance_model.py:1-25]()

## Module Architecture

The Performance Analysis Module is structured using a model-controller architecture pattern. The `Performance` controller manages data state and provides the public API, while `performance_model` contains the pure mathematical logic.

### Natural Language to Code Space Mapping

This diagram maps high-level performance concepts to their specific implementations within the `Performance` class and `performance_model` functions.

Title: Performance Module Entity Mapping
```mermaid
flowchart LR
    subgraph "Natural Language Space"
        A["Systematic Risk"]
        B["Risk-Adjusted Return"]
        C["Market Equilibrium"]
        D["Multi-Factor Analysis"]
    end

    subgraph "Code Entity Space (Performance Module)"
        A --> E["get_beta()"]
        B --> F["get_sharpe_ratio()"]
        B --> G["get_sortino_ratio()"]
        C --> H["get_capital_asset_pricing_model()"]
        D --> I["get_fama_and_french_model()"]
        
        subgraph "Controller Class"
            J["Performance Class"]
        end
    end
    
    J -- "orchestrates" --> E
    J -- "orchestrates" --> F
    J -- "orchestrates" --> H
    J -- "orchestrates" --> I
```

Sources: [financetoolkit/performance/performance_controller.py:40-150](), [financetoolkit/performance/performance_model.py:68-177]()

## Core Performance Categories

### Alpha, Beta, and CAPM
Beta (β) measures the sensitivity of an asset's returns to the returns of a benchmark, calculated as the covariance of the asset and benchmark returns divided by the variance of the benchmark returns [financetoolkit/performance/performance_model.py:68-94](). The Capital Asset Pricing Model (CAPM) uses this Beta to determine the expected return of an asset based on the risk-free rate and the market risk premium [financetoolkit/performance/performance_model.py:138-160]().

For details, see [Alpha, Beta, and CAPM](#6.1).

### Risk-Adjusted Performance Ratios
The module provides a wide array of ratios that adjust returns for different types of risk. This includes the **Sharpe Ratio** (total risk), **Sortino Ratio** (downside risk), and **Treynor Ratio** (systematic risk) [financetoolkit/performance/performance_controller.py:40-45](). It also supports advanced measures like the **Ulcer Performance Index**, which uses the Ulcer Index from the Risk module to penalize for the depth and duration of drawdowns [financetoolkit/performance/performance_controller.py:22]().

For details, see [Risk-Adjusted Performance Ratios](#6.2).

### Fama-French Factor Models
The module implements the Fama-French multi-factor models to decompose returns into exposures such as Size (SMB), Value (HML), Profitability (RMW), and Investment (CMA) [financetoolkit/performance/performance_controller.py:114-120](). The controller manages the retrieval of factor data and performs multi-linear regressions to determine factor loadings and residuals.

For details, see [Fama-French Factor Models](#6.3).

Sources: [financetoolkit/performance/performance_controller.py:40-45](), [financetoolkit/performance/performance_model.py:68-177](), [financetoolkit/risk/risk_model.py:74-160]()

## Data Handling and Benchmarks

The `Performance` controller requires both historical asset data and a risk-free rate dataset for most calculations [financetoolkit/performance/performance_controller.py:47-58](). 

### Calculation Workflow
1. **Annualized Rate Conversion**: The controller automatically converts annualized risk-free rates to the target period frequency (daily, weekly, monthly, etc.) to ensure consistent excess return calculations [financetoolkit/performance/performance_controller.py:109-112]().
2. **Excess Return Calculation**: Internally, the module calculates excess returns by subtracting the risk-free rate from asset returns before passing them to ratio models [financetoolkit/performance/performance_controller.py:125-133]().
3. **Rolling vs. Periodical**: Most metrics support both periodical snapshots via `collect_all_metrics` and rolling window analysis for time-series stability [financetoolkit/performance/performance_controller.py:153-176]().

Title: Performance Data Flow
```mermaid
flowchart TD
    subgraph "Inputs"
        H["historical_data"]
        RF["risk_free_rate_data"]
        B["benchmark_returns"]
    end

    subgraph "Internal Processing"
        P["Performance.__init__"]
        C["convert_annualized_rate_to_period"]
        ER["get_excess_return"]
    end

    subgraph "Output Modules"
        M1["Alpha/Beta/CAPM"]
        M2["Risk-Adjusted Ratios"]
        M3["Factor Models"]
    end

    H --> P
    RF --> C
    C --> P
    P --> ER
    ER --> M1
    ER --> M2
    ER --> M3
    B --> M1
    B --> M3
```

Sources: [financetoolkit/performance/performance_controller.py:106-150](), [financetoolkit/performance/performance_model.py:29-65](), [financetoolkit/utilities/statistics_model.py:27-29]()

## Usage Summary

The `collect_all_metrics` method provides a single entry point to retrieve a comprehensive suite of performance statistics across all assets in the toolkit instance [financetoolkit/performance/performance_controller.py:153-180]().

| Feature | Method | Key Parameters |
| :--- | :--- | :--- |
| **All Metrics** | `collect_all_metrics` | `period`, `rounding`, `growth`, `lag` |
| **Systematic Risk** | `get_beta` | `period`, `rolling` |
| **Expected Return** | `get_capital_asset_pricing_model` | `period` |
| **Factor Loadings** | `get_fama_and_french_model` | `period` |

Sources: [financetoolkit/performance/performance_controller.py:153-180](), [tests/performance/csv/test_performance_controller/test_collect_all_metrics_1.csv:1-6]()

---

