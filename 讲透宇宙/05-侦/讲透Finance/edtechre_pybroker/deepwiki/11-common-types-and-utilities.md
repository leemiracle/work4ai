<!-- source: DeepWiki mcp.deepwiki.com · repo edtechre/pybroker · page 11 Common Types and Utilities · fetched 2026-11-12 -->

# Common Types and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pybroker/common.py](src/pybroker/common.py)
- [tests/test_common.py](tests/test_common.py)

</details>



## Purpose and Scope

The `pybroker.common` module serves as the foundational layer of PyBroker, defining core data structures, type-safe enumerations, and utility functions used throughout the entire codebase. These components provide the standardized building blocks for bar data representation, model and indicator identification, order configuration, time-series parsing, and financial quantization.

As a parent page, this document provides a high-level architectural overview of these foundational components. For in-depth technical details, implementation specifics, and extended usage examples, refer to the child pages:
- For core data structures like `BarData`, `IndicatorSymbol`, `ModelSymbol`, `TrainedModel`, and `FeeInfo`, see [Data Types](#11.1).
- For enumerations such as `DataCol`, `PriceType`, `StopType`, `OrderType`, `PositionIntent`, `FeeMode`, `PositionMode`, and `Day`, see [Enumerations](#11.2).
- For parsing, conversion, and validation helpers, see [Utility Functions](#11.3).

**Sources:** [src/pybroker/common.py:1-40](), [src/pybroker/__init__.py:23-31]()

---

## Architectural Overview

The common types and utilities module integrates across all major PyBroker subsystems, providing consistent typing and data wrappers for data ingestion, indicator calculation, machine learning model management, execution contexts, and portfolio tracking.

```mermaid
graph TB
    subgraph "Foundation Layer"
        Common["pybroker.common"]
    end
    
    subgraph "Core Data Structures"
        BarData["BarData"]
        IndSym["IndicatorSymbol"]
        ModSym["ModelSymbol"]
        TrainedModel["TrainedModel"]
        FeeInfo["FeeInfo"]
    end
    
    subgraph "Enumerations"
        DataCol["DataCol"]
        PriceType["PriceType"]
        StopType["StopType"]
        OrderType["OrderType"]
        FeeMode["FeeMode"]
        PosMode["PositionMode"]
    end
    
    subgraph "Utilities"
        DateTime["to_datetime()"]
        Timeframe["parse_timeframe()<br/>to_seconds()"]
        Quantize["quantize()"]
        Validation["verify_data_source_columns()"]
    end
    
    Common --> BarData
    Common --> IndSym
    Common --> ModSym
    Common --> TrainedModel
    Common --> FeeInfo
    Common --> DataCol
    Common --> PriceType
    Common --> StopType
    Common --> OrderType
    Common --> FeeMode
    Common --> PosMode
    Common --> DateTime
    Common --> Timeframe
    Common --> Quantize
    Common --> Validation
```

**Diagram: Architectural relationship of common types and utilities across PyBroker**

**Sources:** [src/pybroker/common.py:1-384]()

---

## 1. Data Types Overview

PyBroker defines several immutable named tuples and structured classes to encapsulate domain objects with strict type safety. These include:
- `BarData` [src/pybroker/common.py:190-230](): Encapsulates OHLCV arrays, VWAP, and custom user columns for efficient vector-based strategy evaluation.
- `IndicatorSymbol` [src/pybroker/common.py:81-90]() and `ModelSymbol` [src/pybroker/common.py:93-102](): Serve as unique composite keys for caching and scoping computed indicators and trained models per ticker symbol.
- `TrainedModel` [src/pybroker/common.py:105-134](): Bundles a trained machine learning model instance with its prediction function (`predict_fn`), feature input columns (`input_cols`), and lag metadata.
- `FeeInfo` [src/pybroker/common.py:160-174](): Passes trade execution details (symbol, shares, fill price, order type) to custom fee calculation functions.

For detailed attributes, instantiation patterns, and usage code snippets, see [Data Types](#11.1).

**Sources:** [src/pybroker/common.py:81-134]()

---

## 2. Enumerations Overview

Enumeration classes in `pybroker.common` ensure valid, self-documenting configuration values across strategies, execution contexts, and portfolio managers:
- **Data Columns & Days**: `DataCol` [src/pybroker/common.py:135-146]() defines standard OHLCV column names (`date`, `symbol`, `open`, `high`, `low`, `close`, `volume`, `vwap`), while `Day` [src/pybroker/common.py:148-158]() maps weekdays to integer indices (`MON = 0` through `SUN = 6`).
- **Pricing and Stops**: `PriceType` [src/pybroker/common.py:160-180]() specifies order fill reference prices (`OPEN`, `CLOSE`, `LOW`, `HIGH`, `MIDDLE`, `AVERAGE`), and `StopType` [src/pybroker/common.py:182-196]() categorizes stop exits (`BAR`, `LOSS`, `PROFIT`, `TRAILING`).
- **Orders and Intent**: `OrderType` [src/pybroker/common.py:198-216]() and `PositionIntent` [src/pybroker/common.py:218-228]() track order classifications and position opening/closing directions.
- **Fees and Positions**: `FeeMode` [src/pybroker/common.py:145-158]() and `PositionMode` [src/pybroker/common.py:176-188]() configure brokerage fee structures (`ORDER_PERCENT`, `PER_ORDER`, `PER_SHARE`) and permitted position directions (`DEFAULT`, `LONG_ONLY`, `SHORT_ONLY`).

For complete mapping tables and configuration contexts, see [Enumerations](#11.2).

**Sources:** [src/pybroker/common.py:135-228]()

---

## 3. Utility Functions Overview

PyBroker provides a robust suite of utility helpers supporting data ingestion, time-series analysis, and numerical safety:
- **Time and Date Conversion**: `to_datetime()` [src/pybroker/common.py:232-246]() normalizes string, `datetime`, `np.datetime64`, and `pd.Timestamp` values into standard Python `datetime` objects.
- **Timeframe Parsing**: `parse_timeframe()` [src/pybroker/common.py:258-291]() and `to_seconds()` [src/pybroker/common.py:293-320]() convert human-readable timeframe strings (e.g., `"1h 30m"`) into structured unit tuples and total seconds.
- **Financial Quantization**: `quantize()` [src/pybroker/common.py:322-336]() rounds DataFrame monetary columns to cent precision using Python `Decimal` logic (`_CENTS`) [src/pybroker/common.py:78](), preventing floating-point drift.
- **Data Validation**: `verify_data_source_columns()` [src/pybroker/common.py:338-356]() and `verify_date_range()` [src/pybroker/common.py:358-365]() validate dataframes and temporal bounds prior to backtesting.

For function signatures, error handling, and test examples, see [Utility Functions](#11.3).

**Sources:** [src/pybroker/common.py:230-384]()

---

