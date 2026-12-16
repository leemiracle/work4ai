<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/weatherbench2 · page 2 Core Evaluation Framework · fetched 2026-11-24 -->

# Core Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/evaluate.py](scripts/evaluate.py)
- [scripts/evaluate_test.py](scripts/evaluate_test.py)
- [weatherbench2/evaluation.py](weatherbench2/evaluation.py)
- [weatherbench2/metrics.py](weatherbench2/metrics.py)
- [weatherbench2/metrics_test.py](weatherbench2/metrics_test.py)
- [weatherbench2/thresholds.py](weatherbench2/thresholds.py)

</details>



## Purpose and Scope

The Core Evaluation Framework forms the heart of WeatherBench2, providing a comprehensive system for evaluating weather forecast accuracy using standardized metrics and evaluation routines. This framework orchestrates the computation of 94+ meteorological metrics across diverse forecast types (deterministic, ensemble, probabilistic) and handles both in-memory and distributed evaluation workflows.

For detailed information about specific metric implementations, see [Metrics System](#2.1). For configuration management details, see [Configuration System](#2.3). For data processing workflows that prepare inputs for evaluation, see [Data Processing Pipeline](#3).

## System Architecture Overview

The Core Evaluation Framework consists of three primary components that work together to provide a complete evaluation solution:

**Core Evaluation Framework Architecture**
```mermaid
graph TB
    subgraph "Main Entry Points"
        A[scripts/evaluate.py]
        B[evaluation.evaluate_in_memory]
        C[evaluation.evaluate_with_beam]
    end
    
    subgraph "Evaluation Engine"
        D[evaluation.py]
        E[_metric_and_region_loop]
        F[open_forecast_and_truth_datasets]
        G[_EvaluateAllMetrics]
    end
    
    subgraph "Metrics System"
        H[metrics.py]
        I[Metric base class]
        J[EnsembleMetric]
        K[ThresholdMetric]
        L["94+ metric implementations"]
    end
    
    subgraph "Configuration Management"
        M[config.Eval]
        N[config.Data]
        O[config.Selection]
    end
    
    subgraph "Support Systems"
        P[thresholds.py]
        Q[regions.py]
        R[derived_variables.py]
    end
    
    A --> B
    A --> C
    B --> D
    C --> D
    D --> E
    D --> F
    E --> H
    F --> M
    F --> N
    H --> I
    I --> J
    I --> K
    I --> L
    E --> P
    E --> Q
    E --> R
    
    classDef entry fill:#e1f5fe
    classDef engine fill:#f3e5f5
    classDef metrics fill:#e8f5e8
    classDef config fill:#fff3e0
    
    class A,B,C entry
    class D,E,F,G engine
    class H,I,J,K,L metrics
    class M,N,O config
```

Sources: [weatherbench2/evaluation.py:15-829](), [scripts/evaluate.py:15-684](), [weatherbench2/metrics.py:15-2950]()

## Core Components

### Evaluation Orchestration

The evaluation framework provides two primary execution modes, both orchestrated through the main evaluation functions:

**Evaluation Execution Modes**
```mermaid
graph LR
    subgraph "Entry Point"
        A[scripts/evaluate.py]
    end
    
    subgraph "Execution Modes"
        B[evaluate_in_memory]
        C[evaluate_with_beam]
    end
    
    subgraph "Core Processing"
        D[_evaluate_all_metrics]
        E[_EvaluateAllMetrics]
        F[_metric_and_region_loop]
    end
    
    subgraph "Infrastructure"
        G["Apache Beam Pipeline"]
        H["Direct Memory Processing"]
        I["xarray-beam Integration"]
    end
    
    A --> B
    A --> C
    B --> D
    C --> E
    D --> F
    E --> F
    
    B --> H
    C --> G
    C --> I
    
    classDef entry fill:#e1f5fe
    classDef mode fill:#f3e5f5
    classDef process fill:#e8f5e8
    classDef infra fill:#fff3e0
    
    class A entry
    class B,C mode
    class D,E,F process
    class G,H,I infra
```

The `evaluate_in_memory` function [weatherbench2/evaluation.py:486-518]() provides a straightforward execution path for smaller datasets, while `evaluate_with_beam` [weatherbench2/evaluation.py:758-829]() enables distributed processing for large-scale evaluations using Apache Beam.

### Metric Computation Pipeline

The framework implements a standardized pipeline for metric computation that ensures consistent handling across all metric types:

**Metric Computation Flow**
```mermaid
graph TD
    subgraph "Input Processing"
        A["open_forecast_and_truth_datasets"]
        B["Data alignment & selection"]
        C["Derived variable computation"]
    end
    
    subgraph "Metric Loop Processing"
        D["_metric_and_region_loop"]
        E["For each metric in eval_config.metrics"]
        F["For each region in eval_config.regions"]
        G["metric.compute_chunk or metric.compute"]
    end
    
    subgraph "Output Processing"
        H["Result aggregation"]
        I["Spatial averaging"]
        J["Temporal averaging"]
        K["Save to NetCDF/Zarr"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    
    classDef input fill:#e1f5fe
    classDef process fill:#f3e5f5
    classDef output fill:#e8f5e8
    
    class A,B,C input
    class D,E,F,G process
    class H,I,J,K output
```

The central `_metric_and_region_loop` function [weatherbench2/evaluation.py:388-438]() orchestrates metric computation by iterating over all configured metrics and regions, ensuring each combination is evaluated consistently.

Sources: [weatherbench2/evaluation.py:388-438](), [weatherbench2/evaluation.py:296-365]()

### Configuration Integration

The framework relies heavily on configuration objects that define evaluation parameters and control the evaluation process:

| Configuration Class | Purpose | Key Attributes |
|---------------------|---------|----------------|
| `config.Eval` | Defines evaluation parameters | `metrics`, `regions`, `derived_variables`, `temporal_mean` |
| `config.Data` | Specifies data sources and selection | `paths`, `selection`, `by_init`, `rename_variables` |
| `config.Selection` | Controls data subsetting | `variables`, `levels`, `time_slice`, `lat_slice` |

The configuration system enables flexible evaluation setups, from simple deterministic metrics to complex ensemble and probabilistic evaluations with custom regions and derived variables.

Sources: [scripts/evaluate.py:316-342](), [weatherbench2/evaluation.py:296-365]()

## Evaluation Flow

### Data Loading and Preparation

The evaluation process begins with standardized data loading that ensures forecast and observation datasets are properly aligned:

```mermaid
graph TD
    subgraph "Data Sources"
        A["Forecast Zarr/NetCDF"]
        B["Observation Zarr/NetCDF"] 
        C["Climatology Data"]
    end
    
    subgraph "Loading Functions"
        D["open_source_files"]
        E["make_latitude_increasing"]
        F["_ensure_aligned_grid"]
        G["schema.apply_time_conventions"]
    end
    
    subgraph "Selection & Processing"
        H["_impose_data_selection"]
        I["_ensure_consistent_time_step_sizes"]
        J["_add_base_variables"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    
    classDef source fill:#e1f5fe
    classDef load fill:#f3e5f5
    classDef process fill:#e8f5e8
    
    class A,B,C source
    class D,E,F,G load
    class H,I,J process
```

The `open_forecast_and_truth_datasets` function [weatherbench2/evaluation.py:296-365]() coordinates this process, handling various data formats and conventions while ensuring spatial and temporal alignment between forecasts and observations.

### Metric Execution Strategy

The framework employs different execution strategies based on the evaluation mode and dataset size:

**Execution Strategy Selection**
```mermaid
graph TD
    A["Evaluation Request"]
    B{"Dataset Size & Mode"}
    
    C["In-Memory Execution"]
    D["Beam Pipeline Execution"]
    
    E["Single-threaded processing"]
    F["Dask-based chunking"]
    G["Distributed workers"]
    H["xarray-beam integration"]
    
    A --> B
    B -->|"Small datasets or use_beam=False"| C
    B -->|"Large datasets or use_beam=True"| D
    
    C --> E
    C --> F
    D --> G
    D --> H
    
    classDef decision fill:#fff3e0
    classDef mode fill:#f3e5f5
    classDef impl fill:#e8f5e8
    
    class A,B decision
    class C,D mode
    class E,F,G,H impl
```

The framework automatically handles chunking strategies and memory management, with the Beam-based approach enabling evaluation of datasets that exceed single-machine memory capacity.

Sources: [weatherbench2/evaluation.py:486-518](), [weatherbench2/evaluation.py:758-829]()

## Integration Points

### Apache Beam Integration

For large-scale evaluations, the framework integrates with Apache Beam through the `_EvaluateAllMetrics` transform class [weatherbench2/evaluation.py:556-756](). This integration provides:

- **Chunked Processing**: Data is processed in configurable chunks using `xbeam.DatasetToChunks`
- **Parallel Evaluation**: Multiple workers can process different temporal or spatial chunks simultaneously  
- **Temporal Aggregation**: Results are combined using `xbeam.Mean` with configurable fanout for efficiency
- **Flexible Output**: Support for both NetCDF and Zarr output formats

### Derived Variables Integration

The framework seamlessly integrates with the derived variables system [weatherbench2/derived_variables.py]() by:

1. Automatically adding base variables required for derived variable computation via `_add_base_variables` [weatherbench2/evaluation.py:233-256]()
2. Computing derived variables for both forecast and truth datasets within `_metric_and_region_loop` [weatherbench2/evaluation.py:402-405]()
3. Ensuring derived variables are available for all subsequent metric computations

### Threshold and Region Support

The framework provides built-in support for:

- **Probabilistic Thresholds**: Integration with `thresholds.py` for quantile-based and Gaussian threshold computation
- **Geographic Regions**: Support for predefined and custom regions through the regions system
- **Spatial Averaging**: Automatic application of latitude weighting and region masking

This integration enables sophisticated evaluation scenarios such as regional skill assessments and probabilistic forecast verification.

Sources: [weatherbench2/evaluation.py:233-256](), [weatherbench2/evaluation.py:402-405](), [scripts/evaluate.py:344-405]()

---

