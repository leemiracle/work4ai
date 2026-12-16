<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/arco-era5 · page 3 Data Organization · fetched 2026-11-24 -->

# Data Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [environment.yml](environment.yml)
- [src/arco_era5/constant.py](src/arco_era5/constant.py)
- [src/model-level-native-vertical-zarr-initializer.py](src/model-level-native-vertical-zarr-initializer.py)
- [src/update-model-level-native-vertical-zarr-data.py](src/update-model-level-native-vertical-zarr-data.py)

</details>



This page provides a comprehensive guide to understanding how ARCO-ERA5 data is organized in Google Cloud Storage, including the distinction between Cloud Optimized (CO) and Analysis Ready (AR) datasets, variable categorization, grid representations, and storage structures.

For information about accessing this data programmatically, see [Accessing Data with xarray](#2.1). For details on how data flows through processing pipelines to create these datasets, see [Data Processing Pipeline](#5). For technical details about grid types and vertical coordinates, see [Grid Types and Representations](#3.4) and [Vertical Coordinates](#3.5).

## Storage Hierarchy

ARCO-ERA5 data is organized in a three-tier directory structure within the `gcp-public-data-arco-era5` bucket in the `us-central1` region:

```mermaid
graph TB
    BUCKET["gs://gcp-public-data-arco-era5/"]
    
    subgraph "Analysis Ready (AR)"
        AR_DIR["ar/"]
        AR_FULL["full_37-1h-0p25deg-chunk-1.zarr-v3<br/>2.05 PB<br/>37 pressure levels + surface"]
        AR_ML["model-level-1h-0p25deg.zarr-v1<br/>5.88 PB<br/>137 hybrid levels"]
    end
    
    subgraph "Cloud Optimized (CO)"
        CO_DIR["co/"]
        CO_ML_WIND["model-level-wind.zarr-v2<br/>664 TB<br/>T639 Spherical Harmonics"]
        CO_ML_MOIST["model-level-moisture.zarr-v2<br/>~1 PB<br/>N320 Gaussian Grid"]
        CO_SL_SURF["single-level-surface.zarr-v2<br/>2.42 TB<br/>TL639 Spectral"]
        CO_SL_REAN["single-level-reanalysis.zarr-v2<br/>~600 TB<br/>N320 Gaussian Grid"]
        CO_SL_FCST["single-level-forecast.zarr-v2<br/>~50 TB<br/>N320 Gaussian Grid<br/>includes step dimension"]
    end
    
    subgraph "Raw Data"
        RAW_DIR["raw/"]
        RAW_GRIB["GRIB files"]
        RAW_NC["NetCDF files"]
    end
    
    BUCKET --> AR_DIR
    BUCKET --> CO_DIR
    BUCKET --> RAW_DIR
    
    AR_DIR --> AR_FULL
    AR_DIR --> AR_ML
    
    CO_DIR --> CO_ML_WIND
    CO_DIR --> CO_ML_MOIST
    CO_DIR --> CO_SL_SURF
    CO_DIR --> CO_SL_REAN
    CO_DIR --> CO_SL_FCST
    
    RAW_DIR --> RAW_GRIB
    RAW_DIR --> RAW_NC
```

**Sources**: [README.md:49-53](), [src/arco_era5/constant.py:30-41]()

## Dataset Classification

ARCO-ERA5 provides two fundamentally different representations of ERA5 data, serving distinct use cases:

| Aspect | Cloud Optimized (CO) | Analysis Ready (AR) |
|--------|---------------------|---------------------|
| **Purpose** | Preserve native grid fidelity for research | ML-ready, unified datasets for training |
| **Grid** | Native (T639, TL639, N320) | Uniform 0.25° equiangular lat-lon |
| **Total Size** | ~1.8 PB (5 datasets) | ~7.9 PB (2 datasets) |
| **Dataset Count** | 5 separate Zarr stores | 2 Zarr stores |
| **Chunking** | Time: 48h, Level: 1 | Time: 1h, full spatial |
| **Target Users** | Researchers needing interpolation control | ML practitioners, climate analysts |
| **Processing** | GRIB → Zarr, no regridding | Regridded via Metview operations |

**Sources**: [README.md:42-45](), [README.md:68-95]()

## Cloud Optimized (CO) Datasets

The CO layer consists of five Zarr stores that preserve ERA5's native grid representations. These datasets are organized by variable type and data origin.

### CO Dataset Specifications

```mermaid
graph LR
    subgraph "Model Level Variables"
        ML_VARS["11 atmospheric variables<br/>137 hybrid levels"]
        ML_WIND_VARS["d, vo<br/>divergence, vorticity"]
        ML_MOIST_VARS["cc, ciwc, clwc, crwc, cswc<br/>o3, q, t, w"]
    end
    
    subgraph "Single Level Variables"
        SL_VARS["244 surface variables"]
        SL_SURF_VARS["z, lnsp<br/>geopotential, log surface pressure"]
        SL_REAN_VARS["~220 reanalysis variables<br/>instantaneous + accumulated"]
        SL_FCST_VARS["~20 forecast variables<br/>with step dimension"]
    end
    
    subgraph "CO Storage"
        CO_ML_WIND_STORE["model-level-wind.zarr-v2<br/>T639 spectral<br/>410,240 values/timestep"]
        CO_ML_MOIST_STORE["model-level-moisture.zarr-v2<br/>N320 reduced Gaussian<br/>542,080 values/timestep"]
        CO_SL_SURF_STORE["single-level-surface.zarr-v2<br/>TL639 spectral<br/>410,240 values/timestep"]
        CO_SL_REAN_STORE["single-level-reanalysis.zarr-v2<br/>N320 Gaussian<br/>542,080 values/timestep"]
        CO_SL_FCST_STORE["single-level-forecast.zarr-v2<br/>N320 Gaussian<br/>includes step coordinate"]
    end
    
    ML_VARS --> ML_WIND_VARS
    ML_VARS --> ML_MOIST_VARS
    SL_VARS --> SL_SURF_VARS
    SL_VARS --> SL_REAN_VARS
    SL_VARS --> SL_FCST_VARS
    
    ML_WIND_VARS --> CO_ML_WIND_STORE
    ML_MOIST_VARS --> CO_ML_MOIST_STORE
    SL_SURF_VARS --> CO_SL_SURF_STORE
    SL_REAN_VARS --> CO_SL_REAN_STORE
    SL_FCST_VARS --> CO_SL_FCST_STORE
```

**Sources**: [README.md:49-53](), [src/arco_era5/constant.py:30-41]()

### CO Dataset Details

| Dataset | Variables | Grid Type | Size | Chunking | Path |
|---------|-----------|-----------|------|----------|------|
| **model-level-wind** | `d` (divergence), `vo` (vorticity) | T639 Spherical Harmonics | 664 TB | `{'time': 48, 'hybrid': 1}` | `gs://gcp-public-data-arco-era5/co/model-level-wind.zarr-v2/` |
| **model-level-moisture** | `cc`, `ciwc`, `clwc`, `crwc`, `cswc`, `o3`, `q`, `t`, `w` | N320 Reduced Gaussian | ~1 PB | `{'time': 48, 'hybrid': 1}` | `gs://gcp-public-data-arco-era5/co/model-level-moisture.zarr-v2/` |
| **single-level-surface** | `z` (geopotential), `lnsp` (log surface pressure) | TL639 Spectral | 2.42 TB | `{'time': 48, 'values': 410240}` | `gs://gcp-public-data-arco-era5/co/single-level-surface.zarr-v2/` |
| **single-level-reanalysis** | ~220 surface variables (temperature, winds, precipitation, etc.) | N320 Gaussian | ~600 TB | `{'time': 48, 'values': 542080}` | `gs://gcp-public-data-arco-era5/co/single-level-reanalysis.zarr-v2/` |
| **single-level-forecast** | ~20 forecast variables with `step` dimension | N320 Gaussian | ~50 TB | `{'time': 48, 'step': 1, 'values': 542080}` | `gs://gcp-public-data-arco-era5/co/single-level-forecast.zarr-v2/` |

**Key characteristics:**
- **Native grid preservation**: Wind components use spectral representation for maximum accuracy in representing atmospheric dynamics
- **Chunking strategy**: 48-hour temporal chunks enable parallel processing while maintaining reasonable chunk sizes
- **Vertical structure**: Model-level datasets contain all 137 hybrid levels; single-level datasets have no vertical dimension

**Sources**: [src/arco_era5/constant.py:30-41](), [README.md:49-53]()

## Analysis Ready (AR) Datasets

The AR layer provides two regridded datasets optimized for machine learning workflows and standardized climate analysis. All data is transformed to a uniform 0.25° equiangular lat-lon grid (721×1440 spatial resolution).

### AR Dataset Structure

```mermaid
graph TB
    subgraph "Input Sources"
        PL_DATA["37 Pressure Levels<br/>from CO datasets<br/>via Metview regridding"]
        SL_DATA["244 Surface Variables<br/>from CO datasets<br/>regridded to 0.25°"]
        ML_DATA["137 Model Levels<br/>from CO datasets<br/>includes computed winds"]
    end
    
    subgraph "AR Datasets"
        AR_FULL["full_37-1h-0p25deg-chunk-1.zarr-v3"]
        AR_ML["model-level-1h-0p25deg.zarr-v1"]
    end
    
    subgraph "AR Full Dataset Contents"
        AR_FULL_PL["48 pressure-level variables<br/>dimensions: time, level, latitude, longitude<br/>37 standard levels"]
        AR_FULL_SL["244 surface variables<br/>dimensions: time, latitude, longitude<br/>no level dimension"]
    end
    
    subgraph "AR Model Level Contents"
        AR_ML_VARS["14 model-level variables<br/>dimensions: time, hybrid, latitude, longitude<br/>137 hybrid levels"]
        AR_ML_NOTE["Note: merge with AR Full<br/>for surface variables"]
    end
    
    PL_DATA --> AR_FULL
    SL_DATA --> AR_FULL
    ML_DATA --> AR_ML
    
    AR_FULL --> AR_FULL_PL
    AR_FULL --> AR_FULL_SL
    
    AR_ML --> AR_ML_VARS
    AR_ML --> AR_ML_NOTE
```

**Sources**: [README.md:68-95](), [src/model-level-native-vertical-zarr-initializer.py:38-51]()

### AR Dataset Details

#### full_37-1h-0p25deg-chunk-1.zarr-v3

This is the primary analysis-ready dataset used to train GraphCast, NeuralGCM, and other weather models.

| Attribute | Value |
|-----------|-------|
| **Path** | `gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3` |
| **Size** | 2.05 PB |
| **Grid** | 0.25° equiangular (721 lat × 1440 lon) |
| **Pressure Levels** | 37 levels: 1, 2, 3, 5, 7, 10, 20, 30, 50, 70, 100, 125, 150, 175, 200, 225, 250, 300, 350, 400, 450, 500, 550, 600, 650, 700, 750, 775, 800, 825, 850, 875, 900, 925, 950, 975, 1000 hPa |
| **Temporal Coverage** | 1979-present, hourly (00-23 UTC) |
| **Chunking** | `{'time': 1, 'latitude': 721, 'longitude': 1440, 'level': 37}` |
| **Chunk Size** | 154 MB per variable |
| **Variables** | 48 pressure-level variables + 244 surface variables |

**Dimensions:**
- `time`: datetime64[ns], hourly from 1979-01-01
- `level`: float32, 37 pressure levels in hPa
- `latitude`: float32, 90.0 to -90.0, step -0.25
- `longitude`: float32, 0.0 to 359.75, step 0.25

**Sources**: [README.md:72-95](), [src/arco_era5/constant.py:35]()

#### model-level-1h-0p25deg.zarr-v1

This dataset provides the full vertical resolution of ERA5's atmospheric model on a uniform grid.

| Attribute | Value |
|-----------|-------|
| **Path** | `gs://gcp-public-data-arco-era5/ar/model-level-1h-0p25deg.zarr-v1` |
| **Size** | 5.88 PB |
| **Grid** | 0.25° equiangular (721 lat × 1440 lon) |
| **Hybrid Levels** | 137 levels (1-137, surface to top of atmosphere) |
| **Temporal Coverage** | 1979-present, hourly |
| **Chunking** | `{'time': 1, 'hybrid': 18, 'latitude': 721, 'longitude': 1440}` |
| **Variables** | 14 model-level variables including computed winds and geopotential |

**Variables included:**
- Thermodynamic: `temperature`, `specific_humidity`
- Cloud properties: `fraction_of_cloud_cover`, `specific_cloud_ice_water_content`, `specific_cloud_liquid_water_content`, `specific_rain_water_content`, `specific_snow_water_content`
- Dynamics: `u_component_of_wind`, `v_component_of_wind`, `vertical_velocity`, `divergence`, `vorticity`
- Other: `ozone_mass_mixing_ratio`, `geopotential`

**Note**: This dataset does *not* include surface variables. Users must merge it with `full_37` for complete atmospheric profiles with surface conditions.

**Dimensions:**
- `time`: datetime64[ns], hourly from 1979-01-01
- `hybrid`: float32, 1-137 (hybrid model levels)
- `latitude`: float32, 90.0 to -90.0, step -0.25
- `longitude`: float32, 0.0 to 359.75, step 0.25

**Sources**: [src/model-level-native-vertical-zarr-initializer.py:38-120](), [README.md:68-95]()

## Variable Organization

ARCO-ERA5 contains 256 distinct ERA5 variables organized by atmospheric level type and data origin.

### Variable Taxonomy

```mermaid
graph TB
    subgraph "ERA5 Variables (256 total)"
        SL["Single-Level Variables<br/>244 variables<br/>surface and column"]
        ML["Model-Level Variables<br/>11 variables × 137 levels<br/>atmospheric profiles"]
        PL["Pressure-Level Variables<br/>same 11 variables × 37 levels<br/>interpolated to standard levels"]
    end
    
    subgraph "Single-Level Categories"
        SL_STATIC["Static Fields<br/>z, lsm, anor, isor, slor"]
        SL_INSTANT["Instantaneous Fields<br/>2t, 10u, 10v, msl, skt, etc."]
        SL_ACCUM["Accumulated Fields<br/>tp, cp, lsp, e, ro, etc."]
        SL_DERIVED["Derived Fields<br/>cape, cin, tcc, etc."]
    end
    
    subgraph "Model/Pressure-Level Variables"
        ML_THERMO["Thermodynamic<br/>t, q"]
        ML_CLOUD["Cloud Properties<br/>cc, ciwc, clwc, crwc, cswc"]
        ML_WIND["Wind Components<br/>u, v, w<br/>or d, vo (spectral)"]
        ML_OTHER["Other<br/>o3, z"]
    end
    
    SL --> SL_STATIC
    SL --> SL_INSTANT
    SL --> SL_ACCUM
    SL --> SL_DERIVED
    
    ML --> ML_THERMO
    ML --> ML_CLOUD
    ML --> ML_WIND
    ML --> ML_OTHER
    
    PL --> ML_THERMO
    PL --> ML_CLOUD
    PL --> ML_WIND
    PL --> ML_OTHER
```

**Sources**: [README.md:100-370](), [src/arco_era5/constant.py:14-29]()

### Variable Name Mapping

The codebase maintains consistent mapping between GRIB short names and full descriptive names:

| Short Name | Full Name | Description |
|------------|-----------|-------------|
| `cc` | `fraction_of_cloud_cover` | Cloud cover fraction (0-1) |
| `ciwc` | `specific_cloud_ice_water_content` | Ice water content (kg/kg) |
| `clwc` | `specific_cloud_liquid_water_content` | Liquid water content (kg/kg) |
| `crwc` | `specific_rain_water_content` | Rain water content (kg/kg) |
| `cswc` | `specific_snow_water_content` | Snow water content (kg/kg) |
| `d` | `divergence` | Horizontal divergence (s⁻¹) |
| `o3` | `ozone_mass_mixing_ratio` | Ozone concentration (kg/kg) |
| `q` | `specific_humidity` | Water vapor mixing ratio (kg/kg) |
| `t` | `temperature` | Temperature (K) |
| `vo` | `vorticity` | Relative vorticity (s⁻¹) |
| `w` | `vertical_velocity` | Vertical velocity (Pa/s) |
| `u` | `u_component_of_wind` | Eastward wind (m/s) |
| `v` | `v_component_of_wind` | Northward wind (m/s) |
| `z` | `geopotential` | Geopotential (m²/s²) |

This mapping is defined in [src/arco_era5/constant.py:14-29]() as the `variables_full_names` dictionary and used throughout the processing pipeline to maintain naming consistency.

**Sources**: [src/arco_era5/constant.py:14-29](), [src/model-level-native-vertical-zarr-initializer.py:38-50]()

## Storage Paths and Access Patterns

### Path Constants in Code

All Zarr dataset paths are centrally defined in the `ARCO_ERA5_ZARR_FILES` dictionary:

```mermaid
graph LR
    subgraph "Code Definition"
        CONST["src/arco_era5/constant.py"]
        DICT["ARCO_ERA5_ZARR_FILES dict"]
    end
    
    subgraph "Dataset Keys"
        KEY_AR["'ar'"]
        KEY_ML_MOIST["'ml_moisture'"]
        KEY_ML_WIND["'ml_wind'"]
        KEY_SL_FCST["'sl_forecast'"]
        KEY_SL_REAN["'sl_reanalysis'"]
        KEY_SL_SURF["'sl_surface'"]
    end
    
    subgraph "GCS Paths"
        PATH_AR["gs://.../ar/full_37-1h-0p25deg-chunk-1.zarr-v3"]
        PATH_ML_M["gs://.../co/model-level-moisture.zarr-v2"]
        PATH_ML_W["gs://.../co/model-level-wind.zarr-v2"]
        PATH_SL_F["gs://.../co/single-level-forecast.zarr-v2"]
        PATH_SL_R["gs://.../co/single-level-reanalysis.zarr-v2"]
        PATH_SL_S["gs://.../co/single-level-surface.zarr-v2"]
    end
    
    CONST --> DICT
    DICT --> KEY_AR
    DICT --> KEY_ML_MOIST
    DICT --> KEY_ML_WIND
    DICT --> KEY_SL_FCST
    DICT --> KEY_SL_REAN
    DICT --> KEY_SL_SURF
    
    KEY_AR --> PATH_AR
    KEY_ML_MOIST --> PATH_ML_M
    KEY_ML_WIND --> PATH_ML_W
    KEY_SL_FCST --> PATH_SL_F
    KEY_SL_REAN --> PATH_SL_R
    KEY_SL_SURF --> PATH_SL_S
```

The paths are defined as:

```python
ARCO_ERA5_ZARR_FILES = {
    "ar": "gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3",
    "ml_moisture": "gs://gcp-public-data-arco-era5/co/model-level-moisture.zarr-v2",
    "ml_wind": "gs://gcp-public-data-arco-era5/co/model-level-wind.zarr-v2",
    "sl_forecast": "gs://gcp-public-data-arco-era5/co/single-level-forecast.zarr-v2",
    "sl_reanalysis": "gs://gcp-public-data-arco-era5/co/single-level-reanalysis.zarr-v2",
    "sl_surface": "gs://gcp-public-data-arco-era5/co/single-level-surface.zarr-v2"
}
```

**Sources**: [src/arco_era5/constant.py:34-41]()

### Access Patterns by Use Case

| Use Case | Recommended Dataset | Access Pattern | Code Reference |
|----------|---------------------|----------------|----------------|
| **ML Training** | `ar/full_37` | `xarray.open_zarr()` with `chunks=None` | [README.md:78-86]() |
| **Model-Level ML** | `ar/model-level` + `ar/full_37` | Open both, merge via `xr.merge()` | [README.md:68-95]() |
| **Custom Interpolation** | `co/model-level-*` | Open with time chunks: `chunks={'time': 48}` | [src/arco_era5/constant.py:30-32]() |
| **Surface Analysis** | `co/single-level-reanalysis` | Direct variable selection, time slicing | [README.md:49-53]() |
| **Spectral Analysis** | `co/model-level-wind` or `co/single-level-surface` | Access raw spectral coefficients | [src/arco_era5/constant.py:30-32]() |

**Sources**: [README.md:78-86](), [src/arco_era5/constant.py:30-41]()

## Metadata and Temporal Coverage

All Zarr stores include metadata attributes for tracking data currency and validity:

| Attribute | Description | Example |
|-----------|-------------|---------|
| `valid_time_start` | First timestamp with data (inclusive) | `'1979-01-01T00:00:00'` |
| `valid_time_stop` | Last timestamp with ERA5 stable data (inclusive) | `'2024-08-31T23:00:00'` |
| `valid_time_stop_era5t` | Last timestamp with ERA5T preliminary data (inclusive) | `'2024-11-30T23:00:00'` |
| `last_updated` | Most recent update timestamp | `'2024-12-05T14:23:00Z'` |

**Usage pattern:**
```python
ds = xarray.open_zarr('gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3',
                      chunks=None, storage_options=dict(token='anon'))
# Select only validated data
ar_data = ds.sel(time=slice(ds.attrs['valid_time_start'], ds.attrs['valid_time_stop']))
```

**Update cadence:**
- **ERA5 stable**: Monthly updates (~9th of each month) with 3-month delay
- **ERA5T preliminary**: Daily/monthly updates with ~1 week delay (5-6 days ECMWF processing + 1-2 days ingestion)

**Sources**: [README.md:56-57](), [README.md:78-87]()

---

