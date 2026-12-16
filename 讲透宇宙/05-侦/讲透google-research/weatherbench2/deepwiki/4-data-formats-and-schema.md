<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/weatherbench2 · page 4 Data Formats and Schema · fetched 2026-11-24 -->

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

