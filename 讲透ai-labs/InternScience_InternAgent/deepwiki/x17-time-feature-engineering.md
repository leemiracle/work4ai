<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/InternAgent · extra page Time Feature Engineering · fetched 2026-11-19 -->

# Time Feature Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/AutoTSF/utils/timefeatures.py](tasks/AutoTSF/utils/timefeatures.py)

</details>



## Purpose and Scope

This page documents the time feature engineering utilities in AutoTSF, which convert datetime indices into normalized temporal features. These features encode cyclical patterns (hour of day, day of week, etc.) that help the forecasting model capture seasonal behaviors. The implementation is located in [tasks/AutoTSF/utils/timefeatures.py]().

For information about how these features are integrated into the data loading pipeline, see [Data Preprocessing](#5.3.3). For details on the model that consumes these features, see [Model Architecture](#5.2).

**Sources:** [tasks/AutoTSF/utils/timefeatures.py:1-135]()

---

## Overview

Time feature engineering in AutoTSF transforms pandas DatetimeIndex objects into normalized numerical features that represent temporal patterns. The system automatically selects appropriate features based on the data's frequency (hourly, daily, etc.) and normalizes all values to the range [-0.5, 0.5] to maintain consistent scaling.

The module provides:
- Eight time feature extractors for different temporal granularities
- Automatic feature selection based on frequency strings
- Normalized encoding to prevent scale imbalance

**Sources:** [tasks/AutoTSF/utils/timefeatures.py:76-135]()

---

## Class Architecture

The time feature system follows an object-oriented design with a base class and specialized implementations for each temporal granularity.

```mermaid
classDiagram
    class TimeFeature {
        <<abstract>>
        +__init__()
        +__call__(index: DatetimeIndex) ndarray
        +__repr__() str
    }
    
    class SecondOfMinute {
        +__call__(index: DatetimeIndex) ndarray
    }
    
    class MinuteOfHour {
        +__call__(index: DatetimeIndex) ndarray
    }
    
    class HourOfDay {
        +__call__(index: DatetimeIndex) ndarray
    }
    
    class DayOfWeek {
        +__call__(index: DatetimeIndex) ndarray
    }
    
    class DayOfMonth {
        +__call__(index: DatetimeIndex) ndarray
    }
    
    class DayOfYear {
        +__call__(index: DatetimeIndex) ndarray
    }
    
    class MonthOfYear {
        +__call__(index: DatetimeIndex) ndarray
    }
    
    class WeekOfYear {
        +__call__(index: DatetimeIndex) ndarray
    }
    
    TimeFeature <|-- SecondOfMinute
    TimeFeature <|-- MinuteOfHour
    TimeFeature <|-- HourOfDay
    TimeFeature <|-- DayOfWeek
    TimeFeature <|-- DayOfMonth
    TimeFeature <|-- DayOfYear
    TimeFeature <|-- MonthOfYear
    TimeFeature <|-- WeekOfYear
```

**Diagram: TimeFeature Class Hierarchy**

**Sources:** [tasks/AutoTSF/utils/timefeatures.py:9-74]()

---

## TimeFeature Base Class

The `TimeFeature` class serves as an abstract base for all temporal feature extractors. It defines the interface that all subclasses must implement.

### Interface

| Method | Parameters | Returns | Purpose |
|--------|-----------|---------|---------|
| `__call__` | `index: pd.DatetimeIndex` | `np.ndarray` | Extract feature values from datetime index |
| `__repr__` | None | `str` | Return string representation of feature class |

The base class is callable, allowing instances to be used as functions. Subclasses override `__call__` to implement specific temporal extraction logic.

**Sources:** [tasks/AutoTSF/utils/timefeatures.py:9-17]()

---

## Time Feature Implementations

Each `TimeFeature` subclass extracts a specific temporal component and normalizes it to the range [-0.5, 0.5]. This normalization ensures all features have comparable magnitudes regardless of their natural scale.

### Feature Reference Table

| Class | Temporal Component | Normalization Formula | Value Range |
|-------|-------------------|----------------------|-------------|
| `SecondOfMinute` | Second within minute (0-59) | `second / 59.0 - 0.5` | [-0.5, 0.5] |
| `MinuteOfHour` | Minute within hour (0-59) | `minute / 59.0 - 0.5` | [-0.5, 0.5] |
| `HourOfDay` | Hour within day (0-23) | `hour / 23.0 - 0.5` | [-0.5, 0.5] |
| `DayOfWeek` | Day within week (0-6) | `dayofweek / 6.0 - 0.5` | [-0.5, 0.5] |
| `DayOfMonth` | Day within month (1-31) | `(day - 1) / 30.0 - 0.5` | [-0.5, 0.5] |
| `DayOfYear` | Day within year (1-365) | `(dayofyear - 1) / 365.0 - 0.5` | [-0.5, 0.5] |
| `MonthOfYear` | Month within year (1-12) | `(month - 1) / 11.0 - 0.5` | [-0.5, 0.5] |
| `WeekOfYear` | ISO week within year (1-53) | `(week - 1) / 52.0 - 0.5` | [-0.5, 0.5] |

### Example: HourOfDay

```python
class HourOfDay(TimeFeature):
    """Hour of day encoded as value between [-0.5, 0.5]"""
    
    def __call__(self, index: pd.DatetimeIndex) -> np.ndarray:
        return index.hour / 23.0 - 0.5
```

For a timestamp at 12:00 (noon), this produces: `12 / 23.0 - 0.5 ≈ 0.022`, a value near zero representing mid-day. Midnight (hour 0) produces `-0.5`, and 11 PM (hour 23) produces `0.5`.

**Sources:** [tasks/AutoTSF/utils/timefeatures.py:20-74]()

---

## Frequency-Based Feature Selection

The `time_features_from_frequency_str` function automatically selects appropriate time features based on the data's frequency. Higher-frequency data (e.g., secondly) receives more granular features than lower-frequency data (e.g., yearly).

```mermaid
graph TB
    Input["freq_str<br/>(e.g., 'H', '5min', '1D')"]
    ToOffset["to_offset(freq_str)<br/>Convert to pandas offset"]
    
    Input --> ToOffset
    
    ToOffset --> YearEnd{"offsets.YearEnd?"}
    ToOffset --> QuarterEnd{"offsets.QuarterEnd?"}
    ToOffset --> MonthEnd{"offsets.MonthEnd?"}
    ToOffset --> Week{"offsets.Week?"}
    ToOffset --> Day{"offsets.Day?"}
    ToOffset --> Hour{"offsets.Hour?"}
    ToOffset --> Minute{"offsets.Minute?"}
    ToOffset --> Second{"offsets.Second?"}
    
    YearEnd -->|Yes| F0["[ ]<br/>(empty list)"]
    QuarterEnd -->|Yes| F1["[MonthOfYear]"]
    MonthEnd -->|Yes| F2["[MonthOfYear]"]
    Week -->|Yes| F3["[DayOfMonth,<br/>WeekOfYear]"]
    Day -->|Yes| F4["[DayOfWeek,<br/>DayOfMonth,<br/>DayOfYear]"]
    Hour -->|Yes| F5["[HourOfDay,<br/>DayOfWeek,<br/>DayOfMonth,<br/>DayOfYear]"]
    Minute -->|Yes| F6["[MinuteOfHour,<br/>HourOfDay,<br/>DayOfWeek,<br/>DayOfMonth,<br/>DayOfYear]"]
    Second -->|Yes| F7["[SecondOfMinute,<br/>MinuteOfHour,<br/>HourOfDay,<br/>DayOfWeek,<br/>DayOfMonth,<br/>DayOfYear]"]
    
    YearEnd -->|No| QuarterEnd
    QuarterEnd -->|No| MonthEnd
    MonthEnd -->|No| Week
    Week -->|No| Day
    Day -->|No| Hour
    Hour -->|No| Minute
    Minute -->|No| Second
    Second -->|No| Error["RuntimeError:<br/>Unsupported frequency"]
    
    F0 --> Return["List[TimeFeature]"]
    F1 --> Return
    F2 --> Return
    F3 --> Return
    F4 --> Return
    F5 --> Return
    F6 --> Return
    F7 --> Return
```

**Diagram: Frequency-Based Feature Selection Logic**

### Feature Selection Mapping

The selection follows a hierarchical principle: finer-grained frequencies inherit all features from coarser frequencies plus additional granular features.

| Frequency | Offset Type | Selected Features | Count |
|-----------|-------------|------------------|-------|
| Yearly (Y, A) | `offsets.YearEnd` | None | 0 |
| Quarterly (Q) | `offsets.QuarterEnd` | MonthOfYear | 1 |
| Monthly (M) | `offsets.MonthEnd` | MonthOfYear | 1 |
| Weekly (W) | `offsets.Week` | DayOfMonth, WeekOfYear | 2 |
| Daily (D) | `offsets.Day` | DayOfWeek, DayOfMonth, DayOfYear | 3 |
| Business Day (B) | `offsets.BusinessDay` | DayOfWeek, DayOfMonth, DayOfYear | 3 |
| Hourly (H) | `offsets.Hour` | HourOfDay, DayOfWeek, DayOfMonth, DayOfYear | 4 |
| Minutely (T, min) | `offsets.Minute` | MinuteOfHour, HourOfDay, DayOfWeek, DayOfMonth, DayOfYear | 5 |
| Secondly (S) | `offsets.Second` | SecondOfMinute, MinuteOfHour, HourOfDay, DayOfWeek, DayOfMonth, DayOfYear | 6 |

**Sources:** [tasks/AutoTSF/utils/timefeatures.py:76-130]()

---

## Feature Generation Pipeline

The `time_features` function orchestrates the complete feature generation process, converting datetime indices into a feature matrix.

```mermaid
graph LR
    subgraph "Input"
        Dates["dates<br/>(pd.DatetimeIndex)"]
        Freq["freq='h'<br/>(frequency string)"]
    end
    
    subgraph "time_features_from_frequency_str"
        ParseFreq["Parse frequency<br/>to_offset(freq)"]
        SelectFeatures["Select feature classes<br/>based on offset type"]
        Instantiate["Instantiate feature<br/>objects [cls() for cls in ...]"]
    end
    
    subgraph "Feature Extraction"
        ApplyFeatures["Apply each feature<br/>feat(dates)"]
        VStack["Vertical stack<br/>np.vstack([...])"]
    end
    
    subgraph "Output"
        FeatureMatrix["Feature Matrix<br/>(num_features, num_timestamps)<br/>dtype: np.ndarray"]
    end
    
    Freq --> ParseFreq
    ParseFreq --> SelectFeatures
    SelectFeatures --> Instantiate
    
    Instantiate --> ApplyFeatures
    Dates --> ApplyFeatures
    ApplyFeatures --> VStack
    
    VStack --> FeatureMatrix
```

**Diagram: Time Feature Generation Data Flow**

### Function Signature

```python
def time_features(dates, freq='h'):
    """
    Generate time features from dates at specified frequency.
    
    Parameters:
        dates: pd.DatetimeIndex - Datetime index to extract features from
        freq: str - Frequency string (default 'h' for hourly)
    
    Returns:
        np.ndarray - Feature matrix with shape (num_features, num_timestamps)
    """
    return np.vstack([feat(dates) for feat in time_features_from_frequency_str(freq)])
```

### Output Shape

For hourly data with 100 timestamps:
- Input: `pd.DatetimeIndex` with 100 entries
- Frequency: `'h'` (hourly)
- Selected features: 4 (HourOfDay, DayOfWeek, DayOfMonth, DayOfYear)
- Output shape: `(4, 100)`

**Sources:** [tasks/AutoTSF/utils/timefeatures.py:133-134]()

---

## Integration with Data Pipeline

Time features are generated during dataset initialization in the AutoTSF data loading pipeline. The `Dataset_ETT_hour`, `Dataset_ETT_minute`, and other dataset classes call `time_features` to augment the temporal context.

```mermaid
graph TB
    subgraph "Dataset Class (e.g., Dataset_ETT_hour)"
        Init["__init__()<br/>Read CSV with date column"]
        SetTimeFeatures["Set self.freq<br/>(from 'h' or 't' flag)"]
    end
    
    subgraph "Data Loading (__getitem__)"
        GetDateRange["Extract date range<br/>df_stamp[s_begin:s_end]"]
        CallTimeFeatures["time_features()<br/>Generate feature matrix"]
        Transpose["Transpose to<br/>(num_timestamps, num_features)"]
        ConcatWithData["Concatenate with<br/>time series values"]
    end
    
    subgraph "timefeatures.py"
        TimeFeaturesFn["time_features(dates, freq)"]
        GetFeatureClasses["time_features_from_frequency_str(freq)"]
        ApplyAll["Apply all features<br/>and stack"]
    end
    
    Init --> SetTimeFeatures
    SetTimeFeatures --> GetDateRange
    GetDateRange --> CallTimeFeatures
    
    CallTimeFeatures --> TimeFeaturesFn
    TimeFeaturesFn --> GetFeatureClasses
    GetFeatureClasses --> ApplyAll
    ApplyAll --> TimeFeaturesFn
    
    TimeFeaturesFn --> Transpose
    Transpose --> ConcatWithData
    
    ConcatWithData --> Output["Return tensor with<br/>temporal features"]
```

**Diagram: Time Feature Integration in Data Loading**

The generated features are typically transposed and concatenated with the time series data, providing the model with both historical values and temporal context.

**Sources:** [tasks/AutoTSF/utils/timefeatures.py:133-134]()

---

## Encoding Rationale

The normalization scheme (`value / max_value - 0.5`) centers all features at zero with symmetric bounds. This design choice has several benefits:

### Normalization Benefits

| Benefit | Explanation |
|---------|-------------|
| **Zero-centered** | Values range from -0.5 to 0.5, preventing bias toward positive values |
| **Consistent scale** | All features have the same magnitude regardless of their natural range |
| **Stable gradients** | Prevents gradient dominance by features with larger natural ranges |
| **Cyclical representation** | Values near -0.5 and 0.5 represent extremes of the cycle |

### Example Comparison

For 3 PM on a Tuesday in March:

```
HourOfDay:    15 / 23.0 - 0.5 = 0.152
DayOfWeek:    1 / 6.0 - 0.5 = -0.333
MonthOfYear:  (3-1) / 11.0 - 0.5 = -0.318
```

All values are in the same [-0.5, 0.5] range, preventing any single feature from dominating the model's attention mechanism or linear layers.

**Sources:** [tasks/AutoTSF/utils/timefeatures.py:20-74]()

---

## Error Handling

When an unsupported frequency string is provided, the function raises a `RuntimeError` with a detailed message listing all supported frequencies.

### Supported Frequency Strings

| Frequency | Pandas Alias | Example |
|-----------|--------------|---------|
| Yearly | Y, A | "1Y", "2A" |
| Quarterly | Q | "1Q" |
| Monthly | M | "1M", "3M" |
| Weekly | W | "1W", "2W" |
| Daily | D | "1D", "7D" |
| Business Day | B | "1B" |
| Hourly | H | "1H", "12H" |
| Minutely | T, min | "1T", "15min" |
| Secondly | S | "1S", "30S" |

### Error Message Format

```
Unsupported frequency {freq_str}
The following frequencies are supported:
    Y   - yearly
        alias: A
    M   - monthly
    W   - weekly
    D   - daily
    B   - business days
    H   - hourly
    T   - minutely
        alias: min
    S   - secondly
```

**Sources:** [tasks/AutoTSF/utils/timefeatures.py:116-130]()

---

## Usage Example

In the AutoTSF data pipeline, time features are typically generated as follows:

```python
# In Dataset_ETT_hour or similar classes
import pandas as pd
from utils.timefeatures import time_features

# Read data with datetime index
df = pd.read_csv('ETTh1.csv')
df['date'] = pd.to_datetime(df['date'])

# Extract date range for current sample
date_range = df['date'][s_begin:s_end]

# Generate time features for hourly data
time_feat = time_features(pd.to_datetime(date_range.values), freq='h')

# Transpose to match expected shape: (num_timestamps, num_features)
time_feat = time_feat.transpose(1, 0)

# Result: array with shape (seq_len, 4) containing normalized temporal features
```

For ETTh1 data (hourly electricity transformer temperature), this produces 4 features per timestamp: hour of day, day of week, day of month, and day of year.

**Sources:** [tasks/AutoTSF/utils/timefeatures.py:133-134]()

---

