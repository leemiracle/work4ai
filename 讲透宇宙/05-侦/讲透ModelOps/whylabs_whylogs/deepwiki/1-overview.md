<!-- source: DeepWiki mcp.deepwiki.com · repo whylabs/whylogs · page 1 Overview · fetched 2026-11-28 -->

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

