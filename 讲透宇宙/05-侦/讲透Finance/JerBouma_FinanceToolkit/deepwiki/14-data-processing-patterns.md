<!-- source: DeepWiki mcp.deepwiki.com · repo JerBouma/FinanceToolkit · page 14 Data Processing Patterns · fetched 2026-11-12 -->

# Data Processing Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/currencies_model.py](financetoolkit/currencies_model.py)
- [financetoolkit/fmp_model.py](financetoolkit/fmp_model.py)
- [financetoolkit/fundamentals_model.py](financetoolkit/fundamentals_model.py)
- [financetoolkit/helpers.py](financetoolkit/helpers.py)
- [financetoolkit/historical_model.py](financetoolkit/historical_model.py)
- [financetoolkit/normalization_model.py](financetoolkit/normalization_model.py)
- [financetoolkit/toolkit_controller.py](financetoolkit/toolkit_controller.py)
- [financetoolkit/utilities/dataframe_model.py](financetoolkit/utilities/dataframe_model.py)
- [financetoolkit/utilities/error_model.py](financetoolkit/utilities/error_model.py)
- [financetoolkit/utilities/logger_model.py](financetoolkit/utilities/logger_model.py)
- [financetoolkit/utilities/statistics_model.py](financetoolkit/utilities/statistics_model.py)
- [financetoolkit/yfinance_model.py](financetoolkit/yfinance_model.py)
- [tests/csv/test_toolkit_controller/test_toolkit_balance.csv](tests/csv/test_toolkit_controller/test_toolkit_balance.csv)
- [tests/csv/test_toolkit_controller/test_toolkit_balance_1.csv](tests/csv/test_toolkit_controller/test_toolkit_balance_1.csv)
- [tests/csv/test_toolkit_controller/test_toolkit_balance_2.csv](tests/csv/test_toolkit_controller/test_toolkit_balance_2.csv)
- [tests/csv/test_toolkit_controller/test_toolkit_models_1.csv](tests/csv/test_toolkit_controller/test_toolkit_models_1.csv)

</details>



## Purpose and Scope

This document describes the common data processing patterns used throughout the FinanceToolkit modules. These patterns ensure consistent behavior across all 500+ financial functions for period aggregation, growth calculations, rolling windows, and data transformations.

For specific calculation formulas used within these patterns, see [Financial Ratios Module](#3) and [Financial Models Module](#4). For information about how raw data is fetched and prepared for these patterns, see [Data Acquisition Pipeline](#2.2) and [Normalization and Caching](#2.3).

---

## Common Parameter Interface

All analysis modules (Ratios, Models, Risk, Performance, Technicals, Economics) expose a consistent parameter interface for data processing operations. This design ensures predictable behavior regardless of which module is being used.

```mermaid
graph TB
    subgraph "Common Parameters"
        Period["period<br/>(daily/weekly/monthly/<br/>quarterly/yearly)"]
        Growth["growth<br/>(bool)"]
        Lag["lag<br/>(int | list[int])"]
        Rounding["rounding<br/>(int | None)"]
        Trailing["trailing<br/>(int | None)"]
        Standardize["standardize<br/>(bool)"]
    end
    
    subgraph "Module Controllers"
        Ratios["Ratios<br/>ratios_controller.py"]
        Models["Models<br/>models_controller.py"]
        Risk["Risk<br/>risk_controller.py"]
        Performance["Performance<br/>performance_controller.py"]
        Economics["Economics<br/>economics_controller.py"]
    end
    
    subgraph "Central Utilities"
        Finalize["finalize_dataset()<br/>statistics_model.py"]
        CalcGrowth["calculate_growth()<br/>statistics_model.py"]
        CalcStd["calculate_standardization()<br/>statistics_model.py"]
        ApplyRound["apply_rounding()<br/>statistics_model.py"]
    end
    
    Period --> Ratios
    Period --> Risk
    Period --> Performance
    
    Ratios --> Finalize
    Models --> Finalize
    Risk --> Finalize
    Performance --> Finalize
    Economics --> Finalize
    
    Finalize --> CalcGrowth
    Finalize --> CalcStd
    Finalize --> ApplyRound
    
    Growth --> CalcGrowth
    Lag --> CalcGrowth
    Standardize --> CalcStd
    Rounding --> ApplyRound
```

**Sources:** [financetoolkit/utilities/statistics_model.py:98-150](), [financetoolkit/ratios/ratios_controller.py:130-228](), [financetoolkit/risk/risk_controller.py:198-302]()

### Parameter Definitions

The `finalize_dataset` function in `statistics_model.py` acts as the central bottleneck for these parameters across all modules.

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `period` | str | "yearly" | Specifies data frequency (daily, weekly, monthly, quarterly, yearly). |
| `growth` | bool | False | Whether to return the growth of the metric instead of actual values. |
| `lag` | int \| list[int] | 1 | Number of periods to lag the growth calculation. |
| `rounding` | int \| None | None | Decimal places to round results (falls back to toolkit default). |
| `trailing` | int \| None | None | Number of periods for rolling summation (e.g., 4 for TTM). |
| `rolling` | int \| None | None | Rolling window size for smoothing (Simple Moving Average). |
| `standardize`| bool | False | Whether to standardize (Z-Score) the result. |

**Sources:** [financetoolkit/utilities/statistics_model.py:98-147](), [financetoolkit/toolkit_controller.py:110-116]()

For details, see [Parameter Conventions](#14.1).

---

## Period Translation and Aggregation

The toolkit supports multiple time periods, mapping natural language period names to internal pandas frequency symbols via `PERIOD_TRANSLATION`.

```mermaid
graph LR
    subgraph "Natural Language Period"
        Daily["'daily'"]
        Weekly["'weekly'"]
        Monthly["'monthly'"]
        Quarterly["'quarterly'"]
        Yearly["'yearly'"]
    end
    
    subgraph "Code Entity: PERIOD_TRANSLATION"
        Dict["statistics_model.py"]
    end
    
    subgraph "Pandas Frequency Space"
        FreqD["'D'"]
        FreqW["'W'"]
        FreqM["'M'"]
        FreqQ["'Q'"]
        FreqY["'Y'"]
    end
    
    Daily --> Dict
    Weekly --> Dict
    Monthly --> Dict
    Quarterly --> Dict
    Yearly --> Dict
    
    Dict --> FreqD
    Dict --> FreqW
    Dict --> FreqM
    Dict --> FreqQ
    Dict --> FreqY
```

**Sources:** [financetoolkit/utilities/statistics_model.py:17-22](), [financetoolkit/historical_model.py:32-40]()

### Frequency Mapping

The toolkit uses the following mappings for resamplers and statistical scaling:

*   **`PERIOD_TRANSLATION`**: Maps "weekly" to "W", "monthly" to "M", etc., for dataframe frequency setting. [financetoolkit/utilities/statistics_model.py:17-22]()
*   **`PERIODS_PER_YEAR`**: Defines the number of observations in a year (e.g., 252 for daily, 4 for quarterly) to facilitate annualized rate conversions. [financetoolkit/utilities/statistics_model.py:33-39]()
*   **`VOLATILITY_WINDOW_TRANSLATION`**: Scales daily variance/volatility by the trading days in a specific period. [financetoolkit/utilities/statistics_model.py:25-30]()

### Fiscal to Calendar Alignment

A critical pattern in the toolkit is the alignment of off-calendar fiscal years. The function `convert_period_end_dates_to_calendar_periods` applies a "majority rule" to ensure that companies with different fiscal year ends (e.g., NVIDIA ending in January) are comparable in the same output table.

**Sources:** [financetoolkit/helpers.py:18-61]()

---

## Rolling and Trailing Windows

Rolling windows are used for smoothing data, while trailing windows are used for aggregations like Trailing Twelve Months (TTM).

```mermaid
graph TB
    subgraph "Input Space"
        RawData["Raw Financial Data<br/>(e.g. Quarterly Revenue)"]
    end

    subgraph "Code Entity: finalize_dataset"
        Rolling["dataset.rolling(window=rolling).mean()"]
        Trailing["dataset.rolling(window=trailing).sum()"]
    end

    subgraph "Output Space"
        TTM["TTM Aggregation<br/>(trailing=4)"]
        SMA["Smoothed Series<br/>(rolling=5)"]
    end

    RawData --> Rolling
    RawData --> Trailing
    Rolling --> SMA
    Trailing --> TTM
```

**Sources:** [financetoolkit/utilities/statistics_model.py:154-158]()

### The Transpose-Process-Transpose Pattern

Because financial statements are typically stored with periods as columns and tickers/metrics as rows, but pandas `.rolling()` operates on rows, the toolkit frequently uses transpositions:

1.  **`.T`**: Transpose to put dates on the index.
2.  **`.rolling(n).mean()`**: Apply the statistical window.
3.  **`.T`**: Transpose back to the original format.

**Sources:** [financetoolkit/ratios/ratios_controller.py:636-642](), [financetoolkit/utilities/statistics_model.py:124-129]()

---

## Growth and Standardization

Growth and Z-Score standardization are applied as post-processing steps in `finalize_dataset`.

*   **Growth Calculation**: Uses `calculate_growth` which handles both single integer lags (e.g., `lag=1` for YoY) and lists of lags (e.g., `lag=[1, 3, 5]`). It calculates `(current - previous) / previous`. [financetoolkit/utilities/statistics_model.py:160-163](), [financetoolkit/utilities/statistics_model.py:237-295]()
*   **Standardization**: Uses `calculate_standardization` to compute Z-Scores `(x - mean) / std`. If growth is also requested, standardization is applied to the growth values. [financetoolkit/utilities/statistics_model.py:165-168](), [financetoolkit/utilities/statistics_model.py:302-343]()

---

## Error Handling Pattern

The toolkit uses a specialized decorator `handle_errors` to ensure that a single missing line item from a data provider does not crash an entire multi-ticker analysis.

*   **KeyError/IndexError**: Logged as "missing data"; returns an empty Series.
*   **ValueError/ZeroDivisionError**: Logged as computation errors; returns an empty Series.
*   **AttributeError/TypeError**: Always raised, as these indicate code defects.
*   **Strict Mode**: If `FINANCETOOLKIT_STRICT_ERRORS` is enabled, all exceptions are raised immediately.

**Sources:** [financetoolkit/utilities/error_model.py:64-166]()

---

## Sources:
- [financetoolkit/toolkit_controller.py:110-116]()
- [financetoolkit/utilities/statistics_model.py:17-171]()
- [financetoolkit/utilities/statistics_model.py:237-343]()
- [financetoolkit/helpers.py:18-61]()
- [financetoolkit/utilities/error_model.py:64-166]()
- [financetoolkit/ratios/ratios_controller.py:130-228]()
- [financetoolkit/ratios/ratios_controller.py:636-642]()

---

