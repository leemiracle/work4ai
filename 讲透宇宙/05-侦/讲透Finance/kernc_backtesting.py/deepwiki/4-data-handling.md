<!-- source: DeepWiki mcp.deepwiki.com · repo kernc/backtesting.py · page 4 Data Handling · fetched 2026-11-12 -->

# Data Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtesting/backtesting.py](backtesting/backtesting.py)
- [backtesting/lib.py](backtesting/lib.py)

</details>



## Purpose and Scope

This document explains how to prepare and work with OHLC (Open-High-Low-Close) market data for backtesting in the `backtesting.py` framework. It covers the required data format, validation rules, custom data columns, and how data is accessed within strategies during backtest execution.

For information about working with multiple timeframes, see [Multiple Time Frames](#4.1). For data aggregation utilities and resampling dictionaries, see [Data Aggregation & Resampling](#4.2). For details about internal data structure implementations, see [Data Structures (_Data, _Array, _Indicator)](#2.3).

---

## Required Data Format

The `Backtest` class requires market data as a `pandas.DataFrame` with specific columns. The framework performs extensive validation during initialization to ensure data integrity.

### Column Requirements

| Column | Required | Type | Description |
|--------|----------|------|-------------|
| `Open` | Yes | numeric | Opening price of the bar |
| `High` | Yes | numeric | Highest price during the bar |
| `Low` | Yes | numeric | Lowest price during the bar |
| `Close` | Yes | numeric | Closing price of the bar |
| `Volume` | No* | numeric | Trading volume during the bar |

\* If `Volume` is not provided, it will be automatically set to `NaN` for all bars.

Sources: [backtesting/backtesting.py:1218-1226]()

### Minimal Data Example

```python
import pandas as pd
import numpy as np

# Minimal example with only required columns
data = pd.DataFrame({
    'Open': [100, 101, 102],
    'High': [102, 103, 104],
    'Low': [99, 100, 101],
    'Close': [101, 102, 103]
})

# If you only have Close prices, duplicate them
data = pd.DataFrame({'Close': [100, 101, 102]})
data['Open'] = data['High'] = data['Low'] = data['Close']
```

### Index Requirements

The DataFrame index can be one of three types:

1. **`pd.DatetimeIndex`** (Recommended) - Timestamps for each bar
2. **`pd.RangeIndex`** - Sequential integer indices
3. **Numeric index** - Unix timestamps (automatically converted to datetime)

Title: Index Processing Logic
```mermaid
graph TB
    subgraph "Index Type Processing"
        Input["Input DataFrame Index"]
        CheckDT{"Is DatetimeIndex?"}
        CheckRange{"Is RangeIndex?"}
        CheckNumeric{"Is Numeric?"}
        CheckTimestamp{"Large numbers<br/>(> 1975 timestamp)?"}
        Convert["Convert to DatetimeIndex"]
        UseAsIs["Use as-is"]
        Warn["Warning: Not datetime"]
        
        Input --> CheckDT
        CheckDT -->|Yes| UseAsIs
        CheckDT -->|No| CheckRange
        CheckRange -->|Yes| Warn
        CheckRange -->|No| CheckNumeric
        CheckNumeric -->|Yes| CheckTimestamp
        CheckNumeric -->|No| Warn
        CheckTimestamp -->|Yes| Convert
        CheckTimestamp -->|No| Warn
        
        Convert --> UseAsIs
        Warn --> UseAsIs
    end
```

**Index Processing in Code:**

Sources: [backtesting/backtesting.py:1208-1216]()

The framework automatically:
- Converts large numeric indices to `DatetimeIndex` if they appear to be Unix timestamps.
- Warns if a non-datetime index is used (but still proceeds).
- Sorts the data if the index is not monotonically increasing.

---

## Data Validation and Preprocessing

The `Backtest.__init__` method performs comprehensive validation when data is provided.

### Validation Sequence

Title: Backtest Initialization Validation Flow
```mermaid
sequenceDiagram
    participant User
    participant Backtest
    participant Validation
    
    User->>Backtest: __init__(data=df, ...)
    
    Backtest->>Validation: Check is DataFrame
    Validation-->>Backtest: TypeError if not
    
    Backtest->>Validation: Copy DataFrame (shallow)
    
    Backtest->>Validation: Convert numeric index to datetime
    Note over Validation: If index looks like timestamps
    
    Backtest->>Validation: Add Volume column if missing
    Note over Validation: Set to np.nan
    
    Backtest->>Validation: Check not empty
    Validation-->>Backtest: ValueError if len(data) == 0
    
    Backtest->>Validation: Check required columns exist
    Validation-->>Backtest: ValueError if OHLC columns missing
    
    Backtest->>Validation: Check for NaN in OHLC
    Validation-->>Backtest: ValueError if any NaN found
    
    Backtest->>Validation: Check prices vs initial cash
    Note over Validation: Warning if prices > cash
    
    Backtest->>Validation: Check index is sorted
    Note over Validation: Warning + auto-sort if not
    
    Backtest->>Validation: Check index type
    Note over Validation: Warning if not DatetimeIndex
    
    Backtest-->>User: Ready for run()
```

Sources: [backtesting/backtesting.py:1180-1254]()

### Common Validation Errors

| Error Type | Cause | Solution |
|------------|-------|----------|
| `TypeError: 'data' must be a pandas.DataFrame` | Non-DataFrame passed | Convert data to `pd.DataFrame` |
| `ValueError: OHLC 'data' is empty` | Empty DataFrame | Ensure data has at least one row |
| `ValueError: 'data' must be a pandas.DataFrame with columns 'Open', 'High', 'Low', 'Close'` | Missing required columns | Add all OHLC columns |
| `ValueError: Some OHLC values are missing (NaN)` | NaN values in price data | Use `df.dropna()` or `df.interpolate()` |

Sources: [backtesting/backtesting.py:1182-1230]()

---

## Custom Data Columns

One powerful feature of the framework is the ability to include additional columns beyond OHLC for use in strategy logic. These custom columns are preserved and accessible within the strategy via the `_Data` wrapper.

### Accessing Custom Columns in Strategies

The `self.data` object within a strategy provides access to all columns, including custom ones.

Title: Data Access Bridge
```mermaid
graph LR
    subgraph "DataFrame Columns"
        OHLC["OHLC Columns<br/>(Required)"]
        Volume["Volume<br/>(Optional)"]
        Custom["Custom Columns<br/>(User-defined)"]
    end
    
    subgraph "_Data Wrapper"
        DataObj["_Data (self.data)"]
        Properties["Built-in Properties:<br/>Open, High, Low,<br/>Close, Volume, index"]
        GetItem["__getitem__ / __getattr__<br/>for custom columns"]
    end
    
    subgraph "Strategy Access"
        ArrayAccess["_Array Access:<br/>self.data.CustomFeature"]
        SeriesAccess["Series Access:<br/>self.data.CustomFeature.s"]
        DFAccess["DataFrame Access:<br/>self.data.df"]
    end
    
    OHLC --> DataObj
    Volume --> DataObj
    Custom --> DataObj
    
    DataObj --> Properties
    DataObj --> GetItem
    
    Properties --> ArrayAccess
    GetItem --> ArrayAccess
    
    ArrayAccess --> SeriesAccess
    ArrayAccess --> DFAccess
```

Sources: [backtesting/_util.py:156-249](), [backtesting/backtesting.py:276-302]()

---

## Data Access Within Strategies

The `self.data` object is a `_Data` instance that provides optimized access to price data and custom columns during strategy execution.

### The _Data Wrapper Class

Title: Core Data Entity Relationships
```mermaid
classDiagram
    class _Data {
        -__df: pd.DataFrame
        -__len: int
        -__cache: Dict
        -__arrays: Dict
        +Open: _Array
        +High: _Array
        +Low: _Array
        +Close: _Array
        +Volume: _Array
        +index: pd.DatetimeIndex
        +df: pd.DataFrame
        +pip: float
        +__getitem__(item)
        +__getattr__(item)
        +_set_length(length)
        +_update()
    }
    
    class _Array {
        +name: str
        +_opts: dict
        +s: pd.Series
        +df: pd.DataFrame
        +to_series()
    }
    
    class Strategy {
        +data: _Data
        +init()
        +next()
    }
    
    _Data o-- _Array : "returns"
    Strategy --> _Data : "accesses via self.data"
```

Sources: [backtesting/_util.py:156-249](), [backtesting/_util.py:96-153]()

### Progressive Data Revelation

A critical aspect of data handling is that **data arrays are progressively revealed during backtest execution**:

Title: Strategy Data Revelation Loop
```mermaid
sequenceDiagram
    participant Strategy as Strategy.init()
    participant Data as self.data
    participant Next as Strategy.next()
    
    Note over Strategy,Data: During init(): Full Data Available
    Strategy->>Data: self.data.Close
    Data-->>Strategy: Full array [0...N]
    Note over Strategy: Precompute indicators on full data
    
    Note over Next,Data: During next(): Progressive Revelation
    
    loop For each bar i
        Next->>Data: self.data.Close (bar i)
        Data-->>Next: Array [0...i] (only up to current bar)
        Note over Next: self.data.Close[-1] = current bar
        Note over Next: self.data.Close[-2] = previous bar
    end
```

Sources: [backtesting/backtesting.py:276-302](), [backtesting/backtesting.py:1310-1349]()

### Array Access vs Series/DataFrame Access

Data columns are returned as `_Array` objects (numpy arrays) for performance, but can be converted to pandas objects when needed.

| Access Method | Return Type | Use Case | Performance |
|---------------|-------------|----------|-------------|
| `self.data.Close` | `_Array` (np.ndarray) | Fast numerical operations | ⚡ Fastest |
| `self.data.Close.s` | `pd.Series` | Pandas-style operations with index | 🐌 Slower |
| `self.data.df` | `pd.DataFrame` | Full DataFrame access | 🐌🐌 Slowest |

Sources: [backtesting/_util.py:134-149](), [backtesting/backtesting.py:74-179]()

### The .pip Property

The `_Data` object includes a `.pip` property that calculates the smallest price unit of change based on the Close prices, useful for setting precise stop-loss/take-profit levels.

Sources: [backtesting/_util.py:206-211]()

---

## Data Preparation Best Practices

### Pre-processing Checklist

Title: Data Preparation Workflow
```mermaid
graph TD
    Start["Raw Market Data"]
    
    CheckFormat{"Is DataFrame?"}
    ConvertDF["Convert to pd.DataFrame"]
    
    CheckCols{"Has OHLC columns?"}
    AddCols["Add missing columns<br/>(set Open=High=Low=Close)"]
    
    CheckNaN{"Any NaN in OHLC?"}
    HandleNaN["Drop or interpolate NaN"]
    
    CheckIndex{"Index sorted?"}
    SortIndex["Sort by index"]
    
    CheckDT{"Is DatetimeIndex?"}
    SetDT["Set DatetimeIndex"]
    
    AddCustom["Add custom columns<br/>(optional)"]
    
    Ready["Ready for Backtest"]
    
    Start --> CheckFormat
    CheckFormat -->|No| ConvertDF
    CheckFormat -->|Yes| CheckCols
    ConvertDF --> CheckCols
    
    CheckCols -->|No| AddCols
    CheckCols -->|Yes| CheckNaN
    AddCols --> CheckNaN
    
    CheckNaN -->|Yes| HandleNaN
    CheckNaN -->|No| CheckIndex
    HandleNaN --> CheckIndex
    
    CheckIndex -->|No| SortIndex
    CheckIndex -->|Yes| CheckDT
    SortIndex --> CheckDT
    
    CheckDT -->|No| SetDT
    CheckDT -->|Yes| AddCustom
    SetDT --> AddCustom
    
    AddCustom --> Ready
```

Sources: [backtesting/backtesting.py:1180-1254]()

---

## Summary

Data handling in `backtesting.py` is designed to be straightforward while providing flexibility for custom data and optimized performance:

1. **Format**: Provide a `pd.DataFrame` with OHLC columns and optional Volume.
2. **Index**: Use `DatetimeIndex` for best results.
3. **Validation**: The framework performs extensive validation during `Backtest` initialization.
4. **Custom Data**: Add any number of custom columns alongside OHLC data; they are accessible via `self.data`.
5. **Access**: Use `self.data` for optimized array access; data is progressively revealed in `next()`.

For advanced topics such as working with multiple timeframes or resampling data, see the related pages: [Multiple Time Frames](#4.1) and [Data Aggregation & Resampling](#4.2).

---

