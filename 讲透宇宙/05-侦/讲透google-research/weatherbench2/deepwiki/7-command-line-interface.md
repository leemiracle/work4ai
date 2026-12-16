<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/weatherbench2 · page 7 Command Line Interface · fetched 2026-11-24 -->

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

