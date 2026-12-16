<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/arco-era5 · page 2 Getting Started · fetched 2026-11-24 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/0-Surface-Reanalysis-Walkthrough.ipynb](docs/0-Surface-Reanalysis-Walkthrough.ipynb)
- [docs/1-Model-Levels-Walkthrough.ipynb](docs/1-Model-Levels-Walkthrough.ipynb)

</details>



This page provides a quick start guide for accessing and using ARCO-ERA5 datasets. It covers the minimum requirements, basic authentication setup, and simple data access patterns using xarray.

For detailed information on xarray operations and advanced access patterns, see [Accessing Data with xarray](#2.1). For interactive examples and tutorials, see [Jupyter Notebook Examples](#2.2). For comprehensive dataset documentation, see [Data Organization](#3).

## Prerequisites

ARCO-ERA5 requires Python 3.8-3.10 with the following core dependencies:

| Package | Purpose |
|---------|---------|
| `xarray` | Primary data access interface |
| `zarr` | Read Zarr-formatted data |
| `fsspec` | Filesystem abstraction |
| `gcsfs` | Google Cloud Storage access |

Optional packages for analysis:
- `dask`: Parallel/lazy computation
- `numpy`, `pandas`: Data manipulation
- `matplotlib`, `cartopy`: Visualization

**Installation:**
```bash
pip install xarray zarr fsspec gcsfs dask numpy pandas
```

Sources: [README.md:1-67](), [docs/1-Model-Levels-Walkthrough.ipynb:23-38](), [setup.py]()

## Data Access Overview

ARCO-ERA5 provides two classes of datasets stored in Google Cloud Storage:

```mermaid
graph TB
    USER["User Application"]
    
    subgraph "Data Access Method"
        XARRAY["xarray.open_zarr()"]
        PARAMS["Parameters:<br/>• chunks=None<br/>• storage_options={'token':'anon'}"]
    end
    
    subgraph "Cloud Storage: gs://gcp-public-data-arco-era5"
        AR["ar/ (Analysis Ready)<br/>Uniform 0.25° grid"]
        CO["co/ (Cloud Optimized)<br/>Native grids preserved"]
    end
    
    subgraph "AR Datasets"
        AR_FULL["full_37-1h-0p25deg-chunk-1.zarr-v3<br/>37 pressure + surface levels<br/>2.05 PB"]
        AR_ML["model-level-1h-0p25deg.zarr-v1<br/>137 hybrid levels<br/>5.88 PB"]
    end
    
    subgraph "CO Datasets"
        CO_WIND["model-level-wind.zarr-v2<br/>T639 spherical harmonics<br/>664 TB"]
        CO_MOIST["model-level-moisture.zarr-v2<br/>N320 Gaussian grid"]
        CO_SURF["single-level-surface.zarr-v2<br/>TL639 spectral"]
        CO_REAN["single-level-reanalysis.zarr-v2<br/>N320 Gaussian grid"]
        CO_FCST["single-level-forecast.zarr-v2<br/>N320 Gaussian grid"]
    end
    
    USER --> XARRAY
    XARRAY --> PARAMS
    PARAMS --> AR
    PARAMS --> CO
    AR --> AR_FULL
    AR --> AR_ML
    CO --> CO_WIND
    CO --> CO_MOIST
    CO --> CO_SURF
    CO --> CO_REAN
    CO --> CO_FCST
```

**Decision Guide:**

| Use Case | Recommended Dataset | Reason |
|----------|-------------------|--------|
| ML model training | Analysis Ready (AR) | Uniform grid simplifies input pipelines |
| Climate analysis | Analysis Ready (AR) | Standardized coordinates for comparison |
| Custom interpolation | Cloud Optimized (CO) | Full control over regridding methods |
| Maximum fidelity | Cloud Optimized (CO) | Preserves native spectral/Gaussian representation |

Sources: [README.md:47-67](), [README.md:436-530]()

## Quick Start: Analysis Ready Data

### Accessing Pressure and Surface Level Data

```python
import xarray

# Open the full_37 dataset (37 pressure levels + surface)
ds = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3',
    chunks=None,
    storage_options=dict(token='anon'),
)

# Select valid time range from dataset metadata
ar_data = ds.sel(time=slice(ds.attrs['valid_time_start'], ds.attrs['valid_time_stop']))

# Example: Extract 2m temperature for a specific time
temp_2m = ar_data['2m_temperature'].sel(time='2020-01-01T00:00:00')
```

**Dataset characteristics:**
- **Grid:** 721×1440 equiangular lat-lon (0.25° resolution)
- **Levels:** 37 pressure levels (1000-1 hPa) + surface
- **Variables:** 244 single-level + pressure-level fields
- **Temporal coverage:** Check `valid_time_start` and `valid_time_stop` attributes
- **Chunking:** `{'time': 1, 'latitude': 721, 'longitude': 1440, 'level': 37}`

Sources: [README.md:72-95]()

### Accessing Model Level Data

```python
import xarray

# Open model-level dataset (137 hybrid vertical levels)
ds_ml = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/model-level-1h-0p25deg.zarr-v1',
    chunks=None,
    storage_options=dict(token='anon'),
)
ar_ml_data = ds_ml.sel(time=slice(ds_ml.attrs['valid_time_start'], ds_ml.attrs['valid_time_stop']))

# Combine with surface variables from full_37
ar_combined = xarray.merge([
    ar_ml_data, 
    ar_data.drop_dims('level')  # Drop pressure levels to avoid conflicts
])
```

**Dataset characteristics:**
- **Grid:** 721×1440 equiangular lat-lon (0.25° resolution)
- **Levels:** 137 hybrid model levels (surface-following to pressure coordinates)
- **Variables:** 11 atmospheric profile variables (temperature, humidity, wind, cloud properties)
- **Size:** 5.88 PB
- **Chunking:** `{'time': 1, 'hybrid': 18, 'latitude': 721, 'longitude': 1440}`

Sources: [README.md:376-434]()

## Quick Start: Cloud Optimized Data

CO datasets preserve ERA5's native grid representations. Access patterns differ based on grid type:

```mermaid
graph LR
    subgraph "Spectral Data (Spherical Harmonics)"
        SURF["single-level-surface.zarr-v2<br/>Variables: z, lnsp<br/>Grid: TL639<br/>Shape: (time, values=410240)"]
        WIND["model-level-wind.zarr-v2<br/>Variables: d, vo<br/>Grid: T639<br/>Shape: (time, hybrid=137, values=410240)"]
    end
    
    subgraph "Gaussian Grid Data"
        MOIST["model-level-moisture.zarr-v2<br/>Variables: q, o3, cloud fields<br/>Grid: N320 reduced Gaussian<br/>Shape: (time, hybrid=137, values=542080)"]
        REAN["single-level-reanalysis.zarr-v2<br/>Most surface variables<br/>Grid: N320 reduced Gaussian<br/>Shape: (time, values=542080)"]
        FCST["single-level-forecast.zarr-v2<br/>Forecast-based variables<br/>Grid: N320 reduced Gaussian<br/>Has 'step' dimension"]
    end
    
    CONVERT["Conversion Tool<br/>metview or custom"]
    
    SURF --> CONVERT
    WIND --> CONVERT
    MOIST --> CONVERT
    REAN --> CONVERT
    FCST --> CONVERT
    
    CONVERT --> LATLON["Regular Lat-Lon Grid<br/>User-specified resolution"]
```

### Example: Single-Level Surface Data (Spectral)

```python
import xarray

# Open spectral surface data
ds_surf = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/co/single-level-surface.zarr-v2',
    chunks={'time': 48},  # Process 48 hours at once
    storage_options=dict(token='anon'),
)

# Data has 'values' dimension (410240 spectral coefficients)
# Requires spectral-to-grid conversion for visualization
print(ds_surf.dims)  # Output: time, values
print(ds_surf.data_vars)  # Output: z (geopotential), lnsp (log surface pressure)
```

### Example: Single-Level Reanalysis (Gaussian Grid)

```python
import xarray

# Open Gaussian grid reanalysis data
ds_rean = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/co/single-level-reanalysis.zarr-v2',
    chunks={'time': 48},
    storage_options=dict(token='anon'),
)

# Data has 'values' dimension (542080 grid points)
# Grid is reduced Gaussian (varying points per latitude circle)
print(ds_rean.dims)  # Output: time, values
```

**Key differences from AR data:**
- **Dimension names:** `values` instead of `latitude`/`longitude`
- **Grid types:** Spectral coefficients (T639/TL639) or reduced Gaussian points (N320)
- **Chunking:** Time-based (48 hours) × 1 level for parallel processing
- **Use case:** Advanced users requiring native grid representation

Sources: [README.md:436-530](), [docs/1-Model-Levels-Walkthrough.ipynb:74-100]()

## Authentication

ARCO-ERA5 data is publicly accessible with anonymous authentication. No Google Cloud Platform credentials are required for read-only access.

```python
# Anonymous access (default for ARCO-ERA5)
ds = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3',
    storage_options=dict(token='anon'),  # Anonymous access
)
```

**Optional: Authenticated Access**

If you encounter permission issues or need to access other GCP resources, configure application default credentials:

```bash
gcloud auth application-default login
```

This command sets up credentials that `gcsfs` automatically uses. Note: `gcloud auth login` only authenticates the CLI tool, not programmatic access libraries.

```python
# Authenticated access (uses application default credentials)
ds = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3',
    # storage_options not needed with application default credentials
)
```

Sources: [docs/1-Model-Levels-Walkthrough.ipynb:46-63]()

## Dataset Metadata

All ARCO-ERA5 Zarr stores include metadata attributes for data provenance and temporal coverage:

```python
import xarray

ds = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3',
    chunks=None,
    storage_options=dict(token='anon'),
)

# Check temporal coverage
print(f"Start: {ds.attrs['valid_time_start']}")
print(f"Stop (ERA5): {ds.attrs['valid_time_stop']}")
print(f"Stop (ERA5T): {ds.attrs.get('valid_time_stop_era5t', 'N/A')}")
print(f"Last updated: {ds.attrs['last_updated']}")

# Select only valid data range
valid_data = ds.sel(time=slice(ds.attrs['valid_time_start'], ds.attrs['valid_time_stop']))
```

**Key metadata attributes:**

| Attribute | Description |
|-----------|-------------|
| `valid_time_start` | First timestamp with data (inclusive) |
| `valid_time_stop` | Last timestamp with stable ERA5 data (inclusive) |
| `valid_time_stop_era5t` | Last timestamp with preliminary ERA5T data (if available) |
| `last_updated` | Most recent update time (UTC) |

**Update schedule:**
- **ERA5** (stable): Monthly updates ~9th of each month with 3-month delay
- **ERA5T** (preliminary): Daily/monthly updates with ~1 week delay (5-6 days ECMWF processing + 1-2 days ingestion)

Sources: [README.md:55-57]()

## Common Access Patterns

### Pattern 1: Time-Series Extraction

```python
# Extract time series for a specific location
lat, lon = 40.7128, -74.0060  # New York City

ds = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3',
    chunks=None,
    storage_options=dict(token='anon'),
)

# Select nearest grid point and time range
timeseries = ds['2m_temperature'].sel(
    latitude=lat, longitude=lon, method='nearest'
).sel(time=slice('2020-01-01', '2020-12-31'))

# Load into memory
temp_nyc_2020 = timeseries.compute()
```

### Pattern 2: Spatial Subset

```python
# Extract regional data
region = ds.sel(
    latitude=slice(50, 30),   # North to South (descending)
    longitude=slice(-130, -60),  # West to East
    time='2020-07-15T12:00:00'
)

# Select multiple variables
subset = region[['2m_temperature', 'total_precipitation', '10m_u_component_of_wind']]
```

### Pattern 3: Vertical Profile

```python
# Extract atmospheric profile at a location
profile = ds.sel(
    latitude=lat, longitude=lon, method='nearest',
    time='2020-01-15T00:00:00'
)

# Temperature profile across pressure levels
temp_profile = profile['temperature']  # Shape: (level,)
pressure_levels = profile['level']     # Standard pressure levels
```

Sources: [README.md:78-403]()

## Next Steps

- **[Accessing Data with xarray](#2.1):** Detailed guide on chunking strategies, Dask integration, and performance optimization
- **[Jupyter Notebook Examples](#2.2):** Interactive tutorials for surface reanalysis and model-level data workflows
- **[Data Organization](#3):** Complete dataset descriptions, variable catalogs, and grid specifications
- **[Cloud Optimized Datasets](#3.1):** Working with native ERA5 grids (spectral harmonics and Gaussian grids)
- **[Analysis Ready Datasets](#3.2):** Detailed specifications for ML-ready regridded data

## Troubleshooting Quick Reference

| Issue | Solution |
|-------|----------|
| `FileNotFoundError` | Verify dataset path and check anonymous access: `storage_options=dict(token='anon')` |
| `PermissionDenied` | Run `gcloud auth application-default login` if accessing non-public buckets |
| Slow data loading | Reduce spatial/temporal extent or use chunking: `chunks={'time': 48}` |
| Out of memory | Use `chunks=None` for lazy loading, compute only needed subsets |
| Missing time range | Check `ds.attrs['valid_time_start']` and `'valid_time_stop'` for data availability |
| Coordinate mismatch (CO data) | CO datasets use `values` dimension; use AR datasets for lat/lon coordinates |

For detailed troubleshooting, see [Common Error Messages](#9.4).

Sources: [README.md:1-530](), [docs/1-Model-Levels-Walkthrough.ipynb:1-100]()

---

