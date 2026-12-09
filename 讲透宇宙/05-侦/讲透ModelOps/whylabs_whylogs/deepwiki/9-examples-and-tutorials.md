<!-- source: DeepWiki mcp.deepwiki.com · repo whylabs/whylogs · page 9 Examples and Tutorials · fetched 2026-11-28 -->

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/docs/examples.md](python/docs/examples.md)
- [python/examples/README.md](python/examples/README.md)
- [python/examples/advanced/Basics_of_Custom_Performance_Metrics.ipynb](python/examples/advanced/Basics_of_Custom_Performance_Metrics.ipynb)
- [python/examples/advanced/Log_Rotation_for_Streaming_Data/Streaming_Data_with_Log_Rotation.ipynb](python/examples/advanced/Log_Rotation_for_Streaming_Data/Streaming_Data_with_Log_Rotation.ipynb)
- [python/examples/advanced/Transaction_Examples.ipynb](python/examples/advanced/Transaction_Examples.ipynb)
- [python/examples/basic/Getting_Started.ipynb](python/examples/basic/Getting_Started.ipynb)
- [python/examples/basic/Inspecting_Profiles.ipynb](python/examples/basic/Inspecting_Profiles.ipynb)
- [python/examples/basic/Logging_Different_Data.ipynb](python/examples/basic/Logging_Different_Data.ipynb)
- [python/examples/basic/Merging_Profiles.ipynb](python/examples/basic/Merging_Profiles.ipynb)
- [python/examples/basic/Notebook_Profile_Visualizer.ipynb](python/examples/basic/Notebook_Profile_Visualizer.ipynb)
- [python/examples/experimental/Condition_Validator_UDF.ipynb](python/examples/experimental/Condition_Validator_UDF.ipynb)
- [python/examples/integrations/Mlflow_Logging.ipynb](python/examples/integrations/Mlflow_Logging.ipynb)
- [python/examples/integrations/Pyspark_Profiling.ipynb](python/examples/integrations/Pyspark_Profiling.ipynb)
- [python/examples/integrations/kafka-example/Kafka_Example.ipynb](python/examples/integrations/kafka-example/Kafka_Example.ipynb)
- [python/examples/integrations/kafka-example/docker-compose.yaml](python/examples/integrations/kafka-example/docker-compose.yaml)
- [python/examples/tutorials/Monitoring_Embeddings.ipynb](python/examples/tutorials/Monitoring_Embeddings.ipynb)
- [python/test_notebooks/notebook_tests.py](python/test_notebooks/notebook_tests.py)

</details>



This page provides a guide to the practical examples and tutorials available in the whylogs library. These resources are designed to help users understand how to apply whylogs for various data profiling, monitoring, and validation scenarios. For information about the core concepts and architecture, see [Core Concepts](#1.1) and [System Architecture](#1.2).

## Overview of Example Categories

The whylogs repository includes examples organized into several categories, each addressing different use cases and complexity levels:

```mermaid
graph TD
    Root["whylogs Examples"] --> Basic["Basic Examples"]
    Root --> Integrations["Integrations"]
    Root --> Advanced["Advanced Examples"]
    Root --> Experimental["Experimental Features"]
    Root --> Benchmarks["Benchmarks"]
    Root --> Tutorials["Comprehensive Tutorials"]

    Basic --> B1["Getting Started"]
    Basic --> B2["Profile Visualization"]
    Basic --> B3["Data Logging"]
    Basic --> B4["Profile Inspection"]
    Basic --> B5["Schema Configuration"]
    Basic --> B6["Profile Merging"]

    Integrations --> I1["Framework Integrations<br>(PySpark, MLflow, etc.)"]
    Integrations --> I2["Storage Integrations<br>(S3, GCS, etc.)"]
    Integrations --> I3["Model Lifecycle Integrations<br>(BentoML, FastAPI, etc.)"]
    Integrations --> I4["WhyLabs Integration"]

    Advanced --> A1["Streaming Data with Log Rotation"]
    Advanced --> A2["Custom Metrics"]
    Advanced --> A3["Data Constraints"]
    Advanced --> A4["Image and Text Logging"]
    Advanced --> A5["Data Segmentation"]

    Experimental --> E1["Performance Estimation"]
    Experimental --> E2["Audio Monitoring"]
    Experimental --> E3["NLP Summarization"]
    Experimental --> E4["Embeddings Distance"]

    Tutorials --> T1["Data Validation for Spark"]
    Tutorials --> T2["Monitoring Embeddings"]
    Tutorials --> T3["Data Validation at Scale"]
```

Sources: [python/examples/README.md:6-126]()

## Basic Examples

The basic examples provide an introduction to whylogs' core functionality, helping you get started with data profiling and statistics.

### Getting Started

The "Getting Started" example demonstrates the foundational workflow:
1. Installing whylogs
2. Loading data into a Pandas DataFrame
3. Profiling data with `why.log()`
4. Analyzing the profile using `profile.view()`
5. Writing/reading profiles to/from disk

```python
import whylogs as why

results = why.log(df)
profile = results.profile()
prof_view = profile.view()
prof_df = prof_view.to_pandas()

# Write to disk
why.write(profile, "profile.bin")
# Read from disk
n_prof = why.read("profile.bin")
```

Sources: [python/examples/basic/Getting_Started.ipynb:141-145](), [python/examples/basic/Getting_Started.ipynb:397-428]()

### Profile Visualization

The "Profile Visualizer" demonstrates how to visualize and compare profiles to detect:
- Data drift between datasets
- Distribution shifts through histograms and bar charts
- Summary statistics of features

```python
from whylogs.viz import NotebookProfileVisualizer

visualization = NotebookProfileVisualizer()
visualization.set_profiles(target_profile_view=prof_view, reference_profile_view=prof_view_ref)

# Generate profile summary
visualization.profile_summary()

# Generate drift report
visualization.summary_drift_report()
```

Sources: [python/examples/basic/Notebook_Profile_Visualizer.ipynb:394-396]()

### Logging Different Data Types

This example shows various ways to log data, including:
- Pandas DataFrames
- Dictionaries
- JSON Objects
- Streaming data sources

The example demonstrates how different data types are tracked and what metrics are generated for each.

Sources: [python/examples/basic/Logging_Different_Data.ipynb:75-455]()

### Inspecting Profiles

The "Inspecting Profiles" example shows how to analyze the statistics generated by whylogs, including:
- Counters (samples, null values)
- Inferred types (integral, fractional, boolean, strings)
- Estimated cardinality
- Frequent items
- Distribution metrics (min, max, mean, median, etc.)

Sources: [python/examples/basic/Inspecting_Profiles.ipynb:87-520]()

### Profile Merging

The "Merging Profiles" example shows how to combine multiple profiles, which is useful when:
- Profiling data distributed across multiple files or nodes
- Working with datasets too large to fit in memory
- Combining profiles from different time periods

```python
# Create profiles from different datasets
results1 = why.log(batch1)
profile1 = results1.profile()
results2 = why.log(batch2)
profile2 = results2.profile()

# Merge profiles
view1 = profile1.view()
view2 = profile2.view()
merged_view = view1.merge(view2)
```

Sources: [python/examples/basic/Merging_Profiles.ipynb:87-421]()

## Integration Examples

The whylogs library provides integrations with various frameworks, storage solutions, and other tools, making it easy to incorporate data profiling into existing workflows.

The following diagram illustrates the main categories of integrations:

```mermaid
flowchart TD
    subgraph "Data Pipelines"
        SparkI["PySpark Integration"]
        BigQueryI["BigQuery Integration"]
        DaskI["Dask Integration"]
        KafkaI["Kafka Integration"]
    end

    subgraph "Model Lifecycle & Deployment"
        MLflowI["MLflow Integration"]
        AirflowI["Apache Airflow"]
        BentoMI["BentoML Integration"]
        FastAPIf["FastAPI Integration"]
        FlaskI["Flask Integration"]
    end

    subgraph "Storage Solutions"
        S3I["S3 Integration"]
        GCSI["GCS Integration"]
    end

    subgraph "WhyLabs Platform"
        WhyLabsW["Writing to WhyLabs"]
        RefProfiles["Reference Profiles"]
        PerfMetrics["Performance Metrics"]
        FeatureWeights["Feature Weights"]
    end

    User[("User")] --> |"1. Log Data"| whylogs
    whylogs --> |"2. Generate Profiles"| Profiles
    Profiles --> |"3. Stream to"| WhyLabsW
    Profiles --> |"3. Store in"| S3I
    Profiles --> |"3. Store in"| GCSI
    Profiles --> |"3. Visualize with"| MLflowI

    SparkI --> whylogs
    BigQueryI --> whylogs
    DaskI --> whylogs
    KafkaI --> whylogs
```

Sources: [python/examples/README.md:24-55]()

### Framework Integrations

#### PySpark Integration

The PySpark integration allows you to profile Spark DataFrames at scale:

```python
from whylogs.api.pyspark.experimental import collect_dataset_profile_view

dataset_profile_view = collect_dataset_profile_view(input_df=spark_dataframe)
```

This integration supports distributed computation of metrics, making it suitable for large-scale data profiling.

Sources: [python/examples/integrations/Pyspark_Profiling.ipynb:227-401]()

#### MLflow Integration

The MLflow integration enables you to log profiles to MLflow experiments:

```python
import whylogs as why
import mlflow

with mlflow.start_run() as run:
    # Log data with whylogs
    profile_result = why.log(df)
    profile_view = profile_result.view()
    
    # Log profile to MLflow
    profile_view.writer("mlflow").write()
```

This allows you to track data profiles alongside model metrics in your MLflow experiments.

Sources: [python/examples/integrations/Mlflow_Logging.ipynb:319-326]()

#### Kafka Integration

The Kafka integration demonstrates how to profile streaming data from Kafka topics:

```python
consumer = KafkaConsumer(bootstrap_servers='localhost:9092')
consumer.assign([TopicPartition('whylogs-stream', 0)])

rolling_logger = why.logger(mode="rolling", interval=10, base_name="profile")
```

Sources: [python/examples/integrations/kafka-example/Kafka_Example.ipynb:107-121]()

### WhyLabs Platform Integration

whylogs provides seamless integration with the WhyLabs platform for continuous monitoring:

- Writing profiles to WhyLabs
- Creating reference profiles
- Logging performance metrics (regression, classification, ranking)
- Writing feature weights/importance

```python
from whylogs.api.writer.whylabs import WhyLabsWriter

writer = WhyLabsWriter()
writer.write(profile_view)
```

For batch operations, transactions can be used:

```python
from whylogs.api.writer.whylabs_transaction_writer import WhyLabsTransactionWriter

writer = WhyLabsTransactionWriter()
writer.start_transaction()
writer.write(profile1)
writer.write(profile2)
writer.commit_transaction()
```

Sources: [python/examples/README.md:57-74](), [python/examples/advanced/Transaction_Examples.ipynb:39-108]()

## Advanced Examples

Advanced examples demonstrate more sophisticated use cases of whylogs, including handling streaming data, custom metrics, and specialized data types.

### Streaming Data with Log Rotation

The log rotation example shows how to profile continuous streams of data by automatically generating profiles at fixed intervals:

```python
rolling_logger = why.logger(
    mode="rolling", 
    interval=why.logging.TimeInterval.MINUTES,
    interval_multiplier=5,
    base_name="profile"
)

with rolling_logger:
    for data_batch in streaming_data:
        rolling_logger.log(data_batch)
```

This approach is useful for real-time monitoring of data streams without memory issues.

Sources: [python/examples/advanced/Log_Rotation_for_Streaming_Data/Streaming_Data_with_Log_Rotation.ipynb:171-176]()

### Monitoring Embeddings

For NLP and computer vision applications, the embeddings monitoring example shows how to:
1. Train a classifier
2. Calculate centroids for cluster topics
3. Track embeddings distance to centroids
4. Monitor tokens and predictions

```python
references, labels = PCACentroidsSelector(n_components=20).calculate_references(vectors_train, twenty_train.target)

# Create embedding metrics config
embedding_config = EmbeddingConfig(
    references=references, 
    reference_names=ref_labels,
    distance_function=DistanceFunction.EUCLIDEAN
)

# Add to schema
schema = DeclarativeSchema([
    MetricSpec(EmbeddingMetric, embedding_config),
    MetricSpec(BagOfWordsMetric)
])
```

Sources: [python/examples/tutorials/Monitoring_Embeddings.ipynb:195-250](), [python/examples/tutorials/Monitoring_Embeddings.ipynb:257-262]()

### Custom Performance Metrics

This example demonstrates how to create and use custom performance metrics beyond the standard ones:

```python
from whylogs.api.writer.whylabs import WhyLabsWriter

perf_metric_name = "custom_f1"
results = why.log({perf_metric_name: 0.875})

writer = WhyLabsWriter()
writer.write(results.view())
writer.tag_custom_performance_column(column=perf_metric_name)
```

Sources: [python/examples/advanced/Basics_of_Custom_Performance_Metrics.ipynb:92-99]()

### Condition Validators with UDFs

This example shows how to create condition validators using User-Defined Functions (UDFs):

```python
from whylogs.experimental.core.validators import condition_validator
from whylogs.experimental.core.udf_schema import udf_schema

def do_something_important(validator_name, condition_name, value, column_id=None):
    print(f"Validator: {validator_name}\n    Condition name {condition_name} failed for value {value}")

@condition_validator(["col1"], condition_name="less_than_four", actions=[do_something_important])
def lt_4(x):
    return x < 4

schema = udf_schema()
why.log(data, schema=schema)
```

Sources: [python/examples/experimental/Condition_Validator_UDF.ipynb:76-85]()

## Example Flow: From Basics to Advanced Applications

The following diagram illustrates the typical progression through whylogs examples, showing how concepts build upon each other:

```mermaid
graph TD
    A["Getting Started<br>Basic profiling and concepts"] --> B["Inspecting Profiles<br>Understanding metrics"]
    B --> C["Visualizing Profiles<br>Detecting data drift"]
    C --> D["Merging Profiles<br>Working with distributed data"]
    
    D --> E["Framework Integrations<br>PySpark, MLflow, etc."]
    D --> F["Advanced Features<br>Streaming, Custom Metrics"]
    
    E --> G["WhyLabs Integration<br>Continuous monitoring"]
    F --> G
    
    E --> H["End-to-End Tutorials<br>Comprehensive use cases"]
    F --> H
    G --> H
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
    style G fill:#f9f9f9,stroke:#333
    style H fill:#f9f9f9,stroke:#333
```

Sources: [python/examples/README.md:6-126](), [python/examples/basic/Getting_Started.ipynb:456-472]()

## Additional Resources

### Example Notebooks Location

All example notebooks are available in the whylogs repository:
- Basic examples: [python/examples/basic/](https://github.com/whylabs/whylogs/tree/mainline/python/examples/basic)
- Integrations: [python/examples/integrations/](https://github.com/whylabs/whylogs/tree/mainline/python/examples/integrations)
- Advanced examples: [python/examples/advanced/](https://github.com/whylabs/whylogs/tree/mainline/python/examples/advanced)
- Experimental features: [python/examples/experimental/](https://github.com/whylabs/whylogs/tree/mainline/python/examples/experimental)
- Tutorials: [python/examples/tutorials/](https://github.com/whylabs/whylogs/tree/mainline/python/examples/tutorials)

Sources: [python/examples/README.md:6-126](), [python/test_notebooks/notebook_tests.py:13-46]()

### Continuous Testing

The example notebooks are continuously tested to ensure they remain functional with the latest version of the library:

```python
pytest.mark.parametrize("notebook, venv_dir", zip(notebooks, venv_dirs))
def test_all_notebooks(notebook, venv_dir):
    # Setup: Create a virtual environment for the notebook
    os.makedirs(venv_dir, exist_ok=True)
    if not os.listdir(venv_dir):
        venv.create(venv_dir, with_pip=True)
    
    # Run notebook test
    pre_install_packages(notebook_path, venv_dir)
    run_notebook_test(notebook, venv_dir)
```

Sources: [python/test_notebooks/notebook_tests.py:109-130]()

### Community Support

For more help with whylogs examples and tutorials, you can join the whylogs community:
- [Community Slack](http://join.slack.whylabs.ai/)
- [GitHub Issues](https://github.com/whylabs/whylogs/issues)

Sources: [python/examples/README.md:124-126]()

---

