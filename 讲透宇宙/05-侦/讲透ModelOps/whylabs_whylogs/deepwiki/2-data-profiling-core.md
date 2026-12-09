<!-- source: DeepWiki mcp.deepwiki.com · repo whylabs/whylogs · page 2 Data Profiling Core · fetched 2026-11-28 -->

# Data Profiling Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/tests/api/logger/test_logger.py](python/tests/api/logger/test_logger.py)
- [python/tests/core/test_preprocessing.py](python/tests/core/test_preprocessing.py)
- [python/tests/core/view/test_dataset_profile_view.py](python/tests/core/view/test_dataset_profile_view.py)
- [python/whylogs/api/logger/result_set.py](python/whylogs/api/logger/result_set.py)
- [python/whylogs/core/dataset_profile.py](python/whylogs/core/dataset_profile.py)
- [python/whylogs/core/preprocessing.py](python/whylogs/core/preprocessing.py)
- [python/whylogs/core/view/dataset_profile_view.py](python/whylogs/core/view/dataset_profile_view.py)
- [python/whylogs/core/view/segmented_dataset_profile_view.py](python/whylogs/core/view/segmented_dataset_profile_view.py)

</details>



The Data Profiling Core is the foundation of whylogs, responsible for collecting, processing, and managing statistical profiles of datasets. This page details the central components that enable data profiling functionality, including profile generation, management, and serialization. For information about how to log data using these components, see [Logging and Processing](#3).

## Core Architecture

The Data Profiling Core consists of several key components that work together to transform raw data into statistical profiles:

```mermaid
classDiagram
    class DatasetProfile {
        +track(data)
        +flush()
        +view()
        +_columns: Dict[str, ColumnProfile]
        +_schema: DatasetSchema
    }
    
    class DatasetProfileView {
        +columns: Dict[str, ColumnProfileView]
        +dataset_timestamp: datetime
        +creation_timestamp: datetime
        +merge(other)
        +serialize()
        +deserialize()
    }
    
    class ColumnProfile {
        +track_column()
        +add_metric()
        +flush()
        +view()
    }
    
    class ColumnProfileView {
        +get_metric()
        +to_summary_dict()
        +to_protobuf()
    }
    
    class ResultSet {
        +view()
        +profile()
        +merge(other)
    }
    
    class PreprocessedColumn {
        +numpy: NumpyView
        +pandas: PandasView
        +list: ListView
        +apply(data)
    }
    
    DatasetProfile --* ColumnProfile : "contains"
    DatasetProfile --> DatasetProfileView : "creates"
    ColumnProfile --> ColumnProfileView : "creates"
    DatasetProfileView --* ColumnProfileView : "contains"
    ResultSet --> DatasetProfileView : "contains"
    DatasetProfile ..> PreprocessedColumn : "uses for\npreprocessing"
```

Sources:
- [python/whylogs/core/dataset_profile.py:26-292]()
- [python/whylogs/core/view/dataset_profile_view.py:50-476]()
- [python/whylogs/api/logger/result_set.py:139-580]()

## Data Profiling Process

The following diagram illustrates how data flows through the system during the profiling process:

```mermaid
flowchart TD
    Input["Input Data\n(DataFrame/Dict/List)"] --> Preprocess["PreprocessedColumn\nConversion"]
    Preprocess --> Process["Column Processing"]
    Process --> DProfile["DatasetProfile"]
    DProfile --> DPView["DatasetProfileView"]
    DPView --> Results["ResultSet"]
    
    Schema["DatasetSchema"] --> DProfile
    
    subgraph "Core Processing"
        Preprocess
        Process
    end
    
    subgraph "Profile Storage"
        DProfile
        DPView
    end
    
    Results --> Serialize["Serialization"]
    Results --> Merge["Merge with other profiles"]
    Results --> Viz["Visualization"]
    
    class Input input
    class Results output
```

Sources:
- [python/whylogs/core/preprocessing.py:81-391]()
- [python/whylogs/core/dataset_profile.py:107-185]()
- [python/whylogs/api/logger/result_set.py:139-236]()

## Key Components

### DatasetProfile

`DatasetProfile` is the main class for creating and managing profiles of datasets. It maintains a collection of column profiles and handles the tracking of data statistics.

Key responsibilities:
- Tracking and processing input data (DataFrames, dictionaries, or individual rows)
- Managing column profiles for each column in the dataset
- Executing user-defined functions (UDFs) when configured
- Creating a serializable view of the profile

```mermaid
flowchart TD
    Data["Input Data"] --> Track["DatasetProfile.track()"]
    Track --> Schema["Schema Resolution"]
    Schema --> Columns["Column Tracking"]
    Columns --> Metrics["Metric Calculation"]
    Track --> UDFs["Execute UDFs"]
    UDFs --> Schema
    
    Metrics --> Flush["DatasetProfile.flush()"]
    Flush --> View["DatasetProfile.view()"]
    View --> ProfileView["DatasetProfileView"]
```

Sources:
- [python/whylogs/core/dataset_profile.py:26-292]()
- [python/tests/core/view/test_dataset_profile_view.py:20-247]()

### DatasetProfileView

`DatasetProfileView` is a serializable representation of a dataset profile that contains the calculated metrics and column statistics. It implements the `_Writable` interface for persistence.

Key features:
- Serialization and deserialization of profiles
- Merging multiple profile views
- Converting profile data to pandas DataFrame
- Managing profile timestamps and metadata

```mermaid
flowchart TD
    Profile["DatasetProfile"] --> View["profile.view()"]
    View --> ProfileView["DatasetProfileView"]
    
    ProfileView --> Serialize["serialize()"]
    Serialize --> Bytes["Serialized bytes"]
    
    Bytes --> Deserialize["deserialize()"]
    Deserialize --> ProfileView2["DatasetProfileView"]
    
    ProfileView --> Write["_write()"]
    Write --> File["Profile file"]
    
    ProfileView --> Merge["merge()"]
    OtherView["Other ProfileView"] --> Merge
    Merge --> MergedView["Merged ProfileView"]
```

Sources:
- [python/whylogs/core/view/dataset_profile_view.py:50-476]()
- [python/tests/core/view/test_dataset_profile_view.py:41-70]()

### PreprocessedColumn

The `PreprocessedColumn` class plays a critical role in preprocessing data before metric calculation. It handles the conversion of various input formats into standardized internal representations that can be efficiently processed.

Key functionalities:
- Processing pandas Series, numpy arrays, lists, and scalar values
- Handling different data types (numeric, string, boolean, tensors)
- Tracking null and NaN values
- Organizing data into appropriate view types (NumpyView, PandasView, ListView)

```mermaid
classDiagram
    class PreprocessedColumn {
        +numpy: NumpyView
        +pandas: PandasView
        +list: ListView
        +null_count: int
        +len: int
        +apply(data)
        +_process_scalar_value(value)
        +_process_homogeneous_column(series)
    }
    
    class NumpyView {
        +ints: ndarray
        +floats: ndarray
        +strings: ndarray
        +iterables()
    }
    
    class PandasView {
        +strings: Series
        +tensors: Series
        +objs: Series
        +iterables()
    }
    
    class ListView {
        +ints: List[int]
        +floats: List[float]
        +strings: List[str]
        +tensors: List[ndarray]
        +objs: List[Any]
        +iterables()
    }
    
    PreprocessedColumn o-- NumpyView
    PreprocessedColumn o-- PandasView
    PreprocessedColumn o-- ListView
```

Sources:
- [python/whylogs/core/preprocessing.py:19-391]()
- [python/tests/core/test_preprocessing.py:28-777]()

### ResultSet

The `ResultSet` class serves as a container for profiling results. It can hold either a profile or a profile view and provides a consistent interface for interacting with them.

Key features:
- Managing both `DatasetProfile` and `DatasetProfileView` objects
- Supporting merging of multiple result sets
- Providing writer functionality for serialization
- Handling segmented profiles with `SegmentedResultSet`

```mermaid
classDiagram
    class ResultSet {
        <<abstract>>
        +view() : DatasetProfileView
        +profile() : DatasetProfile
        +metadata : Dict[str, str]
        +merge(other) : ResultSet
    }
    
    class ViewResultSet {
        +_view : DatasetProfileView
        +merge(other) : ViewResultSet
    }
    
    class ProfileResultSet {
        +_profile : DatasetProfile
        +merge(other) : ViewResultSet
    }
    
    class SegmentedResultSet {
        +_segments : Dict[str, Dict[Segment, Profile]]
        +_partitions : List[SegmentationPartition]
        +merge(other) : SegmentedResultSet
    }
    
    ResultSet <|-- ViewResultSet
    ResultSet <|-- ProfileResultSet
    ResultSet <|-- SegmentedResultSet
```

Sources:
- [python/whylogs/api/logger/result_set.py:139-580]()
- [python/tests/api/logger/test_logger.py:24-396]()

## Serialization and Deserialization

The Data Profiling Core includes robust serialization mechanisms to persist profiles and load them back. The serialization format uses Protocol Buffers to ensure efficient storage and compatibility.

### Serialization Process

```mermaid
flowchart TD
    Profile["DatasetProfile"] --> View["profile.view()"]
    View --> Serialize["view.serialize()"]
    Serialize --> WriteHeader["Write magic header<br>and dataset headers"]
    WriteHeader --> WriteColumns["Write column<br>metric components"]
    WriteColumns --> WriteOffset["Write offsets"]
    WriteOffset --> Bytes["Serialized bytes"]
    
    Bytes --> File["Write to file"]
    Bytes --> Pickle["Pickle serialization"]
```

### Deserialization Process

```mermaid
flowchart TD
    Input["Serialized bytes<br>or file"] --> ReadHeader["Read magic header<br>and validate"]
    ReadHeader --> ReadSegment["Read segment header"]
    ReadSegment --> ReadProfile["Read profile header"]
    ReadProfile --> ReadMetrics["Read metric components"]
    ReadMetrics --> Construct["Construct<br>DatasetProfileView"]
    
    File["Profile file"] --> ReadFile["DatasetProfileView.read()"]
    ReadFile --> ReadHeader
    
    Bytes["Serialized bytes"] --> Deserialize["DatasetProfileView.deserialize()"]
    Deserialize --> ReadHeader
```

Sources:
- [python/whylogs/core/view/dataset_profile_view.py:330-447]()
- [python/tests/core/view/test_dataset_profile_view.py:41-70]()

## Profile Merging

One of the key capabilities of the Data Profiling Core is the ability to merge multiple profiles. This allows for distributed processing and aggregation of statistics from different data batches.

```mermaid
flowchart TD
    Profile1["DatasetProfileView 1"] --> Merge["merge()"]
    Profile2["DatasetProfileView 2"] --> Merge
    Merge --> MergedColumns["Merge columns"]
    MergedColumns --> MergedMetrics["Merge metrics"]
    MergedMetrics --> MergedMetadata["Merge metadata"]
    MergedMetadata --> MergedProfile["Merged DatasetProfileView"]
    
    subgraph "Merge Process"
        MergedColumns
        MergedMetrics
        MergedMetadata
    end
```

### Merging Logic

- Column merging: Combines columns from both profiles
- Metric merging: Each metric has its own merge logic
- Timestamp handling: Takes the earliest timestamp between profiles
- Metadata merging: Combines metadata from both profiles

Sources:
- [python/whylogs/core/view/dataset_profile_view.py:110-183]()
- [python/tests/core/view/test_dataset_profile_view.py:79-221]()
- [python/whylogs/api/logger/result_set.py:22-116]()

## Integration with Other Components

The Data Profiling Core integrates with other components of the whylogs system, providing the foundation for more advanced features.

```mermaid
flowchart TD
    Core["Data Profiling Core"] --> Schema["Schema System"]
    Core --> Metrics["Metrics System"]
    Core --> Writers["Writers"]
    Core --> Viz["Visualizers"]
    
    Core --> Segmentation["Data Segmentation"]
    Core --> WhyLabs["WhyLabs Integration"]
    
    subgraph "Core Components"
        Schema
        Metrics
    end
    
    subgraph "Output Components"
        Writers
        Viz
        WhyLabs
    end
```

Sources:
- [python/whylogs/core/dataset_profile.py:26-292]()
- [python/whylogs/core/view/dataset_profile_view.py:50-476]()
- [python/whylogs/core/view/segmented_dataset_profile_view.py:37-242]()

## Data Structures

### Column Data Organization

The table below shows how different data types are organized within the `PreprocessedColumn` structure:

| Data Type | NumpyView | PandasView | ListView |
|-----------|-----------|------------|----------|
| Integer values | `ints` ndarray | - | `ints` list |
| Floating point values | `floats` ndarray | - | `floats` list |
| String values | `strings` ndarray | `strings` Series | `strings` list |
| Tensor values | - | `tensors` Series | `tensors` list |
| Other objects | - | `objs` Series | `objs` list |
| Boolean values | Counted only | Counted only | Counted only |
| Null values | Counted only | Counted only | Counted only |

Sources:
- [python/whylogs/core/preprocessing.py:19-391]()
- [python/tests/core/test_preprocessing.py:28-391]()

## Summary

The Data Profiling Core provides the essential components for profiling datasets in whylogs:

1. `DatasetProfile` - Collects and processes data into profiles
2. `DatasetProfileView` - Provides a serializable view of profiles
3. `PreprocessedColumn` - Standardizes input data for processing
4. `ResultSet` - Wraps profiling results for easier handling

These components work together to enable robust data profiling capabilities, forming the foundation for the entire whylogs system. For more detailed information about specific components, refer to the specialized pages for [Dataset Profiles and Views](#2.1) and the [Metrics System](#2.2).

---

