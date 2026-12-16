<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/era · extra page HybridDecompositionModel: Architecture and Components · fetched 2026-11-24 -->

# HybridDecompositionModel: Architecture and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/172476116_diffs/172476116_1000_diff.html](docs/172476116_diffs/172476116_1000_diff.html)
- [docs/172476116_diffs/172476116_1001_diff.html](docs/172476116_diffs/172476116_1001_diff.html)
- [docs/172476116_diffs/172476116_1002_diff.html](docs/172476116_diffs/172476116_1002_diff.html)
- [docs/172476116_diffs/172476116_1003_diff.html](docs/172476116_diffs/172476116_1003_diff.html)
- [docs/172476116_diffs/172476116_1004_diff.html](docs/172476116_diffs/172476116_1004_diff.html)
- [docs/172476116_diffs/172476116_1005_diff.html](docs/172476116_diffs/172476116_1005_diff.html)
- [docs/172476116_diffs/172476116_1006_diff.html](docs/172476116_diffs/172476116_1006_diff.html)

</details>



The `HybridDecompositionModel` is a sophisticated forecasting framework developed by ERA for the GIFT-Eval benchmark. It utilizes a modular additive or multiplicative decomposition pipeline that sequentially extracts base levels, trends, and multiple seasonalities, followed by residual correction [docs/172476116_diffs/172476116_1000_diff.html:138-140]().

## Pipeline Overview

The core logic resides in `fit_and_predict_fn`, which processes input time series through a series of transformations and component extractions. The model is designed to be highly configurable via a `config_list` that defines up to 8 distinct forecasting strategies [docs/172476116_diffs/172476116_1000_diff.html:144-150]().

### Data Flow and Preprocessing
1.  **NaN Handling**: The pipeline identifies and fills missing values to ensure continuity for polyfit and window-based calculations.
2.  **Log Transformation**: If `transform_log` is enabled in the config, the series undergoes a log transform to convert multiplicative relationships into additive ones [docs/172476116_diffs/172476116_1002_diff.html:158-160]().
3.  **Sequential Boosting**: Components are extracted one-by-one. Each component is "fit" to the current residual of the series, then "subtracted" (or divided in multiplicative modes) before the next component is calculated.

### Code-to-Logic Mapping: fit_and_predict_fn
The following diagram illustrates how the `fit_and_predict_fn` coordinates the various component types.

**Logic Flow of fit_and_predict_fn**
```mermaid
graph TD
    subgraph "Preprocessing"
        A["Input Series"] --> B["Handle NaNs"]
        B --> C{"transform_log?"}
        C -- "Yes" --> D["np.log1p"]
        C -- "No" --> E["Raw Series"]
    end

    subgraph "Component Extraction Loop"
        F["base_level"] --> G["trend"]
        G --> H["seasonal_primary"]
        H --> I["seasonal_secondary"]
        I --> J["residual_correction"]
    end

    subgraph "Forecasting"
        J --> K["_calculate_trend_and_fitted"]
        K --> L["Extrapolate Components"]
        L --> M["Inverse Log Transform"]
        M --> N["Final Forecast"]
    end

    style F stroke-width:2px
    style G stroke-width:2px
    style H stroke-width:2px
    style J stroke-width:2px
```
Sources: [docs/172476116_diffs/172476116_1000_diff.html:138-160](), [docs/172476116_diffs/172476116_1002_diff.html:150-170]()

---

## Core Components

### 1. Base Level Methods
The `base_level` component anchors the series. Supported `base_level_method` options include:
*   `last_value`: Uses the final observed point (Naive approach) [docs/172476116_diffs/172476116_1000_diff.html:151-152]().
*   `median_all_history`: Provides a robust global anchor [docs/172476116_diffs/172476116_1000_diff.html:157-158]().
*   `median_last_k_window`: Uses a rolling window (e.g., `k_window_size: 30`) to capture local shifts [docs/172476116_diffs/172476116_1000_diff.html:164-165]().

### 2. Trend Calculation
Trend extraction is handled by `_calculate_trend_and_fitted`. It supports:
*   **Linear Polyfit**: Uses `np.polyfit` with `trend_degree: 1`. To prevent numerical instability, the model centers the time index before fitting [docs/172476116_diffs/172476116_1000_diff.html:166-167]().
*   **Constant Median**: A robust alternative that calculates the median of the most recent window (defined by `trend_window_multiplier`) to avoid the risks of linear extrapolation [docs/172476116_diffs/172476116_1002_diff.html:156-158]().

### 3. Seasonality (Primary and Secondary)
The model handles complex seasonality through Day-of-Week (DOW) and Hour-of-Day (HOD) interactions:
*   **Primary Seasonality**: Typically targets the dominant cycle (e.g., weekly). It uses a `seasonal_avg_window_multiplier` to determine how many past cycles to average [docs/172476116_diffs/172476116_1000_diff.html:167-168]().
*   **Secondary Seasonality**: Captures sub-cycles (e.g., daily patterns within a week) [docs/172476116_diffs/172476116_1004_diff.html:155-160]().

### 4. Residual Correction (RC)
The final stage of the pipeline addresses the remaining error:
*   **Methods**: Supports `median` or `mean` of the recent residual window (`rc_window_size`) [docs/172476116_diffs/172476116_1000_diff.html:169-170]().
*   **Damping**: To prevent residuals from dominating long-term forecasts, a `residual_correction_damping_factor` (e.g., 0.95) is applied to decay the correction over the forecast horizon [docs/172476116_diffs/172476116_1001_diff.html:153-154]().

**Component Hierarchy and Code Parameters**
```mermaid
classDiagram
    class HybridDecompositionModel {
        +fit_and_predict_fn()
        +config_list
    }
    class BaseLevel {
        +last_value
        +median_all_history
        +median_last_k_window
    }
    class Trend {
        +linear_polyfit
        +constant_median_robust
        +trend_degree
        +trend_window_multiplier
    }
    class Seasonality {
        +seasonal_primary
        +seasonal_secondary
        +seasonal_avg_window_multiplier
    }
    class ResidualCorrection {
        +rc_window_size
        +residual_correction_damping_factor
        +residual_correction_decay_enabled
    }

    HybridDecompositionModel --> BaseLevel
    HybridDecompositionModel --> Trend
    HybridDecompositionModel --> Seasonality
    HybridDecompositionModel --> ResidualCorrection
```
Sources: [docs/172476116_diffs/172476116_1000_diff.html:144-175](), [docs/172476116_diffs/172476116_1001_diff.html:145-155]()

---

## Fallback Mechanism: Seasonal Naive

In cases where the decomposition fails (e.g., insufficient data points for a specific `trend_degree` or window size), the model implements a **Seasonal Naive Fallback**. This ensures that the `fit_and_predict_fn` always returns a valid Pandas Series with a `DateTimeIndex`, preventing execution errors during the ERA search process [docs/172476116_diffs/172476116_1002_diff.html:139-145]().

Sources: [docs/172476116_diffs/172476116_1002_diff.html:139-145](), [docs/172476116_diffs/172476116_1004_diff.html:139-145]()

---

