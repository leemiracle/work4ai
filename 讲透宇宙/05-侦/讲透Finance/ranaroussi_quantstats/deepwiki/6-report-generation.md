<!-- source: DeepWiki mcp.deepwiki.com · repo ranaroussi/quantstats · page 6 Report Generation · fetched 2026-11-12 -->

# Report Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quantstats/report.html](quantstats/report.html)
- [quantstats/reports.py](quantstats/reports.py)
- [quantstats/stats.py](quantstats/stats.py)

</details>



This page documents the report generation system in QuantStats, which provides tools for creating comprehensive performance reports for investment portfolios and trading strategies. The reports module transforms calculated metrics and visualizations into usable formats, from basic console outputs to detailed HTML tearsheets.

For specific details about HTML tearsheet reports, see [HTML Reports](#6.1). For more information on metrics-focused reports, see [Metrics Reports](#6.2).

## Architecture Overview

The report generation system sits at the orchestration layer of QuantStats, bringing together metrics from the stats module and visualizations from the plots module to create comprehensive reports.

### Report Generation Components

```mermaid
flowchart TD
    User["User"] --> ReportsModule["quantstats.reports"]
    
    ReportsModule --> html["reports.html()"]
    ReportsModule --> full["reports.full()"]
    ReportsModule --> basic["reports.basic()"]
    ReportsModule --> metrics["reports.metrics()"]
    ReportsModule --> plots["reports.plots()"]
    
    html --> |Calls| metrics
    html --> |Calls| plots
    full --> |Calls| metrics
    full --> |Calls| plots
    basic --> |Calls| metrics
    basic --> |Calls| plots
    
    metrics --> |Uses| Stats["stats module functions"]
    plots --> |Uses| PlotSystem["plotting system"]
    
    Stats --> perf["Performance Metrics"]
    Stats --> risk["Risk Analysis"]
    Stats --> dd["Drawdown Calculations"]
    Stats --> comp["Benchmark Comparison"]
    
    PlotSystem --> returns_plot["Returns Visualizations"]
    PlotSystem --> dist["Distribution Charts"]
    PlotSystem --> dd_viz["Drawdown Visuals"]
    PlotSystem --> rolling["Rolling Statistics"]
    
    style User fill:#f9f9f9,stroke:#333
    style ReportsModule fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [quantstats/reports.py:21-28]()

### Report Generation Workflow

```mermaid
flowchart TD
    Input["Input: Returns & Benchmark Data"] --> PrepareData["Data Preparation"]
    PrepareData --> CalculateMetrics["Metrics Calculation"]
    PrepareData --> GeneratePlots["Plot Generation"]
    CalculateMetrics --> FormatOutput["Output Formatting"]
    GeneratePlots --> FormatOutput
    FormatOutput --> DisplayOrSave["Display or Save Report"]
    
    subgraph "Data Preparation Functions"
        PrepareData --> CleanData["returns.dropna()"]
        PrepareData --> MatchDates["_match_dates()"]
        PrepareData --> ConvertReturns["utils._prepare_returns()"]
        PrepareData --> PrepareBenchmark["utils._prepare_benchmark()"]
    end
    
    subgraph "Metric Calculation Functions"
        CalculateMetrics --> PerformanceMetrics["reports.metrics()"]
        PerformanceMetrics --> DDInfo["_calc_dd()"]
        PerformanceMetrics --> StatsCalc["stats.sharpe(), stats.sortino(), etc."]
    end
    
    subgraph "Plot Generation Functions"
        GeneratePlots --> ReportsPlots["reports.plots()"]
        ReportsPlots --> IndividualPlots["plots.returns(), plots.drawdown(), etc."]
        IndividualPlots --> PlotWrappers["_plotting/wrappers.py functions"]
    end
    
    subgraph "Output Formats"
        FormatOutput --> HTMLOutput["HTML Tearsheet"]
        FormatOutput --> NotebookDisplay["Jupyter Display"]
        FormatOutput --> ConsoleOutput["Console Output"]
    end
    
    style Input fill:#f9f9f9,stroke:#333
    style DisplayOrSave fill:#f9f9f9,stroke:#333
```

Sources: [quantstats/reports.py:54-90](), [quantstats/reports.py:492-518](), [quantstats/reports.py:1205-1239]()

## Report Types

QuantStats offers several report generation functions with different levels of detail and output formats:

| Function | Description | Format | Use Case |
|----------|-------------|--------|----------|
| `html()` | Comprehensive tearsheet with metrics and charts | HTML file | Sharing reports, documentation |
| `full()` | Detailed report with all metrics and charts | Console/Notebook | In-depth analysis |
| `basic()` | Simplified report with key metrics and charts | Console/Notebook | Quick overview |
| `metrics()` | Performance metrics table only | Console/DataFrame | Quantitative analysis |
| `plots()` | Visualization collection only | Figures | Visual analysis |

Sources: [quantstats/reports.py:54-490](), [quantstats/reports.py:492-639](), [quantstats/reports.py:642-718](), [quantstats/reports.py:721-1202](), [quantstats/reports.py:1205-1472]()

### HTML Tearsheet Structure

When generating HTML reports, QuantStats uses a template-based approach with the following structure:

```mermaid
flowchart TD
    HTMLReport["HTML Report"] --> Header["Header Section"]
    HTMLReport --> LeftColumn["Left Column: Visualizations"]
    HTMLReport --> RightColumn["Right Column: Metrics"]
    
    Header --> Title["Report Title"]
    Header --> DateRange["Date Range"]
    Header --> BenchmarkInfo["Benchmark Information"]
    
    LeftColumn --> ReturnsCharts["Returns Charts"]
    LeftColumn --> VolCharts["Volatility Charts"]
    LeftColumn --> DistributionCharts["Distribution Charts"]
    LeftColumn --> DrawdownCharts["Drawdown Charts"]
    LeftColumn --> HeatmapCharts["Heatmap Charts"]
    
    RightColumn --> KeyMetrics["Key Performance Metrics Table"]
    RightColumn --> EOYReturns["EOY Returns vs Benchmark Table"]
    RightColumn --> DrawdownInfo["Worst Drawdowns Table"]
    
    style HTMLReport fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [quantstats/report.html:1-64](), [quantstats/reports.py:78-80]()

## Implementation Details

### HTML Report Generation

The `html()` function is the main entry point for generating HTML tearsheet reports:

1. Loads the HTML template from `report.html`
2. Prepares returns and benchmark data 
3. Calculates metrics using `metrics()`
4. Generates visualizations using various plotting functions
5. Embeds metrics and visualizations in the HTML template
6. Displays or saves the report

Key code sections:
- Template loading: [quantstats/reports.py:78-81]()
- Data preparation: [quantstats/reports.py:84-108]()
- Metrics calculation: [quantstats/reports.py:124-137]()
- Plot generation: [quantstats/reports.py:214-477]()
- Output formatting: [quantstats/reports.py:480-489]()

### Metrics Calculation

The `metrics()` function calculates a comprehensive set of performance statistics:

1. Prepares the returns and benchmark data
2. Calculates performance metrics (Sharpe, CAGR, drawdown, etc.)
3. Formats metrics into a readable table
4. Displays or returns the metrics as a DataFrame

The metrics calculation is organized into logical sections:
- Basic metrics (CAGR, exposure, cumulative return)
- Risk/reward ratios (Sharpe, Sortino, Omega)
- Drawdown statistics
- Volatility and correlation metrics
- Return periods (MTD, YTD, 3Y, 5Y, 10Y)
- Win rates and ratios

Sources: [quantstats/reports.py:721-1202]()

### Visualization Generation

The `plots()` function generates a series of visualizations:

1. Prepares the returns and benchmark data
2. Creates a standard set of plots based on mode (basic or full)
3. Displays the plots in the console or notebook

Standard visualizations include:
- Returns plots (normal and log-scale)
- Drawdown analysis
- Monthly returns heatmap
- Distribution of returns
- Rolling statistics (volatility, Sharpe, Sortino)

Sources: [quantstats/reports.py:1205-1472]()

## Usage Patterns

### Basic Usage

```python
import quantstats as qs

# Generate HTML tearsheet
qs.reports.html(returns, benchmark=None, output='tearsheet.html')

# Generate full report in notebook/console
qs.reports.full(returns, benchmark=None)

# Generate basic report in notebook/console
qs.reports.basic(returns, benchmark=None)

# Generate metrics table only
metrics_df = qs.reports.metrics(returns, benchmark=None, display=True)

# Generate visualizations only
qs.reports.plots(returns, benchmark=None)
```

### Key Parameters

All report functions accept a common set of parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `returns` | Returns series or dataframe | Required |
| `benchmark` | Benchmark returns | None |
| `rf` | Risk-free rate | 0.0 |
| `grayscale` | Use grayscale for plots | False |
| `figsize` | Figure size for plots | (8, 5) |
| `display` | Display the report | True |
| `compounded` | Use compounded returns | True |
| `periods_per_year` | Trading periods per year | 252 |
| `match_dates` | Match dates between returns and benchmark | True |

HTML-specific parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `output` | Output file path | None (required outside notebooks) |
| `title` | Report title | "Strategy Tearsheet" |
| `download_filename` | Filename for downloaded report | "quantstats-tearsheet.html" |
| `figfmt` | Figure format | "svg" |
| `template_path` | Custom template path | None |

Sources: [quantstats/reports.py:54-67](), [quantstats/reports.py:492-502](), [quantstats/reports.py:642-652](), [quantstats/reports.py:721-732](), [quantstats/reports.py:1205-1215]()

## Report Modes

The `metrics()` and `plots()` functions support different modes:

- `basic`: Provides essential metrics and visualizations
- `full`: Provides comprehensive metrics and visualizations

For `metrics()`, the mode controls which metrics are included:

```python
# Basic metrics
qs.reports.metrics(returns, mode='basic')

# Full metrics (including additional risk/return statistics)
qs.reports.metrics(returns, mode='full')
```

For `plots()`, the mode controls which visualizations are generated:

```python
# Basic visualizations
qs.reports.plots(returns, mode='basic')

# Full visualization set
qs.reports.plots(returns, mode='full')
```

Sources: [quantstats/reports.py:726](), [quantstats/reports.py:1210]()

## Report Generation Data Flow

```mermaid
sequenceDiagram
    participant User
    participant Reports as "reports.py"
    participant Stats as "stats.py"
    participant Plots as "plots.py"
    participant Utils as "utils.py"
    participant Template as "report.html"
    
    User->>Reports: Call report function
    Reports->>Utils: Prepare returns data
    
    alt With benchmark
        Reports->>Utils: Prepare benchmark
        Reports->>Reports: Match dates
    end
    
    Reports->>Stats: Calculate performance metrics
    Reports->>Stats: Calculate drawdown statistics
    Reports->>Stats: Calculate risk metrics
    
    Reports->>Plots: Generate returns charts
    Reports->>Plots: Generate distribution charts
    Reports->>Plots: Generate drawdown visualizations
    Reports->>Plots: Generate rolling statistics
    
    alt HTML output
        Reports->>Template: Load template
        Reports->>Reports: Format metrics as HTML
        Reports->>Reports: Embed figures in HTML
        Reports->>User: Return HTML document
    else Console/Notebook output
        Reports->>User: Display metrics tables
        Reports->>User: Display visualizations
    end
    
    alt Return DataFrame
        Reports->>User: Return metrics DataFrame
    end
```

Sources: [quantstats/reports.py:54-490](), [quantstats/reports.py:1475-1625]()

## Advanced Features

### Multi-Strategy Reports

The report generation system can handle multiple strategies at once by passing a DataFrame with multiple columns:

```python
# DataFrame with multiple strategy returns
strategies_df = pd.DataFrame({
    'Strategy1': strategy1_returns,
    'Strategy2': strategy2_returns
})

# Generate report for multiple strategies
qs.reports.html(strategies_df, benchmark)
```

This will generate a report with separate metrics and visualizations for each strategy.

Sources: [quantstats/reports.py:89-92](), [quantstats/reports.py:194-210](), [quantstats/reports.py:383-397]()

### Benchmark Comparison

When a benchmark is provided, additional comparison metrics are calculated:

- Alpha and Beta
- R-squared
- Information Ratio
- Correlation
- Volatility-matched returns

For HTML reports, EOY returns tables will include benchmark comparison columns.

Sources: [quantstats/reports.py:102-108](), [quantstats/reports.py:157-168](), [quantstats/reports.py:246-259](), [quantstats/reports.py:1052-1110]()

## Summary

The report generation system in QuantStats provides a comprehensive suite of tools for analyzing and presenting investment performance. The modular architecture allows users to generate different types of reports with varying levels of detail, from basic metrics to full HTML tearsheets with interactive visualizations.

By combining the statistical power of the stats module with the visualization capabilities of the plots module, the reports system delivers actionable insights into investment performance that can be easily shared and analyzed.

---

