<!-- source: DeepWiki mcp.deepwiki.com · repo whylabs/whylogs · page 6 Integrations · fetched 2026-11-28 -->

# Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/examples/advanced/Log_Rotation_for_Streaming_Data/Streaming_Data_with_Log_Rotation.ipynb](python/examples/advanced/Log_Rotation_for_Streaming_Data/Streaming_Data_with_Log_Rotation.ipynb)
- [python/examples/basic/Getting_Started.ipynb](python/examples/basic/Getting_Started.ipynb)
- [python/examples/basic/Inspecting_Profiles.ipynb](python/examples/basic/Inspecting_Profiles.ipynb)
- [python/examples/basic/Logging_Different_Data.ipynb](python/examples/basic/Logging_Different_Data.ipynb)
- [python/examples/basic/Merging_Profiles.ipynb](python/examples/basic/Merging_Profiles.ipynb)
- [python/examples/basic/Notebook_Profile_Visualizer.ipynb](python/examples/basic/Notebook_Profile_Visualizer.ipynb)
- [python/examples/integrations/Mlflow_Logging.ipynb](python/examples/integrations/Mlflow_Logging.ipynb)
- [python/examples/integrations/Pyspark_Profiling.ipynb](python/examples/integrations/Pyspark_Profiling.ipynb)
- [python/tests/api/pyspark/experimental/test_profiler_function.py](python/tests/api/pyspark/experimental/test_profiler_function.py)
- [python/tests/core/view/test_column_profile.py](python/tests/core/view/test_column_profile.py)
- [python/whylogs/api/pyspark/experimental/__init__.py](python/whylogs/api/pyspark/experimental/__init__.py)
- [python/whylogs/api/pyspark/experimental/profiler.py](python/whylogs/api/pyspark/experimental/profiler.py)
- [python/whylogs/api/pyspark/experimental/segmented_profiler.py](python/whylogs/api/pyspark/experimental/segmented_profiler.py)
- [python/whylogs/api/whylabs/session/whylabs_client_cache.py](python/whylogs/api/whylabs/session/whylabs_client_cache.py)

</details>



This page documents the various integrations between whylogs and external systems, frameworks, and platforms. The integrations extend whylogs functionality, allowing users to profile data in distributed environments, track ML model metrics, and integrate with popular machine learning workflows.

For information about core whylogs concepts, see [Core Concepts](#1.1). For details on the whylogs API, see [Logging API](#3.1).

## Integration Overview

whylogs is designed to work seamlessly with various data processing frameworks and ML platforms. The following diagram illustrates the main integration points:

```mermaid
flowchart TD
    whylogs(["whylogs core"])
    
    subgraph "Big Data Frameworks"
        pyspark["PySpark"]
        bigquery["BigQuery"]
    end
    
    subgraph "ML Platforms"
        mlflow["MLflow"]
        featstore["Feature Stores"]
    end
    
    subgraph "Web Applications"
        flask["Flask"]
    end
    
    subgraph "Monitoring"
        whylabs["WhyLabs Platform"]
    end
    
    whylogs --> pyspark
    whylogs --> bigquery
    whylogs --> mlflow
    whylogs --> featstore
    whylogs --> flask
    whylogs --> whylabs
```

Sources: 
- [python/examples/basic/Getting_Started.ipynb:464-472]()
- [python/examples/integrations/Pyspark_Profiling.ipynb]()
- [python/examples/integrations/Mlflow_Logging.ipynb]()

## PySpark Integration

whylogs offers a powerful integration with Apache Spark through PySpark. This integration allows users to profile large distributed datasets directly within Spark jobs, leveraging Spark's distributed computing capabilities.

### Architecture

The PySpark integration uses Spark's `mapInPandas` and `applyInPandas` APIs to distribute data profiling across a Spark cluster, then aggregates the results.

```mermaid
sequenceDiagram
    participant User
    participant SparkDF["Spark DataFrame"]
    participant WhylogsProfiler["collect_dataset_profile_view()"]
    participant MapPandasFunc["whylogs_pandas_map_profiler()"]
    participant Aggregator["column_profile_bytes_aggregator()"]
    participant ProfileView["DatasetProfileView"]
    
    User->>SparkDF: input_df
    User->>WhylogsProfiler: collect_dataset_profile_view(input_df)
    
    Note over WhylogsProfiler: Handle vector columns if present
    
    WhylogsProfiler->>SparkDF: mapInPandas(whylogs_pandas_map_profiler)
    SparkDF-->>MapPandasFunc: Distribute dataframe partitions
    
    loop For each partition
        MapPandasFunc->>MapPandasFunc: why.log(input_df)
        MapPandasFunc->>MapPandasFunc: Extract column profiles
    end
    
    MapPandasFunc-->>SparkDF: Return column profiles
    
    SparkDF->>SparkDF: groupby(column_name)
    SparkDF->>Aggregator: applyInPandas(column_profile_bytes_aggregator)
    
    loop For each column group
        Aggregator->>Aggregator: Merge column profiles
    end
    
    Aggregator-->>SparkDF: Merged column profiles
    SparkDF-->>WhylogsProfiler: Collect results
    
    WhylogsProfiler->>WhylogsProfiler: Convert bytes to ColumnProfileView
    WhylogsProfiler->>ProfileView: Create DatasetProfileView
    
    ProfileView-->>User: Return dataset profile view
```

Sources: 
- [python/whylogs/api/pyspark/experimental/profiler.py:27-146]()
- [python/whylogs/api/pyspark/experimental/__init__.py:1-15]()

### Key Components

The PySpark integration consists of several key components:

```mermaid
classDiagram
    class collect_dataset_profile_view {
        +SparkDataFrame input_df
        +Optional[DatasetSchema] schema
        +Optional[datetime] dataset_timestamp
        +Optional[datetime] creation_timestamp
        +DatasetProfileView
    }
    
    class collect_column_profile_views {
        +SparkDataFrame input_df
        +Optional[DatasetSchema] schema
        +Dict[str, ColumnProfileView]
    }
    
    class whylogs_pandas_map_profiler {
        +Iterable[pd.DataFrame] pdf_iterator
        +Optional[DatasetSchema] schema
        +Iterable[pd.DataFrame]
    }
    
    class column_profile_bytes_aggregator {
        +Tuple[str] group_by_cols
        +pd.DataFrame profiles_df
        +pd.DataFrame
    }
    
    class collect_segmented_results {
        +SparkDataFrame input_df
        +DatasetSchema schema
        +Optional[datetime] dataset_timestamp
        +Optional[datetime] creation_timestamp
        +ResultSet
    }
    
    collect_dataset_profile_view --> collect_column_profile_views: uses
    collect_column_profile_views --> whylogs_pandas_map_profiler: uses
    collect_column_profile_views --> column_profile_bytes_aggregator: uses
```

Sources: 
- [python/whylogs/api/pyspark/experimental/profiler.py:27-146]()
- [python/whylogs/api/pyspark/experimental/segmented_profiler.py:46-165]()
- [python/tests/api/pyspark/experimental/test_profiler_function.py:129-322]()

### Usage Example

To profile a Spark DataFrame:

1. Import the necessary functions:
   ```python
   from whylogs.api.pyspark.experimental import collect_dataset_profile_view
   ```

2. Profile your Spark DataFrame:
   ```python
   profile_view = collect_dataset_profile_view(spark_dataframe)
   ```

3. Analyze the results:
   ```python
   # View profile as pandas DataFrame
   profile_df = profile_view.to_pandas()
   ```

For segmented profiling on a Spark DataFrame:

```python
from whylogs.api.pyspark.experimental import collect_segmented_results
segmented_results = collect_segmented_results(input_df=spark_dataframe, schema=segmented_schema)
```

Sources:
- [python/examples/integrations/Pyspark_Profiling.ipynb:228-231]()
- [python/examples/integrations/Pyspark_Profiling.ipynb:384-394]()
- [python/tests/api/pyspark/experimental/test_profiler_function.py:262-283]()

## MLflow Integration

whylogs integrates with MLflow to log statistical profiles alongside ML models and experiments. This integration allows data scientists to track data quality metrics alongside model performance.

```mermaid
flowchart TD
    profile["DatasetProfileView"]
    writer["MLflowWriter"]
    mlflow["MLflow"]
    
    subgraph "whylogs"
        log["why.log()"]
        profile
        writer
    end
    
    subgraph "MLflow Tracking"
        mlflow
        run["Run"]
        artifacts["Artifacts"]
    end
    
    data(["Input Data"]) --> log
    log --> profile
    profile --> writer
    writer --> mlflow
    mlflow --> run
    run --> artifacts
    
    classDef whylogs fill:#f5f5f5,stroke:#333
    classDef mlflow fill:#f5f5f5,stroke:#333
    
    class log,profile,writer whylogs
    class mlflow,run,artifacts mlflow
```

Sources:
- [python/examples/integrations/Mlflow_Logging.ipynb:313-326]()
- [python/examples/integrations/Mlflow_Logging.ipynb:267-275]()

### Usage Example

To use whylogs with MLflow:

1. Log your data with whylogs:
   ```python
   import whylogs as why
   profile_result = why.log(df)
   profile_view = profile_result.view()
   ```

2. Create an MLflow writer and write the profile:
   ```python
   writer = profile_view.writer("mlflow")
   writer.write()
   ```

Sources:
- [python/examples/integrations/Mlflow_Logging.ipynb:321-325]()
- [python/examples/basic/Getting_Started.ipynb:470]()

## WhyLabs Integration

whylogs has a tight integration with the WhyLabs platform, which provides monitoring, visualization, and alerting capabilities on top of whylogs profiles.

```mermaid
flowchart TD
    data(["Input Data"]) --> log["why.log()"]
    log --> profile["DatasetProfile"]
    profile --> view["DatasetProfileView"]
    view --> writer["WhyLabsWriter"]
    writer --> client["WhylabsClient"]
    client --> platform["WhyLabs Platform"]
    
    config["ClientCacheConfig"] --> client
    session["WhyLabsSession"] --> writer
    
    subgraph "whylogs Core"
        log
        profile
        view
    end
    
    subgraph "WhyLabs Integration"
        writer
        client
        config
        session
    end
```

Sources:
- [python/whylogs/api/whylabs/session/whylabs_client_cache.py:63-171]()
- [python/examples/basic/Getting_Started.ipynb:7-9]()

### Key Components

The WhyLabs integration leverages several key components:

- **WhyLabsSession**: Manages authentication and configuration for the WhyLabs platform
- **WhyLabsWriter**: Handles the uploading of profiles to WhyLabs
- **WhylabsClientCache**: Caches API clients to optimize performance

Sources:
- [python/whylogs/api/whylabs/session/whylabs_client_cache.py:63-171]()

## Other Integrations

whylogs also integrates with several other systems and frameworks:

| Integration | Description |
|-------------|-------------|
| Flask | Integration for profiling data in Flask web applications |
| Feature Stores | Integration with feature stores like feast |
| BigQuery | Profile data directly from Google BigQuery |
| Streaming systems | Support for streaming data with rolling loggers |

Sources:
- [python/examples/basic/Getting_Started.ipynb:464-472]()
- [python/examples/advanced/Log_Rotation_for_Streaming_Data/Streaming_Data_with_Log_Rotation.ipynb:19-43]()

### Streaming Data Integration

For streaming data, whylogs provides rolling loggers that automatically handle profile rotation at specified time intervals.

```mermaid
flowchart TD
    data(["Streaming Data"]) --> logger["TimedRollingLogger"]
    logger --> profile["DatasetProfile"]
    profile --> writer["Writer"]
    writer --> storage["Storage/Platform"]
    
    time["Time Interval"] --> logger
    config["Configuration"] --> logger
    
    subgraph "whylogs Rolling Logger"
        logger
        profile
    end
```

Sources:
- [python/examples/advanced/Log_Rotation_for_Streaming_Data/Streaming_Data_with_Log_Rotation.ipynb:34-42]()
- [python/examples/advanced/Log_Rotation_for_Streaming_Data/Streaming_Data_with_Log_Rotation.ipynb:170-177]()

## Additional Resources

For practical examples of using these integrations, refer to the following resources:

- PySpark Integration: [Pyspark_Profiling.ipynb](#6.1)
- Model Performance Metrics: [Model Performance Metrics](#6.2)
- Ranking Metrics: [Ranking Metrics](#6.3)

Sources:
- [python/examples/integrations/Pyspark_Profiling.ipynb]()
- [python/examples/basic/Getting_Started.ipynb:464-472]()

---

