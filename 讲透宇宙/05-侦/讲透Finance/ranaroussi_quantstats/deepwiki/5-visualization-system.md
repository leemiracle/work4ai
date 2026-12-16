<!-- source: DeepWiki mcp.deepwiki.com · repo ranaroussi/quantstats · page 5 Visualization System · fetched 2026-11-12 -->

# Visualization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quantstats/_plotting/core.py](quantstats/_plotting/core.py)
- [quantstats/_plotting/wrappers.py](quantstats/_plotting/wrappers.py)
- [quantstats/plots.py](quantstats/plots.py)

</details>



The Visualization System provides a comprehensive suite of plotting functions for portfolio analysis, implementing a two-tier architecture that separates high-level user APIs from low-level matplotlib rendering. The system includes 18+ specialized plot types organized by analytical purpose: performance overview (snapshot), return analysis (returns, log_returns, yearly_returns), distribution analysis (histogram, distribution), risk visualization (drawdown, drawdowns_periods), rolling metrics (rolling_beta, rolling_volatility, rolling_sharpe, rolling_sortino), periodic analysis (monthly_heatmap), and Monte Carlo simulations (montecarlo, montecarlo_distribution). For metric calculations used in plots, see [Statistical Analysis](#3). For report generation that orchestrates multiple plots, see [Report Generation](#6).

**Sources:** [quantstats/_plotting/wrappers.py:1-100](), [quantstats/_plotting/core.py:1-100](), [quantstats/plots.py:1-28]()

---

## Two-Tier Architecture

The visualization system uses a layered design that separates concerns between user-facing convenience functions and matplotlib rendering primitives.

```mermaid
graph TB
    subgraph "Public Entry Point"
        PlotsFacade["plots.py<br/>(facade module)"]
    end
    
    subgraph "Layer 1: High-Level Wrappers (_plotting/wrappers.py)"
        Snapshot["snapshot()<br/>3-panel overview"]
        Earnings["earnings()<br/>dollar value growth"]
        Returns["returns()<br/>cumulative returns"]
        LogReturns["log_returns()<br/>log-scaled returns"]
        DailyReturns["daily_returns()<br/>daily performance"]
        YearlyReturns["yearly_returns()<br/>EOY bar chart"]
        Distribution["distribution()<br/>return quantiles"]
        Histogram["histogram()<br/>resampled histogram"]
        Drawdown["drawdown()<br/>underwater plot"]
        DrawdownPeriods["drawdowns_periods()<br/>longest DD periods"]
        RollingBeta["rolling_beta()<br/>time-varying beta"]
        RollingVol["rolling_volatility()<br/>rolling std dev"]
        RollingSharpe["rolling_sharpe()<br/>rolling Sharpe"]
        RollingSortino["rolling_sortino()<br/>rolling Sortino"]
        MonthlyHeat["monthly_heatmap()<br/>monthly grid"]
        MC["montecarlo()<br/>from stats"]
        MCDist["montecarlo_distribution()<br/>from stats"]
    end
    
    subgraph "Layer 2: Core Rendering (_plotting/core.py)"
        PlotTimeseries["plot_timeseries()<br/>line charts"]
        PlotReturnsBars["plot_returns_bars()<br/>bar charts"]
        PlotHistogram["plot_histogram()<br/>histogram with KDE"]
        PlotDistribution["plot_distribution()<br/>box plots"]
        PlotRollingStats["plot_rolling_stats()<br/>rolling metrics"]
        PlotRollingBeta["plot_rolling_beta()<br/>beta over time"]
        PlotLongestDD["plot_longest_drawdowns()<br/>highlight periods"]
        PlotMC["plot_montecarlo()<br/>simulation paths"]
        PlotMCDist["plot_montecarlo_distribution()<br/>terminal histogram"]
        PlotTable["plot_table()<br/>tabular data"]
        GetColors["_get_colors()<br/>palette selection"]
        FormatCur["format_cur_axis()<br/>currency formatter"]
        FormatPct["format_pct_axis()<br/>percentage formatter"]
    end
    
    subgraph "Data Sources"
        StatsModule["stats.py<br/>compsum, to_drawdown_series,<br/>rolling_greeks, drawdown_details,<br/>monthly_returns"]
        UtilsModule["utils.py<br/>_prepare_returns,<br/>_prepare_benchmark,<br/>make_portfolio"]
        CompatModule["_compat.py<br/>safe_resample"]
    end
    
    subgraph "External Libraries"
        MPL["matplotlib.pyplot<br/>figure, axes, savefig"]
        SNS["seaborn<br/>histplot, boxplot, heatmap"]
    end
    
    User["User Code"] --> PlotsFacade
    PlotsFacade --> Snapshot
    PlotsFacade --> Returns
    PlotsFacade --> MonthlyHeat
    
    Snapshot --> PlotTimeseries
    Returns --> PlotTimeseries
    LogReturns --> PlotTimeseries
    DailyReturns --> PlotTimeseries
    Drawdown --> PlotTimeseries
    
    YearlyReturns --> PlotReturnsBars
    
    Histogram --> PlotHistogram
    Distribution --> PlotDistribution
    
    RollingVol --> PlotRollingStats
    RollingSharpe --> PlotRollingStats
    RollingSortino --> PlotRollingStats
    
    RollingBeta --> PlotRollingBeta
    DrawdownPeriods --> PlotLongestDD
    
    MC --> PlotMC
    MCDist --> PlotMCDist
    
    PlotTimeseries --> MPL
    PlotReturnsBars --> MPL
    PlotHistogram --> SNS
    PlotDistribution --> SNS
    PlotMC --> MPL
    
    StatsModule --> Snapshot
    StatsModule --> RollingBeta
    StatsModule --> DrawdownPeriods
    StatsModule --> MonthlyHeat
    
    UtilsModule --> Returns
    UtilsModule --> Earnings
    UtilsModule --> RollingBeta
    
    CompatModule --> Returns
    CompatModule --> YearlyReturns
    
    GetColors --> PlotTimeseries
    GetColors --> PlotReturnsBars
    FormatPct --> PlotTimeseries
    FormatCur --> Earnings
```

**Architecture Overview:** The system implements a strict two-tier design. **Layer 1 (wrappers.py)** provides 17 high-level convenience functions that handle data preparation, parameter validation, and statistical calculations. These functions call `_utils._prepare_returns()` and `_utils._prepare_benchmark()` to normalize inputs, invoke `stats` module functions for calculations (e.g., `compsum()`, `to_drawdown_series()`, `rolling_greeks()`), and delegate rendering to Layer 2. **Layer 2 (core.py)** provides 10 rendering primitives that directly interact with matplotlib and seaborn. These functions handle figure creation, axis configuration, color application, formatter setup, and plot rendering. The **public facade (plots.py)** simply imports and re-exports all wrapper functions via `from quantstats._plotting.wrappers import *`, providing a clean public API. This separation allows wrappers to focus on domain logic (portfolio analytics) while core focuses on visualization mechanics (matplotlib operations).

**Sources:** [quantstats/plots.py:20-28](), [quantstats/_plotting/wrappers.py:36-42](), [quantstats/_plotting/core.py:1-65]()

---

## Plot Function Categories

The 17 wrapper functions are organized into 7 functional categories based on analytical purpose.

| Category | Functions | Purpose | Key Features |
|----------|-----------|---------|--------------|
| **Overview** | `snapshot()`, `earnings()` | Multi-panel summary | 3-panel layout (returns, drawdown, daily); dollar value tracking |
| **Returns** | `returns()`, `log_returns()`, `daily_returns()`, `yearly_returns()` | Performance over time | Linear/log scale; benchmark comparison; EOY aggregation |
| **Distribution** | `distribution()`, `histogram()` | Return characteristics | Box plots across periods; resampled histograms with KDE |
| **Risk** | `drawdown()`, `drawdowns_periods()` | Drawdown analysis | Underwater plots; longest DD period highlighting |
| **Rolling Metrics** | `rolling_beta()`, `rolling_volatility()`, `rolling_sharpe()`, `rolling_sortino()` | Time-varying statistics | Multiple window sizes; benchmark comparison |
| **Periodic** | `monthly_heatmap()` | Calendar analysis | Monthly grid; active returns vs benchmark |
| **Simulation** | `montecarlo()`, `montecarlo_distribution()` | Probabilistic forecasts | Confidence bands; terminal value histograms |

**Sources:** [quantstats/_plotting/wrappers.py:94-2030]()

---

## High-Level Wrapper Functions

### Overview Functions

#### snapshot()

Creates a 3-panel portfolio summary showing cumulative returns, drawdown, and daily returns. This is the most comprehensive single-plot overview.

```mermaid
graph LR
    Input["returns: Series/DataFrame<br/>grayscale: bool<br/>mode: 'comp'/'sum'<br/>log_scale: bool"]
    Prep["Data Preparation<br/>make_portfolio()<br/>pct_change()"]
    Panel1["Panel 1: Cumulative<br/>compsum() or cumsum()<br/>Line plot"]
    Panel2["Panel 2: Drawdown<br/>to_drawdown_series()<br/>Filled area"]
    Panel3["Panel 3: Daily<br/>Raw returns<br/>Line plot"]
    Output["Figure with<br/>3 subplots<br/>height_ratios=[3,1,1]"]
    
    Input --> Prep
    Prep --> Panel1
    Prep --> Panel2
    Prep --> Panel3
    Panel1 --> Output
    Panel2 --> Output
    Panel3 --> Output
```

**Key Implementation Details:**
- Handles both Series and DataFrame inputs [quantstats/_plotting/wrappers.py:154-167]()
- For multi-column DataFrame, uses mean of all columns unless `strategy_col` specified [quantstats/_plotting/wrappers.py:158-166]()
- Calculates appropriate tick spacing for drawdown based on magnitude [quantstats/_plotting/wrappers.py:278-286]()
- Adds filled area under drawdown curve unless `grayscale=True` [quantstats/_plotting/wrappers.py:300-307]()
- Includes subtitle with date range and Sharpe ratio [quantstats/_plotting/wrappers.py:214-235]()

**Sources:** [quantstats/_plotting/wrappers.py:94-383]()

#### earnings()

Plots portfolio value over time in absolute dollar terms, starting from a specified balance.

**Implementation:** Converts returns to dollar values via `_utils.make_portfolio(returns, start_balance, mode)` [quantstats/_plotting/wrappers.py:441](), then plots with maximum portfolio value highlighted as a marker [quantstats/_plotting/wrappers.py:488-502](). Y-axis formatted as currency using `_core.format_cur_axis` [quantstats/_plotting/wrappers.py:516]().

**Sources:** [quantstats/_plotting/wrappers.py:385-553]()

---

### Returns Analysis Functions

#### returns()

Plots cumulative returns over time with optional benchmark comparison and volatility matching.

```mermaid
graph TB
    Params["Parameters:<br/>returns, benchmark,<br/>compound, resample,<br/>match_volatility"]
    PrepReturns["_prepare_returns(returns)<br/>if prepare_returns=True"]
    PrepBench["_prepare_benchmark(benchmark)<br/>align to returns.index"]
    Core["plot_timeseries()<br/>compound, log_scale,<br/>resample, match_volatility"]
    
    Params --> PrepReturns
    Params --> PrepBench
    PrepReturns --> Core
    PrepBench --> Core
```

**Key Features:**
- Title automatically includes benchmark name and volatility matching status [quantstats/_plotting/wrappers.py:616-623]()
- If `match_volatility=True`, scales returns to match benchmark volatility [quantstats/_plotting/core.py:428-432]()
- Supports resampling to different frequencies (M, Q, Y) via `safe_resample()` [quantstats/_plotting/core.py:447-456]()
- Uses `compound=True` for compounded returns via `_stats.compsum()`, `compound=False` for simple cumulative [quantstats/_plotting/core.py:436-444]()

**Sources:** [quantstats/_plotting/wrappers.py:555-653](), [quantstats/_plotting/core.py:339-587]()

#### log_returns()

Identical to `returns()` but uses logarithmic y-axis scale for better visualization of exponential growth. Sets `log_scale=True` when calling `_core.plot_timeseries()` [quantstats/_plotting/wrappers.py:735-751]().

**Sources:** [quantstats/_plotting/wrappers.py:654-754]()

#### yearly_returns()

Aggregates returns to end-of-year and displays as bar chart. Uses `safe_resample(returns, "YE", _stats.comp)` for year-end compounding, then `safe_resample(returns, "YE", "last")` to get final value [quantstats/_plotting/wrappers.py:926-930](). Delegates to `_core.plot_returns_bars()` with mean return as horizontal reference line [quantstats/_plotting/wrappers.py:933-951]().

**Sources:** [quantstats/_plotting/wrappers.py:847-954]()

---

### Distribution Analysis Functions

#### histogram()

Plots histogram of returns resampled to specified frequency (W, ME, QE, YE) with optional benchmark overlay and KDE curve.

**Implementation Flow:**
1. Prepare returns and benchmark via `_utils._prepare_returns()` [quantstats/_plotting/wrappers.py:1084-1087]()
2. Determine title based on resample frequency [quantstats/_plotting/wrappers.py:1090-1099]()
3. Call `_core.plot_histogram()` which:
   - Resamples using `safe_resample(data, resample, apply_fnc)` where `apply_fnc = _stats.comp` if compounded else `_np.sum` [quantstats/_plotting/core.py:652-663]()
   - Combines returns and benchmark into single DataFrame for seaborn [quantstats/_plotting/core.py:714-729]()
   - Plots using `_sns.histplot()` with KDE overlay [quantstats/_plotting/core.py:730-740]()
   - Adds average line for single series [quantstats/_plotting/core.py:779-787]()

**Sources:** [quantstats/_plotting/wrappers.py:1028-1116](), [quantstats/_plotting/core.py:589-842]()

#### distribution()

Creates box plot showing return distribution across five time periods (Daily, Weekly, Monthly, Quarterly, Yearly).

**Implementation:** Builds DataFrame with five columns by resampling daily returns to different frequencies using `safe_resample(data, freq, _stats.comp)` for each period [quantstats/_plotting/core.py:1478-1487](). Uses `_sns.boxplot()` with custom color palette [quantstats/_plotting/core.py:1528-1538](). Shows median, quartiles, and outliers for each period.

**Sources:** [quantstats/_plotting/wrappers.py:956-1026](), [quantstats/_plotting/core.py:1424-1581]()

---

### Risk Visualization Functions

#### drawdown()

Plots underwater plot showing portfolio drawdown over time as filled area chart.

**Implementation:** Converts returns to drawdown series via `_stats.to_drawdown_series(returns)` [quantstats/_plotting/wrappers.py:1176](), then passes to `_core.plot_timeseries()` with `fill=True` and `raw_data=True` flags [quantstats/_plotting/wrappers.py:1179-1202](). The `raw_data=True` flag prevents cumulative transformation [quantstats/_plotting/core.py:436](). Includes average drawdown as horizontal reference line [quantstats/_plotting/wrappers.py:1182]().

**Sources:** [quantstats/_plotting/wrappers.py:1118-1203]()

#### drawdowns_periods()

Highlights the longest drawdown periods on a cumulative returns chart.

**Implementation Details:**
1. Calculate drawdown details via `_stats.drawdown_details(dd)` [quantstats/_plotting/core.py:1311-1312]()
2. Sort by duration and select top N periods [quantstats/_plotting/core.py:1313-1315]()
3. Plot cumulative returns [quantstats/_plotting/core.py:1351-1352]()
4. Use `ax.axvspan()` to shade each drawdown period [quantstats/_plotting/core.py:1357-1362]()
5. Convert dates using `_mdates.datestr2num()` for matplotlib compatibility [quantstats/_plotting/core.py:1359]()

**Sources:** [quantstats/_plotting/wrappers.py:1205-1287](), [quantstats/_plotting/core.py:1253-1422]()

---

### Rolling Metrics Functions

All rolling metric functions follow the same pattern: calculate rolling statistic via `stats` module, then plot using `_core.plot_rolling_stats()`.

#### rolling_beta()

Plots rolling beta coefficients using two window sizes for short-term and long-term trends.

```mermaid
graph LR
    Input["returns, benchmark<br/>window1=126 (6mo)<br/>window2=252 (12mo)"]
    CalcBeta["rolling_greeks(returns, benchmark, window)<br/>Extract 'beta' column"]
    Plot["plot_rolling_beta()<br/>Two lines: window1, window2<br/>Mean line if single series"]
    
    Input --> CalcBeta
    CalcBeta --> Plot
```

**Implementation:** Calls `_stats.rolling_greeks(returns, benchmark, window)["beta"]` for each window [quantstats/_plotting/core.py:1132-1143](). For single series, adds mean beta as horizontal reference line [quantstats/_plotting/core.py:1191-1192](). For DataFrame, plots each column separately with different colors [quantstats/_plotting/core.py:1135-1143]().

**Sources:** [quantstats/_plotting/wrappers.py:1289-1379](), [quantstats/_plotting/core.py:1041-1251]()

#### rolling_volatility()

Calculates rolling standard deviation via `_stats.rolling_volatility(returns, period, periods_per_year)` [quantstats/_plotting/wrappers.py:1439](), then plots using `_core.plot_rolling_stats()` with mean volatility as horizontal line [quantstats/_plotting/wrappers.py:1449-1463]().

**Sources:** [quantstats/_plotting/wrappers.py:1381-1466]()

#### rolling_sharpe()

Calculates rolling Sharpe ratio via `_stats.rolling_sharpe(returns, rf, period, True, periods_per_year)` [quantstats/_plotting/wrappers.py:1529-1535](), then plots with mean Sharpe as reference [quantstats/_plotting/wrappers.py:1545-1559]().

**Sources:** [quantstats/_plotting/wrappers.py:1468-1562]()

#### rolling_sortino()

Identical pattern to rolling_sharpe but uses `_stats.rolling_sortino()` which considers only downside deviation [quantstats/_plotting/wrappers.py:1626-1632]().

**Sources:** [quantstats/_plotting/wrappers.py:1564-1653]()

---

### Periodic Analysis Functions

#### monthly_heatmap()

Creates a heatmap showing monthly returns in a year×month grid with color-coded performance.

**Implementation Flow:**
1. Convert to monthly returns via `_stats.monthly_returns(returns, eoy=eoy, compounded=compounded) * 100` [quantstats/_plotting/wrappers.py:1724]()
2. Calculate appropriate figure height based on number of years [quantstats/_plotting/wrappers.py:1727]()
3. For active returns, subtract benchmark monthly returns [quantstats/_plotting/wrappers.py:1765-1769]()
4. Create heatmap using `_sns.heatmap()` with:
   - `annot=True` for cell values [quantstats/_plotting/wrappers.py:1772]()
   - `center=0` to center colormap at zero [quantstats/_plotting/wrappers.py:1776]()
   - `cmap="RdYlGn"` for red-yellow-green gradient (or "gray" for grayscale) [quantstats/_plotting/wrappers.py:1721]()
   - `fmt="0.2f"` for two decimal places [quantstats/_plotting/wrappers.py:1778]()

**Sources:** [quantstats/_plotting/wrappers.py:1655-1854]()

---

### Monte Carlo Visualization Functions

#### montecarlo() and montecarlo_distribution()

These functions visualize Monte Carlo simulation results. Note that the actual Monte Carlo simulation is performed in the `stats` module - these functions only handle visualization of the `MonteCarloResult` object.

**montecarlo() Implementation:**
- Plots all simulation paths with low alpha (0.03) [quantstats/_plotting/core.py:1852-1859]()
- Adds confidence band using `mc_result.confidence_band(confidence_level)` [quantstats/_plotting/core.py:1862-1870]()
- Highlights median path and original path [quantstats/_plotting/core.py:1873-1890]()
- Optionally shows bust/goal threshold lines [quantstats/_plotting/core.py:1893-1909]()

**montecarlo_distribution() Implementation:**
- Extracts terminal values from `mc_result.data.iloc[-1]` [quantstats/_plotting/core.py:2029]()
- Creates histogram with specified bins [quantstats/_plotting/core.py:2032-2033]()
- Adds vertical lines for mean, median, 5th/95th percentiles [quantstats/_plotting/core.py:2036-2064]()
- Marks original terminal value [quantstats/_plotting/core.py:2067-2074]()

**Sources:** [quantstats/_plotting/core.py:1800-2127]()

---

## Core Rendering Layer

The core module provides 10 matplotlib-based rendering primitives that handle the actual plot creation.

### Core Rendering Functions

| Function | Purpose | Key Dependencies | Line Reference |
|----------|---------|------------------|----------------|
| `plot_timeseries()` | Line charts for time series | matplotlib.pyplot | [core.py:339-587]() |
| `plot_returns_bars()` | Bar charts for periodic returns | matplotlib.pyplot | [core.py:117-337]() |
| `plot_histogram()` | Histograms with KDE | seaborn.histplot | [core.py:589-842]() |
| `plot_distribution()` | Box plots across periods | seaborn.boxplot | [core.py:1424-1581]() |
| `plot_rolling_stats()` | Generic rolling metric plots | matplotlib.pyplot | [core.py:844-1039]() |
| `plot_rolling_beta()` | Beta over time with multiple windows | matplotlib.pyplot | [core.py:1041-1251]() |
| `plot_longest_drawdowns()` | Cumulative returns with DD highlighting | matplotlib.pyplot, mdates | [core.py:1253-1422]() |
| `plot_montecarlo()` | Simulation paths with confidence bands | matplotlib.pyplot | [core.py:1800-1979]() |
| `plot_montecarlo_distribution()` | Terminal value histogram | matplotlib.pyplot | [core.py:1981-2127]() |
| `plot_table()` | Tabular data as figure | matplotlib.pyplot.table | [core.py:1583-1724]() |

### Common Rendering Pattern

All core rendering functions follow a consistent implementation pattern:

```mermaid
graph TB
    Start["Function Entry<br/>(returns, benchmark, params)"]
    
    GetColors["Get color palette:<br/>_get_colors(grayscale)<br/>Returns (colors, ls, alpha)"]
    
    PrepData["Data Preparation:<br/>- Fill NaN with 0<br/>- Handle volatility matching<br/>- Apply transformations<br/>- Resample if specified"]
    
    CreateFig["Create Figure:<br/>fig, ax = plt.subplots(figsize)<br/>Remove spines"]
    
    SetTitle["Set Titles:<br/>- fig.suptitle() for main<br/>- ax.set_title() for subtitle<br/>- Date range formatting"]
    
    PlotData["Plot Data:<br/>- ax.plot() for lines<br/>- ax.bar() for bars<br/>- sns.histplot() for histograms<br/>- ax.fill_between() for areas"]
    
    AddRef["Add Reference Lines:<br/>- ax.axhline() for horizontal<br/>- ax.axvline() for vertical<br/>- ax.axvspan() for regions"]
    
    Format["Format Axes:<br/>- FuncFormatter for y-axis<br/>- Date formatting for x-axis<br/>- Set labels and coords"]
    
    Legend["Configure Legend:<br/>- Check if handles exist<br/>- Remove for single series<br/>- Set fontsize"]
    
    Layout["Adjust Layout:<br/>- fig.tight_layout()<br/>- plt.subplots_adjust()<br/>- Error handling for each"]
    
    Save["Handle Output:<br/>- plt.savefig() if requested<br/>- plt.show() if show=True<br/>- plt.close()<br/>- Return fig if show=False"]
    
    Start --> GetColors
    GetColors --> PrepData
    PrepData --> CreateFig
    CreateFig --> SetTitle
    SetTitle --> PlotData
    PlotData --> AddRef
    AddRef --> Format
    Format --> Legend
    Legend --> Layout
    Layout --> Save
```

**Pattern Explanation:**
1. **Color Selection:** All functions start by calling `_get_colors(grayscale)` which returns appropriate palette, line style, and alpha values [quantstats/_plotting/core.py:93-114]()
2. **Data Preparation:** Clean data (fillna), apply transformations (compsum/cumsum), handle resampling [quantstats/_plotting/core.py:422-457]()
3. **Figure Creation:** Use `plt.subplots(figsize)` and remove all four spines for clean appearance [quantstats/_plotting/core.py:460-464]()
4. **Title Configuration:** Main title via `fig.suptitle()`, subtitle via `ax.set_title()` with date range [quantstats/_plotting/core.py:467-481]()
5. **Data Plotting:** Use appropriate matplotlib/seaborn functions for the plot type [quantstats/_plotting/core.py:488-510]()
6. **Reference Lines:** Add horizontal/vertical lines with `axhline()`, `axvline()`, or shaded regions with `axvspan()` [quantstats/_plotting/core.py:519-527]()
7. **Axis Formatting:** Apply formatters (`FuncFormatter`, `FormatStrFormatter`) and set labels [quantstats/_plotting/core.py:538-549]()
8. **Legend Management:** Only show legend if labeled elements exist; remove for single series without benchmark [quantstats/_plotting/core.py:530-558]()
9. **Layout Adjustment:** Call `tight_layout()` and `subplots_adjust()` with error handling [quantstats/_plotting/core.py:561-569]()
10. **Output Handling:** Save if requested, show if requested, close plot, return figure if show=False [quantstats/_plotting/core.py:572-586]()

**Sources:** [quantstats/_plotting/core.py:117-587](), [quantstats/_plotting/core.py:589-842](), [quantstats/_plotting/core.py:844-1039]()

---

## Styling and Customization

### Color Palettes

Two color schemes are defined at the module level and selected via the `grayscale` parameter in all plotting functions.

```mermaid
graph TB
    ColorRequest["grayscale parameter<br/>(bool)"]
    GetColors["_get_colors(grayscale)"]
    
    subgraph "Color Schemes"
        FLATUI["_FLATUI_COLORS = [<br/>'#FEDD78' (yellow)<br/>'#348DC1' (blue)<br/>'#BA516B' (red)<br/>'#4FA487' (green)<br/>'#9B59B6' (purple)<br/>...]"]
        
        GRAY["_GRAYSCALE_COLORS = [<br/>'#000000' (black)<br/>'#222222' (dark gray)<br/>'#555555' (gray)<br/>'#888888' (light gray)<br/>...]"]
    end
    
    Return["Returns:<br/>(colors, ls, alpha)<br/>ls='-' (solid)<br/>alpha=0.8 or 0.5"]
    
    ColorRequest --> GetColors
    GetColors -->|"grayscale=False"| FLATUI
    GetColors -->|"grayscale=True"| GRAY
    FLATUI --> Return
    GRAY --> Return
```

**Color System Implementation:**
- FLATUI colors defined in both `wrappers.py` [quantstats/_plotting/wrappers.py:49-50]() and `core.py` [quantstats/_plotting/core.py:67-78]()
- GRAYSCALE colors defined in both files [quantstats/_plotting/wrappers.py:50](), [quantstats/_plotting/core.py:79-90]()
- The `_get_colors()` helper function returns appropriate palette based on grayscale flag [quantstats/_plotting/core.py:93-114]()
- Grayscale mode reduces alpha to 0.5 (vs 0.8 for color) for better contrast [quantstats/_plotting/core.py:109-113]()
- Some functions override highlight colors when grayscale=True (e.g., horizontal line color changed to "black") [quantstats/_plotting/core.py:521-522]()

**Sources:** [quantstats/_plotting/wrappers.py:49-50](), [quantstats/_plotting/core.py:67-114]()

### Seaborn Theme Configuration

Seaborn styling is configured at module import time to provide consistent appearance across all plots.

**Theme Settings** [quantstats/_plotting/core.py:51-64]():
```python
_sns.set_theme(
    font_scale=1.1,           # 10% larger fonts
    rc={
        "figure.figsize": (10, 6),
        "axes.facecolor": "white",
        "figure.facecolor": "white",
        "grid.color": "#dddddd",
        "grid.linewidth": 0.5,
        "lines.linewidth": 1.5,
        "text.color": "#333333",
        "xtick.color": "#666666",
        "ytick.color": "#666666",
    },
)
```

**Font Configuration:** Attempts to set Arial as default font with graceful fallback if not available [quantstats/_plotting/core.py:27-30]().

**Sources:** [quantstats/_plotting/core.py:27-30](), [quantstats/_plotting/core.py:51-64]()

### Axis Formatters

Two specialized formatters handle value display on axes.

#### format_cur_axis()

Formats currency values with appropriate unit suffixes (T, B, M, K).

**Implementation Logic** [quantstats/_plotting/core.py:1726-1758]():
- Values ≥ $1T: Format as `$X.XT` (e.g., `$1.5T`)
- Values ≥ $1B: Format as `$X.XB` (e.g., `$2.3B`)
- Values ≥ $1M: Format as `$X.XM` (e.g., `$45.7M`)
- Values ≥ $1K: Format as `$XK` (e.g., `$123K`)
- Values < $1K: Format as `$X` (e.g., `$500`)
- Removes `.0` suffix from whole numbers (e.g., `$1T` not `$1.0T`)

**Usage:** Applied via `ax.yaxis.set_major_formatter(_FuncFormatter(format_cur_axis))` in earnings() plot [quantstats/_plotting/wrappers.py:516]().

#### format_pct_axis()

Formats percentage values with appropriate unit suffixes.

**Implementation Logic** [quantstats/_plotting/core.py:1760-1795]():
- Converts decimal to percentage (multiply by 100)
- Applies same suffix logic as currency formatter but with `%` suffix
- Values ≥ 1000%: Format as `X.XK%` (e.g., `1.2K%`)
- Values < 1000%: Format as `X%` (e.g., `42%`)

**Usage:** Applied via `ax.yaxis.set_major_formatter(_FuncFormatter(format_pct_axis))` in most time series plots [quantstats/_plotting/core.py:539]().

**Sources:** [quantstats/_plotting/core.py:1726-1795]()

---

## Data Flow Through the System

The following diagram shows how data flows from user input through preparation, calculation, and rendering stages.

```mermaid
graph TB
    subgraph "User Input"
        RawReturns["Raw Returns<br/>Series or DataFrame"]
        Benchmark["Benchmark<br/>Series or ticker string"]
        Params["Plot Parameters<br/>grayscale, figsize,<br/>compound, resample, etc."]
    end
    
    subgraph "Data Preparation (utils.py)"
        PrepReturns["_prepare_returns(returns)<br/>- Validate input<br/>- Normalize timezone<br/>- Drop NaN<br/>- Cache result (LRU)"]
        PrepBench["_prepare_benchmark(benchmark, index)<br/>- Download if ticker string<br/>- Align to returns index<br/>- Match frequency"]
        MakePort["make_portfolio(returns, balance, mode)<br/>- Convert to dollar values<br/>- Apply compound/sum logic"]
    end
    
    subgraph "Statistical Calculations (stats.py)"
        Compsum["compsum(returns)<br/>Compound cumulative returns"]
        ToDD["to_drawdown_series(returns)<br/>Convert to underwater"]
        RollingGreeks["rolling_greeks(returns, benchmark, window)<br/>Calculate alpha, beta"]
        DDDetails["drawdown_details(dd)<br/>Identify longest periods"]
        MonthlyReturns["monthly_returns(returns, eoy, compounded)<br/>Aggregate by month"]
        RollingMetrics["rolling_sharpe/sortino/volatility<br/>Time-varying metrics"]
    end
    
    subgraph "Wrapper Layer (_plotting/wrappers.py)"
        WrapperFunc["Wrapper Function<br/>(e.g., returns(), rolling_beta())<br/>- Parameter validation<br/>- Call prep functions<br/>- Call stats functions<br/>- Build title string<br/>- Pass to core renderer"]
    end
    
    subgraph "Core Rendering (_plotting/core.py)"
        CoreFunc["Core Renderer<br/>(e.g., plot_timeseries(), plot_rolling_beta())<br/>- Get colors<br/>- Create figure<br/>- Plot data<br/>- Add formatters<br/>- Handle save/show"]
        
        subgraph "Matplotlib Operations"
            CreateFig["plt.subplots(figsize)"]
            PlotLine["ax.plot(data, color, lw, label)"]
            PlotBar["ax.bar(data, color)"]
            SetFormat["ax.yaxis.set_major_formatter()"]
            SaveFig["plt.savefig() / plt.show()"]
        end
        
        subgraph "Seaborn Operations"
            Histplot["sns.histplot(data, bins, kde)"]
            Boxplot["sns.boxplot(data, palette)"]
            Heatmap["sns.heatmap(data, annot, cmap)"]
        end
    end
    
    Output["Output<br/>Figure object or None<br/>(depending on show parameter)"]
    
    RawReturns --> PrepReturns
    Benchmark --> PrepBench
    RawReturns --> MakePort
    
    PrepReturns --> Compsum
    PrepReturns --> ToDD
    PrepReturns --> RollingGreeks
    PrepReturns --> MonthlyReturns
    PrepReturns --> RollingMetrics
    PrepBench --> RollingGreeks
    
    PrepReturns --> WrapperFunc
    PrepBench --> WrapperFunc
    MakePort --> WrapperFunc
    Compsum --> WrapperFunc
    ToDD --> WrapperFunc
    RollingGreeks --> WrapperFunc
    DDDetails --> WrapperFunc
    MonthlyReturns --> WrapperFunc
    RollingMetrics --> WrapperFunc
    Params --> WrapperFunc
    
    WrapperFunc --> CoreFunc
    
    CoreFunc --> CreateFig
    CoreFunc --> PlotLine
    CoreFunc --> PlotBar
    CoreFunc --> Histplot
    CoreFunc --> Boxplot
    CoreFunc --> Heatmap
    CoreFunc --> SetFormat
    CoreFunc --> SaveFig
    
    CreateFig --> Output
    PlotLine --> Output
    PlotBar --> Output
    Histplot --> Output
    Boxplot --> Output
    Heatmap --> Output
    SetFormat --> Output
    SaveFig --> Output
```

**Data Flow Stages:**

1. **Input Stage:** User provides returns data (Series/DataFrame), optional benchmark (Series/ticker), and plot parameters [quantstats/_plotting/wrappers.py:94-107]()

2. **Preparation Stage:** Wrapper functions call `_utils._prepare_returns()` to normalize inputs with timezone handling and caching [quantstats/_plotting/wrappers.py:629-630](). Benchmark is prepared via `_utils._prepare_benchmark()` which handles ticker downloads and index alignment [quantstats/_plotting/wrappers.py:626]()

3. **Calculation Stage:** Wrapper invokes appropriate `stats` module functions:
   - `_stats.compsum()` for cumulative compounded returns [quantstats/_plotting/core.py:438]()
   - `_stats.to_drawdown_series()` for underwater calculations [quantstats/_plotting/wrappers.py:1176]()
   - `_stats.rolling_greeks()` for beta calculations [quantstats/_plotting/core.py:1132]()
   - `_stats.monthly_returns()` for heatmap data [quantstats/_plotting/wrappers.py:1724]()

4. **Rendering Stage:** Core function receives processed data and:
   - Selects color palette via `_get_colors()` [quantstats/_plotting/core.py:420]()
   - Creates figure with `plt.subplots()` [quantstats/_plotting/core.py:460]()
   - Plots data using matplotlib/seaborn [quantstats/_plotting/core.py:488-510]()
   - Applies formatters and styling [quantstats/_plotting/core.py:538-549]()
   - Saves/shows/returns figure [quantstats/_plotting/core.py:572-586]()

5. **Output Stage:** Returns Figure object if `show=False`, otherwise returns None [quantstats/_plotting/wrappers.py:379-381]()

**Sources:** [quantstats/_plotting/wrappers.py:555-653](), [quantstats/_plotting/core.py:339-587]()

---

## Integration with Other Modules

### Stats Module Integration

All wrapper functions that display calculated metrics depend on the `stats` module for computations.

**Key Integration Points:**

| Plot Function | Stats Functions Used | Purpose |
|---------------|---------------------|---------|
| `snapshot()` | `compsum()`, `to_drawdown_series()`, `sharpe()` | Cumulative returns, drawdown, Sharpe ratio |
| `returns()` | `compsum()` | Compounded cumulative returns |
| `drawdown()` | `to_drawdown_series()` | Convert returns to underwater series |
| `drawdowns_periods()` | `to_drawdown_series()`, `drawdown_details()` | Identify longest drawdown periods |
| `rolling_beta()` | `rolling_greeks()` | Calculate rolling beta coefficient |
| `rolling_volatility()` | `rolling_volatility()` | Calculate rolling standard deviation |
| `rolling_sharpe()` | `rolling_sharpe()` | Calculate rolling Sharpe ratio |
| `rolling_sortino()` | `rolling_sortino()` | Calculate rolling Sortino ratio |
| `monthly_heatmap()` | `monthly_returns()` | Aggregate to monthly frequency |
| `yearly_returns()` | `comp()` (via safe_resample) | Compound returns by year |
| `histogram()` | `comp()` (via safe_resample) | Compound returns by period |
| `distribution()` | `comp()` (via safe_resample) | Compound returns for box plots |

**Import Statement:** [quantstats/_plotting/wrappers.py:36-39]()
```python
from .. import (
    stats as _stats,
    utils as _utils,
)
```

**Sources:** [quantstats/_plotting/wrappers.py:36-39](), [quantstats/_plotting/core.py:41]()

### Utils Module Integration

The `utils` module provides essential data preparation and validation services.

**Key Integration Points:**

1. **Data Preparation:**
   - `_utils._prepare_returns()`: Called by most wrapper functions with `prepare_returns=True` parameter [quantstats/_plotting/wrappers.py:629-630]()
   - `_utils._prepare_benchmark()`: Aligns benchmark to returns index [quantstats/_plotting/wrappers.py:626]()
   
2. **Portfolio Construction:**
   - `_utils.make_portfolio()`: Converts returns to dollar values in `earnings()` [quantstats/_plotting/wrappers.py:441]()
   - Used in `snapshot()` to create portfolio from returns [quantstats/_plotting/wrappers.py:172]()

3. **Helper Functions:**
   - `_utils._round_to_closest()`: Calculates appropriate tick spacing [quantstats/_plotting/wrappers.py:279]()
   - `_utils._score_str()`: Formats P&L strings [quantstats/_plotting/wrappers.py:474-480]()

**Sources:** [quantstats/_plotting/wrappers.py:36-39]()

### Compatibility Layer Integration

The `_compat` module handles pandas version differences, particularly important for resampling operations.

**Key Integration Point:** `safe_resample()` function wraps pandas resample with frequency alias handling for pandas 2.2+ [quantstats/_plotting/wrappers.py:33]().

**Usage Examples:**
- `safe_resample(returns, "YE", _stats.comp)` - Year-end compounding [quantstats/_plotting/wrappers.py:918]()
- `safe_resample(benchmark, "ME", _stats.comp)` - Monthly compounding [quantstats/_plotting/core.py:657]()
- `safe_resample(port["Daily"], "W-MON", _stats.comp)` - Weekly compounding [quantstats/_plotting/core.py:1479]()

**Import:** [quantstats/_plotting/wrappers.py:33](), [quantstats/_plotting/core.py:42]()

**Sources:** [quantstats/_plotting/wrappers.py:33](), [quantstats/_plotting/core.py:42]()

---

## Figure and Output Management

### Save and Display Options

All plotting functions support three output modes controlled by the `savefig` and `show` parameters.

**Output Modes:**

1. **Display Only** (default): `show=True`, `savefig=None`
   - Calls `plt.show(block=False)` [quantstats/_plotting/core.py:578]()
   - Closes plot with `plt.close()` [quantstats/_plotting/core.py:581]()
   - Returns `None` [quantstats/_plotting/core.py:586]()

2. **Save to File**: `savefig="path/to/file.png"` or `savefig={"fname": "plot.png", "dpi": 300}`
   - If string: calls `plt.savefig(savefig)` [quantstats/_plotting/core.py:576]()
   - If dict: calls `plt.savefig(**savefig)` [quantstats/_plotting/core.py:574]()
   - Supports all matplotlib savefig parameters (format, dpi, bbox_inches, etc.)

3. **Return Figure**: `show=False`
   - Skips `plt.show()` call
   - Does not close plot
   - Returns Figure object [quantstats/_plotting/core.py:583-584]()
   - Useful for further customization or embedding in applications

**Implementation Pattern** [quantstats/_plotting/core.py:572-586]():
```python
if savefig:
    if isinstance(savefig, dict):
        _plt.savefig(**savefig)
    else:
        _plt.savefig(savefig)

if show:
    _plt.show(block=False)

_plt.close()

if not show:
    return fig

return None
```

**Sources:** [quantstats/_plotting/core.py:572-586](), [quantstats/_plotting/wrappers.py:367-382]()

### Layout Management

All core rendering functions apply layout adjustments with error handling to ensure clean plot appearance across different configurations.

**Layout Adjustment Sequence** [quantstats/_plotting/core.py:561-569]():
```python
# Adjust subplot spacing
try:
    _plt.subplots_adjust(hspace=0, bottom=0, top=1)
except (ValueError, AttributeError, TypeError, RuntimeError):
    pass

# Apply tight layout
try:
    fig.tight_layout()
except (ValueError, AttributeError, TypeError, RuntimeError):
    pass
```

**Error Handling Rationale:** Layout operations can fail due to various matplotlib version differences, figure configurations, or when certain elements (like colorbars) create conflicts. The broad exception handling ensures plots still render even if layout optimization fails [quantstats/_plotting/core.py:313-319](), [quantstats/_plotting/core.py:357-364]().

**Common Layout Parameters:**
- `figsize`: Controls figure dimensions in inches [quantstats/_plotting/wrappers.py:97]()
- `hspace`: Horizontal spacing between subplots (usually 0 for tight packing) [quantstats/_plotting/wrappers.py:353]()
- `w_pad`, `h_pad`: Width/height padding for tight_layout [quantstats/_plotting/wrappers.py:362]()
- `gridspec_kw`: Custom grid specifications (e.g., height_ratios for snapshot) [quantstats/_plotting/wrappers.py:181]()

**Sources:** [quantstats/_plotting/core.py:311-319](), [quantstats/_plotting/core.py:357-364](), [quantstats/_plotting/core.py:561-569]()

---

## Type Hints and Return Values

The visualization system uses modern Python type hints throughout for better IDE support and type checking.

**Type Alias Definition** [quantstats/_plotting/wrappers.py:46-47]():
```python
Returns = _pd.Series | _pd.DataFrame
```

**Standard Function Signature Pattern:**
```python
def function_name(
    returns: Returns,
    benchmark: Returns | str | None = None,
    # ... other parameters
    show: bool = True,
) -> _Figure | None:
```

**Return Value Convention:**
- All plotting functions return `matplotlib.figure.Figure | None` [quantstats/_plotting/wrappers.py:107]()
- Returns `Figure` object if `show=False` [quantstats/_plotting/wrappers.py:379-380]()
- Returns `None` if `show=True` [quantstats/_plotting/wrappers.py:382]()
- This allows users to capture figure for further customization when needed

**Type Checking Import** [quantstats/_plotting/wrappers.py:43-44]():
```python
if TYPE_CHECKING:
    from matplotlib.figure import Figure as _Figure
```

**Sources:** [quantstats/_plotting/wrappers.py:43-47](), [quantstats/_plotting/wrappers.py:107](), [quantstats/_plotting/core.py:44-48]()

---

## Plotly Conversion (Optional)

The wrappers module includes optional Plotly integration for interactive plots, though this feature requires the plotly library to be installed separately.

### to_plotly() Function

Converts matplotlib figures to interactive Plotly visualizations.

**Implementation** [quantstats/_plotting/wrappers.py:62-92]():
```python
_HAS_PLOTLY = False
try:
    import plotly
    _HAS_PLOTLY = True
except ImportError:
    pass

def to_plotly(fig: _Figure) -> _Figure:
    # Return original figure if plotly not available
    if not _HAS_PLOTLY:
        return fig
    
    # Suppress warnings during conversion
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        # Convert and upload
        fig = plotly.tools.mpl_to_plotly(fig)
        return plotly.plotly.iplot(fig, filename="quantstats-plot", overwrite=True)
```

**Usage Pattern:**
1. Create static matplotlib plot with `show=False` to get Figure object
2. Pass Figure to `to_plotly()` for conversion
3. Result is interactive Plotly plot if library available, otherwise unchanged matplotlib figure

**Limitations:** Not all matplotlib features convert cleanly to Plotly; warnings are suppressed to avoid noise [quantstats/_plotting/wrappers.py:86-87]().

**Sources:** [quantstats/_plotting/wrappers.py:52-92]()

---

