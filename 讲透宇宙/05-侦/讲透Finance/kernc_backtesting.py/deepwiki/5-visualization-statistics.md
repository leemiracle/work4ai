<!-- source: DeepWiki mcp.deepwiki.com · repo kernc/backtesting.py · page 5 Visualization & Statistics · fetched 2026-11-12 -->

# Visualization & Statistics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtesting/_plotting.py](backtesting/_plotting.py)
- [backtesting/_stats.py](backtesting/_stats.py)

</details>



This document covers the visualization and statistics subsystems in backtesting.py, which analyze backtest results and present them through interactive charts and performance metrics. These systems process the output from `Backtest.run()` and `Backtest.optimize()` to compute performance statistics and generate visual reports.

For detailed information about specific performance metrics and their calculations, see [Performance Metrics](#5.1). For comprehensive documentation of plotting capabilities and Bokeh integration, see [Plotting Functions](#5.2). For optimization result visualization, see [Heatmaps & Optimization Visualization](#5.3).

## Overview

The visualization and statistics subsystems are implemented in two primary modules:

| Module | Purpose | Key Functions |
|--------|---------|---------------|
| `backtesting/_stats.py` | Computes performance metrics from trade history and equity data | `compute_stats()`, `compute_drawdown_duration_peaks()`, `geometric_mean()` |
| `backtesting/_plotting.py` | Generates interactive Bokeh visualizations of backtest results | `plot()`, `plot_heatmaps()`, `set_bokeh_output()` |

These modules work together to transform raw backtest results into actionable insights through statistical analysis and visual presentation.

## System Architecture

The following diagram illustrates how the visualization and statistics subsystems integrate with the core backtesting engine:

**Visualization and Statistics System Map**
```mermaid
graph TB
    subgraph "Core Engine [backtesting.py]"
        Backtest["Backtest"]
        Strategy["Strategy"]
        Broker["_Broker"]
    end
    
    subgraph "Raw Results [backtesting.py]"
        Trades["List[Trade]"]
        EquityCurve["equity: np.ndarray"]
        OHLC["ohlc_data: pd.DataFrame"]
        Indicators["indicators: List[_Indicator]"]
    end
    
    subgraph "Stats Engine [_stats.py]"
        ComputeStats["compute_stats()"]
        GeometricMean["geometric_mean()"]
        DDPeaks["compute_drawdown_duration_peaks()"]
        StatsClass["_Stats (pd.Series)"]
    end
    
    subgraph "Statistics Output"
        Metrics["Performance Metrics<br/>(Sharpe, Win Rate, etc.)"]
        EquityDF["_equity_curve: pd.DataFrame"]
        TradesDF["_trades: pd.DataFrame"]
    end
    
    subgraph "Plotting Engine [_plotting.py]"
        PlotFunc["plot()"]
        PlotHeatmaps["plot_heatmaps()"]
        BokehOutput["set_bokeh_output()"]
    end
    
    subgraph "Visualization Output"
        InteractiveChart["Interactive Bokeh Chart<br/>(OHLC, Equity, Indicators)"]
        HeatmapGrid["Parameter Heatmaps<br/>(Optimization Results)"]
    end
    
    Backtest --> Trades
    Backtest --> EquityCurve
    Backtest --> OHLC
    Strategy --> Indicators
    
    Trades --> ComputeStats
    EquityCurve --> ComputeStats
    OHLC --> ComputeStats
    Strategy --> ComputeStats
    
    ComputeStats --> GeometricMean
    ComputeStats --> DDPeaks
    ComputeStats --> StatsClass
    
    StatsClass --> Metrics
    StatsClass --> EquityDF
    StatsClass --> TradesDF
    
    Metrics --> PlotFunc
    EquityDF --> PlotFunc
    TradesDF --> PlotFunc
    Indicators --> PlotFunc
    OHLC --> PlotFunc
    
    PlotFunc --> InteractiveChart
    
    Metrics --> PlotHeatmaps
    PlotHeatmaps --> HeatmapGrid
```

**Sources:** [backtesting/_stats.py:37-189](), [backtesting/_plotting.py:190-718]()

## Data Flow Through Statistics Computation

The `compute_stats()` function is the primary entry point for statistical analysis. It processes trade data, equity curves, and OHLC data to produce comprehensive performance metrics:

**ComputeStats Data Processing Flow**
```mermaid
graph LR
    subgraph "Input Data Entities"
        TradesInput["trades: List[Trade] or pd.DataFrame"]
        EquityInput["equity: np.ndarray"]
        OHLCInput["ohlc_data: pd.DataFrame"]
        StrategyInput["strategy_instance: Strategy | None"]
        RFR["risk_free_rate: float = 0"]
    end
    
    subgraph "compute_stats() Internal Logic"
        DDCalc["Drawdown Calculation<br/>dd = 1 - equity / cummax(equity)"]
        DDDur["compute_drawdown_duration_peaks()"]
        EquityDFBuild["Build equity_df<br/>(Equity, DrawdownPct, DrawdownDuration)"]
        TradesDFBuild["Build trades_df<br/>(Size, Entry/Exit, PnL, etc.)"]
        IndicatorJoin["Join indicator values<br/>at entry/exit bars"]
        MetricsCalc["Calculate Metrics<br/>(Sharpe, Sortino, Win Rate, etc.)"]
    end
    
    subgraph "Output: _Stats (pd.Series)"
        BasicMetrics["Start, End, Duration<br/>Equity Final, Return"]
        RiskMetrics["Sharpe Ratio, Sortino Ratio<br/>Volatility, Max Drawdown"]
        TradeMetrics["# Trades, Win Rate<br/>Avg Trade, Profit Factor"]
        PrivateData["_strategy, _equity_curve<br/>_trades"]
    end
    
    TradesInput --> TradesDFBuild
    EquityInput --> DDCalc
    OHLCInput --> MetricsCalc
    StrategyInput --> IndicatorJoin
    RFR --> MetricsCalc
    
    DDCalc --> DDDur
    DDDur --> EquityDFBuild
    
    TradesDFBuild --> IndicatorJoin
    IndicatorJoin --> MetricsCalc
    EquityDFBuild --> MetricsCalc
    
    MetricsCalc --> BasicMetrics
    MetricsCalc --> RiskMetrics
    MetricsCalc --> TradeMetrics
    MetricsCalc --> PrivateData
```

**Sources:** [backtesting/_stats.py:37-189]()

## Data Flow Through Visualization

The `plot()` function transforms statistical results and raw data into interactive Bokeh charts. It handles data resampling, indicator plotting, trade markers, and equity curve visualization:

```mermaid
graph TB
    subgraph "Input to plot()"
        Results["results: pd.Series<br/>(from compute_stats)"]
        DF["df: pd.DataFrame<br/>(OHLC data)"]
        IndicatorsIn["indicators: List[_Indicator]"]
        PlotConfig["Configuration flags<br/>(plot_equity, plot_volume, etc.)"]
    end
    
    subgraph "Data Preparation"
        ExtractData["Extract _equity_curve<br/>and _trades from results"]
        Resample["_maybe_resample_data()<br/>(if > 10000 candles)"]
        ResetIndex["Reset index for Bokeh<br/>(linear x-axis)"]
    end
    
    subgraph "Figure Generation"
        MainOHLC["fig_ohlc: OHLC candlesticks<br/>_plot_ohlc()"]
        EquityFig["Equity curve figure<br/>_plot_equity_section()"]
        DDFig["Drawdown figure<br/>_plot_drawdown_section()"]
        PLFig["P/L markers figure<br/>_plot_pl_section()"]
        VolumeFig["Volume bars figure<br/>_plot_volume_section()"]
        IndicatorFigs["Indicator figures<br/>_plot_indicators()"]
        TradeFig["Trade markers on OHLC<br/>_plot_ohlc_trades()"]
    end
    
    subgraph "Bokeh Assembly"
        GridLayout["gridplot()<br/>(arrange figures vertically)"]
        Tooltips["HoverTool with<br/>formatted tooltips"]
        Crosshair["CrosshairTool<br/>(linked across figures)"]
        Autoscale["CustomJS callback<br/>for y-axis autoscaling"]
    end
    
    subgraph "Output"
        HTMLFile["HTML file or<br/>Jupyter notebook display"]
        BokehShow["show() browser or inline"]
    end
    
    Results --> ExtractData
    DF --> Resample
    IndicatorsIn --> Resample
    PlotConfig --> EquityFig
    
    ExtractData --> Resample
    Resample --> ResetIndex
    
    ResetIndex --> MainOHLC
    ResetIndex --> EquityFig
    ResetIndex --> DDFig
    ResetIndex --> PLFig
    ResetIndex --> VolumeFig
    ResetIndex --> IndicatorFigs
    ResetIndex --> TradeFig
    
    MainOHLC --> GridLayout
    EquityFig --> GridLayout
    DDFig --> GridLayout
    PLFig --> GridLayout
    VolumeFig --> GridLayout
    IndicatorFigs --> GridLayout
    
    GridLayout --> Tooltips
    GridLayout --> Crosshair
    GridLayout --> Autoscale
    
    Tooltips --> BokehShow
    Crosshair --> BokehShow
    Autoscale --> BokehShow
    BokehShow --> HTMLFile
```

**Sources:** [backtesting/_plotting.py:190-718]()

## Key Components and Their Roles

### Statistics Module (`_stats.py`)

**`compute_stats()` function** [backtesting/_stats.py:37-189]()

The primary statistics computation function. It accepts:
- `trades`: List of `Trade` objects or pre-processed DataFrame
- `equity`: NumPy array of equity values at each bar
- `ohlc_data`: DataFrame with OHLC data including the datetime index
- `strategy_instance`: Optional Strategy instance for extracting indicator values
- `risk_free_rate`: Risk-free rate for Sharpe/Sortino calculations (default: 0)

Returns a `_Stats` object (subclass of `pd.Series`) containing all computed metrics plus private fields `_strategy`, `_equity_curve`, and `_trades`.

**`compute_drawdown_duration_peaks()` function** [backtesting/_stats.py:14-27]()

Calculates drawdown duration and peak drawdown values from a drawdown series. Returns two Series: duration and peak drawdown at each point.

**`geometric_mean()` function** [backtesting/_stats.py:30-34]()

Computes the geometric mean of returns, used for annualized return calculations. Handles negative returns by returning 0.

**`_Stats` class** [backtesting/_stats.py:192-200]()

Custom subclass of `pd.Series` that provides formatted display of statistics with appropriate precision and row limits.

### Plotting Module (`_plotting.py`)

**`plot()` function** [backtesting/_plotting.py:190-718]()

The main plotting function that generates comprehensive backtest visualizations. Key parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `results` | `pd.Series` | Output from `compute_stats()` |
| `df` | `pd.DataFrame` | OHLC data |
| `indicators` | `List[_Indicator]` | Strategy indicators to plot |
| `filename` | `str` | Output HTML filename (default: auto-generated) |
| `plot_equity` | `bool` | Show equity curve (default: True) |
| `plot_return` | `bool` | Show return curve (default: False) |
| `plot_volume` | `bool` | Show volume bars (default: True) |
| `plot_drawdown` | `bool` | Show drawdown chart (default: False) |
| `plot_trades` | `bool` | Show trade markers (default: True) |
| `resample` | `bool` or `str` | Resample if >10k candles (default: True) |
| `superimpose` | `bool` or `str` | Overlay downsampled OHLC (default: True) |

**`plot_heatmaps()` function** [backtesting/_plotting.py:721-785]()

Generates heatmap visualizations for optimization results. Requires a `pd.Series` with `MultiIndex` (returned by `Backtest.optimize(..., return_heatmap=True)`).

**`set_bokeh_output()` function** [backtesting/_plotting.py:63-70]()

Configures Bokeh output mode (notebook vs. file). Automatically detects Jupyter environments but can be overridden.

**Helper Functions** [backtesting/_plotting.py:73-115]()

- `_windos_safe_filename()`: Sanitizes filenames for Windows compatibility
- `_bokeh_reset()`: Resets Bokeh state between plots
- `_watermark()`: Adds branding watermark to figures
- `colorgen()`: Generates cycling colors for plot elements
- `lightness()`: Adjusts color lightness for visual hierarchy

## Data Resampling Strategy

When dealing with large datasets (>10,000 candles), the plotting system automatically resamples data to maintain performance:

```mermaid
graph TD
    CheckSize{"len(df) > 10000?"}
    CalcFreq["Calculate required frequency<br/>based on timespan / 10000"]
    ResampleOHLC["Resample OHLC with OHLCV_AGG"]
    ResampleIndicators["Resample indicators<br/>(mean or first)"]
    ResampleEquity["Resample equity with _EQUITY_AGG"]
    ResampleTrades["Resample trades with TRADES_AGG<br/>+ weighted returns"]
    ReturnOriginal["Return original data"]
    ReturnResampled["Return resampled data"]
    
    CheckSize -->|Yes| CalcFreq
    CheckSize -->|No| ReturnOriginal
    CalcFreq --> ResampleOHLC
    ResampleOHLC --> ResampleIndicators
    ResampleIndicators --> ResampleEquity
    ResampleEquity --> ResampleTrades
    ResampleTrades --> ReturnResampled
```

**Sources:** [backtesting/_plotting.py:117-187]()

The resampling process uses aggregation dictionaries from `backtesting.lib`:
- `OHLCV_AGG`: Aggregates OHLC data (first open, max high, min low, last close, sum volume) [backtesting/_plotting.py:144-145]()
- `TRADES_AGG`: Aggregates trade statistics (size, duration, entry/exit prices) [backtesting/_plotting.py:179-180]()
- `_EQUITY_AGG`: Aggregates equity curve data [backtesting/_plotting.py:162]()

## Configuration and Customization

### Bokeh Output Mode

The module automatically detects Jupyter notebook environments [backtesting/_plotting.py:51-60]() and configures Bokeh accordingly. Users can override this using `set_bokeh_output()` [backtesting/_plotting.py:63-70]().

### Plot Customization

The `plot()` function accepts numerous flags to customize the visualization including `plot_equity`, `plot_return`, `plot_pl`, `plot_volume`, `plot_drawdown`, and `plot_trades` [backtesting/_plotting.py:190-199]().

### Visual Constants

Key constants control the visual appearance:
- `_MAX_CANDLES = 10_000`: Maximum candles before resampling [backtesting/_plotting.py:113]()
- `_INDICATOR_HEIGHT = 50`: Default height for indicator subplots [backtesting/_plotting.py:114]()

## Statistics Computation Details

### Equity Curve Processing

The equity curve DataFrame contains three columns [backtesting/_stats.py:50-54]():
- `Equity`: Raw equity values
- `DrawdownPct`: Percentage drawdown from high-water mark
- `DrawdownDuration`: Duration of current drawdown period

### Trade DataFrame Enrichment

When `strategy_instance` is provided, the trades DataFrame is enriched with indicator values at entry and exit bars [backtesting/_stats.py:79-85]():

```python
for ind in strategy_instance._indicators:
    ind = np.atleast_2d(ind)
    for i, values in enumerate(ind):
        suffix = f'_{i}' if len(ind) > 1 else ''
        trades_df[f'Entry_{ind.name}{suffix}'] = values[trades_df['EntryBar'].values]
        trades_df[f'Exit_{ind.name}{suffix}'] = values[trades_df['ExitBar'].values]
```

### Annualized Metrics

Annualized return and volatility are computed using geometric mean compounding [backtesting/_stats.py:135-141](), which differs from simpler arithmetic approaches.

## JavaScript Integration

The plotting system includes custom JavaScript callbacks for enhanced interactivity:

**Autoscale Callback** [backtesting/_plotting.py:47-49]()

Loaded from `autoscale_cb.js`, this `_AUTOSCALE_JS_CALLBACK` dynamically adjusts y-axis ranges when zooming or panning.

**Date Formatter**

A `CustomJSTickFormatter` (or `FuncTickFormatter` for Bokeh < 3.0) is used to handle axis labels [backtesting/_plotting.py:35-38]().

**Sources:** [backtesting/_plotting.py:47-49](), [backtesting/_plotting.py:35-38]()

---

