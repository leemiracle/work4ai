<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/InternAgent · extra page Data Preprocessing · fetched 2026-11-19 -->

# Data Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/AutoTSF/data_provider/data_loader.py](tasks/AutoTSF/data_provider/data_loader.py)
- [tasks/AutoTSF/utils/timefeatures.py](tasks/AutoTSF/utils/timefeatures.py)
- [tasks/AutoTSF/utils/tools.py](tasks/AutoTSF/utils/tools.py)

</details>



This page documents the data preprocessing mechanisms in AutoTSF, including scaling, time feature extraction, and data splitting strategies. Preprocessing transforms raw CSV time series data into normalized tensors suitable for model training and evaluation.

For information about dataset selection and routing, see [Data Factory](#5.3.1). For details on the dataset class implementations that apply these preprocessing steps, see [Dataset Implementations](#5.3.2).

## Overview

Data preprocessing in AutoTSF consists of three main operations applied during dataset initialization:

1. **Scaling**: Normalization of time series values to zero mean and unit variance
2. **Time Feature Extraction**: Generation of temporal features (hour, day, week, etc.)
3. **Data Splitting**: Division of data into train/validation/test sets with appropriate boundaries

All preprocessing occurs in the `__read_data__()` method of each dataset class and is applied consistently across all dataset types.

**Sources:** [tasks/AutoTSF/data_provider/data_loader.py:43-81](), [tasks/AutoTSF/data_provider/data_loader.py:131-170](), [tasks/AutoTSF/data_provider/data_loader.py:222-274]()

## Preprocessing Pipeline

```mermaid
graph TB
    RawCSV["Raw CSV File<br/>(date + features)"]
    
    RawCSV --> FeatureSelect["Feature Selection<br/>features='S'/'M'/'MS'"]
    
    FeatureSelect --> SplitCalc["Border Calculation<br/>border1s, border2s"]
    
    SplitCalc --> Scaling["StandardScaler<br/>Fit on train, transform all"]
    
    RawCSV --> TimeExtract["Time Feature Extraction<br/>timeenc=0 or 1"]
    
    Scaling --> DataX["self.data_x<br/>(scaled values)"]
    Scaling --> DataY["self.data_y<br/>(scaled values)"]
    TimeExtract --> DataStamp["self.data_stamp<br/>(temporal features)"]
    
    DataX --> GetItem["__getitem__(index)<br/>Sliding window extraction"]
    DataY --> GetItem
    DataStamp --> GetItem
    
    GetItem --> Output["(seq_x, seq_y,<br/>seq_x_mark, seq_y_mark)"]
    
    Scaling --> InverseTrans["inverse_transform()<br/>Scale back to original"]
    
    style Scaling fill:#f9f9f9
    style TimeExtract fill:#f9f9f9
    style InverseTrans fill:#f9f9f9
```

**Sources:** [tasks/AutoTSF/data_provider/data_loader.py:43-96](), [tasks/AutoTSF/data_provider/data_loader.py:222-274]()

## Data Scaling

### StandardScaler Fit-Transform Pattern

All dataset classes use scikit-learn's `StandardScaler` to normalize time series values. The critical pattern is **fit on training data only, transform all splits**:

```mermaid
graph LR
    TrainData["Training Data<br/>border1s[0]:border2s[0]"]
    AllData["Full Dataset<br/>df_data.values"]
    
    TrainData --> Fit["scaler.fit(train_data)"]
    
    Fit --> Transform["scaler.transform(df_data)"]
    AllData --> Transform
    
    Transform --> TrainSplit["Train Split<br/>(normalized)"]
    Transform --> ValSplit["Validation Split<br/>(normalized)"]
    Transform --> TestSplit["Test Split<br/>(normalized)"]
    
    style Fit fill:#f9f9f9
    style Transform fill:#f9f9f9
```

This ensures that validation and test data are scaled using only training set statistics (mean and standard deviation), preventing data leakage.

**Implementation:**

| Dataset Class | Scaler Fit Location | Transform Location |
|--------------|---------------------|-------------------|
| `Dataset_ETT_hour` | [data_loader.py:60-61]() | [data_loader.py:62]() |
| `Dataset_ETT_minute` | [data_loader.py:148-149]() | [data_loader.py:150]() |
| `Dataset_Custom` | [data_loader.py:252-253]() | [data_loader.py:256]() |
| `Dataset_Pred` | [data_loader.py:351]() | [data_loader.py:352]() |

**Sources:** [tasks/AutoTSF/data_provider/data_loader.py:59-64](), [tasks/AutoTSF/data_provider/data_loader.py:147-152](), [tasks/AutoTSF/data_provider/data_loader.py:251-258]()

### Inverse Transformation

After model predictions, the `inverse_transform()` method scales predictions back to the original data range for evaluation and visualization:

```python
def inverse_transform(self, data):
    return self.scaler.inverse_transform(data)
```

This is called in [exp/exp_main.py]() during testing and prediction to compute metrics in the original data scale.

**Sources:** [tasks/AutoTSF/data_provider/data_loader.py:98-99](), [tasks/AutoTSF/data_provider/data_loader.py:188-189](), [tasks/AutoTSF/data_provider/data_loader.py:292-293](), [tasks/AutoTSF/data_provider/data_loader.py:401-402]()

### Custom StandardScaler Implementation

In addition to scikit-learn's `StandardScaler`, AutoTSF provides a custom lightweight implementation in [utils/tools.py:73-82]():

```python
class StandardScaler():
    def __init__(self, mean, std):
        self.mean = mean
        self.std = std

    def transform(self, data):
        return (data - self.mean) / self.std

    def inverse_transform(self, data):
        return (data * self.std) + self.mean
```

This custom scaler is used when explicit mean/std values are provided, while the sklearn version is used for automatic fitting from data.

**Sources:** [tasks/AutoTSF/utils/tools.py:73-82]()

## Time Feature Extraction

Time features capture temporal patterns (seasonality, trends) by encoding timestamp information as numeric features. AutoTSF supports two extraction modes controlled by the `timeenc` parameter.

### Mode 0: Manual Feature Engineering

When `timeenc=0`, the system extracts discrete temporal components using pandas datetime methods:

```mermaid
graph TB
    DateTime["pd.to_datetime(df_stamp.date)"]
    
    DateTime --> Month["month<br/>df_stamp.date.apply(lambda row: row.month)"]
    DateTime --> Day["day<br/>df_stamp.date.apply(lambda row: row.day)"]
    DateTime --> Weekday["weekday<br/>df_stamp.date.apply(lambda row: row.weekday())"]
    DateTime --> Hour["hour<br/>df_stamp.date.apply(lambda row: row.hour)"]
    DateTime --> Minute["minute<br/>df_stamp.date.apply(lambda row: row.minute)"]
    
    Minute --> MinuteBin["minute // 15<br/>(binning for 15-min data)"]
    
    Month --> DataStamp["data_stamp array<br/>(no normalization)"]
    Day --> DataStamp
    Weekday --> DataStamp
    Hour --> DataStamp
    MinuteBin --> DataStamp
```

**Dataset-Specific Features:**

| Dataset | Extracted Features |
|---------|-------------------|
| `Dataset_ETT_hour` | month, day, weekday, hour |
| `Dataset_ETT_minute` | month, day, weekday, hour, minute (binned by 15) |
| `Dataset_Custom` | month, day, weekday, hour |
| `Dataset_Pred` | month, day, weekday, hour, minute (binned by 15) |

**Sources:** [tasks/AutoTSF/data_provider/data_loader.py:68-73](), [tasks/AutoTSF/data_provider/data_loader.py:156-163](), [tasks/AutoTSF/data_provider/data_loader.py:262-267](), [tasks/AutoTSF/data_provider/data_loader.py:363-370]()

### Mode 1: Automatic Frequency-Based Features

When `timeenc=1`, the system uses the `time_features()` function from [utils/timefeatures.py]() to generate normalized temporal features based on data frequency:

```python
data_stamp = time_features(pd.to_datetime(df_stamp['date'].values), freq=self.freq)
data_stamp = data_stamp.transpose(1, 0)
```

This calls `time_features_from_frequency_str()` which selects appropriate `TimeFeature` classes based on the frequency string.

**Sources:** [tasks/AutoTSF/data_provider/data_loader.py:74-76](), [tasks/AutoTSF/data_provider/data_loader.py:164-166](), [tasks/AutoTSF/data_provider/data_loader.py:268-270](), [tasks/AutoTSF/data_provider/data_loader.py:371-373]()

### TimeFeature Classes

Each `TimeFeature` subclass normalizes a temporal component to the range `[-0.5, 0.5]`:

| Class | Formula | Purpose |
|-------|---------|---------|
| `SecondOfMinute` | `index.second / 59.0 - 0.5` | Second within minute |
| `MinuteOfHour` | `index.minute / 59.0 - 0.5` | Minute within hour |
| `HourOfDay` | `index.hour / 23.0 - 0.5` | Hour within day |
| `DayOfWeek` | `index.dayofweek / 6.0 - 0.5` | Day within week |
| `DayOfMonth` | `(index.day - 1) / 30.0 - 0.5` | Day within month |
| `DayOfYear` | `(index.dayofyear - 1) / 365.0 - 0.5` | Day within year |
| `MonthOfYear` | `(index.month - 1) / 11.0 - 0.5` | Month within year |
| `WeekOfYear` | `(index.isocalendar().week - 1) / 52.0 - 0.5` | Week within year |

**Sources:** [tasks/AutoTSF/utils/timefeatures.py:20-73]()

### Frequency-to-Feature Mapping

The `time_features_from_frequency_str()` function maps pandas frequency strings to appropriate feature sets:

```mermaid
graph TB
    FreqStr["Frequency String<br/>(e.g., 'h', '15min', 'D')"]
    
    FreqStr --> Offset["to_offset(freq_str)<br/>Convert to pandas offset"]
    
    Offset --> Year["YearEnd<br/>→ []"]
    Offset --> Quarter["QuarterEnd<br/>→ [MonthOfYear]"]
    Offset --> Month["MonthEnd<br/>→ [MonthOfYear]"]
    Offset --> Week["Week<br/>→ [DayOfMonth, WeekOfYear]"]
    Offset --> Day["Day<br/>→ [DayOfWeek, DayOfMonth, DayOfYear]"]
    Offset --> Hour["Hour<br/>→ [HourOfDay, DayOfWeek, DayOfMonth, DayOfYear]"]
    Offset --> MinuteFreq["Minute<br/>→ [MinuteOfHour, HourOfDay, DayOfWeek, DayOfMonth, DayOfYear]"]
    Offset --> Second["Second<br/>→ [SecondOfMinute, MinuteOfHour, HourOfDay, DayOfWeek, DayOfMonth, DayOfYear]"]
    
    style Hour fill:#f9f9f9
    style MinuteFreq fill:#f9f9f9
```

**Rationale:** Finer-grained frequencies require more temporal features. For example, hourly data needs hour-of-day, day-of-week, etc., while yearly data needs no intra-year features.

**Sources:** [tasks/AutoTSF/utils/timefeatures.py:76-134]()

## Data Splitting Strategies

Different dataset types use different splitting strategies to divide data into train/validation/test sets.

### ETT Dataset Splitting

ETT (Electricity Transformer Temperature) datasets use fixed time-based splits with specific month boundaries:

```mermaid
graph LR
    subgraph "Dataset_ETT_hour"
        Full1["Total: 24 months"]
        Train1["Train: 12 months<br/>(0 to 12*30*24)"]
        Val1["Validation: 4 months<br/>(12 to 16*30*24)"]
        Test1["Test: 8 months<br/>(16 to 24*30*24)"]
    end
    
    Full1 --> Train1
    Full1 --> Val1
    Full1 --> Test1
```

**Border Calculation for `Dataset_ETT_hour`:**
```python
border1s = [0, 12 * 30 * 24 - self.seq_len, 12 * 30 * 24 + 4 * 30 * 24 - self.seq_len]
border2s = [12 * 30 * 24, 12 * 30 * 24 + 4 * 30 * 24, 12 * 30 * 24 + 8 * 30 * 24]
```

**Border Calculation for `Dataset_ETT_minute`:**
```python
border1s = [0, 12 * 30 * 24 * 4 - self.seq_len, 12 * 30 * 24 * 4 + 4 * 30 * 24 * 4 - self.seq_len]
border2s = [12 * 30 * 24 * 4, 12 * 30 * 24 * 4 + 4 * 30 * 24 * 4, 12 * 30 * 24 * 4 + 8 * 30 * 24 * 4]
```

The `- self.seq_len` offset for validation and test `border1` values ensures that the first sample in each split has sufficient lookback history.

**Sources:** [tasks/AutoTSF/data_provider/data_loader.py:48-51](), [tasks/AutoTSF/data_provider/data_loader.py:136-139]()

### Custom Dataset Splitting

`Dataset_Custom` uses percentage-based splits that adapt to dataset length:

```mermaid
graph TB
    Total["Total Dataset Length<br/>len(df_raw)"]
    
    Total --> Calc["Split Calculation"]
    
    Calc --> NumTrain["num_train = len * 0.7<br/>(or 1.0 if train_only)"]
    Calc --> NumTest["num_test = len * 0.2"]
    Calc --> NumVal["num_vali = len - num_train - num_test"]
    
    NumTrain --> Border1["border1s = [0, num_train - seq_len, len - num_test - seq_len]"]
    NumTrain --> Border2["border2s = [num_train, num_train + num_vali, len]"]
    NumTest --> Border2
    NumVal --> Border2
    
    Border1 --> TrainSplit["Train: 0 to num_train"]
    Border1 --> ValSplit["Val: num_train - seq_len to num_train + num_vali"]
    Border1 --> TestSplit["Test: len - num_test - seq_len to len"]
    
    style Calc fill:#f9f9f9
```

**Default Split Ratios:**
- Train: 70% (or 100% if `train_only=True`)
- Validation: Remaining after train and test
- Test: 20%

**Sources:** [tasks/AutoTSF/data_provider/data_loader.py:235-241]()

### Prediction Dataset Splitting

`Dataset_Pred` uses only the final `seq_len` samples for prediction, with future timestamps generated:

```python
border1 = len(df_raw) - self.seq_len
border2 = len(df_raw)
```

Future dates are generated using `pd.date_range()`:
```python
pred_dates = pd.date_range(tmp_stamp.date.values[-1], periods=self.pred_len + 1, freq=self.freq)
```

This creates a timestamp sequence extending `pred_len` steps into the future for forecasting.

**Sources:** [tasks/AutoTSF/data_provider/data_loader.py:339-340](), [tasks/AutoTSF/data_provider/data_loader.py:358-362]()

## Split Index Extraction

After borders are calculated and data is preprocessed, the `__getitem__()` method extracts sliding windows:

```mermaid
graph LR
    Index["index<br/>(sample index)"]
    
    Index --> SBegin["s_begin = index"]
    SBegin --> SEnd["s_end = s_begin + seq_len"]
    
    SEnd --> RBegin["r_begin = s_end - label_len"]
    RBegin --> REnd["r_end = r_begin + label_len + pred_len"]
    
    SBegin --> SeqX["seq_x = data_x[s_begin:s_end]<br/>(input sequence)"]
    RBegin --> SeqY["seq_y = data_y[r_begin:r_end]<br/>(target sequence)"]
    
    SBegin --> MarkX["seq_x_mark = data_stamp[s_begin:s_end]<br/>(input timestamps)"]
    RBegin --> MarkY["seq_y_mark = data_stamp[r_begin:r_end]<br/>(target timestamps)"]
    
    style SeqX fill:#f9f9f9
    style SeqY fill:#f9f9f9
```

The `label_len` overlap between input and target sequences provides context for the prediction window.

**Sources:** [tasks/AutoTSF/data_provider/data_loader.py:82-93](), [tasks/AutoTSF/data_provider/data_loader.py:172-183](), [tasks/AutoTSF/data_provider/data_loader.py:276-287]()

## Preprocessing Configuration

Key preprocessing parameters and their effects:

| Parameter | Values | Effect |
|-----------|--------|--------|
| `scale` | `True`/`False` | Enable/disable StandardScaler normalization |
| `timeenc` | `0`/`1` | Manual vs. automatic time feature extraction |
| `freq` | `'h'`, `'t'`, `'D'`, etc. | Time series frequency for feature selection |
| `features` | `'S'`/`'M'`/`'MS'` | Single-variate, multi-variate, or multi-variate with single target |
| `target` | Column name | Target column for univariate forecasting |
| `train_only` | `True`/`False` | Use 100% of data for training (Custom dataset only) |

**Sources:** [tasks/AutoTSF/data_provider/data_loader.py:15-17](), [tasks/AutoTSF/data_provider/data_loader.py:103-105](), [tasks/AutoTSF/data_provider/data_loader.py:193-195]()

## Summary

The AutoTSF preprocessing pipeline ensures consistent data normalization and temporal feature engineering across all dataset types. Key design principles:

1. **Scale Consistency:** Always fit scaler on training data only to prevent leakage
2. **Temporal Awareness:** Extract frequency-appropriate time features normalized to `[-0.5, 0.5]`
3. **Split Integrity:** Maintain temporal ordering and provide sufficient lookback context
4. **Reversibility:** Support inverse transformation for metric calculation and visualization

These preprocessing steps prepare raw time series data for the Decomposition-Linear model architecture described in [Model Architecture](#5.2).

**Sources:** [tasks/AutoTSF/data_provider/data_loader.py:1-403](), [tasks/AutoTSF/utils/timefeatures.py:1-135](), [tasks/AutoTSF/utils/tools.py:73-82]()

---

