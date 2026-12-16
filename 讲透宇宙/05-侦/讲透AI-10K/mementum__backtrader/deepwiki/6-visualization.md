<!-- source: DeepWiki mcp.deepwiki.com · repo mementum/backtrader · page 6 Visualization · fetched 2026-11-19 -->

# Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtrader/plot/finance.py](backtrader/plot/finance.py)
- [backtrader/plot/formatters.py](backtrader/plot/formatters.py)
- [backtrader/plot/multicursor.py](backtrader/plot/multicursor.py)
- [backtrader/plot/plot.py](backtrader/plot/plot.py)
- [backtrader/plot/scheme.py](backtrader/plot/scheme.py)
- [backtrader/plot/utils.py](backtrader/plot/utils.py)
- [backtrader/writer.py](backtrader/writer.py)
- [tests/test_analyzer-sqn.py](tests/test_analyzer-sqn.py)
- [tests/test_analyzer-timereturn.py](tests/test_analyzer-timereturn.py)
- [tests/test_data_replay.py](tests/test_data_replay.py)
- [tests/test_data_resample.py](tests/test_data_resample.py)
- [tests/test_strategy_optimized.py](tests/test_strategy_optimized.py)
- [tests/test_strategy_unoptimized.py](tests/test_strategy_unoptimized.py)
- [tests/test_writer.py](tests/test_writer.py)
- [tests/testcommon.py](tests/testcommon.py)

</details>



The Visualization system in Backtrader provides tools for creating visual representations of backtest results and strategy behavior. It leverages matplotlib to generate charts for data, indicators, observers, and analyzers. This page covers the visualization architecture, components, plot types, and customization options. For information about data output in text or CSV format, see [Writers and Output](#6.2).

## Architecture

The visualization system integrates with Backtrader's core engine to transform backtest data into visual representations. It's primarily accessed through Cerebro's `plot()` method after a strategy has been run.

```mermaid
flowchart TD
    subgraph "Core Engine"
        Cerebro["Cerebro"]
        Strategy["Strategy"]
        DataFeed["DataFeed"]
    end
    
    subgraph "Visualization System"
        Plot["Plot"]
        PlotScheme["PlotScheme"]
        Finance["Finance Plotters"]
        Formatters["Date/Value Formatters"]
        MultiCursor["MultiCursor"]
    end
    
    Cerebro -- "run()" --> Strategy
    DataFeed --> Strategy
    Cerebro -- "plot()" --> Plot
    Plot --> PlotScheme
    Plot --> Finance
    Plot --> Formatters
    Plot --> MultiCursor
```

Sources: [backtrader/plot/plot.py:119-176](). [backtrader/plot/plot.py:48-95]()

## Key Components

### Plot Class

The `Plot` class is the central component, managing the creation of charts and handling the placement of data, indicators, and observers on the appropriate subplots.

```mermaid
classDiagram
    class Plot {
        +plot(strategy, figid, numfigs, iplot, start, end)
        +plotdata(data, indicators)
        +plotind(iref, ind, subinds, upinds, downinds)
        +plotvolume(data, opens, highs, lows, closes, volumes, label)
        +show()
        +savefig(fig, filename, width, height, dpi, tight)
    }
    
    class PInfo {
        +newfig(figid, numfig, mpyplot)
        +nextcolor(ax)
        +color(ax)
        +zordernext(ax)
        +zordercur(ax)
    }
    
    Plot -- PInfo: uses
```

Sources: [backtrader/plot/plot.py:97-149](). [backtrader/plot/plot.py:50-94]()

### PlotScheme Class

The `PlotScheme` class defines the visual aesthetics of charts, providing dozens of customizable parameters for styling plot elements.

```mermaid
classDiagram
    class PlotScheme {
        +style: String
        +ytight: Boolean
        +yadjust: Float
        +grid: Boolean
        +loc: String
        +barup: String
        +bardown: String
        +volume: Boolean
        +voloverlay: Boolean
        +volscaling: Float
        +volup: String
        +voldown: String
        +legendind: Boolean
        +legendindloc: String
        +legenddataloc: String
        +linevalues: Boolean
        +valuetags: Boolean
        +color(idx): String
    }
```

Sources: [backtrader/plot/scheme.py:77-189]()

### Finance Module

Contains specialized plotting functions for financial data displays:

```mermaid
classDiagram
    class Finance {
        +plot_candlestick(ax, x, opens, highs, lows, closes)
        +plot_ohlc(ax, x, opens, highs, lows, closes)
        +plot_volume(ax, x, opens, closes, volumes)
        +plot_lineonclose(ax, x, closes)
    }
    
    class CandlestickPlotHandler
    class OHLCPlotHandler
    class VolumePlotHandler
    class LineOnClosePlotHandler
    
    Finance -- CandlestickPlotHandler
    Finance -- OHLCPlotHandler
    Finance -- VolumePlotHandler
    Finance -- LineOnClosePlotHandler
```

Sources: [backtrader/plot/finance.py:34-594]()

### Formatters and Utilities

The system includes specialized formatters for date and volume data display, along with utilities for customizing the visual elements.

```mermaid
classDiagram
    class Formatters {
        +MyVolFormatter
        +MyDateFormatter
        +getlocator(xdates, numticks, tz)
    }
    
    class MultiCursor {
        +connect()
        +disconnect()
        +clear(event)
        +onmove(event)
    }
```

Sources: [backtrader/plot/formatters.py:30-124](). [backtrader/plot/multicursor.py:95-239]()

## Plot Types

Backtrader supports several plot types for different data visualization needs:

```mermaid
flowchart TD
    subgraph "Price Data Plots"
        Candle["Candlestick"]
        OHLC["OHLC Bars"]
        Line["Line on Close"]
    end
    
    subgraph "Volume Plots"
        VolSep["Separate Volume Plot"]
        VolOver["Volume Overlay"]
    end
    
    subgraph "Indicator/Observer Plots"
        IndOver["Indicator Overlay"]
        IndSep["Separate Indicator Plot"]
        ObsPlot["Observer Plot"]
    end
    
    Plot["Plot System"] --> Candle
    Plot --> OHLC
    Plot --> Line
    Plot --> VolSep
    Plot --> VolOver
    Plot --> IndOver
    Plot --> IndSep
    Plot --> ObsPlot
```

Sources: [backtrader/plot/plot.py:642-762](). [backtrader/plot/finance.py:211-594]()

### OHLC Data Plotting

The system supports three main styles for price data:

1. **Line**: Simple line connecting closing prices
2. **Bar**: Traditional OHLC bars
3. **Candlestick**: Japanese candlestick charts

```python
# Set the plot style
cerebro.plot(style='candle')  # Options: 'line', 'bar', 'candle'
```

Sources: [backtrader/plot/plot.py:697-730]()

### Volume Plotting

Volume can be displayed either as an overlay on the price chart or as a separate subplot:

```python
# Enable volume display
cerebro.plot(volume=True, voloverlay=False)  # Separate volume subplot
cerebro.plot(volume=True, voloverlay=True)   # Volume overlay on price chart
```

Sources: [backtrader/plot/plot.py:578-640](). [backtrader/plot/plot.py:747-758]()

### Indicator and Observer Plotting

Indicators and observers can be plotted on their own subplots or overlaid on data charts. This behavior is controlled through the `plotinfo` parameters of each indicator or observer.

Sources: [backtrader/plot/plot.py:382-576](), [backtrader/plot/plot.py:827-884]()

## Customization Options

The appearance of plots can be extensively customized through the `PlotScheme` parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `style` | Plot style for OHLC data | 'line' |
| `barup`/`bardown` | Colors for up/down bars | '0.75'/'red' |
| `barupfill`/`bardownfill` | Fill for up/down candles | True/True |
| `volup`/`voldown` | Colors for up/down volume | '#aaaaaa'/'#cc6073' |
| `grid` | Display grid on charts | True |
| `ytight` | Tight y-axis scaling | False |
| `volume` | Show volume | True |
| `voloverlay` | Volume as overlay | True |
| `legendind` | Show indicator legends | True |
| `linevalues` | Show line values | True |
| `valuetags` | Show value tags | True |

```python
# Example of customizing plot appearance
cerebro.plot(
    style='candle',
    barup='green',
    bardown='red',
    volume=True,
    voloverlay=False,
    grid=False,
    valuetags=True
)
```

Sources: [backtrader/plot/scheme.py:77-189]()

## Usage Examples

### Basic Plot

```python
import backtrader as bt

# Create Cerebro instance
cerebro = bt.Cerebro()

# Add data feed and strategy
cerebro.adddata(data)
cerebro.addstrategy(MyStrategy)

# Run strategy
cerebro.run()

# Generate default plot
cerebro.plot()
```

### Customized Plot with Date Range

```python
import datetime

# Run strategy
results = cerebro.run()

# Plot with customized appearance and date range
start_date = datetime.datetime(2020, 1, 1)
end_date = datetime.datetime(2020, 12, 31)

cerebro.plot(
    style='candle',
    barup='green',
    bardown='red',
    volume=True,
    start=start_date,
    end=end_date
)
```

### Saving Plots to File

```python
# Plot and save the figure
figs = cerebro.plot(style='candle')
fig = figs[0][0]  # Get the first figure
fig.savefig('backtest_results.png', dpi=300, bbox_inches='tight')
```

Sources: [backtrader/plot/plot.py:823-826]()

## Multi-Timeframe Visualization

When working with multiple timeframes, each data feed creates its own subplot with appropriate time formatting:

```python
# Add data feeds with different timeframes
data1 = bt.feeds.YahooFinanceData(dataname='AAPL', timeframe=bt.TimeFrame.Days)
data2 = bt.feeds.YahooFinanceData(dataname='AAPL', timeframe=bt.TimeFrame.Weeks)

cerebro.adddata(data1)
cerebro.adddata(data2)

# Run and plot - each timeframe will be shown in its own subplot
cerebro.run()
cerebro.plot()
```

Sources: [backtrader/plot/plot.py:642-693](), [backtrader/plot/formatters.py:30-68]()

## Implementation Details

### Data Plotting Process

The plotting process begins with `Cerebro.plot()`, which instantiates a `Plot` object. This object:

1. Sorts data, indicators, and observers into appropriate groups (`dplotstop`, `dplotsup`, `dplotsdown`, `dplotsover`)
2. Calculates the required number of rows for all subplots
3. Creates figure and subplot grid
4. Plots each element in the correct order
5. Adds interactive MultiCursor for cross-subplot tracking

Sources: [backtrader/plot/plot.py:119-272](). [backtrader/plot/plot.py:827-884]()

### Plot Interactions

The `MultiCursor` class enhances interactivity by displaying coordinated cursor lines across multiple subplots, making it easier to analyze relationships between different data elements.

Sources: [backtrader/plot/multicursor.py:95-239]()

---

