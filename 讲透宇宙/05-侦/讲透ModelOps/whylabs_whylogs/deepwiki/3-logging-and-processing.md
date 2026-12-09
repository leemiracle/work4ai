<!-- source: DeepWiki mcp.deepwiki.com · repo whylabs/whylogs · page 3 Logging and Processing · fetched 2026-11-28 -->

# Logging and Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proto/v0/v0_messages.proto](proto/v0/v0_messages.proto)
- [python/examples/integrations/flask_streaming/extensions.py](python/examples/integrations/flask_streaming/extensions.py)
- [python/tests/api/logger/test_logger.py](python/tests/api/logger/test_logger.py)
- [python/tests/api/logger/test_rolling.py](python/tests/api/logger/test_rolling.py)
- [python/tests/api/logger/test_segments.py](python/tests/api/logger/test_segments.py)
- [python/tests/api/store/test_sqlite_store.py](python/tests/api/store/test_sqlite_store.py)
- [python/tests/core/test_model_performance_metrics.py](python/tests/core/test_model_performance_metrics.py)
- [python/tests/core/test_preprocessing.py](python/tests/core/test_preprocessing.py)
- [python/whylogs/api/logger/__init__.py](python/whylogs/api/logger/__init__.py)
- [python/whylogs/api/logger/logger.py](python/whylogs/api/logger/logger.py)
- [python/whylogs/api/logger/rolling.py](python/whylogs/api/logger/rolling.py)
- [python/whylogs/api/logger/segment_processing.py](python/whylogs/api/logger/segment_processing.py)
- [python/whylogs/api/logger/transient.py](python/whylogs/api/logger/transient.py)
- [python/whylogs/core/model_performance_metrics/confusion_matrix.py](python/whylogs/core/model_performance_metrics/confusion_matrix.py)
- [python/whylogs/core/model_performance_metrics/model_performance_metrics.py](python/whylogs/core/model_performance_metrics/model_performance_metrics.py)
- [python/whylogs/core/model_performance_metrics/regression_metrics.py](python/whylogs/core/model_performance_metrics/regression_metrics.py)
- [python/whylogs/core/preprocessing.py](python/whylogs/core/preprocessing.py)
- [python/whylogs/core/segmentation_partition.py](python/whylogs/core/segmentation_partition.py)
- [python/whylogs/migration/converters.py](python/whylogs/migration/converters.py)

</details>



This page covers how data is logged and processed in whylogs, including the core logging API, data preprocessing, logger types, and advanced features like data segmentation. For information about analyzing and visualizing the resulting profiles, see [Visualization and Analysis](#5).

## Core Concepts and Data Flow

The logging and processing system in whylogs takes input data in various formats, preprocesses it to identify data types, tracks statistics in profiles, and produces result sets that can be written to various destinations.

### Logging Data Flow

```mermaid
graph TD
    Input["Input Data\n(DataFrame, Dict, List)"] --> Preprocess["Preprocessing\n(Type Detection & Splitting)"]
    Preprocess --> |"PreprocessedColumn"| Logger["Logger"]
    Logger --> |"Tracked Data"| Profile["DatasetProfile Creation"]
    Profile --> ResultSet["ResultSet Generation"]
    ResultSet --> Writers["Writers\n(Local, WhyLabs, etc.)"]
    ResultSet --> View["Generate ProfileView"]
```

Sources:
- [python/whylogs/api/logger/__init__.py:40-86]()
- [python/whylogs/core/preprocessing.py:80-145]()
- [python/whylogs/api/logger/logger.py:79-145]()

### Logger Types and Result Sets

```mermaid
classDiagram
    class Logger {
        <<abstract>>
        -schema: DatasetSchema
        -writers: List[Writer]
        -stores: List[ProfileStore]
        +log(obj, pandas, row, schema)
        +append_writer(name, writer)
        +append_store(store)
        +close()
    }
    
    class TransientLogger {
        +_get_matching_profiles()
    }
    
    class TimedRollingLogger {
        -interval: int
        -when: str
        -current_profile: DatasetProfile
        -scheduler: Scheduler
        +_get_matching_profiles()
        +_do_rollover()
    }
    
    class ResultSet {
        <<abstract>>
        +profile(): DatasetProfile
        +view(): DatasetProfileView
        +writer(name): Writer
    }
    
    class ProfileResultSet {
        -_profile: DatasetProfile
    }
    
    class SegmentedResultSet {
        -_segments: Dict
        -_partitions: List
        +profile(segment): DatasetProfile
    }
    
    Logger <|-- TransientLogger
    Logger <|-- TimedRollingLogger
    Logger ..> ResultSet : creates
    ResultSet <|-- ProfileResultSet
    ResultSet <|-- SegmentedResultSet
```

Sources:
- [python/whylogs/api/logger/logger.py:40-156]()
- [python/whylogs/api/logger/transient.py:8-21]()
- [python/whylogs/api/logger/rolling.py:63-262]()

## Logging API

The primary entry point for logging data is the `log()` function, which accepts various input types.

### Basic Usage

```python
import whylogs as why

# Log a pandas DataFrame
df = pd.DataFrame({"col1": [1, 2], "col2": [3.0, 4.0], "col3": ["a", "b"]})
results = why.log(df)

# Log a dictionary
d = {"a": 1, "b": 2.0, "c": "string"}
results = why.log(d)

# Log a single row
row = {"col1": 1, "col2": 3.0, "col3": "a"}
results = why.log(row=row)
```

The `log()` function supports the following key parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `obj` | Any | Any input data object |
| `pandas` | DataFrame | Pandas DataFrame to log |
| `row` | Dict | Dictionary representing a single data row |
| `schema` | DatasetSchema | Schema defining metrics to track |
| `dataset_timestamp` | datetime | Custom timestamp for the dataset |
| `trace_id` | str | ID for tracking this logging operation |
| `tags` | List[str] | Tags for categorizing this profile |
| `segment_key_values` | Dict[str, str] | Key-value pairs for segmentation |

Sources:
- [python/whylogs/api/logger/__init__.py:40-86]()
- [python/tests/api/logger/test_logger.py:42-70]()

## Data Preprocessing

Before profiling, input data is preprocessed to identify types and handle nulls, transforming it into a standardized `PreprocessedColumn` format.

```mermaid
graph TD
    Input["Input Data"] --> TypeCheck["Input Type Detection"]
    TypeCheck -->|"DataFrame"| PandasProcess["Process DataFrame"]
    TypeCheck -->|"Dict/Row"| DictProcess["Process Dictionary"]
    TypeCheck -->|"List"| ListProcess["Process List"]
    
    PandasProcess --> TypeSplit["Split by Type"]
    DictProcess --> TypeSplit
    ListProcess --> TypeSplit
    
    TypeSplit --> Nums["Numeric Values"]
    TypeSplit --> Strs["String Values"]
    TypeSplit --> Tens["Tensor Values"]
    TypeSplit --> Objs["Object Values"]
    TypeSplit --> Nulls["Null/NaN Values"]
    
    Nums --> Result["PreprocessedColumn"]
    Strs --> Result
    Tens --> Result
    Objs --> Result
    Nulls --> Result
```

The `PreprocessedColumn` class has several views to accommodate different data formats:
- `numpy`: Contains `ints`, `floats`, and `strings` as numpy arrays
- `pandas`: Contains `strings`, `tensors`, and `objs` as pandas Series
- `list`: Contains primitive types as Python lists

Sources:
- [python/whylogs/core/preprocessing.py:81-391]()
- [python/tests/core/test_preprocessing.py:84-279]()

## Logger Types

whylogs provides different logger types for different use cases:

### TransientLogger

The default logger type, creating a new profile for each log call. Suitable for one-time profiling.

```python
# Default logger is transient
logger = why.logger()
results = logger.log(df)

# Explicitly specify transient mode
logger = why.logger(mode="transient")
```

Sources:
- [python/whylogs/api/logger/transient.py:8-21]()

### TimedRollingLogger

Accumulates data in a profile and rotates (creates new profiles) based on time intervals. Ideal for continuous logging in streaming applications.

```python
# Create a rolling logger that rotates hourly
logger = why.logger(mode="rolling", interval=1, when="H")
logger.append_writer("local", base_dir="/path/to/output")

# Log data continuously
for batch in data_stream:
    logger.log(batch)
    
# Ensure final profile is written
logger.close()
```

Time interval options:
- `"S"`: Seconds
- `"M"`: Minutes
- `"H"`: Hours
- `"D"`: Days

Sources:
- [python/whylogs/api/logger/rolling.py:63-262]()
- [python/tests/api/logger/test_rolling.py:75-341]()

## Result Sets

Logging operations return a `ResultSet` object that provides access to the generated profile(s):

```python
# Get the dataset profile for analysis
profile = results.profile()

# Get a view for visualization
view = results.view()

# Write the profile to disk
results.writer("local").option(base_dir="/path/to/output").write()

# Merge multiple result sets
merged_results = results1.merge(results2)
```

There are two main types of result sets:
- `ProfileResultSet`: Contains a single profile
- `SegmentedResultSet`: Contains multiple profiles, each for a different data segment

Sources:
- [python/whylogs/api/logger/__init__.py:10-15]()
- [python/tests/api/logger/test_segments.py:434-483]()

## Data Segmentation

Segmentation creates separate profiles for different subsets of your data based on column values:

```mermaid
graph TD
    Input["Input Data"] --> Schema["Define Schema with Segments"]
    Schema --> Log["Log Data with Schema"]
    Log --> SegProcess["Segment Processing"]
    SegProcess --> Split["Split Data by Segment Keys"]
    Split --> Profiles["Create Profile per Segment"]
    Profiles --> SegmentedResultSet["Return SegmentedResultSet"]
```

### Segmentation Example

```python
from whylogs.core.schema import DatasetSchema
from whylogs.core.segmentation_partition import segment_on_column

# Define schema with segmentation on "category" column
schema = DatasetSchema(segments=segment_on_column("category"))

# Log data with segmentation
results = why.log(df, schema=schema)

# Access segmented profiles
segments = results.segments()
for segment in segments:
    profile = results.profile(segment)
    print(f"Segment {segment.key}: {profile}")
```

Sources:
- [python/whylogs/api/logger/segment_processing.py:24-212]()
- [python/whylogs/core/segmentation_partition.py:15-83]()
- [python/tests/api/logger/test_segments.py:34-212]()

## Model Performance Metrics

whylogs provides specialized functions for logging model performance:

### Classification Metrics

```python
results = why.log_classification_metrics(
    data=df,
    target_column="actual_class",
    prediction_column="predicted_class",
    score_column="confidence",  # Optional
    log_full_data=True  # Also profile input features
)
```

### Regression Metrics

```python
results = why.log_regression_metrics(
    data=df,
    target_column="actual_value",
    prediction_column="predicted_value",
    log_full_data=True  # Also profile input features
)
```

Sources:
- [python/whylogs/api/logger/__init__.py:162-242]()
- [python/whylogs/api/logger/__init__.py:245-313]()
- [python/whylogs/core/model_performance_metrics/confusion_matrix.py:43-273]()
- [python/whylogs/core/model_performance_metrics/regression_metrics.py:7-105]()

## Advanced Features

### Custom Timestamps

Specify custom timestamps for historical data:

```python
from datetime import datetime, timezone

results = why.log(df, dataset_timestamp=datetime(2023, 1, 1, tzinfo=timezone.utc))
```

Sources:
- [python/whylogs/api/logger/__init__.py:50-52]()

### Trace IDs and Tags

Add identifiers and categories for tracking:

```python
results = why.log(
    df,
    trace_id="request-abc123",
    tags=["production", "us-west"]
)
```

Sources:
- [python/whylogs/api/logger/__init__.py:52-53]()

### Callbacks for Rolling Loggers

Execute custom code when profiles are written:

```python
def on_profile_written(writer, profile, filename):
    print(f"Profile written to {filename}")

logger = why.logger(
    mode="rolling", 
    interval=1, 
    when="H",
    callback=on_profile_written
)
```

Sources:
- [python/whylogs/api/logger/rolling.py:78-79]()
- [python/whylogs/api/logger/rolling.py:252-255]()

### Handling Multiple Datasets

Log multiple datasets in a single call:

```python
results = why.log(
    multiple={
        "training": training_df,
        "validation": validation_df
    }
)
```

Sources:
- [python/whylogs/api/logger/__init__.py:55-66]()

---

