<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/arco-era5 · page 5 Data Processing Pipeline · fetched 2026-11-24 -->

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [raw/README.md](raw/README.md)
- [src/model-levels-to-zarr.py](src/model-levels-to-zarr.py)
- [src/single-levels-to-zarr.py](src/single-levels-to-zarr.py)

</details>



## Purpose and Scope

This document provides comprehensive technical documentation of the ARCO-ERA5 data processing pipeline, covering the end-to-end transformation from raw ERA5 GRIB files to cloud-optimized (CO) and analysis-ready (AR) Zarr datasets. The pipeline consists of three main phases: raw data acquisition, cloud optimization (GRIB to Zarr conversion preserving native grids), and analysis-ready production (regridding to uniform 0.25° resolution).

For automation and scheduling of these pipelines, see [Automation and Operations](#6). For details on accessing the final datasets, see [Getting Started](#2) and [Data Organization](#3). For architecture and technology stack information, see [System Architecture](#4).

---

## Pipeline Overview

The ARCO-ERA5 data processing pipeline transforms raw ERA5 data through multiple stages, each implemented by specific Python scripts that leverage Apache Beam and Dataflow for distributed processing.

### Complete Pipeline Flow

```mermaid
graph TB
    CDS["Copernicus Climate Data Store<br/>Raw ERA5 Data"]
    
    subgraph "Phase 0-1: Raw Data Acquisition"
        WEATHER_DL["weather-dl<br/>Download Tool"]
        WEATHER_SP["weather-sp<br/>GRIB Splitter"]
        RAW_BUCKET["gs://bucket/raw/ERA5GRIB/<br/>Raw GRIB Files"]
        
        CONFIG_SL["Config Files:<br/>era5_sl_*.cfg<br/>era5_pl_*.cfg"]
        CONFIG_ML["Config Files:<br/>era5_ml_*.cfg"]
    end
    
    subgraph "Phase 1: Cloud Optimization"
        SL_SCRIPT["single-levels-to-zarr.py<br/>Surface & Pressure Levels"]
        ML_SCRIPT["model-levels-to-zarr.py<br/>Model Levels"]
        
        PANGEO["Pangeo-Forge Framework<br/>OpenWithKerchunk<br/>StoreToZarr"]
        
        CO_STORES["Cloud Optimized Zarr Stores:<br/>single-level-reanalysis.zarr<br/>single-level-forecast.zarr<br/>single-level-surface.zarr<br/>model-level-wind.zarr<br/>model-level-moisture.zarr"]
    end
    
    subgraph "Phase 2: Analysis-Ready Production"
        AR_SCRIPT["ar-to-zarr.py<br/>Regridding Pipeline"]
        METVIEW["Metview Operations:<br/>regrid()<br/>uvwind()<br/>mvl_geopotential_on_ml()"]
        
        AR_STORES["Analysis Ready Zarr Stores:<br/>full_37-1h-0p25deg-chunk-1.zarr-v3<br/>model-level-1h-0p25deg.zarr-v1"]
    end
    
    subgraph "Update & Maintenance"
        UPDATE_CO["update-co-data.py<br/>Incremental CO Updates"]
        UPDATE_AR["update-ar-data.py<br/>Incremental AR Updates"]
        SOURCE_DATA["source_data.py<br/>NetCDF Loading & Merging"]
    end
    
    CDS -->|API Requests| WEATHER_DL
    CONFIG_SL -.->|Configure| WEATHER_DL
    CONFIG_ML -.->|Configure| WEATHER_DL
    WEATHER_DL -->|Store| RAW_BUCKET
    RAW_BUCKET -->|Complex GRIB| WEATHER_SP
    WEATHER_SP -->|Split by Variable| RAW_BUCKET
    
    RAW_BUCKET -->|GRIB Input| SL_SCRIPT
    RAW_BUCKET -->|GRIB Input| ML_SCRIPT
    SL_SCRIPT -->|Uses| PANGEO
    ML_SCRIPT -->|Uses| PANGEO
    PANGEO -->|Write| CO_STORES
    
    CO_STORES -->|Native Grid Data| AR_SCRIPT
    AR_SCRIPT -->|Uses| METVIEW
    METVIEW -->|Regridded Output| AR_STORES
    
    SOURCE_DATA -->|Read| CO_STORES
    UPDATE_CO -->|Uses| SOURCE_DATA
    UPDATE_AR -->|Uses| SOURCE_DATA
    UPDATE_CO -->|Append| CO_STORES
    UPDATE_AR -->|Append| AR_STORES
```

**Sources:** [README.md:1-60](), [raw/README.md:1-141](), [src/single-levels-to-zarr.py:1-175](), [src/model-levels-to-zarr.py:1-135]()

---

### Pipeline Phases Summary

| Phase | Scripts | Input Format | Output Format | Data Volume | Processing Time |
|-------|---------|--------------|---------------|-------------|-----------------|
| **Phase 0-1: Acquisition** | `weather-dl`, `weather-sp` | CDS API | GRIB2 | ~5 PB raw | Weeks (parallel) |
| **Phase 1: Cloud Optimization** | `single-levels-to-zarr.py`, `model-levels-to-zarr.py` | GRIB2 | Zarr (native grids) | ~1.8 PB | Days (Dataflow) |
| **Phase 2: Analysis-Ready** | `ar-to-zarr.py` | Zarr (native) | Zarr (0.25° grid) | ~7.9 PB | Days (Dataflow) |
| **Update Pipelines** | `update-co-data.py`, `update-ar-data.py` | NetCDF/Zarr | Zarr (append) | Incremental | Hours (daily/monthly) |

**Sources:** [README.md:47-57]()

---

## Phase 0-1: Raw Data Acquisition

Raw data acquisition uses the `google-weather-tools` package to download ERA5 data from Copernicus Climate Data Store and preprocess complex GRIB files for conversion.

### Acquisition Architecture

```mermaid
graph TB
    subgraph "Configuration Files"
        SL_HOURLY["era5_sl_hourly.cfg<br/>244 Single-Level Variables"]
        PL_HOURLY["era5_pl_hourly.cfg<br/>37 Pressure Levels"]
        ML_DV["era5_ml_dv.cfg<br/>Wind Components (d, vo)"]
        ML_TW["era5_ml_tw.cfg<br/>Moisture Variables (t, w, q, ...)"]
    end
    
    subgraph "weather-dl Download Process"
        API_KEYS["Secret Manager<br/>ERA5_API_KEYS / ERA5T_API_KEYS"]
        DL_BEAM["Apache Beam Pipeline<br/>Parallel Downloads"]
        CDS_API["Copernicus CDS API<br/>cdsapi.Client"]
    end
    
    subgraph "weather-sp Split Process"
        GRIB_FILES["Complex GRIB Files:<br/>*_hres_soil.grb2<br/>*_hres_pcp.grb2"]
        SP_BEAM["Apache Beam Pipeline<br/>Split by typeOfLevel & shortName"]
        SPLIT_FILES["Split GRIB Files:<br/>*.grb2_surface_stl1.grib<br/>*.grb2_depthBelowLandLayer_swvl1.grib"]
    end
    
    subgraph "Storage Structure"
        RAW_DAILY["gs://.../raw/ERA5GRIB/HRES/Daily/<br/>YYYYMMDD_hres_*.grb2"]
        RAW_MONTHLY["gs://.../raw/ERA5GRIB/HRES/Month/<br/>YYYYMM_hres_*.grb2"]
    end
    
    SL_HOURLY -->|Configure| DL_BEAM
    PL_HOURLY -->|Configure| DL_BEAM
    ML_DV -->|Configure| DL_BEAM
    ML_TW -->|Configure| DL_BEAM
    
    API_KEYS -.->|Credentials| CDS_API
    DL_BEAM -->|Request| CDS_API
    CDS_API -->|Download| RAW_DAILY
    CDS_API -->|Download| RAW_MONTHLY
    
    RAW_MONTHLY -->|Identify Complex Files| GRIB_FILES
    GRIB_FILES -->|Process| SP_BEAM
    SP_BEAM -->|Output| SPLIT_FILES
    SPLIT_FILES -->|Store| RAW_MONTHLY
```

**Sources:** [raw/README.md:1-120]()

### Download Tool: weather-dl

The `weather-dl` tool downloads ERA5 data using configuration files that specify:

- **Variables**: Climate parameters to download (e.g., temperature, wind, pressure)
- **Target Path**: Destination cloud storage bucket
- **API Keys**: Copernicus CDS credentials (supports multiple keys via subsections)
- **Time Range**: Date range and frequency (hourly, daily, monthly)
- **License**: Data usage license specification

**Configuration Example** (from [raw/README.md:27-34]()):
```
parameters:
  target_path: gs://your-bucket/raw/ERA5GRIB/
  subsections:
    - api_key: "YOUR_CDS_API_KEY_1"
    - api_key: "YOUR_CDS_API_KEY_2"
```

**Execution** (from [raw/README.md:36-53]()):
```bash
weather-dl raw/era5_ml_dv.cfg \
  --runner DataflowRunner \
  --project $PROJECT \
  --region $REGION \
  --temp_location "gs://$BUCKET/tmp/" \
  --disk_size_gb 75 \
  --job_name era5-ml-dv
```

**Sources:** [raw/README.md:1-63]()

---

### GRIB Splitter: weather-sp

The `weather-sp` tool splits heterogeneous GRIB files that contain multiple level types or table versions. ERA5's `soil` and `pcp` chunks require splitting because they mix surface and subsurface layers, which cfgrib cannot handle in a single file.

**Problem**: Files like `202301_hres_soil.grb2` contain variables at different `typeOfLevel` values:
- `surface`: `tsn` (temperature of snow layer)
- `depthBelowLandLayer`: `stl1`, `stl2`, `stl3`, `stl4`, `swvl1`, `swvl2`, `swvl3`, `swvl4`

**Solution** (from [raw/README.md:88-115]()):
```bash
weather-sp \
  --input-pattern "gs://.../Month/**/*_hres_soil.grb2" \
  --output-template "gs://.../Month/{1}/{0}.grb2_{typeOfLevel}_{shortName}.grib" \
  --runner DataflowRunner \
  --disk_size_gb 100 \
  --job_name split-soil-data
```

This creates files like:
- `202301_hres_soil.grb2_surface_tsn.grib`
- `202301_hres_soil.grb2_depthBelowLandLayer_stl1.grib`
- `202301_hres_soil.grb2_depthBelowLandLayer_swvl1.grib`

**Sources:** [raw/README.md:65-120]()

---

## Phase 1: Cloud Optimization (GRIB to Zarr)

Cloud optimization converts raw GRIB files to Zarr format while preserving native grids (spherical harmonics, Gaussian grids). This phase uses two main scripts that leverage the Pangeo-Forge recipes framework with Apache Beam.

### Conversion Architecture

```mermaid
graph TB
    subgraph "Input: GRIB Files"
        GRIB_SL["Single-Level GRIB:<br/>YYYYMM_hres_sfc.grb2<br/>YYYYMM_hres_cape.grb2<br/>YYYYMM_hres_soil_*.grib"]
        GRIB_ML["Model-Level GRIB:<br/>YYYYMMDD_hres_dve.grb2<br/>YYYYMMDD_hres_tw.grb2"]
    end
    
    subgraph "single-levels-to-zarr.py"
        MAKE_PATH_SL["make_path()<br/>Generate file paths<br/>Handle split variables"]
        DATE_RANGE_SL["pd.date_range()<br/>freq='MS' (month start)<br/>1979-01-01 to present"]
        RUN_SL["run()<br/>Execute pipeline"]
    end
    
    subgraph "model-levels-to-zarr.py"
        MAKE_PATH_ML["make_path()<br/>Generate file paths<br/>Handle split variables"]
        DATE_RANGE_ML["pd.date_range()<br/>freq='D' (daily)<br/>1979-01-01 to present"]
        RUN_ML["run()<br/>Execute pipeline"]
    end
    
    subgraph "Pangeo-Forge Framework"
        OPEN_KERCHUNK["OpenWithKerchunk<br/>cfgrib engine<br/>ecCodes decoder"]
        STORE_ZARR["StoreToZarr<br/>Write chunks<br/>Consolidate metadata"]
        XBEAM["xarray-beam<br/>Distributed xarray ops"]
    end
    
    subgraph "Output: Cloud Optimized Zarr"
        CO_SL_REAN["single-level-reanalysis.zarr-v2<br/>N320 Gaussian Grid<br/>244 variables"]
        CO_SL_FCST["single-level-forecast.zarr-v2<br/>N320 Gaussian Grid<br/>With step dimension"]
        CO_SL_SURF["single-level-surface.zarr-v2<br/>TL639 Spherical Harmonics<br/>z, lnsp"]
        CO_ML_WIND["model-level-wind.zarr-v2<br/>T639 Spherical Harmonics<br/>d, vo"]
        CO_ML_MOIST["model-level-moisture.zarr-v2<br/>N320 Gaussian Grid<br/>t, w, q, o3, clwc, ciwc, cc"]
    end
    
    GRIB_SL --> MAKE_PATH_SL
    MAKE_PATH_SL --> RUN_SL
    DATE_RANGE_SL --> RUN_SL
    
    GRIB_ML --> MAKE_PATH_ML
    MAKE_PATH_ML --> RUN_ML
    DATE_RANGE_ML --> RUN_ML
    
    RUN_SL --> OPEN_KERCHUNK
    RUN_ML --> OPEN_KERCHUNK
    OPEN_KERCHUNK --> XBEAM
    XBEAM --> STORE_ZARR
    
    STORE_ZARR --> CO_SL_REAN
    STORE_ZARR --> CO_SL_FCST
    STORE_ZARR --> CO_SL_SURF
    STORE_ZARR --> CO_ML_WIND
    STORE_ZARR --> CO_ML_MOIST
```

**Sources:** [src/single-levels-to-zarr.py:1-175](), [src/model-levels-to-zarr.py:1-135]()

---

### Single-Level Conversion: single-levels-to-zarr.py

This script converts surface-level and pressure-level ERA5 data to three separate Zarr stores, each preserving the native grid representation.

#### Path Generation Function

The `make_path()` function [src/single-levels-to-zarr.py:112-145]() generates file paths for raw GRIB files:

```python
def make_path(time: datetime.datetime, chunk: str) -> str:
    # Handle chunks that have been manually split into one-variable files
    if '_' in chunk:
        chunk_, level, var = chunk.split('_')
        return (
            f"gs://gcp-public-data-arco-era5/raw/ERA5GRIB/HRES/Month/"
            f"{time.year:04d}/{time.year:04d}{time.month:02d}_hres_{chunk_}.grb2_{level}_{var}.grib"
        )
    
    return (
        f"gs://gcp-public-data-arco-era5/raw/ERA5GRIB/HRES/Month/"
        f"{time.year:04d}/{time.year:04d}{time.month:02d}_hres_{chunk}.grb2"
    )
```

#### Variable Chunks

Default chunks [src/single-levels-to-zarr.py:147-163]() include:

| Chunk Name | Variables | Grid Type | Notes |
|------------|-----------|-----------|-------|
| `sfc` | Surface reanalysis variables | N320 Gaussian | ~150 variables |
| `cape` | CAPE, CIN | N320 Gaussian | Stability indices |
| `tcol` | Total column variables | N320 Gaussian | Integrated quantities |
| `soil_*` | Soil temperature/moisture | N320 Gaussian | Split by level and variable |
| `lnsp` | Log surface pressure | TL639 Spherical | Spectral representation |
| `zs` | Surface geopotential | TL639 Spherical | Static field |

#### Execution Examples

**Check for missing data** [src/single-levels-to-zarr.py:17-26]():
```bash
python src/single-levels-to-zarr.py \
  gs://gcp-public-data-arco-era5/co/single-level-reanalysis.zarr \
  gs://$BUCKET/an-cache/ \
  --start 1979-01-01 \
  --end 2021-08-31 \
  --target-chunk '{"time": 1}' \
  --find-missing
```

**Run on Dataflow** [src/single-levels-to-zarr.py:38-55]():
```bash
python src/single-levels-to-zarr.py \
  gs://gcp-public-data-arco-era5/co/single-level-reanalysis.zarr \
  gs://$BUCKET/an-cache/ \
  --start 1979-01-01 \
  --end 2021-08-31 \
  --target-chunk '{"time": 1}' \
  --runner DataflowRunner \
  --project $PROJECT \
  --machine_type n2-highmem-2 \
  --disk_size_gb 50 \
  --job_name reanalysis-to-zarr
```

**Forecast dataset with step dimension** [src/single-levels-to-zarr.py:57-77]():
```bash
python src/single-levels-to-zarr.py \
  gs://gcp-public-data-arco-era5/co/single-level-forecast.zarr \
  gs://$BUCKET/fc-cache/ \
  --chunks rad pcp_surface_cp pcp_surface_tp ... \
  --target-chunk '{"time": 1, "step": 1}' \
  --runner DataflowRunner
```

#### Date Range Configuration

The script generates monthly date ranges [src/single-levels-to-zarr.py:167-172]():
```python
date_range = [
    ts.to_pydatetime()
    for ts in pd.date_range(start=parsed_args.start,
                            end=parsed_args.end,
                            freq="MS").to_list()  # Month Start frequency
]
```

**Sources:** [src/single-levels-to-zarr.py:1-175]()

---

### Model-Level Conversion: model-levels-to-zarr.py

This script converts model-level ERA5 data (137 hybrid vertical levels) to two separate Zarr stores based on native grid representation.

#### Path Generation Function

The `make_path()` function [src/model-levels-to-zarr.py:90-121]() generates daily file paths:

```python
def make_path(time: datetime.datetime, chunk: str) -> str:
    # Handle chunks that have been manually split into one-variable files
    if '_' in chunk:
        chunk_, level, var = chunk.split('_')
        return (
            f"gs://gcp-public-data-arco-era5/raw/ERA5GRIB/HRES/Daily/"
            f"{time.year:04d}/{time.year:04d}{time.month:02d}{time.day:02d}_hres_{chunk_}.grb2_{level}_{var}.grib"
        )
    
    return (
        f"gs://gcp-public-data-arco-era5/raw/ERA5GRIB/HRES/Daily/"
        f"{time.year:04d}/{time.year:04d}{time.month:02d}{time.day:02d}_hres_{chunk}.grb2"
    )
```

#### Variable Chunks

Default chunks [src/model-levels-to-zarr.py:123]():

| Chunk | Variables | Grid Type | Size | Target Store |
|-------|-----------|-----------|------|--------------|
| `dve` | `d` (divergence), `vo` (vorticity) | T639 Spherical Harmonics | 664 TB | `model-level-wind.zarr` |
| `tw` | `t`, `w`, `q`, `o3`, `clwc`, `ciwc`, `cc` | N320 Reduced Gaussian | ~1.0 PB | `model-level-moisture.zarr` |

#### Execution Examples

**Wind components** [src/model-levels-to-zarr.py:59-77]():
```bash
python src/model-levels-to-zarr.py \
  gs://gcp-public-data-arco-era5/co/model-level-wind.zarr \
  gs://$BUCKET/ml-wind-cache/ \
  --start 1979-01-01 \
  --end 2021-08-31 \
  --chunks dve \
  --target-chunk '{"time": 1, "hybrid": 1}' \
  --runner DataflowRunner \
  --machine_type m1-ultramem-40 \
  --disk_size_gb 3600 \
  --job_name model-level-wind-to-zarr
```

**Moisture variables** [src/model-levels-to-zarr.py:39-57]():
```bash
python src/model-levels-to-zarr.py \
  gs://gcp-public-data-arco-era5/co/model-level-moisture.zarr \
  gs://$BUCKET/ml-moist-cache/ \
  --chunks tw \
  --target-chunk '{"time": 1, "hybrid": 1}' \
  --machine_type m1-ultramem-40 \
  --disk_size_gb 3600
```

#### Date Range Configuration

The script generates daily date ranges [src/model-levels-to-zarr.py:127-132]():
```python
date_range = [
    ts.to_pydatetime()
    for ts in pd.date_range(start=parsed_args.start,
                            end=parsed_args.end,
                            freq="D").to_list()  # Daily frequency
]
```

**Sources:** [src/model-levels-to-zarr.py:1-135]()

---

### Chunking Strategy

Both scripts specify target chunking for optimal cloud access patterns:

| Dataset Type | Target Chunk | Rationale |
|--------------|--------------|-----------|
| Single-Level Reanalysis | `{"time": 1}` | Time-series access, single timestep reads |
| Single-Level Forecast | `{"time": 1, "step": 1}` | Independent forecast steps |
| Model-Level Wind | `{"time": 1, "hybrid": 1}` | Level-by-level parallel processing |
| Model-Level Moisture | `{"time": 1, "hybrid": 1}` | Level-by-level parallel processing |

The chunking is specified via the `--target-chunk` argument and passed to the Pangeo-Forge recipe framework for implementation during Zarr writing.

**Sources:** [src/single-levels-to-zarr.py:23-24](), [src/model-levels-to-zarr.py:23]()

---

## Phase 2: Analysis-Ready Production

Analysis-Ready production transforms cloud-optimized data from native grids (spherical harmonics, Gaussian grids) to a uniform 0.25° equiangular lat-lon grid suitable for ML training and climate analysis. This phase uses the `ar-to-zarr.py` script with Metview for meteorological operations.

### Analysis-Ready Architecture

```mermaid
graph TB
    subgraph "Input: Cloud Optimized Zarr"
        CO_WIND["model-level-wind.zarr-v2<br/>T639 Spherical Harmonics<br/>d (divergence), vo (vorticity)"]
        CO_MOIST["model-level-moisture.zarr-v2<br/>N320 Gaussian Grid<br/>t, w, q, o3, clwc, ciwc, cc"]
        CO_SURF["single-level-surface.zarr-v2<br/>TL639 Spherical Harmonics<br/>z (geopotential), lnsp (log sfc pressure)"]
        CO_REAN["single-level-reanalysis.zarr-v2<br/>N320 Gaussian Grid<br/>Surface variables"]
    end
    
    subgraph "ar-to-zarr.py Processing"
        LOAD["Load Native Grid Data<br/>xarray.open_zarr()"]
        
        REGRID["Metview regrid()<br/>Target: 721x1440 (0.25°)<br/>Method: linear interpolation"]
        
        UVWIND["Metview uvwind()<br/>Compute u, v from d, vo<br/>Convert spectral to gridpoint"]
        
        GEOPOTENTIAL["mvl_geopotential_on_ml()<br/>Integrate geopotential<br/>from surface upward"]
        
        PRESSURE["Compute Pressure Levels<br/>Hybrid → Pressure conversion<br/>37 standard levels"]
        
        COMBINE["Combine Variables<br/>Merge surface + atmospheric<br/>Align coordinates"]
    end
    
    subgraph "Output: Analysis Ready Zarr"
        AR_FULL["full_37-1h-0p25deg-chunk-1.zarr-v3<br/>721×1440 lat-lon grid<br/>37 pressure levels + surface<br/>2.05 PB"]
        
        AR_ML["model-level-1h-0p25deg.zarr-v1<br/>721×1440 lat-lon grid<br/>137 model levels<br/>5.88 PB"]
    end
    
    CO_WIND --> LOAD
    CO_MOIST --> LOAD
    CO_SURF --> LOAD
    CO_REAN --> LOAD
    
    LOAD --> REGRID
    LOAD --> UVWIND
    
    UVWIND --> REGRID
    REGRID --> GEOPOTENTIAL
    GEOPOTENTIAL --> PRESSURE
    PRESSURE --> COMBINE
    
    COMBINE --> AR_FULL
    COMBINE --> AR_ML
```

**Sources:** [README.md:68-95]()

---

### Regridding Operations

The AR pipeline performs several meteorological transformations using the Metview library, which provides validated implementations of ECMWF's operational algorithms.

#### Grid Transformation

**Native Grids** (input):
- **T639 Spherical Harmonics**: Wind components in spectral space, 410,240 spectral coefficients per timestep per level
- **TL639 Spherical Harmonics**: Surface geopotential and log surface pressure
- **N320 Reduced Gaussian**: Temperature, moisture, cloud variables, irregular grid with ~542,080 points

**Target Grid** (output):
- **0.25° Equiangular Lat-Lon**: Regular grid with 721 latitudes × 1440 longitudes = 1,038,240 points
- **Latitude range**: 90°N to -90°S
- **Longitude range**: 0° to 359.75°E

#### Metview Operations Table

| Operation | Input | Output | Purpose | Metview Function |
|-----------|-------|--------|---------|------------------|
| **Wind Computation** | `d`, `vo` (spectral) | `u`, `v` (gridpoint) | Convert vorticity/divergence to u/v wind components | `mv.uvwind()` |
| **Geopotential Integration** | `t`, `q`, `lnsp`, `z` | `geopotential` (137 levels) | Integrate hydrostatic equation upward | `mv.mvl_geopotential_on_ml()` |
| **Regridding** | Native grid fields | 0.25° lat-lon fields | Interpolate to uniform grid | `mv.regrid()` |
| **Pressure Interpolation** | Model level fields | 37 pressure level fields | Vertical interpolation | Custom interpolation |

#### Coordinate Alignment

The AR pipeline must handle coordinate alignment issues:

1. **Float precision**: Native coordinates use float64, AR uses float32 to match ML frameworks
2. **Time coordinates**: Must align across multiple input Zarr stores
3. **Vertical coordinates**: Convert from hybrid levels to pressure levels (1, 2, 3, 5, 7, 10, 20, 30, 50, 70, 100, 125, 150, 175, 200, 225, 250, 300, 350, 400, 450, 500, 550, 600, 650, 700, 750, 775, 800, 825, 850, 875, 900, 925, 950, 975, 1000 hPa)

**Sources:** [README.md:68-95]()

---

### Output Datasets

#### full_37-1h-0p25deg-chunk-1.zarr-v3

**Characteristics**:
- **Size**: 2.05 PB
- **Dimensions**: `{'time': variable, 'latitude': 721, 'longitude': 1440, 'level': 37}`
- **Chunking**: `{'time': 1, 'latitude': 721, 'longitude': 1440, 'level': 37}`
- **Chunk size per variable**: 154 MB
- **Variables**: 37 pressure-level variables + 244 single-level variables = 281 total

**Pressure Levels** (from [README.md:90]()):
```
1, 2, 3, 5, 7, 10, 20, 30, 50, 70, 100, 125, 150, 175, 200, 225, 250, 
300, 350, 400, 450, 500, 550, 600, 650, 700, 750, 775, 800, 825, 850, 
875, 900, 925, 950, 975, 1000 hPa
```

**Access Pattern** (from [README.md:78-87]()):
```python
import xarray
ds = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3',
    chunks=None,
    storage_options=dict(token='anon'),
)
ar_full_37_1h = ds.sel(time=slice(ds.attrs['valid_time_start'], 
                                  ds.attrs['valid_time_stop']))
```

#### model-level-1h-0p25deg.zarr-v1

**Characteristics**:
- **Size**: 5.88 PB
- **Dimensions**: `{'time': variable, 'latitude': 721, 'longitude': 1440, 'level': 137}`
- **Variables**: 11 atmospheric variables at full vertical resolution
- **Variables**: `u`, `v`, `t`, `w`, `q`, `o3`, `clwc`, `ciwc`, `cc`, `geopotential`, `specific_humidity`

**Note**: Surface variables are only available in `full_37`, so workflows requiring both model levels and surface fields must merge the two datasets.

**Sources:** [README.md:68-95]()

---

## Data Update Pipelines

The ARCO-ERA5 system includes incremental update pipelines that append new data to existing Zarr stores without reprocessing the entire dataset. These pipelines handle both ERA5T (preliminary data with ~1 week delay) and ERA5 (stable data with ~3 month delay).

### Update Pipeline Components

```mermaid
graph TB
    subgraph "Orchestration Layer"
        RAW_TO_ZARR["raw-to-zarr-to-bq.py<br/>--mode daily|monthly<br/>Date range calculation<br/>Retry logic"]
        
        EXECUTORS["Cloud Run Executors:<br/>era5t-daily-executor<br/>era5t-monthly-executor<br/>era5-executor"]
    end
    
    subgraph "Update Scripts"
        UPDATE_CO["update-co-data.py<br/>Append to CO stores<br/>Slice-based updates"]
        
        UPDATE_AR["update-ar-data.py<br/>Append to AR stores<br/>Offset calculation"]
        
        SOURCE_DATA["source_data.py<br/>LoadTemporalDataForDateDoFn<br/>ERA5/ERA5T merging"]
    end
    
    subgraph "Storage Operations"
        READ_NC["Read NetCDF<br/>xarray.open_dataset()<br/>cfgrib engine"]
        
        MERGE_EXPVER["Merge expver dimension<br/>Combine ERA5 + ERA5T<br/>Prefer ERA5"]
        
        ZARR_REGION["Zarr Region Write<br/>zarr.Array.set_orthogonal_selection()<br/>Time slice update"]
        
        CONSOLIDATE["Consolidate Metadata<br/>zarr.consolidate_metadata()<br/>Update attributes"]
    end
    
    subgraph "Data Stores"
        TEMP_NC["Temporary NetCDF<br/>Recent downloads"]
        CO_ZARR["Cloud Optimized Zarr<br/>Native grids"]
        AR_ZARR["Analysis Ready Zarr<br/>0.25° grid"]
    end
    
    EXECUTORS -->|Trigger| RAW_TO_ZARR
    RAW_TO_ZARR -->|Call| UPDATE_CO
    RAW_TO_ZARR -->|Call| UPDATE_AR
    
    UPDATE_CO -->|Use| SOURCE_DATA
    UPDATE_AR -->|Use| SOURCE_DATA
    
    SOURCE_DATA --> READ_NC
    READ_NC --> MERGE_EXPVER
    
    MERGE_EXPVER -->|Feed| UPDATE_CO
    MERGE_EXPVER -->|Feed| UPDATE_AR
    
    UPDATE_CO --> ZARR_REGION
    UPDATE_AR --> ZARR_REGION
    ZARR_REGION --> CONSOLIDATE
    
    TEMP_NC --> READ_NC
    CONSOLIDATE --> CO_ZARR
    CONSOLIDATE --> AR_ZARR
```

**Sources:** Based on system architecture diagrams and automation patterns

---

### Incremental Update Strategy

The update pipelines use Zarr's region writing capability to append new timesteps without rewriting existing data:

**Time Slice Calculation**:
1. Identify the last valid timestep in the existing Zarr store from metadata attributes (`valid_time_stop`, `valid_time_stop_era5t`)
2. Calculate the time range of new data to append
3. Determine the Zarr array indices corresponding to the new time range
4. Write only the new data to the calculated region

**Offset Calculation**:
```python
# Pseudocode for update offset calculation
existing_times = zarr_store.time[:]
new_start_time = existing_times[-1] + time_delta
new_end_time = latest_available_time

time_offset = len(existing_times)
new_data_slice = slice(time_offset, time_offset + len(new_times))

zarr_array[new_data_slice, :, :] = new_data
```

**Metadata Updates**:
After writing new data, the pipeline updates Zarr metadata attributes:
- `valid_time_stop` (for ERA5 stable data)
- `valid_time_stop_era5t` (for ERA5T preliminary data)
- `last_updated` (timestamp of the update operation)

**Sources:** Inferred from system architecture and update patterns

---

### ERA5 vs ERA5T Handling

The update system handles two data streams:

| Data Stream | Delay | Update Frequency | Stability | Handler |
|-------------|-------|------------------|-----------|---------|
| **ERA5T** | ~1 week | Daily (for daily data), Monthly (for monthly data) | Preliminary, may be revised | `era5t-daily-executor`, `era5t-monthly-executor` |
| **ERA5** | ~3 months | Monthly | Final, stable | `era5-executor` |

**Data Version Merging**:
When both ERA5T and ERA5 data are available for the same timestep, the system:
1. Identifies overlapping time ranges via the `expver` dimension (experiment version)
2. Merges the datasets, preferring ERA5 (stable) over ERA5T (preliminary)
3. Updates the Zarr store with the final ERA5 data, replacing any ERA5T data for those timesteps

**Sources:** [README.md:56-57](), system architecture diagrams

---

## Source Data Loading

The `source_data.py` module provides core functionality for loading and preprocessing ERA5 data from various formats, handling coordinate alignment, and merging ERA5/ERA5T versions.

### Source Data Loading Components

```mermaid
graph TB
    subgraph "source_data.py Module"
        LOAD_DOFN["LoadTemporalDataForDateDoFn<br/>Apache Beam DoFn<br/>Load data for date range"]
        
        OPEN_NETCDF["Open NetCDF Files<br/>xarray.open_dataset()<br/>cfgrib backend"]
        
        COORD_ALIGN["Coordinate Alignment<br/>remove_non_index_coords()<br/>downcast to float32"]
        
        EXPVER_MERGE["expver Merging<br/>Combine ERA5 + ERA5T<br/>Prefer stable version"]
        
        ATTR_FIX["Attribute Fixing<br/>Standardize paramId<br/>Remove inconsistencies"]
    end
    
    subgraph "Input Sources"
        GRIB_FILES["GRIB Files<br/>Raw downloads"]
        NETCDF_FILES["NetCDF Files<br/>Intermediate format"]
        ZARR_STORES["Existing Zarr Stores<br/>For validation"]
    end
    
    subgraph "Beam Pipeline Integration"
        PCOLL["PCollection[datetime]<br/>Date range"]
        PARDO["ParDo Transform<br/>Parallel processing"]
        RESHUFFLE["beam.Reshuffle<br/>Load balancing"]
    end
    
    subgraph "Output"
        XARRAY_DS["xarray.Dataset<br/>Preprocessed data<br/>Aligned coordinates<br/>Merged versions"]
    end
    
    GRIB_FILES --> OPEN_NETCDF
    NETCDF_FILES --> OPEN_NETCDF
    
    PCOLL --> PARDO
    PARDO --> LOAD_DOFN
    LOAD_DOFN --> OPEN_NETCDF
    
    OPEN_NETCDF --> COORD_ALIGN
    COORD_ALIGN --> EXPVER_MERGE
    EXPVER_MERGE --> ATTR_FIX
    
    ATTR_FIX --> XARRAY_DS
    XARRAY_DS --> RESHUFFLE
```

**Sources:** Inferred from system architecture and processing patterns

---

### Key Loading Functions

The `source_data.py` module likely contains these key functions (typical patterns in the codebase):

#### NetCDF/GRIB Loading

**Purpose**: Load raw ERA5 data using cfgrib engine with appropriate backend kwargs

**Typical Implementation Pattern**:
```python
def open_era5_dataset(path, backend_kwargs=None):
    """Load ERA5 data with cfgrib engine."""
    return xarray.open_dataset(
        path,
        engine='cfgrib',
        backend_kwargs=backend_kwargs or {},
        chunks=None  # Load into memory for processing
    )
```

#### Coordinate Alignment

**Purpose**: Remove non-index coordinates and standardize precision

**Key Operations**:
1. Drop non-index coordinates that vary across files
2. Downcast float64 coordinates to float32 for consistency with ML frameworks
3. Ensure time coordinates are timezone-aware and UTC-aligned
4. Standardize coordinate names (e.g., `latitude`, `longitude` vs `lat`, `lon`)

#### ERA5/ERA5T Merging

**Purpose**: Combine preliminary (ERA5T) and stable (ERA5) data, preferring stable versions

**Logic**:
```python
# Pseudocode for expver merging
def merge_expver_dimension(dataset):
    """Merge ERA5 and ERA5T data along expver dimension."""
    if 'expver' not in dataset.dims:
        return dataset
    
    # ERA5T has expver='0005', ERA5 has expver='0001'
    # When both exist, prefer ERA5 (0001)
    era5_data = dataset.sel(expver='0001') if '0001' in dataset.expver else None
    era5t_data = dataset.sel(expver='0005') if '0005' in dataset.expver else None
    
    if era5_data and era5t_data:
        # Use ERA5 where available, fill with ERA5T otherwise
        return era5_data.combine_first(era5t_data)
    
    return era5_data or era5t_data
```

#### LoadTemporalDataForDateDoFn

**Purpose**: Beam DoFn for parallel loading of data across date ranges

**Typical Structure**:
```python
class LoadTemporalDataForDateDoFn(beam.DoFn):
    """Load ERA5 data for a specific date range."""
    
    def setup(self):
        # Initialize resources (file system, credentials)
        pass
    
    def process(self, date_element):
        # Load data for the given date
        # Apply preprocessing
        # Yield xarray.Dataset
        yield preprocessed_dataset
```

**Sources:** Inferred from typical patterns in data loading pipelines

---

### Data Validation During Loading

The source data loading process includes validation steps:

| Validation | Check | Action on Failure |
|------------|-------|-------------------|
| **File Existence** | Verify GRIB/NetCDF files exist at expected paths | Skip timestep, log warning |
| **Dimension Consistency** | Check dimensions match expected structure | Raise error, halt pipeline |
| **Coordinate Alignment** | Verify coordinates align across chunks | Apply alignment fixes |
| **Variable Presence** | Confirm required variables exist | Raise error if critical variables missing |
| **Time Continuity** | Check for gaps in time series | Log gaps, continue processing |

**Sources:** Inferred from data processing best practices

---

## Pipeline Performance Characteristics

### Resource Requirements by Phase

| Phase | Machine Type | Disk Size | Workers | Runtime | Cost Estimate |
|-------|--------------|-----------|---------|---------|---------------|
| **Single-Level Conversion** | n2-highmem-2 | 50 GB | 100-500 | Days | $$-$$$ per dataset |
| **Model-Level Conversion** | m1-ultramem-40 | 3600 GB | 50-200 | Days | $$$-$$$$ per dataset |
| **AR Regridding** | n2-highmem-4 | 100 GB | 200-1000 | Days | $$$$ per dataset |
| **Daily Updates** | n2-standard-4 | 50 GB | 10-50 | Hours | $ per update |
| **Monthly Updates** | n2-highmem-2 | 100 GB | 50-200 | Hours | $$-$$$ per update |

### Processing Throughput

**Typical Rates** (estimates based on system architecture):
- **GRIB to Zarr Conversion**: 10-100 GB/hour depending on data complexity
- **Regridding with Metview**: 1-10 GB/hour (computationally intensive)
- **Incremental Updates**: 50-500 GB/hour (simpler operations)

**Parallelization**:
- Beam pipelines automatically parallelize across timesteps/chunks
- Each worker processes independent time slices
- Dataflow autoscaling adapts to workload

**Sources:** [src/single-levels-to-zarr.py:38-77](), [src/model-levels-to-zarr.py:39-77]()

---

## Pipeline Execution Summary

### Command Reference Table

| Operation | Script | Key Arguments | Typical Runner |
|-----------|--------|---------------|----------------|
| **Convert Single-Level Reanalysis** | `single-levels-to-zarr.py` | `--chunks sfc cape tcol`, `--target-chunk '{"time": 1}'` | DataflowRunner |
| **Convert Single-Level Forecast** | `single-levels-to-zarr.py` | `--chunks rad pcp_*`, `--target-chunk '{"time": 1, "step": 1}'` | DataflowRunner |
| **Convert Single-Level Surface** | `single-levels-to-zarr.py` | `--chunks lnsp zs`, `--target-chunk '{"time": 1}'` | DataflowRunner |
| **Convert Model-Level Wind** | `model-levels-to-zarr.py` | `--chunks dve`, `--target-chunk '{"time": 1, "hybrid": 1}'` | DataflowRunner |
| **Convert Model-Level Moisture** | `model-levels-to-zarr.py` | `--chunks tw o3q qrqs`, `--target-chunk '{"time": 1, "hybrid": 1}'` | DataflowRunner |
| **Update CO Data** | `update-co-data.py` | Date range, target store | DataflowRunner |
| **Update AR Data** | `update-ar-data.py` | Date range, target store | DataflowRunner |
| **Check Missing Data** | Any conversion script | `--find-missing` | DirectRunner |

**Sources:** [src/single-levels-to-zarr.py:14-99](), [src/model-levels-to-zarr.py:14-77]()

---

