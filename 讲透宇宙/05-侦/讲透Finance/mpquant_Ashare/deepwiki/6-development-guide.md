<!-- source: DeepWiki mcp.deepwiki.com · repo mpquant/Ashare · page 6 Development Guide · fetched 2026-11-12 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Ashare.py](Ashare.py)
- [MyTT.py](MyTT.py)

</details>



This guide is intended for developers who want to extend, modify, or contribute to the Ashare codebase. It covers the code structure, development practices, and guidelines for implementing new features or enhancing existing ones.

For general usage information, please refer to the [Overview](#1) and [Installation and Dependencies](#1.2) pages.

## Code Architecture

The Ashare repository consists of two main Python modules that work together to provide stock data retrieval and technical analysis capabilities.

### System Structure Overview

```mermaid
graph TD
    subgraph "Core Data Layer"
        Ashare["Ashare.py - Data Retrieval"]
        get_price["get_price() - Main Interface"]
        get_price_sina["get_price_sina() - Sina Source"]
        get_price_day_tx["get_price_day_tx() - Tencent Daily"]
        get_price_min_tx["get_price_min_tx() - Tencent Minutes"]
    end
    
    subgraph "Technical Analysis Layer"
        MyTT["MyTT.py - Technical Indicators"]
        L0["Level 0: Core Utility Functions"]
        L1["Level 1: Application Functions"]
        L2["Level 2: Technical Indicators"]
    end
    
    get_price --> get_price_sina
    get_price --> get_price_day_tx
    get_price --> get_price_min_tx
    
    L0 --> L1
    L0 --> L2
    L1 --> L2
    
    Ashare --- get_price
    MyTT --- L0
```

Sources: [Ashare.py:1-70](), [MyTT.py:1-185]()

### Ashare.py Component Structure

```mermaid
flowchart TB
    subgraph "Ashare.py"
        get_price["get_price()"]

        subgraph "Data Sources"
            get_price_sina["get_price_sina()"]
            get_price_day_tx["get_price_day_tx()"]
            get_price_min_tx["get_price_min_tx()"]
        end

        get_price -- "1d/1w/1M\nTry first" --> get_price_sina
        get_price -- "1d/1w/1M\nFallback" --> get_price_day_tx
        get_price -- "1m\nDirect" --> get_price_min_tx
        get_price -- "5m/15m/30m/60m\nTry first" --> get_price_sina
        get_price -- "5m/15m/30m/60m\nFallback" --> get_price_min_tx
    end

    get_price_sina --> sina["Sina Finance API"]
    get_price_day_tx --> tencent_day["Tencent Finance\nDaily API"]
    get_price_min_tx --> tencent_min["Tencent Finance\nMinute API"]
```

Sources: [Ashare.py:49-60](), [Ashare.py:31-47](), [Ashare.py:5-14](), [Ashare.py:17-27]()

### MyTT.py Hierarchical Structure

The MyTT module is organized into three hierarchical levels of functions:

```mermaid
graph TD
    subgraph "Level 0: Core Utility Functions"
        RD["RD() - Round Decimal"]
        MA["MA() - Moving Average"]
        REF["REF() - Reference Past Values"]
        DIFF["DIFF() - Difference"]
        STD["STD() - Standard Deviation"]
        more_utils["(More utility functions...)"]
    end
    
    subgraph "Level 1: Application Functions"
        COUNT["COUNT() - Count Occurrences"]
        CROSS["CROSS() - Detect Crossovers"]
        EVERY["EVERY() - Check Conditions"]
        more_apps["(More application functions...)"]
    end
    
    subgraph "Level 2: Technical Indicators"
        MACD["MACD() - Moving Average\nConvergence Divergence"]
        KDJ["KDJ() - Stochastic Oscillator"]
        RSI["RSI() - Relative Strength Index"]
        BOLL["BOLL() - Bollinger Bands"]
        more_indicators["(More technical indicators...)"]
    end
    
    Level0 --> Level1
    Level0 --> Level2
    Level1 --> Level2
    
    Level0 --- RD & MA & REF & DIFF & STD & more_utils
    Level1 --- COUNT & CROSS & EVERY & more_apps
    Level2 --- MACD & KDJ & RSI & BOLL & more_indicators
```

Sources: [MyTT.py:7-55](), [MyTT.py:56-83](), [MyTT.py:86-183]()

## Extending the Codebase

### Adding a New Data Source to Ashare.py

To add a new data source implementation:

1. Create a new function following the existing pattern:

```python
def get_price_new_source(code, end_date=None, count=10, frequency='1d'):
    # 1. Implement data retrieval logic for the new source
    # 2. Transform the response into a pandas DataFrame with standard columns
    # 3. Ensure proper datetime indexing
    # 4. Return the properly formatted DataFrame
    
    # Example structure:
    # URL = f'https://new-api.example.com/quote?symbol={code}&period={frequency}'
    # data = json.loads(requests.get(URL).content)
    # df = pd.DataFrame(data, columns=['time','open','close','high','low','volume'])
    # df[['open','close','high','low','volume']] = df[['open','close','high','low','volume']].astype('float')
    # df.time = pd.to_datetime(df.time)
    # df.set_index(['time'], inplace=True)
    # df.index.name = ''
    return df
```

2. Modify the `get_price()` function to use your new data source:

```python
def get_price(code, end_date='', count=10, frequency='1d', fields=[]):
    # Process code format
    xcode = code.replace('.XSHG','').replace('.XSHE','')
    xcode = 'sh'+xcode if ('XSHG' in code) else 'sz'+xcode if ('XSHE' in code) else code
    
    if frequency in ['1d', '1w', '1M']:
        try:    return get_price_sina(xcode, end_date=end_date, count=count, frequency=frequency)
        except: 
            try: return get_price_day_tx(xcode, end_date=end_date, count=count, frequency=frequency)
            except: return get_price_new_source(xcode, end_date=end_date, count=count, frequency=frequency)
        
    # Similar modifications for minute-level data
```

Sources: [Ashare.py:49-60]()

### Requirements for New Data Sources

When implementing a new data source function:

1. **Input Parameters**: 
   - `code`: Stock code (e.g., 'sh000001' or 'sz000001')
   - `end_date`: Optional end date for the data range
   - `count`: Number of data points to retrieve
   - `frequency`: Time frame for the data ('1m', '5m', '15m', '30m', '60m', '1d', '1w', '1M')

2. **Return Format**:
   - A pandas DataFrame with columns: 'open', 'close', 'high', 'low', 'volume'
   - Datetime index
   - Float data types for price and volume columns

3. **Error Handling**:
   - Implement proper exception handling to support the fallback mechanism

Sources: [Ashare.py:31-47](), [Ashare.py:5-14](), [Ashare.py:17-27]()

### Adding a New Technical Indicator to MyTT.py

To add a new technical indicator:

1. Determine which level your function belongs to (typically Level 2 for indicators)
2. Implement using existing lower-level functions
3. Follow the naming and parameter conventions

Example:

```python
def NEW_INDICATOR(CLOSE, HIGH, LOW, N=14, M=6):
    """
    Calculate NEW_INDICATOR technical indicator.
    
    Parameters:
    -----------
    CLOSE : array-like
        Series of closing prices
    HIGH : array-like
        Series of high prices
    LOW : array-like
        Series of low prices
    N : int, optional (default=14)
        First parameter
    M : int, optional (default=6)
        Second parameter
    
    Returns:
    --------
    tuple
        (INDICATOR_LINE1, INDICATOR_LINE2)
    """
    # Implementation using Level 0 and Level 1 functions
    # Example:
    RANGE = HIGH - LOW
    LINE1 = MA(RANGE, N)
    LINE2 = MA(LINE1, M)
    
    return RD(LINE1), RD(LINE2)  # Use RD() to round decimal values
```

Sources: [MyTT.py:86-183]()

## Implementation Guidelines

### Design Principles

1. **Single Responsibility**: Each function should have a clear, single purpose
2. **Layered Architecture**: Build higher-level functions on top of lower-level ones
3. **Consistent Interfaces**: Maintain consistent parameter names and return formats
4. **Fallback Mechanisms**: Implement robust error handling and fallbacks

### Data Flow

The following diagram illustrates the data flow in the Ashare system:

```mermaid
sequenceDiagram
    participant User
    participant get_price as get_price()
    participant DataSources as Data Source Functions
    participant APIs as External APIs
    
    User->>get_price: Request stock data
    
    alt Daily/Weekly/Monthly Data
        get_price->>DataSources: Try get_price_sina()
        DataSources->>APIs: Request from Sina
        
        alt Sina Success
            APIs-->>DataSources: Return data
            DataSources-->>get_price: Return DataFrame
        else Sina Failure
            get_price->>DataSources: Try get_price_day_tx()
            DataSources->>APIs: Request from Tencent
            APIs-->>DataSources: Return data
            DataSources-->>get_price: Return DataFrame
        end
    else 1-minute Data
        get_price->>DataSources: Use get_price_min_tx()
        DataSources->>APIs: Request from Tencent
        APIs-->>DataSources: Return data
        DataSources-->>get_price: Return DataFrame
    else Other Minute Data
        get_price->>DataSources: Try get_price_sina()
        DataSources->>APIs: Request from Sina
        
        alt Sina Success
            APIs-->>DataSources: Return data
            DataSources-->>get_price: Return DataFrame
        else Sina Failure
            get_price->>DataSources: Try get_price_min_tx()
            DataSources->>APIs: Request from Tencent
            APIs-->>DataSources: Return data
            DataSources-->>get_price: Return DataFrame
        end
    end
    
    get_price-->>User: Final DataFrame
```

Sources: [Ashare.py:49-60]()

## Testing Your Changes

### Testing New Data Sources

```python
import Ashare

# Test the function directly
df = Ashare.get_price_new_source('sh000001', count=10, frequency='1d')
print(df.head())

# Test through the main interface
df = Ashare.get_price('sh000001', count=10, frequency='1d')
print(df.head())

# Test edge cases
try:
    df = Ashare.get_price('invalid_code', count=10, frequency='1d')
except Exception as e:
    print(f"Expected error: {e}")
```

### Testing New Technical Indicators

```python
import Ashare
import MyTT
import matplotlib.pyplot as plt

# Get test data
df = Ashare.get_price('sh000001', count=100, frequency='1d')

# Calculate your indicator
line1, line2 = MyTT.NEW_INDICATOR(df.close, df.high, df.low)

# Verify results with visualization
plt.figure(figsize=(12, 6))
plt.plot(df.index, df.close, label='Close Price')
plt.plot(df.index, line1, label='Indicator Line 1')
plt.plot(df.index, line2, label='Indicator Line 2')
plt.legend()
plt.title('NEW_INDICATOR Test')
plt.show()
```

### Edge Case Testing

Always test these scenarios:

1. **Small datasets**: Ensure your function works with minimal data
2. **Missing values**: Test handling of NaN values
3. **Extreme values**: Test with unusually large or small values
4. **Parameter boundaries**: Test with edge case parameters (e.g., N=1)

## Documentation Standards

### Function Documentation

All new functions should include:

1. **Docstring** explaining the purpose and behavior
2. **Parameter descriptions** with types and default values
3. **Return value descriptions**
4. **Example usage** where appropriate

Example:

```python
def CUSTOM_MA(CLOSE, N=10):
    """
    Calculate a custom moving average.
    
    Parameters:
    -----------
    CLOSE : array-like
        Series of closing prices
    N : int, optional (default=10)
        Window period
    
    Returns:
    --------
    array-like
        Custom moving average series
    
    Example:
    --------
    >>> import MyTT
    >>> ma = MyTT.CUSTOM_MA(df.close, 10)
    """
    # Implementation...
    return result
```

## Performance Optimization

### Vectorization

Always use vectorized operations instead of loops when possible:

```python
# Inefficient
result = []
for i in range(len(prices)):
    result.append(prices[i] * 2)

# Efficient
result = prices * 2
```

### Avoid Redundant Calculations

Cache results of expensive operations:

```python
# Inefficient
def INDICATOR(CLOSE, N=20):
    line1 = MA(CLOSE, N)
    line2 = MA(CLOSE, N) + STD(CLOSE, N)  # Recalculates MA(CLOSE, N)

# Efficient
def INDICATOR(CLOSE, N=20):
    ma_n = MA(CLOSE, N)
    line1 = ma_n
    line2 = ma_n + STD(CLOSE, N)
```

### Benchmarking

For performance-critical code:

```python
import time

def benchmark_function(func, *args, **kwargs):
    start_time = time.time()
    result = func(*args, **kwargs)
    execution_time = time.time() - start_time
    print(f"{func.__name__} took {execution_time:.6f} seconds")
    return result, execution_time
```

## Contribution Process

1. **Fork** the repository
2. **Create a branch** for your feature
3. **Implement** your changes following the guidelines
4. **Test** thoroughly
5. **Document** your changes
6. **Submit** a pull request with a clear description

## Data Source API Reference

| Data Source | URL Pattern | Parameters | Coverage |
|-------------|-------------|------------|----------|
| Sina Finance | `http://money.finance.sina.com.cn/quotes_service/api/json_v2.php/CN_MarketData.getKLineData` | symbol, scale, datalen | All time frames |
| Tencent (Day) | `http://web.ifzq.gtimg.cn/appstock/app/fqkline/get` | param (code,unit,end_date,count,qfq) | Day, Week, Month |
| Tencent (Min) | `http://ifzq.gtimg.cn/appstock/app/kline/mkline` | param (code,m{ts},,count) | Minute intervals |

Sources: [Ashare.py:5-14](), [Ashare.py:17-27](), [Ashare.py:31-47]()

## MyTT Function Categories

| Level | Description | Examples | Usage |
|-------|-------------|----------|-------|
| Level 0 | Core Utility Functions | MA(), REF(), DIFF(), STD(), IF() | Basic operations on data series |
| Level 1 | Application Functions | COUNT(), EVERY(), CROSS(), EXIST() | Pattern detection and condition analysis |
| Level 2 | Technical Indicators | MACD(), KDJ(), RSI(), BOLL() | Complete technical analysis indicators |

Sources: [MyTT.py:7-55](), [MyTT.py:56-83](), [MyTT.py:86-183]()

## Summary

This development guide provides the information needed to extend and contribute to the Ashare repository. Following these guidelines ensures that your contributions maintain the consistency and quality of the codebase.

Remember these key principles:
- Build on existing components rather than reinventing
- Follow established patterns and conventions
- Optimize for performance
- Document thoroughly
- Test comprehensively