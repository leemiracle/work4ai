<!-- source: DeepWiki mcp.deepwiki.com · repo JerBouma/FinanceToolkit · page 8 Technical Analysis Module · fetched 2026-11-12 -->

# Technical Analysis Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/performance/helpers.py](financetoolkit/performance/helpers.py)
- [financetoolkit/technicals/__init__.py](financetoolkit/technicals/__init__.py)
- [financetoolkit/technicals/breadth_model.py](financetoolkit/technicals/breadth_model.py)
- [financetoolkit/technicals/helpers.py](financetoolkit/technicals/helpers.py)
- [financetoolkit/technicals/momentum_model.py](financetoolkit/technicals/momentum_model.py)
- [financetoolkit/technicals/overlap_model.py](financetoolkit/technicals/overlap_model.py)
- [financetoolkit/technicals/technicals_controller.py](financetoolkit/technicals/technicals_controller.py)
- [financetoolkit/technicals/volatility_model.py](financetoolkit/technicals/volatility_model.py)
- [tests/csv/test_toolkit_controller/test_toolkit_technicals.csv](tests/csv/test_toolkit_controller/test_toolkit_technicals.csv)
- [tests/csv/test_toolkit_controller/test_toolkit_technicals_1.csv](tests/csv/test_toolkit_controller/test_toolkit_technicals_1.csv)
- [tests/csv/test_toolkit_controller/test_toolkit_technicals_2.csv](tests/csv/test_toolkit_controller/test_toolkit_technicals_2.csv)
- [tests/technical/csv/test_technical_controller/test_collect_all_indicators.csv](tests/technical/csv/test_technical_controller/test_collect_all_indicators.csv)
- [tests/technical/csv/test_technical_controller/test_collect_all_indicators_1.csv](tests/technical/csv/test_technical_controller/test_collect_all_indicators_1.csv)
- [tests/technical/csv/test_technical_controller/test_collect_all_indicators_2.csv](tests/technical/csv/test_technical_controller/test_collect_all_indicators_2.csv)
- [tests/technical/csv/test_technical_controller/test_collect_overlap_indicators.csv](tests/technical/csv/test_technical_controller/test_collect_overlap_indicators.csv)
- [tests/technical/csv/test_technical_controller/test_collect_overlap_indicators_1.csv](tests/technical/csv/test_technical_controller/test_collect_overlap_indicators_1.csv)
- [tests/technical/csv/test_technical_controller/test_collect_overlap_indicators_2.csv](tests/technical/csv/test_technical_controller/test_collect_overlap_indicators_2.csv)
- [tests/technical/test_breadth_model.py](tests/technical/test_breadth_model.py)
- [tests/technical/test_momentum_model.py](tests/technical/test_momentum_model.py)
- [tests/technical/test_overlap_model.py](tests/technical/test_overlap_model.py)
- [tests/technical/test_volatility_model.py](tests/technical/test_volatility_model.py)

</details>



The Technical Analysis Module provides 40+ technical indicators for analyzing price and volume data. The module is implemented in [financetoolkit/technicals/]() and organized into four model categories: breadth, momentum, overlap, and volatility. All indicators operate exclusively on historical OHLC (Open, High, Low, Close) and volume data retrieved from the Toolkit's data acquisition pipeline.

The module is accessed via the `technicals` property of the `Toolkit` class, which lazily initializes a `Technicals` controller instance defined in [financetoolkit/technicals/technicals_controller.py:30-94](). This controller provides both individual indicator methods (`get_*`) and collector methods (`collect_*_indicators`) that aggregate indicators by category.

**Related Modules:**
- **Risk Analysis Module** ([Risk Analysis Module](#7)) - Uses technical indicators like Ulcer Index for downside risk measurement.
- **Performance Analysis Module** ([Performance Analysis Module](#6)) - May use technical signals for performance attribution.
- **Data Acquisition Pipeline** ([Data Acquisition Pipeline](#2.2)) - Provides historical data consumed by technical indicators.

## Architecture and File Structure

The module implements a controller-model separation where `technicals_controller.py` handles data selection, parameter validation, and output formatting, while model files contain pure calculation logic.

### Technical Analysis System Map
Title: Technical Analysis Architecture
```mermaid
graph TB
    subgraph "Controller Layer"
        TC["Technicals Controller<br/>(technicals_controller.py)"]
    end
    
    subgraph "Model Layer"
        BM["breadth_model.py<br/>(Breadth Indicators)"]
        MM["momentum_model.py<br/>(Momentum Indicators)"]
        OM["overlap_model.py<br/>(Overlap Indicators)"]
        VM["volatility_model.py<br/>(Volatility Indicators)"]
    end
    
    subgraph "Utility & Helper Layer"
        HE["helpers.py<br/>(handle_errors)"]
        SM["statistics_model.py<br/>(calculate_growth)"]
    end
    
    TC -->|"get_mcclellan_oscillator()"| BM
    TC -->|"get_relative_strength_index()"| MM
    TC -->|"get_moving_average()"| OM
    TC -->|"get_bollinger_bands()"| VM
    
    TC -.-> HE
    TC -.-> SM
```
Sources: [financetoolkit/technicals/technicals_controller.py:9-21](), [financetoolkit/technicals/technicals_controller.py:30-94]()

## Indicator Categories

The 40+ indicators are divided into four primary categories, each with its own model file and collector method.

### 1. Momentum and Oscillator Indicators
Momentum indicators measure the rate of price change and trend strength. These include the Relative Strength Index (RSI), MACD, and Stochastic Oscillator.
*   **Model:** `momentum_model.py`
*   **Collector:** `collect_momentum_indicators()`
*   **For details, see [Momentum and Oscillator Indicators](#8.1)**

### 2. Volatility and Overlap Indicators
Volatility indicators measure the magnitude of price fluctuations (e.g., Bollinger Bands, ATR), while overlap indicators are overlaid on price charts (e.g., SMAs, EMAs, Ichimoku Cloud).
*   **Models:** `volatility_model.py`, `overlap_model.py`
*   **Collectors:** `collect_volatility_indicators()`, `collect_overlap_indicators()`
*   **For details, see [Volatility and Overlap Indicators](#8.2)**

### 3. Volume and Breadth Indicators
Volume indicators use trading activity to confirm trends (e.g., OBV, Chaikin Money Flow), while breadth indicators measure market participation (e.g., McClellan Oscillator, TRIN).
*   **Model:** `breadth_model.py`
*   **Collector:** `collect_breadth_indicators()`
*   **For details, see [Volume and Breadth Indicators](#8.3)**

Sources: [financetoolkit/technicals/technicals_controller.py:31-36](), [financetoolkit/technicals/technicals_controller.py:84-93]()

## Calculation Logic and Data Flow

All indicators are calculated from OHLC data. The controller manages the pipeline from raw data to formatted DataFrames.

### Indicator Calculation Pipeline
Title: Technical Indicator Data Flow
```mermaid
flowchart TD
    U["User calls get_moving_average()"] --> TC["Technicals.get_moving_average()"]
    TC --> V["Validation & Period Selection<br/>(daily, weekly, etc.)"]
    V --> M["overlap_model.get_moving_average()"]
    M --> R["rolling().mean() Calculation"]
    R --> P["Post-Processing<br/>(Growth, Rounding, Standardize)"]
    P --> F["Final MultiIndex DataFrame"]
    
    subgraph "Error Handling"
        H["handle_errors decorator"] -.-> M
        H -.-> R
    end
```
Sources: [financetoolkit/technicals/technicals_controller.py:95-151](), [financetoolkit/technicals/overlap_model.py:10-36]()

### Key Calculation Parameters
The module uses a standardized set of parameters across all indicator methods:
*   `period`: The data frequency (daily, weekly, monthly, quarterly, yearly) [financetoolkit/technicals/technicals_controller.py:109]().
*   `window`: The lookback period for the calculation [financetoolkit/technicals/technicals_controller.py:110]().
*   `growth`: If True, calculates the period-over-period change of the indicator [financetoolkit/technicals/technicals_controller.py:113]().
*   `standardize`: If True, applies Z-Score standardization to the result [financetoolkit/technicals/technicals_controller.py:115-117]().

Sources: [financetoolkit/technicals/technicals_controller.py:96-118](), [financetoolkit/utilities/statistics_model.py:17-21]()

## Error Handling

The module utilizes a specialized `handle_errors` decorator defined in [financetoolkit/technicals/helpers.py:72](). This decorator catches common financial data issues:
*   **KeyError:** Missing columns like "Adj Close" or "Volume" in the input data.
*   **ValueError:** Insufficient data points to satisfy the requested `window`.
*   **ZeroDivisionError:** Occurs in oscillators when the price range is zero.

When an error is caught, the system logs the issue and returns an empty `pd.Series` to prevent the entire analysis pipeline from crashing [financetoolkit/performance/helpers.py:170-208]().

Sources: [financetoolkit/technicals/helpers.py:16](), [financetoolkit/performance/helpers.py:136-212]()

---

