<!-- source: DeepWiki mcp.deepwiki.com · repo goldmansachs/gs-quant · page 7 Analytics and Reporting · fetched 2026-11-12 -->

# Analytics and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gs_quant/api/gs/data.py](gs_quant/api/gs/data.py)
- [gs_quant/data/dataset.py](gs_quant/data/dataset.py)
- [gs_quant/test/api/test_gs_data_tracing.py](gs_quant/test/api/test_gs_data_tracing.py)
- [gs_quant/test/data/test_dataset.py](gs_quant/test/data/test_dataset.py)
- [gs_quant/test/data/test_dataset_tracing.py](gs_quant/test/data/test_dataset_tracing.py)
- [gs_quant/test/timeseries/test_analysis.py](gs_quant/test/timeseries/test_analysis.py)
- [gs_quant/test/timeseries/test_datetime.py](gs_quant/test/timeseries/test_datetime.py)
- [gs_quant/test/timeseries/test_helper.py](gs_quant/test/timeseries/test_helper.py)
- [gs_quant/test/timeseries/test_measures.py](gs_quant/test/timeseries/test_measures.py)
- [gs_quant/test/timeseries/test_measures_rates.py](gs_quant/test/timeseries/test_measures_rates.py)
- [gs_quant/test/tracing/test_tracing.py](gs_quant/test/tracing/test_tracing.py)
- [gs_quant/timeseries/analysis.py](gs_quant/timeseries/analysis.py)
- [gs_quant/timeseries/datetime.py](gs_quant/timeseries/datetime.py)
- [gs_quant/timeseries/helper.py](gs_quant/timeseries/helper.py)
- [gs_quant/timeseries/measures.py](gs_quant/timeseries/measures.py)
- [gs_quant/timeseries/measures_rates.py](gs_quant/timeseries/measures_rates.py)
- [gs_quant/tracing/tracing.py](gs_quant/tracing/tracing.py)

</details>



The analytics layer in `gs-quant` provides a high-level functional interface for financial time series manipulation, market data measurement, and date management. It bridges raw data retrieved via `GsDataApi` with quantitative applications like backtesting and risk reporting.

## Overview and Architecture

The analytics system is organized into specialized modules for time series algebra, financial measures, and temporal utilities. It utilizes `pandas` as the underlying data structure, often extending it with metadata (e.g., `ExtendedSeries`) to track data provenance.

```mermaid
graph TB
    subgraph "Analytics Core"
        TSA["Time Series Analysis<br/>(gs_quant.timeseries)"]
        MDM["Market Data Measures<br/>(measures.py / measures_rates.py)"]
        CDM["Calendar & Date Management<br/>(datetime.py / gscalendar.py)"]
    end

    subgraph "Data & Context"
        DC["DataContext<br/>(data/core.py)"]
        DS["Dataset<br/>(data/dataset.py)"]
        GDA["GsDataApi<br/>(api/gs/data.py)"]
    end

    subgraph "Observability"
        TRC["Tracing & Utilities<br/>(tracing/tracing.py)"]
    end

    DS --> TSA
    GDA --> MDM
    DC --> TSA
    TSA --> MDM
    CDM --> TSA
    TSA --> TRC
```

**Sources:** [gs_quant/timeseries/measures.py:30-58](), [gs_quant/api/gs/data.py:52-179](), [gs_quant/tracing/tracing.py:1-40]()

## Time Series Analysis

The core time series library provides functions for aligning disparate datasets, interpolating missing values, and performing window-based analysis. It includes a `Window` class to handle both observation-based (integer) and time-based (string/DateOffset) rolling windows.

*   **Algebra & Alignment**: Functions like `align` and `union` synchronize series using various `Interpolate` methods (intersect, step, nan, zero, time). [gs_quant/timeseries/datetime.py:76-149]()
*   **Analysis**: Core operations such as `diff`, `lag`, `smooth_spikes`, and `smooth_outliers` for data cleaning and transformation. [gs_quant/timeseries/analysis.py:42-175]()
*   **Decorators**: The `plot_function` and `plot_measure` decorators allow these functions to be registered and utilized by the Marquee Plot Service. [gs_quant/timeseries/helper.py:35-58]()

For details, see [Time Series Analysis](#7.1).

**Sources:** [gs_quant/timeseries/datetime.py:152-156](), [gs_quant/timeseries/helper.py:139-175](), [gs_quant/timeseries/analysis.py:1-33]()

## Market Data Measures

Market data measures are specialized functions that query the GS Data Lake to return financial metrics. These functions often map a user-friendly name (e.g., `implied_volatility`) to a specific `QueryType` and `Dataset`.

```mermaid
graph LR
    subgraph "Measure Mapping"
        M_EQ["implied_volatility_eq()"] -- "QueryType" --> IV["IMPLIED_VOLATILITY"]
        M_FX["fwd_points()"] -- "QueryType" --> FP["FWD_POINTS"]
        M_RT["swap_rate()"] -- "QueryType" --> SR["SWAP_RATE"]
    end

    subgraph "Data Retrieval"
        IV --> GDA["GsDataApi.query_data()"]
        FP --> GDA
        SR --> GDA
    end

    subgraph "Return Types"
        GDA --> ES["ExtendedSeries<br/>(pd.Series + dataset_ids)"]
    end
```

**Sources:** [gs_quant/api/gs/data.py:52-179](), [gs_quant/timeseries/measures.py:86-101](), [gs_quant/timeseries/measures_rates.py:28-50]()

*   **Asset Classes**: Specific measures exist for Equities (implied vol, dividends), FX (forward points, spot carry), and Rates (swap rates, swaption premiums). [gs_quant/timeseries/measures_rates.py:145-200]()
*   **Portfolio Measures**: High-level analytics for portfolios, including `factor_exposure`, `pnl`, and `daily_risk`. [gs_quant/api/gs/data.py:133-139]()

For details, see [Market Data Measures](#7.2).

## Calendar and Date Management

This subsystem handles the complexities of financial calendars, business day conventions, and relative date logic.

*   **Relative Dates**: The `RelativeDate` and `RelativeDateSchedule` classes allow for date logic like "1m-1d" (one month minus one day). [gs_quant/timeseries/datetime.py:55-56]()
*   **Holiday Calendars**: Integration with `GsCalendar` provides access to global holiday data, used for business day adjustments (`bRule`). [gs_quant/timeseries/measures.py:40-41]()
*   **Day Counting**: Support for various day count fractions (e.g., ACT/360, 30/360) via `day_count_fraction`. [gs_quant/timeseries/datetime.py:36-37]()

For details, see [Calendar and Date Management](#7.3).

**Sources:** [gs_quant/timeseries/datetime.py:17-38](), [gs_quant/timeseries/measures.py:104-112]()

## Tracing and Utilities

Observability is integrated into the analytics layer via `OpenTelemetry`. This allows developers to trace the execution of complex calculations and monitor API latency.

*   **Tracer**: A context manager used to wrap analytical blocks. It captures spans, tags (like `dataset_id`), and logs events. [gs_quant/tracing/tracing.py:114-137]()
*   **Span Management**: `TracingSpan` and `SpanConsumer` facilitate the collection and export of trace data. [gs_quant/tracing/tracing.py:53-80]()
*   **Concurrency**: The `ThreadPoolManager` is used within measures to parallelize data requests across multiple assets. [gs_quant/timeseries/measures.py:33-33]()

For details, see [Tracing and Utilities](#7.4).

**Sources:** [gs_quant/tracing/tracing.py:138-216](), [gs_quant/data/dataset.py:36-36]()

---

