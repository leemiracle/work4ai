<!-- source: DeepWiki mcp.deepwiki.com · repo gbeced/pyalgotrade · page 7 Visualization · fetched 2026-11-12 -->

# Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [doc/tutorial.rst](doc/tutorial.rst)
- [pyalgotrade/plotter.py](pyalgotrade/plotter.py)
- [samples/tutorial-5.png](samples/tutorial-5.png)
- [samples/tutorial-5.py](samples/tutorial-5.py)

</details>



## Purpose and Scope

This page documents PyAlgoTrade's visualization system, which provides tools for plotting strategy executions, technical indicators, and performance metrics. The visualization system is primarily used for analyzing strategy results after backtesting, helping traders visualize price movements, indicators, signals, and performance metrics in an integrated manner.

PyAlgoTrade's visualization capabilities are built on top of matplotlib, providing an easy-to-use interface for creating complex, multi-panel financial charts without requiring extensive matplotlib knowledge.

Sources: [pyalgotrade/plotter.py:17-25]()

## System Architecture

The visualization system follows a hierarchical design that models financial charting needs:

```mermaid
classDiagram
    class "StrategyPlotter" {
        +__init__(strat, plotAllInstruments, plotBuySell, plotPortfolio)
        +getInstrumentSubplot(instrument)
        +getOrCreateSubplot(name)
        +getPortfolioSubplot()
        +plot()
        +savePlot()
        +buildFigureAndSubplots()
    }
    
    class "Subplot" {
        +addDataSeries(label, dataSeries)
        +addCallback(label, callback)
        +addLine(label, level)
        +getSeries(name)
        +plot(mplSubplot, dateTimes)
    }
    
    class "InstrumentSubplot" {
        +setUseAdjClose(useAdjClose)
        +onBars(bars)
        +onOrderEvent(broker, orderEvent)
    }
    
    class "Series" {
        +addValue(dateTime, value)
        +getValue(dateTime)
        +getValues()
        +plot(mplSubplot, dateTimes, color)
    }
    
    "StrategyPlotter" --> "InstrumentSubplot" : manages
    "StrategyPlotter" --> "Subplot" : manages
    "Subplot" --> "Series" : contains
    "InstrumentSubplot" --|> "Subplot" : extends
    
    class "BuyMarker" {
        +getMarker()
    }
    class "SellMarker" {
        +getMarker()
    }
    class "LineMarker" {
        +setMarker(marker)
    }
    class "HistogramMarker" {
        +getColorForValue(value, default)
    }
    class "InstrumentMarker" {
        +setUseAdjClose(useAdjClose)
    }
    
    "Series" <|-- "BuyMarker" : extends
    "Series" <|-- "SellMarker" : extends
    "Series" <|-- "LineMarker" : extends
    "Series" <|-- "HistogramMarker" : extends
    "Series" <|-- "InstrumentMarker" : extends
```

Sources: [pyalgotrade/plotter.py:64-269](), [pyalgotrade/plotter.py:285-312](), [pyalgotrade/plotter.py:314-477]()

## Main Components

### StrategyPlotter

The `StrategyPlotter` class is the main entry point for visualizing strategy executions. It manages multiple subplots, including instrument-specific subplots, custom subplots, and a portfolio subplot.

Key functionalities:
- Creating instrument subplots that display price data and buy/sell markers
- Creating custom subplots for technical indicators or other data series
- Creating a portfolio subplot for equity curves
- Building matplotlib figures and plotting the strategy execution
- Saving plots to files

Example usage:
```python
# Create a strategy plotter
plt = plotter.StrategyPlotter(myStrategy)

# Add indicators to instrument subplot
plt.getInstrumentSubplot("orcl").addDataSeries("SMA", myStrategy.getSMA())

# Add a returns series to a custom subplot
plt.getOrCreateSubplot("returns").addDataSeries("Simple returns", returnsAnalyzer.getReturns())

# Run the strategy
myStrategy.run()

# Plot the strategy execution
plt.plot()

# Or save the plot to a file
plt.savePlot("strategy_execution.png")
```

Sources: [pyalgotrade/plotter.py:314-477](), [samples/tutorial-5.py:1-29]()

### Subplot

The `Subplot` class manages a collection of series to be displayed in a single subplot. It provides methods to add data series, callbacks, and horizontal lines.

```mermaid
flowchart TD
    A["Strategy Execution"] --> B["StrategyPlotter"]
    B --> C["Instrument Subplots"]
    B --> D["Named Subplots"]
    B --> E["Portfolio Subplot"]
    
    C --> F["Price Series"]
    C --> G["Buy/Sell Markers"]
    C --> H["Technical Indicators"]
    
    D --> I["Custom Data Series"]
    D --> J["Analysis Metrics"]
    
    E --> K["Portfolio Equity Series"]
    
    F --> L["Plot"]
    G --> L
    H --> L
    I --> L
    J --> L
    K --> L
```

Sources: [pyalgotrade/plotter.py:207-283]()

### InstrumentSubplot

`InstrumentSubplot` is a specialized subplot for displaying instrument data. It handles:
- Plotting price data
- Displaying buy and sell markers
- Adding technical indicators to the instrument chart

Sources: [pyalgotrade/plotter.py:285-312]()

### Series

The `Series` class serves as the base class for all data series that can be plotted. It manages the association between datetime values and data points. PyAlgoTrade includes several specialized series types:

- `LineMarker`: For plotting continuous lines (default for most data)
- `BuyMarker` and `SellMarker`: For displaying buy and sell points
- `CustomMarker`: For plotting custom markers
- `InstrumentMarker`: For displaying instrument prices
- `HistogramMarker`: For plotting histogram data (like MACD histograms)

Sources: [pyalgotrade/plotter.py:64-204]()

## Core Usage Patterns

### Creating a Basic Plot

The standard workflow for creating a basic strategy plot follows these steps:

```mermaid
sequenceDiagram
    participant Strat as Strategy
    participant Plot as StrategyPlotter
    participant Feed as BarFeed
    participant Sub as Subplot
    participant Fig as Matplotlib

    Note over Strat,Fig: Setup Phase
    Strat->>Plot: Create StrategyPlotter
    Plot-->>Strat: plotter instance
    
    Strat->>Plot: getInstrumentSubplot("symbol")
    Plot-->>Strat: instrumentSubplot
    
    Strat->>Sub: addDataSeries("indicator", dataSeries)
    
    Strat->>Plot: getOrCreateSubplot("custom")
    Plot-->>Strat: customSubplot
    
    Strat->>Sub: addDataSeries("metric", analyzerSeries)
    
    Note over Strat,Fig: Execution Phase
    Strat->>Feed: run()
    Feed-->>Strat: onBars() events
    Feed-->>Plot: onBarsProcessed() events
    
    Note over Strat,Fig: Visualization Phase
    Strat->>Plot: plot()
    Plot->>Fig: buildFigure()
    Plot->>Fig: autofmt_xdate()
    Plot->>Fig: show()
```

Sources: [samples/tutorial-5.py:1-29](), [pyalgotrade/plotter.py:425-460]()

### Customizing Subplots

You can create and customize different types of subplots:

1. **Instrument Subplots**: Display price data and buy/sell markers
   ```python
   # Get an instrument subplot
   instrumentSubplot = plt.getInstrumentSubplot("orcl")
   
   # Add a technical indicator
   instrumentSubplot.addDataSeries("SMA", myStrategy.getSMA())
   ```

2. **Custom Subplots**: Display technical indicators or analysis metrics
   ```python
   # Create a custom subplot
   customSubplot = plt.getOrCreateSubplot("indicators")
   
   # Add a technical indicator
   customSubplot.addDataSeries("RSI", myStrategy.getRSI())
   ```

3. **Portfolio Subplot**: Display equity curve (automatically created if plotPortfolio=True)
   ```python
   # Get the portfolio subplot
   portfolioSubplot = plt.getPortfolioSubplot()
   
   # Add a benchmark series
   portfolioSubplot.addDataSeries("Benchmark", benchmarkSeries)
   ```

Sources: [pyalgotrade/plotter.py:372-403](), [samples/tutorial-5.py:19-22]()

## Advanced Features

### Time Range Filtering

You can filter the time range displayed in the plot:

```python
# Plot only data between specified dates
plt.plot(fromDateTime=datetime(2000, 1, 1), toDateTime=datetime(2000, 12, 31))
```

Sources: [pyalgotrade/plotter.py:448-456]()

### Saving Plots

Instead of displaying plots interactively, you can save them to files:

```python
# Save the plot to a PNG file
plt.savePlot("strategy_results.png")

# Save with custom DPI and format
plt.savePlot("strategy_results.pdf", dpi=300, format="pdf")
```

This feature was added in version 0.20 of PyAlgoTrade.

Sources: [pyalgotrade/plotter.py:462-477](), [CHANGELOG:6]()

### Custom Plotting Functions

You can add custom functions to be plotted:

```python
# Add a custom function that returns a constant value
subplot.addCallback("Support Level", lambda bars: 50.0)
```

Sources: [pyalgotrade/plotter.py:240-247]()

## Relationship with Other Systems

The visualization system integrates with several other components of PyAlgoTrade:

```mermaid
flowchart LR
    A["Backtesting Strategy"] --> B["Bar Feeds"]
    A --> C["Technical Indicators"]
    A --> D["Strategy Analyzers"]
    A --> E["Broker/Orders"]
    
    B --> F["Visualization\nSystem"]
    C --> F
    D --> F
    E --> F
    
    subgraph "StrategyPlotter Components"
        F --> G["Instrument\nSubplots"]
        F --> H["Custom\nSubplots"]
        F --> I["Portfolio\nSubplot"]
    end
    
    G --> J["Charts\n& Plots"]
    H --> J
    I --> J
```

Sources: [pyalgotrade/plotter.py:314-366]()

## Implementation Details

### Event Subscription

The `StrategyPlotter` subscribes to two events from the strategy and broker:
1. `getBarsProcessedEvent()`: To be notified when bars are processed
2. `getOrderUpdatedEvent()`: To be notified when orders are updated

This allows the plotter to collect data points as the strategy executes.

Sources: [pyalgotrade/plotter.py:338-340]()

### Plot Generation

When the `plot()` or `savePlot()` methods are called, the following steps happen:
1. The datetimes are filtered based on optional start and end dates
2. A matplotlib figure is created with multiple subplots (one for each Subplot object)
3. Each Subplot plots its series to the corresponding matplotlib subplot
4. The figure is either displayed or saved to a file

Sources: [pyalgotrade/plotter.py:405-477]()

## Examples

### Basic Strategy Plotting

The following example shows how to plot a simple SMA crossover strategy:

```python
# Create a strategy plotter
plt = plotter.StrategyPlotter(myStrategy)

# Add the SMA to the instrument subplot
plt.getInstrumentSubplot("orcl").addDataSeries("SMA", myStrategy.getSMA())

# Add returns to a custom subplot
plt.getOrCreateSubplot("returns").addDataSeries("Simple returns", returnsAnalyzer.getReturns())

# Run the strategy
myStrategy.run()

# Plot the strategy
plt.plot()
```

This will produce a chart with the instrument price, SMA, and buy/sell signals in the top subplot, and returns in a second subplot.

Sources: [samples/tutorial-5.py:12-29]()

## Changelog

Key updates to the visualization system across PyAlgoTrade versions:

| Version | Change |
|---------|--------|
| 0.20    | Added `savePlot` to save plots to files |
| 0.18    | Added `buildFigureAndSubplots` to return the figure and subplots |
| 0.13    | Added support for autofmt_xdate on the figure before plotting |
| 0.13    | Added support for only building the figure for customization |
| 0.11    | Added datetime information to make it easier to plot using matplotlib |
| 0.3     | Initial support for plotting strategies (StrategyPlotter) |

Sources: [CHANGELOG:1-215]()

---

