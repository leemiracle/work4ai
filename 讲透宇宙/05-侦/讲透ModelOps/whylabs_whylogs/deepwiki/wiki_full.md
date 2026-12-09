# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/DEVELOPMENT.md](.github/DEVELOPMENT.md)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [python/.bumpversion.cfg](python/.bumpversion.cfg)
- [python/.pre-commit-config.yaml](python/.pre-commit-config.yaml)
- [python/Makefile](python/Makefile)
- [python/README.md](python/README.md)
- [python/docs/conf.py](python/docs/conf.py)
- [python/docs/features/writing.md](python/docs/features/writing.md)
- [python/docs/glossary.md](python/docs/glossary.md)
- [python/docs/support/faqs.md](python/docs/support/faqs.md)
- [python/docs/support/usage_statistics.rst](python/docs/support/usage_statistics.rst)
- [python/examples/advanced/Log_Rotation_for_Streaming_Data/Streaming_Data_with_Log_Rotation.ipynb](python/examples/advanced/Log_Rotation_for_Streaming_Data/Streaming_Data_with_Log_Rotation.ipynb)
- [python/examples/basic/Getting_Started.ipynb](python/examples/basic/Getting_Started.ipynb)
- [python/examples/basic/Inspecting_Profiles.ipynb](python/examples/basic/Inspecting_Profiles.ipynb)
- [python/examples/basic/Logging_Different_Data.ipynb](python/examples/basic/Logging_Different_Data.ipynb)
- [python/examples/basic/Merging_Profiles.ipynb](python/examples/basic/Merging_Profiles.ipynb)
- [python/examples/basic/Notebook_Profile_Visualizer.ipynb](python/examples/basic/Notebook_Profile_Visualizer.ipynb)
- [python/examples/integrations/Mlflow_Logging.ipynb](python/examples/integrations/Mlflow_Logging.ipynb)
- [python/examples/integrations/Pyspark_Profiling.ipynb](python/examples/integrations/Pyspark_Profiling.ipynb)
- [python/pyproject.toml](python/pyproject.toml)
- [python/tests/smoketest.py](python/tests/smoketest.py)

</details>



This document provides an introduction to whylogs, an open-source data logging library that captures statistical properties of datasets and ML models. whylogs enables users to generate statistical summaries called "profiles" that provide insights into data distribution, quality, and changes over time. This overview covers the core concepts, architecture, and key features of whylogs.

For information about integration with WhyLabs platform, see [WhyLabs Integration](#4).

## What is whylogs

whylogs is an open source library for logging any kind of data. With whylogs, users can generate summaries of their datasets (called _whylogs profiles_) which enable:

1. Tracking changes in datasets
2. Creating _data constraints_ to validate data quality
3. Visualizing key summary statistics about datasets

These capabilities support a variety of use cases for data scientists, machine learning engineers, and data engineers:

- Detecting data drift in model input features
- Detecting training-serving skew and concept drift
- Validating data quality in pipelines
- Performing exploratory data analysis on large datasets
- Tracking data distributions for ML experiments
- Enabling data auditing and governance

Sources: [python/README.md:37-53](), [python/examples/basic/Getting_Started.ipynb:29-35]()

## Core Architecture

whylogs is built around a few key architectural patterns that enable efficient and flexible data profiling:

```mermaid
graph TD
    A["Data Sources"] --> B["Logging API"]
    B --> C["DatasetProfile"]
    C --> D["Metrics System"]
    C --> E["DatasetProfileView"]
    E --> F["Writers"]
    E --> G["Visualizers"]
    H["Schema System"] --> B
    H --> D
    
    subgraph "Core Components"
        B
        C
        D
        E
    end
    
    subgraph "Input"
        A
    end
    
    subgraph "Output"
        F
        G
    end
    
    F --> I["WhyLabs"]
    F --> J["Local Storage"]
    F --> K["Cloud Storage"]
    
    L["Session Management"] --> I
```

Sources: [python/README.md:37-53](), [python/examples/basic/Getting_Started.ipynb:29-35]()

### Core Components

1. **Logging API**: The primary entry point for users, allowing data to be captured through functions like `why.log()`
2. **Dataset Profiles**: Statistical summaries of datasets that capture metrics about data
3. **Metrics System**: A collection of statistical metrics that track properties of data
4. **Schema System**: Configures which metrics to apply to which data types
5. **Writers**: Save profiles to various destinations like file systems or cloud storage
6. **Visualizers**: Generate visual representations of profiles for analysis

Sources: [python/README.md:90-115](), [python/docs/glossary.md:19-36]()

### Data Flow

This diagram shows how data flows through the whylogs system:

```mermaid
flowchart LR
    Input["Input Data\n(DataFrame/Dict/List)"] --> Preprocess["Preprocessing"]
    Preprocess --> |"PreprocessedColumn"| Metrics["Metric Calculation"]
    Metrics --> Profile["DatasetProfile"]
    Profile --> View["DatasetProfileView"]
    
    View --> Merge["Merge\nwith other profiles"]
    View --> Visualize["Visualize"]
    View --> Write["Write"]
    
    subgraph "Schema System"
        DatasetSchema["DatasetSchema"]
        DatasetSchema --> Preprocess
    end
    
    Write --> Local["Local File"]
    Write --> WhyLabs["WhyLabs"]
    Write --> Cloud["Cloud Storage"]
```

Sources: [python/examples/basic/Getting_Started.ipynb:131-135](), [python/examples/basic/Getting_Started.ipynb:357-362](), [python/examples/basic/Getting_Started.ipynb:396-399]()

## Core Concepts

### Profiles

whylogs profiles are the core of the whylogs library. They capture key statistical properties of data, such as:

1. **Distribution metrics**: Far beyond simple mean, median, and standard deviation measures
2. **Missing values**: Count and percentage of null or missing values
3. **Type counts**: Number of values of different data types
4. **Cardinality**: Estimated number of unique values in a column
5. **Frequent values**: Most commonly occurring values in string columns

whylogs profiles have three key properties:

1. **Efficient**: Profiles compactly represent dataset characteristics using statistical sketching algorithms
2. **Customizable**: The statistics collected can be configured based on data types and use cases
3. **Mergeable**: Profiles can be combined to form aggregates across time periods or data partitions

Sources: [python/README.md:90-115](), [python/examples/basic/Inspecting_Profiles.ipynb:19-32]()

### Metrics System

The metrics system is the heart of whylogs' profiling capabilities:

```mermaid
classDiagram
    class Metric {
        <<abstract>>
        +namespace: string
        +merge()
        +to_protobuf()
        +columnar_update()
        +to_summary_dict()
    }
    
    Metric <|-- DistributionMetric
    Metric <|-- CardinalityMetric
    Metric <|-- FrequentItemsMetric
    Metric <|-- TypeCountersMetric
    Metric <|-- ColumnCountsMetric
    
    class MetricComponent {
        <<abstract>>
        +to_protobuf()
        +from_protobuf()
    }
    
    MetricComponent <|-- KllComponent
    MetricComponent <|-- HllComponent
    MetricComponent <|-- FrequentStringsComponent
    
    DistributionMetric o-- KllComponent
    CardinalityMetric o-- HllComponent
    FrequentItemsMetric o-- FrequentStringsComponent
```

Common metrics tracked include:

| Metric Type | Purpose | Example Statistics |
|-------------|---------|-------------------|
| Distribution | Track value distributions | min, max, mean, quantiles |
| Cardinality | Estimate unique values | approximate count distinct |
| Type Counters | Track data types | counts of int, float, string, etc. |
| Column Counts | Basic counts | total, null, NaN |
| Frequent Items | Track common values | most frequent strings with counts |

Sources: [python/examples/basic/Inspecting_Profiles.ipynb:19-32](), [python/docs/glossary.md:45-50]()

### Schema System

The schema system defines which metrics to track for different types of data:

- **Dataset Schema**: Maps columns to data types and metrics
- **Schema Configuration**: Allows customizing metrics for specific columns
- **Default Metrics**: Predefined metrics applied to each data type

The schema system is crucial for optimizing profiling performance by only calculating relevant metrics for each data type.

Sources: [python/docs/glossary.md:34-36](), [python/examples/basic/Getting_Started.ipynb:369-374]()

## Key Features

### Simple API

whylogs provides a simple API for generating profiles:

```python
import whylogs as why
import pandas as pd

# Load data
df = pd.read_csv("path/to/file.csv")

# Generate profile
results = why.log(df)
profile = results.profile()

# View statistics
prof_view = profile.view()
prof_df = prof_view.to_pandas()
```

Sources: [python/examples/basic/Getting_Started.ipynb:141-144](), [python/examples/basic/Getting_Started.ipynb:357-362]()

### Profile Visualization

whylogs includes visualization capabilities for analyzing profiles and detecting data drift:

```mermaid
graph TD
    A["Profile Generation"] --> B["NotebookProfileVisualizer"]
    B --> C["Summary Reports"]
    B --> D["Drift Detection"]
    B --> E["Distribution Charts"]
    
    subgraph "Visualization Types"
        C
        D
        E
    end
    
    C --> C1["Profile Summary"]
    D --> D1["Summary Drift Report"]
    E --> E1["Histograms"]
    E --> E2["Distribution Charts"]
```

Visualizations help users:
- Compare distributions between reference and target datasets
- Detect data drift with built-in metrics
- Explore data quality issues through summary reports

Sources: [python/examples/basic/Notebook_Profile_Visualizer.ipynb:36-40](), [python/examples/basic/Notebook_Profile_Visualizer.ipynb:204-207](), [python/examples/basic/Notebook_Profile_Visualizer.ipynb:392-398]()

### Merging Profiles

One of the most powerful features of whylogs is the ability to merge profiles:

- **Distributed Processing**: Profile data in parallel and merge results
- **Time Aggregation**: Combine profiles from different time periods
- **Data Segmentation**: Merge profiles from different segments or partitions

This enables handling large datasets by processing chunks separately and combining results without loss of statistical accuracy.

Sources: [python/examples/basic/Merging_Profiles.ipynb:33-35](), [python/README.md:99-115]()

### Data Constraints

whylogs supports defining constraints on data to validate quality:

- **Numerical Constraints**: Range checks, statistical tests
- **Categorical Constraints**: Value set membership, cardinality limits
- **String Constraints**: Format validation, length requirements

Constraints can be used to:
- Fail tests or pipelines when data quality issues are detected
- Generate alerts for data drift or quality problems
- Create data quality reports

Sources: [python/README.md:167-186]()

### Streaming Data Support

For streaming use cases, whylogs offers specialized loggers:

- **Rolling Loggers**: Time-based profile generation
- **Process Rolling Loggers**: For multi-process streaming applications
- **Timed Rolling Loggers**: For interval-based logging

These enable monitoring of continuous data streams by automatically segmenting and profiling data at configurable intervals.

Sources: [python/examples/advanced/Log_Rotation_for_Streaming_Data/Streaming_Data_with_Log_Rotation.ipynb:19-25](), [python/examples/advanced/Log_Rotation_for_Streaming_Data/Streaming_Data_with_Log_Rotation.ipynb:34-42]()

## Integrations

whylogs integrates with numerous tools and platforms:

```mermaid
graph TD
    whylogs --> A["Data Storage"]
    whylogs --> B["ML Platforms"]
    whylogs --> C["Processing Frameworks"]
    whylogs --> D["Observability"]
    
    A --> A1["Local Files"]
    A --> A2["AWS S3"]
    A --> A3["Google Cloud Storage"]
    
    B --> B1["MLflow"]
    B --> B2["Feature Stores"]
    
    C --> C1["Apache Spark"]
    C --> C2["Apache Airflow"]
    
    D --> D1["WhyLabs Platform"]
```

Notable integrations include:
- **WhyLabs**: For ML observability and monitoring
- **Apache Spark**: For distributed profiling
- **MLflow**: For model lifecycle management
- **Cloud Storage**: AWS S3, Google Cloud Storage

Sources: [python/README.md:227-241](), [python/docs/features/writing.md:1-11](), [python/examples/integrations/Mlflow_Logging.ipynb:19-24](), [python/examples/integrations/Pyspark_Profiling.ipynb:19-25]()

## Supported Data Types

whylogs supports profiling various data types:

| Data Type | Support | Example Metrics |
|-----------|---------|-----------------|
| Tabular Data | ✅ | Distribution, cardinality, types |
| Image Data | ✅ | Image properties, histograms |
| Text Data | ✅ | Length, character types, frequent patterns |
| Embeddings | ✅ | Distance metrics, dimensionality |

Each data type has specialized metrics appropriate for the kind of data being profiled.

Sources: [python/README.md:215-226](), [python/examples/basic/Getting_Started.ipynb:368-374]()

## Performance Considerations

whylogs is designed for high performance with minimal overhead:

- Uses statistical sketching algorithms that are memory-efficient
- Single-pass algorithms avoid multiple scans of data
- Mergeable summaries enable parallel processing
- Scales with number of columns rather than number of rows

For large data volumes, benchmarks show compute overhead typically under 5% and often around 1%.

Sources: [python/README.md:247-258]()

## Development and Extension

whylogs is designed to be extensible:

- Custom metrics can be defined
- Schema system allows customization of tracking
- Writer system enables custom output destinations
- Integration points for various frameworks

Contributions to the project follow standard GitHub workflows with Poetry for dependency management.

Sources: [.github/DEVELOPMENT.md:1-20](), [.github/CONTRIBUTING.md:14-94]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/DEVELOPMENT.md](.github/DEVELOPMENT.md)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [proto/v0/v0_messages.proto](proto/v0/v0_messages.proto)
- [python/README.md](python/README.md)
- [python/docs/features/writing.md](python/docs/features/writing.md)
- [python/docs/glossary.md](python/docs/glossary.md)
- [python/docs/support/faqs.md](python/docs/support/faqs.md)
- [python/docs/support/usage_statistics.rst](python/docs/support/usage_statistics.rst)
- [python/examples/integrations/flask_streaming/extensions.py](python/examples/integrations/flask_streaming/extensions.py)
- [python/tests/core/test_model_performance_metrics.py](python/tests/core/test_model_performance_metrics.py)
- [python/tests/core/view/test_dataset_profile_view.py](python/tests/core/view/test_dataset_profile_view.py)
- [python/whylogs/api/logger/__init__.py](python/whylogs/api/logger/__init__.py)
- [python/whylogs/api/logger/result_set.py](python/whylogs/api/logger/result_set.py)
- [python/whylogs/core/dataset_profile.py](python/whylogs/core/dataset_profile.py)
- [python/whylogs/core/model_performance_metrics/confusion_matrix.py](python/whylogs/core/model_performance_metrics/confusion_matrix.py)
- [python/whylogs/core/model_performance_metrics/model_performance_metrics.py](python/whylogs/core/model_performance_metrics/model_performance_metrics.py)
- [python/whylogs/core/model_performance_metrics/regression_metrics.py](python/whylogs/core/model_performance_metrics/regression_metrics.py)
- [python/whylogs/core/view/dataset_profile_view.py](python/whylogs/core/view/dataset_profile_view.py)
- [python/whylogs/core/view/segmented_dataset_profile_view.py](python/whylogs/core/view/segmented_dataset_profile_view.py)

</details>



This page introduces the fundamental concepts and architecture of whylogs, the open standard for data logging. Understanding these core concepts is essential for effectively using whylogs to monitor, validate, and analyze your data and machine learning models. For information about system architecture, see [System Architecture](#1.2).

## What is whylogs?

whylogs is a data logging library that captures statistical properties of data flowing through your systems. Unlike traditional logging which captures application events, whylogs creates statistical summaries (called "profiles") of your datasets that enable:

1. Tracking changes in your data over time
2. Validating data quality through constraints
3. Visualizing key statistics about your datasets
4. Monitoring ML models in production

```mermaid
graph TD
    Data["Input Data"] --> Logger["whylogs Logger"]
    Logger --> Profile["DatasetProfile"]
    Profile --> View["DatasetProfileView"]
    View --> Writers["Writers"]
    View --> Visualizers["Visualizers"]
    View --> Constraints["Constraints"]
    
    Writers --> LocalStorage["Local Storage"]
    Writers --> CloudStorage["Cloud Storage"]
    Writers --> WhyLabs["WhyLabs Platform"]
    
    subgraph "Core Concepts"
        Logger
        Profile
        View
    end
```

Sources: [python/README.md:36-44](python/README.md:36-44), [python/whylogs/core/dataset_profile.py:26-41](python/whylogs/core/dataset_profile.py:26-41)

## Key Features

whylogs profiles have three distinctive properties that make them ideal for data logging:

### Efficiency

whylogs profiles efficiently describe datasets using streaming algorithms that process data in a single pass. This creates compact, high-fidelity representations of datasets regardless of size. Profiles are more representative of complete datasets than random sampling approaches.

### Customizability

The statistics that whylogs collects are configurable to meet specific needs. Different data types (numeric, categorical, text, images) can have different relevant metrics. This flexibility enables tracking of domain-specific metrics important to your use case.

### Mergeability

Profiles can be combined to form aggregate representations of data, one of whylogs' most powerful features. This enables:
- Distributed profiling across partitioned data
- Aggregating profiles across time periods
- Comparing profiles from different data sources

```mermaid
graph TD
    subgraph "Key Features"
        E["Efficiency"]
        C["Customizability"] 
        M["Mergeability"]
    end
    
    subgraph "Benefits"
        E --> E1["Single-pass algorithms"]
        E --> E2["Small memory footprint"]
        E --> E3["Scales to very large datasets"]
        
        C --> C1["Configurable metrics"]
        C --> C2["Custom data types"]
        C --> C3["Domain-specific statistics"]
        
        M --> M1["Distributed profiling"]
        M --> M2["Time-based aggregation"]
        M --> M3["Cross-source comparison"]
    end
```

Sources: [python/README.md:96-115](python/README.md:96-115)

## Core Components

### DatasetProfile and DatasetProfileView

The architecture of whylogs revolves around two primary classes:

1. **DatasetProfile**: The internal representation of profiling data that tracks statistics. It contains:
   - Column-level statistics in `ColumnProfile` objects
   - Dataset timestamps
   - Metadata
   - Optional model performance metrics

2. **DatasetProfileView**: A serializable, shareable representation of a profile that can be:
   - Merged with other views
   - Serialized to binary format
   - Deserialized from storage
   - Visualized or used for constraints

```mermaid
classDiagram
    class DatasetProfile {
        +Dict[str, ColumnProfile] _columns
        +datetime _dataset_timestamp
        +datetime _creation_timestamp
        +Dict[str, str] _metadata
        +track()
        +view()
        +add_metric()
        +add_model_performance_metrics()
    }
    
    class DatasetProfileView {
        +Dict[str, ColumnProfileView] _columns
        +datetime _dataset_timestamp
        +datetime _creation_timestamp
        +Dict[str, str] _metadata
        +merge()
        +serialize()
        +deserialize()
        +get_column()
    }
    
    DatasetProfile ..> DatasetProfileView : creates
```

Sources: [python/whylogs/core/dataset_profile.py:26-142](python/whylogs/core/dataset_profile.py:26-142), [python/whylogs/core/view/dataset_profile_view.py:50-143](python/whylogs/core/view/dataset_profile_view.py:50-143)

### Metrics System

The metrics system is the core of whylogs' profiling capabilities. Each metric tracks specific statistical properties of data.

```mermaid
classDiagram
    class Metric {
        <<abstract>>
        +namespace
        +merge()
        +to_protobuf()
        +columnar_update()
    }
    
    Metric <|-- DistributionMetric
    Metric <|-- CardinalityMetric
    Metric <|-- FrequentItemsMetric
    Metric <|-- TypeCountersMetric
    Metric <|-- ColumnCountsMetric
    
    class ColumnProfile {
        +Dict[str, Metric] _metrics
        +track_column()
        +add_metric()
    }
    
    ColumnProfile o-- Metric
```

Common metrics include:

| Metric Type | Purpose | Typical Use |
|-------------|---------|-------------|
| Distribution | Statistical distribution of values | Numeric columns |
| Cardinality | Count of unique values | Categorical columns |
| Frequent Items | Most common values | Text/categorical |
| Type Counters | Data type statistics | All columns |
| Column Counts | Count null, true, false values | All columns |

Sources: [python/whylogs/core/confusion_matrix.py:43-138](python/whylogs/core/model_performance_metrics/confusion_matrix.py:43-138), [python/whylogs/core/model_performance_metrics/regression_metrics.py:7-29](python/whylogs/core/model_performance_metrics/regression_metrics.py:7-29)

### Logging API

The logging API provides simple interfaces to log data and generate profiles:

```mermaid
graph TD
    subgraph "Logging API"
        A["why.log()"] --> B["why.log_classification_metrics()"]
        A --> C["why.log_regression_metrics()"]
        A --> D["why.logger()"]
        D --> E["TransientLogger"]
        D --> F["RollingLogger"]
    end
    
    A --> ResultSet["ResultSet"]
    ResultSet --> ProfileResultSet["ProfileResultSet"]
    ResultSet --> ViewResultSet["ViewResultSet"]
    ResultSet --> SegmentedResultSet["SegmentedResultSet"]
    
    ResultSet --> Writer["writer(type)"]
    Writer --> G["local"]
    Writer --> H["whylabs"]
    Writer --> I["s3"]
```

Sources: [python/whylogs/api/logger/__init__.py:40-86](python/whylogs/api/logger/__init__.py:40-86), [python/whylogs/api/logger/result_set.py:139-236](python/whylogs/api/logger/result_set.py:139-236)

## Data Flow

This diagram shows how data flows through the whylogs system:

```mermaid
sequenceDiagram
    participant User
    participant LogAPI as "Logging API (why.log())"
    participant Profile as "DatasetProfile"
    participant ColProf as "ColumnProfile"
    participant Metrics as "Metrics"
    participant View as "DatasetProfileView"
    participant Writer as "Writer"
    
    User->>LogAPI: why.log(dataframe)
    LogAPI->>Profile: Initialize/Update Profile
    
    loop For each column
        Profile->>ColProf: track_column(values)
        ColProf->>Metrics: columnar_update(data)
    end
    
    Profile->>View: view()
    
    User->>View: merge(other_view)
    
    User->>Writer: writer("destination").write()
    Writer-->>External: Upload serialized profile
```

Sources: [python/whylogs/api/logger/__init__.py:40-86](python/whylogs/api/logger/__init__.py:40-86), [python/whylogs/core/dataset_profile.py:26-114](python/whylogs/core/dataset_profile.py:26-114)

## Model Performance Metrics

whylogs includes specialized support for tracking machine learning model performance:

```mermaid
classDiagram
    class ModelPerformanceMetrics {
        +ConfusionMatrix confusion_matrix
        +RegressionMetrics regression_metrics
        +field_metadata
        +compute_confusion_matrix()
        +compute_regression_metrics()
    }
    
    class ConfusionMatrix {
        +List labels
        +Dict confusion_matrix
        +add()
        +merge()
    }
    
    class RegressionMetrics {
        +count
        +sum_abs_diff
        +sum_diff
        +sum2_diff
        +mean_absolute_error()
        +mean_squared_error()
        +root_mean_squared_error()
    }
    
    ModelPerformanceMetrics o-- ConfusionMatrix
    ModelPerformanceMetrics o-- RegressionMetrics
```

Sources: [python/whylogs/core/model_performance_metrics/model_performance_metrics.py:14-145](python/whylogs/core/model_performance_metrics/model_performance_metrics.py:14-145), [python/whylogs/core/model_performance_metrics/confusion_matrix.py:43-138](python/whylogs/core/model_performance_metrics/confusion_matrix.py:43-138), [python/whylogs/core/model_performance_metrics/regression_metrics.py:7-29](python/whylogs/core/model_performance_metrics/regression_metrics.py:7-29)

## Integration with WhyLabs

whylogs profiles can be integrated with WhyLabs, a SaaS platform for ML monitoring and observability:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Logger as "why.log()"
    participant Results as "ResultSet"
    participant Writer as "WhyLabsWriter"
    participant WhyLabs as "WhyLabs Platform"
    
    App->>Logger: log(data)
    Logger->>Results: Return profile results
    App->>Results: results.writer("whylabs")
    App->>Writer: write()
    Writer->>WhyLabs: Upload profile
    WhyLabs-->>Writer: Confirm upload
    Writer-->>App: Return result
```

Sources: [python/README.md:145-165](python/README.md:145-165), [python/docs/features/writing.md:1-12](python/docs/features/writing.md:1-12)

## Practical Usage

### Basic Logging

The simplest way to use whylogs is to log a dataset:

```python
import whylogs as why
import pandas as pd

df = pd.read_csv("path/to/file.csv")
results = why.log(df)
profile_view = results.view()
```

### Data Constraints

Constraints validate that your data meets expected criteria:

```python
from whylogs.core.constraints import Constraints, ConstraintsBuilder
from whylogs.core.constraints.factories import greater_than_number

profile_view = why.log(df).view()
builder = ConstraintsBuilder(profile_view)
builder.add_constraint(greater_than_number(column_name="col_name", number=0.15))

constraints = builder.build()
validation_report = constraints.report()
```

Sources: [python/README.md:167-186](python/README.md:167-186)

### Writers

Writers upload profiles to storage destinations:

| Writer | Purpose | Usage |
|--------|---------|-------|
| Local Writer | Write to local filesystem | `results.writer("local").write()` |
| S3 Writer | Upload to AWS S3 | `results.writer("s3").write()` |
| WhyLabs Writer | Send to WhyLabs platform | `results.writer("whylabs").write()` |

Sources: [python/docs/features/writing.md:1-12](python/docs/features/writing.md:1-12)

## Glossary of Terms

| Term | Definition |
|------|------------|
| Profile | A statistical summary of a dataset |
| DatasetProfile | In-memory representation of profiling statistics |
| DatasetProfileView | Serializable view of a profile |
| Metric | A statistical measure of a dataset property |
| Writer | Component that saves profiles to a destination |
| Constraint | A rule that validates data quality |

Sources: [python/docs/glossary.md:6-55](python/docs/glossary.md:6-55)

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proto/v0/v0_messages.proto](proto/v0/v0_messages.proto)
- [python/examples/experimental/whylogs_UDF_examples.ipynb](python/examples/experimental/whylogs_UDF_examples.ipynb)
- [python/examples/integrations/flask_streaming/extensions.py](python/examples/integrations/flask_streaming/extensions.py)
- [python/tests/core/metrics/test_column_metrics.py](python/tests/core/metrics/test_column_metrics.py)
- [python/tests/core/metrics/test_metrics.py](python/tests/core/metrics/test_metrics.py)
- [python/tests/core/test_declarative_schema.py](python/tests/core/test_declarative_schema.py)
- [python/tests/core/test_model_performance_metrics.py](python/tests/core/test_model_performance_metrics.py)
- [python/tests/core/test_performance.py](python/tests/core/test_performance.py)
- [python/tests/core/view/test_dataset_profile.py](python/tests/core/view/test_dataset_profile.py)
- [python/tests/core/view/test_dataset_profile_view.py](python/tests/core/view/test_dataset_profile_view.py)
- [python/tests/experimental/core/metrics/test_udf_metric.py](python/tests/experimental/core/metrics/test_udf_metric.py)
- [python/tests/experimental/core/test_udf_schema.py](python/tests/experimental/core/test_udf_schema.py)
- [python/tests/viz/utils/test_histogram_calculations.py](python/tests/viz/utils/test_histogram_calculations.py)
- [python/whylogs/api/logger/__init__.py](python/whylogs/api/logger/__init__.py)
- [python/whylogs/api/logger/result_set.py](python/whylogs/api/logger/result_set.py)
- [python/whylogs/core/dataset_profile.py](python/whylogs/core/dataset_profile.py)
- [python/whylogs/core/metrics/column_metrics.py](python/whylogs/core/metrics/column_metrics.py)
- [python/whylogs/core/metrics/metrics.py](python/whylogs/core/metrics/metrics.py)
- [python/whylogs/core/model_performance_metrics/confusion_matrix.py](python/whylogs/core/model_performance_metrics/confusion_matrix.py)
- [python/whylogs/core/model_performance_metrics/model_performance_metrics.py](python/whylogs/core/model_performance_metrics/model_performance_metrics.py)
- [python/whylogs/core/model_performance_metrics/regression_metrics.py](python/whylogs/core/model_performance_metrics/regression_metrics.py)
- [python/whylogs/core/resolvers.py](python/whylogs/core/resolvers.py)
- [python/whylogs/core/schema.py](python/whylogs/core/schema.py)
- [python/whylogs/core/view/dataset_profile_view.py](python/whylogs/core/view/dataset_profile_view.py)
- [python/whylogs/core/view/segmented_dataset_profile_view.py](python/whylogs/core/view/segmented_dataset_profile_view.py)
- [python/whylogs/experimental/core/metrics/udf_metric.py](python/whylogs/experimental/core/metrics/udf_metric.py)
- [python/whylogs/experimental/core/udf_schema.py](python/whylogs/experimental/core/udf_schema.py)

</details>



This document provides a technical overview of the whylogs system architecture, explaining the core components, their relationships, and how data flows through the system. It covers the fundamental design patterns that enable whylogs' data profiling capabilities, including the metrics system, schema-based resolution, and serialization mechanisms. For information about specific components like UDFs or constraints, see [User-Defined Functions](#7.1) or [Constraints and Validation](#7.2).

## Core Components Overview

The whylogs system is built around a modular architecture that separates data profiling from data persistence. This design enables flexible integration with various data processing systems while maintaining a consistent profiling approach.

```mermaid
graph TD
    subgraph "Input"
        A["Data Sources"] --> B["Logging API"]
    end
    
    subgraph "Core Components"
        B --> C["DatasetProfile"]
        C --> D["Metrics System"]
        C --> E["DatasetProfileView"]
        H["Schema System"] --> B
        H --> D
    end
    
    subgraph "Output"
        E --> F["Writers"]
        E --> G["Visualizers"]
    end
    
    F --> I["WhyLabs"]
    F --> J["Local Storage"]
    F --> K["Cloud Storage"]
```

**Diagram: High-level component architecture of whylogs**

Sources: [python/whylogs/core/dataset_profile.py:26-292](), [python/whylogs/core/view/dataset_profile_view.py:50-475](), [python/whylogs/api/logger/__init__.py:40-86]()

The architecture consists of these major components:

1. **Input Layer**: Accepts data from various sources through the logging API
2. **Core Components**: Processes data to generate statistical profiles
3. **Output Layer**: Serializes and exports profiles to various destinations

### Key Classes and Relationships

```mermaid
classDiagram
    class DatasetProfile {
        +track(obj, pandas, row)
        +view()
        +flush()
        +write()
    }
    
    class ColumnProfile {
        +track_column()
        +_track_datum()
        +view()
    }
    
    class DatasetProfileView {
        +get_column(name)
        +merge(other)
        +serialize()
        +to_pandas()
    }
    
    class ColumnProfileView {
        +get_metric(name)
        +merge(other)
    }
    
    class Metric {
        <<abstract>>
        +namespace
        +columnar_update(data)
        +merge(other)
        +to_summary_dict()
    }
    
    class DatasetSchema {
        +resolve()
        +get_col_names()
    }
    
    class Resolver {
        <<interface>>
        +resolve(name, why_type, column_schema)
    }
    
    class ResultSet {
        +view()
        +profile()
        +write()
    }
    
    DatasetProfile *-- "many" ColumnProfile
    DatasetProfile --> DatasetSchema
    DatasetProfile --> DatasetProfileView : "creates"
    ColumnProfile --> ColumnProfileView : "creates"
    ColumnProfile *-- "many" Metric
    ColumnProfileView *-- "many" Metric
    DatasetProfileView *-- "many" ColumnProfileView
    DatasetSchema --> Resolver : "uses"
    ResultSet --> DatasetProfileView : "contains"
```

**Diagram: Class relationships in whylogs**

Sources: [python/whylogs/core/dataset_profile.py:26-52](), [python/whylogs/core/view/dataset_profile_view.py:50-87](), [python/whylogs/core/metrics/metrics.py:86-153](), [python/whylogs/api/logger/result_set.py:139-185]()

## Data Flow Architecture

The following diagram illustrates how data flows through the whylogs system, from input through profiling to output:

```mermaid
sequenceDiagram
    participant User
    participant Logger as "Logger (TransientLogger)"
    participant ResultSet as "ResultSet"
    participant Profile as "DatasetProfile"
    participant Schema as "DatasetSchema"
    participant Metrics as "Metrics"
    participant View as "DatasetProfileView"
    participant Writer as "Writer"
    
    User->>Logger: log(data)
    Logger->>ResultSet: create
    Logger->>Profile: initialize
    Profile->>Schema: resolve(data)
    
    loop For each column
        Profile->>Metrics: columnar_update(data)
        Metrics-->>Profile: results
    end
    
    Profile->>View: view()
    View-->>ResultSet: store
    ResultSet-->>User: return
    
    opt Persist data
        User->>ResultSet: writer("type").write()
        ResultSet->>View: get_writables()
        View->>Writer: _write()
        Writer-->>User: status
    end
```

**Diagram: Data flow for profile generation**

Sources: [python/whylogs/api/logger/__init__.py:40-86](), [python/whylogs/core/dataset_profile.py:107-185](), [python/whylogs/api/logger/result_set.py:180-235]()

### Input Processing

When data enters the system through the `log()` function, it is processed as follows:

1. The logging API accepts various input formats (DataFrame, Dictionary, etc.)
2. Input data is passed to a `DatasetProfile` instance
3. The `DatasetSchema` determines what metrics to track for each column
4. For each column, the appropriate metrics are updated with the column data

### Profile Generation

Profile generation involves these key steps:

1. **Schema Resolution**: The system uses the schema to determine which metrics to track for each column
2. **Data Preprocessing**: Column data is preprocessed into a standardized format
3. **Metric Updates**: Each metric processes the data and updates its internal state
4. **View Creation**: A serializable view of the profile is created for export or persistence

```mermaid
flowchart LR
    subgraph "Input Stage"
        A["Raw Data"] --> B["Preprocessing"]
    end
    
    subgraph "Processing Stage"
        B --> C["Column Profiling"]
        C --> D["Metric Calculation"]
        D --> E["Profile Assembly"]
    end
    
    subgraph "Output Stage"
        E --> F["Profile View"]
        F --> G["Serialization"]
    end
    
    H["Schema System"] --> C
    I["Metric Definitions"] --> D
```

**Diagram: Profile generation process**

Sources: [python/whylogs/core/dataset_profile.py:122-146](), [python/whylogs/core/metrics/metrics.py:136-142]()

## Metrics System

The metrics system is the core of whylogs' profiling capabilities. It provides a flexible framework for tracking various statistics about datasets.

```mermaid
classDiagram
    class Metric {
        <<abstract>>
        +namespace: str
        +merge(other): Metric
        +columnar_update(data): OperationResult
        +to_summary_dict(): Dict
        +to_protobuf(): MetricMessage
    }
    
    class MetricComponent {
        <<abstract>>
        +to_protobuf()
        +from_protobuf()
    }
    
    Metric <|-- DistributionMetric
    Metric <|-- CardinalityMetric
    Metric <|-- FrequentItemsMetric
    Metric <|-- IntsMetric
    Metric <|-- TypeCountersMetric
    Metric <|-- ColumnCountsMetric
    
    MetricComponent <|-- KllComponent
    MetricComponent <|-- HllComponent
    MetricComponent <|-- IntegralComponent
    MetricComponent <|-- FractionalComponent
    
    DistributionMetric *-- KllComponent
    DistributionMetric *-- FractionalComponent
    CardinalityMetric *-- HllComponent
    IntsMetric *-- IntegralComponent
    TypeCountersMetric *-- IntegralComponent
    ColumnCountsMetric *-- IntegralComponent
```

**Diagram: Metrics system class hierarchy**

Sources: [python/whylogs/core/metrics/metrics.py:86-153](), [python/whylogs/core/metrics/metrics.py:167-431](), [python/whylogs/core/metrics/column_metrics.py:15-168]()

The metrics system is built around several key classes:

- **Metric**: Abstract base class that defines the interface for all metrics
- **MetricComponent**: Building blocks that implement specific statistical algorithms
- Specialized metrics:
  - **DistributionMetric**: Tracks distribution statistics (mean, variance, quantiles)
  - **CardinalityMetric**: Tracks unique value counts using HyperLogLog
  - **FrequentItemsMetric**: Tracks most frequent values 
  - **IntsMetric**: Tracks integer statistics (min, max)
  - **TypeCountersMetric**: Counts occurrences of different data types
  - **ColumnCountsMetric**: Tracks basic counts (null, NaN, total)

Each metric uses specialized components like KLL sketches (for distributions) and HyperLogLog sketches (for cardinality) to provide accurate approximations with low memory usage.

Sources: [python/whylogs/core/metrics/metrics.py:217-431](), [python/whylogs/core/metrics/column_metrics.py:15-168]()

## Schema System

The schema system determines which metrics to track for which columns, providing a flexible way to configure profiling behavior.

```mermaid
flowchart TD
    A["Input Data"] --> B["DatasetSchema"]
    B --> C{"For each column"}
    
    C --> D["ColumnSchema"]
    D --> E["Resolver"]
    
    E --> F{"Match by"}
    F --> G["Column Name"]
    F --> H["Column Type"]
    
    G --> I["Metrics"]
    H --> I
    
    I --> J["DistributionMetric"]
    I --> K["CardinalityMetric"]
    I --> L["FrequentItemsMetric"]
    I --> M["Other Metrics..."]
```

**Diagram: Schema resolution process**

Sources: [python/whylogs/core/schema.py:26-187](), [python/whylogs/core/resolvers.py:28-57]()

The schema system consists of these key components:

1. **DatasetSchema**: Defines the schema for the entire dataset
2. **ColumnSchema**: Defines the schema for a specific column
3. **Resolver**: Maps column name/type to metrics
4. **ResolverSpec**: Declarative definition of resolution rules

whylogs provides several built-in resolvers:

- **StandardResolver**: Default resolver with comprehensive metrics
- **LimitedTrackingResolver**: Lighter version without cardinality tracking
- **DeclarativeResolver**: Configurable resolver using ResolverSpecs

Sources: [python/whylogs/core/schema.py:26-187](), [python/whylogs/core/resolvers.py:38-94](), [python/whylogs/core/resolvers.py:143-184]()

## Serialization and Views

whylogs uses a view-based architecture for serialization, separating the mutable profiling logic from the immutable serialization format.

```mermaid
flowchart TD
    A["DatasetProfile"] --> B["DatasetProfileView"]
    B --> C{"Serialization Format"}
    
    C --> D["Binary Protobuf"]
    C --> E["Pandas DataFrame"]
    
    D --> F["File Storage"]
    D --> G["WhyLabs Platform"]
    
    E --> H["Visualization"]
    E --> I["Analysis"]
    
    B --> J["Merge with other profiles"]
```

**Diagram: Profile view and serialization**

Sources: [python/whylogs/core/view/dataset_profile_view.py:50-475](), [python/whylogs/core/dataset_profile.py:253-263]()

The serialization system provides:

1. **Profile Views**: Immutable snapshots of profiles optimized for serialization
2. **Binary Format**: Efficient Protocol Buffer format for storage and transmission
3. **Merge Capability**: Ability to combine multiple profiles (e.g., for streaming data)
4. **Pandas Integration**: Conversion to Pandas for analysis and visualization

Sources: [python/whylogs/core/view/dataset_profile_view.py:330-389](), [python/whylogs/core/view/dataset_profile_view.py:460-475]()

## Logging API and Result Handling

The whylogs logging API provides a simple interface to the profiling system, with support for different logging patterns.

```mermaid
classDiagram
    class Logger {
        <<interface>>
        +log(data): ResultSet
    }
    
    class ResultSet {
        +view(): DatasetProfileView
        +profile(): DatasetProfile
        +writer(type): Writer
    }
    
    class TransientLogger {
        +log(data): ResultSet
    }
    
    class TimedRollingLogger {
        +log(data): ResultSet
        +interval: str
    }
    
    class Writer {
        +write(profile)
    }
    
    Logger <|-- TransientLogger
    Logger <|-- TimedRollingLogger
    ResultSet --> Writer : uses
```

**Diagram: Logging API architecture**

Sources: [python/whylogs/api/logger/__init__.py:40-86](), [python/whylogs/api/logger/result_set.py:139-236]()

The logging system features:

1. **Unified Interface**: Common `log()` function for all data types
2. **Multiple Logger Types**:
   - **TransientLogger**: One-time profiling
   - **TimedRollingLogger**: Time-based profile rotation
3. **Result Set**: Container for profiling results
4. **Writer System**: Flexible output to different destinations

Sources: [python/whylogs/api/logger/__init__.py:332-348](), [python/whylogs/api/logger/result_set.py:139-236]()

## WhyLabs Integration

whylogs provides seamless integration with the WhyLabs platform for advanced monitoring and visualization.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant WhyLogs as "whylogs"
    participant Session as "WhyLabsSession"
    participant Writer as "WhyLabsWriter"
    participant Client as "WhyLabsClient"
    participant WhyLabs as "WhyLabs Platform"
    
    App->>WhyLogs: log(data)
    WhyLogs->>WhyLogs: generate profile
    App->>Session: get_or_create()
    Session->>App: session
    App->>WhyLogs: results.writer("whylabs")
    WhyLogs->>Writer: create writer
    App->>Writer: write(profile)
    
    Writer->>Client: upload profile
    Client->>WhyLabs: get upload URL
    WhyLabs-->>Client: return URL
    Client->>WhyLabs: upload profile data
    WhyLabs-->>Client: confirm upload
    Client-->>Writer: return status
    Writer-->>App: return result
```

**Diagram: WhyLabs integration flow**

The WhyLabs integration includes:

1. **Session Management**: Authentication and configuration for WhyLabs
2. **WhyLabsWriter**: Specialized writer for uploading profiles to WhyLabs
3. **Batching Support**: Efficient uploading of multiple profiles
4. **Reference Profiles**: Support for model monitoring with reference profiles

Sources: [python/whylogs/api/logger/result_set.py:139-236](), [python/whylogs/core/view/dataset_profile_view.py:194-236]()

## Extension Mechanisms

whylogs provides several extension mechanisms to customize its behavior.

### User-Defined Functions (UDFs)

whylogs supports UDFs for extending its capabilities:

1. **Dataset UDFs**: Create new columns from existing ones
2. **Type UDFs**: Apply functions to columns of specific types
3. **Metric UDFs**: Define custom metrics for tracking

```mermaid
flowchart TD
    A["Input Data"] --> B["UdfSchema"]
    B --> C["Apply UDFs"]
    C --> D["Transform Data"]
    D --> E["Profile Original + Derived Data"]
    
    F["register_dataset_udf"] --> B
    G["register_type_udf"] --> B
    H["register_metric_udf"] --> B
```

**Diagram: UDF processing flow**

Sources: [python/whylogs/experimental/core/udf_schema.py:165-263](), [python/whylogs/experimental/core/udf_schema.py:319-342]()

### Custom Metrics

whylogs allows the definition of custom metrics:

1. **Custom Metric Classes**: Extend the `Metric` base class
2. **Metric Components**: Create specialized components for tracking statistics
3. **Declarative Schema**: Add custom metrics to specific columns

Sources: [python/whylogs/core/metrics/metrics.py:59-63](), [python/whylogs/core/metrics/metrics.py:641-666]()

## System Requirements and Performance Considerations

The whylogs architecture is designed to be efficient in terms of memory usage and performance:

1. **Sketching Algorithms**: Uses approximation algorithms that scale sub-linearly with data size
2. **Incremental Processing**: Processes one row at a time, with constant memory usage
3. **Merge Capability**: Supports distributed processing by merging partial profiles
4. **Configurable Resolution**: Can adjust metric resolution to balance accuracy and performance

Sources: [python/whylogs/core/metrics/metrics.py:217-431](), [python/tests/core/test_performance.py:44-46]()

## Conclusion

The whylogs system architecture provides a flexible, extensible framework for data profiling. Its modular design separates concerns like data processing, metric calculation, and serialization, making it adaptable to various data processing environments and use cases.

The key architectural strengths include:

1. **Separation of Profiles and Views**: Clear distinction between mutable profiles and immutable views
2. **Extensible Metrics System**: Easily add new metrics or customize existing ones
3. **Schema-Driven Configuration**: Declarative specification of profiling behavior
4. **Efficient Serialization**: Compact binary format for storage and transmission
5. **Multiple Integration Points**: Easy integration with various data processing frameworks

This architecture enables whylogs to efficiently profile data at scale while providing rich statistical information for monitoring and analysis.

---

# Page: Data Profiling Core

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

# Page: Dataset Profiles and Views

# Dataset Profiles and Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/tests/core/metrics/test_condition_count.py](python/tests/core/metrics/test_condition_count.py)
- [python/tests/core/metrics/test_custom_deserialization.py](python/tests/core/metrics/test_custom_deserialization.py)
- [python/tests/core/view/test_dataset_profile_view.py](python/tests/core/view/test_dataset_profile_view.py)
- [python/whylogs/api/logger/result_set.py](python/whylogs/api/logger/result_set.py)
- [python/whylogs/core/dataset_profile.py](python/whylogs/core/dataset_profile.py)
- [python/whylogs/core/metric_getters.py](python/whylogs/core/metric_getters.py)
- [python/whylogs/core/metrics/condition_count_metric.py](python/whylogs/core/metrics/condition_count_metric.py)
- [python/whylogs/core/predicate_parser.py](python/whylogs/core/predicate_parser.py)
- [python/whylogs/core/relations.py](python/whylogs/core/relations.py)
- [python/whylogs/core/view/column_profile_view.py](python/whylogs/core/view/column_profile_view.py)
- [python/whylogs/core/view/dataset_profile_view.py](python/whylogs/core/view/dataset_profile_view.py)
- [python/whylogs/core/view/segmented_dataset_profile_view.py](python/whylogs/core/view/segmented_dataset_profile_view.py)

</details>



This document explains the core components in whylogs for data profiling: `DatasetProfile` and `DatasetProfileView`. These classes are central to whylogs' ability to collect, process, and serialize statistical information about datasets. For information about the metrics that are calculated within profiles, see [Metrics System](#2.2).

## Component Architecture

The following diagram illustrates the relationship between the core profile components:

```mermaid
classDiagram
    class DatasetProfile {
        -Dict~str, ColumnProfile~ _columns
        -DatasetSchema _schema
        -datetime _dataset_timestamp
        -datetime _creation_timestamp
        -Dict~str, Metric~ _metrics
        -Dict~str, str~ _metadata
        -bool _is_active
        -int _track_count
        +track(obj, pandas, row)
        +view() DatasetProfileView
        +add_metric(col_name, metric)
        +add_dataset_metric(name, metric)
        +add_model_performance_metrics(metric)
        +flush()
    }
    
    class DatasetProfileView {
        -Dict~str, ColumnProfileView~ _columns
        -datetime _dataset_timestamp
        -datetime _creation_timestamp
        -Dict~str, Any~ _metrics
        -Dict~str, str~ _metadata
        +merge(other) DatasetProfileView
        +get_column(col_name) ColumnProfileView
        +get_columns() Dict~str, ColumnProfileView~
        +serialize() bytes
        +deserialize(data) DatasetProfileView
        +to_pandas() DataFrame
    }
    
    class ColumnProfile {
        -str name
        -ColumnSchema schema
        -Dict~str, Metric~ _metrics
        +track_datum(datum)
        +track_column(column)
        +add_metric(metric)
        +view() ColumnProfileView
    }
    
    class ColumnProfileView {
        -Dict~str, Metric~ _metrics
        -int _success_count
        -int _failure_count
        +merge(other) ColumnProfileView
        +get_metric(m_name) Metric
        +to_summary_dict() Dict
        +to_protobuf() ColumnMessage
    }
    
    DatasetProfile "1" --> "*" ColumnProfile: contains
    DatasetProfileView "1" --> "*" ColumnProfileView: contains
    DatasetProfile ..> DatasetProfileView: generates via view()
    ColumnProfile ..> ColumnProfileView: generates via view()
```

Sources: [python/whylogs/core/dataset_profile.py](), [python/whylogs/core/view/dataset_profile_view.py](), [python/whylogs/core/view/column_profile_view.py]()

## DatasetProfile

The `DatasetProfile` class represents an active profiling session that collects statistics about a dataset. It's the primary entry point for data profiling in whylogs.

### Attributes

- `_columns`: Dictionary mapping column names to `ColumnProfile` objects
- `_schema`: `DatasetSchema` that defines the data types and resolution strategy
- `_dataset_timestamp`: Timestamp representing when the dataset was generated
- `_creation_timestamp`: Timestamp when the profile was created
- `_metrics`: Dictionary of dataset-level metrics
- `_metadata`: Dictionary of key-value metadata
- `_is_active`: Boolean indicating if the profile is currently tracking data
- `_track_count`: Counter for how many times track() has been called

Sources: [python/whylogs/core/dataset_profile.py:42-62]()

### Core Methods

#### track

The `track` method processes input data and updates the profile statistics:

```python
def track(self, obj=None, *, pandas=None, row=None, execute_udfs=True) -> None:
```

This method:
1. Sets `_is_active` to True
2. Increments the track count
3. Delegates to `_do_track` for actual processing
4. Resolves the schema if needed
5. Updates column profiles with the data

Sources: [python/whylogs/core/dataset_profile.py:107-120](), [python/whylogs/core/dataset_profile.py:122-185]()

#### view

The `view` method generates a DatasetProfileView from the current state:

```python
def view(self) -> DatasetProfileView:
```

This method:
1. Creates a view for each column profile
2. Constructs a DatasetProfileView with the column views and metadata

Sources: [python/whylogs/core/dataset_profile.py:253-263]()

#### add_metric

Adds a metric to a specific column:

```python
def add_metric(self, col_name: str, metric: Metric) -> None:
```

Sources: [python/whylogs/core/dataset_profile.py:90-93]()

#### add_dataset_metric

Adds a dataset-level metric:

```python
def add_dataset_metric(self, name: str, metric: Metric) -> None:
```

Sources: [python/whylogs/core/dataset_profile.py:95-96]()

#### add_model_performance_metrics

Adds model performance metrics to the profile:

```python
def add_model_performance_metrics(self, metric: ModelPerformanceMetrics) -> None:
```

Sources: [python/whylogs/core/dataset_profile.py:98-99]()

## DatasetProfileView

The `DatasetProfileView` class represents a read-only, serializable snapshot of a dataset profile. It's designed for storage, transport, and analysis of profile data.

### Attributes

- `_columns`: Dictionary mapping column names to `ColumnProfileView` objects
- `_dataset_timestamp`: Timestamp representing when the dataset was generated
- `_creation_timestamp`: Timestamp when the profile was created
- `_metrics`: Dictionary of dataset-level metrics
- `_metadata`: Dictionary of key-value metadata

Sources: [python/whylogs/core/view/dataset_profile_view.py:50-70]()

### Core Methods

#### merge

The `merge` method combines this profile view with another:

```python
def merge(self, other: "DatasetProfileView") -> "DatasetProfileView":
```

This method:
1. Merges columns from both views
2. Merges dataset-level metrics
3. Combines metadata
4. Returns a new DatasetProfileView with the merged data
5. Uses the earliest timestamps from both views

Sources: [python/whylogs/core/view/dataset_profile_view.py:172-183]()

#### get_column / get_columns

Retrieve specific or all column profile views:

```python
def get_column(self, col_name: str) -> Optional[ColumnProfileView]:
def get_columns(self, col_names: Optional[List[str]] = None) -> Dict[str, ColumnProfileView]:
```

Sources: [python/whylogs/core/view/dataset_profile_view.py:185-192]()

#### serialize / deserialize

Methods for binary serialization and deserialization:

```python
def serialize(self) -> bytes:
@classmethod
def deserialize(cls, data: bytes) -> "DatasetProfileView":
```

Sources: [python/whylogs/core/view/dataset_profile_view.py:330-345]()

#### to_pandas

Converts the profile view to a pandas DataFrame for analysis:

```python
def to_pandas(self, column_metric: Optional[str] = None, cfg: Optional[SummaryConfig] = None) -> pd.DataFrame:
```

Sources: [python/whylogs/core/view/dataset_profile_view.py:461-475]()

#### zero

Creates an empty profile view:

```python
@classmethod
def zero(cls) -> "DatasetProfileView":
```

Sources: [python/whylogs/core/view/dataset_profile_view.py:336-338]()

## Serialization Format

DatasetProfileView uses a binary serialization format with Protocol Buffers:

```mermaid
graph TD
    File["Binary File"] --> Header["Magic Header 'WHY1'"]
    Header --> SegmentHeader["DatasetSegmentHeader"]
    SegmentHeader --> DatasetHeader["DatasetProfileHeader"]
    DatasetHeader --> Properties["DatasetProperties\n- dataset_timestamp\n- creation_timestamp\n- metadata\n- tags"]
    DatasetHeader --> ColumnOffsets["ColumnOffsets\n- map of column names to offsets"]
    DatasetHeader --> IndexedMetricPaths["IndexedMetricPaths\n- map of metric indices to names"]
    DatasetHeader --> ColumnChunks["Column Chunks\n- serialized metric components"]
    
    subgraph "Column Chunk"
        ChunkHeader["ChunkHeader\n- type\n- length"]
        ChunkMessage["ChunkMessage\n- metric components"]
    end
    
    ColumnChunks --> ChunkHeader
    ChunkHeader --> ChunkMessage
```

Sources: [python/whylogs/core/view/dataset_profile_view.py:264-328](), [python/whylogs/core/view/dataset_profile_view.py:353-436]()

## Data Flow

The following sequence diagram illustrates the typical flow of data through profiles and views:

```mermaid
sequenceDiagram
    participant App as Application Code
    participant DP as DatasetProfile
    participant CP as ColumnProfiles
    participant DPV as DatasetProfileView
    participant CPV as ColumnProfileViews
    participant Storage as Storage/WhyLabs
    
    App->>DP: Create profile
    App->>DP: track(data)
    DP->>CP: Update column statistics
    App->>DP: view()
    DP->>CP: view()
    CP->>CPV: Create column views
    DP->>DPV: Create profile view with column views
    
    Note over DPV: Profile view is immutable
    
    App->>DPV: serialize()
    DPV->>Storage: Write serialized view
    App->>DPV: merge(other_view)
    DPV->>DPV: Create merged view
```

Sources: [python/whylogs/core/dataset_profile.py:253-263](), [python/whylogs/core/view/dataset_profile_view.py:172-183]()

## Common Operations

### Creating and Using Profiles

```python
# Create a profile and track data
profile = DatasetProfile(schema=schema)
profile.track(pandas=df)  # Track DataFrame
profile.track(row=row_data)  # Track row data

# Generate a view
profile_view = profile.view()

# Create an empty "zero" view
zero_view = DatasetProfileView.zero()
```

### Merging Profile Views

```python
# Merge multiple views
merged_view = profile_view1.merge(profile_view2)
```

When merging profiles:
- The earliest timestamps are used for both creation_timestamp and dataset_timestamp
- Column metrics are merged using their specific merge logic
- All columns from both profiles are included
- Metadata is combined

Sources: [python/whylogs/core/view/dataset_profile_view.py:172-183](), [python/tests/core/view/test_dataset_profile_view.py:167-169]()

### Serialization/Deserialization

```python
# Serialize to bytes
serialized_data = profile_view.serialize()

# Deserialize from bytes
deserialized_view = DatasetProfileView.deserialize(serialized_data)

# Write to file
profile_view._write(path="/path/to/dir", filename="profile.bin")

# Read from file
loaded_view = DatasetProfileView.read("/path/to/dir/profile.bin")
```

Sources: [python/whylogs/core/view/dataset_profile_view.py:330-350]()

### Working with Column Data

```python
# Get a specific column
column_view = profile_view.get_column("column_name")

# Get all columns
columns = profile_view.get_columns()

# Get a specific metric from a column
metric = column_view.get_metric("metric_name")

# Convert to pandas for analysis
df = profile_view.to_pandas()
```

Sources: [python/whylogs/core/view/dataset_profile_view.py:185-192](), [python/whylogs/core/view/column_profile_view.py:64-83]()

## Integration with Other Components

DatasetProfile and DatasetProfileView integrate with several other components in the whylogs ecosystem:

### ResultSet

`ResultSet` is a wrapper around profiles/views that provides additional functionality:

```python
# Create a profile result set
profile_result = ProfileResultSet(profile)

# Create a view result set
view_result = ViewResultSet(profile_view)
```

Sources: [python/whylogs/api/logger/result_set.py:139-307]()

### SegmentedDatasetProfileView

For segmented data profiling, whylogs provides a specialized view:

```python
# Create a segmented profile view
segmented_view = SegmentedDatasetProfileView(
    profile_view=profile_view,
    segment=segment,
    partition=partition
)
```

Sources: [python/whylogs/core/view/segmented_dataset_profile_view.py:37-75]()

### Model Performance Metrics

DatasetProfile and DatasetProfileView support model performance metrics:

```python
# Get model performance metrics
perf_metrics = profile_view.model_performance_metrics

# Add model performance metrics
profile.add_model_performance_metrics(metrics)
profile_view.model_performance_metrics = metrics
```

Sources: [python/whylogs/core/dataset_profile.py:98-105](), [python/whylogs/core/view/dataset_profile_view.py:93-108]()

## Summary

Dataset Profiles and Views are fundamental components in the whylogs system:

- `DatasetProfile` is an active profiling session that collects and updates statistics
- `DatasetProfileView` is a read-only, serializable snapshot for storage and analysis
- Together they enable efficient profiling, persistence, and analysis of dataset statistics
- They integrate with other components like ResultSet, SegmentedDatasetProfileView, and WhyLabs for a complete data profiling and monitoring solution

Sources: [python/whylogs/core/dataset_profile.py](), [python/whylogs/core/view/dataset_profile_view.py]()

---

# Page: Metrics System

# Metrics System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/examples/advanced/String_Tracking.ipynb](python/examples/advanced/String_Tracking.ipynb)
- [python/tests/core/metrics/test_column_metrics.py](python/tests/core/metrics/test_column_metrics.py)
- [python/tests/core/metrics/test_compound_metric.py](python/tests/core/metrics/test_compound_metric.py)
- [python/tests/core/metrics/test_condition_count.py](python/tests/core/metrics/test_condition_count.py)
- [python/tests/core/metrics/test_custom_deserialization.py](python/tests/core/metrics/test_custom_deserialization.py)
- [python/tests/core/metrics/test_metrics.py](python/tests/core/metrics/test_metrics.py)
- [python/tests/core/metrics/test_unicode_range.py](python/tests/core/metrics/test_unicode_range.py)
- [python/tests/core/test_performance.py](python/tests/core/test_performance.py)
- [python/tests/core/view/test_dataset_profile.py](python/tests/core/view/test_dataset_profile.py)
- [python/tests/viz/utils/test_histogram_calculations.py](python/tests/viz/utils/test_histogram_calculations.py)
- [python/whylogs/core/metric_getters.py](python/whylogs/core/metric_getters.py)
- [python/whylogs/core/metrics/__init__.py](python/whylogs/core/metrics/__init__.py)
- [python/whylogs/core/metrics/column_metrics.py](python/whylogs/core/metrics/column_metrics.py)
- [python/whylogs/core/metrics/compound_metric.py](python/whylogs/core/metrics/compound_metric.py)
- [python/whylogs/core/metrics/condition_count_metric.py](python/whylogs/core/metrics/condition_count_metric.py)
- [python/whylogs/core/metrics/metrics.py](python/whylogs/core/metrics/metrics.py)
- [python/whylogs/core/metrics/unicode_range.py](python/whylogs/core/metrics/unicode_range.py)
- [python/whylogs/core/predicate_parser.py](python/whylogs/core/predicate_parser.py)
- [python/whylogs/core/relations.py](python/whylogs/core/relations.py)
- [python/whylogs/core/view/column_profile_view.py](python/whylogs/core/view/column_profile_view.py)

</details>



The Metrics System forms the foundation of whylogs' data profiling capabilities, providing a standardized framework for computing, tracking, and serializing statistical measures across diverse data types. This document explains the architecture, built-in metrics, and extension mechanisms of the metrics system.

For information about how metrics fit into dataset profiles, see [Dataset Profiles and Views](#2.1). For customizing which metrics are applied to which data elements, see [Schema System](#2.3).

## Architecture

The metrics system is built on an abstract `Metric` base class that establishes a consistent interface for all metric implementations. This architecture enables metrics to be composed, merged, and serialized in a uniform way.

```mermaid
classDiagram
    class Metric {
        <<abstract>>
        +namespace: str
        +merge(other): Metric
        +to_protobuf(): MetricMessage
        +columnar_update(data): OperationResult
        +to_summary_dict(): Dict
        +zero(): Metric
    }
    
    class MetricComponent {
        <<abstract>>
        +to_protobuf(): MetricComponentMessage
        +from_protobuf(): MetricComponent
    }
    
    Metric <|-- "DistributionMetric"
    Metric <|-- "CardinalityMetric"
    Metric <|-- "FrequentItemsMetric"
    Metric <|-- "IntsMetric"
    Metric <|-- "TypeCountersMetric"
    Metric <|-- "ColumnCountsMetric"
    Metric <|-- "UnicodeRangeMetric"
    Metric <|-- "ConditionCountMetric"
    
    MetricComponent <|-- "KllComponent"
    MetricComponent <|-- "HllComponent"
    MetricComponent <|-- "IntegralComponent"
    MetricComponent <|-- "FrequentStringsComponent"
    
    "DistributionMetric" o-- "KllComponent"
    "DistributionMetric" o-- "FractionalComponent"
    "CardinalityMetric" o-- "HllComponent"
    "FrequentItemsMetric" o-- "FrequentStringsComponent"
    "IntsMetric" o-- "MaxIntegralComponent"
    "IntsMetric" o-- "MinIntegralComponent"
    "TypeCountersMetric" o-- "IntegralComponent"
    "ColumnCountsMetric" o-- "IntegralComponent"
    "ConditionCountMetric" o-- "IntegralComponent"
```

Sources: [python/whylogs/core/metrics/metrics.py:86-153](). [python/whylogs/core/metrics/__init__.py:17-26]()

### Data Flow

The metrics system processes data through a standardized flow: raw data is preprocessed, analyzed by various metrics, and then made available through summaries, serialization, or merging operations.

```mermaid
flowchart TD
    A["Raw Data"] --> B["PreprocessedColumn"]
    B --> C{"Metric Types"}
    C --> D["DistributionMetric"]
    C --> E["CardinalityMetric"]
    C --> F["FrequentItemsMetric"] 
    C --> G["Other Metrics"]
    
    D --> J["KLL Sketch"]
    D --> K["Mean/Variance"]
    
    E --> M["HLL Sketch"]
    
    F --> N["Frequent Strings Sketch"]
    
    subgraph "Operations"
        O["Summary Statistics\n(to_summary_dict)"]
        P["Serialization\n(to_protobuf)"]
        Q["Merging\n(merge/+)"]
    end
    
    D --> O
    E --> O
    F --> O
    G --> O
    
    D --> P
    E --> P
    F --> P
    G --> P
    
    D --> Q
    E --> Q
    F --> Q
    G --> Q
```

Sources: [python/whylogs/core/metrics/metrics.py:101-140](). [python/whylogs/core/view/column_profile_view.py:64-106]()

## Core Metric Classes

The metrics system includes several built-in metric implementations, each specialized for different statistical tracking needs.

### `Metric` Base Class

The `Metric` abstract base class defines the interface that all metric implementations must follow:

- `namespace`: Property that provides a unique identifier for the metric
- `merge`: Method to combine two metrics of the same type
- `to_protobuf`: Serializes the metric to Protocol Buffer format
- `columnar_update`: Processes a column of data to update the metric
- `to_summary_dict`: Converts metric data to a dictionary for reporting
- `zero`: Class method to create an empty instance of the metric

Sources: [python/whylogs/core/metrics/metrics.py:86-152]()

### `DistributionMetric`

Tracks the distribution of numerical values using the KLL (Karnin-Lang-Liberty) sketch algorithm. Provides statistics including:

- Mean, variance, and standard deviation
- Minimum and maximum values
- Quantiles (median, 25th percentile, 75th percentile, etc.)

```python
# Key properties
distribution.avg      # Mean value
distribution.stddev   # Standard deviation
distribution.median   # 50th percentile
distribution.q_25     # 25th percentile
distribution.max      # Maximum value
```

The KLL algorithm enables efficient tracking of distributions with bounded memory usage, making it suitable for large datasets.

Sources: [python/whylogs/core/metrics/metrics.py:217-430]()

### `CardinalityMetric`

Estimates the number of unique values in a column using the HyperLogLog (HLL) algorithm. Provides:

- Estimate of unique count
- Upper and lower bounds with confidence intervals

```python
# Key properties
cardinality.estimate  # Estimated number of unique values
cardinality.upper_1   # Upper bound (1-sigma)
cardinality.lower_1   # Lower bound (1-sigma)
```

HLL is a probabilistic algorithm that provides accurate cardinality estimates with minimal memory usage, regardless of the actual number of unique values.

Sources: [python/whylogs/core/metrics/metrics.py:535-628]()

### `FrequentItemsMetric`

Identifies and counts the most common values in a column using a frequent items sketch algorithm.

```python
# Access frequent items
for item in frequent_items.strings:
    print(f"{item.value}: {item.est} (lower: {item.lower}, upper: {item.upper})")
```

For each frequent item, the metric provides:
- The value
- An estimated count
- Upper and lower count bounds

Sources: [python/whylogs/core/metrics/metrics.py:436-532]()

### `IntsMetric`

A simple metric that tracks the minimum and maximum integer values encountered in a column.

```python
# Key properties
ints.minimum  # Minimum value
ints.maximum  # Maximum value
```

Sources: [python/whylogs/core/metrics/metrics.py:165-214]()

### `TypeCountersMetric` and `ColumnCountsMetric`

Track basic statistics about column composition:

```python
# TypeCountersMetric properties
type_counters.integral.value    # Count of integer values
type_counters.fractional.value  # Count of floating-point values
type_counters.boolean.value     # Count of boolean values
type_counters.string.value      # Count of string values

# ColumnCountsMetric properties
column_counts.n.value           # Total count of values
column_counts.null.value        # Count of null values
column_counts.nan.value         # Count of NaN values
column_counts.inf.value         # Count of infinite values
```

Sources: [python/whylogs/core/metrics/column_metrics.py:15-165]()

### `UnicodeRangeMetric`

Analyzes string values for specific Unicode character ranges, providing distribution statistics for each defined range plus string length.

```python
# Custom Unicode ranges
config = MetricConfig(unicode_ranges={
    "digits": (48, 57),    # 0-9
    "alpha": (97, 122)     # a-z
})

# Access statistics
unicode_metric.submetrics["digits"]["distribution"].mean.value  # Average digit count
unicode_metric.submetrics["string_length"]["distribution"].mean.value  # Average string length
```

Sources: [python/whylogs/core/metrics/unicode_range.py:22-131]()

### `ConditionCountMetric`

Counts how many values in a column satisfy specified conditions, useful for validation and constraint checking.

```python
# Define conditions with predicates
X = Predicate()
conditions = {
    "valid_email": Condition(X.matches(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")),
    "positive_number": Condition(X.greater_than(0))
}
```

Sources: [python/whylogs/core/metrics/condition_count_metric.py:95-252]()

## Metric Components

Metrics are built on reusable components that implement the core statistical algorithms:

| Component | Purpose |
|-----------|---------|
| `KllComponent` | Implements KLL sketch for distribution tracking |
| `HllComponent` | Implements HyperLogLog for cardinality estimation |
| `IntegralComponent` | Tracks integer counters |
| `FractionalComponent` | Tracks floating-point values |
| `FrequentStringsComponent` | Implements frequent items sketch for strings |

Sources: [python/whylogs/core/metrics/metrics.py:18-26]()

## Configuration

The `MetricConfig` class enables customization of metric behavior:

```python
config = MetricConfig(
    hll_lg_k=12,            # Controls HLL precision
    kll_k=200,              # Controls KLL precision
    fi_lg_max_k=10,         # Controls Frequent Items precision
    max_frequent_item_size=128,  # Max string length for frequent items
    track_unicode_ranges=True,    # Enable Unicode range tracking
    unicode_ranges={"digits": (48, 57), "alpha": (97, 122)}  # Custom ranges
)
```

Sources: [python/whylogs/core/metrics/metrics.py:41-54]()

## Extending the Metrics System

Users can create custom metrics to track domain-specific statistics:

### Custom Metrics

To create a custom metric, subclass `Metric` and implement the required methods:

```python
@custom_metric  # Register the metric
@dataclass(frozen=True)
class MyCustomMetric(Metric):
    counter: IntegralComponent
    
    @property
    def namespace(self) -> str:
        return "my_custom"
    
    def columnar_update(self, data: PreprocessedColumn) -> OperationResult:
        # Implementation
        pass
    
    def to_summary_dict(self, cfg: Optional[SummaryConfig] = None) -> Dict[str, Any]:
        return {"count": self.counter.value}
    
    @classmethod
    def zero(cls, config: Optional[MetricConfig] = None) -> "MyCustomMetric":
        return MyCustomMetric(counter=IntegralComponent(0))
```

The `@custom_metric` decorator automatically registers the metric with the system for proper serialization and deserialization.

Sources: [python/whylogs/core/metrics/metrics.py:60-66](). [python/tests/core/metrics/test_custom_deserialization.py:14-47]()

### Compound Metrics

For more complex requirements, `CompoundMetric` allows creating metrics that contain multiple sub-metrics:

```python
class MyCompoundMetric(CompoundMetric):
    @property
    def namespace(self) -> str:
        return "my_compound"
    
    @classmethod
    def zero(cls, config: Optional[MetricConfig] = None) -> "MyCompoundMetric":
        submetrics = {
            "submetric1": DistributionMetric.zero(config),
            "submetric2": CardinalityMetric.zero(config)
        }
        return cls(submetrics)
```

Sources: [python/whylogs/core/metrics/compound_metric.py:15-136](). [python/tests/core/metrics/test_compound_metric.py:16-28]()

## Core Operations

The metrics system supports several key operations:

### Updating Metrics

The `columnar_update` method processes data to update the metric's state:

```python
metric.columnar_update(preprocessed_column)
```

Sources: [python/whylogs/core/metrics/metrics.py:136-137]()

### Merging Metrics

The `merge` method combines two metrics of the same type, useful for parallel processing:

```python
# Process data in two separate batches
metric1 = DistributionMetric.zero()
metric1.columnar_update(batch1)

metric2 = DistributionMetric.zero()
metric2.columnar_update(batch2)

# Merge the results
merged_metric = metric1.merge(metric2)
# or equivalently
merged_metric = metric1 + metric2
```

Sources: [python/whylogs/core/metrics/metrics.py:104-110]()

### Serialization

Metrics can be serialized to Protocol Buffer format for storage and transmission:

```python
# Serialize
metric_message = metric.to_protobuf()
serialized_data = metric_message.SerializeToString()

# Deserialize
metric = Metric.from_protobuf(metric_message)
```

Sources: [python/whylogs/core/metrics/metrics.py:112-153]()

### Summary Generation

The `to_summary_dict` method provides human-readable summaries of metric data:

```python
summary = metric.to_summary_dict()
```

Sources: [python/whylogs/core/metrics/metrics.py:132-133]()

## Performance Considerations

The metrics system is designed for efficiency with large datasets:

1. **Memory Efficiency**: Sketching algorithms (KLL, HLL) enable tracking distributions and cardinality with bounded memory usage
2. **Mergeable Statistics**: All metrics support merging, enabling parallel processing
3. **Configurable Precision**: Users can trade off precision for memory usage via `MetricConfig`

Sources: [python/tests/core/test_performance.py:44-81]()

## Integration with ColumnProfileView

Metrics are typically accessed through `ColumnProfileView`, which provides a unified interface to all metrics for a column:

```python
# Get a specific metric
distribution = column_view.get_metric("distribution")
cardinality = column_view.get_metric("cardinality")

# Get all metrics as a summary
summary = column_view.to_summary_dict()
```

Sources: [python/whylogs/core/view/column_profile_view.py:64-106]()

The metrics system forms the statistical engine of whylogs, providing a comprehensive set of measures while maintaining computational efficiency. Its extensible design allows for customization to meet domain-specific requirements, making it adaptable to a wide range of data profiling needs.

---

# Page: Schema System

# Schema System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/examples/experimental/whylogs_UDF_examples.ipynb](python/examples/experimental/whylogs_UDF_examples.ipynb)
- [python/tests/core/test_declarative_schema.py](python/tests/core/test_declarative_schema.py)
- [python/tests/experimental/core/metrics/test_udf_metric.py](python/tests/experimental/core/metrics/test_udf_metric.py)
- [python/tests/experimental/core/test_udf_schema.py](python/tests/experimental/core/test_udf_schema.py)
- [python/whylogs/core/resolvers.py](python/whylogs/core/resolvers.py)
- [python/whylogs/core/schema.py](python/whylogs/core/schema.py)
- [python/whylogs/experimental/core/metrics/udf_metric.py](python/whylogs/experimental/core/metrics/udf_metric.py)
- [python/whylogs/experimental/core/udf_schema.py](python/whylogs/experimental/core/udf_schema.py)

</details>



The Schema System in whylogs defines how metrics are tracked and configured for datasets. It provides a flexible architecture for determining which metrics apply to which columns and data types. This page explains the core components of the Schema System and how they interact to manage the generation of dataset profiles.

For information about the metrics themselves, see [Metrics System](#2.2).

## Schema System Architecture

The Schema System determines which metrics are tracked for which parts of your data. It provides both default behavior and extensive customization options.

```mermaid
classDiagram
    class DatasetSchema {
        +types: Dict[str, Any]
        +default_configs: MetricConfig
        +type_mapper: TypeMapper
        +resolvers: Resolver
        +resolve(pandas, row)
        +get_col_names()
        +get(name)
    }
    
    class ColumnSchema {
        +dtype: Any
        +cfg: MetricConfig
        +type_mapper: TypeMapper
        +resolver: Resolver
        +validators: Dict[str, List[Validator]]
        +get_metrics(name)
        +get_validators(name)
    }
    
    class Resolver {
        <<interface>>
        +resolve(name, why_type, column_schema)
    }
    
    class StandardResolver {
        +resolve(name, why_type, column_schema)
    }
    
    class DeclarativeResolver {
        +resolvers: List[ResolverSpec]
        +anti_resolvers: List[ResolverSpec]
        +resolve(name, why_type, column_schema)
        +add_resolver(resolver_spec)
    }
    
    class DeclarativeSchema {
        +add_resolver(resolver_spec)
        +add_resolver_spec(column_name, column_type, metrics)
    }
    
    class UdfSchema {
        +multicolumn_udfs: List[UdfSpec]
        +type_udfs: Dict[DataType, List[UdfSpec]]
        +_run_udfs(pandas, row)
        +apply_udfs(pandas, row)
    }
    
    class ResolverSpec {
        +column_name: Optional[str]
        +column_type: Optional[Type]
        +metrics: List[MetricSpec]
        +exclude: bool
        +type_mapper: TypeMapper
    }
    
    class MetricSpec {
        +metric: Type[Metric]
        +config: Optional[MetricConfig]
    }
    
    DatasetSchema *-- ColumnSchema : contains
    DatasetSchema --> Resolver : uses
    Resolver <|-- StandardResolver : implements
    Resolver <|-- DeclarativeResolver : implements
    DatasetSchema <|-- DeclarativeSchema : extends
    DeclarativeSchema <|-- UdfSchema : extends
    DeclarativeResolver o-- ResolverSpec : uses
    ResolverSpec o-- MetricSpec : contains
```

Sources: [python/whylogs/core/schema.py:26-189](). [python/whylogs/core/resolvers.py:28-302]().

## Schema Flow in Data Processing

The following diagram shows how the Schema System fits into the overall data processing pipeline:

```mermaid
flowchart TD
    Data[("Input Data\nDataFrame/Dict/List")] --> Preprocess["Preprocessing (Types & UDFs)"]
    Preprocess --> Track["Profile.track()"]
    
    Track --> Resolve["Schema Resolution"]
    Resolve --> MetricCreation["Metric Creation"]
    MetricCreation --> MetricUpdate["Metric Updates"]
    
    subgraph "Schema System"
        direction LR
        Resolve --> TypeMapper["TypeMapper\nResolve Python type to DataType"]
        Resolve --> ColumnMatch["Column Matching\nBy name or type"]
        ColumnMatch --> Resolvers["Resolvers\nMap column to metrics"]
        Resolvers --> MetricSpecs["MetricSpecs\nDefine metrics to apply"]
    end
    
    MetricUpdate --> ProfileView["DatasetProfileView"]
```

Sources: [python/whylogs/core/schema.py:130-154](). [python/whylogs/core/schema.py:154-176]().

## Core Schema Components

### DatasetSchema

The `DatasetSchema` class forms the foundation of the Schema System. It defines how columns in a dataset map to metrics:

```mermaid
classDiagram
    class DatasetSchema {
        +types: Dict[str, Any]
        +default_configs: MetricConfig
        +type_mapper: TypeMapper
        +resolvers: Resolver
        +cache_size: int
        +schema_based_automerge: bool
        +validators: Dict[str, List[Validator]]
        +metadata: Dict[str, str]
        
        +resolve(pandas, row)
        +copy()
        +get_col_names()
        +get(name)
    }
    
    class ColumnSchema {
        +dtype: Any
        +cfg: MetricConfig
        +type_mapper: TypeMapper
        +resolver: Resolver
        +validators: Dict[str, List[Validator]]
        
        +get_metrics(name)
        +get_validators(name)
    }
    
    DatasetSchema "1" *-- "many" ColumnSchema : _columns
```

Key attributes of `DatasetSchema`:

- `types`: Dictionary mapping column names to Python types
- `default_configs`: Configuration options for metrics
- `type_mapper`: Maps Python types to whylogs `DataType` objects
- `resolvers`: Determines which metrics to apply to columns
- `cache_size`: Controls performance optimization
- `schema_based_automerge`: Whether profiles can be auto-merged based on schema

Example usage:

```python
schema = DatasetSchema(
    types={
        "col1": str,
        "col2": np.int32,
        "col3": pd.CategoricalDtype(categories=('foo', 'bar'), ordered=True)
    },
    resolvers=MyResolver()
)
prof = DatasetProfile(schema)
prof.track(pandas=my_dataframe)
```

Sources: [python/whylogs/core/schema.py:26-117](). [python/whylogs/core/schema.py:69-117]().

### ColumnSchema

The `ColumnSchema` class represents the schema for a single column:

- `dtype`: The data type of the column
- `cfg`: Configuration for metrics applied to this column
- `type_mapper`: Maps Python types to whylogs data types
- `resolver`: Determines which metrics to apply to the column
- `validators`: Validation rules for the column

Each `ColumnSchema` instance is used to determine which metrics should be tracked for a specific column in the dataset.

Sources: [python/whylogs/core/schema.py:190-212]().

### Resolvers

Resolvers map from column names and data types to the metrics that should be tracked for those columns. The resolver interface defines a single method:

```python
def resolve(self, name: str, why_type: DataType, column_schema: ColumnSchema) -> Dict[str, Metric]:
    # Return a dictionary of metrics to track for this column
```

whylogs provides several resolver implementations:

1. **StandardResolver**: Provides the default metrics for different data types
2. **LimitedTrackingResolver**: Skips frequent item and cardinality trackers
3. **HistogramCountingTrackingResolver**: Only tracks distributions
4. **DeclarativeResolver**: Uses ResolverSpecs to declaratively specify metrics

Sources: [python/whylogs/core/resolvers.py:28-65](). [python/whylogs/core/resolvers.py:67-94]().

## Declarative Schema Configuration

### DeclarativeSchema

The `DeclarativeSchema` class provides a way to customize which metrics are tracked for specific columns using a declarative approach:

```mermaid
flowchart LR
    subgraph "DeclarativeSchema Configuration"
        direction TB
        CS["Column Selection"] --> |"ResolverSpec"| MS["Metric Selection"]
        MS --> |"MetricSpec"| MI["Metric Instantiation"]
    end
    
    subgraph "Column Selection Options"
        direction TB
        CN["column_name: str"] --> CS
        CT["column_type: Type"] --> CS
    end
    
    subgraph "Metric Selection Options"
        direction TB
        SM["StandardMetric.distribution.value"] --> MS
        CC["ConditionCountMetric"] --> MS
        IM["IntsMetric"] --> MS
        FIM["FrequentItemsMetric"] --> MS
    end
```

Example of configuring a `DeclarativeSchema`:

```python
schema = DeclarativeSchema([
    ResolverSpec(
        column_name="user_id",
        metrics=[
            MetricSpec(StandardMetric.cardinality.value),
            MetricSpec(StandardMetric.frequent_items.value)
        ]
    ),
    ResolverSpec(
        column_type=Fractional,
        metrics=[
            MetricSpec(StandardMetric.distribution.value),
            MetricSpec(
                ConditionCountMetric,
                ConditionCountConfig(
                    conditions={"positive": Condition(lambda x: x > 0)}
                )
            )
        ]
    )
])
```

This configures specific metrics for the "user_id" column and all columns of type `Fractional`.

Sources: [python/whylogs/core/schema.py:215-293](). [python/tests/core/test_declarative_schema.py:32-71]().

### ResolverSpec and MetricSpec

`ResolverSpec` defines a rule for matching columns and which metrics to apply:

- `column_name`: (Optional) String name of a column to match
- `column_type`: (Optional) Type to match (Integral, Fractional, String, etc.)
- `metrics`: List of MetricSpec instances to apply to matching columns
- `exclude`: Boolean flag to exclude metrics instead of including them

`MetricSpec` defines a metric and its configuration:

- `metric`: A metric class to instantiate
- `config`: (Optional) Configuration for the metric

whylogs provides predefined resolver configurations:

- `STANDARD_RESOLVER`: The default behavior matching `StandardResolver`
- `LIMITED_TRACKING_RESOLVER`: Simpler metrics for performance
- `HISTOGRAM_COUNTING_TRACKING_RESOLVER`: Only histogram metrics
- `NO_FI_RESOLVER`: Standard metrics without frequent items

Sources: [python/whylogs/core/resolvers.py:96-137](). [python/whylogs/core/resolvers.py:143-277]().

## Advanced Schema Features

### UdfSchema

The `UdfSchema` extends `DeclarativeSchema` to support User-Defined Functions (UDFs) that transform input data before profiling:

```mermaid
flowchart TB
    subgraph "UDF Types in Schema System"
        direction LR
        DS["Dataset UDFs\n(Multiple input columns → One output)"] 
        MS["Multioutput UDFs\n(Multiple input columns → Multiple outputs)"]
        TS["Type UDFs\n(Applied to all columns of a type)"]
        MM["Metric UDFs\n(Output tracked by UdfMetric)"]
    end
    
    DF["Input DataFrame/Dict"] --> |"apply_udfs()"| UdfSchema
    UdfSchema --> DS
    UdfSchema --> MS
    UdfSchema --> TS
    UdfSchema --> MM
    DS --> TransformedData["Transformed Data"]
    MS --> TransformedData
    TS --> TransformedData
    MM --> MetricUpdates["Metric Updates"]
    TransformedData --> |"track()"| Profile["DatasetProfile"]
    MetricUpdates --> Profile
```

The `UdfSchema` provides several decorators for registering UDFs:

1. `@register_dataset_udf`: Takes multiple named input columns, produces one output column
2. `@register_multioutput_udf`: Takes multiple named input columns, produces multiple output columns
3. `@register_type_udf`: Applied to all columns of a specified type
4. `@register_metric_udf`: Produces values tracked by a UdfMetric

Example:

```python
from whylogs.experimental.core.udf_schema import register_dataset_udf, udf_schema

@register_dataset_udf(["mass", "volume"])
def density(data):
    return data["mass"] / data["volume"]

schema = udf_schema()
results = why.log(df, schema=schema)
```

This will add a "density" column before profiling, calculated from "mass" and "volume".

Sources: [python/whylogs/experimental/core/udf_schema.py:165-263](). [python/whylogs/experimental/core/udf_schema.py:279-317]().

### Schema-based Auto-merging

whylogs can determine if profiles are compatible for merging based on their schemas. The `schema_based_automerge` flag enables this feature:

```python
schema = DatasetSchema(schema_based_automerge=True)
```

When enabled, profiles will check schema compatibility before merging. For auto-merging to succeed, profiles must have the same:

1. Column names
2. Data types for each column
3. Metric configurations for each column

This ensures that only semantically compatible profiles are merged.

Sources: [python/whylogs/core/schema.py:69-91]().

## Predefined Schema Resolvers

whylogs provides several predefined resolver configurations for common use cases:

| Resolver | Description |
|----------|-------------|
| `STANDARD_RESOLVER` | Standard metrics customized for each data type |
| `NO_FI_RESOLVER` | Standard metrics without frequent items |
| `LIMITED_TRACKING_RESOLVER` | Basic metrics for performance-critical applications |
| `HISTOGRAM_COUNTING_TRACKING_RESOLVER` | Only distribution metrics |

These can be used directly with `DeclarativeSchema`:

```python
from whylogs.core.resolvers import STANDARD_RESOLVER
schema = DeclarativeSchema(STANDARD_RESOLVER)
```

The default resolver behavior can also be customized:

```python
from whylogs.core import resolvers
resolvers.DEFAULT_RESOLVER = resolvers.LIMITED_TRACKING_RESOLVER
```

Sources: [python/whylogs/core/resolvers.py:187-276](). [python/tests/core/test_declarative_schema.py:270-325]().

## Schema System Extension Patterns

The Schema System is designed to be extensible. Common extension patterns include:

1. **Custom Resolvers**: Implement the `Resolver` interface to create custom resolution logic
2. **Custom Metric Configurations**: Create specialized `MetricConfig` instances
3. **Schema Composition**: Combine `ResolverSpec` objects for different use cases
4. **UDF Registration**: Use UDF decorators to transform data before profiling

Example of combining ResolverSpecs:

```python
# Base schema
base_schema = DeclarativeSchema([
    ResolverSpec(column_type=Integral, metrics=[...]),
    ResolverSpec(column_type=String, metrics=[...])
])

# Add custom resolver for a specific column
base_schema.add_resolver_spec(
    column_name="transaction_id",
    metrics=[MetricSpec(CardinalityMetric)]
)
```

Sources: [python/tests/core/test_declarative_schema.py:142-221](). [python/whylogs/experimental/core/metrics/udf_metric.py:418-481]().

---

# Page: Logging and Processing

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

# Page: Logging API

# Logging API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proto/v0/v0_messages.proto](proto/v0/v0_messages.proto)
- [python/examples/integrations/flask_streaming/extensions.py](python/examples/integrations/flask_streaming/extensions.py)
- [python/tests/api/logger/test_rolling.py](python/tests/api/logger/test_rolling.py)
- [python/tests/api/logger/test_segments.py](python/tests/api/logger/test_segments.py)
- [python/tests/api/store/test_sqlite_store.py](python/tests/api/store/test_sqlite_store.py)
- [python/tests/core/test_model_performance_metrics.py](python/tests/core/test_model_performance_metrics.py)
- [python/whylogs/api/logger/__init__.py](python/whylogs/api/logger/__init__.py)
- [python/whylogs/api/logger/logger.py](python/whylogs/api/logger/logger.py)
- [python/whylogs/api/logger/rolling.py](python/whylogs/api/logger/rolling.py)
- [python/whylogs/api/logger/segment_processing.py](python/whylogs/api/logger/segment_processing.py)
- [python/whylogs/api/logger/transient.py](python/whylogs/api/logger/transient.py)
- [python/whylogs/core/model_performance_metrics/confusion_matrix.py](python/whylogs/core/model_performance_metrics/confusion_matrix.py)
- [python/whylogs/core/model_performance_metrics/model_performance_metrics.py](python/whylogs/core/model_performance_metrics/model_performance_metrics.py)
- [python/whylogs/core/model_performance_metrics/regression_metrics.py](python/whylogs/core/model_performance_metrics/regression_metrics.py)
- [python/whylogs/core/segmentation_partition.py](python/whylogs/core/segmentation_partition.py)
- [python/whylogs/migration/converters.py](python/whylogs/migration/converters.py)

</details>



The Logging API is the primary interface for creating statistical profiles of datasets in whylogs. It provides functions that accept various data inputs (DataFrames, dictionaries, lists), applies the appropriate metrics, and produces result sets containing profiles that can be analyzed, visualized, or stored. For information about the metrics calculated, see [Metrics System](#2.2), and for schema configuration, see [Schema System](#2.3).

## Core Components

The Logging API consists of several key components:

```mermaid
graph TD
    A["Input Data\n(DataFrame/Dict/List)"] --> B["log() Function"]
    B --> C["Logger Abstract Class"]
    C --> D["TransientLogger"]
    C --> E["TimedRollingLogger"]
    D --> F["ResultSet"]
    E --> F
    F --> G["ProfileResultSet"]
    F --> H["SegmentedResultSet"]
    G --> I["DatasetProfileView"]
    H --> I
    I --> J["Writers/Storage"]
    I --> K["Visualization"]
```

Sources: [python/whylogs/api/logger/__init__.py](), [python/whylogs/api/logger/logger.py](), [python/whylogs/api/logger/transient.py](), [python/whylogs/api/logger/rolling.py]()

### Main Logging Function

The primary entry point is the `log()` function defined in the whylogs package:

```python
# Basic usage
import whylogs as why
result = why.log(dataframe)
```

The function accepts numerous parameters to customize profiling:

| Parameter | Type | Description |
|-----------|------|-------------|
| `obj` | Any | General input object to profile |
| `pandas` | DataFrame | Pandas DataFrame to profile |
| `row` | Dict | Dictionary representing a single data row |
| `schema` | DatasetSchema | Schema to guide profiling |
| `name` | str | Name for the dataset |
| `multiple` | Dict | For logging multiple datasets |
| `dataset_timestamp` | datetime | Custom timestamp for the dataset |
| `trace_id` | str | Tracing identifier for observability |
| `tags` | List[str] | Tags for organization |
| `segment_key_values` | Dict[str, str] | For custom segmentation |

Sources: [python/whylogs/api/logger/__init__.py:40-86]()

### Logger Classes

The logging functionality is implemented through a hierarchy of logger classes:

```mermaid
classDiagram
    class Logger {
        <<abstract>>
        +schema: DatasetSchema
        +writers: List[Writer]
        +is_closed: bool
        +metadata: Dict[str, str]
        +log() ResultSet
        +close()
        +append_writer()
        +check_writer()
        +_get_matching_profiles()
    }
    
    class TransientLogger {
        +_get_matching_profiles()
    }
    
    class TimedRollingLogger {
        +interval: int
        +when: str
        +current_profile: DatasetProfile
        +scheduler: Scheduler
        +_do_rollover()
        +_flush()
    }
    
    Logger <|-- TransientLogger
    Logger <|-- TimedRollingLogger
```

Sources: [python/whylogs/api/logger/logger.py:40-156](), [python/whylogs/api/logger/transient.py:8-21](), [python/whylogs/api/logger/rolling.py:63-263]()

## Logging Workflow

The following diagram illustrates the workflow when using the Logging API:

```mermaid
flowchart TD
    A["Input Data\n(DataFrame/Dict/Row)"] --> B["why.log()"]
    B --> C{"Has Schema?"}
    C -- "Yes" --> D["Apply Schema\n(Types/Constraints)"]
    C -- "No" --> E["Infer Types"]
    D --> F["Create Profile"]
    E --> F
    F --> G["Apply Metrics"]
    G --> H["Calculate Statistics"]
    H --> I{"Segmentation?"}
    I -- "Yes" --> J["Create Per-Segment Profiles"]
    I -- "No" --> K["Single Profile"]
    J --> L["SegmentedResultSet"]
    K --> M["ProfileResultSet"]
    L --> N["Return ResultSet"]
    M --> N
```

Sources: [python/whylogs/api/logger/__init__.py:40-86](), [python/whylogs/api/logger/logger.py:79-145](), [python/whylogs/api/logger/segment_processing.py:157-199]()

## Logger Types

### Creating Loggers

You can create different types of loggers using the `logger()` factory function:

```python
import whylogs as why

# Create a transient logger (default)
transient_logger = why.logger()

# Create a rolling logger
rolling_logger = why.logger(
    mode="rolling", 
    interval=1, 
    when="H"  # Hourly rotation
)
```

Sources: [python/whylogs/api/logger/__init__.py:332-348]()

### TransientLogger

The `TransientLogger` is best for one-off profiling tasks. It creates a new profile for each call to `log()`.

```python
# Each log call creates a new independent profile
result1 = transient_logger.log(data_batch_1)
result2 = transient_logger.log(data_batch_2)
```

This is the default logger used by the `why.log()` function.

Sources: [python/whylogs/api/logger/transient.py:8-21]()

### TimedRollingLogger

The `TimedRollingLogger` is designed for continuous monitoring with time-based rotation of profiles:

```python
# Configure with a writer for storage
rolling_logger = why.logger(mode="rolling", interval=1, when="H")
rolling_logger.append_writer("local", base_dir="/logs")

# Process streaming data
while stream_has_data:
    batch = stream.get_next_batch()
    rolling_logger.log(batch)  # Data accumulates in current profile
    # Profile automatically rotates hourly
```

Key parameters for the `TimedRollingLogger`:

| Parameter | Description |
|-----------|-------------|
| `interval` | How frequently to rotate profiles (number) |
| `when` | Unit for the interval ("S", "M", "H", "D") |
| `base_name` | Base name for output files |
| `skip_empty` | Whether to skip writing empty profiles |
| `callback` | Function to call after each rotation |

Sources: [python/whylogs/api/logger/rolling.py:63-263](), [python/tests/api/logger/test_rolling.py:75-86]()

## Segmentation

Segmentation allows you to profile subsets of your data separately:

```mermaid
flowchart TD
    A["Input DataFrame"] --> B["segment_processing()"]
    B --> C["Iterate Through Segment Definitions"]
    C --> D["Group Data by Segment Values"]
    D --> E["Create Profile for Each Segment"]
    E --> F["Return SegmentedResultSet"]
    F --> G["Access Individual Segment Profiles"]
```

### Basic Segmentation Usage

```python
from whylogs.core.schema import DatasetSchema
from whylogs.core.segmentation_partition import segment_on_column

# Create a schema that segments on the "category" column
schema = DatasetSchema(segments=segment_on_column("category"))

# Log with segmentation
result = why.log(dataframe, schema=schema)

# Access segment profiles
segments = result.segments()
for segment in segments:
    segment_profile = result.profile(segment)
```

Sources: [python/whylogs/api/logger/segment_processing.py:157-199](), [python/whylogs/core/segmentation_partition.py:15-83](), [python/tests/api/logger/test_segments.py:34-61]()

## Specialized Logging Functions

### Classification Metrics

For classification models:

```python
result = why.log_classification_metrics(
    data=df,
    target_column="actual_class",
    prediction_column="predicted_class",
    score_column="confidence",  # Optional
    log_full_data=True  # Whether to profile the input features
)
```

This function computes and stores a confusion matrix and related metrics.

Sources: [python/whylogs/api/logger/__init__.py:162-242](), [python/whylogs/core/model_performance_metrics/confusion_matrix.py:43-249]()

### Regression Metrics

For regression models:

```python
result = why.log_regression_metrics(
    data=df,
    target_column="actual_value",
    prediction_column="predicted_value",
    log_full_data=True
)
```

This computes metrics like MAE, MSE, and RMSE.

Sources: [python/whylogs/api/logger/__init__.py:245-314](), [python/whylogs/core/model_performance_metrics/regression_metrics.py:7-105]()

### Model Metrics Flow

```mermaid
flowchart TD
    A["Input DataFrame"] --> B{"log_classification_metrics() or\nlog_regression_metrics()"}
    B --> C["Extract Predictions & Targets"]
    C --> D{"Has Segments?"}
    D -- "Yes" --> E["_segmented_performance_metrics()"]
    D -- "No" --> F["_performance_metric()"]
    E --> G["ModelPerformanceMetrics"]
    F --> G
    G --> H["Add to ResultSet"]
    H --> I["Return ResultSet"]
```

Sources: [python/whylogs/api/logger/__init__.py:89-118](), [python/whylogs/core/model_performance_metrics/model_performance_metrics.py:14-182]()

## Integration Patterns

### With Writers

Writers allow you to automatically store profiles:

```python
logger = why.logger()

# Add a local writer
logger.append_writer("local", base_dir="/tmp")

# Add a WhyLabs writer
logger.append_writer("whylabs")

# Log data - profiles are automatically written
logger.log(df)
```

### For Streaming Data

For streaming applications, the `TimedRollingLogger` provides automatic rotation:

```python
# Create a rolling logger with 5-minute rotation
rolling_logger = why.logger(
    mode="rolling", 
    interval=5, 
    when="M",
    skip_empty=True  # Don't write empty profiles
)

# Configure writers
rolling_logger.append_writer("local", base_dir="/logs")

# Processing loop
def process_stream():
    while True:
        batch = get_next_batch()
        rolling_logger.log(batch)
        # Profiles rotate automatically every 5 minutes
```

Sources: [python/tests/api/logger/test_rolling.py:109-143]()

## ResultSet Handling

The logging functions return a `ResultSet` object with methods to access and manage profiles:

```python
# Log data
result = why.log(df)

# Get the profile view for analysis
profile_view = result.view()

# Write to disk
result.writer().write(base_dir="/tmp", filename="my_profile.bin")

# Read a profile from disk
loaded_result = why.read("/tmp/my_profile.bin")

# Merge multiple results
combined_result = result1.merge(result2)
```

For segmented results:

```python
# With a segmented result
segments = segmented_result.segments()

# Get all segments in a partition
partition = segmented_result.partitions[0]
segments_in_partition = segmented_result.segments_in_partition(partition)

# Access a specific segment's profile
segment_profile = segmented_result.profile(segments[0])
```

Sources: [python/whylogs/api/logger/__init__.py:317-319](), [python/tests/api/logger/test_segments.py:433-483]()

## Reading and Writing Profiles

```python
# Write a profile
why.write(profile, base_dir="/tmp", filename="profile.bin")

# Read a profile
result = why.read("/tmp/profile.bin")

# Create a reader for a specific format
reader = why.reader("local")  # or "whylabs", etc.
```

Sources: [python/whylogs/api/logger/__init__.py:317-330]()

This overview covers the main aspects of the whylogs Logging API. For more advanced usage patterns and integrations, see the [WhyLabs Integration](#4) and [Visualization and Analysis](#5) sections.

---

# Page: Rolling Loggers

# Rolling Loggers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/tests/api/logger/experimental/logger/actor/test_actor_loggers.py](python/tests/api/logger/experimental/logger/actor/test_actor_loggers.py)
- [python/tests/api/logger/experimental/logger/actor/test_actors.py](python/tests/api/logger/experimental/logger/actor/test_actors.py)
- [python/tests/api/logger/test_rolling.py](python/tests/api/logger/test_rolling.py)
- [python/tests/api/logger/test_segments.py](python/tests/api/logger/test_segments.py)
- [python/tests/api/store/test_sqlite_store.py](python/tests/api/store/test_sqlite_store.py)
- [python/whylogs/api/logger/experimental/logger/actor/actor.py](python/whylogs/api/logger/experimental/logger/actor/actor.py)
- [python/whylogs/api/logger/experimental/logger/actor/pipe_signaler.py](python/whylogs/api/logger/experimental/logger/actor/pipe_signaler.py)
- [python/whylogs/api/logger/experimental/logger/actor/process_actor.py](python/whylogs/api/logger/experimental/logger/actor/process_actor.py)
- [python/whylogs/api/logger/experimental/logger/actor/process_rolling_logger.py](python/whylogs/api/logger/experimental/logger/actor/process_rolling_logger.py)
- [python/whylogs/api/logger/experimental/logger/actor/process_rolling_logger_messages.py](python/whylogs/api/logger/experimental/logger/actor/process_rolling_logger_messages.py)
- [python/whylogs/api/logger/experimental/logger/actor/thread_rolling_logger.py](python/whylogs/api/logger/experimental/logger/actor/thread_rolling_logger.py)
- [python/whylogs/api/logger/logger.py](python/whylogs/api/logger/logger.py)
- [python/whylogs/api/logger/rolling.py](python/whylogs/api/logger/rolling.py)
- [python/whylogs/api/logger/segment_processing.py](python/whylogs/api/logger/segment_processing.py)
- [python/whylogs/api/logger/transient.py](python/whylogs/api/logger/transient.py)
- [python/whylogs/core/segmentation_partition.py](python/whylogs/core/segmentation_partition.py)
- [python/whylogs/migration/converters.py](python/whylogs/migration/converters.py)

</details>



Rolling loggers in whylogs provide time-based automatic profile rotation for continuous data monitoring applications. Unlike the transient logger (for info about one-time logging, see [Logging API](#3.1)), rolling loggers automatically create new profiles at configured time intervals, manage writing completed profiles to storage, and handle transitions between time periods. This is particularly useful for streaming applications, real-time monitoring, and services that need to continuously profile data over time.

## Types of Rolling Loggers

whylogs offers two primary implementations of rolling loggers:

1. **TimedRollingLogger**: A thread-based implementation that runs in the same process as your application
2. **ProcessRollingLogger**: A separate-process implementation designed for high-volume logging with minimal performance impact on the main application

### Rolling Logger Mechanism

```mermaid
flowchart TD
    A["Input Data"] --> B["Logger.log()"]
    B --> C["Active Profile\n(Current Time Period)"]
    
    D["Scheduler"] -- "Timer\ntriggers\nrollover" --> E["_do_rollover()"]
    E --> F["1. Finalize current profile"]
    F --> G["2. Create new active profile"]
    F --> H["3. Write profile to destinations"]
    
    H --> I["Writers\n(Local, WhyLabs, etc.)"]
    G --> C
```

Sources: [python/whylogs/api/logger/rolling.py:161-186](). [python/whylogs/api/logger/rolling.py:221-256]()

## TimedRollingLogger

The `TimedRollingLogger` is the standard implementation that uses Python's `threading.Timer` to schedule profile rollovers at specified intervals.

### Configuration

TimedRollingLogger accepts several key configuration parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `interval` | int | How frequently to roll over (default: 1) |
| `when` | str | Time unit ('S' for seconds, 'M' for minutes, 'H' for hours, 'D' for days) |
| `base_name` | str | Base name for generated profile files (default: "profile") |
| `skip_empty` | bool | Whether to skip writing profiles with no data (default: False) |
| `utc` | bool | Whether to use UTC (True) or local time (False) (default: False) |
| `aligned` | bool | Whether to align roll-overs to time boundaries (default: True) |
| `schema` | DatasetSchema | Optional schema including segmentation instructions |

### Usage Example

```python
import whylogs as why

# Create a rolling logger that creates a new profile every hour
with why.logger(
    mode="rolling", 
    interval=1, 
    when="H",
    base_name="hourly_profiles",
    skip_empty=True
) as logger:
    # Specify where to write profiles
    logger.append_writer("local", base_dir="/path/to/output")
    
    # Log data continuously
    logger.log(dataframe)
```

### TimedRollingLogger Architecture

```mermaid
classDiagram
    class Logger {
        <<abstract>>
        +_schema: DatasetSchema
        +_writers: List[Writer]
        +log()
        +close()
    }
    
    class TimedRollingLogger {
        +interval: int
        +when: str
        +base_name: str
        +_current_profile: DatasetProfile
        +_scheduler: Scheduler
        +_current_batch_timestamp: int
        +_segment_cache: Optional[SegmentCache]
        +_compute_current_batch_timestamp()
        +_do_rollover()
        +_flush()
    }
    
    class Scheduler {
        +initial: float
        +interval: float
        +function: Callable
        +is_running: bool
        +_run()
        +start()
        +stop()
    }
    
    class SegmentCache {
        +schema: DatasetSchema
        +partitions: Dict
        +get_or_create_matching_profile()
        +flush()
    }
    
    Logger <|-- TimedRollingLogger
    TimedRollingLogger --> Scheduler
    TimedRollingLogger --> SegmentCache
```

Sources: [python/whylogs/api/logger/rolling.py:22-62](), [python/whylogs/api/logger/rolling.py:63-134]()

### Internal Mechanism

When initialized, the `TimedRollingLogger`:

1. Creates an initial profile with the specified schema
2. Sets up a `Scheduler` that triggers the `_do_rollover()` method at the specified interval
3. On each rollover:
   - Finalizes the current profile
   - Creates a new profile with the current timestamp
   - If segmentation is configured, flushes the segment cache
   - Uses the configured writers to persist the profile(s)

The `_do_rollover()` method is the core of the rolling mechanism. It:
- Calculates the timestamp for the new profile
- Manages the transition between profiles
- Handles writing completed profiles
- Optionally skips empty profiles when `skip_empty=True`

Sources: [python/whylogs/api/logger/rolling.py:146-185]()

## ProcessRollingLogger

The `ProcessRollingLogger` is an experimental implementation that runs logging in a separate process. This provides isolation and minimal performance impact on the main application, especially for high-volume logging scenarios.

### ProcessRollingLogger Architecture

```mermaid
flowchart TD
    subgraph "Main Application Process"
        A["ProcessRollingLogger\nClient Interface"]
        B["PipeSignaler"]
    end
    
    subgraph "Separate Logging Process"
        C["ProcessActor"]
        D["ThreadRollingLogger"]
        E["DatasetProfileContainer"]
        F["Writers"]
    end
    
    A --"log(data)"-->|"Queue\nMessage\nPassing"| C
    C --"process_batch()"--> D
    B <--"Sync Response\n(Optional)"--> C
    D --> E
    E --"flush()"--> F
    F --> G["Storage\nDestinations"]
```

Sources: [python/whylogs/api/logger/experimental/logger/actor/process_rolling_logger.py:192-224](), [python/whylogs/api/logger/experimental/logger/actor/process_actor.py:97-152]()

### Configuration

ProcessRollingLogger has additional configuration options:

| Parameter | Type | Description |
|-----------|------|-------------|
| `aggregate_by` | TimeGranularity | Time unit for profile aggregation (Hour, Day, etc.) |
| `write_schedule` | Schedule | When to write profiles (e.g., every 5 minutes) |
| `sync_enabled` | bool | Whether to support synchronous logging |
| `queue_type` | QueueType | Type of queue for inter-process communication (MP or FASTER_FIFO) |
| `writer_factory` | WriterFactory | Factory for creating writers |

### Usage Example

```python
from whylogs.api.logger.experimental.logger.actor.process_rolling_logger import ProcessRollingLogger
from whylogs.api.logger.experimental.logger.actor.time_util import TimeGranularity, Schedule

# Create a process-based rolling logger
logger = ProcessRollingLogger(
    aggregate_by=TimeGranularity.Hour,
    write_schedule=Schedule(cadence=TimeGranularity.Minute, interval=5)
)

# Start the separate process
logger.start()

# Log data
logger.log(data=dataframe, dataset_id="my-dataset")

# Ensure all profiles are written when done
logger.close()
```

Sources: [python/whylogs/api/logger/experimental/logger/actor/process_rolling_logger.py:147-193]()

### Internal Mechanism

The `ProcessRollingLogger` works by:

1. Creating a separate process that runs a `ThreadRollingLogger`
2. Using message passing to communicate between processes
3. Batching messages for efficiency
4. Handling time-based aggregation and segments
5. Managing writers through a factory pattern

One key difference is how data is sent to the logger - instead of directly tracking data, messages are serialized, sent through a queue, and processed in batches by the logging process.

Sources: [python/whylogs/api/logger/experimental/logger/actor/process_rolling_logger.py:388-418](), [python/whylogs/api/logger/experimental/logger/actor/thread_rolling_logger.py:226-311]()

## Segmentation with Rolling Loggers

Both rolling logger types support segmentation - creating separate profiles for different subsets of your data based on column values.

```mermaid
flowchart TD
    A["Input Data"] --> B["Rolling Logger"]
    B --> C["Segmentation Logic"]
    
    C --> D["SegmentCache"]
    D --> E["Profile for\nSegment Key ('A', '1')"]
    D --> F["Profile for\nSegment Key ('B', '2')"]
    D --> G["Profile for\nSegment Key ('C', '3')"]
    
    H["Scheduler\nTriggers Rollover"] --> I["SegmentCache.flush()"]
    I --> J["Generate ResultSet\nwith multiple profiles"]
    J --> K["Writers"]
```

Sources: [python/whylogs/api/logger/segment_processing.py:157-178](), [python/whylogs/api/logger/segment_cache.py]()

### Configuring Segmentation

```python
from whylogs.core.schema import DatasetSchema
from whylogs.core.segmentation_partition import segment_on_column

# Create a schema with segmentation on the 'user_type' column
schema = DatasetSchema(segments=segment_on_column("user_type"))

# Create a rolling logger with this schema
with why.logger(
    mode="rolling", 
    interval=1, 
    when="H", 
    schema=schema
) as logger:
    logger.append_writer("local", base_dir="/path/to/output")
    logger.log(dataframe)
```

When using segmentation, the rolling logger:
1. Creates a `SegmentCache` during initialization
2. Routes incoming data to the appropriate segment profiles
3. On rollover, flushes the segment cache to generate segment-specific profiles
4. Writes each segment profile separately with segment-specific filenames

Sources: [python/whylogs/core/segmentation_partition.py:82-83](), [python/whylogs/api/logger/rolling.py:113-114]()

## Choosing Between Rolling Logger Types

| Feature | TimedRollingLogger | ProcessRollingLogger |
|---------|-------------------|---------------------|
| Isolation | Same process | Separate process |
| Performance impact | Higher (affects main thread) | Lower (minimal main thread impact) |
| Memory sharing | Direct | Via serialization |
| Configuration complexity | Simpler | More complex |
| Maturity | Stable | Experimental |
| Use case | Lower volumes, simpler setup | High volume, production systems |

## Best Practices

1. **Choose the right interval**: Balance between granularity and storage requirements
   - Hourly or daily profiles are common for most applications
   - High-frequency data may need shorter intervals
   
2. **Close properly**: Always use the context manager (`with` statement) or explicitly call `close()` to ensure final profiles are written

3. **Configure WhyLabs writers appropriately**: When using the WhyLabs writer with rolling loggers, ensure your interval is at least 5 minutes to avoid API rate limits

4. **Handle memory considerations**: For high-volume data:
   - Use `ProcessRollingLogger` to isolate memory usage
   - Consider shorter roll intervals to limit profile size
   - Use `skip_empty=True` to avoid writing empty profiles

Sources: [python/tests/api/logger/test_rolling.py:186-218]()

## WhyLabs Integration Considerations

When using `TimedRollingLogger` with the WhyLabs writer, there are special requirements:

- Minimum interval of 5 minutes to avoid hitting API rate limits
- Will raise a `BadConfigError` if configured improperly

```python
# This raises BadConfigError: must be at least five minutes
with why.logger(mode="rolling", interval=1, when="S") as logger:
    logger.append_writer("whylabs")

# This works correctly
with why.logger(mode="rolling", interval=5, when="M") as logger:
    logger.append_writer("whylabs")
```

Sources: [python/tests/api/logger/test_rolling.py:207-218]()

---

# Page: Data Segmentation

# Data Segmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/tests/api/logger/test_rolling.py](python/tests/api/logger/test_rolling.py)
- [python/tests/api/logger/test_segments.py](python/tests/api/logger/test_segments.py)
- [python/tests/api/store/test_sqlite_store.py](python/tests/api/store/test_sqlite_store.py)
- [python/tests/core/view/test_dataset_profile_view.py](python/tests/core/view/test_dataset_profile_view.py)
- [python/whylogs/api/logger/logger.py](python/whylogs/api/logger/logger.py)
- [python/whylogs/api/logger/result_set.py](python/whylogs/api/logger/result_set.py)
- [python/whylogs/api/logger/rolling.py](python/whylogs/api/logger/rolling.py)
- [python/whylogs/api/logger/segment_processing.py](python/whylogs/api/logger/segment_processing.py)
- [python/whylogs/api/logger/transient.py](python/whylogs/api/logger/transient.py)
- [python/whylogs/core/dataset_profile.py](python/whylogs/core/dataset_profile.py)
- [python/whylogs/core/segmentation_partition.py](python/whylogs/core/segmentation_partition.py)
- [python/whylogs/core/view/dataset_profile_view.py](python/whylogs/core/view/dataset_profile_view.py)
- [python/whylogs/core/view/segmented_dataset_profile_view.py](python/whylogs/core/view/segmented_dataset_profile_view.py)
- [python/whylogs/migration/converters.py](python/whylogs/migration/converters.py)

</details>



This document explains whylogs' data segmentation capabilities, which enable profiling data by different dimensions or criteria. Data segmentation allows you to break down your dataset into logical segments (subgroups) and generate separate statistical profiles for each segment. This is particularly useful for monitoring data across different categories, analyzing data drift by segment, and identifying issues in specific subsets of your data.

For information about rolling loggers that help with time-based segmentation, see [Rolling Loggers](#3.2).

## Overview of Data Segmentation

Data segmentation in whylogs works by dividing your data based on the values in one or more columns, then creating separate profiles for each resulting segment. These segmented profiles can be processed, analyzed, and visualized individually.

```mermaid
flowchart TD
    A["Input Data"] --> B["Segmentation\nPartition"]
    B --> C1["Segment 1"]
    B --> C2["Segment 2"]
    B --> C3["Segment 3"]
    C1 --> D1["Profile 1"]
    C2 --> D2["Profile 2"]
    C3 --> D3["Profile 3"]
    D1 --> E["SegmentedResultSet"]
    D2 --> E
    D3 --> E
    
    subgraph "Segment Processing"
        B
        C1
        C2
        C3
    end
```

Sources:
- [python/whylogs/core/segmentation_partition.py:81-83]()
- [python/whylogs/api/logger/segment_processing.py:157-199]()

## Key Components of Data Segmentation

The segmentation system consists of several key components that work together:

```mermaid
classDiagram
    class SegmentationPartition {
        +name: str
        +mapper: ColumnMapperFunction
        +filter: SegmentFilter
        +id: str
        +simple: bool
    }
    
    class ColumnMapperFunction {
        +col_names: List[str]
        +map: Callable
        +explicit_names: List[str]
        +id: str
        +set_explicit_names()
    }
    
    class SegmentFilter {
        +filter_function: Callable
        +query_string: str
    }
    
    class Segment {
        +key: Tuple[str]
        +parent_id: str
    }
    
    class SegmentedResultSet {
        +segments: Dict
        +partitions: List
        +count: int
        +merge()
        +view()
        +write()
    }
    
    SegmentationPartition o-- ColumnMapperFunction
    SegmentationPartition o-- SegmentFilter
    SegmentedResultSet o-- SegmentationPartition
    SegmentedResultSet *-- Segment
```

Sources:
- [python/whylogs/core/segmentation_partition.py:15-83]()
- [python/whylogs/api/logger/result_set.py:310-577]()

### SegmentationPartition

A `SegmentationPartition` defines how data should be partitioned. It specifies the columns to segment on and optional filtering criteria.

Key properties:
- `name`: A unique name for the partition
- `mapper`: Specifies which columns to use for segmentation
- `filter`: Optional filter to apply before segmentation
- `simple`: Indicates if the partition uses simple column-based segmentation (true) or a custom mapping function (false)

Sources:
- [python/whylogs/core/segmentation_partition.py:47-79]()

### ColumnMapperFunction

The `ColumnMapperFunction` defines how data is mapped to segments:

- Can segment based on specified column names (`col_names`)
- Supports custom mapping functions for advanced segmentation
- Can include explicit segment keys specified at logging time (`explicit_names`)

Sources:
- [python/whylogs/core/segmentation_partition.py:15-40]()

### SegmentFilter

A `SegmentFilter` specifies conditions to filter data before segmentation:

- Can use a `filter_function` for programmatic filtering
- Can use a `query_string` for pandas-style querying

Sources:
- [python/whylogs/core/segmentation_partition.py:41-46]()

### SegmentedResultSet

The `SegmentedResultSet` holds the results of segmented profiling:

- Contains profiles for each segment
- Organized by partition
- Provides methods for accessing, merging, and writing segmented results

Sources:
- [python/whylogs/api/logger/result_set.py:310-577]()

## Using Data Segmentation

### Basic Segmentation by Column

The simplest way to use segmentation is by a single column value:

```python
import whylogs as why
from whylogs.core.schema import DatasetSchema
from whylogs.core.segmentation_partition import segment_on_column

# Create a segmentation schema on the "category" column
segment_schema = DatasetSchema(segments=segment_on_column("category"))

# Log data with segmentation
results = why.log(df, schema=segment_schema)

# Results will be a SegmentedResultSet containing a profile for each unique value in the "category" column
```

The `segment_on_column()` function is a convenience method that creates a `SegmentationPartition` with a `ColumnMapperFunction` configured for the specified column.

Sources:
- [python/whylogs/core/segmentation_partition.py:81-83]()
- [python/tests/api/logger/test_segments.py:34-62]()

### Segmentation Process Flow

When you log data with a segmentation schema, the following process occurs:

```mermaid
sequenceDiagram
    participant User
    participant Logger
    participant SegmentProcessing
    participant SegmentedResultSet
    participant DatasetProfile
    
    User->>Logger: why.log(data, schema=segmented_schema)
    Logger->>SegmentProcessing: segment_processing()
    
    SegmentProcessing->>SegmentProcessing: Group data by segment columns
    
    loop For each segment
        SegmentProcessing->>DatasetProfile: Create profile
        SegmentProcessing->>DatasetProfile: Track data in segment
    end
    
    SegmentProcessing->>SegmentedResultSet: Create SegmentedResultSet
    SegmentedResultSet-->>Logger: Return result
    Logger-->>User: Return SegmentedResultSet
```

Sources:
- [python/whylogs/api/logger/segment_processing.py:157-199]()
- [python/whylogs/api/logger/logger.py:79-145]()

### Multi-Column Segmentation

You can segment on multiple columns by creating a custom `SegmentationPartition`:

```python
from whylogs.core.segmentation_partition import SegmentationPartition, ColumnMapperFunction

# Create a multi-column segmentation partition
segmentation_partition = SegmentationPartition(
    name="region_product", 
    mapper=ColumnMapperFunction(col_names=["region", "product_type"])
)
segmentation_schema = DatasetSchema(segments={segmentation_partition.name: segmentation_partition})

# Log data with multi-column segmentation
results = why.log(df, schema=segmentation_schema)
```

With multi-column segmentation, a unique segment is created for each unique combination of values in the specified columns.

Sources:
- [python/tests/api/logger/test_segments.py:336-367]()

### Filtered Segmentation

You can apply filtering before segmentation to include only data points that match certain criteria:

```python
from whylogs.core.segmentation_partition import SegmentFilter

# Create segmentation on "product_type" but only include high-value items
segments = segment_on_column("product_type")
segments["product_type"].filter = SegmentFilter(filter_function=lambda df: df.price > 100)

# Log data with filtered segmentation
results = why.log(df, schema=DatasetSchema(segments=segments))
```

The filter can be a function or a pandas query string.

Sources:
- [python/tests/api/logger/test_segments.py:225-262]()
- [python/whylogs/api/logger/segment_processing.py:96-116]()

### Manual Segment Key Values

You can add explicit segmentation keys at logging time without them being present in the data:

```python
# Add version information to segments
results = why.log(
    df, 
    schema=DatasetSchema(segments=segment_on_column("category")),
    segment_key_values={"version": "1.2.3", "environment": "production"}
)
```

This creates segments based on the combination of the column value and the provided key values.

Sources:
- [python/tests/api/logger/test_segments.py:97-132]()
- [python/whylogs/api/logger/segment_processing.py:70-74]()

## Working with Segmented Results

### Accessing Segments

After logging data with segmentation, you can access the individual segments and their profiles:

```python
# Get all segments
segments = results.segments()

# Get a specific segment's profile
segment = segments[0]  # First segment
profile = results.profile(segment=segment)

# Get the profile view for visualization or writing
profile_view = results.view(segment=segment)
```

Sources:
- [python/whylogs/api/logger/result_set.py:324-344]()
- [python/whylogs/api/logger/result_set.py:350-509]()

### Writing Segmented Profiles

Segmented profiles can be written to files or other storage:

```python
# Write all segments to files
results.writer("local").write()

# Write to WhyLabs
results.writer("whylabs").write()
```

Each segment will be written as a separate file by default.

Sources:
- [python/whylogs/api/logger/result_set.py:346-452]()

### Merging Segmented Results

You can merge multiple segmented results:

```python
# Merge two segmented results
merged_results = results1.merge(results2)
```

When merging, profiles for the same segment are combined, and new segments are added.

Sources:
- [python/whylogs/api/logger/result_set.py:559-577]()
- [python/tests/api/logger/test_segments.py:485-520]()

## Segmentation with Time-Based Rolling Loggers

You can combine segmentation with rolling loggers to segment data over time:

```mermaid
flowchart TD
    A["Input Data Stream"] --> B["TimedRollingLogger\nwith Segmentation"]
    B --> C["Time-based Rollover"]
    C --> D["Multiple Segment\nProfiles per Interval"]
    D --> E1["Write Segment 1\nProfiles"]
    D --> E2["Write Segment 2\nProfiles"]
    D --> E3["Write Segment 3\nProfiles"]
```

The `TimedRollingLogger` supports segmentation schemas and will periodically flush segmented profiles based on the configured interval.

Sources:
- [python/whylogs/api/logger/rolling.py:63-262]()
- [python/tests/api/logger/test_rolling.py:249-269]()

## Serialization and Storage

Segmented profiles include metadata about their segments:

```mermaid
flowchart TD
    A["SegmentedDatasetProfileView"] --> B["Serialization"]
    B --> C1["Segment Tags"]
    B --> C2["Segment Metadata"]
    B --> C3["Profile Data"]
    C1 --> D["Stored Profile"]
    C2 --> D
    C3 --> D
```

Key metadata stored with segmented profiles:

- `segp_id`: Partition ID
- `segp_name`: Partition name
- `segp_col`: Segmentation column (for single-column segmentation)
- `segp_cols`: Segmentation columns (for multi-column segmentation)
- `whylogs.tag.{column_name}`: Segment value for the column

Sources:
- [python/whylogs/core/view/segmented_dataset_profile_view.py:37-242]()
- [python/whylogs/migration/converters.py:67-109]()
- [python/tests/core/view/test_dataset_profile_view.py:222-249]()

## Limitations and Best Practices

### Performance Considerations

Segmentation creates separate profiles for each segment, which can increase memory usage and processing time:

- The system limits the maximum number of partitions to 10 (`_MAX_SEGMENT_PARTITIONS`)
- There are warnings for large numbers of segments (>200 segments)
- Error is raised for extremely large numbers of segments (>2000 segments)

Sources:
- [python/whylogs/core/segmentation_partition.py:11-12]()
- [python/whylogs/api/logger/segment_processing.py:167-169]()

### Best Practices

1. **Choose segmentation columns carefully**: Select columns with a reasonable number of unique values
2. **Use filters**: Apply filters to reduce the number of segments
3. **Merge results**: Periodically merge related segmented results to reduce storage
4. **Consider time-based partitioning**: Combine with rolling loggers for time-based segmentation

## Integration with WhyLabs

Segmented profiles can be uploaded to WhyLabs with segment information preserved:

```python
# Upload segmented profiles to WhyLabs
results.writer("whylabs").write()
```

The segmentation metadata is converted to WhyLabs tags, allowing you to filter and organize your profiles in the WhyLabs platform.

Sources:
- [python/whylogs/api/logger/result_set.py:390-418]()

## Implementation Details

### Segment Caching

For streaming or incremental data, the `SegmentCache` helps maintain profiles for segments over time:

```python
# TimedRollingLogger automatically sets up a segment cache when a segmentation schema is provided
logger = why.logger(
    schema=DatasetSchema(segments=segment_on_column("category")),
    mode="rolling",
    interval=1,
    when="H"
)
```

Sources:
- [python/whylogs/api/logger/rolling.py:113-116]()

### Metadata Propagation

Metadata set at the logger level is propagated to all segment profiles:

```python
# Metadata will be included in all segmented profiles
logger = why.logger(
    schema=DatasetSchema(segments=segment_on_column("category")),
    metadata={"version": "1.2.3", "source": "production"}
)
```

Sources:
- [python/whylogs/api/logger/logger.py:125-126]()
- [python/tests/api/logger/test_rolling.py:316-344]()

---

# Page: WhyLabs Integration

# WhyLabs Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/examples/basic/Getting_Started_with_UDFs.ipynb](python/examples/basic/Getting_Started_with_UDFs.ipynb)
- [python/examples/integrations/Guest Session.ipynb](python/examples/integrations/Guest Session.ipynb)
- [python/examples/integrations/writers/Getting_Started_with_WhyLabsV1.ipynb](python/examples/integrations/writers/Getting_Started_with_WhyLabsV1.ipynb)
- [python/examples/integrations/writers/Writing_Feature_Weights_to_WhyLabs.ipynb](python/examples/integrations/writers/Writing_Feature_Weights_to_WhyLabs.ipynb)
- [python/examples/integrations/writers/Writing_Reference_Profiles_to_WhyLabs.ipynb](python/examples/integrations/writers/Writing_Reference_Profiles_to_WhyLabs.ipynb)
- [python/examples/integrations/writers/Writing_to_WhyLabs.ipynb](python/examples/integrations/writers/Writing_to_WhyLabs.ipynb)
- [python/examples/integrations/writers/images/reference_profile.png](python/examples/integrations/writers/images/reference_profile.png)
- [python/poetry.lock](python/poetry.lock)
- [python/tests/api/writer/test_whylabs.py](python/tests/api/writer/test_whylabs.py)
- [python/tests/api/writer/test_whylabs_integration.py](python/tests/api/writer/test_whylabs_integration.py)
- [python/whylogs/api/whylabs/session/config.py](python/whylogs/api/whylabs/session/config.py)
- [python/whylogs/api/whylabs/session/notebook_logger.py](python/whylogs/api/whylabs/session/notebook_logger.py)
- [python/whylogs/api/whylabs/session/prompts.py](python/whylogs/api/whylabs/session/prompts.py)
- [python/whylogs/api/whylabs/session/session.py](python/whylogs/api/whylabs/session/session.py)
- [python/whylogs/api/whylabs/session/session_manager.py](python/whylogs/api/whylabs/session/session_manager.py)
- [python/whylogs/api/whylabs/session/session_types.py](python/whylogs/api/whylabs/session/session_types.py)
- [python/whylogs/api/writer/whylabs.py](python/whylogs/api/writer/whylabs.py)
- [python/whylogs/api/writer/whylabs_client.py](python/whylogs/api/writer/whylabs_client.py)

</details>



This page documents the integration between whylogs and WhyLabs, the observability platform where whylogs profiles can be stored, visualized, and monitored. Understanding this integration is essential for users who want to leverage the full capabilities of whylogs by connecting it to WhyLabs for monitoring data quality, data drift, and model performance.

For information about other types of integrations, see [Integrations](#6).

## Overview of WhyLabs Integration

The WhyLabs integration allows users to:

1. Upload profiles generated by whylogs to WhyLabs for storage and visualization
2. Upload reference profiles for comparison and drift detection
3. Tag columns as inputs or outputs for model monitoring
4. Send feature weights for monitoring feature importance
5. Use transactions for batch uploads
6. Tag custom performance metrics

```mermaid
flowchart TD
    A["whylogs Profiles"] --> B["WhyLabsWriter"]
    B --> C["WhyLabs Platform"]
    
    D["Session Management"] --> B
    E["Authentication"] --> D
    
    F["Feature Weights"] --> B
    G["Reference Profiles"] --> B
    H["Transactions"] --> B
    
    subgraph "WhyLabs Integration"
        B
        D
        E
        F
        G
        H
    end
```

Sources:
- [python/whylogs/api/writer/whylabs.py:25-255]()
- [python/whylogs/api/writer/whylabs_client.py:134-366]()

## Authentication and Session Management

Before using the WhyLabs integration, you need to authenticate with WhyLabs through a session. There are three types of sessions:

1. **WhyLabs API Key Session** - Authenticated with a WhyLabs API key
2. **WhyLabs Anonymous Session** - Data is sent anonymously to WhyLabs
3. **Local Session** - No data is sent to WhyLabs (local-only)

### Session Initialization

The session is typically initialized using `why.init()`:

```mermaid
sequenceDiagram
    participant App as Application
    participant Init as why.init()
    participant SM as SessionManager
    participant Config as SessionConfig
    participant Session as Session Class
    
    App->>Init: why.init(...)
    Init->>Config: Create configuration
    Config->>Config: Determine session type
    Config->>SM: Initialize session
    SM->>Session: Create appropriate session
    Note over Session: LocalSession, GuestSession, or ApiKeySession
    Session-->>App: Return session
```

Sources:
- [python/whylogs/api/whylabs/session/session_manager.py:57-155]()
- [python/whylogs/api/whylabs/session/config.py:66-74]()
- [python/whylogs/api/whylabs/session/session.py:52-63]()

### Authentication Methods

WhyLabs authentication can be configured through:

1. **Direct parameters**: Providing credentials directly to `why.init()`
2. **Environment variables**: Setting `WHYLABS_API_KEY`, `WHYLABS_DEFAULT_ORG_ID`, and `WHYLABS_DEFAULT_DATASET_ID`
3. **Configuration file**: Stored in the user's config directory
4. **Interactive prompts**: In notebook environments

Sources:
- [python/whylogs/api/whylabs/session/config.py:111-145]()
- [python/whylogs/api/whylabs/session/prompts.py:30-93]()

## Using WhyLabsWriter

The `WhyLabsWriter` class is the primary interface for uploading profiles to WhyLabs.

### Basic Usage

```mermaid
flowchart LR
    A["why.log(data)"] --> B["profile"]
    B --> C["profile.writer('whylabs')"]
    C --> D["write()"]
    D --> E["WhyLabs Platform"]
```

The typical pattern for uploading profiles is:

1. Create a profile with `why.log()`
2. Get a writer with `profile.writer('whylabs')`
3. Upload with `write()`

Sources:
- [python/whylogs/api/writer/whylabs.py:227-252]()
- [python/examples/integrations/writers/Writing_to_WhyLabs.ipynb:305-369]()

### WhyLabsWriter Options

The `WhyLabsWriter` can be configured with several options:

| Option | Description |
|--------|-------------|
| `org_id` | WhyLabs organization ID |
| `dataset_id` | WhyLabs dataset/model ID |
| `api_key` | WhyLabs API key |
| `reference_profile_name` | Name for reference profile upload |
| `ssl_ca_cert` | SSL certificate path |
| `timeout_seconds` | Request timeout |
| `transaction_id` | Transaction ID for batch uploads |
| `prefer_sync` | Use synchronous uploads |

These options can be set via the `option()` method:

```python
writer = profile.writer("whylabs").option(dataset_id="model-1234")
```

Sources:
- [python/whylogs/api/writer/whylabs_client.py:302-366]()
- [python/whylogs/api/writer/whylabs.py:70-80]()

## Upload Mechanisms

WhyLabs supports several types of profile uploads:

### Batch Profile Uploads

The standard way to upload regular profiles for monitoring:

```python
profile = why.log(data)
profile.writer("whylabs").write()
```

Sources:
- [python/examples/integrations/writers/Writing_to_WhyLabs.ipynb:338-369]()

### Reference Profiles

Reference profiles serve as baselines for comparison:

```python
profile = why.log(data)
profile.writer("whylabs").option(reference_profile_name="baseline").write()
```

Sources:
- [python/examples/integrations/writers/Writing_Reference_Profiles_to_WhyLabs.ipynb:396-432]()
- [python/whylogs/api/writer/whylabs.py:241-252]()

### Transactions for Batch Uploads

Transactions allow uploading multiple profiles as a single batch:

```mermaid
sequenceDiagram
    participant App as Application
    participant Writer as WhyLabsWriter
    participant Client as WhyLabsClient
    participant Platform as WhyLabs Platform
    
    App->>Writer: start_transaction()
    Writer->>Client: get_transaction_id()
    Client->>Platform: Create transaction
    Client-->>Writer: Return transaction ID
    
    loop Multiple Profiles
        App->>Writer: write(profile)
        Writer->>Client: Upload profile to transaction
    end
    
    App->>Writer: commit_transaction()
    Writer->>Client: commit_transaction()
    Client->>Platform: Commit transaction
    Platform-->>App: Transaction complete
```

There are two ways to use transactions:

1. **Explicit transaction management**:
   ```python
   writer = WhyLabsWriter()
   writer.start_transaction()
   writer.write(profile1)
   writer.write(profile2)
   writer.commit_transaction()
   ```

2. **Context manager**:
   ```python
   with WhyLabsTransaction(writer) as tx:
       writer.write(profile1)
       writer.write(profile2)
   ```

Sources:
- [python/whylogs/api/writer/whylabs.py:172-214]()
- [python/whylogs/api/writer/whylabs.py:255-265]()
- [python/tests/api/writer/test_whylabs_integration.py:607-646]()

## Feature Weights and Performance Metrics

### Feature Weights

Feature weights track feature importance values for model interpretation:

```python
from whylogs.core.feature_weights import FeatureWeights

weights = FeatureWeights({"feature1": 0.7, "feature2": 0.3})
writer = WhyLabsWriter()
writer.write(weights)
```

Sources:
- [python/whylogs/api/writer/whylabs.py:146-170]()
- [python/examples/integrations/writers/Writing_Feature_Weights_to_WhyLabs.ipynb:300-304]()

### Custom Performance Metrics

Tag columns as custom performance metrics for specialized monitoring:

```python
writer = WhyLabsWriter()
writer.tag_custom_performance_column("accuracy", "Model Accuracy", "mean")
```

Sources:
- [python/whylogs/api/writer/whylabs.py:118-139]()
- [python/whylogs/api/writer/whylabs_client.py:442-458]()
- [python/tests/api/writer/test_whylabs_integration.py:562-580]()

## Tag Input and Output Columns

You can tag columns as inputs or outputs for better organization in WhyLabs:

```python
writer = WhyLabsWriter()
writer.tag_input_columns(["feature1", "feature2"])
writer.tag_output_columns(["prediction"])
```

Sources:
- [python/whylogs/api/writer/whylabs.py:100-116]()
- [python/whylogs/api/writer/whylabs_client.py:381-440]()
- [python/tests/api/writer/test_whylabs_integration.py:511-528]()

## WhyLabs Client Architecture

The underlying client architecture that handles communication with WhyLabs:

```mermaid
classDiagram
    class WhyLabsWriter {
        +write(file)
        +start_transaction()
        +commit_transaction()
        +abort_transaction()
        +tag_input_columns()
        +tag_output_columns()
        +tag_custom_performance_column()
        +write_feature_weights()
        +get_feature_weights()
    }
    
    class WhyLabsClient {
        -_org_id
        -_dataset_id
        -_api_key
        -_transaction_id
        +option()
        +tag_input_columns()
        +tag_output_columns()
        +tag_custom_performance_column()
        +get_transaction_id()
        +commit_transaction()
        +abort_transaction()
    }
    
    class WhyLabsTransaction {
        +__enter__()
        +__exit__()
    }
    
    WhyLabsWriter --> WhyLabsClient : uses
    WhyLabsWriter --> WhyLabsTransaction : creates
    
    class WhylabsClientCache {
        +get_client()
        +reset()
    }
    
    WhyLabsClient --> WhylabsClientCache : uses
```

Sources:
- [python/whylogs/api/writer/whylabs.py:25-266]()
- [python/whylogs/api/writer/whylabs_client.py:134-366]()

## Integration Flow with WhyLabs

The complete flow of data from whylogs to WhyLabs:

```mermaid
sequenceDiagram
    participant App as Application
    participant Log as why.log()
    participant Profile as DatasetProfileView
    participant Writer as WhyLabsWriter
    participant Client as WhyLabsClient
    participant WhyLabs as WhyLabs Platform
    
    App->>Log: why.log(data)
    Log->>Profile: Generate profile
    App->>Writer: Get writer
    App->>Writer: write(profile)
    
    alt Regular Upload
        Writer->>Client: Upload profile
        Client->>WhyLabs: Get upload URL
        WhyLabs-->>Client: Return upload URL
        Client->>WhyLabs: Upload profile data
        WhyLabs-->>Client: Confirm upload
    else Reference Profile Upload
        Writer->>Client: Upload as reference
        Client->>WhyLabs: Get reference upload URL
        WhyLabs-->>Client: Return upload URL
        Client->>WhyLabs: Upload profile data
        WhyLabs-->>Client: Confirm upload
    else Transaction Upload
        Writer->>Client: Add to transaction
        Client->>WhyLabs: Get transaction upload URL
        WhyLabs-->>Client: Return upload URL
        Client->>WhyLabs: Upload profile data
        Writer->>Client: Commit transaction
        Client->>WhyLabs: Commit transaction
    end
    
    Client-->>Writer: Return result
    Writer-->>App: Return status
```

Sources:
- [python/whylogs/api/writer/whylabs.py:227-252]()
- [python/whylogs/api/writer/whylabs_client.py:134-366]()

## Session Types and Automatic Uploads

WhyLabs integration supports automatic uploads when enabled with the `upload_on_log` parameter:

```mermaid
flowchart TD
    A["why.init(upload_on_log=True)"] --> B["Session With Automatic Upload"]
    B --> C["why.log(data)"]
    C --> D{Session Type?}
    
    D -->|WhyLabs API Key| E["Upload to WhyLabs"]
    D -->|Anonymous| F["Anonymous Upload"]
    D -->|Local| G["No Upload"]
    
    E --> H["View in WhyLabs"]
    F --> I["View in WhyLabs Anonymous"]
```

With automatic uploads, the profile is uploaded directly after calling `why.log()` without requiring explicit calls to `writer("whylabs").write()`.

Sources:
- [python/whylogs/api/whylabs/session/session_manager.py:57-132]()
- [python/whylogs/api/whylabs/session/notebook_logger.py:59-111]()
- [python/examples/integrations/Guest Session.ipynb:72-74]()

## Configuration Details

Configuration for WhyLabs integration can be specified in multiple ways:

| Configuration Method | Description |
|----------------------|-------------|
| Environment Variables | `WHYLABS_API_KEY`, `WHYLABS_DEFAULT_ORG_ID`, `WHYLABS_DEFAULT_DATASET_ID` |
| Configuration File | In the user's config directory |
| `why.init()` Parameters | Direct parameters to the init function |
| `WhyLabsWriter` Parameters | When creating the writer object |
| `option()` Method | Runtime configuration changes |

Sources:
- [python/whylogs/api/whylabs/session/config.py:38-63]()
- [python/whylogs/api/whylabs/session/session_manager.py:57-132]()
- [python/whylogs/api/writer/whylabs.py:70-80]()

## API Key Format and Session Authentication

WhyLabs API keys have a specific format that includes:

1. **Key ID**: The first part of the API key
2. **Secret**: The middle part (after the first period)
3. **Organization ID**: The part after the colon

Example format: `KEY_ID.SECRET:ORG_ID`

Depending on whether these credentials are available, the system will choose the appropriate session type:

```mermaid
flowchart TD
    A["why.init()"] --> B{API Key Provided?}
    B -->|Yes| C["WhyLabs Session"]
    B -->|No| D{In Notebook?}
    
    D -->|Yes| E["Prompt for Session Type"]
    D -->|No| F{allow_anonymous?}
    
    F -->|Yes| G["Anonymous Session"]
    F -->|No| H{allow_local?}
    
    H -->|Yes| I["Local Session"]
    H -->|No| J["Error"]
    
    E --> K["User Selection"]
    K --> C
    K --> G
    K --> I
```

Sources:
- [python/whylogs/api/whylabs/session/session_types.py:130-173]()
- [python/whylogs/api/whylabs/session/session_manager.py:57-132]()
- [python/whylogs/api/whylabs/session/config.py:188-262]()

## WhyLabs Integration in notebooks

When using whylogs in Jupyter notebooks with WhyLabs integration, the system provides enhanced user experience with automatic URL generation for visualizing profiles:

```mermaid
sequenceDiagram
    participant User as User
    participant Notebook as Jupyter Notebook
    participant WhyLogs as why.log()
    participant Session as Session Manager
    participant WhyLabs as WhyLabs Platform
    
    User->>Notebook: Execute cell with why.log()
    Notebook->>WhyLogs: Call why.log()
    WhyLogs->>Session: Upload profile
    Session->>WhyLabs: Upload to WhyLabs
    WhyLabs-->>Session: Return profile URL
    Session-->>Notebook: Display URL for visualization
    Notebook-->>User: Show clickable link
```

Sources:
- [python/whylogs/api/whylabs/session/notebook_logger.py:59-111]()
- [python/examples/integrations/Guest Session.ipynb:72-99]()

---

# Page: Session Management

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/examples/basic/Getting_Started_with_UDFs.ipynb](python/examples/basic/Getting_Started_with_UDFs.ipynb)
- [python/examples/integrations/Guest Session.ipynb](python/examples/integrations/Guest Session.ipynb)
- [python/examples/integrations/writers/Getting_Started_with_WhyLabsV1.ipynb](python/examples/integrations/writers/Getting_Started_with_WhyLabsV1.ipynb)
- [python/examples/integrations/writers/Writing_Feature_Weights_to_WhyLabs.ipynb](python/examples/integrations/writers/Writing_Feature_Weights_to_WhyLabs.ipynb)
- [python/examples/integrations/writers/Writing_Reference_Profiles_to_WhyLabs.ipynb](python/examples/integrations/writers/Writing_Reference_Profiles_to_WhyLabs.ipynb)
- [python/examples/integrations/writers/Writing_to_WhyLabs.ipynb](python/examples/integrations/writers/Writing_to_WhyLabs.ipynb)
- [python/examples/integrations/writers/images/reference_profile.png](python/examples/integrations/writers/images/reference_profile.png)
- [python/whylogs/api/whylabs/session/config.py](python/whylogs/api/whylabs/session/config.py)
- [python/whylogs/api/whylabs/session/notebook_logger.py](python/whylogs/api/whylabs/session/notebook_logger.py)
- [python/whylogs/api/whylabs/session/prompts.py](python/whylogs/api/whylabs/session/prompts.py)
- [python/whylogs/api/whylabs/session/session.py](python/whylogs/api/whylabs/session/session.py)
- [python/whylogs/api/whylabs/session/session_manager.py](python/whylogs/api/whylabs/session/session_manager.py)
- [python/whylogs/api/whylabs/session/session_types.py](python/whylogs/api/whylabs/session/session_types.py)

</details>



## Overview

Session Management in whylogs provides the authentication and configuration framework for interacting with the WhyLabs platform. It handles credentials, configuration persistence, and API connectivity, allowing users to easily upload profiles to WhyLabs for visualization and monitoring.

For information about writing profiles directly to WhyLabs using writers, see [WhyLabs Writers](#4.2).

Sources:
- [python/whylogs/api/whylabs/session/session.py:52-71]()
- [python/whylogs/api/whylabs/session/session_manager.py:17-33]()

## Session Types

whylogs supports three types of sessions:

1. **WHYLABS** - Authenticated session with API key, allows uploading profiles to a specific organization and project
2. **WHYLABS_ANONYMOUS** - Anonymous session that enables uploading profiles without an account
3. **LOCAL** - Session that doesn't upload profiles anywhere

```mermaid
classDiagram
    class "Session" {
        <<abstract>>
        +get_type()
        +get_config()
        +upload_reference_profiles()
        +upload_batch_profile()
    }
    
    class "ApiKeySession" {
        -api_key
        -org_id
        -_whylabs_log_api
        +upload_reference_profiles()
        +upload_batch_profile()
    }
    
    class "GuestSession" {
        -_whylabs_session_api
        -_user_guid
        +upload_reference_profiles()
        +upload_batch_profile()
    }
    
    class "LocalSession" {
        +upload_reference_profiles()
        +upload_batch_profile()
    }
    
    Session <|-- ApiKeySession
    Session <|-- GuestSession
    Session <|-- LocalSession
    
    note for ApiKeySession "Used with WhyLabs API key\nUploads to specific org and project"
    note for GuestSession "Anonymous uploads\nNo account required"
    note for LocalSession "No uploads\nLocal-only profiling"
```

Sources:
- [python/whylogs/api/whylabs/session/session.py:52-71]()
- [python/whylogs/api/whylabs/session/session.py:73-239]()
- [python/whylogs/api/whylabs/session/session.py:242-251]()
- [python/whylogs/api/whylabs/session/session.py:254-341]()
- [python/whylogs/api/whylabs/session/session_types.py:118-122]()

## Session Initialization

Sessions are typically initialized through the `why.init()` function, which determines the appropriate session type based on the provided parameters and environment.

```mermaid
flowchart TD
    A["why.init()"] --> B{Is Reinit?}
    B -- "Yes" --> C["Reset SessionManager"]
    B -- "No" --> D{Session Exists?}
    
    C --> E["Create New Session"]
    D -- "Yes" --> F["Return Existing Session"]
    D -- "No" --> E
    
    E --> G{Explicit API Key?}
    G -- "Yes" --> H["Create ApiKeySession"]
    G -- "No" --> I{API Key in Env/Config?}
    
    I -- "Yes" --> H
    I -- "No" --> J{Interactive Environment?}
    
    J -- "Yes" --> K["Prompt User for Session Type"]
    J -- "No" --> L{Allow Anonymous?}
    
    K --> M["Create Selected Session Type"]
    
    L -- "Yes" --> N["Create GuestSession"]
    L -- "No" --> O{Allow Local?}
    O -- "Yes" --> P["Create LocalSession"]
    O -- "No" --> Q["Raise Exception"]
    
    M --> R["Return Session"]
    H --> R
    N --> R
    P --> R
    F --> R
```

Common initialization patterns:

```python
# Basic init - uses environment variables or config file if available
import whylogs as why
why.init()

# Explicitly setting session type with API key
why.init(whylabs_api_key="YOUR_API_KEY", default_dataset_id="model-123")

# Anonymous session
why.init(allow_anonymous=True, allow_local=False)

# Local session only
why.init(force_local=True)

# Automatic upload on log
why.init(upload_on_log=True)
```

Sources:
- [python/whylogs/api/whylabs/session/session_manager.py:57-156]()
- [python/examples/integrations/writers/Writing_to_WhyLabs.ipynb:127-133]()
- [python/examples/integrations/Guest Session.ipynb:71-74]()

## Session Manager

SessionManager is a singleton that manages the current session instance. It handles session creation, initialization, and access throughout the application.

```mermaid
classDiagram
    class "SessionManager" {
        -_instance: SessionManager
        -session: Session
        +init(session_config): SessionManager
        +reset()
        +get_instance(): SessionManager
        +is_active(): bool
    }
    
    class "Session" {
        <<abstract>>
    }
    
    class "SessionConfig" {
        +get_session_type()
        +get_api_key()
        +get_org_id()
        +get_default_dataset_id()
    }
    
    SessionManager --> "1" Session: manages
    SessionManager --> "1" SessionConfig: uses
```

The `init()` function in `session_manager.py` serves as the main entry point for session initialization and wraps the SessionManager functionality in a user-friendly interface.

Sources:
- [python/whylogs/api/whylabs/session/session_manager.py:17-55]()
- [python/whylogs/api/whylabs/session/session_manager.py:57-131]()

## Session Configuration

Session configuration is managed by the `SessionConfig` class, which handles loading and saving configuration from environment variables and config files.

### Configuration Sources

Configuration is loaded from the following sources, in order of precedence:

1. Parameters passed to `why.init()`
2. Environment variables
3. Configuration file
4. Interactive prompts (when in a notebook environment)

### Main Configuration Options

| Configuration | Environment Variable | Description |
|---------------|---------------------|-------------|
| API Key | `WHYLABS_API_KEY` | WhyLabs API key for authentication |
| Organization ID | `WHYLABS_DEFAULT_ORG_ID` | Default WhyLabs organization ID |
| Default Dataset ID | `WHYLABS_DEFAULT_DATASET_ID` | Default WhyLabs dataset/model ID |
| Session ID | `WHYLABS_SESSION_ID` | Session ID for anonymous sessions |
| WhyLabs API Endpoint | `WHYLABS_API_ENDPOINT` | Custom WhyLabs API endpoint |
| Upload on Log | - | Whether to automatically upload profiles on `why.log()` |

### Configuration Flow

```mermaid
flowchart TD
    A["SessionConfig"] --> B["Load from init parameters"]
    B --> C["Load from environment variables"]
    C --> D["Load from config file"]
    D --> E{Is interactive?}
    E -- "Yes" --> F["Prompt user for missing values"]
    E -- "No" --> G["Use defaults"]
    F --> H["Final configuration"]
    G --> H
```

Sources:
- [python/whylogs/api/whylabs/session/config.py:77-428]()
- [python/whylogs/api/whylabs/session/config.py:38-49]()
- [python/whylogs/api/whylabs/session/config.py:52-63]()

## API Key Management

whylogs supports two versions of API keys:

1. **V1 API Keys**: Format `key_id.key`
2. **V2 API Keys**: Format `key_id.key:org_id` (includes organization ID)

The Session system automatically parses and validates API keys, extracting the relevant components.

```mermaid
classDiagram
    class "ApiKey" {
        <<interface>>
    }
    
    class "ApiKeyV1" {
        +api_key_id: string
        +full_key: string
    }
    
    class "ApiKeyV2" {
        +api_key_id: string
        +org_id: string
        +full_key: string
    }
    
    ApiKey <|.. ApiKeyV1
    ApiKey <|.. ApiKeyV2
```

Sources:
- [python/whylogs/api/whylabs/session/session_types.py:125-175]()

## Session Upload Operations

Sessions provide two main upload operations:

### 1. Upload Reference Profiles

Reference profiles serve as baseline profiles that can be used for comparison and drift detection. They are uploaded with a specific name (alias).

```python
profile_results = why.log(df, name="baseline")
```

### 2. Upload Batch Profiles

Batch profiles represent regular data profiles that are aligned with a specific timestamp. They are typically used for ongoing monitoring.

```python
profile_results = why.log(df)
```

Both operations can be performed automatically when using `upload_on_log=True` or explicitly using the WhyLabsWriter:

```python
profile_results = why.log(df)
profile_results.writer("whylabs").write()
```

Sources:
- [python/whylogs/api/whylabs/session/session.py:65-70]()
- [python/whylogs/api/whylabs/session/session.py:165-195]()
- [python/whylogs/api/whylabs/session/session.py:197-239]()
- [python/whylogs/api/whylabs/session/session.py:254-341]()
- [python/examples/integrations/writers/Writing_to_WhyLabs.ipynb:447-451]()
- [python/examples/integrations/writers/Writing_Reference_Profiles_to_WhyLabs.ipynb:567-572]()

## Anonymous Sessions (Guest Session)

Anonymous sessions allow users to upload profiles to WhyLabs without requiring an account. This is useful for quick demonstrations and trials.

```mermaid
sequenceDiagram
    participant App as Application
    participant GS as GuestSession
    participant API as WhyLabs Session API
    participant WL as WhyLabs

    App->>GS: init(allow_anonymous=True)
    GS->>API: create_session()
    API->>WL: Create Anonymous Session
    WL-->>API: Session ID
    API-->>GS: Session ID
    GS->>GS: Store Session ID

    App->>GS: log(data)
    GS->>API: create_dataset_profile_upload()
    API->>WL: Get Upload URL
    WL-->>API: Upload URL + Observatory URL
    API-->>GS: Upload URL + Observatory URL
    GS->>WL: Upload Profile Data
    GS-->>App: Return Viewing URL
```

Key aspects of anonymous sessions:

1. A session ID is created and stored for tracking uploads
2. No authentication is required
3. Profiles can be viewed using a special URL with a session token
4. Limited functionality compared to authenticated sessions

Sources:
- [python/whylogs/api/whylabs/session/session.py:73-239]()
- [python/examples/integrations/Guest Session.ipynb:17-107]()

## Authenticated Sessions (API Key Session)

Authenticated sessions connect to a specific WhyLabs organization and project using an API key.

```mermaid
sequenceDiagram
    participant App as Application
    participant AS as ApiKeySession
    participant API as WhyLabs Log API
    participant WL as WhyLabs

    App->>AS: init(whylabs_api_key="key")
    AS->>AS: Parse API Key
    AS->>AS: Store Org ID and Dataset ID

    App->>AS: log(data)
    AS->>API: upload_batch_profile()
    API->>WL: Get Upload URL
    WL-->>API: Upload URL
    API-->>AS: Upload URL
    AS->>WL: Upload Profile Data
    AS-->>App: Return Success
```

Authenticated sessions provide full functionality, including:

1. Uploading to specific projects/datasets
2. Managing reference profiles
3. Accessing additional WhyLabs features
4. Integration with WhyLabs monitoring and alerting

Sources:
- [python/whylogs/api/whylabs/session/session.py:254-341]()
- [python/examples/integrations/writers/Writing_to_WhyLabs.ipynb:108-133]()
- [python/examples/integrations/Guest Session.ipynb:175-207]()

## Local Sessions

Local sessions don't connect to WhyLabs at all. They're useful for local development, testing, and scenarios where you want to profile data without uploading it.

Local sessions:

1. Return `NotSupported` for upload operations
2. Require explicit action to write profiles (e.g., to local files)
3. Can be forced using `force_local=True`

Sources:
- [python/whylogs/api/whylabs/session/session.py:242-251]()

## Interactive Environment Support

When running in interactive environments (notebooks, consoles), session management provides additional features:

1. Interactive prompts for configuration values
2. Rich output with clickable links to WhyLabs
3. Visual success/failure indicators

```mermaid
flowchart TD
    A["why.init()"] --> B{Is interactive?}
    B -- "Yes" --> C["Display session options"]
    B -- "No" --> D["Use non-interactive defaults"]
    
    C --> E["Prompt for session type"]
    E --> F["Prompt for credentials if needed"]
    F --> G["Display confirmation message"]
    
    D --> H["Silent initialization"]
    
    G --> I["Return session"]
    H --> I
```

Sources:
- [python/whylogs/api/whylabs/session/prompts.py:13-93]()
- [python/whylogs/api/whylabs/session/notebook_logger.py:12-111]()
- [python/whylogs/api/whylabs/session/session_types.py:20-115]()

## Common Use Cases

### 1. Authenticated WhyLabs Upload

```python
import whylogs as why
import pandas as pd

# Initialize with API key
why.init(
    whylabs_api_key="your_api_key",
    default_dataset_id="model-123",
    upload_on_log=True
)

# Load and profile data
df = pd.read_csv("data.csv")
profile = why.log(df)  # Automatically uploads to WhyLabs
```

### 2. Anonymous WhyLabs Upload

```python
import whylogs as why
import pandas as pd

# Initialize anonymous session
why.init(allow_anonymous=True, allow_local=False)

# Load and profile data
df = pd.read_csv("data.csv")
profile = why.log(df)  # Returns URL for viewing

# Or upload reference profile
profile = why.log(df, name="baseline")
```

### 3. Local Profiling Only

```python
import whylogs as why
import pandas as pd

# Initialize local session
why.init(force_local=True)

# Load and profile data
df = pd.read_csv("data.csv")
profile = why.log(df)

# Write profile to local file
profile.writer("local").write()
```

Sources:
- [python/examples/integrations/writers/Writing_to_WhyLabs.ipynb:127-451]()
- [python/examples/integrations/writers/Writing_Reference_Profiles_to_WhyLabs.ipynb:149-241]()
- [python/examples/integrations/Guest Session.ipynb:42-124]()
- [python/examples/basic/Getting_Started_with_UDFs.ipynb:134-139]()

## Session Management Internal Architecture

The complete architecture of the Session Management system includes multiple components that work together to provide a seamless experience.

```mermaid
classDiagram
    class "why.init()" {
        <<function>>
        Creates or returns a session
    }
    
    class "SessionManager" {
        -_instance: SessionManager
        -session: Session
        +init(): SessionManager
        +reset()
        +get_instance(): SessionManager
    }
    
    class "Session" {
        <<abstract>>
        +get_type()
        +get_config()
        +upload_reference_profiles()
        +upload_batch_profile()
    }
    
    class "SessionConfig" {
        +get_session_type()
        +get_api_key()
        +get_org_id()
        +notify_session_type()
    }
    
    class "ConfigFile" {
        <<utility>>
        +create_parser()
        +get_variable_from_config_file()
        +set_variable_to_config_file()
    }
    
    class "WhylabsClientCache" {
        +instance(): WhylabsClientCache
        +get_client(): Client
    }
    
    class "InteractiveLogger" {
        +message()
        +success()
        +warning()
        +inspect()
    }
    
    class "ResultSet" {
        +writer(): Writer
        +profile(): DatasetProfileView
    }
    
    class "WhyLabsWriter" {
        +write()
        +option()
    }
    
    why.init() --> SessionManager: uses
    SessionManager --> Session: manages
    Session --> SessionConfig: uses
    SessionConfig --> ConfigFile: uses
    Session --> WhylabsClientCache: uses
    Session --> ResultSet: processes
    ResultSet --> WhyLabsWriter: creates
    SessionConfig --> InteractiveLogger: displays messages
```

Sources:
- [python/whylogs/api/whylabs/session/session.py:52-341]()
- [python/whylogs/api/whylabs/session/session_manager.py:17-156]()
- [python/whylogs/api/whylabs/session/config.py:77-428]()
- [python/whylogs/api/whylabs/session/session_types.py:20-175]()

---

# Page: WhyLabs Writers

# WhyLabs Writers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/poetry.lock](python/poetry.lock)
- [python/tests/api/writer/test_whylabs.py](python/tests/api/writer/test_whylabs.py)
- [python/tests/api/writer/test_whylabs_integration.py](python/tests/api/writer/test_whylabs_integration.py)
- [python/whylogs/api/writer/whylabs.py](python/whylogs/api/writer/whylabs.py)
- [python/whylogs/api/writer/whylabs_client.py](python/whylogs/api/writer/whylabs_client.py)

</details>



## Purpose and Scope

This document describes the WhyLabs Writers system in whylogs, which provides functionality for uploading whylogs profiles and related metadata to the WhyLabs platform. It covers the writer components, authentication, configuration, and key capabilities including transaction support, reference profiles, feature weights, and custom performance metrics.

For information about the broader WhyLabs integration concepts, see [WhyLabs Integration](#4). For details on Session Management specifically, see [Session Management](#4.1).

## Overview

WhyLabs Writers consist of a set of specialized writer classes that handle various types of uploads to the WhyLabs platform. The primary entry point is the `WhyLabsWriter` class, which provides a high-level interface for uploading profiles, feature weights, and other artifacts.

```mermaid
classDiagram
    class WhyLabsWriterBase {
        <<abstract>>
        +write(file, dest)
        #_do_upload()
    }
    
    class _Writable {
        <<interface>>
    }
    
    class WhyLabsWriter {
        +write(file, dest)
        +tag_output_columns(columns)
        +tag_input_columns(columns)
        +tag_custom_performance_column(column, label, default_metric)
        +start_transaction()
        +commit_transaction()
        +abort_transaction()
        +write_feature_weights(file)
        +get_feature_weights()
    }
    
    class WhyLabsBatchWriter {
        +write(file, dest)
    }
    
    class WhyLabsReferenceWriter {
        +write(file, dest)
    }
    
    class WhyLabsTransactionWriter {
        +write(file, dest)
    }
    
    class WhyLabsEstimationResultWriter {
        +write(file, dest)
    }
    
    class WhyLabsClient {
        +get_upload_url_batch()
        +get_transaction_id()
        +commit_transaction()
        +abort_transaction()
        +transaction_status()
        +write_feature_weights()
        +get_feature_weights()
        +tag_output_columns()
        +tag_input_columns()
        +tag_custom_performance_column()
    }
    
    _Writable <-- WhyLabsWriterBase : writes
    WhyLabsWriterBase <|-- WhyLabsWriter
    WhyLabsWriter --> WhyLabsBatchWriter : delegates to
    WhyLabsWriter --> WhyLabsReferenceWriter : delegates to
    WhyLabsWriter --> WhyLabsTransactionWriter : delegates to
    WhyLabsWriter --> WhyLabsEstimationResultWriter : delegates to
    WhyLabsWriter --> WhyLabsClient : uses
```

Sources: [python/whylogs/api/writer/whylabs.py:25-253]()

## Authentication and Configuration

WhyLabs Writers obtain authentication credentials and configuration settings from several sources, with the following precedence:

1. Explicit parameters provided to the constructor
2. Session configuration from `why.init()`
3. Environment variables

The required credentials typically include:
- Organization ID (`WHYLABS_ORG_ID`)
- API Key (`WHYLABS_API_KEY`)
- Dataset ID (`WHYLABS_DEFAULT_DATASET_ID`)

```mermaid
flowchart TD
    A["Constructor Parameters"] -->|"Highest Priority"| D[Final Configuration]
    B["why.init() Session"] --> D
    C["Environment Variables"] -->|"Lowest Priority"| D
    
    D --> E["WhyLabsWriter Instance"]
    
    subgraph "Environment Variables"
        ENV1["WHYLABS_ORG_ID"]
        ENV2["WHYLABS_API_KEY"]
        ENV3["WHYLABS_DEFAULT_DATASET_ID"]
    end
    
    subgraph "Session Configuration"
        S1["Session.config.get_org_id()"]
        S2["Session.config.get_api_key()"]
        S3["Session.config.get_default_dataset_id()"]
    end
```

Sources: [python/whylogs/api/writer/whylabs.py:68-80]() [python/whylogs/api/writer/whylabs_client.py:177-242]()

## Basic Usage

The basic workflow for uploading a profile to WhyLabs involves:

```python
import whylogs as why

# Initialize whylogs and WhyLabs credentials
why.init()

# Log data to create a profile
profile = why.log(pandas=df)

# Write the profile to WhyLabs
profile.writer("whylabs").write()
```

Or equivalently:

```python
from whylogs.api.writer import Writers

# Create a WhyLabsWriter instance
writer = Writers.get("whylabs")

# Write the profile to WhyLabs
writer.write(profile.view())
```

### Write Process Flow

The `write` method is the primary method for uploading data to WhyLabs. It handles different types of writable objects including profiles, segmented profiles, feature weights, and estimation results.

```mermaid
flowchart TD
    A["writer.write(file)"] --> B{"Type of file?"}
    
    B -->|"FeatureWeights"| C["Write Feature Weights"]
    B -->|"EstimationResult"| D["Write Estimation Result"]
    B -->|"Profile"| E{"Transaction?"}
    
    E -->|"Yes"| F["Use WhyLabsTransactionWriter"]
    E -->|"No"| G{"Reference Profile?"}
    
    G -->|"Yes"| H["Use WhyLabsReferenceWriter"]
    G -->|"No"| I["Use WhyLabsBatchWriter"]
    
    C --> J["Return status"]
    D --> J
    F --> J
    H --> J
    I --> J
```

Sources: [python/whylogs/api/writer/whylabs.py:226-252]()

## Transaction Support

Transactions allow for batch uploads of multiple profiles that should be committed together. This is useful for scenarios where multiple profiles need to be uploaded as a coherent unit, such as when uploading profiles for different segments of a dataset.

### Transaction Workflow

```mermaid
sequenceDiagram
    participant App as Application
    participant Writer as WhyLabsWriter
    participant Client as WhyLabsClient
    participant WhyLabs as WhyLabs Platform
    
    App->>Writer: start_transaction()
    Writer->>Client: get_transaction_id()
    Client->>WhyLabs: Start transaction request
    WhyLabs-->>Client: Transaction ID
    Client-->>Writer: Return transaction ID
    Writer-->>App: Return transaction ID
    
    Note over App,Writer: Upload multiple profiles
    
    App->>Writer: write(profile1)
    Writer->>Client: get_upload_url_transaction()
    Client->>WhyLabs: Get upload URL
    WhyLabs-->>Client: Upload URL
    Writer->>WhyLabs: Upload profile data
    
    App->>Writer: write(profile2)
    Writer->>Client: get_upload_url_transaction()
    Client->>WhyLabs: Get upload URL
    WhyLabs-->>Client: Upload URL
    Writer->>WhyLabs: Upload profile data
    
    App->>Writer: commit_transaction()
    Writer->>Client: commit_transaction()
    Client->>WhyLabs: Commit transaction
    WhyLabs-->>Client: Confirmation
    Client-->>Writer: Return status
    Writer-->>App: Return status
```

### Using Transactions

There are two ways to use transactions:

1. **Manual Transaction Management**:
   ```python
   writer = WhyLabsWriter()
   transaction_id = writer.start_transaction()
   writer.write(profile1)
   writer.write(profile2)
   writer.commit_transaction()
   ```

2. **Context Manager (Recommended)**:
   ```python
   with WhyLabsTransaction(writer) as transaction_id:
       writer.write(profile1)
       writer.write(profile2)
   # Transaction is automatically committed when exiting the context
   ```

Transactions can also be aborted, which prevents the profiles from being processed:

```python
writer.start_transaction()
writer.write(profile1)
writer.abort_transaction()
writer.commit_transaction()  # This will raise TransactionAbortedException
```

Sources: [python/whylogs/api/writer/whylabs.py:172-214]() [python/whylogs/api/writer/whylabs.py:255-265]() [python/whylogs/api/writer/whylabs_client.py:696-776]()

## Reference Profiles

Reference profiles serve as baselines for comparison in the WhyLabs platform. The WhyLabsWriter allows you to mark a profile as a reference profile by providing a reference profile name:

```python
writer = WhyLabsWriter().option(reference_profile_name="production_baseline")
writer.write(profile)
```

Reference profiles cannot be uploaded as part of a transaction. If you attempt to send a reference profile in a transaction, the write operation will fail with an error message.

```mermaid
flowchart TD
    A["writer.write(profile)"] --> B{"Reference profile?"}
    
    B -->|"Yes"| C{"Transaction?"}
    B -->|"No"| D{"Transaction?"}
    
    C -->|"Yes"| E["Return error: Cannot send reference profiles in a transaction"]
    C -->|"No"| F["Use WhyLabsReferenceWriter"]
    
    D -->|"Yes"| G["Use WhyLabsTransactionWriter"]
    D -->|"No"| H["Use WhyLabsBatchWriter"]
    
    F --> I["Upload to WhyLabs"]
    G --> I
    H --> I
```

Sources: [python/whylogs/api/writer/whylabs.py:240-251]() [python/whylogs/api/writer/whylabs_client.py:1026-1134]()

## Feature Weights and Performance Metrics

### Feature Weights

Feature weights represent the importance of different features in a model. The WhyLabsWriter provides methods to upload and retrieve feature weights:

```python
# Create feature weights
weights = FeatureWeights({"feature1": 0.8, "feature2": 0.2})

# Upload feature weights
writer = WhyLabsWriter()
writer.write_feature_weights(weights)

# Retrieve feature weights
retrieved_weights = writer.get_feature_weights()
```

### Custom Performance Metrics

The writer can also tag columns as custom performance metrics, which will be displayed in the WhyLabs platform's Performance tab:

```python
writer = WhyLabsWriter()
writer.tag_custom_performance_column(
    column="accuracy",
    label="Model Accuracy",
    default_metric="mean"
)
```

This designates a column as a custom performance metric and specifies how it should be displayed in the WhyLabs UI.

Sources: [python/whylogs/api/writer/whylabs.py:142-170]() [python/whylogs/api/writer/whylabs_client.py:442-492]() [python/whylogs/api/writer/whylabs_client.py:494-527]()

## Specialized Writer Types

The WhyLabsWriter delegates to specialized writer classes based on the type of upload:

| Writer Type | Purpose |
|-------------|---------|
| `WhyLabsBatchWriter` | Standard profile uploads |
| `WhyLabsReferenceWriter` | Reference profile uploads |
| `WhyLabsTransactionWriter` | Transaction-based uploads |
| `WhyLabsEstimationResultWriter` | Uploads for estimation results |

This delegation pattern allows for specialized handling of different upload types while providing a consistent interface through the main `WhyLabsWriter` class.

```mermaid
flowchart LR
    A["WhyLabsWriter.write()"] --> B{"Upload Type"}
    
    B -->|"Standard Profile"| C["WhyLabsBatchWriter"]
    B -->|"Reference Profile"| D["WhyLabsReferenceWriter"]
    B -->|"Transaction Profile"| E["WhyLabsTransactionWriter"]
    B -->|"Estimation Result"| F["WhyLabsEstimationResultWriter"]
    
    C --> G["WhyLabsClient"]
    D --> G
    E --> G
    F --> G
    
    G --> H["WhyLabs API"]
```

Sources: [python/whylogs/api/writer/whylabs.py:215-252]()

## WhyLabsClient

The `WhyLabsClient` class handles the low-level communication with the WhyLabs API. It manages:

1. Authentication and key refreshing
2. Retries with backoff for failed requests
3. URL generation for S3 uploads
4. API endpoint management
5. Transaction management
6. Feature weights and column tagging

The client uses the backoff library to implement retries with exponential backoff for API calls that fail with certain error codes. This provides resilience against transient issues like rate limiting (429), server errors (5xx), or network timeouts.

```mermaid
sequenceDiagram
    participant A as Application
    participant W as WhyLabsWriter
    participant C as WhyLabsClient
    participant S as S3/Storage
    participant API as WhyLabs API
    
    A->>W: write(profile)
    W->>C: get_upload_url_batch()
    C->>API: Request upload URL
    API-->>C: Return upload URL
    C-->>W: Return profile ID and URL
    W->>C: do_upload(profile, URL)
    C->>S: PUT profile data
    S-->>C: Confirm upload
    C-->>W: Return status
    W-->>A: Return status
```

Sources: [python/whylogs/api/writer/whylabs_client.py:134-1142]()

## Error Handling and Retries

The WhyLabs writers implement robust error handling, including:

1. **Automatic retries** for transient issues using exponential backoff
2. **Custom exceptions** like `TransactionAbortedException`
3. **Detailed logging** for debugging connection issues
4. **Input validation** to prevent common errors

The retries specifically target errors with status codes 408, 429, 502, 503, and 504, which commonly indicate temporary issues that may resolve with a retry.

Sources: [python/whylogs/api/writer/whylabs_client.py:98-105]() [python/whylogs/api/writer/whylabs_client.py:973-986]()

## Best Practices

1. **Use context managers for transactions**:
   ```python
   with WhyLabsTransaction(writer) as transaction_id:
       # Upload multiple profiles
   ```

2. **Configure credentials via environment variables or why.init()**:
   ```python
   why.init(
       whylabs_api_key="your-api-key",
       default_dataset_id="your-dataset-id"
   )
   ```

3. **Use options for specialized uploads**:
   ```python
   writer = WhyLabsWriter().option(reference_profile_name="baseline")
   ```

4. **Handle write status properly**:
   ```python
   success, result = writer.write(profile)
   if not success:
       logger.error(f"Failed to upload profile: {result}")
   ```

5. **Tag columns appropriately for better visualization**:
   ```python
   writer.tag_input_columns(["feature1", "feature2"])
   writer.tag_output_columns(["prediction"])
   ```

Sources: [python/whylogs/api/writer/whylabs.py:25-68]() [python/whylogs/api/writer/whylabs_client.py:134-145]()

---

# Page: Transactions and Reference Profiles

# Transactions and Reference Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/examples/basic/Getting_Started_with_UDFs.ipynb](python/examples/basic/Getting_Started_with_UDFs.ipynb)
- [python/examples/integrations/Guest Session.ipynb](python/examples/integrations/Guest Session.ipynb)
- [python/examples/integrations/writers/Getting_Started_with_WhyLabsV1.ipynb](python/examples/integrations/writers/Getting_Started_with_WhyLabsV1.ipynb)
- [python/examples/integrations/writers/Writing_Feature_Weights_to_WhyLabs.ipynb](python/examples/integrations/writers/Writing_Feature_Weights_to_WhyLabs.ipynb)
- [python/examples/integrations/writers/Writing_Reference_Profiles_to_WhyLabs.ipynb](python/examples/integrations/writers/Writing_Reference_Profiles_to_WhyLabs.ipynb)
- [python/examples/integrations/writers/Writing_to_WhyLabs.ipynb](python/examples/integrations/writers/Writing_to_WhyLabs.ipynb)
- [python/examples/integrations/writers/images/reference_profile.png](python/examples/integrations/writers/images/reference_profile.png)
- [python/poetry.lock](python/poetry.lock)
- [python/tests/api/writer/test_whylabs.py](python/tests/api/writer/test_whylabs.py)
- [python/tests/api/writer/test_whylabs_integration.py](python/tests/api/writer/test_whylabs_integration.py)
- [python/whylogs/api/whylabs/session/config.py](python/whylogs/api/whylabs/session/config.py)
- [python/whylogs/api/whylabs/session/notebook_logger.py](python/whylogs/api/whylabs/session/notebook_logger.py)
- [python/whylogs/api/whylabs/session/prompts.py](python/whylogs/api/whylabs/session/prompts.py)
- [python/whylogs/api/whylabs/session/session.py](python/whylogs/api/whylabs/session/session.py)
- [python/whylogs/api/whylabs/session/session_manager.py](python/whylogs/api/whylabs/session/session_manager.py)
- [python/whylogs/api/whylabs/session/session_types.py](python/whylogs/api/whylabs/session/session_types.py)
- [python/whylogs/api/writer/whylabs.py](python/whylogs/api/writer/whylabs.py)
- [python/whylogs/api/writer/whylabs_client.py](python/whylogs/api/writer/whylabs_client.py)

</details>



This document explains two advanced WhyLabs features available in whylogs: Transactions and Reference Profiles. These features provide enhanced capabilities for uploading and managing profiles in the WhyLabs platform. For basic WhyLabs integration, see [WhyLabs Integration](#4), [Session Management](#4.1), and [WhyLabs Writers](#4.2).

## Overview

WhyLabs integration in whylogs supports two advanced features for profile management:

1. **Transactions**: A mechanism that allows you to upload multiple profiles as a single atomic operation, ensuring all profiles are either uploaded together or none at all.

2. **Reference Profiles**: Special profiles stored in WhyLabs with specific names that serve as baselines for comparison with other profiles.

These features enable more sophisticated data monitoring workflows and help maintain data quality in production systems.

Sources: [python/whylogs/api/writer/whylabs.py:172-214](), [python/examples/integrations/writers/Writing_Reference_Profiles_to_WhyLabs.ipynb]()

## Transactions

Transactions provide a way to upload multiple profiles as a single atomic operation to WhyLabs. This ensures that either all profiles are uploaded successfully or none at all, maintaining data consistency.

### How Transactions Work

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Writer as "WhyLabsWriter"
    participant Client as "WhyLabsClient"
    participant API as "WhyLabs API"
    
    App->>Writer: start_transaction()
    Writer->>Client: get_transaction_id()
    Client->>API: Create transaction
    API-->>Client: Return transaction ID
    Client-->>Writer: Return transaction ID
    Writer-->>App: Return transaction ID
    
    loop For each profile
        App->>Writer: write(profile)
        Writer->>Client: Upload profile to transaction
        Client->>API: Add profile to transaction
    end
    
    App->>Writer: commit_transaction()
    Writer->>Client: commit_transaction(id)
    Client->>API: Commit transaction
    API-->>Client: Confirm transaction commit
    Client-->>Writer: Return result
    Writer-->>App: Return success
```

The transaction process involves these key steps:

1. **Start a transaction**: Call `start_transaction()` on the WhyLabsWriter to get a transaction ID
2. **Add profiles**: Call `write()` on the WhyLabsWriter while a transaction is active to add profiles to the transaction
3. **Commit the transaction**: Call `commit_transaction()` to finalize and upload all profiles added to the transaction

If the transaction needs to be cancelled, call `abort_transaction()` to prevent the profiles from being ingested.

Sources: [python/whylogs/api/writer/whylabs.py:172-214](), [python/tests/api/writer/test_whylabs_integration.py:607-653]()

### Transaction API

The WhyLabsWriter provides these methods for working with transactions:

- **`start_transaction(transaction_id: Optional[str] = None) -> str`**: Initiates a transaction. If no ID is provided, one will be generated.
- **`commit_transaction() -> None`**: Finalizes the transaction, uploading all profiles added since starting the transaction.
- **`abort_transaction() -> None`**: Cancels the transaction, preventing the profiles from being ingested.

There's also a context manager `WhyLabsTransaction` that makes working with transactions more convenient:

```python
with WhyLabsTransaction(writer) as transaction_id:
    writer.write(profile1)
    writer.write(profile2)
    # Transaction is automatically committed when exiting the context
```

Sources: [python/whylogs/api/writer/whylabs.py:172-214](), [python/whylogs/api/writer/whylabs.py:255-265]()

### Limitations

Transactions have some limitations to be aware of:

- Reference profiles cannot be used within transactions
- Zipped profiles are not supported in transactions

When attempting to upload a reference profile in a transaction, the operation will fail with an error message.

Sources: [python/whylogs/api/writer/whylabs.py:240-245]()

## Reference Profiles

Reference profiles serve as baselines for comparison with other profiles. They are stored in WhyLabs with specific names that can be used to retrieve them later.

### How Reference Profiles Work

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Writer as "WhyLabsWriter"
    participant RefWriter as "WhyLabsReferenceWriter"
    participant Client as "WhyLabsClient"
    participant WhyLabs as "WhyLabs Platform"
    
    App->>Writer: option(reference_profile_name="baseline")
    App->>Writer: write(profile)
    Writer->>RefWriter: Create reference writer
    RefWriter->>Client: Get upload URL for reference
    Client->>WhyLabs: Request reference upload URL
    WhyLabs-->>Client: Return reference upload URL
    Client-->>RefWriter: Return upload URL
    RefWriter->>WhyLabs: Upload profile as reference
    WhyLabs-->>RefWriter: Confirm upload
    RefWriter-->>Writer: Return reference ID
    Writer-->>App: Return reference ID
```

The reference profile process involves:

1. **Setting a reference name**: Call `.option(reference_profile_name="name")` on the WhyLabsWriter
2. **Upload the profile**: Call `write()` on the WhyLabsWriter to upload the profile as a reference
3. **Use in WhyLabs**: The profile is stored as a reference and can be used for comparisons in the WhyLabs platform

Sources: [python/whylogs/api/writer/whylabs.py:247-251](), [python/examples/integrations/writers/Writing_Reference_Profiles_to_WhyLabs.ipynb]()

### Reference Profile API

To create and upload a reference profile:

```python
import whylogs as why

# Log data into a profile
profile = why.log(data).profile()

# Create a WhyLabsWriter and set a reference profile name
writer = profile.writer("whylabs").option(reference_profile_name="baseline")

# Write the profile as a reference
success, ref_id = writer.write()
```

Reference profiles are used in WhyLabs for:
- Setting baselines for data drift detection
- Comparing current data profiles against known-good data
- Establishing expectations for data quality

Sources: [python/examples/integrations/writers/Writing_Reference_Profiles_to_WhyLabs.ipynb](), [python/tests/api/writer/test_whylabs_integration.py:467-505]()

## WhyLabs Client Architecture

The WhyLabs client architecture is a key component for both transactions and reference profiles. Here's how the different components interact:

```mermaid
classDiagram
    class WhyLabsWriter {
        _whylabs_client
        write(file)
        start_transaction()
        commit_transaction()
        abort_transaction()
        option(reference_profile_name)
    }
    
    class WhyLabsClient {
        _transaction_id
        _reference_profile_name
        get_transaction_id()
        commit_transaction()
        abort_transaction()
    }
    
    class WhyLabsTransactionWriter {
        write(file, transaction_id)
    }
    
    class WhyLabsReferenceWriter {
        write(file, reference_profile_name)
    }
    
    class WhyLabsBatchWriter {
        write(file)
    }

    WhyLabsWriter o-- WhyLabsClient : uses
    WhyLabsWriter --> WhyLabsTransactionWriter : creates for transaction
    WhyLabsWriter --> WhyLabsReferenceWriter : creates for reference
    WhyLabsWriter --> WhyLabsBatchWriter : creates for batch
    WhyLabsTransactionWriter --|> WhyLabsWriter : extends
    WhyLabsReferenceWriter --|> WhyLabsWriter : extends
    WhyLabsBatchWriter --|> WhyLabsWriter : extends
```

The WhyLabsWriter selects the appropriate writer implementation based on the context:
- If a transaction is active, it uses WhyLabsTransactionWriter
- If a reference profile name is set, it uses WhyLabsReferenceWriter
- Otherwise, it uses WhyLabsBatchWriter for regular profile uploads

Sources: [python/whylogs/api/writer/whylabs.py:215-252](), [python/whylogs/api/writer/whylabs_client.py:171-366]()

## Usage Examples

### Using Transactions

```python
import whylogs as why
from whylogs.api.writer.whylabs import WhyLabsTransaction

# Initialize whylogs
why.init()

# Create some profiles
profile1 = why.log(data1).profile()
profile2 = why.log(data2).profile()

# Get a WhyLabsWriter
writer = profile1.writer("whylabs")

# Method 1: Using the transaction methods directly
transaction_id = writer.start_transaction()
writer.write(profile1)
writer.write(profile2)
writer.commit_transaction()

# Method 2: Using the context manager
with WhyLabsTransaction(writer) as transaction_id:
    writer.write(profile1)
    writer.write(profile2)
    # Transaction is automatically committed when exiting the context
```

### Using Reference Profiles

```python
import whylogs as why

# Initialize whylogs
why.init()

# Log data into a profile
profile = why.log(data).profile()

# Create a WhyLabsWriter and set a reference profile name
writer = profile.writer("whylabs").option(reference_profile_name="baseline")

# Write the profile as a reference
success, ref_id = writer.write()
```

Sources: [python/examples/integrations/writers/Writing_Reference_Profiles_to_WhyLabs.ipynb](), [python/tests/api/writer/test_whylabs_integration.py:607-650]()

## Internal Architecture Details

### WhyLabs Writer Decision Flow

When writing a profile to WhyLabs, the `WhyLabsWriter.write()` method follows this decision process to determine how to handle the profile:

```mermaid
flowchart TD
    A["write(file)"] --> B{"Is transaction active?"}
    B -->|"Yes"| C{"Is reference_profile_name set?"}
    C -->|"Yes"| D["Return error: Cannot send reference profiles in a transaction"]
    C -->|"No"| E["Use WhyLabsTransactionWriter"]
    
    B -->|"No"| F{"Is reference_profile_name set?"}
    F -->|"Yes"| G["Use WhyLabsReferenceWriter"]
    F -->|"No"| H["Use WhyLabsBatchWriter"]
    
    E --> I["Upload profiles to transaction"]
    G --> J["Upload profile as reference"]
    H --> K["Upload profile as batch"]
```

The writer prioritization logic in the `write()` method ensures that profiles are handled correctly based on the current context and options.

Sources: [python/whylogs/api/writer/whylabs.py:226-252]()

### Transaction Implementation Details

The transaction functionality is implemented through a sequence of API calls to the WhyLabs platform:

1. `get_transaction_id()`: Creates a new transaction in WhyLabs and returns the transaction ID
2. `_transaction_id`: Stored in the WhyLabsClient to track the active transaction
3. `commit_transaction(id)`: Finalizes the transaction, making all profiles visible in WhyLabs
4. `abort_transaction(id)`: Cancels the transaction, preventing profiles from being ingested

The `WhyLabsTransaction` context manager wraps this process to provide a more convenient interface.

Sources: [python/whylogs/api/writer/whylabs.py:172-214](), [python/whylogs/api/writer/whylabs_client.py:171-366]()

## Key Considerations

1. **Session Management**: Transactions and reference profiles work within the context of a WhyLabs session. Make sure to initialize the session properly with `why.init()` before using these features.

2. **Idempotency**: Transaction IDs can be reused if needed, but care should be taken to ensure that the transaction is in the expected state.

3. **Error Handling**: Transaction operations can fail due to network issues or other problems. Implement appropriate error handling to manage these cases.

4. **Naming References**: Choose meaningful names for reference profiles to make them easy to identify and use later in the WhyLabs platform.

5. **Limitations**: Remember that reference profiles cannot be used within transactions, and some advanced features may have other limitations.

Sources: [python/whylogs/api/whylabs/session/session_manager.py:57-155](), [python/whylogs/api/writer/whylabs.py:172-214]()

## Summary

Transactions and reference profiles are powerful features of the WhyLabs integration in whylogs that enable advanced profile management:

- **Transactions** allow uploading multiple profiles as a single atomic operation, ensuring data consistency.
- **Reference Profiles** provide a way to establish baselines for comparison with other profiles.

Used together with the other WhyLabs integration features, these capabilities enable sophisticated data monitoring workflows and help maintain data quality in production systems.

Sources: [python/whylogs/api/writer/whylabs.py](), [python/examples/integrations/writers/Writing_Reference_Profiles_to_WhyLabs.ipynb]()

---

# Page: Visualization and Analysis

# Visualization and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/tests/conftest.py](python/tests/conftest.py)
- [python/tests/core/constraints/__init__.py](python/tests/core/constraints/__init__.py)
- [python/tests/viz/test_profile_visualizer.py](python/tests/viz/test_profile_visualizer.py)
- [python/tests/viz/utils/__init__.py](python/tests/viz/utils/__init__.py)
- [python/tests/viz/utils/test_descriptive_stats.py](python/tests/viz/utils/test_descriptive_stats.py)
- [python/tests/viz/utils/test_profile_viz_calculations.py](python/tests/viz/utils/test_profile_viz_calculations.py)
- [python/tests/viz/utils/test_quantile_stats.py](python/tests/viz/utils/test_quantile_stats.py)
- [python/whylogs/viz/utils/__init__.py](python/whylogs/viz/utils/__init__.py)
- [python/whylogs/viz/utils/descriptive_stats.py](python/whylogs/viz/utils/descriptive_stats.py)
- [python/whylogs/viz/utils/profile_viz_calculations.py](python/whylogs/viz/utils/profile_viz_calculations.py)
- [python/whylogs/viz/utils/quantile_stats.py](python/whylogs/viz/utils/quantile_stats.py)

</details>



This document describes the visualization and analysis capabilities of whylogs, which allow users to explore, understand, and extract insights from generated dataset profiles. It covers both single-profile visualization and comparative analysis between profiles, with a focus on drift detection and feature-level statistical analysis.

For information about integrating whylogs with external visualization tools, see [Integrations](#6).

## Overview

The whylogs visualization system enables users to generate interactive HTML visualizations from `DatasetProfileView` objects. These visualizations help data scientists and ML engineers understand their data distributions, detect drift between datasets, and identify potential issues.

```mermaid
flowchart TD
    A["DatasetProfileView"] --> B["NotebookProfileVisualizer"]
    B --> C["HTML Visualizations"]
    
    subgraph "Core Components"
        A
    end
    
    subgraph "Visualization System"
        B
        D["Visualization Calculations"]
        E["Statistical Utilities"]
        B --> D
        D --> E
    end
    
    subgraph "Output Types"
        C
        F["Feature Statistics"]
        G["Distribution Charts"]
        H["Histograms"]
        I["Drift Reports"]
        J["Constraints Reports"]
        
        C --> F
        C --> G
        C --> H
        C --> I
        C --> J
    end
```

Sources: [python/whylogs/viz/utils/profile_viz_calculations.py](), [python/tests/viz/test_profile_visualizer.py]()

## Visualization Components

The whylogs visualization system consists of several core components that work together to transform profile data into meaningful visualizations:

```mermaid
classDiagram
    class NotebookProfileVisualizer {
        +set_profiles()
        +feature_statistics()
        +double_histogram()
        +distribution_chart()
        +difference_distribution_chart()
        +profile_summary()
        +summary_drift_report()
        +constraints_report()
        +write()
    }
    
    class DatasetProfileView {
        +get_columns()
    }
    
    class ColumnProfileView {
        +get_metric()
    }
    
    class FeatureStats {
        +total_count
        +missing
        +distinct
        +min
        +max
        +range
        +quantile_statistics
        +descriptive_statistics
    }
    
    class DescriptiveStatistics {
        +stddev
        +coefficient_of_variation
        +sum
        +variance
        +mean
    }
    
    class QuantileStats {
        +iqr
        +q1
        +q3
        +ninety_fifth_percentile
        +fifth_percentile
        +median
    }
    
    NotebookProfileVisualizer --> DatasetProfileView: uses
    DatasetProfileView --> ColumnProfileView: contains
    ColumnProfileView --> FeatureStats: generates
    FeatureStats --> DescriptiveStatistics: contains
    FeatureStats --> QuantileStats: contains
```

Sources: [python/whylogs/viz/utils/profile_viz_calculations.py:34-43](), [python/whylogs/viz/utils/descriptive_stats.py:9-18](), [python/whylogs/viz/utils/quantile_stats.py:17-25]()

### Key Statistics Types

whylogs calculates and visualizes several types of statistics:

| Statistic Type | Description | Contained In |
|----------------|-------------|--------------|
| Descriptive Statistics | Basic statistical measures including mean, variance, standard deviation | `DescriptiveStatistics` |
| Quantile Statistics | Percentile-based measures including median, quartiles, IQR | `QuantileStats` |
| Cardinality Metrics | Distinct value counts and ratios | Feature Statistics |
| Distribution Metrics | Min, max, range values from distributions | Feature Statistics |
| Count Metrics | Total counts, null/missing values | Feature Statistics |

Sources: [python/whylogs/viz/utils/descriptive_stats.py](), [python/whylogs/viz/utils/quantile_stats.py]()

## Using the NotebookProfileVisualizer

The primary interface for creating visualizations is the `NotebookProfileVisualizer` class. The typical workflow is:

```mermaid
sequenceDiagram
    participant User
    participant Profiles as "DatasetProfileView(s)"
    participant Visualizer as "NotebookProfileVisualizer"
    participant HTML as "HTML Visualization"
    
    User->>Profiles: Generate profile(s)
    User->>Visualizer: Create visualizer
    User->>Visualizer: set_profiles(target_profile_view, reference_profile_view)
    Note over Visualizer: Reference profile is optional
    
    alt Single Profile Visualization
        User->>Visualizer: profile_summary()
        User->>Visualizer: feature_statistics(feature_name)
        User->>Visualizer: distribution_chart(feature_name)
        User->>Visualizer: double_histogram(feature_name)
    else Two Profile Comparison
        User->>Visualizer: summary_drift_report()
        User->>Visualizer: difference_distribution_chart(feature_name)
    end
    
    User->>Visualizer: write(rendered_html, html_file_name)
    Visualizer->>HTML: Write HTML file
    User->>HTML: View in browser
```

Sources: [python/tests/viz/test_profile_visualizer.py:17-28](), [python/tests/viz/test_profile_visualizer.py:30-52]()

## Feature Statistics Visualization

The `feature_statistics()` method provides a detailed view of statistics for a specific feature:

```mermaid
flowchart TD
    A["feature_statistics(feature_name, profile)"] --> B["add_feature_statistics()"]
    B --> C["_get_count_metrics_from_column_view()"]
    B --> D["_get_cardinality_metrics_from_column_view()"]
    B --> E["get_distribution_metrics()"]
    B --> F["_calculate_quantile_statistics()"]
    B --> G["_calculate_descriptive_statistics()"]
    
    C --> H["Count Statistics"]
    D --> I["Cardinality Statistics"]
    E --> J["Min, Max, Range"]
    F --> K["Quantile Statistics"]
    G --> L["Descriptive Statistics"]
    
    H --> M["FeatureStats"]
    I --> M
    J --> M
    K --> M
    L --> M
    
    M --> N["HTML Visualization"]
```

The Feature Statistics visualization shows:
- Basic counts (total, missing values)
- Cardinality (distinct values percentage)
- Range information (min, max, range)
- Quantile statistics (median, quartiles, percentiles)
- Descriptive statistics (mean, standard deviation, variance)

Sources: [python/whylogs/viz/utils/profile_viz_calculations.py:57-87](), [python/tests/viz/test_profile_visualizer.py:17-28]()

## Histogram and Distribution Visualization

whylogs provides several methods for visualizing distributions:

1. **double_histogram()** - For numerical features, shows the distribution as a histogram
2. **distribution_chart()** - For categorical features, shows frequency of each value
3. **difference_distribution_chart()** - Shows the difference between two distributions

The histogram generation process:

```mermaid
flowchart TD
    A["double_histogram(feature_name)"] --> B["target_column_view.get_metric('distribution')"]
    A --> C["reference_column_view.get_metric('distribution')"]
    
    B --> D["histogram_from_view()"]
    C --> E["histogram_from_view()"]
    
    D --> F["_calculate_bins()"]
    E --> F
    
    F --> G["Generate histogram visualization"]
    
    H["distribution_chart(feature_name)"] --> I["column_view.get_metric('frequent_items')"]
    I --> J["frequent_items_from_view()"]
    J --> K["Generate distribution chart"]
```

Sources: [python/tests/viz/test_profile_visualizer.py:30-92](), [python/whylogs/viz/utils/profile_viz_calculations.py:214-238]()

## Profile Summary and Drift Analysis

### Profile Summary

The `profile_summary()` method generates an overview of the entire profile, showing statistics for all columns:

```mermaid
flowchart TD
    A["profile_summary()"] --> B["generate_profile_summary()"]
    B --> C["add_overall_statistics()"]
    C --> D["OverallStats (observations, missing)"]
    
    B --> E["For each column"]
    E --> F["add_feature_statistics()"]
    E --> G["histogram_from_view() or frequent_items_from_view()"]
    
    F --> H["ColumnSummary"]
    G --> H
    D --> I["DatasetSummary"]
    H --> I
    
    I --> J["JSON"]
    J --> K["HTML Visualization"]
```

Sources: [python/whylogs/viz/utils/profile_viz_calculations.py:109-150](), [python/tests/viz/test_profile_visualizer.py:95-105]()

### Drift Analysis

The `summary_drift_report()` method enables comparison between two profiles to detect data drift:

```mermaid
flowchart TD
    A["summary_drift_report()"] --> B["generate_summaries_with_drift_score()"]
    B --> C["add_overall_statistics()"]
    B --> D["calculate_drift_scores()"]
    
    C --> E["OverallStats"]
    D --> F["Drift Values"]
    
    B --> G["For each column"]
    G --> H["add_feature_statistics()"]
    G --> I["Calculate histograms/distributions"]
    G --> J["Add drift information"]
    
    H --> K["Target ColumnSummary"]
    I --> K
    H --> L["Reference ColumnSummary"]
    I --> L
    J --> L
    
    E --> M["Target DatasetSummary"]
    K --> M
    E --> N["Reference DatasetSummary"]
    L --> N
    F --> N
    
    M --> O["JSON"]
    N --> O
    O --> P["HTML Visualization"]
```

Sources: [python/whylogs/viz/utils/profile_viz_calculations.py:159-245](), [python/tests/viz/test_profile_visualizer.py:116-134]()

## Constraints Visualization

The `constraints_report()` method visualizes constraint violations from a `Constraints` object:

```mermaid
flowchart TD
    A["constraints_report(constraints)"] --> B["Evaluate constraints"]
    B --> C["Generate visualization"]
    C --> D["HTML Visualization"]
```

This visualization shows which constraints are passing or failing based on the profile data.

Sources: [python/tests/viz/test_profile_visualizer.py:137-148]()

## Utility Calculations

The visualization system relies on several utility functions to calculate statistics and prepare data for visualization:

### Descriptive Statistics Calculation

```mermaid
flowchart TD
    A["_calculate_descriptive_statistics()"] --> B["_get_dist_metrics_from_column_view()"]
    A --> C["_get_count_metrics_from_column_view()"]
    
    B --> D["Extract stddev, mean, variance"]
    C --> E["Extract counts"]
    
    D --> F["Calculate coefficient of variation"]
    D --> G["Calculate sum"]
    
    F --> H["DescriptiveStatistics"]
    G --> H
    D --> H
```

Sources: [python/whylogs/viz/utils/descriptive_stats.py:44-70]()

### Quantile Statistics Calculation

```mermaid
flowchart TD
    A["_calculate_quantile_statistics()"] --> B["column_view.get_metric('distribution')"]
    B --> C["distribution_metric.kll.value.get_quantiles()"]
    C --> D["Calculate IQR"]
    C --> E["Extract quantiles"]
    D --> F["QuantileStats"]
    E --> F
```

Sources: [python/whylogs/viz/utils/quantile_stats.py:26-46]()

## Integration with Jupyter Notebooks

The `NotebookProfileVisualizer` is specifically designed to work well in Jupyter notebook environments, making it easy to explore data and profiles interactively. The HTML visualizations can be rendered directly in notebook cells or saved to external files for sharing.

Sources: [python/tests/viz/test_profile_visualizer.py]()

---

# Page: Profile Visualizer

# Profile Visualizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/tests/conftest.py](python/tests/conftest.py)
- [python/tests/core/constraints/__init__.py](python/tests/core/constraints/__init__.py)
- [python/tests/viz/test_profile_visualizer.py](python/tests/viz/test_profile_visualizer.py)

</details>



The Profile Visualizer is a critical component of the whylogs ecosystem that enables users to visually explore and analyze dataset profiles. This document covers the visualization capabilities provided by whylogs, focusing on the `NotebookProfileVisualizer` class which creates interactive HTML visualizations for exploring profile statistics, distributions, and drift metrics. For information about drift detection algorithms, see [Drift Detection](#5.2).

## Overview

The Profile Visualizer transforms statistical data captured in DatasetProfileView objects into meaningful visual representations. These visualizations help data scientists and ML engineers understand their data's characteristics, identify anomalies, and monitor changes over time through comparison of profiles.

```mermaid
flowchart LR
    A["DatasetProfileView"] --> B["NotebookProfileVisualizer"]
    B --> C["HTML Visualizations"]
    
    subgraph "Visualization Types"
        D["Feature Statistics"]
        E["Distribution Charts"]
        F["Double Histograms"]
        G["Profile Summaries"]
        H["Drift Reports"]
        I["Constraints Reports"]
    end
    
    B --> D
    B --> E
    B --> F
    B --> G
    B --> H
    B --> I
```

Sources: [python/tests/viz/test_profile_visualizer.py:11-14](). [python/tests/viz/test_profile_visualizer.py:95-105]().

## NotebookProfileVisualizer

The `NotebookProfileVisualizer` class is the main implementation of profile visualization in whylogs, designed specifically to work within Jupyter notebook environments. It generates interactive HTML visualizations that can be displayed in notebooks or saved to files.

### Class Structure and Initialization

```mermaid
classDiagram
    class NotebookProfileVisualizer {
        +target_profile_view: DatasetProfileView
        +reference_profile_view: DatasetProfileView
        +set_profiles(target_profile_view, reference_profile_view)
        +feature_statistics(feature_name, profile)
        +double_histogram(feature_name)
        +distribution_chart(feature_name)
        +difference_distribution_chart(feature_name)
        +profile_summary()
        +summary_drift_report()
        +constraints_report(constraints)
        +write(rendered_html, html_file_name)
    }
    
    DatasetProfileView <-- NotebookProfileVisualizer: "visualizes"
    Constraints <-- NotebookProfileVisualizer: "validates"
```

Sources: [python/tests/viz/test_profile_visualizer.py:6-8](). [python/tests/viz/test_profile_visualizer.py:17-148]().

### Key Visualization Methods

The `NotebookProfileVisualizer` provides several visualization methods, each serving a specific purpose:

1. **Feature Statistics**: Displays detailed statistics for a specific feature.
2. **Double Histogram**: Creates histograms comparing the distribution of a feature, with options for single profile view or comparison between target and reference profiles.
3. **Distribution Chart**: Visualizes categorical data distributions.
4. **Difference Distribution Chart**: Shows the difference between categorical distributions in target and reference profiles.
5. **Profile Summary**: Generates a comprehensive summary of a profile.
6. **Summary Drift Report**: Creates a report comparing target and reference profiles to identify drift.
7. **Constraints Report**: Visualizes constraint validation results.

Sources: [python/tests/viz/test_profile_visualizer.py:17-28](). [python/tests/viz/test_profile_visualizer.py:30-53](). [python/tests/viz/test_profile_visualizer.py:56-92](). [python/tests/viz/test_profile_visualizer.py:95-105](). [python/tests/viz/test_profile_visualizer.py:116-126](). [python/tests/viz/test_profile_visualizer.py:137-148]().

## Visualization Workflow

The following diagram illustrates the typical workflow for creating visualizations with `NotebookProfileVisualizer`:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Logger as "why.log()"
    participant ResultSet as "ResultSet"
    participant ProfileView as "DatasetProfileView"
    participant Visualizer as "NotebookProfileVisualizer"
    participant Output as "HTML Output"
    
    User->>Logger: Log data
    Logger->>ResultSet: Generate result set
    ResultSet->>ProfileView: Create profile view
    User->>Visualizer: Create visualizer
    User->>Visualizer: set_profiles(target_view, [reference_view])
    
    alt Feature Statistics
        User->>Visualizer: feature_statistics("feature_name")
    else Double Histogram
        User->>Visualizer: double_histogram("feature_name")
    else Distribution Chart
        User->>Visualizer: distribution_chart("feature_name")
    else Profile Summary
        User->>Visualizer: profile_summary()
    else Drift Report
        User->>Visualizer: summary_drift_report()
    else Constraints Report
        User->>Visualizer: constraints_report(constraints)
    end
    
    Visualizer->>Output: Generate HTML visualization
    
    alt Display in Notebook
        Output->>User: Display visualization
    else Save to File
        User->>Visualizer: write(rendered_html, "output_file")
        Visualizer->>Output: Save to HTML file
    end
```

Sources: [python/tests/viz/test_profile_visualizer.py:17-28](). [python/tests/conftest.py:95-104]().

## Feature-Specific Visualizations

### Feature Statistics

The `feature_statistics()` method generates detailed statistics for a specific feature from either the target or reference profile:

```python
visualization.feature_statistics(feature_name="weight", profile="target")
```

This visualization includes descriptive statistics, distribution information, and other metrics captured by whylogs.

Sources: [python/tests/viz/test_profile_visualizer.py:17-28]().

### Distribution Visualizations

#### Double Histogram

The `double_histogram()` method creates histograms for numeric features:

```python
# For a single profile
visualization.double_histogram(feature_name="weight")

# For comparing two profiles
visualization.double_histogram(feature_name="weight")  # when both target and reference are set
```

This is particularly useful for comparing distributions between target and reference profiles to identify shifts or anomalies.

Sources: [python/tests/viz/test_profile_visualizer.py:30-53]().

#### Distribution Chart

The `distribution_chart()` method visualizes categorical data distributions:

```python
visualization.distribution_chart(feature_name="animal")
```

For categorical features, this shows frequency distributions in an interactive format.

Sources: [python/tests/viz/test_profile_visualizer.py:56-79]().

#### Difference Distribution Chart

The `difference_distribution_chart()` method highlights differences between categorical distributions:

```python
visualization.difference_distribution_chart(feature_name="animal")
```

This visualization requires both target and reference profiles to be set and emphasizes the differential analysis between them.

Sources: [python/tests/viz/test_profile_visualizer.py:82-92]().

## Profile-Level Visualizations

### Profile Summary

The `profile_summary()` method generates a comprehensive overview of a profile:

```python
visualization.profile_summary()
```

This provides a high-level summary of all features in the profile, including data types, counts, and key statistics.

Sources: [python/tests/viz/test_profile_visualizer.py:95-113]().

### Summary Drift Report

The `summary_drift_report()` method compares target and reference profiles to identify drift:

```python
visualization.summary_drift_report()
```

This requires both target and reference profiles to be set and provides metrics quantifying the drift between the two profiles.

Sources: [python/tests/viz/test_profile_visualizer.py:116-134](). [python/tests/conftest.py:122-125]().

### Constraints Report

The `constraints_report()` method visualizes constraint validation results:

```python
visualization.constraints_report(constraints)
```

This shows which constraints passed or failed based on the profile data, helping to identify data quality issues.

Sources: [python/tests/viz/test_profile_visualizer.py:137-148](). [python/tests/conftest.py:83-91]().

## Integration with Other Components

The Profile Visualizer integrates with several other components of the whylogs ecosystem:

```mermaid
graph TD
    A["DatasetProfile"] --> B["DatasetProfileView"]
    B --> C["NotebookProfileVisualizer"]
    D["Constraints"] --> C
    E["SummaryDriftReport"] --> C
    
    subgraph "Metric System"
        F["DistributionMetric"]
        G["CardinalityMetric"]
        H["FrequentItemsMetric"]
    end
    
    F --> B
    G --> B
    H --> B
    
    subgraph "Output Methods"
        I["Display in notebook"]
        J["Save to HTML file"]
    end
    
    C --> I
    C --> J
```

Sources: [python/tests/viz/test_profile_visualizer.py:6-8](). [python/tests/conftest.py:14-23]().

## Example Usage

Below is a typical workflow for using the NotebookProfileVisualizer:

1. Create dataset profiles
2. Initialize the visualizer
3. Set profiles for visualization
4. Generate specific visualizations
5. Display in notebook or save to file

```python
# Create profiles
import whylogs as why
results = why.log(pandas=dataframe)
profile_view = results.view()

# Initialize visualizer and set profiles
from whylogs.viz import NotebookProfileVisualizer
visualizer = NotebookProfileVisualizer()
visualizer.set_profiles(target_profile_view=profile_view)

# Generate visualizations
feature_stats = visualizer.feature_statistics(feature_name="weight")
distribution = visualizer.distribution_chart(feature_name="animal")
summary = visualizer.profile_summary()

# Save to file (optional)
visualizer.write(rendered_html=summary, html_file_name="profile_summary")
```

Sources: [python/tests/viz/test_profile_visualizer.py:17-28](). [python/tests/viz/test_profile_visualizer.py:95-105]().

## Conclusion

The Profile Visualizer, implemented through the `NotebookProfileVisualizer` class, is a powerful tool for exploring and analyzing whylogs profiles. It provides a comprehensive set of visualizations that help users understand their data's characteristics, identify anomalies, and monitor changes over time. The interactive HTML format makes it particularly suitable for use in Jupyter notebooks, enabling data scientists to incorporate profiling visualizations directly into their analysis workflows.

---

# Page: Drift Detection

# Drift Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/tests/conftest.py](python/tests/conftest.py)
- [python/tests/core/constraints/__init__.py](python/tests/core/constraints/__init__.py)
- [python/tests/viz/test_profile_visualizer.py](python/tests/viz/test_profile_visualizer.py)
- [python/tests/viz/utils/__init__.py](python/tests/viz/utils/__init__.py)
- [python/tests/viz/utils/test_descriptive_stats.py](python/tests/viz/utils/test_descriptive_stats.py)
- [python/tests/viz/utils/test_profile_viz_calculations.py](python/tests/viz/utils/test_profile_viz_calculations.py)
- [python/tests/viz/utils/test_quantile_stats.py](python/tests/viz/utils/test_quantile_stats.py)
- [python/whylogs/viz/utils/__init__.py](python/whylogs/viz/utils/__init__.py)
- [python/whylogs/viz/utils/descriptive_stats.py](python/whylogs/viz/utils/descriptive_stats.py)
- [python/whylogs/viz/utils/profile_viz_calculations.py](python/whylogs/viz/utils/profile_viz_calculations.py)
- [python/whylogs/viz/utils/quantile_stats.py](python/whylogs/viz/utils/quantile_stats.py)

</details>



Drift detection is a critical capability in whylogs that allows users to identify and quantify changes in data distributions over time. This page describes the drift detection mechanisms in whylogs, including how drift scores are calculated, visualized, and interpreted. For related functionality on general visualization of profiles, see [Profile Visualizer](#5.1).

## What is Data Drift?

Data drift occurs when the statistical properties of data change over time, potentially affecting model performance or data quality. In whylogs, drift detection works by comparing a target profile (typically newer data) with a reference profile (typically baseline or older data) to identify significant changes in the distribution of features.

```mermaid
flowchart TD
    A["Input Data\n(Reference/Training Period)"] --> B["Reference Profile"]
    C["Input Data\n(Target/Production Period)"] --> D["Target Profile"]
    
    B --> E["Drift Detection System"]
    D --> E
    
    E --> F["Drift Metrics"]
    F --> G["Drift Visualization"]
    F --> H["Drift Alerts"]
    
    subgraph "Drift Analysis Methods"
        I["Distribution Comparison\n(Numerical Features)"]
        J["Frequency Comparison\n(Categorical Features)"]
    end
    
    E --> I
    E --> J
```

Sources: [python/whylogs/viz/utils/profile_viz_calculations.py:158-245]()

## Architecture Overview

Drift detection in whylogs is built around comparing DatasetProfileView objects. The system calculates column-by-column drift scores using appropriate algorithms based on the column type (numerical or categorical).

```mermaid
classDiagram
    class DatasetProfileView {
        +get_columns()
        +get_column(col_name)
    }
    
    class ColumnProfileView {
        +get_metric(metric_name)
    }
    
    class NotebookProfileVisualizer {
        -target_profile_view
        -reference_profile_view
        +set_profiles()
        +summary_drift_report()
    }
    
    class DriftAlgorithm {
        <<abstract>>
        +calculate_drift(target, reference)
    }
    
    DatasetProfileView "1" --> "*" ColumnProfileView: contains
    NotebookProfileVisualizer --> "1" DatasetProfileView: target
    NotebookProfileVisualizer --> "0..1" DatasetProfileView: reference
    DriftAlgorithm ..> ColumnProfileView: operates on
    NotebookProfileVisualizer ..> DriftAlgorithm: uses
```

Sources: [python/whylogs/viz/utils/profile_viz_calculations.py:158-166](), [python/tests/viz/test_profile_visualizer.py:116-126]()

## Drift Calculation Process

The drift detection process follows these key steps:

1. Compare column profiles between target and reference datasets
2. Apply appropriate drift algorithms based on column data type
3. Calculate drift scores (p-values and statistics)
4. Optionally check against thresholds for drift significance
5. Generate summary reports with drift metrics

```mermaid
sequenceDiagram
    participant User
    participant Visualizer as "NotebookProfileVisualizer"
    participant DriftCalc as "Drift Calculator"
    participant Profiles as "DatasetProfileViews"
    
    User->>Visualizer: set_profiles(target, reference)
    User->>Visualizer: summary_drift_report()
    
    Visualizer->>DriftCalc: calculate_drift_scores(target, reference)
    
    DriftCalc->>Profiles: get target columns
    DriftCalc->>Profiles: get reference columns
    
    loop for each matching column
        DriftCalc->>Profiles: get target column metrics
        DriftCalc->>Profiles: get reference column metrics
        
        alt numerical column
            DriftCalc->>DriftCalc: compare distributions
        else categorical column
            DriftCalc->>DriftCalc: compare frequencies
        end
        
        DriftCalc->>DriftCalc: compute drift scores
    end
    
    DriftCalc-->>Visualizer: return drift values
    Visualizer-->>User: display drift report
```

Sources: [python/whylogs/viz/utils/profile_viz_calculations.py:158-245](), [python/tests/viz/test_profile_visualizer.py:116-134]()

## Drift Metrics and Calculation

Drift is calculated differently based on the type of data in each column:

1. **Numerical Features**: For columns with distribution metrics, drift is calculated by comparing the distributions between target and reference profiles.

2. **Categorical Features**: For columns with frequent item metrics, drift is calculated by comparing the frequency distributions.

The primary drift metrics include:
- **P-value**: Statistical significance of the difference between distributions
- **Statistics**: Additional measures quantifying the magnitude of drift
- **Primary value**: A consolidated drift score used for visualization and thresholding

```mermaid
flowchart LR
    A["ColumnProfileView"] --> B{"Has Distribution\nMetric?"}
    
    B -->|"Yes"| C["Calculate Distribution Drift\n(KS-Test or Similar)"]
    B -->|"No"| D{"Has Frequent\nItems Metric?"}
    
    D -->|"Yes"| E["Calculate Categorical Drift\n(Chi-Square or Similar)"]
    D -->|"No"| F["Skip Drift Calculation"]
    
    C --> G["Drift Value\n(pvalue, statistic)"]
    E --> G
    
    G --> H["Set Primary Value\nfor Visualization"]
```

Sources: [python/whylogs/viz/utils/profile_viz_calculations.py:200-213]()

## Using Drift Detection

### Setting Up Profiles for Comparison

To use drift detection, you need two DatasetProfileView objects:
1. A target profile (typically from current/production data)
2. A reference profile (typically from baseline/training data)

```python
# Example usage
import whylogs as why
from whylogs.viz import NotebookProfileVisualizer

# Create profiles
reference_results = why.log(reference_data)
target_results = why.log(current_data)

reference_profile = reference_results.view()
target_profile = target_results.view()

# Create visualizer with both profiles
visualizer = NotebookProfileVisualizer()
visualizer.set_profiles(
    target_profile_view=target_profile,
    reference_profile_view=reference_profile
)
```

Sources: [python/tests/viz/test_profile_visualizer.py:116-125]()

### Generating Drift Reports

Once profiles are set up, you can generate a summary drift report:

```python
# Generate and display drift report
drift_report = visualizer.summary_drift_report()

# Optionally write to HTML file
visualizer.write(
    rendered_html=drift_report,
    html_file_name="drift_report"
)
```

Sources: [python/tests/viz/test_profile_visualizer.py:121-126]()

## Data Structure for Drift Information

The drift calculation functions return structured data containing drift metrics. The key data structures include:

| Structure | Description |
|-----------|-------------|
| `ColumnSummary` | Contains histogram, frequent items, and drift information for a column |
| `DatasetSummary` | Contains summaries for all columns and overall dataset statistics |
| `drift_from_ref` | Contains drift metrics including p-value, statistic, and primary value |

The function `generate_summaries_with_drift_score()` creates these summaries with drift calculations:

```python
# Example structure of drift information
{
    "profile_from_whylogs": {
        "columns": {
            "feature_name": {
                "histogram": {...},  # For numerical features
                "frequentItems": [...],  # For categorical features
                "isDiscrete": True/False,
                "featureStats": {...},
                "drift_from_ref": {
                    "pvalue": 0.05,
                    "statistic": 0.25,
                    "primary_value": 0.05,
                    "threshold": 0.01
                }
            }
        }
    }
}
```

Sources: [python/whylogs/viz/utils/profile_viz_calculations.py:90-106](), [python/whylogs/viz/utils/profile_viz_calculations.py:200-213]()

## Customizing Drift Detection

The drift detection system allows customization through:

1. **Drift Algorithms**: You can provide custom drift algorithms for specific columns using the `drift_map` parameter.
2. **Thresholds**: You can configure threshold values to determine when drift is considered significant.

```mermaid
flowchart TD
    A["DatasetProfileView\n(Target)"] --> C["generate_summaries_with_drift_score()"]
    B["DatasetProfileView\n(Reference)"] --> C
    D["Custom Drift Algorithms Map"] -.-> C
    E["SummaryConfig"] -.-> C
    
    C --> F["Drift Results"]
    
    subgraph "Custom Drift Algorithm Components"
        G["Column Name"]
        H["ColumnDriftAlgorithm"]
        G --> H
    end
    
    D --> G
```

Sources: [python/whylogs/viz/utils/profile_viz_calculations.py:158-176]()

## Interpreting Drift Results

When interpreting drift results, consider:

1. **P-values**: Lower p-values indicate stronger evidence of drift. Typically, values below 0.05 suggest significant drift.
2. **Statistics**: Higher statistic values generally indicate larger magnitudes of drift.
3. **Feature importance**: Focus on drift in features that are most critical to your application.
4. **Data types**: Different statistical tests are used for numerical vs. categorical features.

The drift reports visually highlight features with significant drift to help prioritize investigation.

Sources: [python/whylogs/viz/utils/profile_viz_calculations.py:200-213]()

## Supporting Statistics for Drift Analysis

Several statistical calculations support drift detection, including:

1. **Descriptive Statistics**: Mean, standard deviation, coefficient of variation, sum, variance
2. **Quantile Statistics**: IQR, median, percentiles (5th, 25th, 75th, 95th)
3. **Feature Statistics**: Total count, missing values, distinct values, min/max/range

These statistics help contextualize drift by providing additional information about the data distributions.

| Statistic Type | Metrics |
|----------------|---------|
| Descriptive | Mean, StdDev, Coefficient of Variation, Sum, Variance |
| Quantile | Q1, Median, Q3, IQR, 5th Percentile, 95th Percentile |
| Feature | Total Count, Missing Count, Distinct Values %, Min, Max, Range |

Sources: [python/whylogs/viz/utils/descriptive_stats.py:1-70](), [python/whylogs/viz/utils/quantile_stats.py:1-100]()

## Drift Visualization Components

The visualization system includes multiple components for displaying drift:

1. **Summary Drift Report**: Overall view of drift across all features
2. **Double Histogram**: Side-by-side comparison of distributions for numerical features
3. **Distribution Chart**: Comparison of categorical distributions 
4. **Difference Distribution Chart**: Visualization highlighting the differences between distributions

The `NotebookProfileVisualizer` provides methods for all these visualizations, making it easy to analyze drift from multiple perspectives.

Sources: [python/tests/viz/test_profile_visualizer.py:82-92](), [python/tests/viz/test_profile_visualizer.py:43-53](), [python/tests/viz/test_profile_visualizer.py:69-79]()

---

# Page: Integrations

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

# Page: PySpark Integration

# PySpark Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/tests/api/pyspark/experimental/test_profiler_function.py](python/tests/api/pyspark/experimental/test_profiler_function.py)
- [python/tests/core/view/test_column_profile.py](python/tests/core/view/test_column_profile.py)
- [python/whylogs/api/pyspark/experimental/__init__.py](python/whylogs/api/pyspark/experimental/__init__.py)
- [python/whylogs/api/pyspark/experimental/profiler.py](python/whylogs/api/pyspark/experimental/profiler.py)
- [python/whylogs/api/pyspark/experimental/segmented_profiler.py](python/whylogs/api/pyspark/experimental/segmented_profiler.py)
- [python/whylogs/api/whylabs/session/whylabs_client_cache.py](python/whylogs/api/whylabs/session/whylabs_client_cache.py)

</details>



This document details the PySpark integration in whylogs, which enables distributed data profiling on Apache Spark clusters. whylogs' PySpark integration leverages Spark's distributed computing capabilities to efficiently profile large datasets by distributing the profiling workload across a cluster.

## Overview

The PySpark integration allows users to generate whylogs profiles from Spark DataFrames directly. The integration uses PySpark's distributed computing capabilities to efficiently profile large datasets by:

1. Distributing profiling work across Spark executors
2. Transforming data appropriately for compatibility
3. Aggregating distributed profiles into a single unified profile

```mermaid
flowchart TD
    A["SparkDataFrame"] --> B["Distributed Processing"]
    B --> C["Column Profiling (Executors)"]
    C --> D["Profile Aggregation"]
    D --> E["DatasetProfileView"]

    subgraph "PySpark Integration"
        B
        C
        D
    end
```

Sources: [python/whylogs/api/pyspark/experimental/profiler.py:53-145](), [python/whylogs/api/pyspark/experimental/__init__.py:1-15]()

## Core Components and Data Flow

The PySpark integration consists of several key components that work together to enable distributed profiling:

```mermaid
classDiagram
    class "SparkDataFrame" {
        Input data
    }
    class "collect_dataset_profile_view()" {
        Main entry point
        Handles batching
        Returns DatasetProfileView
    }
    class "collect_column_profile_views()" {
        Processes columns
        Handles vector types
        Returns column profiles
    }
    class "whylogs_pandas_map_profiler()" {
        Profiles data partitions
        Uses why.log() internally
    }
    class "column_profile_bytes_aggregator()" {
        Merges column profiles
    }
    class "collect_segmented_results()" {
        Handles segmented profiling
    }
    
    "SparkDataFrame" --> "collect_dataset_profile_view()"
    "collect_dataset_profile_view()" --> "collect_column_profile_views()"
    "collect_column_profile_views()" --> "whylogs_pandas_map_profiler()"
    "whylogs_pandas_map_profiler()" --> "column_profile_bytes_aggregator()"
    "SparkDataFrame" --> "collect_segmented_results()"
```

Sources: [python/whylogs/api/pyspark/experimental/profiler.py:27-78](), [python/whylogs/api/pyspark/experimental/profiler.py:120-146]()

### Data Flow Process

1. The user provides a Spark DataFrame to `collect_dataset_profile_view()`
2. The integration automatically handles vector columns by converting them to arrays
3. The DataFrame is processed using `mapInPandas` to apply whylogs profiling to each partition
4. Column profiles are aggregated across partitions and executors 
5. A unified `DatasetProfileView` is returned

```mermaid
sequenceDiagram
    participant User
    participant collect_dataset_profile_view
    participant collect_column_profile_views
    participant SparkExecutor as "Spark Executors"
    participant whylogs_pandas_map_profiler
    participant column_profile_bytes_aggregator
    
    User->>collect_dataset_profile_view: input_df, schema
    collect_dataset_profile_view->>collect_column_profile_views: input_df, schema
    collect_column_profile_views->>collect_column_profile_views: Convert vectors to arrays
    collect_column_profile_views->>SparkExecutor: mapInPandas(whylogs_pandas_map_profiler)
    
    loop For each partition
        SparkExecutor->>whylogs_pandas_map_profiler: pandas DataFrame
        whylogs_pandas_map_profiler->>whylogs_pandas_map_profiler: why.log()
        whylogs_pandas_map_profiler-->>SparkExecutor: column profiles
    end
    
    SparkExecutor->>column_profile_bytes_aggregator: groupby().applyInPandas()
    column_profile_bytes_aggregator->>column_profile_bytes_aggregator: Merge profiles
    column_profile_bytes_aggregator-->>collect_column_profile_views: Aggregated column profiles
    collect_column_profile_views-->>collect_dataset_profile_view: column_views_dict
    collect_dataset_profile_view->>collect_dataset_profile_view: Create DatasetProfileView
    collect_dataset_profile_view-->>User: DatasetProfileView
```

Sources: [python/whylogs/api/pyspark/experimental/profiler.py:53-75](), [python/whylogs/api/pyspark/experimental/profiler.py:120-146]()

## Using the PySpark Integration

### Basic Usage

The main entry point for profiling a Spark DataFrame is the `collect_dataset_profile_view()` function:

```python
from whylogs.api.pyspark.experimental import collect_dataset_profile_view

# Assuming you have a Spark DataFrame 'spark_df'
profile_view = collect_dataset_profile_view(spark_df)

# You can now use this profile_view like any other whylogs profile
# For example, write it to a file or visualize it
```

Sources: [python/whylogs/api/pyspark/experimental/profiler.py:120-146](), [python/tests/api/pyspark/experimental/test_profiler_function.py:284-292]()

### With Custom Schema

You can also provide a custom schema to control which metrics are collected:

```python
from whylogs.core import DatasetSchema
from whylogs.api.pyspark.experimental import collect_dataset_profile_view

# Define a custom schema
schema = DatasetSchema(...)

# Profile with the custom schema
profile_view = collect_dataset_profile_view(spark_df, schema=schema)
```

Sources: [python/tests/api/pyspark/experimental/test_profiler_function.py:160-175](), [python/whylogs/api/pyspark/experimental/profiler.py:120-146]()

## Advanced Features

### Vector Column Support

The integration automatically handles PySpark ML vector columns by converting them to arrays before profiling:

```mermaid
flowchart LR
    A["SparkDataFrame with Vector Columns"] --> B["Check for Vector Columns"]
    B --> C["Convert Vectors to Arrays"]
    C --> D["Profile Data"]
    D --> E["DatasetProfileView"]
```

Sources: [python/whylogs/api/pyspark/experimental/profiler.py:58-64](), [python/tests/api/pyspark/experimental/test_profiler_function.py:232-239]()

### Column Batch Processing

For DataFrames with a large number of columns, the integration provides batch processing capabilities to avoid memory issues:

```mermaid
flowchart TD
    A["SparkDataFrame with many columns"] --> B{"Use Batching?"}
    B -->|"Yes"| C["_collect_column_profile_views_batched()"]
    B -->|"No"| D["collect_column_profile_views()"]
    
    C --> E["Process column batches sequentially"]
    E --> F["Combine results"]
    
    D --> G["Process all columns at once"]
    
    F --> H["DatasetProfileView"]
    G --> H
```

Sources: [python/whylogs/api/pyspark/experimental/profiler.py:78-110](), [python/whylogs/api/pyspark/experimental/profiler.py:136-140]()

### Segmented Profiling

For scenarios where you need to profile data segments separately, the integration provides the `collect_segmented_results()` function:

```mermaid
flowchart TD
    A["SparkDataFrame"] --> B["collect_segmented_results()"]
    B --> C["collect_segmented_column_profile_views()"]
    C --> D["whylogs_pandas_segmented_profiler()"]
    D --> E["Segment data and profile each segment"]
    E --> F["Merge profiles by segment"]
    F --> G["SegmentedResultSet"]
```

Sources: [python/whylogs/api/pyspark/experimental/segmented_profiler.py:46-166](), [python/tests/api/pyspark/experimental/test_profiler_function.py:262-283]()

## Implementation Details

### Data Type Handling

The integration correctly handles various data types including:
- Numeric types (int, float)
- String types
- Boolean types 
- Decimal types (treated as fractional)
- Vector types (from Spark ML)

Sources: [python/tests/api/pyspark/experimental/test_profiler_function.py:294-322]()

### Profile Serialization and Aggregation

Profiles are serialized to binary format using Protocol Buffers for efficient transfer between executors:

```mermaid
flowchart TD
    A["Column Profiles"] --> B["Serialize to Binary"]
    B --> C["Transfer Between Executors"]
    C --> D["Deserialize"]
    D --> E["Merge Profiles"]
    E --> F["Final Profile"]
```

Sources: [python/whylogs/api/pyspark/experimental/profiler.py:27-40](), [python/whylogs/api/pyspark/experimental/profiler.py:43-50]()

## Limitations and Considerations

When using the PySpark integration, keep in mind the following:

1. **Memory Usage**: Profiling large datasets with many columns may require batch processing
2. **Segmentation**: Using segmentation generates multiple profiles, which increases memory usage
3. **Performance**: The integration uses `mapInPandas` which requires data conversion between Spark and pandas formats

To optimize performance:
- Use column batching for wide datasets (`column_batch_size` configuration)
- Select only necessary columns before profiling
- Consider using sampling for extremely large datasets

Sources: [python/whylogs/api/pyspark/experimental/profiler.py:78-110](), [python/whylogs/api/pyspark/experimental/profiler.py:113-117]()

## Related Features

For information about other integrations with data processing frameworks, see [Integrations](#6). For information about model performance metrics that can be used with Spark ML pipelines, see [Model Performance Metrics](#6.2).

---

# Page: Model Performance Metrics

# Model Performance Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proto/v0/v0_messages.proto](proto/v0/v0_messages.proto)
- [python/examples/experimental/Writing_Ranking_Performance_Metrics_to_WhyLabs.ipynb](python/examples/experimental/Writing_Ranking_Performance_Metrics_to_WhyLabs.ipynb)
- [python/examples/integrations/flask_streaming/extensions.py](python/examples/integrations/flask_streaming/extensions.py)
- [python/tests/core/test_model_performance_metrics.py](python/tests/core/test_model_performance_metrics.py)
- [python/tests/experimental/api/test_logger.py](python/tests/experimental/api/test_logger.py)
- [python/whylogs/api/logger/__init__.py](python/whylogs/api/logger/__init__.py)
- [python/whylogs/core/model_performance_metrics/confusion_matrix.py](python/whylogs/core/model_performance_metrics/confusion_matrix.py)
- [python/whylogs/core/model_performance_metrics/model_performance_metrics.py](python/whylogs/core/model_performance_metrics/model_performance_metrics.py)
- [python/whylogs/core/model_performance_metrics/regression_metrics.py](python/whylogs/core/model_performance_metrics/regression_metrics.py)
- [python/whylogs/experimental/api/__init__.py](python/whylogs/experimental/api/__init__.py)
- [python/whylogs/experimental/api/logger/__init__.py](python/whylogs/experimental/api/logger/__init__.py)

</details>



The Model Performance Metrics subsystem provides functionality for logging, tracking, and analyzing machine learning model performance within the whylogs ecosystem. It supports a variety of metrics for different model types including classification, regression, and ranking models, enabling comprehensive model monitoring and evaluation.

For information about general profiling in whylogs, see [Data Profiling Core](#2). For information about ranking-specific metrics, see [Ranking Metrics](#6.3).

## Overview

The Model Performance Metrics subsystem allows users to:

1. Log performance metrics for classification, regression, and ranking models
2. Integrate these metrics into whylogs data profiles
3. Segment metrics by different dimensions
4. Visualize and analyze metrics through the WhyLabs platform

```mermaid
flowchart TD
    A["Model Output Data"] --> B["Performance Metrics Logging"]
    B --> C["Classification Metrics"]
    B --> D["Regression Metrics"]
    B --> E["Ranking Metrics"]
    C --> F["ResultSet with Metrics"]
    D --> F
    E --> F
    F --> G["WhyLabs Platform"]
    F --> H["Local Analysis"]
```

Sources:
- [python/whylogs/api/logger/__init__.py:89-104]()
- [python/whylogs/api/logger/__init__.py:162-242]()
- [python/whylogs/experimental/api/logger/__init__.py:158-374]()

## Supported Metrics Types

The system supports three main categories of model performance metrics:

### Classification Metrics

Classification metrics are captured through the `ConfusionMatrix` class, which records predictions, actual targets, and optional confidence scores. The confusion matrix enables the calculation of various derived metrics such as:

- Accuracy
- Precision
- Recall
- F1 Score
- True/False Positives/Negatives

```mermaid
classDiagram
    class ModelPerformanceMetrics {
        +confusion_matrix
        +regression_metrics
        +compute_confusion_matrix()
        +compute_regression_metrics()
        +merge()
    }
    
    class ConfusionMatrix {
        +labels
        +confusion_matrix
        +add()
        +merge()
        +to_protobuf()
        +from_protobuf()
    }
    
    ModelPerformanceMetrics o-- ConfusionMatrix
    
    class DistributionMetric {
        +kll
        +mean
        +m2
        +columnar_update()
        +merge()
    }
    
    ConfusionMatrix o-- "many" DistributionMetric
```

Sources:
- [python/whylogs/core/model_performance_metrics/model_performance_metrics.py:78-101]()
- [python/whylogs/core/model_performance_metrics/confusion_matrix.py:43-146]()

### Regression Metrics

For regression models, the system calculates several common regression metrics:

- Mean Absolute Error (MAE)
- Mean Squared Error (MSE)
- Root Mean Squared Error (RMSE)

```mermaid
classDiagram
    class ModelPerformanceMetrics {
        +confusion_matrix
        +regression_metrics
        +compute_confusion_matrix()
        +compute_regression_metrics()
        +merge()
    }
    
    class RegressionMetrics {
        +count
        +sum_abs_diff
        +sum_diff
        +sum2_diff
        +add()
        +mean_absolute_error()
        +mean_squared_error()
        +root_mean_squared_error()
        +merge()
    }
    
    ModelPerformanceMetrics o-- RegressionMetrics
```

Sources:
- [python/whylogs/core/model_performance_metrics/model_performance_metrics.py:102-113]()
- [python/whylogs/core/model_performance_metrics/regression_metrics.py:7-47]()

### Ranking Metrics (Experimental)

The Experimental API provides support for ranking metrics such as:

- Precision@k
- Recall@k
- Average Precision@k (AP@k)
- Mean Reciprocal Rank (MRR)
- Normalized Discounted Cumulative Gain@k (NDCG@k)

These metrics are calculated by the `log_batch_ranking_metrics` function in the experimental API.

```mermaid
classDiagram
    class RowWiseMetrics {
        +target_column
        +prediction_column
        +convert_non_numeric
        +relevant_counter()
        +sum_gains()
        +is_k_item_relevant()
        +get_top_rank()
        +calc_non_numeric_relevance()
        +calculate_row_ndcg()
    }

    class log_batch_ranking_metrics {
        +data
        +prediction_column
        +target_column
        +score_column
        +k
        +schema
        +log_full_data
    }

    log_batch_ranking_metrics --> RowWiseMetrics: "uses"
```

Sources:
- [python/whylogs/experimental/api/logger/__init__.py:20-53]()
- [python/whylogs/experimental/api/logger/__init__.py:158-374]()

## Integration with whylogs

Model Performance Metrics are designed to be fully integrated with the whylogs data profiling system:

```mermaid
flowchart TD
    A["Model Predictions\nand Targets"] --> B["log_classification_metrics()\nor\nlog_regression_metrics()"]
    B --> C["ResultSet"]
    C --> D["profile()"]
    D --> E["DatasetProfile"]
    E --> F["ModelPerformanceMetrics"]
    C --> G["writer('whylabs')"]
    G --> H["WhyLabs Platform"]

    F1["Classification Model Data"] --> B1["log_classification_metrics()"]
    F2["Regression Model Data"] --> B2["log_regression_metrics()"]
    F3["Ranking Model Data"] --> B3["log_batch_ranking_metrics()"]
    
    B1 --> C
    B2 --> C
    B3 --> C
```

Sources:
- [python/whylogs/api/logger/__init__.py:89-104]()
- [python/whylogs/api/logger/__init__.py:162-242]()
- [python/whylogs/api/logger/__init__.py:245-314]()

## Usage Examples

### Classification Metrics

To log classification metrics, you need a DataFrame containing prediction and target columns:

```python
import pandas as pd
import whylogs as why

data = {
    "product": ["milk", "carrot", "cheese", "broccoli"],
    "category": ["dairies", "vegetables", "dairies", "vegetables"],
    "output_discount": [0, 0, 1, 1],  # Target values
    "output_prediction": [0, 0, 0, 1],  # Model predictions
}
df = pd.DataFrame(data)

results = why.log_classification_metrics(
    df,
    target_column="output_discount",
    prediction_column="output_prediction",
    log_full_data=True,
)
```

Sources:
- [python/whylogs/api/logger/__init__.py:162-242]()

### Regression Metrics

Similar to classification metrics, regression metrics require a DataFrame with prediction and target columns:

```python
import pandas as pd
import whylogs as why

df = pd.DataFrame({
    "target_temperature": [10.5, 24.3, 15.6], 
    "predicted_temperature": [9.12, 26.42, 13.12]
})

results = why.log_regression_metrics(
    df, 
    target_column="target_temperature", 
    prediction_column="predicted_temperature"
)
```

Sources:
- [python/whylogs/api/logger/__init__.py:245-314]()

### Ranking Metrics

For ranking models, the experimental API provides the `log_batch_ranking_metrics` function:

```python
import pandas as pd
from whylogs.experimental.api.logger import log_batch_ranking_metrics

# Example with numerical relevance
df = pd.DataFrame({
    "targets": [[1, 0, 1]],  # Relevance of each document
    "predictions": [[2, 3, 1]]  # Predicted ranks (1 is highest)
})

results = log_batch_ranking_metrics(
    data=df,
    prediction_column="predictions",
    target_column="targets",
    k=3,
)
```

The function supports various data formats including:
- Lists of strings for categorical data
- Lists of numbers for numerical relevance
- Simple binary relevance indicators

Sources:
- [python/whylogs/experimental/api/logger/__init__.py:158-276]()
- [python/tests/experimental/api/test_logger.py:12-282]()

## Data Structure and Serialization

Model performance metrics are serialized using Protocol Buffers for efficient storage and transmission:

```mermaid
classDiagram
    class ModelProfileMessage {
        +repeated string output_fields
        +ModelMetricsMessage metrics
    }
    
    class ModelMetricsMessage {
        +ScoreMatrixMessage scoreMatrix
        +ModelType modelType
        +RegressionMetricsMessage regressionMetrics
    }
    
    class ScoreMatrixMessage {
        +repeated string labels
        +string prediction_field
        +string target_field
        +string score_field
        +repeated NumbersMessageV0 scores
    }
    
    class RegressionMetricsMessage {
        +string prediction_field
        +string target_field
        +uint64 count
        +double sum_abs_diff
        +double sum_diff
        +double sum2_diff
    }
    
    ModelProfileMessage --> ModelMetricsMessage
    ModelMetricsMessage --> ScoreMatrixMessage
    ModelMetricsMessage --> RegressionMetricsMessage
```

Sources:
- [proto/v0/v0_messages.proto:130-166]()
- [python/whylogs/core/model_performance_metrics/model_performance_metrics.py:36-74]()
- [python/whylogs/core/model_performance_metrics/confusion_matrix.py:201-248]()
- [python/whylogs/core/model_performance_metrics/regression_metrics.py:72-105]()

## Advanced Features

### Segmentation

Model performance metrics can be segmented based on different dimensions using the schema system in whylogs:

```python
import whylogs as why
from whylogs.core.schema import DatasetSchema
from whylogs.core.segmentation_partition import segment_on_column

df = pd.DataFrame({
    "segment_col": ["A", "A", "B", "B"],
    "target": [0, 1, 0, 1],
    "prediction": [0, 0, 1, 1]
})

# Create a schema that segments on the segment_col
schema = DatasetSchema(segments=segment_on_column("segment_col"))

# Log metrics with segmentation
results = why.log_classification_metrics(
    df,
    target_column="target",
    prediction_column="prediction",
    schema=schema
)
```

This allows you to analyze model performance across different segments of your data.

Sources:
- [python/whylogs/api/logger/__init__.py:119-159]()
- [python/tests/core/test_model_performance_metrics.py:264-312]()

### WhyLabs Integration

You can send model performance metrics to the WhyLabs platform for visualization and monitoring:

```python
# After logging metrics
results.writer("whylabs").write()
```

In the WhyLabs platform, model performance metrics are available under the Performance tab, where you can track changes in metrics over time and set up monitoring.

Sources:
- [python/examples/experimental/Writing_Ranking_Performance_Metrics_to_WhyLabs.ipynb:294-312]()

## Implementation Details

### Merging Metrics

One important feature of the Model Performance Metrics system is the ability to merge metrics from different sources or time periods:

```mermaid
flowchart TD
    A["ModelPerformanceMetrics 1"] --> C["merge()"]
    B["ModelPerformanceMetrics 2"] --> C
    C --> D["Merged ModelPerformanceMetrics"]
    
    E["ConfusionMatrix 1"] --> G["merge()"]
    F["ConfusionMatrix 2"] --> G
    G --> H["Merged ConfusionMatrix"]
    
    I["RegressionMetrics 1"] --> K["merge()"]
    J["RegressionMetrics 2"] --> K
    K --> L["Merged RegressionMetrics"]
```

This is particularly useful for distributed computation scenarios or when aggregating metrics across different time windows.

Sources:
- [python/whylogs/core/model_performance_metrics/model_performance_metrics.py:146-181]()
- [python/whylogs/core/model_performance_metrics/confusion_matrix.py:145-170]()
- [python/whylogs/core/model_performance_metrics/regression_metrics.py:47-70]()

### Handling Edge Cases

The system includes robust handling of edge cases such as:

1. NaN values in predictions or targets
2. Missing values
3. Different label sets when merging confusion matrices
4. Empty or insufficient data

For example, when dealing with None or NaN values in a confusion matrix:

```python
# Code converts None or NaN to the string "None" and handles it appropriately
# See implementation in _check_and_replace_nones function
```

Sources:
- [python/whylogs/core/model_performance_metrics/confusion_matrix.py:27-32]()
- [python/whylogs/core/model_performance_metrics/confusion_matrix.py:56-84]()
- [python/tests/core/test_model_performance_metrics.py:97-107]()

## Conclusion

The Model Performance Metrics system in whylogs provides a comprehensive framework for tracking, analyzing, and monitoring the performance of machine learning models. By integrating with the broader whylogs ecosystem, it enables robust model monitoring capabilities that can help identify issues and improve model quality over time.

---

# Page: Ranking Metrics

# Ranking Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/examples/experimental/Writing_Ranking_Performance_Metrics_to_WhyLabs.ipynb](python/examples/experimental/Writing_Ranking_Performance_Metrics_to_WhyLabs.ipynb)
- [python/tests/experimental/api/test_logger.py](python/tests/experimental/api/test_logger.py)
- [python/whylogs/experimental/api/__init__.py](python/whylogs/experimental/api/__init__.py)
- [python/whylogs/experimental/api/logger/__init__.py](python/whylogs/experimental/api/logger/__init__.py)

</details>



This document explains the ranking metrics functionality within whylogs, which enables tracking and monitoring of recommendation system performance. Ranking metrics help evaluate search engines, information retrieval systems, and recommendation engines by measuring how well the system ranks items according to their relevance.

For information about standard performance metrics for classification and regression models, see [Model Performance Metrics](#6.2).

## Overview

The ranking metrics functionality allows you to log common evaluation metrics for ranking and retrieval models. It supports various input formats and can handle both numeric and non-numeric (string) relevance data. The feature is implemented as part of the experimental API within whylogs.

```mermaid
flowchart LR
    input["Input Data\n(Predictions & Targets)"] --> metrics["Ranking Metrics Calculation"]
    metrics --> logging["whylogs Profiling"]
    logging --> viz["Visualization"]
    logging --> whylabs["WhyLabs Platform"]
    
    subgraph "Supported Metrics"
        precision["Precision@k"]
        recall["Recall@k"]
        AP["Average Precision@k"]
        NDCG["NDCG@k"]
        MRR["Mean Reciprocal Rank"]
        gain["Sum Gain@k"]
    end
    
    metrics --> precision
    metrics --> recall
    metrics --> AP
    metrics --> NDCG
    metrics --> MRR
    metrics --> gain
```

Sources: [python/whylogs/experimental/api/logger/__init__.py:13-375](), [python/examples/experimental/Writing_Ranking_Performance_Metrics_to_WhyLabs.ipynb:19-34]()

## Supported Metrics

The ranking metrics module computes several standard metrics used in information retrieval and recommendation systems:

### Precision@k

The proportion of relevant items among the top k recommendations.

**Formula**: Number of relevant items in top k / k

### Recall@k

The proportion of relevant items found in the top k recommendations relative to all relevant items.

**Formula**: Number of relevant items in top k / Total number of relevant items

### Average Precision@k (AP@k)

Average of precision values calculated at each position where a relevant item is found, up to position k.

**Formula**: Sum of (Precision@i * Relevance at position i) / Number of relevant items, for i from 1 to k

### Normalized Discounted Cumulative Gain@k (NDCG@k)

Measures the quality of ranking by considering both relevance of items and their positions, with penalty for highly relevant items appearing lower in the list.

**Formula**: DCG@k / IDCG@k
- DCG@k = Sum of (Relevance at i / log₂(i+1)) for i from 1 to k
- IDCG@k = DCG@k for the ideal ordering (most relevant first)

### Mean Reciprocal Rank (MRR)

The reciprocal of the rank of the first relevant item.

**Formula**: 1 / rank of first relevant item

### Sum Gain@k

The sum of relevance scores for items in the top k recommendations.

**Formula**: Sum of relevance scores for items ranked 1 to k

Sources: [python/whylogs/experimental/api/logger/__init__.py:97-151]()/[python/whylogs/experimental/api/logger/__init__.py:334-354]()

## Input Formats and Computation

The system supports multiple ways to represent ranking data:

```mermaid
flowchart TD
    input["Input Data"] --> format{{"Input Format"}}
    
    format --> f1["Prediction & Target\n(String Lists)"]
    format --> f2["Prediction & Target\n(Numeric)"]
    format --> f3["Score & Target\n(Numeric)"]
    format --> f4["Target Only\n(Relevance Scores)"]
    
    f1 --> convert1["Convert to\nNumeric Relevance"]
    f2 --> compute["Compute\nRanking Metrics"]
    f3 --> convert3["Create Predictions\nfrom Scores"]
    f4 --> convert4["Create Predictions\nfrom Indices"]
    
    convert1 --> compute
    convert3 --> compute
    convert4 --> compute
    
    compute --> result["Ranking Metrics\nProfile"]
```

### Input Format Types

1. **Prediction and Target Columns with Lists of Strings**
   - The prediction column contains items in order of recommendation
   - The target column contains items that are actually relevant

2. **Prediction as Ranks and Target as Relevance**
   - The prediction column contains integers representing ranks
   - The target column contains numeric or boolean relevance scores

3. **Score and Target Columns**
   - The score column contains model outputs (probabilities/scores)
   - The target column contains true relevance values

4. **Target Column Only**
   - The target column contains relevance scores for items in prediction order

Sources: [python/whylogs/experimental/api/logger/__init__.py:158-210]()/[python/whylogs/experimental/api/logger/__init__.py:278-333]()

## Usage Examples

### Basic Example

```python
import pandas as pd
from whylogs.experimental.api.logger import log_batch_ranking_metrics

# Example data: 1st and 2nd recommended items are relevant - 3rd is not
df = pd.DataFrame({"targets": [[1, 0, 1]], "predictions": [[2, 3, 1]]})

# Log ranking metrics with k=3 (consider top 3 ranked items)
results = log_batch_ranking_metrics(
    data=df,
    prediction_column="predictions",
    target_column="targets",
    k=3,
)

# View the results
print(results.view().to_pandas()[['counts/n','distribution/mean']])
```

### String-Based Example (Non-numeric)

```python
non_numerical_df = pd.DataFrame(
    {
        "raw_predictions": [
            ["cat", "pig", "elephant"],
            ["horse", "donkey", "robin"],
        ],
        "raw_targets": [
            ["cat", "elephant"],
            ["dog"],
        ],
    }
)

results = log_batch_ranking_metrics(
    k=2,
    data=non_numerical_df,
    prediction_column="raw_predictions",
    target_column="raw_targets",
)
```

### Binary Relevance Example

```python
binary_single_df = pd.DataFrame(
    {
        "raw_targets": [
            [True, False, True],  # First and third items are relevant
            [False, False, False], # None are relevant
            [True, True, False],  # First and second are relevant
        ]
    }
)

result = log_batch_ranking_metrics(data=binary_single_df, target_column="raw_targets", k=3)
```

Sources: [python/examples/experimental/Writing_Ranking_Performance_Metrics_to_WhyLabs.ipynb:109-276]()

## Integration with WhyLabs

The ranking metrics can be logged to WhyLabs for continuous monitoring of recommendation system performance:

```python
# Configure WhyLabs credentials
import os
os.environ["WHYLABS_DEFAULT_ORG_ID"] = "your-org-id"
os.environ["WHYLABS_DEFAULT_DATASET_ID"] = "your-dataset-id"
os.environ["WHYLABS_API_KEY"] = "your-api-key"

# Log metrics as shown above, then write to WhyLabs
results = log_batch_ranking_metrics(...)
results.writer("whylabs").write()
```

This allows you to track ranking metrics over time and set up alerts for performance degradation in your recommendation system.

Sources: [python/examples/experimental/Writing_Ranking_Performance_Metrics_to_WhyLabs.ipynb:274-314]()

## Implementation Details

### RowWiseMetrics Class

The core implementation uses the `RowWiseMetrics` class to calculate metrics for each row of data:

```mermaid
classDiagram
    class RowWiseMetrics {
        +target_column: str
        +prediction_column: str
        +convert_non_numeric: bool
        +relevant_counter(row, k): int
        +sum_gains(row, k): int
        +is_k_item_relevant(row, k): int
        +get_top_rank(row, k): int
        +calc_non_numeric_relevance(row): tuple
        +calculate_row_ndcg(row, k): float
    }
    
    class log_batch_ranking_metrics {
        +data: DataFrame
        +prediction_column: str
        +target_column: str
        +score_column: str
        +k: int
        +schema: DatasetSchema
        +log_full_data: bool
    }
    
    log_batch_ranking_metrics --> RowWiseMetrics: creates
```

The class provides methods to calculate:
- Relevance counts for top-k recommendations
- Sum of relevance gains
- Whether a specific rank contains a relevant item
- Position of the first relevant item
- Non-numeric relevance conversion
- NDCG calculation

Sources: [python/whylogs/experimental/api/logger/__init__.py:20-94]()

### Metric Calculation Process

1. The input data is formatted to ensure consistency across different input formats
2. For non-numeric inputs, the system converts string matches to binary relevance
3. Row-wise metrics are calculated for each query
4. Results are aggregated into a whylogs profile
5. Optional segmentation is applied if a schema is provided

Sources: [python/whylogs/experimental/api/logger/__init__.py:158-374]()

## Usage Considerations

### Parameter Options

- **data**: DataFrame with prediction and target data
- **prediction_column**: Column containing predicted ranks or items
- **target_column**: Column containing true relevance or relevant items
- **score_column**: Alternative to prediction_column for raw scores
- **k**: Number of top ranks to consider (defaults to all available)
- **schema**: Optional DatasetSchema for segmentation
- **log_full_data**: Whether to log the complete dataframe

### Special Cases

- If only `target_column` is provided, the system assumes the targets are relevance values in prediction order
- If `score_column` and `target_column` are provided, predictions are derived from score rankings
- When using string inputs, the system automatically detects and handles non-numeric relevance

Sources: [python/whylogs/experimental/api/logger/__init__.py:158-210]()

## Testing and Validation

The ranking metrics implementation includes tests for various scenarios:

- Wikipedia examples for NDCG
- scikit-learn examples for Average Precision
- String-based recommendations
- Binary relevance cases
- Segmented data

These tests ensure that the metrics align with standard implementations in the field.

Sources: [python/tests/experimental/api/test_logger.py:12-282]()

## Conclusion

The ranking metrics functionality in whylogs provides a comprehensive solution for monitoring and evaluating recommendation systems. By supporting different input formats and standard metrics, it makes it easy to track the performance of ranking models over time, especially when integrated with the WhyLabs platform.

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/examples/experimental/whylogs_UDF_examples.ipynb](python/examples/experimental/whylogs_UDF_examples.ipynb)
- [python/tests/core/test_declarative_schema.py](python/tests/core/test_declarative_schema.py)
- [python/tests/experimental/core/metrics/test_udf_metric.py](python/tests/experimental/core/metrics/test_udf_metric.py)
- [python/tests/experimental/core/test_udf_schema.py](python/tests/experimental/core/test_udf_schema.py)
- [python/whylogs/core/resolvers.py](python/whylogs/core/resolvers.py)
- [python/whylogs/core/schema.py](python/whylogs/core/schema.py)
- [python/whylogs/experimental/core/metrics/udf_metric.py](python/whylogs/experimental/core/metrics/udf_metric.py)
- [python/whylogs/experimental/core/udf_schema.py](python/whylogs/experimental/core/udf_schema.py)

</details>



This page documents the advanced features of whylogs that enable customization and extension beyond the core functionality. Specifically, this covers User-Defined Functions (UDFs) and constraints-based validation. These features allow users to apply custom transformations to data, define specialized metrics, and validate data quality according to custom rules.

For information about core profiling functionality, see [Data Profiling Core](#2). For information about the schema system that configures which metrics apply to which data elements, see [Schema System](#2.3).

## User-Defined Functions (UDFs)

User-Defined Functions (UDFs) enable you to extend whylogs with custom data transformations and metrics. UDFs in whylogs are primarily used to compute new features derived from your input data before profiling, or to compute specialized metrics for specific columns.

```mermaid
flowchart TD
    A["Input Data"] --> B["UDF Schema"]
    B --> |"Apply UDFs"| C["Transformed Data"]
    C --> D["Dataset Profile"]
    
    subgraph "UDF Registration"
        E["register_dataset_udf"] --> H["UDF Registry"]
        F["register_multioutput_udf"] --> H
        G["register_type_udf"] --> H
        I["register_metric_udf"] --> H
    end
    
    H --> B
```

There are four primary types of UDFs in whylogs:

1. **Dataset UDFs** - Generate a new column from one or more input columns
2. **Multioutput UDFs** - Generate multiple output columns from one or more input columns
3. **Type UDFs** - Apply a transformation to all columns of a specified type
4. **Metric UDFs** - Apply a transformation to data and track its output using whylogs metrics

Sources: [python/whylogs/experimental/core/udf_schema.py:1-264](), [python/whylogs/experimental/core/metrics/udf_metric.py:1-100]()

### UDF Schema

The UDF system is built on top of whylogs' schema system through the `UdfSchema` class, which extends `DeclarativeSchema`. This specialized schema adds the ability to apply custom transformations to your data before profiling.

```mermaid
classDiagram
    class DatasetSchema {
        +types: Dict
        +resolvers: Resolver
        +copy()
        +resolve()
        +_run_udfs()
    }
    
    class DeclarativeSchema {
        +resolvers: DeclarativeResolver
        +add_resolver()
        +add_resolver_spec()
    }
    
    class UdfSchema {
        +multicolumn_udfs: List[UdfSpec]
        +type_udfs: Dict
        +drop_columns: Set[str]
        +apply_udfs()
        +_run_udfs_on_row()
        +_run_udfs_on_dataframe()
    }
    
    DatasetSchema <|-- DeclarativeSchema
    DeclarativeSchema <|-- UdfSchema
    
    class UdfSpec {
        +column_names: List[str]
        +column_type: DataType
        +udfs: Dict
        +udf: Callable
        +name: str
        +prefix: str
    }
    
    UdfSchema --> UdfSpec : "contains"
```

To use UDFs, create an instance of `UdfSchema` and register your UDFs with it:

```python
from whylogs.experimental.core.udf_schema import udf_schema, register_dataset_udf

@register_dataset_udf(["column_a", "column_b"])
def my_udf(data):
    # Transform data
    return result

schema = udf_schema()  # Creates schema with all registered UDFs
profile = why.log(dataframe, schema=schema)
```

Sources: [python/whylogs/experimental/core/udf_schema.py:165-258](), [python/whylogs/core/schema.py:26-79]()

### Dataset UDFs

Dataset UDFs take one or more input columns and produce a single new column. They are ideal for feature engineering, such as computing ratios, averages, or any derived feature.

```mermaid
flowchart LR
    A["Input Columns"] --> B["Dataset UDF"]
    B --> C["New Column"]
    
    subgraph "Example"
        D["mass, volume"] --> E["density = mass/volume"]
        E --> F["density column"]
    end
```

Dataset UDFs have the following signature:

```python
def dataset_udf(data: Union[Dict[str, List], pd.DataFrame]) -> Union[List, pd.Series]:
    # Process data and return transformed values
```

The UDF receives either a dictionary of column values (for row-based logging) or a pandas DataFrame containing the requested columns. It should return either a list or a pandas Series with one value for each input row.

Register a dataset UDF using the `@register_dataset_udf` decorator:

```python
@register_dataset_udf(["mass", "volume"])
def density(data):
    if isinstance(data, pd.DataFrame):
        return data["mass"] / data["volume"]
    else:
        return [m/v for m, v in zip(data["mass"], data["volume"])]
```

Sources: [python/whylogs/experimental/core/udf_schema.py:279-345](), [python/tests/experimental/core/test_udf_schema.py:120-128]()

### Multioutput UDFs

Multioutput UDFs are similar to dataset UDFs but produce multiple output columns. They are useful for computing multiple related features simultaneously.

```mermaid
flowchart LR
    A["Input Columns"] --> B["Multioutput UDF"]
    B --> C["New Column 1"]
    B --> D["New Column 2"]
    B --> E["New Column n"]
    
    subgraph "Example"
        F["price"] --> G["normalize(price)"]
        G --> H["price.z_score"]
        G --> I["price.scaled"]
    end
```

Multioutput UDFs have the following signature:

```python
def multioutput_udf(data: Union[Dict[str, List], pd.DataFrame]) -> Union[Dict[str, List], pd.DataFrame]:
    # Process data and return dictionary or DataFrame with new columns
```

Register a multioutput UDF using the `@register_multioutput_udf` decorator:

```python
@register_multioutput_udf(["x"])
def powers(data):
    if isinstance(data, pd.DataFrame):
        result = pd.DataFrame()
        result["square"] = data["x"] ** 2
        result["cube"] = data["x"] ** 3
        return result
    else:
        return {
            "square": [x**2 for x in data["x"]],
            "cube": [x**3 for x in data["x"]]
        }
```

The output columns will be prefixed with the UDF name, so the above would create columns named `powers.square` and `powers.cube`.

Sources: [python/whylogs/experimental/core/udf_schema.py:279-317](), [python/tests/experimental/core/test_udf_schema.py:58-79]()

### Type UDFs

Type UDFs are applied to all columns of a specified data type. They are useful for applying consistent transformations to columns based on their type, such as standardizing strings or scaling numeric values.

```mermaid
flowchart TB
    A["Column Type"] --> B["Type UDF"]
    C["Column 1\n(matching type)"] --> B
    D["Column 2\n(matching type)"] --> B
    E["Column n\n(matching type)"] --> B
    
    B --> F["New Column 1"]
    B --> G["New Column 2"]
    B --> H["New Column n"]
    
    subgraph "Example"
        I["Fractional Type"] --> J["square()"]
        K["price (float)"] --> J
        L["weight (float)"] --> J
        
        J --> M["price.square"]
        J --> N["weight.square"]
    end
```

Type UDFs have the following signature:

```python
def type_udf(data: Union[List, pd.Series]) -> Union[List, pd.Series]:
    # Process the single column's data and return transformed values
```

Register a type UDF using the `@register_type_udf` decorator:

```python
from whylogs.core.datatypes import Fractional

@register_type_udf(Fractional)
def square(data):
    return [x * x for x in data]
```

This UDF will be applied to all columns with the `Fractional` data type, generating a new column for each input column with the suffix `.square`.

Sources: [python/whylogs/experimental/core/udf_schema.py:379-417](), [python/tests/experimental/core/test_udf_schema.py:530-557]()

### Metric UDFs

Metric UDFs don't create new columns but instead attach custom metrics to existing columns. This allows tracking specialized statistics about your data without altering the dataset structure.

```mermaid
flowchart TD
    A["Column"] --> B["UdfMetric"]
    B --> |"Apply UDF"| C["UDF Output"]
    C --> D["Metrics for UDF Output"]
    
    subgraph "UdfMetric Structure"
        E["UdfMetric"] --> F["Submetric 1"]
        E --> G["Submetric 2"]
        E --> H["Submetric n"]
        
        F --> I["Standard Metrics"]
        G --> J["Standard Metrics"]
        H --> K["Standard Metrics"]
    end
```

Metric UDFs have a simple signature:

```python
def metric_udf(value: Any) -> Any:
    # Transform a single value and return the result
```

Register a metric UDF using the `@register_metric_udf` decorator:

```python
from whylogs.experimental.core.metrics.udf_metric import register_metric_udf
from whylogs.core.datatypes import String

@register_metric_udf(col_type=String)
def upper(value):
    return value.upper()
```

The metrics for the transformed values will appear in the profile under the namespace `udf/[udf_name]`.

Sources: [python/whylogs/experimental/core/metrics/udf_metric.py:126-215](), [python/whylogs/experimental/core/metrics/udf_metric.py:251-315]()

### UDF Registration and Schema Configuration

UDFs are typically registered using decorators, which store the UDF information in a registry. When you create a UDF schema, it collects all the registered UDFs and applies them during profiling.

```mermaid
sequenceDiagram
    participant App as Application
    participant Decorator as UDF Decorator
    participant Registry as UDF Registry
    participant Schema as UdfSchema
    participant Profile as DatasetProfile
    
    App->>Decorator: @register_dataset_udf
    Decorator->>Registry: Store UDF information
    
    App->>Schema: udf_schema()
    Schema->>Registry: Get registered UDFs
    Registry-->>Schema: UDF specifications
    
    App->>Profile: why.log(data, schema)
    Profile->>Schema: Apply UDFs to data
    Schema-->>Profile: Transformed data
    Profile->>Profile: Generate profile with UDF results
```

The UDF schema creation function accepts various parameters to customize behavior:

```python
schema = udf_schema(
    other_udf_specs=[],           # Additional UdfSpec objects
    resolvers=[],                  # Additional resolver specifications
    schema_name="my_schema",       # Custom schema name
    include_default_schema=True,   # Include globally registered UDFs
    drop_columns={"col_to_drop"}   # Columns to exclude from profile
)
```

UDFs can be organized into named schemas, allowing you to manage collections of related UDFs:

```python
@register_dataset_udf(["col1"], schema_name="text_processing")
def word_count(data):
    # ...

@register_dataset_udf(["col2"], schema_name="text_processing")
def sentiment(data):
    # ...

# Create schema with only text processing UDFs
schema = udf_schema(schema_name="text_processing", include_default_schema=False)
```

Sources: [python/whylogs/experimental/core/udf_schema.py:458-497](), [python/tests/experimental/core/test_udf_schema.py:458-513]()

## Constraints and Validation

whylogs supports defining constraints on your data to validate that it meets expected quality standards. This is implemented through condition validators that check custom conditions and can trigger actions when conditions fail.

```mermaid
flowchart TD
    A["Data"] --> B["Validator"]
    B --> C{"Condition Check"}
    C -->|"Pass"| D["Continue"]
    C -->|"Fail"| E["Execute Actions"]
    
    subgraph "Validator Components"
        F["Condition"] --> |"applies to"| G["Column(s)"]
        F --> |"triggers"| H["Action(s)"]
    end
```

### Condition Validators

Condition validators are defined using the `@condition_validator` decorator, which associates a condition function with one or more columns and action functions.

```python
@condition_validator(["column_name"], condition_name="condition_id", actions=[action_function])
def my_condition(value):
    # Return True if value meets condition, False otherwise
    return value > 0
```

When a value fails the condition, the associated actions are triggered. Actions receive information about the failing value and condition:

```python
def my_action(validator_name, condition_name, value, column_id=None):
    print(f"Validation failed: {condition_name} for value {value}")
    # Take appropriate action (logging, alerting, etc.)
```

Sources: [python/tests/experimental/core/test_udf_schema.py:142-187]()

### Combining UDFs and Validators

UDFs and validators can be combined to create powerful data quality checks on derived features:

```python
from whylogs.experimental.core.validators import condition_validator

@register_dataset_udf(["revenue", "cost"])
def profit_margin(data):
    return [(r - c) / r for r, c in zip(data["revenue"], data["cost"])]

@condition_validator(["profit_margin"], condition_name="healthy_margin", actions=[alert_team])
def margin_check(value):
    return value >= 0.15  # Ensure margin is at least 15%
```

This setup will compute the profit margin for each row and then validate that it meets the minimum threshold, triggering alerts for any violations.

Sources: [python/tests/experimental/core/test_udf_schema.py:142-176]()

## Declarative Schema System

The declarative schema system provides a flexible way to customize which metrics are tracked for different columns in your dataset. It's built on the concept of resolvers that map column names and types to metrics.

```mermaid
flowchart TD
    A["Input Data"] --> B["DeclarativeSchema"]
    B --> C["ResolverSpecs"]
    C --> |"Match columns"| D["Matched Columns"]
    D --> E["Apply Metrics"]
    
    subgraph "ResolverSpec Components"
        F["Column Name (optional)"]
        G["Column Type (optional)"]
        H["Metrics List"]
        I["Exclude Flag"]
    end
    
    F --> C
    G --> C
    H --> C
    I --> C
```

### Creating a Declarative Schema

A `DeclarativeSchema` is created with a list of `ResolverSpec` objects, each specifying which metrics to apply to matching columns:

```python
from whylogs.core.schema import DeclarativeSchema
from whylogs.core.resolvers import ResolverSpec, MetricSpec
from whylogs.core.metrics import StandardMetric

schema = DeclarativeSchema([
    ResolverSpec(
        column_name="numeric_col",
        metrics=[
            MetricSpec(StandardMetric.distribution.value),
            MetricSpec(StandardMetric.ints.value)
        ]
    ),
    ResolverSpec(
        column_type=String,
        metrics=[
            MetricSpec(StandardMetric.frequent_items.value),
            MetricSpec(StandardMetric.cardinality.value)
        ]
    )
])
```

This schema will track distribution and integer metrics for the column "numeric_col", and frequent items and cardinality for all string columns.

Sources: [python/whylogs/core/schema.py:215-293](), [python/whylogs/core/resolvers.py:96-137]()

### Anti-Resolvers for Excluding Metrics

You can use anti-resolvers to exclude specific metrics from matching columns:

```python
schema = DeclarativeSchema([
    # Standard resolvers (include all standard metrics)
    *STANDARD_RESOLVER,
    # Anti-resolver to exclude frequent items from string columns
    ResolverSpec(
        column_type=String,
        metrics=[MetricSpec(StandardMetric.frequent_items.value)],
        exclude=True
    )
])
```

This schema will apply all standard metrics to columns based on their types, but will exclude the frequent items metric from string columns, which can be useful for columns with high cardinality.

Sources: [python/whylogs/core/resolvers.py:143-166](), [python/tests/core/test_declarative_schema.py:327-348]()

## Integration Between UDFs and Declarative Schema

UDFs and the declarative schema system work together to provide a powerful framework for custom data profiling:

```mermaid
flowchart TD
    A["Input Data"] --> B["UdfSchema"]
    B --> C["Apply UDFs"]
    C --> D["Transformed Data"]
    D --> E["Declarative Resolution"]
    E --> F["Apply Metrics"]
    F --> G["Dataset Profile"]
    
    subgraph "Schema Configuration"
        H["UDF Registration"]
        I["Resolver Specs"]
        J["Metric Specs"]
        
        H --> B
        I --> E
        J --> F
    end
```

When using `udf_schema()`, you can pass resolver specifications to customize which metrics are tracked for both the original columns and the columns generated by UDFs:

```python
from whylogs.experimental.core.udf_schema import udf_schema, register_dataset_udf
from whylogs.core.resolvers import ResolverSpec, MetricSpec
from whylogs.core.metrics import StandardMetric

@register_dataset_udf(["text"])
def text_length(data):
    return [len(t) for t in data["text"]]

# Only track distribution metrics for numeric columns, including UDF output
schema = udf_schema(
    resolvers=[
        ResolverSpec(
            column_type=Integral,
            metrics=[
                MetricSpec(StandardMetric.distribution.value)
            ]
        )
    ]
)
```

This setup will apply the text_length UDF to create a new column, then apply only distribution metrics to all numeric columns, including the newly created length column.

Sources: [python/whylogs/experimental/core/udf_schema.py:458-497](), [python/tests/experimental/core/test_udf_schema.py:270-344]()

## Best Practices

When working with advanced features in whylogs, consider the following best practices:

1. **Organize UDFs by domain**: Use the `schema_name` parameter to group related UDFs together.
2. **Consider performance**: UDFs are executed for every row of data, so keep them efficient.
3. **Handle errors gracefully**: UDFs should handle edge cases and missing values to prevent pipeline failures.
4. **Leverage type UDFs for consistency**: Use type UDFs for transformations that should apply to all columns of a certain type.
5. **Combine UDFs with validators**: Use UDFs to derive features and validators to ensure they meet quality standards.
6. **Drop intermediate columns when needed**: Use the `drop_columns` parameter to exclude temporary columns from the final profile.

```python
# Example of organizing UDFs by domain and handling errors
@register_dataset_udf(["text"], schema_name="text_processing")
def word_count(data):
    try:
        if isinstance(data, pd.DataFrame):
            return data["text"].str.split().str.len()
        else:
            return [len(t.split()) if isinstance(t, str) else 0 for t in data["text"]]
    except Exception:
        # Return appropriate fallback value
        return [0] * (len(data["text"]) if isinstance(data, pd.DataFrame) else 1)
```

Sources: [python/tests/experimental/core/test_udf_schema.py:350-395]()

## Summary

The advanced features in whylogs, including UDFs and constraints-based validation, provide powerful capabilities for customizing the profiling process:

- **User-Defined Functions** allow transformation and derivation of features before profiling
- **Declarative Schemas** provide fine-grained control over which metrics are tracked for each column
- **Constraint Validation** enables quality checks with custom actions for violations

These features can be combined to create sophisticated data quality monitoring systems tailored to specific domains and requirements.

---

# Page: User-Defined Functions

# User-Defined Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/examples/experimental/whylogs_UDF_examples.ipynb](python/examples/experimental/whylogs_UDF_examples.ipynb)
- [python/tests/core/test_declarative_schema.py](python/tests/core/test_declarative_schema.py)
- [python/tests/experimental/core/metrics/test_udf_metric.py](python/tests/experimental/core/metrics/test_udf_metric.py)
- [python/tests/experimental/core/test_udf_schema.py](python/tests/experimental/core/test_udf_schema.py)
- [python/whylogs/core/resolvers.py](python/whylogs/core/resolvers.py)
- [python/whylogs/core/schema.py](python/whylogs/core/schema.py)
- [python/whylogs/experimental/core/metrics/udf_metric.py](python/whylogs/experimental/core/metrics/udf_metric.py)
- [python/whylogs/experimental/core/udf_schema.py](python/whylogs/experimental/core/udf_schema.py)

</details>



User-Defined Functions (UDFs) allow you to extend whylogs' data profiling capabilities with custom computations. They enable you to create derived features, transform data, and compute custom metrics as part of the profiling process.

For information about built-in metrics, see [Metrics System](#2.2). For validations using UDFs, see [Constraints and Validation](#7.2).

## UDF Types

whylogs supports four types of UDFs, each with distinct input/output characteristics and purposes:

```mermaid
graph TD
    subgraph "Types of UDFs"
        A["Dataset UDF"] --> E["Create new column from\nmultiple columns"]
        B["Multioutput UDF"] --> F["Create multiple new columns\nfrom multiple columns"]
        C["Type UDF"] --> G["Transform columns of\nspecific type"]
        D["Metric UDF"] --> H["Track metrics on\ncomputed values"]
    end
```

Sources:
- [python/whylogs/experimental/core/udf_schema.py:166-264]()
- [python/examples/experimental/whylogs_UDF_examples.ipynb:57-101]()

### Dataset UDFs

Dataset UDFs take one or more columns as input and produce a single new column. These UDFs are applied before profiling, making the output column available for profiling like any other column.

**Signature:**
```python
def dataset_udf(data: Union[Dict[str, List], pd.DataFrame]) -> Union[List, pd.Series]:
    # Implementation
```

The input contains only the specified columns, and the UDF should return a list or Series with one value for each input row.

Sources:
- [python/whylogs/experimental/core/udf_schema.py:319-359]()
- [python/examples/experimental/whylogs_UDF_examples.ipynb:114-130]()

### Multioutput UDFs

Multioutput UDFs take one or more columns as input and produce multiple new columns. By default, the UDF's name is prepended to each output column name.

**Signature:**
```python
def multioutput_udf(data: Union[Dict[str, List], pd.DataFrame]) -> Union[Dict[str, List], pd.DataFrame]:
    # Implementation
```

The UDF should return a dictionary or DataFrame containing the new columns.

Sources:
- [python/whylogs/experimental/core/udf_schema.py:279-317]()
- [python/examples/experimental/whylogs_UDF_examples.ipynb:152-170]()

### Type UDFs

Type UDFs are applied to all columns of a specific type and generate a new column for each matching column. The output column names are created by combining the input column name with the UDF name.

**Signature:**
```python
def type_udf(input: Union[List, pd.Series]) -> Union[List, pd.Series]:
    # Implementation
```

Sources:
- [python/whylogs/experimental/core/udf_schema.py:379-417]()
- [python/examples/experimental/whylogs_UDF_examples.ipynb:172-184]()

### Metric UDFs

Metric UDFs are applied during profiling rather than before it. They don't create new columns but instead compute values that are tracked by a `UdfMetric` attached to the input column.

**Signature:**
```python
def metric_udf(x: Any) -> Any:
    # Implementation
```

Sources:
- [python/whylogs/experimental/core/metrics/udf_metric.py:251-317]()
- [python/examples/experimental/whylogs_UDF_examples.ipynb:186-236]()

## UDF System Architecture

The following diagram shows how UDFs integrate with the whylogs profiling system:

```mermaid
graph TD
    A["Input Data\n(DataFrame/Dict)"] --> B["UdfSchema._run_udfs()"]
    B --> C["Modified Data"]
    C --> D["DatasetProfile.track()"]
    D --> E["Profile Results"]
    
    subgraph "UDF Processing"
        F["Dataset UDFs\n_apply_udfs_on_dataframe()/\n_apply_udfs_on_row()"]
        G["Multioutput UDFs\n_apply_udf_on_dataframe()/\n_apply_udf_on_row()"]
        H["Type UDFs\n_apply_type_udfs()"]
    end
    
    B --> F
    B --> G
    B --> H
    F --> C
    G --> C
    H --> C
    
    subgraph "Metric Processing"
        I["UdfMetric\ncolumnar_update()"]
    end
    
    D --> I
    I --> E
```

Sources:
- [python/whylogs/experimental/core/udf_schema.py:208-258]()
- [python/whylogs/experimental/core/metrics/udf_metric.py:178-201]()

## UDF Registration and Usage

UDFs are registered using decorators and applied through a `UdfSchema`:

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Reg as "UDF Registration"
    participant Schema as "UdfSchema"
    participant Logging as "why.log()"
    participant Profile as "DatasetProfile"

    App->>Reg: @register_dataset_udf
    App->>Reg: @register_multioutput_udf
    App->>Reg: @register_type_udf
    App->>Reg: @register_metric_udf
    App->>Schema: udf_schema()
    Schema-->>App: Return configured schema
    App->>Logging: log(data, schema=schema)
    Logging->>Schema: _run_udfs(data)
    Schema-->>Logging: Return modified data
    Logging->>Profile: Create profile from modified data
    Profile-->>Logging: Return profile
    Logging-->>App: Return result
```

Sources:
- [python/whylogs/experimental/core/udf_schema.py:458-497]()
- [python/tests/experimental/core/test_udf_schema.py:259-313]()

### Registration Decorators

UDFs are registered using these decorators:

| Decorator | Purpose | Key Parameters |
|-----------|---------|----------------|
| `@register_dataset_udf` | Register single-output UDF | `col_names`, `udf_name`, `metrics`, `schema_name` |
| `@register_multioutput_udf` | Register multi-output UDF | `col_names`, `prefix`, `no_prefix`, `schema_name` |
| `@register_type_udf` | Register type-specific UDF | `col_type`, `udf_name`, `schema_name` |
| `@register_metric_udf` | Register metric UDF | `col_name`/`col_type`, `submetric_name`, `schema_name` |

Sources:
- [python/whylogs/experimental/core/udf_schema.py:279-363]()
- [python/whylogs/experimental/core/metrics/udf_metric.py:251-317]()

### Creating and Using a UDF Schema

After registering UDFs, create a schema with `udf_schema()` and use it with `why.log()`:

```python
import whylogs as why
from whylogs.experimental.core.udf_schema import register_dataset_udf, udf_schema

@register_dataset_udf(["col1", "col2"])
def sum_cols(data):
    if isinstance(data, pd.DataFrame):
        return data["col1"] + data["col2"]
    else:
        return [a + b for a, b in zip(data["col1"], data["col2"])]

# Create schema with registered UDFs
schema = udf_schema()

# Use schema for logging
result = why.log(data, schema=schema)
```

Sources:
- [python/whylogs/experimental/core/udf_schema.py:458-497]()
- [python/tests/experimental/core/test_udf_schema.py:189-212]()

## UDF Implementation Details

### Key Components

```mermaid
classDiagram
    class DatasetSchema {
        +Dict _columns
        +_run_udfs()
        +resolve()
    }
    
    class UdfSchema {
        +List multicolumn_udfs
        +Dict type_udfs
        +Set drop_columns
        +_run_udfs_on_dataframe()
        +_run_udfs_on_row()
        +_run_udfs()
        +apply_udfs()
    }
    
    class UdfSpec {
        +List column_names
        +Dict udfs
        +DataType column_type
        +str prefix
        +Function udf
        +str name
    }
    
    class UdfMetric {
        +Dict submetrics
        +Dict _udfs
        +SubmetricSchema _submetric_schema
        +TypeMapper _type_mapper
        +columnar_update()
        +merge()
    }
    
    DatasetSchema <|-- DeclarativeSchema
    DeclarativeSchema <|-- UdfSchema
    UdfSchema o-- UdfSpec : "contains"
    UdfMetric o-- "applies metric UDFs"
```

The core classes that implement UDFs are:

1. **UdfSchema**: Extends `DeclarativeSchema` to run UDFs on input data before profiling
2. **UdfSpec**: Defines which UDFs to apply to which columns
3. **UdfMetric**: Handles metric UDFs that track computed values

Sources:
- [python/whylogs/experimental/core/udf_schema.py:35-264]()
- [python/whylogs/experimental/core/metrics/udf_metric.py:107-217]()

### UDF Execution Flow

When logging data with a `UdfSchema`:

1. `why.log()` calls `schema._run_udfs()` on the input data
2. For DataFrames, UDFs are applied with `_run_udfs_on_dataframe()`
3. For rows (dictionaries), UDFs are applied with `_run_udfs_on_row()`
4. The modified data is passed to the standard profiling process
5. During profiling, `UdfMetric.columnar_update()` applies metric UDFs

Sources:
- [python/whylogs/experimental/core/udf_schema.py:208-264]()
- [python/whylogs/experimental/core/metrics/udf_metric.py:178-201]()

## Advanced Features

### Direct UDF Application

You can apply UDFs to data without profiling using the `apply_udfs()` method:

```python
# Apply UDFs to DataFrame without profiling
new_df, _ = schema.apply_udfs(df)

# Apply UDFs to a single row
_, new_row = schema.apply_udfs(row={"col1": 42, "col2": 7})
```

Sources:
- [python/whylogs/experimental/core/udf_schema.py:260-263]()
- [python/tests/experimental/core/test_udf_schema.py:514-527]()

### Schema Management

UDFs can be organized into named schemas:

```python
# Register UDF to a named schema
@register_dataset_udf(["col1"], schema_name="math_udfs")
def square(data):
    return data["col1"] ** 2

# Use only the named schema
schema = udf_schema(schema_name="math_udfs", include_default_schema=False)

# Use multiple schemas
schema = udf_schema(schema_name=["math_udfs", "string_udfs"])
```

Sources:
- [python/whylogs/experimental/core/udf_schema.py:458-497]()
- [python/tests/experimental/core/test_udf_schema.py:457-512]()

### Error Handling

UDFs that raise exceptions won't break the profiling process:

- For column-generating UDFs, the output column will contain null values
- For metric UDFs, the error is logged and the operation is counted as a failure

Sources:
- [python/whylogs/experimental/core/udf_schema.py:97-162]()
- [python/tests/experimental/core/test_udf_schema.py:346-396]()

### Customizing Metrics for UDF Outputs

You can specify which metrics to track for UDF outputs using the `metrics` parameter:

```python
from whylogs.core.resolvers import MetricSpec
from whylogs.core.metrics import StandardMetric

@register_dataset_udf(
    ["col1"], 
    metrics=[MetricSpec(StandardMetric.distribution.value)]
)
def my_udf(data):
    return data["col1"] * 2
```

You can also exclude specific metrics using the `anti_metrics` parameter:

```python
@register_dataset_udf(
    ["col1"], 
    anti_metrics=[CardinalityMetric, DistributionMetric]
)
def my_udf(data):
    return data["col1"] * 2
```

Sources:
- [python/whylogs/experimental/core/udf_schema.py:319-359]()
- [python/tests/experimental/core/test_udf_schema.py:215-238]()

## Example Use Cases

### Derived Features

```python
@register_dataset_udf(["mass", "volume"])
def density(data):
    return data["mass"] / data["volume"]
```

### Data Transformation

```python
@register_type_udf(String)
def uppercase(data):
    return [s.upper() for s in data]
```

### Feature Engineering

```python
@register_multioutput_udf(["x", "y"])
def polar_coords(data):
    if isinstance(data, pd.DataFrame):
        r = np.sqrt(data["x"]**2 + data["y"]**2)
        theta = np.arctan2(data["y"], data["x"])
        return pd.DataFrame({"r": r, "theta": theta})
    else:
        x, y = data["x"][0], data["y"][0]
        r = math.sqrt(x**2 + y**2)
        theta = math.atan2(y, x)
        return {"r": [r], "theta": [theta]}
```

### Custom Metrics

```python
@register_metric_udf(col_type=String)
def char_count(text):
    return len(text)
```

Sources:
- [python/tests/experimental/core/test_udf_schema.py:58-103]()
- [python/tests/experimental/core/test_udf_schema.py:190-212]()
- [python/tests/experimental/core/test_udf_schema.py:530-565]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/.bumpversion.cfg](python/.bumpversion.cfg)
- [python/.pre-commit-config.yaml](python/.pre-commit-config.yaml)
- [python/Makefile](python/Makefile)
- [python/docs/conf.py](python/docs/conf.py)
- [python/pyproject.toml](python/pyproject.toml)
- [python/tests/smoketest.py](python/tests/smoketest.py)

</details>



This guide provides essential information for developers contributing to the whylogs codebase. It covers the development environment setup, code organization, build processes, testing, and release procedures. For information about using whylogs in your applications, see [Overview](#1).

## Development Environment Setup

### Prerequisites

```mermaid
graph TD
    A["Python 3.7+"] --> D["Development Environment"]
    B["Poetry"] --> D
    C["Protocol Buffers compiler (protoc)"] --> D
    E["Git"] --> D
```

Sources: [python/pyproject.toml:12-21]()

### Installation Steps

1. Clone the repository and navigate to the Python directory:
   ```bash
   git clone https://github.com/whylabs/whylogs.git
   cd whylogs/python
   ```

2. Install Poetry (if not already installed):
   ```bash
   make install-poetry
   ```

3. Install all dependencies:
   ```bash
   make install
   ```

This will install whylogs with all optional dependencies for development.

Sources: [python/Makefile:39-42](), [python/Makefile:166-168]()

## Code Organization

The whylogs codebase follows a modular architecture that aligns with the systems described in the system architecture diagrams.

```mermaid
graph TD
    subgraph "whylogs Package Structure"
        A["whylogs"] --> B["core"]
        A --> C["api"]
        A --> D["viz"]
        A --> E["migration"]
        A --> F["experimental"]
        
        B --> B1["proto"]
        B --> B2["datasetprofile.py"]
        B --> B3["metrics/"]
        B --> B4["schema/"]
        
        C --> C1["logger/"]
        C --> C2["writers/"]
        
        D --> D1["visualizer.py"]
        D --> D2["drift/"]
    end
```

Sources: [python/pyproject.toml:8-9]()

## Development Workflow

The standard development workflow follows this pattern:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["make install"]
    B --> C["Implement Feature/Fix"]
    C --> D["make pre-commit"]
    D --> E{"Checks Pass?"}
    E -->|"No"| C
    E -->|"Yes"| F["make test"]
    F --> G{"Tests Pass?"}
    G -->|"No"| C
    G -->|"Yes"| H["Submit PR"]
```

Sources: [python/Makefile:22-29](), [python/Makefile:149-156]()

## Build and Test Processes

### Building the Package

To build the whylogs package:

```bash
make dist
```

This generates distribution files in the `dist/` directory.

Sources: [python/Makefile:90-104]()

### Running Tests

```bash
# Run all unit tests
make test

# Run notebook tests
make test-notebooks

# Run tests with system Python instead of Poetry's virtual environment
make test-system-python
```

Sources: [python/Makefile:149-160]()

### Code Quality Checks

The project uses a comprehensive set of pre-commit hooks for code quality:

```bash
make pre-commit
```

This runs:
- black (code formatter)
- flake8 (linter)
- isort (import sorter)
- mypy (type checker)
- pyright (type checker for experimental code)
- prettier (formatter for non-Python files)
- Other quality checks

You can also run specific checks:

```bash
# Fix formatting issues
make format-fix

# Run linting and fix issues
make lint-fix

# Fix all formatting and linting issues
make fix
```

Sources: [python/Makefile:24-28](), [python/.pre-commit-config.yaml:1-59]()

## Release Process

### Versioning

The project uses semantic versioning. The version is tracked in multiple files:
- pyproject.toml
- tests/smoketest.py
- docs/conf.py
- Makefile

Version updates are managed using `bumpversion`:

```bash
# Increment patch version (1.x.y → 1.x.y+1)
make bump-patch

# Increment minor version (1.x.y → 1.x+1.0)
make bump-minor

# Increment major version (1.x.y → 2.0.0)
make bump-major

# Remove development suffix
make bump-release
```

Sources: [python/.bumpversion.cfg:1-30](), [python/Makefile:47-65]()

### Build and Release Workflow

```mermaid
flowchart TD
    A["make bump-patch/minor/major"] --> B["make release"]
    B --> C["make publish"]
    C --> D["Git Tag & GitHub Release"]
    
    subgraph "release command"
        E["install"] --> F["pre-commit"]
        F --> G["test"]
        G --> H["dist"]
    end
    
    B --> E
```

Sources: [python/Makefile:22](), [python/Makefile:68-70]()

## Documentation

### Building Documentation

To build the documentation:

```bash
make docs
```

To run a live documentation server during development:

```bash
make livedocs
```

The documentation is built using Sphinx with several extensions, including auto-API generation, nbsphinx for notebooks, and other formatting plugins.

Sources: [python/Makefile:92-98](), [python/docs/conf.py:16-101]()

## Protocol Buffer Management

The project uses Protocol Buffers for serialization. The protobuf files are defined in a separate directory and compiled into Python code.

```mermaid
flowchart LR
    A["Proto Files (.proto)"] --> B["protoc compiler"]
    B --> C["Generated Python Code"]
    B --> D["Generated Type Stubs (.pyi)"]
    
    subgraph "Protocol Buffer Build Process"
        B
    end
```

To generate or update the Python code from protocol buffer definitions:

```bash
make proto
```

Sources: [python/Makefile:106-127]()

## Development Tools

### Jupyter Integration

For development in Jupyter notebooks:

```bash
make jupyter-kernel
```

This registers a kernel with Jupyter that uses the development environment.

Sources: [python/Makefile:175-177]()

## Testing Framework

whylogs uses pytest for unit testing and has additional infrastructure for notebook testing:

```mermaid
graph TD
    subgraph "Testing Framework"
        A["pytest"] --> B["Unit Tests"]
        A --> C["Notebook Tests"]
        A --> D["Integration Tests"]
        
        B --> B1["tests/ directory"]
        C --> C1["test_notebooks/ directory"]
        D --> D1["Specific framework tests"]
    end
```

The testing configuration includes several pytest plugins:
- pytest-cov (for coverage reporting)
- pytest-mock (for mocking)
- pytest-spark (for Spark integration testing)
- pytest-xdist (for parallel test execution)

Sources: [python/pyproject.toml:161-189](), [python/pyproject.toml:239-252]()

## Dependency Management

whylogs organizes its dependencies into several optional groups:

| Group | Purpose | Key Dependencies |
|-------|---------|-----------------|
| core | Essential functionality | protobuf, whylogs-sketching |
| viz | Visualization | numpy, scipy, pybars3 |
| datasets | Data processing | pandas |
| spark | Apache Spark integration | pyspark, pyarrow |
| mlflow | MLflow integration | mlflow-skinny |
| image | Image data support | Pillow |
| embeddings | Embedding vectors | scikit-learn |
| proc | Process-based logging | faster-fifo, orjson |
| docs | Documentation | sphinx, nbsphinx |

Sources: [python/pyproject.toml:12-159]()

## Code Style Standards

The project enforces code style through multiple tools:

1. **Black** for code formatting with a line length of 120 characters
2. **isort** for import sorting
3. **flake8** for linting
4. **mypy** and **pyright** for static type checking

Configuration for these tools is defined in `pyproject.toml` and specific configuration files.

Sources: [python/pyproject.toml:196-306](), [python/.pre-commit-config.yaml:1-59]()

## Continuous Integration

The project uses GitHub Actions for continuous integration. Common CI steps include:

1. Running tests on multiple Python versions
2. Checking code quality
3. Building and testing the package
4. Building documentation
5. Testing notebook examples
6. Publishing releases to PyPI

## Conclusion

The whylogs development environment is designed to maintain high code quality through automated tools and testing. By following the workflows and processes outlined in this guide, contributors can ensure their changes integrate smoothly with the codebase.

For more detailed information about specific subsystems, refer to the corresponding wiki pages in the documentation.

---

# Page: Build and Development Environment

# Build and Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/.bumpversion.cfg](python/.bumpversion.cfg)
- [python/.pre-commit-config.yaml](python/.pre-commit-config.yaml)
- [python/Makefile](python/Makefile)
- [python/docs/conf.py](python/docs/conf.py)
- [python/pyproject.toml](python/pyproject.toml)
- [python/tests/smoketest.py](python/tests/smoketest.py)

</details>



This document describes the build system, development setup, and tools used in the whylogs project. It covers how to set up a development environment, manage dependencies, build the package, run tests, and contribute to the codebase. For information about the testing framework specifically, see [Testing Framework](#8.2), and for CI/CD pipeline details, see [CI/CD Pipeline](#8.3).

## Development Environment Overview

The whylogs project uses Python Poetry for dependency management and packaging, Make for build automation, and various tools for code quality and testing. The development environment is designed to ensure consistent builds across different platforms and developers.

```mermaid
flowchart TD
    subgraph "Development Environment"
        A["Poetry"]
        B["Make"]
        C["Pre-commit"]
        D["Protobuf Compiler"]
        E["Testing Tools"]
    end

    A -->|"Manages dependencies"| F["pyproject.toml"]
    B -->|"Automates builds"| G["Makefile"]
    C -->|"Ensures code quality"| H[".pre-commit-config.yaml"]
    D -->|"Generates code from proto files"| I["Proto definitions"]
    E -->|"Validates code"| J["Tests directory"]
    
    F --> K["Package Build"]
    G --> K
    I --> K
    
    K --> L["Distribution Files"]
```

Sources: [python/pyproject.toml](), [python/Makefile](), [python/.pre-commit-config.yaml]()

## Setting Up Development Environment

To set up a development environment for whylogs, you need to install the following prerequisites:

1. Python 3.7 or higher
2. Poetry (dependency management tool)
3. Protocol Buffers compiler (for generating proto files)
4. Make (for running build commands)

### Installing Poetry

Poetry can be installed using the provided Make target:

```mermaid
flowchart LR
    A["install-poetry target"] -->|"Installs Poetry"| B["~/.local/bin/poetry"]
    B -->|"Manages"| C["Dependencies"]
    B -->|"Builds"| D["Package"]
```

Sources: [python/Makefile:39-42]()

### Installing Dependencies

Once Poetry is installed, you can install all dependencies using the Make target:

```bash
make install
```

This command installs all dependencies defined in `pyproject.toml`, including development dependencies and optional extras.

Sources: [python/Makefile:166-168]()

## Dependency Management

whylogs uses Poetry for dependency management, with dependencies defined in `pyproject.toml`. The project separates dependencies into different categories:

```mermaid
classDiagram
    class "Dependencies" {
        Core
        Optional
        Development
    }
    
    class "Core" {
        python
        whylogs-sketching
        protobuf
        importlib-metadata
        typing-extensions
        whylabs-client
        requests
        backoff
        platformdirs
    }
    
    class "Optional" {
        viz
        datasets
        spark
        mlflow
        image
        embeddings
        s3
        gcs
        proc
        fugue
    }
    
    class "Development" {
        black
        flake8
        mypy
        pytest
        pre-commit
        bump2version
        etc.
    }
    
    "Dependencies" --> "Core"
    "Dependencies" --> "Optional"
    "Dependencies" --> "Development"
```

Sources: [python/pyproject.toml:12-190]()

### Core Dependencies

These are essential for whylogs to function correctly:

- Python >=3.7.1, <4
- whylogs-sketching >=3.4.1.dev3
- protobuf >=3.19.4
- whylabs-client ^0.6.15
- Various other fundamental libraries

### Optional Dependencies

The project defines several optional dependency groups through Poetry's "extras" feature:

| Extra Name | Purpose | Key Dependencies |
|------------|---------|------------------|
| viz | Visualization capabilities | pybars3, numpy, scipy, Pillow |
| datasets | Dataset support | pandas |
| spark | Apache Spark integration | pyarrow, pyspark |
| mlflow | MLflow integration | mlflow-skinny, databricks-cli |
| image | Image support | Pillow, numpy |
| embeddings | Embeddings support | numpy, scikit-learn |
| proc | Process logging | faster-fifo, orjson, pandas |
| docs | Documentation building | sphinx and related packages |
| all | All optional dependencies | Combination of all extras |

Sources: [python/pyproject.toml:85-159]()

## Build System

whylogs uses a Makefile to automate various development tasks. The build process involves generating code from Protocol Buffer definitions and packaging the library using Poetry.

```mermaid
flowchart TD
    A["Source Code"] --> B["Protocol Buffer Generator"]
    B -->|"Generates Python code"| C["Generated Proto Code"]
    A --> D["Poetry Build"]
    C --> D
    D -->|"Creates distribution files"| E["Wheel & Tarball"]
    
    F["Makefile"] -->|"Orchestrates"| B
    F -->|"Orchestrates"| D
    
    G["dist target"] -->|"Invokes"| F
    
    subgraph "Protocol Buffers"
        H["proto target"] -->|"Generates"| I["V0 Protos"]
        H -->|"Generates"| J["Current Protos"]
    end
```

Sources: [python/Makefile:90-127]()

### Building the Package

To build the package, run:

```bash
make dist
```

This command:
1. Ensures Protocol Buffer code is generated
2. Builds the distribution files (wheel and source distribution)

The built packages will be available in the `dist/` directory.

Sources: [python/Makefile:90-104]()

### Protocol Buffer Compilation

whylogs uses Protocol Buffers for serialization. The Makefile includes targets to generate Python code from `.proto` files:

```bash
make proto      # Generate all Protocol Buffer code
make proto-v0   # Generate only v0 Protocol Buffer code
```

The Protocol Buffer compilation process uses the `protoc` compiler and generates both Python code and MyPy type stubs.

Sources: [python/Makefile:106-127]()

## Code Quality Tools

whylogs uses several tools to ensure code quality:

### Pre-commit Hooks

Pre-commit hooks run automatically before each commit to ensure code consistency:

| Hook | Purpose |
|------|---------|
| black | Code formatting |
| flake8 | Style guide enforcement |
| isort | Import sorting |
| mypy | Static type checking |
| prettier | General code formatting |
| Various pre-commit hooks | Security and common issue checking |

Sources: [python/.pre-commit-config.yaml:1-60]()

### Linting and Formatting

To manually run linting and formatting:

```bash
make pre-commit  # Run all pre-commit hooks
make lint        # Check for linting issues
make format      # Check code formatting
make fix         # Apply automatic fixes for linting and formatting issues
```

Sources: [python/Makefile:24-148]()

## Testing

The project includes a comprehensive testing framework:

```bash
make test              # Run all unit tests
make test-notebooks    # Run notebook tests
make test-system-python  # Run tests using the system Python
```

A basic smoke test is included to verify that the built wheel includes all necessary dependencies and the core functionality works correctly.

Sources: [python/Makefile:149-162](), [python/tests/smoketest.py:1-46]()

## Version Management

whylogs uses `bump2version` to manage version numbers across multiple files. The current version is defined in `.bumpversion.cfg` and synchronized across several files.

```mermaid
flowchart TD
    A[".bumpversion.cfg"] -->|"Defines current version"| B["Current Version: 1.6.4"]
    
    B -->|"Synchronized to"| C["pyproject.toml"]
    B -->|"Synchronized to"| D["Makefile"]
    B -->|"Synchronized to"| E["tests/smoketest.py"]
    B -->|"Synchronized to"| F["docs/conf.py"]
    
    G["bump-patch command"] -->|"Increments"| H["Patch Version (1.6.X)"]
    I["bump-minor command"] -->|"Increments"| J["Minor Version (1.X.4)"]
    K["bump-major command"] -->|"Increments"| L["Major Version (X.6.4)"]
    M["bump-release command"] -->|"Removes dev suffix"| N["Release Version"]
```

Sources: [python/.bumpversion.cfg:1-31](), [python/Makefile:47-65]()

To bump the version number, use one of the following commands:

```bash
make bump-patch  # Bump patch version (1.6.4 -> 1.6.5)
make bump-minor  # Bump minor version (1.6.4 -> 1.7.0)
make bump-major  # Bump major version (1.6.4 -> 2.0.0)
```

Sources: [python/Makefile:47-65]()

## Documentation

The project uses Sphinx for documentation generation. The documentation configuration is defined in `docs/conf.py`.

```mermaid
flowchart TD
    A["docs/conf.py"] -->|"Configures"| B["Sphinx"]
    C["Source Code"] -->|"API docs generation"| D["autoapi Extension"]
    E["Markdown Files"] -->|"Parsed by"| F["myst_parser Extension"]
    G["Jupyter Notebooks"] -->|"Converted by"| H["nbsphinx Extension"]
    
    B --> I["HTML Documentation"]
    D --> I
    F --> I
    H --> I
    
    J["make docs"] -->|"Generates"| I
    K["make livedocs"] -->|"Serves with auto-reload"| I
```

Sources: [python/docs/conf.py:1-150](), [python/Makefile:92-98]()

To build the documentation:

```bash
make docs      # Build documentation
make livedocs  # Build and serve documentation with auto-reload
```

Sources: [python/Makefile:92-98]()

## Publishing

Once a new version is ready, it can be published to PyPI:

```bash
make publish  # Clean, build, and publish to PyPI
```

This command cleans the build artifacts, generates new distribution files, and publishes them to PyPI.

Sources: [python/Makefile:68-70]()

## Development Workflow

A typical development workflow involves:

1. Setting up the development environment: `make install`
2. Making code changes
3. Running pre-commit hooks: `make pre-commit`
4. Running tests: `make test`
5. Building the package: `make dist`
6. If needed, bumping the version: `make bump-patch`
7. For contributors, submitting a pull request
8. For maintainers, publishing a new release: `make publish`

```mermaid
flowchart LR
    A["Install Dependencies"] --> B["Make Code Changes"]
    B --> C["Run Pre-commit Hooks"]
    C --> D["Run Tests"]
    D --> E["Build Package"]
    E --> F["Bump Version"]
    F --> G["Submit PR"]
    G --> H["Merge PR"]
    H --> I["Publish Release"]
```

Sources: [python/Makefile:1-216](), [python/pyproject.toml:1-307](), [python/.pre-commit-config.yaml:1-60]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/docs/examples.md](python/docs/examples.md)
- [python/examples/README.md](python/examples/README.md)
- [python/examples/advanced/Basics_of_Custom_Performance_Metrics.ipynb](python/examples/advanced/Basics_of_Custom_Performance_Metrics.ipynb)
- [python/examples/advanced/Transaction_Examples.ipynb](python/examples/advanced/Transaction_Examples.ipynb)
- [python/examples/experimental/Condition_Validator_UDF.ipynb](python/examples/experimental/Condition_Validator_UDF.ipynb)
- [python/examples/integrations/kafka-example/Kafka_Example.ipynb](python/examples/integrations/kafka-example/Kafka_Example.ipynb)
- [python/examples/integrations/kafka-example/docker-compose.yaml](python/examples/integrations/kafka-example/docker-compose.yaml)
- [python/examples/tutorials/Monitoring_Embeddings.ipynb](python/examples/tutorials/Monitoring_Embeddings.ipynb)
- [python/test_notebooks/notebook_tests.py](python/test_notebooks/notebook_tests.py)

</details>



This document provides a comprehensive overview of the testing approach used in the whylogs repository, with a particular focus on the notebook testing framework that ensures examples and tutorials remain functional. It covers how the system automatically tests Jupyter notebooks, handles dependencies, and creates isolated environments for each test.

## Overview of the Testing Framework

The whylogs testing framework is designed to validate both the core functionality and example notebooks to ensure they work correctly as the codebase evolves. A key component is the notebook testing system that executes Jupyter notebooks programmatically to verify they run without errors.

The testing framework addresses several challenges:

- Testing notebooks that install their own dependencies
- Isolating each notebook test to prevent interference between tests
- Handling notebooks that require user input or external services
- Efficiently managing execution time and resources

Sources:
- [python/test_notebooks/notebook_tests.py:1-131]()

## Notebook Testing Architecture

The notebook testing system uses pytest as its foundation and employs papermill to execute notebooks programmatically. It creates isolated virtual environments for each notebook to ensure dependencies don't conflict.

```mermaid
flowchart TD
    A["pytest Test Runner"] --> B["notebook_tests.py"]
    B --> C["Notebook Discovery\n(Git Files Listing)"]
    C --> D["Virtual Environment Creation"]
    D --> E["Package Installation\n(from notebook pip commands)"]
    E --> F["Notebook Execution\n(via papermill)"]
    F --> G["Validation of Results"]
    H["Skip List"] -.-> C
    
    subgraph "For Each Notebook"
        D
        E
        F
        G
    end
```

The system identifies notebooks in the repository, creates isolated environments, installs dependencies, executes the notebooks, and validates the results - all automatically via pytest.

Sources:
- [python/test_notebooks/notebook_tests.py:49-53]()
- [python/test_notebooks/notebook_tests.py:109-129]()

## Virtual Environment Isolation

To prevent interference between notebooks with potentially conflicting dependencies, the testing framework creates a separate virtual environment for each notebook.

```mermaid
flowchart LR
    A["Repository Root"] --> B["Notebooks"]
    B --> C1["Notebook 1"]
    B --> C2["Notebook 2"]
    B --> C3["Notebook 3"]
    
    C1 --> D1["venv_Notebook1"]
    C2 --> D2["venv_Notebook2"]
    C3 --> D3["venv_Notebook3"]
    
    D1 --> E1["Install Dependencies"]
    D2 --> E2["Install Dependencies"]
    D3 --> E3["Install Dependencies"]
    
    E1 --> F1["Execute Notebook"]
    E2 --> F2["Execute Notebook"]
    E3 --> F3["Execute Notebook"]
```

Each notebook test follows this process:
1. Create a dedicated virtual environment directory
2. Install Python packages required by the notebook
3. Execute the notebook within the isolated environment
4. Clean up the environment after testing

This isolation ensures that package versions or configuration changes in one notebook don't affect the execution of other notebooks.

Sources:
- [python/test_notebooks/notebook_tests.py:54-56]()
- [python/test_notebooks/notebook_tests.py:110-116]()
- [python/test_notebooks/notebook_tests.py:128-130]()

## Dependency Extraction and Installation

The testing framework automatically extracts and installs dependencies specified in notebook cells. This is a critical feature since many example notebooks contain installation commands like `%pip install`.

```mermaid
sequenceDiagram
    participant T as "Test Runner"
    participant N as "Notebook File"
    participant P as "pre_install_packages()"
    participant V as "Virtual Environment"
    
    T->>N: Read notebook content
    N->>P: Extract pip commands
    P->>P: Parse pip install commands
    P->>V: Create venv if needed
    P->>V: Activate venv
    P->>V: Execute pip commands
    V-->>P: Installation result
    P-->>T: Continue to notebook execution
```

The framework scans the notebook for cells containing pip installation commands, extracts them, and executes them in the notebook's dedicated virtual environment. This ensures that all dependencies are correctly installed before the notebook is executed.

Sources:
- [python/test_notebooks/notebook_tests.py:57-85]()
- [python/test_notebooks/notebook_tests.py:124-126]()

## Notebook Execution Process

Once dependencies are installed, notebooks are executed using the papermill library, which runs each cell and captures outputs.

```mermaid
flowchart TD
    A["run_notebook_test()"] --> B["Activate Virtual Environment"]
    B --> C["Upgrade pip"]
    C --> D["Execute Notebook with papermill"]
    D --> E["Check for Exceptions"]
    E --> F1["Success: Print message"]
    E --> F2["Failure: Raise exception"]
```

The execution process:
1. Activates the notebook's dedicated virtual environment
2. Upgrades pip to ensure compatibility with modern packages
3. Executes the notebook using papermill
4. Captures and reports any errors during execution

This process is parameterized using pytest to run for each notebook in the repository, excluding those in the skip list.

Sources:
- [python/test_notebooks/notebook_tests.py:87-106]()
- [python/test_notebooks/notebook_tests.py:109-110]()

## Skip List Management

Not all notebooks in the repository are suitable for automated testing. The framework maintains a skip list of notebooks to exclude:

| Skip Reason | Example Notebooks |
|-------------|-------------------|
| Requires API keys | `Writing_to_WhyLabs.ipynb`, `Logging_with_Debug_Events.ipynb` |
| Downloads external data | `Embeddings_Distance_Logging.ipynb`, `whylogs_Audio_examples.ipynb` |
| Contains long sleeps | `LocalStore_with_Constraints.ipynb` |
| Requires user input | `Monitoring_Embeddings.ipynb` |
| Resource-intensive | `KS_Profiling.ipynb` |
| External integrations | `BigQuery_Example.ipynb`, `Kafka_Example.ipynb` |

The skip list is defined as a Python list in the notebook_tests.py file and is used to filter notebooks during the discovery phase.

Sources:
- [python/test_notebooks/notebook_tests.py:13-46]()
- [python/test_notebooks/notebook_tests.py:50-53]()

## Example Notebook Categories

The whylogs repository contains numerous example notebooks that demonstrate different functionalities. These examples are organized into categories and verified through the testing framework:

| Category | Description | Example Notebooks |
|----------|-------------|-------------------|
| Basic Examples | Core functionality | Getting Started, Visualizing Profiles, Schema Configuration |
| Integrations | External systems | Apache Spark, BigQuery, Kafka, MLflow |
| Advanced Examples | Complex use cases | Streaming Data, Custom Metrics, Image Logging |
| Experimental | Emerging features | Embeddings, NLP Summarization, Audio Monitoring |
| Tutorials | End-to-end walkthroughs | Monitoring Embeddings, Data Validation |

The testing framework helps ensure that these examples continue to work as the codebase evolves, providing reliable documentation and demonstrations for users.

Sources:
- [python/examples/README.md:6-96]()
- [python/examples/tutorials/Monitoring_Embeddings.ipynb:17-59]()

## Testing Workflow Integration

The notebook testing framework integrates with the repository's overall testing workflow, which likely includes unit tests, integration tests, and other validation mechanisms.

```mermaid
flowchart TD
    A["CI/CD Pipeline"] --> B["Unit Tests"]
    A --> C["Integration Tests"]
    A --> D["Notebook Tests"]
    
    D --> E["Discover Notebooks"]
    E --> F["Filter Using Skip List"]
    F --> G["Create Isolated Environments"]
    G --> H["Install Dependencies"]
    H --> I["Execute Notebooks"]
    I --> J["Report Results"]
    
    J --> K["All Tests Pass"]
    J --> L["Test Failures"]
    
    L --> M["Debug Failed Notebooks"]
    K --> N["Merge Changes"]
```

This integration ensures that example notebooks are treated as first-class citizens in the testing process, preventing regressions that could affect user experience with examples and tutorials.

Sources:
- [python/test_notebooks/notebook_tests.py:1-131]()
- [python/examples/README.md:1-127]()

## Special Testing Considerations

Some notebooks require special handling due to their complexity or external dependencies:

1. **Integration Examples**: Notebooks like Kafka_Example.ipynb require external services, which are typically skipped in automated testing.

2. **Long-Running Examples**: Some examples perform computationally intensive operations and may be skipped to keep test times reasonable.

3. **Interactive Examples**: Notebooks that require user input, such as those using WhyLabs API keys, are typically excluded from automated testing.

4. **Data-Dependent Examples**: Notebooks that download large datasets are often skipped to avoid network dependencies.

These special cases are handled via the skip list, but may also be tested manually or in separate CI/CD jobs when appropriate.

Sources:
- [python/test_notebooks/notebook_tests.py:13-46]()
- [python/examples/integrations/kafka-example/Kafka_Example.ipynb:15-37]()
- [python/examples/tutorials/Monitoring_Embeddings.ipynb:86-108]()

## Testing Future-Facing Examples

The whylogs repository includes experimental features and notebooks that demonstrate emerging capabilities. The testing framework helps ensure these examples remain functional even as the experimental features evolve.

Some examples include:
- Condition Validator UDFs
- Embedding Distance Logging
- Custom Performance Metrics

For these experimental notebooks, the testing framework provides an early warning system for breaking changes, helping maintain the quality of examples even for cutting-edge features.

Sources:
- [python/examples/experimental/Condition_Validator_UDF.ipynb:15-23]()
- [python/examples/advanced/Basics_of_Custom_Performance_Metrics.ipynb:48-56]()

## Conclusion

The whylogs testing framework, particularly its notebook testing capabilities, plays a critical role in maintaining the quality and reliability of the codebase and its examples. By automating the testing of Jupyter notebooks with proper isolation and dependency management, the framework ensures that the extensive collection of examples and tutorials continues to work correctly as the library evolves.

This approach to testing provides several benefits:
- Ensures documentation accuracy through working examples
- Catches regressions early in the development process
- Validates examples across different environments and configurations
- Provides confidence for users relying on example notebooks

For information about the broader CI/CD pipeline used in the whylogs repository, see [CI/CD Pipeline](#8.3).

---

# Page: Examples and Tutorials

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

# Page: Basic Examples

# Basic Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/DEVELOPMENT.md](.github/DEVELOPMENT.md)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [python/README.md](python/README.md)
- [python/docs/features/writing.md](python/docs/features/writing.md)
- [python/docs/glossary.md](python/docs/glossary.md)
- [python/docs/support/faqs.md](python/docs/support/faqs.md)
- [python/docs/support/usage_statistics.rst](python/docs/support/usage_statistics.rst)
- [python/examples/advanced/Log_Rotation_for_Streaming_Data/Streaming_Data_with_Log_Rotation.ipynb](python/examples/advanced/Log_Rotation_for_Streaming_Data/Streaming_Data_with_Log_Rotation.ipynb)
- [python/examples/basic/Getting_Started.ipynb](python/examples/basic/Getting_Started.ipynb)
- [python/examples/basic/Inspecting_Profiles.ipynb](python/examples/basic/Inspecting_Profiles.ipynb)
- [python/examples/basic/Logging_Different_Data.ipynb](python/examples/basic/Logging_Different_Data.ipynb)
- [python/examples/basic/Merging_Profiles.ipynb](python/examples/basic/Merging_Profiles.ipynb)
- [python/examples/basic/Notebook_Profile_Visualizer.ipynb](python/examples/basic/Notebook_Profile_Visualizer.ipynb)
- [python/examples/integrations/Mlflow_Logging.ipynb](python/examples/integrations/Mlflow_Logging.ipynb)
- [python/examples/integrations/Pyspark_Profiling.ipynb](python/examples/integrations/Pyspark_Profiling.ipynb)

</details>



This page provides a practical introduction to the fundamental usage patterns of whylogs. It covers how to install whylogs, profile different types of data, interact with profiles, and visualize the results. For more advanced usage patterns and integration examples, see [Advanced Use Cases](#9.2) and [Integration Examples](#9.3).

## Installation and Setup

Installing whylogs is straightforward using the pip package manager:

```bash
pip install whylogs
```

For visualization capabilities, install with the additional visualization package:

```bash
pip install "whylogs[viz]"
```

System requirements:
- Python 3.7+ up to Python 3.10
- Compatible with Windows, Linux x86_64, and MacOS 10+

Sources: [python/README.md:61-75](), [python/examples/basic/Getting_Started.ipynb:61-89]()

## Basic Data Profiling

The core functionality of whylogs is to create statistical profiles of your data. Let's look at the basic profiling workflow.

### Profiling a Pandas DataFrame

The simplest way to profile data is using the `log()` function:

```python
import whylogs as why
import pandas as pd

# Create or load a dataframe
df = pd.DataFrame({
    "animal": ["cat", "hawk", "snake", "cat"],
    "legs": [4, 2, 0, 4],
    "weight": [4.3, 1.8, 1.3, 4.1],
})

# Log the data to create a profile
results = why.log(df)

# Get the profile object
profile = results.profile()
```

Sources: [python/examples/basic/Getting_Started.ipynb:106-144]()

### Diagram: Basic Profiling Workflow

```mermaid
flowchart LR
    Data["Input Data"] --> Log["why.log()"]
    Log --> Results["ResultSet"]
    Results --> Profile["profile()"]
    Profile --> ProfileView["view()"]
    ProfileView --> Analysis["Analyze and Visualize"]
    Profile --> Writer["write()"]
    Writer --> Storage["Storage (Local, Cloud, WhyLabs)"]
```

Sources: [python/examples/basic/Getting_Started.ipynb:141-144](), [python/examples/basic/Getting_Started.ipynb:358-361](), [python/examples/basic/Getting_Started.ipynb:397-398]()

### Profiling Other Data Types

whylogs can profile various types of data:

| Data Type | Method | Example |
|-----------|--------|---------|
| Pandas DataFrame | `why.log(df)` | `why.log(pandas=df)` |
| Dictionary | `why.log(dict_obj)` | `why.log({"key": "value"})` |
| List | `why.log(list_obj)` | `why.log([1, 2, 3])` |

Sources: [python/examples/basic/Logging_Different_Data.ipynb:449-454](), [python/README.md:67-74]()

## Understanding Profiles

After profiling data, you can analyze the information captured in the profile.

### Viewing Profile Statistics

To explore the profile's statistics, create a view and convert it to a pandas DataFrame:

```python
# Generate a profile view
prof_view = profile.view()

# Convert to pandas DataFrame for easy exploration
prof_df = prof_view.to_pandas()
```

The resulting DataFrame includes detailed metrics for each column in your data:

1. **Count statistics**: Number of samples (`counts/n`), null values (`counts/null`)
2. **Type inferences**: Data types detected (`types/integral`, `types/fractional`, `types/string`, etc.)
3. **Distribution statistics**: Mean, standard deviation, min, max, quantiles
4. **Cardinality estimations**: Approximate number of unique values
5. **Frequent items**: Most common values and their frequencies

Sources: [python/examples/basic/Getting_Started.ipynb:358-361](), [python/examples/basic/Inspecting_Profiles.ipynb:130-137]()

### Diagram: Profile Components and Metrics

```mermaid
classDiagram
    class DatasetProfile {
        +columns
        +view()
        +merge()
    }
    
    class ColumnProfile {
        +metrics
        +get_metric()
    }
    
    class Metric {
        +namespace
        +components
    }
    
    class MetricComponent {
        +value
        +update()
    }
    
    DatasetProfile "1" --> "*" ColumnProfile: contains
    ColumnProfile "1" --> "*" Metric: tracks
    Metric "1" --> "*" MetricComponent: consists of
    
    class MetricTypes {
        <<enumeration>>
        Counts
        Types
        Distribution
        Cardinality
        FrequentItems
    }
    
    Metric -- MetricTypes
```

Sources: [python/examples/basic/Getting_Started.ipynb:358-375](), [python/examples/basic/Inspecting_Profiles.ipynb:117-137]()

## Writing and Reading Profiles

Profiles can be saved to disk for later use:

```python
# Write profile to disk
why.write(profile, "profile.bin")

# Read profile from disk
loaded_prof_view = why.read("profile.bin")
```

Note that `write()` expects a profile object, while `read()` returns a profile view.

Sources: [python/examples/basic/Getting_Started.ipynb:397-428]()

## Visualizing Profiles

For in-depth analysis, whylogs provides visualization capabilities through the `NotebookProfileVisualizer`.

### Profile Summary

To generate a summary of a single profile:

```python
from whylogs.viz import NotebookProfileVisualizer

# Initialize the visualizer with your profile view
visualization = NotebookProfileVisualizer()
visualization.set_profiles(target_profile_view=prof_view)

# Generate a summary report
visualization.profile_summary()
```

Sources: [python/examples/basic/Notebook_Profile_Visualizer.ipynb:393-396](), [python/examples/basic/Notebook_Profile_Visualizer.ipynb:411-423]()

### Comparing Profiles and Detecting Drift

To compare two profiles and detect data drift:

```python
# Set both target and reference profiles
visualization.set_profiles(
    target_profile_view=target_prof_view, 
    reference_profile_view=reference_prof_view
)

# Generate a drift report
visualization.summary_drift_report()
```

This visualization helps identify changes in data distributions between profiles.

Sources: [python/examples/basic/Notebook_Profile_Visualizer.ipynb:393-396](), [python/examples/basic/Notebook_Profile_Visualizer.ipynb:205-208]()

### Diagram: Profile Visualization Pipeline

```mermaid
flowchart TD
    TargetData["Target Dataset"] --> TargetProfile["Target Profile"]
    ReferenceData["Reference Dataset"] --> ReferenceProfile["Reference Profile"]
    
    TargetProfile --> TargetView["Target Profile View"]
    ReferenceProfile --> ReferenceView["Reference Profile View"]
    
    TargetView --> Visualizer["NotebookProfileVisualizer"]
    ReferenceView --> Visualizer
    
    Visualizer --> SummaryReport["profile_summary()"]
    Visualizer --> DriftReport["summary_drift_report()"]
    Visualizer --> HistogramChart["distribution_chart()"]
    
    SummaryReport --> Analysis["Analysis & Monitoring"]
    DriftReport --> Analysis
    HistogramChart --> Analysis
```

Sources: [python/examples/basic/Notebook_Profile_Visualizer.ipynb:393-396](), [python/examples/basic/Notebook_Profile_Visualizer.ipynb:393-423]()

## A Complete Example

Here's a complete example workflow for profiling a dataset:

```python
import whylogs as why
import pandas as pd

# Load data
data = {
    "animal": ["cat", "hawk", "snake", "cat"],
    "legs": [4, 2, 0, 4],
    "weight": [4.3, 1.8, 1.3, 4.1],
}
df = pd.DataFrame(data)

# Profile the data
results = why.log(df)
profile = results.profile()

# Analyze profile statistics
prof_view = profile.view()
prof_df = prof_view.to_pandas()
print(prof_df)

# Save the profile
why.write(profile, "profile.bin")

# Load the profile later
loaded_prof_view = why.read("profile.bin")
```

Sources: [python/examples/basic/Getting_Started.ipynb:106-428]()

## Next Steps

After mastering these basic examples, you can explore more advanced features of whylogs:

1. **Schema Configuration**: Configure which metrics to track based on data types
2. **Data Constraints**: Set constraints to validate data quality
3. **Integration with other tools**: MLflow, PySpark, AWS S3, etc.
4. **Rolling Loggers**: Profile streaming data with time-based log rotation
5. **WhyLabs Integration**: Send profiles to WhyLabs for monitoring

For these topics, see [Advanced Use Cases](#9.2) and [Integration Examples](#9.3).

Sources: [python/examples/basic/Getting_Started.ipynb:456-472](), [python/README.md:227-242]()

---

# Page: Advanced Use Cases

# Advanced Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/docs/examples.md](python/docs/examples.md)
- [python/examples/README.md](python/examples/README.md)
- [python/examples/advanced/Basics_of_Custom_Performance_Metrics.ipynb](python/examples/advanced/Basics_of_Custom_Performance_Metrics.ipynb)
- [python/examples/advanced/Transaction_Examples.ipynb](python/examples/advanced/Transaction_Examples.ipynb)
- [python/examples/experimental/Condition_Validator_UDF.ipynb](python/examples/experimental/Condition_Validator_UDF.ipynb)
- [python/examples/integrations/kafka-example/Kafka_Example.ipynb](python/examples/integrations/kafka-example/Kafka_Example.ipynb)
- [python/examples/integrations/kafka-example/docker-compose.yaml](python/examples/integrations/kafka-example/docker-compose.yaml)
- [python/examples/tutorials/Monitoring_Embeddings.ipynb](python/examples/tutorials/Monitoring_Embeddings.ipynb)
- [python/test_notebooks/notebook_tests.py](python/test_notebooks/notebook_tests.py)

</details>



## Purpose and Scope

This document demonstrates sophisticated usage patterns of whylogs that go beyond basic profiling. While basic profiling can be accomplished with simple `why.log()` calls, advanced use cases involve specialized data types, integration with external systems, and complex monitoring requirements. We'll explore how to leverage whylogs for high-dimensional data, streaming applications, transaction processing, and more.

For basic examples and getting started, see [Basic Examples](#9.1). For integration with other systems, see [Integration Examples](#9.3).

## Monitoring Embeddings and Text Data

Machine learning applications frequently work with embeddings (high-dimensional vector representations) and text data, which present unique monitoring challenges due to their dimensionality and complexity.

### Text Data Monitoring

whylogs provides specialized metrics for text data:

```mermaid
flowchart TD
    A["Text Data Input"] --> B["Tokenization"]
    B --> C["Token Metrics\n(BagOfWordsMetric)"]
    B --> D["String Metrics\n(UnicodeRangeMetric)"]
    C --> E["Dataset Profile"]
    D --> E
    E --> F["Drift Detection"]
    E --> G["Visualization"]
    E --> H["WhyLabs Platform"]
```

To set up text monitoring, you need to configure specialized metrics:

```python
from whylogs.experimental.extras.nlp_metric import BagOfWordsMetric
from whylogs.core.resolvers import ResolverSpec, MetricSpec, STANDARD_RESOLVER
from whylogs.core.schema import DeclarativeSchema

tokens_resolver = ResolverSpec(column_name="document_tokens", 
                              metrics=[MetricSpec(BagOfWordsMetric)])
token_schema = DeclarativeSchema(STANDARD_RESOLVER+[tokens_resolver])

# Log tokens with custom schema
tokens_df = pd.DataFrame({"document_tokens": documents_tokens})
tokens_profile = why.log(tokens_df, schema=token_schema)
```

This configuration allows tracking of token distributions, frequency of terms, and document length statistics.

### Embedding Monitoring

Monitoring embeddings directly is challenging due to their high dimensionality. Instead, whylogs monitors distances to reference points:

```mermaid
flowchart TD
    A["Raw Data"] --> B["Embedding Model"]
    B --> C["Embeddings\n(High-Dimensional Vectors)"]
    C --> D["Reference Selection\n(PCACentroidsSelector)"]
    C --> E["Distance Calculation"]
    D --> E
    E --> F["EmbeddingMetric"]
    F --> G["Dataset Profile"]
    G --> H["Drift Detection"]
    G --> I["WhyLabs Dashboard"]
```

Implementation example:

```python
from whylogs.experimental.extras.embedding_metric import (
    DistanceFunction, EmbeddingConfig, EmbeddingMetric
)
from whylogs.experimental.preprocess.embeddings.selectors import PCACentroidsSelector

# Calculate reference embeddings
references, labels = PCACentroidsSelector(n_components=20).calculate_references(
    vectors_train, train_targets)
ref_labels = [target_names[x] for x in labels]

# Configure embedding metric
config = EmbeddingConfig(
    references=references,
    labels=ref_labels,
    distance_fn=DistanceFunction.cosine,
)

# Create schema with embedding metric
embeddings_resolver = ResolverSpec(
    column_name="embeddings", 
    metrics=[MetricSpec(EmbeddingMetric, config)]
)
embedding_schema = DeclarativeSchema(STANDARD_RESOLVER+[embeddings_resolver])

# Log embeddings
profile = why.log({"embeddings": vectors}, schema=embedding_schema)
```

This approach enables drift detection for text classifiers by monitoring both input embeddings and output predictions.

Sources:
- [python/examples/tutorials/Monitoring_Embeddings.ipynb:133-142]()
- [python/examples/tutorials/Monitoring_Embeddings.ipynb:251-273]()
- [python/examples/tutorials/Monitoring_Embeddings.ipynb:544-574]()

## Streaming Data with Kafka

For real-time applications, whylogs can integrate with Kafka to process streaming data:

```mermaid
flowchart TD
    A["Producer"] --> B["Kafka Topic"]
    B --> C["Kafka Consumer"]
    C --> D["Data Transformation"]
    D --> E["whylogs Rolling Logger"]
    E --> F["Profile Generation"]
    F --> G["Local Storage"]
    F --> H["WhyLabs Platform"]
    
    subgraph "whylogs Integration"
        C
        D
        E
        F
    end
```

Implementation:

```python
import whylogs as why
from kafka import KafkaConsumer, TopicPartition
import json
import pandas as pd

# Set up Kafka consumer
consumer = KafkaConsumer(
    bootstrap_servers='localhost:9092', 
    value_deserializer=lambda x: json.loads(x.decode('utf-8'))
)
consumer.assign([TopicPartition('whylogs-stream', 0)])
consumer.seek_to_beginning()

# Profile streaming data with rolling logger
with why.logger(mode="rolling", interval=5, when="M", 
                base_name="whylogs-kafka") as logger:
    logger.append_writer("local", base_dir="profiles")
    
    while True:
        record = consumer.poll(timeout_ms=500, max_records=100)
        
        for k, v in record.items():
            df = pd.DataFrame([row.value for row in v])
            logger.log(df)
            
            # Break condition if needed
            if some_condition:
                break
```

The rolling logger automatically rotates logs based on time intervals, creating separate profiles that can later be merged for analysis.

After profiling, you can merge multiple profiles to get an aggregate view:

```python
# Load profiles
profiles_list = [why.read(profile).view() for profile in profiles_binaries]

# Merge profiles
from functools import reduce
merged_profile = reduce((lambda x, y: x.merge(y)), profiles_list)
```

Sources:
- [python/examples/integrations/kafka-example/Kafka_Example.ipynb:75-85]()
- [python/examples/integrations/kafka-example/Kafka_Example.ipynb:157-185]()
- [python/examples/integrations/kafka-example/Kafka_Example.ipynb:193-212]()

## Transaction-Based Operations

Transactions allow grouping multiple profile uploads into a single atomic operation, optimizing uploads to WhyLabs and ensuring data consistency:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Writer as "WhyLabsTransactionWriter"
    participant API as "WhyLabs API"
    
    App->>Writer: start_transaction()
    Writer->>API: Create Transaction
    API-->>Writer: Return Transaction ID
    
    loop For Each Profile
        App->>Writer: write(profile)
        Writer->>API: Add to Transaction
    end
    
    App->>Writer: commit_transaction()
    Writer->>API: Commit Transaction
    API-->>Writer: Confirm Commit
    Writer-->>App: Return Result
```

Implementation example:

```python
from whylogs.api.writer.whylabs import WhyLabsWriter
from whylogs.api.writer.whylabs_transaction_writer import WhyLabsTransactionWriter
import whylogs as why
from datetime import datetime, timedelta

# Create transaction writer
writer = WhyLabsTransactionWriter()

# Start transaction
writer.start_transaction()

# Log and write multiple profiles
for day, batch_df in enumerate(daily_batches):
    # Create timestamp for each batch
    dataset_timestamp = datetime.now() - timedelta(days=day)
    
    # Log data
    profile = why.log(batch_df)
    profile.set_dataset_timestamp(dataset_timestamp)
    
    # Write to transaction
    writer.write(file=profile.view())

# Commit all profiles as a batch
writer.commit_transaction()
```

Benefits of using transactions:
- Reduced API calls for multiple profile uploads
- Atomic operations (all profiles are committed or none)
- Logical grouping of related profiles
- Better error handling with transaction rollback

Sources:
- [python/examples/advanced/Transaction_Examples.ipynb:20-21]()
- [python/examples/advanced/Transaction_Examples.ipynb:40-51]()

## Custom Performance Metrics

For domain-specific monitoring needs, you can create custom performance metrics that appear alongside standard metrics in the WhyLabs platform:

```mermaid
flowchart TD
    A["Application Data"] --> B["whylogs.log()"]
    B --> C["Standard Metrics"]
    B --> D["Custom Metrics"]
    C --> E["Dataset Profile"]
    D --> E
    E --> F["WhyLabsWriter"]
    F --> G["tag_custom_performance_column()"]
    F --> H["WhyLabs Platform"]
    H --> I["Performance Dashboard"]
    H --> J["Drift Detection"]
```

Implementation:

```python
from whylogs.api.writer.whylabs import WhyLabsWriter
import whylogs as why

# Define your custom metric
perf_metric_name = "custom_f1"

# Log the metric value
results = why.log({perf_metric_name: 0.875})

# Write to WhyLabs
writer = WhyLabsWriter()
writer.write(results.view())

# Tag as a performance metric
writer.tag_custom_performance_column(column=perf_metric_name)
```

Custom performance metrics allow you to:
- Track domain-specific KPIs
- Use WhyLabs features like Segment Analysis with your metrics
- Monitor custom metric drift over time
- Compare performance across different segments

Sources:
- [python/examples/advanced/Basics_of_Custom_Performance_Metrics.ipynb:48-51]()
- [python/examples/advanced/Basics_of_Custom_Performance_Metrics.ipynb:82-99]()

## Advanced Validation with Condition Validators

Condition validators provide real-time data validation capabilities that can trigger actions when conditions fail:

```mermaid
flowchart TD
    A["Input Data"] --> B["UDF Processing"]
    B --> C["Derived Columns"]
    A --> D["Condition Validators"]
    C --> D
    D --> E["Validation Success"]
    D --> F["Validation Failure"]
    F --> G["Action Trigger\n(Alerts, Logging)"]
    D --> H["Profile with Failed Samples"]
    H --> I["WhyLabs Platform"]
```

Implementation with User-Defined Functions (UDFs):

```python
from typing import Any
from whylogs.experimental.core.validators import condition_validator
from whylogs.experimental.core.udf_schema import udf_schema, register_dataset_udf
import whylogs as why
import pandas as pd

# Define an action for failed validations
def do_something_important(validator_name, condition_name, value, column_id=None):
    print(f"Validator: {validator_name}\n    Condition {condition_name} failed for value {value}")

# Define a condition validator
@condition_validator(["col1"], condition_name="less_than_four", 
                    actions=[do_something_important])
def lt_4(x):
    return x < 4

# Define a UDF to create derived features
@register_dataset_udf(["col1"])
def add5(x):
    return [val + 5 for val in x["col1"]]

# Create schema with UDFs and validators
schema = udf_schema()

# Log data with validation
profile = why.log(data, schema=schema)

# Access samples of failed validations
failed_samples = schema.validators["col1"][0].get_samples()
```

This pattern enables complex validation logic with:
- Custom validation functions
- Derived features through UDFs
- Triggered actions on validation failures
- Sampling of failed data points for debugging

Sources:
- [python/examples/experimental/Condition_Validator_UDF.ipynb:66-85]()
- [python/examples/experimental/Condition_Validator_UDF.ipynb:98-142]()
- [python/examples/experimental/Condition_Validator_UDF.ipynb:176-200]()

## Additional Advanced Use Cases

The whylogs repository contains many more advanced examples that are worth exploring:

| Advanced Pattern | Description | Example Notebook |
|------------------|-------------|------------------|
| Data Segmentation | Profile data across different dimensions | `Segments.ipynb` |
| Drift Algorithm Configuration | Customize drift detection algorithms | `Drift_Algorithm_Configuration.ipynb` |
| PySpark Integration | Profile big data with Apache Spark | `Pyspark_Profiling.ipynb` |
| Log Rotation for Streaming | Generate profiles at fixed intervals | `Streaming_Data_with_Log_Rotation.ipynb` |
| Image Logging | Monitor image properties and EXIF data | `Image_Logging.ipynb` |
| Custom Metrics | Create your own metrics and components | `Custom_Metrics.ipynb` |

For a complete list of available examples, refer to the [examples directory](python/examples/README.md).

Sources:
- [python/examples/README.md:76-92]()
- [python/test_notebooks/notebook_tests.py:13-47]()

---

# Page: Integration Examples

# Integration Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/docs/examples.md](python/docs/examples.md)
- [python/examples/README.md](python/examples/README.md)
- [python/examples/advanced/Basics_of_Custom_Performance_Metrics.ipynb](python/examples/advanced/Basics_of_Custom_Performance_Metrics.ipynb)
- [python/examples/advanced/Transaction_Examples.ipynb](python/examples/advanced/Transaction_Examples.ipynb)
- [python/examples/experimental/Condition_Validator_UDF.ipynb](python/examples/experimental/Condition_Validator_UDF.ipynb)
- [python/examples/integrations/kafka-example/Kafka_Example.ipynb](python/examples/integrations/kafka-example/Kafka_Example.ipynb)
- [python/examples/integrations/kafka-example/docker-compose.yaml](python/examples/integrations/kafka-example/docker-compose.yaml)
- [python/examples/tutorials/Monitoring_Embeddings.ipynb](python/examples/tutorials/Monitoring_Embeddings.ipynb)
- [python/test_notebooks/notebook_tests.py](python/test_notebooks/notebook_tests.py)

</details>



This document provides an overview of how whylogs can be integrated with various systems, frameworks, and platforms to enhance data quality monitoring, model performance tracking, and ML observability. It details practical examples of integrations with data pipelines, storage solutions, model serving frameworks, and specialized platforms.

For more basic examples of whylogs usage, see [Basic Examples](#9.1). For advanced use cases beyond simple integrations, see [Advanced Use Cases](#9.2).

## Overview of Integration Architecture

whylogs offers multiple integration points that allow it to work seamlessly with different components of data and ML infrastructure. The diagram below illustrates the high-level integration architecture:

```mermaid
graph TD
    A["Data Sources"] --> B["whylogs Logger"]
    B --> C["DatasetProfiles"]
    C --> D["DatasetProfileViews"]
    
    D --> E["Writers"]
    E --> F["Local Storage"]
    E --> G["Cloud Storage (S3, GCS)"]
    E --> H["WhyLabs Platform"]
    
    B --> I["ML Frameworks Integration"]
    I --> J["MLflow"]
    I --> K["BentoML"]
    
    B --> L["Data Pipeline Integration"]
    L --> M["Spark"]
    L --> N["Kafka"]
    L --> O["BigQuery"]
    
    subgraph "Integration Flow"
        A
        B
        C
        D
        E
    end
```

Sources: python/examples/README.md

## Data Pipeline Integrations

### Apache Spark Integration

whylogs can be used to profile data in Apache Spark environments, allowing for distributed profiling of large datasets.

```mermaid
sequenceDiagram
    participant App as Spark Application
    participant Spark as Spark Executor
    participant WL as whylogs
    participant Prof as Profile
    
    App->>Spark: Process DataFrame
    Spark->>WL: collect_dataset_profile()
    WL->>Prof: Generate profile
    Prof->>App: Return DatasetProfileView
    App->>App: Write/Analyze profile
```

Key steps for Spark integration:
1. Import the whylogs Spark module
2. Apply the profiling function to your Spark DataFrame 
3. Collect and analyze the profile results

Sources: python/examples/README.md

### Kafka Integration

whylogs can consume and profile streaming data from Kafka topics.

```mermaid
sequenceDiagram
    participant P as Producer
    participant K as Kafka Topic
    participant C as Consumer
    participant WL as whylogs
    participant S as Storage
    
    P->>K: Send messages
    K->>C: Consume messages
    C->>WL: Log data (rolling mode)
    WL->>S: Write profiles
```

The Kafka integration example demonstrates:
1. Setting up a Kafka producer and consumer
2. Using whylogs in rolling mode to profile streaming data
3. Merging and analyzing profiles from streaming sources

Sources: python/examples/integrations/kafka-example/Kafka_Example.ipynb, python/examples/integrations/kafka-example/docker-compose.yaml

In the example [python/examples/integrations/kafka-example/Kafka_Example.ipynb](), a Docker Compose setup is used to create a local Kafka environment, then messages are consumed and profiled:

```python
with why.logger(mode="rolling", interval=5, when="M", base_name="whylogs-kafka") as logger:
    logger.append_writer("local", base_dir="profiles")
    while True:
        record = consumer.poll(timeout_ms=500, max_records=100, update_offsets=True)
        
        for k,v in record.items():
            df = pd.DataFrame([row.value for row in v])
            logger.log(df)
```

### BigQuery Integration

whylogs can profile data directly from Google BigQuery tables.

Key components:
1. Connect to BigQuery using credentials
2. Query data and profile the results
3. Analyze profiles for data quality monitoring

Sources: python/examples/README.md

## Framework and Model Serving Integrations

### MLflow Integration

whylogs integrates with MLflow to log profile information alongside model training metrics.

Key capabilities:
1. Log whylogs profiles as MLflow artifacts
2. Track data quality alongside model metrics
3. Enable data-aware model governance

Sources: python/examples/README.md

### Flask and FastAPI Integration

whylogs can be embedded in web services built with Flask or FastAPI to monitor production model inputs and outputs.

```mermaid
graph TD
    A["Client Request"] --> B["API Endpoint"]
    B --> C["Model Inference"]
    C --> D["Response"]
    
    B --> E["whylogs Logger"]
    C --> E
    E --> F["Profile Storage"]
    
    subgraph "Web Service"
        B
        C
        E
    end
```

Sources: python/examples/README.md

### BentoML Integration

For ML models served using BentoML, whylogs can be integrated to monitor model inputs and outputs.

Sources: python/examples/README.md

## Storage Integrations

whylogs profiles can be written to different storage systems through the writer interface.

### Local Storage

Profiles can be written to local storage for development or offline analysis.

```python
from whylogs.api.writer.local import LocalWriter

writer = LocalWriter("path/to/profiles")
writer.write(profile_view)
```

### Cloud Storage (S3, GCS)

whylogs profiles can be stored in cloud object storage systems like AWS S3 or Google Cloud Storage.

```mermaid
sequenceDiagram
    participant App as Application
    participant WL as whylogs
    participant Writer as Cloud Writer
    participant Storage as Cloud Storage
    
    App->>WL: Log data
    WL->>Writer: Write profile
    Writer->>Storage: Upload profile
    Storage-->>App: Confirmation
```

Sources: python/examples/README.md

## WhyLabs Integration

WhyLabs is a platform that enhances whylogs capabilities with visualization, alerting, and monitoring features.

### Basic WhyLabs Integration

```mermaid
sequenceDiagram
    participant App as Application
    participant WL as whylogs
    participant Writer as WhyLabsWriter
    participant WhyLabs as WhyLabs Platform
    
    App->>WL: Log data
    WL->>App: Return profile view
    App->>Writer: writer = WhyLabsWriter()
    App->>Writer: write(profile_view)
    Writer->>WhyLabs: Upload profile
    WhyLabs-->>App: Confirmation
```

Sources: python/examples/tutorials/Monitoring_Embeddings.ipynb

### Transaction-Based Uploads

For batch uploads, WhyLabs supports transaction-based profile uploads.

```mermaid
sequenceDiagram
    participant App as Application
    participant Writer as WhyLabsWriter
    participant WhyLabs as WhyLabs Platform
    
    App->>Writer: start_transaction()
    App->>Writer: write(profile1)
    App->>Writer: write(profile2)
    App->>Writer: commit_transaction()
    Writer->>WhyLabs: Upload profiles as batch
    WhyLabs-->>App: Confirmation
```

Example from [python/examples/advanced/Transaction_Examples.ipynb]():

```python
from whylogs.api.writer.whylabs import WhyLabsWriter
from whylogs.api.writer.whylabs_transaction_writer import WhyLabsTransactionWrirter

# Create transaction
writer = WhyLabsTransactionWrirter()
writer.start_transaction()

# Write multiple profiles
writer.write(profile1)
writer.write(profile2)

# Commit the transaction
writer.commit_transaction()
```

Sources: python/examples/advanced/Transaction_Examples.ipynb

## Advanced Integration Examples

### Monitoring Embeddings with NLP Models

whylogs can be used to monitor text embeddings in NLP applications, enabling monitoring of high-dimensional data.

```mermaid
flowchart TD
    A["Text Data"] --> B["Embedding Model"]
    B --> C["Vector Embeddings"]
    C --> D["whylogs"]
    D --> E["Distance Metrics"]
    D --> F["Token Distribution"]
    D --> G["WhyLabs Dashboard"]
    
    subgraph "Monitoring Components"
        E
        F
    end
```

The embedding monitoring example from [python/examples/tutorials/Monitoring_Embeddings.ipynb]() demonstrates:

1. Creating reference embeddings using PCA centroids
2. Calculating distance metrics between new embeddings and reference points
3. Monitoring token distributions
4. Tracking model performance metrics

This approach allows detecting when text data distribution shifts, which is particularly useful for:
- Detecting language changes (e.g., English to Spanish documents)
- Identifying topic drift in text corpora
- Monitoring performance degradation in NLP models

Sources: python/examples/tutorials/Monitoring_Embeddings.ipynb

### Custom Performance Metrics

whylogs can be extended to track custom performance metrics beyond standard classification or regression metrics.

Example from [python/examples/advanced/Basics_of_Custom_Performance_Metrics.ipynb]():

```python
perf_metric_name = "custom_f1"
results = why.log({perf_metric_name: 0.875})

writer = WhyLabsWriter()
writer.write(results.view())
writer.tag_custom_performance_column(column=perf_metric_name)
```

This allows custom metrics to appear in the WhyLabs Performance dashboard.

Sources: python/examples/advanced/Basics_of_Custom_Performance_Metrics.ipynb

### UDF-Based Condition Validators

Condition validators can be created using User-Defined Functions (UDFs) to perform custom validation on data.

Example from [python/examples/experimental/Condition_Validator_UDF.ipynb]():

```python
@condition_validator(["col1"], condition_name="less_than_four", actions=[do_something_important])
def lt_4(x):
    return x < 4

schema = udf_schema()
why.log(data, schema=schema).view()
```

This integration pattern allows:
1. Custom validation logic using Python functions
2. Triggered actions when conditions fail
3. Sampling of failing values for debugging

Sources: python/examples/experimental/Condition_Validator_UDF.ipynb

## Integration Best Practices

Based on the reviewed examples, here are some best practices for integrating whylogs:

1. **Use appropriate logger types**:
   - `TransientLogger` for one-time profiling
   - `TimedRollingLogger` for time-based profile rotation
   - `ProcessRollingLogger` for long-running processes

2. **Configure writers explicitly**:
   - Choose the right writer for your storage target
   - Set appropriate authentication for cloud storage

3. **Use schema configuration**:
   - Define custom schemas for specialized metrics
   - Configure column metrics based on data types

4. **Batch appropriately**:
   - Use transactions for batch uploads to WhyLabs
   - Consider data volume and processing frequency

5. **Handle specialized data types**:
   - Use appropriate metrics for embeddings, text, and images
   - Configure custom metrics for domain-specific needs

## Conclusion

whylogs offers flexible integration options with various data systems, ML frameworks, and storage platforms. By leveraging these integration patterns, data teams can implement comprehensive monitoring across their ML lifecycle, from data ingestion to model serving.

For more detailed examples, refer to the [whylogs GitHub repository](https://github.com/whylabs/whylogs) and the example notebooks in the `python/examples` directory.