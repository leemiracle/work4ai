<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/InternAgent · extra page Dataset Implementations · fetched 2026-11-19 -->

# Dataset Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/AutoTSF/data_provider/data_loader.py](tasks/AutoTSF/data_provider/data_loader.py)

</details>



This document provides detailed technical documentation for the four dataset classes that implement PyTorch's `Dataset` interface for loading time series data in the AutoTSF task. These classes handle data reading from CSV files, train/val/test splitting, scaling, time feature extraction, and windowing for sequence-to-sequence forecasting.

For information about dataset selection and routing logic, see [Data Factory](#5.3.1). For details on preprocessing components like `StandardScaler` and time feature extraction, see [Data Preprocessing](#5.3.3).

## Dataset Class Overview

AutoTSF implements four dataset classes in [tasks/AutoTSF/data_provider/data_loader.py]():

| Dataset Class | Purpose | Data Source | Split Strategy |
|--------------|---------|-------------|----------------|
| `Dataset_ETT_hour` | ETT hourly time series | `ETTh1.csv`, `ETTh2.csv` | Fixed 12/4/8 month boundaries |
| `Dataset_ETT_minute` | ETT minute-level time series | `ETTm1.csv`, `ETTm2.csv` | Fixed 12/4/8 month boundaries (at 4x resolution) |
| `Dataset_Custom` | Custom datasets with flexible formats | User-specified CSV files | Percentage-based 70/20/10 split |
| `Dataset_Pred` | Future prediction (inference mode) | Any CSV file | Uses only the final `seq_len` points |

All four classes share a common structure and interface, implementing the PyTorch `Dataset` protocol with `__getitem__`, `__len__`, and a custom `inverse_transform` method.

```mermaid
classDiagram
    class Dataset {
        <<interface>>
        +__getitem__(index)
        +__len__()
    }
    
    class DatasetETTHour {
        -seq_len: int
        -label_len: int
        -pred_len: int
        -scaler: StandardScaler
        -data_x: ndarray
        -data_y: ndarray
        -data_stamp: ndarray
        +__init__(root_path, flag, size, ...)
        +__read_data__()
        +__getitem__(index)
        +__len__()
        +inverse_transform(data)
    }
    
    class DatasetETTMinute {
        -seq_len: int
        -label_len: int
        -pred_len: int
        -scaler: StandardScaler
        -data_x: ndarray
        -data_y: ndarray
        -data_stamp: ndarray
        +__init__(root_path, flag, size, ...)
        +__read_data__()
        +__getitem__(index)
        +__len__()
        +inverse_transform(data)
    }
    
    class DatasetCustom {
        -seq_len: int
        -label_len: int
        -pred_len: int
        -train_only: bool
        -scaler: StandardScaler
        -data_x: ndarray
        -data_y: ndarray
        -data_stamp: ndarray
        +__init__(root_path, flag, size, ...)
        +__read_data__()
        +__getitem__(index)
        +__len__()
        +inverse_transform(data)
    }
    
    class DatasetPred {
        -seq_len: int
        -label_len: int
        -pred_len: int
        -inverse: bool
        -future_dates: list
        -scaler: StandardScaler
        -data_x: ndarray
        -data_y: ndarray
        -data_stamp: ndarray
        +__init__(root_path, flag, size, ...)
        +__read_data__()
        +__getitem__(index)
        +__len__()
        +inverse_transform(data)
    }
    
    Dataset <|-- DatasetETTHour
    Dataset <|-- DatasetETTMinute
    Dataset <|-- DatasetCustom
    Dataset <|-- DatasetPred
```

**Sources:** [tasks/AutoTSF/data_provider/data_loader.py:14-403]()

## Common Dataset Structure

All dataset classes share the same initialization parameter structure and lifecycle:

### Initialization Parameters

Each dataset class accepts the following parameters in `__init__`:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `root_path` | str | - | Directory containing CSV data files |
| `flag` | str | `'train'` | Dataset split: `'train'`, `'val'`, `'test'`, or `'pred'` |
| `size` | list | `None` | `[seq_len, label_len, pred_len]` window sizes |
| `features` | str | `'S'` | Feature mode: `'S'` (single), `'M'` (multivariate), `'MS'` (multivariate with separate target) |
| `data_path` | str | - | CSV filename (e.g., `'ETTh1.csv'`) |
| `target` | str | `'OT'` | Target column name for univariate forecasting |
| `scale` | bool | `True` | Whether to apply `StandardScaler` normalization |
| `timeenc` | int | `0` | Time encoding mode: `0` (integer features) or `1` (continuous sinusoidal features) |
| `freq` | str | - | Time frequency: `'h'` (hourly), `'t'` (minutely), etc. |
| `train_only` | bool | `False` | Whether to use entire dataset for training (`Dataset_Custom` only) |

The `size` parameter defines the three window dimensions used in sequence-to-sequence forecasting:

- **`seq_len`**: Length of the input sequence (lookback window)
- **`label_len`**: Length of the decoder start tokens (overlaps with input)
- **`pred_len`**: Length of the prediction horizon

```mermaid
graph LR
    subgraph "Sequence Windows"
        Input["Input Sequence<br/>(seq_len)"]
        Label["Label/Decoder Start<br/>(label_len)"]
        Prediction["Prediction Target<br/>(pred_len)"]
    end
    
    Input -->|"s_begin:s_end"| InputData["data_x[s_begin:s_end]"]
    Label -->|"overlaps with end of input"| LabelData["data_y[r_begin:r_begin+label_len]"]
    Prediction -->|"r_begin+label_len:r_end"| PredData["data_y[r_begin+label_len:r_end]"]
    
    InputData --> GetItem["__getitem__ returns<br/>(seq_x, seq_y, seq_x_mark, seq_y_mark)"]
    LabelData --> GetItem
    PredData --> GetItem
```

**Sources:** [tasks/AutoTSF/data_provider/data_loader.py:14-42](), [tasks/AutoTSF/data_provider/data_loader.py:82-93]()

### Lifecycle and Data Flow

All dataset classes follow this initialization and data access pattern:

```mermaid
flowchart TD
    Init["__init__(...) called"] --> ParseArgs["Parse arguments<br/>Store as instance variables"]
    ParseArgs --> ReadData["Call __read_data__()"]
    
    ReadData --> LoadCSV["Load CSV with pandas<br/>df_raw = pd.read_csv(...)"]
    LoadCSV --> CalcBorders["Calculate border1, border2<br/>based on flag and dataset type"]
    CalcBorders --> SelectFeatures["Select features based on<br/>features parameter (S/M/MS)"]
    SelectFeatures --> FitScaler["Fit StandardScaler on train data<br/>if scale=True"]
    FitScaler --> TransformData["Transform data with scaler<br/>data = scaler.transform(...)"]
    TransformData --> ExtractTime["Extract time features<br/>from date column"]
    ExtractTime --> StoreArrays["Store data_x, data_y, data_stamp"]
    
    StoreArrays --> Ready["Dataset ready for use"]
    
    Ready --> GetItemCall["__getitem__(index) called<br/>by DataLoader"]
    GetItemCall --> CalcIndices["Calculate window indices:<br/>s_begin, s_end, r_begin, r_end"]
    CalcIndices --> SliceArrays["Slice arrays to get windows:<br/>seq_x, seq_y, seq_x_mark, seq_y_mark"]
    SliceArrays --> Return["Return 4-tuple"]
```

**Sources:** [tasks/AutoTSF/data_provider/data_loader.py:43-96]()

## Dataset_ETT_hour

The `Dataset_ETT_hour` class handles ETT (Electricity Transformer Temperature) hourly data, which is a standard benchmark dataset for long-term time series forecasting.

### ETT Hour Data Split Strategy

This dataset uses fixed temporal boundaries based on month counts, ensuring consistent evaluation across experiments:

```python
# From data_loader.py:48-49
border1s = [0, 12 * 30 * 24 - self.seq_len, 12 * 30 * 24 + 4 * 30 * 24 - self.seq_len]
border2s = [12 * 30 * 24, 12 * 30 * 24 + 4 * 30 * 24, 12 * 30 * 24 + 8 * 30 * 24]
```

The split boundaries are:
- **Train**: First 12 months (8640 hours)
- **Validation**: Next 4 months (2880 hours)
- **Test**: Final 8 months (5760 hours)

The `border1` is adjusted by subtracting `seq_len` for validation and test sets to ensure the first sample has sufficient lookback history.

```mermaid
gantt
    title Dataset_ETT_hour Temporal Split Boundaries
    dateFormat X
    axisFormat %s
    
    section Train
    Train Data (0 to 8640)           :train, 0, 8640
    
    section Validation
    Val Lookback (8640-seq_len to 8640)  :crit, 8544, 8640
    Val Data (8640 to 11520)         :val, 8640, 11520
    
    section Test
    Test Lookback (11520-seq_len to 11520) :crit, 11424, 11520
    Test Data (11520 to 17280)       :test, 11520, 17280
```

### Feature Selection

The class supports three feature modes via the `features` parameter [tasks/AutoTSF/data_provider/data_loader.py:53-57]():

| Mode | Description | Columns Selected |
|------|-------------|------------------|
| `'S'` | Single-variable (univariate) | Only the `target` column (default: `'OT'`) |
| `'M'` | Multivariate | All columns except the date column |
| `'MS'` | Multivariate with separate target | All columns, but target is tracked separately |

### Time Encoding

Two time encoding modes are supported [tasks/AutoTSF/data_provider/data_loader.py:68-76]():

**Mode 0 (Integer Features)**: Extracts discrete time components
- `month`: 1-12
- `day`: 1-31
- `weekday`: 0-6 (Monday=0)
- `hour`: 0-23

**Mode 1 (Continuous Features)**: Uses sinusoidal embeddings from `time_features()` function (see [Time Feature Engineering](#5.7.2))

### Window Extraction

The `__getitem__` method [tasks/AutoTSF/data_provider/data_loader.py:82-93]() computes window indices:

```python
s_begin = index
s_end = s_begin + self.seq_len
r_begin = s_end - self.label_len
r_end = r_begin + self.label_len + self.pred_len
```

This creates overlapping windows where:
- Input sequence: `data_x[s_begin:s_end]`
- Target sequence: `data_y[r_begin:r_end]` (includes `label_len` overlap + `pred_len` future)

**Sources:** [tasks/AutoTSF/data_provider/data_loader.py:14-100]()

## Dataset_ETT_minute

The `Dataset_ETT_minute` class is nearly identical to `Dataset_ETT_hour`, but handles minute-level ETT data with 15-minute granularity (4 samples per hour).

### Key Differences from ETT Hour

1. **Temporal Resolution**: Boundaries are scaled by 4× [tasks/AutoTSF/data_provider/data_loader.py:136-137]():
   ```python
   border1s = [0, 12 * 30 * 24 * 4 - self.seq_len, 12 * 30 * 24 * 4 + 4 * 30 * 24 * 4 - self.seq_len]
   border2s = [12 * 30 * 24 * 4, 12 * 30 * 24 * 4 + 4 * 30 * 24 * 4, 12 * 30 * 24 * 4 + 8 * 30 * 24 * 4]
   ```
   This yields:
   - Train: 34,560 samples (12 months × 30 days × 24 hours × 4)
   - Validation: 11,520 samples (4 months)
   - Test: 23,040 samples (8 months)

2. **Minute Feature**: In time encoding mode 0, an additional `minute` feature is extracted [tasks/AutoTSF/data_provider/data_loader.py:161-162]():
   ```python
   df_stamp['minute'] = df_stamp.date.apply(lambda row: row.minute, 1)
   df_stamp['minute'] = df_stamp.minute.map(lambda x: x // 15)  # Discretize to 15-min bins
   ```

3. **Default Frequency**: The `freq` parameter defaults to `'t'` (minutely) instead of `'h'` (hourly) [tasks/AutoTSF/data_provider/data_loader.py:105]()

All other aspects (feature modes, scaling, window extraction) are identical to `Dataset_ETT_hour`.

**Sources:** [tasks/AutoTSF/data_provider/data_loader.py:102-190]()

## Dataset_Custom

The `Dataset_Custom` class provides a flexible interface for loading arbitrary time series datasets with user-specified CSV formats and percentage-based data splits.

### Flexible Data Splitting

Unlike the ETT dataset classes with fixed temporal boundaries, `Dataset_Custom` uses percentage-based splits [tasks/AutoTSF/data_provider/data_loader.py:235-239]():

```python
num_train = int(len(df_raw) * (0.7 if not self.train_only else 1))
num_test = int(len(df_raw) * 0.2)
num_vali = len(df_raw) - num_train - num_test
border1s = [0, num_train - self.seq_len, len(df_raw) - num_test - self.seq_len]
border2s = [num_train, num_train + num_vali, len(df_raw)]
```

Default split ratios:
- **Train**: 70% of data
- **Validation**: 10% of data (remaining after train and test)
- **Test**: 20% of data

When `train_only=True`, the entire dataset is used for training (useful for self-supervised pre-training scenarios).

```mermaid
graph LR
    subgraph "Dataset_Custom Split Logic"
        FullData["Full Dataset<br/>(N samples)"]
        
        TrainCalc["num_train = 0.7 * N"]
        TestCalc["num_test = 0.2 * N"]
        ValCalc["num_vali = N - train - test<br/>(0.1 * N)"]
        
        TrainBorder["Train: [0, num_train]"]
        ValBorder["Val: [num_train - seq_len,<br/>num_train + num_vali]"]
        TestBorder["Test: [N - num_test - seq_len, N]"]
    end
    
    FullData --> TrainCalc
    FullData --> TestCalc
    TrainCalc --> ValCalc
    TestCalc --> ValCalc
    
    TrainCalc --> TrainBorder
    ValCalc --> ValBorder
    TestCalc --> TestBorder
```

### CSV Format Requirements

The `Dataset_Custom` class expects CSV files with the following structure [tasks/AutoTSF/data_provider/data_loader.py:228-233]():

- **First column**: `date` (timestamp column)
- **Remaining columns**: Feature columns
- **Last column** (or specified column): Target variable for univariate forecasting

The class automatically handles column selection based on the `features` parameter:
- `'S'`: Selects only the target column
- `'M'`: Selects all columns except `date`
- `'MS'`: Selects all columns with special handling for the target

### Column Filtering

The dataset performs intelligent column filtering [tasks/AutoTSF/data_provider/data_loader.py:230-233]():

```python
cols = list(df_raw.columns)
if self.features == 'S':
    cols.remove(self.target)
cols.remove('date')
```

This ensures that:
1. The `date` column is always removed from features
2. In univariate mode (`'S'`), other columns are excluded from `cols` but the target is added back later

**Sources:** [tasks/AutoTSF/data_provider/data_loader.py:192-294]()

## Dataset_Pred

The `Dataset_Pred` class is specialized for inference/prediction mode, where the model forecasts future values beyond the available data.

### Prediction Mode Characteristics

Unlike the other dataset classes that return actual ground truth targets, `Dataset_Pred` is designed for forecasting into the future [tasks/AutoTSF/data_provider/data_loader.py:311]():

```python
assert flag in ['pred']  # Only 'pred' flag is valid
```

Key differences:

1. **Single Window**: Uses only the last `seq_len` points from the dataset [tasks/AutoTSF/data_provider/data_loader.py:339-340]():
   ```python
   border1 = len(df_raw) - self.seq_len
   border2 = len(df_raw)
   ```

2. **Future Date Generation**: Creates future timestamps for the prediction horizon [tasks/AutoTSF/data_provider/data_loader.py:358-362]():
   ```python
   pred_dates = pd.date_range(tmp_stamp.date.values[-1], periods=self.pred_len + 1, freq=self.freq)
   df_stamp.date = list(tmp_stamp.date.values) + list(pred_dates[1:])
   self.future_dates = list(pred_dates[1:])
   ```

3. **Inverse Transform Support**: The `inverse` parameter controls whether `data_y` is stored in original scale [tasks/AutoTSF/data_provider/data_loader.py:376-379]():
   ```python
   if self.inverse:
       self.data_y = df_data.values[border1:border2]  # Original scale
   else:
       self.data_y = data[border1:border2]  # Scaled
   ```

### Prediction Data Flow

```mermaid
flowchart TD
    LoadCSV["Load CSV file"] --> SelectLast["Select last seq_len points<br/>border1 = len(data) - seq_len<br/>border2 = len(data)"]
    SelectLast --> FitScale["Fit scaler on these points<br/>scaler.fit(df_data.values)"]
    FitScale --> GenFuture["Generate future timestamps<br/>pred_dates = pd.date_range(...)"]
    GenFuture --> ConcatTime["Concatenate historical + future times<br/>df_stamp.date = list(historical) + list(future)"]
    ConcatTime --> ExtractFeatures["Extract time features<br/>for extended timestamp range"]
    ExtractFeatures --> StoreData["Store data_x (historical)<br/>data_stamp (historical + future)"]
    
    StoreData --> GetItem["__getitem__(index)"]
    GetItem --> ReturnSeq["Return:<br/>seq_x: historical input<br/>seq_y: label (historical)<br/>seq_x_mark: input timestamps<br/>seq_y_mark: label + future timestamps"]
```

### Column Specification

The `Dataset_Pred` class includes a `cols` parameter for explicit column control [tasks/AutoTSF/data_provider/data_loader.py:319-336]():

```python
if self.cols:
    cols = self.cols.copy()  # Use pre-specified columns
else:
    cols = list(df_raw.columns)
    self.cols = cols.copy()
    cols.remove('date')
```

This allows users to specify exactly which columns to use for prediction, maintaining consistency with training data.

**Sources:** [tasks/AutoTSF/data_provider/data_loader.py:296-403]()

## Data Access Pattern

All dataset classes implement the PyTorch `Dataset` interface with consistent return values:

### __getitem__ Return Structure

Every `__getitem__` call returns a 4-tuple:

```python
return seq_x, seq_y, seq_x_mark, seq_y_mark
```

| Return Value | Shape | Description |
|--------------|-------|-------------|
| `seq_x` | `(seq_len, num_features)` | Input sequence features |
| `seq_y` | `(label_len + pred_len, num_features)` | Target sequence (label + prediction) |
| `seq_x_mark` | `(seq_len, time_feature_dim)` | Input sequence time encodings |
| `seq_y_mark` | `(label_len + pred_len, time_feature_dim)` | Target sequence time encodings |

### __len__ Implementation

The dataset length varies by class:

**ETT Hour/Minute and Custom** [tasks/AutoTSF/data_provider/data_loader.py:95-96]():
```python
def __len__(self):
    return len(self.data_x) - self.seq_len - self.pred_len + 1
```

This ensures every window has sufficient data for both input and target.

**Dataset_Pred** [tasks/AutoTSF/data_provider/data_loader.py:398-399]():
```python
def __len__(self):
    return len(self.data_x) - self.seq_len + 1
```

Shorter length since we don't need future ground truth.

### inverse_transform Method

All classes provide `inverse_transform` to convert scaled predictions back to original scale [tasks/AutoTSF/data_provider/data_loader.py:98-99]():

```python
def inverse_transform(self, data):
    return self.scaler.inverse_transform(data)
```

This is critical for evaluation and visualization, as metrics should be computed on the original scale.

**Sources:** [tasks/AutoTSF/data_provider/data_loader.py:82-100](), [tasks/AutoTSF/data_provider/data_loader.py:398-402]()

## Feature Mode Comparison

The `features` parameter controls how the dataset selects and organizes columns:

```mermaid
graph TD
    RawData["Raw CSV with columns:<br/>[date, feat1, feat2, ..., target]"]
    
    RawData --> CheckMode{"features<br/>parameter?"}
    
    CheckMode -->|"'S'"| Single["Single-variable (Univariate)<br/>Select: [target]<br/>Result shape: (T, 1)"]
    CheckMode -->|"'M'"| Multi["Multivariate<br/>Select: [feat1, feat2, ..., target]<br/>Result shape: (T, D)"]
    CheckMode -->|"'MS'"| MultiSep["Multivariate with Separate Target<br/>Select: [feat1, feat2, ..., target]<br/>Target tracked separately<br/>Result shape: (T, D)"]
    
    Single --> Scaler["Apply StandardScaler<br/>fit on train split"]
    Multi --> Scaler
    MultiSep --> Scaler
    
    Scaler --> Output["data_x and data_y<br/>ready for windowing"]
```

### Practical Usage Patterns

| Feature Mode | Use Case | Example |
|--------------|----------|---------|
| `'S'` | Single time series forecasting | Predicting only electricity consumption |
| `'M'` | Multivariate forecasting with all features | Predicting all sensor readings simultaneously |
| `'MS'` | Multivariate input, single target | Using temperature, humidity, pressure to predict electricity |

Note: In the current implementation, `'M'` and `'MS'` modes are handled identically in terms of data loading [tasks/AutoTSF/data_provider/data_loader.py:53-55](), [tasks/AutoTSF/data_provider/data_loader.py:141-143](). The distinction may be used by the model architecture to determine whether to predict all variables or only the target.

**Sources:** [tasks/AutoTSF/data_provider/data_loader.py:53-57](), [tasks/AutoTSF/data_provider/data_loader.py:231-249]()

## Border Calculation Summary

Each dataset class uses different border calculation strategies to define train/val/test splits:

```mermaid
graph TB
    subgraph "Dataset_ETT_hour"
        ETTh_Train["Train: [0, 8640]<br/>12 months * 30 days * 24 hours"]
        ETTh_Val["Val: [8640-seq_len, 11520]<br/>+4 months"]
        ETTh_Test["Test: [11520-seq_len, 17280]<br/>+8 months"]
    end
    
    subgraph "Dataset_ETT_minute"
        ETTm_Train["Train: [0, 34560]<br/>12 months * 30 days * 24 hours * 4"]
        ETTm_Val["Val: [34560-seq_len, 46080]<br/>+4 months * 4"]
        ETTm_Test["Test: [46080-seq_len, 69120]<br/>+8 months * 4"]
    end
    
    subgraph "Dataset_Custom"
        Custom_Train["Train: [0, 0.7*N]"]
        Custom_Val["Val: [0.7*N-seq_len, 0.8*N]"]
        Custom_Test["Test: [0.8*N-seq_len, N]"]
    end
    
    subgraph "Dataset_Pred"
        Pred_Input["Input: [N-seq_len, N]<br/>Last seq_len points only"]
    end
```

The `-seq_len` adjustment in `border1` for validation and test sets ensures that the first sample in each split has sufficient lookback history. Without this adjustment, the first few samples would be invalid (not enough historical data).

**Sources:** [tasks/AutoTSF/data_provider/data_loader.py:48-51](), [tasks/AutoTSF/data_provider/data_loader.py:136-139](), [tasks/AutoTSF/data_provider/data_loader.py:235-241](), [tasks/AutoTSF/data_provider/data_loader.py:339-340]()

## Usage in Experiment Pipeline

These dataset classes are instantiated by the `data_provider` factory function (see [Data Factory](#5.3.1)) and wrapped in PyTorch `DataLoader` objects for batch processing:

```mermaid
sequenceDiagram
    participant ExpMain as "Exp_Main"
    participant Factory as "data_provider()"
    participant Dataset as "Dataset_ETT_hour/Minute/Custom"
    participant Loader as "DataLoader"
    participant Model as "Model"
    
    ExpMain->>Factory: Call data_provider(args, flag='train')
    Factory->>Dataset: Instantiate appropriate class
    Dataset->>Dataset: __read_data__()
    Dataset-->>Factory: Return dataset instance
    Factory->>Loader: DataLoader(dataset, batch_size, ...)
    Factory-->>ExpMain: Return data_loader
    
    loop Training Loop
        ExpMain->>Loader: Iterate batches
        Loader->>Dataset: __getitem__(indices)
        Dataset-->>Loader: (batch_x, batch_y, batch_x_mark, batch_y_mark)
        Loader-->>ExpMain: Batched tensors
        ExpMain->>Model: Forward pass
    end
```

The experiment management system (see [Training Loop (Exp_Main)](#5.4.2)) creates separate `DataLoader` instances for train, validation, and test sets by calling `data_provider` with different `flag` values.

**Sources:** [tasks/AutoTSF/data_provider/data_loader.py:1-403]()

---

