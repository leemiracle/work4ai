<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/arco-era5 · page 1 ARCO-ERA5 Overview · fetched 2026-11-24 -->

# ARCO-ERA5 Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a high-level introduction to the ARCO-ERA5 system, including its purpose, architecture, data products, and target users. For detailed information about specific subsystems, see: [System Goals and Design Philosophy](#1.1), [Project Roadmap](#1.2), [Data Organization](#3), or [System Architecture](#4).

## Purpose and Scope

ARCO-ERA5 (Analysis-Ready, Cloud-Optimized ERA5) is a curated copy of the ERA5 climate reanalysis dataset, hosted in Google Cloud Storage as part of the [Google Cloud Public Datasets](https://cloud.google.com/storage/docs/public-datasets/era5) program. The system transforms ECMWF's ERA5 GRIB files into cloud-optimized Zarr format and provides both native-grid preservation (Cloud Optimized) and ML-ready uniform grids (Analysis Ready).

**Sources:** [README.md:1-46]()

## What is ERA5?

ERA5 is ECMWF's fifth-generation atmospheric reanalysis, providing hourly global coverage at approximately 30km resolution (~0.28° × 0.28°) from 1979 to present. A reanalysis is "the most complete picture currently possible of past weather and climate," created by assimilating diverse observational data through numerical weather prediction models. The complete ERA5 dataset comprises approximately 5 petabytes of atmospheric, land, and ocean variables.

ARCO-ERA5 currently provides meteorologically valuable land and atmospheric variables, totaling approximately **~9.7 PB** of processed data across Cloud Optimized (~1.8 PB) and Analysis Ready (~7.9 PB) versions.

**Sources:** [README.md:14-24](), [README.md:47-58]()

## System Architecture

```mermaid
graph TB
    subgraph "Data Source"
        CDS["Copernicus Climate Data Store<br/>ERA5 GRIB Files"]
    end
    
    subgraph "Raw Data Layer"
        RAW["gs://gcp-public-data-arco-era5/raw/<br/>GRIB & NetCDF Files"]
    end
    
    subgraph "Cloud Optimized Layer"
        CO["gs://gcp-public-data-arco-era5/co/<br/>Native Grid Zarr Stores<br/>~1.8 PB Total"]
        
        CO_ML_WIND["model-level-wind.zarr-v2<br/>T639 Spherical Harmonics<br/>664 TB"]
        CO_ML_MOIST["model-level-moisture.zarr-v2<br/>N320 Gaussian Grid<br/>1.54 PB"]
        CO_SL_SURF["single-level-surface.zarr-v2<br/>TL639 Spherical Harmonics<br/>2.42 TB"]
        CO_SL_REAN["single-level-reanalysis.zarr-v2<br/>N320 Gaussian Grid<br/>60.9 TB"]
        CO_SL_FCST["single-level-forecast.zarr-v2<br/>N320 Gaussian Grid<br/>53.2 TB"]
        
        CO --> CO_ML_WIND
        CO --> CO_ML_MOIST
        CO --> CO_SL_SURF
        CO --> CO_SL_REAN
        CO --> CO_SL_FCST
    end
    
    subgraph "Analysis Ready Layer"
        AR["gs://gcp-public-data-arco-era5/ar/<br/>Uniform 0.25° Lat-Lon Zarr<br/>~7.9 PB Total"]
        
        AR_FULL["full_37-1h-0p25deg-chunk-1.zarr-v3<br/>37 Pressure Levels + Surface<br/>2.05 PB"]
        AR_ML["model-level-1h-0p25deg.zarr-v1<br/>137 Hybrid Levels<br/>5.88 PB"]
        
        AR --> AR_FULL
        AR --> AR_ML
    end
    
    subgraph "Access Layer"
        XARRAY["xarray.open_zarr()<br/>Python Interface"]
        USERS["End Users<br/>ML Researchers, Climate Scientists"]
    end
    
    CDS --> RAW
    RAW --> CO
    CO --> AR
    AR --> XARRAY
    CO --> XARRAY
    XARRAY --> USERS
```

**System Components:**

The ARCO-ERA5 system consists of three storage layers within the `gcp-public-data-arco-era5` bucket (US-central1 region):

| Path | Type | Description | Total Size |
|------|------|-------------|------------|
| `$BUCKET/raw/` | Raw Data | GRIB and NetCDF files from Copernicus | Variable |
| `$BUCKET/co/` | Cloud Optimized | Native-grid Zarr stores (5 datasets) | ~1.8 PB |
| `$BUCKET/ar/` | Analysis Ready | Uniform 0.25° Zarr stores (2 datasets) | ~7.9 PB |

**Sources:** [README.md:47-58](), [README.md:68-674]()

## Data Transformation Pipeline

```mermaid
graph LR
    subgraph "Phase 0-1: Acquisition"
        WDL["weather-dl<br/>CDS Download"]
        WSP["weather-sp<br/>GRIB Splitting"]
    end
    
    subgraph "Phase 1: Cloud Optimization"
        SL_SCRIPT["single-levels-to-zarr.py<br/>Pangeo-Forge Recipe"]
        ML_SCRIPT["model-levels-to-zarr.py<br/>Pangeo-Forge Recipe"]
    end
    
    subgraph "Phase 2: Analysis Ready"
        AR_SCRIPT["ar-to-zarr.py<br/>Regridding Pipeline"]
    end
    
    subgraph "Phase 3-4: Automation"
        RAW_ORCH["raw-to-zarr-to-bq.py<br/>Orchestrator"]
        UPDATE_CO["update-co-data.py<br/>Incremental Updates"]
        UPDATE_AR["update-ar-data.py<br/>Incremental Updates"]
        SANITY["era5-sanity.py<br/>Validation Pipeline"]
    end
    
    subgraph "Core Modules"
        SOURCE["arco_era5.source_data<br/>NetCDF Loading"]
        PANGEO["arco_era5.pangeo<br/>Zarr Conversion"]
        UPDATE_CO_MOD["arco_era5.update_co<br/>CO Updates"]
        UPDATE_AR_MOD["arco_era5.update_ar<br/>AR Updates"]
        SANITY_MOD["arco_era5.sanity<br/>Comparison Logic"]
    end
    
    WDL --> WSP
    WSP --> SL_SCRIPT
    WSP --> ML_SCRIPT
    
    SL_SCRIPT --> AR_SCRIPT
    ML_SCRIPT --> AR_SCRIPT
    
    RAW_ORCH --> WDL
    RAW_ORCH --> UPDATE_CO
    UPDATE_CO --> UPDATE_AR
    SANITY --> CO_DATA["CO Zarr Stores"]
    
    SL_SCRIPT -.uses.-> PANGEO
    ML_SCRIPT -.uses.-> PANGEO
    SL_SCRIPT -.uses.-> SOURCE
    ML_SCRIPT -.uses.-> SOURCE
    
    UPDATE_CO -.uses.-> UPDATE_CO_MOD
    UPDATE_AR -.uses.-> UPDATE_AR_MOD
    SANITY -.uses.-> SANITY_MOD
```

**Processing Scripts:**

| Script | Purpose | Key Modules |
|--------|---------|-------------|
| `single-levels-to-zarr.py` | Convert single-level GRIB to CO Zarr | `arco_era5.pangeo`, `arco_era5.source_data` |
| `model-levels-to-zarr.py` | Convert model-level GRIB to CO Zarr | `arco_era5.pangeo`, `arco_era5.source_data` |
| `ar-to-zarr.py` | Regrid CO data to AR format | `arco_era5.update_ar` |
| `update-co-data.py` | Incrementally update CO stores | `arco_era5.update_co` |
| `update-ar-data.py` | Incrementally update AR stores | `arco_era5.update_ar` |
| `era5-sanity.py` | Validate ERA5 vs ERA5T consistency | `arco_era5.sanity` |
| `raw-to-zarr-to-bq.py` | Orchestrate end-to-end pipeline | Multiple |

**Sources:** [README.md:695-806](), high-level diagrams

## Cloud Optimized vs Analysis Ready

The system provides two distinct data product families serving different use cases:

### Cloud Optimized (CO) Datasets

**Purpose:** Preserve ERA5's native grid representations with maximum fidelity, supporting advanced users who need full interpolation control.

| Dataset | Grid Type | Variables | Size | Chunking |
|---------|-----------|-----------|------|----------|
| `model-level-wind.zarr-v2` | T639 Spherical Harmonics | vo, d, t, w | 664 TB | `time:1, hybrid:1, values:410240` |
| `model-level-moisture.zarr-v2` | N320 Reduced Gaussian | q, o3, clwc, ciwc, cc, crwc, cswc | 1.54 PB | `time:1, hybrid:1, values:542080` |
| `single-level-surface.zarr-v2` | TL639 Spherical Harmonics | lnsp, zs | 2.42 TB | `time:1, values:410240` |
| `single-level-reanalysis.zarr-v2` | N320 Reduced Gaussian | ~25 surface variables | 60.9 TB | `time:1, values:542080` |
| `single-level-forecast.zarr-v2` | N320 Reduced Gaussian | Precipitation, radiation | 53.2 TB | `time:1, step:1, values:542080` |

**Access Pattern:**
```python
import xarray
ds = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/co/model-level-wind.zarr-v2',
    chunks=None,
    storage_options=dict(token='anon'),
)
```

**Sources:** [README.md:436-673]()

### Analysis Ready (AR) Datasets

**Purpose:** Provide ML-ready data on uniform 0.25° equiangular grids, optimized for training weather prediction models and conducting standardized analyses.

| Dataset | Grid | Variables | Size | Chunking |
|---------|------|-----------|------|----------|
| `full_37-1h-0p25deg-chunk-1.zarr-v3` | 721×1440 lat-lon, 37 pressure levels | All surface + pressure-level fields | 2.05 PB | `time:1, latitude:721, longitude:1440, level:37` |
| `model-level-1h-0p25deg.zarr-v1` | 721×1440 lat-lon, 137 hybrid levels | Model-level atmospheric fields | 5.88 PB | `time:1, hybrid:18, latitude:721, longitude:1440` |

**Access Pattern:**
```python
import xarray
ds = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3',
    chunks=None,
    storage_options=dict(token='anon'),
)
ar_data = ds.sel(time=slice(ds.attrs['valid_time_start'], ds.attrs['valid_time_stop']))
```

**Sources:** [README.md:68-435]()

## Data Update Cadence

ARCO-ERA5 maintains two update streams:

| Version | Delay | Update Frequency | Description |
|---------|-------|------------------|-------------|
| ERA5T (preliminary) | ~1 week | Daily/Monthly | Near-real-time preliminary data |
| ERA5 (stable) | ~3 months | Monthly | Finalized, quality-controlled data |

The system uses sentinel metadata attributes in each Zarr store:
- `valid_time_start`: Beginning of data coverage (inclusive, UTC)
- `valid_time_stop` / `valid_time_stop_era5t`: End of data coverage (inclusive, UTC)
- `last_updated`: Most recent update timestamp

**Automation Components:**
- **Cloud Scheduler:** Triggers update jobs on daily/monthly cadence
- **Cloud Run Jobs:** Six orchestrator jobs (`era5t-daily-executor`, `era5t-monthly-executor`, `era5-executor`, `era5-sanity`, `arco-era5-zarr-ingestion`, `model-level-zarr-executor`)
- **Sanity Pipeline:** Monthly validation comparing ERA5T against stable ERA5, replacing preliminary data when differences detected

**Sources:** [README.md:56-57](), [README.md:750-801]()

## Technology Stack

```mermaid
graph TB
    subgraph "User Interface"
        PYTHON["Python 3.8-3.10"]
        JUPYTER["Jupyter Notebooks"]
    end
    
    subgraph "Scientific Libraries"
        XARRAY["xarray<br/>Labeled Arrays"]
        METVIEW["metview-python<br/>Regridding, Wind Computation"]
    end
    
    subgraph "Processing Framework"
        BEAM["Apache Beam<br/>Pipeline Definition"]
        DATAFLOW["Google Cloud Dataflow<br/>Execution Runtime"]
        PANGEO_FORGE["pangeo-forge-recipes<br/>Zarr Conversion Patterns"]
        XARRAY_BEAM["xarray-beam<br/>Distributed xarray"]
    end
    
    subgraph "Data Formats"
        CFGRIB["cfgrib<br/>GRIB → xarray"]
        ZARR["zarr<br/>Chunked Storage"]
        ECCODES["ecCodes<br/>GRIB Decoder"]
    end
    
    subgraph "Storage"
        FSSPEC["fsspec + gcsfs<br/>Filesystem Abstraction"]
        GCS["Google Cloud Storage<br/>gs://gcp-public-data-arco-era5"]
    end
    
    subgraph "Infrastructure"
        CLOUD_RUN["Cloud Run Jobs<br/>Orchestration"]
        SECRET_MGR["Secret Manager<br/>CDS API Keys"]
        SCHEDULER["Cloud Scheduler<br/>Automated Triggers"]
    end
    
    PYTHON --> XARRAY
    JUPYTER --> PYTHON
    XARRAY --> BEAM
    METVIEW --> BEAM
    
    BEAM --> PANGEO_FORGE
    BEAM --> XARRAY_BEAM
    BEAM --> DATAFLOW
    
    XARRAY --> CFGRIB
    XARRAY --> ZARR
    CFGRIB --> ECCODES
    
    ZARR --> FSSPEC
    FSSPEC --> GCS
    
    DATAFLOW --> CLOUD_RUN
    CLOUD_RUN --> SECRET_MGR
    SCHEDULER --> CLOUD_RUN
```

**Key Dependencies:**

| Component | Purpose | Version Notes |
|-----------|---------|---------------|
| `apache-beam[gcp]` | Distributed processing framework | With Dataflow runner support |
| `xarray` | Multi-dimensional labeled arrays | NetCDF conventions |
| `zarr` | Chunked array storage format | Supports multiple compressors |
| `cfgrib` | GRIB to xarray conversion | Wraps ecCodes |
| `pangeo-forge-recipes` | Zarr conversion patterns | Recipe framework |
| `xarray-beam` | Distributed xarray operations | Beam integration |
| `metview` | Meteorological operations | Regridding, wind derivation |
| `fsspec`, `gcsfs` | Cloud storage abstraction | GCS access |

**Sources:** [README.md:695-749](), [setup.py]() (inferred), high-level Diagram 4

## Target Users and Use Cases

### ML Researchers

**Typical Use Case:** Training weather prediction models (GraphCast, NeuralGCM, Pangu-Weather)

**Recommended Dataset:** Analysis Ready (`full_37` or `model-level`)

**Rationale:** Uniform 0.25° grids simplify model architectures and eliminate need for custom interpolation during training.

### Climate Scientists

**Typical Use Case:** Climate analysis, benchmarking (WeatherBench2), regional studies

**Recommended Dataset:** Analysis Ready (`full_37`)

**Rationale:** Standardized coordinate systems enable consistent analysis workflows and cross-comparison with other datasets.

### Advanced Meteorologists

**Typical Use Case:** Custom interpolation methods, native grid analysis, research requiring maximum fidelity

**Recommended Dataset:** Cloud Optimized (native grids)

**Rationale:** Preserves original spherical harmonic and Gaussian grid representations, avoiding interpolation artifacts.

**Sources:** [README.md:871-876](), high-level Diagram 5

## Variable Coverage

ARCO-ERA5 currently includes **256 total ERA5 variables**:

| Category | Count | Levels | Examples |
|----------|-------|--------|----------|
| Single-level (surface) | 244 | N/A | `2m_temperature`, `total_precipitation`, `mean_sea_level_pressure` |
| Multi-level (pressure) | 11 | 37 standard levels | `temperature`, `u_component_of_wind`, `v_component_of_wind`, `geopotential` |
| Multi-level (model) | 11 | 137 hybrid levels | Same as pressure-level, plus `vorticity`, `divergence` |

**Intentional Omissions:** Variables derivable from other variables (e.g., U/V wind components from vorticity/divergence, geopotential height from temperature) are not stored directly in CO datasets to avoid duplication. These are computed during AR production. For detailed variable lists, see [Variable Catalog](#3.3).

**Roadmap:** Wave variables are planned for future inclusion.

**Sources:** [README.md:97-433](), [README.md:807-836]()

## Getting Started

For hands-on exploration, see the Jupyter notebook walkthroughs:

| Notebook | Focus | Link |
|----------|-------|------|
| `0-Surface-Reanalysis-Walkthrough.ipynb` | Single-level data access and visualization | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)]() |
| `1-Model-Levels-Walkthrough.ipynb` | Model-level data and native grids | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)]() |

For detailed access instructions, see [Accessing Data with xarray](#2.1). For information on reproducing the pipeline, see [How to Reproduce](#5) and [Development Guide](#7).

**Sources:** [README.md:59-67]()

---

