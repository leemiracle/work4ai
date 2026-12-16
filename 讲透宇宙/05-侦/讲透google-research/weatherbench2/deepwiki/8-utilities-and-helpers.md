<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/weatherbench2 · page 8 Utilities and Helpers · fetched 2026-11-24 -->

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