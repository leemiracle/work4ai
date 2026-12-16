# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-build.yml](.github/workflows/ci-build.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [README.md](README.md)
- [docs/assets/wb2-logo-wide.png](docs/assets/wb2-logo-wide.png)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/index.md](docs/source/index.md)
- [docs/source/submit.md](docs/source/submit.md)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [weatherbench2/__init__.py](weatherbench2/__init__.py)

</details>



WeatherBench2 is a comprehensive framework for evaluating and comparing weather forecasting models, including both traditional numerical weather prediction models and modern data-driven approaches. This document provides a high-level overview of the system architecture, main components, and key workflows.

For detailed information about specific evaluation metrics, see [Metrics System](#2.1). For data processing workflows, see [Data Processing Pipeline](#3). For installation and development setup, see [Installation and Development](#6).

## Purpose and Scope

WeatherBench2 serves as a standardized evaluation platform that enables:

- **Comparative evaluation** of weather forecasting models using over 94 different metrics
- **Scalable processing** of large weather datasets using Apache Beam for distributed computation
- **Standardized data formats** using Zarr and NetCDF with cloud-optimized storage
- **Reproducible benchmarks** through consistent evaluation protocols and publicly available datasets
- **Community collaboration** via open-source code and a public leaderboard website

The framework handles the complete evaluation pipeline from raw forecast data to final performance metrics and visualizations.

**Sources:** [README.md:11-26](), [docs/source/index.md:5-13](), [setup.py:15-68]()

## System Architecture

WeatherBench2 follows a modular architecture with distinct layers for evaluation, data processing, and infrastructure:

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["Command Line Scripts<br/>scripts/*.py"]
        WEB["WeatherBench Website<br/>Public Leaderboard"]
    end
    
    subgraph "Core Evaluation Engine"
        EVAL["evaluation.py<br/>EvaluationConfig"]
        METRICS["metrics.py<br/>Metric classes"]
        CONFIG["config.py<br/>Configuration system"]
    end
    
    subgraph "Data Processing Layer"
        DERIVED["derived_variables.py<br/>DerivedVariable classes"]
        SLICE["slice_dataset.py<br/>Dataset slicing"]
        REGRID["regrid.py<br/>Regridding pipeline"]
        CLIM["compute_climatology.py<br/>Climatology computation"]
    end
    
    subgraph "Processing Infrastructure"
        BEAM["Apache Beam<br/>Distributed processing"]
        XARRAY["xarray + xarray-beam<br/>Data manipulation"]
        STORAGE["Zarr/NetCDF<br/>Cloud storage"]
    end
    
    subgraph "Supporting Systems"
        VIZ["visualization.py<br/>Plotting functions"]
        UTILS["utils.py<br/>Helper functions"]
        REGIONS["regions.py<br/>Geographic regions"]
    end
    
    CLI --> EVAL
    CLI --> CONFIG
    EVAL --> METRICS
    EVAL --> DERIVED
    EVAL --> BEAM
    SLICE --> BEAM
    REGRID --> BEAM
    CLIM --> BEAM
    BEAM --> XARRAY
    XARRAY --> STORAGE
    EVAL --> VIZ
    METRICS --> REGIONS
    EVAL --> UTILS
```

**Sources:** [weatherbench2/evaluation.py:1-50](), [weatherbench2/metrics.py:1-100](), [scripts/evaluate.py:1-50](), [weatherbench2/config.py:1-50]()

## Core Components

### Evaluation Framework

The evaluation system is centered around the `evaluate.py` script which orchestrates the entire evaluation pipeline:

```mermaid
graph LR
    subgraph "Main Evaluation Pipeline"
        SCRIPT["scripts/evaluate.py<br/>main()"]
        CONFIG_CLS["config.py<br/>EvaluationConfig"]
        EVAL_CLS["evaluation.py<br/>evaluate_in_memory()<br/>evaluate_with_beam()"]
    end
    
    subgraph "Metric Computation"
        BASE["Metric base class<br/>compute()"]
        DET["Deterministic metrics<br/>MSE, MAE, ACC"]
        PROB["Probabilistic metrics<br/>CRPS, BrierScore"]
        ENS["Ensemble metrics<br/>EnsembleMetric"]
    end
    
    subgraph "Data Sources"
        FORECAST["Forecast data<br/>Zarr files"]
        OBS["Observation data<br/>Zarr files"]
        CLIMATOLOGY["Climatology data<br/>Reference baselines"]
    end
    
    SCRIPT --> CONFIG_CLS
    CONFIG_CLS --> EVAL_CLS
    EVAL_CLS --> BASE
    BASE --> DET
    BASE --> PROB
    BASE --> ENS
    EVAL_CLS --> FORECAST
    EVAL_CLS --> OBS
    EVAL_CLS --> CLIMATOLOGY
```

**Sources:** [scripts/evaluate.py:1-200](), [weatherbench2/evaluation.py:1-100](), [weatherbench2/metrics.py:1-200]()

### Data Processing Infrastructure

WeatherBench2 supports both small-scale in-memory processing and large-scale distributed processing:

| Processing Mode | Use Case | Key Components |
|---|---|---|
| **In-memory** | Small datasets, development | `evaluate_in_memory()`, local xarray operations |
| **Apache Beam** | Large datasets, production | `evaluate_with_beam()`, distributed computation |
| **Cloud-native** | Scalable storage | Zarr format, GCS integration |

The system automatically selects the appropriate processing mode based on dataset size and available resources.

**Sources:** [weatherbench2/evaluation.py:50-150](), [setup.py:18-29]()

## Key Workflows

### Standard Evaluation Workflow

```mermaid
flowchart TD
    START["Input: Forecast + Observation data"]
    PREPROCESS["Data Preprocessing<br/>slice_dataset.py<br/>regrid.py"]
    DERIVE["Compute Derived Variables<br/>derived_variables.py"]
    EVALUATE["Run Evaluation<br/>evaluate.py"]
    METRICS["Compute Metrics<br/>metrics.py classes"]
    OUTPUT["Output Results<br/>NetCDF/Zarr files"]
    VISUALIZE["Generate Visualizations<br/>visualization.py"]
    
    START --> PREPROCESS
    PREPROCESS --> DERIVE
    DERIVE --> EVALUATE
    EVALUATE --> METRICS
    METRICS --> OUTPUT
    OUTPUT --> VISUALIZE
    
    EVALUATE -.->|"Large datasets"| BEAM_PROC["Apache Beam<br/>Distributed processing"]
    EVALUATE -.->|"Small datasets"| LOCAL_PROC["In-memory<br/>Local processing"]
```

**Sources:** [scripts/evaluate.py:1-100](), [scripts/slice_dataset.py:1-50](), [scripts/regrid.py:1-50]()

### Configuration System

WeatherBench2 uses a dataclass-based configuration system that provides type safety and clear parameter definitions:

- **`EvaluationConfig`**: Main configuration for evaluation runs
- **`Selection`**: Defines which variables, regions, and time periods to evaluate
- **`Data`**: Specifies input data paths and formats  
- **`Paths`**: Output directory structure
- **`Eval`**: Evaluation-specific parameters

**Sources:** [weatherbench2/config.py:1-200]()

## Technology Stack

WeatherBench2 is built on a modern Python data science stack:

| Component | Technology | Purpose |
|---|---|---|
| **Data manipulation** | xarray, xarray-beam | Multi-dimensional array operations |
| **Distributed computing** | Apache Beam | Scalable data processing |
| **Storage formats** | Zarr, NetCDF | Cloud-optimized scientific data |
| **Scientific computing** | NumPy, SciPy, JAX | Mathematical operations |
| **Machine learning** | scikit-learn | Statistical metrics |
| **Visualization** | matplotlib | Plotting and charts |
| **Cloud integration** | gcsfs, Apache Beam[gcp] | Google Cloud Platform support |

**Sources:** [setup.py:18-50](), [.github/workflows/ci-build.yml:40-50]()

## Installation and Basic Usage

WeatherBench2 can be installed directly from the GitHub repository:

```bash
git clone https://github.com/google-research/weatherbench2.git
cd weatherbench2
pip install .
```

For distributed processing on Google Cloud Platform:
```bash
pip install .[gcp]
```

The primary entry point is the evaluation script:
```bash
python scripts/evaluate.py --config_path=path/to/config.py
```

**Sources:** [README.md:19-42](), [docs/source/index.md:17-42](), [setup.py:52-68]()

---

# Page: Core Evaluation Framework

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

# Page: Metrics System

# Metrics System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [weatherbench2/metrics.py](weatherbench2/metrics.py)
- [weatherbench2/metrics_test.py](weatherbench2/metrics_test.py)
- [weatherbench2/thresholds.py](weatherbench2/thresholds.py)

</details>



The Metrics System provides the comprehensive evaluation framework for weather forecasting models in WeatherBench2. It implements over 90 metric classes covering deterministic, probabilistic, ensemble, and specialized evaluation methods. This system handles spatial averaging, temporal aggregation, and statistical computations required for rigorous forecast evaluation.

For information about the evaluation pipeline that orchestrates these metrics, see [Evaluation Engine](#2.2). For data processing before evaluation, see [Data Processing Pipeline](#3).

## Architecture Overview

The metrics system follows a hierarchical class structure with specialized metrics inheriting from base classes that provide common functionality like spatial averaging and temporal aggregation.

```mermaid
graph TD
    subgraph "Base Framework"
        Metric["Metric<br/>Base class"]
        EnsembleMetric["EnsembleMetric<br/>Ensemble operations"]
        ThresholdMetric["ThresholdMetric<br/>Probabilistic thresholds"]
    end
    
    subgraph "Deterministic Metrics"
        MSE["MSE<br/>Mean Squared Error"]
        MAE["MAE<br/>Mean Absolute Error"]
        RMSE["RMSESqrtBeforeTimeAvg<br/>Root Mean Squared Error"]
        ACC["ACC<br/>Anomaly Correlation"]
        Bias["Bias<br/>Forecast Bias"]
        WindVectorMSE["WindVectorMSE<br/>Vector Error"]
    end
    
    subgraph "Probabilistic Metrics"
        CRPS["CRPS<br/>Continuous Ranked Probability"]
        EnergyScore["EnergyScore<br/>Multivariate Ensemble"]
        BrierScore["EnsembleBrierScore<br/>Binary Event Probability"]
        RPS["EnsembleRPS<br/>Ranked Probability Score"]
        RankHistogram["RankHistogram<br/>Ensemble Reliability"]
    end
    
    subgraph "Gaussian Metrics"
        GaussianCRPS["GaussianCRPS<br/>Analytical CRPS"]
        GaussianBrier["GaussianBrierScore<br/>Analytical Brier"]
        GaussianRPS["GaussianRPS<br/>Analytical RPS"]
    end
    
    subgraph "Specialized Metrics"
        SEEPS["SEEPS<br/>Precipitation Evaluation"]
        SpatialMetrics["Spatial*<br/>No Spatial Averaging"]
    end
    
    Metric --> MSE
    Metric --> MAE
    Metric --> RMSE
    Metric --> ACC
    Metric --> Bias
    Metric --> WindVectorMSE
    Metric --> GaussianCRPS
    Metric --> GaussianBrier
    Metric --> GaussianRPS
    Metric --> SEEPS
    Metric --> SpatialMetrics
    
    EnsembleMetric --> CRPS
    EnsembleMetric --> EnergyScore
    EnsembleMetric --> RankHistogram
    
    EnsembleMetric --> ThresholdMetric
    ThresholdMetric --> BrierScore
    ThresholdMetric --> RPS
    
    Metric --> ThresholdMetric
```

Sources: [weatherbench2/metrics.py:84-139](), [weatherbench2/metrics.py:585-608](), [weatherbench2/metrics.py:941-968]()

## Core Data Flow

The metrics system processes forecast and truth datasets through a standardized pipeline that handles spatial averaging, temporal aggregation, and ensemble operations.

```mermaid
graph LR
    subgraph "Input Data"
        forecast["forecast<br/>xr.Dataset"]
        truth["truth<br/>xr.Dataset"]
        region["region<br/>Optional[Region]"]
    end
    
    subgraph "Metric Computation"
        compute_chunk["compute_chunk()<br/>Per-time evaluation"]
        spatial_average["_spatial_average()<br/>Area weighting"]
        temporal_agg["compute()<br/>Time averaging"]
    end
    
    subgraph "Specialized Processing"
        ensemble_ops["Ensemble operations<br/>CRPS, Energy Score"]
        threshold_ops["Threshold operations<br/>Brier, RPS"]
        gaussian_ops["Gaussian operations<br/>Analytical metrics"]
    end
    
    subgraph "Output"
        results["xr.Dataset<br/>Metric results"]
    end
    
    forecast --> compute_chunk
    truth --> compute_chunk
    region --> spatial_average
    
    compute_chunk --> spatial_average
    spatial_average --> temporal_agg
    temporal_agg --> results
    
    compute_chunk --> ensemble_ops
    compute_chunk --> threshold_ops
    compute_chunk --> gaussian_ops
    
    ensemble_ops --> spatial_average
    threshold_ops --> spatial_average
    gaussian_ops --> spatial_average
```

Sources: [weatherbench2/metrics.py:88-138](), [weatherbench2/metrics.py:141-173](), [weatherbench2/metrics.py:55-61]()

## Base Metric Framework

### Metric Base Class

The `Metric` class provides the foundation for all evaluation metrics with standardized interfaces for chunked and full dataset evaluation.

| Method | Purpose | Key Features |
|--------|---------|--------------|
| `compute_chunk()` | Per-time evaluation | Spatial averaging, region masking |
| `compute()` | Full dataset evaluation | Temporal aggregation, automatic time dimension detection |

Key implementation details:
- Spatial averaging uses latitude-weighted cell areas via `get_lat_weights()`
- Region masking applied before spatial averaging
- Automatic handling of `time` vs `init_time` dimensions
- Configurable NaN handling through `skipna` parameter

Sources: [weatherbench2/metrics.py:84-139](), [weatherbench2/metrics.py:55-61](), [weatherbench2/metrics.py:141-173]()

### EnsembleMetric Base Class

`EnsembleMetric` extends the base `Metric` class with ensemble-specific functionality for probabilistic evaluation.

Key features:
- Default ensemble dimension: `REALIZATION` 
- Ensemble size validation via `_get_n_ensemble()`
- Ensemble slicing utilities via `_ensemble_slice()`
- Metadata preservation including ensemble size in results

Sources: [weatherbench2/metrics.py:585-608](), [weatherbench2/metrics.py:568-582]()

### ThresholdMetric Base Class

`ThresholdMetric` provides framework for metrics that evaluate probabilistic forecasts against climatological thresholds.

Key features:
- Integration with `thresholds.py` threshold classes
- Mapping operations over multiple thresholds via `_map_over_thresholds()`
- Support for both spatial aggregation and spatial preservation
- Quantile dimension management for multi-threshold evaluation

Sources: [weatherbench2/metrics.py:941-968](), [weatherbench2/thresholds.py:91-114]()

## Deterministic Metrics

### Core Deterministic Metrics

| Metric Class | Formula | Use Case |
|--------------|---------|----------|
| `MSE` | `E[(forecast - truth)²]` | Basic accuracy, ensemble mean skill |
| `MAE` | `E[|forecast - truth|]` | Robust to outliers |
| `Bias` | `E[forecast - truth]` | Systematic forecast errors |
| `ACC` | Anomaly correlation coefficient | Pattern matching skill |

### Wind Vector Metrics

Specialized metrics for wind vector evaluation that account for the two-component nature of wind fields:

- `WindVectorMSE`: `MSE(u_component) + MSE(v_component)`
- `WindVectorRMSESqrtBeforeTimeAvg`: Square root applied before time averaging

These metrics are integrated into the standard `MSE` and `RMSESqrtBeforeTimeAvg` classes via optional `wind_vector_*` parameters.

Sources: [weatherbench2/metrics.py:273-301](), [weatherbench2/metrics.py:176-203](), [weatherbench2/metrics.py:349-375](), [weatherbench2/metrics.py:377-415]()

### Spatial Variants

Each core metric has a spatial variant (e.g., `SpatialMSE`, `SpatialMAE`) that preserves spatial dimensions instead of performing spatial averaging. These are used for spatial pattern analysis and regional evaluation.

Sources: [weatherbench2/metrics.py:305-317](), [weatherbench2/metrics.py:334-346]()

## Probabilistic and Ensemble Metrics

### CRPS (Continuous Ranked Probability Score)

The `CRPS` implementation uses the efficient PWM (Probability Weighted Moments) method for ensemble evaluation:

```
CRPS = E|X - Y| - 0.5 * E|X - X'|
```

Key implementation features:
- Efficient ranking algorithm via `_rank_ds()` and `_rankdata()`
- Separate `CRPSSkill` and `CRPSSpread` components
- Unbiased estimation for ensembles of size ≥ 2
- Spatial variants available (`SpatialCRPS`, `SpatialCRPSSkill`, `SpatialCRPSSpread`)

Sources: [weatherbench2/metrics.py:610-676](), [weatherbench2/metrics.py:775-813](), [weatherbench2/metrics.py:827-846]()

### Energy Score

Multivariate ensemble evaluation metric that generalizes CRPS to vector-valued forecasts:

```
Energy Score = E‖X - Y‖ - 0.5 * E‖X - X'‖
```

Implementation uses adjacent ensemble differences for computational efficiency while maintaining unbiased estimates.

Sources: [weatherbench2/metrics.py:1402-1518]()

### Brier Score and RPS

Threshold-based probabilistic metrics for categorical forecast evaluation:

- `EnsembleBrierScore`: Binary event probability evaluation
- `DebiasedEnsembleBrierScore`: Finite ensemble bias correction
- `EnsembleRPS`: Multi-category ranked probability evaluation

All integrate with the threshold system for climatological quantile evaluation.

Sources: [weatherbench2/metrics.py:1561-1612](), [weatherbench2/metrics.py:1641-1693](), [weatherbench2/metrics.py:1819-1892]()

### Rank Histogram

Reliability evaluation for ensemble forecasts via `RankHistogram` class:

- One-hot encoding of truth rank within ensemble
- Configurable bin aggregation for memory efficiency
- Random tie-breaking for equal-valued ensemble members
- Central reliability computation via `central_reliability()`

Sources: [weatherbench2/metrics.py:1894-1980](), [weatherbench2/metrics.py:2203-2304]()

## Gaussian Analytical Metrics

For forecasts that provide mean and standard deviation (e.g., `var_name` and `var_name_std`), analytical metric computation is available:

| Metric | Analytical Formula | Use Case |
|--------|-------------------|----------|
| `GaussianCRPS` | Closed-form CRPS for Gaussian | Computationally efficient |
| `GaussianBrierScore` | CDF-based probability | Fast threshold evaluation |
| `GaussianRPS` | Multi-threshold analytical | Ranked category evaluation |

These metrics provide exact results for Gaussian forecasts without ensemble sampling.

Sources: [weatherbench2/metrics.py:849-908](), [weatherbench2/metrics.py:998-1036](), [weatherbench2/metrics.py:1122-1159]()

## Specialized Metrics

### SEEPS (Stable Equitable Error in Probability Space)

Precipitation-specific evaluation metric that accounts for the highly skewed nature of precipitation distributions:

Key features:
- Climatological dry fraction and wet threshold computation
- Three-category classification: dry, light, heavy
- Scoring matrix based on climatological base rates
- Spatial (`SpatialSEEPS`) and averaged (`SEEPS`) variants

Configuration via climatology dataset containing:
- `{precip_name}_seeps_dry_fraction`
- `{precip_name}_seeps_threshold`

Sources: [weatherbench2/metrics.py:417-525]()

### Ensemble Variance and Standard Deviation

Statistical measures of ensemble spread:
- `EnsembleVariance`: Unbiased sample variance computation
- `EnsembleStddevSqrtBeforeTimeAvg`: Standard deviation with pre-averaging square root
- Spatial variants preserve geographic dimensions

Sources: [weatherbench2/metrics.py:1213-1267]()

## Threshold System Integration

The metrics system integrates with `weatherbench2/thresholds.py` for climatological threshold computation:

### Threshold Classes

| Class | Purpose | Data Requirements |
|-------|---------|------------------|
| `QuantileThreshold` | Direct quantile lookup | Climatology with `{var}_quantile` |
| `GaussianQuantileThreshold` | Analytical Gaussian quantiles | Climatology with mean and std |

### Time-Aware Threshold Selection

Thresholds support temporal selection based on:
- Day of year (`dayofyear`)
- Hour of day (`hour`) - optional
- Pressure level (`level`) - if present in data

Sources: [weatherbench2/thresholds.py:116-149](), [weatherbench2/thresholds.py:151-188]()

## Usage Patterns

### Basic Metric Evaluation

```python
# Single metric evaluation
mse = metrics.MSE()
result = mse.compute(forecast, truth, region=region, skipna=True)

# Ensemble metric evaluation  
crps = metrics.CRPS(ensemble_dim='realization')
result = crps.compute(forecast, truth, region=region)
```

### Threshold-Based Metrics

```python
# Define thresholds
threshold_objs = [
    thresholds.QuantileThreshold(climatology, quantile=0.9),
    thresholds.GaussianQuantileThreshold(climatology, quantile=0.95)
]

# Evaluate Brier score
brier = metrics.EnsembleBrierScore(threshold_objs)
result = brier.compute(forecast, truth)
```

### Wind Vector Metrics

```python
# Wind vector evaluation
wind_vectors = [
    metrics.WindVectorMSE(
        u_name='u_component_of_wind',
        v_name='v_component_of_wind', 
        vector_name='wind_vector'
    )
]

mse = metrics.MSE(wind_vector_mse=wind_vectors)
result = mse.compute(forecast, truth)
```

Sources: [weatherbench2/metrics_test.py:28-58](), [weatherbench2/metrics_test.py:987-1029](), [weatherbench2/metrics_test.py:84-131]()

---

# Page: Evaluation Engine

# Evaluation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/evaluate.py](scripts/evaluate.py)
- [scripts/evaluate_test.py](scripts/evaluate_test.py)
- [weatherbench2/evaluation.py](weatherbench2/evaluation.py)

</details>



The Evaluation Engine is the core orchestration system that executes metric computations across forecast datasets in WeatherBench2. It provides two execution modes: in-memory evaluation for smaller datasets and Apache Beam distributed evaluation for large-scale processing. The engine handles data loading, preprocessing, metric computation coordination, and result persistence.

For information about the specific metrics computed, see [Metrics System](#2.1). For configuration options that control evaluation behavior, see [Configuration System](#2.3).

## Architecture Overview

The evaluation engine operates through a pipeline that loads forecast and observation data, applies preprocessing transformations, computes metrics across spatial regions, and saves results. The system supports both temporal aggregation and chunk-based processing for scalability.

```mermaid
graph TD
    subgraph "Entry Points"
        A["scripts/evaluate.py<br/>main()"]
        B["evaluate_in_memory()"]
        C["evaluate_with_beam()"]
    end
    
    subgraph "Data Loading Pipeline"
        D["open_forecast_and_truth_datasets()"]
        E["open_source_files()"]
        F["_impose_data_selection()"]
        G["_add_base_variables()"]
    end
    
    subgraph "Core Evaluation"
        H["_metric_and_region_loop()"]
        I["_evaluate_all_metrics()"]
        J["metric.compute()"]
        K["metric.compute_chunk()"]
    end
    
    subgraph "Apache Beam Pipeline"
        L["_EvaluateAllMetrics"]
        M["_evaluate_chunk()"]
        N["_SaveOutputs"]
        O["ChunksToZarr"]
    end
    
    subgraph "Result Persistence"
        P["_to_netcdf()"]
        Q["_get_output_path()"]
    end
    
    A --> B
    A --> C
    B --> I
    C --> L
    
    I --> D
    L --> D
    D --> E
    D --> F
    D --> G
    
    I --> H
    L --> M
    H --> J
    M --> K
    
    L --> N
    N --> O
    I --> P
    P --> Q
```

Sources: [weatherbench2/evaluation.py:15-829](), [scripts/evaluate.py:314-680]()

## Data Loading and Preprocessing Pipeline

The evaluation engine implements a sophisticated data loading pipeline that handles multiple data sources, coordinate standardization, and variable selection. The pipeline ensures forecast and observation data are properly aligned and configured for metric computation.

```mermaid
graph LR
    subgraph "Input Sources"
        A["forecast_path<br/>Zarr/NetCDF"]
        B["obs_path<br/>Zarr/NetCDF"] 
        C["climatology_path<br/>Zarr/NetCDF"]
    end
    
    subgraph "Data Loading Functions"
        D["open_source_files()"]
        E["xr.open_zarr()"]
        F["make_latitude_increasing()"]
        G["_ensure_aligned_grid()"]
        H["schema.apply_time_conventions()"]
    end
    
    subgraph "Data Selection and Processing"
        I["_impose_data_selection()"]
        J["_add_base_variables()"]
        K["_decode_pressure_level_suffixes()"]
        L["_ensure_consistent_time_step_sizes()"]
    end
    
    subgraph "Special Forecast Types"
        M["create_persistence_forecast()"]
        N["_select_analysis_init_time()"]
        O["make_probabilistic_climatology()"]
    end
    
    A --> D
    B --> D
    C --> E
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
    
    L --> M
    L --> N
    L --> O
```

Sources: [weatherbench2/evaluation.py:92-365](), [weatherbench2/evaluation.py:165-194]()

### Key Data Processing Functions

| Function | Purpose | Input | Output |
|----------|---------|--------|--------|
| `open_source_files()` | Loads and standardizes forecast/obs datasets | File paths, configuration flags | Aligned xarray Datasets |
| `_impose_data_selection()` | Applies spatial/temporal/variable selection | Dataset, Selection config | Filtered Dataset |
| `_add_base_variables()` | Adds variables needed for derived computations | Data config, Eval config | Updated variable list |
| `_ensure_aligned_grid()` | Ensures identical lat/lon coordinates | Two datasets | Grid-aligned datasets |
| `_ensure_consistent_time_step_sizes()` | Handles different temporal resolutions | Forecast, truth datasets | Time-aligned datasets |

Sources: [weatherbench2/evaluation.py:92-136](), [weatherbench2/evaluation.py:139-162](), [weatherbench2/evaluation.py:208-231]()

## Evaluation Execution Modes

The evaluation engine provides two distinct execution modes optimized for different dataset sizes and computational requirements. Both modes use the same core metric computation logic but differ in memory management and parallelization strategies.

### In-Memory Evaluation

The `evaluate_in_memory()` function loads entire datasets into memory and computes metrics sequentially. This mode is suitable for smaller datasets or when sufficient memory is available.

```mermaid
graph TD
    subgraph "evaluate_in_memory() Flow"
        A["evaluate_in_memory()"]
        B["_evaluate_all_metrics()"]
        C["open_forecast_and_truth_datasets()"]
        D["_metric_and_region_loop()"]
        E["_to_netcdf()"]
    end
    
    subgraph "Special Forecast Processing"
        F["evaluate_climatology"]
        G["evaluate_persistence"] 
        H["evaluate_probabilistic_climatology"]
    end
    
    subgraph "Core Computation"
        I["metric.compute()"]
        J["derived_variable.compute()"]
        K["xr.merge()"]
    end
    
    A --> B
    B --> C
    C --> F
    C --> G
    C --> H
    B --> D
    D --> J
    D --> I
    I --> K
    B --> E
```

Sources: [weatherbench2/evaluation.py:486-517](), [weatherbench2/evaluation.py:441-483]()

### Apache Beam Distributed Evaluation

The `evaluate_with_beam()` function implements distributed processing using Apache Beam, enabling evaluation of large datasets across multiple workers with chunk-based processing.

```mermaid
graph TD
    subgraph "Beam Pipeline Components"
        A["evaluate_with_beam()"]
        B["_EvaluateAllMetrics<br/>PTransform"]
        C["_SaveOutputs<br/>PTransform"]
        D["beam.Pipeline"]
    end
    
    subgraph "Data Chunking"
        E["xbeam.DatasetToChunks"]
        F["input_chunks<br/>configuration"]
        G["_sel_corresponding_truth_chunk()"]
        H["_evaluate_chunk()"]
    end
    
    subgraph "Temporal Aggregation"
        I["xbeam.Mean"]
        J["temporal_mean<br/>configuration"]
        K["beam.Reshuffle()"]
    end
    
    subgraph "Output Processing"
        L["beam.combiners.ToList()"]
        M["xbeam.ChunksToZarr"]
        N["_write_netcdf()"]
    end
    
    A --> D
    D --> B
    B --> E
    E --> F
    E --> G
    G --> H
    H --> I
    I --> J
    J --> K
    B --> C
    C --> L
    C --> M
    C --> N
```

Sources: [weatherbench2/evaluation.py:758-828](), [weatherbench2/evaluation.py:555-755]()

## Apache Beam Processing Components

The distributed evaluation system uses custom Apache Beam PTransforms to handle large-scale metric computation with proper chunking and aggregation strategies.

### Core Beam Components

| Component | Type | Purpose | Key Methods |
|-----------|------|---------|-------------|
| `_EvaluateAllMetrics` | PTransform | Orchestrates distributed metric computation | `expand()`, `_evaluate_chunk()`, `_evaluate()` |
| `_SaveOutputs` | PTransform | Handles result persistence to Zarr/NetCDF | `expand()`, `_write_netcdf()` |
| `xbeam.DatasetToChunks` | External | Splits datasets into processable chunks | N/A |
| `xbeam.Mean` | External | Computes temporal means across chunks | N/A |
| `xbeam.ChunksToZarr` | External | Writes chunked results to Zarr format | N/A |

Sources: [weatherbench2/evaluation.py:555-755](), [weatherbench2/evaluation.py:520-552]()

### Chunk Processing Pipeline

The Beam evaluation pipeline processes data in chunks to enable distributed computation while maintaining consistency across temporal and spatial dimensions.

```mermaid
graph LR
    subgraph "Chunk Processing Flow"
        A["Dataset<br/>Input"]
        B["DatasetToChunks"]
        C["_sel_corresponding_truth_chunk()"]
        D["_evaluate_chunk()"]
        E["Mean<br/>Aggregation"]
        F["ChunksToZarr<br/>Output"]
    end
    
    subgraph "Special Processing"
        G["_climatology_like_forecast_chunk()"]
        H["_persistence_like_forecast_chunk()"]
        I["beam.Reshuffle()"]
    end
    
    A --> B
    B --> C
    C --> G
    C --> H
    C --> D
    D --> I
    I --> E
    E --> F
```

Sources: [weatherbench2/evaluation.py:601-675](), [weatherbench2/evaluation.py:677-746]()

## Core Metric Computation Loop

The `_metric_and_region_loop()` function serves as the central orchestrator for metric computation, handling derived variable computation, metric evaluation across regions, and result aggregation.

```mermaid
graph TD
    subgraph "_metric_and_region_loop() Process"
        A["_metric_and_region_loop()"]
        B["derived_variables<br/>computation"]
        C["metrics loop"]
        D["regions loop"]
        E["xr.merge()"]
    end
    
    subgraph "Computation Selection"
        F["compute_chunk<br/>flag"]
        G["metric.compute_chunk()"]
        H["metric.compute()"]
        I["temporal_mean<br/>configuration"]
    end
    
    subgraph "Result Structuring"
        J["metric_dim<br/>expansion"]
        K["region_dim<br/>expansion"]
        L["xr.concat()"]
        M["results<br/>aggregation"]
    end
    
    A --> B
    B --> C
    C --> F
    F --> G
    F --> H
    G --> I
    H --> I
    C --> D
    D --> J
    D --> K
    K --> L
    L --> M
    M --> E
```

Sources: [weatherbench2/evaluation.py:388-438]()

### Result Dataset Structure

The evaluation engine produces standardized output datasets with consistent dimensional structure across all metrics and regions:

```
<xarray.Dataset>
Dimensions:              (lead_time: 21, region: 3, level: 3, metric: 2)
Coordinates:
  * lead_time            (lead_time) timedelta64[ns] 0 days 00:00:00 ...
  * region               (region) object 'global' 'tropics' 'extra-tropics'
  * level                (level) int32 500 700 850
  * metric               (metric) object 'rmse' 'acc'
Data variables:
    geopotential         (metric, region, lead_time, level) float64 ...
    2m_temperature       (metric, region, lead_time) float64 0.6337 ...
```

Sources: [weatherbench2/evaluation.py:496-508](), [weatherbench2/evaluation.py:774-786]()

## Configuration Integration

The evaluation engine integrates closely with the WeatherBench2 configuration system, accepting `config.Data` and `config.Eval` objects that control all aspects of evaluation behavior.

### Key Configuration Parameters

| Configuration | Purpose | Example Values |
|---------------|---------|----------------|
| `data_config.by_init` | Controls time convention interpretation | `True`, `False` |
| `eval_config.temporal_mean` | Enables temporal aggregation | `True`, `False` |
| `eval_config.against_analysis` | Evaluates against analysis instead of observations | `True`, `False` |
| `input_chunks` | Controls distributed processing chunk sizes | `{'time': 1, 'lead_time': 1}` |
| `skipna` | Handles NaN values in evaluation | `True`, `False` |

Sources: [scripts/evaluate.py:84-89](), [scripts/evaluate.py:252-276](), [weatherbench2/evaluation.py:558-581]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [weatherbench2/config.py](weatherbench2/config.py)
- [weatherbench2/evaluation_test.py](weatherbench2/evaluation_test.py)

</details>



## Purpose and Scope

The Configuration System provides a structured, type-safe framework for configuring evaluation parameters, data paths, metric specifications, and visualization settings across WeatherBench2. The system uses Python dataclasses to define five main configuration types that control how evaluations are executed and results are processed.

For information about the metrics that are configured through this system, see [Metrics System](#2.1). For details on the evaluation routines that consume these configurations, see [Evaluation Engine](#2.2).

## Configuration Architecture Overview

The configuration system is built around five core dataclass types that form a hierarchical structure for controlling different aspects of the evaluation pipeline.

```mermaid
graph TD
    Data["Data<br/>weatherbench2.config.Data"] --> Selection["Selection<br/>weatherbench2.config.Selection"]
    Data --> Paths["Paths<br/>weatherbench2.config.Paths"]
    
    EvalConfigs["eval_configs: Dict[str, Eval]"] --> Eval["Eval<br/>weatherbench2.config.Eval"]
    
    Eval --> Metrics["metrics: Dict[str, Metric]"]
    Eval --> Regions["regions: Dict[str, Region]"]
    Eval --> DerivedVars["derived_variables: Dict[str, DerivedVariable]"]
    
    VizConfig["Viz<br/>weatherbench2.config.Viz"] --> Panel["Panel<br/>weatherbench2.config.Panel"]
    
    subgraph "Data Selection & Paths"
        Selection
        Paths
    end
    
    subgraph "Evaluation Configuration"
        Eval
        Metrics
        Regions
        DerivedVars
    end
    
    subgraph "Visualization Configuration"
        VizConfig
        Panel
    end
```

Sources: [weatherbench2/config.py:15-170]()

## Core Configuration Classes

### Selection Class

The `Selection` dataclass defines which data subsets to evaluate by specifying variables, time ranges, pressure levels, and spatial regions.

| Attribute | Type | Purpose |
|-----------|------|---------|
| `variables` | `Sequence[str]` | Variables to evaluate (e.g., 'geopotential', 'temperature') |
| `time_slice` | `slice` | Time range for evaluation |
| `levels` | `Optional[Sequence[int]]` | Pressure levels in hPa |
| `lat_slice` | `Optional[slice]` | Latitude range in degrees |
| `lon_slice` | `Optional[slice]` | Longitude range in degrees |
| `aux_variables` | `Optional[Sequence[str]]` | Additional variables needed for metrics |

Sources: [weatherbench2/config.py:28-52]()

### Paths Class

The `Paths` dataclass specifies input data locations and output destinations for evaluation results.

```mermaid
graph LR
    Paths["Paths"] --> forecast["forecast: str<br/>Path to forecast file"]
    Paths --> obs["obs: str<br/>Path to ground-truth file"]
    Paths --> output_dir["output_dir: str<br/>Output directory path"]
    Paths --> output_file_prefix["output_file_prefix: Optional[str]<br/>File name prefix"]
    Paths --> climatology["climatology: Optional[str]<br/>Climatology file path"]
```

Sources: [weatherbench2/config.py:54-71]()

### Data Class

The `Data` dataclass combines `Selection` and `Paths` with additional data format specifications.

| Attribute | Type | Default | Purpose |
|-----------|------|---------|---------|
| `selection` | `Selection` | Required | Data selection criteria |
| `paths` | `Paths` | Required | Input/output paths |
| `by_init` | `Optional[bool]` | `True` | Whether forecast follows by-init convention |
| `rename_variables` | `Optional[Dict[str, str]]` | `None` | Variable name mapping to WB2 convention |
| `pressure_level_suffixes` | `Optional[bool]` | `False` | Whether variables have pressure level suffixes |

Sources: [weatherbench2/config.py:73-94]()

### Eval Class

The `Eval` dataclass is the most complex configuration, controlling metric computation, baseline evaluations, and output formatting.

#### Core Evaluation Parameters

```mermaid
graph TD
    Eval["Eval Configuration"] --> CoreMetrics["metrics: Dict[str, Metric]<br/>Primary metrics to compute"]
    Eval --> RegionSpecs["regions: Dict[str, Region]<br/>Spatial regions for evaluation"]
    Eval --> DerivedVars["derived_variables: Dict[str, DerivedVariable]<br/>Variables computed on-the-fly"]
    
    Eval --> Baselines["Baseline Evaluations"]
    Baselines --> persistence["evaluate_persistence: bool<br/>Forecast at t=0"]
    Baselines --> climatology["evaluate_climatology: bool<br/>Climatological forecast"]
    Baselines --> prob_clim["evaluate_probabilistic_climatology: bool<br/>Multi-year ensemble climatology"]
    
    Eval --> OutputControl["Output Control"]
    OutputControl --> temporal_mean["temporal_mean: bool<br/>Compute time averages"]
    OutputControl --> output_format["output_format: str<br/>'netcdf' or 'zarr'"]
    OutputControl --> against_analysis["against_analysis: bool<br/>Use forecast t=0 as truth"]
```

Sources: [weatherbench2/config.py:96-138]()

#### Probabilistic Climatology Configuration

The system supports sophisticated probabilistic climatology evaluation with configurable time ranges:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `probabilistic_climatology_start_year` | `Optional[int]` | First year for climatology ensemble |
| `probabilistic_climatology_end_year` | `Optional[int]` | Last year for climatology ensemble |
| `probabilistic_climatology_hour_interval` | `Optional[int]` | Hour interval for climatology computation |

Sources: [weatherbench2/config.py:127-129]()

### Viz and Panel Classes

The visualization configuration system supports complex multi-panel plots with customizable styling.

```mermaid
graph TD
    Viz["Viz Configuration"] --> results["results: Dict[str, str]<br/>Result file paths"]
    Viz --> styling["Styling Options"]
    styling --> colors["colors: Dict[str, str]"]
    styling --> layout["layout: Tuple[int, int]"]
    styling --> figsize["figsize: Tuple[int, int]"]
    styling --> labels["labels: Dict[str, str]"]
    styling --> linestyles["linestyles: Dict[str, str]"]
    
    Panel["Panel Configuration"] --> metric["metric: str<br/>Metric name to plot"]
    Panel --> variable["variable: str<br/>Variable name"]
    Panel --> level["level: Optional[int]<br/>Pressure level"]
    Panel --> region["region: Optional[str]<br/>Region name"]
    Panel --> display["Display Settings"]
    display --> title["title: str"]
    display --> xlabel["xlabel: str"]
    display --> ylabel["ylabel: str"]
    display --> xlim["xlim: tuple"]
    display --> ylim["ylim: tuple"]
```

Sources: [weatherbench2/config.py:140-170]()

## Configuration Usage Patterns

### Typical Evaluation Setup

The configuration system is typically used by creating a `Data` configuration and multiple `Eval` configurations for different evaluation scenarios:

```python
# Example from evaluation test
selection = config.Selection(
    variables=['geopotential'],
    levels=[500, 700, 850],
    time_slice=slice('2020-01-01', '2020-12-31'),
)

paths = config.Paths(
    forecast=forecast_path,
    obs=truth_path,
    output_dir=output_path,
)

data_config = config.Data(selection=selection, paths=paths)

eval_configs = {
    'forecast_vs_era': config.Eval(
        metrics={
            'rmse': metrics.RMSESqrtBeforeTimeAvg(),
            'acc': metrics.ACC(climatology=climatology),
        },
    ),
}
```

Sources: [weatherbench2/evaluation_test.py:31-78](), [weatherbench2/evaluation_test.py:86-108]()

### Regional Evaluation Configuration

The system supports evaluation across multiple spatial regions by configuring region dictionaries:

```python
regions = {
    'global': SliceRegion(),
    'tropics': SliceRegion(lat_slice=slice(-20, 20)),
    'extra-tropics': ExtraTropicalRegion(),
}

eval_config = config.Eval(
    metrics={'rmse': metrics.RMSESqrtBeforeTimeAvg()},
    regions=regions,
)
```

Sources: [weatherbench2/evaluation_test.py:80-98]()

## Integration with Evaluation System

The configuration system integrates tightly with the evaluation engine through two main pathways:

```mermaid
graph LR
    DataConfig["data_config: Data"] --> InMemory["evaluation.evaluate_in_memory()"]
    DataConfig --> BeamEval["evaluation.evaluate_with_beam()"]
    
    EvalConfigs["eval_configs: Dict[str, Eval]"] --> InMemory
    EvalConfigs --> BeamEval
    
    InMemory --> Results["Results Files<br/>(NetCDF/Zarr)"]
    BeamEval --> Results
    
    BeamEval --> BeamParams["Beam Parameters<br/>input_chunks, runner"]
```

The evaluation functions consume these configurations to:
- Load and slice the specified data
- Instantiate the configured metrics
- Apply regional masking
- Generate baseline forecasts when requested
- Save results in the specified format

Sources: [weatherbench2/evaluation_test.py:110-118]()

## Type Safety and Validation

All configuration classes use Python dataclasses with type hints, providing compile-time type checking and runtime validation. The system imports specific types from the metrics and regions modules to ensure configuration compatibility:

```python
from weatherbench2.derived_variables import DerivedVariable
from weatherbench2.metrics import Metric
from weatherbench2.regions import ExtraTropicalRegion, LandRegion, Region, SliceRegion
```

This design prevents configuration errors by ensuring only valid metric and region types can be specified.

Sources: [weatherbench2/config.py:20-25]()

---

# Page: Data Processing Pipeline

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/source/command-line-scripts.md](docs/source/command-line-scripts.md)
- [scripts/README.md](scripts/README.md)
- [scripts/__init__.py](scripts/__init__.py)

</details>



## Purpose and Scope

The Data Processing Pipeline encompasses the collection of command-line scripts and utilities that transform, prepare, and analyze weather data for evaluation in WeatherBench2. This system handles tasks ranging from basic data preparation (slicing, regridding) to advanced analysis (spectral computation, statistical moments). The pipeline is built on Apache Beam for scalability and uses xarray-beam for efficient processing of large weather datasets.

For information about the core evaluation framework that consumes the processed data, see [Core Evaluation Framework](#2). For details about the derived variables computation system, see [Derived Variables System](#3.1). For visualization of processed results, see [Visualization and Results](#5).

## Pipeline Architecture Overview

The data processing pipeline consists of several categories of scripts that work together to prepare weather data for evaluation:

### Data Processing Script Categories

```mermaid
graph TB
    subgraph "Input Data Sources"
        A["Raw Forecast Data<br/>(Zarr/NetCDF)"]
        B["Observation Data<br/>(ERA5, etc.)"]
        C["External Datasets<br/>(Land-Sea Mask)"]
    end
    
    subgraph "Data Preparation Scripts"
        D["slice_dataset.py<br/>Dataset Slicing"]
        E["regrid.py<br/>Grid Regridding"]
        F["compute_climatology.py<br/>Climatology Generation"]
        G["compute_derived_variables.py<br/>Variable Computation"]
    end
    
    subgraph "Analysis Scripts"
        H["compute_zonal_energy_spectrum.py<br/>Spectral Analysis"]
        I["compute_ensemble_mean.py<br/>Ensemble Processing"]
        J["compute_statistical_moments.py<br/>Statistical Analysis"]
        K["compute_averages.py<br/>Dimensional Averaging"]
    end
    
    subgraph "Temporal Processing Scripts"
        L["resample_daily.py<br/>Daily Resampling"]
        M["resample_in_time.py<br/>Time Resampling"]
        N["index_on_valid_time.py<br/>Time Re-indexing"]
        O["expand_climatology.py<br/>Climatology Expansion"]
    end
    
    subgraph "Specialized Scripts"
        P["compute_probabilistic_climatological_forecasts.py<br/>Probabilistic Climatology"]
        Q["compute_quantiles.py<br/>Quantile Computation"]
        R["compute_init_to_valid_time.py<br/>Time Convention Conversion"]
    end
    
    subgraph "Evaluation Pipeline"
        S["evaluate.py<br/>Main Evaluation Script"]
    end
    
    %% Data flow connections
    A --> D
    A --> E
    B --> D
    B --> F
    C --> S
    
    D --> G
    E --> G
    F --> S
    G --> S
    
    A --> H
    A --> I
    B --> J
    B --> K
    
    B --> L
    A --> M
    F --> O
    B --> P
    
    H --> S
    I --> S
    J --> S
    K --> S
    L --> S
    M --> S
    P --> S
    Q --> S
```

**Sources:** [docs/source/command-line-scripts.md:1-481]()

## Data Flow Architecture

The pipeline transforms raw weather data through multiple processing stages before evaluation:

### Primary Data Flow

```mermaid
graph LR
    subgraph "Raw Data"
        A["Forecast Zarr<br/>forecast_path"]
        B["Observation Zarr<br/>obs_path"]
        C["Climatology Zarr<br/>climatology_path"]
    end
    
    subgraph "Preprocessing Layer"
        D["slice_dataset.py<br/>--sel, --isel, --keep_variables"]
        E["regrid.py<br/>--latitude_nodes, --longitude_nodes"]
        F["compute_derived_variables.py<br/>--derived_variables"]
    end
    
    subgraph "Analysis Layer"
        G["compute_climatology.py<br/>--statistics, --method"]
        H["compute_ensemble_mean.py<br/>--realization_name"]
        I["compute_zonal_energy_spectrum.py<br/>--base_variables"]
    end
    
    subgraph "Apache Beam Infrastructure"
        J["xarray_beam.ChunkedDataset"]
        K["beam.Pipeline"]
        L["DirectRunner / DataflowRunner"]
    end
    
    subgraph "Evaluation Ready Data"
        M["Processed Forecasts"]
        N["Computed Climatologies"]
        O["Derived Variables"]
        P["Statistical Products"]
    end
    
    subgraph "Evaluation Engine"
        Q["evaluate.py<br/>--eval_configs"]
    end
    
    %% Primary flow
    A --> D
    B --> D
    D --> E
    E --> F
    
    B --> G
    A --> H
    F --> I
    
    %% Infrastructure layer
    D --> J
    E --> J
    F --> J
    G --> J
    H --> J
    I --> J
    
    J --> K
    K --> L
    
    %% Output stage
    F --> M
    G --> N
    F --> O
    I --> P
    
    M --> Q
    N --> Q
    O --> Q
    P --> Q
```

**Sources:** [docs/source/command-line-scripts.md:10-94](), [scripts/README.md:11-20]()

## Common Infrastructure Components

All data processing scripts in the pipeline share common infrastructure patterns:

### Apache Beam Integration

| Component | Purpose | Usage Pattern |
|-----------|---------|---------------|
| `DirectRunner` | Local execution | `--runner=DirectRunner` |
| `DataflowRunner` | Cloud distributed execution | `--runner=DataflowRunner` |
| `xarray_beam` | Chunked dataset processing | Automatic chunking based on `--input_chunks` |
| `beam.Pipeline` | Processing orchestration | Manages data flow and transformations |

### Common Command Line Patterns

```mermaid
graph TD
    subgraph "Input/Output Pattern"
        A["--input_path<br/>(required)"]
        B["--output_path<br/>(required)"]
    end
    
    subgraph "Data Selection Pattern"
        C["--time_start<br/>ISO 8601 timestamp"]
        D["--time_stop<br/>ISO 8601 timestamp"]
        E["--variables<br/>Comma delimited list"]
        F["--levels<br/>Pressure levels"]
    end
    
    subgraph "Processing Control Pattern"
        G["--working_chunks<br/>Chunk size overrides"]
        H["--output_chunks<br/>Output chunking"]
        I["--rechunk_itemsize<br/>Memory control"]
        J["--runner<br/>Beam runner selection"]
    end
    
    subgraph "Performance Pattern"
        K["--fanout<br/>Beam CombineFn fanout"]
        L["--max_mem_gb<br/>Memory limits"]
        M["--num_threads<br/>Parallel processing"]
    end
    
    A --> B
    C --> D
    G --> H
    K --> L
```

**Sources:** [docs/source/command-line-scripts.md:42-76](), [docs/source/command-line-scripts.md:121-137]()

## Script Categories and Responsibilities

### Data Preparation Scripts

These scripts handle basic data transformation and preparation:

| Script | Primary Function | Key Parameters |
|--------|------------------|----------------|
| `slice_dataset.py` | Dataset subsetting | `--sel`, `--isel`, `--keep_variables` |
| `regrid.py` | Spatial regridding | `--latitude_nodes`, `--regridding_method` |
| `compute_climatology.py` | Climatology computation | `--frequency`, `--statistics`, `--method` |
| `compute_derived_variables.py` | Variable derivation | `--derived_variables`, `--rename_variables` |

### Analysis and Statistical Scripts

These scripts perform advanced analysis and statistical computations:

| Script | Primary Function | Key Parameters |
|--------|------------------|----------------|
| `compute_zonal_energy_spectrum.py` | Spectral analysis | `--base_variables`, `--averaging_dims` |
| `compute_ensemble_mean.py` | Ensemble averaging | `--realization_name` |
| `compute_statistical_moments.py` | Statistical moments | `--start_year`, `--end_year` |
| `compute_averages.py` | Dimensional averaging | `--averaging_dims`, `--variables` |

**Sources:** [docs/source/command-line-scripts.md:97-152](), [docs/source/command-line-scripts.md:198-238](), [docs/source/command-line-scripts.md:241-272]()

## Integration with Evaluation System

The processed data flows into the main evaluation pipeline through standardized interfaces:

### Evaluation Integration Points

```mermaid
graph TB
    subgraph "Processing Outputs"
        A["Processed Forecasts<br/>--forecast_path"]
        B["Climatology Data<br/>--climatology_path"]
        C["Observation Data<br/>--obs_path"]
        D["Derived Variables<br/>--derived_variables"]
    end
    
    subgraph "evaluate.py Parameters"
        E["--eval_configs<br/>deterministic,ensemble"]
        F["--variables<br/>Variable selection"]
        G["--time_start / --time_stop<br/>Temporal bounds"]
        H["--regions<br/>Spatial regions"]
    end
    
    subgraph "Evaluation Engine Components"
        I["weatherbench2.evaluation"]
        J["weatherbench2.metrics"]
        K["weatherbench2.config"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> F
    
    E --> I
    F --> I
    G --> I
    H --> I
    
    I --> J
    I --> K
```

**Sources:** [docs/source/command-line-scripts.md:6-94]()

## Scalability and Performance

### Beam Pipeline Configuration

The pipeline uses Apache Beam's distributed processing capabilities:

- **Local Processing**: `DirectRunner` for development and small datasets
- **Cloud Processing**: `DataflowRunner` for large-scale production workloads
- **Memory Management**: Configurable chunking via `--working_chunks` and `--output_chunks`
- **Parallel Processing**: Fanout control via `--fanout` parameter for large datasets

### Chunking Strategy

| Dataset Size | Recommended Runner | Typical Chunks | Memory Setting |
|--------------|-------------------|----------------|----------------|
| < 10GB | `DirectRunner` | `time=1` | `--max_mem_gb=1` |
| 10GB - 100GB | `DirectRunner` | `time=1,longitude=4,latitude=4` | `--max_mem_gb=4` |
| > 100GB | `DataflowRunner` | `time=100,level=13` | Cloud auto-scaling |

**Sources:** [docs/source/command-line-scripts.md:72-75](), [scripts/README.md:11-20]()

---

# Page: Derived Variables System

# Derived Variables System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/compute_derived_variables.py](scripts/compute_derived_variables.py)
- [scripts/compute_derived_variables_test.py](scripts/compute_derived_variables_test.py)
- [weatherbench2/derived_variables.py](weatherbench2/derived_variables.py)
- [weatherbench2/derived_variables_test.py](weatherbench2/derived_variables_test.py)

</details>



This document covers the derived variables system in WeatherBench2, which provides a framework for computing weather variables that are not directly available in source datasets but can be calculated from base variables. The system enables dynamic computation of variables like wind speed, vorticity, geostrophic wind, and precipitation accumulations during evaluation.

For information about the core evaluation metrics that use these derived variables, see [Metrics System](#2.1). For details about the data processing pipeline that integrates derived variables, see [Data Processing Pipeline](#3).

## Architecture Overview

The derived variables system follows an extensible object-oriented design where each variable type implements a common interface for computation.

```mermaid
graph TB
    subgraph "Core Framework"
        A["DerivedVariable"]
        A --> B["base_variables property"]
        A --> C["core_dims property"]
        A --> D["compute() method"]
    end
    
    subgraph "Variable Categories"
        E["Wind Variables"]
        F["Geostrophic Variables"]
        G["Atmospheric Variables"]
        H["Precipitation Variables"]
        I["Spectral Variables"]
    end
    
    subgraph "Integration Points"
        J["DERIVED_VARIABLE_DICT"]
        K["compute_derived_variables.py"]
        L["Apache Beam Pipeline"]
    end
    
    subgraph "Data Flow"
        M["Source Dataset"] --> N["Base Variables"]
        N --> O["Derived Variable Computation"]
        O --> P["Enhanced Dataset"]
    end
    
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    
    E --> J
    F --> J
    G --> J
    H --> J
    I --> J
    
    J --> K
    K --> L
    
    N --> O
    J --> O
```

**Sources:** [weatherbench2/derived_variables.py:29-57](), [scripts/compute_derived_variables.py:128-133]()

## Core Framework

The system is built around the `DerivedVariable` base class that defines the interface for all derived variable computations.

### DerivedVariable Interface

The base class defines three key methods that all derived variables must implement:

| Method | Purpose | Returns |
|--------|---------|---------|
| `base_variables` | Lists required input variables | `list[str]` |
| `core_dims` | Defines xarray dimensions for computation | `tuple` of input and output core dims |
| `compute()` | Performs the actual computation | `xr.DataArray` |

The `core_dims` property follows xarray's `apply_ufunc` convention, specifying which dimensions are used in the computation versus which are broadcast over.

**Sources:** [weatherbench2/derived_variables.py:29-57]()

## Variable Inheritance Hierarchy

The system organizes derived variables into logical inheritance hierarchies based on their computational patterns and required base variables.

```mermaid
graph TD
    A["DerivedVariable"] --> B["_WindVariable"]
    A --> C["_3DWindVariable"]
    A --> D["_GeostrophicWindVariable"]
    A --> E["_AgeostrophicWindVariable"]
    A --> F["LapseRate"]
    A --> G["TotalColumnWater"]
    A --> H["PrecipitationAccumulation"]
    A --> I["ZonalEnergySpectrum"]
    
    B --> J["WindSpeed"]
    
    C --> K["WindDivergence"]
    C --> L["WindVorticity"]
    C --> M["VerticalVelocity"]
    C --> N["EddyKineticEnergy"]
    
    D --> O["GeostrophicWindSpeed"]
    D --> P["UComponentOfGeostrophicWind"]
    D --> Q["VComponentOfGeostrophicWind"]
    
    E --> R["AgeostrophicWindSpeed"]
    E --> S["UComponentOfAgeostrophicWind"]
    E --> T["VComponentOfAgeostrophicWind"]
    
    H --> U["AggregatePrecipitationAccumulation"]
```

**Sources:** [weatherbench2/derived_variables.py:60-773]()

### Variable Categories

#### Wind Variables
- **`WindSpeed`**: Computes magnitude from U and V components using `np.sqrt(u**2 + v**2)`
- **`WindDivergence`**: Horizontal divergence using finite differences
- **`WindVorticity`**: Relative vorticity (curl) computation
- **`VerticalVelocity`**: Integrates continuity equation in pressure coordinates

#### Geostrophic Wind Variables
- **`GeostrophicWindSpeed`**: Wind speed in geostrophic balance from geopotential gradients
- **`UComponentOfGeostrophicWind`**: East-west geostrophic wind component
- **`VComponentOfGeostrophicWind`**: North-south geostrophic wind component

#### Atmospheric Variables
- **`LapseRate`**: Temperature gradient with respect to height
- **`TotalColumnWater`**: Vertically integrated water species
- **`RelativeHumidity`**: Calculated from specific humidity using Bolton 1980 formula
- **`IntegratedWaterTransport`**: Atmospheric river diagnostic

#### Precipitation Variables
- **`PrecipitationAccumulation`**: Computes accumulations over specified time periods
- **`AggregatePrecipitationAccumulation`**: Aggregates shorter accumulations into longer periods

#### Spectral Analysis
- **`ZonalEnergySpectrum`**: Computes energy spectrum along longitude using FFT

**Sources:** [weatherbench2/derived_variables.py:77-721]()

## Configuration and Usage

### Pre-defined Variables Dictionary

The system includes a comprehensive dictionary of commonly used derived variables accessible through `DERIVED_VARIABLE_DICT`:

```python
DERIVED_VARIABLE_DICT = {
    'wind_speed': WindSpeed(u_name='u_component_of_wind', v_name='v_component_of_wind'),
    '10m_wind_speed': WindSpeed(u_name='10m_u_component_of_wind', v_name='10m_v_component_of_wind'),
    'divergence': WindDivergence(),
    'vorticity': WindVorticity(),
    # ... additional variables
}
```

**Sources:** [weatherbench2/derived_variables.py:724-773]()

### Command Line Interface

The `compute_derived_variables.py` script provides the main interface for adding derived variables to datasets:

| Flag | Purpose | Default |
|------|---------|---------|
| `--input_path` | Source Zarr dataset path | None |
| `--output_path` | Output Zarr dataset path | None |
| `--derived_variables` | Comma-separated list of variables to compute | Default list |
| `--preexisting_variables_to_remove` | Variables to remove before computation | [] |
| `--working_chunks` | Chunk sizes for computation | Input chunks |

**Sources:** [scripts/compute_derived_variables.py:64-124]()

## Processing Pipeline Integration

### Apache Beam Integration

The system integrates with Apache Beam for distributed processing, supporting both local and cloud-based computation:

```mermaid
graph LR
    A["Input Zarr"] --> B["DatasetToChunks"]
    B --> C["Variable Validation"]
    C --> D["Branch by Rechunking Needs"]
    
    D --> E["No Rechunking Path"]
    D --> F["Rechunking Path"]
    
    E --> G["Compute Derived Variables"]
    F --> H["Rechunk In"] --> I["Compute Variables"] --> J["Rechunk Out"]
    
    G --> K["ChunksToZarr"]
    J --> K
    K --> L["Output Zarr"]
```

**Sources:** [scripts/compute_derived_variables.py:245-309]()

### Rechunking Strategy

Variables requiring temporal operations (like precipitation accumulations) follow a different processing path with rechunking to ensure efficient computation across the time dimension. The system automatically determines which variables need rechunking based on their `core_dims` properties.

**Sources:** [scripts/compute_derived_variables.py:217-244]()

### Computation Workflow

1. **Validation**: Ensures all base variables exist in source dataset
2. **Template Creation**: Builds output dataset schema including derived variables
3. **Chunked Processing**: Applies `_add_derived_variables` function to each chunk
4. **Output**: Writes enhanced dataset with both original and derived variables

**Sources:** [scripts/compute_derived_variables.py:192-221]()

---

# Page: Data Preparation Scripts

# Data Preparation Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/compute_climatology.py](scripts/compute_climatology.py)
- [scripts/regrid.py](scripts/regrid.py)
- [scripts/regrid_test.py](scripts/regrid_test.py)
- [scripts/resample_in_time.py](scripts/resample_in_time.py)
- [scripts/resample_in_time_test.py](scripts/resample_in_time_test.py)
- [scripts/slice_dataset.py](scripts/slice_dataset.py)
- [scripts/slice_dataset_test.py](scripts/slice_dataset_test.py)
- [weatherbench2/flag_utils.py](weatherbench2/flag_utils.py)
- [weatherbench2/regridding.py](weatherbench2/regridding.py)
- [weatherbench2/regridding_test.py](weatherbench2/regridding_test.py)
- [weatherbench2/test_utils.py](weatherbench2/test_utils.py)

</details>



This document covers the data preparation scripts that transform raw weather datasets into formats suitable for evaluation. These scripts handle essential preprocessing tasks including dataset slicing, climatology computation, time resampling, and spatial regridding.

For information about derived variable computation, see [Derived Variables System](#3.1). For evaluation configuration and execution, see [Core Evaluation Framework](#2).

## Overview

WeatherBench2 provides several Apache Beam-based scripts that perform distributed data preprocessing operations on large weather datasets stored in Zarr format. These scripts transform data along temporal, spatial, and variable dimensions to prepare datasets for evaluation.

```mermaid
graph TB
    subgraph "Input Data"
        A[Raw Zarr Datasets]
        B[Forecast Data]
        C[Observation Data]
    end
    
    subgraph "Data Preparation Scripts"
        D["slice_dataset.py<br/>Dataset Slicing"]
        E["compute_climatology.py<br/>Climatology Statistics"]
        F["resample_in_time.py<br/>Time Resampling"]
        G["regrid.py<br/>Spatial Regridding"]
    end
    
    subgraph "Processed Data"
        H[Sliced Datasets]
        I[Climatological Statistics]
        J[Resampled Time Series]
        K[Regridded Spatial Data]
    end
    
    subgraph "Support Systems"
        L["xarray-beam<br/>Distributed Processing"]
        M["Apache Beam<br/>Pipeline Framework"]
        N["flag_utils.py<br/>Command Line Parsing"]
    end
    
    A --> D
    B --> D
    C --> D
    
    A --> E
    A --> F
    A --> G
    
    D --> H
    E --> I
    F --> J
    G --> K
    
    L --> D
    L --> E
    L --> F
    L --> G
    
    M --> L
    N --> D
    N --> E
    N --> F
    N --> G
```

Sources: [scripts/slice_dataset.py:1-311](), [scripts/compute_climatology.py:1-436](), [scripts/resample_in_time.py:1-408](), [scripts/regrid.py:1-176]()

## Dataset Slicing

The `slice_dataset.py` script provides comprehensive dataset slicing capabilities using xarray's selection methods. It supports both label-based and integer-based indexing with flexible syntax for specifying ranges and lists.

### Selection Methods

```mermaid
graph LR
    subgraph "Selection Operations"
        A["_get_selections()"]
        B["sel operations<br/>Label-based"]
        C["isel operations<br/>Index-based"] 
        D["drop_sel operations<br/>Label-based dropping"]
        E["drop_isel operations<br/>Index-based dropping"]
    end
    
    subgraph "Selection Syntax"
        F["dimension_start=value"]
        G["dimension_stop=value"]
        H["dimension_step=value"]
        I["dimension_list=val1+val2+val3"]
    end
    
    subgraph "Variable Operations"
        J["keep_variables"]
        K["drop_variables"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    F --> A
    G --> A
    H --> A
    I --> A
    
    J --> L[Variable Filtering]
    K --> L
```

Sources: [scripts/slice_dataset.py:59-137](), [scripts/slice_dataset.py:192-247]()

### Key Configuration Flags

| Flag | Purpose | Example |
|------|---------|---------|
| `--sel` | Label-based selection | `"time_start=2020,time_stop=2021,longitude_step=60"` |
| `--isel` | Index-based selection | `"latitude_stop=5,longitude_start=0"` |
| `--drop_variables` | Variables to remove | `"temp_variable,unused_field"` |
| `--keep_variables` | Variables to retain | `"temperature,geopotential"` |
| `--make_dims_increasing` | Ensure dimension ordering | `"latitude"` |

The script processes selections through the `_get_selections` function which parses dimension-value pairs and constructs appropriate slice objects for xarray operations.

Sources: [scripts/slice_dataset.py:192-247](), [scripts/slice_dataset.py:56-173]()

## Climatology Computation

The `compute_climatology.py` script calculates climatological statistics from historical weather data, supporting both hourly and daily climatologies with configurable statistics and time windows.

### Statistical Operations

```mermaid
graph TB
    subgraph "Climatology Pipeline"
        A["obs_chunk"]
        B["compute_stat_chunk()"]
        C["compute_seeps_chunk()"]
        D["Statistics Classes"]
    end
    
    subgraph "Statistics Classes"
        E["Quantile<br/>quantiles computation"]
        F["SEEPSThreshold<br/>precipitation thresholds"]
    end
    
    subgraph "Utility Functions"
        G["utils.compute_hourly_stat()"]
        H["utils.compute_daily_stat()"]
        I["utils.compute_hourly_stat_fast()"]
        J["utils.compute_daily_stat_fast()"]
    end
    
    subgraph "Output Statistics"
        K["mean climatology"]
        L["std climatology"] 
        M["quantile climatology"]
        N["SEEPS thresholds"]
    end
    
    A --> B
    A --> C
    
    B --> E
    C --> F
    
    E --> D
    F --> D
    
    B --> G
    B --> H
    B --> I
    B --> J
    
    G --> K
    H --> L
    I --> M
    J --> N
```

Sources: [scripts/compute_climatology.py:130-178](), [scripts/compute_climatology.py:219-270](), [scripts/compute_climatology.py:180-217]()

### Computation Methods

The script supports two computation methods controlled by the `--method` flag:

- **Explicit method**: Stack years first, apply rolling window, then compute weighted statistics
- **Fast method**: Compute statistics over day-of-year first, then apply weighted smoothing

Key parameters include window size (default 61 days), climatology period (1990-2020), and frequency (hourly/daily).

Sources: [scripts/compute_climatology.py:104-114](), [scripts/compute_climatology.py:252-268]()

## Time Resampling

The `resample_in_time.py` script transforms data to new temporal resolutions, supporting both resampling and rolling window approaches with configurable statistics.

### Resampling Pipeline

```mermaid
graph TB
    subgraph "Time Resampling Core"
        A["resample_in_time_chunk()"]
        B["resample_in_time_core()"]
        C["method selection"]
    end
    
    subgraph "Resampling Methods"
        D["xr.Dataset.resample()"]
        E["xr.Dataset.rolling()"]
    end
    
    subgraph "Statistics"
        F["mean_vars"]
        G["min_vars"] 
        H["max_vars"]
        I["add_mean_suffix"]
    end
    
    subgraph "Time Dimensions"
        J["time dimension"]
        K["prediction_timedelta dimension"]
    end
    
    A --> B
    B --> C
    
    C --> D
    C --> E
    
    A --> F
    A --> G
    A --> H
    A --> I
    
    B --> J
    B --> K
```

Sources: [scripts/resample_in_time.py:183-241](), [scripts/resample_in_time.py:243-270]()

### Configuration Options

The script provides flexible configuration through flags:

- `--method`: Choose between `resample` and `rolling` approaches
- `--period`: Temporal period (e.g., "1d", "1w", "5d")
- `--mean_vars`, `--min_vars`, `--max_vars`: Variables for each statistic
- `--time_dim`: Time dimension name (default: "time")
- `--skipna`: Whether to skip NaN values

Both methods ensure consistent time alignment where output at time T uses data from window [T, T + period].

Sources: [scripts/resample_in_time.py:69-163](), [scripts/resample_in_time.py:295-308]()

## Spatial Regridding

The `regrid.py` script performs horizontal regridding between different spatial grids using conservative, bilinear, or nearest neighbor interpolation methods.

### Regridding Architecture

```mermaid
graph TB
    subgraph "Regridding Pipeline"
        A["source_ds"]
        B["Grid.from_degrees()"]
        C["regridder_cls selection"]
        D["regridder.regrid_dataset()"]
    end
    
    subgraph "Grid Configuration"
        E["longitude_values()"]
        F["latitude_values()"]
        G["LongitudeScheme"]
        H["LatitudeSpacing"]
    end
    
    subgraph "Regridder Classes"
        I["ConservativeRegridder"]
        J["BilinearRegridder"]
        K["NearestRegridder"]
    end
    
    subgraph "Grid Properties"
        L["EQUIANGULAR_WITH_POLES"]
        M["EQUIANGULAR_WITHOUT_POLES"]
        N["START_AT_ZERO"]
        O["CENTER_AT_ZERO"]
    end
    
    A --> B
    B --> C
    C --> D
    
    B --> E
    B --> F
    
    E --> G
    F --> H
    
    C --> I
    C --> J
    C --> K
    
    G --> N
    G --> O
    H --> L
    H --> M
```

Sources: [scripts/regrid.py:99-175](), [weatherbench2/regridding.py:44-82](), [weatherbench2/regridding.py:117-150]()

### Regridding Methods

The script supports three interpolation methods:

- **Conservative**: Area-weighted conservative regridding, suitable for coarsening
- **Bilinear**: Linear interpolation, suitable for refinement  
- **Nearest**: Nearest neighbor, suitable for categorical data

Grid configuration includes latitude spacing (with/without poles) and longitude schemes (starting at 0° or centered at 0°).

Sources: [scripts/regrid.py:126-134](), [weatherbench2/regridding.py:198-418]()

## Common Patterns

All data preparation scripts share common architectural patterns:

### Apache Beam Integration

```mermaid
graph LR
    subgraph "Beam Pipeline Pattern"
        A["xbeam.DatasetToChunks"]
        B["xbeam.Rechunk"] 
        C["beam.MapTuple"]
        D["xbeam.ChunksToZarr"]
    end
    
    subgraph "Processing Functions"
        E["chunk processing function"]
        F["functools.partial"]
        G["configuration parameters"]
    end
    
    A --> B
    B --> C
    C --> D
    
    C --> E
    E --> F
    F --> G
```

Sources: [scripts/compute_climatology.py:358-431](), [scripts/slice_dataset.py:285-304](), [scripts/resample_in_time.py:362-403]()

### Flag Configuration

All scripts use the `flag_utils` module for parsing command-line arguments, particularly for chunk specifications and dimension-value pairs. The `DEFINE_chunks` and `DEFINE_dim_value_pairs` functions provide consistent interfaces for spatial and temporal configuration.

Sources: [weatherbench2/flag_utils.py:64-139](), [scripts/compute_climatology.py:82-128]()

---

# Page: Probabilistic Forecast Generation

# Probabilistic Forecast Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/compute_probabilistic_climatological_forecasts.py](scripts/compute_probabilistic_climatological_forecasts.py)
- [scripts/compute_probabilistic_climatological_forecasts_test.py](scripts/compute_probabilistic_climatological_forecasts_test.py)

</details>



This document covers the system for generating probabilistic climatological forecasts by sampling from historical weather data. These forecasts serve as baseline reference forecasts for evaluation in the WeatherBench2 framework, providing ensemble predictions based on historical patterns rather than numerical weather models.

For information about evaluating these forecasts against observations, see [Core Evaluation Framework](#2). For details about derived weather variables that can be computed from these forecasts, see [Derived Variables System](#3.1).

## Overview

The probabilistic forecast generation system creates ensemble forecasts by sampling contiguous segments from historical ground truth data. Each forecast consists of multiple ensemble members (realizations) that represent different possible weather trajectories based on historical variability.

```mermaid
graph TB
    subgraph "Input Data"
        A[HistoricalWeather]
        B["INPUT_PATH<br/>Historical observations"]
    end
    
    subgraph "Sampling Configuration"
        C["CLIMATOLOGY_START_YEAR<br/>CLIMATOLOGY_END_YEAR"]
        D["DAY_WINDOW_SIZE<br/>Perturbation range"]
        E["ENSEMBLE_SIZE<br/>Number of realizations"]
    end
    
    subgraph "Core Processing"
        F["_get_sampled_init_times()<br/>Sample historical times"]
        G["_emit_sampled_weather()<br/>Extract weather segments"]
        H["main()<br/>Orchestrate pipeline"]
    end
    
    subgraph "Output"
        I["OUTPUT_PATH<br/>Probabilistic forecasts"]
        J["Dimensions:<br/>time, prediction_timedelta,<br/>realization, lat, lon"]
    end
    
    A --> F
    B --> G
    C --> F
    D --> F
    E --> F
    F --> G
    G --> H
    H --> I
    
    classDef input fill:#e1f5fe
    classDef process fill:#f3e5f5
    classDef output fill:#e8f5e8
    
    class A,B input
    class C,D,E,F,G,H process
    class I,J output
```

Sources: [scripts/compute_probabilistic_climatological_forecasts.py:15-87]()

## Sampling Strategy

The system implements a sophisticated sampling strategy that creates ensemble forecasts by perturbing historical initial times. For each output forecast time `T`, the algorithm samples multiple historical times `{t1, t2, ...}` and uses the weather sequences starting from those times as ensemble members.

### Perturbation Algorithm

```mermaid
graph TD
    subgraph "Input Parameters"
        A["Output time T<br/>(year, month, day, hour)"]
        B["CLIMATOLOGY_START_YEAR<br/>CLIMATOLOGY_END_YEAR"]
        C["DAY_WINDOW_SIZE<br/>±N days perturbation"]
    end
    
    subgraph "Sampling Process"
        D["_get_possible_year_values()<br/>Generate year pool"]
        E["_get_possible_day_perturbation_values()<br/>Generate day offsets"]
        F["Sample random year y<br/>from climatology period"]
        G["Sample day offset δ<br/>from [-N/2, +N/2]"]
        H["Construct sampled time:<br/>t.year = y<br/>t.day = (T.day + δ) % days_in_year<br/>t.hour = T.hour"]
    end
    
    subgraph "Edge Behavior"
        I["INITIAL_TIME_EDGE_BEHAVIOR"]
        J["WRAP_YEAR:<br/>Wrap around year boundary"]
        K["REFLECT_RANGE:<br/>Reflect at climatology edges"]
        L["NO_EDGE:<br/>Allow beyond climatology"]
    end
    
    A --> F
    B --> D
    C --> E
    D --> F
    E --> G
    F --> H
    G --> H
    H --> I
    I --> J
    I --> K
    I --> L
```

Sources: [scripts/compute_probabilistic_climatological_forecasts.py:396-689](), [scripts/compute_probabilistic_climatological_forecasts.py:344-382]()

### Edge Behavior Options

The system handles cases where day perturbations would extend beyond year boundaries through three strategies:

| Behavior | Description | Use Case |
|----------|-------------|----------|
| `WRAP_YEAR` | Day perturbations wrap around year boundaries (e.g., Dec 31 + 5 days → Jan 5) | Default behavior ensuring samples stay within selected years |
| `REFLECT_RANGE` | Perturbations reflect at climatology boundaries but extend across years otherwise | IID sampling ensuring uniform distribution |
| `NO_EDGE` | Allow perturbations to extend beyond climatology range | When input data extends beyond climatology period |

Sources: [scripts/compute_probabilistic_climatological_forecasts.py:182-201](), [scripts/compute_probabilistic_climatological_forecasts.py:612-647]()

## Configuration Parameters

The system uses extensive flag-based configuration to control sampling behavior and output characteristics.

### Core Sampling Parameters

```mermaid
graph LR
    subgraph "Time Configuration"
        A["INITIAL_TIME_START<br/>INITIAL_TIME_END<br/>INITIAL_TIME_SPACING"]
        B["FORECAST_DURATION<br/>TIMEDELTA_SPACING"]
    end
    
    subgraph "Sampling Configuration"
        C["ENSEMBLE_SIZE<br/>Number of realizations"]
        D["DAY_WINDOW_SIZE<br/>Perturbation range in days"]
        E["WITH_REPLACEMENT<br/>Sampling strategy"]
    end
    
    subgraph "Advanced Options"
        F["SAMPLE_HOLD_DAYS<br/>Temporal consistency"]
        G["LEAVE_OUT_IF_IN_CLIMATOLOGY<br/>Exclude forecast year"]
        H["NUM_YEARS_TO_EXCLUDE<br/>Additional exclusions"]
    end
    
    A --> Processing["_get_sampled_init_times()"]
    B --> Processing
    C --> Processing
    D --> Processing
    E --> Processing
    F --> Processing
    G --> Processing
    H --> Processing
```

Sources: [scripts/compute_probabilistic_climatological_forecasts.py:106-278]()

### Special Sampling Features

**Sample Hold Days**: The `SAMPLE_HOLD_DAYS` parameter enables temporal consistency by fixing the perturbation pattern for consecutive forecast times. This emulates forecast models that may maintain seasonal or subseasonal biases.

**Leave-out Strategy**: When `LEAVE_OUT_IF_IN_CLIMATOLOGY=True`, the system excludes the forecast year and subsequent years from the sampling pool, preventing data leakage when generating forecasts for times within the climatology period.

Sources: [scripts/compute_probabilistic_climatological_forecasts.py:171-181](), [scripts/compute_probabilistic_climatological_forecasts.py:256-274]()

## Processing Pipeline

The system uses Apache Beam for distributed processing with xarray-beam for efficient handling of large weather datasets.

### Data Flow Architecture

```mermaid
graph TB
    subgraph "Input Processing"
        A["xbeam.open_zarr(INPUT_PATH)"]
        B["Variable and level selection"]
        C["_check_input_spacing_and_time_flags()"]
    end
    
    subgraph "Sampling Generation"
        D["_get_sampled_init_times()<br/>Generate sample times matrix"]
        E["sampled_times_for_timedelta()<br/>Add forecast lead times"]
        F["times_needed_for_sampling<br/>Unique times to read"]
    end
    
    subgraph "Beam Pipeline"
        G["DatasetToChunks<br/>Chunk input data"]
        H["CoGroupByKey<br/>Group by time"]
        I["_emit_sampled_weather()<br/>Scatter to output times"]
        J["Rechunk<br/>Optimize output chunks"]
        K["ChunksToZarr<br/>Write output"]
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
```

Sources: [scripts/compute_probabilistic_climatological_forecasts.py:803-1017]()

### Key Processing Functions

**`_emit_sampled_weather()`**: The core Apache Beam processing function that scatters input weather chunks to multiple output forecast times and ensemble members. It handles the dimension expansion from input time series to output forecast structure.

**`main()`**: Orchestrates the entire pipeline including input validation, template creation, and Beam pipeline execution. It manages chunk sizes and ensures efficient data flow through the distributed processing system.

Sources: [scripts/compute_probabilistic_climatological_forecasts.py:754-801](), [scripts/compute_probabilistic_climatological_forecasts.py:803-1017]()

## Output Data Structure

The generated probabilistic forecasts follow the WeatherBench2 schema with additional ensemble and forecast dimensions.

### Output Dimensions

| Dimension | Description | Source |
|-----------|-------------|--------|
| `time` | Initial forecast times | `INITIAL_TIME_START` to `INITIAL_TIME_END` |
| `prediction_timedelta` | Forecast lead times | `0` to `FORECAST_DURATION` by `TIMEDELTA_SPACING` |
| `realization` | Ensemble member index | `0` to `ENSEMBLE_SIZE-1` |
| `latitude`, `longitude` | Spatial coordinates | Inherited from input |
| `level` | Pressure levels | Inherited from input |

### Optional Source Time Tracking

When `ADD_SOURCE_TIME=True`, the system includes a `source_time` variable that records which historical time was used for each forecast sample. This enables detailed analysis of the sampling patterns and verification of the algorithm.

```mermaid
graph LR
    subgraph "Standard Output"
        A["Weather variables<br/>(temperature, geopotential, etc.)"]
        B["Coordinates<br/>(time, prediction_timedelta, realization)"]
    end
    
    subgraph "Optional Tracking"
        C["source_time variable<br/>Historical time used for each sample"]
        D["Enables sampling verification<br/>and pattern analysis"]
    end
    
    A --> Output["Zarr Dataset"]
    B --> Output
    C --> Output
    C --> D
```

Sources: [scripts/compute_probabilistic_climatological_forecasts.py:218-225](), [scripts/compute_probabilistic_climatological_forecasts.py:866-883]()

### Chunking Strategy

The system implements a sophisticated chunking strategy to optimize both memory usage and I/O performance. Input data is rechunked to single time slices for efficient scattering, then rechunked again for optimal output storage.

Sources: [scripts/compute_probabilistic_climatological_forecasts.py:919-942](), [scripts/compute_probabilistic_climatological_forecasts.py:1001-1016]()

---

# Page: Analysis and Statistical Scripts

# Analysis and Statistical Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/compute_averages.py](scripts/compute_averages.py)
- [scripts/compute_averages_test.py](scripts/compute_averages_test.py)
- [scripts/compute_ensemble_mean.py](scripts/compute_ensemble_mean.py)
- [scripts/compute_ensemble_mean_test.py](scripts/compute_ensemble_mean_test.py)
- [scripts/compute_quantiles.py](scripts/compute_quantiles.py)
- [scripts/compute_quantiles_test.py](scripts/compute_quantiles_test.py)
- [scripts/compute_zonal_energy_spectrum.py](scripts/compute_zonal_energy_spectrum.py)

</details>



This document covers the analysis and statistical computation scripts in WeatherBench2 that perform advanced mathematical operations on weather datasets. These scripts implement spectral analysis, ensemble processing, statistical aggregation, and quantile computation using distributed processing frameworks.

For data preparation operations like slicing and regridding, see [Data Preparation Scripts](#3.2). For derived variable computation, see [Derived Variables System](#3.1). For temporal data manipulation, see [Time Series and Temporal Processing](#3.5).

## Overview

The analysis scripts provide computational tools for reducing large weather datasets along various dimensions and extracting statistical summaries. All scripts leverage Apache Beam for distributed processing and xarray-beam for efficient chunked operations on multi-dimensional arrays.

### Script Categories

| Script Category | Primary Scripts | Purpose |
|----------------|----------------|---------|
| Statistical Aggregation | `compute_averages.py`, `compute_quantiles.py` | Dimensional reduction and statistical summaries |
| Ensemble Processing | `compute_ensemble_mean.py` | Ensemble forecast analysis |
| Spectral Analysis | `compute_zonal_energy_spectrum.py` | Frequency domain analysis |

## Analysis Workflow Architecture

```mermaid
graph TB
    subgraph "Input Data"
        A["Weather Dataset<br/>(Zarr/NetCDF)"]
    end
    
    subgraph "Analysis Scripts"
        B["compute_averages.py<br/>Statistical Averaging"]
        C["compute_quantiles.py<br/>Quantile Computation"]
        D["compute_ensemble_mean.py<br/>Ensemble Processing"]
        E["compute_zonal_energy_spectrum.py<br/>Spectral Analysis"]
    end
    
    subgraph "Processing Infrastructure"
        F["Apache Beam<br/>Distributed Processing"]
        G["xarray-beam<br/>Chunked Operations"]
        H["_impose_data_selection<br/>Common Data Filtering"]
    end
    
    subgraph "Analysis Outputs"
        I["Averaged Data<br/>Reduced Dimensions"]
        J["Quantile Data<br/>Statistical Distributions"]
        K["Ensemble Mean<br/>Deterministic Forecast"]
        L["Power Spectra<br/>Frequency Domain"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    B --> F
    C --> F
    D --> F
    E --> F
    
    F --> G
    B --> H
    C --> H
    D --> H
    E --> H
    
    B --> I
    C --> J
    D --> K
    E --> L
```

**Sources:** [scripts/compute_averages.py:1-171](), [scripts/compute_quantiles.py:1-264](), [scripts/compute_ensemble_mean.py:1-146](), [scripts/compute_zonal_energy_spectrum.py:1-246]()

## Statistical Analysis Scripts

### Dimensional Averaging with `compute_averages.py`

The `compute_averages.py` script performs statistical averaging over user-specified dimensions with support for area-weighted calculations.

#### Core Implementation

```mermaid
graph LR
    subgraph "Data Selection"
        A["_impose_data_selection"]
        B["Time/Variable/Level<br/>Filtering"]
    end
    
    subgraph "Weight Calculation"
        C["metrics.get_lat_weights"]
        D["Area Weighting<br/>for Latitude"]
    end
    
    subgraph "Beam Processing"
        E["xbeam.DatasetToChunks"]
        F["beam.MapTuple<br/>Weight Application"]
        G["xbeam.Mean"]
    end
    
    subgraph "Output"
        H["xbeam.ChunksToZarr"]
        I["Averaged Dataset"]
    end
    
    A --> B
    B --> E
    C --> D
    D --> F
    E --> F
    F --> G
    G --> H
    H --> I
```

Key functions:
- [`_impose_data_selection`](scripts/compute_averages.py:109-123): Filters dataset by time range, variables, and pressure levels
- [`metrics.get_lat_weights`](scripts/compute_averages.py:138): Computes area weights for latitude averaging
- [`xbeam.Mean`](scripts/compute_averages.py:157-159): Performs distributed averaging operation

**Sources:** [scripts/compute_averages.py:109-166](), [scripts/compute_averages_test.py:28-103]()

### Quantile Computation with `compute_quantiles.py`

The `compute_quantiles.py` script computes statistical quantiles across specified dimensions using rechunking strategies for memory efficiency.

#### Processing Pipeline

```mermaid
graph TB
    subgraph "Chunk Processing"
        A["evaluate_chunk"]
        B["_evaluate_chunk_core"]
        C["xr.Dataset.quantile"]
    end
    
    subgraph "Rechunking Strategy"
        D["working_chunks<br/>In-memory Size Control"]
        E["output_chunks<br/>Final Chunk Layout"]
        F["xbeam.Rechunk<br/>Twice"]
    end
    
    subgraph "Memory Management"
        G["itemsize Calculation"]
        H["Preserved Dimensions<br/>Identification"]
        I["Template Generation"]
    end
    
    A --> B
    B --> C
    D --> F
    E --> F
    G --> F
    H --> I
    I --> D
```

Key functions:
- [`evaluate_chunk`](scripts/compute_quantiles.py:158-165): Wrapper for chunk-level quantile computation
- [`_evaluate_chunk_core`](scripts/compute_quantiles.py:168-183): Core quantile calculation logic
- [`_get_preserve_dims`](scripts/compute_quantiles.py:136-138): Identifies dimensions preserved after reduction

**Sources:** [scripts/compute_quantiles.py:158-184](), [scripts/compute_quantiles.py:186-256](), [scripts/compute_quantiles_test.py:12-143]()

## Ensemble Processing Scripts

### Ensemble Mean Calculation

The `compute_ensemble_mean.py` script reduces ensemble forecasts to deterministic means by averaging over the realization dimension.

#### Ensemble Reduction Flow

```mermaid
graph LR
    subgraph "Input Processing"
        A["Ensemble Dataset<br/>with realization dim"]
        B["_impose_data_selection<br/>Time/Variable Filtering"]
    end
    
    subgraph "Template Creation"
        C["xbeam.make_template<br/>Remove realization"]
        D["Template Dataset<br/>No realization dim"]
    end
    
    subgraph "Mean Computation"
        E["xbeam.DatasetToChunks<br/>split_vars=True"]
        F["xbeam.Mean<br/>REALIZATION_NAME"]
        G["xbeam.ChunksToZarr"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

Key constants and functions:
- [`REALIZATION`](scripts/compute_ensemble_mean.py:43): Default realization dimension name
- [`REALIZATION_NAME`](scripts/compute_ensemble_mean.py:48-52): Configurable realization dimension
- Template creation: [lines 116-120](scripts/compute_ensemble_mean.py:116-120)

**Sources:** [scripts/compute_ensemble_mean.py:111-141](), [scripts/compute_ensemble_mean_test.py:27-80]()

## Spectral Analysis Scripts

### Zonal Energy Spectrum Analysis

The `compute_zonal_energy_spectrum.py` script computes power spectra in the zonal direction using the `ZonalEnergySpectrum` derived variable.

#### Spectral Analysis Pipeline

```mermaid
graph TB
    subgraph "Derived Variable System"
        A["ZonalEnergySpectrum<br/>derived_variables"]
        B["_make_derived_variables_ds<br/>Compute Spectra"]
        C["_make_template<br/>Output Structure"]
    end
    
    subgraph "Dimension Transformation"
        D["longitude → zonal_wavenumber"]
        E["_output_dims<br/>Canonical Ordering"]
        F["AVERAGING_DIMS<br/>Time Averaging"]
    end
    
    subgraph "Beam Processing"
        G["xbeam.DatasetToChunks"]
        H["beam.MapTuple<br/>Spectrum Computation"]
        I["xbeam.SplitVariables"]
        J["_strip_offsets"]
        K["xbeam.Mean<br/>Temporal Averaging"]
    end
    
    A --> B
    B --> C
    D --> E
    E --> F
    G --> H
    H --> I
    I --> J
    J --> K
```

Key functions:
- [`_make_derived_variables_ds`](scripts/compute_zonal_energy_spectrum.py:109-119): Computes power spectra for all variables
- [`_make_template`](scripts/compute_zonal_energy_spectrum.py:122-150): Creates output template with correct dimensions
- [`_output_dims`](scripts/compute_zonal_energy_spectrum.py:153-165): Maps longitude to zonal_wavenumber
- [`_strip_offsets`](scripts/compute_zonal_energy_spectrum.py:189-196): Removes invalid coordinate offsets

**Sources:** [scripts/compute_zonal_energy_spectrum.py:109-150](), [scripts/compute_zonal_energy_spectrum.py:153-196](), [scripts/compute_zonal_energy_spectrum.py:217-241]()

## Common Patterns and Infrastructure

### Shared Data Selection Pattern

All analysis scripts implement a common `_impose_data_selection` function pattern for consistent data filtering:

| Parameter | Purpose | Scripts Using |
|-----------|---------|---------------|
| `TIME_START`/`TIME_STOP` | Temporal range selection | All scripts |
| `VARIABLES` | Variable subset selection | `compute_averages.py`, `compute_ensemble_mean.py`, `compute_quantiles.py` |
| `LEVELS` | Pressure level selection | `compute_averages.py`, `compute_quantiles.py`, `compute_zonal_energy_spectrum.py` |

### Apache Beam Integration

All scripts follow consistent Beam pipeline patterns:

```mermaid
graph LR
    subgraph "Standard Beam Pattern"
        A["xbeam.DatasetToChunks"]
        B["Processing Transform<br/>(MapTuple/Mean/etc)"]
        C["xbeam.ChunksToZarr"]
    end
    
    subgraph "Common Flags"
        D["RUNNER<br/>Beam Runner Type"]
        E["NUM_THREADS<br/>Parallel I/O"]
        F["FANOUT<br/>Combine Optimization"]
    end
    
    A --> B
    B --> C
    D --> A
    E --> A
    E --> C
    F --> B
```

### Memory and Performance Optimization

Scripts employ several optimization strategies:

- **Chunking Control**: `working_chunks` vs `output_chunks` in `compute_quantiles.py`
- **Variable Splitting**: `split_vars=True` for independent variable processing
- **Fanout Optimization**: CombineFn fanout for large reductions
- **Template-based Processing**: Pre-computed output schemas for efficiency

**Sources:** [scripts/compute_quantiles.py:107-133](), [scripts/compute_averages.py:94-104](), [scripts/compute_ensemble_mean.py:66-86](), [scripts/compute_zonal_energy_spectrum.py:95-106]()

---

# Page: Time Series and Temporal Processing

# Time Series and Temporal Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/compute_climatology_test.py](scripts/compute_climatology_test.py)
- [scripts/compute_statistical_moments.py](scripts/compute_statistical_moments.py)
- [scripts/expand_climatology.py](scripts/expand_climatology.py)
- [scripts/expand_climatology_test.py](scripts/expand_climatology_test.py)
- [scripts/index_on_valid_time.py](scripts/index_on_valid_time.py)
- [scripts/index_on_valid_time_test.py](scripts/index_on_valid_time_test.py)
- [scripts/resample_daily.py](scripts/resample_daily.py)

</details>



This document covers WeatherBench2's utilities for manipulating temporal dimensions in weather datasets, including resampling time series to different frequencies, expanding climatologies across time periods, converting between forecast time coordinate systems, and computing temporal statistics.

For information about data preprocessing and general dataset manipulation, see [Data Preparation Scripts](#3.2). For statistical analysis beyond temporal processing, see [Analysis and Statistical Scripts](#3.4).

## Overview

WeatherBench2 provides several scripts for temporal data processing that handle common weather forecasting workflow requirements:

- **Daily resampling**: Converting higher-frequency data (e.g., hourly) to daily resolution with various statistics
- **Climatology expansion**: Converting day-of-year climatologies into full time series for specific date ranges  
- **Forecast time indexing**: Transforming between initialization time and valid time coordinate systems
- **Temporal statistical moments**: Computing statistical aggregations over time dimensions

```mermaid
graph TB
    subgraph "Input Data Types"
        A["Hourly/Sub-daily Data<br/>High frequency observations"]
        B["Climatology Data<br/>dayofyear + hour coordinates"]
        C["Forecast Data<br/>(init_time, prediction_timedelta)"]
        D["Time Series Data<br/>General temporal datasets"]
    end
    
    subgraph "Temporal Processing Scripts"
        E["resample_daily.py<br/>Time frequency conversion"]
        F["expand_climatology.py<br/>Climatology time expansion"]
        G["index_on_valid_time.py<br/>Forecast time indexing"]
        H["compute_statistical_moments.py<br/>Temporal statistics"]
    end
    
    subgraph "Output Data Types"
        I["Daily Resolution Data<br/>mean, min, max statistics"]
        J["Expanded Climatology<br/>Full time series"]
        K["Valid-time Indexed Forecasts<br/>(valid_time, prediction_timedelta)"]
        L["Statistical Moments<br/>Temporal aggregations"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
    
    E --> I
    F --> J
    G --> K
    H --> L
    
    classDef script fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    classDef data fill:#f3e5f5,stroke:#4a148c,stroke-width:1px
    
    class E,F,G,H script
    class A,B,C,D,I,J,K,L data
```

Sources: [scripts/resample_daily.py](), [scripts/expand_climatology.py](), [scripts/index_on_valid_time.py](), [scripts/compute_statistical_moments.py]()

## Daily Time Resampling

The `resample_daily.py` script converts time series data to daily resolution using either resampling or rolling window approaches. It supports multiple temporal statistics and handles special cases for accumulative variables.

### Core Functionality

The main processing function `resample_in_time_chunk` handles individual data chunks:

| Parameter | Description |
|-----------|-------------|
| `method` | Either `"resample"` or `"roll"` for different aggregation approaches |
| `period` | Time frequency string (e.g., `"1d"`, `"7d"`) |
| `statistic` | Aggregation method: `"mean"`, `"min"`, or `"max"` |
| `add_statistic_suffix` | Whether to append statistic name to variable names |

```mermaid
graph LR
    subgraph "Input Chunk Processing"
        A["obs_chunk<br/>xr.Dataset"]
        B["daily_times<br/>np.ndarray"]
    end
    
    subgraph "resample_in_time_chunk"
        C["Method Selection"]
        D["Roll Method<br/>rolling().mean/min/max()"]
        E["Resample Method<br/>resample().mean/min/max()"]
        F["Special Handling<br/>DAILY_ACCUMULATIVE_VARS"]
    end
    
    subgraph "Output"
        G["rsmp_chunk<br/>Resampled Dataset"]
        H["rsmp_key<br/>Updated Key"]
    end
    
    A --> C
    B --> C
    C --> D
    C --> E
    C --> F
    D --> G
    E --> G
    F --> G
    G --> H
```

Sources: [scripts/resample_daily.py:75-138]()

### Special Variable Handling

Accumulative variables like `total_precipitation_24hr` receive special treatment in the resampling process:

```mermaid
graph TD
    A["Input Variable Check<br/>var in DAILY_ACCUMULATIVE_VARS"]
    B["Time Coordinate Shift<br/>time - 1h"]
    C["Sum Aggregation<br/>resample().sum()"]
    D["Time Selection<br/>sel(time=daily_times)"]
    E["Standard Processing<br/>mean/min/max"]
    
    A -->|Yes| B
    A -->|No| E
    B --> C
    C --> D
```

Sources: [scripts/resample_daily.py:116-123](), [scripts/resample_daily.py:72]()

## Climatology Time Expansion

The `expand_climatology.py` script transforms climatology datasets from compact day-of-year representations to full time series covering specific date ranges.

### Climatology Selection Process

The core `select_climatology` function maps climatology coordinates to target time indices:

```mermaid
graph TB
    subgraph "Input Climatology"
        A["climatology<br/>coords: dayofyear, hour"]
        B["time_index<br/>pd.DatetimeIndex"]
        C["variable_name_and_time_slice<br/>Processing chunk info"]
    end
    
    subgraph "Coordinate Mapping"
        D["Extract chunk_times<br/>time_index[time_slice]"]
        E["Create times_array<br/>xr.DataArray with time coords"]
        F["Coordinate Selection<br/>dt.dayofyear, dt.hour"]
    end
    
    subgraph "Data Selection"
        G["climatology.sel()<br/>Select matching coordinates"]
        H["Drop temp coordinates<br/>dayofyear, hour"]
        I["Chunk splitting<br/>xbeam.split_chunks"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
```

Sources: [scripts/expand_climatology.py:83-110]()

### Template Generation

The script creates output templates by expanding climatology dimensions:

| Coordinate Type | Processing |
|----------------|------------|
| `hour` | Used for hourly climatologies, mapped to target times |
| `dayofyear` | Always present, mapped to target date range |
| Other dimensions | Preserved from input climatology |

Sources: [scripts/expand_climatology.py:127-131]()

## Forecast Time Indexing

The `index_on_valid_time.py` script transforms forecast data between different time coordinate systems, enabling alignment with observation datasets for evaluation.

### Time Dimension Transformation

The script supports two transformation modes controlled by `desired_time_dims`:

```mermaid
graph TB
    subgraph "Input Forecast Data"
        A["(init_time, prediction_timedelta)<br/>Raw forecast format"]
    end
    
    subgraph "Transformation Options"
        B["VALID_AND_DELTA<br/>desired_time_dims"]
        C["VALID_AND_INIT<br/>desired_time_dims"]
    end
    
    subgraph "Output Formats"
        D["(valid_time, prediction_timedelta)<br/>Evaluation-ready format"]
        E["(init_time, valid_time)<br/>Alternative format"]
    end
    
    A --> B
    A --> C
    B --> D
    C --> E
```

Sources: [scripts/index_on_valid_time.py:107-116]()

### Forecast Offset and Spacing Calculation

The `get_forecast_offset_and_spacing` function analyzes forecast timing patterns:

```mermaid
graph LR
    subgraph "Input Analysis"
        A["init_times<br/>Initialization times"]
        B["lead_times<br/>Prediction timedeltas"]
    end
    
    subgraph "Spacing Calculation"
        C["init_deltas<br/>np.diff(init_times)"]
        D["lead_deltas<br/>np.diff(lead_times)"]
        E["forecast_spacing<br/>init_delta / lead_delta"]
    end
    
    subgraph "Offset Determination"
        F["Zero Lead Check<br/>lead_times[0] == 0"]
        G["forecast_offset<br/>Lead time index"]
    end
    
    A --> C
    B --> D
    C --> E
    D --> E
    B --> F
    F --> G
```

Sources: [scripts/index_on_valid_time.py:132-158]()

### Missing Data Padding

The system generates NaN-filled chunks for missing forecast combinations through `iter_padding_chunks`:

| Scenario | Padding Logic |
|----------|---------------|
| `VALID_AND_DELTA` | Fill missing (valid_time, delta) where init_time falls outside source range |
| `VALID_AND_INIT` | Fill missing (init_time, valid_time) where delta falls outside source range |

Sources: [scripts/index_on_valid_time.py:210-256]()

## Statistical Moment Computation

The `compute_statistical_moments.py` script computes raw statistical moments over temporal and spatial dimensions, supporting zeroth, first, and second moments.

### Moment Reduction Framework

The `moment_reduce` function provides the core statistical computation:

```mermaid
graph TD
    subgraph "Input Processing"
        A["obs: xr.Dataset<br/>Input data"]
        B["order: str<br/>zeroth/first/second"]
        C["reduce_dims: tuple<br/>Reduction dimensions"]
    end
    
    subgraph "Moment Computation"
        D["Zeroth Moment<br/>Fraction of non-NaN values"]
        E["First Moment<br/>Mean values"]
        F["Second Moment<br/>Mean of squared values"]
    end
    
    subgraph "Output"
        G["Reduced Dataset<br/>Statistical moment"]
    end
    
    A --> B
    B --> D
    B --> E
    B --> F
    C --> D
    C --> E
    C --> F
    D --> G
    E --> G
    F --> G
```

Sources: [scripts/compute_statistical_moments.py:47-79]()

### Processing Pipeline

The script implements a two-stage reduction process:

1. **Spatial reduction**: `moment_reduce_spatial_chunk` reduces longitude/latitude dimensions
2. **Temporal reduction**: `mean_reduce_time_chunk` averages over time dimension

| Stage | Function | Purpose |
|-------|----------|---------|
| Spatial | `moment_reduce_spatial_chunk` | Reduce spatial dimensions per time step |
| Temporal | `mean_reduce_time_chunk` | Average spatial statistics over time |

Sources: [scripts/compute_statistical_moments.py:82-108]()

## Common Temporal Processing Patterns

### Apache Beam Integration

All temporal processing scripts use Apache Beam for distributed processing with common patterns:

```mermaid
graph LR
    subgraph "Beam Pipeline Pattern"
        A["DatasetToChunks<br/>Split input data"]
        B["MapTuple/FlatMapTuple<br/>Apply processing function"]
        C["Rechunk<br/>Adjust chunk sizes"]
        D["ChunksToZarr<br/>Write output"]
    end
    
    A --> B
    B --> C
    C --> D
```

### Time Coordinate Handling

Scripts consistently handle time coordinates using these utilities:

| Pattern | Implementation |
|---------|----------------|
| Time slicing | `obs.sel(time=slice(start_year, end_year))` |
| Time range generation | `pd.date_range()` with frequency specifications |
| Coordinate arithmetic | `init_time + prediction_timedelta = valid_time` |

Sources: [scripts/resample_daily.py:145-148](), [scripts/expand_climatology.py:123-125](), [scripts/index_on_valid_time.py:302-304]()

### Chunk Management

All scripts implement careful chunk size management for memory efficiency:

- Input chunks preserved where possible
- Working chunks optimized for processing requirements  
- Output chunks configured for downstream usage patterns

Sources: [scripts/resample_daily.py:188-196](), [scripts/expand_climatology.py:133-142](), [scripts/index_on_valid_time.py:273-287]()

---

# Page: Data Formats and Schema

# Data Formats and Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/data-guide.ipynb](docs/source/data-guide.ipynb)
- [weatherbench2/schema.py](weatherbench2/schema.py)
- [weatherbench2/utils.py](weatherbench2/utils.py)
- [weatherbench2/utils_test.py](weatherbench2/utils_test.py)

</details>



This document describes the data structures, file formats, coordinate conventions, and schema used throughout WeatherBench2. It covers the standardized formats for weather data storage, coordinate systems, variable naming conventions, and utilities for schema validation and mock data generation.

For information about data processing workflows that transform these formats, see [Data Processing Pipeline](#3). For details about specific derived variables computed from base schema, see [Derived Variables System](#3.1).

## File Formats and Storage

WeatherBench2 primarily uses two file formats for weather data storage: Zarr and NetCDF. These formats are accessed through xarray's unified interface, providing consistent data manipulation capabilities across different storage backends.

```mermaid
graph TD
    subgraph "Storage Formats"
        A[CloudStorage] --> B["Zarr Files"]
        A --> C["NetCDF Files"]
    end
    
    subgraph "Access Layer"
        D["fsspec.open()"] --> E["xarray.Dataset"]
        F["utils.open_nc()"] --> E
    end
    
    subgraph "WeatherBench2 Schema"
        G["schema.apply_time_conventions()"]
        H["schema.mock_truth_data()"]
        I["schema.mock_forecast_data()"]
    end
    
    B --> D
    C --> F
    E --> G
    E --> H
    E --> I
    
    J["Google Cloud Storage"] --> A
    K["gs://weatherbench2/datasets"] --> J
```

**WeatherBench2 Data Storage Architecture**

The primary data repository is located at `gs://weatherbench2/datasets` in Google Cloud Storage, containing datasets at multiple resolutions:
- `1440x721` (0.25 degrees) with poles
- `240x121` (1.5 degrees) with poles  
- `64x32` without poles for equal spacing

Sources: [docs/source/data-guide.ipynb:27-50](), [weatherbench2/utils.py:24-28]()

## Coordinate System and Dimensions

WeatherBench2 uses a standardized coordinate system across all datasets, with specific conventions for spatial and temporal dimensions.

| Coordinate | Description | Units | Typical Range |
|------------|-------------|-------|---------------|
| `time` | Temporal coordinate | datetime64[ns] | Full time series |
| `latitude` | North-south position | degrees_north | -90 to +90 |
| `longitude` | East-west position | degrees_east | 0 to 360 |
| `level` | Atmospheric pressure level | hPa | 50, 100, 150, 200, 250, 300, 400, 500, 600, 700, 850, 925, 1000 |
| `init_time` | Forecast initialization time | datetime64[ns] | Forecast datasets only |
| `lead_time` | Forecast lead time | timedelta64[ns] | Forecast datasets only |
| `valid_time` | Forecast valid time | datetime64[ns] | init_time + lead_time |

```mermaid
graph TB
    subgraph "Truth Data Schema"
        A["time"] --> B["Data Variables"]
        C["latitude"] --> B
        D["longitude"] --> B
        E["level"] --> B
    end
    
    subgraph "Forecast Data Schema"
        F["init_time"] --> G["Forecast Variables"]
        H["lead_time"] --> G
        I["valid_time"] --> G
        J["latitude"] --> G
        K["longitude"] --> G
        L["level"] --> G
        M["realization"] --> G
    end
    
    subgraph "Schema Functions"
        N["apply_time_conventions()"]
        O["mock_truth_data()"]
        P["mock_forecast_data()"]
    end
    
    A --> N
    F --> N
    O --> A
    P --> F
```

**WeatherBench2 Coordinate Schema**

Sources: [weatherbench2/schema.py:25-44](), [docs/source/data-guide.ipynb:432-458]()

## Variable Organization and Naming

Weather variables are organized into two main categories: 3D variables (with atmospheric levels) and 2D variables (surface-only).

### Standard Variable Sets

```python
# 3D Variables (with level dimension)
ALL_3D_VARIABLES = (
    'geopotential',
    'temperature', 
    'u_component_of_wind',
    'v_component_of_wind',
    'specific_humidity',
)

# 2D Variables (surface only)
ALL_2D_VARIABLES = ('2m_temperature',)
```

### Variable Attributes Schema

Each variable contains standardized attributes following CF conventions:

| Attribute | Purpose | Example |
|-----------|---------|---------|
| `long_name` | Human-readable description | "10 metre U wind component" |
| `short_name` | Abbreviated identifier | "u10" |
| `units` | Physical units | "m s**-1" |

```mermaid
graph LR
    subgraph "Variable Structure"
        A["Variable Name"] --> B["Data Array"]
        B --> C["Dimensions"]
        B --> D["Attributes"]
        C --> E["(time, level, latitude, longitude)"]
        C --> F["(time, latitude, longitude)"]
        D --> G["long_name"]
        D --> H["short_name"] 
        D --> I["units"]
    end
    
    subgraph "Mock Data Functions"
        J["mock_truth_data()"] --> K["variables_3d"]
        J --> L["variables_2d"]
        J --> M["levels"]
        J --> N["spatial_resolution_in_degrees"]
    end
    
    K --> A
    L --> A
```

**Variable Organization Schema**

Sources: [weatherbench2/schema.py:47-55](), [docs/source/data-guide.ipynb:441-453](), [weatherbench2/schema.py:62-94]()

## Time Conventions and Coordinate Transformations

WeatherBench2 implements specific time coordinate conventions to handle the relationship between forecast initialization times, lead times, and valid times.

### Forecast Time Convention

The system supports two time indexing modes controlled by the `by_init` parameter:

1. **By initialization time**: Data indexed by `init_time` with `lead_time` offsets
2. **By valid time**: Data indexed by `valid_time` with computed `init_time`

```mermaid
graph TD
    subgraph "Time Convention Pipeline"
        A["Raw Forecast"] --> B["apply_time_conventions()"]
        B --> C{"by_init?"}
        C -->|True| D["Index by init_time"]
        C -->|False| E["Index by valid_time"]
        D --> F["valid_time = init_time + lead_time"]
        E --> G["init_time = time - lead_time"]
    end
    
    subgraph "Coordinate Renaming"
        H["prediction_timedelta"] --> I["lead_time"]
        J["time"] --> K["init_time or valid_time"]
    end
    
    B --> H
    B --> J
```

**Time Convention Transformation Process**

### Temporal Utilities

The system provides utilities for temporal data manipulation:

- `replace_time_with_doy()`: Convert time coordinates to day-of-year
- `select_hour()`: Extract specific hours from datasets  
- `make_probabilistic_climatology()`: Stack years as ensemble members

Sources: [weatherbench2/schema.py:25-44](), [weatherbench2/utils.py:31-70]()

## Mock Data Generation and Testing

WeatherBench2 provides comprehensive mock data generation capabilities for testing and development.

```mermaid
graph TB
    subgraph "Mock Data Generators"
        A["mock_truth_data()"] --> B["Truth Dataset"]
        C["mock_forecast_data()"] --> D["Forecast Dataset"]
        E["mock_hourly_climatology_data()"] --> F["Climatology Dataset"]
    end
    
    subgraph "Configuration Parameters"
        G["variables_3d"] --> A
        H["variables_2d"] --> A
        I["levels"] --> A
        J["spatial_resolution_in_degrees"] --> A
        K["time_start/stop"] --> A
        L["ensemble_size"] --> C
        M["lead_start/stop"] --> C
        N["hour_interval"] --> E
    end
    
    subgraph "Output Schema"
        B --> O["Zero-filled arrays"]
        D --> P["Forecast dimensions"]
        F --> Q["Climatological dimensions"]
    end
    
    O --> R["dtype: np.float32"]
    P --> R
    Q --> R
```

**Mock Data Generation Architecture**

### Mock Data Functions

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `mock_truth_data()` | Generate truth datasets | `variables_3d`, `variables_2d`, `levels`, `spatial_resolution_in_degrees` |
| `mock_forecast_data()` | Generate forecast datasets | `lead_start`, `lead_stop`, `ensemble_size` |
| `mock_hourly_climatology_data()` | Generate climatology datasets | `hour_interval`, extends truth data |

### Default Configuration

```python
# Default spatial configuration
spatial_resolution_in_degrees = 10.0  # degrees
levels = (500, 700, 850)  # hPa

# Default temporal configuration  
time_start = '2020-01-01'
time_stop = '2021-01-01'
time_resolution = '1 day'

# Data type
dtype = np.float32
```

Sources: [weatherbench2/schema.py:62-127](), [weatherbench2/utils_test.py:24-69]()

## Physical Constants and Standards

The schema defines physical constants used throughout the system:

```python
# Earth radius for geographical calculations
EARTH_RADIUS_M = 1000 * (6357 + 6378) / 2  # Mean of equatorial and polar radius
```

This constant is used in calculations requiring Earth's geometry, such as grid cell area computations and distance calculations.

Sources: [weatherbench2/schema.py:58-60]()

## Data Validation and File Access

WeatherBench2 provides utilities for robust data access and validation:

### File Access Utilities

- `open_nc()`: Opens NetCDF files using fsspec for cloud storage compatibility
- `dataset_safe_lru_cache()`: Provides caching for xarray Datasets with proper hashing

### Validation Features

The schema system ensures consistency through:
- Standardized coordinate naming via `apply_time_conventions()`
- Dimension validation in mock data generators
- Type checking in utility functions

Sources: [weatherbench2/utils.py:24-28](), [weatherbench2/utils.py:322-351](), [weatherbench2/schema.py:25-44]()

---

# Page: Visualization and Results

# Visualization and Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api.md](docs/source/api.md)
- [docs/source/evaluation.ipynb](docs/source/evaluation.ipynb)
- [weatherbench2/visualization.py](weatherbench2/visualization.py)

</details>



This page documents WeatherBench2's visualization system for displaying evaluation results through timeseries plots and scorecards. The visualization system takes computed evaluation metrics and creates publication-ready plots for comparing forecast performance across models, variables, regions, and lead times.

For information about computing the evaluation metrics that feed into visualization, see [Core Evaluation Framework](#2). For details about the configuration system that controls visualization parameters, see [Configuration System](#2.3).

## Overview

The WeatherBench2 visualization system consists of two main components: timeseries plots and scorecards. The system loads evaluation results from NetCDF or Zarr files and generates matplotlib-based visualizations that can be saved or displayed interactively.

```mermaid
graph TD
    A["evaluation results<br/>(NetCDF/Zarr files)"] --> B["load_results()"]
    B --> C["results dict<br/>(xr.Dataset objects)"]
    C --> D["plot_timeseries()"]
    C --> E["visualize_scorecard()"]
    D --> F["timeseries plots<br/>(metric vs lead_time)"]
    E --> G["scorecard plots<br/>(relative performance)"]
    H["config.Viz"] --> D
    H --> E
    I["config.Panel"] --> D
```

**Sources:** [weatherbench2/visualization.py:77-99](), [weatherbench2/visualization.py:254-302](), [weatherbench2/visualization.py:304-424]()

## Core Visualization Functions

The visualization system is built around four main functions in [weatherbench2/visualization.py]():

| Function | Purpose | Output |
|----------|---------|---------|
| `load_results()` | Load evaluation results from file paths or existing datasets | Dictionary of xr.Dataset objects |
| `plot_timeseries()` | Create individual timeseries panel plots | matplotlib.axes.Axes object |
| `visualize_timeseries()` | Generate multi-panel timeseries figures | Saved figure file |
| `visualize_scorecard()` | Create relative performance scorecards | Saved figure file |

```mermaid
graph LR
    A["load_results()"] --> B["Dict[str, xr.Dataset]"]
    B --> C["plot_timeseries()"]
    B --> D["visualize_scorecard()"]
    C --> E["matplotlib.axes.Axes"]
    D --> F["saved scorecard image"]
    G["visualize_timeseries()"] --> C
    G --> H["saved timeseries image"]
    I["config.Viz"] --> G
    I --> D
    J["config.Panel"] --> C
```

**Sources:** [weatherbench2/visualization.py:77-99](), [weatherbench2/visualization.py:144-251](), [weatherbench2/visualization.py:254-302](), [weatherbench2/visualization.py:304-424]()

## Timeseries Visualization

Timeseries plots show how forecast skill metrics evolve over lead time, typically from 0 to 10 days. The `plot_timeseries()` function handles individual panels while `visualize_timeseries()` orchestrates multi-panel layouts.

### Key Features

- **Perfect score injection**: Automatically adds perfect scores (ACC=1, RMSE=0) at lead_time=0 for reference
- **Relative metrics**: Can compute percentage improvements relative to a baseline model
- **Unit scaling**: Automatically scales humidity and precipitation metrics by 1000x for better readability
- **Climatology averaging**: Averages climatology baselines across all lead times when `average_climatology=True`

### Data Processing Pipeline

```mermaid
graph TD
    A["raw results<br/>(xr.Dataset)"] --> B["inject perfect scores<br/>at lead_time=0"]
    B --> C["scale units<br/>(humidity, precip × 1000)"]
    C --> D["compute relative metrics<br/>(if baseline specified)"]
    D --> E["select metric/variable/level"]
    E --> F["plot time series"]
    
    G["compute_relative_metrics()"] --> D
    H["datetime_to_xticks()"] --> F
```

The relative metrics computation follows the formula in [weatherbench2/visualization.py:121-127]():
- For RMSE/SEEPS: `(forecast - baseline) / baseline * 100`
- For ACC: `(forecast - baseline) / (1 - baseline) * 100`

**Sources:** [weatherbench2/visualization.py:88-98](), [weatherbench2/visualization.py:116-133](), [weatherbench2/visualization.py:144-251](), [weatherbench2/visualization.py:194-204]()

## Scorecard Visualization

Scorecards provide a heatmap view of relative model performance across all variables and lead times simultaneously. The `visualize_scorecard()` function creates publication-ready scorecards comparing two models.

### Scorecard Structure

The scorecard layout organizes variables into 3D (with pressure levels) and 2D categories:

```mermaid
graph TD
    A["Variables"] --> B["3D Variables<br/>(with pressure levels)"]
    A --> C["2D Variables<br/>(surface only)"]
    B --> D["geopotential<br/>temperature<br/>u/v_wind<br/>etc."]
    C --> E["2m_temperature<br/>precipitation<br/>MSLP<br/>etc."]
    
    F["Scorecard Layout"] --> G["rows: nlev × nvars_3d + nvars_2d"]
    F --> H["cols: lead_time steps"]
    F --> I["colors: relative performance %"]
```

### Variable Name Mapping

The system uses a `long2short` dictionary to map verbose variable names to concise labels for display:

| Long Name | Short Label |
|-----------|-------------|
| `geopotential` | Z |
| `temperature` | T |
| `2m_temperature` | T2M |
| `total_precipitation_6hr` | TP6h |
| `wind_speed` | WS |

**Sources:** [weatherbench2/visualization.py:29-45](), [weatherbench2/visualization.py:304-424](), [weatherbench2/visualization.py:326-329](), [weatherbench2/visualization.py:391-409]()

## Configuration Integration

The visualization system integrates with WeatherBench2's configuration framework through `config.Viz` and `config.Panel` dataclasses.

### Viz Configuration

The `config.Viz` class controls overall visualization settings:

```mermaid
graph LR
    A["config.Viz"] --> B["results: Dict[str, str]"]
    A --> C["figsize: Tuple[int, int]"]
    A --> D["colors: Dict[str, str]"]
    A --> E["labels: Dict[str, str]"]
    A --> F["save_kwargs: Dict"]
    
    B --> G["paths to result files"]
    C --> H["matplotlib figure size"]
    D --> I["line colors per model"]
    E --> J["display names per model"]
    F --> K["figure save parameters"]
```

### Panel Configuration

The `config.Panel` class controls individual panel settings:

```mermaid
graph LR
    A["config.Panel"] --> B["metric: str"]
    A --> C["variable: str"]
    A --> D["level: Optional[int]"]
    A --> E["region: Optional[str]"]
    A --> F["relative: Optional[str]"]
    
    B --> G["RMSE, ACC, CRPS, etc."]
    C --> H["temperature, geopotential, etc."]
    D --> I["pressure level (hPa)"]
    E --> J["geographic region"]
    F --> K["baseline model for relative"]
```

**Sources:** [weatherbench2/visualization.py:254-302](), [weatherbench2/config.py]() (referenced)

## Styling and Aesthetics

WeatherBench2 applies a consistent visual style through the `set_wb2_style()` function, which modifies matplotlib's default parameters:

### Style Settings

- **Grid**: Enabled with white gridlines on light gray background
- **Spines**: Right and top spines removed for cleaner appearance  
- **Line width**: Increased to 2 pixels for better visibility
- **Background**: Light gray (`0.95`) with transparent figure background

### Unit Handling

The system automatically handles unit conversions and labeling through the `units` dictionary, which maps variable names to their appropriate units for display.

**Sources:** [weatherbench2/visualization.py:66-75](), [weatherbench2/visualization.py:47-63]()

## Integration with Evaluation System

The visualization system operates downstream from the evaluation pipeline, consuming the NetCDF/Zarr files produced by metric computation:

```mermaid
graph LR
    A["scripts/evaluate.py"] --> B["evaluation results<br/>(NetCDF/Zarr)"]
    B --> C["weatherbench2/visualization.py"]
    C --> D["timeseries plots"]
    C --> E["scorecard plots"]
    
    F["weatherbench2/metrics.py"] --> A
    G["weatherbench2/evaluation.py"] --> A
    H["config.Eval"] --> A
    I["config.Viz"] --> C
```

The results loaded by `load_results()` contain metric values indexed by dimensions like `lead_time`, `level`, `region`, and `metric`, which the visualization functions slice and aggregate as needed for different plot types.

**Sources:** [weatherbench2/visualization.py:77-99](), [scripts/evaluate.py]() (referenced), [docs/source/evaluation.ipynb:16-20]()

---

# Page: Installation and Development

# Installation and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-build.yml](.github/workflows/ci-build.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/submit.md](docs/source/submit.md)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [weatherbench2/__init__.py](weatherbench2/__init__.py)

</details>



This document covers the installation procedures, development environment setup, testing workflows, and continuous integration pipeline for WeatherBench2. It provides developers with the essential information needed to set up a working development environment and contribute to the codebase.

For information about data formats and schema used in development, see [Data Formats and Schema](#4). For documentation about command-line tools and scripts, see [Command Line Interface](#7).

## Installation

### Basic Installation

WeatherBench2 can be installed as a Python package using pip. The package is configured through [setup.py:52-68]() with a comprehensive set of dependencies for scientific computing and distributed processing.

```bash
pip install weatherbench2
```

### Development Installation

For development work, install in editable mode with test dependencies:

```bash
git clone https://github.com/google-research/weatherbench2
cd weatherbench2
pip install -e .[tests]
```

### Installation Requirements

The following installation workflow shows the core dependencies and optional extras:

```mermaid
graph TD
    A["setup.py"] --> B["Base Requirements"]
    A --> C["Optional Extras"]
    
    B --> D["apache_beam>=2.31.0"]
    B --> E["xarray>=2024.11.0"]
    B --> F["numpy>=2.1.3"]
    B --> G["jax[cpu]"]
    B --> H["xarray-beam"]
    B --> I["zarr"]
    B --> J["pandas>=2.2.3"]
    B --> K["scipy"]
    B --> L["scikit-learn"]
    B --> M["cftime>=1.6.2"]
    
    C --> N["tests: pytest, pyink, absl-py"]
    C --> O["docs: sphinx, myst-nb"]
    C --> P["gcp: apache_beam[gcp], gcsfs"]
    C --> Q["viz: matplotlib"]
    
    R["Python >=3"] --> A
```

Sources: [setup.py:18-68]()

### Dependency Categories

| Category | Purpose | Key Packages |
|----------|---------|--------------|
| **Core Data Processing** | Array operations and data handling | `numpy`, `xarray`, `pandas`, `zarr` |
| **Distributed Computing** | Large-scale data processing | `apache_beam`, `xarray-beam` |
| **Machine Learning** | Numerical computations | `jax`, `scipy`, `scikit-learn` |
| **Time Handling** | Calendar and time operations | `cftime` |
| **Testing** | Development and testing | `pytest`, `pyink`, `absl-py` |
| **Documentation** | Sphinx documentation | `sphinx`, `myst-nb`, `myst-parser` |
| **Cloud Support** | Google Cloud Platform | `apache_beam[gcp]`, `gcsfs` |
| **Visualization** | Plotting and graphics | `matplotlib` |

Sources: [setup.py:18-51](), [setup.py:59-64]()

## Development Environment Setup

### Repository Structure

The WeatherBench2 development environment is organized around the core package and supporting infrastructure:

```mermaid
graph LR
    A["weatherbench2/"] --> B["Core Package"]
    C["scripts/"] --> D["Command Line Tools"]
    E["docs/"] --> F["Documentation"]
    G[".github/workflows/"] --> H["CI/CD Pipeline"]
    I["tests/"] --> J["Test Suites"]
    
    B --> K["__init__.py"]
    B --> L["metrics.py"]
    B --> M["evaluation.py"]
    B --> N["config.py"]
    
    D --> O["evaluate.py"]
    D --> P["slice_dataset.py"]
    D --> Q["regrid.py"]
    
    F --> R["conf.py"]
    F --> S["Sphinx Configuration"]
    
    H --> T["ci-build.yml"]
    H --> U["lint.yml"]
```

Sources: [setup.py:66](), [docs/source/conf.py:1-81](), [.github/workflows/ci-build.yml:1-51]()

### Package Configuration

The package is configured to exclude notebooks and scripts from the installed package while including all modules under `weatherbench2/`:

- **Package Discovery**: Uses `setuptools.find_packages(exclude=['notebooks', 'scripts'])`
- **Version**: Currently at `0.2.1` as defined in [setup.py:54]()
- **Python Requirement**: Python 3+ as specified in [setup.py:67]()

Sources: [setup.py:66-67](), [weatherbench2/__init__.py:17]()

## Testing Framework

### Test Execution Workflow

The testing system uses pytest and is configured to handle both core package tests and script tests separately:

```mermaid
graph TD
    A["pytest Command"] --> B["Core Package Tests"]
    A --> C["Script Tests"]
    
    B --> D["pytest weatherbench2"]
    C --> E["Individual Script Testing"]
    
    E --> F["for test in scripts/*_test.py"]
    F --> G["pytest $test"]
    
    H["Test Dependencies"] --> I["pytest"]
    H --> J["absl-py"]
    H --> K["pyink"]
    H --> L["numcodecs<0.16.0"]
    
    M[".github/workflows/ci-build.yml"] --> A
```

Sources: [.github/workflows/ci-build.yml:44-50](), [setup.py:39-45]()

### Running Tests

Execute the full test suite using the same commands as the CI pipeline:

```bash
# Install with test dependencies
pip install -e .[tests]

# Run core package tests
pytest weatherbench2

# Run script tests individually
for test in scripts/*_test.py; do pytest $test; done
```

The script tests are run separately because they define conflicting command-line flags, requiring isolated processes as noted in [.github/workflows/ci-build.yml:48-50]().

Sources: [.github/workflows/ci-build.yml:42-50]()

## Code Quality and Linting

### Linting Configuration

WeatherBench2 uses `pyink` for code formatting with specific style requirements:

```mermaid
graph LR
    A["pyproject.toml"] --> B["pyink Configuration"]
    C[".github/workflows/lint.yml"] --> D["Automated Linting"]
    
    B --> E["line-length = 80"]
    B --> F["preview = true"]
    B --> G["pyink-indentation = 2"]
    B --> H["pyink-use-majority-quotes = true"]
    
    D --> I["pyink --check --diff --color ."]
```

Sources: [pyproject.toml:1-5](), [.github/workflows/lint.yml:44-46]()

### Code Style Standards

| Setting | Value | Purpose |
|---------|-------|---------|
| **Line Length** | 80 characters | Maintain readability |
| **Indentation** | 2 spaces | Consistent formatting |
| **Quote Style** | Majority quotes | Consistent string formatting |
| **Preview Mode** | Enabled | Use latest formatting features |

Sources: [pyproject.toml:2-4]()

## Continuous Integration Pipeline

### CI/CD Workflow Architecture

The CI/CD system uses GitHub Actions with two primary workflows for comprehensive code validation:

```mermaid
graph TD
    A["GitHub Push/PR"] --> B["CI Build Workflow"]
    A --> C["Lint Workflow"]
    
    B --> D["Python 3.11 Setup"]
    C --> E["Python 3.11 Setup"]
    
    D --> F["Pip Cache"]
    E --> G["Pip Cache"]
    
    F --> H["Install weatherbench2[tests]"]
    G --> I["Install weatherbench2[tests]"]
    
    H --> J["pytest weatherbench2"]
    H --> K["Individual Script Tests"]
    
    I --> L["pyink --check --diff --color ."]
    
    M["styfle/cancel-workflow-action"] --> B
    M --> C
```

Sources: [.github/workflows/ci-build.yml:1-51](), [.github/workflows/lint.yml:1-47]()

### CI Pipeline Features

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| **Trigger Events** | Push to main, PRs to main, manual dispatch | Automated validation |
| **Python Version** | 3.11 | Consistent testing environment |
| **Workflow Cancellation** | `styfle/cancel-workflow-action@0.7.0` | Resource optimization |
| **Dependency Caching** | Pip cache based on `setup.py` hash | Faster builds |
| **Parallel Testing** | Separate processes for script tests | Handle flag conflicts |

Sources: [.github/workflows/ci-build.yml:3-25](), [.github/workflows/ci-build.yml:36-41](), [.github/workflows/ci-build.yml:48-50]()

### Build and Test Steps

The CI pipeline follows this sequence:

1. **Environment Setup**: Cancel previous runs, checkout code, setup Python 3.11
2. **Dependency Management**: Cache pip dependencies, install package with test extras
3. **Core Testing**: Run `pytest weatherbench2` for main package tests
4. **Script Testing**: Execute individual script tests to avoid flag conflicts
5. **Linting**: Validate code style with pyink

Sources: [.github/workflows/ci-build.yml:21-50](), [.github/workflows/lint.yml:21-46]()

## Documentation Development

### Documentation Configuration

The documentation system uses Sphinx with MyST Notebook support for comprehensive documentation generation:

```mermaid
graph LR
    A["docs/source/conf.py"] --> B["Sphinx Configuration"]
    C["setup.py docs extras"] --> D["Documentation Dependencies"]
    
    B --> E["sphinx.ext.autodoc"]
    B --> F["sphinx.ext.autosummary"]
    B --> G["sphinx.ext.napoleon"]
    B --> H["myst_nb"]
    
    D --> I["sphinx"]
    D --> J["sphinx_rtd_theme"]
    D --> K["myst-nb"]
    D --> L["myst-parser"]
    
    M["html_theme = sphinx_rtd_theme"] --> N["Read the Docs Theme"]
    O["autosummary_generate = True"] --> P["Automatic API Docs"]
```

Sources: [docs/source/conf.py:41-46](), [docs/source/conf.py:62](), [docs/source/conf.py:74](), [setup.py:31-38]()

### Documentation Features

- **Theme**: Read the Docs theme with custom logo
- **Extensions**: Autodoc, autosummary, Napoleon for Google-style docstrings, MyST Notebook
- **API Generation**: Automatic API documentation from docstrings
- **Notebook Support**: Jupyter notebook integration with kernel aliases

Sources: [docs/source/conf.py:62-67](), [docs/source/conf.py:74](), [docs/source/conf.py:79-80]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/source/command-line-scripts.md](docs/source/command-line-scripts.md)
- [scripts/README.md](scripts/README.md)
- [scripts/__init__.py](scripts/__init__.py)

</details>



The WeatherBench2 command line interface provides a comprehensive set of scripts for data processing, forecast evaluation, and analysis workflows. All scripts are built on [Apache Beam](https://beam.apache.org/) and [Xarray-Beam](https://xarray-beam.readthedocs.io/) to ensure scalability for large datasets, supporting both local execution and distributed cloud processing via DataFlow or Spark runners.

This page documents the available command-line scripts, their arguments, usage patterns, and integration with the underlying WeatherBench2 framework. For information about the core evaluation framework that these scripts utilize, see [Core Evaluation Framework](#2). For details about the data formats and schemas used by these scripts, see [Data Formats and Schema](#4).

## CLI Architecture Overview

WeatherBench2's command line interface is organized around several categories of processing scripts, all unified under a common Apache Beam-based architecture:

```mermaid
graph TB
    subgraph "CLI Entry Points"
        A["evaluate.py"]
        B["compute_climatology.py"] 
        C["compute_derived_variables.py"]
        D["regrid.py"]
        E["slice_dataset.py"]
        F["compute_zonal_energy_spectrum.py"]
        G["compute_ensemble_mean.py"]
        H["compute_averages.py"]
        I["resample_daily.py"]
    end
    
    subgraph "Apache Beam Infrastructure"
        J["xarray_beam.ChunkedDataset"]
        K["beam.Pipeline"]
        L["beam.Map"]
        M["beam.CombineFn"]
    end
    
    subgraph "Core Framework Integration"
        N["weatherbench2.evaluation"]
        O["weatherbench2.metrics"]
        P["weatherbench2.derived_variables"]
        Q["weatherbench2.config"]
    end
    
    subgraph "Beam Runners"
        R["DirectRunner (Local)"]
        S["DataflowRunner (GCP)"]
        T["SparkRunner (Multi-cloud)"]
    end
    
    A --> N
    A --> O
    A --> Q
    B --> J
    C --> P
    D --> J
    E --> J
    F --> J
    G --> J
    H --> J
    I --> J
    
    J --> K
    K --> L
    K --> M
    
    K --> R
    K --> S  
    K --> T
    
    N --> O
    N --> P
```

Sources: [docs/source/command-line-scripts.md:1-481](), [scripts/README.md:1-21]()

## Main Evaluation Script

The primary entry point for forecast evaluation is `evaluate.py`, which orchestrates the complete evaluation pipeline:

### Script: evaluate.py

```mermaid
graph LR
    subgraph "Input Arguments"
        A["--forecast_path"]
        B["--obs_path"] 
        C["--climatology_path"]
        D["--eval_configs"]
        E["--variables"]
        F["--time_start/stop"]
    end
    
    subgraph "Processing Options"
        G["--use_beam"]
        H["--beam_runner"]
        I["--input_chunks"]
        J["--fanout"]
    end
    
    subgraph "Core Classes"
        K["evaluation.evaluate_in_memory()"]
        L["evaluation.evaluate_with_beam()"]
        M["config.Selection"]
        N["config.Data"]
        O["config.Eval"]
    end
    
    subgraph "Output"
        P["NetCDF evaluation results"]
        Q["--output_dir"]
        R["--output_file_prefix"]
    end
    
    A --> M
    B --> N
    C --> N
    D --> O
    E --> M
    F --> M
    
    G --> K
    G --> L
    H --> L
    I --> N
    J --> L
    
    K --> P
    L --> P
    P --> Q
    P --> R
```

**Key Arguments:**
- `--forecast_path`: Path to forecast data in Zarr format (required)
- `--obs_path`: Path to ground-truth observations in Zarr format (required)  
- `--climatology_path`: Path to climatology data for computing ACC and other metrics
- `--eval_configs`: Comma-separated evaluation configurations (`deterministic`, `ensemble`, `probabilistic`)
- `--use_beam`: Enable distributed processing via Apache Beam
- `--beam_runner`: Beam runner type (`DirectRunner`, `DataflowRunner`, `SparkRunner`)

**Evaluation Configurations:**
The script supports predefined evaluation configurations defined in [scripts/evaluate.py:389]():
- `deterministic`: Standard deterministic metrics (RMSE, MAE, ACC, Bias)
- `ensemble`: Ensemble-specific metrics (CRPS, Energy Score, Rank Histogram) 
- `probabilistic`: Probabilistic metrics (Brier Score, RPS)
- `deterministic_spatial`: Spatial metrics without averaging
- `deterministic_temporal`: Temporal-only aggregation

Sources: [docs/source/command-line-scripts.md:6-95]()

## Data Processing Scripts

### Climatology Computation

The `compute_climatology.py` script generates day-of-year, hour-of-day climatologies with optional smoothing:

```mermaid
graph TD
    A["Input Dataset"] --> B["compute_climatology.py"]
    B --> C["Climatology Statistics"]
    
    subgraph "Configuration"
        D["--frequency (hourly/daily)"]
        E["--window_size (61 days default)"]
        F["--statistics (mean/std/seeps)"]
        G["--start_year/end_year"]
    end
    
    subgraph "Processing Methods" 
        H["--method explicit"]
        I["--method fast"]
    end
    
    subgraph "Output Processing"
        J["--working_chunks"]
        K["--output_chunks"] 
        L["--rechunk_itemsize"]
    end
    
    D --> B
    E --> B
    F --> B
    G --> B
    H --> B
    I --> B
    J --> B
    K --> B
    L --> B
    
    C --> M["Day-of-year Climatology"]
    C --> N["Hour-of-day Climatology"]
    C --> O["SEEPS Quantiles"]
```

**Key Features:**
- Supports both explicit and fast computation methods
- Configurable time windows for smoothing (default 61 days)
- Multiple statistics: mean, standard deviation, SEEPS quantiles
- Handles precipitation-specific thresholds for SEEPS computation

Sources: [docs/source/command-line-scripts.md:97-151]()

### Derived Variables

The `compute_derived_variables.py` script computes meteorological derived variables:

```mermaid
graph LR
    subgraph "Input Variables"
        A["u_component_of_wind"]
        B["v_component_of_wind"] 
        C["temperature"]
        D["geopotential"]
        E["specific_humidity"]
    end
    
    subgraph "Derived Variables"
        F["wind_speed"]
        G["wind_direction"]
        H["relative_humidity"]
        I["vorticity"]
        J["divergence"]
        K["potential_temperature"]
    end
    
    subgraph "Processing"
        L["derived_variables.DerivedVariable"]
        M["derived_variables.compute()"]
    end
    
    A --> L
    B --> L
    C --> L
    D --> L
    E --> L
    
    L --> M
    M --> F
    M --> G
    M --> H
    M --> I
    M --> J
    M --> K
```

**Configuration Options:**
- `--derived_variables`: Comma-delimited list of variables to compute
- `--preexisting_variables_to_remove`: Variables to remove from source data
- `--rename_variables`: Dictionary for variable name standardization
- `--working_chunks`: Chunk sizes for computation optimization

Sources: [docs/source/command-line-scripts.md:153-196]()

## Analysis Scripts

### Spectral Analysis

The `compute_zonal_energy_spectrum.py` script computes zonal energy spectra for atmospheric fields:

```mermaid
graph TB
    subgraph "Input Configuration"
        A["--base_variables (geopotential,temperature)"]
        B["--levels (500,700,850 hPa)"]
        C["--time_start/stop"]
        D["--averaging_dims (time)"]
    end
    
    subgraph "Spectral Processing"
        E["FFT Transform"]
        F["Power Spectrum Calculation"]
        G["Zonal Averaging"]
    end
    
    subgraph "Output Variables"
        H["VAR_zonal_power_spectrum"]
        I["Wavenumber Coordinates"]
        J["Level-specific Spectra"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> G
    
    E --> F
    F --> G
    G --> H
    G --> I
    G --> J
```

Sources: [docs/source/command-line-scripts.md:198-238]()

### Ensemble Processing

The `compute_ensemble_mean.py` script reduces ensemble forecasts to deterministic means:

**Key Arguments:**
- `--realization_name`: Name of ensemble dimension (default: `realization`)
- `--time_dim`: Time dimension for slicing (default: `time`)
- `--time_start/stop`: Temporal bounds for processing

Sources: [docs/source/command-line-scripts.md:240-272]()

## Utility Scripts

### Dataset Operations

```mermaid
graph TD
    subgraph "Data Transformation Scripts"
        A["regrid.py"]
        B["slice_dataset.py"] 
        C["compute_averages.py"]
        D["resample_daily.py"]
    end
    
    subgraph "Regridding Operations"
        E["--latitude_nodes"]
        F["--longitude_nodes"]
        G["--regridding_method (conservative/bilinear/nearest)"]
        H["--latitude_spacing (equiangular_with_poles)"]
    end
    
    subgraph "Slicing Operations"
        I["--sel (dimension selection)"]
        J["--isel (index selection)"]
        K["--keep_variables"]
        L["--drop_variables"]
    end
    
    A --> E
    A --> F
    A --> G
    A --> H
    
    B --> I
    B --> J
    B --> K
    B --> L
```

**Regridding Features:**
- Conservative, bilinear, and nearest-neighbor interpolation
- Equiangular grid spacing options (with/without poles)
- Flexible latitude/longitude node specification

**Dataset Slicing:**
- Dimension-based selection using `xarray.Dataset.sel`
- Index-based selection using `xarray.Dataset.isel`  
- Variable filtering capabilities

Sources: [docs/source/command-line-scripts.md:310-472]()

## Apache Beam Integration

All WeatherBench2 CLI scripts integrate with Apache Beam for scalable processing:

```mermaid
graph TB
    subgraph "Beam Runner Selection"
        A["--runner DirectRunner"]
        B["--runner DataflowRunner"] 
        C["--runner SparkRunner"]
    end
    
    subgraph "Processing Parameters"
        D["--working_chunks"]
        E["--output_chunks"]
        F["--fanout"] 
        G["--rechunk_itemsize"]
        H["--max_mem_gb"]
    end
    
    subgraph "Distributed Processing"
        I["xarray_beam.ChunkedDataset"]
        J["beam.Map transformations"]
        K["beam.CombineFn aggregations"]
        L["Parallel chunk processing"]
    end
    
    A --> I
    B --> I
    C --> I
    
    D --> I
    E --> I
    F --> K
    G --> I
    H --> I
    
    I --> J
    I --> K
    J --> L
    K --> L
```

**Common Beam Parameters:**
- `--runner`: Execution engine (`DirectRunner` for local, `DataflowRunner` for GCP)
- `--fanout`: CombineFn fanout parameter for large datasets
- `--working_chunks`: Chunk sizes during computation
- `--output_chunks`: Final output chunking strategy

**Performance Optimization:**
- Chunk size tuning for memory management
- Rechunking strategies for I/O efficiency
- Fanout parameters for handling large combiners

Sources: [docs/source/command-line-scripts.md:1-481](), [scripts/README.md:10-20]()

## Common Usage Patterns

### Evaluation Workflow Example

```bash
# 1. Compute climatology
python compute_climatology.py \
  --input_path=era5_data.zarr \
  --output_path=era5_climatology.zarr \
  --start_year=1990 --end_year=2019

# 2. Evaluate forecasts  
python evaluate.py \
  --forecast_path=forecast_data.zarr \
  --obs_path=era5_data.zarr \
  --climatology_path=era5_climatology.zarr \
  --eval_configs=deterministic,ensemble \
  --use_beam --beam_runner=DataflowRunner
```

### Data Processing Chain

```bash
# 1. Regrid to common resolution
python regrid.py \
  --input_path=raw_data.zarr \
  --output_path=regridded_data.zarr \
  --latitude_nodes=64 --longitude_nodes=128

# 2. Compute derived variables
python compute_derived_variables.py \
  --input_path=regridded_data.zarr \
  --output_path=enhanced_data.zarr \
  --derived_variables=wind_speed,relative_humidity

# 3. Slice temporal subset
python slice_dataset.py \
  --input_path=enhanced_data.zarr \
  --output_path=subset_data.zarr \
  --sel="time_start=2020-01-01,time_stop=2020-12-31"
```

Sources: [docs/source/command-line-scripts.md:82-94](), [docs/source/command-line-scripts.md:186-196](), [docs/source/command-line-scripts.md:464-472]()

---

# Page: Utilities and Helpers

# Utilities and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [weatherbench2/schema.py](weatherbench2/schema.py)
- [weatherbench2/utils.py](weatherbench2/utils.py)
- [weatherbench2/utils_test.py](weatherbench2/utils_test.py)

</details>



This document covers the utility functions and helper classes that provide supporting functionality across the WeatherBench2 codebase. These utilities handle common tasks such as file I/O, climatology computation, time processing, dataset manipulation, and performance optimization.

For information about derived variables computation, see [Derived Variables System](#3.1). For data preparation scripts, see [Data Preparation Scripts](#3.2). For time series analysis, see [Time Series and Temporal Processing](#3.5). For data schema definitions, see [Data Formats and Schema](#4).

## Utility Function Categories

```mermaid
graph TB
    subgraph "File I/O Utilities"
        A[open_nc] --> A1["Opens NetCDF files via fsspec"]
    end
    
    subgraph "Climatology Computation"
        B[compute_daily_stat] --> B1["Daily climatology with rolling window"]
        C[compute_hourly_stat] --> C1["Hourly climatology by day/hour"]
        D[compute_rolling_stat] --> D1["Rolling statistical computations"]
        E[make_probabilistic_climatology] --> E1["Stack years as ensemble"]
        F[create_window_weights] --> F1["Linear decay weights"]
        G[smooth_dayofyear_variable_with_rolling_window] --> G1["Smooth day-of-year values"]
    end
    
    subgraph "Time Processing"
        H[replace_time_with_doy] --> H1["Convert time to day-of-year"]
        I[select_hour] --> I1["Extract specific hour from dataset"]
        J[apply_time_conventions] --> J1["Apply WeatherBench2 time naming"]
    end
    
    subgraph "Dataset Manipulation"
        K[random_like] --> K1["Generate random data with same structure"]
        L[_WrappedDataset] --> L1["Hashable xarray.Dataset wrapper"]
    end
    
    subgraph "Performance Optimization"
        M[dataset_safe_lru_cache] --> M1["LRU cache for Dataset functions"]
        N[compute_hourly_stat_fast] --> N1["Fast hourly computation"]
        O[compute_daily_stat_fast] --> O1["Fast daily computation"]
    end
    
    subgraph "Testing and Mocking"
        P[mock_truth_data] --> P1["Generate mock truth datasets"]
        Q[mock_forecast_data] --> Q1["Generate mock forecast datasets"]
        R[mock_hourly_climatology_data] --> R1["Generate mock climatology datasets"]
    end
```

Sources: [weatherbench2/utils.py:1-351](), [weatherbench2/schema.py:1-127]()

## File I/O Utilities

The file I/O utilities provide standardized methods for opening and handling NetCDF files across different filesystems.

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `open_nc` | Opens NetCDF files via fsspec | `filename: str` |

The `open_nc` function uses `fsspec` to provide unified access to NetCDF files across local and cloud filesystems, automatically handling file opening and cleanup.

Sources: [weatherbench2/utils.py:24-28]()

## Climatology Computation Utilities

WeatherBench2 provides extensive utilities for computing climatological statistics with rolling windows and temporal smoothing.

### Core Climatology Functions

```mermaid
graph LR
    subgraph "Input Processing"
        A[raw_obs_data] --> B[compute_daily_stat]
        A --> C[compute_hourly_stat]
    end
    
    subgraph "Window Processing"
        B --> D[create_window_weights]
        C --> D
        D --> E[compute_rolling_stat]
    end
    
    subgraph "Smoothing"
        F[obs_dayofyear] --> G[smooth_dayofyear_variable_with_rolling_window]
    end
    
    subgraph "Fast Variants"
        H[compute_daily_stat_fast] --> I[compute_daily_climatology_mean]
        H --> J[compute_daily_climatology_std]
        K[compute_hourly_stat_fast] --> L[compute_hourly_climatology_mean_fast]
        K --> M[compute_hourly_climatology_std_fast]
    end
    
    subgraph "Probabilistic"
        N[make_probabilistic_climatology] --> O[stacked_ensemble]
    end
```

Sources: [weatherbench2/utils.py:47-288]()

### Rolling Window Computation

The `create_window_weights` function generates linearly decaying weights for temporal smoothing:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `window_size` | `int` | Size of rolling window (must be odd) |
| **Returns** | `xr.DataArray` | Normalized linear weights |

The `compute_rolling_stat` function applies these weights to compute smoothed climatological statistics over stacked years, with periodic boundary conditions for seamless year transitions.

Sources: [weatherbench2/utils.py:73-124]()

### Fast Climatology Methods

WeatherBench2 provides optimized "fast" variants of climatology computation that use groupby operations followed by smoothing:

| Function | Statistic | Method |
|----------|-----------|--------|
| `compute_daily_climatology_mean` | Mean | `groupby('time.dayofyear').mean()` + smoothing |
| `compute_daily_climatology_std` | Standard deviation | `groupby('time.dayofyear').std()` + smoothing |
| `compute_hourly_climatology_mean_fast` | Hourly mean | Per-hour groupby + smoothing |
| `compute_hourly_climatology_std_fast` | Hourly std | Per-hour groupby + smoothing |

Sources: [weatherbench2/utils.py:200-288]()

## Time and Date Processing Utilities

Time processing utilities handle temporal coordinate transformations and conventions used throughout WeatherBench2.

### Time Coordinate Transformations

```mermaid
graph LR
    subgraph "Input Datasets"
        A[forecast_with_prediction_timedelta] --> B[apply_time_conventions]
        C[dataset_with_time] --> D[replace_time_with_doy]
        E[dataset_with_hourly_data] --> F[select_hour]
    end
    
    subgraph "Output Formats"
        B --> G[forecast_with_init_time_lead_time]
        D --> H[dataset_with_dayofyear]
        F --> I[dataset_filtered_by_hour]
    end
    
    subgraph "Convention Variables"
        J[init_time] --> B
        K[valid_time] --> B
        L[lead_time] --> B
        M[dayofyear] --> D
        N[hour] --> F
    end
```

Sources: [weatherbench2/utils.py:31-44](), [weatherbench2/schema.py:25-44]()

The `apply_time_conventions` function standardizes time coordinate naming across forecast datasets, handling both initialization-based and valid-time-based indexing.

Sources: [weatherbench2/schema.py:25-44]()

## Dataset Manipulation Utilities

Dataset manipulation utilities provide common operations for transforming and working with xarray datasets.

### Random Data Generation

The `random_like` function creates random datasets with the same structure as input datasets:

```python
# Creates random normal data with same coords/dims as original
random_dataset = random_like(original_dataset, seed=42)
```

This is particularly useful for testing metric implementations and data pipeline validation.

Sources: [weatherbench2/utils.py:290-295]()

## Performance Optimization Utilities

WeatherBench2 includes specialized utilities for optimizing performance with xarray datasets.

### Dataset-Safe LRU Caching

```mermaid
graph TB
    subgraph "Caching System"
        A[function_call] --> B[dataset_safe_lru_cache]
        B --> C[_WrappedDataset]
        C --> D[lru_cache]
        D --> E[cached_result]
    end
    
    subgraph "Wrapper Operations"
        F[xr.Dataset] --> G[_WrappedDataset.__init__]
        G --> H[_WrappedDataset.__hash__]
        G --> I[_WrappedDataset.__eq__]
    end
    
    subgraph "Hash Strategy"
        H --> J[hash_based_on_data_vars]
        I --> K[dataset.equals_comparison]
    end
```

Sources: [weatherbench2/utils.py:298-350]()

The `dataset_safe_lru_cache` decorator enables LRU caching for functions that accept xarray datasets by wrapping them in a hashable `_WrappedDataset` class. The hash is computed from the string representation of flattened data arrays for quick comparison.

| Component | Purpose |
|-----------|---------|
| `_WrappedDataset` | Hashable wrapper for `xr.Dataset` |
| `dataset_safe_lru_cache` | Decorator for caching dataset-accepting functions |

Sources: [weatherbench2/utils.py:322-350]()

## Testing and Mocking Utilities

WeatherBench2 provides comprehensive mocking utilities for generating test datasets with realistic structures.

### Mock Dataset Generation

```mermaid
graph TD
    subgraph "Mock Dataset Types"
        A[mock_truth_data] --> A1["Basic truth dataset with variables"]
        B[mock_forecast_data] --> B1["Forecast with lead times and ensembles"]
        C[mock_hourly_climatology_data] --> C1["Climatology with hour/dayofyear dims"]
    end
    
    subgraph "Configuration Parameters"
        D[variables_3d] --> A
        E[variables_2d] --> A
        F[spatial_resolution_in_degrees] --> A
        G[time_start_stop] --> A
        H[lead_start_stop] --> B
        I[ensemble_size] --> B
        J[hour_interval] --> C
    end
    
    subgraph "Common Usage"
        K[unit_tests] --> A
        L[integration_tests] --> B
        M[climatology_tests] --> C
    end
```

Sources: [weatherbench2/schema.py:62-127]()

### Mock Dataset Parameters

| Function | Key Parameters | Output Dimensions |
|----------|----------------|-------------------|
| `mock_truth_data` | `variables_3d`, `variables_2d`, `levels`, `spatial_resolution_in_degrees` | `(time, level, longitude, latitude)` |
| `mock_forecast_data` | `lead_start`, `lead_stop`, `ensemble_size` | `(time, prediction_timedelta, realization, ...)` |
| `mock_hourly_climatology_data` | `hour_interval` | `(hour, dayofyear, longitude, latitude)` |

These functions generate zero-filled datasets with realistic coordinate structures, supporting comprehensive testing of evaluation pipelines without requiring actual weather data.

Sources: [weatherbench2/schema.py:62-127]()