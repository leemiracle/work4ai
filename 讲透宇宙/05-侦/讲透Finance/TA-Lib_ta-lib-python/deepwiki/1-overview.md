<!-- source: DeepWiki mcp.deepwiki.com · repo TA-Lib/ta-lib-python · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [talib/__init__.py](talib/__init__.py)

</details>



This document provides a high-level introduction to the ta-lib-python repository, explaining its purpose as a Python wrapper for the TA-Lib C library, its core capabilities, and the three main API interfaces it provides. For detailed architectural information, see [Architecture](#2). For specific API usage patterns, see [APIs](#3). For installation procedures, see [Installation](#1.1).

## What is ta-lib-python

ta-lib-python is a Python wrapper for the [TA-Lib C library](http://ta-lib.org) built using Cython instead of SWIG. TA-Lib (Technical Analysis Library) is widely used by trading software developers for performing technical analysis of financial market data, providing 150+ indicators including ADX, MACD, RSI, Stochastic, Bollinger Bands, and candlestick pattern recognition.

The wrapper provides significantly improved performance over the original SWIG-based Python bindings, delivering results 2-4 times faster through efficient Cython compilation and NumPy array operations. The core extension module `_ta_lib` exposes all TA-Lib functions through three distinct API paradigms: direct function calls (Function API), object-oriented wrappers (Abstract API), and real-time streaming (Streaming API).

Sources: [README.md:11-27](), [talib/__init__.py:109-134]()

## Indicator Categories and Functions

ta-lib-python provides 150+ technical analysis indicators organized into 10 categories, accessible through the `get_function_groups()` function defined at [talib/__init__.py:337-342]():

| Category | Example Functions | Count | Group Key |
|----------|-------------------|-------|-----------|
| Overlap Studies | `SMA`, `EMA`, `BBANDS`, `SAR`, `KAMA` | 17 | `'Overlap Studies'` |
| Momentum Indicators | `RSI`, `MACD`, `STOCH`, `ADX`, `AROON` | 30 | `'Momentum Indicators'` |
| Volume Indicators | `OBV`, `AD`, `ADOSC` | 3 | `'Volume Indicators'` |
| Volatility Indicators | `ATR`, `NATR`, `TRANGE` | 3 | `'Volatility Indicators'` |
| Price Transform | `AVGPRICE`, `MEDPRICE`, `TYPPRICE`, `WCLPRICE` | 4 | `'Price Transform'` |
| Pattern Recognition | `CDLDOJI`, `CDLHAMMER`, `CDLENGULFING` | 61 | `'Pattern Recognition'` |
| Cycle Indicators | `HT_DCPERIOD`, `HT_DCPHASE`, `HT_SINE` | 5 | `'Cycle Indicators'` |
| Statistic Functions | `CORREL`, `BETA`, `LINEARREG`, `STDDEV` | 9 | `'Statistic Functions'` |
| Math Operators | `ADD`, `SUB`, `MULT`, `MIN`, `MAX` | 11 | `'Math Operators'` |
| Math Transform | `SIN`, `COS`, `LOG10`, `SQRT`, `ASIN` | 15 | `'Math Transform'` |

The `__function_groups__` dictionary at [talib/__init__.py:147-326]() maps category names to lists of function names. Users can retrieve this information via:
- `talib.get_functions()` - Returns flat list of all function names
- `talib.get_function_groups()` - Returns dict with category groupings

**Function Naming Convention:**
- Candlestick patterns: Prefixed with `CDL` (e.g., `CDLDOJI`, `CDLHAMMER`)
- Hilbert Transform: Prefixed with `HT_` (e.g., `HT_DCPERIOD`, `HT_TRENDLINE`)
- Moving averages: Type specified via `MA_Type` enum (lines 110, 428)

Sources: [talib/__init__.py:147-342](), [README.md:570-750]()

## Three API Interfaces

ta-lib-python provides three distinct API interfaces to accommodate different use cases:

### System Architecture Overview

```mermaid
graph TB
    subgraph "User Layer"
        UserApp["User Application"]
    end
    
    subgraph "Python API Layer"
        FuncAPI["Function API<br/>talib.SMA<br/>talib.MACD"]
        AbstractAPI["Abstract API<br/>talib.abstract.Function<br/>talib.abstract.SMA"]
        StreamAPI["Streaming API<br/>talib.stream.SMA<br/>stream_SMA"]
    end
    
    subgraph "Compatibility Layer - talib/__init__.py"
        WrapperDec["_wrapper decorator<br/>lines 40-104"]
        TypeDetect["isinstance checks<br/>_pd_Series, _pl_Series"]
        Convert["to_numpy().astype(float)<br/>Index preservation"]
    end
    
    subgraph "Cython Extension Layer"
        TalibInit["talib/__init__.py<br/>__TA_FUNCTION_NAMES__<br/>_ta_initialize/_ta_shutdown"]
        TalibPyx["talib/_ta_lib.pyx<br/>Main Cython module"]
        FuncPxi["talib/_func.pxi<br/>Batch functions<br/>Generated code"]
        AbstractPxi["talib/_abstract.pxi<br/>Function class<br/>Metadata"]
        StreamPxi["talib/_stream.pxi<br/>stream_* functions<br/>Generated code"]
        CommonPxi["talib/_common.pxi<br/>check_array<br/>check_length"]
    end
    
    subgraph "Native Library"
        TalibC["TA-Lib C Library<br/>libta-lib / libta_lib<br/>TA_* functions"]
    end
    
    UserApp --> FuncAPI
    UserApp --> AbstractAPI
    UserApp --> StreamAPI
    
    FuncAPI --> WrapperDec
    AbstractAPI --> WrapperDec
    StreamAPI --> WrapperDec
    
    WrapperDec --> TypeDetect
    TypeDetect --> Convert
    Convert --> TalibInit
    
    TalibInit --> TalibPyx
    TalibPyx --> FuncPxi
    TalibPyx --> AbstractPxi
    TalibPyx --> StreamPxi
    TalibPyx --> CommonPxi
    
    FuncPxi --> TalibC
    AbstractPxi --> TalibC
    StreamPxi --> TalibC
    CommonPxi --> TalibC
```

Sources: [talib/__init__.py:40-106](), [talib/__init__.py:109-134](), [setup.py:95-103]()

### Module Structure and Imports

```mermaid
graph TB
    subgraph "Package Root - talib/"
        InitPy["__init__.py<br/>Lines 1-345"]
        FuncModule["func module<br/>Imported from _ta_lib"]
        StreamModule["stream module<br/>stream_* functions"]
        AbstractModule["abstract module<br/>Function class"]
    end
    
    subgraph "Core Extension - talib/_ta_lib"
        TalibPyx["_ta_lib.pyx<br/>Main Cython file"]
        FuncPxi["_func.pxi<br/>~150 function wrappers<br/>SMA, MACD, RSI, etc"]
        StreamPxi["_stream.pxi<br/>stream_SMA, stream_MACD, etc"]
        AbstractPxi["_abstract.pxi<br/>Function class<br/>info/parameters/lookback"]
        CommonPxi["_common.pxi<br/>check_array<br/>check_length<br/>check_begidx"]
    end
    
    subgraph "Exports from _ta_lib"
        FuncNames["__TA_FUNCTION_NAMES__<br/>List of ~150 function names"]
        MAType["MA_Type enum<br/>SMA, EMA, DEMA, etc"]
        TaFuncs["_ta_initialize<br/>_ta_shutdown<br/>set_unstable_period<br/>get_unstable_period"]
        Version["__ta_version__"]
    end
    
    InitPy --> FuncModule
    InitPy --> StreamModule
    InitPy --> AbstractModule
    
    FuncModule --> TalibPyx
    StreamModule --> TalibPyx
    AbstractModule --> TalibPyx
    
    TalibPyx --> FuncPxi
    TalibPyx --> StreamPxi
    TalibPyx --> AbstractPxi
    TalibPyx --> CommonPxi
    
    TalibPyx --> FuncNames
    TalibPyx --> MAType
    TalibPyx --> TaFuncs
    TalibPyx --> Version
```

Sources: [talib/__init__.py:109-134](), [README.md:397-548]()

## Data Format Support

The library provides comprehensive support for multiple data formats through the `_wrapper` decorator defined in [talib/__init__.py:40-106]():

### Data Flow Through `_wrapper`

```mermaid
graph TB
    subgraph "Input Detection"
        Input["User input<br/>args, kwds"]
        CheckPL["isinstance(arg, _pl_Series)"]
        CheckPD["isinstance(arg, _pd_Series)"]
        CheckMix["Check for mixed types"]
    end
    
    subgraph "Conversion to NumPy"
        PLConvert["pl_Series.to_numpy()<br/>.astype(float)"]
        PDConvert["pd_Series.to_numpy()<br/>.astype(float)"]
        PDIndex["Extract pd.Series.index"]
        NPPass["Pass through numpy arrays"]
    end
    
    subgraph "TA-Lib Calculation"
        FuncCall["func(*_args, **_kwds)<br/>Returns numpy arrays"]
    end
    
    subgraph "Result Reconstruction"
        StreamCheck["Check is_streaming_fn_result<br/>hasattr(result, '__len__')"]
        PLResult["_pl_Series(arr)<br/>Rebuild polars"]
        PDResult["_pd_Series(arr, index=index)<br/>Rebuild pandas"]
        NPResult["Return numpy array"]
    end
    
    Input --> CheckPL
    Input --> CheckPD
    CheckPL --> CheckMix
    CheckPD --> CheckMix
    
    CheckMix -->|polars| PLConvert
    CheckMix -->|pandas| PDConvert
    CheckMix -->|numpy| NPPass
    
    PDConvert --> PDIndex
    PLConvert --> FuncCall
    PDConvert --> FuncCall
    NPPass --> FuncCall
    
    FuncCall --> StreamCheck
    
    StreamCheck -->|streaming| NPResult
    StreamCheck -->|batch polars| PLResult
    StreamCheck -->|batch pandas| PDResult
    StreamCheck -->|batch numpy| NPResult
```

**Supported Data Types:**
- **NumPy `ndarray`**: Primary internal format, passed directly to C library
- **Pandas `Series`/`DataFrame`**: Converted to NumPy with index preservation via `to_numpy().astype(float)`
- **Polars `Series`/`DataFrame`**: Converted to NumPy via `to_numpy().astype(float)`
- **Mixed format protection**: Raises `Exception("Cannot mix polars and pandas")` at line 57

Sources: [talib/__init__.py:38-106](), [README.md:407-408](), [README.md:473-476]()

## Version History and Branches

ta-lib-python maintains three feature branches to support different combinations of TA-Lib C library and NumPy versions:

| Branch | TA-Lib C Version | NumPy Version | Library Name | Latest Release |
|--------|-----------------|---------------|--------------|----------------|
| 0.4.x | TA-Lib 0.4.x | NumPy 1.x | `ta_lib` (setup.py old default) | 0.4.38 |
| 0.5.x | TA-Lib 0.4.x | NumPy 2.x | `ta_lib` | 0.5.5 |
| 0.6.x | TA-Lib 0.6.x | NumPy 2.x | `ta-lib` (renamed in 0.6.1) | 0.6.8 |

The current library name is configured in [setup.py:14]() as `lib_talib_name = 'ta-lib'` for Unix-like systems and `lib_talib_name = 'ta-lib-static'` for Windows ([setup.py:39]()). This branching strategy addresses the upstream TA-Lib C library's transition from version 0.4.x to 0.6.x, which changed the library name from `-lta_lib` to `-lta-lib`.

**Key Version Milestones:**
- **v0.4.x series**: Original compatibility with NumPy 1.x and TA-Lib 0.4.x
- **v0.5.0**: NumPy 2.0 upgrade while maintaining TA-Lib 0.4.x compatibility
- **v0.6.0**: Support for TA-Lib 0.6.1+ with new library name
- **v0.6.5**: Introduction of binary wheels for Windows, macOS, and Linux
- **v0.6.8**: Python 3.14 support, Cython 3.1.5 upgrade (current)

Sources: [README.md:33-42](), [setup.py:14-39](), [CHANGELOG:1-9](), [talib/__init__.py:135]()

## Build and Distribution System

### Build Configuration

The project uses [setup.py:1-108]() with a custom `NumpyBuildExt` class that extends `build_ext` to add NumPy's include directory to extensions. The main extension is defined as:

```python
Extension(
    'talib._ta_lib',
    ['talib/_ta_lib.pyx' if has_cython else 'talib/_ta_lib.c'],
    include_dirs=include_dirs,
    library_dirs=library_dirs,
    libraries=[lib_talib_name],
    runtime_library_dirs=[] if sys.platform == 'win32' else library_dirs
)
```

**Platform-Specific Configuration:**
- **Unix-like systems** ([setup.py:16-35]()): Searches `/usr/include`, `/usr/local/include`, `/opt/homebrew/include`, etc.
- **Windows** ([setup.py:37-49]()): Searches `c:\ta-lib\c\include`, `c:\Program Files\TA-Lib\include`
- **Environment overrides**: `TA_INCLUDE_PATH` and `TA_LIBRARY_PATH` can override default search paths ([setup.py:51-55]())

### Binary Wheel Distribution

Starting with version 0.6.5, pre-built binary wheels are available for:

| Platform | Architectures | Python Versions |
|----------|---------------|-----------------|
| Linux | x86_64, arm64 (manylinux/musllinux) | 3.9 - 3.13 |
| macOS | x86_64 (Intel), arm64 (Apple Silicon) | 3.9 - 3.13 |
| Windows | AMD64, x86, ARM64 | 3.9 - 3.13 |

The CI/CD pipeline defined in [.github/workflows/tests.yml:1-50]() runs tests across Python 3.9-3.14, including pre-releases. The `wheels.yml` workflow (referenced in README) builds binary wheels for all supported platforms.

Sources: [setup.py:1-108](), [.github/workflows/tests.yml:10-22](), [README.md:143-173]()

## Initialization and Lifecycle

The library handles TA-Lib C library lifecycle automatically:

- **Initialization**: `_ta_initialize()` called on module import
- **Shutdown**: `_ta_shutdown()` registered with `atexit` for cleanup
- **Function registration**: All TA-Lib functions wrapped and exposed via `__TA_FUNCTION_NAMES__`

This ensures proper resource management and eliminates the need for manual initialization in user code.

Sources: [talib/__init__.py:144-145](), [talib/__init__.py:109-116]()

---

