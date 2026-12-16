<!-- source: DeepWiki mcp.deepwiki.com · repo pmorissette/ffn · page 3 Data Retrieval and Processing · fetched 2026-11-12 -->

# Data Retrieval and Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/ffn.rst](docs/source/ffn.rst)
- [ffn/data.py](ffn/data.py)

</details>



## Purpose and Scope

This document covers FFN's data retrieval and processing capabilities, which enable users to fetch financial data from various sources (primarily Yahoo Finance) and prepare it for analysis. These functions serve as the foundation for most financial analyses performed with FFN.

For information about analyzing the retrieved data using performance metrics and statistics, see [Core Financial Analysis](#2).

## Overview of Data Retrieval System

FFN provides a streamlined interface for retrieving financial data through the `get()` function in the `data.py` module. This function serves as the primary entry point for obtaining financial time series data that can be used with FFN's analytical capabilities.

```mermaid
graph TD
    A["User Code"] -->|"ffn.get(tickers)"| B["get() function"]
    B --> C["Provider Selection"]
    C -->|"DEFAULT_PROVIDER"| D["yf() function"]
    C -->|"provider=csv"| E["csv() function"]
    D -->|"yfinance.download()"| F["Yahoo Finance API"]
    E -->|"pd.read_csv()"| G["Local CSV File"]
    B --> H["Data Processing"]
    H -->|"common_dates=True"| I["df.dropna()"]
    H -->|"forward_fill=True"| J["df.fillna(method='ffill')"]
    H -->|"clean_tickers=True"| K["utils.clean_ticker()"]
    B --> L["Return pandas.DataFrame"]
```

Sources: [ffn/data.py:13-102]()

## Data Providers

FFN supports multiple data providers through a flexible provider system. Each provider is implemented as a function that retrieves data for a specific ticker.

### Provider Architecture

```mermaid
classDiagram
    class get {
        +tickers: Sequence[str]
        +provider: function
        +common_dates: bool
        +forward_fill: bool
        +clean_tickers: bool
        +column_names: list
        +ticker_field_sep: str
        +mrefresh: bool
        +existing: DataFrame
    }
    
    class DataProvider {
        <<interface>>
        +__call__(ticker, field, **kwargs)
    }
    
    class yf {
        +ticker: str
        +field: str
        +start: date
        +end: date
        +mrefresh: bool
    }
    
    class csv {
        +ticker: str
        +path: str
        +field: str
        +mrefresh: bool
    }
    
    class web {
        +ticker: str
        +field: str
        +start: date
        +end: date
        +mrefresh: bool
        +source: str
    }
    
    get --> DataProvider : uses
    DataProvider <|.. yf : implements
    DataProvider <|.. csv : implements
    DataProvider <|.. web : implements
    web --> yf : delegates to
    
    note for web "Deprecated"
```

Sources: [ffn/data.py:105-160]()

### Yahoo Finance Provider

The `yf()` function wraps the `yfinance` library to retrieve data from Yahoo Finance. This is the default provider (`DEFAULT_PROVIDER`).

Key features:
- Retrieves historical price data for the specified ticker
- Can specify a particular field (e.g., "Adj Close", "Open", "High", "Low", "Volume")
- Supports date range filtering with `start` and `end` parameters
- Uses memoization for performance optimization

```python
# Example usage:
data = ffn.get("AAPL,MSFT")  # Uses yf provider by default
```

Sources: [ffn/data.py:120-132](), [ffn/data.py:160]()

### CSV Provider

The `csv()` function allows loading data from local CSV files.

Key features:
- Loads data from a specified CSV file
- Automatically handles date parsing and index column selection
- Can select a specific field for the given ticker
- Uses memoization for performance optimization

```python
# Example usage:
data = ffn.get("AAPL,MSFT", provider=ffn.data.csv, path="my_data.csv")
```

Sources: [ffn/data.py:136-157]()

## The `get()` Function

The central function for data retrieval is `get()`, which provides a flexible interface for retrieving financial data as a pandas DataFrame.

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `tickers` | Sequence[str] | Tickers to download (list, string, or comma-separated string) |
| `provider` | function | Provider to use (default: `yf`) |
| `common_dates` | bool | Keep only dates common to all tickers (default: True) |
| `forward_fill` | bool | Forward fill missing values (default: False) |
| `clean_tickers` | bool | Clean ticker names (default: True) |
| `column_names` | list | Custom column names for the returned DataFrame |
| `ticker_field_sep` | str | Separator between ticker and field (default: ":") |
| `mrefresh` | bool | Ignore memoization cache (default: False) |
| `existing` | DataFrame | Existing DataFrame to append data to |
| `**kwargs` | dict | Additional arguments passed to the provider |

Sources: [ffn/data.py:13-102]()

### Data Flow Process

```mermaid
sequenceDiagram
    participant User
    participant get as get() function
    participant Provider as Data Provider
    participant DataFrame as pandas DataFrame
    
    User->>get: Call with tickers and options
    get->>get: Parse tickers using utils.parse_arg()
    loop For each ticker
        get->>get: Check for ticker:field format
        get->>Provider: Request data
        Provider->>get: Return Series data
        get->>get: Remove duplicated indices
        get->>get: Convert DataFrame to Series if needed
    end
    get->>DataFrame: Create DataFrame from collected Series
    alt common_dates is True
        get->>DataFrame: Drop NA values (df.dropna())
    end
    alt forward_fill is True
        get->>DataFrame: Forward fill values (df.fillna(method="ffill"))
    end
    alt column_names is provided
        get->>DataFrame: Set custom column names
    else clean_tickers is True
        get->>DataFrame: Clean column names with utils.clean_ticker()
    end
    get->>User: Return processed DataFrame
```

Sources: [ffn/data.py:13-102]()

## Ticker and Field Specification

FFN allows specifying both tickers and fields using a separator (default: ":"). This enables retrieving specific aspects of a security.

Example:
```python
# Get adjusted close prices for AAPL and MSFT (default field)
df = ffn.get("AAPL,MSFT")

# Get high and low prices for AAPL
df = ffn.get("AAPL:High,AAPL:Low")
```

The parsing of tickers and fields happens in lines 59-66 of the `get()` function:

```python
# check for field
bits = ticker.split(ticker_field_sep, 1)
if len(bits) == 2:
    t = bits[0]  # ticker
    f = bits[1]  # field
```

Sources: [ffn/data.py:59-66]()

## Data Processing Options

### Common Dates

When `common_dates=True` (default), the returned DataFrame will only include dates that have data for all tickers. This ensures that all columns have the same number of rows and there are no missing values.

```python
# Only include dates with data for all tickers
df = ffn.get("AAPL,MSFT", common_dates=True)
```

Implementation:
```python
if common_dates:
    df = df.dropna()
```

Sources: [ffn/data.py:88-89]()

### Forward Fill

When `forward_fill=True`, missing values will be filled with the last available value. This is useful when working with securities that may not trade on all days.

```python
# Fill missing values with last available value
df = ffn.get("AAPL,MSFT", common_dates=False, forward_fill=True)
```

Note that this option only has an effect when `common_dates=False`, as `common_dates=True` will remove all rows with missing values.

Implementation:
```python
if forward_fill:
    df = df.fillna(method="ffill")
```

Sources: [ffn/data.py:91-92]()

### Ticker Cleaning

When `clean_tickers=True` (default), ticker symbols are "cleaned" to remove special characters and standardize to lowercase using the `utils.clean_ticker()` function.

Examples:
- `^VIX` becomes `vix`
- `SPY.US` becomes `spy`

For full control over column names, use the `column_names` parameter to specify custom names.

Implementation:
```python
if column_names:
    cnames = utils.parse_arg(column_names)
    if len(cnames) != len(df.columns):
        raise ValueError("column_names must be of same length as tickers")
    df.columns = cnames
elif clean_tickers:
    df.columns = map(utils.clean_ticker, df.columns)
```

Sources: [ffn/data.py:94-100]()

## Memoization for Performance

All data retrieval functions in FFN use memoization (caching) to improve performance when the same data is requested multiple times. The `@utils.memoize` decorator is applied to the `get()`, `yf()`, and `csv()` functions.

The `mrefresh` parameter can be used to ignore the cache and force a fresh download:

```python
# Force fresh download, ignoring cache
df = ffn.get("AAPL,MSFT", mrefresh=True)
```

Sources: [ffn/data.py:12](), [ffn/data.py:119](), [ffn/data.py:135]()

## Integration with Analysis Functions

The data retrieval system is designed to integrate seamlessly with FFN's analysis functions. The following diagram illustrates the typical workflow:

```mermaid
graph TD
    A["User Code"] -->|"ffn.get()"| B["Data Retrieval (data.py)"]
    B --> C["Price Data (pandas.DataFrame)"]
    C -->|"to_returns()"| D["Returns Data"]
    D -->|"calc_stats()"| E["Performance Stats (core.py)"]
    E -->|"display()"| F["Performance Metrics Table"]
    E -->|"plot()"| G["Charts & Visualizations"]
```

Example workflow:
```python
# Get data for multiple tickers
prices = ffn.get("SPY,AAPL,MSFT")

# Convert to returns
returns = prices.to_returns()

# Calculate performance statistics
stats = returns.calc_stats()

# Display performance metrics
stats.display()
```

For more information on financial analysis capabilities, see [Core Financial Analysis](#2) and [Data Transformations](#3.2).

Sources: [ffn/data.py:13-102]()

## Practical Usage Examples

### Basic Data Retrieval

```python
# Get adjusted close prices for multiple tickers
df = ffn.get("SPY,AAPL,MSFT")
```

### Retrieving Specific Fields

```python
# Get high and low prices for AAPL
df = ffn.get("AAPL:High,AAPL:Low")
```

### Date Range Filtering

```python
# Get data for a specific date range
df = ffn.get("AAPL,MSFT", start="2020-01-01", end="2020-12-31")
```

### Custom Column Names

```python
# Use custom column names
df = ffn.get("AAPL,MSFT", column_names=["Apple", "Microsoft"])
```

### Loading from CSV

```python
# Set CSV as the provider
df = ffn.get("AAPL,MSFT", provider=ffn.data.csv, path="my_data.csv")
```

### Combining Data from Multiple Sources

```python
# First get data from Yahoo Finance
df1 = ffn.get("AAPL,MSFT")

# Then add data from a CSV file
df2 = ffn.get("GLD,SLV", provider=ffn.data.csv, path="commodities.csv", existing=df1)
```

Sources: [ffn/data.py:13-102]()

## Limitations and Considerations

- The `web()` function is deprecated and should not be used in new code.
- Yahoo Finance (the default provider) may have limitations on data availability, especially for less common securities or very long historical periods.
- When working with multiple tickers with different trading calendars, consider whether to use `common_dates=True` (more consistent data) or `common_dates=False` with `forward_fill=True` (more data points but potentially stale values).
- The system is designed for daily data and may not be optimized for intraday or tick data.

Sources: [ffn/data.py:105-116]()

---

