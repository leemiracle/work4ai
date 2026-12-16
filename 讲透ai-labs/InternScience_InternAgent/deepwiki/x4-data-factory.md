<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/InternAgent · extra page Data Factory · fetched 2026-11-19 -->

# Data Factory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/AutoTSF/data_provider/data_factory.py](tasks/AutoTSF/data_provider/data_factory.py)

</details>



## Purpose and Scope

The Data Factory is the entry point for loading and configuring datasets in the AutoTSF system. It implements the factory pattern to abstract dataset selection, instantiation, and DataLoader creation based on runtime configuration. This document explains the `data_provider` function and the dataset routing logic defined in [tasks/AutoTSF/data_provider/data_factory.py]().

For details about the specific dataset class implementations (Dataset_ETT_hour, Dataset_ETT_minute, etc.), see [Dataset Implementations](#5.3.2). For information about data preprocessing operations (scaling, time features), see [Data Preprocessing](#5.3.3).

**Sources:** [tasks/AutoTSF/data_provider/data_factory.py:1-54]()

---

## Overview

The Data Factory pattern centralizes dataset creation logic, allowing the experiment management system to request datasets without knowing the specific implementation details. The factory determines which dataset class to instantiate based on the dataset name provided in the configuration, then returns both a dataset object and a configured PyTorch DataLoader.

This design enables:
- **Decoupling**: Experiment code doesn't need to know about dataset implementations
- **Configurability**: Different datasets can be selected via command-line arguments
- **Consistency**: DataLoader settings are centrally managed based on the operation mode (train/val/test/pred)

**Sources:** [tasks/AutoTSF/data_provider/data_factory.py:1-54]()

---

## Dataset Selection Dictionary

The `data_dict` mapping defines which dataset class should be instantiated for each supported dataset name:

```python
data_dict = {
    'ETTh1': Dataset_ETT_hour,
    'ETTh2': Dataset_ETT_hour,
    'ETTm1': Dataset_ETT_minute,
    'ETTm2': Dataset_ETT_minute,
    'custom': Dataset_Custom,
}
```

This dictionary maps dataset identifiers (strings) to dataset class constructors. The ETT (Electricity Transformer Temperature) datasets use two specialized classes:
- `Dataset_ETT_hour`: For hourly-granularity data (ETTh1, ETTh2)
- `Dataset_ETT_minute`: For minute-granularity data (ETTm1, ETTm2)
- `Dataset_Custom`: For user-provided custom datasets

**Key Observation**: The `Dataset_Pred` class is not included in `data_dict` because it's only used for the prediction-only mode and is selected directly when `flag == 'pred'`.

**Sources:** [tasks/AutoTSF/data_provider/data_factory.py:4-10]()

---

## Dataset to Class Mapping

```mermaid
graph LR
    subgraph "Dataset Names"
        ETTh1["'ETTh1'"]
        ETTh2["'ETTh2'"]
        ETTm1["'ETTm1'"]
        ETTm2["'ETTm2'"]
        custom["'custom'"]
    end
    
    subgraph "Dataset Classes"
        Dataset_ETT_hour["Dataset_ETT_hour"]
        Dataset_ETT_minute["Dataset_ETT_minute"]
        Dataset_Custom["Dataset_Custom"]
    end
    
    ETTh1 --> Dataset_ETT_hour
    ETTh2 --> Dataset_ETT_hour
    ETTm1 --> Dataset_ETT_minute
    ETTm2 --> Dataset_ETT_minute
    custom --> Dataset_Custom
    
    subgraph "Special Case"
        pred_flag["flag == 'pred'"]
        Dataset_Pred["Dataset_Pred"]
        pred_flag --> Dataset_Pred
    end
```

**Sources:** [tasks/AutoTSF/data_provider/data_factory.py:4-28]()

---

## The data_provider Function

The `data_provider` function is the main factory method that orchestrates dataset creation and DataLoader configuration.

### Function Signature

```python
def data_provider(args, flag):
```

**Parameters:**
- `args`: Configuration object containing all experiment parameters (dataset name, paths, sequence lengths, batch size, etc.)
- `flag`: Operation mode string, one of `'train'`, `'val'`, `'test'`, or `'pred'`

**Returns:**
- `data_set`: Instantiated dataset object
- `data_loader`: Configured PyTorch DataLoader wrapping the dataset

**Sources:** [tasks/AutoTSF/data_provider/data_factory.py:13-53]()

---

## data_provider Execution Flow

```mermaid
graph TB
    Start["data_provider(args, flag)"] --> SelectClass["Data = data_dict[args.data]"]
    SelectClass --> CheckTimeEnc["timeenc = 0 if args.embed != 'timeF' else 1"]
    CheckTimeEnc --> CheckFlag{"flag == ?"}
    
    CheckFlag -->|"'test'"| TestConfig["shuffle_flag = False<br/>drop_last = False<br/>batch_size = args.batch_size<br/>freq = args.freq"]
    
    CheckFlag -->|"'pred'"| PredConfig["shuffle_flag = False<br/>drop_last = False<br/>batch_size = 1<br/>freq = args.freq<br/>Data = Dataset_Pred"]
    
    CheckFlag -->|"'train' or 'val'"| TrainConfig["shuffle_flag = True<br/>drop_last = True<br/>batch_size = args.batch_size<br/>freq = args.freq"]
    
    TestConfig --> Instantiate
    PredConfig --> Instantiate
    TrainConfig --> Instantiate
    
    Instantiate["data_set = Data(<br/>root_path, data_path,<br/>flag, size, features,<br/>target, timeenc, freq,<br/>train_only)"]
    
    Instantiate --> Print["print(flag, len(data_set))"]
    Print --> CreateLoader["data_loader = DataLoader(<br/>data_set, batch_size,<br/>shuffle, num_workers,<br/>drop_last)"]
    
    CreateLoader --> Return["return data_set, data_loader"]
```

**Sources:** [tasks/AutoTSF/data_provider/data_factory.py:13-53]()

---

## Flag-Based Configuration

The `flag` parameter controls three critical aspects of data loading behavior:

### Configuration Matrix

| Flag | shuffle_flag | drop_last | batch_size | Dataset Class Override |
|------|--------------|-----------|------------|------------------------|
| `'train'` | True | True | args.batch_size | None (use data_dict) |
| `'val'` | True | True | args.batch_size | None (use data_dict) |
| `'test'` | False | False | args.batch_size | None (use data_dict) |
| `'pred'` | False | False | 1 | Dataset_Pred |

### Rationale

**Training/Validation Configuration** [tasks/AutoTSF/data_provider/data_factory.py:30-33]():
- `shuffle_flag = True`: Randomizes batch order to prevent overfitting to data sequence
- `drop_last = True`: Drops incomplete final batch to ensure consistent batch sizes
- `batch_size = args.batch_size`: Uses configured training batch size (typically 32)

**Test Configuration** [tasks/AutoTSF/data_provider/data_factory.py:18-22]():
- `shuffle_flag = False`: Preserves temporal order for evaluation
- `drop_last = False`: Evaluates all test samples, even partial batches
- `batch_size = args.batch_size`: Can process multiple samples simultaneously

**Prediction Configuration** [tasks/AutoTSF/data_provider/data_factory.py:23-28]():
- `shuffle_flag = False`: Maintains temporal ordering
- `drop_last = False`: Processes all sequences
- `batch_size = 1`: Forces single-sample processing for prediction mode
- `Data = Dataset_Pred`: Overrides dataset class for specialized prediction logic

**Sources:** [tasks/AutoTSF/data_provider/data_factory.py:18-33]()

---

## Dataset Instantiation

After determining the dataset class and DataLoader configuration, the factory instantiates the dataset with standardized parameters:

```python
data_set = Data(
    root_path=args.root_path,      # Base directory for data files
    data_path=args.data_path,      # Specific dataset file (e.g., 'ETTh1.csv')
    flag=flag,                     # 'train', 'val', 'test', or 'pred'
    size=[args.seq_len, args.label_len, args.pred_len],  # Sequence dimensions
    features=args.features,        # 'M' (multivariate), 'S' (univariate), 'MS'
    target=args.target,            # Target column name for univariate forecasting
    timeenc=timeenc,               # 0 for positional, 1 for time features
    freq=freq,                     # Time frequency ('h', 't', 's', etc.)
    train_only=train_only          # Boolean: use only training data
)
```

### Key Parameters

- **size**: A 3-element list `[seq_len, label_len, pred_len]` defining the sliding window structure
  - `seq_len`: Input sequence length (lookback window)
  - `label_len`: Label start token length (for encoder-decoder models)
  - `pred_len`: Prediction horizon (forecast window)
  
- **timeenc**: Determined by `args.embed` parameter
  - `timeenc = 0`: Use positional embeddings (not time-based features)
  - `timeenc = 1`: Use time-based features (hour, day, week, etc.)

- **train_only**: If True, only the training split is used (for debugging or ablation studies)

**Sources:** [tasks/AutoTSF/data_provider/data_factory.py:35-45]()

---

## DataLoader Creation

After dataset instantiation, the factory wraps it in a PyTorch DataLoader:

```python
data_loader = DataLoader(
    data_set,
    batch_size=batch_size,
    shuffle=shuffle_flag,
    num_workers=args.num_workers,
    drop_last=drop_last
)
```

### DataLoader Parameters

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `data_set` | The instantiated dataset object | Dataset_ETT_hour, Dataset_ETT_minute, etc. |
| `batch_size` | Number of samples per batch | 32 (train/val/test), 1 (pred) |
| `shuffle` | Whether to randomize sample order | True (train/val), False (test/pred) |
| `num_workers` | Number of subprocess workers for data loading | 10 (configurable via args) |
| `drop_last` | Whether to drop incomplete final batch | True (train/val), False (test/pred) |

The `num_workers` parameter enables parallel data loading, which can significantly improve training throughput when I/O is a bottleneck.

**Sources:** [tasks/AutoTSF/data_provider/data_factory.py:47-52]()

---

## Usage in Experiment Management

The `data_provider` function is called by the Exp_Main class (see [Training Loop (Exp_Main)](#5.4.2)) during experiment setup:

```python
# Example from exp_main.py (conceptual, not actual code)
train_data, train_loader = data_provider(args, 'train')
vali_data, vali_loader = data_provider(args, 'val')
test_data, test_loader = data_provider(args, 'test')
```

Each call to `data_provider` creates an independent dataset instance and DataLoader, allowing the experiment to access train, validation, and test splits with appropriate configurations.

**Sources:** [tasks/AutoTSF/data_provider/data_factory.py:13-53]()

---

## Configuration Dependencies

```mermaid
graph TB
    subgraph "Input Configuration (args)"
        data["args.data<br/>(e.g., 'ETTh1')"]
        root_path["args.root_path"]
        data_path["args.data_path"]
        seq_len["args.seq_len"]
        label_len["args.label_len"]
        pred_len["args.pred_len"]
        features["args.features"]
        target["args.target"]
        embed["args.embed"]
        freq["args.freq"]
        batch_size["args.batch_size"]
        num_workers["args.num_workers"]
        train_only["args.train_only"]
    end
    
    subgraph "data_provider Function"
        data_provider["data_provider(args, flag)"]
    end
    
    subgraph "Dataset Selection"
        data_dict_lookup["data_dict[args.data]"]
        override["Override to Dataset_Pred<br/>if flag == 'pred'"]
    end
    
    subgraph "Dataset Instantiation"
        dataset_constructor["Data(root_path, data_path,<br/>flag, size, features,<br/>target, timeenc, freq,<br/>train_only)"]
    end
    
    subgraph "DataLoader Configuration"
        dataloader_constructor["DataLoader(data_set,<br/>batch_size, shuffle,<br/>num_workers, drop_last)"]
    end
    
    subgraph "Output"
        data_set["data_set"]
        data_loader["data_loader"]
    end
    
    data --> data_dict_lookup
    data_dict_lookup --> data_provider
    override --> data_provider
    
    root_path --> dataset_constructor
    data_path --> dataset_constructor
    seq_len --> dataset_constructor
    label_len --> dataset_constructor
    pred_len --> dataset_constructor
    features --> dataset_constructor
    target --> dataset_constructor
    embed --> dataset_constructor
    freq --> dataset_constructor
    train_only --> dataset_constructor
    
    data_provider --> dataset_constructor
    
    batch_size --> dataloader_constructor
    num_workers --> dataloader_constructor
    
    dataset_constructor --> data_set
    dataset_constructor --> dataloader_constructor
    dataloader_constructor --> data_loader
```

**Sources:** [tasks/AutoTSF/data_provider/data_factory.py:13-53]()

---

## Extensibility

To add support for a new dataset type:

1. **Create a Dataset Class**: Implement a new class following the pattern of `Dataset_ETT_hour` (see [Dataset Implementations](#5.3.2))

2. **Register in data_dict**: Add a mapping entry in [tasks/AutoTSF/data_provider/data_factory.py:4-10]()
   ```python
   data_dict = {
       'ETTh1': Dataset_ETT_hour,
       # ... existing entries ...
       'my_dataset': Dataset_MyDataset,  # New entry
   }
   ```

3. **Configure args.data**: When launching experiments, set `--data my_dataset`

The factory pattern ensures that no other code changes are required; the new dataset is automatically available throughout the system.

**Sources:** [tasks/AutoTSF/data_provider/data_factory.py:4-10]()

---

## Summary

The Data Factory provides a clean abstraction for dataset loading in the AutoTSF system:

- **Centralized Control**: All dataset selection logic is in one location
- **Mode-Specific Configuration**: Training, validation, testing, and prediction modes have appropriate DataLoader settings
- **Type Safety**: The `data_dict` ensures only valid dataset names are accepted
- **Extensibility**: New datasets can be added by extending the dictionary

The `data_provider` function returns both the dataset and DataLoader objects, allowing calling code to access dataset metadata while iterating through batches efficiently.

**Sources:** [tasks/AutoTSF/data_provider/data_factory.py:1-54]()

---

