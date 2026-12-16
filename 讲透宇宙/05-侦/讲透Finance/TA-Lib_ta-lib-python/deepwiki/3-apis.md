<!-- source: DeepWiki mcp.deepwiki.com · repo TA-Lib/ta-lib-python · page 3 APIs · fetched 2026-11-12 -->

# APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [setup.py](setup.py)
- [talib/__init__.py](talib/__init__.py)
- [talib/abstract.py](talib/abstract.py)
- [tests/test_stream.py](tests/test_stream.py)

</details>



This document provides an overview of the three API interfaces provided by TA-Lib Python wrapper for accessing technical analysis indicators. Each API serves different use cases: the Function API for direct function calls, the Abstract API for dynamic indicator instantiation, and the Streaming API for real-time incremental calculations.

For detailed information about specific APIs, see:
- Function API direct calls: [3.1](#3.1)
- Abstract API dynamic functions: [3.2](#3.2)
- Streaming API incremental calculations: [3.3](#3.3)
- pandas/polars data structure support: [3.4](#3.4)

## API Architecture

The TA-Lib Python wrapper exposes three distinct API interfaces, all of which delegate to the same underlying Cython layer that calls the TA-Lib C library. The wrapper layer in `talib/__init__.py` provides transparent support for pandas and polars data structures across all APIs.

```mermaid
graph TB
    subgraph "User_Code"
        APP["Application Code"]
    end
    
    subgraph "API_Interfaces"
        FUNC["Function API<br/>talib.SMA(close)"]
        ABS["Abstract API<br/>abstract.Function('SMA')"]
        STREAM["Streaming API<br/>stream.SMA(close)"]
    end
    
    subgraph "Wrapper_Layer"
        WRAPPER["_wrapper function<br/>talib/__init__.py:40-104"]
        TYPE_DETECT["Type Detection<br/>pandas/polars/numpy"]
        CONVERT["Conversion Pipeline<br/>to_numpy() + astype(float)"]
        RESTORE["Result Restoration<br/>preserve index/type"]
    end
    
    subgraph "Cython_Layer"
        FUNC_PXI["_func.pxi<br/>200+ indicator functions"]
        STREAM_PXI["_stream.pxi<br/>streaming implementations"]
        ABS_PXI["_abstract.pxi<br/>Function class"]
    end
    
    subgraph "Native_Layer"
        TALIB_C["TA-Lib C Library<br/>libta-lib"]
    end
    
    APP --> FUNC
    APP --> ABS
    APP --> STREAM
    
    FUNC --> WRAPPER
    ABS --> WRAPPER
    STREAM --> WRAPPER
    
    WRAPPER --> TYPE_DETECT
    TYPE_DETECT --> CONVERT
    CONVERT --> FUNC_PXI
    CONVERT --> STREAM_PXI
    CONVERT --> ABS_PXI
    
    FUNC_PXI --> TALIB_C
    STREAM_PXI --> TALIB_C
    ABS_PXI --> TALIB_C
    
    TALIB_C --> RESTORE
    RESTORE --> APP
```

**Sources**: [talib/__init__.py:1-348](), [README.md:397-548]()

## Function API

The Function API provides direct access to technical indicators through top-level functions imported from the `talib` module. This is the most commonly used API and offers the simplest interface.

```python
import talib

# Direct function calls
output = talib.SMA(close, timeperiod=30)
upper, middle, lower = talib.BBANDS(close, timeperiod=20)
macd, signal, hist = talib.MACD(close)
```

Key characteristics:
- Functions are directly importable: `from talib import SMA, MACD`
- Each function corresponds to a TA-Lib C function
- Parameters have default values (e.g., `timeperiod=30` for SMA)
- Outputs include a "lookback" period filled with `NaN` values
- Supports `numpy.ndarray`, `pandas.Series`, and `polars.Series` inputs

The Function API is implemented through code generation. The [tools/generate_func.py]() script parses the TA-Lib C headers and generates Cython wrapper functions in `_func.pxi`, which are then imported and wrapped by the [talib/__init__.py:122-126]() module.

For detailed documentation, see [3.1](#3.1).

**Sources**: [README.md:397-437](), [talib/__init__.py:109-127]()

## Abstract API

The Abstract API provides a flexible, object-oriented interface for working with indicators dynamically. It is particularly useful when the indicator function needs to be determined at runtime or when working with DataFrame inputs.

```python
from talib import abstract

# Instantiate by name
sma = abstract.Function('SMA')
output = sma(inputs, timeperiod=30)

# Or use direct import
from talib.abstract import SMA
output = SMA(inputs, timeperiod=30, price='close')
```

Key characteristics:
- Dynamic function instantiation by name: `abstract.Function('SMA')`
- Accepts `dict` of arrays or `pandas.DataFrame`/`polars.DataFrame`
- Returns output with named columns when given DataFrame input
- Provides metadata through `.info` property
- Supports parameter introspection via `.input_names`, `.output_names`, `.parameters`

The Abstract API is implemented in [talib/abstract.py]() and delegates to the `Function` class defined in [_abstract.pxi](). The [abstract.py:13-20]() file maps function names to their implementations using the `_func_obj_mapping` dictionary.

For detailed documentation, see [3.2](#3.2).

**Sources**: [README.md:468-525](), [talib/abstract.py:1-28]()

## Streaming API

The Streaming API is designed for real-time applications that need to compute only the latest indicator value from streaming data. This is more efficient than recalculating the entire indicator array when only the most recent value is needed.

```python
from talib import stream

# Calculate only the latest value
latest_sma = stream.SMA(close)
latest_rsi = stream.RSI(close, timeperiod=14)

# Equivalent to the last value from Function API
output = talib.SMA(close)
assert output[-1] == stream.SMA(close)
```

Key characteristics:
- Returns a single scalar value (the latest indicator value)
- More efficient for real-time/streaming data processing
- Same function signatures as Function API
- Supports `numpy.ndarray`, `pandas.Series`, and `polars.Series`
- Uses internal state optimization for performance

The Streaming API is implemented through generated code in `_stream.pxi`, created by [tools/generate_stream.py](). Functions are imported and wrapped in [talib/__init__.py:128-133]() with the `stream_` prefix.

For detailed documentation, see [3.3](#3.3).

**Sources**: [README.md:527-548](), [talib/__init__.py:128-133](), [tests/test_stream.py:1-67]()

## Data Structure Integration

All three APIs support multiple input data structures through the `_wrapper` function, providing transparent conversion and index preservation.

```mermaid
graph LR
    subgraph "Input_Types"
        NPY["numpy.ndarray"]
        PD_S["pandas.Series"]
        PL_S["polars.Series"]
    end
    
    subgraph "Wrapper_Processing"
        DETECT["Type Detection<br/>isinstance checks"]
        TO_NUMPY["to_numpy() conversion"]
        ASTYPE["astype(float) cast"]
        STORE_INDEX["Store pandas index"]
    end
    
    subgraph "Core_Processing"
        CYTHON["Cython Functions<br/>_func.pxi / _stream.pxi"]
    end
    
    subgraph "Output_Types"
        NPY_OUT["numpy.ndarray"]
        PD_OUT["pandas.Series<br/>with index"]
        PL_OUT["polars.Series"]
    end
    
    NPY --> DETECT
    PD_S --> DETECT
    PL_S --> DETECT
    
    DETECT --> TO_NUMPY
    TO_NUMPY --> ASTYPE
    ASTYPE --> STORE_INDEX
    
    STORE_INDEX --> CYTHON
    
    CYTHON --> NPY_OUT
    CYTHON --> PD_OUT
    CYTHON --> PL_OUT
    
    NPY -.maintains type.-> NPY_OUT
    PD_S -.maintains type & index.-> PD_OUT
    PL_S -.maintains type.-> PL_OUT
```

**Sources**: [talib/__init__.py:40-106]()

The wrapper implementation is located at [talib/__init__.py:40-104]() and performs the following operations:

1. **Type Detection**: Checks if inputs are `pandas.Series` or `polars.Series` using `isinstance()` checks [talib/__init__.py:44-54]()
2. **Conversion to NumPy**: Calls `.to_numpy().astype(float)` for pandas/polars inputs [talib/__init__.py:61-74]()
3. **Index Preservation**: Stores the pandas index from the first Series found [talib/__init__.py:67-69]()
4. **Result Conversion**: Converts output back to the original type, attaching the index for pandas [talib/__init__.py:89-99]()

The wrapper is applied to all functions at import time [talib/__init__.py:123-133](), making the type conversion transparent to users.

For detailed information about data format support, see [3.4](#3.4).

**Sources**: [talib/__init__.py:1-106](), [README.md:407-409]()

## Comparison of APIs

The following table summarizes the key differences between the three APIs:

| Feature | Function API | Abstract API | Streaming API |
|---------|-------------|--------------|---------------|
| **Import** | `import talib` | `from talib import abstract` | `from talib import stream` |
| **Usage** | `talib.SMA(close)` | `abstract.Function('SMA')(inputs)` | `stream.SMA(close)` |
| **Input Format** | Single arrays or Series | Dict or DataFrame | Single arrays or Series |
| **Output Format** | Arrays with NaN lookback | Arrays or DataFrame | Single scalar value |
| **Use Case** | General indicator calculation | Dynamic/DataFrame-based workflows | Real-time streaming data |
| **Performance** | Full array calculation | Full array calculation | Optimized for latest value |
| **Metadata Access** | No | Yes (`.info`, `.parameters`) | No |
| **Implementation** | `_func.pxi` | `_abstract.pxi` | `_stream.pxi` |

**Sources**: [README.md:397-548]()

## Implementation Details

All three APIs are exposed through the `talib/__init__.py` module, which coordinates imports and applies the wrapper function:

```mermaid
graph TB
    subgraph "Import_Process"
        INIT["talib/__init__.py"]
        IMPORT_FUNC["Import __TA_FUNCTION_NAMES__<br/>from _ta_lib"]
        IMPORT_STREAM["Import stream functions"]
        WRAP["Apply _wrapper to all functions"]
        REGISTER["Register in globals()"]
    end
    
    subgraph "Generated_Code"
        FUNC_PXI["_func.pxi<br/>Generated by generate_func.py"]
        STREAM_PXI["_stream.pxi<br/>Generated by generate_stream.py"]
    end
    
    subgraph "Static_Code"
        ABS_PXI["_abstract.pxi<br/>Function class implementation"]
        COMMON_PXI["_common.pxi<br/>Utilities and validation"]
    end
    
    subgraph "Compiled_Module"
        TA_LIB["_ta_lib module<br/>Compiled Cython extension"]
    end
    
    INIT --> IMPORT_FUNC
    IMPORT_FUNC --> IMPORT_STREAM
    IMPORT_STREAM --> WRAP
    WRAP --> REGISTER
    
    FUNC_PXI --> TA_LIB
    STREAM_PXI --> TA_LIB
    ABS_PXI --> TA_LIB
    COMMON_PXI --> TA_LIB
    
    TA_LIB --> IMPORT_FUNC
```

**Sources**: [talib/__init__.py:109-134]()

Key implementation points:

1. **Function Names**: The list of all ~200 function names is defined in `__TA_FUNCTION_NAMES__` in the compiled `_ta_lib` module [talib/__init__.py:115]()

2. **Wrapper Application**: The wrapper is applied to each function at module import time [talib/__init__.py:122-126]() and [talib/__init__.py:128-133]()

3. **Global Registration**: Wrapped functions are registered in the module's global namespace, making them available as `talib.SMA`, `stream.SMA`, etc. [talib/__init__.py:126, 133]()

4. **Function Groups**: Functions are organized into groups (Momentum, Overlap Studies, etc.) in the `__function_groups__` dictionary [talib/__init__.py:147-329]()

5. **Initialization**: The TA-Lib C library is initialized on module import with `_ta_initialize()` and shut down on process exit via `atexit.register(_ta_shutdown)` [talib/__init__.py:144-145]()

**Sources**: [talib/__init__.py:109-145]()

## Configuration and Global Settings

The TA-Lib library maintains global configuration that affects all three APIs:

| Function | Purpose | Module |
|----------|---------|--------|
| `set_unstable_period(func, period)` | Set unstable period for specific function | `talib` |
| `get_unstable_period(func)` | Get unstable period for specific function | `talib` |
| `set_compatibility(value)` | Set compatibility mode | `talib` |
| `get_compatibility()` | Get compatibility mode | `talib` |
| `MA_Type` | Enumeration of moving average types | `talib` |

These functions are imported from the compiled `_ta_lib` module and re-exported by [talib/__init__.py:109-116](). They affect the behavior of indicator calculations across all three APIs.

**Sources**: [talib/__init__.py:109-116](), [README.md:428-431]()

---

