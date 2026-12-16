<!-- source: DeepWiki mcp.deepwiki.com · repo pmorissette/ffn · page 4 Utility Functions · fetched 2026-11-12 -->

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ffn/utils.py](ffn/utils.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/data/test_data.csv](tests/data/test_data.csv)
- [tests/test_utils.py](tests/test_utils.py)

</details>



The `ffn` library includes a collection of utility functions that perform common tasks like formatting numbers, cleaning ticker symbols, and data transformation. These utilities support the core financial analysis functionality and provide consistent handling of financial data throughout the library.

## Overview of Utility Functions

```mermaid
graph TD
    utils["ffn.utils module"]
    
    subgraph "Data Transformation"
        parse["parse_arg()"]
        clean_tick["clean_ticker()"]
        clean_ticks["clean_tickers()"]
        scale_func["scale()"]
    end
    
    subgraph "Formatting"
        fmtp_func["fmtp()"]
        fmtpn_func["fmtpn()"]
        fmtn_func["fmtn()"]
        as_format_func["as_format()"]
    end
    
    subgraph "Function Utilities"
        memoize_func["memoize()"]
    end
    
    subgraph "Pandas Utilities"
        get_freq["get_freq_name()"]
    end
    
    utils --> parse
    utils --> clean_tick
    utils --> clean_ticks
    utils --> scale_func
    utils --> fmtp_func
    utils --> fmtpn_func
    utils --> fmtn_func
    utils --> as_format_func
    utils --> memoize_func
    utils --> get_freq
```

Sources: [ffn/utils.py]()

## Function Utilities

### Memoization

The `memoize` decorator provides a caching mechanism for function results based on their input parameters, which can significantly improve performance for expensive operations that are called repeatedly with the same inputs.

```python
@memoize
def expensive_function(param1, param2, mrefresh=False):
    # Function calculation here
    return result
```

The `mrefresh` parameter allows bypassing the cache when needed. This is particularly useful for financial data calculations that don't change frequently but need occasional refreshing.

Sources: [ffn/utils.py:11-43]()

## Data Transformation

### Argument Parsing

The `parse_arg` function standardizes different input formats (strings, CSV strings, lists, tuples) into a list format for consistent handling throughout the library.

```mermaid
graph TD
    input["Input Argument"] --> check["Type Check"]
    check --> string["String Input"]
    check --> collection["List/Tuple Input"]
    string --> csv["Contains Comma?"]
    csv --> yes["Split by Comma"] --> clean["Clean Whitespace"] --> output["Output List"]
    csv --> no["Create Single-Item List"] --> output
    collection --> output
```

This function is crucial for providing a flexible API that accepts various input formats for financial tickers and other parameters.

Sources: [ffn/utils.py:46-64](), [tests/test_utils.py:5-22]()

### Ticker Symbol Cleaning

The `clean_ticker` and `clean_tickers` functions standardize financial ticker symbols by:
- Removing special characters
- Converting to lowercase
- Handling common formats like "AAPL US Equity" or "^VIX"

```python
clean_ticker('^VIX')       # Returns 'vix'
clean_ticker('SPX Index')  # Returns 'spx'
```

These functions ensure consistent handling of ticker symbols across different data sources and APIs.

Sources: [ffn/utils.py:67-88](), [tests/test_utils.py:25-39]()

### Value Scaling

The `scale` function maps values from one numerical range to another with optional clipping:

```python
scale(50, (0.0, 100.0), (0.0, 1.0))  # Returns 0.5
scale(-5, (0.0, 99.0), (-1.0, 1.0))  # Returns -1.0 (clipped)
```

This function is useful for normalizing data ranges and creating visually comparable metrics.

Sources: [ffn/utils.py:153-169](), [tests/test_utils.py:81-85]()

## Number Formatting

The library provides three core formatting functions:

| Function | Purpose | Example Input | Example Output |
|----------|---------|---------------|----------------|
| `fmtp()` | Format as percentage | 0.2364 | "23.64%" |
| `fmtpn()` | Format as percentage without % sign | 0.2364 | "23.64" |
| `fmtn()` | Format as decimal with 2 places | 0.2364 | "0.24" |

All these functions handle `NaN` values gracefully by returning "-" instead of causing errors.

```mermaid
graph TD
    input["Input Number"] --> nan_check["Is NaN?"]
    nan_check --> is_nan["Yes"] --> dash["-"]
    nan_check --> not_nan["No"] --> format["Apply Format"]
    format --> fmtp["fmtp: 23.64%"]
    format --> fmtpn["fmtpn: 23.64"]
    format --> fmtn["fmtn: 0.24"]
```

Sources: [ffn/utils.py:91-115](), [tests/test_utils.py:42-78]()

### Pandas Object Formatting

The `as_format` function applies formatting to entire pandas Series or DataFrames:

```python
# Format all values with 2 decimal places
df.as_format('.2f')

# Format as percentages
series.as_format('.2%')
```

This function handles version differences in pandas (>= 2.1.0 uses 'map' instead of 'applymap') for backward compatibility.

Sources: [ffn/utils.py:172-190](), [tests/test_utils.py:88-108]()

## Pandas Utilities

### Frequency Name Translation

The `get_freq_name` function converts pandas frequency strings to human-readable descriptions:

```python
get_freq_name('D')  # Returns 'daily'
get_freq_name('M')  # Returns 'monthly'
get_freq_name('Q')  # Returns 'quarterly'
```

This is useful for automatically generating labels for time series data and reports.

Sources: [ffn/utils.py:118-150]()

## Integration with Core FFN Components

```mermaid
graph TD
    user["User Code"] --> core["ffn.core"]
    user --> data["ffn.data"]
    
    subgraph "Utility Functions"
        memoize["memoize()"]
        parse_arg["parse_arg()"]
        clean_ticker["clean_ticker()"]
        format["Formatting Functions"]
        scale["scale()"]
    end
    
    core -- "Uses for performance optimization" --> memoize
    core -- "Uses for readable output" --> format
    core -- "Uses for data normalization" --> scale
    
    data -- "Uses for handling inputs" --> parse_arg
    data -- "Uses for ticker standardization" --> clean_ticker
```

The utility functions integrate with other ffn components to provide:

1. **Performance optimization**: Through memoization of expensive calculations
2. **Consistent formatting**: For financial metrics and results
3. **Data standardization**: Ensuring ticker symbols and inputs are normalized
4. **User-friendly interfaces**: By accepting flexible input formats

Sources: [ffn/utils.py]()

## Usage Examples

### Data Transformation

```python
import ffn

# Parse different input formats
tickers = ffn.utils.parse_arg('AAPL, MSFT, GOOG')  # ['AAPL', 'MSFT', 'GOOG']
ticker = ffn.utils.parse_arg('SPY')                # ['SPY']

# Clean ticker symbols
clean = ffn.utils.clean_ticker('^VIX Index')       # 'vix'
cleans = ffn.utils.clean_tickers(['AAPL US', '^SPX'])  # ['aapl', 'spx']

# Scale values
normalized = ffn.utils.scale(75, (0, 100), (0, 1))  # 0.75
```

### Formatting 

```python
import ffn
import pandas as pd

# Format individual values
ffn.utils.fmtp(0.1523)     # '15.23%'
ffn.utils.fmtpn(0.1523)    # '15.23'
ffn.utils.fmtn(1234.567)   # '1234.57'

# Format pandas objects
df = pd.DataFrame({'AAPL': [0.05, 0.06], 'MSFT': [0.03, 0.04]})
formatted = df.as_format('.2%')  # Apply percentage formatting
```

### Performance Optimization

```python
import ffn
from ffn.utils import memoize

@memoize
def calculate_metric(data, param, mrefresh=False):
    # Expensive calculation
    return result

# First call - performs calculation
result1 = calculate_metric(data, 0.5)

# Second call with same parameters - returns cached result
result2 = calculate_metric(data, 0.5)

# Force refresh of calculation
result3 = calculate_metric(data, 0.5, mrefresh=True)
```

Sources: [ffn/utils.py](), [tests/test_utils.py]()

## Summary

The utility functions in ffn provide a consistent foundation for the library's financial analysis capabilities. They handle common tasks like data formatting, transformation, and optimization that would otherwise require repetitive boilerplate code. By understanding and leveraging these utility functions, users can write more concise and maintainable financial analysis code.

---

