<!-- source: DeepWiki mcp.deepwiki.com · repo pandas-dev/pandas · page 4 Time Series Support · fetched 2026-11-19 -->

# Time Series Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/source/reference/offset_frequency.rst](doc/source/reference/offset_frequency.rst)
- [doc/source/user_guide/timeseries.rst](doc/source/user_guide/timeseries.rst)
- [pandas/_libs/tslibs/offsets.pyi](pandas/_libs/tslibs/offsets.pyi)
- [pandas/_libs/tslibs/offsets.pyx](pandas/_libs/tslibs/offsets.pyx)
- [pandas/_libs/tslibs/period.pyi](pandas/_libs/tslibs/period.pyi)
- [pandas/_libs/tslibs/period.pyx](pandas/_libs/tslibs/period.pyx)
- [pandas/core/arrays/datetimelike.py](pandas/core/arrays/datetimelike.py)
- [pandas/core/arrays/datetimes.py](pandas/core/arrays/datetimes.py)
- [pandas/core/arrays/period.py](pandas/core/arrays/period.py)
- [pandas/core/arrays/timedeltas.py](pandas/core/arrays/timedeltas.py)
- [pandas/core/indexes/category.py](pandas/core/indexes/category.py)
- [pandas/core/indexes/datetimelike.py](pandas/core/indexes/datetimelike.py)
- [pandas/core/indexes/datetimes.py](pandas/core/indexes/datetimes.py)
- [pandas/core/indexes/interval.py](pandas/core/indexes/interval.py)
- [pandas/core/indexes/period.py](pandas/core/indexes/period.py)
- [pandas/core/indexes/timedeltas.py](pandas/core/indexes/timedeltas.py)
- [pandas/tests/arrays/test_period.py](pandas/tests/arrays/test_period.py)
- [pandas/tests/indexes/period/test_constructors.py](pandas/tests/indexes/period/test_constructors.py)
- [pandas/tests/indexes/period/test_period_range.py](pandas/tests/indexes/period/test_period_range.py)
- [pandas/tests/scalar/period/test_period.py](pandas/tests/scalar/period/test_period.py)
- [pandas/tests/tseries/frequencies/test_freq_code.py](pandas/tests/tseries/frequencies/test_freq_code.py)
- [pandas/tests/tseries/frequencies/test_inference.py](pandas/tests/tseries/frequencies/test_inference.py)
- [pandas/tests/tseries/offsets/test_offsets.py](pandas/tests/tseries/offsets/test_offsets.py)
- [pandas/tests/tslibs/test_period.py](pandas/tests/tslibs/test_period.py)
- [pandas/tests/tslibs/test_to_offset.py](pandas/tests/tslibs/test_to_offset.py)
- [pandas/tseries/frequencies.py](pandas/tseries/frequencies.py)
- [scripts/validate_rst_title_capitalization.py](scripts/validate_rst_title_capitalization.py)

</details>



## Purpose and Scope

This document describes pandas' comprehensive time series subsystem, which provides temporal data types, date arithmetic, frequency handling, and datetime parsing. The time series layer is one of pandas' core strengths, originally designed for financial and scientific analysis involving temporal data.

**Related Documentation:**
- For scalar types' detailed properties and methods, see [Timestamp, Timedelta, and Period Scalars](#4.1)
- For date arithmetic and frequency strings, see [DateOffset and Frequency System](#4.2)
- For array implementations and timezone management, see [Datetime-like Arrays](#4.3)
- For parsing and conversion utilities, see [DateTime Conversion and Parsing](#4.4)

---

## Architecture Overview

The time series subsystem is organized into three layers: scalar types for representing individual points/durations, array types for vectorized operations, and offset types for date arithmetic. All temporal types share a common resolution system supporting second, millisecond, microsecond, and nanosecond precision.

### Core Type Hierarchy

```mermaid
graph TD
    subgraph "Natural Language Space"
        DT_Concept["Date times"]
        TD_Concept["Time durations"]
        TS_Concept["Time spans"]
        NA_Concept["Missing Time"]
    end

    subgraph "Code Entity Space (Scalars)"
        Timestamp["Timestamp<br/>(datetime.datetime subclass)"]
        Timedelta["Timedelta<br/>(datetime.timedelta subclass)"]
        Period["Period<br/>(fixed frequency span)"]
        NaT["NaT<br/>(Not-a-Time sentinel)"]
    end
    
    subgraph "Code Entity Space (Arrays)"
        DatetimeArray["DatetimeArray<br/>(ExtensionArray[datetime64])"]
        TimedeltaArray["TimedeltaArray<br/>(ExtensionArray[timedelta64])"]
        PeriodArray["PeriodArray<br/>(ExtensionArray[int64 ordinals])"]
    end
    
    subgraph "Code Entity Space (Indices)"
        DatetimeIndex["DatetimeIndex"]
        TimedeltaIndex["TimedeltaIndex"]
        PeriodIndex["PeriodIndex"]
    end

    DT_Concept --> Timestamp
    TD_Concept --> Timedelta
    TS_Concept --> Period
    NA_Concept --> NaT
    
    Timestamp --> DatetimeArray
    Timedelta --> TimedeltaArray
    Period --> PeriodArray
    
    DatetimeArray --> DatetimeIndex
    TimedeltaArray --> TimedeltaIndex
    PeriodArray --> PeriodIndex
```

**Sources:** [pandas/core/arrays/datetimes.py:181-232](), [pandas/core/arrays/timedeltas.py:116-159](), [pandas/core/arrays/period.py:121-174](), [pandas/core/arrays/datetimelike.py:202-238](), [doc/source/user_guide/timeseries.rst:80-87]()

---

## Scalar Types

### Timestamp: Point in Time

`Timestamp` is a timezone-aware or timezone-naive datetime object, implemented as a subclass of `datetime.datetime`. It extends the standard library datetime with high-resolution support and pandas-specific functionality.

Key properties:
- **Internal Storage**: 64-bit integer representing time offset from Unix epoch (1970-01-01).
- **Resolution**: Supports `s`, `ms`, `us`, `ns` units.
- **Timezone Storage**: Optional `tzinfo` attribute for timezone-aware timestamps.

**Sources:** [pandas/core/arrays/datetimes.py:33-48](), [pandas/core/indexes/datetimes.py:16-27]()

### Timedelta: Duration

`Timedelta` represents a duration between two timestamps, implemented as a subclass of `datetime.timedelta` with extended resolution.

| Property | Description | Range |
|----------|-------------|-------|
| `days` | Whole number of days | -999999999 to 999999999 |
| `seconds` | Seconds component (0-86399) | 0 to 86399 |
| `microseconds` | Microseconds component | 0 to 999999 |
| `nanoseconds` | Nanoseconds component | 0 to 999 |

**Sources:** [pandas/core/arrays/timedeltas.py:22-41](), [pandas/core/arrays/timedeltas.py:178-187]()

### Period: Fixed-Frequency Time Span

`Period` represents a time span with a fixed frequency (e.g., "2024-Q1" for quarterly data). Unlike `Timestamp`, a `Period` covers an interval defined by its frequency.

The `ordinal` is an efficient integer representation that enables fast arithmetic and comparison operations.

**Sources:** [pandas/_libs/tslibs/period.pyx:127-134](), [pandas/core/arrays/period.py:157-164]()

### NaT: Not-a-Time

`NaT` (Not-a-Time) is the missing value representation for temporal types, analogous to `NaN` for floats. It is a singleton object that compares unequal to all timestamps/timedeltas/periods and returns `NaT` for most operations.

**Sources:** [pandas/core/arrays/datetimelike.py:36-37](), [pandas/core/arrays/datetimes.py:28-29]()

---

## Array Types

### DatetimeArray

`DatetimeArray` is the underlying storage for `DatetimeIndex` and datetime-valued `Series`. It stores `datetime64` values with optional timezone and frequency information.

**Timezone Handling:**
- Timezone-naive: `dtype` is `np.dtype('datetime64[ns]')` (or other supported units).
- Timezone-aware: `dtype` is `DatetimeTZDtype` with embedded timezone. [pandas/core/arrays/datetimes.py:122-140]()
- Localization: `tz_localize()` adds timezone, while `tz_convert()` changes the displayed timezone. [pandas/core/indexes/datetimes.py:228-229]()

**Sources:** [pandas/core/arrays/datetimes.py:181-232](), [pandas/core/arrays/datetimelike.py:202-218]()

### TimedeltaArray

`TimedeltaArray` stores `timedelta64` values representing durations. It inherits from `TimelikeOps` and provides accessors for days, seconds, and sub-second components.

**Sources:** [pandas/core/arrays/timedeltas.py:116-179]()

### PeriodArray

`PeriodArray` stores period data as integer ordinals with an associated frequency. Unlike `DatetimeArray`, it stores raw `int64` ordinals representing the span.

**Sources:** [pandas/core/arrays/period.py:121-174](), [pandas/core/arrays/period.py:247-248]()

---

## DateOffset and Frequency System

The `DateOffset` hierarchy provides date arithmetic with calendar-aware logic. Unlike simple timedelta arithmetic, offsets understand concepts like "business days" or "fiscal quarters."

### BaseOffset Hierarchy

```mermaid
graph TD
    subgraph "Natural Language Space"
        Fixed_Duration["Fixed Time Increment"]
        Calendar_Rule["Calendar Logic Rule"]
        Business_Rule["Business Calendar Rule"]
    end

    subgraph "Code Entity Space (offsets.pyx)"
        BaseOffset["BaseOffset<br/>(abstract base)"]
        Tick["Tick<br/>(fixed duration)"]
        MonthOffset["MonthOffset"]
        BusinessDay["BDay / BusinessDay"]
        CustomBusinessDay["CustomBusinessDay"]
    end
    
    subgraph "Concrete Implementations"
        Day["Day"]
        Hour["Hour"]
        MonthEnd["MonthEnd"]
        MonthBegin["MonthBegin"]
    end
    
    Fixed_Duration --> Tick
    Calendar_Rule --> MonthOffset
    Business_Rule --> BusinessDay
    
    BaseOffset --> Tick
    BaseOffset --> MonthOffset
    BaseOffset --> BusinessDay
    
    Tick --> Day
    Tick --> Hour
    MonthOffset --> MonthEnd
    MonthOffset --> MonthBegin
    BusinessDay --> CustomBusinessDay
```

**Sources:** [pandas/_libs/tslibs/offsets.pyx:128-134](), [pandas/_libs/tslibs/offsets.pyx:233-260](), [pandas/tests/tseries/offsets/test_offsets.py:41-61]()

### Business Day Calendar

`CustomBusinessDay` supports custom calendars with specified holidays and weekmasks. It uses `np.busdaycalendar` internally to manage holiday logic.

**Sources:** [pandas/_libs/tslibs/offsets.pyx:233-258]()

---

## DateTime Conversion and Parsing

The parsing subsystem converts strings, numbers, and datetime objects to pandas temporal types.

### Conversion Pipeline

- **to_datetime**: The primary entry point for converting list-likes or scalars to `DatetimeIndex` or `Timestamp`. [pandas/core/arrays/datetimes.py:221]()
- **to_timedelta**: Converts strings or numeric durations to `Timedelta` objects. [pandas/core/arrays/timedeltas.py:151]()
- **Resolution Support**: Default resolution is microsecond ("us"), though second ("s"), millisecond ("ms"), and nanosecond ("ns") are supported. [doc/source/user_guide/timeseries.rst:89-91]()

**Sources:** [pandas/core/arrays/datetimes.py:221-222](), [pandas/core/arrays/timedeltas.py:151-152](), [doc/source/user_guide/timeseries.rst:80-91]()

---

## Summary of Capabilities

| Concept | Scalar Class | Array Class | Primary Creation Method |
|---------|--------------|-------------|-------------------------|
| Date times | `Timestamp` | `DatetimeIndex` | `to_datetime` / `date_range` |
| Time deltas | `Timedelta` | `TimedeltaIndex` | `to_timedelta` / `timedelta_range` |
| Time spans | `Period` | `PeriodIndex` | `Period` / `period_range` |
| Date offsets | `DateOffset` | `None` | `DateOffset` |

**Sources:** [doc/source/user_guide/timeseries.rst:80-87]()

---

