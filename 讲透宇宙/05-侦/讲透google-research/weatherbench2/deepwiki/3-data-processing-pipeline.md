<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/weatherbench2 · page 3 Data Processing Pipeline · fetched 2026-11-24 -->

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

