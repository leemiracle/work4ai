<!-- source: DeepWiki mcp.deepwiki.com · repo mpquant/Ashare · page 4 Practical Examples · fetched 2026-11-12 -->

# Practical Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Demo1.py](Demo1.py)
- [Demo2.py](Demo2.py)

</details>



This page documents the practical examples provided in the Ashare repository that demonstrate how to use the system for stock market data retrieval and technical analysis. These examples serve as reference implementations that showcase the core functionality of the Ashare framework.

For detailed information about the underlying Ashare library, see [Ashare Library](#2). For comprehensive documentation of the technical analysis capabilities, see [Technical Analysis with MyTT](#3).

## Overview of Example Applications

The repository includes two primary example applications that demonstrate different usage scenarios:

1. **Demo1.py**: Basic usage focused on stock data retrieval using various parameters
2. **Demo2.py**: Advanced implementation that combines data retrieval with technical analysis and visualization

The relationship between these examples and the core libraries is illustrated below:

```mermaid
graph TD
    subgraph "Example Applications"
        Demo1["Demo1.py - Basic Data Retrieval"]
        Demo2["Demo2.py - Technical Analysis & Visualization"]
    end
    
    subgraph "Core Libraries"
        Ashare["Ashare.py - Data Retrieval"]
        MyTT["MyTT.py - Technical Indicators"]
    end
    
    Demo1 -->|"Uses get_price()"| Ashare
    Demo2 -->|"Uses get_price()"| Ashare
    Demo2 -->|"Uses MA(), BOLL()"| MyTT
    Demo2 -->|"Creates Visualizations"| Matplotlib["Matplotlib"]
```

Sources: [Demo1.py:1-2](), [Demo2.py:2-3]()

## Basic Data Retrieval (Demo1.py)

Demo1.py demonstrates the fundamental capabilities of the Ashare library for retrieving stock market data. It showcases several ways to use the `get_price()` function with different parameters.

### Key Features Demonstrated

- Retrieving daily price data for indices and stocks
- Working with different stock code formats
- Retrieving historical data by specifying an end date
- Obtaining minute-resolution data at various intervals (1m, 15m, 60m)

### Usage Examples

The example file demonstrates four primary use cases:

1. **Basic daily data retrieval** - Getting recent daily data for the Shanghai Index
   ```python
   df = get_price('sh000001', frequency='1d', count=5)
   ```

2. **Historical data retrieval** - Specifying an end date to get historical data
   ```python
   df = get_price('000001.XSHG', frequency='1d', count=5, end_date='2021-04-30')
   ```

3. **15-minute resolution data**
   ```python
   df = get_price('sh600519', frequency='15m', count=5)
   ```

4. **60-minute resolution data**
   ```python
   df = get_price('600519.XSHG', frequency='60m', count=6)
   ```

### Data Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant Demo1 as "Demo1.py"
    participant Ashare as "get_price() Function"
    participant DataSources as "Sina/Tencent Finance APIs"
    
    User->>Demo1: Execute script
    Demo1->>Ashare: Call get_price('sh000001', frequency='1d', count=5)
    Ashare->>DataSources: Request Shanghai Index data
    DataSources-->>Ashare: Return raw data
    Ashare-->>Demo1: Return formatted DataFrame
    
    Demo1->>Ashare: Call get_price with end_date parameter
    Ashare->>DataSources: Request historical data
    DataSources-->>Ashare: Return historical data
    Ashare-->>Demo1: Return historical DataFrame
    
    Demo1->>Ashare: Call get_price with minute frequencies
    Ashare->>DataSources: Request minute-resolution data
    DataSources-->>Ashare: Return minute data
    Ashare-->>Demo1: Return minute DataFrame
    
    Demo1-->>User: Display results
```

Sources: [Demo1.py:7-17]()

## Technical Analysis and Visualization (Demo2.py)

Demo2.py provides a more sophisticated example that demonstrates:
1. Retrieving stock data
2. Calculating technical indicators
3. Visualizing the results with matplotlib

### Workflow Overview

The workflow in Demo2.py follows these steps:

1. Retrieve stock data using `get_price()`
2. Extract price data arrays (CLOSE, OPEN, HIGH, LOW)
3. Calculate technical indicators using MyTT functions
4. Plot the results using matplotlib

```mermaid
flowchart TD
    A["Data Retrieval:
    get_price('000001.XSHG', frequency='1d', count=120)"] --> B["Data Extraction:
    CLOSE = df.close.values
    OPEN = df.open.values
    etc."]
    
    B --> C["Technical Analysis:
    MA5 = MA(CLOSE, 5)
    MA10 = MA(CLOSE, 10)
    up, mid, lower = BOLL(CLOSE)"]
    
    C --> D["Visualization:
    plt.plot() for each indicator
    plt.show()"]
```

Sources: [Demo2.py:8-14](), [Demo2.py:15-17](), [Demo2.py:19-27]()

### Technical Indicators Used

Demo2.py demonstrates the use of the following technical indicators from the MyTT library:

| Indicator | Function | Purpose |
|-----------|----------|---------|
| Moving Average | `MA(CLOSE, 5)`, `MA(CLOSE, 10)` | Calculate 5-day and 10-day moving averages |
| Bollinger Bands | `BOLL(CLOSE)` | Calculate upper, middle, and lower Bollinger bands |

Sources: [Demo2.py:15-17]()

### Visualization Implementation

The example uses matplotlib to create a comprehensive chart showing:
- The closing price of the Shanghai Index
- Bollinger Bands (upper, middle, and lower bands)
- 10-day moving average

Key elements of the visualization code include:

1. Figure setup and size configuration
2. Plotting each data series with labels
3. Adding a legend and grid
4. Date formatting for the x-axis
5. Title and display

The visualization code implements best practices such as:
- Proper figure sizing
- Clear labeling of each data series
- Grid for easier visual reference
- Automatic date formatting
- Controlled x-axis tick density

Sources: [Demo2.py:19-27]()

## Implementation Details and Data Flow

The following diagram illustrates the detailed data flow in the examples, showing how data moves from financial APIs through the system components to the final visualization:

```mermaid
graph TD
    subgraph "Data Sources"
        Sina["Sina Finance API"]
        Tencent["Tencent Finance API"]
    end
    
    subgraph "Ashare.py Functions"
        get_price["get_price()"] --> get_price_sina["get_price_sina()"]
        get_price --> get_price_day_tx["get_price_day_tx()"]
        get_price --> get_price_min_tx["get_price_min_tx()"]
    end
    
    subgraph "MyTT.py Functions"
        MA["MA() - Moving Average"]
        BOLL["BOLL() - Bollinger Bands"]
    end
    
    subgraph "Demo Applications"
        Demo1["Demo1.py"]
        Demo2["Demo2.py"]
    end
    
    Sina --> get_price_sina
    Tencent --> get_price_day_tx
    Tencent --> get_price_min_tx
    
    get_price --> Demo1
    get_price --> Demo2
    
    Demo2 --> |"CLOSE=df.close.values"| MA
    Demo2 --> |"CLOSE=df.close.values"| BOLL
    
    MA --> |"Return indicator values"| Demo2
    BOLL --> |"Return indicator values"| Demo2
    
    Demo2 --> |"plt.plot()"| Visualization["Matplotlib Visualization"]
```

Sources: [Demo1.py:1-17](), [Demo2.py:2-27]()

## Key Code Patterns and Usage Tips

### Stock Code Format Compatibility

Both examples demonstrate the flexibility of the `get_price()` function in accepting different stock code formats:

- Formats compatible with TongDaXin (通达信): `sh000001`, `sz399006`, `sh600519`
- Formats compatible with JoinQuant (聚宽): `000001.XSHG`, `399006.XSHE`, `600519.XSHG`

This compatibility allows users to work with the code format they are most familiar with.

Sources: [Demo1.py:4-5](), [Demo2.py:5-6]()

### Data Frequency Options

The examples showcase different time frequency options:

- Daily data: `frequency='1d'`
- Minute-based data: `frequency='1m'`, `frequency='5m'`, `frequency='15m'`, `frequency='30m'`, `frequency='60m'`

Note that minute-based data is only supported from the current time backward, not for historical dates.

Sources: [Demo1.py:7-17]()

### Data Transformation Pattern

Demo2.py illustrates a common pattern for working with the data:

1. Retrieve data as a DataFrame
2. Extract specific columns into NumPy arrays for processing
3. Pass these arrays to technical indicator functions
4. Use the resulting indicator values for visualization or further analysis

This pattern facilitates clean, efficient code that separates data retrieval, processing, and visualization.

Sources: [Demo2.py:8-17]()

## Conclusion

The practical examples provided in the Ashare repository demonstrate both basic and advanced usage scenarios:

- **Demo1.py** provides a simple introduction to data retrieval
- **Demo2.py** shows a complete workflow from data retrieval through analysis to visualization

These examples serve as templates that can be customized for specific trading strategies, backtesting systems, or market analysis tools.

For more detailed information about the underlying components, refer to the [Ashare Library](#2) and [Technical Analysis with MyTT](#3) documentation pages.

---

