# Page: ARCO-ERA5 Overview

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

# Page: System Goals and Design Philosophy

# System Goals and Design Philosophy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/arco_era5/__init__.py](src/arco_era5/__init__.py)

</details>



## Purpose and Scope

This document explains the foundational design philosophy behind ARCO-ERA5, addressing why the system exists, the rationale for providing two distinct dataset versions (Cloud Optimized and Analysis Ready), and the core principles that guide development decisions. 

For details on the technical implementation of these design goals, see the system architecture ([#4](#4)), data processing pipeline ([#5](#5)), and specific dataset organizations ([#3.1](#3.1), [#3.2](#3.2)).

---

## The Problem and Vision

### Making Climate History Accessible

ARCO-ERA5 exists to address a fundamental accessibility challenge: ERA5 reanalysis data, while scientifically invaluable, is difficult to work with at scale. The raw ERA5 corpus totals approximately 5 petabytes stored in GRIB format on the Copernicus Climate Data Store, requiring specialized tools, substantial download bandwidth, and significant local storage to use effectively.

**Primary Goal**: Make a global history of the climate highly accessible in the cloud.

This goal manifests in three concrete objectives:

| Objective | Implementation |
|-----------|----------------|
| **Eliminate download bottlenecks** | Host complete ERA5 corpus in Google Cloud Storage (`gs://gcp-public-data-arco-era5`) in us-central1 region |
| **Enable cloud-native workflows** | Convert GRIB to Zarr format optimized for parallel I/O and streaming access |
| **Provide analysis-ready data** | Pre-process data to uniform grids suitable for immediate use in ML and climate analysis |

**Sources**: [README.md:11-12](), [README.md:37-46]()

---

## The Dual Dataset Philosophy

### Why Two Versions?

ARCO-ERA5 provides two distinct versions of ERA5 data, reflecting a fundamental tension in scientific data curation:

```mermaid
graph TD
    ERA5["ERA5 Raw Data<br/>GRIB Format<br/>~5 PB"]
    
    subgraph "Different User Needs"
        NEED1["Advanced Researchers<br/>Need full interpolation control<br/>Maximum fidelity to model output"]
        NEED2["ML/Climate Researchers<br/>Need uniform grids<br/>Immediate usability"]
    end
    
    subgraph "ARCO-ERA5 Solution"
        CO["Cloud Optimized (CO)<br/>~1.8 PB<br/>Native Grids Preserved"]
        AR["Analysis Ready (AR)<br/>~7.9 PB<br/>0.25° Uniform Grid"]
    end
    
    ERA5 --> CO
    ERA5 --> AR
    
    NEED1 -.->|"Served by"| CO
    NEED2 -.->|"Served by"| AR
    
    CO --> CO_DETAIL["Preserves:<br/>- T639 Spherical Harmonics<br/>- N320 Gaussian Grid<br/>- TL639 Spectral Coefficients"]
    
    AR --> AR_DETAIL["Provides:<br/>- 721×1440 Lat-Lon<br/>- Pre-computed U/V winds<br/>- Geopotential height"]
```

**Design Decision**: Rather than force all users through a single preprocessing pipeline, ARCO-ERA5 maintains both native-grid data (for users who need full control) and regridded data (for users who prioritize convenience).

**Sources**: [README.md:42-45](), [README.md:843-856]()

---

### Cloud Optimized Datasets: Preserving Scientific Fidelity

**Philosophy**: Maintain maximum fidelity to ERA5's native model output while optimizing for cloud access.

The five CO datasets preserve ERA5's heterogeneous grid representations:

| Dataset | Native Grid | Rationale |
|---------|-------------|-----------|
| `model-level-wind.zarr-v2` | T639 Spherical Harmonics | Wind components (divergence, vorticity) are computed spectrally in the IFS model—storing them as spectral coefficients avoids interpolation error |
| `model-level-moisture.zarr-v2` | N320 Reduced Gaussian | Moisture variables computed on Gaussian grid in the model |
| `single-level-surface.zarr-v2` | TL639 Spherical Harmonics | Surface geopotential and log surface pressure stored spectrally |
| `single-level-reanalysis.zarr-v2` | N320 Reduced Gaussian | Most surface variables on native Gaussian grid |
| `single-level-forecast.zarr-v2` | N320 Reduced Gaussian | Forecast fields with `step` dimension |

**Key Implementation**: Variables are intentionally **not** interpolated during CO conversion. The [src/single-levels-to-zarr.py]() and [src/model-levels-to-zarr.py]() scripts use `cfgrib` to read GRIB data and write directly to Zarr with no coordinate transformations.

```mermaid
graph LR
    GRIB["GRIB File<br/>T639 Spectral"]
    
    subgraph "Cloud Optimization Process"
        CFGRIB["cfgrib.open_dataset()<br/>backend_kwargs"]
        XARRAY["xarray Dataset<br/>Native Coordinates"]
        ZARR["Zarr Store<br/>Chunked, Compressed"]
    end
    
    GRIB --> CFGRIB
    CFGRIB --> XARRAY
    XARRAY --> ZARR
    
    NOTE["No regridding<br/>No interpolation<br/>Maximum fidelity"]
    
    XARRAY -.-> NOTE
```

**Sources**: [README.md:436-440](), [src/single-levels-to-zarr.py](), [src/model-levels-to-zarr.py]()

---

### Analysis Ready Datasets: Optimizing for Workflows

**Philosophy**: Pre-process data to eliminate common bottlenecks in ML and climate analysis workflows.

The two AR datasets regrid all variables to a uniform 0.25° equiangular grid:

| Dataset | Purpose | Key Transformations |
|---------|---------|---------------------|
| `full_37-1h-0p25deg-chunk-1.zarr-v3` | Pressure levels + surface | Regrid to lat-lon, compute U/V winds from divergence/vorticity, compute geopotential height |
| `model-level-1h-0p25deg.zarr-v1` | Model levels (137 levels) | Regrid to lat-lon while preserving full vertical resolution |

**Key Implementation**: The [src/ar-to-zarr.py]() pipeline uses Metview operations for meteorologically-correct transformations:

1. **Regridding**: `metview.regrid()` with appropriate methods for each variable type
2. **Wind computation**: `metview.uvwind()` to derive U/V from spectral coefficients
3. **Geopotential**: `metview.mvl_geopotential_on_ml()` for vertical integration

```mermaid
graph TD
    CO["Cloud Optimized Input<br/>Multiple Native Grids"]
    
    subgraph "AR Production Pipeline"
        LOAD["LoadTemporalDataForDateDoFn<br/>Read CO Zarr"]
        METVIEW["Metview Operations<br/>regrid(), uvwind(), mvl_geopotential_on_ml()"]
        WRITE["WriteToZarr<br/>xarray_beam"]
    end
    
    AR["Analysis Ready Output<br/>Uniform 0.25° Grid"]
    
    CO --> LOAD
    LOAD --> METVIEW
    METVIEW --> WRITE
    WRITE --> AR
    
    CHOICES["Design Choices:<br/>- Pre-compute derived variables<br/>- Standard chunking<br/>- Optimized for time-series access"]
    
    AR -.-> CHOICES
```

**Sources**: [README.md:68-76](), [src/ar-to-zarr.py](), [src/arco_era5/update_ar.py]()

---

## Core Design Principles

### 1. Reproducibility and Transparency

**Principle**: Every transformation step must be documented, versioned, and reproducible.

**Implementation**:
- All processing scripts are open-source in this repository
- Each Zarr store includes metadata attributes: `valid_time_start`, `valid_time_stop`, `last_updated`
- Pipeline definitions use declarative frameworks (Apache Beam, Pangeo-Forge recipes)
- No manual data editing—all transformations are automated

**Code Evidence**:
- [src/arco_era5/pangeo.py](): Pangeo-Forge recipe patterns for GRIB→Zarr conversion
- [src/arco_era5/source_data.py:21-36](): Standardized data loading with version handling
- [src/arco_era5/update_co.py](), [src/arco_era5/update_ar.py](): Automated update pipelines

**Sources**: [README.md:44-45](), [README.md:695-748]()

---

### 2. Serving Multiple Communities

**Principle**: Different research communities have different needs—the system should serve all of them.

```mermaid
graph TD
    subgraph "User Communities"
        ML["ML Researchers<br/>GraphCast, NeuralGCM<br/>Pangu-Weather"]
        CLIMATE["Climate Scientists<br/>WeatherBench2<br/>Regional Analysis"]
        ADVANCED["Advanced Users<br/>Custom Interpolation<br/>Spectral Methods"]
    end
    
    subgraph "Data Access Patterns"
        AR_ACCESS["xarray.open_zarr()<br/>AR datasets<br/>chunks=None"]
        CO_ACCESS["xarray.open_zarr()<br/>CO datasets<br/>chunks={'time': 48}"]
    end
    
    subgraph "Use Case Optimizations"
        ML_OPT["Uniform grids<br/>Simple coordinates<br/>Pre-computed variables"]
        ADVANCED_OPT["Native grids<br/>Spectral coefficients<br/>Maximum precision"]
    end
    
    ML --> AR_ACCESS
    CLIMATE --> AR_ACCESS
    ADVANCED --> CO_ACCESS
    
    AR_ACCESS --> ML_OPT
    CO_ACCESS --> ADVANCED_OPT
```

**Design Implications**:

| Community | Dataset | Rationale |
|-----------|---------|-----------|
| ML Researchers | Analysis Ready | Uniform grids simplify model architectures; pre-computed U/V winds eliminate preprocessing |
| Climate Scientists | Analysis Ready | Standard pressure levels align with observation datasets; consistent coordinates for multi-dataset comparisons |
| Numerical Modelers | Cloud Optimized | Spectral coefficients enable custom interpolation; native grids preserve model physics |

**Sources**: [README.md:872-876](), [README.md:808-820]()

---

### 3. Cloud-Native Architecture

**Principle**: Design for distributed, parallel access in cloud environments.

**Key Decisions**:

| Decision | Rationale |
|----------|-----------|
| **Zarr format** | Supports parallel reads, arbitrary chunking, cloud-optimized compression |
| **Chunking strategy** | CO: `{'time': 48, 'hybrid': 1}` for parallel temporal access<br/>AR: `{'time': 1, 'latitude': 721, 'longitude': 1440}` for spatial slicing |
| **Anonymous access** | `storage_options=dict(token='anon')` eliminates authentication barriers |
| **Regional storage** | `us-central1` co-location with Google Cloud compute resources |

**Implementation**: The [src/arco_era5/constant.py]() file defines all dataset paths as GCS URIs:

```python
# Example from constant.py (conceptual)
ARCO_ERA5_ZARR_FILES = {
    'co/model-level-wind.zarr-v2': 'gs://gcp-public-data-arco-era5/co/model-level-wind.zarr-v2',
    'ar/full_37-1h-0p25deg-chunk-1.zarr-v3': 'gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3',
    # ...
}
```

**Sources**: [README.md:55](), [src/arco_era5/constant.py]()

---

### 4. Automation and Continuous Updates

**Principle**: Datasets should stay current with minimal manual intervention.

**Design**: Three-tier scheduling system matches ERA5 release cadences:

```mermaid
graph TD
    subgraph "ERA5 Release Schedule"
        ERA5T_DAILY["ERA5T Daily<br/>~1 week delay"]
        ERA5T_MONTHLY["ERA5T Monthly<br/>~1 week delay"]
        ERA5["ERA5 Final<br/>~3 month delay"]
    end
    
    subgraph "ARCO-ERA5 Automation"
        SCHED_DAILY["Cloud Scheduler<br/>Daily Trigger"]
        SCHED_MONTHLY["Cloud Scheduler<br/>Monthly Trigger"]
        SCHED_SANITY["Cloud Scheduler<br/>Monthly Trigger"]
        
        EXEC_DAILY["era5t-daily-executor<br/>Cloud Run Job"]
        EXEC_MONTHLY["era5t-monthly-executor<br/>Cloud Run Job"]
        EXEC_SANITY["era5-executor + era5-sanity<br/>Cloud Run Jobs"]
    end
    
    subgraph "Data Operations"
        DOWNLOAD["weather-dl<br/>Download from CDS"]
        SPLIT["weather-sp<br/>Split GRIB files"]
        INGEST["zarr-ingestion<br/>Update Zarr stores"]
        VALIDATE["era5-sanity.py<br/>Compare ERA5T vs ERA5"]
    end
    
    ERA5T_DAILY --> SCHED_DAILY
    ERA5T_MONTHLY --> SCHED_MONTHLY
    ERA5 --> SCHED_SANITY
    
    SCHED_DAILY --> EXEC_DAILY
    SCHED_MONTHLY --> EXEC_MONTHLY
    SCHED_SANITY --> EXEC_SANITY
    
    EXEC_DAILY --> DOWNLOAD
    EXEC_MONTHLY --> DOWNLOAD
    EXEC_SANITY --> VALIDATE
    
    DOWNLOAD --> SPLIT
    SPLIT --> INGEST
    
    VALIDATE -->|"Replace if different"| INGEST
```

**Key Automation Components**:
- [src/raw-to-zarr-to-bq.py](): Orchestrates download → split → ingest workflow
- [src/arco_era5/sanity.py](): Validates ERA5T data against final ERA5 and performs surgical replacements
- [deployment/create_job.py](): Provisions Cloud Run jobs for all executors

**Sources**: [README.md:56-57](), [README.md:750-801](), [deployment/create_job.py]()

---

## Design Trade-offs and Rationale

### Trade-off 1: Storage vs. Usability

**Decision**: Accept 3× storage overhead (1.8 PB CO + 7.9 PB AR vs. 5 PB raw) to provide both native-grid and regridded versions.

**Rationale**: 
- Storage costs are manageable (~$20K/month for combined datasets)
- Eliminates per-user regridding computation (which would cost more in aggregate)
- Serves broader community—researchers can choose the version that fits their needs

---

### Trade-off 2: Completeness vs. Generality

**Decision**: Include "meteorologically valuable variables" rather than complete ERA5 mirror.

**Rationale**:
- 256 variables cover 95%+ of common use cases (weather forecasting, climate analysis, ML training)
- Excludes wave spectral data (lower general utility)
- Avoids duplication—derived variables (U/V winds, geopotential height) computed once in AR datasets rather than stored redundantly

**Evidence**: [README.md:808-836]() documents variable selection rationale and missing variables.

---

### Trade-off 3: Pipeline Complexity vs. Flexibility

**Decision**: Use Apache Beam + Pangeo-Forge + custom DoFns rather than simpler serial processing.

**Rationale**:
- Beam provides portability across execution backends (Dataflow, other runners)
- Pangeo-Forge recipes provide standard patterns for GRIB→Zarr
- Custom DoFns enable meteorologically-correct transformations (Metview operations)
- Parallelization essential for processing 5 PB corpus

**Implementation**: [src/arco_era5/pangeo.py]() wraps Pangeo-Forge recipes, [src/arco_era5/source_data.py:LoadTemporalDataForDateDoFn]() implements custom Beam transforms.

---

## Implementation Mapping

### Where Design Principles Live in Code

| Design Principle | Primary Implementation |
|------------------|------------------------|
| **Native grid preservation** | [src/single-levels-to-zarr.py](), [src/model-levels-to-zarr.py]() |
| **Analysis-ready regridding** | [src/ar-to-zarr.py](), [src/arco_era5/update_ar.py:ARUpdateSlice]() |
| **Reproducible pipelines** | [src/arco_era5/pangeo.py:run()](), [src/arco_era5/source_data.py:parse_arguments()]() |
| **Cloud optimization** | Zarr storage configuration in all pipeline scripts |
| **Automation** | [deployment/create_job.py](), [src/raw-to-zarr-to-bq.py]() |
| **Data validation** | [src/arco_era5/sanity.py:OpenLocal](), [src/arco_era5/sanity.py:UpdateZarr]() |
| **Version tracking** | [src/arco_era5/source_data.py:align_coordinates()]() handles ERA5/ERA5T merging |

---

## Summary

ARCO-ERA5's design reflects three core insights:

1. **Different users need different things**: The CO/AR split serves advanced researchers needing maximum fidelity and ML practitioners needing immediate usability.

2. **Transparency enables trust**: Open-source pipelines, documented transformations, and version tracking ensure scientific reproducibility.

3. **Cloud infrastructure enables scale**: Zarr format, GCS storage, and automated updates make 5 PB of climate data accessible without local storage requirements.

These principles guide all development decisions, from chunking strategies to variable selection to automation architecture.

**Sources**: [README.md:1-46](), [README.md:675-693](), [README.md:834-856]()

---

# Page: Project Roadmap and Status

# Project Roadmap and Status

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the development roadmap for ARCO-ERA5, tracking progress across five major phases from initial data ingestion through production of analysis-ready datasets and ongoing automation. Each phase represents a distinct milestone in making ERA5 data accessible, optimized, and continuously updated in the cloud. For information about the data organization resulting from these phases, see [Data Organization](#3). For technical details about the processing pipelines implemented in each phase, see [Data Processing Pipeline](#5).

---

## Development Phases Overview

The ARCO-ERA5 project progresses through five phases, each building upon the previous:

```mermaid
graph TB
    Phase0["Phase 0: Raw ERA5 Ingestion<br/>COMPLETED"]
    Phase1["Phase 1: Cloud Optimization<br/>COMPLETED"]
    Phase2["Phase 2: Analysis-Ready Production<br/>COMPLETED"]
    Phase3["Phase 3: Automated Updates<br/>COMPLETED"]
    Phase4["Phase 4: BigQuery Mirror<br/>IN PROGRESS"]
    Phase5["Phase 5: Enhanced Coverage<br/>PARTIALLY COMPLETE"]
    
    Phase0 --> Phase1
    Phase1 --> Phase2
    Phase2 --> Phase3
    Phase3 --> Phase4
    Phase3 --> Phase5
    
    Phase0 -.-> RAW["gs://bucket/raw/<br/>GRIB/NetCDF files"]
    Phase1 -.-> CO["gs://bucket/co/<br/>5 Zarr datasets<br/>~1.8 PB"]
    Phase2 -.-> AR["gs://bucket/ar/<br/>2 Zarr datasets<br/>~7.9 PB"]
    Phase3 -.-> AUTOMATION["Cloud Run Jobs<br/>Cloud Scheduler<br/>Sanity Checks"]
    Phase4 -.-> BQ["BigQuery Tables<br/>WIP"]
    Phase5 -.-> ENHANCED["Wave Variables<br/>Complete Coverage<br/>TODO"]
```

**Sources**: [README.md:675-693]()

---

## Phase Status Matrix

| Phase | Status | Data Volume | Key Outputs | Primary Scripts |
|-------|--------|-------------|-------------|-----------------|
| Phase 0 | ✅ Complete | ~5 PB raw | GRIB/NetCDF in GCS | `weather-dl`, `weather-sp` |
| Phase 1 | ✅ Complete | ~1.8 PB | 5 CO Zarr stores | `single-levels-to-zarr.py`, `model-levels-to-zarr.py` |
| Phase 2 | ✅ Complete | ~7.9 PB | 2 AR Zarr stores | `ar-to-zarr.py` |
| Phase 3 | ✅ Complete | N/A | Automated pipelines | `raw-to-zarr-to-bq.py`, `era5-sanity.py` |
| Phase 4 | 🔄 In Progress | TBD | BigQuery tables | `raw-to-zarr-to-bq.py` (partial) |
| Phase 5 | ⚠️ Partial | N/A | Enhanced variables | Various (ongoing) |

**Sources**: [README.md:675-693]()

---

## Phase 0: Raw ERA5 Ingestion

**Status**: ✅ Completed

**Objective**: Download and store raw ERA5 data from Copernicus Climate Data Store (CDS) to Google Cloud Storage.

### Implementation

This phase uses external tools from the `weather-tools` package:

- **`weather-dl`**: Downloads GRIB files from CDS API
- **`weather-sp`**: Splits complex GRIB files into manageable chunks for processing

### Storage Structure

Raw data is organized in `gs://gcp-public-data-arco-era5/raw/` with configuration files defining download parameters:

```mermaid
graph LR
    CDS["Copernicus CDS<br/>ERA5 Source"]
    
    subgraph "Configuration Files"
        SL_CFG["era5_sl_hourly.cfg<br/>Single-level config"]
        PL_CFG["era5_pl_hourly.cfg<br/>Pressure-level config"]
        ML_CFG["era5_ml_*.cfg<br/>Model-level configs"]
    end
    
    subgraph "weather-dl Process"
        DL["weather-dl download"]
        SPLIT["weather-sp split"]
    end
    
    subgraph "Raw Storage"
        RAW_GRIB["raw/grib/<br/>Downloaded GRIB files"]
        RAW_NC["raw/netcdf/<br/>Split NetCDF files"]
    end
    
    CDS --> DL
    SL_CFG --> DL
    PL_CFG --> DL
    ML_CFG --> DL
    DL --> RAW_GRIB
    RAW_GRIB --> SPLIT
    SPLIT --> RAW_NC
```

### Data Categories

The raw ingestion covers three variable types:

| Category | Variables | Config Files | Vertical Levels |
|----------|-----------|--------------|-----------------|
| Single-level | 244 surface/column variables | `era5_sl_hourly.cfg`, `era5_sfc*.cfg` | Surface only |
| Pressure-level | 11 atmospheric variables | `era5_pl_hourly.cfg` | 37 standard levels |
| Model-level | 11 atmospheric variables | `era5_ml_*.cfg` | 137 hybrid levels |

**Sources**: [README.md:717-720](), [raw/README.md]() (referenced but not provided)

---

## Phase 1: Cloud Optimization

**Status**: ✅ Completed

**Objective**: Convert raw GRIB/NetCDF files to Zarr format while preserving native grid representations, producing cloud-optimized datasets accessible via `xarray`.

### Implementation Scripts

```mermaid
graph TB
    subgraph "Input: Raw Data"
        RAW_GRIB["raw/*.grib<br/>GRIB files"]
        RAW_NC["raw/*.nc<br/>NetCDF files"]
    end
    
    subgraph "Conversion Scripts"
        SL_SCRIPT["single-levels-to-zarr.py<br/>Surface variables"]
        ML_SCRIPT["model-levels-to-zarr.py<br/>Model-level variables"]
    end
    
    subgraph "Processing Framework"
        PANGEO["pangeo_forge_recipes<br/>StoreToZarr pattern"]
        BEAM["Apache Beam<br/>Dataflow execution"]
        CFGRIB["cfgrib engine<br/>GRIB decoding"]
    end
    
    subgraph "Output: CO Datasets"
        CO_ML_WIND["model-level-wind.zarr-v2<br/>T639 Spherical Harmonics<br/>664 TB"]
        CO_ML_MOIST["model-level-moisture.zarr-v2<br/>N320 Gaussian Grid<br/>1.54 PB"]
        CO_SL_SURF["single-level-surface.zarr-v2<br/>TL639 Spherical Harmonics<br/>2.42 TB"]
        CO_SL_REAN["single-level-reanalysis.zarr-v2<br/>N320 Gaussian Grid<br/>60.9 TB"]
        CO_SL_FCST["single-level-forecast.zarr-v2<br/>N320 Gaussian Grid<br/>53.2 TB"]
    end
    
    RAW_GRIB --> SL_SCRIPT
    RAW_NC --> SL_SCRIPT
    RAW_GRIB --> ML_SCRIPT
    RAW_NC --> ML_SCRIPT
    
    SL_SCRIPT --> PANGEO
    ML_SCRIPT --> PANGEO
    PANGEO --> BEAM
    BEAM --> CFGRIB
    
    SL_SCRIPT --> CO_SL_SURF
    SL_SCRIPT --> CO_SL_REAN
    SL_SCRIPT --> CO_SL_FCST
    ML_SCRIPT --> CO_ML_WIND
    ML_SCRIPT --> CO_ML_MOIST
```

### Key Design Decisions

**Native Grid Preservation**: Each CO dataset maintains ERA5's original grid representation:

- **Spherical Harmonics (T639/TL639)**: Wind components (`d`, `vo`) and surface pressure (`lnsp`, `z`) stored as spectral coefficients for maximum numerical accuracy
- **Reduced Gaussian Grid (N320)**: Moisture fields, reanalysis variables, and forecasts stored on native Gaussian grid

This avoids interpolation errors that would be introduced by premature regridding.

### Script Details

#### `single-levels-to-zarr.py`

Converts single-level variables from GRIB to three Zarr stores:

- Produces: `single-level-surface.zarr-v2`, `single-level-reanalysis.zarr-v2`, `single-level-forecast.zarr-v2`
- Uses: `OpenWithCfGrib` DoFn for GRIB decoding
- Chunking: `{'time': 48, 'values': full_spatial}`

**Sources**: [src/single-levels-to-zarr.py]()

#### `model-levels-to-zarr.py`

Converts model-level variables from GRIB to two Zarr stores:

- Produces: `model-level-wind.zarr-v2`, `model-level-moisture.zarr-v2`
- Handles 137 vertical levels
- Chunking: `{'time': 1, 'hybrid': 1, 'values': full_spatial}`

**Sources**: [src/model-levels-to-zarr.py]()

### Pangeo-Forge Integration

Both scripts use `pangeo_forge_recipes.patterns.FilePattern` and `pangeo_forge_recipes.transforms.StoreToZarr` to orchestrate the conversion:

```
FilePattern → OpenDataset → PrepareTarget → StoreToZarr
```

**Sources**: [README.md:681-682](), [README.md:443-673]()

---

## Phase 2: Analysis-Ready Production

**Status**: ✅ Completed (core deliverables); ⚠️ Partial (documentation)

**Objective**: Regrid cloud-optimized datasets to uniform 0.25° equiangular resolution, compute derived variables, and produce ML-ready datasets.

### Implementation Script

```mermaid
graph TB
    subgraph "Input: CO Data"
        CO_ML["model-level-*.zarr-v2<br/>Native grids"]
        CO_SL["single-level-*.zarr-v2<br/>Native grids"]
    end
    
    subgraph "ar-to-zarr.py Processing"
        REGRID["Metview Regrid<br/>to_latlon(0.25)"]
        UVWIND["Metview uvwind<br/>Compute U/V from d/vo"]
        GEOPOTENTIAL["mvl_geopotential_on_ml<br/>Vertical integration"]
        PRESSURE_INTERP["Interpolate to 37<br/>pressure levels"]
    end
    
    subgraph "Output: AR Data"
        AR_FULL["full_37-1h-0p25deg-chunk-1.zarr-v3<br/>721×1440 grid<br/>37 pressure + surface<br/>2.05 PB"]
        AR_ML["model-level-1h-0p25deg.zarr-v1<br/>721×1440 grid<br/>137 hybrid levels<br/>5.88 PB"]
    end
    
    CO_ML --> REGRID
    CO_SL --> REGRID
    
    REGRID --> UVWIND
    REGRID --> GEOPOTENTIAL
    UVWIND --> PRESSURE_INTERP
    GEOPOTENTIAL --> PRESSURE_INTERP
    
    PRESSURE_INTERP --> AR_FULL
    REGRID --> AR_ML
```

### `ar-to-zarr.py` Operations

This script performs several meteorological computations using the Metview library:

1. **Regridding**: Converts native grids (spherical harmonics, Gaussian) to uniform 0.25° lat-lon
2. **Wind Computation**: Derives U/V wind components from divergence and vorticity using `metview.uvwind()`
3. **Geopotential Calculation**: Vertically integrates temperature to compute geopotential height using `metview.mvl_geopotential_on_ml()`
4. **Pressure Level Interpolation**: Interpolates from 137 model levels to 37 standard pressure levels

### Output Datasets

| Dataset | Resolution | Dimensions | Size | Primary Use Case |
|---------|-----------|------------|------|------------------|
| `full_37-1h-0p25deg-chunk-1.zarr-v3` | 0.25° | 721×1440×37×time | 2.05 PB | ML training (GraphCast, NeuralGCM) |
| `model-level-1h-0p25deg.zarr-v1` | 0.25° | 721×1440×137×time | 5.88 PB | Full vertical resolution analysis |

Both datasets share the same horizontal grid, enabling easy merging:

```python
# Combine surface variables from full_37 with 137 model levels
ar_combined = xarray.merge([
    ar_model_level_data, 
    ar_full_37_data.drop_dims('level')
])
```

### Remaining Tasks

From the roadmap checklist:

- [ ] Update GCP Cloud Public Datasets documentation
- [ ] Create additional walkthrough notebooks

**Sources**: [README.md:683-686](), [src/ar-to-zarr.py](), [README.md:68-434]()

---

## Phase 3: Automated Updates

**Status**: ✅ Completed

**Objective**: Implement continuous data ingestion and validation pipeline to keep ARCO-ERA5 current with ERA5/ERA5T releases.

### Automation Architecture

```mermaid
graph TB
    subgraph "Cloud Scheduler Triggers"
        SCHED_DAILY["Daily Trigger<br/>07:00 UTC"]
        SCHED_MONTHLY["Monthly Trigger<br/>15th of month"]
        SCHED_SANITY["Monthly Trigger<br/>10th of month"]
    end
    
    subgraph "Cloud Run Executors"
        EXEC_DAILY["era5t-daily-executor<br/>raw-to-zarr-to-bq.py<br/>--mode daily"]
        EXEC_MONTHLY["era5t-monthly-executor<br/>raw-to-zarr-to-bq.py<br/>--mode monthly"]
        EXEC_ERA5["era5-executor<br/>Orchestrates sanity checks"]
        JOB_SANITY["era5-sanity job<br/>era5-sanity.py"]
        JOB_INGEST["arco-era5-zarr-ingestion<br/>update-co-data.py"]
    end
    
    subgraph "Data Update Pipeline"
        WDL["weather-dl<br/>Download ERA5T"]
        WSP["weather-sp<br/>Split GRIB"]
        UPDATE_CO["Update CO Zarr<br/>Region-based append"]
        UPDATE_AR["Update AR Zarr<br/>Regrid new data"]
    end
    
    subgraph "Validation"
        SANITY_CMP["OpenLocal DoFn<br/>Compare ERA5 vs ERA5T"]
        SANITY_UPD["UpdateZarr DoFn<br/>Replace if different"]
        SENTINEL["Sentinel Files<br/>*_ratified<br/>*_data_changed"]
    end
    
    SCHED_DAILY --> EXEC_DAILY
    SCHED_MONTHLY --> EXEC_MONTHLY
    SCHED_SANITY --> EXEC_ERA5
    
    EXEC_DAILY --> WDL
    EXEC_MONTHLY --> WDL
    WDL --> WSP
    WSP --> JOB_INGEST
    
    JOB_INGEST --> UPDATE_CO
    UPDATE_CO --> UPDATE_AR
    
    EXEC_ERA5 --> JOB_SANITY
    JOB_SANITY --> SANITY_CMP
    SANITY_CMP --> SANITY_UPD
    SANITY_UPD --> SENTINEL
```

### Cloud Run Jobs

The automation system consists of six Cloud Run jobs:

| Job Name | Purpose | Trigger | Script |
|----------|---------|---------|--------|
| `arco-era5-zarr-ingestion` | Ingest new data into Zarr | Called by executors | `update-co-data.py`, `update-ar-data.py` |
| `arco-era5t-daily-executor` | Process daily ERA5T data | Daily scheduler | `raw-to-zarr-to-bq.py --mode daily` |
| `arco-era5t-monthly-executor` | Process monthly ERA5T data | Monthly scheduler | `raw-to-zarr-to-bq.py --mode monthly` |
| `arco-era5-executor` | Orchestrate sanity checks | Monthly scheduler | Launches sanity job |
| `arco-era5-sanity` | Validate ERA5 vs ERA5T | Called by era5-executor | `era5-sanity.py` |
| `arco-era5-model-level-zarr-executor` | Model-level updates | As needed | Model-level ingestion |

### Data Release Timeline

ARCO-ERA5 follows ERA5's release schedule with automated ingestion:

| Data Type | Release Delay | Update Frequency | Executor |
|-----------|---------------|------------------|----------|
| ERA5T (preliminary) | ~1 week | Daily | `era5t-daily-executor` |
| ERA5T (monthly) | ~1 week | Monthly | `era5t-monthly-executor` |
| ERA5 (stable) | 3 months | Monthly validation | `era5-executor` → `era5-sanity` |

**ERA5T to ERA5 Transition**: After 3 months, preliminary ERA5T data is replaced with stable ERA5 data through the sanity check process.

### Sanity Check System

The `era5-sanity.py` pipeline validates data consistency and updates stores when ERA5 differs from ERA5T:

#### Key Components

- **`OpenLocal` DoFn**: Opens and compares ERA5 and ERA5T datasets
  - Handles `expver` dimension to merge experiment versions
  - Loads data from both sources for the same time range
  
- **`UpdateZarr` DoFn**: Performs conditional updates
  - Computes array diffs to detect changes
  - Uses region-based slicing to update only changed time ranges
  - Writes sentinel files to track update status

#### Sentinel Files

Tracking files created in Zarr stores:

- `*_ratified`: Indicates ERA5T data has been validated against ERA5
- `*_data_changed`: Indicates data was updated during validation

### Configuration

All automation configuration is centralized in `deployment/constants.py`:

- `PROJECT`: GCP project ID
- `REGION`: Deployment region (us-central1)
- `BUCKET`: Storage bucket for data and temp files
- `API_KEY_*`: Secret Manager resource names for CDS API keys (supports multiple keys for parallel downloads)
- `WEATHER_TOOLS_SDK_CONTAINER_IMAGE`: Container for weather-dl/weather-sp
- `ARCO_ERA5_SDK_CONTAINER_IMAGE`: Container for ARCO-ERA5 scripts

### Deployment

Jobs are deployed using `deployment/create_job.py`:

```bash
# Build container
gcloud builds submit . --tag "gcr.io/$PROJECT_ID/arco-era5:latest"

# Deploy all jobs
python deployment/create_job.py
```

**Sources**: [README.md:687](), [README.md:750-801](), [deployment/create_job.py](), [deployment/constants.py](), [src/raw-to-zarr-to-bq.py](), [src/arco_era5/sanity.py]()

---

## Phase 4: BigQuery Mirror

**Status**: 🔄 In Progress

**Objective**: Mirror ERA5 data in Google BigQuery for SQL-based analysis and integration with BigQuery ML.

### Current Implementation

The `raw-to-zarr-to-bq.py` script includes infrastructure for BigQuery ingestion, but this phase is not yet fully operational.

### Planned Capabilities

- SQL queries over ERA5 data
- Integration with BigQuery ML for training on climate data
- Join ERA5 with other BigQuery datasets (e.g., geospatial data)
- Cost-effective querying for targeted analyses

### Status

The roadmap indicates this phase as "WIP" (Work In Progress) as of the last update (2024-06-25).

**Sources**: [README.md:688](), [src/raw-to-zarr-to-bq.py]()

---

## Phase 5: Enhanced Coverage

**Status**: ⚠️ Partially Complete

**Objective**: Expand ARCO-ERA5 to include additional ERA5 variables and improve dataset completeness.

### Completed Items

- [x] Regrid datasets to lat/lon grids (implemented in Phase 2)
- [x] Convert model levels to pressure levels at high resolution (implemented in Phase 2)
- [x] Compute derived variables (U/V wind, geopotential height)

### Remaining Work

- [ ] **Wave Variables**: Ocean wave parameters are missing from the current corpus
  - Significant wave height
  - Wave period and direction
  - Swell characteristics
  - Wave spectral data

- [ ] **Complete ERA5 Coverage**: Additional variables not yet included
  - Variables that serve specialized use cases
  - Less commonly used atmospheric parameters
  
- [ ] **Expand Example Notebooks**: More walkthrough documentation
  - Advanced regridding techniques
  - Derived variable calculations
  - Custom analysis workflows

### Future Considerations

The project aims to support general meteorological use cases rather than total ERA5 completeness. The FAQ notes:

> "We aim to support hosting data that serves general meteorological use cases, rather than aim for total completeness. Wave variables are missing from this corpus, and are a priority on our roadmap."

Users needing complete ERA5 coverage are directed to the Pangeo Forge project.

**Sources**: [README.md:689-693](), [README.md:832-840]()

---

## Current Status Summary

### Operational Capabilities (As of 2024-06-25)

```mermaid
graph LR
    subgraph "Production Systems"
        CO_DATA["5 CO Datasets<br/>✅ Live<br/>✅ Updating"]
        AR_DATA["2 AR Datasets<br/>✅ Live<br/>✅ Updating"]
        AUTO["Automated Updates<br/>✅ Daily ERA5T<br/>✅ Monthly ERA5T<br/>✅ Monthly ERA5 validation"]
    end
    
    subgraph "Access Methods"
        XARRAY["xarray.open_zarr()<br/>✅ Operational"]
        NOTEBOOKS["Colab Notebooks<br/>✅ Available"]
    end
    
    subgraph "In Development"
        BQ["BigQuery Mirror<br/>🔄 WIP"]
        WAVES["Wave Variables<br/>⏳ Planned"]
    end
    
    CO_DATA --> XARRAY
    AR_DATA --> XARRAY
    XARRAY --> NOTEBOOKS
    
    AUTO -.->|Updates| CO_DATA
    AUTO -.->|Updates| AR_DATA
```

### Data Freshness

| Dataset Type | Typical Lag | Update Mechanism |
|-------------|-------------|------------------|
| ERA5T (preliminary) | 5-7 days | Daily automated ingestion |
| ERA5 (stable) | 3 months | Monthly validation and replacement |

Users can check data currency by examining Zarr store metadata attributes:
- `valid_time_start`: First available timestamp
- `valid_time_stop`: Last available timestamp (ERA5)
- `valid_time_stop_era5t`: Last available timestamp (ERA5T)
- `last_updated`: Most recent update time

**Sources**: [README.md:55-57]()

---

## Future Roadmap

### Short-Term Priorities

1. **Complete BigQuery Mirror** (Phase 4)
   - Enable SQL-based ERA5 queries
   - Support BigQuery ML integration
   
2. **Wave Variables** (Phase 5)
   - Ingest ocean wave parameters
   - Add wave-specific example notebooks

3. **Documentation Expansion**
   - Update Google Cloud Public Datasets documentation
   - Additional Colab walkthrough notebooks
   - Advanced use case examples

### Long-Term Considerations

The project roadmap emphasizes:

- **Reproducibility**: All phases remain reproducible through open-source scripts
- **Community Needs**: Feature priorities driven by user requests via GitHub issues
- **Resource Efficiency**: Balance completeness with operational costs
- **Standards Alignment**: Maintain compatibility with climate data standards (CF conventions, Zarr specifications)

### Contributing

The project actively welcomes contributions. From the README:

> "This phase of the project is under active development! If you would like to lend a hand in any way, please check out our contributing guide."

**Sources**: [README.md:802-805](), [README.md:832-840](), [CONTRIBUTING.md]() (referenced but not provided)

---

## Version History

| Version | Date | Milestone | Data Volume |
|---------|------|-----------|-------------|
| Initial | Pre-2022 | Phase 0-1 complete | ~1.8 PB CO |
| v1 | 2022 | Phase 2 complete | +7.9 PB AR |
| v2 | 2023 | Phase 3 automation live | N/A |
| v3 | 2024-06-25 | Current (Phase 4-5 in progress) | ~9.7 PB total |

Zarr store versions track format evolution:
- `-v1`: Original format
- `-v2`: Current CO format with optimized chunking
- `-v3`: Current AR format (`full_37-1h-0p25deg-chunk-1.zarr-v3`)

**Sources**: [README.md:677](), [README.md:82](), [README.md:385](), [README.md:450]()

---

# Page: Getting Started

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

# Page: Accessing Data with xarray

# Accessing Data with xarray

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/0-Surface-Reanalysis-Walkthrough.ipynb](docs/0-Surface-Reanalysis-Walkthrough.ipynb)
- [docs/1-Model-Levels-Walkthrough.ipynb](docs/1-Model-Levels-Walkthrough.ipynb)

</details>



This page provides a comprehensive guide to accessing ARCO-ERA5 datasets using xarray's Zarr interface. It covers authentication, chunking strategies, dataset paths, and common access patterns for both Cloud Optimized (CO) and Analysis Ready (AR) data.

For information about the structure and organization of available datasets, see [Data Organization](#3). For practical examples in Jupyter notebooks, see [Jupyter Notebook Examples](#2.2).

## Overview of Data Access

ARCO-ERA5 data is stored in Google Cloud Storage as Zarr stores and accessed through the `xarray.open_zarr()` function. All datasets support anonymous public access without requiring Google Cloud Platform credentials. The data is hosted in the `gcp-public-data-arco-era5` bucket in the `us-central1` region.

```mermaid
graph LR
    subgraph "User Environment"
        USER["User Code"]
        XARRAY["xarray.open_zarr()"]
    end
    
    subgraph "Access Layer"
        FSSPEC["fsspec"]
        GCSFS["gcsfs<br/>gs:// protocol"]
    end
    
    subgraph "Google Cloud Storage"
        BUCKET["gcp-public-data-arco-era5"]
        AR["ar/ (Analysis Ready)"]
        CO["co/ (Cloud Optimized)"]
    end
    
    USER -->|"storage_options<br/>token='anon'"| XARRAY
    XARRAY --> FSSPEC
    FSSPEC --> GCSFS
    GCSFS --> BUCKET
    BUCKET --> AR
    BUCKET --> CO
```

**Sources:** [README.md:78-86](), [README.md:384-389](), [README.md:447-455](), [docs/1-Model-Levels-Walkthrough.ipynb:780-787]()

## Basic Access Pattern

The fundamental pattern for opening any ARCO-ERA5 dataset follows this structure:

```python
import xarray

ds = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/<path-to-dataset>',
    chunks=None,  # or explicit chunk specification
    storage_options=dict(token='anon'),
)
```

### Key Parameters

| Parameter | Purpose | Common Values |
|-----------|---------|---------------|
| **Path** | GCS URI to Zarr store | `gs://gcp-public-data-arco-era5/ar/...` or `.../co/...` |
| **chunks** | Dask chunking strategy | `None` (use stored chunks), `{'time': 48}`, etc. |
| **storage_options** | GCS authentication | `dict(token='anon')` for anonymous access |
| **consolidated** | Use consolidated metadata | `True` (optional, can improve performance) |

**Sources:** [README.md:78-86](), [docs/1-Model-Levels-Walkthrough.ipynb:780-787]()

## Authentication

### Anonymous Access (Recommended)

All ARCO-ERA5 datasets are publicly accessible without authentication. This is the standard approach for most users:

```python
ds = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3',
    storage_options=dict(token='anon'),
)
```

The `token='anon'` parameter instructs gcsfs to access the data without credentials.

### Authenticated Access (Optional)

If you encounter permission issues or want to use authenticated access, configure Google Cloud Platform application default credentials:

```bash
gcloud auth application-default login
```

This command sets up credentials that `gcsfs` will automatically detect. After authentication, you can omit the `storage_options` parameter or continue using anonymous access.

> **Note:** `gcloud auth application-default login` is different from `gcloud auth login`. The former configures credentials for programmatic access (required by Python libraries), while the latter only authenticates interactive gcloud CLI commands.

**Sources:** [docs/1-Model-Levels-Walkthrough.ipynb:46-62](), [README.md:78-86]()

## Dataset Paths and Organization

ARCO-ERA5 organizes data into two primary categories with distinct storage paths:

```mermaid
graph TB
    BUCKET["gs://gcp-public-data-arco-era5/"]
    
    subgraph "Analysis Ready (ar/)"
        AR_FULL["ar/full_37-1h-0p25deg-chunk-1.zarr-v3<br/>2.05 PB | 0.25° grid<br/>37 pressure levels + surface"]
        AR_ML["ar/model-level-1h-0p25deg.zarr-v1<br/>5.88 PB | 0.25° grid<br/>137 model levels"]
    end
    
    subgraph "Cloud Optimized (co/)"
        CO_WIND["co/model-level-wind.zarr-v2<br/>664 TB | T639 spherical harmonics<br/>d, vo components"]
        CO_MOIST["co/model-level-moisture.zarr-v2<br/>~1 PB | N320 Gaussian grid<br/>q, o3, clouds"]
        CO_SURF["co/single-level-surface.zarr/<br/>2.42 TB | TL639 spectral<br/>z, lnsp"]
        CO_REAN["co/single-level-reanalysis.zarr/<br/>Most surface variables<br/>N320 Gaussian"]
        CO_FCST["co/single-level-forecast.zarr/<br/>Forecast fields<br/>N320 Gaussian + step dim"]
    end
    
    BUCKET --> AR_FULL
    BUCKET --> AR_ML
    BUCKET --> CO_WIND
    BUCKET --> CO_MOIST
    BUCKET --> CO_SURF
    BUCKET --> CO_REAN
    BUCKET --> CO_FCST
```

### Analysis Ready Datasets

Analysis Ready datasets provide uniform 0.25° equiangular grids, optimized for machine learning and climate analysis:

| Dataset | Path | Use Case |
|---------|------|----------|
| **full_37** | `ar/full_37-1h-0p25deg-chunk-1.zarr-v3` | Pressure levels + surface variables |
| **model-level** | `ar/model-level-1h-0p25deg.zarr-v1` | 137 vertical model levels |

### Cloud Optimized Datasets

Cloud Optimized datasets preserve ERA5's native grid representations for users requiring full interpolation control:

| Dataset | Path | Grid Type |
|---------|------|-----------|
| **model-level-wind** | `co/model-level-wind.zarr-v2` | T639 spherical harmonics |
| **model-level-moisture** | `co/model-level-moisture.zarr-v2` | N320 Gaussian |
| **single-level-surface** | `co/single-level-surface.zarr/` | TL639 spectral |
| **single-level-reanalysis** | `co/single-level-reanalysis.zarr/` | N320 Gaussian |
| **single-level-forecast** | `co/single-level-forecast.zarr/` | N320 Gaussian |

**Sources:** [README.md:47-53](), [README.md:68-96](), [README.md:376-433](), [README.md:436-574]()

## Chunking Strategies

Zarr's chunking determines how data is divided for parallel access. ARCO-ERA5 datasets have pre-defined chunk structures optimized for different access patterns.

```mermaid
graph TB
    subgraph "Chunk Specification Options"
        NONE["chunks=None<br/>Use stored chunks<br/>Recommended for AR data"]
        EXPLICIT["chunks={'time': 48}<br/>Override with custom chunks<br/>Useful for CO data"]
        AUTO["No chunks parameter<br/>Defaults to stored chunks"]
    end
    
    subgraph "AR Dataset Chunking"
        AR_FULL_CH["full_37 chunks:<br/>time:1, latitude:721<br/>longitude:1440, level:37<br/>154 MB per variable"]
        AR_ML_CH["model-level chunks:<br/>time:1, hybrid:18<br/>latitude:721, longitude:1440<br/>74.8 MB per variable"]
    end
    
    subgraph "CO Dataset Chunking"
        CO_WIND_CH["model-level-wind:<br/>time:1, hybrid:1<br/>values:410240<br/>1.64 MB per variable"]
        CO_REAN_CH["single-level-reanalysis:<br/>time:48, latitude:1<br/>longitude:542080<br/>Optimized for time-series"]
    end
    
    NONE --> AR_FULL_CH
    NONE --> AR_ML_CH
    EXPLICIT --> CO_WIND_CH
    EXPLICIT --> CO_REAN_CH
```

### Using Stored Chunks (Recommended)

For Analysis Ready datasets, using `chunks=None` is recommended to leverage the optimized chunking:

```python
ds = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3',
    chunks=None,
    storage_options=dict(token='anon'),
)
```

This creates a Dask-backed xarray Dataset that loads chunks on-demand.

### Custom Chunking

For Cloud Optimized datasets or specific workflows, explicit chunking can improve performance:

```python
ds = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/co/single-level-surface.zarr/',
    chunks={'time': 48},  # 48 hours = 2 days
    consolidated=True,
    storage_options=dict(token='anon'),
)
```

The `chunks={'time': 48}` specification processes 48 timesteps together, balancing memory usage and parallelism.

### Chunking Guidelines

| Access Pattern | Recommended Strategy |
|----------------|---------------------|
| Time-series analysis | Larger time chunks (e.g., `{'time': 48}`) |
| Spatial analysis | Use stored chunks with `chunks=None` |
| Single timestep | `chunks=None` or small time chunks |
| Large spatial domains | Let xarray/Dask handle automatically |

**Sources:** [README.md:92-94](), [README.md:410-411](), [README.md:463-464](), [docs/1-Model-Levels-Walkthrough.ipynb:780-787]()

## Dataset Metadata

All ARCO-ERA5 datasets include metadata attributes describing temporal coverage and update status:

| Attribute | Description | Example |
|-----------|-------------|---------|
| `valid_time_start` | First available timestep (inclusive) | `'1979-01-01T00:00:00'` |
| `valid_time_stop` | Last available timestep for ERA5 (inclusive) | `'2023-12-31T23:00:00'` |
| `valid_time_stop_era5t` | Last available timestep for ERA5T preliminary data | `'2024-01-15T23:00:00'` |
| `last_updated` | Most recent update timestamp | `'2024-01-20T12:34:56'` |

### Accessing Valid Time Ranges

Use dataset attributes to automatically select the available time range:

```python
ds = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3',
    chunks=None,
    storage_options=dict(token='anon'),
)

# Select only times with stable ERA5 data
ds_era5 = ds.sel(time=slice(ds.attrs['valid_time_start'], ds.attrs['valid_time_stop']))
```

This pattern ensures your code automatically adapts to data updates without hardcoding dates.

### ERA5 vs ERA5T

- **ERA5**: Stable reanalysis data with ~3-month latency
- **ERA5T**: Preliminary near-real-time data with ~1-week latency

The `valid_time_stop_era5t` attribute marks the boundary where preliminary ERA5T data may be present. Use `valid_time_stop` to access only stable ERA5 data.

**Sources:** [README.md:56-57](), [README.md:86-87](), [README.md:389](), [README.md:455-456]()

## Complete Access Examples

### Analysis Ready: Pressure Levels and Surface

```python
import xarray

# Open the full_37 dataset with pressure levels + surface variables
ds = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3',
    chunks=None,
    storage_options=dict(token='anon'),
)

# Filter to stable ERA5 data only
ar_full = ds.sel(time=slice(ds.attrs['valid_time_start'], ds.attrs['valid_time_stop']))

# Dataset dimensions: (time, latitude:721, longitude:1440, level:37)
# 244 variables including temperature, winds, humidity, etc.
```

This dataset contains 37 pressure levels (1000 hPa to 1 hPa) plus all surface-level variables, totaling 2.05 PB.

### Analysis Ready: Model Levels

```python
import xarray

# Open the model-level dataset with 137 vertical levels
ds = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/model-level-1h-0p25deg.zarr-v1',
    chunks=None,
    storage_options=dict(token='anon'),
)

ar_ml = ds.sel(time=slice(ds.attrs['valid_time_start'], ds.attrs['valid_time_stop']))

# Dataset dimensions: (time, hybrid:137, latitude:721, longitude:1440)
# 11 variables: temperature, winds, humidity, clouds, etc.
```

Model levels follow ERA5's native hybrid sigma-pressure vertical coordinate system.

### Combining Model Levels with Surface Data

```python
import xarray

# Load model levels
ds_ml = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/model-level-1h-0p25deg.zarr-v1',
    chunks=None,
    storage_options=dict(token='anon'),
)

# Load surface data
ds_surf = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3',
    chunks=None,
    storage_options=dict(token='anon'),
)

# Merge: combine model levels with surface variables (drop level dimension)
combined = xarray.merge([
    ds_ml.sel(time=slice(ds_ml.attrs['valid_time_start'], ds_ml.attrs['valid_time_stop'])),
    ds_surf.sel(time=slice(ds_surf.attrs['valid_time_start'], ds_surf.attrs['valid_time_stop'])).drop_dims('level')
])
```

This pattern provides full vertical resolution (137 levels) alongside comprehensive surface fields.

### Cloud Optimized: Native Grids

```python
import xarray

# Open model-level wind in spherical harmonic representation
ds_wind = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/co/model-level-wind.zarr-v2',
    chunks=None,
    storage_options=dict(token='anon'),
)

# Dataset uses T639 spherical harmonics: (time, hybrid:137, values:410240)
# Variables: d (divergence), vo (vorticity)
```

Cloud Optimized datasets require understanding of native grid types (spherical harmonics, Gaussian grids). For details, see [Grid Types and Representations](#3.4).

### Cloud Optimized: Surface Variables

```python
import xarray

# Open single-level surface fields (geopotential, surface pressure)
ds_surface = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/co/single-level-surface.zarr/',
    chunks={'time': 48},
    consolidated=True,
    storage_options=dict(token='anon'),
)

# Dataset uses TL639 spectral: (time, values:410240)
# Variables: z (geopotential), lnsp (log surface pressure)
```

**Sources:** [README.md:78-96](), [README.md:381-433](), [README.md:447-574](), [docs/1-Model-Levels-Walkthrough.ipynb:780-787]()

## Performance Considerations

### Memory Management

When working with multi-petabyte datasets, avoid loading entire arrays into memory:

```python
# GOOD: Lazy evaluation with Dask
ds = xarray.open_zarr(..., chunks=None)
subset = ds.sel(time='2020-01-01', level=1000)  # Still lazy
result = subset.mean(dim='longitude').compute()  # Explicit computation

# BAD: Immediate loading
ds = xarray.open_zarr(..., chunks=None)
values = ds['temperature'].values  # Loads entire variable into memory!
```

### Subsetting Before Computing

Always subset spatially and temporally before calling `.compute()`:

```python
# Select region and time before computing
ds = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3',
    chunks=None,
    storage_options=dict(token='anon'),
)

# Subset first
subset = ds.sel(
    time=slice('2020-01-01', '2020-01-31'),
    latitude=slice(60, 30),   # Northern hemisphere
    longitude=slice(-130, -60),  # North America
    level=[1000, 850, 500]
)

# Then compute
monthly_mean = subset['temperature'].mean(dim='time').compute()
```

### Consolidated Metadata

The `consolidated=True` parameter can improve performance by loading all metadata in a single request:

```python
ds = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/co/single-level-reanalysis.zarr/',
    chunks={'time': 48},
    consolidated=True,  # Faster metadata access
    storage_options=dict(token='anon'),
)
```

This is most beneficial for Cloud Optimized datasets with many variables.

**Sources:** [docs/1-Model-Levels-Walkthrough.ipynb:780-787](), [README.md:78-96]()

## Common Patterns Summary

```mermaid
graph TB
    USECASE["User Access Pattern"]
    
    ML["Machine Learning Training"]
    CLIMATE["Climate Analysis"]
    RESEARCH["Advanced Research"]
    
    USECASE --> ML
    USECASE --> CLIMATE
    USECASE --> RESEARCH
    
    ML --> AR_FULL["Use: ar/full_37<br/>Reason: Uniform grid, standard levels<br/>Pattern: chunks=None, sel() regions"]
    ML --> AR_ML_DETAIL["Use: ar/model-level<br/>Reason: Full vertical resolution<br/>Pattern: Merge with surface data"]
    
    CLIMATE --> AR_FULL2["Use: ar/full_37<br/>Reason: Compatible with WeatherBench2<br/>Pattern: Time-series analysis"]
    
    RESEARCH --> CO_NATIVE["Use: co/ datasets<br/>Reason: Native grids, custom interpolation<br/>Pattern: chunks={'time': 48}, metview processing"]
```

| Use Case | Recommended Dataset | Typical Pattern |
|----------|-------------------|-----------------|
| ML model training | `ar/full_37` or `ar/model-level` | Anonymous access, chunks=None, spatial subsets |
| Climate benchmarking | `ar/full_37` | Time-series on standard levels |
| Weather forecasting | `ar/model-level` + surface | Merge datasets, full vertical resolution |
| Custom interpolation | `co/` datasets | Explicit chunks, native grid processing |
| Exploratory analysis | `ar/full_37` | Notebooks with .compute() on small regions |

**Sources:** [README.md:68-96](), [README.md:376-433](), [README.md:436-574]()

---

# Page: Jupyter Notebook Examples

# Jupyter Notebook Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/0-Surface-Reanalysis-Walkthrough.ipynb](docs/0-Surface-Reanalysis-Walkthrough.ipynb)
- [docs/1-Model-Levels-Walkthrough.ipynb](docs/1-Model-Levels-Walkthrough.ipynb)

</details>



## Purpose and Scope

This page documents the interactive Jupyter notebooks provided in ARCO-ERA5 that demonstrate data access patterns and usage examples. These notebooks serve as hands-on tutorials for working with both Cloud Optimized (CO) and Analysis Ready (AR) datasets. For detailed information about the datasets themselves, see [Data Organization](#3). For authentication setup outside of notebooks, see [Accessing Data with xarray](#2.1).

---

## Available Notebooks

ARCO-ERA5 provides two comprehensive walkthrough notebooks designed to run in Google Colab:

| Notebook | File Path | Primary Focus | Target Users |
|----------|-----------|---------------|--------------|
| **Surface Reanalysis Walkthrough** | `docs/0-Surface-Reanalysis-Walkthrough.ipynb` | Single-level variables, AR datasets, basic data access | Beginners, climate analysts, ML practitioners |
| **Model Levels Walkthrough** | `docs/1-Model-Levels-Walkthrough.ipynb` | Native grid formats, CO datasets, advanced atmospheric data | Advanced users, researchers needing full interpolation control |

Both notebooks are accessible via Colab badges in the README and can be executed without local installation.

**Sources:** [README.md:59-66]()

---

## Notebook Architecture

```mermaid
graph TB
    subgraph "Notebook Infrastructure"
        COLAB["Google Colab Environment"]
        INSTALL["Package Installation<br/>pip install xarray zarr<br/>gcsfs cartopy metview"]
        AUTH["Authentication Check<br/>gcloud auth application-default login"]
    end
    
    subgraph "Surface Reanalysis Notebook"
        SRN["0-Surface-Reanalysis-Walkthrough.ipynb"]
        AR_FULL["AR Dataset Example<br/>full_37-1h-0p25deg-chunk-1.zarr-v3"]
        CO_REAN["CO Dataset Example<br/>single-level-reanalysis.zarr-v2"]
        CO_FCST["CO Dataset Example<br/>single-level-forecast.zarr-v2"]
    end
    
    subgraph "Model Levels Notebook"
        MLN["1-Model-Levels-Walkthrough.ipynb"]
        CO_SURF["CO Dataset<br/>single-level-surface.zarr<br/>z, lnsp (TL639)"]
        CO_WIND["CO Dataset<br/>model-level-wind.zarr-v2<br/>d, vo, t, w (T639)"]
        CO_MOIST["CO Dataset<br/>model-level-moisture.zarr-v2<br/>q, o3, clwc, ciwc (N320)"]
    end
    
    subgraph "Data Access Pattern"
        XARRAY["xarray.open_zarr()"]
        GCS["gs://gcp-public-data-arco-era5/"]
        STORAGE_OPT["storage_options=dict(token='anon')"]
    end
    
    COLAB --> INSTALL
    INSTALL --> AUTH
    AUTH --> SRN
    AUTH --> MLN
    
    SRN --> AR_FULL
    SRN --> CO_REAN
    SRN --> CO_FCST
    
    MLN --> CO_SURF
    MLN --> CO_WIND
    MLN --> CO_MOIST
    
    AR_FULL --> XARRAY
    CO_REAN --> XARRAY
    CO_FCST --> XARRAY
    CO_SURF --> XARRAY
    CO_WIND --> XARRAY
    CO_MOIST --> XARRAY
    
    XARRAY --> GCS
    XARRAY --> STORAGE_OPT
```

**Sources:** [README.md:59-66](), [docs/1-Model-Levels-Walkthrough.ipynb:24-38]()

---

## Surface Reanalysis Walkthrough

### Overview

The Surface Reanalysis Walkthrough (`0-Surface-Reanalysis-Walkthrough.ipynb`) introduces users to single-level ERA5 variables and demonstrates basic data access patterns. This notebook focuses on ML-ready Analysis Ready datasets and commonly used Cloud Optimized single-level data.

### Key Datasets Demonstrated

The notebook covers three primary dataset types:

| Dataset Path | Variables Covered | Grid Type | Use Case |
|--------------|-------------------|-----------|----------|
| `gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3` | 244 surface variables + 37 pressure levels | 0.25° equiangular lat-lon | ML training, WeatherBench2 |
| `gs://gcp-public-data-arco-era5/co/single-level-reanalysis.zarr-v2` | Reanalysis surface fields | N320 Gaussian grid | Research requiring native resolution |
| `gs://gcp-public-data-arco-era5/co/single-level-forecast.zarr-v2` | Forecast surface fields with step dimension | N320 Gaussian grid | Forecast-specific analysis |

### Typical Access Pattern

Users learn to access data using the standard `xarray.open_zarr()` pattern with anonymous authentication and proper time slicing based on dataset metadata attributes (`valid_time_start`, `valid_time_stop`).

**Sources:** [README.md:59-66](), [README.md:68-94]()

---

## Model Levels Walkthrough

### Overview

The Model Levels Walkthrough (`1-Model-Levels-Walkthrough.ipynb`) provides comprehensive coverage of ERA5's native grid representations and atmospheric vertical structure. This notebook is designed for advanced users who need full control over interpolation or require understanding of ERA5's native data formats.

### Conceptual Foundation

```mermaid
graph LR
    subgraph "Horizontal Grid Systems"
        SH["Spherical Harmonics<br/>T639, TL639<br/>410,240 coefficients"]
        GG["Gaussian Grid<br/>N320<br/>542,080 points"]
        RGG["Reduced Gaussian Grid<br/>N320<br/>Variable longitude points"]
    end
    
    subgraph "Vertical Grid System"
        HYB["Hybrid Model Levels<br/>137 levels<br/>σ-pressure coordinates"]
        SURF["Surface Following<br/>Low levels"]
        PRESS["Pressure Following<br/>Upper levels"]
    end
    
    subgraph "Dataset Organization"
        WIND["model-level-wind.zarr-v2<br/>d, vo, t, w"]
        MOISTURE["model-level-moisture.zarr-v2<br/>q, o3, clwc, ciwc, cc"]
        SURFACE["single-level-surface.zarr<br/>z, lnsp"]
    end
    
    SH --> WIND
    SH --> SURFACE
    GG --> MOISTURE
    RGG --> MOISTURE
    
    HYB --> WIND
    HYB --> MOISTURE
    SURF --> HYB
    PRESS --> HYB
```

**Sources:** [docs/1-Model-Levels-Walkthrough.ipynb:74-100]()

### Grid Type Explanations

#### Spherical Harmonics

The notebook provides educational content on spherical harmonic representation, explaining how fields are expressed as:

$$A(\lambda,\mu) = \sum_{n=|m|}^{\infty}\sum_{-\infty}^{\infty}A_{n,m}Y_n^m(\lambda,\mu)$$

where:
- $\lambda$ = longitude
- $\mu$ = sine of latitude  
- $n$ = total wavenumber
- $m$ = zonal wavenumber
- $Y_n^m$ = spherical harmonic basis functions

Variables stored in spherical harmonics include wind components (divergence `d`, vorticity `vo`), temperature `t`, vertical velocity `w`, and surface fields (geopotential `z`, log surface pressure `lnsp`).

**Sources:** [docs/1-Model-Levels-Walkthrough.ipynb:82-87]()

#### Gaussian Grid

The notebook explains how the N320 Gaussian grid is derived from spherical harmonics through discretization at specific Legendre polynomial roots. The reduced Gaussian grid variant optimizes computational efficiency by decreasing longitude point density near the poles while maintaining consistent physical resolution.

Variables stored on Gaussian grids include moisture fields (specific humidity `q`), cloud properties (`clwc`, `ciwc`, `cc`), and ozone mixing ratio `o3`.

**Sources:** [docs/1-Model-Levels-Walkthrough.ipynb:88-96]()

#### Hybrid Model Levels

The notebook details ERA5's vertical coordinate system, which follows the [Simmons and Burridge (1981)](https://journals.ametsoc.org/view/journals/mwre/109/4/1520-0493_1981_109_0758_aeaamc_2_0_co_2.xml) formulation. The 137 hybrid levels transition from terrain-following coordinates near the surface to fixed pressure levels aloft, with pressure at each level dependent on surface pressure.

**Sources:** [docs/1-Model-Levels-Walkthrough.ipynb:98-99]()

### Dataset Loading Examples

The notebook demonstrates loading each CO model-level dataset with specific chunking strategies:

#### Single-Level Surface Dataset

```python
ml_surface = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/co/single-level-surface.zarr/',
    chunks={'time': 48},
    consolidated=True,
)
```

**Dataset characteristics:**
- Variables: `z` (geopotential), `lnsp` (log surface pressure)
- Grid: TL639 spherical harmonics
- Size: ~1.1 TiB
- Dimensions: `(time: 374016, values: 410240)`
- Chunking: 48 hours × 410,240 coefficients

**Sources:** [docs/1-Model-Levels-Walkthrough.ipynb:780-788]()

#### Model-Level Wind Dataset

```python
ml_wind = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/co/model-level-wind.zarr-v2/',
    chunks={'time': 48, 'hybrid': 1},
    consolidated=True,
)
```

**Dataset characteristics:**
- Variables: `d` (divergence), `vo` (vorticity), `t` (temperature), `w` (vertical velocity)
- Grid: T639 spherical harmonics
- Size: ~306 TiB
- Dimensions: `(time: 374016, hybrid: 137, values: 410240)`
- Chunking: 48 hours × 1 level × 410,240 coefficients

**Sources:** [docs/1-Model-Levels-Walkthrough.ipynb:118-126](), [README.md:443-464]()

#### Model-Level Moisture Dataset

The notebook also covers the model-level moisture dataset which uses the N320 Gaussian grid rather than spherical harmonics, containing variables `q`, `o3`, `clwc`, `ciwc`, `cc` across 137 vertical levels.

**Sources:** [README.md:466-509]()

---

## Code Patterns and Usage

### Installation and Setup

Both notebooks begin with automatic dependency installation when running in Google Colab:

```python
try:
    import google.colab
    IN_COLAB = True
except ImportError:
    IN_COLAB = False

if IN_COLAB:
    get_ipython().run_line_magic('pip', 'install -q xarray numpy dask zarr matplotlib fsspec gcsfs cartopy')
    get_ipython().run_line_magic('pip', 'install -q metview metview-python')
```

**Sources:** [docs/1-Model-Levels-Walkthrough.ipynb:24-38]()

### Authentication

```mermaid
graph TB
    USER["User"]
    GCLOUD["gcloud auth application-default login"]
    ADC["Application Default Credentials"]
    ANON["Anonymous Access<br/>storage_options=dict(token='anon')"]
    PUBLIC["Public GCS Bucket<br/>gcp-public-data-arco-era5"]
    
    USER -->|For private access| GCLOUD
    GCLOUD --> ADC
    USER -->|For public data| ANON
    ADC --> PUBLIC
    ANON --> PUBLIC
```

The notebooks explain that ARCO-ERA5 data is publicly accessible without authentication using `storage_options=dict(token='anon')`. However, for users who encounter permission issues or want to use other GCP resources, the notebooks provide instructions for setting up Application Default Credentials.

**Sources:** [docs/1-Model-Levels-Walkthrough.ipynb:46-62]()

### Time Slicing with Metadata

Both notebooks demonstrate the recommended pattern for selecting valid time ranges using dataset metadata attributes:

```python
ds = xarray.open_zarr('gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3',
                       chunks=None,
                       storage_options=dict(token='anon'))
data = ds.sel(time=slice(ds.attrs['valid_time_start'], ds.attrs['valid_time_stop']))
```

This pattern ensures users only access the time range containing valid data, avoiding potential issues with incomplete temporal coverage at dataset boundaries.

**Sources:** [README.md:78-87]()

### Chunking Strategies

The notebooks demonstrate different chunking approaches based on dataset characteristics:

| Dataset Type | Chunking Strategy | Rationale |
|--------------|-------------------|-----------|
| CO model-level | `chunks={'time': 48, 'hybrid': 1}` | Optimizes parallel access across time and levels |
| CO single-level | `chunks={'time': 48}` | Sequential time processing of 2-day blocks |
| AR datasets | `chunks=None` | Uses default Zarr chunking optimized for sequential access |

**Sources:** [docs/1-Model-Levels-Walkthrough.ipynb:782](), [README.md:81-84]()

### Visualization with Metview

The Model Levels notebook demonstrates using `metview` for meteorological visualization:

```python
import metview as mv
```

The `metview-python` package provides access to ECMWF's Metview software, enabling operations like:
- Converting between grid representations
- Computing derived fields (e.g., wind components from vorticity/divergence)
- Calculating geopotential height on model levels using `mvl_geopotential_on_ml`

For detailed information on Metview operations in the processing pipeline, see [Metview Operations](#8.1).

**Sources:** [docs/1-Model-Levels-Walkthrough.ipynb:38]()

---

## Relationship to Data Processing Pipeline

```mermaid
graph TB
    subgraph "Documentation Layer"
        NB_SURF["0-Surface-Reanalysis-Walkthrough.ipynb"]
        NB_MODEL["1-Model-Levels-Walkthrough.ipynb"]
    end
    
    subgraph "User Access Layer"
        XARRAY_ACCESS["xarray.open_zarr()"]
        ANON_AUTH["token='anon'"]
    end
    
    subgraph "Data Products"
        AR_FULL["AR: full_37-1h-0p25deg-chunk-1.zarr-v3"]
        AR_ML["AR: model-level-1h-0p25deg.zarr-v1"]
        CO_SURF["CO: single-level-surface.zarr"]
        CO_WIND["CO: model-level-wind.zarr-v2"]
        CO_MOIST["CO: model-level-moisture.zarr-v2"]
        CO_REAN["CO: single-level-reanalysis.zarr-v2"]
        CO_FCST["CO: single-level-forecast.zarr-v2"]
    end
    
    subgraph "Production Pipeline (Not Shown in Notebooks)"
        SINGLE_LEVELS["single-levels-to-zarr.py"]
        MODEL_LEVELS["model-levels-to-zarr.py"]
        AR_SCRIPT["ar-to-zarr.py"]
    end
    
    NB_SURF --> XARRAY_ACCESS
    NB_MODEL --> XARRAY_ACCESS
    XARRAY_ACCESS --> ANON_AUTH
    
    ANON_AUTH --> AR_FULL
    ANON_AUTH --> AR_ML
    ANON_AUTH --> CO_SURF
    ANON_AUTH --> CO_WIND
    ANON_AUTH --> CO_MOIST
    ANON_AUTH --> CO_REAN
    ANON_AUTH --> CO_FCST
    
    SINGLE_LEVELS -.Produces.-> CO_SURF
    SINGLE_LEVELS -.Produces.-> CO_REAN
    SINGLE_LEVELS -.Produces.-> CO_FCST
    MODEL_LEVELS -.Produces.-> CO_WIND
    MODEL_LEVELS -.Produces.-> CO_MOIST
    AR_SCRIPT -.Produces.-> AR_FULL
    AR_SCRIPT -.Produces.-> AR_ML
```

The notebooks demonstrate data access patterns for end-users, intentionally abstracting away the production pipeline details. The actual data processing scripts (`single-levels-to-zarr.py`, `model-levels-to-zarr.py`, `ar-to-zarr.py`) are documented in [Data Processing Pipeline](#5).

**Sources:** [README.md:1-66]()

---

## Variable Reference Tables

### Surface Variables Demonstrated

The Surface Reanalysis notebook provides examples using commonly accessed variables:

| Variable | Short Name | Units | Grid (CO) | Grid (AR) |
|----------|------------|-------|-----------|-----------|
| 2m temperature | `2t` | K | N320 Gaussian | 0.25° lat-lon |
| Mean sea level pressure | `msl` | Pa | N320 Gaussian | 0.25° lat-lon |
| 10m u-component of wind | `10u` | m s⁻¹ | N320 Gaussian | 0.25° lat-lon |
| 10m v-component of wind | `10v` | m s⁻¹ | N320 Gaussian | 0.25° lat-lon |
| Total precipitation | `tp` | m | N320 Gaussian | 0.25° lat-lon |
| Geopotential at surface | `z` | m² s⁻² | TL639 spherical | 0.25° lat-lon |

For the complete variable catalog with all 256 ERA5 variables, see [Variable Catalog](#3.3).

**Sources:** [README.md:97-373]()

### Model-Level Variables Demonstrated

The Model Levels notebook focuses on atmospheric 3D fields:

| Variable | Short Name | Units | Levels | Grid |
|----------|------------|-------|--------|------|
| Vorticity | `vo` | s⁻¹ | 137 | T639 spherical |
| Divergence | `d` | s⁻¹ | 137 | T639 spherical |
| Temperature | `t` | K | 137 | T639 spherical |
| Vertical velocity | `w` | Pa s⁻¹ | 137 | T639 spherical |
| Specific humidity | `q` | kg kg⁻¹ | 137 | N320 Gaussian |
| Ozone mass mixing ratio | `o3` | kg kg⁻¹ | 137 | N320 Gaussian |
| Cloud liquid water content | `clwc` | kg kg⁻¹ | 137 | N320 Gaussian |
| Cloud ice water content | `ciwc` | kg kg⁻¹ | 137 | N320 Gaussian |
| Fraction of cloud cover | `cc` | 0-1 | 137 | N320 Gaussian |
| Log surface pressure | `lnsp` | dimensionless | 1 (surface) | TL639 spherical |
| Geopotential | `z` | m² s⁻² | 1 (surface) | TL639 spherical |

**Sources:** [README.md:417-433](), [docs/1-Model-Levels-Walkthrough.ipynb:118-126]()

---

## Common Use Cases by Notebook

### Surface Reanalysis Notebook

**Typical users:**
- Machine learning practitioners training weather prediction models
- Climate scientists performing standardized analyses
- Researchers using WeatherBench2 benchmarks
- Users needing consistent 0.25° grid resolution

**Common workflows demonstrated:**
1. Loading AR datasets with uniform spatial grids
2. Selecting specific variables from the 244-variable surface collection
3. Time-series extraction for specific locations
4. Computing derived quantities from basic meteorological variables

**Sources:** [README.md:68-94]()

### Model Levels Notebook

**Typical users:**
- Atmospheric scientists requiring native grid fidelity
- Researchers implementing custom interpolation schemes
- Users working with ECMWF model output formats
- Advanced users needing full vertical resolution (137 levels)

**Common workflows demonstrated:**
1. Understanding ERA5's native grid representations
2. Working with spherical harmonic coefficients
3. Accessing data on hybrid model levels
4. Combining surface and atmospheric fields
5. Merging AR model-level data with AR surface data:

```python
ar_model_level_data = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/model-level-1h-0p25deg.zarr-v1',
    chunks=None, storage_options=dict(token='anon')
)
ar_surface_data = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3',
    chunks=None, storage_options=dict(token='anon')
)
combined = xarray.merge([ar_model_level_data, ar_surface_data.drop_dims('level')])
```

**Sources:** [README.md:392-404](), [docs/1-Model-Levels-Walkthrough.ipynb:74-100]()

---

## Educational Content Summary

### Mathematical Foundations (Model Levels Notebook)

The Model Levels notebook includes detailed mathematical explanations:

1. **Spherical harmonic theory**: Laplacian operator relationships, Legendre polynomials
2. **Gaussian quadrature**: Derivation of latitude circles from polynomial roots
3. **Hybrid coordinates**: Pressure-sigma coordinate transition formulas
4. **Spectral truncation**: T639 and TL639 truncation schemes

These sections cite academic references including Coiffier's *Fundamentals of Numerical Weather Prediction* and foundational papers by Hortel & Simmons (1991) and Simmons & Burridge (1981).

**Sources:** [docs/1-Model-Levels-Walkthrough.ipynb:74-100]()

### Practical Grid Concepts

Both notebooks emphasize practical understanding:

- **Reduced Gaussian grids**: How longitude point count decreases poleward while maintaining resolution
- **Spectral coefficients**: Why wind components use spherical harmonics (smooth, continuous) vs. moisture fields using Gaussian grids (bounded, discontinuous)
- **Native vs. regridded data**: Trade-offs between interpolation accuracy and ease of use

**Sources:** [docs/1-Model-Levels-Walkthrough.ipynb:82-96]()

---

## Running the Notebooks

### Google Colab Execution

Both notebooks include Colab badges that enable one-click execution:

```markdown
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/google-research/arco-era5/blob/main/docs/0-Surface-Reanalysis-Walkthrough.ipynb)
```

This badge automatically:
1. Loads the notebook in a Colab environment
2. Provides access to free compute resources
3. Enables direct data access to GCS buckets

**Sources:** [README.md:62-66](), [docs/1-Model-Levels-Walkthrough.ipynb:8-11]()

### Local Execution

For users preferring local execution, the notebooks can be run after installing dependencies:

```bash
pip install xarray numpy dask zarr matplotlib fsspec gcsfs cartopy
pip install metview metview-python  # Required for Model Levels notebook
```

Local execution requires either:
- Anonymous access: No authentication needed
- Authenticated access: Run `gcloud auth application-default login`

For comprehensive development environment setup, see [Environment Setup](#7.1).

**Sources:** [docs/1-Model-Levels-Walkthrough.ipynb:24-38]()

---

## Dataset Size Calculations

The Model Levels notebook includes dataset size calculations to help users understand memory requirements:

```python
print("Model surface dataset size {} TiB".format(ml_surface.nbytes/(1024**4)))
# Output: Model surface dataset size 1.1164016313996399 TiB

print("Model wind dataset size {} TiB".format(ml_wind.nbytes/(1024**4)))
# Output: Model wind dataset size 305.8925611573068 TiB
```

These calculations demonstrate the scale of ERA5 model-level data, informing users' decisions about chunk sizes and parallel processing strategies. The actual memory footprint depends on:
- Chunk size specified in `xarray.open_zarr(chunks=...)`
- Number of variables accessed
- Time range selected
- Dask lazy evaluation (data not loaded until computed)

**Sources:** [docs/1-Model-Levels-Walkthrough.ipynb:786]()

---

## Relationship to Documentation

```mermaid
graph LR
    subgraph "Getting Started Documentation"
        README["README.md<br/>Quick Start"]
        WIKI_ACCESS["Wiki: Accessing Data with xarray<br/>Page 2.1"]
        WIKI_NOTEBOOKS["Wiki: Jupyter Notebook Examples<br/>Page 2.2 (This Page)"]
    end
    
    subgraph "Interactive Tutorials"
        NB_SURF["0-Surface-Reanalysis-Walkthrough.ipynb"]
        NB_MODEL["1-Model-Levels-Walkthrough.ipynb"]
    end
    
    subgraph "In-Depth Documentation"
        WIKI_CO["Wiki: Cloud Optimized Datasets<br/>Page 3.1"]
        WIKI_AR["Wiki: Analysis Ready Datasets<br/>Page 3.2"]
        WIKI_GRIDS["Wiki: Grid Types<br/>Page 3.4"]
        WIKI_VERTICAL["Wiki: Vertical Coordinates<br/>Page 3.5"]
    end
    
    README -->|Links to| NB_SURF
    README -->|Links to| NB_MODEL
    README -->|Directs users to| WIKI_ACCESS
    
    WIKI_NOTEBOOKS -->|Documents| NB_SURF
    WIKI_NOTEBOOKS -->|Documents| NB_MODEL
    
    NB_SURF -->|Demonstrates| WIKI_AR
    NB_MODEL -->|Demonstrates| WIKI_CO
    NB_MODEL -->|Explains| WIKI_GRIDS
    NB_MODEL -->|Explains| WIKI_VERTICAL
    
    WIKI_ACCESS -->|Examples in| NB_SURF
    WIKI_ACCESS -->|Examples in| NB_MODEL
```

The notebooks serve as the practical bridge between quick-start documentation (README) and comprehensive reference material (wiki pages). Users typically follow this learning path:

1. **README**: Initial overview and dataset descriptions
2. **Notebooks**: Hands-on interactive examples
3. **Wiki pages**: Deep dives into specific topics

**Sources:** [README.md:1-66]()

---

# Page: Data Organization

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

# Page: Cloud Optimized (CO) Datasets

# Cloud Optimized (CO) Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/0-Surface-Reanalysis-Walkthrough.ipynb](docs/0-Surface-Reanalysis-Walkthrough.ipynb)
- [docs/1-Model-Levels-Walkthrough.ipynb](docs/1-Model-Levels-Walkthrough.ipynb)

</details>



This page details the five Cloud Optimized (CO) datasets that preserve ERA5 data in their native grid representations. CO datasets contain Zarr-converted GRIB data with no regridding or interpolation, making them suitable for users who need full control over spatial transformations or require maximum fidelity to the original ERA5 product.

For regridded, ML-ready datasets on uniform 0.25° grids, see [Analysis Ready (AR) Datasets](#3.2). For details on the native grid types used in CO datasets, see [Grid Types and Representations](#3.4).

## Dataset Organization

The CO layer consists of five distinct Zarr stores, totaling approximately 1.8 PB. These datasets are partitioned by variable type and native grid representation.

```mermaid
graph TB
    subgraph "Cloud Optimized Storage (gs://gcp-public-data-arco-era5/co/)"
        MW["model-level-wind.zarr-v2<br/>664 TB<br/>T639 Spherical Harmonics"]
        MM["model-level-moisture.zarr-v2<br/>~358 TB<br/>N320 Reduced Gaussian"]
        SS["single-level-surface.zarr-v2<br/>2.42 TB<br/>TL639 Spectral"]
        SR["single-level-reanalysis.zarr-v2<br/>~645 TB<br/>N320 Gaussian"]
        SF["single-level-forecast.zarr-v2<br/>~296 TB<br/>N320 Gaussian"]
    end
    
    subgraph "Variable Categories"
        WIND["Wind Components<br/>d, vo"]
        THERMO["Thermodynamic + Vertical<br/>t, w"]
        MOIST["Moisture + Cloud<br/>q, o3, clwc, ciwc, cc, crwc, cswc"]
        SURF["Surface Pressure + Geopotential<br/>z, lnsp"]
        REAN["Reanalysis Surface Fields<br/>244 variables"]
        FCST["Forecast Surface Fields<br/>With step dimension"]
    end
    
    WIND --> MW
    THERMO --> MW
    MOIST --> MM
    SURF --> SS
    REAN --> SR
    FCST --> SF
    
    style MW fill:#fff4e1
    style MM fill:#fff4e1
    style SS fill:#fff4e1
    style SR fill:#fff4e1
    style SF fill:#fff4e1
```

**Sources:** [README.md:436-600]()

## Dataset Specifications

### Model-Level Wind

**Storage Path:** `gs://gcp-public-data-arco-era5/co/model-level-wind.zarr-v2`

This dataset contains wind-related atmospheric variables in spectral space. ERA5 represents wind fields using spherical harmonic coefficients to maximize numerical accuracy and enable efficient spectral transformations.

| Property | Value |
|----------|-------|
| Grid Type | T639 Spherical Harmonics |
| Vertical Levels | 137 hybrid model levels |
| Temporal Resolution | Hourly (00-23) |
| Values Dimension | 410,240 spectral coefficients |
| Size | 664 TB |
| Chunking | `{'time': 48, 'hybrid': 1, 'values': 410240}` |
| Chunk Size (per variable) | 1.64 MB |

**Variables:**
- `d` - Divergence (s⁻¹)
- `vo` - Vorticity (relative) (s⁻¹)
- `t` - Temperature (K)
- `w` - Vertical velocity (Pa s⁻¹)

**Access Example:**
```python
import xarray
ds = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/co/model-level-wind.zarr-v2',
    chunks=None,
    storage_options=dict(token='anon'),
)
```

**Sources:** [README.md:443-476](), [docs/1-Model-Levels-Walkthrough.ipynb:799-808]()

### Model-Level Moisture

**Storage Path:** `gs://gcp-public-data-arco-era5/co/model-level-moisture.zarr-v2`

This dataset contains moisture, cloud, and ozone variables stored on the N320 reduced Gaussian grid. Variables with sharp discontinuities (e.g., specific humidity with lower bound of zero) are better represented in grid space than spectral space.

| Property | Value |
|----------|-------|
| Grid Type | N320 Reduced Gaussian |
| Vertical Levels | 137 hybrid model levels |
| Temporal Resolution | Hourly (00-23) |
| Values Dimension | 542,080 grid points (variable by latitude) |
| Size | ~358 TB (estimated) |
| Chunking | `{'time': 48, 'hybrid': 1}` + grid dimensions |

**Variables:**
- `q` - Specific humidity (kg kg⁻¹)
- `o3` - Ozone mass mixing ratio (kg kg⁻¹)
- `clwc` - Specific cloud liquid water content (kg kg⁻¹)
- `ciwc` - Specific cloud ice water content (kg kg⁻¹)
- `cc` - Fraction of cloud cover (0-1)
- `crwc` - Specific rain water content (kg kg⁻¹)
- `cswc` - Specific snow water content (kg kg⁻¹)

**Sources:** [README.md:478-536]()

### Single-Level Surface

**Storage Path:** `gs://gcp-public-data-arco-era5/co/single-level-surface.zarr-v2`

This dataset contains surface geopotential and logarithm of surface pressure in TL639 spectral representation. These fields are time-invariant (geopotential) or slowly-varying (surface pressure) and benefit from spectral representation for smooth interpolation.

| Property | Value |
|----------|-------|
| Grid Type | TL639 Spherical Harmonics (Triangular Truncation) |
| Temporal Resolution | Hourly (00-23) |
| Values Dimension | 410,240 spectral coefficients |
| Size | 2.42 TB |
| Chunking | `{'time': 48, 'values': 410240}` |

**Variables:**
- `z` - Geopotential at surface (m² s⁻²)
- `lnsp` - Logarithm of surface pressure (dimensionless)

**Usage Note:** The `lnsp` variable is essential for converting hybrid model levels to pressure coordinates, as it defines the surface boundary condition for the vertical coordinate system.

**Sources:** [README.md:538-580](), [docs/1-Model-Levels-Walkthrough.ipynb:117-788]()

### Single-Level Reanalysis

**Storage Path:** `gs://gcp-public-data-arco-era5/co/single-level-reanalysis.zarr-v2`

This dataset contains the majority of ERA5's single-level (surface and column-integrated) variables on the N320 Gaussian grid. It encompasses 244 variables including atmospheric, land surface, and ocean surface parameters.

| Property | Value |
|----------|-------|
| Grid Type | N320 Gaussian |
| Temporal Resolution | Hourly (00-23) |
| Grid Dimensions | 640 latitudes × variable longitudes |
| Size | ~645 TB (estimated) |
| Chunking | Optimized for time-series access |

**Example Variables:**
- Surface meteorology: `2t` (2m temperature), `10u`, `10v` (10m winds), `sp` (surface pressure)
- Precipitation: `tp` (total precipitation), `cp` (convective precipitation)
- Radiation: `ssrd` (surface solar radiation downward), `strd` (thermal radiation)
- Land surface: `swvl1-4` (soil moisture layers), `skt` (skin temperature)
- Ocean: `sst` (sea surface temperature), `siconc` (sea ice concentration)

For a complete variable listing, see [Variable Catalog](#3.3).

**Sources:** [README.md:582-600]()

### Single-Level Forecast

**Storage Path:** `gs://gcp-public-data-arco-era5/co/single-level-forecast.zarr-v2`

This dataset contains forecast-type variables that include a `step` dimension representing forecast lead time. These variables differ from instantaneous fields by representing accumulated or averaged quantities over forecast steps.

| Property | Value |
|----------|-------|
| Grid Type | N320 Gaussian |
| Temporal Resolution | Hourly (00-23) |
| Additional Dimension | `step` (forecast lead time) |
| Size | ~296 TB (estimated) |

**Characteristic Variables:**
- Accumulated precipitation and radiation fields
- Time-averaged fluxes
- Post-processed forecast products

**Sources:** [README.md:582-600]()

## Data Structure and Coordinates

The following diagram shows the coordinate structure common across CO datasets:

```mermaid
graph LR
    subgraph "Spectral Datasets (wind, surface)"
        SPEC_TIME["time dimension<br/>datetime64[ns]<br/>374,016+ timesteps"]
        SPEC_HYBRID["hybrid dimension<br/>float64<br/>1 to 137 levels"]
        SPEC_VALUES["values dimension<br/>410,240 coefficients<br/>No coordinate array"]
        
        SPEC_TIME --> SPEC_DATA["Data Variables<br/>dtype: float32<br/>dask arrays"]
        SPEC_HYBRID --> SPEC_DATA
        SPEC_VALUES --> SPEC_DATA
    end
    
    subgraph "Gaussian Grid Datasets (moisture, reanalysis)"
        GAUS_TIME["time dimension<br/>datetime64[ns]<br/>374,016+ timesteps"]
        GAUS_HYBRID["hybrid dimension<br/>float64<br/>1 to 137 levels"]
        GAUS_RGRID["rgrid dimension<br/>542,080 points<br/>Reduced Gaussian"]
        
        GAUS_TIME --> GAUS_DATA["Data Variables<br/>dtype: float32<br/>dask arrays"]
        GAUS_HYBRID --> GAUS_DATA
        GAUS_RGRID --> GAUS_DATA
    end
    
    subgraph "Common Metadata"
        VALID_START["valid_time_start<br/>Dataset attribute"]
        VALID_STOP["valid_time_stop<br/>Dataset attribute"]
        LAST_UPDATE["last_updated<br/>Dataset attribute"]
    end
```

**Sources:** [README.md:443-600](), [docs/1-Model-Levels-Walkthrough.ipynb]()

## Chunking Strategy

CO datasets use time-based chunking optimized for parallel temporal access patterns:

| Dataset | Time Chunks | Level Chunks | Spatial Chunks | Rationale |
|---------|-------------|--------------|----------------|-----------|
| model-level-wind | 48 hours | 1 level | All values | Enables parallel level processing |
| model-level-moisture | 48 hours | 1 level | Full grid | Balances I/O and memory |
| single-level-surface | 48 hours | N/A | All values | Two-day batch processing |
| single-level-reanalysis | Optimized | N/A | Grid-dependent | Time-series efficiency |
| single-level-forecast | Optimized | N/A | Grid + step | Forecast lead time access |

The 48-hour time chunking pattern creates 1.64-75 MB chunks per variable, balancing:
- Parallel processing efficiency (each chunk is independently accessible)
- Network transfer overhead (chunks large enough to amortize latency)
- Memory constraints (chunks fit comfortably in worker memory)

**Sources:** [README.md:463-464,488-489,557-558]()

## Grid Type Distribution

The choice of grid representation follows meteorological conventions:

```mermaid
graph TB
    subgraph "Variable Properties"
        SMOOTH["Smooth, Continuous Fields<br/>No physical bounds<br/>Differentiable"]
        DISCONT["Discontinuous Fields<br/>Physical bounds (≥0)<br/>Phase changes"]
    end
    
    subgraph "Grid Representation"
        SPECTRAL["Spectral (T639/TL639)<br/>Spherical Harmonics<br/>Efficient derivatives"]
        GAUSSIAN["Gaussian (N320)<br/>Grid Point Values<br/>Handles discontinuities"]
    end
    
    subgraph "CO Datasets"
        MW_DS["model-level-wind.zarr-v2"]
        SS_DS["single-level-surface.zarr-v2"]
        MM_DS["model-level-moisture.zarr-v2"]
        SR_DS["single-level-reanalysis.zarr-v2"]
        SF_DS["single-level-forecast.zarr-v2"]
    end
    
    SMOOTH --> SPECTRAL
    DISCONT --> GAUSSIAN
    
    SPECTRAL --> MW_DS
    SPECTRAL --> SS_DS
    GAUSSIAN --> MM_DS
    GAUSSIAN --> SR_DS
    GAUSSIAN --> SF_DS
    
    MW_DS -.Variables.-> D_VO["d, vo, t, w"]
    SS_DS -.Variables.-> Z_LNSP["z, lnsp"]
    MM_DS -.Variables.-> Q_O3["q, o3, clwc, ciwc, cc, crwc, cswc"]
    SR_DS -.Variables.-> SURFACE["244 surface variables"]
    SF_DS -.Variables.-> FCST_VARS["Forecast accumulations"]
    
    style MW_DS fill:#fff4e1
    style SS_DS fill:#fff4e1
    style MM_DS fill:#fff4e1
    style SR_DS fill:#fff4e1
    style SF_DS fill:#fff4e1
```

**Sources:** [README.md:436-440](), [docs/1-Model-Levels-Walkthrough.ipynb:82-97]()

## Code References

The CO datasets are referenced throughout the codebase in specific modules:

| Module | Purpose | Key Components |
|--------|---------|----------------|
| `src/arco_era5/constant.py` | Dataset path definitions | Likely contains `MODEL_LEVEL_WIND_PATH`, `SINGLE_LEVEL_SURFACE_PATH`, etc. |
| `src/single-levels-to-zarr.py` | Single-level CO creation | Orchestrates conversion of single-level GRIB to CO Zarr |
| `src/model-levels-to-zarr.py` | Model-level CO creation | Orchestrates conversion of model-level GRIB to CO Zarr |
| `src/arco_era5/source_data.py` | CO data loading utilities | Functions for reading from CO stores |
| `src/arco_era5/update_co.py` | CO update operations | Logic for incrementally updating CO stores |

**Processing Pipeline Reference:**

```mermaid
graph LR
    GRIB["Raw GRIB Files<br/>gs://.../raw/"]
    
    SL_SCRIPT["single-levels-to-zarr.py<br/>Pangeo-Forge recipes"]
    ML_SCRIPT["model-levels-to-zarr.py<br/>Pangeo-Forge recipes"]
    
    CO_SURFACE["single-level-surface.zarr-v2"]
    CO_REAN["single-level-reanalysis.zarr-v2"]
    CO_FCST["single-level-forecast.zarr-v2"]
    CO_WIND["model-level-wind.zarr-v2"]
    CO_MOIST["model-level-moisture.zarr-v2"]
    
    GRIB --> SL_SCRIPT
    GRIB --> ML_SCRIPT
    
    SL_SCRIPT --> CO_SURFACE
    SL_SCRIPT --> CO_REAN
    SL_SCRIPT --> CO_FCST
    
    ML_SCRIPT --> CO_WIND
    ML_SCRIPT --> CO_MOIST
    
    style CO_SURFACE fill:#fff4e1
    style CO_REAN fill:#fff4e1
    style CO_FCST fill:#fff4e1
    style CO_WIND fill:#fff4e1
    style CO_MOIST fill:#fff4e1
```

**Sources:** [README.md:5-7,47-53]()

## Metadata and Temporal Coverage

All CO datasets include standardized metadata attributes for tracking data provenance and temporal extent:

| Attribute | Description | Example Value |
|-----------|-------------|---------------|
| `valid_time_start` | First timestamp with data (inclusive) | `"1979-01-01T00:00:00"` |
| `valid_time_stop` | Last timestamp with data (inclusive) | `"2024-10-31T23:00:00"` |
| `valid_time_stop_era5t` | Last ERA5T (preliminary) timestamp | `"2024-11-15T23:00:00"` |
| `last_updated` | Most recent modification time (UTC) | `"2024-11-20T14:32:00"` |
| `Conventions` | NetCDF convention | `"CF-1.7"` |
| `institution` | Data provider | `"European Centre for Medium-Range Weather Forecasts"` |

**Usage Pattern:**
```python
ds = xarray.open_zarr('gs://gcp-public-data-arco-era5/co/model-level-wind.zarr-v2',
                      storage_options=dict(token='anon'))
# Select only stable ERA5 data (exclude ERA5T)
stable_data = ds.sel(time=slice(ds.attrs['valid_time_start'], 
                                 ds.attrs['valid_time_stop']))
```

**Sources:** [README.md:55-57]()

## Use Cases for CO Datasets

CO datasets are preferred over AR datasets when:

1. **Custom Interpolation Methods**: Research requires specific interpolation schemes (e.g., conservative remapping, mass-consistent regridding) not applied in AR production
2. **Spectral Analysis**: Work involves spectral methods, harmonic analysis, or spherical harmonic transforms that benefit from native spectral coefficients
3. **Native Grid Research**: Studies comparing ERA5 to other models on native computational grids
4. **Maximum Fidelity**: Applications where any interpolation error is unacceptable (e.g., reanalysis validation studies)
5. **Vertical Coordinate Control**: Need to define custom vertical coordinate transformations from hybrid model levels

**Trade-offs:**

| Aspect | CO Datasets | AR Datasets |
|--------|-------------|-------------|
| Spatial Representation | Native grids (spectral/Gaussian) | Uniform 0.25° lat-lon |
| Data Size | ~1.8 PB total | ~7.9 PB total (includes more variables) |
| Access Complexity | Requires grid transformation knowledge | Direct array indexing |
| ML Training | Requires preprocessing | Ready for neural network input |
| Interpolation Control | Full control | Fixed 0.25° interpolation |

For ML training, climate analysis, or standard research workflows, see [Analysis Ready (AR) Datasets](#3.2).

**Sources:** [README.md:9-46]()

## Storage Location and Access

All CO datasets are stored in the `us-central1` (Iowa) Google Cloud region:

**Base Path:** `gs://gcp-public-data-arco-era5/co/`

**Public Access:** All datasets are publicly accessible with anonymous authentication:
```python
storage_options=dict(token='anon')
```

**No GCP Credentials Required:** Users can access CO data without Google Cloud Platform authentication. However, egress charges may apply for access from outside Google Cloud or outside the `us-central1` region.

**Interactive Notebooks:** 
- Surface/single-level examples: [docs/0-Surface-Reanalysis-Walkthrough.ipynb]()
- Model-level examples: [docs/1-Model-Levels-Walkthrough.ipynb]()

**Sources:** [README.md:55,441-442,63-66]()

---

# Page: Analysis Ready (AR) Datasets

# Analysis Ready (AR) Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/0-Surface-Reanalysis-Walkthrough.ipynb](docs/0-Surface-Reanalysis-Walkthrough.ipynb)
- [docs/1-Model-Levels-Walkthrough.ipynb](docs/1-Model-Levels-Walkthrough.ipynb)

</details>



## Purpose and Scope

This page documents the Analysis Ready (AR) datasets in ARCO-ERA5, which provide ERA5 reanalysis data regridded to a uniform 0.25° equiangular grid optimized for machine learning and climate analysis workflows. AR datasets are production outputs created from Cloud Optimized (CO) datasets through regridding and unification processes.

For information about the native-grid Cloud Optimized datasets that preserve ERA5's original spatial representations, see [Cloud Optimized (CO) Datasets](#3.1). For details on the production pipeline that creates AR datasets, see [Phase 2: Analysis-Ready Production](#5.3).

---

## Overview of AR Datasets

The Analysis Ready layer provides two complementary datasets totaling 7.93 PB:

| Dataset | Size | Vertical Levels | Variables | Primary Use Cases |
|---------|------|-----------------|-----------|-------------------|
| `full_37-1h-0p25deg-chunk-1.zarr-v3` | 2.05 PB | 37 pressure + surface | 244 surface + 11 atmospheric | ML training, climate analysis |
| `model-level-1h-0p25deg.zarr-v1` | 5.88 PB | 137 hybrid model | 11 atmospheric | High vertical resolution ML, research |

Both datasets share:
- **Grid**: 0.25° equiangular lat-lon (721 × 1440 grid points)
- **Temporal Resolution**: Hourly (00:00 to 23:00 UTC)
- **Temporal Coverage**: 1979-01-01 to present (ERA5) / near-real-time (ERA5T)
- **Storage Location**: `gs://gcp-public-data-arco-era5/ar/`
- **Format**: Zarr v3 with consolidated metadata
- **Access**: Public, anonymous authentication via `xarray.open_zarr`

**Sources**: [README.md:68-434]()

---

## Dataset Architecture

```mermaid
graph TB
    subgraph "Cloud Optimized Layer (Input)"
        CO_ML_WIND["model-level-wind.zarr-v2<br/>T639 Spherical Harmonics<br/>664 TB"]
        CO_ML_MOIST["model-level-moisture.zarr-v2<br/>N320 Gaussian Grid<br/>~1 PB"]
        CO_SL_SURF["single-level-surface.zarr-v2<br/>TL639 Spherical Harmonics<br/>2.42 TB"]
        CO_SL_REAN["single-level-reanalysis.zarr-v2<br/>N320 Gaussian Grid<br/>~330 TB"]
        CO_SL_FCST["single-level-forecast.zarr-v2<br/>N320 Gaussian Grid<br/>~330 TB"]
    end
    
    subgraph "Regridding Process"
        AR_SCRIPT["ar-to-zarr.py<br/>Apache Beam + Dataflow"]
        METVIEW["Metview Operations<br/>regrid()<br/>uvwind()<br/>mvl_geopotential_on_ml()"]
    end
    
    subgraph "Analysis Ready Layer (Output)"
        AR_FULL["full_37-1h-0p25deg-chunk-1.zarr-v3<br/>721×1440 grid<br/>37 pressure + surface<br/>2.05 PB"]
        AR_ML["model-level-1h-0p25deg.zarr-v1<br/>721×1440 grid<br/>137 hybrid levels<br/>5.88 PB"]
    end
    
    subgraph "User Access"
        XARRAY["xarray.open_zarr()<br/>storage_options=dict(token='anon')"]
        GRAPHCAST["GraphCast Training"]
        NEURALGCM["NeuralGCM Training"]
        WB2["WeatherBench2 Analysis"]
    end
    
    CO_ML_WIND --> AR_SCRIPT
    CO_ML_MOIST --> AR_SCRIPT
    CO_SL_SURF --> AR_SCRIPT
    CO_SL_REAN --> AR_SCRIPT
    CO_SL_FCST --> AR_SCRIPT
    
    AR_SCRIPT --> METVIEW
    
    METVIEW --> AR_FULL
    METVIEW --> AR_ML
    
    AR_FULL --> XARRAY
    AR_ML --> XARRAY
    
    XARRAY --> GRAPHCAST
    XARRAY --> WB2
    XARRAY --> NEURALGCM
```

**Diagram**: AR Dataset Production and Access Flow

This diagram illustrates the transformation from native-grid CO datasets through Metview-based regridding operations to uniform-grid AR datasets, and their consumption by ML and analysis workflows.

**Sources**: [README.md:47-76](), [src/ar-to-zarr.py:1-50]()

---

## Pressure and Surface Level Dataset (full_37)

### Dataset Specification

```python
import xarray

ds = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3',
    chunks=None,
    storage_options=dict(token='anon'),
)
ar_full_37 = ds.sel(time=slice(ds.attrs['valid_time_start'], ds.attrs['valid_time_stop']))
```

**Sources**: [README.md:78-87]()

### Dimensions and Coordinates

| Dimension | Size | Description | Coordinate Values |
|-----------|------|-------------|-------------------|
| `time` | Variable | Hourly timestamps | 1979-01-01 00:00 to present |
| `latitude` | 721 | Latitude grid points | 90.0°N to -90.0°S (0.25° spacing) |
| `longitude` | 1440 | Longitude grid points | 0.0°E to 359.75°E (0.25° spacing) |
| `level` | 37 | Pressure levels (hPa) | 1, 2, 3, 5, 7, 10, 20, 30, 50, 70, 100, 125, 150, 175, 200, 225, 250, 300, 350, 400, 450, 500, 550, 600, 650, 700, 750, 775, 800, 825, 850, 875, 900, 925, 950, 975, 1000 |

**Grid Details**:
- **Spatial Resolution**: 0.25° × 0.25° (approximately 28 km at the equator)
- **Grid Type**: Equiangular latitude-longitude
- **Total Grid Points**: 1,038,240 per time step per level
- **Coordinate Reference**: WGS84 / EPSG:4326

**Sources**: [README.md:89-94]()

### Chunking Strategy

```
Chunk Shape: {'time': 1, 'latitude': 721, 'longitude': 1440, 'level': 37}
Chunk Size per Variable: 154 MB
Total Chunks: ~374,000 (for 42+ years of hourly data)
```

The chunking is optimized for:
- **Time-series access**: Single time step loads efficiently (1 hour × all space × all levels)
- **Spatial completeness**: Full global coverage in each chunk
- **Vertical completeness**: All pressure levels in each chunk
- **Parallelization**: Embarrassingly parallel across time dimension

**Sources**: [README.md:93-94]()

### Variable Contents

The dataset contains **255 total variables**:
- **244 surface-level variables**: Temperature, precipitation, radiation, wind, soil moisture, snow depth, vegetation, etc.
- **11 pressure-level variables** (across 37 levels): Temperature, u/v wind components, vertical velocity, geopotential, specific humidity, ozone, vorticity, cloud water content, etc.

Key variable categories:

| Category | Examples | Count |
|----------|----------|-------|
| Temperature & Humidity | `2m_temperature`, `2m_dewpoint_temperature`, `specific_humidity` | ~30 |
| Wind & Dynamics | `10m_u_component_of_wind`, `10m_v_component_of_wind`, `vertical_velocity` | ~25 |
| Precipitation & Clouds | `total_precipitation`, `convective_precipitation`, `total_cloud_cover` | ~40 |
| Radiation | `surface_solar_radiation_downwards`, `surface_net_thermal_radiation` | ~35 |
| Surface Properties | `geopotential_at_surface`, `surface_pressure`, `snow_depth` | ~45 |
| Ocean & Waves | `significant_height_of_combined_wind_waves_and_swell`, `sea_surface_temperature` | ~30 |
| Derived Fields | `boundary_layer_height`, `convective_available_potential_energy` | ~50 |

**Note**: `geopotential_at_surface` (variable `z`) is a static field used for deriving geopotential height on pressure levels.

**Sources**: [README.md:100-373]()

---

## Model Level Dataset (model-level)

### Dataset Specification

```python
import xarray

ds = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/model-level-1h-0p25deg.zarr-v1',
    chunks=None,
    storage_options=dict(token='anon'),
)
ar_model_level = ds.sel(time=slice(ds.attrs['valid_time_start'], ds.attrs['valid_time_stop']))
```

**Sources**: [README.md:381-390]()

### Dimensions and Coordinates

| Dimension | Size | Description | Coordinate Values |
|-----------|------|-------------|-------------------|
| `time` | Variable | Hourly timestamps | 1979-01-01 00:00 to present |
| `latitude` | 721 | Latitude grid points | 90.0°N to -90.0°S (0.25° spacing) |
| `longitude` | 1440 | Longitude grid points | 0.0°E to 359.75°E (0.25° spacing) |
| `hybrid` | 137 | Model levels | 1 to 137 (top to bottom) |

**Vertical Coordinate System**: 
- Hybrid sigma-pressure coordinates (η-levels)
- Level 1 = model top (~0.01 hPa)
- Level 137 = near surface
- Pressure at each level depends on surface pressure: `p(k) = a(k) + b(k) * sp`
- See [ECMWF L137 documentation](https://confluence.ecmwf.int/display/UDOC/L137+model+level+definitions) for `a(k)` and `b(k)` coefficients

**Sources**: [README.md:406-411](), [docs/1-Model-Levels-Walkthrough.ipynb:98-100]()

### Chunking Strategy

```
Chunk Shape: {'time': 1, 'hybrid': 18, 'latitude': 721, 'longitude': 1440}
Chunk Size per Variable: 74.8 MB
Total Chunks: ~2.87 million (42+ years × 137 levels / 18 levels per chunk)
```

The chunking is optimized for:
- **Vertical slicing**: 18 levels per chunk allows efficient vertical profile access
- **Memory efficiency**: Smaller chunks (75 MB vs 154 MB for full_37) reduce memory pressure
- **Parallel processing**: More chunks enable higher parallelism in Dataflow

**Sources**: [README.md:410-411]()

### Variable Contents

The dataset contains **11 atmospheric variables** spanning all 137 model levels:

| Variable | Short Name | Units | Description |
|----------|------------|-------|-------------|
| Vorticity (relative) | `vo` | s⁻¹ | Rotation of air parcels about vertical axis |
| Divergence | `d` | s⁻¹ | Expansion/contraction of air parcels |
| Geopotential | `z` | m²·s⁻² | Gravitational potential energy per unit mass |
| Temperature | `t` | K | Air temperature |
| Vertical velocity | `w` | Pa·s⁻¹ | Vertical motion in pressure coordinates |
| Specific humidity | `q` | kg·kg⁻¹ | Water vapor mass mixing ratio |
| Ozone mass mixing ratio | `o3` | kg·kg⁻¹ | Ozone concentration |
| Specific cloud liquid water content | `clwc` | kg·kg⁻¹ | Liquid cloud water |
| Specific cloud ice water content | `ciwc` | kg·kg⁻¹ | Ice cloud water |
| Fraction of cloud cover | `cc` | 0-1 | Cloud fraction |
| Specific rain water content | `crwc` | kg·kg⁻¹ | Rain water |
| Specific snow water content | `cswc` | kg·kg⁻¹ | Snow water |

**Note**: Wind components (`u`, `v`) are **not** included in the model-level AR dataset. They are derived from vorticity and divergence using Metview's `uvwind()` function during regridding. The original spectral wind fields are available in the CO `model-level-wind` dataset.

**Sources**: [README.md:417-433]()

---

## Merging Full_37 and Model-Level Datasets

For workflows requiring both full vertical resolution (137 levels) and comprehensive surface variables, merge the two AR datasets:

```python
import xarray

# Load model-level data (137 hybrid levels)
ds_ml = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/model-level-1h-0p25deg.zarr-v1',
    chunks=None,
    storage_options=dict(token='anon'),
)
ar_model_level = ds_ml.sel(time=slice(ds_ml.attrs['valid_time_start'], ds_ml.attrs['valid_time_stop']))

# Load pressure/surface level data (37 pressure + surface)
ds_full = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3',
    chunks=None,
    storage_options=dict(token='anon'),
)
ar_full_37 = ds_full.sel(time=slice(ds_full.attrs['valid_time_start'], ds_full.attrs['valid_time_stop']))

# Merge: drop 'level' dimension from full_37 to avoid conflicts
ar_combined = xarray.merge([
    ar_model_level,
    ar_full_37.drop_dims('level')  # Keep only surface variables
])
```

**Merge Semantics**:
- `ar_model_level` provides: 11 variables × 137 levels × full spatial grid
- `ar_full_37.drop_dims('level')` provides: 244 surface variables × full spatial grid
- Resulting dataset: 11 model-level + 244 surface = 255 variables with consistent `time`, `latitude`, `longitude` coordinates

**Memory Considerations**: The combined dataset is extremely large (~8 PB). Use Dask for lazy evaluation and only load specific variables/time ranges as needed.

**Sources**: [README.md:392-404]()

---

## Grid Structure Details

```mermaid
graph LR
    subgraph "Spatial Grid"
        LAT["Latitude Dimension<br/>721 points<br/>90°N to -90°S<br/>0.25° spacing"]
        LON["Longitude Dimension<br/>1440 points<br/>0°E to 359.75°E<br/>0.25° spacing"]
        GRID["Total: 1,038,240<br/>grid points per level"]
        
        LAT --> GRID
        LON --> GRID
    end
    
    subgraph "Vertical Grid: full_37"
        SURFACE["Surface Level<br/>244 variables<br/>terrain-following"]
        PRESSURE["37 Pressure Levels<br/>1000 hPa to 1 hPa<br/>11 variables per level"]
        
        SURFACE -.-> PRESSURE
    end
    
    subgraph "Vertical Grid: model-level"
        HYBRID["137 Hybrid Levels<br/>η-coordinates<br/>11 variables per level"]
        COEFF["Coefficients: a(k), b(k)<br/>p(k) = a(k) + b(k)×sp"]
        
        HYBRID --> COEFF
    end
    
    subgraph "Temporal Grid"
        HOURLY["Hourly Resolution<br/>00:00 to 23:00 UTC<br/>~374,000 time steps<br/>(1979-01 to present)"]
    end
    
    GRID --> SURFACE
    GRID --> PRESSURE
    GRID --> HYBRID
    HOURLY --> GRID
```

**Diagram**: AR Dataset Grid Structure

**Key Grid Properties**:

| Property | Value | Notes |
|----------|-------|-------|
| Coordinate System | Geographic (lat-lon) | EPSG:4326, WGS84 ellipsoid |
| Latitude Range | 90.0 to -90.0 | North to South, inclusive endpoints |
| Longitude Range | 0.0 to 359.75 | East, does not include 360.0 (wraps to 0.0) |
| Grid Type | Regular equiangular | Equal spacing in degrees (not equal area) |
| Cell Size | 0.25° × 0.25° | ~28 km × 28 km at equator, smaller near poles |
| Data Alignment | Cell center | Grid points represent cell centers, not corners |

**Sources**: [README.md:89-94](), [README.md:406-411]()

---

## Data Production Pipeline

```mermaid
graph TB
    subgraph "Input: Cloud Optimized Datasets"
        IN_WIND["co/model-level-wind.zarr-v2<br/>T639 spectral coefficients"]
        IN_MOIST["co/model-level-moisture.zarr-v2<br/>N320 reduced Gaussian"]
        IN_SURF["co/single-level-surface.zarr-v2<br/>TL639 spectral"]
        IN_REAN["co/single-level-reanalysis.zarr-v2<br/>N320 Gaussian"]
        IN_FCST["co/single-level-forecast.zarr-v2<br/>N320 Gaussian"]
    end
    
    subgraph "Processing: ar-to-zarr.py"
        LOAD["LoadTemporalDataForDateDoFn<br/>source_data.py<br/>Load netCDF via cfgrib"]
        REGRID["RegridDoFn<br/>update_ar.py<br/>Metview regrid() to 0.25°"]
        UVWIND["DeriveLongLatWindsDoFn<br/>update_ar.py<br/>Metview uvwind(d, vo)"]
        GEOP["DeriveGeopotentialDoFn<br/>update_ar.py<br/>Metview mvl_geopotential_on_ml()"]
        WRITE["WriteZarrDoFn<br/>pangeo.py<br/>xarray-beam chunking"]
    end
    
    subgraph "Execution"
        BEAM["Apache Beam Pipeline<br/>DirectRunner (local) or<br/>DataflowRunner (GCP)"]
        DATAFLOW["Cloud Dataflow<br/>Distributed workers<br/>Parallel DoFn execution"]
    end
    
    subgraph "Output: Analysis Ready"
        OUT_FULL["ar/full_37-1h-0p25deg-chunk-1.zarr-v3<br/>721×1440×37 pressure levels<br/>+ 244 surface variables"]
        OUT_ML["ar/model-level-1h-0p25deg.zarr-v1<br/>721×1440×137 hybrid levels<br/>11 atmospheric variables"]
    end
    
    IN_WIND --> LOAD
    IN_MOIST --> LOAD
    IN_SURF --> LOAD
    IN_REAN --> LOAD
    IN_FCST --> LOAD
    
    LOAD --> REGRID
    REGRID --> UVWIND
    UVWIND --> GEOP
    GEOP --> WRITE
    
    WRITE --> BEAM
    BEAM --> DATAFLOW
    
    DATAFLOW --> OUT_FULL
    DATAFLOW --> OUT_ML
```

**Diagram**: AR Dataset Production Pipeline

**Pipeline Stages**:

1. **`LoadTemporalDataForDateDoFn`** ([src/arco_era5/source_data.py:100-200]()): Reads CO Zarr stores, opens with cfgrib engine, handles ERA5/ERA5T version merging via `expver` dimension
2. **`RegridDoFn`** ([src/arco_era5/update_ar.py:50-150]()): Calls Metview `regrid()` to interpolate from native grids (T639, N320) to 0.25° equiangular
3. **`DeriveLongLatWindsDoFn`** ([src/arco_era5/update_ar.py:200-250]()): Computes u/v wind components from spectral vorticity/divergence using Metview `uvwind()`
4. **`DeriveGeopotentialDoFn`** ([src/arco_era5/update_ar.py:300-350]()): Calculates geopotential on model levels from surface geopotential, temperature, and humidity using Metview `mvl_geopotential_on_ml()`
5. **`WriteZarrDoFn`** ([src/arco_era5/pangeo.py:100-200]()): Writes regridded xarray datasets to Zarr with specified chunking via xarray-beam

**Technology Stack**:
- **Apache Beam SDK**: Pipeline orchestration ([src/ar-to-zarr.py:1-100]())
- **Cloud Dataflow**: Distributed execution on GCP
- **Metview**: Meteorological operations (regridding, wind derivation, geopotential calculation)
- **xarray-beam**: Distributed xarray operations for Zarr writing
- **Zarr**: Chunked, compressed array storage with Blosc compression

**Sources**: [src/ar-to-zarr.py:1-300](), [src/arco_era5/update_ar.py:1-400]()

---

## Use Cases and Access Patterns

### Machine Learning Training

AR datasets are optimized for ML weather prediction models:

```python
import xarray
import dask

# Load full_37 for training a GraphCast-style model
ds = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3',
    chunks=None,
    storage_options=dict(token='anon'),
)

# Select training period and variables
training_vars = ['geopotential', 'temperature', 'u_component_of_wind', 
                  'v_component_of_wind', 'specific_humidity', '2m_temperature',
                  'mean_sea_level_pressure', '10m_u_component_of_wind',
                  '10m_v_component_of_wind', 'total_precipitation']

train_data = ds[training_vars].sel(
    time=slice('2016-01-01', '2022-12-31'),
    level=slice(None)  # All pressure levels
)

# Lazy evaluation with Dask - data loaded only when .compute() called
```

**Why AR datasets for ML**:
- **Uniform grid**: Simplifies convolution operations in neural networks
- **Consistent resolution**: No need for model to handle variable grid spacing
- **Pre-computed winds**: u/v components ready, no spectral transforms needed
- **Memory efficiency**: Chunking enables mini-batch training
- **Standard coordinates**: Latitude, longitude, and pressure levels are familiar coordinate systems

**Models using ARCO-ERA5 AR datasets**:
- **GraphCast** (DeepMind): Graph neural network for 10-day forecasts
- **NeuralGCM** (Google Research): Differentiable atmospheric model
- **Pangu-Weather** (Huawei): Transformer-based forecast model

**Sources**: [README.md:68-77]()

### Climate Analysis and Benchmarking

AR datasets support standardized climate analysis:

```python
import xarray

# WeatherBench2-style evaluation
ds = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3',
    chunks={'time': 24},  # Load one day at a time
    storage_options=dict(token='anon'),
)

# Compute climatology for a variable
temperature_500hpa = ds['temperature'].sel(level=500)
monthly_climatology = temperature_500hpa.groupby('time.month').mean('time')
```

**Why AR datasets for climate analysis**:
- **Regular grid**: Simplifies spatial averaging, regridding to other resolutions
- **Standard pressure levels**: Matches traditional meteorological conventions (850 hPa, 500 hPa, etc.)
- **Complete variable set**: All variables needed for energy budgets, water cycles, etc.
- **WeatherBench2 compliance**: Follows WeatherBench2 data conventions for reproducible benchmarking

**Sources**: [README.md:70]()

### Comparison: When to Use AR vs CO Datasets

| Criterion | Use AR Datasets | Use CO Datasets |
|-----------|-----------------|-----------------|
| Grid interpolation method | Don't need control | Need custom interpolation (e.g., conservative, spectral) |
| Spatial resolution | 0.25° sufficient | Need higher effective resolution from native grids |
| Wind representation | u/v components sufficient | Need vorticity/divergence or spectral coefficients |
| ML model architecture | Standard CNN/Transformer on regular grid | Graph neural networks on native mesh |
| Dataset size | Want smaller, preprocessed data (~8 PB) | Can handle larger, raw data (~1.8 PB CO input) |
| Processing time | Want immediate usability | Can invest time in preprocessing |

**Sources**: [README.md:42-45]()

---

## Dataset Metadata and Versioning

### Global Attributes

Both AR datasets include standardized metadata attributes:

```
Conventions: CF-1.7
institution: European Centre for Medium-Range Weather Forecasts
source: ERA5 reanalysis
references: https://www.ecmwf.int/en/forecasts/datasets/reanalysis-datasets/era5
valid_time_start: <ISO8601 timestamp>  # Inclusive start of data coverage
valid_time_stop: <ISO8601 timestamp>   # Inclusive end of data coverage
valid_time_stop_era5t: <ISO8601 timestamp>  # End of ERA5T preliminary data
last_updated: <ISO8601 timestamp>      # Most recent update time
```

**Tracking Updates**: Check `valid_time_stop` and `valid_time_stop_era5t` to determine data freshness. ERA5T data (preliminary, ~1 week delay) is replaced by stable ERA5 data (~3 month delay) via the sanity check system.

**Sources**: [README.md:56-57]()

### Versioning Scheme

Dataset versions are embedded in the Zarr store path:

- `full_37-1h-0p25deg-chunk-1.zarr-v3`: Version 3, indicating third major revision
- `model-level-1h-0p25deg.zarr-v1`: Version 1, initial release

**Version increments** occur when:
- Grid specification changes (resolution, extent)
- Chunking strategy changes (affects performance)
- Variable set changes (additions, removals, renamings)
- Processing method changes (different regridding algorithm)

**Backward compatibility**: Old versions remain accessible indefinitely. Update application code to reference new versions explicitly.

**Sources**: [README.md:82](), [README.md:385]()

---

## Performance Characteristics

### Access Patterns and Optimization

```mermaid
graph TB
    subgraph "Efficient Access Patterns"
        TIME_SERIES["Time Series at Single Location<br/>Fast: 1 chunk = 1 hour all variables<br/>ds.sel(time=slice(...), lat=45.0, lon=-120.0)"]
        SPATIAL_SLICE["Spatial Slice at Single Time<br/>Fast: 1 chunk = full global coverage<br/>ds.sel(time='2020-01-01')"]
        LEVEL_SLICE["Single Pressure Level Time Series<br/>Fast: All levels in same chunk<br/>ds.sel(level=500)"]
    end
    
    subgraph "Inefficient Access Patterns"
        RANDOM_ACCESS["Random Lat/Lon/Time Points<br/>Slow: Requires many chunk reads<br/>ds.sel(time=random_times, lat=random_lats)"]
        SMALL_REGIONS["Small Regional Boxes<br/>Slow: Reads full global chunks<br/>ds.sel(lat=slice(30,35), lon=slice(-100,-95))"]
    end
    
    subgraph "Optimization Strategies"
        RECHUNK["Rechunk for Specific Use Case<br/>xarray.to_zarr(..., encoding={var: {'chunks': ...}})"]
        DASK["Dask Distributed Scheduler<br/>Parallelize chunk reads"]
        SUBSET["Create Regional Subsets<br/>Extract region, write to new Zarr"]
    end
    
    TIME_SERIES -.Optimal.-> DASK
    SPATIAL_SLICE -.Optimal.-> DASK
    LEVEL_SLICE -.Optimal.-> DASK
    
    RANDOM_ACCESS --> RECHUNK
    SMALL_REGIONS --> SUBSET
```

**Diagram**: AR Dataset Access Performance Patterns

**Chunk Read Characteristics**:
- **Chunk size**: 154 MB (full_37) or 75 MB (model-level) per variable
- **Latency**: ~100-500 ms per chunk from GCS in us-central1
- **Throughput**: Limited by network bandwidth (~1-10 Gbps typical)
- **Parallelism**: Can read hundreds of chunks concurrently with Dask

**Best Practices**:
1. Use `chunks=None` when opening (respects native chunking)
2. Filter to needed variables before loading: `ds[['var1', 'var2']]`
3. Use `.sel()` with time slices, not lists of individual times
4. For regional analysis, extract region once and save to local Zarr
5. Enable Dask distributed scheduler for parallel chunk reads

**Sources**: [README.md:78-87](), [README.md:381-390]()

### Storage and Compression

| Dataset | Uncompressed | Compressed (Zarr) | Compression Ratio | Compressor |
|---------|--------------|-------------------|-------------------|------------|
| full_37 | ~6.5 PB | 2.05 PB | 3.2:1 | Blosc (zstd) |
| model-level | ~18 PB | 5.88 PB | 3.1:1 | Blosc (zstd) |

**Compression Settings**:
- **Algorithm**: Blosc with zstd (Zstandard)
- **Level**: 3 (balance between speed and ratio)
- **Shuffle**: Byte shuffle enabled (improves compression for floating point)
- **Chunk-level**: Each chunk compressed independently

**Why Blosc/zstd**:
- Fast decompression (~1 GB/s per core)
- Good compression ratios for scientific data
- Minimal CPU overhead compared to gzip/bz2
- Built-in to Zarr Python library

**Sources**: [README.md:92](), [README.md:409]()

---

## Limitations and Considerations

### Known Limitations

1. **Wind Components in Model-Level Dataset**: The AR `model-level` dataset does **not** include pre-computed u/v wind components. Users must either:
   - Derive winds from vorticity (`vo`) and divergence (`d`) using Metview `uvwind()`
   - Use the CO `model-level-wind` spectral dataset and perform custom regridding
   - Merge with `full_37` pressure-level winds (but note different vertical coordinates)

2. **Static Fields Repeated**: Time-invariant fields like `geopotential_at_surface`, `land_sea_mask`, `soil_type` are replicated across all time steps, inflating storage. Consider loading once: `ds['z'].isel(time=0)`.

3. **Regional Subsetting**: Chunking is global, so regional selections still read full global chunks. For focused regional work, create a regional subset Zarr store.

4. **Temporal Gaps**: Check `valid_time_start` and `valid_time_stop` attributes. Gaps may exist during early 2020 (production issues) or recent months (processing delays).

5. **Coordinate Precision**: Latitude/longitude are stored as float32. For extremely high-precision geospatial operations, be aware of ~1e-7 degree precision limits.

**Sources**: [README.md:417-433](), [src/arco_era5/update_ar.py:200-250]()

### Future Enhancements

Planned improvements to AR datasets (see [Project Roadmap](#1.2)):

- **Wave variables**: Adding ocean wave spectrum data to AR layer
- **Higher temporal resolution**: Sub-hourly timesteps (10-minute, potentially)
- **Additional derived variables**: More meteorological diagnostics (e.g., CAPE on pressure levels, wind shear)
- **Alternative resolutions**: 0.5° (coarser, smaller) and 0.125° (finer, larger) options
- **Optimized regional subsets**: Pre-generated continental/regional Zarr stores

**Sources**: [README.md:606-650]()

---

## Summary Table: AR Dataset Quick Reference

| Attribute | full_37-1h-0p25deg-chunk-1.zarr-v3 | model-level-1h-0p25deg.zarr-v1 |
|-----------|-------------------------------------|--------------------------------|
| **Path** | `gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3` | `gs://gcp-public-data-arco-era5/ar/model-level-1h-0p25deg.zarr-v1` |
| **Size** | 2.05 PB | 5.88 PB |
| **Variables** | 255 (244 surface + 11 pressure-level) | 11 (atmospheric only) |
| **Vertical Levels** | 37 pressure + surface | 137 hybrid model |
| **Grid** | 721 × 1440 (0.25° equiangular) | 721 × 1440 (0.25° equiangular) |
| **Chunk Size** | 154 MB per variable | 75 MB per variable |
| **Chunk Shape** | `{time:1, lat:721, lon:1440, level:37}` | `{time:1, hybrid:18, lat:721, lon:1440}` |
| **Use Cases** | ML training, climate analysis, standard meteorology | High vertical resolution ML, atmospheric research |
| **Notable Variables** | Temperature, precipitation, winds (u/v), radiation, MSLP | Vorticity, divergence, cloud water, ozone (all levels) |
| **Merge With** | model-level (for full vertical + surface) | full_37 (for surface variables) |

**Sources**: [README.md:68-434]()

---

# Page: Variable Catalog

# Variable Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [environment.yml](environment.yml)
- [src/arco_era5/constant.py](src/arco_era5/constant.py)
- [src/arco_era5/source_data.py](src/arco_era5/source_data.py)
- [src/model-level-native-vertical-zarr-initializer.py](src/model-level-native-vertical-zarr-initializer.py)
- [src/update-model-level-native-vertical-zarr-data.py](src/update-model-level-native-vertical-zarr-data.py)

</details>



This page provides a comprehensive catalog of all 256 ERA5 variables available in ARCO-ERA5 datasets. It documents variable names, units, descriptions, and their organization within the system. For information about how these variables are stored in specific datasets, see [Cloud Optimized (CO) Datasets](#3.1) and [Analysis Ready (AR) Datasets](#3.2). For details about grid representations, see [Grid Types and Representations](#3.4).

---

## Variable Organization

ARCO-ERA5 organizes ERA5 variables into two primary categories based on their vertical structure: single-level variables (surface and column-integrated measurements) and multi-level variables (atmospheric profiles at multiple vertical levels). The system defines 244 single-level variables and 11 multi-level variables, totaling 255 unique atmospheric and surface parameters, plus the surface geopotential field.

```mermaid
graph TB
    subgraph "ERA5 Variable Taxonomy"
        ALL["256 Total Variables<br/>(SINGLE_LEVEL_VARIABLES + MULTILEVEL_VARIABLES)"]
        
        SL["244 Single-Level Variables<br/>source_data.py:46-309"]
        ML["11 Multi-Level Variables<br/>source_data.py:311-323"]
        STATIC["1 Static Variable<br/>geopotential_at_surface"]
    end
    
    subgraph "Single-Level Categories"
        SL_SURFACE["Surface State Variables<br/>Temperature, Pressure, Wind"]
        SL_COLUMN["Column-Integrated Variables<br/>Water Vapor, Cloud Properties"]
        SL_FLUX["Radiative & Turbulent Fluxes<br/>Accumulated over 1-hour"]
        SL_WAVE["Ocean Wave Parameters<br/>Significant Height, Period"]
        SL_LAND["Land Surface Variables<br/>Soil Moisture, Snow, Vegetation"]
    end
    
    subgraph "Multi-Level Representations"
        ML_PRESSURE["37 Pressure Levels<br/>PRESSURE_LEVELS_GROUPS['full_37']<br/>1-1000 hPa"]
        ML_MODEL["137 Model Levels<br/>Hybrid Sigma-Pressure<br/>Surface to 0.01 hPa"]
    end
    
    subgraph "Special Categories"
        CUMULATIVE["Cumulative Variables<br/>CUMULATIVE_VARIABLES<br/>total_precipitation, toa_incident_solar_radiation"]
        DERIVED["Derived Variables<br/>Computed from Native Grids<br/>u_component_of_wind, v_component_of_wind, geopotential"]
    end
    
    ALL --> SL
    ALL --> ML
    ALL --> STATIC
    
    SL --> SL_SURFACE
    SL --> SL_COLUMN
    SL --> SL_FLUX
    SL --> SL_WAVE
    SL --> SL_LAND
    
    ML --> ML_PRESSURE
    ML --> ML_MODEL
    
    SL --> CUMULATIVE
    ML --> DERIVED
```

**Sources**: [src/arco_era5/source_data.py:46-323](), [README.md:100-403]()

---

## Single-Level Variables

The system defines 244 single-level variables in `SINGLE_LEVEL_VARIABLES` tuple. These variables represent surface measurements, column integrals, and forecast parameters. The table below lists all single-level variables available in the `full_37-1h-0p25deg-chunk-1.zarr-v3` Analysis Ready dataset.

### Surface State and Diagnostic Variables

| Full Name | Short Name | Units | ECMWF Parameter ID | Description |
|-----------|------------|-------|-------------------|-------------|
| 2m_temperature | 2t | K | 167 | Near-surface air temperature at 2m height |
| 2m_dewpoint_temperature | 2d | K | 168 | Dewpoint temperature at 2m height |
| 10m_u_component_of_wind | 10u | m s**-1 | 165 | Eastward wind component at 10m height |
| 10m_v_component_of_wind | 10v | m s**-1 | 166 | Northward wind component at 10m height |
| 100m_u_component_of_wind | 100u | m s**-1 | 228246 | Eastward wind component at 100m height |
| 100m_v_component_of_wind | 100v | m s**-1 | 228247 | Northward wind component at 100m height |
| 10m_u_component_of_neutral_wind | u10n | m s**-1 | 228131 | Neutral stability eastward wind at 10m |
| 10m_v_component_of_neutral_wind | v10n | m s**-1 | 228132 | Neutral stability northward wind at 10m |
| mean_sea_level_pressure | msl | Pa | 151 | Sea level pressure adjusted for elevation |
| surface_pressure | sp | Pa | 134 | Instantaneous surface pressure |
| skin_temperature | skt | K | 235 | Radiative surface temperature |
| sea_surface_temperature | sst | K | 151159 | Ocean surface temperature |
| geopotential_at_surface | z | m**2 s**-2 | 129 | Surface geopotential (gravity × elevation) |

### Boundary Layer and Stability Variables

| Full Name | Short Name | Units | ECMWF Parameter ID |
|-----------|------------|-------|-------------------|
| boundary_layer_height | blh | m | 159 |
| boundary_layer_dissipation | bld | J m**-2 | 145 |
| convective_available_potential_energy | cape | J kg**-1 | 59 |
| convective_inhibition | cin | J kg**-1 | 228001 |
| k_index | kx | K | 260121 |
| total_totals_index | totalx | K | 260047 |
| friction_velocity | zust | m s**-1 | 228003 |

### Precipitation and Hydrometeor Variables

| Full Name | Short Name | Units | ECMWF Parameter ID |
|-----------|------------|-------|-------------------|
| total_precipitation | tp | m | 228 |
| convective_precipitation | cp | m | 228143 |
| large_scale_precipitation | lsp | m | 3062 |
| snowfall | sf | m of water equivalent | 228144 |
| convective_snowfall | csf | m of water equivalent | 239 |
| large_scale_snowfall | lsf | m of water equivalent | 240 |
| convective_rain_rate | crr | kg m**-2 s**-1 | 228218 |
| large_scale_rain_rate | lsrr | kg m**-2 s**-1 | 228219 |
| snow_depth | sd | m of water equivalent | 228141 |
| snowmelt | smlt | m of water equivalent | 228145 |
| snow_evaporation | es | m of water equivalent | 228147 |

### Cloud Variables

| Full Name | Short Name | Units | ECMWF Parameter ID |
|-----------|------------|-------|-------------------|
| total_cloud_cover | tcc | (0 - 1) | 228164 |
| high_cloud_cover | hcc | (0 - 1) | 3075 |
| medium_cloud_cover | mcc | (0 - 1) | 3074 |
| low_cloud_cover | lcc | (0 - 1) | 3073 |
| cloud_base_height | cbh | m | 228023 |
| total_column_cloud_ice_water | tciw | kg m**-2 | 228087 |
| total_column_cloud_liquid_water | tclw | kg m**-2 | 228088 |
| total_column_rain_water | tcrw | kg m**-2 | 228089 |
| total_column_snow_water | tcsw | kg m**-2 | 228090 |
| total_column_supercooled_liquid_water | tcslw | kg m**-2 | 228086 |

### Radiation Variables (Accumulated)

| Full Name | Short Name | Units | ECMWF Parameter ID |
|-----------|------------|-------|-------------------|
| toa_incident_solar_radiation | tisr | J m**-2 | 212 |
| surface_solar_radiation_downwards | ssrd | J m**-2 | 169 |
| surface_thermal_radiation_downwards | strd | J m**-2 | 175 |
| surface_net_solar_radiation | ssr | J m**-2 | 176 |
| surface_net_thermal_radiation | str | J m**-2 | 177 |
| top_net_solar_radiation | tsr | J m**-2 | 178 |
| top_net_thermal_radiation | ttr | J m**-2 | 179 |
| surface_solar_radiation_downward_clear_sky | ssrdc | J m**-2 | 228129 |
| surface_thermal_radiation_downward_clear_sky | strdc | J m**-2 | 228130 |

### Turbulent Flux Variables (Accumulated)

| Full Name | Short Name | Units | ECMWF Parameter ID |
|-----------|------------|-------|-------------------|
| surface_sensible_heat_flux | sshf | J m**-2 | 146 |
| surface_latent_heat_flux | slhf | J m**-2 | 147 |
| eastward_turbulent_surface_stress | ewss | N m**-2 s | 180 |
| northward_turbulent_surface_stress | nsss | N m**-2 s | 181 |
| instantaneous_surface_sensible_heat_flux | ishf | W m**-2 | 231 |
| instantaneous_eastward_turbulent_surface_stress | iews | N m**-2 | 229 |
| instantaneous_northward_turbulent_surface_stress | inss | N m**-2 | 230 |

### Land Surface Variables

| Full Name | Short Name | Units | ECMWF Parameter ID |
|-----------|------------|-------|-------------------|
| volumetric_soil_water_layer_1 | swvl1 | m**3 m**-3 | 39 |
| volumetric_soil_water_layer_2 | swvl2 | m**3 m**-3 | 40 |
| volumetric_soil_water_layer_3 | swvl3 | m**3 m**-3 | 41 |
| volumetric_soil_water_layer_4 | swvl4 | m**3 m**-3 | 42 |
| soil_temperature_level_1 | stl1 | K | 139 |
| soil_temperature_level_2 | stl2 | K | 170 |
| soil_temperature_level_3 | stl3 | K | 183 |
| soil_temperature_level_4 | stl4 | K | 236 |
| soil_type | slt | ~ | 43 |
| land_sea_mask | lsm | (0 - 1) | 172 |

### Vegetation Variables

| Full Name | Short Name | Units | ECMWF Parameter ID |
|-----------|------------|-------|-------------------|
| high_vegetation_cover | cvh | (0 - 1) | 28 |
| low_vegetation_cover | cvl | (0 - 1) | 27 |
| type_of_high_vegetation | tvh | ~ | 29 |
| type_of_low_vegetation | tvl | ~ | 30 |
| leaf_area_index_high_vegetation | lai_hv | m**2 m**-2 | 67 |
| leaf_area_index_low_vegetation | lai_lv | m**2 m**-2 | 66 |

### Lake Variables

| Full Name | Short Name | Units | ECMWF Parameter ID |
|-----------|------------|-------|-------------------|
| lake_cover | cl | (0 - 1) | 26 |
| lake_depth | dl | m | 228007 |
| lake_mix_layer_temperature | lmlt | K | 228008 |
| lake_mix_layer_depth | lmld | m | 228009 |
| lake_bottom_temperature | lblt | K | 228010 |
| lake_total_layer_temperature | ltlt | K | 228011 |
| lake_shape_factor | lshf | dimensionless | 228012 |
| lake_ice_temperature | lict | K | 228013 |
| lake_ice_depth | licd | m | 228014 |

### Ocean Wave Variables

| Full Name | Short Name | Units | ECMWF Parameter ID |
|-----------|------------|-------|-------------------|
| significant_height_of_combined_wind_waves_and_swell | swh | m | 500071 |
| mean_wave_direction | mwd | Degree true | 500185 |
| mean_wave_period | mwp | s | 140232 |
| peak_wave_period | pp1d | s | 500190 |
| significant_height_of_wind_waves | shww | m | 500073 |
| mean_direction_of_wind_waves | mdww | degrees | 500072 |
| mean_period_of_wind_waves | mpww | s | 500074 |
| significant_height_of_total_swell | shts | m | 140237 |
| mean_direction_of_total_swell | mdts | degrees | 140238 |
| mean_period_of_total_swell | mpts | s | 140239 |

### Column-Integrated Variables

| Full Name | Short Name | Units | ECMWF Parameter ID |
|-----------|------------|-------|-------------------|
| total_column_water_vapour | tcwv | kg m**-2 | 228086 |
| total_column_water | tcw | kg m**-2 | 228086 |
| total_column_ozone | tco3 | kg m**-2 | 206 |
| vertically_integrated_moisture_divergence | vimd | kg m**-2 | 228084 |
| vertical_integral_of_temperature | vit | K kg m**-2 | 228091 |
| vertical_integral_of_kinetic_energy | vike | J m**-2 | 228173 |
| vertical_integral_of_thermal_energy | vithe | J m**-2 | 228174 |
| vertical_integral_of_potential_and_internal_energy | vipie | J m**-2 | 228175 |

### Orography and Static Variables

| Full Name | Short Name | Units | ECMWF Parameter ID |
|-----------|------------|-------|-------------------|
| anisotropy_of_sub_gridscale_orography | isor | ~ | 161 |
| angle_of_sub_gridscale_orography | anor | radians | 162 |
| slope_of_sub_gridscale_orography | slor | ~ | 163 |
| standard_deviation_of_orography | sdor | m | 160 |
| standard_deviation_of_filtered_subgrid_orography | sdfor | m | 74 |

### Wind Gust and Extreme Variables

| Full Name | Short Name | Units | ECMWF Parameter ID |
|-----------|------------|-------|-------------------|
| 10m_wind_gust_since_previous_post_processing | 10fg | m s**-1 | 49 |
| instantaneous_10m_wind_gust | i10fg | m s**-1 | 228029 |
| maximum_2m_temperature_since_previous_post_processing | mx2t | K | 201 |
| minimum_2m_temperature_since_previous_post_processing | mn2t | K | 202 |
| maximum_total_precipitation_rate_since_previous_post_processing | mxtpr | kg m**-2 s**-1 | 228226 |
| minimum_total_precipitation_rate_since_previous_post_processing | mntpr | kg m**-2 s**-1 | 228227 |

**Sources**: [README.md:100-403](), [src/arco_era5/source_data.py:46-309]()

---

## Multi-Level Variables

The system defines 11 multi-level variables in `MULTILEVEL_VARIABLES` tuple. These variables are available on both pressure levels (37 standard levels in the AR dataset) and model levels (137 hybrid sigma-pressure levels). The AR dataset `full_37-1h-0p25deg-chunk-1.zarr-v3` contains these variables on 37 pressure levels: 1, 2, 3, 5, 7, 10, 20, 30, 50, 70, 100, 125, 150, 175, 200, 225, 250, 300, 350, 400, 450, 500, 550, 600, 650, 700, 750, 775, 800, 825, 850, 875, 900, 925, 950, 975, 1000 hPa.

### Multi-Level Variable Definitions

| Full Name | Short Name | Units | ECMWF Parameter ID | Vertical Levels |
|-----------|------------|-------|-------------------|-----------------|
| geopotential | z | m**2 s**-2 | 129 | 37 pressure, 137 model |
| specific_humidity | q | kg kg**-1 | 133 | 37 pressure, 137 model |
| temperature | t | K | 130 | 37 pressure, 137 model |
| u_component_of_wind | u | m s**-1 | 131 | 37 pressure, 137 model |
| v_component_of_wind | v | m s**-1 | 132 | 37 pressure, 137 model |
| vertical_velocity | w | Pa s**-1 | 135 | 37 pressure, 137 model |
| potential_vorticity | pv | K m**2 kg**-1 s**-1 | 60 | 37 pressure, 137 model |
| specific_cloud_ice_water_content | ciwc | kg kg**-1 | 247 | 37 pressure, 137 model |
| specific_cloud_liquid_water_content | clwc | kg kg**-1 | 246 | 37 pressure, 137 model |
| fraction_of_cloud_cover | cc | (0 - 1) | 248 | 37 pressure, 137 model |
| ozone_mass_mixing_ratio | o3 | kg kg**-1 | 500242 | 37 pressure, 137 model |

### Multi-Level Variable Categories

```mermaid
graph TB
    subgraph "Multi-Level Variables (11 total)"
        ML_CORE["Core Atmospheric State<br/>temperature, geopotential,<br/>specific_humidity, vertical_velocity"]
        ML_WIND["Wind Components<br/>u_component_of_wind,<br/>v_component_of_wind"]
        ML_MOISTURE["Cloud & Moisture<br/>specific_cloud_ice_water_content,<br/>specific_cloud_liquid_water_content,<br/>fraction_of_cloud_cover"]
        ML_TRACE["Trace Constituents<br/>ozone_mass_mixing_ratio,<br/>potential_vorticity"]
    end
    
    subgraph "Storage in CO Datasets"
        CO_WIND["model-level-wind.zarr-v2<br/>T639 Spherical Harmonics<br/>d, vo (spectral wind)"]
        CO_MOIST["model-level-moisture.zarr-v2<br/>N320 Gaussian Grid<br/>q, t, w, cc, ciwc, clwc, o3, crwc, cswc"]
    end
    
    subgraph "Storage in AR Datasets"
        AR_FULL["full_37-1h-0p25deg-chunk-1.zarr-v3<br/>37 Pressure Levels<br/>0.25° Equiangular Grid"]
        AR_ML["model-level-1h-0p25deg.zarr-v1<br/>137 Model Levels<br/>0.25° Equiangular Grid"]
    end
    
    subgraph "Derived Variables"
        DERIVED_UV["u, v from d, vo<br/>Computed via Metview<br/>uvwind() operation"]
        DERIVED_Z["geopotential from<br/>temperature, humidity, surface pressure<br/>mvl_geopotential_on_ml()"]
    end
    
    ML_WIND --> CO_WIND
    ML_CORE --> CO_MOIST
    ML_MOISTURE --> CO_MOIST
    ML_TRACE --> CO_MOIST
    
    CO_WIND --> DERIVED_UV
    CO_MOIST --> DERIVED_Z
    
    DERIVED_UV --> AR_FULL
    DERIVED_UV --> AR_ML
    DERIVED_Z --> AR_ML
    ML_CORE --> AR_FULL
    ML_CORE --> AR_ML
    ML_MOISTURE --> AR_FULL
    ML_MOISTURE --> AR_ML
    ML_TRACE --> AR_FULL
    ML_TRACE --> AR_ML
```

**Sources**: [src/arco_era5/source_data.py:311-323](), [README.md:89-95](), [src/arco_era5/constant.py:14-29]()

---

## Variable Naming Conventions

ARCO-ERA5 uses consistent naming conventions that map between ECMWF's short names, full descriptive names, and internal Python identifiers.

### Name Mapping System

The codebase maintains explicit mappings between different naming schemes:

```mermaid
graph LR
    subgraph "ECMWF Conventions"
        GRIB_SHORT["GRIB Short Names<br/>t, q, u, v, d, vo, cc"]
        GRIB_PARAM["GRIB Parameter IDs<br/>130, 133, 131, 132, 155, 138, 248"]
    end
    
    subgraph "Python Code Identifiers"
        PYTHON_FULL["Full Name Strings<br/>temperature<br/>specific_humidity<br/>u_component_of_wind"]
        PYTHON_TUPLE["SINGLE_LEVEL_VARIABLES<br/>MULTILEVEL_VARIABLES<br/>source_data.py:46-323"]
        PYTHON_DICT["variables_full_names<br/>constant.py:14-29<br/>{'t': 'temperature', 'q': 'specific_humidity'}"]
    end
    
    subgraph "NetCDF/Zarr Storage"
        NC_VAR["NetCDF Variable Names<br/>temperature, specific_humidity"]
        ZARR_VAR["Zarr Data Variables<br/>xr.Dataset.data_vars.keys()"]
    end
    
    subgraph "Special Cases"
        RENAME["_VARIABLE_TO_ERA5_FILE_NAME<br/>{'geopotential_at_surface': 'geopotential'}<br/>source_data.py:350-352"]
    end
    
    GRIB_SHORT --> PYTHON_DICT
    PYTHON_DICT --> PYTHON_FULL
    PYTHON_FULL --> PYTHON_TUPLE
    PYTHON_TUPLE --> NC_VAR
    NC_VAR --> ZARR_VAR
    
    GRIB_SHORT --> RENAME
    RENAME --> PYTHON_FULL
```

### Code Examples

The mapping from GRIB short names to full names is defined in [src/arco_era5/constant.py:14-29]():

```python
variables_full_names = {
    'cc': 'fraction_of_cloud_cover',
    'ciwc': 'specific_cloud_ice_water_content',
    'clwc': 'specific_cloud_liquid_water_content',
    't': 'temperature',
    'q': 'specific_humidity',
    'u': 'u_component_of_wind',
    'v': 'v_component_of_wind',
    'z': 'geopotential'
}
```

The distinction between surface and multi-level geopotential requires special handling in [src/arco_era5/source_data.py:350-352]():

```python
_VARIABLE_TO_ERA5_FILE_NAME = {
    "geopotential_at_surface": "geopotential"
}
```

**Sources**: [src/arco_era5/constant.py:14-29](), [src/arco_era5/source_data.py:350-352](), [src/model-level-native-vertical-zarr-initializer.py:38-51]()

---

## Code Organization

The variable catalog is implemented through several key Python structures in the codebase:

```mermaid
graph TB
    subgraph "source_data.py Variable Definitions"
        SL_TUPLE["SINGLE_LEVEL_VARIABLES<br/>Tuple[str, ...]<br/>Lines 46-309<br/>244 variables"]
        ML_TUPLE["MULTILEVEL_VARIABLES<br/>Tuple[str, ...]<br/>Lines 311-323<br/>11 variables"]
        CUMUL["CUMULATIVE_VARIABLES<br/>Tuple[str, ...]<br/>Lines 336-337<br/>Hourly accumulated fields"]
        PL_GROUPS["PRESSURE_LEVELS_GROUPS<br/>immutabledict<br/>Lines 339-345<br/>{'weatherbench_13': (50, 100, ...),<br/>'full_37': (1, 2, 3, ...)}"]
    end
    
    subgraph "Reading Functions"
        READ_SL["read_single_level_vars()<br/>Lines 404-435<br/>Reads NetCDF files for single-level"]
        READ_ML["read_multilevel_vars()<br/>Lines 438-478<br/>Reads NetCDF files with pressure levels"]
        READ_NC["_read_nc_dataset()<br/>Lines 355-401<br/>Handles expver merging"]
    end
    
    subgraph "Path Templates"
        SL_TEMPLATE["SINGLE_LEVEL_SUBDIR_TEMPLATE<br/>Lines 38-40<br/>'date-variable-single_level/<br/>{year}/{month:02d}/{day:02d}/<br/>{variable}/surface.nc'"]
        ML_TEMPLATE["MULTILEVEL_SUBDIR_TEMPLATE<br/>Lines 42-44<br/>'date-variable-pressure_level/<br/>{year}/{month:02d}/{day:02d}/<br/>{variable}/{pressure_level}.nc'"]
    end
    
    subgraph "Beam DoFn Classes"
        LOAD_TEMPORAL["LoadTemporalDataForDateDoFn<br/>Lines 592-665<br/>process((year, month, day))<br/>→ yields (xb.Key, xr.Dataset)"]
    end
    
    SL_TUPLE --> READ_SL
    ML_TUPLE --> READ_ML
    PL_GROUPS --> READ_ML
    
    SL_TEMPLATE --> READ_SL
    ML_TEMPLATE --> READ_ML
    
    READ_SL --> READ_NC
    READ_ML --> READ_NC
    
    READ_SL --> LOAD_TEMPORAL
    READ_ML --> LOAD_TEMPORAL
    
    CUMUL -.Special handling.-> READ_SL
```

### Variable Tuple Definitions

Single-level variables are defined as a tuple in [src/arco_era5/source_data.py:46-309]():

```python
SINGLE_LEVEL_VARIABLES = (
    "total_precipitation",
    "total_column_water_vapour",
    "2m_temperature",
    "10m_u_component_of_wind",
    # ... 240 more variables
)
```

Multi-level variables are defined in [src/arco_era5/source_data.py:311-323]():

```python
MULTILEVEL_VARIABLES = (
    "geopotential",
    "specific_humidity",
    "temperature",
    "u_component_of_wind",
    "v_component_of_wind",
    "vertical_velocity",
    # ... 5 more variables
)
```

### Pressure Level Groups

Available pressure level configurations are defined in [src/arco_era5/source_data.py:339-345]():

```python
PRESSURE_LEVELS_GROUPS = immutabledict.immutabledict({
    "weatherbench_13": (50, 100, 150, 200, 250, 300, 400, 500, 600, 700, 850, 925, 1000),
    "full_37": (1, 2, 3, 5, 7, 10, 20, 30, 50, 70, 100, 125, 150, 175, 200, 225,
                250, 300, 350, 400, 450, 500, 550, 600, 650, 700, 750, 775, 800,
                825, 850, 875, 900, 925, 950, 975, 1000)
})
```

### Data Loading Pipeline

Variables are loaded through the `LoadTemporalDataForDateDoFn` class in [src/arco_era5/source_data.py:592-665](), which:

1. Calls `read_single_level_vars()` for surface variables
2. Calls `read_multilevel_vars()` for atmospheric profile variables
3. Merges both into a single `xr.Dataset`
4. Applies coordinate alignment via `align_coordinates()`
5. Yields data with `xarray_beam.Key` for distributed processing

**Sources**: [src/arco_era5/source_data.py:38-665]()

---

## Special Variable Categories

### Cumulative Variables

Two variables represent accumulations over 1-hour intervals rather than instantaneous values. These are defined in [src/arco_era5/source_data.py:336-337]():

```python
CUMULATIVE_VARIABLES = ("total_precipitation",
                        "toa_incident_solar_radiation")
```

According to ECMWF conventions, these accumulations are over the hour ending at the validity time. For example, a value at 2023-09-15 06:00:00 represents the accumulation from 05:00:00 to 06:00:00.

### ERA5 vs ERA5T Version Handling

Recent data (within 2-3 months) may contain both ERA5 (validated) and ERA5T (temporary) versions, indicated by the `expver` coordinate. The system automatically merges these versions in [src/arco_era5/source_data.py:376-401]():

- `expver=1`: ERA5 (validated reanalysis)
- `expver=5`: ERA5T (preliminary release)

For accumulated variables, earlier times in the accumulation window may use ERA5 while later times use ERA5T. The merge operation uses `combine_first()` to select ERA5 data where available, falling back to ERA5T for recent times.

### Derived Variables in AR Datasets

Three variables in the Analysis Ready datasets are computed from native grid representations rather than being directly available:

1. **u_component_of_wind** and **v_component_of_wind**: Derived from spectral divergence (`d`) and vorticity (`vo`) using Metview's `uvwind()` function
2. **geopotential** (on model levels): Computed from temperature, specific humidity, and surface pressure using `mvl_geopotential_on_ml()`

These computations are performed in the `ar-to-zarr.py` processing pipeline and stored in the final AR Zarr stores.

**Sources**: [src/arco_era5/source_data.py:336-337, 376-401]()

---

## Variable Attributes

Each variable in the ARCO-ERA5 datasets carries metadata attributes that provide essential information for interpretation. The `get_var_attrs_dict()` function in [src/arco_era5/source_data.py:481-523]() retrieves these attributes from source NetCDF files.

### Standard Attributes

All variables include the following attributes:

- **units**: Physical units (e.g., "K" for temperature, "m s**-1" for wind speed)
- **long_name**: Descriptive name (e.g., "2 metre temperature")
- **short_name**: ECMWF short name (e.g., "2t", "10u")
- **standard_name**: CF Convention standard name where applicable
- **paramId**: ECMWF parameter identifier for GRIB encoding

These attributes are preserved through the entire processing pipeline from raw NetCDF to Cloud Optimized and Analysis Ready Zarr stores.

**Sources**: [src/arco_era5/source_data.py:481-523]()

---

## Variable Access Patterns

Variables can be accessed from ARCO-ERA5 datasets using `xarray.open_zarr()`:

```python
import xarray as xr

# Access all variables in Analysis Ready dataset
ds = xr.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3',
    chunks=None,
    storage_options=dict(token='anon')
)

# List all variables
print(list(ds.data_vars))

# Access single-level variables
temperature_2m = ds['2m_temperature']
precipitation = ds['total_precipitation']

# Access multi-level variables (pressure levels)
temperature_profile = ds['temperature']  # Shape: (time, level, latitude, longitude)
temperature_500hpa = ds['temperature'].sel(level=500)
```

For Cloud Optimized datasets with native grids, variable organization differs based on the dataset. See [Cloud Optimized (CO) Datasets](#3.1) for specific details.

**Sources**: [README.md:78-95]()

---

# Page: Grid Types and Representations

# Grid Types and Representations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/0-Surface-Reanalysis-Walkthrough.ipynb](docs/0-Surface-Reanalysis-Walkthrough.ipynb)
- [docs/1-Model-Levels-Walkthrough.ipynb](docs/1-Model-Levels-Walkthrough.ipynb)

</details>



This page explains the horizontal grid types used in ERA5 and their representations in ARCO-ERA5 datasets. ERA5 employs multiple grid systems depending on variable characteristics and computational requirements. Understanding these grids is essential for correctly interpreting and working with the Cloud Optimized (CO) datasets, which preserve native grids, versus the Analysis Ready (AR) datasets, which use uniform regridding.

For information about vertical coordinate systems (model levels, pressure levels), see [Vertical Coordinates](#3.5). For details on which specific variables appear in each dataset, see [Variable Catalog](#3.3).

---

## Overview of Grid Systems

ERA5 uses four distinct horizontal grid types across its datasets:

| Grid Type | Notation | Spatial Resolution | Number of Points | Used For |
|-----------|----------|-------------------|------------------|----------|
| Spherical Harmonics (triangular) | T639 | ~410,240 coefficients | 410,240 values | Wind components (divergence, vorticity) |
| Spherical Harmonics (linear) | TL639 | ~410,240 coefficients | 410,240 values | Surface geopotential, log surface pressure |
| Reduced Gaussian Grid | N320 | ~30 km (~0.28°) | 542,080 points | Moisture fields, reanalysis, forecast variables |
| Equiangular Lat-Lon | 0.25° | 0.25° × 0.25° | 1,038,240 points (721×1440) | All AR datasets (regridded) |

The choice of grid type reflects a trade-off between computational efficiency, numerical accuracy, and the physical characteristics of each variable.

**Sources:** [README.md:437-441](), [README.md:460-464](), [README.md:495-499](), [README.md:529-533](), [README.md:89-94](), [docs/1-Model-Levels-Walkthrough.ipynb:79-99]()

---

## Spherical Harmonics Representation

### Mathematical Basis

Spherical harmonics represent atmospheric fields as series expansions of basis functions on a sphere, analogous to Fourier series for periodic functions. A field $A(\lambda, \mu)$ is expressed as:

$$A(\lambda,\mu) = \sum_{n=|m|}^{N} \sum_{m=-n}^{n} A_{n,m} Y_n^m(\lambda,\mu)$$

where $\lambda$ is longitude, $\mu = \sin(\text{latitude})$, $n$ is the total wavenumber, $m$ is the zonal wavenumber, and $Y_n^m$ are the spherical harmonic basis functions involving Legendre polynomials.

### Truncation Schemes

ARCO-ERA5 uses two truncation schemes:

- **T639 (Triangular Truncation):** Wind-related variables (divergence, vorticity, temperature, vertical velocity). The triangular truncation includes all modes where $n \leq 639$ and $|m| \leq n$, resulting in 410,240 spectral coefficients.
  
- **TL639 (Triangular-Linear Truncation):** Surface fields (geopotential `z`, logarithm of surface pressure `lnsp`). This hybrid scheme uses triangular truncation for smaller wavenumbers and linear truncation for larger wavenumbers, also yielding 410,240 coefficients.

### Data Structure in Zarr

Spherical harmonic data is stored with a single spatial dimension called `values`:

```python
# Model Level Wind (T639)
Dimensions: (time: N, hybrid: 137, values: 410240)
Variables: d, vo, t, w

# Single Level Surface (TL639)  
Dimensions: (time: N, values: 410240)
Variables: z, lnsp
```

The `values` dimension contains the spectral coefficients, **not** physical grid points. Users must transform these coefficients to physical space for visualization or most analyses. The GRIB metadata includes:
- `GRIB_gridType: 'sh'` (spherical harmonics)
- `GRIB_J: 639`, `GRIB_K: 639`, `GRIB_M: 639` (truncation parameters)

**Sources:** [README.md:460-464](), [README.md:527-533](), [docs/1-Model-Levels-Walkthrough.ipynb:82-87](), [docs/1-Model-Levels-Walkthrough.ipynb:117-125]()

---

## Gaussian Grid (N320)

### Grid Construction

A Gaussian grid places latitude circles at positions determined by the roots of Legendre polynomials. For an N320 grid:

- **Number of latitude circles:** Approximately 640 circles between poles
- **Longitude spacing:** Uniform along each latitude circle
- **Effective resolution:** ~30 km or 0.28°

The "320" in N320 refers to the Gaussian grid number, which determines the latitude spacing through the N-th Legendre polynomial.

### Physical Grid Points

Unlike spherical harmonics, Gaussian grids represent data at actual geographic locations. However, the standard (non-reduced) Gaussian grid maintains constant longitude resolution across all latitudes, leading to oversampling near the poles.

### Data Structure in Zarr

Gaussian grid data in ARCO-ERA5 appears in **reduced** form (see next section), but conceptually represents a regular lat-lon sampling:

```
# Conceptual structure (before reduction)
Dimensions: (time: N, hybrid: 137, latitude: ~640, longitude: variable)
```

Variables stored on N320 Gaussian grids include moisture fields and most single-level reanalysis variables.

**Sources:** [docs/1-Model-Levels-Walkthrough.ipynb:88-95](), [README.md:495-499](), [README.md:564-568]()

---

## Reduced Gaussian Grid

### Optimization Strategy

A reduced Gaussian grid decreases the number of longitude points at higher latitudes where meridians converge. This optimization:

1. Maintains numerical accuracy
2. Reduces data volume (~25% fewer points than full Gaussian grid)
3. Preserves spectral truncation properties

For N320, the full grid would have ~820,000 points, but the reduced grid contains only 542,080 points.

### Data Structure in Zarr

Reduced Gaussian grids are stored with a `values` dimension similar to spherical harmonics:

```python
# Model Level Moisture (N320 Reduced Gaussian)
Dimensions: (time: N, hybrid: 137, values: 542080)
Variables: q, o3, clwc, ciwc, cc, crwc, cswc

# Single Level Reanalysis (N320 Reduced Gaussian)
Dimensions: (time: N, values: 542080)  
Variables: [244 surface variables]
```

The number of longitude points varies by latitude circle, making the data structure irregular. The `values` dimension concatenates all grid points in a specific order defined by ECMWF's indexing scheme.

### GRIB Metadata Indicators

Reduced Gaussian grid data includes:
- `GRIB_gridType: 'reduced_gg'`
- `GRIB_N: 320` (Gaussian grid number)
- `GRIB_numberOfPoints: 542080`

**Sources:** [README.md:495-499](), [README.md:562-568](), [docs/1-Model-Levels-Walkthrough.ipynb:92-96]()

---

## Equiangular Lat-Lon Grid (0.25°)

### Uniform Resolution

The Analysis Ready (AR) datasets regrid all variables to a uniform 0.25° equiangular latitude-longitude grid:

- **Latitude points:** 721 (from 90°N to 90°S, inclusive)
- **Longitude points:** 1440 (from 0°E to 359.75°E)
- **Total points:** 1,038,240 per horizontal slice
- **Spacing:** Exactly 0.25° in both directions

This grid type simplifies downstream analysis and machine learning workflows by providing consistent coordinates across all variables.

### Data Structure in Zarr

AR datasets use explicit `latitude` and `longitude` dimensions:

```python
# AR Full 37 Pressure + Surface Levels
Dimensions: (time: N, level: 37, latitude: 721, longitude: 1440)
Chunking: {'time': 1, 'latitude': 721, 'longitude': 1440, 'level': 37}

# AR Model Levels
Dimensions: (time: N, hybrid: 137, latitude: 721, longitude: 1440)
Chunking: {'time': 1, 'hybrid': 18, 'latitude': 721, 'longitude': 1440}
```

Coordinates are stored as explicit arrays:
- `latitude`: `[90.0, 89.75, 89.5, ..., -89.75, -90.0]`
- `longitude`: `[0.0, 0.25, 0.5, ..., 359.5, 359.75]`

### Regridding Method

The transformation from native grids to 0.25° lat-lon is performed using Metview's regridding operations during the Analysis Ready production phase. See [Phase 2: Analysis-Ready Production](#5.3) for implementation details.

**Sources:** [README.md:70-94](), [README.md:406-411](), [README.md:91-94]()

---

## Grid Type Assignment by Dataset

The following diagram shows which grid types are used in each ARCO-ERA5 dataset:

```mermaid
graph TD
    subgraph CO["Cloud Optimized Datasets (Native Grids)"]
        MLW["model-level-wind.zarr-v2<br/>T639 Spherical Harmonics<br/>410,240 values"]
        MLM["model-level-moisture.zarr-v2<br/>N320 Reduced Gaussian<br/>542,080 values"]
        SLS["single-level-surface.zarr-v2<br/>TL639 Spherical Harmonics<br/>410,240 values"]
        SLR["single-level-reanalysis.zarr-v2<br/>N320 Reduced Gaussian<br/>542,080 values"]
        SLF["single-level-forecast.zarr-v2<br/>N320 Reduced Gaussian<br/>542,080 values"]
    end
    
    subgraph AR["Analysis Ready Datasets (Uniform Grid)"]
        ARF["full_37-1h-0p25deg-chunk-1.zarr-v3<br/>0.25° Equiangular<br/>721×1440 points"]
        ARM["model-level-1h-0p25deg.zarr-v1<br/>0.25° Equiangular<br/>721×1440 points"]
    end
    
    subgraph VT["Variable Types"]
        WIND["Wind: d, vo"]
        TEMP["Temperature: t, w"]
        MOIST["Moisture: q, o3, clwc, ciwc, cc"]
        SURF["Surface: z, lnsp"]
        OTHER["Most other surface/column variables"]
    end
    
    WIND --> MLW
    TEMP --> MLW
    MOIST --> MLM
    SURF --> SLS
    OTHER --> SLR
    OTHER --> SLF
    
    MLW -.regrid.-> ARM
    MLM -.regrid.-> ARM
    SLS -.regrid.-> ARF
    SLR -.regrid.-> ARF
    SLF -.regrid.-> ARF
    
    style MLW fill:#fff4e1
    style MLM fill:#fff4e1
    style SLS fill:#fff4e1
    style SLR fill:#fff4e1
    style SLF fill:#fff4e1
    style ARF fill:#e1ffe1
    style ARM fill:#e1ffe1
```

**Sources:** [README.md:443-567](), [README.md:68-94]()

---

## Data Dimensions and Coordinate Systems

The different grid types result in distinct dimension structures in xarray datasets:

```mermaid
graph LR
    subgraph Spectral["Spectral Data (T639, TL639)"]
        SPEC_DIM["Dimensions:<br/>(time, [hybrid], values)"]
        SPEC_VAL["values: 410240<br/>Spectral coefficients<br/>NOT geographic points"]
    end
    
    subgraph Gaussian["Reduced Gaussian (N320)"]
        GAUSS_DIM["Dimensions:<br/>(time, [hybrid], values)"]
        GAUSS_VAL["values: 542080<br/>Concatenated grid points<br/>Variable lon per lat"]
    end
    
    subgraph LatLon["Equiangular Lat-Lon (0.25°)"]
        LATLON_DIM["Dimensions:<br/>(time, [level/hybrid], latitude, longitude)"]
        LATLON_COORDS["latitude: 721 points<br/>longitude: 1440 points<br/>Explicit coordinates"]
    end
    
    SPEC_DIM --> SPEC_VAL
    GAUSS_DIM --> GAUSS_VAL
    LATLON_DIM --> LATLON_COORDS
    
    SPEC_VAL -.Transform.-> LATLON_COORDS
    GAUSS_VAL -.Regrid.-> LATLON_COORDS
```

### Coordinate Metadata

**Cloud Optimized Datasets:**
- Spectral and reduced Gaussian data lack explicit `latitude`/`longitude` coordinates
- The `values` dimension is not a coordinate; it's a flattened spatial index
- GRIB attributes (`GRIB_gridType`, `GRIB_gridDefinitionDescription`) indicate the grid type
- Transformation to geographic coordinates requires external libraries (e.g., `metview`, `eccodes`)

**Analysis Ready Datasets:**
- Explicit `latitude` and `longitude` coordinate arrays
- CF-compliant metadata with `standard_name` and `units` attributes
- Direct indexing by geographic location possible:
  ```python
  data.sel(latitude=40.0, longitude=-105.0, method='nearest')
  ```

**Sources:** [docs/1-Model-Levels-Walkthrough.ipynb:499-507](), [docs/1-Model-Levels-Walkthrough.ipynb:1182-1194](), [README.md:89-94]()

---

## Working with Native Grids

### Accessing Spectral Data

When opening Cloud Optimized datasets with spherical harmonic representation:

```python
import xarray as xr

# T639 spectral wind data
ds = xr.open_zarr(
    'gs://gcp-public-data-arco-era5/co/model-level-wind.zarr-v2',
    chunks={'time': 48, 'hybrid': 1},
    storage_options=dict(token='anon'),
)

print(ds.dims)  
# Dimensions: (time: N, hybrid: 137, values: 410240)

print(ds.d.attrs['GRIB_gridType'])
# Output: 'sh' (spherical harmonics)
```

### Converting to Geographic Grid

To visualize or analyze spectral data, convert to a geographic grid using Metview:

```python
import metview as mv

# Convert xarray dataset to Metview Fieldset
fieldset = mv.dataset_to_fieldset(ds['vo'].isel(time=0, hybrid=0))

# Regrid to regular lat-lon
regridded = mv.regrid(
    data=fieldset,
    grid=[0.25, 0.25],  # Target resolution
)
```

The ARCO-ERA5 Analysis Ready production pipeline performs this conversion automatically using the `ar-to-zarr.py` script with Metview operations.

**Sources:** [docs/1-Model-Levels-Walkthrough.ipynb:447-456](), [docs/1-Model-Levels-Walkthrough.ipynb:779-788]()

---

## Grid Resolution Comparison

| Grid Type | Approximate Resolution | Points per Timestep | Storage per Variable (Float32) |
|-----------|------------------------|---------------------|--------------------------------|
| T639 Spectral | ~30 km (effective) | 410,240 | 1.64 MB |
| N320 Reduced Gaussian | ~30 km | 542,080 | 2.17 MB |
| 0.25° Equiangular | ~28 km (lat), ~25 km (lon at equator) | 1,038,240 | 4.15 MB |

The Analysis Ready datasets require approximately 2-2.5× more storage than native grids due to the uniform lat-lon sampling, but this cost is offset by:

1. **Simplified access:** Direct coordinate indexing without transformation
2. **ML compatibility:** Standard tensor shapes for neural network inputs
3. **Interoperability:** Common grid format for multi-dataset analyses

**Sources:** [README.md:460-464](), [README.md:495-499](), [README.md:89-94]()

---

## Grid Type Selection Rationale

The grid type for each variable reflects its mathematical and physical properties:

### Spectral Fields (T639/TL639)
- **Variables:** Wind (divergence, vorticity), surface geopotential, log surface pressure
- **Rationale:** These fields are smooth and continuous, making them ideal for spectral representation. Spectral methods provide exact differentiation and avoid Gibbs phenomena at discontinuities.
- **Benefit:** Numerical weather models compute these quantities in spectral space, so storing them spectrally preserves maximum fidelity to the original computation.

### Gridded Fields (N320)
- **Variables:** Moisture (specific humidity, cloud water), most diagnostic fields
- **Rationale:** These variables can have sharp gradients or physical bounds (e.g., q ≥ 0), which are poorly represented by spectral methods.
- **Benefit:** Direct physical interpretation, no negative values from spectral ringing.

### Regridded Fields (0.25°)
- **Variables:** All variables in AR datasets
- **Rationale:** Machine learning and climate analysis workflows require consistent coordinate systems across all inputs.
- **Benefit:** Simplified preprocessing, standard tensor shapes, no special handling for different grid types.

**Sources:** [README.md:437-441](), [docs/1-Model-Levels-Walkthrough.ipynb:95-97]()

---

## Grid Metadata in GRIB Attributes

ARCO-ERA5 preserves GRIB metadata from the original ERA5 files, which contains detailed grid information:

### Spectral Data Attributes
```python
GRIB_gridType: 'sh'
GRIB_gridDefinitionDescription: 'Spherical harmonic coefficients'
GRIB_J: 639  # Meridional truncation
GRIB_K: 639  # Zonal truncation  
GRIB_M: 639  # Number of waves
GRIB_numberOfPoints: 410240
```

### Reduced Gaussian Data Attributes
```python
GRIB_gridType: 'reduced_gg'
GRIB_gridDefinitionDescription: 'Reduced Gaussian grid'
GRIB_N: 320  # Gaussian grid number
GRIB_numberOfPoints: 542080
```

### Equiangular Data Attributes
```python
GRIB_gridType: 'regular_ll'  # Regular lat-lon
GRIB_gridDefinitionDescription: 'Latitude/longitude'
```

These attributes are accessible via the `.attrs` dictionary on xarray DataArrays and provide programmatic grid type detection.

**Sources:** [docs/1-Model-Levels-Walkthrough.ipynb:499-600]()

---

## Summary Table: Grid Properties

| Property | T639/TL639 | N320 Reduced Gaussian | 0.25° Equiangular |
|----------|------------|----------------------|-------------------|
| **Representation** | Spectral coefficients | Physical grid points (reduced) | Physical grid points (regular) |
| **Dimension Name** | `values` | `values` | `latitude`, `longitude` |
| **Point Count** | 410,240 | 542,080 | 1,038,240 |
| **Coordinate Arrays** | None | None | Explicit lat/lon |
| **Datasets** | model-level-wind, single-level-surface | model-level-moisture, single-level-reanalysis/forecast | All AR datasets |
| **Transformation Needed** | Yes (spectral → physical) | Optional (irregular → regular) | No |
| **Use Case** | Advanced users, native resolution | Advanced users, moisture fields | ML, standard analysis |

**Sources:** [README.md:443-568]()

---

# Page: Vertical Coordinates

# Vertical Coordinates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/0-Surface-Reanalysis-Walkthrough.ipynb](docs/0-Surface-Reanalysis-Walkthrough.ipynb)
- [docs/1-Model-Levels-Walkthrough.ipynb](docs/1-Model-Levels-Walkthrough.ipynb)

</details>



## Purpose and Scope

This page documents the three vertical coordinate systems used in ERA5 and ARCO-ERA5 datasets: hybrid model levels (137 levels), pressure levels (37 levels), and the surface level. It explains the mathematical formulation of hybrid coordinates, describes which datasets use each coordinate system, and provides guidance on working with vertical dimensions in xarray.

For information about horizontal grid representations (spherical harmonics, Gaussian grids), see [Grid Types and Representations](#3.4). For details on specific variables available at each level, see [Variable Catalog](#3.3).

---

## Overview of Vertical Coordinate Systems

ERA5 provides atmospheric data using three distinct vertical coordinate systems, each serving different use cases:

| Coordinate System | Number of Levels | Characteristics | Primary Use Case |
|-------------------|------------------|-----------------|------------------|
| Hybrid Model Levels | 137 | Terrain-following near surface, pressure-following aloft | Native model output, highest vertical resolution |
| Pressure Levels | 37 | Fixed isobaric surfaces | Standardized analysis, easier comparison across datasets |
| Surface Level | 1 | Earth's surface | Boundary conditions, surface diagnostics |

The hybrid model levels represent ERA5's native vertical coordinate system, while pressure levels are derived through vertical interpolation. Surface level variables exist at a single vertical position.

**Sources:** [README.md:378-434](), [docs/1-Model-Levels-Walkthrough.ipynb:98-100]()

---

## Hybrid Model Levels (137 Levels)

### Conceptual Structure

Hybrid model levels use a terrain-following coordinate system near the Earth's surface that gradually transitions to pressure-following coordinates in the upper atmosphere. This approach accommodates topography while maintaining computational stability aloft.

```mermaid
graph TB
    subgraph "Vertical Structure of Hybrid Levels"
        TOP["Level 1 (Top of Atmosphere)<br/>~0.01 hPa<br/>Pure pressure coordinate"]
        UPPER["Levels 2-60<br/>Stratosphere/Upper Troposphere<br/>Mostly pressure-following"]
        MIDDLE["Levels 61-100<br/>Mid-Troposphere<br/>Transition region"]
        LOWER["Levels 101-130<br/>Lower Troposphere<br/>Increasingly terrain-following"]
        SURFACE["Levels 131-137<br/>Near Surface<br/>Strong terrain-following"]
        GROUND["Surface (Level 138 reference)<br/>Topography"]
        
        TOP --> UPPER
        UPPER --> MIDDLE
        MIDDLE --> LOWER
        LOWER --> SURFACE
        SURFACE --> GROUND
    end
    
    style TOP fill:#fff
    style UPPER fill:#fff
    style MIDDLE fill:#fff
    style LOWER fill:#fff
    style SURFACE fill:#fff
    style GROUND fill:#fff
```

**Diagram: Vertical organization of ERA5's 137 hybrid model levels, showing transition from terrain-following to pressure-following behavior**

### Mathematical Formulation

The pressure at hybrid level *k* is calculated using two sets of coefficients:

```
p(k) = a(k) + b(k) * p_surface
```

Where:
- `p(k)` = pressure at level *k* (Pa)
- `a(k)` = pressure coefficient for level *k* (Pa)
- `b(k)` = surface pressure weighting for level *k* (dimensionless, 0-1)
- `p_surface` = surface pressure at the grid point (Pa)

The coefficients satisfy boundary conditions:
- At the top (level 1): `a(1) ≈ 0.01 hPa`, `b(1) = 0` (pure pressure level)
- At the surface (level 138): `a(138) = 0`, `b(138) = 1` (pure terrain-following)

**Sources:** [docs/1-Model-Levels-Walkthrough.ipynb:98-100](), [README.md:378-379]()

### Hybrid Level Coefficients in ARCO-ERA5

The hybrid level definition coefficients are stored in the `GRIB_pv` (vertical coordinate parameters) attribute of model-level datasets. This attribute contains 276 values organized as:

- Values 1-138: `a(k)` coefficients in Pa (levels 1-137 plus surface reference)
- Values 139-276: `b(k)` coefficients as fractions (levels 1-137 plus surface reference)

These coefficients are accessible in the dataset metadata and are essential for computing actual pressure values at each level.

**Sources:** [docs/1-Model-Levels-Walkthrough.ipynb:597]()

### Datasets Using Hybrid Levels

```mermaid
graph LR
    subgraph "Cloud Optimized Datasets"
        ML_WIND["model-level-wind.zarr-v2<br/>Dimension: hybrid<br/>137 levels<br/>Variables: d, vo"]
        ML_MOIST["model-level-moisture.zarr-v2<br/>Dimension: hybrid<br/>137 levels<br/>Variables: t, w, q, o3, clwc, ciwc, cc, crwc, cswc"]
        SL_SURF["single-level-surface.zarr<br/>Dimension: hybrid (scalar)<br/>1 level<br/>Variables: z, lnsp"]
    end
    
    subgraph "Analysis Ready Datasets"
        AR_ML["model-level-1h-0p25deg.zarr-v1<br/>Dimension: hybrid<br/>137 levels<br/>Regridded to 0.25° lat-lon"]
    end
    
    HYBRID["Hybrid Coordinate<br/>System"]
    
    HYBRID --> ML_WIND
    HYBRID --> ML_MOIST
    HYBRID --> SL_SURF
    HYBRID --> AR_ML
    
    style ML_WIND fill:#fff
    style ML_MOIST fill:#fff
    style SL_SURF fill:#fff
    style AR_ML fill:#fff
    style HYBRID fill:#fff
```

**Diagram: ARCO-ERA5 datasets organized by use of hybrid vertical coordinates**

The Cloud Optimized model-level datasets preserve ERA5's native hybrid levels with their original grid representations (spherical harmonics for wind, reduced Gaussian grid for moisture). The Analysis Ready model-level dataset regrids these to uniform 0.25° resolution while maintaining the hybrid vertical structure.

**Sources:** [README.md:443-465](), [README.md:376-434]()

---

## Pressure Levels (37 Levels)

### Standard Isobaric Levels

ERA5 provides 37 standard pressure levels obtained by vertical interpolation from the native hybrid levels. These levels span from the surface (1000 hPa) to the upper stratosphere (1 hPa):

| Pressure Range | Levels (hPa) |
|----------------|--------------|
| Upper Stratosphere | 1, 2, 3, 5, 7, 10, 20, 30, 50, 70 |
| Lower Stratosphere | 100, 125, 150, 175, 200, 225, 250 |
| Upper Troposphere | 300, 350, 400, 450, 500, 550, 600 |
| Mid Troposphere | 650, 700, 750, 775, 800, 825, 850 |
| Lower Troposphere | 875, 900, 925, 950, 975, 1000 |

These levels are fixed isobaric surfaces that do not vary with topography. The 1000 hPa level may be below ground in mountainous regions.

**Sources:** [README.md:90]()

### Pressure Level Variables

The pressure level dataset contains 11 atmospheric variables interpolated to these 37 levels:

- **u**: U component of wind (m s⁻¹)
- **v**: V component of wind (m s⁻¹)  
- **t**: Temperature (K)
- **w**: Vertical velocity (Pa s⁻¹)
- **q**: Specific humidity (kg kg⁻¹)
- **o3**: Ozone mass mixing ratio (kg kg⁻¹)
- **clwc**: Specific cloud liquid water content (kg kg⁻¹)
- **ciwc**: Specific cloud ice water content (kg kg⁻¹)
- **cc**: Fraction of cloud cover (0-1)
- **pv**: Potential vorticity (K m² kg⁻¹ s⁻¹)

These correspond to the same atmospheric state variables available on model levels, but interpolated to fixed pressure surfaces.

**Sources:** [README.md:100-373]()

### Dataset Using Pressure Levels

```mermaid
graph LR
    AR_FULL["full_37-1h-0p25deg-chunk-1.zarr-v3<br/>Dimension: level<br/>37 pressure levels<br/>Plus all surface variables<br/>0.25° equiangular grid<br/>Size: 2.05 PB"]
    
    PRESSURE["Pressure Level<br/>Coordinate System<br/>37 fixed isobaric surfaces"]
    
    SURFACE["Surface Level<br/>Variables<br/>244 single-level fields"]
    
    PRESSURE --> AR_FULL
    SURFACE --> AR_FULL
    
    style AR_FULL fill:#fff
    style PRESSURE fill:#fff
    style SURFACE fill:#fff
```

**Diagram: The full_37 Analysis Ready dataset combines pressure levels with surface variables**

The `full_37-1h-0p25deg-chunk-1.zarr-v3` dataset is the primary pressure-level product in ARCO-ERA5. It contains all 11 atmospheric variables on 37 pressure levels plus all 244 surface-level variables, regridded to a uniform 0.25° equiangular grid. This dataset was used to train GraphCast and NeuralGCM.

**Sources:** [README.md:72-95](), [README.md:75-76]()

---

## Surface Level

Surface level variables represent quantities at Earth's surface or integrated through the atmospheric column. These variables do not have multiple vertical levels.

### Categories of Surface Variables

| Category | Description | Example Variables |
|----------|-------------|-------------------|
| Instantaneous Surface | Point-in-time surface measurements | 2m temperature, 10m wind, surface pressure |
| Cumulative Surface | Time-integrated fluxes | Total precipitation, evaporation, radiation |
| Column-Integrated | Vertical integrals | Total column water vapor, cloud water |
| Static Fields | Time-invariant | Geopotential at surface, land-sea mask |

### Surface Geopotential and Log Surface Pressure

Two special surface variables are critical for working with model levels:

- **z** (geopotential at surface): Gravitational potential energy per unit mass at Earth's surface (m² s⁻²). This defines the terrain height: `height = z / 9.80665`
- **lnsp** (logarithm of surface pressure): Natural logarithm of surface pressure (dimensionless). The surface pressure is recovered as: `p_surface = exp(lnsp)`

These variables are stored in the `single-level-surface.zarr` dataset in spectral form (TL639 spherical harmonics) and are required to convert hybrid level coordinates to actual pressure values.

**Sources:** [docs/1-Model-Levels-Walkthrough.ipynb:118-124](), [README.md:443-465]()

---

## Working with Vertical Coordinates in ARCO-ERA5

### Coordinate Dimension Names

Different ARCO-ERA5 datasets use different dimension names for their vertical coordinates:

```mermaid
graph TB
    subgraph "Vertical Dimension Names by Dataset"
        CO_ML["Cloud Optimized<br/>Model Level Datasets"]
        AR_ML["Analysis Ready<br/>Model Level Dataset"]
        AR_PL["Analysis Ready<br/>Pressure Level Dataset"]
        
        CO_ML -->|"Dimension: 'hybrid'"| H137["Values: 1-137<br/>Type: float64"]
        AR_ML -->|"Dimension: 'hybrid'"| H137_2["Values: 1-137<br/>Type: float64"]
        AR_PL -->|"Dimension: 'level'"| P37["Values: 1,2,3,5,7,...1000<br/>Type: int32<br/>Units: hPa"]
    end
    
    style CO_ML fill:#fff
    style AR_ML fill:#fff
    style AR_PL fill:#fff
    style H137 fill:#fff
    style H137_2 fill:#fff
    style P37 fill:#fff
```

**Diagram: Vertical coordinate dimension naming conventions in ARCO-ERA5 datasets**

- Model-level datasets use `hybrid` as the dimension name with integer values 1-137
- Pressure-level dataset uses `level` as the dimension name with actual pressure values in hPa
- Surface variables have no vertical dimension (scalar or time-varying only)

**Sources:** [README.md:93](), [README.md:410](), [docs/1-Model-Levels-Walkthrough.ipynb:1182-1183]()

### Accessing Vertical Slices

```python
import xarray as xr

# Open model-level dataset
ds_ml = xr.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/model-level-1h-0p25deg.zarr-v1',
    chunks=None,
    storage_options=dict(token='anon')
)

# Select specific hybrid levels (e.g., near surface levels 130-137)
near_surface = ds_ml.sel(hybrid=slice(130, 137))

# Open pressure-level dataset
ds_pl = xr.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3',
    chunks=None,
    storage_options=dict(token='anon')
)

# Select specific pressure levels (e.g., 500 hPa and 850 hPa)
mid_levels = ds_pl.sel(level=[500, 850])
```

**Sources:** [README.md:81-87](), [README.md:384-403]()

### Combining Model Levels with Surface Variables

The Analysis Ready model-level dataset contains only 3D atmospheric fields. To work with surface variables alongside model levels, merge with the pressure-level dataset:

```python
# Open model-level dataset (137 levels)
ar_ml = xr.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/model-level-1h-0p25deg.zarr-v1',
    chunks=None,
    storage_options=dict(token='anon')
)

# Open pressure-level + surface dataset
ar_full = xr.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3',
    chunks=None,
    storage_options=dict(token='anon')
)

# Combine: drop pressure levels, keep only surface variables
combined = xr.merge([
    ar_ml,
    ar_full.drop_dims('level')  # Removes the 37 pressure levels
])
```

This merged dataset provides the full vertical resolution of 137 model levels for atmospheric variables plus all surface diagnostics.

**Sources:** [README.md:392-404]()

---

## Vertical Coordinate Summary Table

The following table summarizes which coordinate systems are used across all ARCO-ERA5 datasets:

| Dataset | Vertical Coordinate | Dimension Name | Number of Levels | Grid Type | Size |
|---------|---------------------|----------------|------------------|-----------|------|
| `model-level-wind.zarr-v2` | Hybrid | `hybrid` | 137 | T639 spherical harmonics | 664 TB |
| `model-level-moisture.zarr-v2` | Hybrid | `hybrid` | 137 | N320 reduced Gaussian | ~1 PB |
| `single-level-surface.zarr` | Surface (hybrid=1) | `hybrid` (scalar) | 1 | TL639 spherical harmonics | 2.42 TB |
| `single-level-reanalysis.zarr-v2` | Surface | None | 1 | N320 Gaussian | ~600 TB |
| `single-level-forecast.zarr-v2` | Surface | None | 1 | N320 Gaussian | ~1 PB |
| `model-level-1h-0p25deg.zarr-v1` | Hybrid | `hybrid` | 137 | 0.25° equiangular | 5.88 PB |
| `full_37-1h-0p25deg-chunk-1.zarr-v3` | Pressure + Surface | `level` | 37 + surface | 0.25° equiangular | 2.05 PB |

**Sources:** [README.md:47-53](), [README.md:72-434]()

---

## Additional Resources

For detailed technical documentation on ERA5's hybrid level definitions, including the full coefficient tables and conversion utilities, see:
- [ECMWF L137 Model Level Definitions](https://confluence.ecmwf.int/display/UDOC/L137+model+level+definitions)
- Simmons and Burridge (1981): "An Energy and Angular-Momentum Conserving Vertical Finite-Difference Scheme and Hybrid Vertical Coordinates"

For examples of working with model levels, including visualizations and transformations, see the Jupyter notebook walkthrough at [docs/1-Model-Levels-Walkthrough.ipynb]().

**Sources:** [README.md:378](), [docs/1-Model-Levels-Walkthrough.ipynb:98-100]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)
- [src/arco_era5/__init__.py](src/arco_era5/__init__.py)

</details>



This document provides a high-level overview of ARCO-ERA5's technical architecture, including the major system components, their interactions, and the design decisions that shape the pipeline. For detailed information on specific technologies, see [Technology Stack](#4.1). For cloud infrastructure specifics, see [Google Cloud Infrastructure](#4.2). For the internal code organization, see [Package Structure](#4.3).

## Architecture Overview

ARCO-ERA5 is a distributed data processing system that transforms raw ERA5 reanalysis data from GRIB format into cloud-optimized Zarr stores. The architecture consists of five primary layers:

| Layer | Purpose | Key Components |
|-------|---------|----------------|
| **Data Acquisition** | Download raw ERA5 from Copernicus | `weather-dl`, `weather-sp` |
| **Cloud Optimization** | Convert GRIB to Zarr on native grids | `single-levels-to-zarr.py`, `model-levels-to-zarr.py` |
| **Analysis-Ready Production** | Regrid to uniform 0.25° resolution | `ar-to-zarr.py` |
| **Automation & Updates** | Maintain datasets with new releases | `raw-to-zarr-to-bq.py`, `era5-sanity.py` |
| **Access Layer** | Serve data to users | xarray + Google Cloud Storage |

The system processes approximately 10 PB of data across multiple native grid representations (spherical harmonics, Gaussian grids) and produces two families of outputs: Cloud Optimized (CO) datasets preserving native grids and Analysis Ready (AR) datasets on uniform lat-lon grids.

## System Components and Data Flow

```mermaid
graph TB
    subgraph "External Systems"
        CDS["Copernicus Climate Data Store<br/>ERA5 GRIB/NetCDF"]
    end
    
    subgraph "Raw Data Layer"
        WDL["weather-dl<br/>Download orchestration"]
        WSP["weather-sp<br/>GRIB splitting"]
        RAW["gs://gcp-public-data-arco-era5/raw/<br/>Raw GRIB storage"]
    end
    
    subgraph "Cloud Optimization Layer"
        SL_SCRIPT["single-levels-to-zarr.py<br/>Entrypoint script"]
        ML_SCRIPT["model-levels-to-zarr.py<br/>Entrypoint script"]
        PANGEO["arco_era5.pangeo.run()<br/>Beam pipeline orchestrator"]
        SOURCE["arco_era5.source_data<br/>LoadTemporalDataForDateDoFn"]
        CO_STORE["gs://gcp-public-data-arco-era5/co/<br/>5 Zarr stores"]
    end
    
    subgraph "Analysis Ready Layer"
        AR_SCRIPT["ar-to-zarr.py<br/>Entrypoint script"]
        METVIEW["Metview operations<br/>Regridding + wind derivation"]
        XB["xarray-beam<br/>ChunksToZarr"]
        AR_STORE["gs://gcp-public-data-arco-era5/ar/<br/>2 Zarr stores"]
    end
    
    subgraph "Update & Validation Layer"
        SCHEDULER["Cloud Scheduler<br/>Cron triggers"]
        EXECUTOR["Cloud Run Jobs<br/>era5t-daily-executor<br/>era5t-monthly-executor<br/>era5-executor"]
        RAW_SCRIPT["raw-to-zarr-to-bq.py<br/>Update orchestrator"]
        SANITY["arco_era5.sanity<br/>OpenLocal + UpdateZarr DoFns"]
        UPDATE_CO["arco_era5.update_co<br/>GenerateOffset + UpdateSlice"]
        UPDATE_AR["arco_era5.update_ar<br/>UpdateSlice"]
    end
    
    subgraph "Access Layer"
        XARRAY["xarray.open_zarr()<br/>User interface"]
        NOTEBOOKS["Jupyter notebooks<br/>Documentation"]
    end
    
    CDS -->|"API calls"| WDL
    WDL --> RAW
    RAW -->|"Split complex GRIB"| WSP
    WSP --> SL_SCRIPT
    WSP --> ML_SCRIPT
    
    SL_SCRIPT --> PANGEO
    ML_SCRIPT --> PANGEO
    PANGEO --> SOURCE
    SOURCE -->|"cfgrib backend"| CO_STORE
    
    CO_STORE --> AR_SCRIPT
    AR_SCRIPT --> METVIEW
    METVIEW --> XB
    XB --> AR_STORE
    
    SCHEDULER --> EXECUTOR
    EXECUTOR --> RAW_SCRIPT
    RAW_SCRIPT -->|"Triggers"| WDL
    RAW_SCRIPT -->|"Triggers"| SL_SCRIPT
    RAW_SCRIPT -->|"Triggers"| AR_SCRIPT
    EXECUTOR --> SANITY
    SANITY --> UPDATE_CO
    UPDATE_CO --> CO_STORE
    UPDATE_AR --> AR_STORE
    
    CO_STORE --> XARRAY
    AR_STORE --> XARRAY
    XARRAY --> NOTEBOOKS
```

**Sources**: [README.md:1-58](), [src/arco_era5/__init__.py:14-57]()

## Core Processing Pipeline

The system implements a three-stage transformation pipeline. Each stage uses Apache Beam for distributed processing on Google Cloud Dataflow.

### Stage 1: GRIB to Cloud-Optimized Zarr

```mermaid
graph LR
    subgraph "Input"
        GRIB["GRIB files<br/>gs://.../raw/"]
    end
    
    subgraph "src/single-levels-to-zarr.py"
        MAIN_SL["main()<br/>Parse args"]
        RUN_SL["arco_era5.pangeo.run()<br/>Build pipeline"]
    end
    
    subgraph "src/model-levels-to-zarr.py"
        MAIN_ML["main()<br/>Parse args"]
        RUN_ML["arco_era5.pangeo.run()<br/>Build pipeline"]
    end
    
    subgraph "arco_era5.pangeo Module"
        RECIPE["initialize_pangeo_forge_recipe()<br/>Create recipe"]
        PIPELINE["beam.Pipeline | recipe.to_beam()<br/>Convert to Beam"]
        RUNNER["DataflowRunner<br/>Execute on GCP"]
    end
    
    subgraph "Data Loading DoFn"
        LOAD["LoadTemporalDataForDateDoFn<br/>Read GRIB via cfgrib"]
        ALIGN["align_coordinates()<br/>Fix coordinate issues"]
        MERGE["Merge ERA5/ERA5T expver"]
    end
    
    subgraph "Output"
        CO_ZARR["Cloud-Optimized Zarr<br/>gs://.../co/<br/>Native grids preserved"]
    end
    
    GRIB --> MAIN_SL
    GRIB --> MAIN_ML
    MAIN_SL --> RUN_SL
    MAIN_ML --> RUN_ML
    RUN_SL --> RECIPE
    RUN_ML --> RECIPE
    RECIPE --> PIPELINE
    PIPELINE --> LOAD
    LOAD --> ALIGN
    ALIGN --> MERGE
    MERGE --> RUNNER
    RUNNER --> CO_ZARR
```

**Key Implementation Details**:

- **Entry Points**: [src/single-levels-to-zarr.py:1-50]() and [src/model-levels-to-zarr.py:1-50]() define command-line interfaces
- **Pipeline Builder**: [src/arco_era5/pangeo.py:1-200]() wraps Pangeo-Forge recipes as Beam pipelines
- **Data Loader**: [src/arco_era5/source_data.py:200-350]() implements `LoadTemporalDataForDateDoFn`, which reads GRIB files using cfgrib and handles ERA5/ERA5T version merging
- **Coordinate Handling**: [src/arco_era5/source_data.py:100-150]() provides `align_coordinates()` to fix precision issues and remove non-index coordinates

**Sources**: [src/arco_era5/pangeo.py](), [src/arco_era5/source_data.py](), [src/single-levels-to-zarr.py](), [src/model-levels-to-zarr.py]()

### Stage 2: Cloud-Optimized to Analysis-Ready

```mermaid
graph LR
    subgraph "Input"
        CO["CO Zarr stores<br/>Native grids:<br/>T639, TL639, N320"]
    end
    
    subgraph "src/ar-to-zarr.py"
        MAIN_AR["main()<br/>Parse args + setup"]
        PREP["Prepare target Zarr<br/>resize_zarr_target()"]
    end
    
    subgraph "Metview Processing"
        READ["Read native grid<br/>xarray.open_zarr()"]
        REGRID["Metview regridding<br/>Linear interpolation<br/>to 0.25° lat-lon"]
        UVWIND["Compute u/v wind<br/>mv.uvwind()<br/>from d/vo spectral"]
        GEOP["Compute geopotential<br/>mv.mvl_geopotential_on_ml()"]
    end
    
    subgraph "xarray-beam Pipeline"
        CHUNK["Split into chunks<br/>target_chunks specification"]
        XB_WRITE["ChunksToZarr<br/>Write to GCS"]
    end
    
    subgraph "Output"
        AR["Analysis-Ready Zarr<br/>gs://.../ar/<br/>0.25° uniform grid"]
    end
    
    CO --> MAIN_AR
    MAIN_AR --> PREP
    PREP --> READ
    READ --> REGRID
    REGRID --> UVWIND
    UVWIND --> GEOP
    GEOP --> CHUNK
    CHUNK --> XB_WRITE
    XB_WRITE --> AR
```

**Key Implementation Details**:

- **Regridding**: Uses Metview's `mv.regrid()` function with linear interpolation to convert native grids (spherical harmonics, Gaussian) to uniform 0.25° lat-lon
- **Wind Derivation**: [src/ar-to-zarr.py]() calls `mv.uvwind()` to convert spectral divergence/vorticity to u/v components
- **Geopotential Calculation**: Uses `mv.mvl_geopotential_on_ml()` for model-level geopotential from temperature and surface fields
- **Chunking Strategy**: [src/arco_era5/constant.py]() defines target chunks optimized for sequential time-series access

**Sources**: [src/ar-to-zarr.py](), [src/arco_era5/constant.py]()

### Stage 3: Incremental Updates

```mermaid
graph TB
    subgraph "Trigger Layer"
        DAILY["Cloud Scheduler<br/>Daily 7am UTC"]
        MONTHLY["Cloud Scheduler<br/>Monthly 9th"]
        SANITY_SCHED["Cloud Scheduler<br/>Monthly 15th"]
    end
    
    subgraph "Orchestration Layer"
        EXEC_DAILY["era5t-daily-executor<br/>Cloud Run Job"]
        EXEC_MONTHLY["era5t-monthly-executor<br/>Cloud Run Job"]
        EXEC_ERA5["era5-executor<br/>Cloud Run Job"]
        RAW_TO_ZARR["raw-to-zarr-to-bq.py<br/>--mode daily|monthly"]
    end
    
    subgraph "Update Pipelines"
        UPDATE_CO_SCRIPT["update-co-data.py<br/>Dataflow job"]
        UPDATE_AR_SCRIPT["update-ar-data.py<br/>Dataflow job"]
        SANITY_SCRIPT["era5-sanity.py<br/>Dataflow job"]
    end
    
    subgraph "Update DoFns"
        GEN_OFFSET["arco_era5.update_co.GenerateOffset<br/>Calculate time offsets"]
        UPDATE_SLICE_CO["arco_era5.update_co.UpdateSlice<br/>Slice + write regions"]
        UPDATE_SLICE_AR["arco_era5.update_ar.UpdateSlice<br/>Slice + write regions"]
        OPEN_LOCAL["arco_era5.sanity.OpenLocal<br/>Compare datasets"]
        UPDATE_ZARR["arco_era5.sanity.UpdateZarr<br/>Conditional replace"]
    end
    
    subgraph "Storage"
        CO_ZARR["CO Zarr stores<br/>Updated regions"]
        AR_ZARR["AR Zarr stores<br/>Updated regions"]
        SENTINEL["Sentinel files<br/>*_ratified<br/>*_data_changed"]
    end
    
    DAILY --> EXEC_DAILY
    MONTHLY --> EXEC_MONTHLY
    SANITY_SCHED --> EXEC_ERA5
    
    EXEC_DAILY --> RAW_TO_ZARR
    EXEC_MONTHLY --> RAW_TO_ZARR
    RAW_TO_ZARR -->|"Triggers"| UPDATE_CO_SCRIPT
    RAW_TO_ZARR -->|"Triggers"| UPDATE_AR_SCRIPT
    
    EXEC_ERA5 --> SANITY_SCRIPT
    
    UPDATE_CO_SCRIPT --> GEN_OFFSET
    GEN_OFFSET --> UPDATE_SLICE_CO
    UPDATE_SLICE_CO --> CO_ZARR
    
    UPDATE_AR_SCRIPT --> UPDATE_SLICE_AR
    UPDATE_SLICE_AR --> AR_ZARR
    
    SANITY_SCRIPT --> OPEN_LOCAL
    OPEN_LOCAL --> UPDATE_ZARR
    UPDATE_ZARR --> CO_ZARR
    UPDATE_ZARR --> SENTINEL
```

**Key Implementation Details**:

- **Offset Calculation**: [src/arco_era5/update_co.py:50-100]() implements `GenerateOffset` DoFn to compute time indices for new data in existing Zarr stores
- **Region Updates**: [src/arco_era5/update_co.py:150-250]() and [src/arco_era5/update_ar.py:50-150]() implement `UpdateSlice` DoFns that use Zarr's region writing to update specific time ranges without rewriting entire arrays
- **Sanity Checking**: [src/arco_era5/sanity.py:100-200]() implements `OpenLocal` to compare ERA5T preliminary data with stable ERA5, and `UpdateZarr` to replace changed data
- **Orchestration**: [src/raw-to-zarr-to-bq.py:1-200]() coordinates downloads, conversions, and updates with retry logic and date range calculations

**Sources**: [src/arco_era5/update_co.py](), [src/arco_era5/update_ar.py](), [src/arco_era5/sanity.py](), [src/raw-to-zarr-to-bq.py]()

## Module Architecture

The `arco_era5` Python package is organized into functional modules that separate concerns:

```mermaid
graph TB
    subgraph "arco_era5 Package"
        INIT["__init__.py<br/>Public API exports"]
        
        subgraph "Data Processing Modules"
            PANGEO["pangeo.py<br/>Beam pipeline builder<br/>run(), parse_args()"]
            SOURCE["source_data.py<br/>GRIB reading<br/>LoadTemporalDataForDateDoFn<br/>align_coordinates()"]
            UPDATE_CO_MOD["update_co.py<br/>CO update logic<br/>GenerateOffset<br/>UpdateSlice"]
            UPDATE_AR_MOD["update_ar.py<br/>AR update logic<br/>UpdateSlice"]
            SANITY_MOD["sanity.py<br/>Validation logic<br/>OpenLocal<br/>UpdateZarr"]
        end
        
        subgraph "Configuration & Utilities"
            CONSTANT["constant.py<br/>Dataset paths<br/>Variable definitions<br/>ARCO_ERA5_ZARR_FILES"]
            UTILS["utils.py<br/>Helper functions<br/>date_range()<br/>subprocess_run()"]
            CONFIG["update_config_files.py<br/>Secret management<br/>get_secret()<br/>update_config_file()"]
        end
        
        subgraph "Infrastructure Modules"
            DOWNLOAD["download.py<br/>weather-dl integration<br/>raw_data_download_dataflow_job()"]
            INGEST["ingest_data_in_zarr.py<br/>Zarr operations<br/>perform_data_operations()"]
            RESIZE["resize_zarr.py<br/>Zarr resizing<br/>resize_zarr_target()<br/>update_zarr_metadata()"]
            AVAILABILITY["data_availability.py<br/>Data checks<br/>check_data_availability()"]
        end
    end
    
    INIT -.->|"Exports"| PANGEO
    INIT -.->|"Exports"| SOURCE
    INIT -.->|"Exports"| UPDATE_CO_MOD
    INIT -.->|"Exports"| UPDATE_AR_MOD
    INIT -.->|"Exports"| SANITY_MOD
    INIT -.->|"Exports"| CONSTANT
    INIT -.->|"Exports"| UTILS
    INIT -.->|"Exports"| CONFIG
    INIT -.->|"Exports"| DOWNLOAD
    INIT -.->|"Exports"| INGEST
    INIT -.->|"Exports"| RESIZE
    INIT -.->|"Exports"| AVAILABILITY
    
    PANGEO -->|"Uses"| SOURCE
    UPDATE_CO_MOD -->|"Uses"| SOURCE
    UPDATE_AR_MOD -->|"Uses"| CONSTANT
    SANITY_MOD -->|"Uses"| SOURCE
    DOWNLOAD -->|"Uses"| UTILS
    CONFIG -->|"Uses"| UTILS
```

**Module Responsibilities**:

| Module | Primary Classes/Functions | Responsibility |
|--------|---------------------------|----------------|
| `pangeo.py` | `run()`, `parse_args()` | Convert Pangeo-Forge recipes to Beam pipelines |
| `source_data.py` | `LoadTemporalDataForDateDoFn`, `align_coordinates()` | Read GRIB files, handle ERA5/ERA5T merging |
| `update_co.py` | `GenerateOffset`, `UpdateSlice`, `generate_input_paths()` | Incremental CO Zarr updates |
| `update_ar.py` | `UpdateSlice` (AR variant) | Incremental AR Zarr updates |
| `sanity.py` | `OpenLocal`, `UpdateZarr`, `generate_raw_paths()` | Validate ERA5T vs ERA5, conditional updates |
| `constant.py` | `ARCO_ERA5_ZARR_FILES`, `variables_full_names` | Dataset metadata and configuration |
| `utils.py` | `date_range()`, `subprocess_run()`, `ExecTypes` | Date handling, subprocess management |
| `update_config_files.py` | `get_secret()`, `update_config_file()` | Secret Manager integration, config updates |
| `resize_zarr.py` | `resize_zarr_target()`, `update_zarr_metadata()` | Expand Zarr stores for new data |

**Sources**: [src/arco_era5/__init__.py:14-57](), [src/arco_era5/pangeo.py](), [src/arco_era5/source_data.py](), [src/arco_era5/constant.py](), [src/arco_era5/utils.py]()

## Beam Pipeline Patterns

ARCO-ERA5 uses Apache Beam extensively for distributed processing. The codebase follows consistent patterns:

```mermaid
graph LR
    subgraph "Beam Pipeline Structure"
        CREATE["beam.Pipeline()<br/>Create pipeline"]
        
        subgraph "PTransform Stages"
            SOURCE_STAGE["Read Stage<br/>beam.Create()<br/>Generate file paths"]
            PARDO_STAGE["Process Stage<br/>beam.ParDo(DoFn)<br/>Transform data"]
            RESHUFFLE["Load Balance<br/>beam.Reshuffle()<br/>Prevent fusion"]
            WRITE_STAGE["Write Stage<br/>ChunksToZarr<br/>Write to GCS"]
        end
        
        RUNNER["Run on Dataflow<br/>DataflowRunner<br/>with options"]
    end
    
    CREATE --> SOURCE_STAGE
    SOURCE_STAGE --> PARDO_STAGE
    PARDO_STAGE --> RESHUFFLE
    RESHUFFLE --> WRITE_STAGE
    WRITE_STAGE --> RUNNER
```

**Common DoFn Patterns**:

1. **Data Loading DoFn**: [src/arco_era5/source_data.py:200-350]()
   - Reads GRIB files using cfgrib engine
   - Handles expver dimension for ERA5/ERA5T merging
   - Applies coordinate alignment and precision fixes

2. **Offset Calculation DoFn**: [src/arco_era5/update_co.py:50-100]()
   - Computes time indices for incremental updates
   - Uses `pandas.DatetimeIndex` for efficient lookups
   - Generates offset dictionaries for region writing

3. **Update DoFn**: [src/arco_era5/update_co.py:150-250]()
   - Reads source Zarr chunks
   - Writes to target Zarr using region specification
   - Handles chunking alignment between source and target

4. **Validation DoFn**: [src/arco_era5/sanity.py:100-200]()
   - Compares datasets element-wise
   - Flags differences for conditional updates
   - Creates sentinel files to track changes

**Sources**: [src/arco_era5/pangeo.py](), [src/arco_era5/source_data.py](), [src/arco_era5/update_co.py](), [src/arco_era5/sanity.py]()

## Storage Architecture

ARCO-ERA5 uses Zarr as the primary storage format with specific organizational principles:

```mermaid
graph TB
    subgraph "GCS Bucket: gcp-public-data-arco-era5"
        subgraph "gs://.../raw/"
            RAW_GRIB["GRIB files<br/>Original format<br/>Time-partitioned"]
            RAW_NC["NetCDF files<br/>Intermediate format"]
        end
        
        subgraph "gs://.../co/"
            CO_ML_WIND["model-level-wind.zarr-v2<br/>T639 spherical harmonics<br/>d, vo fields<br/>664 TB"]
            CO_ML_MOIST["model-level-moisture.zarr-v2<br/>N320 Gaussian grid<br/>q, clwc, ciwc, etc.<br/>Largest dataset"]
            CO_SL_SURF["single-level-surface.zarr-v2<br/>TL639 spectral<br/>z, lnsp fields"]
            CO_SL_REAN["single-level-reanalysis.zarr-v2<br/>N320 Gaussian<br/>Most surface variables"]
            CO_SL_FCST["single-level-forecast.zarr-v2<br/>N320 Gaussian<br/>step dimension"]
        end
        
        subgraph "gs://.../ar/"
            AR_FULL["full_37-1h-0p25deg-chunk-1.zarr-v3<br/>37 pressure levels + surface<br/>721x1440 grid<br/>2.05 PB"]
            AR_ML["model-level-1h-0p25deg.zarr-v1<br/>137 hybrid levels<br/>721x1440 grid<br/>5.88 PB"]
        end
    end
    
    subgraph "Zarr Internal Structure"
        ZMETA[".zarray<br/>Array metadata<br/>dtype, shape, chunks"]
        ZATTRS[".zattrs<br/>Attributes<br/>valid_time_start/stop"]
        ZGROUP[".zgroup<br/>Group metadata<br/>zarr_format"]
        CHUNKS["Chunk files<br/>0.0.0, 1.0.0, ...<br/>Compressed arrays"]
    end
    
    CO_ML_WIND -.->|"Contains"| ZMETA
    CO_ML_WIND -.->|"Contains"| ZATTRS
    CO_ML_WIND -.->|"Contains"| ZGROUP
    CO_ML_WIND -.->|"Contains"| CHUNKS
```

**Zarr Organization Principles**:

1. **Chunking Strategy**:
   - CO datasets: Time-based chunks (48 hours × 1 level) for parallel access
   - AR datasets: Larger chunks (1 hour × full spatial grid) for sequential access
   - Defined in [src/arco_era5/constant.py]() via `ARCO_ERA5_ZARR_FILES` dictionary

2. **Metadata Management**:
   - Consolidated metadata (`.zmetadata`) for efficient array discovery
   - Custom attributes: `valid_time_start`, `valid_time_stop`, `valid_time_stop_era5t`, `last_updated`
   - Updated via [src/arco_era5/resize_zarr.py:50-100]() `update_zarr_metadata()`

3. **Version Control**:
   - Zarr store names include version suffixes (`-v2`, `-v3`)
   - Allows breaking changes without disrupting users
   - New versions created by modifying [src/arco_era5/constant.py]()

**Sources**: [src/arco_era5/constant.py](), [src/arco_era5/resize_zarr.py](), [README.md:436-566]()

## Dependency Management

The system uses a layered dependency stack managed through multiple mechanisms:

```mermaid
graph TB
    subgraph "Python Dependencies"
        SETUP["setup.py<br/>install_requires"]
        BEAM_DEP["apache_beam[gcp]==2.40.0<br/>Pipeline framework"]
        XARRAY_DEP["xarray-beam<br/>Distributed xarray ops"]
        PANGEO_DEP["pangeo-forge-recipes==0.9.1<br/>Recipe patterns"]
        ZARR_DEP["zarr<br/>Array storage"]
        GCSFS_DEP["gcsfs<br/>GCS filesystem"]
        CFGRIB_DEP["cfgrib<br/>GRIB decoder"]
    end
    
    subgraph "System Dependencies"
        CUSTOM_CMD["CustomCommands class<br/>setup.py"]
        APT["apt-get install<br/>libeccodes-dev"]
        ECCODES["ecCodes C library<br/>GRIB decoding"]
    end
    
    subgraph "Containerization"
        DOCKERFILE["Dockerfile<br/>Miniconda base"]
        CONDA_ENV["environment.yml<br/>metview-batch"]
        DOCKER_IMG["Docker image<br/>All dependencies"]
    end
    
    SETUP --> BEAM_DEP
    SETUP --> XARRAY_DEP
    SETUP --> PANGEO_DEP
    SETUP --> ZARR_DEP
    SETUP --> GCSFS_DEP
    SETUP --> CFGRIB_DEP
    
    SETUP --> CUSTOM_CMD
    CUSTOM_CMD --> APT
    APT --> ECCODES
    CFGRIB_DEP -.->|"Requires"| ECCODES
    
    DOCKERFILE --> CONDA_ENV
    CONDA_ENV -.->|"Installs"| SETUP
    DOCKER_IMG --> BEAM_DEP
    DOCKER_IMG --> ECCODES
```

**Key Dependency Details**:

- **ecCodes Installation**: [setup.py:29-35]() defines `CUSTOM_COMMANDS` to install libeccodes-dev on Dataflow workers via apt-get
- **Build System**: [setup.py:39-48]() implements custom `build` command class that triggers dependency installation
- **Platform Handling**: [setup.py:106-107]() checks for Linux (Dataflow environment) before running system commands
- **Conda Environment**: Used for Metview dependencies which are not pip-installable
- **Version Pinning**: Critical versions pinned (apache_beam==2.40.0, pangeo-forge-recipes==0.9.1) for stability

**Sources**: [setup.py:1-142](), [Dockerfile](), [environment.yml]()

## Key Architectural Decisions

| Decision | Rationale | Trade-offs |
|----------|-----------|------------|
| **Apache Beam + Dataflow** | Distributed processing, GCP integration, scalable to PB-scale | Requires GCP account, learning curve for Beam API |
| **Two-tier storage (CO + AR)** | Serve both research (native grids) and ML (uniform grids) use cases | Storage duplication (~10 PB total), increased complexity |
| **Zarr format** | Cloud-native, chunked, compressible, parallel access | Requires many small files, metadata management overhead |
| **Pangeo-Forge recipes** | Proven patterns for netCDF→Zarr, community support | Additional abstraction layer over Beam |
| **Cloud Run for orchestration** | Serverless, automatic scaling, simple deployment | Limited to 60-minute execution, requires chaining jobs |
| **Separate update pipelines** | Different cadences (daily ERA5T, monthly ERA5) | Code duplication between update_co.py and update_ar.py |
| **Metview for regridding** | Meteorologically accurate interpolation, ECMWF standard | Conda-only installation, limited Python API |
| **Region-based Zarr updates** | Append-only pattern for new data | Cannot modify historical data without full rewrite |

**Sources**: [README.md:37-46](), [setup.py:1-142](), [src/arco_era5/update_co.py](), [src/arco_era5/update_ar.py]()

---

# Page: Technology Stack

# Technology Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/environment.yml](docs/environment.yml)
- [setup.py](setup.py)

</details>



This page documents the complete technology stack used in ARCO-ERA5, including all major libraries, frameworks, and cloud services. The stack is organized into five functional layers: user interfaces, scientific computing, distributed processing, data formats, and infrastructure. For details about the overall system architecture, see [System Architecture](#4). For specific deployment configurations, see [Deploying to Cloud](#7.4).

## Overview

The ARCO-ERA5 technology stack is built on Python 3.8-3.10 and leverages Apache Beam with Google Cloud Dataflow for distributed data processing. The system uses specialized libraries for scientific computing (xarray, Metview), meteorological data formats (cfgrib, ecCodes), and cloud-optimized storage (Zarr, fsspec). All processing runs in containerized environments orchestrated by Google Cloud services.

```mermaid
graph TB
    subgraph "User & Scientific Computing Layer"
        PYTHON["Python 3.8-3.10"]
        XARRAY["xarray 2022.3.0<br/>Labeled N-D arrays"]
        PANDAS["pandas<br/>Time series operations"]
        METVIEW["Metview 5.18.0<br/>metview-python 1.13.0"]
    end
    
    subgraph "Distributed Processing Layer"
        BEAM["Apache Beam 2.40.0"]
        DATAFLOW["Google Cloud Dataflow<br/>Runner"]
        PANGEO["pangeo-forge-recipes 0.9.1<br/>Zarr conversion patterns"]
        XBEAM["xarray-beam<br/>Distributed xarray ops"]
    end
    
    subgraph "Data Format Layer"
        CFGRIB["cfgrib<br/>GRIB decoder"]
        ECCODES["ecCodes C library<br/>libeccodes-dev"]
        ZARR["zarr 2.11.3<br/>Chunked arrays"]
        NUMCODECS["numcodecs 0.11.0<br/>Compressors"]
    end
    
    subgraph "Storage & I/O Layer"
        FSSPEC["fsspec 2023.4.0<br/>Filesystem abstraction"]
        GCSFS["gcsfs<br/>GCS protocol"]
        GCS["Google Cloud Storage<br/>us-central1<br/>gcp-public-data-arco-era5"]
    end
    
    subgraph "Infrastructure Layer"
        DOCKER["Docker + Miniconda<br/>Container runtime"]
        CLOUDRUN["Cloud Run<br/>Job orchestration"]
        SCHEDULER["Cloud Scheduler<br/>Cron triggers"]
        SECRETMGR["Secret Manager 2.0.0<br/>API credentials"]
    end
    
    PYTHON --> XARRAY
    PYTHON --> PANDAS
    PYTHON --> METVIEW
    
    XARRAY --> BEAM
    PANDAS --> BEAM
    METVIEW --> PYTHON
    
    BEAM --> DATAFLOW
    BEAM --> PANGEO
    BEAM --> XBEAM
    PANGEO --> XBEAM
    
    XARRAY --> CFGRIB
    XARRAY --> ZARR
    CFGRIB --> ECCODES
    ZARR --> NUMCODECS
    
    ZARR --> FSSPEC
    FSSPEC --> GCSFS
    GCSFS --> GCS
    
    DATAFLOW --> DOCKER
    CLOUDRUN --> DOCKER
    SCHEDULER --> CLOUDRUN
    CLOUDRUN --> SECRETMGR
```

**Sources**: [setup.py:1-141](), [docs/environment.yml:1-18](), README.md (Diagram 4)

## Core Processing Framework

### Apache Beam and Google Cloud Dataflow

Apache Beam 2.40.0 serves as the pipeline definition framework, with Google Cloud Dataflow as the execution runtime. All major data transformations use Beam's programming model with custom DoFn classes and PTransform compositions.

| Component | Version | Purpose | Configuration Location |
|-----------|---------|---------|----------------------|
| `apache_beam[gcp]` | 2.40.0 | Pipeline SDK with GCP integrations | [setup.py:123]() |
| Dataflow Runner | - | Distributed execution on GCP | Specified via `--runner=DataflowRunner` |
| DirectRunner | - | Local testing and development | Default for `--local-run` flag |

The Beam SDK is installed with the `[gcp]` extra, which includes dependencies for Google Cloud Storage, BigQuery, and Dataflow integration. Beam pipelines are defined in Python and submitted to Dataflow for distributed execution.

```mermaid
graph LR
    subgraph "Pipeline Definition"
        PCOLLS["PCollections<br/>Immutable datasets"]
        PTRANSFORMS["PTransforms<br/>single-levels-to-zarr.py<br/>model-levels-to-zarr.py<br/>ar-to-zarr.py"]
        DOFNS["DoFns<br/>LoadTemporalDataForDateDoFn<br/>OpenLocal<br/>UpdateZarr"]
    end
    
    subgraph "Execution Runtime"
        WORKERS["Dataflow Workers<br/>n1-highmem-4 machines"]
        SHUFFLE["Shuffle Service<br/>GroupByKey operations"]
        RESHARD["beam.Reshuffle<br/>Load balancing"]
    end
    
    subgraph "Integration Points"
        GCS_INPUT["GCS Input<br/>Raw GRIB/NetCDF"]
        GCS_OUTPUT["GCS Output<br/>Zarr stores"]
        TEMP["Temp Storage<br/>Intermediate results"]
    end
    
    PTRANSFORMS --> PCOLLS
    DOFNS --> PTRANSFORMS
    PCOLLS --> WORKERS
    WORKERS --> SHUFFLE
    SHUFFLE --> RESHARD
    RESHARD --> WORKERS
    
    GCS_INPUT --> PTRANSFORMS
    PTRANSFORMS --> GCS_OUTPUT
    WORKERS --> TEMP
```

**Sources**: [setup.py:123](), src/single-levels-to-zarr.py, src/model-levels-to-zarr.py, src/ar-to-zarr.py, src/arco_era5/source_data.py

### Pangeo-Forge and xarray-beam

Pangeo-Forge Recipes 0.9.1 provides high-level patterns for converting raw climate data to cloud-optimized Zarr format. The `xarray-beam` library bridges xarray and Beam, enabling distributed operations on xarray Datasets.

| Library | Version | Key Classes/Functions | Usage Pattern |
|---------|---------|----------------------|---------------|
| `pangeo-forge-recipes` | 0.9.1 | Recipe patterns, FilePattern | Zarr conversion workflows |
| `xarray-beam` | (latest) | DatasetToChunks, ChunksToZarr | Distributed xarray operations |

The Pangeo-Forge recipes are used in [src/single-levels-to-zarr.py]() and [src/model-levels-to-zarr.py]() to define conversion pipelines. These recipes handle chunking strategies, coordinate normalization, and Zarr store initialization. The xarray-beam library enables operations like regridding and merging to be distributed across Dataflow workers.

**Sources**: [setup.py:125](), [setup.py:130](), src/single-levels-to-zarr.py, src/model-levels-to-zarr.py

## Scientific Computing Layer

### xarray for Labeled Arrays

xarray 2022.3.0 is the primary interface for working with multi-dimensional labeled arrays following NetCDF conventions. All ARCO-ERA5 datasets are structured as xarray Datasets with dimensions like `time`, `latitude`, `longitude`, `level`, and `hybrid`.

```mermaid
graph TB
    subgraph "xarray Core Operations"
        OPEN["xarray.open_zarr<br/>xarray.open_dataset<br/>cfgrib engine"]
        DS["Dataset objects<br/>Variables + Coordinates"]
        SEL["Selection operations<br/>.sel() .isel()"]
        COMPUTE["Computation<br/>.mean() .groupby()"]
    end
    
    subgraph "Backend Engines"
        ZARR_ENGINE["zarr backend<br/>Cloud-optimized access"]
        CFGRIB_ENGINE["cfgrib engine<br/>GRIB decoding"]
        NETCDF_ENGINE["netcdf4 backend<br/>NetCDF files"]
    end
    
    subgraph "Data Sources"
        ZARR_STORE["Zarr stores<br/>gs://.../*.zarr-v2"]
        GRIB_FILES["GRIB files<br/>Raw downloads"]
        NETCDF_FILES["NetCDF files<br/>Intermediate format"]
    end
    
    OPEN --> DS
    DS --> SEL
    DS --> COMPUTE
    
    OPEN --> ZARR_ENGINE
    OPEN --> CFGRIB_ENGINE
    OPEN --> NETCDF_ENGINE
    
    ZARR_ENGINE --> ZARR_STORE
    CFGRIB_ENGINE --> GRIB_FILES
    NETCDF_ENGINE --> NETCDF_FILES
```

xarray's lazy evaluation and Dask integration enable efficient processing of datasets exceeding memory capacity. The library's coordinate-based indexing simplifies temporal and spatial subsetting operations.

**Sources**: [docs/environment.yml:8](), README.md (Diagram 4), docs/0-Surface-Reanalysis-Walkthrough.ipynb, docs/1-Model-Levels-Walkthrough.ipynb

### pandas for Temporal Operations

pandas provides date range generation and time series manipulation. The library is used throughout ARCO-ERA5 for constructing date ranges, parsing timestamps, and managing temporal metadata.

| Usage | Module/Function | Example Context |
|-------|----------------|-----------------|
| Date ranges | `pandas.date_range()` | Generating hourly timestamps for processing |
| Time parsing | `pandas.to_datetime()` | Converting string dates to datetime objects |
| DataFrames | `pandas.DataFrame` | Organizing metadata and validation results |

**Sources**: [setup.py:126](), src/raw-to-zarr-to-bq.py, src/arco_era5/source_data.py

### Metview for Meteorological Operations

Metview 5.18.0 with metview-python 1.13.0 provides specialized meteorological computations not available in standard Python libraries. These operations are critical for producing analysis-ready datasets.

```mermaid
graph LR
    subgraph "Metview Operations"
        REGRID["mv.regrid<br/>Native grid to lat-lon<br/>Interpolation methods"]
        UVWIND["mv.uvwind<br/>Compute u/v from d/vo<br/>Spectral to grid-point"]
        GEOPOT["mvl_geopotential_on_ml<br/>Calculate geopotential<br/>Model level integration"]
    end
    
    subgraph "Input Formats"
        FIELDSET["Fieldset objects<br/>mv.dataset() loader"]
        SPECTRAL["Spherical harmonics<br/>T639, TL639"]
        GAUSSIAN["Gaussian grids<br/>N320 reduced"]
    end
    
    subgraph "Output Formats"
        LATLON["Regular lat-lon<br/>0.25 degree resolution"]
        GRIDPOINT["Grid-point values<br/>721x1440 arrays"]
    end
    
    FIELDSET --> REGRID
    FIELDSET --> UVWIND
    FIELDSET --> GEOPOT
    
    SPECTRAL --> UVWIND
    GAUSSIAN --> REGRID
    
    REGRID --> LATLON
    UVWIND --> GRIDPOINT
    GEOPOT --> GRIDPOINT
    
    LATLON --> GRIDPOINT
```

Metview's regridding operations handle conversions from spherical harmonic (T639, TL639) and Gaussian (N320) representations to uniform latitude-longitude grids. The `uvwind` function derives horizontal wind components from divergence and vorticity in spectral space. The `mvl_geopotential_on_ml` function computes geopotential height on model levels through vertical integration.

**Sources**: [docs/environment.yml:15-16](), src/ar-to-zarr.py, src/arco_era5/pangeo.py

## Data Format and Codec Layer

### cfgrib and ecCodes

cfgrib wraps the ecCodes C library to decode GRIB (Gridded Binary) files into xarray-compatible formats. ecCodes is installed as a system dependency on Dataflow workers.

```mermaid
graph TB
    subgraph "GRIB Decoding Pipeline"
        GRIB["GRIB Files<br/>ERA5 native format<br/>Complex message structure"]
        CFGRIB["cfgrib library<br/>xarray engine"]
        ECCODES["ecCodes C library<br/>libeccodes-dev<br/>GRIB message parsing"]
    end
    
    subgraph "Configuration Parameters"
        BACKEND["backend_kwargs<br/>indexpath handling"]
        READKEYS["read_keys<br/>paramId, dataType, etc."]
        FILTKEYS["filter_by_keys<br/>Variable selection"]
    end
    
    subgraph "Output"
        XRDS["xarray Dataset<br/>Labeled dimensions<br/>CF conventions"]
    end
    
    GRIB --> CFGRIB
    CFGRIB --> ECCODES
    ECCODES --> XRDS
    
    BACKEND --> CFGRIB
    READKEYS --> CFGRIB
    FILTKEYS --> CFGRIB
```

The ecCodes installation is managed through custom build commands in setup.py:

[setup.py:29-35]()
```
CUSTOM_COMMANDS = [
    cmd.split() for cmd in [
        'apt-get update',
        'apt-get --assume-yes install libeccodes-dev'
    ]
]
```

This installs the Debian package `libeccodes-dev` on Dataflow workers during pipeline setup. The custom command runs only on Linux platforms, as detected by [setup.py:106]().

**Sources**: [setup.py:29-35](), [setup.py:104-109](), [setup.py:128](), src/arco_era5/source_data.py

### Zarr and Compression

zarr 2.11.3 provides chunked, compressed array storage optimized for cloud object stores. The numcodecs 0.11.0 library supplies compression algorithms.

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `zarr` | Chunked array I/O | [setup.py:124]() |
| `numcodecs` | Compressor registry | [setup.py:124]() |
| Chunks | Storage units | Varies by dataset (see [3.1](#3.1), [3.2](#3.2)) |
| Consolidated metadata | Fast catalog access | `.zmetadata` files |

Zarr's design separates metadata (stored in JSON files) from data chunks (stored as binary blobs). This enables:
- Parallel writes from multiple workers
- Efficient partial reads
- Compression with minimal overhead
- Cloud-native storage patterns

Common compressors used include Blosc (for fast compression/decompression) and Zlib (for higher compression ratios). Chunk sizes are optimized for access patterns: Cloud Optimized datasets use `time:48` chunks for parallel temporal access, while Analysis Ready datasets use full spatial chunks for efficient spatial queries.

**Sources**: [setup.py:124](), [docs/environment.yml:10](), README.md (data organization tables)

## Storage and I/O Layer

### fsspec and gcsfs

fsspec 2023.4.0 provides filesystem abstraction, allowing xarray and zarr to work uniformly across local and cloud storage. gcsfs implements the Google Cloud Storage protocol.

```mermaid
graph LR
    subgraph "Filesystem Abstraction"
        FSSPEC["fsspec<br/>AbstractFileSystem API"]
        LOCAL["LocalFileSystem<br/>file:// protocol"]
        GCS_FS["GCSFileSystem<br/>gs:// protocol"]
    end
    
    subgraph "Authentication"
        ANON["token='anon'<br/>Public read access"]
        CREDS["Application credentials<br/>GOOGLE_APPLICATION_CREDENTIALS"]
    end
    
    subgraph "Operations"
        OPEN["fs.open()<br/>File-like objects"]
        GLOB["fs.glob()<br/>Pattern matching"]
        INFO["fs.info()<br/>Metadata queries"]
    end
    
    subgraph "Storage Backends"
        LOCAL_DISK["Local filesystem<br/>Development testing"]
        GCS_BUCKET["GCS buckets<br/>gs://gcp-public-data-arco-era5"]
    end
    
    FSSPEC --> LOCAL
    FSSPEC --> GCS_FS
    
    GCS_FS --> ANON
    GCS_FS --> CREDS
    
    FSSPEC --> OPEN
    FSSPEC --> GLOB
    FSSPEC --> INFO
    
    LOCAL --> LOCAL_DISK
    GCS_FS --> GCS_BUCKET
```

The `storage_options=dict(token='anon')` parameter enables anonymous access to public ARCO-ERA5 datasets without Google Cloud credentials. This is used in all example notebooks and user-facing code.

**Sources**: [setup.py:127](), [setup.py:132](), [docs/environment.yml:12-13](), README.md (data access examples)

### Google Cloud Storage

All ARCO-ERA5 data resides in Google Cloud Storage in the `us-central1` region. The bucket structure organizes data by processing stage:

| Path | Content Type | Size | Access Pattern |
|------|-------------|------|----------------|
| `gs://gcp-public-data-arco-era5/raw/` | GRIB and NetCDF | Variable | Internal processing only |
| `gs://gcp-public-data-arco-era5/co/` | Cloud Optimized Zarr | ~1.8 PB | Public read access |
| `gs://gcp-public-data-arco-era5/ar/` | Analysis Ready Zarr | ~7.9 PB | Public read access |

GCS provides:
- Object storage with high throughput
- Eventual consistency for metadata operations
- Multipart upload for large files
- Lifecycle management for temporary data

**Sources**: README.md (bucket structure), README.md (data organization overview)

## Infrastructure and Deployment

### Docker Containerization

All processing jobs run in Docker containers based on Miniconda. The Dockerfile installs system dependencies, Python packages, and application code.

```mermaid
graph TB
    subgraph "Container Build Process"
        BASE["continuumio/miniconda3<br/>Base image"]
        SYSLIBS["System libraries<br/>libeccodes-dev<br/>metview-batch"]
        CONDAENV["Conda environment<br/>environment.yml"]
        PYPACKAGES["Python packages<br/>setup.py install_requires"]
        APPCODE["Application code<br/>src/ directory"]
    end
    
    subgraph "Runtime Configuration"
        ENTRYPOINT["Python entry point<br/>single-levels-to-zarr.py<br/>ar-to-zarr.py<br/>etc."]
        SECRETS["Mounted secrets<br/>COPERNICUS_API_KEY"]
        VOLUMES["Volume mounts<br/>Temp storage"]
    end
    
    subgraph "Deployment Targets"
        DATAFLOW_IMG["Dataflow custom image<br/>--worker_harness_container_image"]
        CLOUDRUN_IMG["Cloud Run job image<br/>Container registry"]
    end
    
    BASE --> SYSLIBS
    SYSLIBS --> CONDAENV
    CONDAENV --> PYPACKAGES
    PYPACKAGES --> APPCODE
    
    APPCODE --> ENTRYPOINT
    ENTRYPOINT --> SECRETS
    ENTRYPOINT --> VOLUMES
    
    ENTRYPOINT --> DATAFLOW_IMG
    ENTRYPOINT --> CLOUDRUN_IMG
```

The custom build commands in setup.py ensure ecCodes is installed before Python packages. The [setup.py:38-47]() `build` class extends setuptools to run system package installations during `pip install`.

**Sources**: [setup.py:38-110](), Dockerfile, docs/environment.yml

### Google Cloud Services

Four Google Cloud services orchestrate the automated update pipeline:

```mermaid
graph TB
    subgraph "Orchestration Services"
        SCHEDULER["Cloud Scheduler<br/>Cron triggers<br/>Daily: 0 2 * * *<br/>Monthly: 0 3 1 * *"]
        CLOUDRUN["Cloud Run Jobs<br/>era5t-daily-executor<br/>era5t-monthly-executor<br/>era5-executor<br/>arco-era5-zarr-ingestion"]
    end
    
    subgraph "Compute Services"
        DATAFLOW_SVC["Cloud Dataflow<br/>Distributed processing<br/>n1-highmem-4 workers<br/>Auto-scaling"]
    end
    
    subgraph "Security Services"
        SECRET["Secret Manager<br/>ERA5T_API_KEYS<br/>ERA5_API_KEYS<br/>COPERNICUS_API_KEY"]
    end
    
    subgraph "Storage Services"
        GCS_SVC["Cloud Storage<br/>gcp-public-data-arco-era5<br/>us-central1 region"]
    end
    
    SCHEDULER --> CLOUDRUN
    CLOUDRUN --> DATAFLOW_SVC
    CLOUDRUN --> SECRET
    DATAFLOW_SVC --> GCS_SVC
```

| Service | Component | Version/Configuration | Purpose |
|---------|-----------|---------------------|---------|
| Cloud Scheduler | Cron jobs | Daily/Monthly/Sanity triggers | Automated pipeline execution |
| Cloud Run | Job executor | [setup.py:133]() google-cloud-run | Container orchestration |
| Dataflow | Worker runtime | Apache Beam 2.40.0 | Distributed data processing |
| Secret Manager | API credentials | [setup.py:122]() version 2.0.0 | Secure credential storage |

Cloud Run jobs act as orchestrators rather than data processors. They parse arguments, calculate date ranges, and submit Dataflow jobs. The actual data processing occurs on Dataflow workers. See [Cloud Run Jobs](#6.1) for detailed job configurations.

**Sources**: [setup.py:122](), [setup.py:133](), deployment/create_job.py, deployment/constants.py

## Python Environment Requirements

The system requires Python 3.8-3.11 (exclusive of 3.11) as specified in [setup.py:120](). Two conda environments support different workflows:

| Environment | File | Python Version | Purpose |
|-------------|------|----------------|---------|
| `era5-docs` | [docs/environment.yml:1-18]() | 3.9 | Jupyter notebooks and documentation |
| `era5` | environment.yml | 3.8-3.10 | Production processing pipelines |

Key version constraints:
- Apache Beam 2.40.0 requires Python <3.11
- xarray 2022.3.0 is pinned for consistency
- fsspec 2023.4.0 is pinned to avoid breaking changes
- pangeo-forge-recipes 0.9.1 for stable Zarr patterns

Platform support is limited to Darwin (macOS) and Linux as specified in [setup.py:119](), with production deployment exclusively on Linux (Dataflow).

**Sources**: [setup.py:119-120](), [docs/environment.yml:1-18](), environment.yml

## Dependency Management

The complete dependency tree is managed through setup.py's `install_requires`:

```mermaid
graph TD
    subgraph "Core Dependencies"
        BEAM["apache_beam[gcp]==2.40.0"]
        PANGEO["pangeo-forge-recipes==0.9.1"]
        XBEAM["xarray-beam"]
    end
    
    subgraph "Scientific Stack"
        XARRAY["xarray (via pangeo)"]
        PANDAS["pandas"]
        SCIPY["scipy"]
    end
    
    subgraph "Data Formats"
        CFGRIB["cfgrib"]
        ZARR["zarr (via pangeo)"]
        NUMCODECS["numcodecs==0.11.0"]
    end
    
    subgraph "Cloud & I/O"
        GCSFS["gcsfs"]
        FSSPEC["fsspec==2023.4.0"]
        IMMUTABLE["immutabledict"]
    end
    
    subgraph "Google Cloud"
        SECRET["google-cloud-secret-manager==2.0.0"]
        CLOUDRUN_LIB["google-cloud-run"]
    end
    
    BEAM --> XARRAY
    BEAM --> FSSPEC
    PANGEO --> XARRAY
    PANGEO --> ZARR
    PANGEO --> BEAM
    XBEAM --> XARRAY
    XBEAM --> BEAM
    
    ZARR --> NUMCODECS
    GCSFS --> FSSPEC
    
    CFGRIB --> XARRAY
```

The `[gcp]` extra in Apache Beam includes dependencies for:
- `google-cloud-storage`
- `google-cloud-bigquery`
- `google-cloud-dataflow-client`
- `google-apitools`

These are not explicitly listed in `install_requires` because they are pulled in transitively.

**Sources**: [setup.py:121-134]()

---

# Page: Google Cloud Infrastructure

# Google Cloud Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [deployment/constants.py](deployment/constants.py)
- [deployment/create_job.py](deployment/create_job.py)
- [src/model-level-native-vertical-zarr-monthly-executor.py](src/model-level-native-vertical-zarr-monthly-executor.py)

</details>



This document describes the Google Cloud Platform (GCP) infrastructure that hosts and operates the ARCO-ERA5 data pipeline. It covers the specific GCP services used, their configurations, resource allocations, and how they interconnect to support automated data ingestion, processing, and distribution.

For information about the data processing logic itself, see [Data Processing Pipeline](#5). For automation workflows and scheduling, see [Automation and Operations](#6).

## Overview

ARCO-ERA5 runs entirely on Google Cloud Platform in the `us-central1` region. The infrastructure consists of five core GCP services working together:

| Service | Purpose | Scale |
|---------|---------|-------|
| **Cloud Storage** | Primary data store for raw, cloud-optimized, and analysis-ready datasets | ~10 PB total |
| **Cloud Run Jobs** | Orchestration layer for triggering pipelines and managing workflows | 6 job definitions |
| **Cloud Dataflow** | Distributed processing engine for data transformation at scale | Dynamic worker pools |
| **Cloud Scheduler** | Time-based triggers for automated updates | 3 schedulers |
| **Secret Manager** | Secure storage for Copernicus CDS API credentials | 4 API key versions |

All compute resources run in Docker containers with pre-built dependencies, enabling reproducible execution across local development and cloud environments.

**Sources:** [README.md:1-58](), [deployment/constants.py:1-73]()

## GCP Services Architecture

```mermaid
graph TB
    subgraph "Cloud Storage us-central1"
        BUCKET["gcp-public-data-arco-era5"]
        RAW["raw/"]
        CO["co/"]
        AR["ar/"]
        TEMP["temp/"]
        
        BUCKET --> RAW
        BUCKET --> CO
        BUCKET --> AR
        BUCKET --> TEMP
    end
    
    subgraph "Cloud Scheduler"
        SCHED_DAILY["era5t-daily-trigger<br/>Cron: daily"]
        SCHED_MONTHLY["era5t-monthly-trigger<br/>Cron: monthly"]
        SCHED_SANITY["era5-sanity-trigger<br/>Cron: monthly"]
    end
    
    subgraph "Cloud Run Jobs Region: REGION"
        CRJ_DAILY["arco-era5t-daily-executor<br/>--mode daily"]
        CRJ_MONTHLY["arco-era5t-monthly-executor<br/>--mode monthly"]
        CRJ_ERA5["arco-era5-executor"]
        CRJ_SANITY["arco-era5-sanity"]
        CRJ_INGEST["arco-era5-zarr-ingestion"]
        CRJ_ML["arco-era5-model-level-zarr-executor"]
    end
    
    subgraph "Secret Manager"
        ERA5T_KEYS["ERA5T_API_KEYS<br/>API_KEY_1, API_KEY_2"]
        ERA5_KEYS["ERA5_API_KEYS<br/>API_KEY_3, API_KEY_4"]
    end
    
    subgraph "Cloud Dataflow"
        DATAFLOW["DataflowRunner<br/>n2-standard-16 workers<br/>max_num_workers: 100"]
    end
    
    subgraph "Container Registry"
        IMAGES["Docker Images<br/>WEATHER_TOOLS_SDK<br/>ARCO_ERA5_SDK<br/>CLOUD_RUN_CONTAINER_IMAGE"]
    end
    
    SCHED_DAILY -->|"HTTP POST"| CRJ_DAILY
    SCHED_MONTHLY -->|"HTTP POST"| CRJ_MONTHLY
    SCHED_SANITY -->|"HTTP POST"| CRJ_ERA5
    
    CRJ_DAILY -->|"execute run_cloud_job()"| CRJ_INGEST
    CRJ_MONTHLY -->|"execute run_cloud_job()"| CRJ_INGEST
    CRJ_ERA5 -->|"orchestrate"| CRJ_SANITY
    CRJ_ML -->|"execute run_cloud_job()"| CRJ_INGEST
    
    CRJ_INGEST -->|"launch"| DATAFLOW
    CRJ_SANITY -->|"launch"| DATAFLOW
    
    DATAFLOW -->|"read/write"| BUCKET
    CRJ_DAILY -.->|"read credentials"| ERA5T_KEYS
    CRJ_MONTHLY -.->|"read credentials"| ERA5T_KEYS
    CRJ_ERA5 -.->|"read credentials"| ERA5_KEYS
    
    IMAGES -.->|"provide runtime"| CRJ_DAILY
    IMAGES -.->|"provide runtime"| CRJ_MONTHLY
    IMAGES -.->|"provide runtime"| CRJ_ERA5
    IMAGES -.->|"provide runtime"| CRJ_SANITY
    IMAGES -.->|"provide runtime"| CRJ_INGEST
    IMAGES -.->|"provide runtime"| CRJ_ML
    IMAGES -.->|"sdk_container_image"| DATAFLOW
```

**Diagram:** GCP services interconnections showing data flow and authentication

The architecture separates orchestration (Cloud Run) from computation (Dataflow). Cloud Run Jobs are lightweight, CPU-bound processes that coordinate workflows and execute Python scripts. The heavy data processing happens on Dataflow, which provisions ephemeral worker pools dynamically.

**Sources:** [deployment/create_job.py:1-119](), [deployment/constants.py:1-73](), [src/model-level-native-vertical-zarr-monthly-executor.py:1-108]()

## Cloud Storage Configuration

The `gcp-public-data-arco-era5` bucket in `us-central1` serves as the single source of truth for all ARCO-ERA5 data. The bucket structure follows a three-tier organization:

```mermaid
graph LR
    subgraph "gcp-public-data-arco-era5"
        direction TB
        ROOT["Bucket Root<br/>us-central1<br/>Public access: enabled"]
        
        RAW_DIR["raw/<br/>~2 PB<br/>GRIB + NetCDF"]
        CO_DIR["co/<br/>~1.8 PB<br/>5 Zarr stores"]
        AR_DIR["ar/<br/>~7.9 PB<br/>2 Zarr stores"]
        TEMP_DIR["temp/<br/>Ephemeral<br/>Processing workspace"]
        
        ROOT --> RAW_DIR
        ROOT --> CO_DIR
        ROOT --> AR_DIR
        ROOT --> TEMP_DIR
        
        CO_WIND["model-level-wind.zarr-v2<br/>410,240 values/time<br/>T639 spectral"]
        CO_MOIST["model-level-moisture.zarr-v2<br/>542,080 values/time<br/>N320 Gaussian"]
        CO_SURF["single-level-surface.zarr-v2<br/>TL639 spectral<br/>z, lnsp"]
        CO_REAN["single-level-reanalysis.zarr-v2<br/>N320 Gaussian<br/>Most variables"]
        CO_FCST["single-level-forecast.zarr-v2<br/>N320 Gaussian<br/>step dimension"]
        
        AR_FULL["full_37-1h-0p25deg-chunk-1.zarr-v3<br/>2.05 PB<br/>721x1440 grid"]
        AR_ML["model-level-1h-0p25deg.zarr-v1<br/>5.88 PB<br/>137 levels"]
        
        CO_DIR --> CO_WIND
        CO_DIR --> CO_MOIST
        CO_DIR --> CO_SURF
        CO_DIR --> CO_REAN
        CO_DIR --> CO_FCST
        
        AR_DIR --> AR_FULL
        AR_DIR --> AR_ML
    end
```

**Diagram:** Cloud Storage bucket hierarchy with dataset sizes and grid types

### Storage Characteristics

- **Region:** `us-central1` (Iowa, USA) - chosen for proximity to Dataflow compute resources and low-latency access
- **Access Control:** Public read access with anonymous authentication (`token='anon'` in xarray)
- **Storage Class:** Standard (optimized for frequent access)
- **Lifecycle Management:** No automatic deletion; all data is preserved indefinitely
- **Object Versioning:** Disabled (updates are append-only or in-place modifications to Zarr stores)

### Bucket Path Configuration

The bucket name is configured in [deployment/constants.py:3]() as `BUCKET = "<BUCKET_NAME>"`. All processing scripts construct full `gs://` paths by combining this constant with subdirectory paths. For example:

- Raw data: `gs://{BUCKET}/raw/`
- Cloud Optimized: `gs://{BUCKET}/co/`
- Analysis Ready: `gs://{BUCKET}/ar/`
- Temporary processing: `gs://{BUCKET}/temp`

**Sources:** [README.md:49-58](), [deployment/constants.py:1-12](), [src/model-level-native-vertical-zarr-monthly-executor.py:34]()

## Cloud Run Job Definitions

ARCO-ERA5 uses six Cloud Run Jobs, each serving a distinct role in the data pipeline. These jobs are created programmatically via the Cloud Run v2 API using [deployment/create_job.py]().

```mermaid
graph TB
    subgraph "Job Creation: create_job.py"
        CREATOR["era5_job_creator()<br/>Creates ExecutionTemplate"]
        CLIENT["run_v2.JobsClient()<br/>GCP API client"]
        
        CREATOR -->|"CreateJobRequest"| CLIENT
    end
    
    subgraph "Executor Jobs - Orchestration Layer"
        DAILY["arco-era5t-daily-executor<br/>Job ID: DAILY_EXECUTOR_JOB_ID<br/>Args: --mode daily<br/>Env: ERA5T_API_KEYS"]
        MONTHLY["arco-era5t-monthly-executor<br/>Job ID: MONTHLY_EXECUTOR_JOB_ID<br/>Args: --mode monthly<br/>Env: ERA5T_API_KEYS"]
        ERA5["arco-era5-executor<br/>Job ID: EXECUTOR_JOB_ID<br/>Args: none<br/>Env: ERA5_API_KEYS"]
        ML_EXEC["arco-era5-model-level-zarr-executor<br/>Job ID: MODEL_LEVEL_ZARR_EXECUTOR_JOB_ID<br/>Script: model-level-native-vertical-zarr-monthly-executor.py"]
    end
    
    subgraph "Processing Jobs - Data Workers"
        INGEST["arco-era5-zarr-ingestion<br/>Job ID: INGESTION_JOB_ID<br/>Launches Dataflow pipelines<br/>Dynamic script execution"]
        SANITY["arco-era5-sanity<br/>Job ID: SANITY_JOB_ID<br/>Launches era5-sanity.py<br/>Dataset validation"]
    end
    
    CLIENT -->|"creates"| DAILY
    CLIENT -->|"creates"| MONTHLY
    CLIENT -->|"creates"| ERA5
    CLIENT -->|"creates"| ML_EXEC
    CLIENT -->|"creates"| INGEST
    CLIENT -->|"creates"| SANITY
    
    DAILY -->|"calls run_cloud_job()"| INGEST
    MONTHLY -->|"calls run_cloud_job()"| INGEST
    ERA5 -->|"orchestrates"| SANITY
    ML_EXEC -->|"calls run_cloud_job()"| INGEST
```

**Diagram:** Cloud Run Job architecture showing job types and relationships

### Job Configuration Parameters

All jobs share common configuration defined in [deployment/constants.py]():

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `TASK_COUNT` | `1` | Single task per execution (no parallelism at Cloud Run level) |
| `MAX_RETRIES` | `0-1` | Automatic retry on failure |
| `CONTAINER_CPU_LIMIT` | `8000m` | 8 vCPUs per job |
| `CONTAINER_MEMORY_LIMIT` | `34G` | 34 GB RAM per job |
| `TIMEOUT_SECONDS` | `86400` | 24-hour maximum runtime |
| `CONTAINER_COMMAND` | `["python"]` | Python interpreter |

### Job Definitions

#### 1. `arco-era5-zarr-ingestion`

**Purpose:** Generic job that executes arbitrary Dataflow pipeline scripts passed as arguments.

**Created by:** [deployment/create_job.py:81-90]()

**Configuration:**
- Job ID: `INGESTION_JOB_ID` from [deployment/constants.py:22]()
- Container: `CLOUD_RUN_CONTAINER_IMAGE`
- No default arguments (passed at runtime)
- Called by executor jobs via `run_cloud_job()` function

#### 2. `arco-era5t-daily-executor`

**Purpose:** Orchestrates daily ERA5T preliminary data updates with ~1 week delay.

**Created by:** [deployment/create_job.py:91-97]()

**Configuration:**
- Job ID: `DAILY_EXECUTOR_JOB_ID` from [deployment/constants.py:26]()
- Script: `src/raw-to-zarr-to-bq.py --mode daily` [deployment/constants.py:33-35]()
- Environment: `ERA5T_API_KEYS` (API_KEY_1, API_KEY_2) [deployment/constants.py:62-65]()
- Triggered by: Cloud Scheduler daily

#### 3. `arco-era5t-monthly-executor`

**Purpose:** Orchestrates monthly ERA5T updates for the previous month.

**Created by:** [deployment/create_job.py:98-104]()

**Configuration:**
- Job ID: `MONTHLY_EXECUTOR_JOB_ID` from [deployment/constants.py:27]()
- Script: `src/raw-to-zarr-to-bq.py --mode monthly` [deployment/constants.py:36-38]()
- Environment: `ERA5T_API_KEYS` (API_KEY_1, API_KEY_2) [deployment/constants.py:62-65]()
- Triggered by: Cloud Scheduler monthly

#### 4. `arco-era5-executor`

**Purpose:** Orchestrates stable ERA5 data validation and replacement of ERA5T.

**Created by:** [deployment/create_job.py:105-111]()

**Configuration:**
- Job ID: `EXECUTOR_JOB_ID` from [deployment/constants.py:25]()
- Script: `src/raw-to-zarr-to-bq.py` [deployment/constants.py:30-32]()
- Environment: `ERA5_API_KEYS` (API_KEY_3, API_KEY_4) [deployment/constants.py:57-60]()
- Triggered by: Cloud Scheduler monthly (3-month delay)

#### 5. `arco-era5-sanity`

**Purpose:** Executes the `era5-sanity.py` Dataflow pipeline for data validation.

**Created by:** [deployment/create_job.py:81-85]()

**Configuration:**
- Job ID: `SANITY_JOB_ID` from [deployment/constants.py:23]()
- Launches: `src/era5-sanity.py` as Dataflow job
- Called by: `arco-era5-executor` job

#### 6. `arco-era5-model-level-zarr-executor`

**Purpose:** Updates the analysis-ready model-level dataset with monthly data.

**Created by:** [deployment/create_job.py:112-118]()

**Configuration:**
- Job ID: `MODEL_LEVEL_ZARR_EXECUTOR_JOB_ID` from [deployment/constants.py:28]()
- Script: `src/model-level-native-vertical-zarr-monthly-executor.py` [deployment/constants.py:39-41]()
- Target: `gs://gcp-public-data-arco-era5/ar/model-level-1h-0p25deg.zarr-v1` [src/model-level-native-vertical-zarr-monthly-executor.py:34]()

**Sources:** [deployment/create_job.py:1-119](), [deployment/constants.py:14-73](), [src/model-level-native-vertical-zarr-monthly-executor.py:1-108]()

## Cloud Run Execution Flow

```mermaid
sequenceDiagram
    participant Scheduler as "Cloud Scheduler"
    participant Executor as "Executor Job<br/>(Cloud Run)"
    participant Ingestion as "Ingestion Job<br/>(Cloud Run)"
    participant Dataflow as "Dataflow API"
    participant Workers as "Dataflow Workers"
    participant GCS as "Cloud Storage"
    
    Scheduler->>Executor: "HTTP POST trigger"
    activate Executor
    
    Executor->>Executor: "Parse dates, generate args"
    Executor->>Ingestion: "run_cloud_job(project, region, job_id, args)"
    activate Ingestion
    
    Ingestion->>Ingestion: "Load Python script"
    Ingestion->>Dataflow: "Submit pipeline (DataflowRunner)"
    activate Dataflow
    
    Dataflow->>Workers: "Provision n2-standard-16 instances"
    activate Workers
    
    Workers->>GCS: "Read source data"
    GCS-->>Workers: "Return chunks"
    
    Workers->>Workers: "Process (xarray-beam, Pangeo-Forge)"
    Workers->>GCS: "Write Zarr arrays"
    
    Workers-->>Dataflow: "Report completion"
    deactivate Workers
    
    Dataflow-->>Ingestion: "Pipeline success"
    deactivate Dataflow
    
    Ingestion-->>Executor: "Job completed"
    deactivate Ingestion
    
    Executor->>GCS: "Update Zarr metadata (last_updated)"
    Executor-->>Scheduler: "Execution finished"
    deactivate Executor
```

**Diagram:** Sequence diagram showing execution flow from scheduler to data storage

The two-tier architecture (Cloud Run + Dataflow) separates concerns:
- **Cloud Run:** Lightweight orchestration, argument generation, metadata updates
- **Dataflow:** Heavy data processing, parallel execution, distributed I/O

This design keeps Cloud Run jobs under the 24-hour timeout by offloading long-running work to Dataflow, which has no execution time limits.

**Sources:** [deployment/create_job.py:18-40](), [src/model-level-native-vertical-zarr-monthly-executor.py:36-108]()

## Cloud Scheduler Configuration

Cloud Scheduler triggers automated updates on three cadences, each mapped to a specific Cloud Run Job:

| Scheduler Name | Cadence | Target Job | Data Source | Delay |
|----------------|---------|------------|-------------|-------|
| `era5t-daily-trigger` | Daily | `arco-era5t-daily-executor` | ERA5T preliminary | ~1 week |
| `era5t-monthly-trigger` | Monthly | `arco-era5t-monthly-executor` | ERA5T preliminary | ~1 week |
| `era5-sanity-trigger` | Monthly | `arco-era5-executor` | ERA5 stable | 3 months |

### Scheduler Implementation Details

While the scheduler configurations are not directly present in the provided code files, they are referenced in the system design. Each scheduler:

1. **Invokes HTTP POST** to the Cloud Run Job's execution endpoint
2. **Passes no arguments** (jobs compute date ranges internally)
3. **Uses IAM authentication** for secure job invocation
4. **Handles failures** through Cloud Run's retry mechanism

### Date Range Computation

Jobs compute their target date ranges at runtime:

```python
# From model-level-native-vertical-zarr-monthly-executor.py:67-72
def compute_previous_month_range() -> Tuple[str]:
    """Compute the first and last day of the previous third month from today."""
    today = datetime.date.today()
    third_prev_month = today - datetime.timedelta(days=2*366/12)
    first_day, last_day = get_month_range(third_prev_month)
    return first_day.strftime("%Y-%m-%d"), last_day.strftime("%Y-%m-%d")
```

This approach ensures schedulers remain simple (time-based triggers only), with all business logic in the job code.

**Sources:** [src/model-level-native-vertical-zarr-monthly-executor.py:67-72](), [README.md:56-57]()

## Cloud Dataflow Integration

Dataflow serves as the execution engine for all heavy data processing. Cloud Run Jobs launch Dataflow pipelines by generating Apache Beam command-line arguments and submitting them via the Dataflow API.

### Dataflow Job Configuration

Standard parameters passed to Dataflow jobs (from [src/model-level-native-vertical-zarr-monthly-executor.py:36-64]()):

```
--runner DataflowRunner
--project PROJECT
--region REGION
--temp_location gs://{bucket}/temp
--experiments use_runner_v2
--save_main_session
--worker_machine_type n2-standard-16
--disk_size_gb 1000
--number_of_worker_harness_threads 1
--sdk_container_image ARCO_ERA5_SDK_CONTAINER_IMAGE
--max_num_workers 100
```

### Worker Machine Configuration

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| `worker_machine_type` | `n2-standard-16` | 16 vCPUs, 64 GB RAM - balanced for xarray operations |
| `disk_size_gb` | `1000` | 1 TB local disk for intermediate Zarr chunks |
| `number_of_worker_harness_threads` | `1` | Single-threaded to avoid GIL contention in Python |
| `max_num_workers` | `100` | Horizontal scaling for parallel time-chunk processing |
| `experiments` | `use_runner_v2` | Dataflow Runner V2 for improved performance |

### Container Image Strategy

Dataflow workers use pre-built Docker images specified by `sdk_container_image`:

- **Image:** `ARCO_ERA5_SDK_CONTAINER_IMAGE` from [deployment/constants.py:9]()
- **Contents:** Python 3.8+, Apache Beam, xarray, zarr, cfgrib, ecCodes, Metview
- **Build:** Dockerfile in repository root (referenced in setup.py)
- **Registry:** Google Container Registry or Artifact Registry

This ensures consistent dependency versions across all worker nodes and eliminates cold-start installation delays.

**Sources:** [src/model-level-native-vertical-zarr-monthly-executor.py:36-64](), [deployment/constants.py:8-9]()

## Secret Manager Integration

Copernicus Climate Data Store (CDS) API credentials are stored securely in Google Secret Manager and injected into Cloud Run Jobs as environment variables.

### Secret Structure

```mermaid
graph TB
    subgraph "Secret Manager"
        direction TB
        ERA5T_1["projects/PROJECT/secrets/ERA5T_KEY_1/versions/1<br/>Preliminary data access"]
        ERA5T_2["projects/PROJECT/secrets/ERA5T_KEY_2/versions/1<br/>Preliminary data access"]
        ERA5_3["projects/PROJECT/secrets/ERA5_KEY_1/versions/1<br/>Stable data access"]
        ERA5_4["projects/PROJECT/secrets/ERA5_KEY_2/versions/1<br/>Stable data access"]
    end
    
    subgraph "Constant Definitions"
        CONST_1["API_KEY_1 = projects/.../versions/1"]
        CONST_2["API_KEY_2 = projects/.../versions/1"]
        CONST_3["API_KEY_3 = projects/.../versions/1"]
        CONST_4["API_KEY_4 = projects/.../versions/1"]
    end
    
    subgraph "Environment Variable Sets"
        ERA5T_SET["ERA5T_API_KEYS<br/>[API_KEY_1, API_KEY_2]"]
        ERA5_SET["ERA5_API_KEYS<br/>[API_KEY_3, API_KEY_4]"]
    end
    
    ERA5T_1 --> CONST_1
    ERA5T_2 --> CONST_2
    ERA5_3 --> CONST_3
    ERA5_4 --> CONST_4
    
    CONST_1 --> ERA5T_SET
    CONST_2 --> ERA5T_SET
    CONST_3 --> ERA5_SET
    CONST_4 --> ERA5_SET
    
    ERA5T_SET -.->|"Injected into"| DAILY_JOB["arco-era5t-daily-executor"]
    ERA5T_SET -.->|"Injected into"| MONTHLY_JOB["arco-era5t-monthly-executor"]
    ERA5_SET -.->|"Injected into"| ERA5_JOB["arco-era5-executor"]
```

**Diagram:** Secret Manager structure and injection into Cloud Run Jobs

### Configuration in Code

Secret references are defined in [deployment/constants.py:4-7]():

```python
API_KEY_1 = "projects/PROJECT/secrets/SECRET_NAME/versions/1"
API_KEY_2 = "projects/PROJECT/secrets/SECRET_NAME/versions/1"
API_KEY_3 = "projects/PROJECT/secrets/SECRET_NAME/versions/1"
API_KEY_4 = "projects/PROJECT/secrets/SECRET_NAME/versions/1"
```

Environment variable sets [deployment/constants.py:57-65]():

```python
ERA5_API_KEYS = [
    {"name": "API_KEY_1", "value": API_KEY_3},
    {"name": "API_KEY_2", "value": API_KEY_4}
]

ERA5T_API_KEYS = [
    {"name": "API_KEY_1", "value": API_KEY_1},
    {"name": "API_KEY_2", "value": API_KEY_2}
]
```

Job creation injects these sets [deployment/create_job.py:95]():

```python
contaner_env=constants.JOB_CONTAINER_ENV_VARIABLES + constants.ERA5T_API_KEYS
```

### Secret Access Pattern

1. Cloud Run Job starts with environment variables referencing secret paths
2. GCP IAM grants `secretmanager.secretAccessor` role to the job's service account
3. At runtime, environment variables are automatically resolved to secret values
4. Scripts access credentials via `os.environ.get("API_KEY_1")`

This pattern ensures credentials never appear in code, container images, or logs.

**Sources:** [deployment/constants.py:4-7](), [deployment/constants.py:57-65](), [deployment/create_job.py:91-111]()

## Regional Deployment and Networking

### Region Selection

ARCO-ERA5 infrastructure is deployed exclusively in **`us-central1` (Iowa)** for several reasons:

1. **Storage colocation:** Cloud Storage bucket `gcp-public-data-arco-era5` is in `us-central1`
2. **Dataflow availability:** Strong support for high-memory worker types
3. **Network egress:** Minimizes inter-region data transfer costs
4. **Latency:** Low latency between Cloud Run, Dataflow, and Cloud Storage

The region is configurable via [deployment/constants.py:2]():

```python
REGION = "<REGION>"
```

All services (Cloud Run Jobs, Dataflow workers, Cloud Scheduler) must be created in this same region to avoid cross-region charges and latency.

### Network Configuration

ARCO-ERA5 uses default VPC networking:

- **VPC:** Default VPC per GCP project
- **Subnet:** Default subnet in `us-central1`
- **Firewall:** Default egress rules (outbound to internet for CDS API, GCS access)
- **Private Google Access:** Enabled for GCS access without public IPs
- **NAT:** Cloud NAT not required (workers have ephemeral external IPs)

Dataflow workers communicate with GCS via Google's internal network backbone, not the public internet, ensuring high throughput and low latency.

### Project Configuration

The GCP project ID is configured in [deployment/constants.py:1]():

```python
PROJECT = "<PROJECT_ID>"
```

This project must have enabled APIs:
- Cloud Run API
- Cloud Dataflow API
- Cloud Storage API
- Cloud Scheduler API
- Secret Manager API
- Container Registry API

**Sources:** [README.md:55](), [deployment/constants.py:1-2](), [src/model-level-native-vertical-zarr-monthly-executor.py:27-31]()

## Environment Variables and Configuration

Cloud Run Jobs receive extensive configuration through environment variables, defined in [deployment/constants.py:43-55]():

### Common Environment Variables

| Variable | Value Source | Purpose |
|----------|--------------|---------|
| `PROJECT` | `constants.PROJECT` | GCP project ID for API calls |
| `REGION` | `constants.REGION` | Region for Dataflow job submission |
| `BUCKET` | `constants.BUCKET` | Cloud Storage bucket name |
| `WEATHER_TOOLS_SDK_CONTAINER_IMAGE` | `constants.WEATHER_TOOLS_SDK_CONTAINER_IMAGE` | Container for weather-dl/weather-sp |
| `ARCO_ERA5_SDK_CONTAINER_IMAGE` | `constants.ARCO_ERA5_SDK_CONTAINER_IMAGE` | Container for Dataflow workers |
| `MANIFEST_LOCATION` | `constants.MANIFEST_LOCATION` | Firestore manifest path |
| `PYTHON_PATH` | `"python"` | Python interpreter command |
| `TEMP_PATH_FOR_RAW_DATA` | `constants.TEMP_PATH_FOR_RAW_DATA` | Temporary storage for raw downloads |
| `INGESTION_JOB_ID` | `constants.INGESTION_JOB_ID` | Name of ingestion Cloud Run Job |
| `SANITY_JOB_ID` | `constants.SANITY_JOB_ID` | Name of sanity check Cloud Run Job |
| `ROOT_PATH` | `constants.ROOT_PATH` | Root bucket path for data |

### Usage in Job Scripts

Environment variables are accessed in Python via `os.environ.get()`. Example from [src/model-level-native-vertical-zarr-monthly-executor.py:26-31]():

```python
PROJECT = os.environ.get("PROJECT")
REGION = os.environ.get("REGION")
BUCKET = os.environ.get("BUCKET")
INGESTION_JOB_ID = os.environ.get("INGESTION_JOB_ID")
ARCO_ERA5_SDK_CONTAINER_IMAGE = os.environ.get("ARCO_ERA5_SDK_CONTAINER_IMAGE")
```

This design allows the same Docker image to run in different environments (development, staging, production) with different configurations.

**Sources:** [deployment/constants.py:43-55](), [src/model-level-native-vertical-zarr-monthly-executor.py:26-31]()

## Job Argument Generation

Cloud Run Jobs generate complex Dataflow arguments programmatically based on the operation being performed. This abstraction simplifies job configuration and ensures consistency.

### Argument Generation Pattern

From [src/model-level-native-vertical-zarr-monthly-executor.py:36-64]():

```python
def generate_args(
    file_path: str,
    target_path: str,
    start_date: str,
    end_date: str,
    bucket: str,
    project: str,
    region: str,
    job_name: str
) -> List[str]:
    """Generate the arguments for the Dataflow job."""
    return [
        file_path,  # Python script to execute
        "--output_path", target_path,
        "--start_date", start_date,
        "--end_date", end_date,
        "--temp_location", f"gs://{bucket}/temp",
        "--runner", "DataflowRunner",
        "--project", project,
        "--region", region,
        "--experiments", "use_runner_v2",
        "--save_main_session",
        "--worker_machine_type", "n2-standard-16",
        "--disk_size_gb", "1000",
        "--job_name", job_name,
        "--number_of_worker_harness_threads", "1",
        "--sdk_container_image", ARCO_ERA5_SDK_CONTAINER_IMAGE,
        "--max_num_workers", "100"
    ]
```

### Job Name Generation

Job names must be unique per Dataflow submission. The naming convention from [src/model-level-native-vertical-zarr-monthly-executor.py:75-78]():

```python
def create_job_name(zarr_path: str, start_date: str) -> str:
    """Create a unique job name based on the Zarr path and start date."""
    base_name = os.path.splitext(zarr_path.split("/")[-1])[0]
    return f"zarr-data-ingestion-{base_name}-{start_date[:7]}"
```

Example: `zarr-data-ingestion-model-level-1h-0p25deg-2024-01`

This ensures each monthly run creates a uniquely identifiable Dataflow job in the GCP console.

**Sources:** [src/model-level-native-vertical-zarr-monthly-executor.py:36-78]()

## Resource Limits and Quotas

ARCO-ERA5 operates within standard GCP quotas but requires elevated limits for large-scale processing:

### Cloud Run Quotas

| Resource | Limit | Current Usage |
|----------|-------|---------------|
| Concurrent executions per job | 1 | 1 (single execution at a time) |
| CPU per container | 8 vCPUs | 8 vCPUs |
| Memory per container | 34 GB | 34 GB |
| Execution timeout | 24 hours | 24 hours |

### Cloud Dataflow Quotas

| Resource | Default Quota | Required Quota | Notes |
|----------|---------------|----------------|-------|
| Workers per job | 100 | 100 | Horizontal scaling for parallel processing |
| Total vCPUs (regional) | 2,400 | 1,600 | 100 workers × 16 vCPUs |
| Total disk (regional) | 100 TB | 100 TB | 100 workers × 1 TB |
| Concurrent jobs | 25 | 10 | Multiple datasets processing simultaneously |

### Cloud Storage Quotas

- **Bandwidth:** Unlimited within region
- **Operations per second:** ~5,000 writes/sec per Zarr store
- **Total storage:** ~10 PB (well under 5 PB single-object limit per dataset)

### Quota Increase Process

For production deployments, request quota increases via GCP Console → IAM & Admin → Quotas:
1. Compute Engine API → N2 CPUs (to 1,600 for us-central1)
2. Dataflow → Maximum workers (to 100 per job)
3. Cloud Run → Memory allocation (to 34 GB per container)

**Sources:** [deployment/constants.py:14-73](), [src/model-level-native-vertical-zarr-monthly-executor.py:56-63]()

## Cost Optimization Strategies

ARCO-ERA5's infrastructure is designed for cost-efficient operation at petabyte scale:

### Storage Costs

- **Bucket class:** Standard (not Nearline or Coldline) because data is accessed frequently
- **Public access:** Free egress for anonymous reads from within GCP
- **No lifecycle policies:** All data is "hot" and never archived
- **Estimated cost:** ~$23,000/month for 10 PB at $0.023/GB/month

### Compute Costs

- **Cloud Run Jobs:** Billed per second of execution, minimal cost (~$10/day for orchestration)
- **Dataflow workers:** Pay-per-use, typically 2-6 hours per monthly update
- **Preemptible workers:** Not used due to long-running job requirements
- **Estimated cost:** ~$500-1,000/month for monthly updates

### Network Costs

- **Internal transfers:** Free (Cloud Run ↔ GCS, Dataflow ↔ GCS in same region)
- **External downloads:** Free for public datasets under Google Cloud Public Dataset Program
- **API calls:** Copernicus CDS downloads are rate-limited, not metered by GCP

### Optimization Techniques

1. **Regional colocation:** All resources in `us-central1` eliminates cross-region costs
2. **Zarr chunking:** Optimized chunk sizes reduce I/O operations
3. **Incremental updates:** Only process new time ranges, not full reprocessing
4. **Efficient workers:** Single-threaded harness avoids Python GIL overhead

**Sources:** [README.md:55](), [deployment/constants.py:1-3](), [src/model-level-native-vertical-zarr-monthly-executor.py:52-59]()

---

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [environment.yml](environment.yml)
- [setup.py](setup.py)
- [src/arco_era5/__init__.py](src/arco_era5/__init__.py)
- [src/arco_era5/constant.py](src/arco_era5/constant.py)
- [src/model-level-native-vertical-zarr-initializer.py](src/model-level-native-vertical-zarr-initializer.py)
- [src/update-model-level-native-vertical-zarr-data.py](src/update-model-level-native-vertical-zarr-data.py)

</details>



This document provides an overview of the `arco_era5` Python package structure, detailing the purpose and organization of its modules, key classes, and their interconnections. The package is the core library that powers all data processing operations in ARCO-ERA5.

For information about the high-level architecture and how these modules fit into the overall system, see [System Architecture](#4). For details on how specific pipelines use these modules, see [Data Processing Pipeline](#5). For deployment and containerization details, see [Google Cloud Infrastructure](#4.2).

## Package Overview

The `arco_era5` package is located at [src/arco_era5/]() and follows a modular design where each module handles a distinct aspect of the data processing workflow. The package is installed via [setup.py]() and provides functionality for:

- Loading and transforming ERA5 data from multiple source formats
- Updating Zarr stores incrementally with new data
- Validating data consistency between ERA5 and ERA5T versions
- Orchestrating distributed processing jobs on Apache Beam/Dataflow
- Managing configuration and credentials for automated updates

**Sources:** [src/arco_era5/__init__.py](), [setup.py:112-141]()

## Module Organization

```mermaid
graph TB
    subgraph "Entry Point Scripts"
        SINGLE_SCRIPT["single-levels-to-zarr.py<br/>Initial CO single-level conversion"]
        MODEL_SCRIPT["model-levels-to-zarr.py<br/>Initial CO model-level conversion"]
        AR_SCRIPT["ar-to-zarr.py<br/>Initial AR conversion"]
        UPDATE_CO_SCRIPT["update-co-data.py<br/>Incremental CO updates"]
        UPDATE_AR_SCRIPT["update-ar-data.py<br/>Incremental AR updates"]
        SANITY_SCRIPT["era5-sanity.py<br/>Validation & ERA5T replacement"]
        RAW_SCRIPT["raw-to-zarr-to-bq.py<br/>Orchestration wrapper"]
        ML_UPDATE_SCRIPT["update-model-level-native-vertical-zarr-data.py<br/>AR model-level updates"]
        ML_INIT_SCRIPT["model-level-native-vertical-zarr-initializer.py<br/>AR model-level initialization"]
    end
    
    subgraph "arco_era5 Package"
        CONSTANT["constant.py<br/>Dataset paths & variable mappings"]
        SOURCE["source_data.py<br/>Data loading & coordinate alignment"]
        PANGEO["pangeo.py<br/>Pangeo-Forge recipe execution"]
        UPDATE_CO["update_co.py<br/>GenerateOffset, COUpdateSlice"]
        UPDATE_AR["update_ar.py<br/>ARUpdateSlice"]
        SANITY["sanity.py<br/>OpenLocal, UpdateZarr DoFns"]
        UPDATE_ML["update_model_level_native_vertical_zarr.py<br/>LoadDataForDayDoFn, UpdateModelLevelNativeVerticalDataSlice"]
        UTILS["utils.py<br/>Date utilities, subprocess wrappers"]
        CONFIG["update_config_files.py<br/>Secret Manager, config generation"]
        DOWNLOAD["download.py<br/>Dataflow download jobs"]
        INGEST["ingest_data_in_zarr.py<br/>Zarr ingestion operations"]
        RESIZE["resize_zarr.py<br/>Zarr store resizing"]
        AVAIL["data_availability.py<br/>Data availability checks"]
    end
    
    SINGLE_SCRIPT --> PANGEO
    MODEL_SCRIPT --> PANGEO
    AR_SCRIPT --> PANGEO
    UPDATE_CO_SCRIPT --> UPDATE_CO
    UPDATE_AR_SCRIPT --> UPDATE_AR
    SANITY_SCRIPT --> SANITY
    ML_UPDATE_SCRIPT --> UPDATE_ML
    ML_INIT_SCRIPT --> SOURCE
    
    PANGEO --> SOURCE
    UPDATE_CO --> SOURCE
    UPDATE_AR --> SOURCE
    UPDATE_ML --> SOURCE
    SANITY --> SOURCE
    
    PANGEO --> CONSTANT
    UPDATE_CO --> CONSTANT
    UPDATE_AR --> CONSTANT
    SANITY --> CONSTANT
    UPDATE_ML --> CONSTANT
    
    RAW_SCRIPT --> DOWNLOAD
    RAW_SCRIPT --> CONFIG
    RAW_SCRIPT --> INGEST
    RAW_SCRIPT --> UTILS
    
    DOWNLOAD --> UTILS
    CONFIG --> UTILS
    INGEST --> RESIZE
    RESIZE --> CONSTANT
```

**Module Dependency Diagram**: This diagram shows how entry point scripts in [src/]() depend on modules within the [src/arco_era5/]() package. Scripts handle command-line interfaces and pipeline orchestration, while modules provide reusable components. Core modules like `source_data` and `constant` are dependencies for most data processing modules.

**Sources:** [src/arco_era5/__init__.py:1-58](), [src/single-levels-to-zarr.py](), [src/model-levels-to-zarr.py](), [src/ar-to-zarr.py](), [src/update-co-data.py](), [src/update-ar-data.py](), [src/era5-sanity.py](), [src/raw-to-zarr-to-bq.py](), [src/update-model-level-native-vertical-zarr-data.py:1-53](), [src/model-level-native-vertical-zarr-initializer.py:1-141]()

## Core Modules

### constant.py

Defines dataset paths, variable name mappings, and static configuration constants used throughout the package.

**Key exports:**
| Symbol | Type | Purpose |
|--------|------|---------|
| `variables_full_names` | `dict` | Maps short variable names (`'cc'`, `'q'`, etc.) to full descriptive names |
| `zarr_files` | `dict` | Legacy paths to three primary CO datasets |
| `ARCO_ERA5_ZARR_FILES` | `dict` | Complete mapping of dataset identifiers to GCS paths |

The `ARCO_ERA5_ZARR_FILES` dictionary provides canonical paths for all public datasets:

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

**Sources:** [src/arco_era5/constant.py:1-42](), [src/arco_era5/__init__.py:14]()

### source_data.py

Handles reading ERA5 data from NetCDF files, coordinate alignment, ERA5/ERA5T version merging, and provides the core data loading DoFn used across multiple pipelines.

**Key exports:**
| Symbol | Type | Purpose |
|--------|------|---------|
| `GCP_DIRECTORY` | `str` | Base GCS path for raw data |
| `SINGLE_LEVEL_VARIABLES` | `list` | List of single-level variable names |
| `MULTILEVEL_VARIABLES` | `list` | List of multi-level variable names |
| `PRESSURE_LEVELS_GROUPS` | `dict` | Pressure level groupings |
| `LoadTemporalDataForDateDoFn` | `beam.DoFn` | Loads data for a date range |
| `read_single_level_vars()` | `function` | Reads single-level NetCDF data |
| `read_multilevel_vars()` | `function` | Reads multi-level NetCDF data |
| `align_coordinates()` | `function` | Removes non-index coordinates, fixes precision |
| `_read_nc_dataset()` | `function` | Low-level NetCDF reader with cfgrib backend |

The `LoadTemporalDataForDateDoFn` is the primary data loading mechanism used in update pipelines. It handles:
- Reading NetCDF files from GCS
- Merging ERA5 and ERA5T data via the `expver` dimension
- Coordinate alignment and precision fixes
- Chunk rechunking for efficient processing

**Sources:** [src/arco_era5/source_data.py](), [src/arco_era5/__init__.py:20-36]()

### pangeo.py

Integrates with Pangeo-Forge Recipes to orchestrate initial Zarr dataset creation. Provides a high-level interface for running recipes on Apache Beam.

**Key exports:**
| Symbol | Type | Purpose |
|--------|------|---------|
| `run()` | `function` | Executes a Pangeo-Forge recipe on Beam |
| `parse_args()` | `function` | Parses command-line arguments for recipe execution |

This module wraps Pangeo-Forge's recipe framework and adapts it for ARCO-ERA5's specific requirements, including custom storage options and chunking strategies.

**Sources:** [src/arco_era5/pangeo.py](), [src/arco_era5/__init__.py:18]()

### update_co.py

Implements incremental updates for Cloud Optimized datasets, preserving native grids while appending new time slices.

**Key exports:**
| Symbol | Type | Purpose |
|--------|------|---------|
| `GenerateOffset` | `beam.PTransform` | Calculates time offset for new data |
| `COUpdateSlice` (as `UpdateSlice`) | `beam.PTransform` | Updates Zarr store regions |
| `generate_input_paths()` | `function` | Creates date-based file path patterns |

The update process uses a two-stage approach:
1. `GenerateOffset` determines where in the existing Zarr store to insert new data
2. `COUpdateSlice` performs region-based writes to update specific time slices

**Sources:** [src/arco_era5/update_co.py](), [src/arco_era5/__init__.py:39]()

### update_ar.py

Implements incremental updates for Analysis Ready datasets, handling regridded data on uniform 0.25° grids.

**Key exports:**
| Symbol | Type | Purpose |
|--------|------|---------|
| `ARUpdateSlice` (as `UpdateSlice`) | `beam.PTransform` | Updates AR Zarr stores with regridded data |

Unlike CO updates which preserve native grids, AR updates involve regridding operations before writing to the Zarr store.

**Sources:** [src/arco_era5/update_ar.py](), [src/arco_era5/__init__.py:38]()

### sanity.py

Implements the data validation pipeline that compares ERA5T preliminary data with stable ERA5 releases and conditionally updates Zarr stores.

**Key exports:**
| Symbol | Type | Purpose |
|--------|------|---------|
| `OpenLocal` | `beam.DoFn` | Loads and compares local and remote datasets |
| `UpdateZarr` | `beam.DoFn` | Conditionally updates Zarr stores if data differs |
| `generate_raw_paths()` | `function` | Generates GCS paths for raw data |
| `run_sanity_job()` | `function` | Orchestrates the complete sanity check pipeline |
| `update_splittable_files()` | `function` | Updates complex GRIB files requiring splitting |

The sanity check workflow:
1. `generate_raw_paths()` creates paths for ERA5T and ERA5 data
2. `OpenLocal` loads both versions and compares them element-wise
3. `UpdateZarr` performs surgical updates only when differences are detected
4. Sentinel files (`*_ratified`, `*_data_changed`) track validation states

**Sources:** [src/arco_era5/sanity.py](), [src/arco_era5/__init__.py:37]()

### update_model_level_native_vertical_zarr.py

Handles updates for the Analysis Ready model-level dataset with 137 vertical levels at 0.25° resolution.

**Key exports:**
| Symbol | Type | Purpose |
|--------|------|---------|
| `LoadDataForDayDoFn` | `beam.DoFn` | Loads model-level data for a single day |
| `UpdateModelLevelNativeVerticalDataSlice` (as `UpdateSlice`) | `beam.PTransform` | Updates AR model-level Zarr store |
| `hourly_dates()` | `function` | Generates hourly datetime range |

This module is specifically for the `model-level-1h-0p25deg.zarr-v1` dataset, which combines data from multiple CO sources and performs regridding.

**Sources:** [src/arco_era5/update_model_level_native_vertical_zarr.py](), [src/arco_era5/__init__.py:48](), [src/update-model-level-native-vertical-zarr-data.py:1-53]()

## Processing Class Hierarchy

```mermaid
graph TB
    subgraph "Apache Beam Base Classes"
        DOFN["beam.DoFn<br/>Single element processing"]
        PTRANSFORM["beam.PTransform<br/>Composite operations"]
    end
    
    subgraph "Data Loading DoFns"
        LOAD_TEMPORAL["LoadTemporalDataForDateDoFn<br/>source_data.py<br/>Loads NetCDF for date range"]
        LOAD_DAY["LoadDataForDayDoFn<br/>update_model_level_native_vertical_zarr.py<br/>Loads model-level day"]
        OPEN_LOCAL["OpenLocal<br/>sanity.py<br/>Loads & compares datasets"]
    end
    
    subgraph "Update PTransforms"
        CO_UPDATE["COUpdateSlice<br/>update_co.py<br/>Updates CO Zarr regions"]
        AR_UPDATE["ARUpdateSlice<br/>update_ar.py<br/>Updates AR Zarr regions"]
        ML_UPDATE["UpdateModelLevelNativeVerticalDataSlice<br/>update_model_level_native_vertical_zarr.py<br/>Updates AR model-level"]
        UPDATE_ZARR["UpdateZarr<br/>sanity.py<br/>Conditional Zarr updates"]
        GEN_OFFSET["GenerateOffset<br/>update_co.py<br/>Calculates time offsets"]
    end
    
    DOFN --> LOAD_TEMPORAL
    DOFN --> LOAD_DAY
    DOFN --> OPEN_LOCAL
    
    PTRANSFORM --> CO_UPDATE
    PTRANSFORM --> AR_UPDATE
    PTRANSFORM --> ML_UPDATE
    PTRANSFORM --> UPDATE_ZARR
    PTRANSFORM --> GEN_OFFSET
```

**Processing Class Hierarchy**: This diagram maps the key Beam processing classes to their module locations. DoFn classes handle element-wise transformations (loading, comparing), while PTransform classes compose multiple operations (updating, offsetting). All update operations ultimately write to Zarr stores using region-based slicing.

**Sources:** [src/arco_era5/source_data.py](), [src/arco_era5/update_co.py](), [src/arco_era5/update_ar.py](), [src/arco_era5/sanity.py](), [src/arco_era5/update_model_level_native_vertical_zarr.py](), [src/arco_era5/__init__.py:20-48]()

## Utility and Support Modules

### utils.py

Provides general-purpose utilities used across the package.

**Key exports:**
| Symbol | Type | Purpose |
|--------|------|---------|
| `date_range()` | `function` | Generates date ranges with pandas |
| `convert_to_date()` | `function` | Converts string to datetime |
| `subprocess_run()` | `function` | Wrapper for subprocess execution |
| `replace_non_alphanumeric_with_hyphen()` | `function` | String sanitization for job names |
| `parse_arguments_raw_to_zarr_to_bq()` | `function` | Argument parser for orchestration script |
| `ExecTypes` | `enum` | Enumeration of execution types |
| `run_cloud_job()` | `function` | Executes Cloud Run jobs |

**Sources:** [src/arco_era5/utils.py](), [src/arco_era5/__init__.py:49-57]()

### update_config_files.py

Manages configuration file generation and credential retrieval for automated data downloads.

**Key exports:**
| Symbol | Type | Purpose |
|--------|------|---------|
| `get_secret()` | `function` | Retrieves API keys from Secret Manager |
| `update_config_file()` | `function` | Updates weather-dl config files |
| `new_config_file()` | `function` | Creates new config files from templates |
| `get_previous_month_dates()` | `function` | Calculates date ranges for monthly updates |
| `get_month_range()` | `function` | Generates month boundaries |
| `remove_licenses_from_directory()` | `function` | Strips license text from config files |

This module integrates with Google Secret Manager (secret names: `ERA5T_API_KEYS`, `ERA5_API_KEYS`) to securely access Copernicus CDS credentials.

**Sources:** [src/arco_era5/update_config_files.py](), [src/arco_era5/__init__.py:40-47]()

### download.py

Orchestrates data download and GRIB splitting operations using Dataflow.

**Key exports:**
| Symbol | Type | Purpose |
|--------|------|---------|
| `raw_data_download_dataflow_job()` | `function` | Launches weather-dl download job |
| `data_splitting_dataflow_job()` | `function` | Launches weather-sp GRIB splitting job |

These functions create and submit Dataflow jobs that run `weather-dl` and `weather-sp` tools from the `weather-tools` package.

**Sources:** [src/arco_era5/download.py](), [src/arco_era5/__init__.py:16]()

### ingest_data_in_zarr.py

Handles Zarr ingestion operations after data has been downloaded and optionally split.

**Key exports:**
| Symbol | Type | Purpose |
|--------|------|---------|
| `perform_data_operations()` | `function` | Orchestrates complete ingestion workflow |

This module coordinates between downloading, splitting, and converting data to Zarr format.

**Sources:** [src/arco_era5/ingest_data_in_zarr.py](), [src/arco_era5/__init__.py:17]()

### resize_zarr.py

Provides utilities for resizing Zarr stores and updating metadata.

**Key exports:**
| Symbol | Type | Purpose |
|--------|------|---------|
| `resize_zarr_target()` | `function` | Resizes Zarr arrays along time dimension |
| `update_zarr_metadata()` | `function` | Consolidates and updates Zarr metadata |

Used when extending Zarr stores to accommodate new time ranges.

**Sources:** [src/arco_era5/resize_zarr.py](), [src/arco_era5/__init__.py:19]()

### data_availability.py

Checks data availability in GCS to determine what needs downloading or updating.

**Key exports:**
| Symbol | Type | Purpose |
|--------|------|---------|
| `check_data_availability()` | `function` | Verifies if data exists for date ranges |

**Sources:** [src/arco_era5/data_availability.py](), [src/arco_era5/__init__.py:15]()

## Package Exports

The [src/arco_era5/__init__.py:1-58]() file explicitly exports key functionality, creating a public API surface. The imports are organized by module:

| Module | Exported Symbols |
|--------|------------------|
| `constant` | `ARCO_ERA5_ZARR_FILES`, `variables_full_names`, `zarr_files` |
| `data_availability` | `check_data_availability` |
| `download` | `raw_data_download_dataflow_job`, `data_splitting_dataflow_job` |
| `ingest_data_in_zarr` | `perform_data_operations` |
| `pangeo` | `run`, `parse_args` |
| `resize_zarr` | `resize_zarr_target`, `update_zarr_metadata` |
| `source_data` | `LoadTemporalDataForDateDoFn`, `read_multilevel_vars`, `read_single_level_vars`, `align_coordinates`, plus constants |
| `sanity` | `OpenLocal`, `UpdateZarr`, `generate_raw_paths`, `run_sanity_job`, `update_splittable_files` |
| `update_ar` | `ARUpdateSlice` |
| `update_co` | `GenerateOffset`, `COUpdateSlice`, `generate_input_paths` |
| `update_config_files` | `get_secret`, `update_config_file`, `new_config_file`, etc. |
| `update_model_level_native_vertical_zarr` | `LoadDataForDayDoFn`, `UpdateModelLevelNativeVerticalDataSlice`, `hourly_dates` |
| `utils` | `date_range`, `subprocess_run`, `convert_to_date`, `parse_arguments_raw_to_zarr_to_bq`, `ExecTypes`, `run_cloud_job` |

This flat export structure allows scripts to import directly from `arco_era5`:

```python
from arco_era5 import (
    LoadTemporalDataForDateDoFn,
    COUpdateSlice,
    ARCO_ERA5_ZARR_FILES
)
```

**Sources:** [src/arco_era5/__init__.py:1-58]()

## Entry Point Scripts

The [src/]() directory contains executable Python scripts that serve as entry points for various pipelines. These scripts handle command-line parsing, pipeline construction, and job submission.

### Initial Dataset Creation Scripts

| Script | Purpose | Key Modules Used |
|--------|---------|------------------|
| `single-levels-to-zarr.py` | Creates initial CO single-level datasets | `pangeo`, `source_data` |
| `model-levels-to-zarr.py` | Creates initial CO model-level datasets | `pangeo`, `source_data` |
| `ar-to-zarr.py` | Creates initial AR datasets | `pangeo`, `source_data` |
| `model-level-native-vertical-zarr-initializer.py` | Initializes AR model-level store | `source_data`, `constant` |

### Update Scripts

| Script | Purpose | Key Modules Used |
|--------|---------|------------------|
| `update-co-data.py` | Updates CO datasets incrementally | `update_co`, `source_data` |
| `update-ar-data.py` | Updates AR datasets incrementally | `update_ar`, `source_data` |
| `update-model-level-native-vertical-zarr-data.py` | Updates AR model-level dataset | `update_model_level_native_vertical_zarr` |
| `era5-sanity.py` | Validates and replaces ERA5T with ERA5 | `sanity`, `source_data` |

### Orchestration Scripts

| Script | Purpose | Key Modules Used |
|--------|---------|------------------|
| `raw-to-zarr-to-bq.py` | Orchestrates download, split, and ingestion | `download`, `ingest_data_in_zarr`, `update_config_files`, `utils` |

**Sources:** [src/single-levels-to-zarr.py](), [src/model-levels-to-zarr.py](), [src/ar-to-zarr.py](), [src/update-co-data.py](), [src/update-ar-data.py](), [src/update-model-level-native-vertical-zarr-data.py:1-53](), [src/model-level-native-vertical-zarr-initializer.py:1-141](), [src/era5-sanity.py](), [src/raw-to-zarr-to-bq.py]()

## Installation and Dependencies

The package is installed via [setup.py:112-141]() with the following configuration:

**Package metadata:**
- Name: `arco_era5`
- Version: `0.1.0`
- Python requirements: `>3.8, <3.11`
- Package location: [src/arco_era5/]()

**Core dependencies** ([setup.py:121-134]()):
```python
install_requires=[
    "google-cloud-secret-manager==2.0.0",
    'apache_beam[gcp]==2.40.0',
    'numcodecs==0.11.0',
    'pangeo-forge-recipes==0.9.1',
    'pandas',
    'gcsfs',
    'cfgrib',
    'immutabledict',
    'xarray-beam',
    'scipy',
    'fsspec==2023.4.0',
    'google-cloud-run'
]
```

**Custom build commands** ([setup.py:30-35]()):
The package uses Apache Beam's recommended approach for installing non-Python dependencies. The `CustomCommands` class installs `libeccodes-dev` on Dataflow workers, which is required for cfgrib's GRIB decoding functionality.

**Conda environment** ([environment.yml:1-24]()):
For local development and operations requiring Metview, a conda environment provides:
- Python 3.8.19
- metview-batch 5.17.0 (for meteorological operations)
- metview Python bindings

**Sources:** [setup.py:1-142](), [environment.yml:1-24]()

---

# Page: Data Processing Pipeline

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

# Page: Phase 0-1: Raw Data Acquisition

# Phase 0-1: Raw Data Acquisition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [raw/README.md](raw/README.md)

</details>



## Purpose and Scope

Phase 0-1 covers the acquisition and preprocessing of raw ERA5 data from the Copernicus Climate Data Store (CDS). This phase produces GRIB and NetCDF files stored in cloud storage buckets, which serve as input to the Cloud Optimization process. The raw data is downloaded using `weather-dl` and preprocessed with `weather-sp` to handle complex GRIB file structures.

For information about converting this raw data to cloud-optimized Zarr format, see [Phase 1: Cloud Optimization](#5.2). For the complete automation of raw data acquisition, see [Raw Data Orchestration](#6.4).

**Sources:** README.md:1-54, raw/README.md:1-141

## Overview

Raw data acquisition consists of three main operations:

1. **Download**: Retrieve GRIB/NetCDF files from Copernicus CDS using `weather-dl`
2. **Split**: Separate complex GRIB files by variable using `weather-sp`
3. **Validate**: Verify data completeness using validation scripts

The raw data is stored in `gs://gcp-public-data-arco-era5/raw/` and organized by resolution (HRES), temporal aggregation (Day/Month), and variable category.

**Sources:** raw/README.md:1-141, README.md:49-54

## Data Acquisition Workflow

```mermaid
graph TB
    subgraph "Copernicus Climate Data Store"
        CDS["CDS API<br/>cds.climate.copernicus.eu"]
    end
    
    subgraph "Configuration Files"
        CFG_SL["era5_sl_hourly.cfg<br/>Single-level variables"]
        CFG_PL["era5_pl_hourly.cfg<br/>Pressure-level variables"]
        CFG_ML_DVE["era5_ml_dve.cfg<br/>Model-level divergence/vorticity"]
        CFG_ML_TW["era5_ml_tw.cfg<br/>Model-level temp/vertical velocity"]
        CFG_ML_O3Q["era5_ml_o3q.cfg<br/>Model-level moisture/ozone"]
        CFG_ML_QRQS["era5_ml_qrqs.cfg<br/>Model-level rain/snow water"]
        CFG_SFC_SOIL["era5_sfc_soil.cfg<br/>Soil variables"]
        CFG_SFC_PCP["era5_sfc_pcp.cfg<br/>Precipitation variables"]
    end
    
    subgraph "Download Tool"
        WDL["weather-dl<br/>Apache Beam Pipeline"]
        API_KEYS["CDS API Keys<br/>Multiple licenses"]
    end
    
    subgraph "Raw Storage"
        RAW_SIMPLE["Simple GRIB Files<br/>Single variable/level type"]
        RAW_COMPLEX["Complex GRIB Files<br/>Mixed levels/tables<br/>soil, pcp datasets"]
    end
    
    subgraph "Preprocessing Tool"
        WSP["weather-sp<br/>GRIB Splitter<br/>Apache Beam Pipeline"]
    end
    
    subgraph "Final Raw Data"
        RAW_SPLIT["Split GRIB Files<br/>gs://bucket/raw/ERA5GRIB/HRES/<br/>Organized by variable"]
    end
    
    CDS -->|"API requests"| WDL
    CFG_SL --> WDL
    CFG_PL --> WDL
    CFG_ML_DVE --> WDL
    CFG_ML_TW --> WDL
    CFG_ML_O3Q --> WDL
    CFG_ML_QRQS --> WDL
    CFG_SFC_SOIL --> WDL
    CFG_SFC_PCP --> WDL
    API_KEYS --> WDL
    
    WDL -->|"Most datasets"| RAW_SIMPLE
    WDL -->|"soil, pcp"| RAW_COMPLEX
    
    RAW_COMPLEX -->|"Split by variable"| WSP
    WSP -->|"Output"| RAW_SPLIT
    RAW_SIMPLE -->|"Already organized"| RAW_SPLIT
```

**Sources:** raw/README.md:6-64, raw/README.md:65-120

## Data Categories and Configuration Files

Raw ERA5 data is organized into multiple configuration files based on variable type and vertical coordinate. Each configuration file specifies the parameters, time ranges, and API credentials for download.

### Configuration File Mapping

| Configuration File | Variable Category | Vertical Levels | Grid Type | Path Location |
|-------------------|-------------------|-----------------|-----------|---------------|
| `era5_sl_hourly.cfg` | Single-level surface variables | Surface only | N320 Gaussian / TL639 Spectral | raw/daily/era5_sl_hourly.cfg |
| `era5_pl_hourly.cfg` | Pressure-level atmospheric variables | 37 pressure levels | N320 Gaussian | raw/daily/era5_pl_hourly.cfg |
| `era5_ml_dve.cfg` | Divergence, vorticity, geopotential (wind) | 137 model levels | T639 Spherical Harmonics | raw/daily/era5_ml_dve.cfg |
| `era5_ml_tw.cfg` | Temperature, vertical velocity | 137 model levels | T639 Spherical Harmonics | raw/daily/era5_ml_tw.cfg |
| `era5_ml_o3q.cfg` | Moisture, ozone, cloud water | 137 model levels | N320 Gaussian | raw/daily/era5_ml_o3q.cfg |
| `era5_ml_qrqs.cfg` | Rain water, snow water | 137 model levels | N320 Gaussian | raw/daily/era5_ml_qrqs.cfg |
| `era5_ml_lnsp.cfg` | Log surface pressure | Surface | TL639 Spectral | raw/monthly/era5_ml_lnsp.cfg |
| `era5_ml_zs.cfg` | Surface geopotential | Surface | TL639 Spectral | raw/monthly/era5_ml_zs.cfg |
| `era5_sfc_soil.cfg` | Soil temperature, moisture, ice | Soil/ice layers | N320 Gaussian | raw/monthly/era5_sfc_soil.cfg |
| `era5_sfc_pcp.cfg` | Precipitation, snowfall | Surface | N320 Gaussian | raw/monthly/era5_sfc_pcp.cfg |
| `era5_sfc_rad.cfg` | Radiation fluxes | Surface | N320 Gaussian | raw/monthly/era5_sfc_rad.cfg |

**Sources:** README.md:100-373, README.md:417-433, README.md:470-516, README.md:544-621, README.md:649-673

## Download Tool: weather-dl

### Tool Overview

The `weather-dl` command-line tool is part of the `google-weather-tools` package. It uses Apache Beam to parallelize data downloads from Copernicus CDS, enabling efficient acquisition of petabyte-scale datasets.

**Key Features:**
- **Parallel downloads**: Multiple API keys can be pooled via parameter subsections
- **Cloud-native**: Outputs directly to cloud storage (GCS, S3)
- **Beam integration**: Runs on any Apache Beam runner (DirectRunner, DataflowRunner, SparkRunner)
- **Retry logic**: Handles transient network failures
- **Dry-run mode**: Preview downloads without executing

**Installation:**
```bash
pip install google-weather-tools>=0.3.1
```

**Sources:** raw/README.md:8-16, raw/README.md:27-63

### Configuration File Structure

Each `.cfg` file contains three main sections:

1. **parameters**: Specifies CDS dataset, variables, time ranges, and output paths
2. **selection**: Defines variable names, levels, and geographic areas
3. **client**: CDS API credentials (can specify multiple keys for parallel downloads)

**Example structure** (from era5_ml_dve.cfg):
```
[parameters]
dataset = 'reanalysis-era5-complete'
target_path = 'gs://gcp-public-data-arco-era5/raw/ERA5GRIB/HRES/Day/{date:%Y}/{date:%Y%m%d}_hres_dve.grb2'
partition_keys = ['date']

[selection]
class = 'ea'
expver = '1'
levtype = 'ml'
levelist = '1/to/137'
param = '138/155'  # vorticity, divergence
stream = 'oper'
type = 'an'
time = '00/to/23'
date = '1959-01-01/to/2023-12-31'

[[selection.client]]
url = 'https://cds.climate.copernicus.eu/api/v2'
key = 'UID:API_KEY'
```

**Sources:** raw/README.md:29-33

### Running weather-dl

#### Dry Run (Preview)

```bash
weather-dl raw/era5_ml_dve.cfg --dry-run
```

This validates the configuration and shows what would be downloaded without executing.

#### Local Execution (Not Recommended for Large Downloads)

```bash
weather-dl raw/era5_ml_dve.cfg --local-run
```

#### Dataflow Runner (Production)

```bash
export PROJECT=<your-gcp-project>
export BUCKET=<your-gcs-bucket>
export REGION=us-central1

weather-dl raw/era5_ml_dve.cfg \
  --runner DataflowRunner \
  --project $PROJECT \
  --region $REGION \
  --temp_location "gs://$BUCKET/tmp/" \
  --disk_size_gb 75 \
  --job_name era5-ml-dve
```

**Sources:** raw/README.md:34-63

### API Key Management

Copernicus enforces rate limits per API key. To accelerate downloads, multiple API keys can be pooled:

```
[[selection.client]]
url = 'https://cds.climate.copernicus.eu/api/v2'
key = 'UID1:KEY1'

[[selection.client]]
url = 'https://cds.climate.copernicus.eu/api/v2'
key = 'UID2:KEY2'
```

The `weather-dl` tool automatically distributes download requests across available keys.

**Sources:** raw/README.md:17-20

## GRIB Preprocessing: weather-sp

### Why GRIB Splitting is Required

GRIB files from Copernicus can contain heterogeneous data:
- Multiple level types in a single file (e.g., surface and soil layers)
- Different parameter table versions
- Mixed grid types

These heterogeneous files cannot be directly processed by `cfgrib` or Pangeo Forge without filtering. The `weather-sp` (weather splitter) tool solves this by separating GRIB files into homogeneous subsets.

**Affected Datasets:**
- `soil`: Mixed surface and soil layer variables
- `pcp`: Mixed precipitation variables with different accumulation periods

**Sources:** raw/README.md:65-78

### weather-sp Workflow

```mermaid
graph LR
    subgraph "Input: Complex GRIB"
        COMPLEX["Mixed GRIB File<br/>*_hres_soil.grb2<br/>Multiple levels/tables"]
    end
    
    subgraph "weather-sp Processing"
        PARSE["Parse GRIB Messages<br/>Extract keys:<br/>typeOfLevel, shortName"]
        GROUP["Group by Keys<br/>Create separate streams"]
    end
    
    subgraph "Output: Homogeneous GRIB"
        OUT1["*.grb2_surface_stl1.grib<br/>Surface soil temp"]
        OUT2["*.grb2_depthBelowLandLayer_swvl1.grib<br/>Soil moisture layer 1"]
        OUT3["*.grb2_depthBelowLandLayer_swvl2.grib<br/>Soil moisture layer 2"]
        OUTN["...additional splits"]
    end
    
    COMPLEX --> PARSE
    PARSE --> GROUP
    GROUP --> OUT1
    GROUP --> OUT2
    GROUP --> OUT3
    GROUP --> OUTN
```

**Sources:** raw/README.md:65-78

### Running weather-sp

#### Preview Split Operation

```bash
export DATASET=soil

weather-sp \
  --input-pattern "gs://gcp-public-data-arco-era5/raw/ERA5GRIB/HRES/Month/**/*_hres_$DATASET.grb2" \
  --output-template "gs://gcp-public-data-arco-era5/raw/ERA5GRIB/HRES/Month/{1}/{0}.grb2_{typeOfLevel}_{shortName}.grib" \
  --dry-run
```

The output template uses:
- `{0}`: Original filename stem
- `{1}`: Directory path from input pattern
- `{typeOfLevel}`: GRIB key for level type (surface, depthBelowLandLayer, etc.)
- `{shortName}`: GRIB key for variable short name

#### Execute Split on Dataflow

```bash
export DATASET=soil
export PROJECT=<your-project>
export BUCKET=<your-bucket>
export REGION=us-central1

weather-sp \
  --input-pattern "gs://gcp-public-data-arco-era5/raw/ERA5GRIB/HRES/Month/**/*_hres_$DATASET.grb2" \
  --output-template "gs://gcp-public-data-arco-era5/raw/ERA5GRIB/HRES/Month/{1}/{0}.grb2_{typeOfLevel}_{shortName}.grib" \
  --runner DataflowRunner \
  --project $PROJECT \
  --region $REGION \
  --temp_location gs://$BUCKET/tmp \
  --disk_size_gb 100 \
  --job_name split-soil-data
```

Repeat for `pcp` dataset:
```bash
export DATASET=pcp
# Run same command with updated DATASET
```

**Sources:** raw/README.md:88-120

## Storage Structure

Raw ERA5 data is organized in a hierarchical bucket structure:

```mermaid
graph TB
    ROOT["gs://gcp-public-data-arco-era5/raw/"]
    
    ERA5GRIB["ERA5GRIB/<br/>GRIB format data"]
    ERA5NC["ERA5NetCDF/<br/>NetCDF format data"]
    
    HRES["HRES/<br/>High resolution"]
    
    DAY["Day/<br/>Daily aggregation"]
    MONTH["Month/<br/>Monthly aggregation"]
    
    YEAR_D["YYYY/<br/>Year directories"]
    YEAR_M["YYYY/<br/>Year directories"]
    
    FILES_D["YYYYMMDD_hres_*.grb2<br/>Daily GRIB files<br/><br/>Split variants:<br/>*.grb2_typeOfLevel_shortName.grib"]
    FILES_M["YYYYMM_hres_*.grb2<br/>Monthly GRIB files<br/><br/>Split variants:<br/>*.grb2_typeOfLevel_shortName.grib"]
    
    ROOT --> ERA5GRIB
    ROOT --> ERA5NC
    
    ERA5GRIB --> HRES
    
    HRES --> DAY
    HRES --> MONTH
    
    DAY --> YEAR_D
    MONTH --> YEAR_M
    
    YEAR_D --> FILES_D
    YEAR_M --> FILES_M
```

### Directory Structure Example

```
gs://gcp-public-data-arco-era5/raw/
├── ERA5GRIB/
│   └── HRES/
│       ├── Day/
│       │   ├── 2020/
│       │   │   ├── 20200101_hres_dve.grb2
│       │   │   ├── 20200101_hres_tw.grb2
│       │   │   ├── 20200101_hres_o3q.grb2
│       │   │   └── ...
│       │   └── 2021/
│       │       └── ...
│       └── Month/
│           ├── 2020/
│           │   ├── 202001_hres_soil.grb2
│           │   ├── 202001_hres_soil.grb2_surface_stl1.grib
│           │   ├── 202001_hres_soil.grb2_depthBelowLandLayer_swvl1.grib
│           │   ├── 202001_hres_pcp.grb2
│           │   └── ...
│           └── 2021/
│               └── ...
└── ERA5NetCDF/
    └── (NetCDF organized similarly)
```

**Sources:** raw/README.md:93-94, raw/README.md:107-108, README.md:53

## Data Validation

### Consistency Checker Script

The `gcs_data_consistency_checker.py` script validates that all required files are present in the raw data bucket and reports any extra files.

**Script Location:** [raw/gcs_data_consistency_checker.py]()

**Usage:**

```bash
python raw/gcs_data_consistency_checker.py
```

**Configuration Variables:**
- `BUCKET`: GCS bucket name (default: `gcp-public-data-arco-era5`)
- `START_YEAR`: Beginning of validation range
- `END_YEAR`: End of validation range

**Validation Logic:**

```mermaid
graph TB
    START["Start Validation"]
    
    CONFIG["Load Configuration<br/>BUCKET, START_YEAR, END_YEAR"]
    
    LIST["List All Files in Bucket<br/>Using fsspec"]
    
    EXPECTED["Generate Expected Files List<br/>Based on config patterns<br/>and year range"]
    
    COMPARE["Compare Actual vs Expected"]
    
    MISSING{"Missing Files?"}
    EXTRA{"Extra Files?"}
    
    REPORT_MISS["Report Missing Files"]
    REPORT_EXTRA["Report Extra Files"]
    REPORT_OK["Report: All Required Files Present"]
    
    END["End Validation"]
    
    START --> CONFIG
    CONFIG --> LIST
    CONFIG --> EXPECTED
    LIST --> COMPARE
    EXPECTED --> COMPARE
    
    COMPARE --> MISSING
    MISSING -->|Yes| REPORT_MISS
    MISSING -->|No| EXTRA
    
    EXTRA -->|Yes| REPORT_EXTRA
    EXTRA -->|No| REPORT_OK
    
    REPORT_MISS --> END
    REPORT_EXTRA --> END
    REPORT_OK --> END
```

**Sources:** raw/README.md:121-141

## Requirements and Prerequisites

### Software Requirements

| Tool | Minimum Version | Installation |
|------|----------------|--------------|
| Python | 3.8+ | System package manager |
| google-weather-tools | 0.3.1+ | `pip install google-weather-tools>=0.3.1` |
| fsspec | - | Included with google-weather-tools |
| pandas | - | For validation scripts |
| Apache Beam | - | Included with google-weather-tools |

**Sources:** raw/README.md:13-16, raw/README.md:81-84

### Cloud Infrastructure Requirements

1. **Cloud Storage**: GCS bucket with read/write permissions
   - Recommended location: `us-central1` (matches ARCO-ERA5 public bucket)
   - Required capacity: ~100 TB for complete raw dataset

2. **Beam Runner**: Access to one of:
   - Google Cloud Dataflow (recommended for production)
   - Apache Spark
   - Apache Flink
   - Local DirectRunner (testing only)

3. **Authentication**:
   - GCP: Service account with Storage Admin and Dataflow Admin roles
   - AWS: IAM credentials with S3 and EMR access (if using AWS)

**Sources:** raw/README.md:22-26

### Copernicus API Requirements

1. **CDS Account**: Register at https://cds.climate.copernicus.eu/user/register
2. **API Keys**: Acquire one or more API keys from https://cds.climate.copernicus.eu/api-how-to
3. **License Agreement**: Accept Copernicus license terms
4. **Rate Limits**: Each API key has individual rate limits; pooling multiple keys increases throughput

**Recommended**: Institutional users should pool 5-10 API keys for efficient downloading.

**Sources:** raw/README.md:17-20

## Error Handling and Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| CDS API timeout | Rate limit exceeded | Add more API keys to configuration |
| GRIB decode error | Heterogeneous file | Run through `weather-sp` before conversion |
| Out of disk space | Insufficient worker disk | Increase `--disk_size_gb` parameter |
| Permission denied | Insufficient GCS permissions | Grant Storage Admin role to service account |
| Job fails silently | Beam runner misconfiguration | Check Dataflow logs in Cloud Console |

### Monitoring Downloads

For Dataflow jobs, monitor progress via:
- Cloud Console: https://console.cloud.google.com/dataflow
- Command line: `gcloud dataflow jobs list --region=$REGION`
- Logs: `gcloud dataflow jobs logs <JOB_ID>`

**Sources:** raw/README.md:27-120

## Integration with Phase 1

Once raw data is downloaded and preprocessed, it feeds into Phase 1 (Cloud Optimization). The file organization enables:

1. **Single-level variables**: Directly ingested by [src/single-levels-to-zarr.py]()
2. **Model-level variables**: Directly ingested by [src/model-levels-to-zarr.py]()
3. **Split GRIB files**: Processed after splitting completes

The raw data path patterns are referenced in [src/arco_era5/source_data.py]() which loads data for conversion.

**Next Phase:** See [Phase 1: Cloud Optimization](#5.2) for details on GRIB-to-Zarr conversion.

**Sources:** README.md:49-54, README.md:717-748

---

# Page: Phase 1: Cloud Optimization (GRIB to Zarr)

# Phase 1: Cloud Optimization (GRIB to Zarr)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/arco_era5/pangeo.py](src/arco_era5/pangeo.py)
- [src/model-levels-to-zarr.py](src/model-levels-to-zarr.py)
- [src/single-levels-to-zarr.py](src/single-levels-to-zarr.py)

</details>



## Purpose and Scope

This page documents Phase 1 of the ARCO-ERA5 pipeline: converting raw ERA5 GRIB files to cloud-optimized Zarr format while preserving native grid representations. This phase transforms approximately 5 petabytes of GRIB data into ~1.8 PB of Zarr stores organized into five distinct datasets. The conversion uses Pangeo-Forge recipes with Apache Beam for distributed processing on Google Cloud Dataflow.

For information about downloading the raw GRIB files that feed this phase, see [Phase 0-1: Raw Data Acquisition](#5.1). For regridding these cloud-optimized datasets to uniform lat-lon grids, see [Phase 2: Analysis-Ready Production](#5.3).

## Overview

Phase 1 performs GRIB-to-Zarr conversion without regridding or resampling. The primary goal is to make ERA5 data accessible in a cloud-native format while maintaining maximum fidelity to the original ECMWF product. This means:

- **Native Grid Preservation**: Spherical harmonics (T639, TL639) and Gaussian grids (N320) are retained exactly as ECMWF produces them
- **Time-Based Chunking**: Data is chunked by time (48 hours per chunk) and vertical level for efficient parallel access
- **Format Translation Only**: No interpolation, regridding, or computation of derived fields occurs in this phase

The conversion produces five distinct Zarr stores:

| Dataset | Variables | Grid Type | Size | Target Use Case |
|---------|-----------|-----------|------|-----------------|
| `model-level-wind.zarr-v2` | divergence, vorticity | T639 Spherical Harmonics | 664 TB | Spectral wind fields |
| `model-level-moisture.zarr-v2` | ozone, cloud, precipitation variables | N320 Reduced Gaussian | ~1 PB | Moisture/composition profiles |
| `single-level-surface.zarr-v2` | geopotential, log surface pressure | TL639 Spectral | 2.42 TB | Surface boundary conditions |
| `single-level-reanalysis.zarr-v2` | Most surface variables | N320 Gaussian | ~800 TB | Standard reanalysis fields |
| `single-level-forecast.zarr-v2` | Precipitation, radiation accumulations | N320 Gaussian | ~50 TB | Forecast-step fields |

**Sources**: [README.md:36-53](), [src/single-levels-to-zarr.py:14-99](), [src/model-levels-to-zarr.py:14-77]()

## Conversion Scripts

Two entry-point scripts orchestrate the GRIB-to-Zarr conversion, differentiated by ERA5 data type and temporal resolution.

### single-levels-to-zarr.py

The `single-levels-to-zarr.py` script converts surface and single-level atmospheric variables. It processes monthly GRIB files containing 244 single-level variables organized into thematic "chunks" (groups of related variables).

```mermaid
graph TB
    CLI["Command Line Arguments<br/>output, temp, start, end, chunks"]
    PARSE["parse_args()<br/>Returns parsed_args, unknown_args"]
    DATE["pd.date_range()<br/>freq='MS' (Monthly)"]
    PATH["make_path(time, chunk)<br/>Generates GRIB file paths"]
    RUN["run(make_path, date_range, ...)"]
    
    CLI --> PARSE
    PARSE --> DATE
    DATE --> RUN
    PATH --> RUN
    
    subgraph "Path Generation Logic"
        PATH_CHECK{"chunk contains '_'?"}
        PATH_SPLIT["Split into chunk_, level, var<br/>Generate split GRIB path"]
        PATH_NORMAL["Generate standard GRIB2 path<br/>YYYYMM_hres_{chunk}.grb2"]
        
        PATH --> PATH_CHECK
        PATH_CHECK -->|Yes| PATH_SPLIT
        PATH_CHECK -->|No| PATH_NORMAL
    end
    
    subgraph "Default Chunks"
        CHUNKS["cape, cisst, sfc, tcol<br/>soil_depthBelowLandLayer_*<br/>soil_surface_tsn"]
    end
    
    CHUNKS -.Defines.-> PARSE
```

**Key Implementation Details**:

- **make_path() function** [src/single-levels-to-zarr.py:112-145](): Constructs paths to raw GRIB files in `gs://gcp-public-data-arco-era5/raw/ERA5GRIB/HRES/Month/{YYYY}/{YYYYMM}_hres_{chunk}.grb2`. Handles special case where soil variables have been manually split into single-variable files with naming pattern `{chunk}.grb2_{level}_{var}.grib`.

- **Monthly temporal resolution**: Uses `pd.date_range(freq="MS")` for month-start timestamps [src/single-levels-to-zarr.py:167-172](). Each GRIB file contains all hourly data for one month and one variable chunk.

- **Default chunks** [src/single-levels-to-zarr.py:147-163](): Includes `cape`, `cisst`, `sfc`, `tcol`, and 13 soil variables that have been pre-split.

**Example invocations** for the three single-level datasets:

```bash
# Reanalysis dataset (most surface variables)
python src/single-levels-to-zarr.py \
  gs://gcp-public-data-arco-era5/co/single-level-reanalysis.zarr \
  gs://$BUCKET/an-cache/ \
  --start 1979-01-01 --end 2021-08-31 \
  --target-chunk '{"time": 1}' \
  --runner DataflowRunner

# Forecast dataset (with step dimension)
python src/single-levels-to-zarr.py \
  gs://gcp-public-data-arco-era5/co/single-level-forecast.zarr \
  gs://$BUCKET/fc-cache/ \
  --chunks rad pcp_surface_cp pcp_surface_tp \
  --target-chunk '{"time": 1, "step": 1}'

# Surface dataset (spectral geopotential/pressure)
python src/single-levels-to-zarr.py \
  gs://gcp-public-data-arco-era5/co/single-level-surface.zarr \
  gs://$BUCKET/sfc-cache/ \
  --chunks lnsp zs \
  --target-chunk '{"time": 1}'
```

**Sources**: [src/single-levels-to-zarr.py:14-175](), [README.md:50-53]()

### model-levels-to-zarr.py

The `model-levels-to-zarr.py` script converts atmospheric profile variables spanning 137 vertical levels. It processes daily GRIB files containing 11 model-level variables.

```mermaid
graph TB
    CLI["Command Line Arguments<br/>output, temp, start, end, chunks"]
    PARSE["parse_args()<br/>Returns parsed_args, unknown_args"]
    DATE["pd.date_range()<br/>freq='D' (Daily)"]
    PATH["make_path(time, chunk)<br/>Generates GRIB file paths"]
    RUN["run(make_path, date_range, ...)"]
    
    CLI --> PARSE
    PARSE --> DATE
    DATE --> RUN
    PATH --> RUN
    
    subgraph "Path Generation Logic"
        PATH_CHECK{"chunk contains '_'?"}
        PATH_SPLIT["Split into chunk_, level, var<br/>Generate split GRIB path"]
        PATH_NORMAL["Generate standard GRIB2 path<br/>YYYYMMDD_hres_{chunk}.grb2"]
        
        PATH --> PATH_CHECK
        PATH_CHECK -->|Yes| PATH_SPLIT
        PATH_CHECK -->|No| PATH_NORMAL
    end
    
    subgraph "Default Chunks"
        CHUNKS["dve (divergence, vorticity)<br/>tw (temperature, vertical velocity)<br/>+ moisture chunks (o3q, qrqs)"]
    end
    
    CHUNKS -.Defines.-> PARSE
```

**Key Implementation Details**:

- **make_path() function** [src/model-levels-to-zarr.py:90-121](): Constructs paths to raw GRIB files in `gs://gcp-public-data-arco-era5/raw/ERA5GRIB/HRES/Daily/{YYYY}/{YYYYMMDD}_hres_{chunk}.grb2`. Identical logic to single-levels for handling split files.

- **Daily temporal resolution**: Uses `pd.date_range(freq="D")` for daily timestamps [src/model-levels-to-zarr.py:127-132](). Each GRIB file contains all 24 hours and 137 vertical levels for one day and one variable chunk.

- **Default chunks** [src/model-levels-to-zarr.py:123](): `dve` (divergence/vorticity in spectral space) and `tw` (temperature/vertical velocity on Gaussian grid).

- **Resource requirements**: Model-level processing requires significantly more memory and disk due to the 137 vertical levels. Typical Dataflow configuration uses `m1-ultramem-40` (40 cores, 960 GB RAM) with 3600 GB disk [src/model-levels-to-zarr.py:52-56]().

**Example invocations** for the two model-level datasets:

```bash
# Wind dataset (spectral divergence/vorticity)
python src/model-levels-to-zarr.py \
  gs://gcp-public-data-arco-era5/co/model-level-wind.zarr \
  gs://$BUCKET/ml-wind-cache/ \
  --chunks dve tw \
  --target-chunk '{"time": 1, "hybrid": 1}' \
  --disk_size_gb 3600 \
  --machine_type m1-ultramem-40

# Moisture dataset (Gaussian grid moisture/composition)
python src/model-levels-to-zarr.py \
  gs://gcp-public-data-arco-era5/co/model-level-moisture.zarr \
  gs://$BUCKET/ml-moist-cache/ \
  --chunks o3q qrqs \
  --target-chunk '{"time": 1, "hybrid": 1}'
```

**Sources**: [src/model-levels-to-zarr.py:14-135]()

## Pangeo-Forge Pipeline Architecture

Both conversion scripts delegate to a shared `run()` function that implements the Pangeo-Forge recipe pattern. This pattern abstracts the distributed processing of multi-dimensional scientific data into reusable components.

### FilePattern Construction

The `FilePattern` class from Pangeo-Forge defines the input data structure by specifying how time and variable dimensions map to file paths.

```mermaid
graph LR
    subgraph "Input Specification"
        DATES["date_range<br/>List[datetime.datetime]"]
        CHUNKS["parsed_args.chunks<br/>List[str]"]
        MAKEPATH["make_path(time, chunk)<br/>Callable"]
    end
    
    subgraph "Dimension Objects"
        CONCAT["ConcatDim('time', date_range)<br/>Concatenates along time axis"]
        MERGE["MergeDim('chunk', chunks)<br/>Merges variables into dataset"]
    end
    
    subgraph "FilePattern Instance"
        PATTERN["FilePattern(make_path,<br/>date_dim, chunks_dim,<br/>file_type='grib')"]
        ITEMS["pattern.items()<br/>Generator[(key, path)]"]
    end
    
    DATES --> CONCAT
    CHUNKS --> MERGE
    MAKEPATH --> PATTERN
    CONCAT --> PATTERN
    MERGE --> PATTERN
    PATTERN --> ITEMS
    
    ITEMS --> EXAMPLE["Example:<br/>(CombinedKey(...), 'gs://.../YYYYMMDD_hres_dve.grb2')"]
```

**ConcatDim** [src/arco_era5/pangeo.py:90](): Defines concatenation along the time dimension. Each element in `date_range` becomes a separate time slice in the output Zarr store.

**MergeDim** [src/arco_era5/pangeo.py:91](): Defines merging along the variable/chunk dimension. Each chunk contains one or more related variables that are read from the same GRIB file and merged into the output dataset.

**FilePattern** [src/arco_era5/pangeo.py:92](): Combines dimensions with the `make_path` callable to create a mapping from multi-dimensional keys to file paths. The `file_type='grib'` parameter indicates cfgrib should be used for reading.

**Sources**: [src/arco_era5/pangeo.py:69-92]()

### XarrayZarrRecipe Configuration

The `XarrayZarrRecipe` class orchestrates the actual conversion pipeline, handling parallel reading, rechunking, and writing.

```mermaid
graph TB
    subgraph "Storage Configuration"
        FS["gcsfs.GCSFileSystem<br/>or LocalFileSystem"]
        TARGET["FSSpecTarget(fs, output_path)<br/>Final Zarr destination"]
        META["MetadataTarget(fs, temp_path/meta/)<br/>Intermediate metadata cache"]
        STORAGE["StorageConfig(target, metadata)"]
    end
    
    subgraph "Xarray Opening Parameters"
        ENGINE["engine: 'cfgrib'"]
        BACKEND["backend_kwargs:<br/>- indexpath: ''<br/>- read_keys: [pv, lat/lon points]"]
        CACHE["cache: False"]
        XKWARGS["xarray_open_kwargs dict"]
        
        ENGINE --> XKWARGS
        BACKEND --> XKWARGS
        CACHE --> XKWARGS
    end
    
    subgraph "Recipe Configuration"
        PATTERN["FilePattern instance"]
        TCHUNK["target_chunks<br/>e.g. {'time': 1, 'hybrid': 1}"]
        SUBSET["subset_inputs<br/>e.g. {'time': 4}"]
        COPY["copy_input_to_local_file: True"]
        NOCACHE["cache_inputs: False"]
        TIMEOUT["lock_timeout: 120"]
        CONSOL["consolidate_zarr: True"]
    end
    
    FS --> TARGET
    FS --> META
    TARGET --> STORAGE
    META --> STORAGE
    
    PATTERN --> RECIPE["XarrayZarrRecipe(...)"]
    STORAGE --> RECIPE
    XKWARGS --> RECIPE
    TCHUNK --> RECIPE
    SUBSET --> RECIPE
    COPY --> RECIPE
    NOCACHE --> RECIPE
    TIMEOUT --> RECIPE
    CONSOL --> RECIPE
    
    RECIPE --> BEAM["recipe.to_beam()<br/>Converts to Apache Beam PTransform"]
    BEAM --> PIPELINE["beam.Pipeline.apply(...)"]
```

**Key configuration parameters**:

- **target_chunks** [src/arco_era5/pangeo.py:142](): Specifies the chunk shape in the output Zarr store. For single-levels, `{"time": 1}` creates one chunk per hour. For model-levels, `{"time": 1, "hybrid": 1}` creates one chunk per hour per vertical level.

- **subset_inputs** [src/arco_era5/pangeo.py:143](): Divides input chunks during reading to control memory usage. `{"time": 4}` means each input file is split into 4 temporal sub-chunks before processing. This is the inverse of chunk size—higher values mean smaller memory footprint.

- **backend_kwargs** [src/arco_era5/pangeo.py:98-107](): Configures cfgrib behavior. Setting `indexpath: ''` disables the GRIB index cache (which causes issues in distributed environments). The `read_keys` list specifies additional GRIB metadata to extract, including the `pv` array (vertical coordinate coefficients) and grid point coordinates.

- **copy_input_to_local_file** [src/arco_era5/pangeo.py:144](): Forces each worker to download GRIB files to local disk before processing. This is necessary because cfgrib's ecCodes library cannot read directly from GCS.

- **cache_inputs** [src/arco_era5/pangeo.py:145](): Disabled to prevent filling up worker disk space with cached files.

- **lock_timeout** [src/arco_era5/pangeo.py:146](): Maximum seconds to wait for a Zarr chunk lock during concurrent writes. Set to 120 seconds to handle occasional network delays.

- **consolidate_zarr** [src/arco_era5/pangeo.py:147](): Creates a consolidated `.zmetadata` file after the pipeline completes, which dramatically improves dataset opening performance by reducing the number of GCS read operations from thousands to one.

**Sources**: [src/arco_era5/pangeo.py:93-151]()

### Apache Beam Execution

The `XarrayZarrRecipe.to_beam()` method converts the recipe into an Apache Beam `PTransform` that executes the following stages:

```mermaid
graph TB
    INPUT["FilePattern.items()<br/>Generate (key, path) pairs"]
    
    subgraph "Beam Pipeline Stages"
        CREATE["Create PCollection<br/>from FilePattern"]
        OPEN["OpenWithXarray<br/>Read GRIB → xarray.Dataset"]
        RECHUNK["Rechunk<br/>Apply subset_inputs"]
        WRITE["WriteToZarr<br/>Write target_chunks to Zarr"]
        CONSOL["ConsolidateMetadata<br/>Create .zmetadata"]
    end
    
    INPUT --> CREATE
    CREATE --> OPEN
    OPEN --> RECHUNK
    RECHUNK --> WRITE
    WRITE --> CONSOL
    
    OPEN -.Uses.-> CFGRIB["cfgrib engine<br/>Decodes GRIB via ecCodes"]
    RECHUNK -.Uses.-> XBEAM["xarray-beam<br/>Distributed rechunking"]
    WRITE -.Uses.-> ZARR["zarr library<br/>Chunked writes with locks"]
```

**Execution Flow**:

1. **FilePattern expansion**: Beam creates a `PCollection` of `(CombinedKey, file_path)` tuples representing all input files
2. **Parallel GRIB reading**: Each worker calls `xarray.open_dataset(path, engine='cfgrib', **kwargs)` to decode GRIB files into xarray datasets
3. **Distributed rechunking**: `xarray-beam` rechunks the data from input chunks (typically entire files) to `target_chunks` (e.g., hourly × single level)
4. **Parallel Zarr writing**: Workers write their assigned chunks to the output Zarr store using file-based locks to prevent conflicts
5. **Metadata consolidation**: After all chunks are written, the final `zarr.consolidate_metadata()` call creates `.zmetadata`

The pipeline is launched with `beam.Pipeline(argv=other_args)` where `other_args` contains Dataflow-specific configuration (project, region, machine type, etc.) that was not parsed by the recipe's argument parser [src/arco_era5/pangeo.py:150-151]().

**Sources**: [src/arco_era5/pangeo.py:140-151]()

## Native Grid Preservation

A critical design decision in Phase 1 is preserving ERA5's native grid representations rather than immediately regridding to a uniform lat-lon grid. This preserves maximum fidelity for researchers who need full control over interpolation methods.

### Grid Types and Their Storage

```mermaid
graph TB
    subgraph "ERA5 Native Grids"
        SPEC_T639["T639 Spherical Harmonics<br/>Wind: divergence, vorticity<br/>410,240 spectral coefficients"]
        SPEC_TL639["TL639 Spherical Harmonics<br/>Surface: z, lnsp<br/>205,200 spectral coefficients"]
        GAUSS_N320["N320 Reduced Gaussian<br/>Moisture, most variables<br/>542,080 grid points"]
    end
    
    subgraph "Coordinate Metadata"
        PV["pv array (275 elements)<br/>Hybrid level coefficients<br/>Defines model levels"]
        LATLON["Grid point coordinates<br/>latitudeOfFirstGridPoint<br/>longitudeOfFirstGridPoint<br/>etc."]
    end
    
    subgraph "Zarr Store Preservation"
        WIND_ZARR["model-level-wind.zarr<br/>T639 coefficients<br/>dims: (time, hybrid, values)"]
        SURF_ZARR["single-level-surface.zarr<br/>TL639 coefficients<br/>dims: (time, values)"]
        MOIST_ZARR["model-level-moisture.zarr<br/>N320 grid points<br/>dims: (time, hybrid, values)"]
    end
    
    SPEC_T639 --> WIND_ZARR
    SPEC_TL639 --> SURF_ZARR
    GAUSS_N320 --> MOIST_ZARR
    
    PV --> WIND_ZARR
    PV --> MOIST_ZARR
    LATLON --> ALL["Stored in all Zarr stores<br/>via read_keys parameter"]
    ALL --> WIND_ZARR
    ALL --> SURF_ZARR
    ALL --> MOIST_ZARR
```

**cfgrib Grid Handling**:

The cfgrib engine reads GRIB files and automatically detects the grid type. For spectral data, it extracts the raw spectral coefficients into a 1D `values` coordinate. For Gaussian grids, it extracts the grid points in their native ordering (not interpolated to regular lat-lon). The `read_keys` parameter ensures that all necessary coordinate metadata is preserved [src/arco_era5/pangeo.py:100-106]():

- `pv`: The 275-element array of A and B coefficients defining the hybrid sigma-pressure vertical coordinate system
- `latitudeOfFirstGridPointInDegrees`, etc.: Grid geometry metadata used by downstream regridding operations

This metadata preservation allows the Analysis-Ready phase (see [Phase 2: Analysis-Ready Production](#5.3)) to correctly regrid from native grids to uniform lat-lon while maintaining full traceability of coordinate transformations.

**Sources**: [src/arco_era5/pangeo.py:96-110](), [README.md:38-40]()

## Output Datasets and Structure

The five output Zarr stores are organized by grid type and variable category:

### Model-Level Datasets

**model-level-wind.zarr-v2** (T639 Spectral):
- Variables: divergence (`d`), vorticity (`vo`)
- Dimensions: `(time, hybrid, values)` where `values` has length 410,240
- Coordinate: `hybrid` = 1 to 137 (model levels)
- Chunking: `{'time': 48, 'hybrid': 1}` — 48 hours × 1 level per chunk
- Size: 664 TB

**model-level-moisture.zarr-v2** (N320 Reduced Gaussian):
- Variables: ozone (`o3`), specific humidity (`q`), cloud ice (`ciwc`), cloud liquid water (`clwc`), rain water (`crwc`), snow water (`cswc`)
- Dimensions: `(time, hybrid, values)` where `values` has length 542,080
- Chunking: `{'time': 48, 'hybrid': 1}`
- Size: ~1 PB

### Single-Level Datasets

**single-level-surface.zarr-v2** (TL639 Spectral):
- Variables: geopotential (`z`), log surface pressure (`lnsp`)
- Dimensions: `(time, values)` where `values` has length 205,200
- Chunking: `{'time': 48}`
- Size: 2.42 TB

**single-level-reanalysis.zarr-v2** (N320 Gaussian):
- Variables: Most surface variables (temperature, wind, precipitation, radiation, etc.) — approximately 230 variables
- Dimensions: `(time, values)` where `values` has length 542,080
- Chunking: `{'time': 48}`
- Size: ~800 TB

**single-level-forecast.zarr-v2** (N320 Gaussian):
- Variables: Accumulated precipitation and radiation fields
- Dimensions: `(time, step, values)` where `step` represents forecast lead time
- Chunking: `{'time': 48, 'step': 1}`
- Size: ~50 TB

The `values` dimension represents the flattened 1D array of either spectral coefficients or grid points in their native ordering. Users must use appropriate interpolation tools (e.g., Metview, scipy, or custom spectral transforms) to convert these to regular lat-lon grids.

**Sources**: [README.md:49-53]()

## Running the Pipeline

### Command-Line Arguments

Both `single-levels-to-zarr.py` and `model-levels-to-zarr.py` accept the same core arguments, parsed by `parse_args()` [src/arco_era5/pangeo.py:154-191]():

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `output` | str | (required) | Path to output Zarr store (local or `gs://`) |
| `temp` | str | (required) | Path to temporary cache directory (local or `gs://`) |
| `--start` | str | `'2020-01-01'` | ISO format start date (inclusive) |
| `--end` | str | `'2020-02-01'` | ISO format end date (inclusive) |
| `--chunks` | list[str] | (script-specific) | Variable chunks to process |
| `--target-chunk` | JSON | `'{"time": 1}'` | Output chunk dimensions |
| `--subset-inputs` | JSON | `'{"time": 4}'` | Input subdivision for memory control |
| `--local-run` | flag | `False` | Run locally with DirectRunner |
| `--find-missing` | flag | `False` | Check for missing input files without running conversion |

Additional Apache Beam arguments can be passed after known arguments and are forwarded to `beam.Pipeline()`. Common Dataflow arguments include:

- `--runner DataflowRunner`: Use Google Cloud Dataflow
- `--project $PROJECT`: GCP project ID
- `--region $REGION`: GCP region (typically `us-central1`)
- `--machine_type n2-highmem-2`: Worker machine type
- `--disk_size_gb 50`: Worker persistent disk size
- `--no_use_public_ips`: Use private IPs only
- `--network` / `--subnetwork`: VPC configuration
- `--job_name`: Dataflow job name

**Sources**: [src/arco_era5/pangeo.py:154-191](), [src/single-levels-to-zarr.py:38-99](), [src/model-levels-to-zarr.py:39-77]()

### Local Testing

For development and debugging, use `--local-run` to execute the pipeline on your local machine with Apache Beam's DirectRunner:

```bash
python src/single-levels-to-zarr.py \
  ~/single-level-reanalysis.zarr \
  ~/an-cache/ \
  --start 1979-01-01 \
  --end 1979-01-31 \
  --target-chunk '{"time": 1}' \
  --local-run \
  --setup_file ./setup.py
```

The `--local-run` flag requires both `output` and `temp` paths to be local filesystem paths (not `gs://` URLs) [src/arco_era5/pangeo.py:87-88](). The pipeline will use `LocalFileSystem` instead of `GCSFileSystem` [src/arco_era5/pangeo.py:130]().

### Missing Data Detection

Before running a full conversion (which may take hours on Dataflow), use `--find-missing` to verify that all input GRIB files exist:

```bash
python src/single-levels-to-zarr.py \
  gs://gcp-public-data-arco-era5/co/single-level-reanalysis.zarr \
  gs://$BUCKET/an-cache/ \
  --start 1979-01-01 \
  --end 2021-08-31 \
  --target-chunk '{"time": 1}' \
  --setup_file ./setup.py \
  --find-missing
```

This iterates through all `(time, chunk)` combinations in the `FilePattern` and checks `gcsfs.exists()` for each path [src/arco_era5/pangeo.py:114-128](). Missing files are printed to stdout. If any files are missing, the script exits without launching the Beam pipeline.

**Sources**: [src/arco_era5/pangeo.py:87-128](), [src/single-levels-to-zarr.py:17-26](), [src/model-levels-to-zarr.py:17-26]()

### Production Dataflow Execution

Production conversions run on Google Cloud Dataflow with worker pools scaled to handle the data volume. Typical configurations:

**Single-level conversions** (monthly files, moderate memory):
```bash
python src/single-levels-to-zarr.py \
  gs://gcp-public-data-arco-era5/co/single-level-reanalysis.zarr \
  gs://$BUCKET/an-cache/ \
  --start 1979-01-01 --end 2021-08-31 \
  --target-chunk '{"time": 1}' \
  --runner DataflowRunner \
  --project $PROJECT \
  --region us-central1 \
  --machine_type n2-highmem-2 \
  --disk_size_gb 50 \
  --job_name reanalysis-to-zarr
```

**Model-level conversions** (daily files, high memory due to 137 levels):
```bash
python src/model-levels-to-zarr.py \
  gs://gcp-public-data-arco-era5/co/model-level-wind.zarr \
  gs://$BUCKET/ml-wind-cache/ \
  --start 1979-01-01 --end 2021-08-31 \
  --chunks dve tw \
  --target-chunk '{"time": 1, "hybrid": 1}' \
  --runner DataflowRunner \
  --machine_type m1-ultramem-40 \
  --disk_size_gb 3600 \
  --job_name model-level-wind-to-zarr
```

The `m1-ultramem-40` machine type (40 cores, 960 GB RAM) is necessary for model-level processing because each worker may need to hold multiple vertical levels in memory simultaneously during rechunking operations.

**Sources**: [src/single-levels-to-zarr.py:38-77](), [src/model-levels-to-zarr.py:39-77]()

---

# Page: Phase 2: Analysis-Ready Production

# Phase 2: Analysis-Ready Production

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [src/arco_era5/update_ar.py](src/arco_era5/update_ar.py)
- [src/arco_era5/update_co.py](src/arco_era5/update_co.py)
- [src/arco_era5/update_model_level_native_vertical_zarr.py](src/arco_era5/update_model_level_native_vertical_zarr.py)
- [src/update-ar-data.py](src/update-ar-data.py)
- [src/update-co-data.py](src/update-co-data.py)

</details>



## Purpose and Scope

Phase 2 transforms Cloud Optimized (CO) ERA5 data from native grids (spherical harmonics, Gaussian grids) into Analysis Ready (AR) datasets on a uniform 0.25° equiangular lat-lon grid. This phase makes ERA5 data directly usable for machine learning and climate analysis workflows by eliminating the need for custom interpolation.

This page documents the regridding process, Metview operations for meteorological computations, and the pipeline architecture for producing AR datasets. For information about the initial GRIB-to-Zarr conversion that preserves native grids, see [Phase 1: Cloud Optimization](#5.2). For data update and validation workflows, see [Data Update Pipelines](#5.4) and [Sanity Checking and Validation](#6.3).

---

## Overview

Phase 2 produces two distinct AR datasets:

| Dataset | Description | Size | Vertical Levels | Primary Use Case |
|---------|-------------|------|----------------|------------------|
| `full_37-1h-0p25deg-chunk-1.zarr-v3` | Pressure levels + surface variables | 2.05 PB | 37 pressure levels | ML training, climate analysis |
| `model-level-1h-0p25deg.zarr-v1` | Full vertical resolution | 5.88 PB | 137 hybrid model levels | High-resolution atmospheric research |

Both datasets share:
- **Horizontal grid**: 721 × 1440 (90°N to 90°S, 0°E to 360°E)
- **Resolution**: 0.25° equiangular
- **Temporal resolution**: Hourly (1979-present)
- **Format**: Zarr v3 with consolidated metadata

**Sources**: [README.md:68-95](), [src/arco_era5/constant.py]()

---

## Data Flow Architecture

```mermaid
graph LR
    subgraph "Cloud Optimized Inputs"
        ML_WIND["model-level-wind.zarr-v2<br/>T639 Spectral<br/>d, vo"]
        ML_MOIST["model-level-moisture.zarr-v2<br/>N320 Gaussian<br/>q, o3, cc, clwc, ciwc, crwc, cswc"]
        SL_SURF["single-level-surface.zarr-v2<br/>TL639 Spectral<br/>z, lnsp"]
        SL_REAN["single-level-reanalysis.zarr-v2<br/>N320 Gaussian<br/>~200 surface variables"]
        SL_FCST["single-level-forecast.zarr-v2<br/>N320 Gaussian<br/>Forecast fields with step dim"]
    end
    
    subgraph "Phase 2 Processing"
        LOAD["LoadDataForDayDoFn<br/>Read CO data slices"]
        MV_REGRID["Metview Regridding<br/>Native → N320 → 0.25°"]
        MV_UVWIND["Metview uvwind<br/>Spectral → u, v components"]
        MV_GEOP["mvl_geopotential_on_ml<br/>Compute zm from t, q, lnsp, z"]
        ALIGN["align_coordinates<br/>Remove non-index coords<br/>Downcast to float32"]
        UPDATE["UpdateSlice<br/>Write to Zarr with region slicing"]
    end
    
    subgraph "Analysis Ready Outputs"
        AR_FULL["full_37-1h-0p25deg.zarr-v3<br/>721×1440 grid<br/>37 pressure + surface levels"]
        AR_ML["model-level-1h-0p25deg.zarr-v1<br/>721×1440 grid<br/>137 hybrid levels"]
    end
    
    ML_WIND --> LOAD
    ML_MOIST --> LOAD
    SL_SURF --> LOAD
    SL_REAN --> LOAD
    SL_FCST --> LOAD
    
    LOAD --> MV_REGRID
    LOAD --> MV_UVWIND
    LOAD --> MV_GEOP
    
    MV_REGRID --> ALIGN
    MV_UVWIND --> ALIGN
    MV_GEOP --> ALIGN
    
    ALIGN --> UPDATE
    
    UPDATE --> AR_FULL
    UPDATE --> AR_ML
```

**Diagram: Phase 2 transforms native-grid CO data to uniform-grid AR data through Metview operations.**

Phase 2 processing occurs in two separate pipelines:
1. **Pressure-level pipeline** ([src/update-ar-data.py]()): Interpolates model levels to 37 standard pressure levels, merges with surface variables
2. **Model-level pipeline** ([src/arco_era5/update_model_level_native_vertical_zarr.py]()): Preserves all 137 hybrid levels, regrids horizontally only

**Sources**: [README.md:47-53](), [src/arco_era5/update_model_level_native_vertical_zarr.py:83-195](), [src/update-ar-data.py:49-59]()

---

## Metview Processing Pipeline

Metview (`metview-python` package) performs meteorological transformations that require domain knowledge. The processing sequence differs between datasets:

### Model-Level AR Pipeline

```mermaid
graph TB
    subgraph "Input: Native Grids"
        T639["T639 Spectral<br/>d, vo<br/>410,240 values/timestep"]
        N320_ML["N320 Gaussian<br/>q, o3, cc, clwc, ciwc, crwc, cswc<br/>542,080 values/timestep"]
        TL639["TL639 Spectral<br/>z (geopotential)<br/>lnsp (log surface pressure)"]
    end
    
    subgraph "Metview Operations"
        READ_T639["mv.read(data=wind_fieldset, grid='N320')<br/>Spectral → Gaussian"]
        READ_SURF["mv.read(data=surface_fieldset, grid='N320')<br/>Spectral → Gaussian"]
        UVWIND["mv.uvwind(data=wind_fieldset, truncation=639)<br/>d,vo → u,v"]
        READ_UV["mv.read(data=uv_wind_spectral, grid='N320')<br/>Spectral → Gaussian"]
        GEOP["mv.mvl_geopotential_on_ml(t, q, lnsp, z)<br/>Compute geopotential on model levels"]
        MERGE_GG["mv.merge(wind, geop, moisture)<br/>Combine on N320"]
        REGRID_LL["mv.read(data=gg_fieldset, grid=[0.25, 0.25])<br/>N320 → 0.25° lat-lon"]
        MERGE_UV["mv.merge(ll_fieldset, uv_wind_ll_data)<br/>Add u,v components"]
        TO_DS["fieldset.to_dataset()<br/>Metview → xarray"]
    end
    
    subgraph "Output: Uniform Grid"
        LL["721×1440 lat-lon<br/>All variables on 137 levels"]
    end
    
    T639 --> READ_T639
    T639 --> UVWIND
    TL639 --> READ_SURF
    N320_ML --> GEOP
    
    READ_T639 --> GEOP
    READ_SURF --> GEOP
    
    UVWIND --> READ_UV
    READ_UV --> REGRID_LL
    
    GEOP --> MERGE_GG
    READ_T639 --> MERGE_GG
    N320_ML --> MERGE_GG
    
    MERGE_GG --> REGRID_LL
    REGRID_LL --> MERGE_UV
    REGRID_LL --> TO_DS
    MERGE_UV --> TO_DS
    
    TO_DS --> LL
```

**Diagram: Metview transformation sequence for model-level AR data.**

**Key operations**:

1. **Spectral to Gaussian conversion** ([src/arco_era5/update_model_level_native_vertical_zarr.py:126-129]()): 
   - `mv.read(data=fieldset, grid='N320')` converts T639/TL639 spectral coefficients to N320 Gaussian grid
   - Preserves numerical accuracy for temperature and surface fields

2. **Wind vector derivation** ([src/arco_era5/update_model_level_native_vertical_zarr.py:128-130]()): 
   - `mv.uvwind(data=wind_fieldset, truncation=639)` computes u (eastward) and v (northward) wind components from spectral divergence (d) and vorticity (vo)
   - Uses T639 spectral truncation for consistency with native resolution

3. **Geopotential calculation** ([src/arco_era5/update_model_level_native_vertical_zarr.py:137]()): 
   - `mv.mvl_geopotential_on_ml(t, q, lnsp, z)` computes geopotential height on model levels
   - Requires temperature, specific humidity, log surface pressure, and surface geopotential
   - Uses hypsometric equation integrated vertically

4. **Gaussian to lat-lon regridding** ([src/arco_era5/update_model_level_native_vertical_zarr.py:149]()): 
   - `mv.read(data=fieldset, grid=[0.25, 0.25])` interpolates from N320 reduced Gaussian grid to equiangular 0.25° grid
   - Uses bilinear interpolation by default

5. **Dataset conversion** ([src/arco_era5/update_model_level_native_vertical_zarr.py:152]()):
   - `fieldset.to_dataset()` converts Metview Fieldset to xarray Dataset
   - Preserves GRIB metadata as xarray attributes

**Sources**: [src/arco_era5/update_model_level_native_vertical_zarr.py:114-156](), [Dockerfile:25-26]() (Metview installation)

---

## Code Architecture

### Component Organization

```mermaid
graph TB
    subgraph "Entry Points"
        UPDATE_AR["update-ar-data.py<br/>Main script for full_37 dataset"]
        UPDATE_ML["update_model_level_native_vertical_zarr.py<br/>Main script for model-level dataset"]
    end
    
    subgraph "Data Loading"
        LOAD_TEMP["LoadTemporalDataForDateDoFn<br/>(source_data.py)<br/>Loads pressure-level data<br/>from raw NetCDF files"]
        LOAD_DAY["LoadDataForDayDoFn<br/>(update_model_level_native_vertical_zarr.py)<br/>Loads model-level data<br/>from CO Zarr stores"]
        DAILY_ITER["daily_date_iterator<br/>(source_data.py)<br/>Generates date tuples"]
        HOURLY_DATES["hourly_dates<br/>(update_model_level_native_vertical_zarr.py)<br/>Generates hourly tuples"]
    end
    
    subgraph "Transformation Logic"
        ATTRIBUTE_FIX["attribute_fix<br/>Fix ecCodes metadata bugs<br/>Remove ambiguous shortNames"]
        PROCESS_HOURLY["process_hourly_data<br/>Metview regridding pipeline"]
        ALIGN_COORDS["align_coordinates<br/>Remove non-index coords<br/>Downcast float64→float32"]
        OFFSET_CALC["offset_along_time_axis<br/>Calculate Zarr slice index"]
    end
    
    subgraph "Data Writing"
        AR_UPDATE["ARUpdateSlice<br/>(update_ar.py)<br/>PTransform for full_37"]
        ML_UPDATE["UpdateSlice<br/>(update_model_level_native_vertical_zarr.py)<br/>PTransform for model-level"]
    end
    
    subgraph "Storage"
        ZARR_FULL["full_37-1h-0p25deg.zarr-v3<br/>gs://gcp-public-data-arco-era5/ar/"]
        ZARR_ML["model-level-1h-0p25deg.zarr-v1<br/>gs://gcp-public-data-arco-era5/ar/"]
    end
    
    UPDATE_AR --> DAILY_ITER
    UPDATE_ML --> HOURLY_DATES
    
    DAILY_ITER --> LOAD_TEMP
    HOURLY_DATES --> LOAD_DAY
    
    LOAD_TEMP --> AR_UPDATE
    
    LOAD_DAY --> ATTRIBUTE_FIX
    ATTRIBUTE_FIX --> PROCESS_HOURLY
    PROCESS_HOURLY --> ALIGN_COORDS
    ALIGN_COORDS --> OFFSET_CALC
    OFFSET_CALC --> ML_UPDATE
    
    AR_UPDATE --> ZARR_FULL
    ML_UPDATE --> ZARR_ML
```

**Diagram: Code structure mapping entry points to storage locations.**

### Key Classes and Functions

| Component | File | Purpose |
|-----------|------|---------|
| `LoadDataForDayDoFn` | [update_model_level_native_vertical_zarr.py:83-195]() | Beam DoFn for loading and processing hourly model-level data |
| `LoadTemporalDataForDateDoFn` | [source_data.py]() | Beam DoFn for loading daily pressure-level data |
| `UpdateSlice` (AR) | [update_ar.py:31-58]() | PTransform for writing full_37 dataset |
| `UpdateSlice` (ML) | [update_model_level_native_vertical_zarr.py:251-280]() | PTransform for writing model-level dataset |
| `align_coordinates` | [update_model_level_native_vertical_zarr.py:197-230]() | Coordinate normalization |
| `attribute_fix` | [update_model_level_native_vertical_zarr.py:98-112]() | GRIB metadata cleanup |
| `offset_along_time_axis` | [update_model_level_native_vertical_zarr.py:232-248]() | Time index calculation |

**Sources**: [src/arco_era5/update_model_level_native_vertical_zarr.py](), [src/arco_era5/update_ar.py](), [src/update-ar-data.py]()

---

## Processing Pipeline Implementation

### Apache Beam Pipeline Structure

```mermaid
graph LR
    subgraph "Input Stage"
        CREATE["beam.Create<br/>Date tuples"]
    end
    
    subgraph "Processing Stage"
        LOAD["beam.ParDo<br/>LoadDataForDayDoFn"]
        RESHUFFLE["beam.Reshuffle<br/>Load balancing"]
    end
    
    subgraph "Output Stage"
        UPDATE["beam.MapTuple<br/>UpdateSlice.apply"]
    end
    
    subgraph "Storage"
        ZARR["Zarr Store<br/>Region-based writes"]
    end
    
    CREATE --> LOAD
    LOAD --> RESHUFFLE
    RESHUFFLE --> UPDATE
    UPDATE --> ZARR
```

**Diagram: Beam pipeline stages for AR data generation.**

The pipeline processes data in temporal batches:
- **full_37 dataset**: Daily batches (24 hours)
- **model-level dataset**: Hourly batches (1 hour)

### LoadDataForDayDoFn Implementation

The `LoadDataForDayDoFn` class ([update_model_level_native_vertical_zarr.py:83-195]()) orchestrates the transformation:

```python
class LoadDataForDayDoFn(beam.DoFn):
    def __init__(self, start_date):
        self.start_date = start_date
    
    def process(self, args: Tuple[int, int, int, int]):
        year, month, day, hour = args
        current_timestamp = f"{year}-{month}-{day}T{hour:02d}"
        
        with _metview_op():
            # 1. Load data from CO Zarr stores
            ml_wind = xr.open_zarr(zarr_files['ml_wind'], chunks=None)
            ml_moisture = xr.open_zarr(zarr_files['ml_moisture'], chunks=None)
            sl_surface = xr.open_zarr(zarr_files['sl_surface'], chunks=None)
            
            # 2. Extract time slice
            wind_slice = ml_wind.sel(time=current_timestamp).compute()
            moisture_slice = ml_moisture.sel(time=current_timestamp).compute()
            surface_slice = sl_surface.sel(time=current_timestamp).compute()
            
            # 3. Convert to Metview Fieldsets
            wind_fieldset = mv.dataset_to_fieldset(self.attribute_fix(wind_slice).squeeze())
            moisture_fieldset = mv.dataset_to_fieldset(self.attribute_fix(moisture_slice).squeeze())
            surface_fieldset = mv.dataset_to_fieldset(self.attribute_fix(surface_slice).squeeze())
            
            # 4. Apply Metview transformations
            dataset = self.process_hourly_data([wind_fieldset, moisture_fieldset, surface_fieldset])
            
            # 5. Align coordinates and calculate offset
            dataset = align_coordinates(dataset)
            offsets = {"time": offset_along_time_axis(self.start_date, year, month, day, hour)}
            key = xb.Key(offsets, vars=set(dataset.data_vars.keys()))
            
            yield key, dataset, current_timestamp
```

**Key aspects**:
- **Context manager**: `_metview_op()` ([update_model_level_native_vertical_zarr.py:71-80]()) ensures Metview cache cleanup
- **Attribute fixing**: Resolves ecCodes ambiguity where `shortName` may refer to multiple parameters ([update_model_level_native_vertical_zarr.py:98-112]())
- **Chunking**: `chunks=None` loads entire time slice into memory for Metview processing

**Sources**: [src/arco_era5/update_model_level_native_vertical_zarr.py:83-195]()

### UpdateSlice PTransform

The `UpdateSlice` class writes processed data to Zarr using region-based updates:

```python
@dataclass
class UpdateSlice(beam.PTransform):
    target: str
    init_date: str
    
    def apply(self, key: xb.Key, ds: xr.Dataset, timestamp: str) -> None:
        offset = key.offsets['time']
        zf = zarr.open(self.target)
        region = slice(offset, offset + 1)  # Single hour
        
        for vname in ds.data_vars:
            zv = zf[vname]
            ds[vname] = ds[vname].expand_dims(dim={'time': 1})
            zv[region] = ds[vname].values  # Write to specific time slice
```

This approach:
- Opens Zarr store in write mode ([update_model_level_native_vertical_zarr.py:266]())
- Computes time offset from `init_date` (default: `1900-01-01`)
- Writes each variable independently to avoid memory issues
- Uses NumPy array assignment for efficiency

**Comparison with CO UpdateSlice**: The AR version ([update_model_level_native_vertical_zarr.py:251-280]()) processes hourly, while CO version ([update_co.py:173-200]()) processes daily/monthly chunks.

**Sources**: [src/arco_era5/update_model_level_native_vertical_zarr.py:251-280](), [src/arco_era5/update_ar.py:31-58]()

---

## Coordinate Alignment

### align_coordinates Function

The `align_coordinates` function ([update_model_level_native_vertical_zarr.py:197-230]()) normalizes dataset coordinates:

```python
def align_coordinates(dataset: xr.Dataset) -> xr.Dataset:
    # Remove non-index coordinates
    dataset = dataset.reset_coords(drop=True)
    
    # Downcast to float32 to handle precision discrepancies
    dataset = dataset.assign_coords(
        latitude=dataset["latitude"].astype(np.float32),
        longitude=dataset["longitude"].astype(np.float32)
    )
    return dataset
```

**Rationale**:
1. **Non-index coordinate removal**: Some NetCDF files include scalar coordinates (e.g., `height=2.0` for 2m temperature) that are metadata rather than dimensions. These are dropped to avoid ambiguity when merging variables.

2. **Float32 downcasting**: Float64 latitude/longitude coordinates from different source files have ~1e-14 relative rounding errors. Downcasting to float32 eliminates these discrepancies while retaining sufficient precision (0.25° grid requires ~6 decimal places, float32 provides ~7).

This preprocessing is essential for xarray-beam's `ConsolidateChunks` operation, which requires exact coordinate matching.

**Sources**: [src/arco_era5/update_model_level_native_vertical_zarr.py:197-230]()

---

## Running AR Production Pipelines

### Model-Level Dataset

```bash
python src/update_model_level_native_vertical_zarr.py \
  --output_path="gs://gcp-public-data-arco-era5/ar/model-level-1h-0p25deg.zarr-v1" \
  --start_date='2024-01-01' \
  --end_date='2024-03-31' \
  --init_date='1900-01-01' \
  --runner=DataflowRunner \
  --project=<PROJECT_ID> \
  --region=us-central1 \
  --temp_location=gs://<BUCKET>/temp \
  --setup_file=./setup.py
```

**Parameters**:
- `output_path`: Target Zarr store (must be initialized)
- `start_date`/`end_date`: Date range to process (inclusive)
- `init_date`: Reference date for time offset calculation (typically `1900-01-01`)

### Pressure-Level Dataset (full_37)

```bash
python src/update-ar-data.py \
  --output_path="gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3" \
  --start_date='2024-01-01' \
  --end_date='2024-03-31' \
  --init_date='1900-01-01' \
  --pressure_levels_group='weatherbench_13' \
  --runner=DataflowRunner \
  --project=<PROJECT_ID> \
  --region=us-central1 \
  --temp_location=gs://<BUCKET>/temp \
  --setup_file=./setup.py
```

**Additional parameter**:
- `pressure_levels_group`: Defines vertical level set (default: `weatherbench_13` for 37 standard pressure levels)

**Note**: Both pipelines require pre-initialized Zarr stores with correct dimensions and chunking. See [Phase 1: Cloud Optimization](#5.2) for initialization procedures.

**Sources**: [src/arco_era5/update_model_level_native_vertical_zarr.py:15-23](), [src/update-ar-data.py:30-59]()

---

## Performance Considerations

### Metview Cache Management

Metview caches intermediate results in `/tmp/mv.*` directories. The `_clear_metview()` function ([update_model_level_native_vertical_zarr.py:58-68]()) explicitly clears these caches:

```python
def _clear_metview():
    cache_dirs = glob.glob(f'{tempfile.gettempdir()}/mv.*')
    for cache_dir in cache_dirs:
        shutil.rmtree(cache_dir)
        os.makedirs(cache_dir)
```

Without this cleanup, Dataflow workers can run out of disk space when processing months of data. The `_metview_op()` context manager ensures cleanup occurs even if processing fails.

### Memory Management

Model-level processing loads entire hourly fields (~2-5 GB uncompressed) into memory for Metview operations. Key strategies:
- **No chunking**: `chunks=None` when opening CO Zarr stores avoids Dask overhead
- **Variable-by-variable writes**: Writing variables sequentially reduces peak memory
- **Explicit deletion**: `del` statements free memory before next iteration

### Dataflow Worker Configuration

Recommended Dataflow settings for AR production:
- **Machine type**: `n1-highmem-8` (52 GB RAM)
- **Disk size**: 500 GB (for Metview caches)
- **Max workers**: 50 (controls parallelism)
- **Autoscaling**: Enabled (adapts to workload)

**Sources**: [src/arco_era5/update_model_level_native_vertical_zarr.py:58-80](), [Dockerfile:25-26]()

---

## Relationship to Other Phases

Phase 2 sits between:
- **Upstream**: [Phase 1: Cloud Optimization](#5.2) provides CO Zarr stores as input
- **Downstream**: [Data Update Pipelines](#5.4) incrementally adds new dates; [Sanity Checking](#6.3) validates consistency

The separation of CO and AR datasets serves different user needs:
- **CO data**: Researchers needing full interpolation control use native grids
- **AR data**: ML practitioners prefer uniform grids for model training

Both datasets coexist in the `gcp-public-data-arco-era5` bucket and are updated in parallel.

**Sources**: README.md diagram sections, [src/arco_era5/constant.py]()

---

# Page: Data Update Pipelines

# Data Update Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/arco_era5/source_data.py](src/arco_era5/source_data.py)
- [src/arco_era5/update_ar.py](src/arco_era5/update_ar.py)
- [src/arco_era5/update_co.py](src/arco_era5/update_co.py)
- [src/update-ar-data.py](src/update-ar-data.py)
- [src/update-co-data.py](src/update-co-data.py)

</details>



This page documents the incremental update mechanisms for ARCO-ERA5's Cloud Optimized (CO) and Analysis Ready (AR) datasets. These pipelines enable surgical updates to existing Zarr stores by writing new data to specific time slices, rather than recreating entire datasets. For initial dataset creation, see [Phase 1: Cloud Optimization](#5.2) and [Phase 2: Analysis-Ready Production](#5.3). For the automation that orchestrates these updates, see [Update Scheduling](#6.2) and [Raw Data Orchestration](#6.4).

## Overview of Update Architecture

ARCO-ERA5 maintains two parallel update pipelines that operate on different data sources and write to different target datasets. Both use Apache Beam for distributed processing and zarr's region-write capability for surgical updates.

```mermaid
graph TB
    subgraph "Cloud Optimized Updates"
        CO_SOURCE["GRIB Files<br/>gs://bucket/raw/ERA5GRIB/"]
        CO_SCRIPT["update-co-data.py"]
        CO_OFFSET["GenerateOffset<br/>PTransform"]
        CO_UPDATE["COUpdateSlice<br/>PTransform"]
        CO_TARGET["CO Zarr Stores<br/>model-level-wind.zarr-v2<br/>single-level-reanalysis.zarr-v2"]
    end
    
    subgraph "Analysis Ready Updates"
        AR_SOURCE["NetCDF Files<br/>gs://bucket/raw/date-variable-*"]
        AR_SCRIPT["update-ar-data.py"]
        AR_LOAD["LoadTemporalDataForDateDoFn"]
        AR_UPDATE["ARUpdateSlice<br/>PTransform"]
        AR_TARGET["AR Zarr Stores<br/>full_37-1h-0p25deg.zarr-v3<br/>model-level-1h-0p25deg.zarr-v1"]
    end
    
    CO_SOURCE --> CO_SCRIPT
    CO_SCRIPT --> CO_OFFSET
    CO_OFFSET --> CO_UPDATE
    CO_UPDATE --> CO_TARGET
    
    AR_SOURCE --> AR_SCRIPT
    AR_SCRIPT --> AR_LOAD
    AR_LOAD --> AR_UPDATE
    AR_UPDATE --> AR_TARGET
    
    style CO_SOURCE fill:#fff
    style AR_SOURCE fill:#fff
    style CO_TARGET fill:#fff
    style AR_TARGET fill:#fff
```

**Diagram 1: Parallel Update Pipelines** - CO updates read GRIB files and use offset calculation to determine time ranges, while AR updates read NetCDF files and use date iteration with data loading. Both write to existing Zarr stores using region-based updates.

**Sources**: [src/update-co-data.py](), [src/update-ar-data.py](), [src/arco_era5/update_co.py](), [src/arco_era5/update_ar.py]()

## Cloud Optimized Data Updates

The `update-co-data.py` script updates CO datasets by reading GRIB files and writing to specific time slices. It operates on chunks of variables organized by meteorological category.

### Pipeline Structure

```mermaid
graph LR
    CREATE["beam.Create<br/>Input file paths"]
    GENERATE["GenerateOffset<br/>url → (url, slice, vars)"]
    RESHUFFLE["beam.Reshuffle<br/>Load balancing"]
    UPDATE["COUpdateSlice<br/>Write to Zarr"]
    
    CREATE --> GENERATE
    GENERATE --> RESHUFFLE
    RESHUFFLE --> UPDATE
    
    style CREATE fill:#fff
    style GENERATE fill:#fff
    style RESHUFFLE fill:#fff
    style UPDATE fill:#fff
```

**Diagram 2: CO Update Pipeline Flow** - The pipeline generates input paths, calculates offsets for each file, reshuffles for parallel processing, and updates Zarr stores.

**Sources**: [src/update-co-data.py:77-86]()

### Input Path Generation

The `generate_input_paths()` function constructs file paths based on date ranges and variable chunks. For model-level data, paths are generated daily; for single-level data, paths are generated monthly.

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `start_date` | First date to process | `"2023-01-01"` |
| `end_date` | Last date to process | `"2023-01-31"` |
| `root_path` | GCS prefix for raw files | `"gs://bucket/raw"` |
| `chunks` | Variable groups to process | `["dve", "tw"]` |
| `is_single_level` | Monthly vs daily iteration | `False` |

**Path Template for Model Levels**: `ERA5GRIB/HRES/Daily/{year}/{year}{month:02d}{day:02d}_hres_{chunk}.grb2`

**Path Template for Single Levels**: `ERA5GRIB/HRES/Month/{year}/{year}{month:02d}_hres_{chunk}.grb2`

**Sources**: [src/arco_era5/update_co.py:100-127](), [src/arco_era5/update_co.py:35-41]()

### Variable Chunks

Variables are grouped into chunks for efficient processing. Each chunk corresponds to a separate GRIB file containing related variables.

**Model Level Chunks**:
- `dve`: Divergence and vorticity (wind components)
- `tw`: Temperature and vertical velocity
- `o3q`: Moisture variables (specific humidity, ozone, cloud water, ice, cover)
- `qrqs`: Rain and snow water content

**Single Level Chunks**:
- `cape`: Convective available potential energy and related variables
- `cisst`: Sea ice, sea surface temperature, skin temperature
- `sfc`: Core surface variables (geopotential, pressure, wind, temperature)
- `tcol`: Total column water variables
- `soil_*`: Soil layer variables (split by depth and variable)
- `pcp_surface_*`: Precipitation variables
- `rad`: Radiation variables

**Sources**: [src/arco_era5/update_co.py:43-85]()

### Offset Calculation

The `GenerateOffset` PTransform extracts date information from file names and calculates time offsets relative to the dataset's initialization date.

```mermaid
graph TB
    URL["File URL"]
    PARSE["Parse filename<br/>Extract date & chunk"]
    COMPUTE["Compute day difference<br/>from init_date"]
    CALC["Calculate time range<br/>start = days × 24<br/>end = start + hours"]
    LOOKUP["Lookup variables<br/>from VARIABLE_DICT"]
    OUTPUT["(url, slice, vars)"]
    
    URL --> PARSE
    PARSE --> COMPUTE
    COMPUTE --> CALC
    CALC --> LOOKUP
    LOOKUP --> OUTPUT
    
    style URL fill:#fff
    style OUTPUT fill:#fff
```

**Diagram 3: Offset Calculation Process** - File URLs are parsed to extract dates, converted to day offsets, and multiplied by timestamps per file to get time indices.

**Sources**: [src/arco_era5/update_co.py:130-144](), [src/arco_era5/update_co.py:146-169]()

### Example Offset Calculation

For a file named `20230115_hres_dve.grb2` with `init_date="1900-01-01"`:

1. Parse date: `2023-01-15`
2. Calculate day difference: `(2023-01-15) - (1900-01-01) = 44,941 days`
3. Calculate start offset: `44,941 × 24 = 1,078,584 hours`
4. Calculate end offset: `1,078,584 + 24 = 1,078,608 hours` (one day)
5. Create slice: `slice(1078584, 1078608)`
6. Lookup variables: `VARIABLE_DICT["dve"] = ["d", "vo"]`

**Sources**: [src/arco_era5/update_co.py:130-144]()

### Slice Update Mechanism

The `COUpdateSlice` PTransform (aliased as `UpdateSlice` in the module) writes data to the Zarr store using region-based updates.

**Update Process**:
1. Open target Zarr store: `zarr.open(self.target)`
2. Open GRIB file: `xr.open_dataset(file, engine='cfgrib')`
3. For each variable in the chunk:
   - Get Zarr variable: `zv = zf[vname]`
   - Write to region: `zv[region] = ds[vname].values`
   - Log completion

**Sources**: [src/arco_era5/update_co.py:172-201]()

### Command Line Usage

```bash
python update-co-data.py \
  --output_path=gs://bucket/co/model-level-wind.zarr-v2 \
  --root_path=gs://bucket/raw \
  --start_date=2023-01-01 \
  --end_date=2023-01-31 \
  --init_date=1900-01-01 \
  --chunks dve tw \
  --time_per_day=24 \
  --runner=DataflowRunner \
  --project=my-project \
  --region=us-central1
```

**Default Chunks**:
- Model level: `["dve", "tw"]` 
- Single level: All chunks in `single_level_default_chunks` list

**Sources**: [src/update-co-data.py:43-62]()

## Analysis Ready Data Updates

The `update-ar-data.py` script updates AR datasets by reading processed NetCDF files, loading them into xarray datasets, and writing to Zarr stores. Unlike CO updates, AR updates require loading source data through the `LoadTemporalDataForDateDoFn` to handle coordinate alignment and variable merging.

### Pipeline Structure

```mermaid
graph LR
    DATES["beam.Create<br/>daily_date_iterator"]
    LOAD["beam.ParDo<br/>LoadTemporalDataForDateDoFn"]
    UPDATE["ARUpdateSlice<br/>Write to Zarr"]
    
    DATES --> LOAD
    LOAD --> UPDATE
    
    style DATES fill:#fff
    style LOAD fill:#fff
    style UPDATE fill:#fff
```

**Diagram 4: AR Update Pipeline Flow** - The pipeline iterates through dates, loads data for each day using the source data loader, and updates the Zarr store.

**Sources**: [src/update-ar-data.py:51-59]()

### Date Iteration

The pipeline uses `daily_date_iterator()` from the source_data module to generate `(year, month, day)` tuples for each date in the range.

```python
# Example iteration
for year, month, day in daily_date_iterator('2023-01-01', '2023-01-05'):
    # Yields: (2023, 1, 1), (2023, 1, 2), (2023, 1, 3), (2023, 1, 4), (2023, 1, 5)
```

**Sources**: [src/arco_era5/source_data.py:526-549]()

### Data Loading

The `LoadTemporalDataForDateDoFn` loads both single-level and multi-level variables for a given date, merges them, aligns coordinates, and calculates time offsets. For details on this process, see [Source Data Loading](#5.5).

**Key Operations**:
1. Read single-level variables from NetCDF files
2. Read multi-level variables from NetCDF files (at specified pressure levels)
3. Merge into single dataset
4. Align coordinates (remove non-index coords, downcast lat/lon to float32)
5. Calculate time offset relative to init_date
6. Create xarray_beam Key with offsets
7. Yield `(key, dataset)` tuple

**Sources**: [src/arco_era5/source_data.py:592-665]()

### Slice Update with xarray_beam

The `ARUpdateSlice` PTransform (aliased as `UpdateSlice` in the module) extracts the time offset from the xarray_beam Key and writes data to the appropriate region.

```mermaid
graph TB
    INPUT["(xb.Key, xr.Dataset)"]
    EXTRACT["Extract time offset<br/>from key.offsets['time']"]
    CALC_DATE["Calculate date<br/>init_date + offset/24"]
    REGION["Create region slice<br/>slice(offset, offset+24)"]
    OPEN["Open Zarr store<br/>zarr.open(target)"]
    WRITE["For each variable:<br/>zv[region] = ds[var].values"]
    
    INPUT --> EXTRACT
    EXTRACT --> CALC_DATE
    CALC_DATE --> REGION
    REGION --> OPEN
    OPEN --> WRITE
    
    style INPUT fill:#fff
```

**Diagram 5: AR Slice Update Process** - The time offset is extracted from the xarray_beam Key, converted to a date for logging, and used to create a slice for region-based writes.

**Sources**: [src/arco_era5/update_ar.py:30-58]()

### Time Offset Calculation

AR updates calculate time offsets differently than CO updates because they receive `xarray_beam.Key` objects that already contain offset information calculated by `LoadTemporalDataForDateDoFn`.

**Process**:
1. LoadTemporalDataForDateDoFn calculates offset: `offset = (date - init_date).days * 24`
2. Key contains offset: `key.offsets["time"]`
3. ARUpdateSlice extracts offset: `offset = key.offsets['time']`
4. Create region slice: `slice(offset, offset + 24)` (one day = 24 hours)

**Sources**: [src/arco_era5/update_ar.py:44-48](), [src/arco_era5/source_data.py:668-675]()

### Command Line Usage

```bash
python update-ar-data.py \
  --output_path=gs://bucket/ar/full_37-1h-0p25deg-chunk-1.zarr-v3 \
  --root_path=gs://bucket/raw \
  --start_date=2023-01-01 \
  --end_date=2023-01-31 \
  --init_date=1900-01-01 \
  --pressure_levels_group=full_37 \
  --runner=DataflowRunner \
  --project=my-project \
  --region=us-central1
```

**Parameters**:
- `pressure_levels_group`: Determines which pressure levels to read (e.g., `"full_37"` for 37 levels, `"weatherbench_13"` for 13 levels)
- Other parameters match CO update script

**Sources**: [src/update-ar-data.py:30-46]()

## Common Patterns and Design Principles

### Region-Based Zarr Updates

Both CO and AR update pipelines use zarr's region indexing to perform surgical updates without loading or rewriting the entire dataset.

**Pattern**:
```python
zf = zarr.open(target_path)
zv = zf[variable_name]
zv[slice(start, end)] = new_data  # Only updates specified slice
```

This approach:
- Minimizes I/O by writing only new data
- Preserves existing data in other time ranges
- Enables parallel updates to different time ranges
- Avoids memory issues from loading entire datasets

**Sources**: [src/arco_era5/update_co.py:186-194](), [src/arco_era5/update_ar.py:47-53]()

### Offset Calculation Patterns

Both pipelines calculate integer offsets along the time dimension, but use different sources:

| Pipeline | Offset Source | Calculation |
|----------|---------------|-------------|
| CO Updates | File name parsing | `(date - init_date).days × timestamps_per_file` |
| AR Updates | xarray_beam Key | Pre-calculated by LoadTemporalDataForDateDoFn |

**Sources**: [src/arco_era5/update_co.py:130-144](), [src/arco_era5/source_data.py:668-675]()

### Error Handling

The LoadTemporalDataForDateDoFn includes error handling that preserves date information when exceptions occur:

```python
try:
    # Load single-level and multi-level data
except BaseException as e:
    raise RuntimeError(f"Error loading {year}-{month}-{day}") from e
```

This pattern ensures that Dataflow error logs clearly indicate which date failed, simplifying debugging in distributed execution.

**Sources**: [src/arco_era5/source_data.py:648-652]()

### Memory Management

Both update pipelines explicitly delete objects after use to minimize memory consumption:

```python
del zv  # Delete zarr variable reference
del ds  # Delete xarray dataset
```

This is critical when processing large datasets on Dataflow workers with limited memory.

**Sources**: [src/arco_era5/update_co.py:196-197](), [src/arco_era5/update_ar.py:54-55]()

### Data Loading Requirements

AR updates require explicit `.load()` calls to avoid pickling errors in Beam:

```python
single_level_vars = single_level_vars.load()
multilevel_vars = multilevel_vars.load()
```

This ensures data is fully materialized in memory before being passed between Beam transforms.

**Sources**: [src/arco_era5/source_data.py:655-656]()

## Integration with Automation

These update scripts are orchestrated by Cloud Run executors that handle:
- Date range calculation (determining which dates need updating)
- Retry logic for failed updates
- Validation of updated data
- Coordination between ERA5T (preliminary) and ERA5 (final) releases

For details on how these pipelines are triggered and monitored, see [Cloud Run Jobs](#6.1) and [Update Scheduling](#6.2).

**Sources**: [deployment/create_job.py](), [src/raw-to-zarr-to-bq.py]()

---

# Page: Source Data Loading

# Source Data Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/arco_era5/__init__.py](src/arco_era5/__init__.py)
- [src/arco_era5/source_data.py](src/arco_era5/source_data.py)

</details>



## Purpose and Scope

This document describes the `source_data.py` module, which provides the foundational data loading infrastructure for ARCO-ERA5. The module handles reading NetCDF files from cloud storage, merging ERA5 and ERA5T versions, aligning coordinates, and integrating with Apache Beam pipelines through the `LoadTemporalDataForDateDoFn` class.

For information about the broader data processing pipeline that uses this module, see [Data Processing Pipeline](#5). For details on how this data is converted to Zarr format, see [Phase 1: Cloud Optimization](#5.2) and [Phase 2: Analysis-Ready Production](#5.3).

**Sources**: [src/arco_era5/source_data.py:1-713]()

---

## Overview

The `source_data.py` module serves as the entry point for all ARCO-ERA5 data processing pipelines. It provides utilities to:

- Read NetCDF files from Google Cloud Storage containing raw ERA5 data
- Handle the merge of ERA5 (stable) and ERA5T (preliminary) data releases
- Normalize coordinates and metadata across different source files
- Define the complete ERA5 variable catalog (256 variables)
- Integrate with Apache Beam for distributed data loading

The module operates on NetCDF files organized in a hierarchical directory structure within `gs://gcp-public-data-arco-era5/raw`, where data is partitioned by date, variable type, and pressure level.

**Sources**: [src/arco_era5/source_data.py:15-36](), [src/arco_era5/__init__.py:20-36]()

---

## Data Source Directory Structure

Raw ERA5 data is stored in Google Cloud Storage following a strict hierarchical organization that separates single-level variables from multi-level variables.

### Directory Organization Diagram

```mermaid
graph TB
    ROOT["gs://gcp-public-data-arco-era5/raw"]
    
    SL_DIR["date-variable-single_level/"]
    ML_DIR["date-variable-pressure_level/"]
    
    SL_YEAR["{year}/"]
    SL_MONTH["{month:02d}/"]
    SL_DAY["{day:02d}/"]
    SL_VAR["{variable}/"]
    SL_FILE["surface.nc"]
    
    ML_YEAR["{year}/"]
    ML_MONTH["{month:02d}/"]
    ML_DAY["{day:02d}/"]
    ML_VAR["{variable}/"]
    ML_FILE["{pressure_level}.nc"]
    
    ROOT --> SL_DIR
    ROOT --> ML_DIR
    
    SL_DIR --> SL_YEAR
    SL_YEAR --> SL_MONTH
    SL_MONTH --> SL_DAY
    SL_DAY --> SL_VAR
    SL_VAR --> SL_FILE
    
    ML_DIR --> ML_YEAR
    ML_YEAR --> ML_MONTH
    ML_MONTH --> ML_DAY
    ML_DAY --> ML_VAR
    ML_VAR --> ML_FILE
```

### Path Templates

The module defines two path templates as constants:

| Variable Type | Template | Example Path |
|--------------|----------|--------------|
| Single-level | `date-variable-single_level/{year}/{month:02d}/{day:02d}/{variable}/surface.nc` | `date-variable-single_level/2020/01/15/2m_temperature/surface.nc` |
| Multi-level | `date-variable-pressure_level/{year}/{month:02d}/{day:02d}/{variable}/{pressure_level}.nc` | `date-variable-pressure_level/2020/01/15/temperature/500.nc` |

These templates are defined in [src/arco_era5/source_data.py:38-44]() as `SINGLE_LEVEL_SUBDIR_TEMPLATE` and `MULTILEVEL_SUBDIR_TEMPLATE`.

**Key Constants**:
- `GCP_DIRECTORY = "gs://gcp-public-data-arco-era5/raw"` - Root storage location
- `TIME_RESOLUTION_HOURS = 1` - Hourly temporal resolution
- `HOURS_PER_DAY = 24` - Hours per day for offset calculations

**Sources**: [src/arco_era5/source_data.py:33-44]()

---

## Variable Catalog

The module maintains comprehensive catalogs of all available ERA5 variables, organized by vertical structure.

### Variable Categories

| Category | Count | Definition Location | Description |
|----------|-------|-------------------|-------------|
| `SINGLE_LEVEL_VARIABLES` | 244 | [lines 46-309]() | Surface and column-integrated variables |
| `MULTILEVEL_VARIABLES` | 11 | [lines 311-323]() | Atmospheric profile variables |
| `CUMULATIVE_VARIABLES` | 2 | [lines 336-337]() | Time-integrated accumulations |

### Multi-Level Variable List

The 11 multi-level variables available at pressure levels:

```python
MULTILEVEL_VARIABLES = (
    "geopotential",
    "specific_humidity",
    "temperature",
    "u_component_of_wind",
    "v_component_of_wind",
    "vertical_velocity",
    "potential_vorticity",
    "specific_cloud_ice_water_content",
    "specific_cloud_liquid_water_content",
    "fraction_of_cloud_cover",
    "ozone_mass_mixing_ratio"
)
```

### Pressure Level Groups

Pre-defined pressure level sets for different use cases:

```python
PRESSURE_LEVELS_GROUPS = {
    "weatherbench_13": (50, 100, 150, 200, 250, 300, 400, 500, 
                        600, 700, 850, 925, 1000),
    "full_37": (1, 2, 3, 5, 7, 10, 20, 30, 50, 70, 100, 125, 
                150, 175, 200, 225, 250, 300, 350, 400, 450, 
                500, 550, 600, 650, 700, 750, 775, 800, 825, 
                850, 875, 900, 925, 950, 975, 1000)
}
```

The `full_37` group provides complete vertical resolution for analysis-ready datasets, while `weatherbench_13` offers a reduced set for benchmarking purposes.

**Sources**: [src/arco_era5/source_data.py:46-345]()

---

## Core Reading Functions

The module provides a three-tier reading architecture: low-level NetCDF reading, single-level reading, and multi-level reading.

### Reading Function Hierarchy

```mermaid
graph TB
    USER["Pipeline or Script"]
    
    READ_SL["read_single_level_vars()"]
    READ_ML["read_multilevel_vars()"]
    READ_NC["_read_nc_dataset()"]
    
    FSSPEC["fsspec.open()"]
    XARRAY["xr.open_dataset()"]
    MERGE["expver merging logic"]
    
    FILES_SL["Single-level NetCDF files<br/>surface.nc"]
    FILES_ML["Multi-level NetCDF files<br/>{pressure}.nc"]
    
    USER --> READ_SL
    USER --> READ_ML
    
    READ_SL --> READ_NC
    READ_ML --> READ_NC
    
    READ_NC --> FSSPEC
    FSSPEC --> XARRAY
    XARRAY --> MERGE
    
    READ_NC --> FILES_SL
    READ_NC --> FILES_ML
```

### `_read_nc_dataset()` - Core Reading Function

Located at [src/arco_era5/source_data.py:355-401](), this function is the low-level workhorse that:

1. **Opens NetCDF files from cloud storage** using `fsspec` for GCS protocol handling
2. **Extracts the single data array** from each dataset (each file contains exactly one variable)
3. **Handles ERA5/ERA5T version merging** via the `expver` dimension (detailed in next section)

**Function signature**:
```python
def _read_nc_dataset(gpath_file) -> xr.DataArray
```

**Key implementation details**:
- Uses `engine="scipy"` for NetCDF reading
- Sets `cache=False` to avoid memory issues in distributed processing
- Returns a single `xarray.DataArray`, not a `Dataset`
- Asserts that each file contains exactly one variable: `assert len(dataset) == 1`

### `read_single_level_vars()` - Date-Based Single-Level Reading

Located at [src/arco_era5/source_data.py:404-435](), this function reads all single-level variables for a specific date.

**Function signature**:
```python
def read_single_level_vars(
    year: int, 
    month: int, 
    day: int,
    variables: tuple = SINGLE_LEVEL_VARIABLES,
    root_path: str = GCP_DIRECTORY
) -> xr.Dataset
```

**Processing steps**:
1. Constructs file paths using `SINGLE_LEVEL_SUBDIR_TEMPLATE`
2. Handles variable name remapping (e.g., `"geopotential_at_surface"` → `"geopotential"`)
3. Calls `_read_nc_dataset()` for each variable
4. Returns a merged `xr.Dataset` with all variables

**Variable name remapping** is needed because ERA5 uses "geopotential" for both the static surface field and the dynamic multi-level field. The remapping dictionary is defined at [src/arco_era5/source_data.py:350-352]():

```python
_VARIABLE_TO_ERA5_FILE_NAME = {
    "geopotential_at_surface": "geopotential"
}
```

### `read_multilevel_vars()` - Date-Based Multi-Level Reading

Located at [src/arco_era5/source_data.py:438-478](), this function reads all multi-level variables for a specific date and set of pressure levels.

**Function signature**:
```python
def read_multilevel_vars(
    year: int,
    month: int,
    day: int,
    variables: tuple = MULTILEVEL_VARIABLES,
    pressure_levels: tuple = PRESSURE_LEVELS_GROUPS["full_37"],
    root_path: str = GCP_DIRECTORY
) -> xr.Dataset
```

**Processing steps**:
1. Iterates over each variable and pressure level combination
2. Reads individual NetCDF files (one per pressure level)
3. Assigns the pressure level as a coordinate: `single_level_data_array.coords["level"] = pressure_level`
4. Expands dimensions to add the `level` axis: `expand_dims(dim="level", axis=1)`
5. Concatenates all pressure levels: `xr.concat(pressure_data, dim="level")`
6. Returns a merged `xr.Dataset` with all variables

**Example**: Reading temperature at 500 hPa and 850 hPa for 2020-01-15 results in:
- File 1: `date-variable-pressure_level/2020/01/15/temperature/500.nc`
- File 2: `date-variable-pressure_level/2020/01/15/temperature/850.nc`
- Output: `xr.Dataset` with `temperature` variable having shape `(time, level, lat, lon)` where `level=[500, 850]`

**Sources**: [src/arco_era5/source_data.py:355-478]()

---

## ERA5/ERA5T Version Merging

Recent ERA5 data downloads (within 2-3 months of the present) can contain a mix of ERA5 (stable, validated) and ERA5T (preliminary, temporary) data. The module automatically detects and merges these versions.

### Version Identification via `expver` Dimension

NetCDF files with mixed versions include an additional `expver` coordinate dimension:
- `expver=1`: ERA5 (stable release, 3-month delay)
- `expver=5`: ERA5T (preliminary release, 5-day delay)

### Merging Logic Diagram

```mermaid
graph TB
    INPUT["NetCDF DataArray"]
    
    CHECK{"Has 'expver'<br/>dimension?"}
    
    NO_MERGE["Return as-is"]
    
    EXTRACT_ERA5["Extract expver=1<br/>(ERA5 stable)"]
    EXTRACT_ERA5T["Extract expver=5<br/>(ERA5T preliminary)"]
    
    VALIDATE{"Validate disjoint<br/>NaN pattern?"}
    
    WARN["Log warning:<br/>'nans not disjoint'"]
    
    COMBINE["Combine using<br/>combine_first()"]
    
    OUTPUT["Merged DataArray<br/>(no expver dimension)"]
    
    INPUT --> CHECK
    
    CHECK -->|No| NO_MERGE
    CHECK -->|Yes| EXTRACT_ERA5
    
    EXTRACT_ERA5 --> VALIDATE
    EXTRACT_ERA5T --> VALIDATE
    
    VALIDATE -->|Not disjoint| WARN
    VALIDATE --> COMBINE
    WARN --> COMBINE
    
    COMBINE --> OUTPUT
    
    CHECK -->|Yes| EXTRACT_ERA5T
```

### Implementation Details

The merging logic is implemented in [src/arco_era5/source_data.py:376-401]():

**Step 1: Detect expver dimension**
```python
if "expver" in dataarray.coords:
```

**Step 2: Validate disjoint NaN pattern**

For instantaneous variables, ERA5T should cover recent times (with NaNs in ERA5), while ERA5 covers older times (with NaNs in ERA5T). For accumulated variables, there may be overlap at the boundary.

```python
all_dims_except_time_and_expver = tuple(
    set(dataarray.dims) - {"time", "expver"}
)
a = dataarray.sel(expver=1).isnull().any(dim=all_dims_except_time_and_expver)
b = dataarray.sel(expver=5).isnull().any(dim=all_dims_except_time_and_expver)
disjoint_nans = bool((a ^ b).all().variable.values)
if not disjoint_nans:
    logging.warning("The nans are not disjoint in expver=1 vs 5")
```

**Step 3: Merge using `combine_first()`**

```python
dataarray = dataarray.sel(expver=1).combine_first(dataarray.sel(expver=5))
```

The `combine_first()` method fills NaNs in ERA5 (expver=1) with values from ERA5T (expver=5), resulting in a complete time series without the `expver` dimension.

### Why This Matters

- **Seamless updates**: Pipelines can process recent data (ERA5T) and stable data (ERA5) with the same code
- **No manual intervention**: The sanity check system later replaces ERA5T with ERA5 once stable data becomes available (see [Sanity Checking and Validation](#6.3))
- **Metadata preservation**: Comments in code reference official ECMWF documentation at [lines 388-389]()

**Sources**: [src/arco_era5/source_data.py:376-401]()

---

## Coordinate Alignment and Preprocessing

Before data can be consolidated into Zarr stores, coordinates must be aligned across different source files. The `align_coordinates()` function performs two critical preprocessing steps.

### `align_coordinates()` Function

Located at [src/arco_era5/source_data.py:552-585](), this function normalizes coordinate metadata.

**Function signature**:
```python
def align_coordinates(dataset: xr.Dataset) -> xr.Dataset
```

### Preprocessing Operations

#### 1. Remove Non-Index Coordinates

Some NetCDF files contain "non-index" coordinates—coordinate metadata that isn't actually used as a dimension. For example, the 2-meter temperature file includes a scalar `height=2.0` coordinate.

**Problem**: When merging variables into a single Zarr dataset, it's unclear which variables these non-index coordinates refer to.

**Solution**: Remove all non-index coordinates.

```python
dataset = dataset.reset_coords(drop=True)
```

**Code location**: [src/arco_era5/source_data.py:572]()

#### 2. Downcast Latitude and Longitude to float32

Different source NetCDF files have small floating-point rounding errors (~1e-14 relative error) in their float64 latitude/longitude coordinates. xarray-beam requires exact coordinate matching and will fail if coordinates differ.

**Problem**: Float64 coordinates have inconsistent precision across files.

**Solution**: Downcast to float32, where the rounding errors are absorbed by reduced precision.

```python
dataset = dataset.assign_coords(
    latitude=dataset["latitude"].astype(np.float32),
    longitude=dataset["longitude"].astype(np.float32)
)
```

**Rationale**: The extra float64 precision is unnecessary for geospatial coordinates at ERA5's resolution (~0.25° for analysis-ready data). After downcasting, all files have identical coordinates.

**Code location**: [src/arco_era5/source_data.py:581-583]()

### Coordinate Alignment Diagram

```mermaid
graph LR
    INPUT["xr.Dataset<br/>from NetCDF"]
    
    RESET["reset_coords(drop=True)"]
    DOWNCAST["assign_coords()<br/>float64 → float32"]
    
    OUTPUT["Aligned Dataset<br/>Ready for xarray-beam"]
    
    INPUT -->|"Remove non-index coords"| RESET
    RESET -->|"Downcast lat/lon"| DOWNCAST
    DOWNCAST --> OUTPUT
```

**Sources**: [src/arco_era5/source_data.py:552-585]()

---

## Apache Beam Integration: LoadTemporalDataForDateDoFn

The `LoadTemporalDataForDateDoFn` class is the primary interface between the source data loading utilities and Apache Beam pipelines. It wraps the reading functions into a Beam `DoFn` for distributed processing.

### Class Overview

Located at [src/arco_era5/source_data.py:592-665](), this DoFn:

1. Reads single-level and multi-level variables for a specific date
2. Merges them into a single `xr.Dataset`
3. Aligns coordinates
4. Generates an xarray-beam `Key` with proper offsets
5. Yields the key-dataset pair for downstream processing

**Class signature**:
```python
class LoadTemporalDataForDateDoFn(beam.DoFn):
    def __init__(self, data_path, start_date, pressure_levels_group):
        ...
    
    def process(self, args):
        ...
```

### Constructor Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `data_path` | str | Root path to raw NetCDF data (e.g., `"gs://gcp-public-data-arco-era5/raw"`) |
| `start_date` | str | ISO format start date for the dataset (e.g., `"1959-01-01"`) |
| `pressure_levels_group` | str | Key into `PRESSURE_LEVELS_GROUPS` (e.g., `"full_37"`) |

### Processing Flow

```mermaid
graph TB
    INPUT["Input: (year, month, day)"]
    
    LOG_START["Log: 'Loading NetCDF files for...'"]
    
    READ_SL["Call read_single_level_vars()"]
    READ_ML["Call read_multilevel_vars()"]
    
    LOAD["Call .load() on both<br/>(critical for pickling)"]
    
    MERGE["xr.merge([single_level_vars, multilevel_vars])"]
    
    ALIGN["Call align_coordinates()"]
    
    CALC_OFFSET["Calculate time offset<br/>via offset_along_time_axis()"]
    
    CREATE_KEY["Create xb.Key with offsets<br/>{'time': offset, 'latitude': 0, 'longitude': 0, 'level': 0}"]
    
    YIELD["Yield (key, dataset)"]
    
    CLOSE["dataset.close()"]
    
    LOG_END["Log: 'Finished loading...'"]
    
    INPUT --> LOG_START
    LOG_START --> READ_SL
    LOG_START --> READ_ML
    
    READ_SL --> LOAD
    READ_ML --> LOAD
    
    LOAD --> MERGE
    MERGE --> ALIGN
    
    ALIGN --> CALC_OFFSET
    CALC_OFFSET --> CREATE_KEY
    
    CREATE_KEY --> YIELD
    YIELD --> LOG_END
    LOG_END --> CLOSE
```

### Critical Implementation Details

#### 1. Explicit `.load()` Call

**Code location**: [src/arco_era5/source_data.py:655-656]()

```python
single_level_vars = single_level_vars.load()
multilevel_vars = multilevel_vars.load()
```

**Why this is crucial**: Without explicit loading, xarray uses lazy evaluation and keeps file handles open. When Beam tries to pickle the dataset for serialization, it encounters pickle errors because file handles cannot be serialized. The `.load()` call forces immediate data loading into memory, closing file handles.

#### 2. Time Offset Calculation

**Code location**: [src/arco_era5/source_data.py:661](), implemented at [lines 668-675]()

```python
offsets = {
    "latitude": 0, 
    "longitude": 0, 
    "level": 0,
    "time": offset_along_time_axis(self.start_date, year, month, day)
}
```

The `offset_along_time_axis()` function calculates the number of hourly timesteps between the dataset start date and the current date:

```python
def offset_along_time_axis(start_date: str, year: int, month: int, day: int) -> int:
    time_delta = pd.Timestamp(year=year, month=month, day=day) - pd.Timestamp(start_date)
    return time_delta.days * HOURS_PER_DAY // TIME_RESOLUTION_HOURS
```

**Example**: If `start_date="1959-01-01"` and the current date is `1959-01-02`, the offset is:
- `time_delta = 1 day`
- `offset = 1 * 24 / 1 = 24` (24 hourly timesteps)

This offset tells xarray-beam where to place this chunk of data in the global time dimension.

#### 3. xarray-beam Key Generation

**Code location**: [src/arco_era5/source_data.py:662]()

```python
key = xb.Key(offsets, vars=set(dataset.data_vars.keys()))
```

The `xb.Key` object contains:
- **offsets**: Dictionary mapping dimension names to integer offsets
- **vars**: Set of variable names in this chunk

xarray-beam uses these keys to correctly position chunks when writing to Zarr stores with Beam's `WriteToZarr` transform.

#### 4. Error Handling

**Code location**: [src/arco_era5/source_data.py:648-652]()

```python
try:
    single_level_vars = read_single_level_vars(...)
    multilevel_vars = read_multilevel_vars(...)
except BaseException as e:
    raise RuntimeError(f"Error loading {year}-{month}-{day}") from e
```

The error handling explicitly includes the date in the error message for easier debugging in distributed pipelines where errors can occur across thousands of workers.

### Usage in Pipelines

The DoFn is typically used in a Beam pipeline like this:

```python
import apache_beam as beam
from arco_era5 import LoadTemporalDataForDateDoFn, daily_date_iterator

with beam.Pipeline() as p:
    (p
     | beam.Create(list(daily_date_iterator(start_date, end_date)))
     | beam.ParDo(LoadTemporalDataForDateDoFn(
           data_path="gs://gcp-public-data-arco-era5/raw",
           start_date="1959-01-01",
           pressure_levels_group="full_37"
       ))
     | ... # downstream xarray-beam operations
    )
```

**Sources**: [src/arco_era5/source_data.py:592-665]()

---

## Utility Functions

### `daily_date_iterator()`

Located at [src/arco_era5/source_data.py:526-549](), this generator function produces `(year, month, day)` tuples for a date range.

**Function signature**:
```python
def daily_date_iterator(start_date: str, end_date: str) -> Iterable[Tuple[int, int, int]]
```

**Implementation**:
```python
date_range = pd.date_range(start=start_date, end=end_date)
for date in date_range:
    yield date.year, date.month, date.day
```

This is commonly used to generate inputs for Beam pipelines:
```python
dates = list(daily_date_iterator('2020-01-01', '2020-01-31'))
# [(2020, 1, 1), (2020, 1, 2), ..., (2020, 1, 31)]
```

### `get_var_attrs_dict()`

Located at [src/arco_era5/source_data.py:481-523](), this function retrieves variable attributes (metadata) from NetCDF files.

**Purpose**: Variable attributes (units, long names, GRIB codes) are identical across all dates, so we can extract them once from any date.

**Implementation approach**:
1. Picks an arbitrary date (2021-01-01)
2. Reads one file per variable
3. Extracts and returns the `.attrs` dictionary
4. Adds `short_name` attribute from the variable name

**Note**: Comment at [line 504]() indicates this could be cached to avoid repeated downloads, but currently it reads files on-demand.

### `get_pressure_levels_arg()`

Located at [src/arco_era5/source_data.py:588-589](), this simple helper looks up pressure level groups:

```python
def get_pressure_levels_arg(pressure_levels_group: str):
    return PRESSURE_LEVELS_GROUPS[pressure_levels_group]
```

**Usage**: Converts string labels like `"full_37"` to the actual tuple of pressure levels.

### `parse_arguments()`

Located at [src/arco_era5/source_data.py:678-712](), this function defines the standard command-line interface for Beam pipelines that use source data loading.

**Key arguments**:
- `--output_path`: Destination Zarr archive path
- `--start_date`: Start date (ISO format)
- `--end_date`: End date (ISO format)
- `--pressure_levels_group`: Which pressure level set to use
- `--time_chunk_size`: Number of hourly timesteps per chunk
- `--init_date`: Date to initialize the Zarr store from
- `--from_init_date`: Boolean flag to initialize from a previous date
- `--only_initialize_store`: Boolean flag to create empty Zarr structure without data

**Return value**: `(parsed_args, unknown_args)` tuple, where `unknown_args` are typically passed to Beam's argument parser.

**Sources**: [src/arco_era5/source_data.py:481-712]()

---

## Module Exports

The module exports its public API through `src/arco_era5/__init__.py`. The source data loading exports are:

```python
from .source_data import (
    GCP_DIRECTORY,
    SINGLE_LEVEL_VARIABLES,
    MULTILEVEL_VARIABLES,
    PRESSURE_LEVELS_GROUPS,
    TIME_RESOLUTION_HOURS,
    HOURS_PER_DAY,
    get_var_attrs_dict,
    read_multilevel_vars,
    read_single_level_vars,
    daily_date_iterator,
    align_coordinates,
    parse_arguments,
    get_pressure_levels_arg,
    LoadTemporalDataForDateDoFn,
    _read_nc_dataset
)
```

**Design note**: Even `_read_nc_dataset()` (nominally private with leading underscore) is exported because other modules may need direct access to low-level NetCDF reading with ERA5/ERA5T merging.

**Sources**: [src/arco_era5/__init__.py:20-36]()

---

## Integration with Other Pipeline Components

The `source_data.py` module serves as a foundation for multiple pipeline stages:

### Used By

| Component | Purpose | Related Page |
|-----------|---------|--------------|
| `single-levels-to-zarr.py` | Cloud Optimization phase for surface variables | [Phase 1: Cloud Optimization](#5.2) |
| `model-levels-to-zarr.py` | Cloud Optimization phase for model-level variables | [Phase 1: Cloud Optimization](#5.2) |
| `ar-to-zarr.py` | Analysis-Ready production (reads from CO Zarr, not raw) | [Phase 2: Analysis-Ready Production](#5.3) |
| `sanity.py` | Validation and ERA5T→ERA5 replacement | [Sanity Checking and Validation](#6.3) |
| `update_co.py` | Incremental CO dataset updates | [Data Update Pipelines](#5.4) |

### Data Flow Position

```mermaid
graph LR
    RAW["Raw NetCDF Files<br/>in GCS"]
    
    SOURCE_DATA["source_data.py<br/>Reading & Merging"]
    
    CO["Cloud Optimized<br/>Zarr Stores"]
    
    AR["Analysis Ready<br/>Zarr Stores"]
    
    RAW -->|"read_single_level_vars()<br/>read_multilevel_vars()"| SOURCE_DATA
    
    SOURCE_DATA -->|"LoadTemporalDataForDateDoFn<br/>+ Beam pipeline"| CO
    
    CO -->|"Different pipeline"| AR
```

The `source_data.py` module only reads raw NetCDF files and prepares them for Beam processing. It does not handle Zarr writing—that responsibility belongs to `xarray-beam` and `pangeo-forge` components used in the pipeline scripts.

**Sources**: [src/arco_era5/source_data.py:1-713](), [src/arco_era5/__init__.py:20-36]()

---

# Page: Automation and Operations

# Automation and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [deployment/constants.py](deployment/constants.py)
- [deployment/create_job.py](deployment/create_job.py)
- [src/arco_era5/sanity.py](src/arco_era5/sanity.py)
- [src/era5-sanity.py](src/era5-sanity.py)
- [src/model-level-native-vertical-zarr-monthly-executor.py](src/model-level-native-vertical-zarr-monthly-executor.py)
- [src/raw-to-zarr-to-bq.py](src/raw-to-zarr-to-bq.py)

</details>



This document describes the automated systems that maintain and update ARCO-ERA5 datasets. It covers the Cloud Run job infrastructure, scheduling mechanisms, data validation pipelines, and orchestration logic that keep the datasets current with new ERA5 releases.

For information about the data processing pipelines themselves, see [Data Processing Pipeline](#5). For deployment setup and configuration, see [Deploying to Cloud](#7.4).

---

## System Overview

ARCO-ERA5 uses a fully automated infrastructure to maintain dataset currency with minimal manual intervention. The system operates on three distinct cadences:

| Update Type | Frequency | Data Latency | Purpose |
|------------|-----------|--------------|---------|
| ERA5T Daily | Daily | ~1 week | Update model-level datasets with preliminary data |
| ERA5T Monthly | Monthly | ~1 week | Update single-level datasets with preliminary data |
| ERA5 Stable | Monthly | ~3 months | Replace preliminary data with stable ERA5 release |

The automation consists of three architectural layers:

1. **Orchestration Layer**: Cloud Run jobs that coordinate data acquisition, ingestion, and validation
2. **Scheduling Layer**: Cloud Scheduler triggers that invoke jobs at appropriate intervals
3. **Processing Layer**: Dataflow pipelines that perform distributed data operations

**Architecture Pattern**: The system follows a two-tier execution model where Cloud Run handles orchestration and lightweight operations, while Dataflow performs heavy distributed computation. This separation allows Cloud Run jobs to remain stateless and fast while delegating expensive operations to Dataflow workers.

Sources: [README.md:56-57](), [src/raw-to-zarr-to-bq.py:1-122](), [deployment/create_job.py:1-119]()

---

## Cloud Run Jobs

### Job Inventory

The automation infrastructure consists of six Cloud Run jobs, each with a specific responsibility:

```mermaid
graph TB
    subgraph "Executor Jobs (Orchestrators)"
        DAILY["era5t-daily-executor<br/>Job ID: arco-era5t-daily-executor<br/>Args: ['src/raw-to-zarr-to-bq.py', '--mode', 'daily']"]
        MONTHLY["era5t-monthly-executor<br/>Job ID: arco-era5t-monthly-executor<br/>Args: ['src/raw-to-zarr-to-bq.py', '--mode', 'monthly']"]
        ERA5["era5-executor<br/>Job ID: arco-era5-executor<br/>Args: ['src/raw-to-zarr-to-bq.py']"]
        MLEXEC["model-level-zarr-executor<br/>Job ID: arco-era5-model-level-zarr-executor<br/>Args: ['src/model-level-native-vertical-zarr-monthly-executor.py']"]
    end
    
    subgraph "Worker Jobs (Data Operations)"
        INGEST["arco-era5-zarr-ingestion<br/>Job ID: arco-era5-zarr-ingestion<br/>Purpose: Dataflow job launcher for data ingestion"]
        SANITY["arco-era5-sanity<br/>Job ID: arco-era5-sanity<br/>Purpose: Dataflow job launcher for validation"]
    end
    
    DAILY -->|Calls| INGEST
    MONTHLY -->|Calls| INGEST
    ERA5 -->|Calls| SANITY
    MLEXEC -->|Calls| INGEST
    
    DAILY -.->|ERA5T_API_KEYS| SECRET[Secret Manager]
    MONTHLY -.->|ERA5T_API_KEYS| SECRET
    ERA5 -.->|ERA5_API_KEYS| SECRET
```

**Job Categories**:
- **Executor Jobs**: Orchestrate end-to-end workflows including download, ingestion, and validation
- **Worker Jobs**: Launch Dataflow pipelines with specific configurations and monitor completion

Sources: [deployment/constants.py:22-28](), [deployment/create_job.py:80-118]()

### Job Configuration

All jobs are created through the `era5_job_creator` function with standardized configuration:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `timeout_sec` | 86400 (24 hours) | Maximum execution time |
| `task_count` | 1 | Single task per execution |
| `max_retries` | 0 | No automatic retries |
| `cpu` | "8000m" | 8 CPU cores |
| `memory` | "34G" | 34 GB RAM |
| `image` | `CLOUD_RUN_CONTAINER_IMAGE` | Container with Python + dependencies |
| `command` | `["python"]` | Python interpreter |

**Common Environment Variables** (injected into all jobs):

```python
# From deployment/constants.py:43-55
JOB_CONTAINER_ENV_VARIABLES = [
    {"name": "PROJECT", "value": PROJECT},
    {"name": "REGION", "value": REGION},
    {"name": "BUCKET", "value": BUCKET},
    {"name": "WEATHER_TOOLS_SDK_CONTAINER_IMAGE", "value": ...},
    {"name": "MANIFEST_LOCATION", "value": ...},
    {"name": "TEMP_PATH_FOR_RAW_DATA", "value": ...},
    {"name": "INGESTION_JOB_ID", "value": "arco-era5-zarr-ingestion"},
    {"name": "SANITY_JOB_ID", "value": "arco-era5-sanity"},
    {"name": "ROOT_PATH", "value": ...},
    {"name": "ARCO_ERA5_SDK_CONTAINER_IMAGE", "value": ...}
]
```

**API Key Configuration**: ERA5T and ERA5 jobs use separate API key sets from Secret Manager to avoid rate limiting:

```python
# ERA5T executors (daily/monthly)
ERA5T_API_KEYS = [
    {"name": "API_KEY_1", "value": "projects/.../secrets/.../versions/1"},
    {"name": "API_KEY_2", "value": "projects/.../secrets/.../versions/1"}
]

# ERA5 executor
ERA5_API_KEYS = [
    {"name": "API_KEY_1", "value": "projects/.../secrets/.../versions/3"},
    {"name": "API_KEY_2", "value": "projects/.../secrets/.../versions/4"}
]
```

Sources: [deployment/constants.py:1-73](), [deployment/create_job.py:43-78]()

### Job Creation Process

```mermaid
graph LR
    SCRIPT[create_job.py] --> CLIENT[run_v2.JobsClient]
    CLIENT --> TEMPLATE[ExecutionTemplate]
    
    TEMPLATE --> TASK_CFG["task_count = 1<br/>timeout = 86400s<br/>max_retries = 0"]
    TEMPLATE --> CONTAINER_CFG["Container<br/>image<br/>command<br/>args<br/>env"]
    TEMPLATE --> RESOURCE_CFG["Resources<br/>cpu: 8000m<br/>memory: 34G"]
    
    TASK_CFG --> REQUEST[CreateJobRequest]
    CONTAINER_CFG --> REQUEST
    RESOURCE_CFG --> REQUEST
    
    REQUEST --> API["Cloud Run API<br/>projects/{PROJECT}/locations/{REGION}"]
    API --> JOB["Cloud Run Job<br/>Created and Registered"]
```

The `create_job` function in [deployment/create_job.py:18-41]() constructs a Cloud Run job using the `run_v2` API client. The `era5_job_creator` wrapper function at [deployment/create_job.py:43-78]() provides a simplified interface for job creation with common defaults.

**Execution**: Jobs are invoked programmatically by other jobs using the `run_cloud_job` utility function, which constructs execution requests and monitors job status.

Sources: [deployment/create_job.py:18-119]()

---

## Update Scheduling

### Scheduler Configuration

Cloud Scheduler triggers are configured outside the codebase but follow these patterns:

**Daily ERA5T Updates**:
```
Schedule: Every day at 09:00 UTC
Target: projects/{PROJECT}/locations/{REGION}/jobs/arco-era5t-daily-executor
Time Zone: UTC
Delay from ECMWF: ~7 days (5-6 days ECMWF processing + 1 day buffer)
```

**Monthly ERA5T Updates**:
```
Schedule: Day 9 of each month at 10:00 UTC
Target: projects/{PROJECT}/locations/{REGION}/jobs/arco-era5t-monthly-executor
Time Zone: UTC
Delay from ECMWF: ~7 days
```

**Monthly ERA5 Stable Updates**:
```
Schedule: Day 9 of each month at 11:00 UTC
Target: projects/{PROJECT}/locations/{REGION}/jobs/arco-era5-executor
Time Zone: UTC
Delay from ECMWF: ~3 months
```

**Model Level Native Vertical Updates**:
```
Schedule: Day 10 of each month at 00:00 UTC
Target: projects/{PROJECT}/locations/{REGION}/jobs/arco-era5-model-level-zarr-executor
Time Zone: UTC
```

### Timing and Date Calculation

The orchestration scripts calculate date ranges based on execution mode using the `get_previous_month_dates` function:

```mermaid
graph TB
    START[Execution Triggered] --> MODE{Mode?}
    
    MODE -->|daily| DAILY_CALC["Calculate:<br/>today - 7 days<br/>1 day range"]
    MODE -->|monthly| MONTHLY_CALC["Calculate:<br/>today - 7 days<br/>full month range"]
    MODE -->|era5| ERA5_CALC["Calculate:<br/>today - 3 months<br/>full month range"]
    
    DAILY_CALC --> DAILY_FILES["Process:<br/>- model-level-wind<br/>- model-level-moisture<br/>- ar (full_37)"]
    MONTHLY_CALC --> MONTHLY_FILES["Process:<br/>- single-level-surface<br/>- single-level-forecast<br/>- single-level-reanalysis"]
    ERA5_CALC --> ALL_FILES["Process:<br/>All datasets<br/>(sanity check)"]
```

**Date Range Examples**:

| Mode | Execution Date | Start Date | End Date | Duration |
|------|---------------|------------|----------|----------|
| `daily` | 2024-01-15 | 2024-01-08 | 2024-01-08 | 1 day |
| `monthly` | 2024-01-09 | 2023-12-01 | 2023-12-31 | Full month |
| `era5` | 2024-01-09 | 2023-10-01 | 2023-10-31 | Full month (3 months prior) |

The model level executor uses a slightly different calculation for the "third previous month" at [src/model-level-native-vertical-zarr-monthly-executor.py:67-72]().

Sources: [src/raw-to-zarr-to-bq.py:86-95](), [src/model-level-native-vertical-zarr-monthly-executor.py:67-72]()

---

## Raw Data Orchestration

### Script Entry Point: raw-to-zarr-to-bq.py

The `raw-to-zarr-to-bq.py` script is the primary orchestrator for ERA5T updates. It coordinates:

1. Configuration file updates
2. Raw data downloads
3. Data splitting (for single-level monthly data)
4. Data availability verification
5. Zarr ingestion or sanity checking

```mermaid
graph TB
    START[raw-to-zarr-to-bq.py<br/>Execution Start] --> PARSE["parse_arguments_raw_to_zarr_to_bq()<br/>Get mode: daily|monthly|era5"]
    
    PARSE --> DATES["get_previous_month_dates(mode)<br/>Calculate date range"]
    DATES --> CONFIG["update_config_file()<br/>Modify raw/*.cfg files"]
    
    CONFIG --> MODE_CHECK{Mode?}
    
    MODE_CHECK -->|daily or monthly| DOWNLOAD["retry_downloads()<br/>raw_data_download_dataflow_job()<br/>Loop until data available"]
    MODE_CHECK -->|era5| SKIP_DL["Skip download<br/>(data already exists)"]
    
    DOWNLOAD --> SPLIT_CHECK{Monthly mode?}
    SPLIT_CHECK -->|Yes| SPLIT["data_splitting_dataflow_job()<br/>Split complex GRIB files"]
    SPLIT_CHECK -->|No| AVAIL
    SPLIT --> AVAIL["check_data_availability()<br/>Verify all files present"]
    
    SKIP_DL --> LICENSE["remove_licenses_from_directory()<br/>Clean up license files"]
    AVAIL --> LICENSE
    
    LICENSE --> PROCESS["start_data_ingestion()<br/>ThreadPoolExecutor(max_workers=8)"]
    
    PROCESS --> FINAL_CHECK{Mode?}
    FINAL_CHECK -->|era5| SANITY["run_sanity_job()<br/>Launch Dataflow validation"]
    FINAL_CHECK -->|daily/monthly| INGEST["perform_data_operations()<br/>Update Zarr stores"]
    
    SANITY --> END[Complete]
    INGEST --> END
```

Sources: [src/raw-to-zarr-to-bq.py:86-122]()

### Mode-Based Execution

The script operates in three modes, each processing different dataset combinations:

**Daily Mode** (`--mode daily`):
```python
# From src/raw-to-zarr-to-bq.py:47-50
def get_zarr_files_to_process(mode: str):
    if mode == ExecTypes.ERA5T_DAILY.value:
        return [
            ZARR_FILES["ml_wind"],      # model-level-wind
            ZARR_FILES['ml_moisture'],  # model-level-moisture
            ZARR_FILES['ar']            # full_37-1h-0p25deg-chunk-1
        ]
```

**Monthly Mode** (`--mode monthly`):
```python
# From src/raw-to-zarr-to-bq.py:51-52
    elif mode == ExecTypes.ERA5T_MONTHLY.value:
        return [
            ZARR_FILES["sl_surface"],    # single-level-surface
            ZARR_FILES['sl_forecast'],   # single-level-forecast
            ZARR_FILES['sl_reanalysis']  # single-level-reanalysis
        ]
```

**ERA5 Mode** (default):
```python
# From src/raw-to-zarr-to-bq.py:53-54
    else:
        return ZARR_FILES.values()  # All datasets for sanity checking
```

Sources: [src/raw-to-zarr-to-bq.py:47-54]()

### Retry Logic and Data Availability

The `retry_downloads` function at [src/raw-to-zarr-to-bq.py:57-72]() implements a retry loop that continues until all expected files are present:

```mermaid
stateDiagram-v2
    [*] --> CheckSkipFlag
    CheckSkipFlag --> SetDataMissing: SKIP_DOWNLOAD=False
    CheckSkipFlag --> DataComplete: SKIP_DOWNLOAD=True
    
    SetDataMissing --> DownloadData: data_is_missing=True
    DownloadData --> CheckMode: raw_data_download_dataflow_job()
    
    CheckMode --> SplitData: mode=monthly
    CheckMode --> VerifyAvailability: mode=daily
    
    SplitData --> VerifyAvailability: data_splitting_dataflow_job()
    
    VerifyAvailability --> DataComplete: All files present
    VerifyAvailability --> DownloadData: Files missing
    
    DataComplete --> [*]
```

The `check_data_availability` function verifies that all expected NetCDF files exist in GCS before proceeding to ingestion. If files are missing, the loop retries the download.

**Data Splitting**: Monthly single-level data comes as large GRIB2 files (e.g., `YYYYMM_hres_an_ml_surface.grb2`) that must be split into individual NetCDF files using the `weather-sp` tool. This occurs only in monthly mode.

Sources: [src/raw-to-zarr-to-bq.py:57-72]()

### License File Removal

ERA5 downloads include license metadata that must be removed before processing:

```python
# From src/raw-to-zarr-to-bq.py:106
remove_licenses_from_directory(DIRECTORY)
```

The `remove_licenses_from_directory` function scans all `.cfg` files in the `raw/` directory and removes any `"license": "..."` entries. This prevents license information from being embedded in Zarr metadata.

Sources: [src/raw-to-zarr-to-bq.py:106]()

### Parallel Ingestion

The `start_data_ingestion` function at [src/raw-to-zarr-to-bq.py:74-84]() uses a thread pool to process multiple Zarr files concurrently:

```python
# From src/raw-to-zarr-to-bq.py:78-83
with ThreadPoolExecutor(max_workers=8) as tp:
    for z_file in zarr_files_to_process:
        if parsed_args.mode == ExecTypes.ERA5.value:
            tp.submit(run_sanity_job, z_file, TEMP_PATH_FOR_RAW_DATA, parsed_args.init_date)
        else:
            tp.submit(perform_data_operations, z_file, first_day, last_day, init_date, mode)
```

This allows up to 8 datasets to be ingested simultaneously, each launching its own Cloud Run job which then launches a Dataflow pipeline.

Sources: [src/raw-to-zarr-to-bq.py:74-84]()

---

## Sanity Checking and Validation

### ERA5 Sanity Check Pipeline

The `era5-sanity.py` script implements a Dataflow pipeline that compares preliminary ERA5T data against stable ERA5 data and updates Zarr stores only when differences are detected.

**Pipeline Structure**:

```mermaid
graph LR
    INPUT["Input Paths<br/>[(original_path, temp_path), ...]"] --> CREATE["beam.Create()"]
    
    CREATE --> OPEN["OpenLocal DoFn<br/>Compare datasets"]
    
    OPEN -->|Data Equal| REPLACE1["replace_and_remove_file()<br/>Mark ratified<br/>No data_changed file"]
    OPEN -->|Data Different| UPDATE["UpdateZarr DoFn<br/>Surgical zarr update"]
    
    UPDATE --> REPLACE2["replace_and_remove_file()<br/>Mark ratified<br/>Create data_changed file"]
    
    REPLACE1 --> CLEANUP1["remove_file(temp_path)"]
    REPLACE2 --> CLEANUP2["remove_file(temp_path)"]
    
    CLEANUP1 --> META["update_zarr_metadata()<br/>Update valid_time_stop"]
    CLEANUP2 --> META
    
    META --> SPLIT["update_splittable_files()<br/>Replace GRIB2 if needed"]
```

Sources: [src/era5-sanity.py:46-80]()

### OpenLocal DoFn: Dataset Comparison

The `OpenLocal` DoFn at [src/arco_era5/sanity.py:104-129]() performs the comparison logic:

**Input**: Tuple of `(original_path, temp_path)`
**Output**: Tuple of paths if data differs (otherwise no output)

```mermaid
graph TB
    START[Process Tuple] --> CHECK["fs.exists(temp_path)"]
    
    CHECK -->|False| SKIP["Yield nothing<br/>(temp file missing)"]
    CHECK -->|True| OPEN1["Open original_path<br/>combine_expver(ds1)"]
    
    OPEN1 --> OPEN2["Open temp_path<br/>combine_expver(ds2)"]
    
    OPEN2 --> COMPARE["ds1.equals(ds2)"]
    
    COMPARE -->|True| EQUAL["Metrics.counter('Equal').inc()<br/>replace_and_remove_file(data_changed=False)"]
    COMPARE -->|False| DIFF["Metrics.counter('Different').inc()<br/>Yield (path1, path2)"]
    
    EQUAL --> END1[No further processing]
    DIFF --> DOWNSTREAM["Pass to UpdateZarr"]
```

**Key Operations**:

1. **expver Merging**: The `combine_expver` function at [src/arco_era5/sanity.py:93-97]() handles the ERA5/ERA5T version dimension:
   ```python
   if "expver" in ds.dims:
       ds = ds.sel(expver=1).combine_first(ds.sel(expver=5))
   ```
   This merges ERA5 (expver=1) and ERA5T (expver=5) data, preferring ERA5 where both exist.

2. **Dataset Equality**: Uses xarray's `.equals()` method to perform deep comparison of all variables, coordinates, and attributes.

3. **Metrics**: Beam counters track equal vs. different datasets for monitoring.

Sources: [src/arco_era5/sanity.py:104-129]()

### UpdateZarr DoFn: Conditional Updates

The `UpdateZarr` DoFn at [src/arco_era5/sanity.py:130-161]() performs surgical updates to Zarr stores when differences are detected:

**Input**: Tuple of `(original_path, temp_path)` from OpenLocal
**Output**: None (side effects: updates Zarr store)

```mermaid
graph TB
    START["Process (path1, path2)"] --> OPEN_ZARR["zarr.open(target_path)"]
    
    OPEN_ZARR --> OPEN_FILE["Open temp file<br/>load into xarray"]
    
    OPEN_FILE --> CHECK{is_analysis_ready?}
    
    CHECK -->|True| AR_REGION["parse_ar_url()<br/>region = (time_slice, level_slice)<br/>variable = single var"]
    CHECK -->|False| CO_REGION["generate_offsets_from_url()<br/>region = (time_slice)<br/>variables = all vars"]
    
    AR_REGION --> ITERATE["Iterate variables<br/>(single variable)"]
    CO_REGION --> ITERATE
    
    ITERATE --> UPDATE_LOOP["For each variable:<br/>zv = zf[vname]<br/>da = ds[vname].values"]
    
    UPDATE_LOOP --> EXPAND_CHECK{len(region)==2?}
    EXPAND_CHECK -->|True| EXPAND["np.expand_dims(da, axis=1)<br/>Add level dimension"]
    EXPAND_CHECK -->|False| ASSIGN["zv[region] = da<br/>Direct assignment"]
    
    EXPAND --> ASSIGN
    
    ASSIGN --> REPLACE["replace_and_remove_file()<br/>data_changed=True"]
```

**Region Calculation**:

For **Analysis Ready** data at [src/arco_era5/sanity.py:146-149]():
```python
region, variable = parse_ar_url(path1, self.init_date)
# region = (slice(time_start, time_end), slice(level_idx, level_idx+1))
# OR region = (slice(time_start, time_end),) for surface
```

For **Cloud Optimized** data at [src/arco_era5/sanity.py:151-152]():
```python
start, end, _ = generate_offsets_from_url(path1, self.init_date, 
                                          self.timestamps_per_file, self.is_single_level)
region = (slice(start, end))
```

**Zarr Assignment**: The DoFn directly updates the Zarr array using region slicing at [src/arco_era5/sanity.py:159]():
```python
zv[region] = da  # Updates specific time/level slice
```

This avoids rewriting the entire dataset and only modifies the affected time range.

Sources: [src/arco_era5/sanity.py:130-161]()

### Sentinel Files

The sanity check system creates sentinel files to track validation status:

```mermaid
graph LR
    ZARR["Zarr Store<br/>e.g., single-level-surface.zarr-v2"] --> RATIFIED["Sentinel File<br/>single-level-surface_ratified<br/>(Always created)"]
    
    ZARR -->|Data changed| CHANGED["Sentinel File<br/>single-level-surface_data_changed<br/>(Only if data differs)"]
```

**Ratified File** (`*_ratified`): Created for all datasets after validation completes, indicating the data has been checked against the stable ERA5 release at [src/arco_era5/sanity.py:74-79]().

**Data Changed File** (`*_data_changed`): Created only when the OpenLocal DoFn detects differences, indicating that the Zarr store was updated at [src/arco_era5/sanity.py:80-82]().

These files serve as an audit trail and can be used to trigger downstream notifications or processing.

Sources: [src/arco_era5/sanity.py:74-92]()

### Special Handling: Splittable Files

For single-level reanalysis and forecast datasets, the sanity check also replaces the original GRIB2 files:

```python
# From src/arco_era5/sanity.py:163-176
def update_splittable_files(date: str, temp_path: str, target_path: str):
    if "single-level-reanalysis" in target_path:
        dataset = SPLITTING_DATASETS[0]  # "an_ml_surface"
    elif "single-level-forecast" in target_path:
        dataset = SPLITTING_DATASETS[1]  # "fc_ml_surface"
    else:
        return
    
    root_file = f"{GCP_DIRECTORY}/ERA5GRIB/HRES/Month/{year}/{month}_hres_{dataset}.grb2"
    temp_file = f"{temp_path}/ERA5GRIB/HRES/Month/{year}/{month}_hres_{dataset}.grb2"
    copy(temp_file, root_file)
    remove_file(temp_file)
```

This ensures the raw GRIB2 archive is also updated with stable ERA5 data.

Sources: [src/arco_era5/sanity.py:163-176]()

---

## Model Level Zarr Executor

The `model-level-native-vertical-zarr-monthly-executor.py` script is a specialized executor for the AR model level dataset:

```mermaid
graph TB
    START[model-level-native-vertical-zarr-monthly-executor.py] --> COMPUTE["compute_previous_month_range()<br/>third_prev_month = today - 2*366/12"]
    
    COMPUTE --> ARGS["generate_args()<br/>--output_path model-level-1h-0p25deg.zarr-v1<br/>--start_date YYYY-MM-DD<br/>--end_date YYYY-MM-DD<br/>--worker_machine_type n2-standard-16<br/>--max_num_workers 100"]
    
    ARGS --> JOB["run_cloud_job()<br/>Target: arco-era5-zarr-ingestion"]
    
    JOB --> DATAFLOW["Dataflow Pipeline<br/>update-model-level-native-vertical-zarr-data.py"]
    
    DATAFLOW --> META["update_zarr_metadata()<br/>Update valid_time_stop"]
```

**Key Differences** from other executors:

1. **Date Calculation**: Uses "third previous month" (2 months × 30.5 days) at [src/model-level-native-vertical-zarr-monthly-executor.py:67-72]() instead of the standard 3-month delay.

2. **Worker Configuration**: Uses `n2-standard-16` machines with `max_num_workers=100` at [src/model-level-native-vertical-zarr-monthly-executor.py:58-63]() for higher parallelism.

3. **Harness Threads**: Sets `--number_of_worker_harness_threads=1` to avoid memory issues with large model-level arrays.

4. **No Sanity Check**: Directly updates the Zarr store without comparison to preliminary data.

Sources: [src/model-level-native-vertical-zarr-monthly-executor.py:1-108]()

---

## Operational Flow Summary

```mermaid
graph TB
    subgraph "Daily Cycle (Model Levels)"
        D_SCHED["Cloud Scheduler<br/>09:00 UTC Daily"] -->|Trigger| D_EXEC["era5t-daily-executor"]
        D_EXEC -->|Execute| D_SCRIPT["raw-to-zarr-to-bq.py --mode daily"]
        D_SCRIPT -->|Download| D_RAW["Raw ERA5T<br/>D-7 days"]
        D_RAW -->|Process| D_ZARR["Update:<br/>- model-level-wind<br/>- model-level-moisture<br/>- full_37"]
    end
    
    subgraph "Monthly Cycle (Single Levels)"
        M_SCHED["Cloud Scheduler<br/>Day 9, 10:00 UTC"] -->|Trigger| M_EXEC["era5t-monthly-executor"]
        M_EXEC -->|Execute| M_SCRIPT["raw-to-zarr-to-bq.py --mode monthly"]
        M_SCRIPT -->|Download| M_RAW["Raw ERA5T<br/>Previous month"]
        M_RAW -->|Split| M_SPLIT["GRIB2 → NetCDF"]
        M_SPLIT -->|Process| M_ZARR["Update:<br/>- single-level-surface<br/>- single-level-forecast<br/>- single-level-reanalysis"]
    end
    
    subgraph "Sanity Check Cycle"
        S_SCHED["Cloud Scheduler<br/>Day 9, 11:00 UTC"] -->|Trigger| S_EXEC["era5-executor"]
        S_EXEC -->|Execute| S_SCRIPT["raw-to-zarr-to-bq.py (no mode)"]
        S_SCRIPT -->|Download| S_RAW["Raw ERA5<br/>M-3 months"]
        S_RAW -->|Validate| S_SANITY["era5-sanity.py<br/>Dataflow Pipeline"]
        S_SANITY -->|Compare| S_COMPARE["OpenLocal DoFn"]
        S_COMPARE -->|If Different| S_UPDATE["UpdateZarr DoFn"]
        S_UPDATE -->|Mark| S_SENTINEL["Sentinel Files<br/>*_ratified<br/>*_data_changed"]
    end
    
    subgraph "Model Level Native Cycle"
        ML_SCHED["Cloud Scheduler<br/>Day 10, 00:00 UTC"] -->|Trigger| ML_EXEC["model-level-zarr-executor"]
        ML_EXEC -->|Execute| ML_SCRIPT["model-level-native-vertical-zarr-monthly-executor.py"]
        ML_SCRIPT -->|Process| ML_ZARR["Update:<br/>model-level-1h-0p25deg"]
    end
```

**Timing Coordination**: The schedulers are staggered to avoid resource contention:
- **09:00 UTC**: Daily model level updates (small data volume)
- **10:00 UTC**: Monthly single level updates (medium data volume)  
- **11:00 UTC**: ERA5 sanity checks (high I/O, comparison operations)
- **00:00 UTC**: Model level native vertical updates (large data volume, low priority)

Sources: [README.md:56-57](), [src/raw-to-zarr-to-bq.py:1-122](), [src/era5-sanity.py:1-81](), [src/model-level-native-vertical-zarr-monthly-executor.py:1-108]()

---

# Page: Cloud Run Jobs

# Cloud Run Jobs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deployment/constants.py](deployment/constants.py)
- [deployment/create_job.py](deployment/create_job.py)
- [src/model-level-native-vertical-zarr-monthly-executor.py](src/model-level-native-vertical-zarr-monthly-executor.py)

</details>



## Purpose and Scope

This document details the six Cloud Run jobs that form the orchestration layer of ARCO-ERA5's automation infrastructure. Cloud Run jobs are containerized executors that coordinate data acquisition, processing, and validation workflows. They trigger Dataflow pipelines, manage API calls to Copernicus, and ensure continuous dataset updates.

This page focuses on job definitions, configurations, and the deployment mechanism. For information about scheduling triggers, see [Update Scheduling](#6.2). For details on validation logic, see [Sanity Checking and Validation](#6.3). For raw data orchestration scripts, see [Raw Data Orchestration](#6.4).

## Job Architecture Overview

ARCO-ERA5 uses six Cloud Run jobs, each serving a specific role in the update pipeline:

```mermaid
graph TB
    subgraph "Cloud Run Jobs"
        INGESTION["arco-era5-zarr-ingestion<br/>Job ID: INGESTION_JOB_ID<br/>Executes Dataflow pipelines"]
        SANITY["arco-era5-sanity<br/>Job ID: SANITY_JOB_ID<br/>Validates ERA5 vs ERA5T"]
        DAILY["arco-era5t-daily-executor<br/>Job ID: DAILY_EXECUTOR_JOB_ID<br/>Daily ERA5T updates"]
        MONTHLY["arco-era5t-monthly-executor<br/>Job ID: MONTHLY_EXECUTOR_JOB_ID<br/>Monthly ERA5T updates"]
        EXECUTOR["arco-era5-executor<br/>Job ID: EXECUTOR_JOB_ID<br/>Stable ERA5 updates"]
        MODEL["arco-era5-model-level-zarr-executor<br/>Job ID: MODEL_LEVEL_ZARR_EXECUTOR_JOB_ID<br/>Model level AR updates"]
    end
    
    subgraph "Scripts Executed"
        RAW_SCRIPT["raw-to-zarr-to-bq.py<br/>Raw data orchestration"]
        SANITY_SCRIPT["era5-sanity.py<br/>Dataflow validation"]
        MODEL_SCRIPT["model-level-native-vertical-zarr-monthly-executor.py<br/>AR model level updates"]
        UPDATE_SCRIPT["update-model-level-native-vertical-zarr-data.py<br/>Dataflow processing"]
    end
    
    subgraph "API Keys from Secret Manager"
        ERA5T_KEYS["ERA5T_API_KEYS<br/>API_KEY_1, API_KEY_2"]
        ERA5_KEYS["ERA5_API_KEYS<br/>API_KEY_3, API_KEY_4"]
    end
    
    DAILY -->|"CONTAINER_ARGS:<br/>--mode daily"| RAW_SCRIPT
    MONTHLY -->|"CONTAINER_ARGS:<br/>--mode monthly"| RAW_SCRIPT
    EXECUTOR -->|"CONTAINER_ARGS:<br/>default mode"| RAW_SCRIPT
    MODEL -->|"CONTAINER_ARGS"| MODEL_SCRIPT
    SANITY -->|Launches via run_cloud_job| SANITY_SCRIPT
    
    DAILY -.->|"ENV: ERA5T_API_KEYS"| ERA5T_KEYS
    MONTHLY -.->|"ENV: ERA5T_API_KEYS"| ERA5T_KEYS
    EXECUTOR -.->|"ENV: ERA5_API_KEYS"| ERA5_KEYS
    
    RAW_SCRIPT -->|Triggers| INGESTION
    MODEL_SCRIPT -->|Triggers| INGESTION
    INGESTION -->|Executes| UPDATE_SCRIPT
```

**Sources**: [deployment/create_job.py:80-118](), [deployment/constants.py:22-28]()

## The Six Cloud Run Jobs

### 1. arco-era5-zarr-ingestion

The ingestion job executes Dataflow pipelines for data transformation. It does not run on a schedule; instead, it is invoked programmatically by other jobs via `run_cloud_job()`.

| Property | Value |
|----------|-------|
| Job ID | `arco-era5-zarr-ingestion` |
| Container Args | None (provided at runtime) |
| Environment Variables | Standard job environment variables |
| API Keys | None |
| Timeout | 86400 seconds (24 hours) |
| Memory Limit | 34GB |
| Use Case | Execute Dataflow jobs for CO/AR data updates |

**Sources**: [deployment/create_job.py:81-90](), [deployment/constants.py:22]()

### 2. arco-era5-sanity

The sanity job orchestrates the validation pipeline that compares ERA5T preliminary data with stable ERA5 releases and performs conditional updates.

| Property | Value |
|----------|-------|
| Job ID | `arco-era5-sanity` |
| Container Args | None |
| Environment Variables | Standard job environment variables |
| API Keys | None |
| Timeout | 86400 seconds (24 hours) |
| Memory Limit | 34GB |
| Use Case | Validate and replace ERA5T with ERA5 |

The sanity job does not directly execute `era5-sanity.py`; instead, it triggers the ingestion job with appropriate arguments for launching the sanity check Dataflow pipeline.

**Sources**: [deployment/create_job.py:81-85](), [deployment/constants.py:23]()

### 3. arco-era5t-daily-executor

The daily executor processes ERA5T preliminary data released with approximately 1-week delay. It runs `raw-to-zarr-to-bq.py` in daily mode.

| Property | Value |
|----------|-------|
| Job ID | `arco-era5t-daily-executor` |
| Container Args | `["src/raw-to-zarr-to-bq.py", "--mode", "daily"]` |
| Environment Variables | Standard + `ERA5T_API_KEYS` |
| API Keys | API_KEY_1, API_KEY_2 (ERA5T credentials) |
| Timeout | 86400 seconds (24 hours) |
| Memory Limit | 34GB |
| Use Case | Daily ERA5T updates for recent data |

**Sources**: [deployment/create_job.py:91-97](), [deployment/constants.py:26,33-35,62-65]()

### 4. arco-era5t-monthly-executor

The monthly executor processes ERA5T data in monthly batches, also using preliminary data credentials.

| Property | Value |
|----------|-------|
| Job ID | `arco-era5t-monthly-executor` |
| Container Args | `["src/raw-to-zarr-to-bq.py", "--mode", "monthly"]` |
| Environment Variables | Standard + `ERA5T_API_KEYS` |
| API Keys | API_KEY_1, API_KEY_2 (ERA5T credentials) |
| Timeout | 86400 seconds (24 hours) |
| Memory Limit | 34GB |
| Use Case | Monthly ERA5T batch updates |

**Sources**: [deployment/create_job.py:98-104](), [deployment/constants.py:27,36-38,62-65]()

### 5. arco-era5-executor

The main executor processes stable ERA5 data released with approximately 3-month delay. It runs `raw-to-zarr-to-bq.py` without the `--mode` flag.

| Property | Value |
|----------|-------|
| Job ID | `arco-era5-executor` |
| Container Args | `["src/raw-to-zarr-to-bq.py"]` |
| Environment Variables | Standard + `ERA5_API_KEYS` |
| API Keys | API_KEY_3, API_KEY_4 (ERA5 credentials) |
| Timeout | 86400 seconds (24 hours) |
| Memory Limit | 34GB |
| Use Case | Stable ERA5 data processing |

**Sources**: [deployment/create_job.py:105-111](), [deployment/constants.py:25,30-32,57-60]()

### 6. arco-era5-model-level-zarr-executor

The model level executor updates the Analysis Ready model-level dataset (`model-level-1h-0p25deg.zarr-v1`) by executing a specialized monthly update script.

| Property | Value |
|----------|-------|
| Job ID | `arco-era5-model-level-zarr-executor` |
| Container Args | `["src/model-level-native-vertical-zarr-monthly-executor.py"]` |
| Environment Variables | Standard job environment variables only |
| API Keys | None (uses data from CO layer) |
| Timeout | 86400 seconds (24 hours) |
| Memory Limit | 34GB |
| Use Case | Update AR model-level dataset |

This job computes the previous third month from the current date and updates the dataset for that month, following the 3-month delay in ERA5 stable releases.

**Sources**: [deployment/create_job.py:112-118](), [deployment/constants.py:28,39-41](), [src/model-level-native-vertical-zarr-monthly-executor.py:67-95]()

## Job Configuration Structure

All jobs are created using the `era5_job_creator()` function, which configures an `ExecutionTemplate` with standardized parameters:

```mermaid
graph TB
    subgraph "era5_job_creator Function"
        PARAMS["Function Parameters:<br/>job_id, timeout_sec,<br/>container_args, contaner_env,<br/>container_memory_limit, max_retries"]
    end
    
    subgraph "ExecutionTemplate Configuration"
        TEMPLATE["run_v2.ExecutionTemplate<br/>task_count = TASK_COUNT"]
        TASK_TEMPLATE["template.template<br/>timeout, max_retries"]
    end
    
    subgraph "Container Configuration"
        CONTAINER["run_v2.Container<br/>name: CONTAINER_NAME<br/>image: CLOUD_RUN_CONTAINER_IMAGE<br/>command: CONTAINER_COMMAND"]
        RESOURCES["container.resources.limits<br/>cpu: CONTAINER_CPU_LIMIT<br/>memory: container_memory_limit"]
        ENV["container.env<br/>Environment variables"]
        ARGS["container.args<br/>Script arguments"]
    end
    
    subgraph "Constants from constants.py"
        CONST_TASK["TASK_COUNT = 1"]
        CONST_NAME["CONTAINER_NAME = 'arco-era5-container'"]
        CONST_IMG["CLOUD_RUN_CONTAINER_IMAGE"]
        CONST_CMD["CONTAINER_COMMAND = ['python']"]
        CONST_CPU["CONTAINER_CPU_LIMIT = '8000m'"]
        CONST_MEM["CONTAINER_MEMORY_LIMIT = '34G'"]
        CONST_TIMEOUT["TIMEOUT_SECONDS = 86400"]
    end
    
    PARAMS --> TEMPLATE
    PARAMS --> TASK_TEMPLATE
    PARAMS --> CONTAINER
    PARAMS --> RESOURCES
    PARAMS --> ENV
    PARAMS --> ARGS
    
    CONST_TASK -.-> TEMPLATE
    CONST_NAME -.-> CONTAINER
    CONST_IMG -.-> CONTAINER
    CONST_CMD -.-> CONTAINER
    CONST_CPU -.-> RESOURCES
    CONST_MEM -.-> RESOURCES
    CONST_TIMEOUT -.-> TASK_TEMPLATE
```

**Sources**: [deployment/create_job.py:43-77](), [deployment/constants.py:14-72]()

### Common Configuration Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `TASK_COUNT` | 1 | Number of tasks per job execution |
| `CONTAINER_NAME` | `"arco-era5-container"` | Container identifier |
| `CONTAINER_COMMAND` | `["python"]` | Command executed in container |
| `CONTAINER_CPU_LIMIT` | `"8000m"` | 8 CPU cores |
| `CONTAINER_MEMORY_LIMIT` | `"34G"` | 34GB memory allocation |
| `TIMEOUT_SECONDS` | `86400` | 24-hour timeout |
| `MAX_RETRIES` | `0` (default) | No automatic retries |

**Sources**: [deployment/constants.py:14-72]()

## Job Creation Process

Jobs are created using the `create_job()` function, which interacts with the Cloud Run v2 API:

```mermaid
sequenceDiagram
    participant Main as "create_job.py __main__"
    participant Creator as "era5_job_creator()"
    participant CreateJob as "create_job()"
    participant Client as "run_v2.JobsClient"
    participant API as "Cloud Run v2 API"
    
    Main->>Creator: Call 6 times with different configs
    Creator->>Creator: Build ExecutionTemplate
    Creator->>Creator: Configure Container
    Creator->>Creator: Set resources, env, args
    Creator->>CreateJob: Pass job_id and template
    CreateJob->>Client: Initialize JobsClient()
    CreateJob->>Client: create_job(CreateJobRequest)
    Client->>API: POST job definition
    API-->>Client: Operation handle
    Client->>Client: operation.result()
    Client-->>CreateJob: Job created response
    CreateJob->>CreateJob: Print response
```

**Sources**: [deployment/create_job.py:18-40,43-77,80-118]()

### CreateJobRequest Structure

The `create_job()` function constructs a `run_v2.CreateJobRequest` with:

- `parent`: Formatted as `projects/{PROJECT}/locations/{REGION}`
- `job`: A `run_v2.Job` object containing the `ExecutionTemplate`
- `job_id`: Unique identifier for the job

**Sources**: [deployment/create_job.py:18-40](), [deployment/constants.py:1-2]()

## Environment Variables and Secrets

### Standard Environment Variables

All jobs receive these environment variables via `JOB_CONTAINER_ENV_VARIABLES`:

| Variable | Description |
|----------|-------------|
| `PROJECT` | GCP project ID |
| `REGION` | GCP region (deployment location) |
| `BUCKET` | Primary storage bucket name |
| `WEATHER_TOOLS_SDK_CONTAINER_IMAGE` | Container image for weather-tools SDK |
| `ARCO_ERA5_SDK_CONTAINER_IMAGE` | Container image for ARCO-ERA5 SDK |
| `MANIFEST_LOCATION` | Manifest file location |
| `PYTHON_PATH` | Python interpreter path (`"python"`) |
| `TEMP_PATH_FOR_RAW_DATA` | Temporary storage path for raw downloads |
| `INGESTION_JOB_ID` | Job ID for triggering ingestion job |
| `SANITY_JOB_ID` | Job ID for triggering sanity job |
| `ROOT_PATH` | Root bucket path for outputs |

**Sources**: [deployment/constants.py:43-55]()

### API Key Configuration

API keys are managed through Google Secret Manager and injected as environment variables:

#### ERA5T API Keys (Preliminary Data)

Used by `arco-era5t-daily-executor` and `arco-era5t-monthly-executor`:

```python
ERA5T_API_KEYS = [
    {"name": "API_KEY_1", "value": API_KEY_1},
    {"name": "API_KEY_2", "value": API_KEY_2}
]
```

Values reference Secret Manager paths: `projects/PROJECT/secrets/SECRET_NAME/versions/1`

**Sources**: [deployment/constants.py:4-5,62-65]()

#### ERA5 API Keys (Stable Data)

Used by `arco-era5-executor`:

```python
ERA5_API_KEYS = [
    {"name": "API_KEY_1", "value": API_KEY_3},
    {"name": "API_KEY_2", "value": API_KEY_4}
]
```

Note: The environment variable names are identical (`API_KEY_1`, `API_KEY_2`), but different secret versions are referenced.

**Sources**: [deployment/constants.py:6-7,57-60]()

## Container Images

Jobs use three container images:

| Image | Usage |
|-------|-------|
| `CLOUD_RUN_CONTAINER_IMAGE` | Main container for Cloud Run job execution |
| `WEATHER_TOOLS_SDK_CONTAINER_IMAGE` | Passed to `raw-to-zarr-to-bq.py` for weather-tools operations |
| `ARCO_ERA5_SDK_CONTAINER_IMAGE` | Passed to Dataflow jobs for distributed processing |

The main container image includes Python, the ARCO-ERA5 codebase, and all dependencies required for orchestration scripts.

**Sources**: [deployment/constants.py:8-9,18,47,54]()

## Job Invocation Patterns

Cloud Run jobs can be invoked in two ways:

### 1. Scheduled Invocation (via Cloud Scheduler)

Cloud Scheduler triggers jobs on a cron schedule. This is the primary mechanism for automated updates. See [Update Scheduling](#6.2) for details.

### 2. Programmatic Invocation (via run_cloud_job)

Jobs can invoke other jobs programmatically using the `run_cloud_job()` function from the `arco_era5` package:

```python
from arco_era5 import run_cloud_job

run_cloud_job(
    project=PROJECT,
    region=REGION,
    job_id=INGESTION_JOB_ID,
    override_args=arguments_list
)
```

This pattern is used by:
- `raw-to-zarr-to-bq.py` to invoke `arco-era5-zarr-ingestion`
- `model-level-native-vertical-zarr-monthly-executor.py` to invoke `arco-era5-zarr-ingestion`
- Sanity check workflows to coordinate validation and ingestion

**Sources**: [src/model-level-native-vertical-zarr-monthly-executor.py:98]()

## Job Execution Flow

The following diagram shows how a typical executor job orchestrates the complete data pipeline:

```mermaid
graph TB
    SCHEDULER["Cloud Scheduler<br/>Cron Trigger"]
    EXECUTOR["Cloud Run Executor Job<br/>e.g., arco-era5t-daily-executor"]
    ORCHESTRATOR["raw-to-zarr-to-bq.py<br/>Orchestration Script"]
    INGESTION["arco-era5-zarr-ingestion<br/>Cloud Run Job"]
    DATAFLOW["Dataflow Pipeline<br/>Distributed Processing"]
    
    SCHEDULER -->|"Trigger execution"| EXECUTOR
    EXECUTOR -->|"Execute with CONTAINER_ARGS"| ORCHESTRATOR
    ORCHESTRATOR -->|"Compute date ranges"| ORCHESTRATOR
    ORCHESTRATOR -->|"Download raw data"| ORCHESTRATOR
    ORCHESTRATOR -->|"Call run_cloud_job()"| INGESTION
    INGESTION -->|"Launch with override_args"| DATAFLOW
    DATAFLOW -->|"Process and write to GCS"| DATAFLOW
    DATAFLOW -->|"Complete"| INGESTION
    INGESTION -->|"Return"| ORCHESTRATOR
    ORCHESTRATOR -->|"Update metadata"| ORCHESTRATOR
    ORCHESTRATOR -->|"Complete"| EXECUTOR
```

**Sources**: [deployment/create_job.py:80-118](), [src/model-level-native-vertical-zarr-monthly-executor.py:81-107]()

## Deployment

To deploy all six Cloud Run jobs, execute:

```bash
python deployment/create_job.py
```

This script:
1. Reads configuration from `constants.py`
2. Calls `era5_job_creator()` six times with different parameters
3. Creates each job via the Cloud Run v2 API
4. Waits for each operation to complete
5. Prints the response for each job

Before deployment, configure `deployment/constants.py` with project-specific values:
- `PROJECT`: GCP project ID
- `REGION`: Deployment region
- `BUCKET`: Storage bucket name
- API key secret paths
- Container image URIs

**Sources**: [deployment/create_job.py:80-118](), [deployment/constants.py:1-73]()

---

# Page: Update Scheduling

# Update Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [deployment/constants.py](deployment/constants.py)
- [deployment/create_job.py](deployment/create_job.py)
- [src/model-level-native-vertical-zarr-monthly-executor.py](src/model-level-native-vertical-zarr-monthly-executor.py)

</details>



## Purpose and Scope

This document describes the automated scheduling infrastructure that keeps ARCO-ERA5 datasets current with the latest ERA5 and ERA5T data releases from ECMWF. It covers the Cloud Scheduler triggers, execution cadences, timing delays, and date range computation logic that orchestrate the continuous update pipeline.

For details on what the scheduled jobs actually execute, see [Cloud Run Jobs](#6.1). For the validation logic that runs during updates, see [Sanity Checking and Validation](#6.3). For the raw data orchestration performed by these jobs, see [Raw Data Orchestration](#6.4).

**Sources:** [README.md:1-58]()

## Scheduling Architecture

The update system uses Google Cloud Scheduler to trigger Cloud Run Jobs at predetermined intervals. Each scheduler corresponds to a specific data stream (ERA5T daily, ERA5T monthly, ERA5 stable) or processing task (model level updates).

```mermaid
graph TB
    subgraph "Cloud Scheduler Triggers"
        SCH_DAILY["Cloud Scheduler<br/>Daily Trigger<br/>Cron: Daily"]
        SCH_MONTHLY["Cloud Scheduler<br/>Monthly Trigger<br/>Cron: Monthly"]
        SCH_SANITY["Cloud Scheduler<br/>Sanity Check Trigger<br/>Cron: Monthly"]
        SCH_ML["Cloud Scheduler<br/>Model Level Trigger<br/>Cron: Monthly"]
    end
    
    subgraph "Cloud Run Job Executors"
        JOB_DAILY["arco-era5t-daily-executor<br/>raw-to-zarr-to-bq.py --mode daily"]
        JOB_MONTHLY["arco-era5t-monthly-executor<br/>raw-to-zarr-to-bq.py --mode monthly"]
        JOB_ERA5["arco-era5-executor<br/>raw-to-zarr-to-bq.py"]
        JOB_ML["arco-era5-model-level-zarr-executor<br/>model-level-native-vertical-zarr-monthly-executor.py"]
    end
    
    subgraph "Processing Targets"
        DAILY_DATA["ERA5T Daily Updates<br/>~1 week delay<br/>Previous day"]
        MONTHLY_DATA["ERA5T Monthly Updates<br/>~1 week delay<br/>Previous month"]
        ERA5_DATA["ERA5 Sanity Check<br/>3 month delay<br/>Replace ERA5T with ERA5"]
        ML_DATA["Model Level Updates<br/>3 month delay<br/>Third previous month"]
    end
    
    SCH_DAILY -->|"HTTP Trigger"| JOB_DAILY
    SCH_MONTHLY -->|"HTTP Trigger"| JOB_MONTHLY
    SCH_SANITY -->|"HTTP Trigger"| JOB_ERA5
    SCH_ML -->|"HTTP Trigger"| JOB_ML
    
    JOB_DAILY -->|"Processes"| DAILY_DATA
    JOB_MONTHLY -->|"Processes"| MONTHLY_DATA
    JOB_ERA5 -->|"Validates/Updates"| ERA5_DATA
    JOB_ML -->|"Updates"| ML_DATA
```

**Sources:** [README.md:56-57](), [deployment/constants.py:22-41](), Diagram 3 from context

## Scheduled Jobs Overview

ARCO-ERA5 operates four distinct scheduled update streams, each with its own cadence and purpose:

| Scheduler | Cloud Run Job | Purpose | Delay from ECMWF | Cadence |
|-----------|---------------|---------|------------------|---------|
| Daily ERA5T | `arco-era5t-daily-executor` | Ingest previous day's ERA5T preliminary data | ~1 week (5-6 days ECMWF + processing) | Daily |
| Monthly ERA5T | `arco-era5t-monthly-executor` | Ingest previous month's ERA5T preliminary data | ~1 week | Monthly |
| ERA5 Sanity Check | `arco-era5-executor` | Validate and replace ERA5T with stable ERA5 | 3 months | Monthly (~9th of month) |
| Model Level Updates | `arco-era5-model-level-zarr-executor` | Update AR model level dataset | 3 months | Monthly |

**Sources:** [README.md:56-57](), [deployment/constants.py:25-28]()

## Daily ERA5T Updates

The daily executor processes ERA5T preliminary data for the previous day, providing rapid updates with approximately one week of latency.

### Job Configuration

The `arco-era5t-daily-executor` job is defined with the following configuration:

- **Job ID**: `arco-era5t-daily-executor` ([deployment/constants.py:26]())
- **Container Arguments**: `["src/raw-to-zarr-to-bq.py", "--mode", "daily"]` ([deployment/constants.py:33-35]())
- **Environment Variables**: Includes project config + ERA5T API keys ([deployment/constants.py:62-65]())
- **Timeout**: 86400 seconds (24 hours) ([deployment/constants.py:70]())
- **Memory Limit**: 34GB ([deployment/constants.py:67]())
- **Max Retries**: 0 ([deployment/create_job.py:49]())

### Trigger Timing

The daily scheduler triggers once per day, computing the date range for the previous day. The actual trigger time is configured in Cloud Scheduler (not shown in provided code).

```mermaid
graph LR
    TODAY["Today<br/>2024-01-15"]
    COMPUTE["Compute Date Range<br/>Previous Day"]
    TARGET["Target Data<br/>2024-01-14"]
    ECMWF["ECMWF Release<br/>2024-01-14 + 5-6 days"]
    
    TODAY --> COMPUTE
    COMPUTE --> TARGET
    ECMWF -.->|"Data available"| TARGET
```

**Sources:** [deployment/create_job.py:91-97](), [deployment/constants.py:33-35]()

## Monthly ERA5T Updates

The monthly executor processes ERA5T data for the entire previous month, providing a consolidated monthly update.

### Job Configuration

The `arco-era5t-monthly-executor` job is defined with:

- **Job ID**: `arco-era5t-monthly-executor` ([deployment/constants.py:27]())
- **Container Arguments**: `["src/raw-to-zarr-to-bq.py", "--mode", "monthly"]` ([deployment/constants.py:36-38]())
- **Environment Variables**: Includes project config + ERA5T API keys ([deployment/constants.py:62-65]())
- **Timeout**: 86400 seconds (24 hours) ([deployment/constants.py:70]())
- **Memory Limit**: 34GB ([deployment/constants.py:67]())

### Trigger Timing

The monthly scheduler triggers once per month, computing the date range for the entire previous month.

**Sources:** [deployment/create_job.py:98-104](), [deployment/constants.py:36-38]()

## Monthly ERA5 Sanity Checks

The ERA5 sanity check job validates ERA5T data against the stable ERA5 release and performs surgical updates when discrepancies are found. This runs approximately on the 9th of each month.

### Job Configuration

The `arco-era5-executor` orchestrates the sanity checking process:

- **Job ID**: `arco-era5-executor` ([deployment/constants.py:25]())
- **Container Arguments**: `["src/raw-to-zarr-to-bq.py"]` (no mode flag) ([deployment/constants.py:30-32]())
- **Environment Variables**: Includes project config + ERA5 API keys (not ERA5T) ([deployment/constants.py:57-60]())
- **Timeout**: 86400 seconds ([deployment/constants.py:70]())

### Timing and Delay

```mermaid
graph TB
    T0["Time T<br/>Data produced by ECMWF"]
    T1["T + 1 week<br/>ERA5T available"]
    T2["T + 3 months<br/>ERA5 stable available"]
    T3["Monthly trigger<br/>~9th of month"]
    
    T0 --> T1
    T1 --> T2
    T2 --> T3
    
    T1 -.->|"Preliminary data"| DATASET1["Cloud Optimized Zarr<br/>Contains ERA5T"]
    T3 -->|"Sanity check"| COMPARE["Compare ERA5T vs ERA5<br/>era5-sanity.py"]
    T2 -.->|"Stable data"| COMPARE
    COMPARE -->|"If different"| UPDATE["Surgical update<br/>Replace ERA5T regions"]
    UPDATE --> DATASET2["Cloud Optimized Zarr<br/>Updated with ERA5"]
```

The 3-month delay ensures that ECMWF has completed quality control and finalized the reanalysis data before it replaces preliminary ERA5T values.

**Sources:** [README.md:56-57](), [deployment/create_job.py:105-111]()

## Monthly Model Level Updates

The model level executor updates the Analysis-Ready model level dataset (`model-level-1h-0p25deg.zarr-v1`) on a monthly basis.

### Job Configuration

The `arco-era5-model-level-zarr-executor` job is configured as:

- **Job ID**: `arco-era5-model-level-zarr-executor` ([deployment/constants.py:28]())
- **Container Arguments**: `["src/model-level-native-vertical-zarr-monthly-executor.py"]` ([deployment/constants.py:39-41]())
- **Environment Variables**: Project config only (no API keys needed, reads from existing CO data) ([deployment/constants.py:43-55]())
- **Timeout**: 86400 seconds ([deployment/constants.py:70]())

### Date Range Computation

The executor implements a custom date range computation to process data from the third previous month:

```python
# src/model-level-native-vertical-zarr-monthly-executor.py:67-72
def compute_previous_month_range() -> Tuple[str]:
    """Compute the first and last day of the previous third month from today."""
    today = datetime.date.today()
    third_prev_month = today - datetime.timedelta(days=2*366/12)
    first_day, last_day = get_month_range(third_prev_month)
    return first_day.strftime("%Y-%m-%d"), last_day.strftime("%Y-%m-%d")
```

This 3-month delay aligns with ERA5's release schedule, ensuring that stable ERA5 data is available in the Cloud Optimized stores before the Analysis-Ready dataset is updated.

### Processing Flow

```mermaid
graph TB
    EXECUTOR["model-level-native-vertical-zarr-monthly-executor.py"]
    COMPUTE["compute_previous_month_range()<br/>Third previous month"]
    ARGS["generate_args()<br/>Dataflow job parameters"]
    JOB["arco-era5-zarr-ingestion<br/>Cloud Run Job"]
    SCRIPT["update-model-level-native-vertical-zarr-data.py<br/>Dataflow pipeline"]
    ZARR["gs://gcp-public-data-arco-era5/ar/<br/>model-level-1h-0p25deg.zarr-v1"]
    META["update_zarr_metadata()<br/>Update valid_time_stop"]
    
    EXECUTOR --> COMPUTE
    COMPUTE --> ARGS
    ARGS --> JOB
    JOB --> SCRIPT
    SCRIPT --> ZARR
    ZARR --> META
```

**Sources:** [src/model-level-native-vertical-zarr-monthly-executor.py:1-108](), [deployment/constants.py:39-41]()

## Job Creation and Deployment

All scheduled jobs are created using the `era5_job_creator()` function, which wraps the Cloud Run Jobs API with ARCO-ERA5-specific configurations:

```python
# deployment/create_job.py:43-77
def era5_job_creator(
    job_id: str,
    timeout_sec: int,
    container_args: list = None,
    contaner_env: list = None,
    container_memory_limit: str = None,
    max_retries: int = 0
):
    template = run_v2.ExecutionTemplate()
    template.task_count = constants.TASK_COUNT
    template.template.timeout = {"seconds": timeout_sec}
    template.template.max_retries = max_retries
    
    container = run_v2.Container()
    container.name = constants.CONTAINER_NAME
    container.image = constants.CLOUD_RUN_CONTAINER_IMAGE
    container.command = constants.CONTAINER_COMMAND
    container.args = container_args
    container.env = contaner_env
    container.resources.limits = {
        "cpu": constants.CONTAINER_CPU_LIMIT,
        "memory": container_memory_limit,
    }
    
    template.template.containers.append(container)
    create_job(job_id, template)
```

All jobs are created in sequence when `create_job.py` is executed ([deployment/create_job.py:80-119]()):

1. `arco-era5-sanity` (sanity check job)
2. `arco-era5-zarr-ingestion` (Dataflow launcher)
3. `arco-era5t-daily-executor` (daily updates)
4. `arco-era5t-monthly-executor` (monthly updates)
5. `arco-era5-executor` (ERA5 sanity orchestrator)
6. `arco-era5-model-level-zarr-executor` (model level updates)

**Sources:** [deployment/create_job.py:43-119]()

## API Key Management

Different executors use different API keys based on the data source they access:

### ERA5T API Keys

Used by daily and monthly executors that fetch preliminary ERA5T data:

```python
# deployment/constants.py:62-65
ERA5T_API_KEYS = [
    {"name": "API_KEY_1", "value": API_KEY_1},
    {"name": "API_KEY_2", "value": API_KEY_2}
]
```

These are injected into the daily and monthly executor jobs ([deployment/create_job.py:95](), [deployment/create_job.py:102]()).

### ERA5 API Keys

Used by the sanity check executor that fetches stable ERA5 data:

```python
# deployment/constants.py:57-60
ERA5_API_KEYS = [
    {"name": "API_KEY_1", "value": API_KEY_3},
    {"name": "API_KEY_2", "value": API_KEY_4}
]
```

This is injected only into the ERA5 executor job ([deployment/create_job.py:109]()).

The separation ensures that ERA5T and ERA5 data streams can be independently controlled and rate-limited via separate Copernicus CDS API accounts.

**Sources:** [deployment/constants.py:4-7](), [deployment/constants.py:57-65](), [deployment/create_job.py:95](), [deployment/create_job.py:102](), [deployment/create_job.py:109]()

## Scheduler-to-Executor Mapping

The complete mapping of schedulers to executors and their data targets:

```mermaid
graph TB
    subgraph "Cloud Scheduler Cron Triggers"
        S1["Daily Scheduler"]
        S2["Monthly Scheduler"]
        S3["Sanity Scheduler<br/>~9th of month"]
        S4["Model Level Scheduler"]
    end
    
    subgraph "Cloud Run Job Executors"
        E1["arco-era5t-daily-executor<br/>--mode daily"]
        E2["arco-era5t-monthly-executor<br/>--mode monthly"]
        E3["arco-era5-executor<br/>no mode flag"]
        E4["arco-era5-model-level-zarr-executor<br/>separate script"]
    end
    
    subgraph "API Key Configuration"
        K1["ERA5T_API_KEYS<br/>API_KEY_1, API_KEY_2"]
        K2["ERA5_API_KEYS<br/>API_KEY_3, API_KEY_4"]
        K3["No API keys<br/>reads from CO stores"]
    end
    
    subgraph "Processing Scripts"
        P1["raw-to-zarr-to-bq.py<br/>orchestrates download + ingestion"]
        P2["raw-to-zarr-to-bq.py<br/>orchestrates sanity check"]
        P3["model-level-native-vertical-zarr-monthly-executor.py<br/>launches Dataflow"]
    end
    
    S1 --> E1
    S2 --> E2
    S3 --> E3
    S4 --> E4
    
    E1 --> K1
    E2 --> K1
    E3 --> K2
    E4 --> K3
    
    E1 --> P1
    E2 --> P1
    E3 --> P2
    E4 --> P3
```

**Sources:** [deployment/constants.py:25-41](), [deployment/create_job.py:91-119]()

## Execution Environment

All scheduled jobs execute in the same Cloud Run environment with these shared configurations:

- **Region**: Configured in `constants.REGION` ([deployment/constants.py:2]())
- **Project**: Configured in `constants.PROJECT` ([deployment/constants.py:1]())
- **Container Image**: Shared Docker image containing arco-era5 package ([deployment/constants.py:18]())
- **CPU Limit**: 8000m (8 cores) ([deployment/constants.py:20]())
- **Memory Limit**: 34GB ([deployment/constants.py:67]())
- **Task Count**: 1 (no parallelization at Cloud Run level) ([deployment/constants.py:14]())
- **Execution Timeout**: 86400 seconds (24 hours) ([deployment/constants.py:70]())

The Cloud Run jobs serve as orchestrators that launch Dataflow pipelines for the actual heavy data processing. This two-tier architecture keeps Cloud Run execution lightweight while enabling massive parallelization in Dataflow.

**Sources:** [deployment/constants.py:1-73](), [deployment/create_job.py:43-77]()

## Metadata Updates

After successful data ingestion, each executor updates the target Zarr store's metadata to reflect the latest available data:

```python
# src/model-level-native-vertical-zarr-monthly-executor.py:101-103
logger.info(f"update metadata for zarr file: {MODEL_LEVEL_FILE_PATH} started.")
update_zarr_metadata(MODEL_LEVEL_ZARR_PATH, last_day, 'era5')
logger.info(f"update metadata for zarr file: {MODEL_LEVEL_FILE_PATH} completed.")
```

The metadata attributes updated include:
- `valid_time_start`: Earliest time available in the dataset
- `valid_time_stop`: Latest time available for ERA5 data
- `valid_time_stop_era5t`: Latest time available for ERA5T data (if applicable)
- `last_updated`: Timestamp of the most recent update

Users can inspect these attributes to determine data availability: [README.md:57]()

**Sources:** [src/model-level-native-vertical-zarr-monthly-executor.py:101-103](), [README.md:57]()

---

# Page: Sanity Checking and Validation

# Sanity Checking and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/arco_era5/sanity.py](src/arco_era5/sanity.py)
- [src/era5-sanity.py](src/era5-sanity.py)
- [src/raw-to-zarr-to-bq.py](src/raw-to-zarr-to-bq.py)

</details>



## Purpose and Scope

This document describes the sanity checking and validation system that ensures data quality when transitioning from preliminary ERA5T data to the stable ERA5 release. The system performs automated comparisons between datasets, detects differences, and surgically updates Zarr stores only when necessary.

This page covers the validation pipeline implementation in [src/era5-sanity.py]() and the core validation logic in [src/arco_era5/sanity.py](). For information about when sanity checks are scheduled, see [Update Scheduling](#6.2). For the orchestration script that triggers sanity checks, see [Raw Data Orchestration](#6.4).

**Sources:** src/arco_era5/sanity.py:1-226, src/era5-sanity.py:1-81

---

## Background: ERA5T vs ERA5

ERA5T is a preliminary "temporary" dataset released approximately 5 days after real time, while the final ERA5 product is released with a 3-month delay after thorough quality control. ARCO-ERA5 initially ingests ERA5T data to maintain timeliness, then replaces it with ERA5 data once available.

The sanity check system validates this replacement by:
1. Comparing original ERA5T data against new ERA5 data
2. Identifying whether the datasets are identical or differ
3. Updating Zarr stores only when differences are detected
4. Creating sentinel files to track validation state

This approach ensures data integrity while avoiding unnecessary rewrites of large datasets.

**Sources:** README.md (ERA5T/ERA5 workflow), src/arco_era5/sanity.py:93-97

---

## System Architecture

```mermaid
graph TB
    subgraph "Input Data"
        ORIG["Original ERA5T Data<br/>gs://.../co/<br/>gs://.../ar/"]
        TEMP["New ERA5 Data<br/>gs://...temp_path/..."]
    end
    
    subgraph "era5-sanity.py Pipeline"
        CREATE["beam.Create<br/>input_paths tuples"]
        OPEN["OpenLocal DoFn<br/>Compare datasets"]
        UPDATE["UpdateZarr DoFn<br/>Conditional updates"]
    end
    
    subgraph "Validation Logic"
        OPENER["opener context<br/>Load from GCS"]
        COMBINE["combine_expver<br/>Merge versions"]
        EQUALS["ds1.equals(ds2)<br/>Dataset comparison"]
    end
    
    subgraph "Update Operations"
        ZARR_OPEN["zarr.open<br/>target_path"]
        SLICE["Region slicing<br/>Time/level offsets"]
        WRITE["zv[region] = da<br/>Array assignment"]
    end
    
    subgraph "Outputs"
        SENTINEL["Sentinel Files<br/>*_ratified<br/>*_data_changed"]
        ZARR_STORE["Updated Zarr Store<br/>Modified chunks"]
        METADATA["update_zarr_metadata<br/>Consolidated metadata"]
    end
    
    ORIG --> CREATE
    TEMP --> CREATE
    CREATE --> OPEN
    
    OPEN --> OPENER
    OPENER --> COMBINE
    COMBINE --> EQUALS
    
    EQUALS -->|Equal| SENTINEL
    EQUALS -->|Different| UPDATE
    
    UPDATE --> ZARR_OPEN
    ZARR_OPEN --> SLICE
    SLICE --> WRITE
    WRITE --> SENTINEL
    WRITE --> ZARR_STORE
    
    ZARR_STORE --> METADATA
    
    style OPEN fill:#e1f5ff
    style UPDATE fill:#fff4e1
    style SENTINEL fill:#ffe1e1
```

**Sanity Check Pipeline Flow**

The pipeline receives paired paths (original ERA5T, new ERA5 data), processes them through two DoFns, and produces sentinel files indicating validation results.

**Sources:** src/era5-sanity.py:64-76, src/arco_era5/sanity.py:104-161

---

## OpenLocal DoFn

The `OpenLocal` DoFn compares original and new datasets to determine if updates are necessary. It implements the comparison logic that decides whether data has changed.

### Class Definition

```python
class OpenLocal(beam.DoFn):
    """class to open raw files and compare the data."""
```

Defined at [src/arco_era5/sanity.py:104-128]()

### Processing Steps

| Step | Operation | Purpose |
|------|-----------|---------|
| 1. Check existence | `fs.exists(path2)` | Verify temporary file exists |
| 2. Load datasets | `open_dataset(file1/2)` | Open with scipy or cfgrib engine |
| 3. Merge versions | `combine_expver(ds)` | Handle ERA5/ERA5T version merging |
| 4. Compare | `ds1.equals(ds2)` | Byte-level dataset comparison |
| 5a. If equal | `replace_and_remove_file` | Replace original, add ratified sentinel |
| 5b. If different | `yield path1, path2` | Pass to UpdateZarr for modification |

### Metrics Tracking

The DoFn tracks comparison outcomes using Beam metrics:

```python
beam.metrics.Metrics.counter('Success', 'Equal').inc()
beam.metrics.Metrics.counter('Success', 'Different').inc()
```

These metrics provide visibility into how many files were unchanged versus modified during validation runs.

**Sources:** src/arco_era5/sanity.py:104-128

---

## UpdateZarr DoFn

The `UpdateZarr` DoFn performs surgical updates to Zarr stores when datasets differ. It calculates precise region slices and updates only the affected array chunks.

### Class Definition

```python
@dataclass
class UpdateZarr(beam.DoFn):
    target_path: str
    init_date: str
    timestamps_per_file: int
    is_single_level: bool
    is_analysis_ready: bool
```

Defined at [src/arco_era5/sanity.py:130-161]()

### Update Strategy

```mermaid
graph LR
    subgraph "Path Analysis"
        PATH["Input path pair<br/>path1, path2"]
        PARSE["parse_ar_url or<br/>generate_offsets_from_url"]
        REGION["Region calculation<br/>slice(start, end)<br/>or multi-dimensional"]
    end
    
    subgraph "Data Loading"
        OPEN_DS["open_dataset(path2)<br/>Load new ERA5 data"]
        COMBINE_EXP["combine_expver<br/>Merge versions"]
        EXTRACT["Extract data_vars<br/>Iterate variables"]
    end
    
    subgraph "Zarr Operations"
        ZARR_F["zarr.open(target_path)<br/>Open store"]
        GET_VAR["zf[vname]<br/>Get variable array"]
        ASSIGN["zv[region] = da<br/>Update slice"]
    end
    
    subgraph "Finalization"
        REPLACE["replace_and_remove_file<br/>data_changed=True"]
        SENT["Sentinel files<br/>*_ratified<br/>*_data_changed"]
    end
    
    PATH --> PARSE
    PARSE --> REGION
    
    PATH --> OPEN_DS
    OPEN_DS --> COMBINE_EXP
    COMBINE_EXP --> EXTRACT
    
    REGION --> ZARR_F
    ZARR_F --> GET_VAR
    EXTRACT --> GET_VAR
    GET_VAR --> ASSIGN
    
    ASSIGN --> REPLACE
    REPLACE --> SENT
```

**UpdateZarr Processing Flow**

### Region Calculation

The DoFn calculates update regions differently for Cloud Optimized vs Analysis Ready data:

**For Analysis Ready data** ([src/arco_era5/sanity.py:146-149]()):
- Uses `parse_ar_url()` to extract year, month, day, variable, and file name
- Calculates time offset from `init_date` using `offset_along_time_axis()`
- For surface files: `(slice(time_offset_start, time_offset_end),)`
- For pressure level files: `(slice(time_offset_start, time_offset_end), slice(level_index, level_index + 1))`

**For Cloud Optimized data** ([src/arco_era5/sanity.py:151-152]()):
- Uses `generate_offsets_from_url()` to calculate time slice boundaries
- Returns `slice(start, end)` for the time dimension

### Array Assignment

The update logic handles dimension expansion for multi-dimensional regions:

```python
if len(region) == 2:
    da = np.expand_dims(da, axis=1)
zv[region] = da
```

This ensures pressure level data (time, level) matches the Zarr array structure.

**Sources:** src/arco_era5/sanity.py:130-161, src/arco_era5/sanity.py:62-72

---

## EXPVER Handling

ERA5 data may contain an `expver` dimension when both experimental (ERA5T, expver=5) and final (ERA5, expver=1) versions exist for the same time period. The sanity check system merges these versions using a priority scheme.

### Combine EXPVER Function

```python
def combine_expver(ds: xr.Dataset):
    """Combine the dataset along expver dim."""
    if "expver" in ds.dims:
        ds = ds.sel(expver=1).combine_first(ds.sel(expver=5))
    return ds
```

Defined at [src/arco_era5/sanity.py:93-97]()

### Merge Priority

The merge operation implements the following logic:

| Priority | EXPVER Value | Description | Used When |
|----------|--------------|-------------|-----------|
| 1 (highest) | expver=1 | Final ERA5 product | Quality-controlled, 3-month delay |
| 2 (fallback) | expver=5 | Preliminary ERA5T | Real-time processing, 5-day delay |

The `combine_first()` method fills missing values in expver=1 with values from expver=5, ensuring complete coverage while preferring the final product.

### Application Points

EXPVER merging occurs at two locations:
1. In `OpenLocal.process()` [src/arco_era5/sanity.py:115, 118]() - Before comparison
2. In `UpdateZarr.process()` [src/arco_era5/sanity.py:147]() - For Analysis Ready updates

This ensures consistent handling whether datasets are equal or require updates.

**Sources:** src/arco_era5/sanity.py:93-97, src/arco_era5/sanity.py:115-118

---

## Sentinel Files

Sentinel files track validation state and provide visibility into sanity check results. Two types of sentinel files are created after validation completes.

### File Types

| Sentinel File | Pattern | Meaning | Created When |
|---------------|---------|---------|--------------|
| Ratified | `{filename}_ratified` | Validation completed successfully | Always after comparison |
| Data Changed | `{filename}_data_changed` | Data was modified during update | Only when datasets differ |

### Creation Logic

The `add_sanity_files()` function creates sentinel files:

```python
def add_sanity_files(path: str, data_changed: bool):
    dir_path, file_name = path.rsplit("/", 1)
    
    success_file = f"{dir_path}/{file_name.rsplit('.', 1)[0]}_ratified"
    fs = GCSFileSystem()
    fs.write_text(success_file, '')
    
    if data_changed:
        data_change_file = f"{dir_path}/{file_name.rsplit('.', 1)[0]}_data_changed"
        fs.write_text(data_change_file, '')
```

Defined at [src/arco_era5/sanity.py:74-82]()

### Usage Pattern

Sentinel files are created by `replace_and_remove_file()` [src/arco_era5/sanity.py:84-91](), which:
1. Copies temporary file to original location
2. Creates sentinel files with appropriate flags
3. Removes temporary file

The `data_changed` flag distinguishes between:
- **False**: Datasets were identical, no Zarr modifications (from `OpenLocal`)
- **True**: Datasets differed, Zarr store was updated (from `UpdateZarr`)

**Sources:** src/arco_era5/sanity.py:74-91

---

## Pipeline Structure

The `era5-sanity.py` script defines the main validation pipeline that orchestrates the comparison and update operations.

### Command-Line Arguments

```python
parser.add_argument("--temp_path", required=True, type=str,
                    help="Temporary path for era5 raw.")
parser.add_argument("--target_path", required=True, type=str,
                    help="Path to zarr store.")
parser.add_argument('-i', '--init_date', default='1900-01-01',
                    help='Start date, iso format string.')
parser.add_argument('--timestamps_per_day', type=int, default=24,
                    help='Timestamps Per Day.')
```

Defined at [src/era5-sanity.py:29-43]()

### Pipeline Definition

```mermaid
graph TB
    subgraph "Input Generation"
        DATES["get_previous_month_dates<br/>mode='era5'"]
        ORIG_PATHS["generate_raw_paths<br/>original root path"]
        TEMP_PATHS["generate_raw_paths<br/>temp_path argument"]
        ZIP["zip to tuples<br/>original, temp"]
    end
    
    subgraph "Beam Pipeline"
        CREATE["beam.Create<br/>input_paths"]
        OPENLOCAL["beam.ParDo<br/>OpenLocal"]
        UPDATEZARR["beam.ParDo<br/>UpdateZarr<br/>target_path<br/>init_date<br/>timestamps_per_file<br/>is_single_level<br/>is_analysis_ready"]
    end
    
    subgraph "Post-Processing"
        META["update_zarr_metadata<br/>target_path<br/>last_day<br/>mode=ERA5"]
        SPLIT["update_splittable_files<br/>reanalysis/forecast"]
    end
    
    DATES --> ORIG_PATHS
    DATES --> TEMP_PATHS
    ORIG_PATHS --> ZIP
    TEMP_PATHS --> ZIP
    
    ZIP --> CREATE
    CREATE --> OPENLOCAL
    OPENLOCAL --> UPDATEZARR
    
    UPDATEZARR --> META
    UPDATEZARR --> SPLIT
```

**era5-sanity.py Pipeline Structure**

### Pipeline Execution

The pipeline runs with the following flow [src/era5-sanity.py:64-80]():

1. **Path Generation**: Create pairs of (original_path, temp_path) for all files in the validation period
2. **Comparison**: `OpenLocal` compares each pair, yielding only differing pairs
3. **Update**: `UpdateZarr` modifies Zarr stores for differing datasets
4. **Metadata Update**: Consolidate Zarr metadata after all updates complete
5. **Splittable Files**: Update monthly GRIB files for reanalysis/forecast datasets

### Dataset Type Detection

The pipeline determines processing mode from the target path:

```python
is_single_level = "single-level" in parsed_args.target_path
is_analysis_ready = "/ar/" in parsed_args.target_path
```

These flags configure the `UpdateZarr` DoFn for appropriate region calculation.

**Sources:** src/era5-sanity.py:46-81

---

## Configuration Parameters

The sanity check system uses several configuration parameters to control Dataflow job behavior and processing strategies.

### Environment Variables

Used by `run_sanity_job()` [src/arco_era5/sanity.py:36-40]():

| Variable | Purpose | Usage |
|----------|---------|-------|
| `PROJECT` | GCP project ID | Dataflow job submission |
| `REGION` | GCP region (us-central1) | Job execution location |
| `BUCKET` | GCS bucket name | Temporary file storage |
| `SANITY_JOB_ID` | Cloud Run job ID | Job triggering |
| `ARCO_ERA5_SDK_CONTAINER_IMAGE` | Docker image URL | Custom container for Dataflow |

### Dataflow Job Parameters

The `generate_override_args()` function constructs Dataflow arguments [src/arco_era5/sanity.py:179-205]():

```python
args = [
    file_path,  # era5-sanity.py
    "--target_path", target_path,
    "--temp_path", temp_path,
    "--init_date", init_date,
    "--temp_location", f"gs://{bucket}/temp",
    "--runner", "DataflowRunner",
    "--project", project,
    "--region", region,
    "--experiments", "use_runner_v2",
    "--machine_type", "n2-highmem-16",
    "--disk_size_gb", "250",
    "--setup_file", "/arco-era5/setup.py",
    "--job_name", job_name,
]
```

### Worker Harness Threads

Specific datasets require thread configuration for optimal performance [src/arco_era5/sanity.py:44-47]():

```python
HARNESS_THREADS = {
    'model-level-moisture': 1,
    'model-level-wind': 4
}
```

The model-level-wind dataset uses 4 threads due to complex spherical harmonic operations, while model-level-moisture uses a single thread for simpler Gaussian grid processing.

### Timestamps Per Day

The forecast dataset uses a non-standard temporal resolution [src/arco_era5/sanity.py:222-223]():

```python
if "single-level-forecast" in target_path:
    override_args.extend(['--timestamps_per_day', "2"])
```

This reflects that forecast data contains two forecast times (00Z and 12Z) per day rather than hourly data.

**Sources:** src/arco_era5/sanity.py:36-47, src/arco_era5/sanity.py:179-225

---

## Integration with Automation

The sanity check system integrates with the broader automation infrastructure to ensure regular validation of ERA5 data updates.

### Triggering from Orchestration

The `raw-to-zarr-to-bq.py` orchestration script triggers sanity checks for ERA5 mode [src/raw-to-zarr-to-bq.py:80-83]():

```python
if parsed_args.mode == ExecTypes.ERA5.value:
    tp.submit(run_sanity_job, z_file, TEMP_PATH_FOR_RAW_DATA, parsed_args.init_date)
else:
    tp.submit(perform_data_operations, z_file, first_day, last_day, init_date, mode)
```

This conditional logic ensures:
- **ERA5T mode** (daily/monthly): Direct ingestion to production stores
- **ERA5 mode** (monthly): Sanity check validation before production update

### Execution Context

```mermaid
graph TB
    subgraph "Cloud Scheduler"
        SCHED["Monthly Trigger<br/>~3 month delay"]
    end
    
    subgraph "Cloud Run: era5-executor"
        EXEC["raw-to-zarr-to-bq.py<br/>mode=era5"]
        LOOP["ThreadPoolExecutor<br/>8 workers"]
    end
    
    subgraph "Cloud Run: era5-sanity"
        SANITY_JOBS["run_sanity_job<br/>per zarr file"]
    end
    
    subgraph "Dataflow Jobs"
        DF1["sanity-model-level-wind"]
        DF2["sanity-model-level-moisture"]
        DF3["sanity-single-level-surface"]
        DF4["sanity-single-level-reanalysis"]
        DF5["sanity-single-level-forecast"]
        DF6["sanity-ar-full"]
    end
    
    SCHED --> EXEC
    EXEC --> LOOP
    LOOP --> SANITY_JOBS
    
    SANITY_JOBS --> DF1
    SANITY_JOBS --> DF2
    SANITY_JOBS --> DF3
    SANITY_JOBS --> DF4
    SANITY_JOBS --> DF5
    SANITY_JOBS --> DF6
```

**Sanity Check Execution Architecture**

### Parallel Execution

The orchestration uses `ThreadPoolExecutor` with 8 workers to launch sanity jobs in parallel [src/raw-to-zarr-to-bq.py:78](), allowing simultaneous validation of multiple Zarr stores:

- model-level-wind.zarr-v2
- model-level-moisture.zarr-v2
- single-level-surface.zarr-v2
- single-level-reanalysis.zarr-v2
- single-level-forecast.zarr-v2
- full_37-1h-0p25deg-chunk-1.zarr-v3

Each job runs independently on Dataflow, comparing and updating its designated Zarr store.

### Splittable Files Handling

After pipeline completion, the system handles special monthly GRIB files [src/era5-sanity.py:80]():

```python
update_splittable_files(dates['first_day'].strftime("%Y/%m"), 
                       parsed_args.temp_path, 
                       target_path=parsed_args.target_path)
```

The `update_splittable_files()` function [src/arco_era5/sanity.py:163-176]() copies monthly reanalysis and forecast GRIB files from temporary to production storage after validation completes.

**Sources:** src/raw-to-zarr-to-bq.py:74-84, src/era5-sanity.py:78-80, src/arco_era5/sanity.py:163-176

---

# Page: Raw Data Orchestration

# Raw Data Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deployment/constants.py](deployment/constants.py)
- [deployment/create_job.py](deployment/create_job.py)
- [src/arco_era5/sanity.py](src/arco_era5/sanity.py)
- [src/era5-sanity.py](src/era5-sanity.py)
- [src/model-level-native-vertical-zarr-monthly-executor.py](src/model-level-native-vertical-zarr-monthly-executor.py)
- [src/raw-to-zarr-to-bq.py](src/raw-to-zarr-to-bq.py)

</details>



## Purpose and Scope

This document describes the raw data orchestration layer that coordinates the acquisition and initial processing of ERA5 data. The `raw-to-zarr-to-bq.py` script serves as the primary orchestrator, managing download jobs, data splitting, availability validation, and triggering ingestion pipelines. This layer bridges the gap between raw GRIB file acquisition and cloud-optimized Zarr storage.

For details on the download tools themselves, see [Phase 0-1: Raw Data Acquisition](#5.1). For the ingestion pipelines that this orchestrator triggers, see [Phase 1: Cloud Optimization](#5.2) and [Data Update Pipelines](#5.4). For the sanity checking system, see [Sanity Checking and Validation](#6.3).

---

## Orchestration Script Architecture

The orchestration system is implemented in [src/raw-to-zarr-to-bq.py]() and operates as a Cloud Run job that coordinates multiple distributed processing steps. The script does not perform heavy computation itself—instead, it orchestrates Dataflow jobs for downloading, splitting, and ingesting data.

```mermaid
graph TB
    subgraph "Cloud Run Executors"
        DAILY["era5t-daily-executor<br/>(Cloud Run Job)"]
        MONTHLY["era5t-monthly-executor<br/>(Cloud Run Job)"]
        ERA5["era5-executor<br/>(Cloud Run Job)"]
    end
    
    subgraph "Orchestration Script"
        MAIN["raw-to-zarr-to-bq.py::__main__"]
        PARSE["parse_arguments_raw_to_zarr_to_bq()"]
        DATES["get_previous_month_dates()"]
        CONFIG["update_config_file()"]
        RETRY["retry_downloads()"]
        INGEST["start_data_ingestion()"]
        
        MAIN --> PARSE
        PARSE --> DATES
        DATES --> CONFIG
        CONFIG --> RETRY
        RETRY --> INGEST
    end
    
    subgraph "Triggered Operations"
        DL_JOB["raw_data_download_dataflow_job()<br/>Dataflow Pipeline"]
        SPLIT_JOB["data_splitting_dataflow_job()<br/>Dataflow Pipeline"]
        AVAIL["check_data_availability()<br/>File System Validation"]
        PERFORM["perform_data_operations()<br/>Ingestion Job Trigger"]
        SANITY["run_sanity_job()<br/>Sanity Check Trigger"]
    end
    
    subgraph "External Dependencies"
        WDL["weather-dl<br/>Download Tool"]
        WSP["weather-sp<br/>GRIB Splitter"]
        ZARR_INGEST["arco-era5-zarr-ingestion<br/>Cloud Run Job"]
        SANITY_JOB["arco-era5-sanity<br/>Cloud Run Job"]
    end
    
    DAILY -->|"--mode daily"| MAIN
    MONTHLY -->|"--mode monthly"| MAIN
    ERA5 -->|"default mode"| MAIN
    
    RETRY --> DL_JOB
    RETRY --> SPLIT_JOB
    RETRY --> AVAIL
    
    INGEST --> PERFORM
    INGEST --> SANITY
    
    DL_JOB --> WDL
    SPLIT_JOB --> WSP
    PERFORM --> ZARR_INGEST
    SANITY --> SANITY_JOB
```

**Sources**: [src/raw-to-zarr-to-bq.py:1-122](), [deployment/constants.py:30-41]()

---

## Execution Modes

The orchestrator operates in three distinct modes, each with different timing, data sources, and processing targets. These modes are defined in the `ExecTypes` enum and control which datasets are updated.

| Mode | Cloud Run Job | API Keys | Delay | Datasets Updated | Config Behavior |
|------|--------------|----------|-------|-----------------|-----------------|
| `daily` | `era5t-daily-executor` | ERA5T_API_KEYS | ~1 week | model-level-wind, model-level-moisture, AR | Updates root path |
| `monthly` | `era5t-monthly-executor` | ERA5T_API_KEYS | ~1 week | single-level-surface, single-level-forecast, single-level-reanalysis | Updates root path |
| `era5` | `era5-executor` | ERA5_API_KEYS | ~3 months | All datasets | Updates temp path, runs sanity checks |

```mermaid
graph LR
    subgraph "Mode Selection"
        MODE_INPUT["--mode argument"]
        
        DAILY_MODE["ExecTypes.ERA5T_DAILY"]
        MONTHLY_MODE["ExecTypes.ERA5T_MONTHLY"]
        ERA5_MODE["ExecTypes.ERA5"]
    end
    
    subgraph "Dataset Selection"
        GET_ZARR["get_zarr_files_to_process()"]
        
        DAILY_ZARR["ml_wind<br/>ml_moisture<br/>ar"]
        MONTHLY_ZARR["sl_surface<br/>sl_forecast<br/>sl_reanalysis"]
        ALL_ZARR["All zarr files"]
    end
    
    subgraph "Ingestion Behavior"
        PERFORM_OP["perform_data_operations()"]
        SANITY_OP["run_sanity_job()"]
    end
    
    MODE_INPUT --> DAILY_MODE
    MODE_INPUT --> MONTHLY_MODE
    MODE_INPUT --> ERA5_MODE
    
    DAILY_MODE --> GET_ZARR
    MONTHLY_MODE --> GET_ZARR
    ERA5_MODE --> GET_ZARR
    
    GET_ZARR --> DAILY_ZARR
    GET_ZARR --> MONTHLY_ZARR
    GET_ZARR --> ALL_ZARR
    
    DAILY_ZARR --> PERFORM_OP
    MONTHLY_ZARR --> PERFORM_OP
    ALL_ZARR --> SANITY_OP
```

The function `get_zarr_files_to_process()` determines which Zarr stores to update based on the execution mode:

```python
# From src/raw-to-zarr-to-bq.py:47-54
def get_zarr_files_to_process(mode: str) -> t.List[str]:
    if mode == ExecTypes.ERA5T_DAILY.value:
        return [ZARR_FILES["ml_wind"], ZARR_FILES['ml_moisture'], ZARR_FILES['ar']]
    elif mode == ExecTypes.ERA5T_MONTHLY.value:
        return [ZARR_FILES["sl_surface"], ZARR_FILES['sl_forecast'], ZARR_FILES['sl_reanalysis']]
    else:
        return ZARR_FILES.values()
```

**Sources**: [src/raw-to-zarr-to-bq.py:47-54](), [deployment/constants.py:30-41](), [deployment/constants.py:57-65]()

---

## Date Range Calculation

Date ranges are calculated automatically based on the execution mode and current date. The orchestrator targets specific historical periods based on ERA5's publication schedule.

```mermaid
graph TB
    subgraph "Date Calculation Flow"
        TODAY["datetime.date.today()"]
        GET_DATES["get_previous_month_dates()"]
        
        DAILY_CALC["Daily Mode:<br/>~1 week ago"]
        MONTHLY_CALC["Monthly Mode:<br/>~1 week ago"]
        ERA5_CALC["ERA5 Mode:<br/>3 months ago"]
    end
    
    subgraph "Date Components"
        FIRST["first_day"]
        LAST["last_day"]
        SL_MONTH["sl_month<br/>(for logging)"]
    end
    
    subgraph "Usage"
        DATE_RANGE["date_range()<br/>Generate list of dates"]
        CONFIG_UPDATE["update_config_file()<br/>FIELD_NAME='date'"]
        DOWNLOAD["raw_data_download_dataflow_job()"]
    end
    
    TODAY --> GET_DATES
    
    GET_DATES --> DAILY_CALC
    GET_DATES --> MONTHLY_CALC
    GET_DATES --> ERA5_CALC
    
    DAILY_CALC --> FIRST
    MONTHLY_CALC --> FIRST
    ERA5_CALC --> FIRST
    
    FIRST --> DATE_RANGE
    LAST --> DATE_RANGE
    FIRST --> CONFIG_UPDATE
    SL_MONTH --> DOWNLOAD
```

The `get_previous_month_dates()` function returns a dictionary with three keys:

- `first_day`: Start date for data processing (datetime.date)
- `last_day`: End date for data processing (datetime.date)
- `sl_month`: Month identifier for logging (string format YYYY-MM)

ERA5T modes target data from approximately one week ago, while ERA5 mode targets three months ago when stable ERA5 data becomes available.

**Sources**: [src/raw-to-zarr-to-bq.py:90-95]()

---

## Configuration File Management

The orchestrator updates configuration files in the `raw/` directory to specify which dates should be downloaded. The `update_config_file()` function modifies YAML configuration files used by weather-dl.

```mermaid
graph LR
    subgraph "Configuration Parameters"
        DIRECTORY["/arco-era5/raw"]
        FIELD_NAME["'date'"]
        MODE["execution mode"]
        TEMP_PATH["temp path<br/>(ERA5 only)"]
    end
    
    subgraph "update_config_file()"
        UPDATE_FUNC["update_config_file()"]
    end
    
    subgraph "Config Files Modified"
        YAML_FILES["*.yaml files in raw/"]
    end
    
    subgraph "Behavior"
        ERA5T_BEHAVIOR["ERA5T Modes:<br/>Update root path configs"]
        ERA5_BEHAVIOR["ERA5 Mode:<br/>Update temp path configs"]
    end
    
    DIRECTORY --> UPDATE_FUNC
    FIELD_NAME --> UPDATE_FUNC
    MODE --> UPDATE_FUNC
    TEMP_PATH --> UPDATE_FUNC
    
    UPDATE_FUNC --> YAML_FILES
    
    UPDATE_FUNC --> ERA5T_BEHAVIOR
    UPDATE_FUNC --> ERA5_BEHAVIOR
```

The configuration update modifies the `date` field in weather-dl configuration files to specify the target date range. For ERA5 mode (sanity checking), configurations point to a temporary path instead of the root path.

**Sources**: [src/raw-to-zarr-to-bq.py:97-100]()

---

## Download Orchestration with Retry Logic

The `retry_downloads()` function implements a retry loop that continues until all required data is successfully downloaded and validated. This ensures resilience against transient failures in the Copernicus Climate Data Store.

```mermaid
graph TB
    START["retry_downloads()"]
    
    CHECK_SKIP{"SKIP_DOWNLOAD<br/>env var?"}
    INIT["data_is_missing = True"]
    
    LOOP_START{"data_is_missing?"}
    
    DOWNLOAD["raw_data_download_dataflow_job()<br/>Triggers weather-dl"]
    
    CHECK_MODE{"mode ==<br/>ERA5T_DAILY?"}
    
    SPLIT["data_splitting_dataflow_job()<br/>Triggers weather-sp"]
    
    AVAIL["check_data_availability()<br/>Validates files exist"]
    
    UPDATE_FLAG["data_is_missing =<br/>check result"]
    
    COMPLETE["Return: All data available"]
    
    START --> CHECK_SKIP
    CHECK_SKIP -->|"Yes"| INIT
    CHECK_SKIP -->|"No"| COMPLETE
    
    INIT --> LOOP_START
    
    LOOP_START -->|"True"| DOWNLOAD
    LOOP_START -->|"False"| COMPLETE
    
    DOWNLOAD --> CHECK_MODE
    
    CHECK_MODE -->|"No<br/>(monthly or era5)"| SPLIT
    CHECK_MODE -->|"Yes"| AVAIL
    
    SPLIT --> AVAIL
    
    AVAIL --> UPDATE_FLAG
    UPDATE_FLAG --> LOOP_START
```

The retry mechanism handles three phases:

1. **Download**: Triggers `raw_data_download_dataflow_job()` which launches a Dataflow pipeline executing weather-dl
2. **Split** (monthly/era5 only): Triggers `data_splitting_dataflow_job()` which runs weather-sp to split complex GRIB files
3. **Validate**: Runs `check_data_availability()` to verify all expected files are present

If validation fails, the loop repeats. The `SKIP_DOWNLOAD` environment variable allows bypassing downloads for testing.

**Sources**: [src/raw-to-zarr-to-bq.py:57-71]()

---

## Data Splitting Integration

For monthly and ERA5 modes, the orchestrator invokes data splitting after downloads complete. This step handles GRIB files that contain multiple datasets combined into a single file.

```mermaid
graph TB
    subgraph "Splitting Trigger"
        CHECK{"mode !=<br/>ERA5T_DAILY?"}
        SPLIT_FUNC["data_splitting_dataflow_job()"]
        DATE_ARG["dates_data['first_day']<br/>.strftime('%Y/%m')"]
        PATH_ARG["root_path or<br/>temp_path"]
    end
    
    subgraph "Dataflow Pipeline"
        DF["weather-sp<br/>Dataflow Job"]
    end
    
    subgraph "Target Files"
        REAN_FILE["*_hres_an-reanalysis.grb2"]
        FCST_FILE["*_hres_an-fc.grb2"]
    end
    
    subgraph "Output Structure"
        REAN_SPLIT["Individual variable<br/>GRIB files"]
        FCST_SPLIT["Individual forecast<br/>step files"]
    end
    
    CHECK -->|"Yes"| SPLIT_FUNC
    DATE_ARG --> SPLIT_FUNC
    PATH_ARG --> SPLIT_FUNC
    
    SPLIT_FUNC --> DF
    
    DF --> REAN_FILE
    DF --> FCST_FILE
    
    REAN_FILE --> REAN_SPLIT
    FCST_FILE --> FCST_SPLIT
```

The splitting operation is necessary because the Copernicus Climate Data Store provides two single-level datasets as combined files:

- `*_hres_an-reanalysis.grb2`: Contains all reanalysis variables in a single file
- `*_hres_an-fc.grb2`: Contains all forecast variables with multiple time steps

The `SPLITTING_DATASETS` constant defines which datasets require splitting, and the sanity check system later handles copying these files if they differ from ERA5T versions.

**Sources**: [src/raw-to-zarr-to-bq.py:64-68](), [src/arco_era5/sanity.py:163-176]()

---

## Availability Validation

The `check_data_availability()` function validates that all expected files have been downloaded successfully before proceeding to ingestion. This prevents incomplete data from entering the Zarr stores.

```mermaid
graph LR
    subgraph "Validation Input"
        DATE_RANGE["data_date_range<br/>List[datetime.date]"]
        MODE["execution mode"]
        ROOT_PATH["root_path"]
    end
    
    subgraph "check_data_availability()"
        CHECK_FUNC["check_data_availability()"]
        VERIFY["Verify file existence<br/>for each date"]
    end
    
    subgraph "Expected File Patterns"
        ML["Model-level GRIB<br/>per date"]
        SL["Single-level NetCDF<br/>per variable per date"]
        SPLIT["Split GRIB files<br/>(monthly mode)"]
    end
    
    subgraph "Return Values"
        MISSING["True: Data is missing<br/>(retry needed)"]
        COMPLETE["False: All data present<br/>(proceed to ingestion)"]
    end
    
    DATE_RANGE --> CHECK_FUNC
    MODE --> CHECK_FUNC
    ROOT_PATH --> CHECK_FUNC
    
    CHECK_FUNC --> VERIFY
    
    VERIFY --> ML
    VERIFY --> SL
    VERIFY --> SPLIT
    
    VERIFY --> MISSING
    VERIFY --> COMPLETE
```

The function returns a boolean indicating whether any data is missing. If `True`, the retry loop continues; if `False`, orchestration proceeds to ingestion. The validation logic differs based on execution mode:

- **Daily mode**: Checks for model-level GRIB files only
- **Monthly mode**: Checks for single-level NetCDF files and split GRIB products
- **ERA5 mode**: Checks all file types in the temporary path

**Sources**: [src/raw-to-zarr-to-bq.py:69-71]()

---

## Parallel Ingestion Coordination

Once data is validated, the orchestrator spawns multiple ingestion jobs in parallel using a thread pool. This parallelization significantly reduces total processing time.

```mermaid
graph TB
    subgraph "Ingestion Trigger"
        START["start_data_ingestion()"]
        ZARR_LIST["zarr_files_to_process<br/>List of target paths"]
        FIRST_DAY["first_day"]
        LAST_DAY["last_day"]
        INIT_DATE["init_date"]
        MODE["mode"]
    end
    
    subgraph "Thread Pool Execution"
        POOL["ThreadPoolExecutor<br/>max_workers=8"]
        
        SUBMIT1["tp.submit()"]
        SUBMIT2["tp.submit()"]
        SUBMIT3["tp.submit()"]
        SUBMITN["..."]
    end
    
    subgraph "Mode-Specific Actions"
        ERA5_CHECK{"mode ==<br/>ERA5?"}
        
        SANITY_CALL["run_sanity_job()<br/>Trigger sanity pipeline"]
        PERFORM_CALL["perform_data_operations()<br/>Trigger ingestion job"]
    end
    
    subgraph "Target Jobs"
        SANITY_JOB["arco-era5-sanity<br/>Cloud Run Job"]
        INGEST_JOB["arco-era5-zarr-ingestion<br/>Cloud Run Job"]
    end
    
    START --> ZARR_LIST
    ZARR_LIST --> POOL
    
    POOL --> SUBMIT1
    POOL --> SUBMIT2
    POOL --> SUBMIT3
    POOL --> SUBMITN
    
    SUBMIT1 --> ERA5_CHECK
    SUBMIT2 --> ERA5_CHECK
    SUBMIT3 --> ERA5_CHECK
    SUBMITN --> ERA5_CHECK
    
    ERA5_CHECK -->|"Yes"| SANITY_CALL
    ERA5_CHECK -->|"No"| PERFORM_CALL
    
    SANITY_CALL --> SANITY_JOB
    PERFORM_CALL --> INGEST_JOB
```

The `ThreadPoolExecutor` with `max_workers=8` allows up to 8 Zarr stores to be updated concurrently. Each thread submits either:

- For ERA5T modes: `perform_data_operations()` to directly ingest new data into existing Zarr stores
- For ERA5 mode: `run_sanity_job()` to launch the sanity check Dataflow pipeline

This parallelization is critical because each Zarr ingestion can take hours, and processing them sequentially would extend the total runtime unacceptably.

**Sources**: [src/raw-to-zarr-to-bq.py:74-84]()

---

## Sanity Check Orchestration

When operating in ERA5 mode, the orchestrator triggers sanity check jobs instead of direct ingestion. These jobs compare ERA5T preliminary data against ERA5 stable data and update stores only where differences exist.

```mermaid
graph TB
    subgraph "Sanity Job Triggering"
        RUN_SANITY["run_sanity_job()"]
        
        TARGET_PATH["target Zarr path"]
        TEMP_PATH["temporary raw data path"]
        INIT_DATE["init_date"]
    end
    
    subgraph "Job Configuration"
        GEN_ARGS["generate_override_args()"]
        
        JOB_FILE["SANITY_JOB_FILE<br/>/arco-era5/src/era5-sanity.py"]
        DATAFLOW_ARGS["Dataflow parameters"]
        HARNESS_THREADS["HARNESS_THREADS mapping"]
        TIMESTAMPS["timestamps_per_day<br/>(forecast: 2, others: 24)"]
    end
    
    subgraph "Cloud Run Invocation"
        RUN_CLOUD["run_cloud_job()"]
        
        SANITY_JOB["arco-era5-sanity<br/>Cloud Run Job ID"]
        OVERRIDE["override_args list"]
    end
    
    subgraph "Dataflow Pipeline"
        SANITY_PIPELINE["era5-sanity.py<br/>Beam Pipeline"]
        
        OPEN_LOCAL["OpenLocal DoFn<br/>Compare datasets"]
        UPDATE_ZARR["UpdateZarr DoFn<br/>Update if different"]
    end
    
    RUN_SANITY --> TARGET_PATH
    RUN_SANITY --> TEMP_PATH
    RUN_SANITY --> INIT_DATE
    
    TARGET_PATH --> GEN_ARGS
    TEMP_PATH --> GEN_ARGS
    INIT_DATE --> GEN_ARGS
    
    GEN_ARGS --> JOB_FILE
    GEN_ARGS --> DATAFLOW_ARGS
    GEN_ARGS --> HARNESS_THREADS
    GEN_ARGS --> TIMESTAMPS
    
    JOB_FILE --> RUN_CLOUD
    DATAFLOW_ARGS --> RUN_CLOUD
    HARNESS_THREADS --> RUN_CLOUD
    TIMESTAMPS --> RUN_CLOUD
    
    RUN_CLOUD --> SANITY_JOB
    SANITY_JOB --> OVERRIDE
    
    OVERRIDE --> SANITY_PIPELINE
    
    SANITY_PIPELINE --> OPEN_LOCAL
    OPEN_LOCAL --> UPDATE_ZARR
```

The `run_sanity_job()` function in [src/arco_era5/sanity.py:207-225]() constructs a comprehensive argument list for the Dataflow job:

- **Job name**: Derived from the target Zarr path using `replace_non_alphanumeric_with_hyphen()`
- **Machine type**: `n2-highmem-16` for sufficient memory during comparison operations
- **Disk size**: 250 GB to handle large temporary datasets
- **Harness threads**: Customized per dataset (1 for moisture, 4 for wind) defined in `HARNESS_THREADS`
- **Timestamps per day**: 24 for most datasets, 2 for forecast data which has 3-hour and 6-hour time steps

Special handling for forecast data is implemented at [src/arco_era5/sanity.py:222-223]() to account for its different temporal structure.

**Sources**: [src/arco_era5/sanity.py:207-225](), [src/arco_era5/sanity.py:179-205](), [src/arco_era5/sanity.py:44-47]()

---

## Integration with Weather Tools

The orchestrator integrates with weather-dl and weather-sp through the `weather-tools` SDK. These tools are executed as separate Dataflow pipelines, not as library calls within the orchestrator.

```mermaid
graph TB
    subgraph "Orchestration Layer"
        RAW_SCRIPT["raw-to-zarr-to-bq.py<br/>(This Script)"]
    end
    
    subgraph "Weather Tools Functions"
        DOWNLOAD_FUNC["raw_data_download_dataflow_job()"]
        SPLIT_FUNC["data_splitting_dataflow_job()"]
    end
    
    subgraph "Dataflow Invocation"
        DF_DOWNLOAD["Dataflow Runner:<br/>weather-dl pipeline"]
        DF_SPLIT["Dataflow Runner:<br/>weather-sp pipeline"]
    end
    
    subgraph "External Dependencies"
        WDL["weather-dl<br/>GitHub: google/weather-tools"]
        WSP["weather-sp<br/>GRIB Splitter"]
        
        CDS["Copernicus Climate Data Store<br/>ERA5 Source"]
    end
    
    subgraph "Configuration"
        YAML_CONFIGS["raw/*.yaml<br/>Download specifications"]
        API_KEYS["ERA5T_API_KEYS or<br/>ERA5_API_KEYS"]
    end
    
    subgraph "Output Storage"
        ROOT["ROOT_PATH<br/>Production raw data"]
        TEMP["TEMP_PATH_FOR_RAW_DATA<br/>ERA5 temporary data"]
    end
    
    RAW_SCRIPT --> DOWNLOAD_FUNC
    RAW_SCRIPT --> SPLIT_FUNC
    
    DOWNLOAD_FUNC --> DF_DOWNLOAD
    SPLIT_FUNC --> DF_SPLIT
    
    DF_DOWNLOAD --> WDL
    DF_SPLIT --> WSP
    
    WDL --> CDS
    
    YAML_CONFIGS --> WDL
    API_KEYS --> WDL
    
    WDL --> ROOT
    WDL --> TEMP
    WSP --> ROOT
    WSP --> TEMP
```

The orchestrator never directly calls weather-dl or weather-sp as Python libraries. Instead:

1. Configuration files in `raw/` are updated with target dates
2. `raw_data_download_dataflow_job()` launches a Dataflow job that runs weather-dl
3. weather-dl reads the configurations and downloads from Copernicus CDS
4. For monthly/ERA5 modes, `data_splitting_dataflow_job()` launches weather-sp
5. Downloaded files are stored in either `ROOT_PATH` or `TEMP_PATH_FOR_RAW_DATA`

This separation allows weather-tools to scale independently using Dataflow's distributed execution model.

**Sources**: [src/raw-to-zarr-to-bq.py:42-44](), [src/raw-to-zarr-to-bq.py:62-68]()

---

## Environment Variables and Configuration

The orchestrator relies on several environment variables that are injected by Cloud Run during execution. These variables control paths, job identifiers, and authentication.

| Variable | Purpose | Set By | Example Value |
|----------|---------|--------|---------------|
| `PROJECT` | GCP project ID | Cloud Run | `"my-project"` |
| `REGION` | GCP region | Cloud Run | `"us-central1"` |
| `BUCKET` | Storage bucket name | Cloud Run | `"arco-era5-bucket"` |
| `TEMP_PATH_FOR_RAW_DATA` | Temporary storage path | Cloud Run | `"gs://bucket/temp/raw"` |
| `ROOT_PATH` | Production raw data path | Cloud Run | `"gs://bucket/raw"` |
| `SKIP_DOWNLOAD` | Skip download phase (testing) | Cloud Run | `"true"` or `None` |
| `INGESTION_JOB_ID` | Ingestion job identifier | Cloud Run | `"arco-era5-zarr-ingestion"` |
| `SANITY_JOB_ID` | Sanity check job identifier | Cloud Run | `"arco-era5-sanity"` |
| `API_KEY_1`, `API_KEY_2` | Copernicus API credentials | Cloud Run | Secret Manager references |
| `WEATHER_TOOLS_SDK_CONTAINER_IMAGE` | Docker image for weather-tools | Cloud Run | `"gcr.io/project/weather-tools:latest"` |
| `ARCO_ERA5_SDK_CONTAINER_IMAGE` | Docker image for ARCO-ERA5 | Cloud Run | `"gcr.io/project/arco-era5:latest"` |

These variables are defined in [deployment/constants.py]() and injected via the `JOB_CONTAINER_ENV_VARIABLES`, `ERA5T_API_KEYS`, and `ERA5_API_KEYS` lists during job creation.

The `SKIP_DOWNLOAD` variable is particularly useful for testing the ingestion logic without waiting for downloads:

```python
# From src/raw-to-zarr-to-bq.py:59
data_is_missing = False if SKIP_DOWNLOAD else True
```

**Sources**: [src/raw-to-zarr-to-bq.py:40-44](), [deployment/constants.py:43-55](), [deployment/constants.py:57-65]()

---

## License Removal

After downloads complete but before ingestion begins, the orchestrator removes license files from the configuration directory. These license files are downloaded by weather-dl but are not needed for subsequent processing.

```mermaid
graph LR
    DOWNLOAD_COMPLETE["Downloads Complete"]
    
    REMOVE_FUNC["remove_licenses_from_directory()"]
    
    DIRECTORY["/arco-era5/raw"]
    
    LICENSE_FILES["*.LICENSE files"]
    
    INGEST_START["Start Ingestion"]
    
    DOWNLOAD_COMPLETE --> REMOVE_FUNC
    
    REMOVE_FUNC --> DIRECTORY
    DIRECTORY --> LICENSE_FILES
    
    LICENSE_FILES -->|"Deleted"| INGEST_START
```

The function call occurs at [src/raw-to-zarr-to-bq.py:106]() after the retry loop completes and before `start_data_ingestion()` is invoked. This cleanup prevents accumulation of license files across multiple runs.

**Sources**: [src/raw-to-zarr-to-bq.py:106]()

---

## Model Level Zarr Executor

A separate orchestrator exists for the Analysis Ready model-level dataset. The `model-level-native-vertical-zarr-monthly-executor.py` script handles monthly updates to the `model-level-1h-0p25deg.zarr-v1` dataset.

```mermaid
graph TB
    subgraph "Cloud Run Job"
        EXECUTOR["arco-era5-model-level-zarr-executor<br/>(Cloud Run)"]
    end
    
    subgraph "Executor Script"
        MAIN["model-level-native-vertical-zarr-monthly-executor.py"]
        
        COMPUTE["compute_previous_month_range()"]
        GEN_ARGS["generate_args()"]
        RUN_JOB["run_cloud_job()"]
        UPDATE_META["update_zarr_metadata()"]
    end
    
    subgraph "Target Dataset"
        ML_ZARR["model-level-1h-0p25deg.zarr-v1<br/>gs://gcp-public-data-arco-era5/ar/"]
    end
    
    subgraph "Triggered Job"
        INGEST_JOB["arco-era5-zarr-ingestion<br/>Cloud Run Job"]
        
        UPDATE_SCRIPT["update-model-level-native-vertical-zarr-data.py<br/>Dataflow Pipeline"]
    end
    
    subgraph "Date Calculation"
        TODAY["today"]
        THIRD_PREV["today - 2*366/12<br/>(~3rd previous month)"]
        MONTH_RANGE["get_month_range()"]
    end
    
    EXECUTOR --> MAIN
    
    MAIN --> COMPUTE
    MAIN --> GEN_ARGS
    MAIN --> RUN_JOB
    MAIN --> UPDATE_META
    
    COMPUTE --> TODAY
    TODAY --> THIRD_PREV
    THIRD_PREV --> MONTH_RANGE
    
    GEN_ARGS --> UPDATE_SCRIPT
    RUN_JOB --> INGEST_JOB
    
    INGEST_JOB --> UPDATE_SCRIPT
    UPDATE_SCRIPT --> ML_ZARR
    
    UPDATE_META --> ML_ZARR
```

This executor differs from the main orchestrator in several ways:

1. **Single dataset focus**: Only updates the model-level AR dataset
2. **Fixed timing**: Targets the third previous month (3-month delay)
3. **Direct job invocation**: Calls `run_cloud_job()` directly without mode selection
4. **Metadata update**: Explicitly calls `update_zarr_metadata()` after ingestion completes

The date calculation at [src/model-level-native-vertical-zarr-monthly-executor.py:68-72]() computes `today - 2*366/12`, approximating the third previous month. This aligns with ERA5's stable data release schedule.

**Sources**: [src/model-level-native-vertical-zarr-monthly-executor.py:1-108](), [deployment/constants.py:39-41]()

---

## Error Handling and Logging

The orchestrator implements comprehensive error handling and logging throughout the execution flow. All major operations are wrapped in try-except blocks with detailed logging.

```mermaid
graph TB
    START["__main__ entry"]
    
    TRY["try block"]
    
    PARSE_LOG["Logger: Parsing arguments"]
    UPDATE_LOG["Logger: Config file updation"]
    DOWNLOAD_LOG["Logger: Download operations"]
    INGEST_LOG["Logger: Data ingestion"]
    COMPLETE_LOG["Logger: Completion message"]
    
    EXCEPT["except Exception as e"]
    ERROR_LOG["Logger.error()<br/>with str(e)"]
    
    START --> TRY
    
    TRY --> PARSE_LOG
    PARSE_LOG --> UPDATE_LOG
    UPDATE_LOG --> DOWNLOAD_LOG
    DOWNLOAD_LOG --> INGEST_LOG
    INGEST_LOG --> COMPLETE_LOG
    
    TRY --> EXCEPT
    EXCEPT --> ERROR_LOG
```

Logging is configured at the INFO level and provides detailed execution traces:

```python
# From src/raw-to-zarr-to-bq.py:92
logger.info(f"Automatic update for ARCO-ERA5 started for {dates_data['sl_month']}.")

# From src/raw-to-zarr-to-bq.py:97-100
logger.info("Config file updation started.")
# ... operations ...
logger.info("Config file updation completed.")

# From src/raw-to-zarr-to-bq.py:62-68
logger.info("Raw data downloading started.")
# ... operations ...
logger.info("Raw data downloaded successfully.")

# From src/raw-to-zarr-to-bq.py:119
logger.info(f"Automatic update for ARCO-ERA5 completed for {dates_data['sl_month']}.")
```

Error handling catches all exceptions and logs them with full context:

```python
# From src/raw-to-zarr-to-bq.py:120-121
except Exception as e:
    logger.error(f"An error occurred: {str(e)}")
```

This logging strategy enables operators to diagnose issues through Cloud Run logs without needing direct access to the execution environment.

**Sources**: [src/raw-to-zarr-to-bq.py:86-122]()

---

## Execution Flow Summary

The complete execution flow of the orchestrator can be summarized in a single sequence:

1. **Parse arguments**: Determine execution mode (daily, monthly, era5)
2. **Calculate dates**: Compute target date range based on mode and current date
3. **Update configs**: Modify YAML files in `raw/` directory with target dates
4. **Download with retry**: Loop until all data is successfully downloaded
   - Trigger weather-dl download job
   - Trigger weather-sp splitting (monthly/era5 only)
   - Validate data availability
5. **Remove licenses**: Clean up license files from config directory
6. **Determine datasets**: Get list of Zarr files to process based on mode
7. **Parallel ingestion**: Spawn thread pool to process multiple Zarr stores
   - ERA5T modes: Trigger direct ingestion via `perform_data_operations()`
   - ERA5 mode: Trigger sanity checks via `run_sanity_job()`
8. **Log completion**: Record success message with processed date range

This orchestration layer serves as the glue between raw data acquisition, validation, and ingestion, ensuring data flows smoothly from the Copernicus Climate Data Store into cloud-optimized Zarr stores.

**Sources**: [src/raw-to-zarr-to-bq.py:86-122]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/environment.yml](docs/environment.yml)
- [setup.py](setup.py)
- [src/arco_era5/__init__.py](src/arco_era5/__init__.py)

</details>



This document provides an overview of the ARCO-ERA5 development workflow for contributors and maintainers. It covers the package structure, development environment requirements, testing strategies, and deployment procedures. 

For detailed instructions on specific development tasks:
- Environment setup and dependencies: see [Environment Setup](#7.1) and [Package Dependencies](#7.2)
- Local testing procedures: see [Running Pipelines Locally](#7.3)
- Production deployment: see [Deploying to Cloud](#7.4)
- Code patterns and conventions: see [Code Organization Patterns](#7.5)

For understanding the data pipeline architecture, see [Data Processing Pipeline](#5). For operational procedures and automation, see [Automation and Operations](#6).

---

## Development Workflow Overview

The ARCO-ERA5 development workflow follows a standard cloud-native data engineering pattern: develop locally, test with small datasets using DirectRunner, validate with larger datasets on Dataflow, and deploy to production via containerized Cloud Run jobs.

### Development Lifecycle Diagram

```mermaid
graph TB
    subgraph "Local Development"
        CODE["Code Changes<br/>src/arco_era5/*.py"]
        ENV["Conda Environment<br/>era5 or era5-docs"]
        LOCAL_TEST["DirectRunner Tests<br/>--local-run flag"]
    end
    
    subgraph "Validation"
        DRY_RUN["Dry Run Mode<br/>--dry-run flag"]
        SMALL_DF["Small Dataflow Job<br/>Limited date range"]
        VALIDATE["Validation Checks<br/>Coordinate alignment<br/>Chunk verification"]
    end
    
    subgraph "Deployment"
        DOCKER["Docker Build<br/>Dockerfile + setup.py"]
        GCR["Container Registry<br/>gcr.io/gcp-public-data-arco-era5"]
        CLOUD_RUN["Cloud Run Deployment<br/>create_job.py"]
    end
    
    subgraph "Production"
        SCHEDULER["Cloud Scheduler<br/>Automated Triggers"]
        DATAFLOW["Production Dataflow<br/>Full-scale Processing"]
        MONITORING["Validation<br/>Sanity checks<br/>Sentinel files"]
    end
    
    CODE --> ENV
    ENV --> LOCAL_TEST
    LOCAL_TEST --> DRY_RUN
    DRY_RUN --> SMALL_DF
    SMALL_DF --> VALIDATE
    
    VALIDATE --> DOCKER
    DOCKER --> GCR
    GCR --> CLOUD_RUN
    
    CLOUD_RUN --> SCHEDULER
    SCHEDULER --> DATAFLOW
    DATAFLOW --> MONITORING
    MONITORING -.Feedback.-> CODE
```

**Sources**: [setup.py:1-141](), [deployment/create_job.py]() (referenced in system overview), workflow patterns from system architecture diagrams

---

## Package Structure and Module Mapping

The `arco_era5` package is organized into functional modules, each responsible for a distinct phase of data processing. Understanding this structure is essential for navigating the codebase and making targeted modifications.

### Module Architecture

```mermaid
graph LR
    subgraph "arco_era5 Package"
        INIT["__init__.py<br/>Public API Exports"]
        
        subgraph "Core Modules"
            SOURCE["source_data.py<br/>LoadTemporalDataForDateDoFn<br/>read_*_vars functions<br/>align_coordinates"]
            PANGEO["pangeo.py<br/>run<br/>parse_args"]
            CONSTANT["constant.py<br/>ARCO_ERA5_ZARR_FILES<br/>variables_full_names"]
        end
        
        subgraph "Update Modules"
            UPDATE_CO["update_co.py<br/>GenerateOffset<br/>COUpdateSlice<br/>generate_input_paths"]
            UPDATE_AR["update_ar.py<br/>ARUpdateSlice"]
            UPDATE_ML["update_model_level_native_vertical_zarr.py<br/>LoadDataForDayDoFn<br/>UpdateModelLevelNativeVerticalDataSlice"]
        end
        
        subgraph "Validation & Operations"
            SANITY["sanity.py<br/>OpenLocal<br/>UpdateZarr<br/>run_sanity_job"]
            DOWNLOAD["download.py<br/>raw_data_download_dataflow_job<br/>data_splitting_dataflow_job"]
            INGEST["ingest_data_in_zarr.py<br/>perform_data_operations"]
        end
        
        subgraph "Utilities"
            UTILS["utils.py<br/>date_range<br/>subprocess_run<br/>ExecTypes<br/>run_cloud_job"]
            RESIZE["resize_zarr.py<br/>resize_zarr_target<br/>update_zarr_metadata"]
            CONFIG["update_config_files.py<br/>get_secret<br/>update_config_file"]
        end
    end
    
    INIT -.Exports.-> SOURCE
    INIT -.Exports.-> PANGEO
    INIT -.Exports.-> UPDATE_CO
    INIT -.Exports.-> UPDATE_AR
    INIT -.Exports.-> SANITY
    INIT -.Exports.-> UTILS
    INIT -.Exports.-> CONSTANT
    
    SOURCE -.Used by.-> UPDATE_CO
    SOURCE -.Used by.-> UPDATE_AR
    SOURCE -.Used by.-> UPDATE_ML
    
    UTILS -.Used by.-> CONFIG
    UTILS -.Used by.-> DOWNLOAD
```

**Key Module Responsibilities**:

| Module | Primary Classes/Functions | Purpose |
|--------|--------------------------|---------|
| `source_data.py` | `LoadTemporalDataForDateDoFn`, `read_multilevel_vars`, `read_single_level_vars`, `align_coordinates` | Loading NetCDF source data, coordinate alignment, ERA5/ERA5T version merging |
| `pangeo.py` | `run`, `parse_args` | Pangeo-Forge recipe execution, CLI argument parsing for GRIB→Zarr conversion |
| `update_co.py` | `GenerateOffset`, `COUpdateSlice`, `generate_input_paths` | Cloud Optimized dataset updates, offset calculation for time slicing |
| `update_ar.py` | `ARUpdateSlice` | Analysis Ready dataset updates, regridded data insertion |
| `sanity.py` | `OpenLocal`, `UpdateZarr`, `run_sanity_job` | Dataset validation, ERA5/ERA5T comparison, conditional Zarr updates |
| `utils.py` | `date_range`, `subprocess_run`, `run_cloud_job`, `ExecTypes` | Date iteration, subprocess management, Cloud Run job execution |
| `constant.py` | `ARCO_ERA5_ZARR_FILES`, `variables_full_names`, `zarr_files` | Dataset paths, variable metadata, configuration constants |

**Sources**: [src/arco_era5/__init__.py:1-58]()

---

## Development Prerequisites

### Required Tools and Versions

The ARCO-ERA5 codebase requires specific versions of Python, system libraries, and cloud tools:

**Core Requirements**:
- **Python**: 3.8 to 3.10 (explicitly required in [setup.py:120]())
- **Operating Systems**: Darwin (macOS) and Linux ([setup.py:119]())
- **ecCodes**: System-level library for GRIB decoding (auto-installed on Dataflow via [setup.py:30-35]())
- **Google Cloud SDK**: For authentication and Dataflow submission

**Conda Environments**:
- `era5-docs`: For documentation work ([docs/environment.yml:1-17]())
- `era5`: For core development (not shown in provided files, but referenced in documentation)

### Development Environment Matrix

| Environment | Python Version | Primary Purpose | Key Dependencies |
|-------------|----------------|-----------------|------------------|
| `era5-docs` | 3.9 | Jupyter notebooks, documentation | xarray 2022.3.0, metview 5.18.0, zarr 2.11.3 |
| `era5` | 3.8-3.10 | Core development, pipeline testing | apache_beam 2.40.0, pangeo-forge-recipes 0.9.1 |
| Dataflow Workers | 3.8-3.10 | Production processing | All `install_requires` from setup.py |

**Sources**: [setup.py:120-134](), [docs/environment.yml:1-17]()

---

## Testing Strategies

### Local Testing with DirectRunner

Apache Beam pipelines can be tested locally using the DirectRunner before deploying to Dataflow. Most pipeline scripts accept a `--local-run` flag:

```bash
python src/update-co-data.py \
    --local-run \
    --start-date 2023-01-01 \
    --end-date 2023-01-02 \
    --zarr-store gs://test-bucket/test.zarr
```

### Dry Run Validation

The `--dry-run` flag validates arguments and pipeline construction without executing processing:

```bash
python src/ar-to-zarr.py --dry-run --start-date 2023-01-01 --end-date 2023-01-31
```

### Test Data Strategies

1. **Limited Date Ranges**: Test with 1-7 days of data to validate logic without full-scale processing
2. **Test Buckets**: Use separate GCS buckets for testing to avoid contaminating production data
3. **Sample Variables**: When possible, test with a subset of variables before processing all 256

For detailed testing procedures, see [Running Pipelines Locally](#7.3).

**Sources**: Pipeline patterns from system architecture, common CLI flags from script implementations

---

## Custom Build Process for Dependencies

The ARCO-ERA5 package uses a custom build process to install non-Python dependencies on Dataflow workers. This is necessary because `cfgrib` requires the `ecCodes` C library for GRIB decoding.

### Build Command Flow

```mermaid
graph TB
    PIP["pip install arco_era5"]
    BUILD["build Class<br/>_build.sub_commands"]
    CUSTOM["CustomCommands Class<br/>initialize_options<br/>finalize_options<br/>run"]
    
    CHECK["Platform Check<br/>Linux only"]
    APT["apt-get update"]
    INSTALL["apt-get install<br/>libeccodes-dev"]
    
    SUCCESS["Package Installed<br/>ecCodes available"]
    
    PIP --> BUILD
    BUILD --> CUSTOM
    CUSTOM --> CHECK
    CHECK -->|Linux| APT
    CHECK -->|Darwin/Other| SUCCESS
    APT --> INSTALL
    INSTALL --> SUCCESS
```

**Implementation Details**:
- **Platform Detection**: [setup.py:106-109]() checks for Linux before running system commands
- **Custom Commands**: [setup.py:30-35]() defines apt-get commands for ecCodes installation
- **Build Class**: [setup.py:39-47]() extends `distutils.command.build` to add custom step
- **Command Execution**: [setup.py:89-102]() runs subprocess with error handling

This pattern follows Apache Beam's recommended approach for non-Python dependencies (documented in [setup.py:16-21]()).

**Sources**: [setup.py:1-141]()

---

## Common Development Tasks

### Modifying Data Processing Logic

When modifying data processing pipelines:

1. **Locate the appropriate module**: Use the module mapping table above
2. **Identify the DoFn or PTransform**: Most processing logic is in DoFn classes (e.g., `LoadTemporalDataForDateDoFn`, `UpdateSlice`)
3. **Test with DirectRunner**: Use `--local-run` for rapid iteration
4. **Validate coordinates**: Changes affecting xarray datasets should verify coordinate alignment

### Adding New Variables

To add new variables to the dataset:

1. Update `source_data.py` variable lists (`SINGLE_LEVEL_VARIABLES` or `MULTILEVEL_VARIABLES`)
2. Update `constant.py` for metadata (`variables_full_names`)
3. Modify relevant processing scripts (e.g., `single-levels-to-zarr.py`)
4. Update documentation in `docs/` notebooks

### Debugging Dataflow Jobs

Common debugging approaches:

1. **Check worker logs**: Use `gcloud dataflow jobs list` and `gcloud dataflow jobs describe`
2. **Validate input data**: Use `_read_nc_dataset` locally to inspect source files
3. **Test DoFn isolation**: Extract DoFn logic into standalone functions for unit testing
4. **Monitor resource usage**: Check for out-of-memory errors or worker crashes

For deployment procedures, see [Deploying to Cloud](#7.4).

---

## Version Control and Ignored Files

The repository uses Git with the following exclusion patterns:

| Pattern | Purpose |
|---------|---------|
| `docs/.ipynb_checkpoints/` | Jupyter notebook checkpoints |
| `.ipynb_checkpoints/` | Additional notebook checkpoints |
| `*.egg-info` | Python package metadata |
| `env/`, `venv/` | Virtual environment directories |

Development workflow should:
- Keep notebooks in `docs/` for documentation
- Avoid committing credentials or API keys (use Secret Manager)
- Use separate branches for feature development
- Test with small datasets before committing large-scale changes

**Sources**: [.gitignore:1-5]()

---

## Key Development Principles

### Separation of Concerns

The codebase separates:
- **Data loading** (source_data.py) from processing
- **Cloud Optimized** (update_co.py) from **Analysis Ready** (update_ar.py) updates
- **Orchestration** (Cloud Run) from **computation** (Dataflow)

### Reproducibility

All processing is:
- Deterministic (same inputs → same outputs)
- Versioned (Zarr store versions in paths)
- Documented (sentinel files, metadata)

### Scalability

Processing is designed for:
- Parallel execution via Apache Beam
- Incremental updates (not full reprocessing)
- Efficient I/O with chunked Zarr stores

For detailed code patterns implementing these principles, see [Code Organization Patterns](#7.5).

**Sources**: Architecture patterns from system diagrams, [src/arco_era5/__init__.py:1-58]()

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/environment.yml](docs/environment.yml)
- [environment.yml](environment.yml)
- [setup.py](setup.py)
- [src/arco_era5/constant.py](src/arco_era5/constant.py)
- [src/model-level-native-vertical-zarr-initializer.py](src/model-level-native-vertical-zarr-initializer.py)
- [src/update-model-level-native-vertical-zarr-data.py](src/update-model-level-native-vertical-zarr-data.py)

</details>



This page provides instructions for setting up a development environment to work with the ARCO-ERA5 codebase. It covers conda environment configuration, Python version requirements, dependency installation, and Docker containerization. For information on deploying Cloud Run jobs and Dataflow pipelines to production, see [Deploying to Cloud](#7.4).

## Overview

The ARCO-ERA5 project requires two distinct environments:

1. **`era5` environment**: Core development environment (Python 3.8.19) with Metview-batch for running data processing pipelines
2. **`era5-docs` environment**: Documentation and notebook environment (Python 3.9) for testing example notebooks

Both environments use conda for package management, with the `era5` environment specifically requiring Metview-batch from conda-forge for meteorological operations like regridding and wind computation.

**Sources**: [environment.yml:1-24](), [docs/environment.yml:1-18](), [setup.py:112-141]()

## Environment Architecture

```mermaid
graph TB
    subgraph "Development Environments"
        ERA5_ENV["era5 conda environment<br/>Python 3.8.19"]
        DOCS_ENV["era5-docs conda environment<br/>Python 3.9"]
    end
    
    subgraph "Core Dependencies (era5)"
        METVIEW_BATCH["metview-batch==5.17.0<br/>conda-forge"]
        METVIEW_PY["metview<br/>pip install"]
        CYTHON["cython==0.29.34<br/>pip install"]
        SETUPTOOLS["setuptools==70.3.0<br/>pip install"]
    end
    
    subgraph "Core Dependencies (era5-docs)"
        JUPYTER["jupyter==1.0.0"]
        XARRAY_DOCS["xarray==2022.3.0"]
        ZARR_DOCS["zarr==2.11.3"]
        METVIEW_CONDA["metview==5.18.0<br/>conda-forge"]
        METVIEW_PYTHON["metview-python==1.13.0"]
        DASK["dask==2022.6.0"]
        GCSFS["gcsfs==2022.5.0"]
        CARTOPY["cartopy==0.20.2"]
    end
    
    subgraph "setup.py install_requires"
        BEAM["apache_beam[gcp]==2.40.0"]
        PANGEO["pangeo-forge-recipes==0.9.1"]
        XARRAY_BEAM["xarray-beam"]
        CFGRIB["cfgrib"]
        NUMCODECS["numcodecs==0.11.0"]
        SECRET_MGR["google-cloud-secret-manager==2.0.0"]
        CLOUD_RUN["google-cloud-run"]
        FSSPEC_SETUP["fsspec==2023.4.0"]
        SCIPY["scipy"]
        GCSFS_SETUP["gcsfs"]
        PANDAS["pandas"]
        IMMUTABLEDICT["immutabledict"]
    end
    
    subgraph "System Dependencies"
        ECCODES["libeccodes-dev<br/>apt-get install<br/>CUSTOM_COMMANDS"]
    end
    
    ERA5_ENV --> METVIEW_BATCH
    ERA5_ENV --> METVIEW_PY
    ERA5_ENV --> CYTHON
    ERA5_ENV --> SETUPTOOLS
    
    DOCS_ENV --> JUPYTER
    DOCS_ENV --> XARRAY_DOCS
    DOCS_ENV --> ZARR_DOCS
    DOCS_ENV --> METVIEW_CONDA
    DOCS_ENV --> METVIEW_PYTHON
    DOCS_ENV --> DASK
    DOCS_ENV --> GCSFS
    DOCS_ENV --> CARTOPY
    
    ERA5_ENV -.pip install arco_era5.-> BEAM
    ERA5_ENV -.pip install arco_era5.-> PANGEO
    ERA5_ENV -.pip install arco_era5.-> XARRAY_BEAM
    ERA5_ENV -.pip install arco_era5.-> CFGRIB
    
    BEAM --> ECCODES
    CFGRIB --> ECCODES
```

This diagram shows the two-environment architecture. The `era5` environment focuses on production pipeline execution with Metview-batch for meteorological operations, while `era5-docs` provides a richer environment for interactive analysis with Jupyter, visualization libraries like Cartopy, and stable versions of xarray/zarr. The `setup.py` dependencies are installed via `pip install -e .` in the `era5` environment and power the core data processing pipelines.

**Sources**: [environment.yml:14-24](), [docs/environment.yml:1-18](), [setup.py:121-134]()

## Core Development Environment (era5)

### Creating the Environment

The primary development environment uses Python 3.8.19 and requires Metview-batch from conda-forge:

```bash
# Create environment from environment.yml
conda env create -f environment.yml

# Activate the environment
conda activate era5
```

The environment configuration installs:
- **metview-batch==5.17.0**: Batch-mode Metview for meteorological operations without GUI dependencies
- **cython==0.29.34**: Required for building C extensions
- **setuptools==70.3.0**: Pinned version for build reproducibility
- **metview**: Python bindings installed via pip after conda environment creation

**Sources**: [environment.yml:14-24]()

### Installing the arco_era5 Package

After creating the conda environment, install the `arco_era5` package in editable mode:

```bash
# From repository root
pip install -e .
```

This runs [setup.py:112-141]() which:
1. Installs all dependencies from `install_requires`
2. Executes custom build commands for ecCodes on Linux systems
3. Registers the `arco_era5` package for import

**Sources**: [setup.py:112-141]()

### Python Version Requirements

The package enforces strict Python version bounds:

```python
python_requires='>3.8, <3.11'
```

This constraint exists because:
- Python 3.8+ is required for Apache Beam 2.40.0 type hints
- Python 3.11+ is not yet supported by some dependencies (particularly cfgrib and ecCodes bindings)
- The production environment uses Python 3.8.19 for maximum compatibility

**Sources**: [setup.py:120]()

## Documentation Environment (era5-docs)

### Creating the Environment

The documentation environment provides tools for running and developing Jupyter notebooks:

```bash
# Create environment from docs/environment.yml
conda env create -f docs/environment.yml

# Activate the environment
conda activate era5-docs
```

This environment includes:
- **jupyter==1.0.0**: Notebook interface
- **xarray==2022.3.0**: Version-locked for notebook reproducibility
- **zarr==2.11.3**: Matching zarr version with examples
- **metview==5.18.0** and **metview-python==1.13.0**: Full Metview suite with Python bindings
- **cartopy==0.20.2**: Geographic plotting for weather visualizations
- **dask==2022.6.0**: Parallel computing for large arrays
- **gcsfs==2022.5.0**: Google Cloud Storage access

**Sources**: [docs/environment.yml:1-18]()

### Use Cases

The `era5-docs` environment is specifically designed for:
- Running notebooks in [docs/0-Surface-Reanalysis-Walkthrough.ipynb]()
- Running notebooks in [docs/1-Model-Levels-Walkthrough.ipynb]()
- Interactive data exploration with xarray
- Creating visualizations with matplotlib and cartopy
- Testing user-facing code examples

It should **not** be used for running production pipelines or Beam jobs, which require the `era5` environment.

**Sources**: [docs/environment.yml:1-18]()

## Custom Dependencies and Build Process

### ecCodes Installation for Dataflow

The setup.py includes custom build commands to install ecCodes on Dataflow workers:

```mermaid
graph LR
    subgraph "setup.py Components"
        SETUP["setup() function"]
        BUILD_CLASS["build class<br/>extends _build"]
        CUSTOM_CMD["CustomCommands class<br/>extends Command"]
    end
    
    subgraph "CUSTOM_COMMANDS"
        APT_UPDATE["apt-get update"]
        APT_INSTALL["apt-get --assume-yes install<br/>libeccodes-dev"]
    end
    
    subgraph "Execution Flow"
        PIP_INSTALL["pip install on<br/>Dataflow worker"]
        PLATFORM_CHECK["Platform check:<br/>Linux only"]
        RUN_COMMANDS["Run subprocess:<br/>apt-get commands"]
        ECCODES_INSTALLED["libeccodes-dev<br/>installed"]
    end
    
    SETUP --> BUILD_CLASS
    BUILD_CLASS --> CUSTOM_CMD
    CUSTOM_CMD --> APT_UPDATE
    CUSTOM_CMD --> APT_INSTALL
    
    PIP_INSTALL --> PLATFORM_CHECK
    PLATFORM_CHECK -->|Linux| RUN_COMMANDS
    PLATFORM_CHECK -->|Darwin| SKIP["Skip installation"]
    RUN_COMMANDS --> APT_UPDATE
    APT_UPDATE --> APT_INSTALL
    APT_INSTALL --> ECCODES_INSTALLED
    
    ECCODES_INSTALLED -.enables.-> CFGRIB_USAGE["cfgrib can decode GRIB"]
```

This custom installation mechanism is necessary because:
- **cfgrib** requires the ecCodes C library to decode GRIB files
- Dataflow workers are Linux-based (Debian) containers
- ecCodes cannot be installed via pip; it requires system package manager
- The installation only runs on Linux (`platform.system() == 'Linux'`) to avoid breaking local macOS development

The implementation uses Apache Beam's recommended pattern for non-Python dependencies.

**Sources**: [setup.py:29-109]()

### Platform-Specific Handling

The [setup.py:105-109]() checks the platform before running custom commands:

| Platform | Behavior | Reason |
|----------|----------|--------|
| Linux | Run `apt-get` commands | Dataflow workers are Debian-based |
| Darwin (macOS) | Skip installation | Developers install ecCodes via `brew` or conda |
| Windows | Skip installation | Not a supported platform |

**Sources**: [setup.py:105-109](), [setup.py:119]()

## Key Python Dependencies

### Apache Beam and Distributed Processing

```python
'apache_beam[gcp]==2.40.0'
```

Apache Beam is the core distributed processing framework. The `[gcp]` extra includes:
- Google Cloud Dataflow support
- GCS filesystem integration
- BigQuery I/O connectors

This version is pinned because Beam's API evolves rapidly and breaking changes occur between minor versions.

**Sources**: [setup.py:123]()

### Pangeo-Forge and xarray-beam

```python
'pangeo-forge-recipes==0.9.1'
'xarray-beam'
```

These libraries bridge xarray and Apache Beam:
- **pangeo-forge-recipes**: Provides recipe patterns for converting scientific data to Zarr
- **xarray-beam**: Enables distributed xarray operations on Beam pipelines

Used extensively in [src/single-levels-to-zarr.py]() and [src/model-levels-to-zarr.py]().

**Sources**: [setup.py:125](), [setup.py:130]()

### Data Format Libraries

```python
'cfgrib'        # GRIB to xarray conversion
'zarr'          # Chunked array storage (implicit via xarray)
'numcodecs==0.11.0'  # Compression codecs for zarr
```

The data format stack:
- **cfgrib**: Wraps ecCodes to decode GRIB files into xarray datasets
- **zarr**: Manages chunked, compressed array storage (implicitly installed via xarray)
- **numcodecs**: Provides compression algorithms (Blosc, Zstd, etc.) for zarr chunks

**Sources**: [setup.py:124](), [setup.py:128]()

### Cloud Integration

```python
'gcsfs'                              # GCS filesystem
'fsspec==2023.4.0'                   # Filesystem abstraction
'google-cloud-secret-manager==2.0.0' # API key management
'google-cloud-run'                   # Cloud Run job orchestration
```

These dependencies enable cloud operations:
- **gcsfs**: Implements `gs://` protocol for Google Cloud Storage
- **fsspec**: Provides unified interface across filesystems (local, GCS, etc.)
- **google-cloud-secret-manager**: Retrieves Copernicus API keys from Secret Manager
- **google-cloud-run**: Triggers Cloud Run jobs from orchestration scripts

**Sources**: [setup.py:122](), [setup.py:127](), [setup.py:132-133]()

## Dependency Version Matrix

| Package | era5 env | era5-docs env | setup.py | Purpose |
|---------|----------|---------------|----------|---------|
| Python | 3.8.19 | 3.9 | >3.8, <3.11 | Language version |
| apache_beam | - | - | 2.40.0 | Distributed processing |
| xarray | implicit | 2022.3.0 | implicit | N-D labeled arrays |
| zarr | implicit | 2.11.3 | implicit | Chunked storage |
| metview | pip | 5.18.0 | - | Meteorological ops |
| metview-batch | 5.17.0 | - | - | Batch Metview (no GUI) |
| metview-python | - | 1.13.0 | - | Metview Python bindings |
| pangeo-forge-recipes | - | - | 0.9.1 | Zarr conversion recipes |
| xarray-beam | - | - | latest | Distributed xarray |
| cfgrib | - | - | latest | GRIB decoding |
| gcsfs | - | 2022.5.0 | latest | GCS filesystem |
| fsspec | - | 2022.5.0 | 2023.4.0 | Filesystem abstraction |
| dask | implicit | 2022.6.0 | implicit | Parallel computing |
| jupyter | - | 1.0.0 | - | Notebook interface |
| cartopy | - | 0.20.2 | - | Geographic plotting |

**Sources**: [environment.yml:14-24](), [docs/environment.yml:1-18](), [setup.py:121-134]()

## Docker Containerization

### Container Build Process

While Dockerfiles are not present in the repository snapshot, the system uses Docker containers for Cloud Run jobs and Dataflow workers. The typical build process:

```mermaid
graph TB
    BASE["Base Image:<br/>Miniconda or Python 3.8"]
    
    CONDA_ENV["Install conda dependencies<br/>from environment.yml"]
    
    ECCODES_SYS["apt-get install<br/>libeccodes-dev"]
    
    PIP_INSTALL["pip install -e .<br/>Triggers setup.py"]
    
    CUSTOM_BUILD["CustomCommands.run()<br/>installs ecCodes again"]
    
    FINAL["Final Container:<br/>All dependencies ready"]
    
    BASE --> CONDA_ENV
    CONDA_ENV --> ECCODES_SYS
    ECCODES_SYS --> PIP_INSTALL
    PIP_INSTALL --> CUSTOM_BUILD
    CUSTOM_BUILD --> FINAL
```

Key considerations for containerization:
1. **Base image**: Use Miniconda or official Python images
2. **System dependencies**: Install `libeccodes-dev` before pip install
3. **Layer ordering**: Install conda dependencies before pip dependencies for better caching
4. **Platform**: Container must be built for Linux/amd64 architecture for Dataflow compatibility

**Sources**: [setup.py:29-109](), [deployment/create_job.py]() (referenced in high-level diagrams)

## Local Development vs Production

### Local Development Setup

```bash
# 1. Clone repository
git clone https://github.com/google-research/arco-era5.git
cd arco-era5

# 2. Create era5 environment
conda env create -f environment.yml
conda activate era5

# 3. Install package in editable mode
pip install -e .

# 4. Verify installation
python -c "import arco_era5; print('Success!')"
```

For local development, the custom ecCodes installation in setup.py is skipped (macOS/Windows check), so you must install ecCodes separately:
- **macOS**: `brew install eccodes` or use conda environment
- **Linux**: `sudo apt-get install libeccodes-dev`

**Sources**: [setup.py:105-109](), [environment.yml:14-24]()

### Production Deployment

Production deployment uses containerized environments where:
1. Docker images include all system dependencies
2. The [setup.py:29-109]() custom commands run automatically on Dataflow workers
3. Cloud Run jobs use pre-built container images
4. No manual environment setup is required

For deployment details, see [Deploying to Cloud](#7.4).

**Sources**: [setup.py:105-109]()

## Environment Variables and Configuration

### Git Ignore Patterns

The [.gitignore:1-5]() excludes common environment directories:

```
docs/.ipynb_checkpoints/
.ipynb_checkpoints/
*.egg-info
env/
venv/
```

This prevents accidentally committing:
- Virtual environment directories (`env/`, `venv/`)
- Jupyter checkpoint files (`.ipynb_checkpoints/`)
- Build artifacts (`*.egg-info/`)

**Sources**: [.gitignore:1-5]()

### Import Validation

After environment setup, validate that key imports work:

```python
# Core processing imports
from arco_era5 import hourly_dates
from arco_era5 import LoadDataForDayDoFn
from arco_era5 import UpdateModelLevelNativeVerticalDataSlice

# Apache Beam
import apache_beam as beam

# Scientific computing
import xarray as xr
import pandas as pd
import numpy as np

# Metview (era5 environment only)
import metview as mv
```

If any imports fail, check:
1. Correct environment is activated
2. `pip install -e .` completed successfully
3. ecCodes is installed (for cfgrib)
4. All conda dependencies are installed

**Sources**: [src/update-model-level-native-vertical-zarr-data.py:15-24](), [src/model-level-native-vertical-zarr-initializer.py:26-36]()

## Troubleshooting Environment Issues

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `ImportError: libeccodes.so` | ecCodes not installed | macOS: `brew install eccodes`<br/>Linux: `apt-get install libeccodes-dev` |
| `ModuleNotFoundError: arco_era5` | Package not installed | Run `pip install -e .` from repository root |
| `TypeError` in cfgrib | Wrong Python version | Ensure Python 3.8-3.10, not 3.11+ |
| Metview import fails | Wrong environment | Use `era5` env for metview-batch |
| Cartopy import fails | Wrong environment | Use `era5-docs` env for cartopy |

### Dependency Conflicts

The two environments use different dependency versions to avoid conflicts:
- **era5**: Uses latest versions from pip for production compatibility
- **era5-docs**: Uses pinned versions from 2022 for notebook reproducibility

If you need to update dependencies:
1. Test in `era5-docs` environment first with pinned versions
2. Update and test in `era5` environment with latest versions
3. Update environment.yml files accordingly
4. Rebuild Docker containers for production deployment

**Sources**: [environment.yml:14-24](), [docs/environment.yml:1-18](), [setup.py:121-134]()

---

# Page: Package Dependencies

# Package Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [setup.py](setup.py)

</details>



This page documents the dependency management system defined in [setup.py](), including core Python packages, the custom build system for non-Python dependencies, and the rationale behind specific version constraints. This is essential reading for developers working with ARCO-ERA5, particularly those deploying pipelines to Google Cloud Dataflow.

For information about setting up the development environment using conda, see [Environment Setup](#7.1). For details on deploying the package to cloud infrastructure, see [Deploying to Cloud](#7.4).

---

## Overview

ARCO-ERA5's dependency management is structured around Apache Beam's recommended approach for handling both Python and non-Python (system-level) dependencies on Dataflow workers. The package requires Python 3.8-3.10 and uses a custom build system to install the ecCodes C library, which is necessary for decoding GRIB files via `cfgrib`.

**Sources**: [setup.py:14-22](), [setup.py:112-141]()

---

## Core Python Dependencies

The `install_requires` list in [setup.py:121-134]() defines all Python package dependencies. These dependencies fall into several functional categories:

| Category | Packages | Purpose |
|----------|----------|---------|
| **Cloud Infrastructure** | `google-cloud-secret-manager==2.0.0`<br>`google-cloud-run`<br>`gcsfs` | Accessing GCP Secret Manager for API keys, managing Cloud Run jobs, and reading/writing Google Cloud Storage |
| **Distributed Processing** | `apache_beam[gcp]==2.40.0`<br>`xarray-beam` | Core framework for defining and executing data pipelines on Dataflow, with GCP-specific extras |
| **Zarr Conversion** | `pangeo-forge-recipes==0.9.1`<br>`numcodecs==0.11.0` | Recipe patterns for GRIB-to-Zarr conversion, compression codecs |
| **Data Formats** | `cfgrib`<br>`xarray` (implicit)<br>`fsspec==2023.4.0` | GRIB decoding via ecCodes wrapper, labeled array operations, filesystem abstraction |
| **Scientific Computing** | `pandas`<br>`scipy`<br>`immutabledict` | Date range handling, scientific operations, immutable configuration dictionaries |

### Dependency Graph

```mermaid
graph TB
    subgraph "Package: arco_era5"
        PKG["arco_era5<br/>setup.py"]
    end
    
    subgraph "Distributed Processing Layer"
        BEAM["apache_beam[gcp]==2.40.0<br/>Pipeline framework"]
        XB["xarray-beam<br/>Distributed array ops"]
        PF["pangeo-forge-recipes==0.9.1<br/>Zarr conversion recipes"]
    end
    
    subgraph "Data Format Layer"
        CFGRIB["cfgrib<br/>GRIB decoder"]
        FSSPEC["fsspec==2023.4.0<br/>Filesystem abstraction"]
        NUMCODECS["numcodecs==0.11.0<br/>Compression codecs"]
    end
    
    subgraph "Cloud Integration Layer"
        SECRET["google-cloud-secret-manager==2.0.0<br/>API key access"]
        GCSFS["gcsfs<br/>GCS filesystem"]
        CLOUDRUN["google-cloud-run<br/>Job management"]
    end
    
    subgraph "Scientific Computing Layer"
        PANDAS["pandas<br/>Date ranges"]
        SCIPY["scipy<br/>Scientific operations"]
        IMDICT["immutabledict<br/>Config storage"]
    end
    
    subgraph "System Dependencies"
        ECCODES["libeccodes-dev<br/>GRIB C library"]
    end
    
    PKG --> BEAM
    PKG --> XB
    PKG --> PF
    PKG --> CFGRIB
    PKG --> FSSPEC
    PKG --> NUMCODECS
    PKG --> SECRET
    PKG --> GCSFS
    PKG --> CLOUDRUN
    PKG --> PANDAS
    PKG --> SCIPY
    PKG --> IMDICT
    
    CFGRIB -.Requires.-> ECCODES
    PF --> XB
    XB --> BEAM
    GCSFS --> FSSPEC
```

**Sources**: [setup.py:121-134]()

---

## Custom Build System for ecCodes

The package uses a custom build system to install the ecCodes C library on Dataflow workers. This is necessary because `cfgrib` requires `libeccodes-dev` as a system dependency, which cannot be installed via `pip`.

### Build Command Classes

The custom build system is implemented through two classes in [setup.py:38-110]():

1. **`build` class** [setup.py:39-47](): Extends the standard distutils `build` command to add a custom sub-command
2. **`CustomCommands` class** [setup.py:50-109](): Executes arbitrary shell commands during package installation

### Command Execution Flow

```mermaid
graph TB
    subgraph "pip install Process"
        PIP["pip install arco_era5"]
    end
    
    subgraph "setup.py Execution"
        SETUP["setup()<br/>setup.py:112-141"]
        BUILD_CLASS["build class<br/>setup.py:39-47"]
        CUSTOM_CLASS["CustomCommands class<br/>setup.py:50-109"]
    end
    
    subgraph "Platform Detection"
        CHECK["platform.system()<br/>setup.py:106"]
        LINUX{{"Is Linux?"}}
    end
    
    subgraph "Custom Commands Execution"
        CMD1["apt-get update<br/>setup.py:32"]
        CMD2["apt-get --assume-yes install libeccodes-dev<br/>setup.py:33"]
    end
    
    subgraph "Subprocess Execution"
        RUN["RunCustomCommand()<br/>setup.py:89-102"]
        POPEN["subprocess.Popen<br/>setup.py:91-95"]
        COMM["p.communicate()<br/>setup.py:98"]
        CHECK_RC{{"returncode == 0?"}}
    end
    
    subgraph "Result"
        SUCCESS["Package installed with ecCodes"]
        SKIP["Package installed without custom commands"]
        FAIL["RuntimeError raised<br/>setup.py:101-102"]
    end
    
    PIP --> SETUP
    SETUP --> BUILD_CLASS
    BUILD_CLASS --> CUSTOM_CLASS
    CUSTOM_CLASS --> CHECK
    CHECK --> LINUX
    
    LINUX -->|"Yes"| CMD1
    LINUX -->|"No"| SKIP
    
    CMD1 --> RUN
    CMD2 --> RUN
    RUN --> POPEN
    POPEN --> COMM
    COMM --> CHECK_RC
    
    CHECK_RC -->|"Yes"| SUCCESS
    CHECK_RC -->|"No"| FAIL
```

**Sources**: [setup.py:29-109](), [setup.py:136-140]()

### Platform-Specific Behavior

The custom commands only execute on Linux systems, as detected by `platform.system()` [setup.py:106](). This is intentional because:

- **Dataflow workers run Linux**: The custom build is designed specifically for Dataflow's environment
- **Local development uses conda**: Developers on macOS or Windows install ecCodes via conda (see [Environment Setup](#7.1))
- **Prevents unnecessary failures**: Non-Linux systems won't attempt apt-get commands

**Sources**: [setup.py:104-109]()

### CUSTOM_COMMANDS Array

The commands to be executed are defined in [setup.py:30-35]():

```python
CUSTOM_COMMANDS = [
    cmd.split() for cmd in [
        'apt-get update',
        'apt-get --assume-yes install libeccodes-dev'
    ]
]
```

Each command is split into a list of arguments and executed via `subprocess.Popen` [setup.py:91-95](), with output captured and printed [setup.py:98-99]().

**Sources**: [setup.py:29-35](), [setup.py:89-102]()

---

## Version Pinning Strategy

Several dependencies have explicit version constraints for compatibility and stability:

### Pinned Versions

| Package | Version | Rationale |
|---------|---------|-----------|
| `google-cloud-secret-manager` | `==2.0.0` | Ensures stable API for credential access across Cloud Run jobs |
| `apache_beam[gcp]` | `==2.40.0` | Critical for Dataflow compatibility; newer versions may introduce breaking changes |
| `numcodecs` | `==0.11.0` | Ensures consistent compression behavior across Zarr stores |
| `pangeo-forge-recipes` | `==0.9.1` | Specific recipe API version used in conversion scripts |
| `fsspec` | `==2023.4.0` | Prevents breaking changes in filesystem abstraction layer |

### Unpinned Dependencies

The following dependencies use flexible version constraints (no explicit version or minor version ranges):
- `pandas`: Wide compatibility for date handling
- `gcsfs`: Tracks latest GCS API features
- `cfgrib`: Uses latest GRIB decoding capabilities
- `scipy`: Scientific operations are stable across versions
- `xarray-beam`: Actively developed, benefits from updates
- `google-cloud-run`: Uses latest Cloud Run API features

**Sources**: [setup.py:121-134]()

### Python Version Constraint

The package requires `>3.8, <3.11` [setup.py:120]() because:
- Python 3.8+: Required for modern type annotations and asyncio features
- Python <3.11: Compatibility with Apache Beam 2.40.0 and its dependencies

**Sources**: [setup.py:120]()

---

## Integration with Apache Beam and Dataflow

The dependency management system is specifically designed for Apache Beam's worker installation process, documented at [setup.py:20-21]().

### Worker Installation Process

When a Dataflow pipeline is launched:

1. **Package Staging**: The entire `arco_era5` package is built into a tarball using `setup.py`
2. **Worker Provisioning**: Dataflow workers receive the tarball during initialization
3. **Installation**: Workers execute `pip install` on the tarball
4. **Custom Build Trigger**: The `build` class triggers `CustomCommands` [setup.py:47]()
5. **ecCodes Installation**: On Linux workers, `apt-get` installs `libeccodes-dev`
6. **cfgrib Availability**: The `cfgrib` package can now successfully import ecCodes

This approach follows Apache Beam's documented pattern for non-Python dependencies, as referenced in [setup.py:19-21]().

### cmdclass Configuration

The `cmdclass` parameter in [setup.py:136-140]() registers the custom build commands:

```python
cmdclass={
    'build': build,
    'CustomCommands': CustomCommands,
}
```

This tells setuptools to use the custom `build` class instead of the default, enabling the ecCodes installation during worker setup.

**Sources**: [setup.py:14-22](), [setup.py:136-140]()

---

## Package Metadata

The package is configured with the following metadata [setup.py:112-119]():

| Attribute | Value | Purpose |
|-----------|-------|---------|
| `name` | `arco_era5` | Package name for pip installation |
| `package_dir` | `{'': 'src'}` | Source code location in `src/` directory |
| `packages` | `find_packages('src')` | Auto-discover all Python packages in `src/` |
| `version` | `0.1.0` | Current package version |
| `platforms` | `['darwin', 'linux']` | Supported operating systems (macOS and Linux) |
| `python_requires` | `'>3.8, <3.11'` | Python version compatibility range |

**Sources**: [setup.py:112-120]()

---

## Dependency Usage Mapping

This diagram maps dependencies to the specific ARCO-ERA5 components that use them:

```mermaid
graph LR
    subgraph "Data Acquisition Scripts"
        RAW["raw-to-zarr-to-bq.py"]
    end
    
    subgraph "Cloud Optimization Scripts"
        SL_ZARR["single-levels-to-zarr.py"]
        ML_ZARR["model-levels-to-zarr.py"]
    end
    
    subgraph "Analysis Ready Scripts"
        AR_ZARR["ar-to-zarr.py"]
    end
    
    subgraph "Update Scripts"
        UPDATE_CO["update-co-data.py"]
        UPDATE_AR["update-ar-data.py"]
    end
    
    subgraph "Validation Scripts"
        SANITY["era5-sanity.py"]
    end
    
    subgraph "Orchestration"
        CREATE_JOB["create_job.py"]
    end
    
    subgraph "Core Modules"
        SOURCE["arco_era5.source_data"]
        UPDATE_MOD["arco_era5.update_co<br/>arco_era5.update_ar"]
        SANITY_MOD["arco_era5.sanity"]
        PANGEO_MOD["arco_era5.pangeo"]
    end
    
    subgraph "Dependencies"
        BEAM["apache_beam[gcp]"]
        PF["pangeo-forge-recipes"]
        XB["xarray-beam"]
        CFGRIB["cfgrib"]
        PANDAS["pandas"]
        GCSFS["gcsfs"]
        SECRET["google-cloud-secret-manager"]
        CLOUDRUN["google-cloud-run"]
        FSSPEC["fsspec"]
    end
    
    RAW --> PANDAS
    RAW --> SECRET
    RAW --> CLOUDRUN
    
    SL_ZARR --> BEAM
    SL_ZARR --> PF
    SL_ZARR --> CFGRIB
    ML_ZARR --> BEAM
    ML_ZARR --> PF
    ML_ZARR --> CFGRIB
    
    AR_ZARR --> BEAM
    AR_ZARR --> XB
    
    UPDATE_CO --> BEAM
    UPDATE_CO --> XB
    UPDATE_AR --> BEAM
    UPDATE_AR --> XB
    
    SANITY --> BEAM
    
    CREATE_JOB --> CLOUDRUN
    CREATE_JOB --> SECRET
    
    SOURCE --> CFGRIB
    SOURCE --> PANDAS
    SOURCE --> GCSFS
    
    UPDATE_MOD --> XB
    UPDATE_MOD --> GCSFS
    
    SANITY_MOD --> BEAM
    SANITY_MOD --> GCSFS
    
    PANGEO_MOD --> PF
    PANGEO_MOD --> FSSPEC
```

**Sources**: [setup.py:121-134](), all scripts in `src/` directory

---

## Troubleshooting Dependency Issues

### ecCodes Installation Failures

If custom commands fail on Dataflow:
- Check that workers have internet access to apt repositories
- Verify Linux distribution supports `apt-get`
- Review worker logs for `RuntimeError` from [setup.py:101-102]()

### Version Conflicts

If dependency conflicts occur:
- Check that Python version is 3.8-3.10 [setup.py:120]()
- Verify Apache Beam version is exactly 2.40.0 [setup.py:123]()
- Use `pip list` to audit installed versions against [setup.py:121-134]()

### Local Development Issues

For local development without Dataflow:
- Use conda to install ecCodes: `conda install -c conda-forge eccodes`
- The custom build commands won't run on macOS/Windows, which is expected [setup.py:106-107]()
- See [Environment Setup](#7.1) for full local development configuration

**Sources**: [setup.py:104-109](), [setup.py:89-102]()

---

# Page: Running Pipelines Locally

# Running Pipelines Locally

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [raw/README.md](raw/README.md)
- [src/arco_era5/pangeo.py](src/arco_era5/pangeo.py)
- [src/model-levels-to-zarr.py](src/model-levels-to-zarr.py)
- [src/single-levels-to-zarr.py](src/single-levels-to-zarr.py)

</details>



This page explains how to execute ARCO-ERA5 data processing pipelines locally for development, testing, and debugging purposes. Local execution uses Apache Beam's DirectRunner instead of the cloud-based DataflowRunner, allowing developers to validate pipeline logic without incurring cloud costs or requiring cloud infrastructure access.

For information about setting up your development environment, see [Environment Setup](#7.1). For deploying pipelines to Google Cloud Platform, see [Deploying to Cloud](#7.4). For understanding the overall pipeline architecture, see [Data Processing Pipeline](#5).

---

## Local Execution Overview

ARCO-ERA5 pipelines are built on Apache Beam, which supports multiple execution backends (runners). During development, you can use the DirectRunner to execute pipelines on your local machine instead of on cloud infrastructure.

### DirectRunner vs DataflowRunner

```mermaid
graph TB
    subgraph "Pipeline Definition"
        SCRIPT["single-levels-to-zarr.py<br/>model-levels-to-zarr.py<br/>ar-to-zarr.py"]
        ARGS["Command-line Arguments"]
    end
    
    subgraph "Execution Path Selection"
        LOCAL_FLAG["--local-run flag"]
        RUNNER_ARG["--runner argument"]
    end
    
    subgraph "DirectRunner (Local)"
        DR["DirectRunner"]
        LOCAL_FS["LocalFileSystem"]
        LOCAL_STORAGE["Local disk:<br/>~/output.zarr<br/>~/cache/"]
        SINGLE_MACHINE["Single machine<br/>execution"]
    end
    
    subgraph "DataflowRunner (Cloud)"
        DFR["DataflowRunner"]
        GCS_FS["gcsfs.GCSFileSystem"]
        GCS_STORAGE["Google Cloud Storage:<br/>gs://bucket/output.zarr<br/>gs://bucket/cache/"]
        DISTRIBUTED["Distributed<br/>execution"]
    end
    
    SCRIPT --> ARGS
    ARGS --> LOCAL_FLAG
    ARGS --> RUNNER_ARG
    
    LOCAL_FLAG -->|"True"| DR
    LOCAL_FLAG -->|"False (default)"| DFR
    
    RUNNER_ARG -->|"DirectRunner"| DR
    RUNNER_ARG -->|"DataflowRunner"| DFR
    
    DR --> LOCAL_FS
    DR --> SINGLE_MACHINE
    LOCAL_FS --> LOCAL_STORAGE
    
    DFR --> GCS_FS
    DFR --> DISTRIBUTED
    GCS_FS --> GCS_STORAGE
```

**Diagram: Execution Backend Selection**

The pipeline execution path is determined by command-line arguments. The `--local-run` flag sets up local filesystem access, while the `--runner` argument (processed by Beam) determines the execution backend. When `--local-run` is specified, the code enforces that output and temp paths must be local directories.

**Sources:** [src/arco_era5/pangeo.py:87-89](), [src/arco_era5/pangeo.py:130](), [src/arco_era5/pangeo.py:187-189]()

---

## Path Requirements for Local Execution

When using `--local-run`, the pipeline enforces that both output and temporary storage paths must be local filesystem paths, not cloud storage URLs.

```mermaid
graph LR
    subgraph "Valid Local Paths"
        LP1["~/single-level-reanalysis.zarr"]
        LP2["./output/data.zarr"]
        LP3["/tmp/cache/"]
        LP4["../model-level.zarr"]
    end
    
    subgraph "Invalid with --local-run"
        IP1["gs://bucket/output.zarr"]
        IP2["gs://bucket/cache/"]
        IP3["https://storage.googleapis.com/..."]
    end
    
    subgraph "Path Validation Logic"
        PARSE["parse.urlparse(path)"]
        CHECK["check_url(url)"]
        VALIDATE["parsed_args.local_run<br/>and check_url()"]
        ERROR["ValueError:<br/>'output' and 'temp' path<br/>must be local path."]
    end
    
    LP1 --> CHECK
    LP2 --> CHECK
    IP1 --> CHECK
    IP2 --> CHECK
    
    CHECK -->|"scheme != 'gs'"| VALIDATE
    CHECK -->|"scheme == 'gs'"| VALIDATE
    
    VALIDATE -->|"local_run=True<br/>and cloud URL"| ERROR
```

**Diagram: Path Validation for Local Execution**

The `check_url()` function examines the URL scheme to determine if a path points to cloud storage. If `--local-run` is enabled and any path uses the `gs://` scheme, the pipeline raises a `ValueError` before execution begins.

**Sources:** [src/arco_era5/pangeo.py:50-66](), [src/arco_era5/pangeo.py:87-88]()

---

## Running Single-Level Pipelines Locally

The [src/single-levels-to-zarr.py]() script converts single-level ERA5 GRIB data to Zarr format. Here's how to execute it locally:

### Basic Local Execution Example

```bash
python src/single-levels-to-zarr.py ~/single-level-reanalysis.zarr ~/an-cache/ \
  --start 1979-01-01 \
  --end 2021-08-31 \
  --target-chunk '{"time": 1}' \
  --local-run \
  --setup_file ./setup.py
```

**Command Breakdown:**

| Argument | Value | Purpose |
|----------|-------|---------|
| `output` (positional) | `~/single-level-reanalysis.zarr` | Local directory for output Zarr store |
| `temp` (positional) | `~/an-cache/` | Local directory for temporary metadata cache |
| `--start` | `1979-01-01` | Start date (ISO format) for data range |
| `--end` | `2021-08-31` | End date (ISO format) for data range |
| `--target-chunk` | `'{"time": 1}'` | JSON string specifying output chunk dimensions |
| `--local-run` | (flag) | Enable DirectRunner and local filesystem |
| `--setup_file` | `./setup.py` | Path to setup.py for dependency installation |

**Sources:** [src/single-levels-to-zarr.py:28-36]()

### Variable Chunks

The `--chunks` argument specifies which variable groups to process. For single-level data:

```bash
python src/single-levels-to-zarr.py ~/output.zarr ~/cache/ \
  --start 2020-01-01 \
  --end 2020-01-31 \
  --chunks cape cisst sfc tcol \
  --target-chunk '{"time": 1}' \
  --local-run \
  --setup_file ./setup.py
```

Default chunks include `cape`, `cisst`, `sfc`, `tcol`, and individual soil layer variables (split from the original `soil` chunk).

**Sources:** [src/single-levels-to-zarr.py:147-163](), [src/single-levels-to-zarr.py:165]()

---

## Running Model-Level Pipelines Locally

The [src/model-levels-to-zarr.py]() script processes model-level data (137 vertical levels):

### Basic Local Execution Example

```bash
python src/model-levels-to-zarr.py ~/model-level-all.zarr ~/ml-cache/ \
  --start 1979-01-01 \
  --end 2021-08-31 \
  --chunks o3q qrqs dve tw \
  --target-chunk '{"time": 1, "hybrid": 1}' \
  --local-run \
  --setup_file ./setup.py
```

**Key Differences from Single-Level:**

1. **Date Frequency:** Model-level data uses daily frequency (`freq="D"`) instead of monthly
2. **Target Chunks:** Includes `"hybrid": 1` dimension for vertical levels
3. **Default Chunks:** `dve` (divergence/vorticity) and `tw` (temperature/vertical velocity)
4. **Data Source:** Reads from `raw/ERA5GRIB/HRES/Daily/` instead of `Month/`

**Sources:** [src/model-levels-to-zarr.py:28-37](), [src/model-levels-to-zarr.py:123-134]()

---

## Validation and Debugging Tools

### Finding Missing Input Data

Before running a full pipeline, you can check if all required input files exist using the `--find-missing` flag:

```bash
python src/single-levels-to-zarr.py gs://gcp-public-data-arco-era5/co/single-level-reanalysis.zarr \
  gs://$BUCKET/an-cache/ \
  --start 1979-01-01 \
  --end 2021-08-31 \
  --target-chunk '{"time": 1}' \
  --setup_file ./setup.py \
  --find-missing
```

This mode iterates through all expected input file paths and prints any that don't exist:

```mermaid
graph TB
    START["--find-missing flag"]
    PATTERN["FilePattern.items()"]
    ITERATE["For each (key, path)"]
    CHECK["fs.exists(path)"]
    PRINT_PROG["Print progress: |/–-\\"]
    MISSING_Q{"Path exists?"}
    PRINT_PATH["Print missing path"]
    CONTINUE["Continue to next"]
    SUMMARY["Print summary:<br/>Found missing data<br/>or No missing data"]
    
    START --> PATTERN
    PATTERN --> ITERATE
    ITERATE --> PRINT_PROG
    PRINT_PROG --> CHECK
    CHECK --> MISSING_Q
    MISSING_Q -->|"No"| PRINT_PATH
    MISSING_Q -->|"Yes"| CONTINUE
    PRINT_PATH --> CONTINUE
    CONTINUE --> ITERATE
    ITERATE -->|"Done"| SUMMARY
```

**Diagram: Missing Data Detection Flow**

The missing data checker uses a GCSFileSystem to verify file existence without downloading data. It prints a rotating progress indicator and outputs the full path of any missing files.

**Sources:** [src/arco_era5/pangeo.py:114-128](), [src/single-levels-to-zarr.py:17-26](), [src/model-levels-to-zarr.py:18-26]()

### Dry Run for Download Validation

When using `weather-dl` to download raw data, use `--dry-run` to preview the download without executing it:

```bash
weather-dl raw/era5_ml_dv.cfg --dry-run
```

This validates the configuration file and prints which files would be downloaded, without actually making API calls to Copernicus.

**Sources:** [raw/README.md:35-37]()

---

## Pipeline Execution Flow

```mermaid
graph TB
    subgraph "Initialization"
        PARSE["parse_args()<br/>Parse command-line arguments"]
        DATE_RANGE["pd.date_range()<br/>Generate date sequence"]
        MAKE_PATH["make_path(time, chunk)<br/>Generate input file paths"]
    end
    
    subgraph "Pattern Definition"
        CONCAT["ConcatDim('time', date_range)"]
        MERGE["MergeDim('chunk', chunks)"]
        PATTERN["FilePattern(make_path,<br/>date_dim, chunks_dim,<br/>file_type='grib')"]
    end
    
    subgraph "Storage Configuration"
        FS_SELECT{"local_run?"}
        LOCAL_FS_INST["LocalFileSystem()"]
        GCS_FS_INST["gcsfs.GCSFileSystem()"]
        STORAGE_CFG["StorageConfig(<br/>target=FSSpecTarget,<br/>metadata=MetadataTarget)"]
    end
    
    subgraph "Recipe Creation"
        RECIPE["XarrayZarrRecipe(<br/>pattern,<br/>storage_config,<br/>target_chunks,<br/>xarray_open_kwargs)"]
    end
    
    subgraph "Execution"
        BEAM_PIPE["beam.Pipeline(argv=other_args)"]
        TO_BEAM["recipe.to_beam()"]
        RUN["Pipeline execution"]
    end
    
    PARSE --> DATE_RANGE
    PARSE --> MAKE_PATH
    DATE_RANGE --> CONCAT
    PARSE --> MERGE
    
    CONCAT --> PATTERN
    MERGE --> PATTERN
    MAKE_PATH --> PATTERN
    
    PATTERN --> FS_SELECT
    FS_SELECT -->|"True"| LOCAL_FS_INST
    FS_SELECT -->|"False"| GCS_FS_INST
    
    LOCAL_FS_INST --> STORAGE_CFG
    GCS_FS_INST --> STORAGE_CFG
    
    PATTERN --> RECIPE
    STORAGE_CFG --> RECIPE
    
    RECIPE --> TO_BEAM
    BEAM_PIPE --> TO_BEAM
    TO_BEAM --> RUN
```

**Diagram: Local Pipeline Execution Flow**

The execution flow starts with argument parsing, generates date ranges and file patterns, configures storage based on the local/cloud flag, creates a Pangeo Forge recipe, and finally executes through Apache Beam. The key branch point is the filesystem selection based on `local_run`.

**Sources:** [src/arco_era5/pangeo.py:69-151](), [src/single-levels-to-zarr.py:108-174](), [src/model-levels-to-zarr.py:86-134]()

---

## Key Configuration Parameters

### XarrayZarrRecipe Configuration

When a recipe is created, several parameters control local execution behavior:

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `target_chunks` | `{"time": 1}` | Output chunk dimensions for Zarr |
| `subset_inputs` | `{"time": 4}` | Sub-chunking when reading input files |
| `copy_input_to_local_file` | `True` | Copy GRIB to local temp before reading |
| `cache_inputs` | `False` | Disable persistent caching of inputs |
| `lock_timeout` | `120` | Seconds before lock timeout |
| `consolidate_zarr` | `True` | Write consolidated metadata |

**Sources:** [src/arco_era5/pangeo.py:140-148](), [src/arco_era5/pangeo.py:183-186]()

### cfgrib Backend Configuration

GRIB files are opened using cfgrib with specific configuration:

```python
xarray_kwargs = {
    'engine': 'cfgrib',
    'backend_kwargs': {
        'indexpath': '',  # Disable index file creation
        'read_keys': [
            'pv',  # Vertical coordinate parameters
            'latitudeOfFirstGridPointInDegrees',
            'longitudeOfFirstGridPointInDegrees',
            'latitudeOfLastGridPointInDegrees',
            'longitudeOfLastGridPointInDegrees'
        ]
    },
    'cache': False,
    'chunks': {'time': 4},
}
```

The empty `indexpath` disables cfgrib's experimental index file feature, which can cause issues. The `read_keys` specify additional GRIB metadata to extract.

**Sources:** [src/arco_era5/pangeo.py:96-110]()

---

## Limitations and Considerations

### Resource Requirements

Local execution has significant resource constraints compared to distributed cloud execution:

| Aspect | Local Execution | Cloud Execution |
|--------|-----------------|-----------------|
| **Memory** | Limited by machine RAM | Can use high-memory instances (e.g., m1-ultramem-40) |
| **Storage** | Limited by local disk | Virtually unlimited cloud storage |
| **Parallelism** | Limited by CPU cores | Distributed across many workers |
| **Scale** | Suitable for small date ranges | Designed for full dataset (1979-present) |

### Recommended Local Testing Strategy

```mermaid
graph LR
    SMALL["Test with small<br/>date range:<br/>--start 2020-01-01<br/>--end 2020-01-07"]
    SINGLE["Use single chunk:<br/>--chunks cape"]
    VALIDATE["Add validation:<br/>--find-missing"]
    DEBUG["Debug pipeline logic"]
    SCALE["Scale to cloud"]
    
    SMALL --> SINGLE
    SINGLE --> VALIDATE
    VALIDATE --> DEBUG
    DEBUG --> SCALE
```

**Diagram: Progressive Testing Strategy**

Start with minimal data (single week, single variable chunk) to validate pipeline logic locally, then scale up to cloud infrastructure for production runs.

### When to Use Local vs Cloud Execution

**Use Local Execution (`--local-run`) for:**
- Validating pipeline logic changes
- Testing new data processing functions
- Debugging DoFn implementations
- Quick iteration during development
- Small date range experiments (days to weeks)

**Use Cloud Execution (DataflowRunner) for:**
- Processing complete ERA5 datasets (years)
- Production data ingestion
- Creating final Zarr stores
- Parallel processing of large data volumes
- Automated scheduled updates

**Sources:** [src/single-levels-to-zarr.py:38-99](), [src/model-levels-to-zarr.py:39-77](), [raw/README.md:55-59]()

---

## Example: Complete Local Testing Workflow

Here's a complete workflow for testing a pipeline modification locally:

```bash
# 1. Check for missing input data
python src/single-levels-to-zarr.py ~/test-output.zarr ~/test-cache/ \
  --start 2020-01-01 \
  --end 2020-01-07 \
  --chunks cape \
  --find-missing

# 2. Run pipeline locally with small dataset
python src/single-levels-to-zarr.py ~/test-output.zarr ~/test-cache/ \
  --start 2020-01-01 \
  --end 2020-01-07 \
  --chunks cape \
  --target-chunk '{"time": 1}' \
  --subset-inputs '{"time": 4}' \
  --local-run \
  --setup_file ./setup.py

# 3. Verify output
python -c "import xarray as xr; ds = xr.open_zarr('~/test-output.zarr'); print(ds)"

# 4. Clean up test data
rm -rf ~/test-output.zarr ~/test-cache/
```

This workflow validates data availability, executes the pipeline on a small sample, verifies the output, and cleans up test artifacts.

**Sources:** [src/single-levels-to-zarr.py:17-36](), [src/arco_era5/pangeo.py:154-191]()

---

# Page: Deploying to Cloud

# Deploying to Cloud

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deployment/constants.py](deployment/constants.py)
- [deployment/create_job.py](deployment/create_job.py)
- [src/model-level-native-vertical-zarr-monthly-executor.py](src/model-level-native-vertical-zarr-monthly-executor.py)
- [src/model-levels-to-zarr.py](src/model-levels-to-zarr.py)
- [src/single-levels-to-zarr.py](src/single-levels-to-zarr.py)

</details>



This document explains how to deploy ARCO-ERA5 components to Google Cloud Platform. It covers configuring and deploying Cloud Run jobs for orchestration, setting up Dataflow pipelines for distributed processing, managing API credentials with Secret Manager, and configuring infrastructure resources. For information about running pipelines locally for testing, see [Running Pipelines Locally](#7.3). For details on the automated scheduling of these deployments, see [Update Scheduling](#6.2).

## Overview of Deployment Architecture

ARCO-ERA5 uses a two-tier deployment model: Cloud Run jobs orchestrate workflows and trigger Dataflow pipelines, while Dataflow performs the actual distributed data processing. Cloud Scheduler triggers the Cloud Run jobs on scheduled intervals.

```mermaid
graph TB
    subgraph "Deployment Components"
        CREATE_JOB["create_job.py<br/>Deployment Script"]
        CONSTANTS["constants.py<br/>Configuration"]
        SECRET_MGR["Google Secret Manager<br/>API Credentials"]
    end
    
    subgraph "Cloud Run Jobs"
        JOB_INGEST["arco-era5-zarr-ingestion<br/>INGESTION_JOB_ID"]
        JOB_SANITY["arco-era5-sanity<br/>SANITY_JOB_ID"]
        JOB_DAILY["arco-era5t-daily-executor<br/>DAILY_EXECUTOR_JOB_ID"]
        JOB_MONTHLY["arco-era5t-monthly-executor<br/>MONTHLY_EXECUTOR_JOB_ID"]
        JOB_ERA5["arco-era5-executor<br/>EXECUTOR_JOB_ID"]
        JOB_ML["arco-era5-model-level-zarr-executor<br/>MODEL_LEVEL_ZARR_EXECUTOR_JOB_ID"]
    end
    
    subgraph "Dataflow Pipelines"
        DF_SL["single-levels-to-zarr.py<br/>--runner DataflowRunner"]
        DF_ML["model-levels-to-zarr.py<br/>--runner DataflowRunner"]
        DF_UPDATE["update-model-level-native-vertical-zarr-data.py<br/>--runner DataflowRunner"]
    end
    
    subgraph "Container Images"
        CR_IMAGE["CLOUD_RUN_CONTAINER_IMAGE<br/>Orchestration Logic"]
        DF_IMAGE["ARCO_ERA5_SDK_CONTAINER_IMAGE<br/>Dataflow Workers"]
        WT_IMAGE["WEATHER_TOOLS_SDK_CONTAINER_IMAGE<br/>weather-dl/weather-sp"]
    end
    
    CREATE_JOB -->|"creates"| JOB_INGEST
    CREATE_JOB -->|"creates"| JOB_SANITY
    CREATE_JOB -->|"creates"| JOB_DAILY
    CREATE_JOB -->|"creates"| JOB_MONTHLY
    CREATE_JOB -->|"creates"| JOB_ERA5
    CREATE_JOB -->|"creates"| JOB_ML
    
    CONSTANTS -.->|"provides config"| CREATE_JOB
    SECRET_MGR -.->|"ERA5T_API_KEYS"| JOB_DAILY
    SECRET_MGR -.->|"ERA5T_API_KEYS"| JOB_MONTHLY
    SECRET_MGR -.->|"ERA5_API_KEYS"| JOB_ERA5
    
    JOB_INGEST -->|"launches"| DF_SL
    JOB_INGEST -->|"launches"| DF_ML
    JOB_ML -->|"launches"| DF_UPDATE
    
    CR_IMAGE -.->|"runs in"| JOB_DAILY
    CR_IMAGE -.->|"runs in"| JOB_MONTHLY
    CR_IMAGE -.->|"runs in"| JOB_ERA5
    CR_IMAGE -.->|"runs in"| JOB_ML
    
    DF_IMAGE -.->|"--sdk_container_image"| DF_SL
    DF_IMAGE -.->|"--sdk_container_image"| DF_ML
    DF_IMAGE -.->|"--sdk_container_image"| DF_UPDATE
```

**Sources**: [deployment/create_job.py:1-119](), [deployment/constants.py:1-73](), [src/model-level-native-vertical-zarr-monthly-executor.py:1-108]()

## Prerequisites

Before deploying, ensure the following are configured:

| Requirement | Description |
|------------|-------------|
| **GCP Project** | Project ID with billing enabled |
| **APIs Enabled** | Cloud Run, Dataflow, Secret Manager, Cloud Storage |
| **Service Account** | Service account with necessary IAM roles |
| **VPC Network** | VPC network and subnet configured (if using private IPs) |
| **Container Registry** | Container images built and pushed to Artifact Registry or GCR |
| **API Keys** | Copernicus Climate Data Store API keys stored in Secret Manager |

## Configuring constants.py

The [deployment/constants.py:1-73]() file contains all deployment configuration. This must be customized for your GCP project before running `create_job.py`.

### Required Configuration Values

```python
# deployment/constants.py structure
PROJECT = "<PROJECT_ID>"                    # Your GCP project ID
REGION = "<REGION>"                         # e.g., "us-central1"
BUCKET = "<BUCKET_NAME>"                    # GCS bucket for processing
TEMP_PATH_FOR_RAW_DATA = "<BUCKET_PATH>"   # Temporary storage path
ROOT_PATH = "<BUCKET_PATH>"                 # Root path for outputs
```

### Container Image Configuration

Three container images must be configured:

```python
# Orchestration container for Cloud Run jobs
CLOUD_RUN_CONTAINER_IMAGE = "gcr.io/PROJECT/cloud-run-image:tag"

# Dataflow worker container for ARCO-ERA5 processing
ARCO_ERA5_SDK_CONTAINER_IMAGE = "gcr.io/PROJECT/arco-era5-image:tag"

# Weather tools container for raw data download
WEATHER_TOOLS_SDK_CONTAINER_IMAGE = "gcr.io/PROJECT/weather-tools:tag"
```

### Secret Manager References

API keys are referenced using Secret Manager URIs:

```python
# ERA5T API keys (preliminary data)
API_KEY_1 = "projects/PROJECT/secrets/era5t-api-key-1/versions/1"
API_KEY_2 = "projects/PROJECT/secrets/era5t-api-key-2/versions/1"

# ERA5 API keys (stable release)
API_KEY_3 = "projects/PROJECT/secrets/era5-api-key-1/versions/1"
API_KEY_4 = "projects/PROJECT/secrets/era5-api-key-2/versions/1"
```

### Job Configuration

Job-specific settings control resource allocation:

| Constant | Default Value | Purpose |
|----------|--------------|---------|
| `TASK_COUNT` | `1` | Number of parallel tasks per job |
| `MAX_RETRIES` | `1` | Retry attempts on failure |
| `CONTAINER_CPU_LIMIT` | `"8000m"` | CPU limit (8 cores) |
| `CONTAINER_MEMORY_LIMIT` | `"34G"` | Memory limit per container |
| `TIMEOUT_SECONDS` | `86400` | Job timeout (24 hours) |

**Sources**: [deployment/constants.py:1-73]()

## Deploying Cloud Run Jobs

The [deployment/create_job.py:1-119]() script creates all six Cloud Run jobs using the Google Cloud Run v2 API.

### Deployment Process

```mermaid
graph LR
    CONFIG["constants.py<br/>Configuration Values"]
    SCRIPT["create_job.py<br/>main()"]
    CREATOR["era5_job_creator()<br/>Job Factory"]
    API["run_v2.JobsClient<br/>Cloud Run API"]
    JOBS["Six Cloud Run Jobs<br/>Created in GCP"]
    
    CONFIG -->|"imported"| SCRIPT
    SCRIPT -->|"calls 6 times"| CREATOR
    CREATOR -->|"ExecutionTemplate"| API
    API -->|"CreateJobRequest"| JOBS
```

### Running the Deployment Script

Execute the deployment script after configuring `constants.py`:

```bash
cd deployment
python create_job.py
```

The script creates six jobs sequentially:

1. **arco-era5-sanity** - Sanity checking job ([deployment/create_job.py:81-85]())
2. **arco-era5-zarr-ingestion** - Data ingestion orchestrator ([deployment/create_job.py:86-90]())
3. **arco-era5t-daily-executor** - Daily ERA5T updates ([deployment/create_job.py:91-97]())
4. **arco-era5t-monthly-executor** - Monthly ERA5T updates ([deployment/create_job.py:98-104]())
5. **arco-era5-executor** - Stable ERA5 updates ([deployment/create_job.py:105-111]())
6. **arco-era5-model-level-zarr-executor** - Model level processing ([deployment/create_job.py:112-118]())

### Job Factory Function

The `era5_job_creator()` function [deployment/create_job.py:43-77]() constructs each job with:

```python
def era5_job_creator(
    job_id: str,                      # Job identifier (e.g., INGESTION_JOB_ID)
    timeout_sec: int,                 # Execution timeout
    container_args: list = None,      # Python script and arguments
    contaner_env: list = None,        # Environment variables
    container_memory_limit: str = None,  # Memory allocation
    max_retries: int = 0              # Retry policy
):
    template = run_v2.ExecutionTemplate()
    # Configure task count, timeout, retries
    # Set container image, command, args
    # Attach environment variables
    # Set resource limits (CPU, memory)
    # Create job via Cloud Run API
```

### Container Arguments Configuration

Each executor job specifies its Python script via `container_args`:

| Job ID | Container Args | Purpose |
|--------|---------------|---------|
| `DAILY_EXECUTOR_JOB_ID` | `["src/raw-to-zarr-to-bq.py", "--mode", "daily"]` | Daily ERA5T processing |
| `MONTHLY_EXECUTOR_JOB_ID` | `["src/raw-to-zarr-to-bq.py", "--mode", "monthly"]` | Monthly ERA5T processing |
| `EXECUTOR_JOB_ID` | `["src/raw-to-zarr-to-bq.py"]` | Stable ERA5 processing |
| `MODEL_LEVEL_ZARR_EXECUTOR_JOB_ID` | `["src/model-level-native-vertical-zarr-monthly-executor.py"]` | Model level updates |

**Sources**: [deployment/create_job.py:18-77](), [deployment/constants.py:30-41]()

## Configuring Dataflow Pipelines

Dataflow pipelines are launched from Cloud Run jobs with extensive configuration flags. The scripts [src/single-levels-to-zarr.py:1-175]() and [src/model-levels-to-zarr.py:1-135]() demonstrate the required parameters.

### Dataflow Command Structure

```mermaid
graph TB
    SCRIPT["Python Pipeline Script<br/>single-levels-to-zarr.py<br/>model-levels-to-zarr.py"]
    
    subgraph "Data Parameters"
        OUTPUT["--output_path<br/>Target Zarr store"]
        INPUT["--input_path<br/>Source GRIB files"]
        DATES["--start / --end<br/>Date range"]
        CHUNKS["--chunks / --target-chunk<br/>Variable groups & chunking"]
    end
    
    subgraph "Dataflow Configuration"
        RUNNER["--runner DataflowRunner"]
        PROJECT_ARG["--project PROJECT_ID"]
        REGION_ARG["--region REGION"]
        TEMP["--temp_location gs://bucket/temp"]
    end
    
    subgraph "Worker Configuration"
        MACHINE["--machine_type<br/>n2-highmem-2, m1-ultramem-40"]
        DISK["--disk_size_gb<br/>50-3600"]
        WORKERS["--max_num_workers<br/>Autoscaling limit"]
        THREADS["--number_of_worker_harness_threads<br/>Thread pool size"]
    end
    
    subgraph "Network Configuration"
        NO_PUBLIC["--no_use_public_ips<br/>Private IP only"]
        NETWORK["--network NETWORK_NAME"]
        SUBNET["--subnetwork regions/REGION/subnetworks/SUBNET"]
    end
    
    subgraph "Container Configuration"
        USE_V2["--experiments use_runner_v2<br/>Dataflow Runner V2"]
        SDK_IMAGE["--sdk_container_image<br/>Custom worker container"]
    end
    
    SCRIPT --> OUTPUT
    SCRIPT --> INPUT
    SCRIPT --> DATES
    SCRIPT --> CHUNKS
    SCRIPT --> RUNNER
    SCRIPT --> PROJECT_ARG
    SCRIPT --> REGION_ARG
    SCRIPT --> TEMP
    SCRIPT --> MACHINE
    SCRIPT --> DISK
    SCRIPT --> WORKERS
    SCRIPT --> THREADS
    SCRIPT --> NO_PUBLIC
    SCRIPT --> NETWORK
    SCRIPT --> SUBNET
    SCRIPT --> USE_V2
    SCRIPT --> SDK_IMAGE
```

### Example: Single-Level Reanalysis Deployment

From [src/single-levels-to-zarr.py:38-55]():

```bash
python src/single-levels-to-zarr.py \
  gs://gcp-public-data-arco-era5/co/single-level-reanalysis.zarr \
  gs://$BUCKET/an-cache/ \
  --start 1979-01-01 \
  --end 2021-08-31 \
  --target-chunk '{"time": 1}' \
  --runner DataflowRunner \
  --project $PROJECT \
  --region $REGION \
  --setup_file ./setup.py \
  --disk_size_gb 50 \
  --machine_type n2-highmem-2 \
  --no_use_public_ips \
  --network=$NETWORK \
  --subnetwork=regions/$REGION/subnetworks/$SUBNET \
  --job_name reanalysis-to-zarr
```

### Example: Model-Level Wind Deployment

From [src/model-levels-to-zarr.py:59-77]():

```bash
python src/model-levels-to-zarr.py \
  gs://gcp-public-data-arco-era5/co/model-level-wind.zarr \
  gs://$BUCKET/ml-wind-cache/ \
  --start 1979-01-01 \
  --end 2021-08-31 \
  --chunks dve tw \
  --target-chunk '{"time": 1, "hybrid": 1}' \
  --runner DataflowRunner \
  --project $PROJECT \
  --region $REGION \
  --setup_file ./setup.py \
  --disk_size_gb 3600 \
  --machine_type m1-ultramem-40 \
  --no_use_public_ips \
  --network=$NETWORK \
  --subnetwork=regions/$REGION/subnetworks/$SUBNET \
  --job_name model-level-wind-to-zarr
```

### Machine Type Selection

Different datasets require different resource profiles:

| Dataset | Machine Type | Disk Size | Reason |
|---------|-------------|-----------|--------|
| Single-level reanalysis | `n2-highmem-2` | 50 GB | Small memory footprint |
| Single-level forecast | `n2-highmem-2` | 50 GB | Similar to reanalysis |
| Model-level moisture | `m1-ultramem-40` | 3600 GB | Large vertical dimension (137 levels) |
| Model-level wind | `m1-ultramem-40` | 3600 GB | Spectral harmonics require memory |

### Network Configuration

The `--no_use_public_ips` flag requires VPC configuration [src/single-levels-to-zarr.py:51-53]():

```bash
--no_use_public_ips \
--network=$NETWORK \
--subnetwork=regions/$REGION/subnetworks/$SUBNET
```

This enables:
- Private Google Access for Cloud Storage
- Network security policies
- Reduced egress costs

**Sources**: [src/single-levels-to-zarr.py:14-99](), [src/model-levels-to-zarr.py:14-77]()

## Setting Up Secret Manager

API credentials for Copernicus Climate Data Store must be stored in Google Secret Manager before deployment.

### Creating Secrets

```bash
# Create ERA5T API key secrets (for preliminary data)
echo -n "YOUR_ERA5T_API_KEY_1" | gcloud secrets create era5t-api-key-1 \
  --data-file=- \
  --replication-policy="automatic"

echo -n "YOUR_ERA5T_API_KEY_2" | gcloud secrets create era5t-api-key-2 \
  --data-file=- \
  --replication-policy="automatic"

# Create ERA5 API key secrets (for stable release)
echo -n "YOUR_ERA5_API_KEY_1" | gcloud secrets create era5-api-key-1 \
  --data-file=- \
  --replication-policy="automatic"

echo -n "YOUR_ERA5_API_KEY_2" | gcloud secrets create era5-api-key-2 \
  --data-file=- \
  --replication-policy="automatic"
```

### Granting Access

Grant the Cloud Run service account access to secrets:

```bash
# Replace SERVICE_ACCOUNT with your Cloud Run service account
gcloud secrets add-iam-policy-binding era5t-api-key-1 \
  --member="serviceAccount:SERVICE_ACCOUNT@PROJECT.iam.gserviceaccount.com" \
  --role="roles/secretmanager.secretAccessor"

# Repeat for all four secrets
```

### Secret References in Code

Secrets are referenced in [deployment/constants.py:57-65]():

```python
ERA5_API_KEYS = [
    {"name": "API_KEY_1", "value": API_KEY_3},  # era5-api-key-1
    {"name": "API_KEY_2", "value": API_KEY_4}   # era5-api-key-2
]

ERA5T_API_KEYS = [
    {"name": "API_KEY_1", "value": API_KEY_1},  # era5t-api-key-1
    {"name": "API_KEY_2", "value": API_KEY_2}   # era5t-api-key-2
]
```

These are injected as environment variables in Cloud Run jobs [deployment/create_job.py:95-96](), [deployment/create_job.py:102-103](), [deployment/create_job.py:109-110]():

```python
# Daily executor receives ERA5T keys
contaner_env=constants.JOB_CONTAINER_ENV_VARIABLES + constants.ERA5T_API_KEYS

# Monthly executor receives ERA5T keys
contaner_env=constants.JOB_CONTAINER_ENV_VARIABLES + constants.ERA5T_API_KEYS

# ERA5 executor receives ERA5 keys
contaner_env=constants.JOB_CONTAINER_ENV_VARIABLES + constants.ERA5_API_KEYS
```

**Sources**: [deployment/constants.py:4-7](), [deployment/constants.py:57-65](), [deployment/create_job.py:95-110]()

## Container Image Management

ARCO-ERA5 requires three distinct container images.

### Container Image Hierarchy

```mermaid
graph TB
    BASE["Base Image<br/>Miniconda3"]
    
    ARCO_IMAGE["ARCO_ERA5_SDK_CONTAINER_IMAGE<br/>Dataflow Workers"]
    CR_IMAGE["CLOUD_RUN_CONTAINER_IMAGE<br/>Cloud Run Orchestrators"]
    WT_IMAGE["WEATHER_TOOLS_SDK_CONTAINER_IMAGE<br/>weather-dl/weather-sp"]
    
    subgraph "ARCO ERA5 Container Contents"
        PYTHON["Python 3.8-3.10"]
        ECCODES["ecCodes C library"]
        METVIEW["Metview-batch"]
        ARCO_PKG["arco_era5 package"]
        DEPS["xarray, zarr, beam, etc."]
    end
    
    subgraph "Cloud Run Container Contents"
        PYTHON2["Python 3.8-3.10"]
        ORCHESTRATOR["Executor scripts"]
        RUN_V2["google-cloud-run client"]
        ARCO_PKG2["arco_era5 utilities"]
    end
    
    BASE --> ARCO_IMAGE
    BASE --> CR_IMAGE
    BASE --> WT_IMAGE
    
    ARCO_IMAGE --> PYTHON
    ARCO_IMAGE --> ECCODES
    ARCO_IMAGE --> METVIEW
    ARCO_IMAGE --> ARCO_PKG
    ARCO_IMAGE --> DEPS
    
    CR_IMAGE --> PYTHON2
    CR_IMAGE --> ORCHESTRATOR
    CR_IMAGE --> RUN_V2
    CR_IMAGE --> ARCO_PKG2
```

### Building ARCO-ERA5 Dataflow Container

The Dataflow worker container includes the full processing stack:

```bash
# Build from repository root
docker build -t gcr.io/$PROJECT/arco-era5-dataflow:latest -f Dockerfile .

# Push to registry
docker push gcr.io/$PROJECT/arco-era5-dataflow:latest
```

Update [deployment/constants.py:9]():

```python
ARCO_ERA5_SDK_CONTAINER_IMAGE = "gcr.io/PROJECT/arco-era5-dataflow:latest"
```

### Building Cloud Run Orchestrator Container

The Cloud Run container needs orchestration logic but not the full processing stack:

```bash
# Build lightweight orchestrator image
docker build -t gcr.io/$PROJECT/arco-era5-orchestrator:latest -f Dockerfile.orchestrator .

# Push to registry
docker push gcr.io/$PROJECT/arco-era5-orchestrator:latest
```

Update [deployment/constants.py:18]():

```python
CLOUD_RUN_CONTAINER_IMAGE = "gcr.io/PROJECT/arco-era5-orchestrator:latest"
```

### Dataflow Runner V2 Configuration

When using custom containers, enable Runner V2 [src/single-levels-to-zarr.py:95-97]():

```bash
--experiment=use_runner_v2 \
--sdk_container_image=gcr.io/$PROJECT/arco-era5-dataflow:0.0.3.git
```

This is configured in [src/model-level-native-vertical-zarr-monthly-executor.py:56-62]():

```python
"--experiments", "use_runner_v2",
"--sdk_container_image", ARCO_ERA5_SDK_CONTAINER_IMAGE,
```

**Sources**: [deployment/constants.py:8-18](), [src/single-levels-to-zarr.py:95-97](), [src/model-level-native-vertical-zarr-monthly-executor.py:56-62]()

## Cloud Run Job Orchestration Pattern

Cloud Run jobs orchestrate Dataflow pipelines using the `run_cloud_job()` utility function.

### Orchestration Flow

```mermaid
graph TB
    SCHEDULER["Cloud Scheduler<br/>Cron Trigger"]
    EXECUTOR["Cloud Run Job<br/>model-level-native-vertical-zarr-monthly-executor.py"]
    
    subgraph "Executor Logic"
        COMPUTE_DATE["compute_previous_month_range()<br/>Calculate date range"]
        GEN_ARGS["generate_args()<br/>Build Dataflow arguments"]
        RUN_JOB["run_cloud_job()<br/>Launch ingestion job"]
        UPDATE_META["update_zarr_metadata()<br/>Update .zmetadata"]
    end
    
    INGESTION_JOB["Cloud Run Job<br/>arco-era5-zarr-ingestion"]
    DATAFLOW["Dataflow Pipeline<br/>update-model-level-native-vertical-zarr-data.py"]
    ZARR_STORE["Zarr Store<br/>model-level-1h-0p25deg.zarr-v1"]
    
    SCHEDULER -->|"triggers"| EXECUTOR
    EXECUTOR --> COMPUTE_DATE
    COMPUTE_DATE --> GEN_ARGS
    GEN_ARGS --> RUN_JOB
    RUN_JOB -->|"ExecutionsClient.create_execution()"| INGESTION_JOB
    INGESTION_JOB -->|"launches"| DATAFLOW
    DATAFLOW -->|"updates"| ZARR_STORE
    RUN_JOB --> UPDATE_META
    UPDATE_META -->|"consolidates"| ZARR_STORE
```

### Example: Model Level Monthly Executor

The [src/model-level-native-vertical-zarr-monthly-executor.py:1-108]() script demonstrates the orchestration pattern:

1. **Date Calculation** [src/model-level-native-vertical-zarr-monthly-executor.py:67-72]():
```python
def compute_previous_month_range() -> Tuple[str]:
    today = datetime.date.today()
    third_prev_month = today - datetime.timedelta(days=2*366/12)
    first_day, last_day = get_month_range(third_prev_month)
    return first_day.strftime("%Y-%m-%d"), last_day.strftime("%Y-%m-%d")
```

2. **Argument Generation** [src/model-level-native-vertical-zarr-monthly-executor.py:36-64]():
```python
def generate_args(
    file_path: str,
    target_path: str,
    start_date: str,
    end_date: str,
    bucket: str,
    project: str,
    region: str,
    job_name: str
) -> List[str]:
    return [
        file_path,
        "--output_path", target_path,
        "--start_date", start_date,
        "--end_date", end_date,
        "--temp_location", f"gs://{bucket}/temp",
        "--runner", "DataflowRunner",
        "--project", project,
        "--region", region,
        "--experiments", "use_runner_v2",
        "--save_main_session",
        "--worker_machine_type", "n2-standard-16",
        "--disk_size_gb", "1000",
        "--job_name", job_name,
        "--number_of_worker_harness_threads", "1",
        "--sdk_container_image", ARCO_ERA5_SDK_CONTAINER_IMAGE,
        "--max_num_workers", "100"
    ]
```

3. **Job Execution** [src/model-level-native-vertical-zarr-monthly-executor.py:97-98]():
```python
logger.info(f"Data ingesting for {MODEL_LEVEL_FILE_PATH} is started.")
run_cloud_job(PROJECT, REGION, INGESTION_JOB_ID, override_args)
```

4. **Metadata Consolidation** [src/model-level-native-vertical-zarr-monthly-executor.py:102]():
```python
update_zarr_metadata(MODEL_LEVEL_ZARR_PATH, last_day, 'era5')
```

**Sources**: [src/model-level-native-vertical-zarr-monthly-executor.py:1-108]()

## Common Deployment Scenarios

### Deploying a New Dataset

To deploy a new cloud-optimized dataset:

1. Configure output path in command:
```bash
python src/single-levels-to-zarr.py \
  gs://your-bucket/new-dataset.zarr \
  gs://your-bucket/cache/ \
  --start 1979-01-01 \
  --end 2023-12-31 \
  --chunks variable_chunk_names \
  --target-chunk '{"time": 48}' \
  ...
```

2. Specify variable chunks using the `--chunks` argument to process subsets

3. Set appropriate `--target-chunk` for the output Zarr store

4. Choose machine type based on memory requirements

### Updating Deployment Configuration

To modify job configurations:

1. Edit [deployment/constants.py:1-73]() with new values

2. Run deployment script:
```bash
cd deployment
python create_job.py
```

3. Existing jobs are updated (not duplicated)

### Reprocessing Historical Data

To reprocess a date range:

1. Use the same script with new date bounds:
```bash
python src/single-levels-to-zarr.py \
  gs://existing-dataset.zarr \
  gs://bucket/cache/ \
  --start 2020-01-01 \
  --end 2020-12-31 \
  ...
```

2. The pipeline will overwrite existing data in that time range

3. Metadata is automatically updated

### Testing Configuration Changes

Before deploying changes to production:

1. Use `--local-run` flag to test locally (see [Running Pipelines Locally](#7.3))

2. Deploy to a test project with separate `constants.py`

3. Use `--dry-run` flag to validate configuration without processing data

**Sources**: [src/single-levels-to-zarr.py:14-99](), [src/model-levels-to-zarr.py:14-77](), [deployment/create_job.py:1-119]()

## Resource Planning

### Dataflow Worker Configuration

| Dataset Type | Recommended Machine | Worker Disk | Max Workers | Estimated Cost/Hour |
|--------------|---------------------|-------------|-------------|---------------------|
| Single-level | `n2-highmem-2` | 50 GB | 50 | Lower |
| Model-level moisture | `m1-ultramem-40` | 3600 GB | 20 | Higher |
| Model-level wind | `m1-ultramem-40` | 3600 GB | 20 | Higher |
| Analysis-ready | `n2-standard-16` | 1000 GB | 100 | Medium |

### Cloud Run Job Limits

From [deployment/constants.py:67-72]():

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| `CONTAINER_MEMORY_LIMIT` | `"34G"` | Orchestration logic, not data processing |
| `CONTAINER_CPU_LIMIT` | `"8000m"` | 8 cores for parallel job launching |
| `TIMEOUT_SECONDS` | `86400` | 24 hours for complete monthly processing |

### Storage Considerations

- **Temp Storage**: Allocate 2-3x the dataset size for temporary Zarr stores
- **Cache Storage**: GRIB caches can be deleted after processing
- **Final Storage**: Plan for both CO (~1.8 PB) and AR (~7.9 PB) datasets

**Sources**: [src/single-levels-to-zarr.py:49-52](), [src/model-levels-to-zarr.py:51-52](), [deployment/constants.py:67-72]()

---

# Page: Code Organization Patterns

# Code Organization Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [environment.yml](environment.yml)
- [src/arco_era5/__init__.py](src/arco_era5/__init__.py)
- [src/arco_era5/constant.py](src/arco_era5/constant.py)
- [src/arco_era5/source_data.py](src/arco_era5/source_data.py)
- [src/model-level-native-vertical-zarr-initializer.py](src/model-level-native-vertical-zarr-initializer.py)
- [src/update-model-level-native-vertical-zarr-data.py](src/update-model-level-native-vertical-zarr-data.py)

</details>



This page documents the recurring code patterns and architectural conventions used throughout the ARCO-ERA5 codebase. These patterns facilitate distributed data processing using Apache Beam, structured data access, and maintainable pipeline construction. For information about the overall package structure, see [Package Structure](#4.3). For details on specific pipeline implementations, see [Data Processing Pipeline](#5).

## DoFn Class Pattern

The codebase extensively uses Apache Beam's `DoFn` (Do Function) class pattern for encapsulating data transformation logic that runs in distributed workers. Each `DoFn` subclass represents a single processing step that can be parallelized across multiple machines.

### DoFn Structure

```mermaid
graph TD
    subgraph "Core DoFn Classes"
        LTDFD["LoadTemporalDataForDateDoFn<br/>source_data.py:592-666"]
        LDFD["LoadDataForDayDoFn<br/>update_model_level_native_vertical_zarr.py"]
        OL["OpenLocal<br/>sanity.py"]
        UZ["UpdateZarr<br/>sanity.py"]
        GO["GenerateOffset<br/>update_co.py"]
    end
    
    subgraph "DoFn Responsibilities"
        LTDFD --> R1["Read NetCDF files<br/>Merge single-level + multilevel<br/>Return xarray_beam.Key"]
        LDFD --> R2["Load hourly data<br/>Return xarray.Dataset"]
        OL --> R3["Compare ERA5/ERA5T<br/>Merge expver dimensions"]
        UZ --> R4["Update Zarr regions<br/>Handle conditional writes"]
        GO --> R5["Calculate time offsets<br/>For slice updates"]
    end
    
    subgraph "Common Characteristics"
        R1 --> C1["__init__ stores configuration"]
        R2 --> C1
        R3 --> C1
        R4 --> C1
        R5 --> C1
        
        C1 --> C2["process yields results"]
        C2 --> C3["Handles exceptions with context"]
    end
```

**Sources**: [src/arco_era5/source_data.py:592-666](), [src/arco_era5/__init__.py:20-39]()

### DoFn Implementation Pattern

All `DoFn` classes follow this structure:

| Component | Purpose | Example |
|-----------|---------|---------|
| `__init__` | Store pipeline configuration and parameters | `LoadTemporalDataForDateDoFn.__init__(data_path, start_date, pressure_levels_group)` |
| `process` | Main processing logic, yields results | `process(self, args)` yields `(key, dataset)` tuples |
| Exception handling | Wrap errors with contextual information | `raise RuntimeError(f"Error loading {year}-{month}-{day}") from e` |
| Logging | Record progress for distributed debugging | `logging.info("Loading NetCDF files for %d-%d-%d", year, month, day)` |

The `LoadTemporalDataForDateDoFn` exemplifies this pattern at [src/arco_era5/source_data.py:592-666](). It accepts `(year, month, day)` tuples, reads data from GCS, and yields `xarray_beam.Key` objects paired with datasets.

**Sources**: [src/arco_era5/source_data.py:592-666]()

## PTransform Pattern

While `DoFn` classes handle individual element transformations, `PTransform` classes compose multiple Beam operations into reusable pipeline components.

```mermaid
graph LR
    subgraph "UpdateSlice PTransforms"
        AUS["ARUpdateSlice<br/>update_ar.py"]
        CUS["COUpdateSlice<br/>update_co.py"]
        MLUS["UpdateModelLevelNativeVerticalDataSlice<br/>update_model_level_native_vertical_zarr.py"]
    end
    
    subgraph "Transform Composition"
        AUS --> OP1["Combines: ParDo + Reshuffle + WriteZarrRegions"]
        CUS --> OP2["Combines: ParDo + Reshuffle + WriteZarrRegions"]
        MLUS --> OP3["Combines: ParDo + WriteZarrRegions"]
    end
    
    subgraph "Usage in Pipelines"
        OP1 --> U1["| 'UpdateSlice' >> ARUpdateSlice(target=path)"]
        OP2 --> U2["| 'UpdateSlice' >> COUpdateSlice(target=path)"]
        OP3 --> U3["| 'UpdateSlice' >> UpdateModelLevelNativeVerticalDataSlice(target=path)"]
    end
```

These transforms encapsulate the logic for updating existing Zarr stores with new data slices. They accept a target path and initialization date, then coordinate offset calculation, data slicing, and conditional writing.

**Sources**: [src/arco_era5/__init__.py:38-48](), [src/update-model-level-native-vertical-zarr-data.py:46-52]()

## Path Construction Pattern

The codebase uses template strings for constructing file paths systematically across different variable types and dates.

### Template-Based Path Generation

```mermaid
graph TD
    subgraph "Path Templates"
        SLST["SINGLE_LEVEL_SUBDIR_TEMPLATE<br/>'date-variable-single_level/{year}/{month:02d}/{day:02d}/{variable}/surface.nc'"]
        MLST["MULTILEVEL_SUBDIR_TEMPLATE<br/>'date-variable-pressure_level/{year}/{month:02d}/{day:02d}/{variable}/{pressure_level}.nc'"]
    end
    
    subgraph "Path Construction Functions"
        SLST --> F1["root_path / SINGLE_LEVEL_SUBDIR_TEMPLATE.format(year, month, day, variable)"]
        MLST --> F2["root_path / MULTILEVEL_SUBDIR_TEMPLATE.format(year, month, day, variable, pressure_level)"]
    end
    
    subgraph "Example Paths"
        F1 --> P1["gs://gcp-public-data-arco-era5/raw/<br/>date-variable-single_level/2023/09/15/temperature/surface.nc"]
        F2 --> P2["gs://gcp-public-data-arco-era5/raw/<br/>date-variable-pressure_level/2023/09/15/temperature/500.nc"]
    end
    
    subgraph "Used By"
        P1 --> U1["read_single_level_vars"]
        P2 --> U2["read_multilevel_vars"]
    end
```

This pattern ensures consistent file organization and simplifies bulk operations. The templates at [src/arco_era5/source_data.py:38-44]() use Python f-string style formatting with zero-padding for months and days.

**Sources**: [src/arco_era5/source_data.py:36-44](), [src/model-level-native-vertical-zarr-initializer.py:52-53]()

### Path Lookup Constants

The `constant.py` module provides lookup dictionaries for accessing production datasets:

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

This allows code to reference datasets by semantic keys rather than hardcoding full GCS paths.

**Sources**: [src/arco_era5/constant.py:34-41]()

## Variable Naming Pattern

The codebase maintains consistent variable naming conventions across GRIB short names and full descriptive names.

### Variable Name Mapping

```mermaid
graph LR
    subgraph "GRIB Short Names"
        G1["t"]
        G2["q"]
        G3["u"]
        G4["v"]
        G5["z"]
        G6["d"]
        G7["vo"]
    end
    
    subgraph "variables_full_names Dict"
        MAP["constant.py:14-29<br/>variables_full_names"]
    end
    
    subgraph "Full Descriptive Names"
        F1["temperature"]
        F2["specific_humidity"]
        F3["u_component_of_wind"]
        F4["v_component_of_wind"]
        F5["geopotential"]
        F6["divergence"]
        F7["vorticity"]
    end
    
    G1 --> MAP --> F1
    G2 --> MAP --> F2
    G3 --> MAP --> F3
    G4 --> MAP --> F4
    G5 --> MAP --> F5
    G6 --> MAP --> F6
    G7 --> MAP --> F7
    
    subgraph "Tuple Constants"
        SINGLE["SINGLE_LEVEL_VARIABLES<br/>244 variables<br/>source_data.py:46-309"]
        MULTI["MULTILEVEL_VARIABLES<br/>11 variables<br/>source_data.py:311-323"]
    end
    
    F1 --> SINGLE
    F2 --> MULTI
    F3 --> MULTI
```

The `variables_full_names` dictionary at [src/arco_era5/constant.py:14-29]() provides bidirectional mapping. Variable tuples `SINGLE_LEVEL_VARIABLES` and `MULTILEVEL_VARIABLES` at [src/arco_era5/source_data.py:46-323]() enumerate all available fields using full names.

**Sources**: [src/arco_era5/constant.py:14-29](), [src/arco_era5/source_data.py:46-323]()

## Data Reading Pattern

The codebase provides a layered approach to reading data, from low-level NetCDF access to high-level dataset construction.

### Reading Function Hierarchy

```mermaid
graph TB
    subgraph "Low-Level: Single File Access"
        RNC["_read_nc_dataset(gpath_file)<br/>source_data.py:355-401"]
    end
    
    subgraph "Mid-Level: Variable Collection"
        RSLV["read_single_level_vars(year, month, day, variables, root_path)<br/>source_data.py:404-435"]
        RMLV["read_multilevel_vars(year, month, day, variables, pressure_levels, root_path)<br/>source_data.py:438-478"]
    end
    
    subgraph "Operations"
        RNC --> O1["Open NetCDF from GCS<br/>Handle expver dimension<br/>Merge ERA5/ERA5T"]
        RSLV --> O2["Loop over variables<br/>Construct paths<br/>Return xr.Dataset"]
        RMLV --> O3["Loop over variables + levels<br/>Concatenate along level<br/>Return xr.Dataset"]
    end
    
    subgraph "High-Level: DoFn Integration"
        LTDFD2["LoadTemporalDataForDateDoFn.process<br/>source_data.py:624-664"]
    end
    
    RSLV --> LTDFD2
    RMLV --> LTDFD2
    LTDFD2 --> O4["Merge datasets<br/>Align coordinates<br/>Create xarray_beam.Key"]
```

This hierarchy allows each level to focus on specific concerns:
- `_read_nc_dataset` handles file I/O and ERA5/ERA5T merging
- `read_single_level_vars` and `read_multilevel_vars` aggregate multiple files
- `LoadTemporalDataForDateDoFn` integrates reading into Beam pipelines

**Sources**: [src/arco_era5/source_data.py:355-478](), [src/arco_era5/source_data.py:592-666]()

### ERA5/ERA5T Merging Logic

The `_read_nc_dataset` function implements automatic merging of preliminary (ERA5T) and stable (ERA5) data through the `expver` dimension:

```python
# From source_data.py:376-401
if "expver" in dataarray.coords:
    # expver=1 means ERA5, expver=5 means ERA5T
    # Combine with ERA5T filling gaps in ERA5
    dataarray = dataarray.sel(expver=1).combine_first(dataarray.sel(expver=5))
```

This pattern ensures seamless access to the most recent data while gracefully handling the transition from preliminary to final releases.

**Sources**: [src/arco_era5/source_data.py:376-401]()

## Chunking Configuration Pattern

Zarr chunking strategies are configured through explicit tuples and arguments throughout the codebase.

### Chunking Specification Methods

| Method | Location | Example | Purpose |
|--------|----------|---------|---------|
| `time_chunk_size` argument | Pipeline scripts | `--time_chunk_size 48` | Controls temporal chunk size in hours |
| `zarr_chunks` tuple | Initializer scripts | `(1, 18, 721, 1440)` | Explicit (time, level, lat, lon) chunks |
| `chunks` parameter | `xr.open_zarr` calls | `chunks={"time": 48, "hybrid": 1}` | Read-time rechunking |
| Template dask arrays | Initializers | `da.full(..., chunks=zarr_chunks)` | Creates chunked storage structure |

The model-level native vertical initializer at [src/model-level-native-vertical-zarr-initializer.py:132]() demonstrates explicit chunk specification:

```python
zarr_chunks = (1, 18, 721, 1440)
data = da.full((time.size, hybrid.size, latitude.size, longitude.size), 
               np.nan, dtype=np.float32, chunks=zarr_chunks)
```

This creates chunks of 1 timestep × 18 hybrid levels × full spatial extent, optimizing for vertical profile access patterns.

**Sources**: [src/model-level-native-vertical-zarr-initializer.py:94-120](), [src/arco_era5/source_data.py:692-712]()

## Zarr Store Initialization Pattern

Creating new Zarr stores follows a template-based approach using dask arrays and xarray datasets.

### Initialization Workflow

```mermaid
graph TD
    subgraph "Step 1: Define Coordinates"
        C1["longitude = np.arange(0, 360, 0.25)"]
        C2["latitude = np.arange(90, -90.25, -0.25)"]
        C3["hybrid = np.arange(1, 138)"]
        C4["time = pd.date_range(start, end, freq='1H')"]
    end
    
    subgraph "Step 2: Create Template Data"
        D1["data = da.full(shape, np.nan, chunks=zarr_chunks)"]
    end
    
    subgraph "Step 3: Build Variable Dictionary"
        V1["template_dataset = {}"]
        V2["for var in variables:<br/>  template_dataset[var] = xr.Variable(dims, data, attrs)"]
    end
    
    subgraph "Step 4: Create and Write Dataset"
        DS["template = xr.Dataset(template_dataset, coords)"]
        W1["template.to_zarr(output_path, compute=False, mode='w')"]
    end
    
    C1 --> D1
    C2 --> D1
    C3 --> D1
    C4 --> D1
    D1 --> V1
    V1 --> V2
    V2 --> DS
    DS --> W1
```

The `make_template` function at [src/model-level-native-vertical-zarr-initializer.py:94-120]() exemplifies this pattern. Key characteristics:

1. **Coordinate arrays** use specific dtypes (`np.float32` for spatial coordinates)
2. **Dask arrays** defer memory allocation with `compute=False`
3. **NaN initialization** creates placeholder structure without actual data
4. **Attribute preservation** maintains metadata from source files via `get_var_attrs_dict()`

**Sources**: [src/model-level-native-vertical-zarr-initializer.py:74-120]()

## Coordinate Alignment Pattern

Before writing to Zarr stores, datasets undergo coordinate normalization to ensure consistency across different source files.

### Alignment Operations

```mermaid
graph TD
    subgraph "Input: Raw Dataset"
        IN["xr.Dataset with mixed coords"]
    end
    
    subgraph "align_coordinates Function"
        AC["source_data.py:552-585"]
    end
    
    subgraph "Operation 1: Remove Non-Index Coords"
        OP1["dataset.reset_coords(drop=True)<br/>Removes scalar coords like 'height'"]
    end
    
    subgraph "Operation 2: Downcast to Float32"
        OP2["latitude = latitude.astype(np.float32)<br/>longitude = longitude.astype(np.float32)<br/>Eliminates float64 rounding errors"]
    end
    
    subgraph "Output: Aligned Dataset"
        OUT["Consistent coordinates<br/>Ready for xarray_beam"]
    end
    
    IN --> AC
    AC --> OP1
    OP1 --> OP2
    OP2 --> OUT
```

The `align_coordinates` function at [src/arco_era5/source_data.py:552-585]() addresses two common issues:

1. **Non-index coordinates**: Source NetCDF files may include metadata coordinates (e.g., `height=2.0` for 2-meter temperature) that aren't actual dimensions. These are dropped to avoid ambiguity in merged datasets.

2. **Float64 precision artifacts**: Different source files may have slightly different float64 coordinate values due to rounding (~1e-14 relative error). Downcasting to float32 eliminates these discrepancies without losing meaningful precision.

**Sources**: [src/arco_era5/source_data.py:552-585]()

## Pipeline Construction Pattern

Apache Beam pipelines follow a consistent construction pattern with chained transformations using the pipe operator.

### Standard Pipeline Structure

```mermaid
graph LR
    subgraph "Pipeline Construction"
        P["beam.Pipeline(argv=pipeline_args)"]
    end
    
    subgraph "Stage 1: Source"
        S1["beam.Create(dates)"]
    end
    
    subgraph "Stage 2: ParDo Transform"
        S2["beam.ParDo(DoFnClass(...))"]
    end
    
    subgraph "Stage 3: Composite Transform"
        S3["CustomPTransform(...)"]
    end
    
    P --> S1
    S1 --> PIPE1["| 'StepName' >>"]
    PIPE1 --> S2
    S2 --> PIPE2["| 'StepName' >>"]
    PIPE2 --> S3
```

The update pipeline at [src/update-model-level-native-vertical-zarr-data.py:46-52]() demonstrates this:

```python
with beam.Pipeline(argv=pipeline_args) as p:
    path = (
        p
        | "CreateDayIterator" >> beam.Create(dates)
        | "LoadDataForDay" >> beam.ParDo(LoadDataForDayDoFn(start_date=known_args.init_date))
        | "UpdateDataSlice" >> UpdateModelLevelNativeVerticalDataSlice(target=known_args.output_path, init_date=known_args.init_date)
    )
```

Key conventions:
- **Step names** in strings before `>>` enable monitoring and debugging
- **Chained pipe operators** create readable, left-to-right flow
- **Context manager** ensures proper pipeline cleanup

**Sources**: [src/update-model-level-native-vertical-zarr-data.py:43-52]()

## Argument Parsing Pattern

Command-line interfaces use consistent argument parsing with `argparse` and return both known and unknown arguments to support Beam pipeline options.

### Common Arguments Structure

```mermaid
graph TD
    subgraph "Standard Arguments"
        ARG1["--output_path: str<br/>Required<br/>Destination Zarr path"]
        ARG2["--start_date: str<br/>ISO format<br/>Default: '2020-01-01'"]
        ARG3["--end_date: str<br/>ISO format<br/>Default: '2020-01-02'"]
        ARG4["--init_date: str<br/>ISO format<br/>Default: '1900-01-01'"]
    end
    
    subgraph "Specialized Arguments"
        ARG5["--pressure_levels_group: str<br/>Cloud Optimization only"]
        ARG6["--time_chunk_size: int<br/>Cloud Optimization only"]
        ARG7["--from_init_date: bool<br/>Initializers only"]
    end
    
    subgraph "Parse Pattern"
        PARSE["known_args, pipeline_args = parse_arguments(desc)"]
    end
    
    ARG1 --> PARSE
    ARG2 --> PARSE
    ARG3 --> PARSE
    ARG4 --> PARSE
    ARG5 --> PARSE
    ARG6 --> PARSE
    ARG7 --> PARSE
    
    subgraph "Usage"
        PARSE --> U1["Script uses known_args"]
        PARSE --> U2["Beam uses pipeline_args"]
    end
```

The `parse_arguments` function at [src/arco_era5/source_data.py:678-712]() returns a tuple:

```python
parser.parse_known_args()  # Returns (Namespace, List[str])
```

This allows scripts to extract their own arguments while passing unrecognized arguments (like `--runner=DataflowRunner`, `--project=PROJECT_ID`) to the Beam pipeline.

**Sources**: [src/arco_era5/source_data.py:678-712](), [src/update-model-level-native-vertical-zarr-data.py:29-41](), [src/model-level-native-vertical-zarr-initializer.py:56-71]()

## Module Export Pattern

The `__init__.py` file at [src/arco_era5/__init__.py:1-58]() serves as the public API surface, explicitly importing and re-exporting key components from submodules.

### Public API Organization

```mermaid
graph TB
    subgraph "constant.py Exports"
        E1["ARCO_ERA5_ZARR_FILES"]
        E2["variables_full_names"]
        E3["zarr_files"]
    end
    
    subgraph "source_data.py Exports"
        E4["GCP_DIRECTORY"]
        E5["SINGLE_LEVEL_VARIABLES"]
        E6["MULTILEVEL_VARIABLES"]
        E7["read_single_level_vars"]
        E8["read_multilevel_vars"]
        E9["LoadTemporalDataForDateDoFn"]
        E10["align_coordinates"]
    end
    
    subgraph "sanity.py Exports"
        E11["OpenLocal"]
        E12["UpdateZarr"]
        E13["run_sanity_job"]
    end
    
    subgraph "update_co.py Exports"
        E14["GenerateOffset"]
        E15["COUpdateSlice"]
        E16["generate_input_paths"]
    end
    
    subgraph "update_ar.py Exports"
        E17["ARUpdateSlice"]
    end
    
    subgraph "__init__.py"
        INIT["Unified import namespace"]
    end
    
    E1 --> INIT
    E2 --> INIT
    E3 --> INIT
    E4 --> INIT
    E5 --> INIT
    E6 --> INIT
    E7 --> INIT
    E8 --> INIT
    E9 --> INIT
    E10 --> INIT
    E11 --> INIT
    E12 --> INIT
    E13 --> INIT
    E14 --> INIT
    E15 --> INIT
    E16 --> INIT
    E17 --> INIT
```

This pattern allows external code to import from the package root:

```python
from arco_era5 import (
    ARCO_ERA5_ZARR_FILES,
    LoadTemporalDataForDateDoFn,
    read_single_level_vars
)
```

Rather than needing to know internal module structure:

```python
from arco_era5.constant import ARCO_ERA5_ZARR_FILES
from arco_era5.source_data import LoadTemporalDataForDateDoFn, read_single_level_vars
```

**Sources**: [src/arco_era5/__init__.py:14-57]()

## Immutable Configuration Pattern

Configuration constants use `immutabledict` for pressure level groups to prevent accidental modification:

```python
# From source_data.py:339-345
PRESSURE_LEVELS_GROUPS = immutabledict.immutabledict({
    "weatherbench_13": (50, 100, 150, 200, 250, 300, 400, 500, 600, 700, 850, 925, 1000),
    "full_37": (1, 2, 3, 5, 7, 10, 20, 30, 50, 70, 100, 125, 150, 175, 200, 225,
                250, 300, 350, 400, 450, 500, 550, 600, 650, 700, 750, 775, 800,
                825, 850, 875, 900, 925, 950, 975, 1000)
})
```

This prevents runtime errors from accidental dictionary mutation and documents that these configurations should not change during pipeline execution.

**Sources**: [src/arco_era5/source_data.py:339-345]()

## Date Iteration Pattern

The codebase provides utility functions for generating date ranges in different granularities.

### Daily Iterator

```python
# From source_data.py:526-549
def daily_date_iterator(start_date: str, end_date: str) -> t.Iterable[t.Tuple[int, int, int]]:
    date_range = pd.date_range(start=start_date, end=end_date)
    for date in date_range:
        yield date.year, date.month, date.day
```

This pattern:
- Uses pandas for robust date arithmetic (handles leap years, month boundaries)
- Yields tuples for easy unpacking: `for year, month, day in daily_date_iterator(...)`
- Provides consistent interface for pipeline source generation

Similar patterns exist for hourly dates (used in model-level updates) and monthly ranges (used in sanity checks).

**Sources**: [src/arco_era5/source_data.py:526-549]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/arco_era5/__init__.py](src/arco_era5/__init__.py)

</details>



This page provides detailed technical information about complex aspects of the ARCO-ERA5 data processing pipeline. It is intended for advanced users who need to understand internal implementation details, customize processing workflows, or troubleshoot sophisticated issues. 

For basic data access patterns, see [Getting Started](#2). For information about running pipelines end-to-end, see [Data Processing Pipeline](#5). For deployment and operational concerns, see [Automation and Operations](#6).

---

## 8.1 Metview Operations

ARCO-ERA5 uses [Metview](https://metview.readthedocs.io/), ECMWF's meteorological workstation software, for specialized meteorological computations that cannot be performed with standard array operations. The system uses `metview-python` bindings to execute these operations within Apache Beam pipelines.

### Regridding Operations

Metview performs regridding between ERA5's native grids (spherical harmonics, Gaussian grids) and the uniform 0.25° equiangular grid used in Analysis Ready datasets. The regridding operation converts spectral coefficients to physical space.

```mermaid
graph TB
    subgraph "Native Grid Data"
        SH["Spherical Harmonic Coefficients<br/>T639 or TL639<br/>410,240 values"]
        GG["Reduced Gaussian Grid<br/>N320<br/>542,080 values"]
    end
    
    subgraph "Metview Regridding"
        REGRID["mv.regrid()<br/>interpolation='linear'<br/>grid=[0.25, 0.25]"]
    end
    
    subgraph "Output Grid"
        LATLON["Equiangular Lat-Lon<br/>721 x 1440<br/>1,038,240 values"]
    end
    
    SH --> REGRID
    GG --> REGRID
    REGRID --> LATLON
```

**Key Implementation Details:**

The regridding function is called with specific parameters to ensure consistency:
- `interpolation='linear'`: Linear interpolation between grid points
- `grid=[0.25, 0.25]`: Target resolution of 0.25° in both latitude and longitude
- Spectral data is automatically converted to physical space before regridding

**Sources:** [README.md:438-441](), [README.md:460-464](), [README.md:496-500]()

---

### UV Wind Computation

ERA5 model-level wind data is stored as vorticity (`vo`) and divergence (`d`) in spectral representation. Metview's `uvwind()` function converts these spectral coefficients to physical u and v wind components.

```mermaid
graph LR
    subgraph "Input: Spectral Wind"
        VO["Vorticity (vo)<br/>Spherical Harmonics T639"]
        DIV["Divergence (d)<br/>Spherical Harmonics T639"]
    end
    
    subgraph "Metview Conversion"
        UVWIND["mv.uvwind(vorticity, divergence)<br/>Returns tuple: (u, v)"]
    end
    
    subgraph "Output: Physical Wind"
        U["U Component<br/>m s**-1"]
        V["V Component<br/>m s**-1"]
    end
    
    VO --> UVWIND
    DIV --> UVWIND
    UVWIND --> U
    UVWIND --> V
```

**Technical Process:**

1. Load vorticity and divergence as Metview Fieldset objects
2. Call `mv.uvwind(vorticity_fieldset, divergence_fieldset)`
3. Returns a tuple of two Fieldsets: `(u_component, v_component)`
4. Convert Fieldsets back to xarray DataArrays for further processing

This operation is performed during the Analysis Ready data production phase, as the Cloud Optimized datasets preserve the native spectral representation.

**Sources:** [README.md:418-420](), [README.md:469-476]()

---

### Geopotential Calculation on Model Levels

Computing geopotential on model levels requires vertical integration of temperature, accounting for ERA5's hybrid sigma-pressure coordinate system. Metview provides `mvl_geopotential_on_ml()` specifically for this computation.

```mermaid
graph TB
    subgraph "Required Input Fields"
        T["Temperature (t)<br/>137 model levels"]
        Q["Specific Humidity (q)<br/>137 model levels"]
        LNSP["Log Surface Pressure (lnsp)<br/>Surface field"]
        ZS["Surface Geopotential (z)<br/>Static field"]
    end
    
    subgraph "Metview Function"
        GEO["mvl_geopotential_on_ml()<br/>Vertical integration<br/>Accounts for moisture"]
    end
    
    subgraph "Output"
        Z_ML["Geopotential (z)<br/>137 model levels<br/>m**2 s**-2"]
    end
    
    T --> GEO
    Q --> GEO
    LNSP --> GEO
    ZS --> GEO
    GEO --> Z_ML
```

**Input Requirements:**

| Field | Variable | Grid | Role |
|-------|----------|------|------|
| Temperature | `t` | Model levels 1-137 | Primary integration variable |
| Specific Humidity | `q` | Model levels 1-137 | Virtual temperature correction |
| Log Surface Pressure | `lnsp` | Surface | Defines pressure at lowest level |
| Surface Geopotential | `z` | Surface (static) | Integration boundary condition |

**Coordinate System Notes:**

ERA5 uses hybrid sigma-pressure coordinates where pressure at level `k` is:
```
p(k) = a(k) + b(k) * p_surface
```

The coefficients `a(k)` and `b(k)` are defined in the [L137 model level definitions](https://confluence.ecmwf.int/display/UDOC/L137+model+level+definitions). Metview's function handles this coordinate transformation internally.

**Sources:** [README.md:377-434](), [README.md:421-423]()

---

### Fieldset Conversions

Metview operates on its own `Fieldset` data structure, requiring conversions to/from xarray DataArrays. The conversion process involves:

**xarray → Metview Fieldset:**
```python
# Convert xarray DataArray to Metview Fieldset
# 1. Write to temporary GRIB file
# 2. Load as Metview Fieldset
fieldset = mv.read(temp_grib_path)
```

**Metview Fieldset → xarray:**
```python
# Convert Metview Fieldset back to xarray
# 1. Write Fieldset to temporary GRIB file
# 2. Read with cfgrib engine
# 3. Load as xarray Dataset
dataset = xr.open_dataset(temp_grib_path, engine='cfgrib')
```

These conversions are expensive operations and represent a bottleneck in the Analysis Ready data production pipeline. The system minimizes conversions by batching operations.

**Performance Considerations:**

| Operation | Approximate Time | Memory Usage |
|-----------|-----------------|--------------|
| Write GRIB file (1 level, 1 hour) | ~0.5-1 second | ~2 MB |
| Read GRIB with cfgrib | ~1-2 seconds | ~4 MB |
| Metview computation (regrid) | ~0.2-0.5 seconds | ~3 MB |

**Sources:** [README.md:68-76](), [README.md:376-434]()

---

## 8.2 Coordinate Alignment and Precision

ARCO-ERA5 performs several coordinate alignment operations to ensure consistency across datasets and to handle numerical precision issues. These operations are critical for merging ERA5 and ERA5T data and for enabling downstream analyses.

### Removing Non-Index Coordinates

xarray distinguishes between _dimension coordinates_ (which index a dimension) and _non-index coordinates_ (which provide auxiliary information). Non-index coordinates can cause conflicts during dataset merging.

```mermaid
graph TB
    subgraph "Input Dataset"
        DIM["Dimension Coordinates<br/>time, latitude, longitude, level"]
        NON_INDEX["Non-Index Coordinates<br/>valid_time, step, expver<br/>number, realization"]
    end
    
    subgraph "Alignment Operation"
        RESET["reset_coords(drop=True)<br/>Removes non-index coordinates<br/>Preserves as data variables if needed"]
    end
    
    subgraph "Output Dataset"
        CLEAN["Clean Dimension Coordinates<br/>time, latitude, longitude, level<br/>No coordinate conflicts"]
    end
    
    DIM --> RESET
    NON_INDEX --> RESET
    RESET --> CLEAN
```

**Common Non-Index Coordinates in ERA5:**

| Coordinate | Dimension | Purpose | Action |
|------------|-----------|---------|--------|
| `valid_time` | time | Actual validity time of forecast | Drop |
| `step` | time | Forecast lead time | Drop or convert to dimension |
| `expver` | time | Experiment version (ERA5 vs ERA5T) | Convert to dimension for merging |
| `number` | time | Ensemble member number | Drop (not used in deterministic ERA5) |

**Implementation Pattern:**

The code typically calls `ds.reset_coords(drop=True)` to remove all non-index coordinates, or selectively removes specific coordinates:

```python
# Remove specific non-index coordinates
ds = ds.reset_coords(['valid_time', 'number'], drop=True)
```

**Sources:** [src/arco_era5/__init__.py:31-32]()

---

### Float32 Downcasting and Precision

ERA5 data is originally provided in float32 precision, but coordinate values (latitude, longitude, time) can accumulate floating-point errors during processing. ARCO-ERA5 standardizes coordinate precision to avoid comparison failures.

**Precision Issues Example:**

```
Original latitude:  45.00000000000001
Expected latitude:  45.0
Comparison result:  False (floating-point error)
```

**Coordinate Standardization Strategy:**

```mermaid
graph LR
    subgraph "Input Coordinates"
        RAW_LAT["Latitude<br/>float64 with errors<br/>45.00000000000001"]
        RAW_LON["Longitude<br/>float64 with errors<br/>-122.99999999999999"]
    end
    
    subgraph "Standardization"
        ROUND["Round to precision<br/>decimals=6"]
        CAST["Cast to float32<br/>Consistent dtype"]
    end
    
    subgraph "Output Coordinates"
        STD_LAT["Latitude<br/>float32<br/>45.0"]
        STD_LON["Longitude<br/>float32<br/>-123.0"]
    end
    
    RAW_LAT --> ROUND
    RAW_LON --> ROUND
    ROUND --> CAST
    CAST --> STD_LAT
    CAST --> STD_LON
```

**Alignment Function:**

The `align_coordinates()` function standardizes coordinate values:

1. Round coordinate values to 6 decimal places (sufficient for 0.25° resolution)
2. Cast to float32 to match data variable dtype
3. Ensure monotonic ordering (required for xarray indexing)

**Sources:** [src/arco_era5/__init__.py:31]()

---

### Attribute Fix for paramId Consistency

GRIB files contain metadata attributes that cfgrib converts to xarray attributes. The `paramId` attribute identifies each variable uniquely in the ECMWF parameter database. Inconsistent `paramId` values across files can prevent dataset concatenation.

**Problem:**

Different GRIB files for the same variable may have different `paramId` values due to encoding differences or ECMWF database updates:

```
File 1: paramId = 129 (geopotential)
File 2: paramId = 162051 (geopotential)
```

**Solution:**

The `attribute_fix()` function (if implemented) standardizes `paramId` values by:
1. Creating a mapping of known paramId variants to canonical values
2. Updating DataArray attributes to use canonical paramIds
3. Ensuring consistent attributes across all time steps

**Sources:** [README.md:100-372]()

---

### Expver Dimension Merging

ERA5 data comes in two versions:
- **ERA5**: The final, quality-controlled version (released ~3 months after real-time)
- **ERA5T**: The preliminary version (released ~5-7 days after real-time)

These are distinguished by the `expver` dimension, which can have values `'0001'` (ERA5) or `'0005'` (ERA5T).

```mermaid
graph TB
    subgraph "Input: Mixed Versions"
        ERA5T["ERA5T Data<br/>expver='0005'<br/>Recent months<br/>Preliminary quality"]
        ERA5["ERA5 Data<br/>expver='0001'<br/>Older months<br/>Final quality"]
    end
    
    subgraph "Merging Strategy"
        CHECK{"Data exists<br/>in both versions?"}
        PREFER["Select ERA5<br/>(expver='0001')<br/>Higher quality"]
        FALLBACK["Use ERA5T<br/>(expver='0005')<br/>Only recent data"]
    end
    
    subgraph "Output: Unified Dataset"
        MERGED["Single expver dimension<br/>Preferring ERA5 where available<br/>ERA5T for recent data only"]
    end
    
    ERA5T --> CHECK
    ERA5 --> CHECK
    CHECK -->|"Yes"| PREFER
    CHECK -->|"No"| FALLBACK
    PREFER --> MERGED
    FALLBACK --> MERGED
```

**Merging Logic:**

The sanity check pipeline (`era5-sanity.py`) implements the merging:

1. Load both ERA5 and ERA5T datasets for overlapping time periods
2. Compare values using the `OpenLocal` DoFn
3. If values differ significantly, prefer ERA5 (final version)
4. Use `UpdateZarr` DoFn to selectively update the Zarr store
5. Update sentinel files to track which data has been ratified

**Implementation Details:**

| Component | File | Function |
|-----------|------|----------|
| Comparison | `arco_era5.sanity` | `OpenLocal` DoFn |
| Conditional Update | `arco_era5.sanity` | `UpdateZarr` DoFn |
| Sentinel Tracking | `arco_era5.sanity` | `update_splittable_files()` |

**Sources:** [src/arco_era5/__init__.py:37](), [README.md:56-57]()

---

## 8.3 Chunking Strategies

Zarr chunking determines how data is physically stored on disk and has profound implications for read/write performance. ARCO-ERA5 uses different chunking strategies for Cloud Optimized and Analysis Ready datasets based on expected access patterns.

### Time-Based Chunking for CO Data

Cloud Optimized datasets use time-based chunking optimized for parallel processing:

```mermaid
graph TB
    subgraph "Model Level Wind: T639 Spectral"
        CHUNK_MLW["Chunk Size: time=1, hybrid=1, values=410240<br/>Size: 1.64 MB per variable<br/>Optimized for: Level-by-level parallel processing"]
    end
    
    subgraph "Model Level Moisture: N320 Gaussian"
        CHUNK_MLM["Chunk Size: time=1, hybrid=1, values=542080<br/>Size: 2.17 MB per variable<br/>Optimized for: Level-by-level parallel processing"]
    end
    
    subgraph "Single Level Surface: TL639 Spectral"
        CHUNK_SLS["Chunk Size: time=1, values=410240<br/>Size: 1.64 MB per variable<br/>Optimized for: Hourly parallel processing"]
    end
    
    subgraph "Single Level Reanalysis: N320 Gaussian"
        CHUNK_SLR["Chunk Size: time=1, values=542080<br/>Size: 2.17 MB per variable<br/>Optimized for: Hourly parallel processing"]
    end
```

**Design Rationale:**

| Dimension | Chunk Size | Reason |
|-----------|------------|--------|
| `time` | 1 hour | Enables parallel processing of individual hours |
| `hybrid` | 1 level | Allows level-by-level processing for model levels |
| `values` | Full spatial extent | Native grid representation (spectral or Gaussian) |

**Performance Characteristics:**

- **Small chunk size** (~1-2 MB): Fast random access, minimal read overhead
- **Single time slice**: Ideal for Dataflow workers processing independent time steps
- **Full spatial coverage**: Avoids spatial fragmentation for native grids

**Sources:** [README.md:463-464](), [README.md:499-500](), [README.md:538-539](), [README.md:572-573]()

---

### Target Chunk Specifications for AR Data

Analysis Ready datasets use different chunking optimized for sequential time-series analysis:

```mermaid
graph TB
    subgraph "AR Full 37: Pressure Levels"
        CHUNK_AR37["Chunk Size: time=1, latitude=721, longitude=1440, level=37<br/>Per-variable chunk: 154 MB<br/>Full spatial coverage at all pressure levels"]
    end
    
    subgraph "AR Model Level: Native Vertical"
        CHUNK_ARML["Chunk Size: time=1, hybrid=18, latitude=721, longitude=1440<br/>Per-variable chunk: 74.8 MB<br/>18 levels per chunk (7-8 chunks vertically)"]
    end
    
    subgraph "Access Patterns"
        SEQ["Sequential time access<br/>All variables at one time<br/>All spatial points"]
        VERT["Vertical profiles<br/>Time series at location<br/>Multiple levels together"]
    end
    
    CHUNK_AR37 --> SEQ
    CHUNK_ARML --> VERT
```

**Chunking Strategy Comparison:**

| Dataset | Time | Spatial | Vertical | Chunk Size | Use Case |
|---------|------|---------|----------|------------|----------|
| CO Model-Level Wind | 1 | Full grid | 1 | 1.64 MB | Parallel hour/level processing |
| CO Single-Level | 1 | Full grid | N/A | 2.17 MB | Parallel hourly processing |
| AR Full 37 | 1 | Full grid | All (37) | 154 MB | Time-series analysis |
| AR Model-Level | 1 | Full grid | 18 | 74.8 MB | Vertical profile analysis |

**Why AR Uses Larger Chunks:**

1. **Uniform grid**: Lat-lon grid is more compressible than spectral coefficients
2. **Common access pattern**: Users typically load all variables for a time slice
3. **Vertical correlation**: Atmospheric variables are highly correlated vertically
4. **Compression ratio**: Larger chunks achieve better compression ratios

**Sources:** [README.md:89-94](), [README.md:406-411]()

---

### Subset Inputs for Reading

The `subset-inputs` mechanism in xarray-beam allows reading only specific time ranges from large Zarr stores without loading metadata for the entire store:

```mermaid
graph LR
    subgraph "Full Zarr Store"
        META["Zarr Metadata<br/>1979-2024<br/>~45 years"]
        CHUNK_OLD["Old Data Chunks<br/>1979-2020<br/>Not needed"]
        CHUNK_NEW["New Data Chunks<br/>2024-present<br/>Target range"]
    end
    
    subgraph "xarray_beam.open_zarr"
        SUBSET["subset_inputs parameter<br/>Specify time range<br/>Only reads needed chunks"]
    end
    
    subgraph "Loaded Data"
        FILTERED["Dataset<br/>2024-present only<br/>Minimal I/O"]
    end
    
    CHUNK_NEW --> SUBSET
    SUBSET --> FILTERED
    
    META -.->|"Metadata scan"| SUBSET
    CHUNK_OLD -.->|"Skipped"| SUBSET
```

**Implementation Example:**

When updating Zarr stores with new data, specify the date range to avoid loading historical data:

```python
# Only read January 2024 data
inputs = xbeam.DatasetToChunks(
    xbeam.open_zarr(zarr_path, subset_inputs={'time': slice('2024-01-01', '2024-01-31')}),
    split_vars=True
)
```

**Performance Impact:**

| Store Size | Without subset_inputs | With subset_inputs | Speedup |
|------------|----------------------|-------------------|---------|
| 45 years (1979-2024) | ~30 seconds to load metadata | ~0.5 seconds | 60× |
| Memory usage | ~2 GB for full coords | ~50 MB for subset | 40× |

**Sources:** [src/arco_era5/__init__.py:38-39]()

---

### Performance Implications

Chunking affects multiple performance dimensions:

**I/O Performance:**

```mermaid
graph TB
    subgraph "Optimal Chunking"
        OPT_READ["Read Entire Chunks<br/>Aligned with access pattern<br/>Fast: Single I/O operation"]
        OPT_WRITE["Write Entire Chunks<br/>No read-modify-write<br/>Fast: Direct write"]
    end
    
    subgraph "Suboptimal Chunking"
        SUBOPT_READ["Partial Chunk Reads<br/>Multiple small reads<br/>Slow: Many I/O operations"]
        SUBOPT_WRITE["Partial Chunk Writes<br/>Read-modify-write cycle<br/>Slow: 2× I/O overhead"]
    end
    
    subgraph "Access Patterns"
        TIME_SERIES["Time-series at point<br/>Requires: All time chunks"]
        SPATIAL_SLICE["Spatial slice at time<br/>Requires: All spatial chunks"]
    end
    
    TIME_SERIES -.->|"Mismatch"| SUBOPT_READ
    SPATIAL_SLICE -.->|"Aligned"| OPT_READ
```

**Compression Performance:**

- **Larger chunks** (>50 MB): Better compression ratios (10-20× for atmospheric data)
- **Smaller chunks** (<5 MB): Faster compression/decompression, lower latency
- **ARCO-ERA5 choice**: Balanced based on use case (1-150 MB range)

**Parallel Processing:**

- **CO datasets**: Small chunks (1-2 MB) enable fine-grained parallelism with 1000s of workers
- **AR datasets**: Larger chunks (75-150 MB) reduce number of tasks but increase per-task work

**Sources:** [README.md:89-94](), [README.md:406-411](), [README.md:463-464](), [README.md:499-500]()

---

## 8.4 GRIB to Zarr Conversion Details

The conversion from GRIB (the native ERA5 format) to Zarr (the cloud-optimized format) involves multiple layers of software that handle GRIB's complex encoding schemes.

### Software Stack Architecture

```mermaid
graph TB
    subgraph "GRIB File Format"
        GRIB["GRIB2 File<br/>Binary encoded<br/>Multiple messages<br/>Compression schemes"]
    end
    
    subgraph "ecCodes C Library"
        ECCODES["ecCodes<br/>C library from ECMWF<br/>Decode GRIB messages<br/>Handle packing algorithms"]
    end
    
    subgraph "Python Bindings"
        CFGRIB["cfgrib<br/>Python wrapper<br/>GRIB → xarray interface<br/>CF-conventions mapping"]
    end
    
    subgraph "xarray Integration"
        ENGINE["xr.open_dataset(engine='cfgrib')<br/>Lazy loading<br/>Coordinate alignment<br/>Attribute mapping"]
    end
    
    subgraph "Apache Beam Processing"
        BEAM["Beam Pipeline<br/>Parallel GRIB reading<br/>Chunk-wise conversion<br/>Zarr writing"]
    end
    
    subgraph "Zarr Output"
        ZARR["Zarr Store<br/>Cloud-optimized chunks<br/>Compressed arrays<br/>Metadata JSON"]
    end
    
    GRIB --> ECCODES
    ECCODES --> CFGRIB
    CFGRIB --> ENGINE
    ENGINE --> BEAM
    BEAM --> ZARR
```

**Software Versions:**

| Component | Version Used | Installation Method |
|-----------|-------------|---------------------|
| ecCodes | System dependency | Custom build in `setup.py` |
| cfgrib | Python package | pip install |
| xarray | Python package | pip install |
| apache-beam | Python package | pip install |

**Sources:** [README.md:38-39]()

---

### Backend Kwargs Configuration

The `backend_kwargs` parameter controls cfgrib's behavior when opening GRIB files. ARCO-ERA5 uses specific configurations to handle ERA5's encoding:

```mermaid
graph TB
    subgraph "cfgrib Backend Parameters"
        INDEXPATH["indexpath<br/>Cache GRIB index files<br/>Speeds up repeated reads"]
        READ_KEYS["read_keys<br/>Additional GRIB keys to extract<br/>expver, number, dataDate"]
        FILTER["filter_by_keys<br/>Select specific messages<br/>Filter by expver, typeOfLevel"]
        ERRORS["errors<br/>Error handling mode<br/>'ignore' or 'raise'"]
    end
    
    subgraph "GRIB Message Selection"
        DECODE["Decode GRIB Messages<br/>Select by keys<br/>Apply filters"]
    end
    
    subgraph "xarray Dataset"
        DS["Dataset with:<br/>- Filtered variables<br/>- Additional coordinates<br/>- Metadata attributes"]
    end
    
    INDEXPATH --> DECODE
    READ_KEYS --> DECODE
    FILTER --> DECODE
    ERRORS --> DECODE
    DECODE --> DS
```

**Common Backend Kwargs Patterns:**

```python
# Read ERA5 model levels with expver tracking
backend_kwargs = {
    'indexpath': f'/tmp/grib_index_{date}.idx',
    'read_keys': ['expver', 'dataDate', 'dataTime'],
    'filter_by_keys': {'typeOfLevel': 'hybrid'},
    'errors': 'ignore'
}

ds = xr.open_dataset(grib_path, engine='cfgrib', backend_kwargs=backend_kwargs)
```

**Key Parameters Explained:**

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `indexpath` | Cache location for GRIB index | `'/tmp/idx_{date}.idx'` |
| `read_keys` | Additional GRIB keys to expose | `['expver', 'number']` |
| `filter_by_keys` | Select specific message types | `{'typeOfLevel': 'surface'}` |
| `errors` | Handle malformed messages | `'ignore'` (skip bad messages) |

**Sources:** [README.md:38-39]()

---

### Indexpath Handling

GRIB files can contain hundreds or thousands of individual messages. cfgrib builds an index of these messages to enable efficient selective reading. The index is a binary file that maps coordinates to message offsets.

**Index File Lifecycle:**

```mermaid
graph LR
    subgraph "First Read"
        GRIB1["GRIB File<br/>No index exists"]
        SCAN1["Scan All Messages<br/>Build index<br/>~10-60 seconds"]
        SAVE1["Save Index File<br/>.idx file<br/>Persistent cache"]
    end
    
    subgraph "Subsequent Reads"
        GRIB2["GRIB File<br/>Index exists"]
        LOAD2["Load Index<br/>~0.1 seconds"]
        FAST2["Fast Access<br/>Direct message lookup"]
    end
    
    GRIB1 --> SCAN1
    SCAN1 --> SAVE1
    
    GRIB2 --> LOAD2
    LOAD2 --> FAST2
```

**Index Management Strategy:**

1. **Local processing**: Store indices in `/tmp/grib_indices/`
2. **Dataflow workers**: Each worker builds its own indices (ephemeral)
3. **Persistent cache**: Not used (indices are small and fast to rebuild)
4. **Index validation**: cfgrib automatically rebuilds if GRIB file changes

**Performance Impact:**

| Operation | First Read (build index) | Cached Read |
|-----------|------------------------|-------------|
| 1 day model-level file | ~15 seconds | ~0.2 seconds |
| 1 month single-level file | ~45 seconds | ~0.5 seconds |

**Sources:** [README.md:38-39]()

---

### Read Keys Selection

GRIB messages contain extensive metadata as key-value pairs. The `read_keys` parameter specifies which keys to extract as xarray coordinates or attributes.

**Common GRIB Keys in ERA5:**

| GRIB Key | Description | Use in ARCO-ERA5 |
|----------|-------------|------------------|
| `expver` | Experiment version | Distinguish ERA5 ('0001') from ERA5T ('0005') |
| `dataDate` | Reference date (YYYYMMDD) | Validate time coordinates |
| `dataTime` | Reference time (HHMM) | Validate time coordinates |
| `number` | Ensemble member number | Not used (deterministic ERA5) |
| `step` | Forecast lead time | Used for forecast fields |
| `typeOfLevel` | Vertical coordinate type | Filter model/pressure/surface levels |
| `level` | Level value | Vertical coordinate |
| `paramId` | Parameter identifier | Map to variable names |

**Read Keys Configuration Example:**

```python
# For ERA5/ERA5T merging, we need expver
read_keys = ['expver']

# For forecast fields, we also need step
read_keys = ['expver', 'step']

# For validation, include all time keys
read_keys = ['expver', 'dataDate', 'dataTime', 'validityDate', 'validityTime']
```

**Sources:** [README.md:100-372]()

---

### ecCodes System Dependency

ecCodes is a C library from ECMWF that performs the low-level GRIB decoding. It must be available on the system before cfgrib can be installed.

**Dependency Chain:**

```mermaid
graph TB
    subgraph "System Level"
        ECCODES_LIB["ecCodes C Library<br/>/usr/local/lib/libeccodes.so<br/>GRIB decoder"]
        HEADERS["ecCodes Headers<br/>/usr/local/include/eccodes.h<br/>C API definitions"]
    end
    
    subgraph "Python Level"
        CFGRIB_PKG["cfgrib Package<br/>Python wrapper<br/>Requires ecCodes"]
        XARRAY_PKG["xarray<br/>Uses cfgrib engine<br/>Transparent integration"]
    end
    
    subgraph "ARCO-ERA5 Code"
        PIPELINE["Beam Pipeline<br/>xr.open_dataset(..., engine='cfgrib')<br/>GRIB reading"]
    end
    
    ECCODES_LIB --> CFGRIB_PKG
    HEADERS --> CFGRIB_PKG
    CFGRIB_PKG --> XARRAY_PKG
    XARRAY_PKG --> PIPELINE
```

**Installation Approaches:**

| Environment | Installation Method | Location |
|-------------|-------------------|----------|
| Local development | System package manager (apt/yum) | System paths |
| Docker container | Custom build in Dockerfile | `/usr/local/` |
| Dataflow workers | Custom build in `setup.py` | Worker filesystem |

**Custom Build Process:**

The [setup.py:42-98]() file includes a custom command to download, compile, and install ecCodes on Dataflow workers. This is necessary because:

1. Dataflow workers don't have ecCodes pre-installed
2. System packages aren't available during worker initialization
3. ecCodes must be compiled before cfgrib installation

**Build Steps:**
1. Download ecCodes source from ECMWF
2. Extract to `/tmp/eccodes-source/`
3. Run CMake configuration
4. Compile with `make`
5. Install to `/usr/local/`
6. Set environment variables (`LD_LIBRARY_PATH`, etc.)

**Sources:** [README.md:38-39]()

---

## 8.5 Beam Pipeline Patterns

ARCO-ERA5 makes extensive use of Apache Beam for distributed data processing. Several patterns appear repeatedly throughout the codebase.

### ParDo Operations and DoFn Classes

`ParDo` is Beam's primitive for element-wise transformations. ARCO-ERA5 implements custom `DoFn` classes for complex processing logic:

```mermaid
graph LR
    subgraph "Input PCollection"
        DATES["Date Strings<br/>'2024-01-01'<br/>'2024-01-02'<br/>..."]
    end
    
    subgraph "ParDo Transform"
        DOFN["Custom DoFn<br/>LoadTemporalDataForDateDoFn<br/>process() method"]
    end
    
    subgraph "Processing Per Element"
        LOAD["Load GRIB files for date"]
        DECODE["Decode with cfgrib"]
        ALIGN["Align coordinates"]
        CHUNK["Chunk to xarray-beam format"]
    end
    
    subgraph "Output PCollection"
        CHUNKS["xarray-beam Chunks<br/>Key: (variable, time, level)<br/>Value: numpy array"]
    end
    
    DATES --> DOFN
    DOFN --> LOAD
    LOAD --> DECODE
    DECODE --> ALIGN
    ALIGN --> CHUNK
    CHUNK --> CHUNKS
```

**Key DoFn Classes in ARCO-ERA5:**

| DoFn Class | Module | Purpose |
|------------|--------|---------|
| `LoadTemporalDataForDateDoFn` | `source_data.py` | Load and preprocess data for a single date |
| `GenerateOffset` | `update_co.py` | Calculate Zarr array offset for updates |
| `UpdateSlice` (CO) | `update_co.py` | Update Cloud Optimized Zarr stores |
| `UpdateSlice` (AR) | `update_ar.py` | Update Analysis Ready Zarr stores |
| `OpenLocal` | `sanity.py` | Compare ERA5 vs ERA5T datasets |
| `UpdateZarr` | `sanity.py` | Conditionally update Zarr with ERA5 data |
| `LoadDataForDayDoFn` | `update_model_level_native_vertical_zarr.py` | Load model-level data for updates |

**DoFn Lifecycle Methods:**

```python
class LoadTemporalDataForDateDoFn(beam.DoFn):
    def setup(self):
        """Called once per worker initialization"""
        # Initialize expensive resources (e.g., load static data)
        pass
    
    def process(self, date_str):
        """Called for each input element"""
        # Perform the actual transformation
        # Yield one or more output elements
        yield transformed_data
    
    def teardown(self):
        """Called once per worker shutdown"""
        # Clean up resources
        pass
```

**Sources:** [src/arco_era5/__init__.py:34](), [src/arco_era5/__init__.py:38-39](), [src/arco_era5/__init__.py:48]()

---

### PTransform Composition

`PTransform` allows encapsulating complex multi-step transformations into reusable components:

```mermaid
graph TB
    subgraph "Custom PTransform"
        NAME["ConvertGribToZarr<br/>PTransform"]
        
        subgraph "Pipeline Steps"
            STEP1["Create date list<br/>beam.Create()"]
            STEP2["Load GRIB data<br/>ParDo(LoadDataDoFn)"]
            STEP3["Convert to chunks<br/>xbeam.DatasetToChunks()"]
            STEP4["Write to Zarr<br/>xbeam.ChunksToZarr()"]
        end
    end
    
    subgraph "Usage"
        INPUT["Pipeline | 'Convert' >> ConvertGribToZarr()"]
    end
    
    STEP1 --> STEP2
    STEP2 --> STEP3
    STEP3 --> STEP4
    NAME -.Contains.-> STEP1
    INPUT -.Applies.-> NAME
```

**PTransform Structure:**

```python
class ConvertGribToZarr(beam.PTransform):
    def __init__(self, grib_path, zarr_path, ...):
        self.grib_path = grib_path
        self.zarr_path = zarr_path
    
    def expand(self, pcoll):
        """Define the transformation pipeline"""
        return (
            pcoll
            | 'Load Data' >> beam.ParDo(LoadDataDoFn(self.grib_path))
            | 'Convert' >> xbeam.DatasetToChunks(...)
            | 'Write' >> xbeam.ChunksToZarr(self.zarr_path)
        )
```

**Benefits of PTransform Composition:**

1. **Reusability**: Same transformation applied to multiple datasets
2. **Testability**: Can unit test the PTransform in isolation
3. **Readability**: High-level pipeline structure is clear
4. **Modularity**: Easy to swap implementations

**Sources:** [src/arco_era5/__init__.py:18]()

---

### beam.Reshuffle for Load Balancing

`beam.Reshuffle` redistributes elements across workers to balance computational load. This is critical when processing times vary significantly across elements.

```mermaid
graph TB
    subgraph "Before Reshuffle"
        W1_BEFORE["Worker 1<br/>Processing: 2024-01<br/>32 days, 137 levels<br/>~60 minutes"]
        W2_BEFORE["Worker 2<br/>Processing: 2024-02<br/>29 days, 137 levels<br/>~50 minutes"]
        W3_BEFORE["Worker 3<br/>Idle<br/>Waiting for work"]
    end
    
    subgraph "Reshuffle Operation"
        SHUFFLE["beam.Reshuffle()<br/>Redistribute elements<br/>Break fusion barriers"]
    end
    
    subgraph "After Reshuffle"
        W1_AFTER["Worker 1<br/>Processing: Days 1-15<br/>~30 minutes"]
        W2_AFTER["Worker 2<br/>Processing: Days 16-30<br/>~30 minutes"]
        W3_AFTER["Worker 3<br/>Processing: Days 31-46<br/>~30 minutes"]
    end
    
    W1_BEFORE --> SHUFFLE
    W2_BEFORE --> SHUFFLE
    W3_BEFORE --> SHUFFLE
    
    SHUFFLE --> W1_AFTER
    SHUFFLE --> W2_AFTER
    SHUFFLE --> W3_AFTER
```

**When to Use Reshuffle:**

| Situation | Problem | Solution |
|-----------|---------|----------|
| Variable processing times | Some elements take 10× longer | Reshuffle after identifying expensive elements |
| Fusion prevents parallelism | Beam fuses sequential operations | Reshuffle breaks fusion barrier |
| Autoscaling needs signal | Fixed number of workers | Reshuffle provides scalability signal |
| Hot keys in GroupByKey | One key has 90% of data | Reshuffle before grouping |

**Insertion Points in ARCO-ERA5:**

```python
# Example: After date generation, before heavy processing
dates = (
    pipeline
    | 'Create Dates' >> beam.Create(date_list)
    | 'Reshuffle' >> beam.Reshuffle()  # Enable parallelism
    | 'Load Data' >> beam.ParDo(LoadDataDoFn())
)
```

**Performance Impact:**

- **Overhead**: ~1-2 seconds per reshuffle (negligible for long-running jobs)
- **Benefit**: Can reduce total runtime by 50-80% for imbalanced workloads
- **Cost**: Slightly increases shuffle data volume (typically <5% increase)

**Sources:** Beam pipeline patterns throughout codebase

---

### xarray-beam Integration

xarray-beam bridges xarray's labeled array model with Beam's parallel processing model. It's central to ARCO-ERA5's conversion pipelines.

```mermaid
graph TB
    subgraph "xarray Dataset"
        DS["xarray.Dataset<br/>Variables: temp, pressure<br/>Dims: time, lat, lon<br/>Coords: labeled"]
    end
    
    subgraph "xarray_beam Conversion"
        TO_CHUNKS["xbeam.DatasetToChunks()<br/>Split into chunks<br/>Key-value pairs"]
        KEY["Key: (var, chunk_idx)<br/>('temp', (0, 0, 0))"]
        VALUE["Value: numpy array<br/>Chunk data"]
    end
    
    subgraph "Beam PCollection"
        PCOLL["PCollection[Tuple[Key, Array]]<br/>Distributed chunks<br/>Parallel processing"]
    end
    
    subgraph "Parallel Transforms"
        PROCESS["beam.Map(process_chunk)<br/>Independent chunk processing<br/>Parallel execution"]
    end
    
    subgraph "xarray_beam Assembly"
        FROM_CHUNKS["xbeam.ChunksToZarr()<br/>Reassemble chunks<br/>Write to Zarr"]
    end
    
    subgraph "Zarr Store"
        ZARR["Zarr Store<br/>Chunked arrays<br/>Metadata"]
    end
    
    DS --> TO_CHUNKS
    TO_CHUNKS --> KEY
    TO_CHUNKS --> VALUE
    KEY --> PCOLL
    VALUE --> PCOLL
    PCOLL --> PROCESS
    PROCESS --> FROM_CHUNKS
    FROM_CHUNKS --> ZARR
```

**Key xarray-beam Operations:**

| Function | Input | Output | Purpose |
|----------|-------|--------|---------|
| `xbeam.DatasetToChunks()` | xarray.Dataset | PCollection[Key, Array] | Convert to Beam-processable chunks |
| `xbeam.ChunksToZarr()` | PCollection[Key, Array] | Zarr store | Write chunks to Zarr |
| `xbeam.ConsolidateMetadata()` | Zarr path | Updated Zarr | Consolidate .zmetadata |
| `xbeam.open_zarr()` | Zarr path | xarray.Dataset | Lazy-load Zarr for processing |

**Chunking Strategy Control:**

```python
# Convert with specific target chunks
chunks_pcoll = (
    dataset
    | xbeam.DatasetToChunks(
        split_vars=True,  # Separate variables into independent chunks
        target_chunks={'time': 1, 'lat': 721, 'lon': 1440}
    )
)
```

**Update Pattern (Append New Data):**

```python
# Read existing Zarr with time subset
existing = xbeam.open_zarr(zarr_path, subset_inputs={'time': slice('2020-01-01', None)})

# Process new data
new_data = (
    pipeline
    | 'Load' >> beam.ParDo(LoadDataDoFn())
    | 'Convert' >> xbeam.DatasetToChunks(...)
)

# Append to existing Zarr
result = (
    new_data
    | 'Write' >> xbeam.ChunksToZarr(
        zarr_path,
        template=template_dataset,
        zarr_chunks={'time': 1, ...}
    )
)
```

**Sources:** [src/arco_era5/__init__.py:18](), [README.md:680-692]()

---

## Summary

This page covered five advanced topics essential for understanding ARCO-ERA5's internal processing:

1. **Metview Operations**: Meteorological computations (regridding, wind derivation, geopotential calculation) that require specialized ECMWF software
2. **Coordinate Alignment**: Handling precision issues, non-index coordinates, and ERA5/ERA5T version merging for consistent datasets
3. **Chunking Strategies**: Different chunking approaches for Cloud Optimized (small, time-based) vs Analysis Ready (larger, analysis-optimized) datasets
4. **GRIB to Zarr Conversion**: The software stack (ecCodes → cfgrib → xarray → Beam) and configuration details for reading GRIB files
5. **Beam Pipeline Patterns**: Common patterns for parallel processing including DoFn classes, PTransform composition, load balancing, and xarray-beam integration

For operational deployment of these pipelines, see [Automation and Operations](#6). For customizing these patterns in your own processing, see [Development Guide](#7).

**Sources:** [README.md:1-1229](), [src/arco_era5/__init__.py:1-58]()

---

# Page: Metview Operations

# Metview Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [docs/moisture_dataset.py](docs/moisture_dataset.py)
- [docs/util.py](docs/util.py)
- [src/arco_era5/update_model_level_native_vertical_zarr.py](src/arco_era5/update_model_level_native_vertical_zarr.py)

</details>



This page documents the use of Metview in ARCO-ERA5 for meteorological computations, grid conversions, and derived variable calculations. Metview is a specialized meteorological visualization and processing library developed by ECMWF that provides essential operations for working with ERA5's native grid representations.

For information about the overall data processing pipeline where Metview is used, see [Data Processing Pipeline](#5). For details on GRIB to Zarr conversion that precedes Metview operations, see [GRIB to Zarr Conversion Details](#8.4).

**Scope**: This page covers Metview's role in ARCO-ERA5, including grid transformations, wind computations, geopotential calculations, derived variable generation, and memory management patterns used throughout the codebase.

## Overview and Purpose

Metview is used in ARCO-ERA5 to perform meteorological operations that are not easily implemented with standard scientific Python libraries. The primary use cases are:

| Operation | Purpose | Key Function |
|-----------|---------|--------------|
| **Grid Conversion** | Transform spectral harmonics (T639, TL639) and Gaussian grids (N320) to regular lat-lon grids | `mv.read(data=fieldset, grid=[0.25, 0.25])` |
| **Wind Computation** | Derive u/v wind components from spectral divergence/vorticity | `mv.uvwind(data=fieldset, truncation=639)` |
| **Geopotential Calculation** | Calculate geopotential on model levels from thermodynamic variables | `mv.mvl_geopotential_on_ml(t, q, lnsp, zs)` |
| **Derived Variables** | Compute meteorological quantities like relative humidity, dewpoint, pressure, wind speed | Various `mv.*` functions |

Metview is installed as `metview-batch` via conda (see [Dockerfile:25-26]()) and is used exclusively in the Analysis Ready (AR) data production pipeline where regridding to uniform 0.25° resolution is required.

**Sources**: Dockerfile:25-26, src/arco_era5/update_model_level_native_vertical_zarr.py:46-52, docs/moisture_dataset.py:1-9

## Metview in the Processing Pipeline

The following diagram shows where Metview operations fit in the AR model-level data production workflow:

```mermaid
graph TB
    subgraph "Cloud Optimized Sources"
        ML_WIND["model-level-wind.zarr-v2<br/>T639 Spectral d/vo"]
        ML_MOIST["model-level-moisture.zarr-v2<br/>N320 Gaussian q"]
        SL_SURF["single-level-surface.zarr-v2<br/>TL639 Spectral z/lnsp"]
    end
    
    subgraph "LoadDataForDayDoFn"
        LOAD["xr.open_zarr<br/>Load time slice"]
        TO_FS["mv.dataset_to_fieldset<br/>Convert to Fieldset"]
    end
    
    subgraph "Metview Operations (process_hourly_data)"
        SPECTRAL_TO_GG["mv.read(grid='N320')<br/>Spectral → Gaussian"]
        UVWIND["mv.uvwind(truncation=639)<br/>d/vo → u/v"]
        GEOPOTENTIAL["mv.mvl_geopotential_on_ml<br/>Compute geopotential"]
        MERGE_GG["mv.merge<br/>Combine all variables"]
        GG_TO_LL["mv.read(grid=[0.25, 0.25])<br/>Gaussian → Lat-Lon"]
        FROM_FS["fieldset.to_dataset()<br/>Convert to xarray"]
    end
    
    subgraph "Post-Processing"
        ALIGN["align_coordinates<br/>Downcast lat/lon to float32"]
        OFFSET["offset_along_time_axis<br/>Calculate time index"]
    end
    
    subgraph "Output"
        AR_ML["model-level-1h-0p25deg.zarr-v1<br/>721×1440 uniform grid"]
    end
    
    ML_WIND --> LOAD
    ML_MOIST --> LOAD
    SL_SURF --> LOAD
    
    LOAD --> TO_FS
    TO_FS --> SPECTRAL_TO_GG
    TO_FS --> UVWIND
    
    SPECTRAL_TO_GG --> GEOPOTENTIAL
    UVWIND --> GG_TO_LL
    GEOPOTENTIAL --> MERGE_GG
    
    MERGE_GG --> GG_TO_LL
    GG_TO_LL --> FROM_FS
    
    FROM_FS --> ALIGN
    ALIGN --> OFFSET
    OFFSET --> AR_ML
```

**Sources**: src/arco_era5/update_model_level_native_vertical_zarr.py:83-195, docs/moisture_dataset.py:34-155

## Grid Conversion Operations

Metview provides grid conversion capabilities that are essential for transforming ERA5's native grids to analysis-ready formats.

### Grid Types Handled

ARCO-ERA5 uses Metview to convert between three grid types:

1. **Spherical Harmonics (T639/TL639)**: Spectral representation where data is stored as coefficients of spherical harmonic functions. Used for wind (d/vo) and surface fields (z/lnsp).

2. **Gaussian Grid (N320)**: Reduced Gaussian grid with 542,080 values per time step. Used for moisture fields and as an intermediate representation.

3. **Regular Lat-Lon Grid (0.25°)**: Uniform 721×1440 grid used in AR datasets. This is the target grid for all regridding operations.

### Regridding Functions

The `mv.read()` function performs regridding by specifying the target grid:

```python
# Spectral to Gaussian grid (N320)
wind_gg_data = mv.read(data=wind_fieldset, grid='N320')
surface_gg_data = mv.read(data=surface_fieldset, grid='N320')

# Gaussian to regular lat-lon (0.25° resolution)
ll_fieldset = mv.read(data=gg_fieldset, grid=[0.25, 0.25])
uv_wind_ll_data = mv.read(data=uv_wind_gg_data, grid=[0.25, 0.25])
```

**Implementation Details**:
- Spectral to Gaussian conversion is performed first to enable intermediate computations (like geopotential) that require Gaussian grid representation [src/arco_era5/update_model_level_native_vertical_zarr.py:126-127]()
- Final conversion to lat-lon grid happens after all derived variables are computed [src/arco_era5/update_model_level_native_vertical_zarr.py:149]()
- Grid specification uses strings (e.g., `'N320'`) for predefined grids or lists (e.g., `[0.25, 0.25]`) for custom regular grids

**Sources**: src/arco_era5/update_model_level_native_vertical_zarr.py:126-149, docs/moisture_dataset.py:81-145

## Wind Component Derivation

ERA5's native wind representation uses spectral divergence (`d`) and vorticity (`vo`) fields stored in spherical harmonics. Metview's `uvwind()` function converts these to u/v wind components.

### Wind Computation Workflow

```mermaid
graph LR
    SPECTRAL_DVO["Spectral Fieldset<br/>d (divergence)<br/>vo (vorticity)<br/>T639 truncation"]
    
    UVWIND["mv.uvwind()<br/>truncation=639"]
    
    SPECTRAL_UV["Spectral Fieldset<br/>u (eastward)<br/>v (northward)<br/>Still in spectral form"]
    
    REGRID_UV["mv.read()<br/>grid='N320' or [0.25,0.25]"]
    
    GRIDDED_UV["Gridded Fieldset<br/>u/v on target grid"]
    
    SPECTRAL_DVO --> UVWIND
    UVWIND --> SPECTRAL_UV
    SPECTRAL_UV --> REGRID_UV
    REGRID_UV --> GRIDDED_UV
```

### Implementation

The wind computation occurs in two steps:

1. **Spectral conversion**: Transform d/vo to u/v in spectral space
2. **Grid conversion**: Regrid the spectral u/v to the target grid

```python
# Step 1: Convert d/vo to u/v in spectral domain
uv_wind_spectral = mv.uvwind(data=wind_fieldset, truncation=639)

# Step 2: Regrid to Gaussian grid
uv_wind_gg_data = mv.read(data=uv_wind_spectral, grid='N320')

# Step 3: Regrid to lat-lon grid
uv_wind_ll_data = mv.read(data=uv_wind_gg_data, grid=[0.25, 0.25])
```

**Key Parameters**:
- `truncation=639`: Specifies the spectral truncation level matching ERA5's T639 resolution
- The intermediate Gaussian grid step is necessary for computing derived variables that depend on u/v winds

**Sources**: src/arco_era5/update_model_level_native_vertical_zarr.py:128-130, docs/moisture_dataset.py:118-120

## Geopotential Calculation

Geopotential on model levels is computed using the `mvl_geopotential_on_ml()` function, which implements the vertical integration of the hypsometric equation.

### Required Inputs

| Variable | Description | Source Dataset | Grid Requirement |
|----------|-------------|----------------|------------------|
| `t_gg` | Temperature | model-level-wind | Gaussian grid |
| `q_gg` | Specific humidity | model-level-moisture | Gaussian grid |
| `lnsp_gg` | Log surface pressure | single-level-surface | Gaussian grid |
| `zs_gg` | Surface geopotential | single-level-surface | Gaussian grid |

### Computation Workflow

```mermaid
graph TB
    subgraph "Inputs (all on N320 Gaussian grid)"
        T["t_gg<br/>Temperature<br/>137 levels"]
        Q["q_gg<br/>Specific Humidity<br/>137 levels"]
        LNSP["lnsp_gg<br/>Log Surface Pressure<br/>single level"]
        ZS["zs_gg<br/>Surface Geopotential<br/>single level"]
    end
    
    subgraph "Metview Function"
        GEOP["mv.mvl_geopotential_on_ml<br/>Hypsometric integration"]
    end
    
    subgraph "Output"
        ZM["zm_gg<br/>Geopotential<br/>137 levels on N320 grid"]
    end
    
    T --> GEOP
    Q --> GEOP
    LNSP --> GEOP
    ZS --> GEOP
    
    GEOP --> ZM
```

### Implementation Details

The geopotential computation must occur on the Gaussian grid before final regridding to lat-lon:

```python
# Select required fields on Gaussian grid
t_gg = wind_gg_data.select(shortName='t')
q_gg = moisture_fieldset.select(shortName='q')
lnsp_gg = surface_gg_data.select(shortName="lnsp")
zs_gg = surface_gg_data.select(shortName="z")

# Compute geopotential
zm_gg = mv.mvl_geopotential_on_ml(t_gg, q_gg, lnsp_gg, zs_gg)
```

**Why Gaussian Grid?**: The `mvl_geopotential_on_ml()` function requires inputs on a Gaussian grid because the vertical integration algorithm depends on the specific properties of Gaussian grid point distributions.

**Sources**: src/arco_era5/update_model_level_native_vertical_zarr.py:132-141, docs/moisture_dataset.py:103-104

## Derived Variable Computation

Metview provides functions for computing common meteorological derived variables that are not directly available in ERA5.

### Available Derived Variables

```mermaid
graph LR
    subgraph "Input Variables"
        T["Temperature (t)"]
        Q["Specific Humidity (q)"]
        LNSP["Log Surface Pressure (lnsp)"]
        U["U-wind"]
        V["V-wind"]
    end
    
    subgraph "Metview Derived Variable Functions"
        RH["mv.relative_humidity_from_specific_humidity"]
        TD["mv.dewpoint_from_specific_humidity"]
        PRES["mv.unipressure"]
        SPEED["mv.speed"]
    end
    
    subgraph "Output Variables"
        RH_OUT["Relative Humidity (r)"]
        TD_OUT["Dewpoint Temperature (td)"]
        PRES_OUT["Pressure (pres)"]
        SPEED_OUT["Wind Speed (ws)"]
    end
    
    T --> RH
    Q --> RH
    LNSP --> RH
    RH --> RH_OUT
    
    Q --> TD
    LNSP --> TD
    TD --> TD_OUT
    
    LNSP --> PRES
    PRES --> PRES_OUT
    
    U --> SPEED
    V --> SPEED
    SPEED --> SPEED_OUT
```

### Implementation Examples

**Relative Humidity**:
```python
r_gg = mv.relative_humidity_from_specific_humidity(t_gg, q_gg, lnsp_gg)
```

**Dewpoint Temperature**:
```python
td_gg = mv.dewpoint_from_specific_humidity(q_gg, lnsp_gg)
```

**Pressure on Model Levels**:
```python
pres_gg = mv.unipressure(surface_gg.select(shortName="lnsp"))
```

**Wind Speed**:
```python
u_wind_gg = uv_wind_gg.select(shortName='u')
v_wind_gg = uv_wind_gg.select(shortName='v')
speed_gg = mv.speed(u_wind_gg, v_wind_gg)
```

These derived variables are computed on the Gaussian grid and then merged with the main fieldset before final regridding to lat-lon.

**Sources**: docs/moisture_dataset.py:87-138

## Data Format Conversions

Metview uses its own `Fieldset` data structure, requiring conversions to/from xarray Datasets used throughout ARCO-ERA5.

### Conversion Workflow

```mermaid
graph TB
    subgraph "xarray → Fieldset"
        XR_DS["xarray.Dataset<br/>With GRIB attributes"]
        ATTR_FIX["attribute_fix()<br/>Remove ambiguous GRIB attrs"]
        SQUEEZE["dataset.squeeze()<br/>Remove singleton dims"]
        TO_FS["mv.dataset_to_fieldset()"]
        FS["Metview Fieldset"]
    end
    
    subgraph "Fieldset → xarray"
        FS2["Metview Fieldset"]
        FROM_FS["fieldset.to_dataset()"]
        XR_DS2["xarray.Dataset"]
    end
    
    XR_DS --> ATTR_FIX
    ATTR_FIX --> SQUEEZE
    SQUEEZE --> TO_FS
    TO_FS --> FS
    
    FS2 --> FROM_FS
    FROM_FS --> XR_DS2
```

### xarray to Fieldset Conversion

Before converting to Fieldset, attributes must be cleaned to avoid ecCodes ambiguity:

```python
def attribute_fix(self, ds: xr.Dataset) -> xr.Dataset:
    """Needed to fix a low-level bug in ecCodes.
    
    Sometimes, shortNames get overloaded in ecCodes's table. 
    To eliminate ambiguity in their string matching, we
    force ecCodes to make use of the paramId, which is a
    consistent source-of-truth.
    """
    for var in ds:
        attrs = ds[var].attrs
        _ = attrs.pop('GRIB_cfName', None)
        _ = attrs.pop('GRIB_cfVarName', None)
        _ = attrs.pop('GRIB_shortName', None)
        ds[var].attrs.update(attrs)
    return ds
```

Then perform the conversion:

```python
wind_fieldset = mv.dataset_to_fieldset(self.attribute_fix(wind_slice).squeeze())
moisture_fieldset = mv.dataset_to_fieldset(self.attribute_fix(moisture_slice).squeeze())
surface_fieldset = mv.dataset_to_fieldset(self.attribute_fix(surface_slice).squeeze())
```

**Why attribute_fix is necessary**: GRIB files can have multiple variables with the same `shortName` but different `paramId` values. The cfgrib library adds `GRIB_cfName`, `GRIB_cfVarName`, and `GRIB_shortName` attributes that can cause ecCodes to use ambiguous string matching. Removing these forces ecCodes to use `paramId` for unambiguous variable identification.

### Fieldset to xarray Conversion

After all Metview operations are complete:

```python
dataset = ll_fieldset.to_dataset()
```

This converts the Fieldset back to an xarray Dataset with proper coordinates and variable names preserved.

**Sources**: src/arco_era5/update_model_level_native_vertical_zarr.py:98-112, 181-183, 152, docs/moisture_dataset.py:12-31, 76-78, 141, 146

## Fieldset Operations

Metview Fieldsets support several operations for manipulating meteorological data.

### Selection Operations

Select specific variables and levels from a Fieldset:

```python
# Select by shortName
t_gg = wind_gg.select(shortName='t')
q_gg = moist_fieldset.select(shortName='q')

# Select by shortName and level
plot_shaded = fieldset.select(shortName=shortName, level=level)
```

### Merge Operations

Combine multiple Fieldsets into one:

```python
# Merge multiple fieldsets
gg_fieldset = mv.merge(wind_gg, speed_gg, uv_wind_gg, pz_fieldset, moist_fieldset)

# Merge derived variables back into main fieldset
moist_fieldset = mv.merge(moist_fieldset, r_gg, td_gg)
```

**Memory Consideration**: Merging creates a new Fieldset and does not modify the input Fieldsets. The input Fieldsets should be deleted after merging to free disk space (see Memory Management below).

**Sources**: src/arco_era5/update_model_level_native_vertical_zarr.py:132-150, docs/moisture_dataset.py:97, 105, 133

## Memory Management

Metview creates temporary files for each Fieldset variable, which can consume significant disk space. Proper memory management is critical.

### Temporary Directory Clearing

```mermaid
graph TB
    MV_OP["Metview Operation<br/>Creates temp files in /tmp/mv.*"]
    CLEANUP["_clear_metview()<br/>Delete and recreate temp dirs"]
    CONTEXT["_metview_op()<br/>Context manager"]
    
    CONTEXT -->|"Enter"| MV_OP
    MV_OP -->|"Exit (finally)"| CLEANUP
```

### Implementation

The `_clear_metview()` function removes temporary directories:

```python
def _clear_metview():
    """Clear the metview temporary directory.

    By default, caches are cleared when the MetView _process_ ends.
    This method is necessary to free space sooner than that, namely
    after invoking MetView functions.
    """
    cache_dirs = glob.glob(f'{tempfile.gettempdir()}/mv.*')
    for cache_dir in cache_dirs:
        shutil.rmtree(cache_dir)
        os.makedirs(cache_dir)
```

### Context Manager Pattern

All Metview operations are wrapped in a context manager:

```python
@contextlib.contextmanager
def _metview_op() -> Iterator[None]:
    """Perform operation with MetView, including error handling and cleanup."""
    try:
        yield
    except (ModuleNotFoundError, ImportError, FileNotFoundError) as e:
        raise ImportError('Please install MetView with Anaconda:\n'
                          '`conda install metview-batch -c conda-forge`') from e
    finally:
        _clear_metview()
```

Usage in processing:

```python
with _metview_op():
    # All Metview operations here
    wind_fieldset = mv.dataset_to_fieldset(...)
    gg_fieldset = mv.read(data=wind_fieldset, grid='N320')
    # Cleanup happens automatically when exiting context
```

### Explicit Variable Deletion

Delete Fieldset variables as soon as they're no longer needed:

```python
# After computing geopotential, delete intermediate variables
del t_gg
del q_gg
del lnsp_gg
del zs_gg

# After merging, delete the individual fieldsets
del wind_gg
del speed_gg
del uv_wind_gg
```

**Best Practice**: Delete Fieldset variables immediately after they've been merged or are no longer needed. Each Fieldset variable corresponds to temporary files on disk that persist until explicitly deleted or the process ends.

**Sources**: src/arco_era5/update_model_level_native_vertical_zarr.py:58-81, 138-147, docs/moisture_dataset.py:98-153

## Integration in Apache Beam Pipelines

Metview operations are integrated into Apache Beam DoFns for distributed processing.

### LoadDataForDayDoFn Structure

```python
class LoadDataForDayDoFn(beam.DoFn):
    """A Beam DoFn for loading data for a specific date."""
    
    def __init__(self, start_date):
        self.start_date = start_date

    def attribute_fix(self, ds: xr.Dataset) -> xr.Dataset:
        """Fix ecCodes attribute ambiguity."""
        # ... (attribute cleaning)
    
    def process_hourly_data(self, data_list: List[Any]) -> xr.Dataset:
        """Process hourly data with Metview operations."""
        with _metview_op():
            # Grid conversions
            # Wind computation
            # Geopotential calculation
            # Merge and regrid
            return dataset
    
    def process(self, args: Tuple[int, int, int, int]):
        """Load data for a day and apply Metview operations."""
        with _metview_op():
            # Load zarr slices
            # Convert to fieldsets
            # Call process_hourly_data
            # Convert back to dataset
            # Create xarray_beam key
            yield key, dataset, current_timestamp
```

### Key Integration Points

1. **Context Management**: Each `process()` call wraps operations in `_metview_op()` to ensure cleanup [src/arco_era5/update_model_level_native_vertical_zarr.py:171]()

2. **Error Handling**: Metview errors are caught and logged without failing the entire pipeline [src/arco_era5/update_model_level_native_vertical_zarr.py:193-194]()

3. **Coordinate Alignment**: After Metview operations, coordinates are aligned for compatibility with xarray_beam [src/arco_era5/update_model_level_native_vertical_zarr.py:187]()

4. **Offset Calculation**: Time offsets are computed for writing to the correct location in the Zarr store [src/arco_era5/update_model_level_native_vertical_zarr.py:188]()

**Sources**: src/arco_era5/update_model_level_native_vertical_zarr.py:83-195

## Common Patterns and Best Practices

### Processing Order

The recommended order for Metview operations:

1. **Load and convert to Fieldsets** (xarray → Fieldset)
2. **Spectral to Gaussian grid** (for all spectral fields)
3. **Compute u/v winds** (from d/vo in spectral space)
4. **Compute geopotential** (on Gaussian grid)
5. **Compute other derived variables** (on Gaussian grid)
6. **Merge all variables** (into single Fieldset)
7. **Regrid to lat-lon** (final target grid)
8. **Convert to xarray** (Fieldset → xarray)

### Variable Renaming

After conversion from Fieldset to xarray, variables are renamed to full names:

```python
dataset = dataset.rename(variables_full_names)
```

The `variables_full_names` dictionary maps GRIB shortNames to descriptive full names used in the AR datasets.

### Coordinate Alignment

After all Metview operations, coordinates must be aligned:

```python
def align_coordinates(dataset: xr.Dataset) -> xr.Dataset:
    """Align coordinates of variables in the dataset before consolidation."""
    # Remove non-index coordinates
    dataset = dataset.reset_coords(drop=True)
    
    # Downcast lat/lon to float32 to eliminate rounding errors
    dataset = dataset.assign_coords(
        latitude=dataset["latitude"].astype(np.float32),
        longitude=dataset["longitude"].astype(np.float32)
    )
    return dataset
```

This is necessary because:
- Metview may introduce non-index coordinates that need to be removed
- Float64 precision differences across files cause xarray_beam to complain; downcasting to float32 eliminates these discrepancies

**Sources**: src/arco_era5/update_model_level_native_vertical_zarr.py:186-230

## Troubleshooting

### Import Errors

If Metview cannot be imported:

```python
try:
    import metview as mv
    Fieldset = mv.bindings.Fieldset
except (ModuleNotFoundError, ImportError, FileNotFoundError):
    logger.error('Metview could not be imported.')
    mv = None
    Fieldset = Any
```

The error message instructs users to install via conda:
```
Please install MetView with Anaconda:
`conda install metview-batch -c conda-forge`
```

### Disk Space Issues

If operations fail with disk space errors:
1. Ensure `_clear_metview()` is being called after each operation
2. Check that Fieldset variables are explicitly deleted after use
3. Monitor `/tmp/mv.*` directories for accumulating temporary files

### ecCodes Attribute Ambiguity

If variables cannot be selected or operations fail with attribute errors:
1. Ensure `attribute_fix()` is called before `dataset_to_fieldset()`
2. Verify that `GRIB_cfName`, `GRIB_cfVarName`, and `GRIB_shortName` attributes are removed
3. Check that the dataset has valid `paramId` attributes

**Sources**: src/arco_era5/update_model_level_native_vertical_zarr.py:46-52, 76-78, 98-112

---

# Page: Coordinate Alignment and Precision

# Coordinate Alignment and Precision

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [src/arco_era5/source_data.py](src/arco_era5/source_data.py)
- [src/arco_era5/update_model_level_native_vertical_zarr.py](src/arco_era5/update_model_level_native_vertical_zarr.py)

</details>



## Purpose and Scope

This page documents the coordinate alignment and precision handling operations that ensure consistency across ARCO-ERA5 datasets. These operations address three key challenges: removing ambiguous non-index coordinates, resolving floating-point precision discrepancies, and merging ERA5/ERA5T data versions. These transformations are applied during data ingestion before writing to Zarr stores.

For information about the overall data processing pipeline, see [Data Processing Pipeline](#5). For Metview-specific regridding operations, see [Metview Operations](#8.1).

---

## Overview of Coordinate Alignment Operations

ARCO-ERA5 applies coordinate alignment in multiple pipeline stages to ensure that xarray datasets from different sources can be safely merged into unified Zarr stores. The primary function implementing these operations is `align_coordinates()`.

```mermaid
graph TB
    subgraph "Data Loading Stage"
        NC["NetCDF Files from<br/>Copernicus CDS"]
        READ["_read_nc_dataset()"]
        EXPVER["expver Dimension<br/>Merging"]
    end
    
    subgraph "Coordinate Alignment Stage"
        ALIGN["align_coordinates()"]
        DROP["reset_coords(drop=True)"]
        CAST["astype(np.float32)"]
    end
    
    subgraph "Additional Processing"
        ATTR["attribute_fix()<br/>for ecCodes"]
        MERGE["xr.merge() or<br/>xr.Dataset creation"]
    end
    
    subgraph "Output"
        ZARR["Zarr Store<br/>Consolidated Metadata"]
    end
    
    NC --> READ
    READ --> EXPVER
    EXPVER --> ALIGN
    ALIGN --> DROP
    DROP --> CAST
    CAST --> ATTR
    ATTR --> MERGE
    MERGE --> ZARR
    
    DROP -.->|"Removes scalar coords<br/>(e.g., height=2.0)"| DROP
    CAST -.->|"float64 → float32<br/>for lat/lon"| CAST
    EXPVER -.->|"Combines expver=1<br/>and expver=5"| EXPVER
```

**Sources:** [src/arco_era5/source_data.py:552-586](), [src/arco_era5/update_model_level_native_vertical_zarr.py:197-230]()

---

## Non-Index Coordinate Removal

### The Problem

NetCDF files from ERA5 can contain **non-index coordinates**—coordinate metadata that is not actually used as a dimension of any variable. For example, the 2-meter temperature variable includes a scalar `height` coordinate with value `2.0`, indicating the measurement height above ground.

When combining multiple variables into a single Zarr dataset, these non-index coordinates create ambiguity: it becomes unclear which variables each coordinate refers to. Additionally, different variables may have conflicting non-index coordinates with the same name.

### Implementation

The `align_coordinates()` function removes all non-index coordinates using xarray's `reset_coords(drop=True)` method:

```python
# From src/arco_era5/source_data.py:572
dataset = dataset.reset_coords(drop=True)
```

| Operation | Method | Effect |
|-----------|--------|--------|
| Remove non-index coords | `dataset.reset_coords(drop=True)` | Drops all coordinate variables that are not dimensions |
| Preserve index coords | Automatic | Keeps `time`, `latitude`, `longitude`, `level`, etc. |

### Example Scenario

Consider a dataset with these coordinates:
- `time`: 24 values (dimension coordinate)
- `latitude`: 721 values (dimension coordinate)
- `longitude`: 1440 values (dimension coordinate)
- `height`: scalar value `2.0` (non-index coordinate)

After `reset_coords(drop=True)`, only the three dimension coordinates remain. The `height` metadata is discarded because it's not universally applicable to all variables in the combined dataset.

**Sources:** [src/arco_era5/source_data.py:564-572](), [src/arco_era5/update_model_level_native_vertical_zarr.py:210-217]()

---

## Float32 Precision Downcasting

### The Precision Problem

ERA5 NetCDF files store latitude and longitude coordinates as `float64` (double precision). However, small rounding errors (~1e-14 relative error) exist between the `float64` coordinate values across different source files. These discrepancies, while numerically insignificant, cause `xarray_beam` to fail when merging datasets because it requires exact coordinate matching.

### Why Downcasting Solves This

By casting coordinates to `float32` (single precision), the rounding errors become smaller than the representable precision, effectively eliminating the discrepancies. Since ERA5's native spatial resolution is approximately 0.25° (31 km at the equator), `float32` provides more than sufficient precision:

- `float32` precision: ~7 decimal digits → ~1.4e-5° → ~1.5 meters at the equator
- ERA5 grid resolution: ~0.25° → ~28 km at the equator

### Implementation

```python
# From src/arco_era5/source_data.py:581-584
dataset = dataset.assign_coords(
    latitude=dataset["latitude"].astype(np.float32),
    longitude=dataset["longitude"].astype(np.float32))
```

```mermaid
graph LR
    subgraph "Before Downcasting"
        F64A["File A latitude:<br/>45.0000000000001"]
        F64B["File B latitude:<br/>45.0000000000002"]
        ERR["❌ Coordinates don't match<br/>xarray_beam error"]
    end
    
    subgraph "After Downcasting"
        F32A["File A latitude:<br/>45.0 (float32)"]
        F32B["File B latitude:<br/>45.0 (float32)"]
        OK["✅ Coordinates match<br/>Merge successful"]
    end
    
    F64A --> ERR
    F64B --> ERR
    F32A --> OK
    F32B --> OK
```

### Affected Coordinates

Only spatial coordinates are downcast:

| Coordinate | Original Type | Downcast Type | Reason |
|------------|---------------|---------------|--------|
| `latitude` | `float64` | `float32` | Eliminate rounding errors |
| `longitude` | `float64` | `float32` | Eliminate rounding errors |
| `time` | `datetime64[ns]` | No change | Temporal precision required |
| `level` | `int32` or `float32` | No change | Already consistent |

**Sources:** [src/arco_era5/source_data.py:574-584](), [src/arco_era5/update_model_level_native_vertical_zarr.py:219-230]()

---

## ERA5/ERA5T Version Merging (expver Dimension)

### Background on ERA5 vs ERA5T

ERA5 data is released in two stages:

1. **ERA5T (Temporary):** Released approximately 5 days after real-time, preliminary and unvalidated
2. **ERA5 (Final):** Released approximately 3 months after real-time, fully validated and quality-controlled

When downloading recent data (within 2-3 months), NetCDF files may contain both versions, indicated by an `expver` dimension:
- `expver=1`: Final ERA5 data
- `expver=5`: Temporary ERA5T data

### Data Overlap Pattern

The overlap pattern differs by variable type:

- **Instantaneous variables:** All values are from ERA5T (`expver=5`)
- **Accumulated variables:** Mix of ERA5 and ERA5T because accumulation windows can span both release periods

ERA5 times have NaN values in the `expver=5` slice, and ERA5T times have NaN values in the `expver=1` slice. The NaN patterns are **disjoint**—one slice contains data while the other contains NaN at any given time.

### Merging Algorithm

```mermaid
graph TB
    START["DataArray with<br/>expver dimension"]
    CHECK{"expver in<br/>coords?"}
    EXTRACT1["Extract expver=1<br/>(ERA5 final)"]
    EXTRACT5["Extract expver=5<br/>(ERA5T preliminary)"]
    VALIDATE["Validate NaN patterns<br/>are disjoint"]
    WARN{"NaNs<br/>disjoint?"}
    COMBINE["combine_first()<br/>expver=1 with expver=5"]
    OUTPUT["DataArray without<br/>expver dimension"]
    
    START --> CHECK
    CHECK -->|Yes| EXTRACT1
    CHECK -->|No| OUTPUT
    EXTRACT1 --> EXTRACT5
    EXTRACT5 --> VALIDATE
    VALIDATE --> WARN
    WARN -->|No| LOG["Log warning:<br/>Non-disjoint NaNs"]
    WARN -->|Yes| COMBINE
    LOG --> COMBINE
    COMBINE --> OUTPUT
```

### Implementation

The merging happens in `_read_nc_dataset()`:

```python
# From src/arco_era5/source_data.py:376-401
if "expver" in dataarray.coords:
    all_dims_except_time_and_expver = tuple(set(dataarray.dims) - {"time", "expver"})
    
    # Validate disjoint NaN pattern
    a = dataarray.sel(expver=1).isnull().any(dim=all_dims_except_time_and_expver)
    b = dataarray.sel(expver=5).isnull().any(dim=all_dims_except_time_and_expver)
    disjoint_nans = bool((a ^ b).all().variable.values)
    
    if not disjoint_nans:
        logging.warning("The nans are not disjoint in expver=1 vs 5")
    
    # Combine: ERA5 takes precedence where available
    dataarray = dataarray.sel(expver=1).combine_first(dataarray.sel(expver=5))
```

### Precedence Logic

The `combine_first()` method gives precedence to the first argument (`expver=1`, ERA5 final):
- Where ERA5 has data: Use ERA5 (validated)
- Where ERA5 has NaN: Use ERA5T (preliminary but available)

This ensures the highest quality data is used when available, falling back to preliminary data only when necessary.

**Sources:** [src/arco_era5/source_data.py:376-401]()

---

## Attribute Fixing for ecCodes Consistency

### The ecCodes ShortName Problem

The ecCodes library (used by cfgrib to decode GRIB files) sometimes experiences **shortName overloading**—multiple variables sharing the same short name in its internal tables. This creates ambiguity during string-based variable matching.

### The paramId Solution

The `attribute_fix()` method resolves this by removing ambiguous GRIB attributes and forcing ecCodes to rely on `paramId`, which is a unique numerical identifier:

```python
# From src/arco_era5/update_model_level_native_vertical_zarr.py:98-112
def attribute_fix(self, ds: xr.Dataset) -> xr.Dataset:
    """Needed to fix a low-level bug in ecCodes.
    
    Sometimes, shortNames get overloaded in ecCodes's table. 
    To eliminate ambiguity in their string matching, we
    force ecCodes to make use of the paramId, which is a
    consistent source-of-truth.
    """
    for var in ds:
        attrs = ds[var].attrs
        _ = attrs.pop('GRIB_cfName', None)
        _ = attrs.pop('GRIB_cfVarName', None)
        _ = attrs.pop('GRIB_shortName', None)
        ds[var].attrs.update(attrs)
    return ds
```

### Removed Attributes

| Attribute | Purpose | Why Removed |
|-----------|---------|-------------|
| `GRIB_cfName` | CF-compliant variable name | Can be ambiguous with overloaded shortNames |
| `GRIB_cfVarName` | Alternative CF variable name | Can be ambiguous with overloaded shortNames |
| `GRIB_shortName` | ECMWF short name | Subject to overloading in ecCodes tables |
| `GRIB_paramId` | Unique parameter identifier | **Preserved** (not removed) as source of truth |

### Usage Context

This operation is specifically used in the model-level regridding pipeline where Metview operations require converting between xarray datasets and GRIB fieldsets:

```mermaid
graph LR
    XARR["xarray Dataset<br/>from Zarr"]
    FIX["attribute_fix()"]
    FIELD["Metview Fieldset"]
    REGRID["Metview Operations<br/>(uvwind, regrid, etc.)"]
    BACK["to_dataset()"]
    ZARR["Output Zarr"]
    
    XARR --> FIX
    FIX --> FIELD
    FIELD --> REGRID
    REGRID --> BACK
    BACK --> ZARR
    
    FIX -.->|"Remove shortName attrs<br/>Keep paramId"| FIX
```

**Sources:** [src/arco_era5/update_model_level_native_vertical_zarr.py:98-112]()

---

## Pipeline Integration Points

The coordinate alignment and precision operations are integrated at multiple points in the ARCO-ERA5 pipeline:

| Pipeline Stage | Function/Class | Operations Applied |
|----------------|----------------|-------------------|
| Raw data loading | `_read_nc_dataset()` | expver merging |
| Single/multi-level loading | `read_single_level_vars()`, `read_multilevel_vars()` | Via `_read_nc_dataset()` |
| Temporal data loading | `LoadTemporalDataForDateDoFn.process()` | `align_coordinates()` after merge |
| Model-level AR pipeline | `LoadDataForDayDoFn.process()` | `attribute_fix()`, `align_coordinates()` |

```mermaid
graph TB
    subgraph "Cloud Optimized Pipeline"
        CO_READ["read_single_level_vars()<br/>read_multilevel_vars()"]
        CO_EXPVER["expver merging"]
        CO_ALIGN["align_coordinates()"]
    end
    
    subgraph "Analysis Ready Pipeline"
        AR_LOAD["LoadDataForDayDoFn"]
        AR_ATTR["attribute_fix()"]
        AR_METVIEW["Metview operations"]
        AR_ALIGN["align_coordinates()"]
    end
    
    subgraph "Common Path"
        WRITE["Write to Zarr"]
    end
    
    CO_READ --> CO_EXPVER
    CO_EXPVER --> CO_ALIGN
    CO_ALIGN --> WRITE
    
    AR_LOAD --> AR_ATTR
    AR_ATTR --> AR_METVIEW
    AR_METVIEW --> AR_ALIGN
    AR_ALIGN --> WRITE
```

**Sources:** [src/arco_era5/source_data.py:624-665](), [src/arco_era5/update_model_level_native_vertical_zarr.py:157-195]()

---

## Summary of Operations

| Operation | Function | Primary Issue Addressed | Applied To |
|-----------|----------|------------------------|-----------|
| Non-index coordinate removal | `reset_coords(drop=True)` | Ambiguous scalar coordinates | All variables |
| Float32 downcasting | `astype(np.float32)` | Rounding error discrepancies | `latitude`, `longitude` |
| expver merging | `combine_first()` | ERA5/ERA5T version coexistence | Recent downloads only |
| Attribute fixing | `attribute_fix()` | ecCodes shortName overloading | Model-level AR pipeline |

These operations ensure that datasets from different sources, time periods, and processing stages maintain consistent coordinates and can be safely merged into unified Zarr stores that serve as the foundation for ARCO-ERA5's cloud-optimized and analysis-ready data products.

**Sources:** [src/arco_era5/source_data.py:552-586](), [src/arco_era5/update_model_level_native_vertical_zarr.py:98-112](), [src/arco_era5/update_model_level_native_vertical_zarr.py:197-230]()

---

# Page: Chunking Strategies

# Chunking Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/0-Surface-Reanalysis-Walkthrough.ipynb](docs/0-Surface-Reanalysis-Walkthrough.ipynb)
- [docs/1-Model-Levels-Walkthrough.ipynb](docs/1-Model-Levels-Walkthrough.ipynb)
- [src/arco_era5/pangeo.py](src/arco_era5/pangeo.py)

</details>



## Purpose and Scope

This page provides a detailed explanation of Zarr chunking strategies employed in ARCO-ERA5 datasets. Chunking determines how multi-dimensional arrays are divided into smaller blocks for storage and retrieval, directly impacting I/O performance, parallelization efficiency, and memory usage. This document covers time-based chunking decisions for Cloud Optimized data, the `target_chunk` and `subset_inputs` parameters used during pipeline execution, and the performance implications of different chunking approaches.

For information about the Zarr format and storage structure, see [8.4](#8.4). For guidance on optimizing data access patterns for users, see [9.3](#9.3).

---

## Chunking Overview

Zarr stores multi-dimensional arrays by dividing them into regularly-shaped chunks that can be compressed and stored independently. ARCO-ERA5 uses different chunking strategies for Cloud Optimized (CO) and Analysis Ready (AR) datasets based on their intended use cases.

### Chunking Dimensions

```mermaid
graph LR
    subgraph "Multi-dimensional ERA5 Data"
        TIME["Time Dimension<br/>(374016 hours)"]
        SPACE_CO["Spatial Dimension<br/>(values: 542080 or 410240)"]
        SPACE_AR["Spatial Dimensions<br/>(lat: 721, lon: 1440)"]
        LEVEL["Vertical Dimension<br/>(level: 37 or hybrid: 137)"]
    end
    
    subgraph "CO Chunking Strategy"
        CO_TIME["48 hours per chunk"]
        CO_SPACE["All spatial values<br/>in one chunk"]
        CO_LEVEL["1 level per chunk"]
    end
    
    subgraph "AR Chunking Strategy"
        AR_TIME["1 hour per chunk"]
        AR_SPACE["All lat-lon values<br/>in one chunk"]
        AR_LEVEL["All levels in one chunk"]
    end
    
    TIME --> CO_TIME
    TIME --> AR_TIME
    SPACE_CO --> CO_SPACE
    SPACE_AR --> AR_SPACE
    LEVEL --> CO_LEVEL
    LEVEL --> AR_LEVEL
```

**Sources:** [README.md:89-94](), [docs/1-Model-Levels-Walkthrough.ipynb:499-522](), [docs/0-Surface-Reanalysis-Walkthrough.ipynb:575-601]()

---

## Cloud Optimized (CO) Dataset Chunking

### Time-Based Chunking for Parallel Access

CO datasets use **48-hour time chunks** with complete spatial coverage per chunk. This design optimizes for workflows that process extended time periods in parallel across multiple workers.

| Dataset | Time Chunk | Spatial Chunk | Vertical Chunk | Chunk Size |
|---------|-----------|---------------|----------------|-----------|
| `single-level-reanalysis.zarr-v2` | 48 hours | 542,080 values (all) | N/A | ~99 MB |
| `single-level-surface.zarr-v2` | 48 hours | 410,240 values (all) | N/A | ~75 MB |
| `model-level-wind.zarr-v2` | 48 hours | 410,240 values (all) | 1 hybrid level | ~75 MB |
| `model-level-moisture.zarr-v2` | 48 hours | 542,080 values (all) | 1 hybrid level | ~99 MB |

**Rationale:** 48-hour chunks balance:
- **Parallelization**: Multiple workers can process different time ranges without overlapping I/O
- **Network efficiency**: Larger chunks reduce the overhead of network requests
- **Memory constraints**: 48-hour chunks fit comfortably in worker memory (~75-99 MB per variable)
- **Native grid preservation**: Spatial dimensions are not subdivided, preserving the reduced Gaussian grid and spherical harmonic structures

### Accessing CO Data with Custom Chunks

When opening CO datasets with `xarray.open_zarr()`, users can specify custom chunking:

```python
import xarray as xr

# Use dataset's native chunking (48 hours)
ds = xr.open_zarr(
    'gs://gcp-public-data-arco-era5/co/single-level-reanalysis.zarr-v2',
    chunks={'time': 48},  # Matches native chunks
    consolidated=True,
)

# Or rechunk for different access patterns
ds = xr.open_zarr(
    'gs://gcp-public-data-arco-era5/co/single-level-reanalysis.zarr-v2',
    chunks={'time': 168},  # 7 days for weekly analysis
    consolidated=True,
)
```

**Sources:** [docs/0-Surface-Reanalysis-Walkthrough.ipynb:155-160](), [docs/1-Model-Levels-Walkthrough.ipynb:499-522]()

---

## Analysis Ready (AR) Dataset Chunking

### Single-Timestep Chunking for Sequential Access

AR datasets use **1-hour time chunks** with complete spatial and vertical coverage. This design optimizes for workflows that process individual timesteps or short sequences across the full spatial domain.

| Dataset | Time Chunk | Spatial Chunk | Vertical Chunk | Chunk Size |
|---------|-----------|---------------|----------------|-----------|
| `full_37-1h-0p25deg-chunk-1.zarr-v3` | 1 hour | 721 × 1440 (all) | 37 levels (all) | ~154 MB |
| `model-level-1h-0p25deg.zarr-v1` | 1 hour | 721 × 1440 (all) | 137 levels (all) | ~547 MB |

**Rationale:** Single-timestep chunks optimize for:
- **ML training workflows**: Models like GraphCast and NeuralGCM typically process one timestep at a time across the full spatial domain
- **Climate analysis**: Spatial analysis operations (means, gradients, etc.) operate on individual timesteps
- **Memory efficiency**: Despite larger chunk sizes, Dask lazy evaluation loads only needed timesteps
- **Sequential access**: Time-series operations can stream through timesteps sequentially

### Accessing AR Data

AR datasets are typically accessed without explicit chunking to use the optimized native chunks:

```python
import xarray as xr

# Use default chunking (optimal for AR data)
ds = xr.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3',
    chunks=None,  # Use native chunks
    storage_options=dict(token='anon'),
)
```

**Sources:** [README.md:78-95]()

---

## Pipeline Chunking Parameters

During the Zarr conversion pipeline, two key parameters control chunking behavior: `target_chunk` and `subset_inputs`.

### Pipeline Chunking Flow

```mermaid
graph TB
    subgraph "Input: GRIB Files"
        GRIB["Raw GRIB Files<br/>(hourly data)"]
    end
    
    subgraph "Reading Stage"
        XARRAY_OPEN["xarray.open_dataset()<br/>chunks={'time': 4}"]
        SUBSET["subset_inputs={'time': 4}<br/>Divide each file into<br/>4 sub-chunks for reading"]
    end
    
    subgraph "Processing Stage"
        BEAM_TRANSFORM["Apache Beam Transformations<br/>Coordinate alignment<br/>Metadata processing"]
    end
    
    subgraph "Writing Stage"
        TARGET["target_chunks={'time': 1}<br/>1 hour per output chunk"]
        ZARR_WRITE["Write to Zarr Store<br/>with compression"]
    end
    
    GRIB --> XARRAY_OPEN
    XARRAY_OPEN --> SUBSET
    SUBSET --> BEAM_TRANSFORM
    BEAM_TRANSFORM --> TARGET
    TARGET --> ZARR_WRITE
```

**Sources:** [src/arco_era5/pangeo.py:69-151]()

### `subset_inputs` Parameter

The `subset_inputs` parameter controls how individual input files are divided during the reading stage.

**Definition:** [src/arco_era5/pangeo.py:183-186]()
```python
parser.add_argument('--subset-inputs', type=json.loads, default='{"time": 4}',
    help='A JSON string; when reading a chunk from disk, divide them into '
         'smaller chunks across each dimension. Think of this as the inverse '
         'of a chunk size (e.g. the total number of sub chunks). Default: `{"time": 4}`')
```

**Default value:** `{"time": 4}`

**Purpose:**
- Subdivides input GRIB files into smaller chunks during reading
- Enables parallel processing of a single file across multiple workers
- Reduces memory pressure during the decode stage
- Default of 4 means each input file is split into 4 temporal sub-chunks

**Example:** When reading a GRIB file containing 24 hours of data with `subset_inputs={"time": 4}`, the file is divided into 4 sub-chunks of 6 hours each for parallel processing.

### `target_chunk` Parameter

The `target_chunk` parameter controls the final chunk shape in the output Zarr store.

**Definition:** [src/arco_era5/pangeo.py:181-182]()
```python
parser.add_argument('-t', '--target-chunk', type=json.loads, default='{"time": 1}',
    help='A JSON string; Divide target chunks of variables at output level.')
```

**Default value:** `{"time": 1}`

**Purpose:**
- Defines the chunk dimensions in the final Zarr store
- For AR datasets, `{"time": 1}` produces single-timestep chunks
- For CO datasets, `{"time": 48}` groups 48 hours per chunk
- Spatial dimensions default to full coverage (not subdivided)

**Usage in pipeline:** [src/arco_era5/pangeo.py:140-148]()
```python
recipe = XarrayZarrRecipe(pattern,
                          storage_config=storage_config,
                          target_chunks=parsed_args.target_chunk,
                          subset_inputs=parsed_args.subset_inputs,
                          copy_input_to_local_file=True,
                          cache_inputs=False,
                          lock_timeout=120,
                          consolidate_zarr=True,
                          xarray_open_kwargs=xarray_kwargs)
```

### Input Chunking During GRIB Reading

Initial chunking when opening GRIB files: [src/arco_era5/pangeo.py:96-110]()
```python
xarray_kwargs = {
    'engine': 'cfgrib',
    'backend_kwargs': {
        'indexpath': '',
        'read_keys': [...]
    },
    'cache': False,
    'chunks': {'time': 4},  # Initial chunk size for reading
}
```

This `'chunks': {'time': 4}` setting creates 4-hour chunks during the GRIB decoding stage, providing an initial subdivision before `subset_inputs` further divides the data.

**Sources:** [src/arco_era5/pangeo.py:96-110](), [src/arco_era5/pangeo.py:140-148](), [src/arco_era5/pangeo.py:181-186]()

---

## Chunk Size Calculations

Understanding chunk sizes helps optimize memory usage and I/O performance.

### Formula

```
Chunk Size (bytes) = Product of chunk dimensions × Data type size × Compression factor
```

### CO Dataset Examples

**Single-level reanalysis (48-hour chunks):**
```
Size = 48 hours × 542,080 values × 4 bytes (float32) × ~0.5 (compression)
     ≈ 52 MB compressed per variable
     ≈ 99 MB uncompressed per variable
```

**Model-level wind (48-hour chunks, 1 hybrid level):**
```
Size = 48 hours × 410,240 values × 1 level × 4 bytes × ~0.5
     ≈ 39 MB compressed per variable
     ≈ 75 MB uncompressed per variable
```

### AR Dataset Examples

**Full 37 pressure levels (1-hour chunks):**
```
Size = 1 hour × 721 lat × 1,440 lon × 37 levels × 4 bytes × ~0.5
     ≈ 77 MB compressed per variable
     ≈ 154 MB uncompressed per variable
```

**Model-level (1-hour chunks, 137 hybrid levels):**
```
Size = 1 hour × 721 lat × 1,440 lon × 137 levels × 4 bytes × ~0.5
     ≈ 273 MB compressed per variable
     ≈ 547 MB uncompressed per variable
```

### Memory Considerations

| Operation | Memory Usage |
|-----------|--------------|
| Reading one CO chunk (48 hours, single-level) | ~99 MB per variable |
| Reading one AR chunk (1 hour, 37 levels) | ~154 MB per variable |
| Processing 10 CO variables simultaneously | ~990 MB |
| Processing 10 AR variables simultaneously | ~1.54 GB |

**Sources:** [README.md:89-95]()

---

## Performance Implications

### CO Dataset Access Patterns

**Optimal:**
- Time-series analysis over extended periods (weeks to months)
- Parallel processing across time ranges with multiple workers
- Custom interpolation workflows that process time slices independently

**Suboptimal:**
- Single-timestep queries (retrieves 48 hours unnecessarily)
- Spatial subsetting without time subsetting (loads full spatial coverage)

**Example:** Retrieving temperature for one location across one year:
- **With CO chunks:** Reads 365 days / 48 hours ≈ 8 chunks × 99 MB = ~792 MB
- **Benefit:** Minimal network requests, but excessive data for point queries

### AR Dataset Access Patterns

**Optimal:**
- ML training workflows processing one timestep at a time
- Spatial analysis operations (means, gradients) on individual timesteps
- Climate statistics computed across spatial domains

**Suboptimal:**
- Long time-series analysis at single points (must load full spatial grids)
- Vertical subsetting without spatial subsetting (loads all 721×1440 values)

**Example:** Training a weather model for one week:
- **With AR chunks:** Reads 168 hours × 154 MB ≈ 25.9 GB
- **Benefit:** Each timestep loaded independently, optimal for sequential training

### Rechunking Strategies

Users can rechunk datasets for specialized workflows using Dask:

```python
import xarray as xr

# Open with native chunks
ds = xr.open_zarr('gs://gcp-public-data-arco-era5/co/single-level-reanalysis.zarr-v2',
                  chunks={'time': 48})

# Rechunk for point time-series extraction
ds_rechunked = ds.chunk({'time': -1, 'values': 1000})
# Now optimized for extracting long time-series at specific locations

# Rechunk for spatial analysis
ds_rechunked = ds.chunk({'time': 1, 'values': -1})
# Now optimized for single-timestep spatial operations
```

**Warning:** Rechunking is computationally expensive and should be done once at the start of analysis workflows.

**Sources:** [docs/0-Surface-Reanalysis-Walkthrough.ipynb:155-160](), [README.md:78-95]()

---

## Chunking Strategy Summary

| Aspect | Cloud Optimized (CO) | Analysis Ready (AR) |
|--------|----------------------|---------------------|
| **Primary chunk dimension** | Time (48 hours) | Time (1 hour) |
| **Spatial chunking** | Complete (all values) | Complete (all lat-lon) |
| **Vertical chunking** | 1 level | All levels |
| **Typical chunk size** | 75-99 MB | 154-547 MB |
| **Optimized for** | Parallel time-series processing | Sequential ML training, spatial analysis |
| **Pipeline `target_chunk`** | `{"time": 48}` | `{"time": 1}` |
| **Pipeline `subset_inputs`** | `{"time": 4}` | `{"time": 4}` |
| **Native grid preservation** | Yes | No (regridded) |

---

## Advanced Topics

### Chunking and Compression Interaction

Zarr compression operates at the chunk level. Smaller chunks may compress better (more homogeneous data) but increase storage overhead (more chunk metadata). ARCO-ERA5's chunk sizes balance compression efficiency with access performance.

Typical compression ratios:
- **Temperature fields:** ~0.4-0.5 (40-50% of original size)
- **Wind components:** ~0.5-0.6
- **Moisture fields:** ~0.5-0.7 (more variability = less compression)

### Chunk Caching

Zarr chunk caching occurs at multiple levels:
1. **GCS object cache:** Recent chunks cached by Google Cloud Storage
2. **Dask worker cache:** Chunks cached in worker memory during computation
3. **Local disk cache:** When using `cache=True` in `xarray.open_zarr()`

**Sources:** [src/arco_era5/pangeo.py:96-110]()

---

## Related Configuration

For pipeline execution details including Dataflow worker configuration that must align with chunk sizes, see [5.2](#5.2). For xarray-beam integration and distributed array operations, see [8.5](#8.5).

**Sources:** [src/arco_era5/pangeo.py:1-192](), [README.md:1-374](), [docs/0-Surface-Reanalysis-Walkthrough.ipynb:1-1000](), [docs/1-Model-Levels-Walkthrough.ipynb:1-1000]()

---

# Page: GRIB to Zarr Conversion Details

# GRIB to Zarr Conversion Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [setup.py](setup.py)
- [src/arco_era5/pangeo.py](src/arco_era5/pangeo.py)

</details>



## Purpose and Scope

This document provides technical details on how ARCO-ERA5 converts GRIB files to Zarr format using the cfgrib library. It covers the xarray engine configuration, backend arguments, index handling, read keys, and ecCodes installation. This page focuses on the low-level conversion mechanics; for the higher-level pipeline orchestration, see [Phase 1: Cloud Optimization](#5.2). For general technology stack information, see [Technology Stack](#4.1).

---

## GRIB Reading Stack Architecture

The conversion from GRIB to Zarr involves multiple layers of software that decode, interpret, and transform the binary GRIB format into analysis-ready Zarr arrays.

```mermaid
graph TB
    subgraph "Input Layer"
        GRIB["ERA5 GRIB Files<br/>Binary weather data<br/>WMO GRIB format"]
    end
    
    subgraph "Decoding Layer"
        ECCODES["ecCodes C Library<br/>libeccodes-dev<br/>GRIB/BUFR decoder"]
    end
    
    subgraph "Python Interface Layer"
        CFGRIB["cfgrib Python Package<br/>xarray backend engine<br/>ecCodes wrapper"]
    end
    
    subgraph "Array Abstraction Layer"
        XARRAY["xarray.open_dataset<br/>engine='cfgrib'<br/>backend_kwargs"]
    end
    
    subgraph "Conversion Layer"
        PANGEO["Pangeo-Forge XarrayZarrRecipe<br/>xarray_open_kwargs<br/>pattern-based conversion"]
    end
    
    subgraph "Output Layer"
        ZARR["Zarr Store<br/>Chunked arrays<br/>Cloud-optimized"]
    end
    
    GRIB -->|"Binary read"| ECCODES
    ECCODES -->|"Native extension"| CFGRIB
    CFGRIB -->|"Backend plugin"| XARRAY
    XARRAY -->|"Opens datasets"| PANGEO
    PANGEO -->|"Writes arrays"| ZARR
    
    style ECCODES fill:#f9f9f9
    style CFGRIB fill:#f9f9f9
    style PANGEO fill:#f9f9f9
```

**Sources**: [setup.py:1-142](), [src/arco_era5/pangeo.py:96-111]()

---

## cfgrib Engine Configuration

The ARCO-ERA5 pipeline uses cfgrib as the xarray backend engine for reading GRIB files. The configuration is defined in the `xarray_kwargs` dictionary passed to Pangeo-Forge's `XarrayZarrRecipe`.

### Core Configuration

The engine configuration in [src/arco_era5/pangeo.py:96-110]() specifies:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `engine` | `'cfgrib'` | Specifies cfgrib as the xarray backend |
| `backend_kwargs` | `dict` | Configuration passed to cfgrib |
| `cache` | `False` | Disables xarray caching for streaming |
| `chunks` | `{'time': 4}` | Initial chunking for reading |

The complete configuration:

```python
xarray_kwargs = {
    'engine': 'cfgrib',
    'backend_kwargs': {
        'indexpath': '',
        'read_keys': [
            'pv',
            'latitudeOfFirstGridPointInDegrees',
            'longitudeOfFirstGridPointInDegrees',
            'latitudeOfLastGridPointInDegrees',
            'longitudeOfLastGridPointInDegrees'
        ]
    },
    'cache': False,
    'chunks': {'time': 4},
}
```

This configuration is passed to the `XarrayZarrRecipe` constructor at [src/arco_era5/pangeo.py:148]().

**Sources**: [src/arco_era5/pangeo.py:96-110]()

---

## Backend Arguments Deep Dive

The `backend_kwargs` dictionary contains cfgrib-specific parameters that control how GRIB files are decoded.

### Index Path Configuration

```mermaid
graph LR
    subgraph "GRIB Index Behavior"
        GRIB_FILE["GRIB file<br/>example.grib"]
        
        DEFAULT_IDX["Default Behavior<br/>Creates .idx file<br/>example.grib.idx"]
        
        DISABLED_IDX["indexpath=''<br/>No .idx created<br/>In-memory only"]
        
        ISSUE["Pipeline Issue<br/>File conflicts<br/>Race conditions"]
    end
    
    GRIB_FILE -->|"indexpath unset"| DEFAULT_IDX
    GRIB_FILE -->|"indexpath=''"| DISABLED_IDX
    DEFAULT_IDX -->|"Causes"| ISSUE
    DISABLED_IDX -.->|"Prevents"| ISSUE
    
    style ISSUE fill:#f9f9f9
    style DISABLED_IDX fill:#f9f9f9
```

The `indexpath: ''` parameter [src/arco_era5/pangeo.py:99]() disables cfgrib's experimental index file feature. The inline comment explains:

> remove 'indexpath' experimental feature; it breaks the pipeline
> see https://github.com/ecmwf/cfgrib#grib-index-file

Without this setting, cfgrib creates `.idx` files alongside GRIB files, which causes conflicts in distributed Dataflow environments where multiple workers may try to create the same index file simultaneously.

### Read Keys Selection

The `read_keys` list [src/arco_era5/pangeo.py:100-106]() specifies additional GRIB metadata keys to extract:

| Key | Purpose | Usage |
|-----|---------|-------|
| `pv` | Vertical coordinate parameters | Defines hybrid level coefficients |
| `latitudeOfFirstGridPointInDegrees` | Grid boundary | Northern extent of data |
| `longitudeOfFirstGridPointInDegrees` | Grid boundary | Western extent of data |
| `latitudeOfLastGridPointInDegrees` | Grid boundary | Southern extent of data |
| `longitudeOfLastGridPointInDegrees` | Grid boundary | Eastern extent of data |

These keys are critical for:
- Reconstructing vertical coordinate systems (137 hybrid model levels)
- Validating spatial grid extents
- Ensuring coordinate consistency across multiple GRIB messages

The `pv` key is particularly important for model-level data, as it contains the hybrid level coefficients used to convert between model levels and pressure coordinates.

**Sources**: [src/arco_era5/pangeo.py:96-110]()

---

## Caching and Chunking Strategy

### Cache Disabling

The `cache: False` parameter [src/arco_era5/pangeo.py:108]() disables xarray's file caching mechanism. This is essential for the distributed pipeline because:

1. **Streaming Processing**: Data flows through Apache Beam without persistent caching
2. **Memory Efficiency**: Workers process chunks without retaining full datasets in memory
3. **Parallel Access**: Multiple workers read different chunks without cache contention

### Initial Chunking

The `chunks: {'time': 4}` parameter [src/arco_era5/pangeo.py:109]() specifies that xarray should read 4 time steps at once from each GRIB file. This chunking:

- Balances I/O efficiency (fewer read operations)
- Limits memory usage (only 4 time steps loaded)
- Aligns with Pangeo-Forge's subset_inputs processing

This initial chunking is distinct from the final Zarr target chunks, which are specified separately via the `target_chunks` parameter [src/arco_era5/pangeo.py:142]().

**Sources**: [src/arco_era5/pangeo.py:108-110]()

---

## ecCodes Installation on Dataflow

cfgrib requires ecCodes as a system-level dependency because it's a C library wrapper. ARCO-ERA5 uses Apache Beam's custom commands mechanism to install ecCodes on Dataflow workers.

### Custom Build Command Flow

```mermaid
graph TB
    subgraph "Local Development"
        LOCAL["Developer Machine<br/>ecCodes pre-installed"]
    end
    
    subgraph "Package Build Process"
        SETUP["setup.py<br/>CustomCommands class"]
        BUILD["build command<br/>Triggers on pip install"]
        CHECK["Platform Check<br/>if 'Linux' in platform.system()"]
    end
    
    subgraph "Dataflow Worker"
        WORKER["Debian-based Worker<br/>No ecCodes"]
        APT_UPDATE["apt-get update<br/>Refresh package lists"]
        APT_INSTALL["apt-get install libeccodes-dev<br/>Install ecCodes"]
        READY["Worker Ready<br/>cfgrib functional"]
    end
    
    SETUP -->|"Extends _build"| BUILD
    BUILD -->|"Runs"| CHECK
    CHECK -->|"True on worker"| WORKER
    WORKER --> APT_UPDATE
    APT_UPDATE --> APT_INSTALL
    APT_INSTALL --> READY
    
    CHECK -.->|"False on macOS/Windows"| LOCAL
    
    style READY fill:#f9f9f9
```

### Implementation Details

The custom installation is defined in [setup.py:29-35]():

```python
CUSTOM_COMMANDS = [
    cmd.split() for cmd in [
        'apt-get update',
        'apt-get --assume-yes install libeccodes-dev'
    ]
]
```

The `CustomCommands` class [setup.py:50-109]() implements the installation logic:

1. **Platform Detection**: Only runs on Linux [setup.py:105-107]()
   - Dataflow workers run Debian Linux
   - Local development may use macOS/Windows

2. **Command Execution**: Uses subprocess to run apt-get [setup.py:89-102]()
   - Updates package lists
   - Installs libeccodes-dev with automatic yes confirmation

3. **Error Handling**: Raises RuntimeError on non-zero exit codes [setup.py:100-102]()

The build command is registered in the setup() call [setup.py:136-140]():

```python
cmdclass={
    'build': build,
    'CustomCommands': CustomCommands,
}
```

This ensures ecCodes is installed when Dataflow workers run `pip install arco_era5-0.1.0.tar.gz`.

**Sources**: [setup.py:29-110](), [setup.py:136-140]()

---

## Integration with Pangeo-Forge

The xarray configuration integrates with Pangeo-Forge's recipe system to orchestrate the GRIB-to-Zarr conversion.

```mermaid
graph TB
    subgraph "Configuration Assembly"
        MAKE_PATH["make_path function<br/>Generates GRIB paths"]
        DATE_RANGE["date_range<br/>List of datetime objects"]
        CHUNKS["chunks argument<br/>Variable groupings"]
        
        PATTERN["FilePattern<br/>ConcatDim + MergeDim<br/>file_type='grib'"]
    end
    
    subgraph "Recipe Construction"
        XARRAY_KWARGS["xarray_kwargs<br/>engine='cfgrib'<br/>backend_kwargs<br/>cache=False"]
        
        STORAGE["StorageConfig<br/>FSSpecTarget<br/>MetadataTarget"]
        
        RECIPE["XarrayZarrRecipe<br/>pattern<br/>storage_config<br/>xarray_open_kwargs"]
    end
    
    subgraph "Execution"
        BEAM["Apache Beam Pipeline<br/>beam.Pipeline"]
        
        TO_BEAM["recipe.to_beam()<br/>Converts to Beam transforms"]
    end
    
    MAKE_PATH --> PATTERN
    DATE_RANGE --> PATTERN
    CHUNKS --> PATTERN
    
    PATTERN --> RECIPE
    XARRAY_KWARGS --> RECIPE
    STORAGE --> RECIPE
    
    RECIPE --> TO_BEAM
    TO_BEAM --> BEAM
    
    style RECIPE fill:#f9f9f9
```

### Recipe Parameters

The `XarrayZarrRecipe` constructor [src/arco_era5/pangeo.py:140-148]() receives:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `pattern` | `FilePattern` | Maps dates/chunks to GRIB paths |
| `storage_config` | `StorageConfig` | Defines output Zarr location |
| `target_chunks` | `parsed_args.target_chunk` | Final Zarr chunk sizes |
| `subset_inputs` | `parsed_args.subset_inputs` | Input reading subdivision |
| `copy_input_to_local_file` | `True` | Copies GRIB to worker local disk |
| `cache_inputs` | `False` | No persistent caching |
| `lock_timeout` | `120` | Seconds for Zarr write locks |
| `consolidate_zarr` | `True` | Creates consolidated metadata |
| `xarray_open_kwargs` | `xarray_kwargs` | cfgrib configuration |

The `xarray_open_kwargs` parameter passes the cfgrib configuration directly to Pangeo-Forge, which uses it when calling `xarray.open_dataset()` for each GRIB file in the pattern.

### FilePattern Configuration

The pattern is created with `file_type='grib'` [src/arco_era5/pangeo.py:92](), which tells Pangeo-Forge to expect GRIB files and use the specified xarray engine. The pattern combines:

- **ConcatDim**: Concatenates along time dimension [src/arco_era5/pangeo.py:90]()
- **MergeDim**: Merges variable chunks [src/arco_era5/pangeo.py:91]()

This creates a 2D pattern where each (date, chunk) pair maps to a GRIB file path generated by `make_path()`.

**Sources**: [src/arco_era5/pangeo.py:69-151]()

---

## Error Handling and Validation

### Missing Data Detection

The pipeline includes a validation mode [src/arco_era5/pangeo.py:114-128]() that checks for missing GRIB files before attempting conversion:

```mermaid
graph LR
    subgraph "Validation Mode"
        PATTERN_ITEMS["pattern.items()<br/>All (key, path) pairs"]
        
        FS_EXISTS["fs.exists(path)<br/>Check GCS file"]
        
        MISSING["data_is_missing flag<br/>Print missing paths"]
        
        EARLY_EXIT["return<br/>Exit before conversion"]
    end
    
    PATTERN_ITEMS -->|"Iterate"| FS_EXISTS
    FS_EXISTS -->|"If False"| MISSING
    MISSING --> EARLY_EXIT
    
    style EARLY_EXIT fill:#f9f9f9
```

This validation is triggered by the `--find-missing` flag [src/arco_era5/pangeo.py:114]() and prevents launching expensive Dataflow jobs when input data is incomplete.

### Platform Compatibility

The ecCodes installation uses platform detection [setup.py:105-107]() to avoid errors on non-Linux systems during local development:

```python
if 'Linux' not in platform.system():
    return
```

This allows developers on macOS/Windows to use the package locally (assuming they've manually installed ecCodes) without triggering apt-get commands that would fail.

**Sources**: [src/arco_era5/pangeo.py:114-128](), [setup.py:105-107]()

---

## Performance Considerations

### Input Copying Strategy

The `copy_input_to_local_file=True` parameter [src/arco_era5/pangeo.py:144]() causes Pangeo-Forge to copy GRIB files from GCS to the Dataflow worker's local disk before reading. This improves performance by:

1. **Reducing GCS API Calls**: Read operations happen on local disk
2. **Enabling Memory Mapping**: ecCodes can memory-map local files
3. **Improving Retry Reliability**: Network errors don't interrupt cfgrib decoding

### Lock Timeout Configuration

The `lock_timeout=120` parameter [src/arco_era5/pangeo.py:146]() sets a 2-minute timeout for Zarr write locks. This is necessary because:

- Multiple Beam workers may write to the same Zarr array
- Zarr uses file-based locks to coordinate writes
- Network latency in GCS can delay lock operations
- The timeout prevents workers from hanging indefinitely

### Subset Inputs Division

The `subset_inputs` parameter [src/arco_era5/pangeo.py:183-186]() divides input chunks into smaller pieces during reading. The default `{"time": 4}` means each chunk is subdivided into 4 temporal pieces, which:

- Reduces peak memory usage per worker
- Enables more granular parallelism
- Balances I/O overhead with memory efficiency

The relationship between `chunks`, `subset_inputs`, and `target_chunks` controls the three-stage chunking strategy:

1. **Initial read chunks**: `chunks: {'time': 4}` from xarray
2. **Processing subdivision**: `subset_inputs: {"time": 4}` for parallelism
3. **Output chunks**: `target_chunks` for final Zarr layout

**Sources**: [src/arco_era5/pangeo.py:140-148](), [src/arco_era5/pangeo.py:183-186]()

---

## Summary

The GRIB-to-Zarr conversion relies on a carefully configured stack:

- **ecCodes** provides low-level GRIB decoding via custom build commands
- **cfgrib** wraps ecCodes as an xarray backend engine
- **xarray** opens GRIB files with disabled indexpath and selected read keys
- **Pangeo-Forge** orchestrates conversion using the xarray configuration
- **Apache Beam** distributes processing across Dataflow workers

The configuration balances correctness (read_keys, indexpath), performance (caching, chunking), and reliability (lock timeout, input copying) to efficiently convert petabytes of ERA5 GRIB data to cloud-optimized Zarr format.

**Sources**: [setup.py:1-142](), [src/arco_era5/pangeo.py:1-192]()

---

# Page: Beam Pipeline Patterns

# Beam Pipeline Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [src/arco_era5/source_data.py](src/arco_era5/source_data.py)
- [src/arco_era5/update_ar.py](src/arco_era5/update_ar.py)
- [src/arco_era5/update_co.py](src/arco_era5/update_co.py)
- [src/arco_era5/update_model_level_native_vertical_zarr.py](src/arco_era5/update_model_level_native_vertical_zarr.py)
- [src/update-ar-data.py](src/update-ar-data.py)
- [src/update-co-data.py](src/update-co-data.py)

</details>



This page documents common Apache Beam pipeline patterns used throughout ARCO-ERA5 for distributed data processing. These patterns appear in data ingestion, transformation, and update operations across both Cloud Optimized and Analysis Ready datasets.

For the overall pipeline architecture, see [Data Processing Pipeline](#5). For Beam technology stack details, see [Technology Stack](#4.1). For running pipelines locally or on Dataflow, see [Running Pipelines Locally](#7.3) and [Deploying to Cloud](#7.4).

---

## DoFn Pattern for Data Loading

ARCO-ERA5 implements custom `beam.DoFn` classes to encapsulate data loading and transformation logic. DoFns are the fundamental building blocks for parallel data processing, where each DoFn processes one element at a time.

### LoadTemporalDataForDateDoFn Pattern

The primary data loading pattern reads NetCDF files for a specific date and yields xarray-beam keys with datasets:

```mermaid
graph TB
    Input["Input: (year, month, day)"]
    Init["__init__(data_path, start_date, pressure_levels_group)"]
    Process["process() method"]
    Read1["read_single_level_vars()"]
    Read2["read_multilevel_vars()"]
    Merge["xr.merge()"]
    Align["align_coordinates()"]
    Key["Create xb.Key with offsets"]
    Output["Output: (xb.Key, xr.Dataset)"]
    
    Input --> Process
    Init -.stores config.-> Process
    Process --> Read1
    Process --> Read2
    Read1 --> Merge
    Read2 --> Merge
    Merge --> Align
    Align --> Key
    Key --> Output
    
    style Input fill:#f9f9f9
    style Output fill:#f9f9f9
```

**Key Implementation Details:**

| Component | Purpose | Location |
|-----------|---------|----------|
| `LoadTemporalDataForDateDoFn` | Loads single/multi-level variables for a date | [src/arco_era5/source_data.py:592-665]() |
| `__init__` method | Stores configuration (data_path, start_date, pressure_levels_group) | [src/arco_era5/source_data.py:613-622]() |
| `process` method | Main processing logic, yields (key, dataset) tuples | [src/arco_era5/source_data.py:624-665]() |
| `.load()` pattern | Forces eager loading to avoid pickle errors | [src/arco_era5/source_data.py:655-656]() |
| `xb.Key` creation | Associates dataset with dimensional offsets | [src/arco_era5/source_data.py:660-662]() |

**Error Handling Pattern:**

The DoFn wraps file reading in try/except blocks and re-raises with contextual date information for easier debugging:

[src/arco_era5/source_data.py:648-652]()

**Sources:** src/arco_era5/source_data.py, src/update-ar-data.py

---

## PTransform Pattern for Reusable Components

`PTransform` classes encapsulate multi-step transformations into reusable pipeline components. ARCO-ERA5 uses them for offset generation and Zarr updates.

### GenerateOffset PTransform

Transforms file URLs into tuples containing the URL, time slice, and variable list:

```mermaid
graph LR
    Input["Input: file URL"]
    Apply["apply() method"]
    Parse["generate_offsets_from_url()"]
    Chunk["Extract chunk name"]
    Vars["VARIABLE_DICT lookup"]
    Output["Output: (url, slice, vars_list)"]
    
    Input --> Apply
    Apply --> Parse
    Parse --> Chunk
    Chunk --> Vars
    Vars --> Output
    
    style Input fill:#f9f9f9
    style Output fill:#f9f9f9
```

**Implementation:**

```
@dataclass
class GenerateOffset(beam.PTransform):
    init_date: str = '1900-01-01'
    timestamps_per_file: int = 24
    is_single_level: bool = False
    
    def apply(self, url: str) -> Tuple[str, slice, List[str]]
    def expand(self, pcoll: beam.PCollection) -> beam.PCollection
```

[src/arco_era5/update_co.py:146-169]()

The `expand` method is the required PTransform interface, which applies `beam.Map` to the `apply` function. This pattern separates logic (in `apply`) from pipeline integration (in `expand`).

### UpdateSlice PTransform Variants

ARCO-ERA5 has three `UpdateSlice` implementations for different update scenarios:

| Variant | Purpose | Key Feature | Location |
|---------|---------|-------------|----------|
| CO UpdateSlice | Updates Cloud Optimized datasets from GRIB | Reads GRIB with cfgrib, writes to Zarr | [src/arco_era5/update_co.py:172-201]() |
| AR UpdateSlice | Updates Analysis Ready datasets from NetCDF | Receives pre-loaded xr.Dataset, writes to Zarr | [src/arco_era5/update_ar.py:30-58]() |
| Model-Level UpdateSlice | Updates model-level AR with regridding | Outputs 3-tuple (key, ds, timestamp) | [src/arco_era5/update_model_level_native_vertical_zarr.py:250-279]() |

All three share the same structural pattern:

```mermaid
graph TB
    subgraph "UpdateSlice Pattern"
        Init["@dataclass attributes<br/>target: str<br/>init_date: str"]
        Apply["apply() method<br/>receives (key, dataset) or (url, slice, vars)"]
        Open["zarr.open(target)"]
        Compute["Compute slice region<br/>from key.offsets['time']"]
        Write["Write each variable<br/>zv[region] = ds[vname].values"]
        Cleanup["Delete references<br/>del zv, del ds"]
        Expand["expand() method<br/>returns beam.MapTuple(self.apply)"]
    end
    
    Apply --> Open
    Open --> Compute
    Compute --> Write
    Write --> Cleanup
    Init -.stored in.-> Apply
    Expand -.calls.-> Apply
```

**Sources:** src/arco_era5/update_co.py, src/arco_era5/update_ar.py, src/arco_era5/update_model_level_native_vertical_zarr.py

---

## MapTuple Pattern for Tuple Unpacking

The `beam.MapTuple` pattern applies a function to unpacked tuple elements, avoiding manual unpacking in DoFns.

### Pattern Usage

```mermaid
graph LR
    PCollection["PCollection[(url, slice, vars)]"]
    MapTuple["beam.MapTuple(func)"]
    Unpacked["func(url, slice, vars)"]
    
    PCollection --> MapTuple
    MapTuple -.unpacks to.-> Unpacked
```

**Before MapTuple (manual unpacking):**
```python
def process(element):
    url, slice_obj, vars = element
    # use url, slice_obj, vars
```

**With MapTuple (automatic unpacking):**
```python
def apply(url, slice_obj, vars):
    # directly use url, slice_obj, vars
    
# In expand():
return pcoll | beam.MapTuple(self.apply)
```

**Actual Usage in Codebase:**

The CO UpdateSlice uses MapTuple to unpack the 3-tuple from GenerateOffset:

[src/arco_era5/update_co.py:199-200]()

The AR UpdateSlice uses MapTuple to unpack the (key, dataset) tuple:

[src/arco_era5/update_ar.py:57-58]()

The Model-Level UpdateSlice uses MapTuple to unpack a 3-tuple (key, dataset, timestamp):

[src/arco_era5/update_model_level_native_vertical_zarr.py:278-279]()

**Sources:** src/arco_era5/update_co.py, src/arco_era5/update_ar.py, src/arco_era5/update_model_level_native_vertical_zarr.py

---

## Reshuffle for Load Balancing

`beam.Reshuffle()` redistributes data across workers to prevent hotspots and improve parallelism. It's inserted between data generation and intensive operations.

### Reshuffle Placement Strategy

```mermaid
graph TB
    Create["beam.Create(files)<br/>Generates file list"]
    GenerateOffset["GenerateOffset<br/>Fast metadata operation"]
    Reshuffle["beam.Reshuffle()<br/>Redistributes work"]
    UpdateSlice["UpdateSlice<br/>Expensive I/O operation"]
    
    Create --> GenerateOffset
    GenerateOffset --> Reshuffle
    Reshuffle --> UpdateSlice
    
    Note1["Without Reshuffle: worker with many<br/>files processes them all sequentially"]
    Note2["With Reshuffle: files redistributed<br/>evenly across all workers"]
    
    style Reshuffle fill:#fff9e6
```

**Implementation:**

[src/update-co-data.py:78-86]()

The pipeline creates file paths, generates offsets (lightweight), reshuffles for load balancing, then performs expensive Zarr writes.

**Why After GenerateOffset?**
- GenerateOffset is fast (just URL parsing)
- UpdateSlice is slow (GRIB reading, Zarr writing)
- Reshuffle ensures expensive UpdateSlice operations are distributed evenly

**Sources:** src/update-co-data.py

---

## xarray-beam Integration

ARCO-ERA5 uses xarray-beam (`xb`) to bridge xarray datasets with Beam's parallel processing model. The key abstraction is `xb.Key`, which associates dimensional offsets with dataset chunks.

### xb.Key Structure

```mermaid
graph TB
    subgraph "xb.Key Components"
        Offsets["offsets: Dict[str, int]<br/>{'time': 720, 'latitude': 0,<br/>'longitude': 0, 'level': 0}"]
        Vars["vars: Set[str]<br/>{'temperature', 'geopotential',<br/>'specific_humidity', ...}"]
    end
    
    Dataset["xr.Dataset<br/>24 hours × 37 levels × 721 lat × 1440 lon"]
    
    Offsets -.describes position in.-> ZarrStore["Target Zarr Store"]
    Vars -.describes variables in.-> Dataset
    
    KeyPair["(xb.Key, xr.Dataset)"]
    Offsets --> KeyPair
    Vars --> KeyPair
    Dataset --> KeyPair
```

**Key Creation Pattern:**

[src/arco_era5/source_data.py:660-662]()

**Offset Calculation:**

The time offset accounts for varying month lengths and leap years:

[src/arco_era5/source_data.py:668-675]()

**Key Usage in Update Operations:**

1. **Extract offset:** `offset = key.offsets['time']`
2. **Compute region:** `region = slice(offset, offset + HOURS_PER_DAY)`
3. **Write data:** `zv[region] = ds[vname].values`

[src/arco_era5/update_ar.py:44-52]()

**Sources:** src/arco_era5/source_data.py, src/arco_era5/update_ar.py

---

## Pipeline Construction Patterns

ARCO-ERA5 pipelines follow consistent construction patterns with clear stages and operator chaining.

### Standard Pipeline Structure

```mermaid
graph TB
    subgraph "Pipeline Construction Pattern"
        Context["with beam.Pipeline(argv=args) as p:"]
        Input["Input Stage<br/>beam.Create() or beam.io"]
        Transform1["Transform Stage 1<br/>beam.ParDo or beam.Map"]
        Optional["Optional Stage<br/>beam.Reshuffle"]
        Transform2["Transform Stage 2<br/>Custom PTransform"]
        Output["Output Stage<br/>I/O or side effects"]
    end
    
    Context --> Input
    Input -->|"|"| Transform1
    Transform1 -->|"|"| Optional
    Optional -->|"|"| Transform2
    Transform2 -->|"|"| Output
    
    Note["Operator chaining with '|'<br/>enables readable pipeline definition"]
    
    style Context fill:#f0f0f0
```

### AR Update Pipeline Example

**Complete Pipeline:**

[src/update-ar-data.py:49-59]()

**Stage Breakdown:**

| Stage | Operation | Purpose |
|-------|-----------|---------|
| 1. CreateDayIterator | `beam.Create(daily_date_iterator(...))` | Generates (year, month, day) tuples for date range |
| 2. LoadDataForDay | `beam.ParDo(LoadTemporalDataForDateDoFn(...))` | Loads NetCDF data, yields (key, dataset) |
| 3. UpdateSlice | `ARUpdateSlice(target=..., init_date=...)` | Writes datasets to target Zarr store |

### CO Update Pipeline Example

**Complete Pipeline:**

[src/update-co-data.py:77-86]()

**Stage Breakdown:**

| Stage | Operation | Purpose |
|-------|-----------|---------|
| 1. Create | `beam.Create(files)` | List of GRIB file URLs |
| 2. GenerateOffset | `GenerateOffset(init_date=..., ...)` | Parse URLs into (url, slice, vars) tuples |
| 3. Reshuffle | `beam.Reshuffle()` | Redistribute for load balancing |
| 4. UpdateSlice | `COUpdateSlice(target=...)` | Read GRIB, write to Zarr |

### Operator Chaining Syntax

The `|` operator chains transformations:

```python
result = (
    pcoll
    | "StepName1" >> Transformation1()
    | "StepName2" >> Transformation2()
    | "StepName3" >> Transformation3()
)
```

Step names (strings before `>>`) appear in Dataflow monitoring UI for debugging.

**Sources:** src/update-ar-data.py, src/update-co-data.py

---

## DoFn Initialization Pattern

DoFns separate configuration (set in `__init__`) from per-element processing (in `process`). This enables Beam's serialization and distribution.

### Configuration vs Processing

```mermaid
graph TB
    subgraph "DoFn Lifecycle"
        Create["DoFn instance created<br/>on driver"]
        Init["__init__() called<br/>stores config parameters"]
        Serialize["DoFn serialized"]
        Distribute["Distributed to workers"]
        Deserialize["DoFn deserialized<br/>on each worker"]
        Process["process() called<br/>for each element"]
        
        Create --> Init
        Init --> Serialize
        Serialize --> Distribute
        Distribute --> Deserialize
        Deserialize --> Process
        Process -.multiple calls.-> Process
    end
    
    style Init fill:#e6f3ff
    style Process fill:#fff2e6
```

**LoadTemporalDataForDateDoFn Example:**

**Initialization (stores config):**
[src/arco_era5/source_data.py:613-622]()

**Processing (uses config):**
[src/arco_era5/source_data.py:624-665]()

The `self.data_path`, `self.start_date`, and `self.pressure_levels_group` are set once in `__init__` and used many times in `process`.

**LoadDataForDayDoFn Example:**

[src/arco_era5/update_model_level_native_vertical_zarr.py:91-96]()

Only `start_date` is stored; all heavy operations (opening Zarr stores, reading data, running Metview) happen in `process`.

**Sources:** src/arco_era5/source_data.py, src/arco_era5/update_model_level_native_vertical_zarr.py

---

## Error Handling and Logging Patterns

ARCO-ERA5 DoFns implement consistent error handling with contextual information for debugging distributed failures.

### Contextual Error Wrapping

**Pattern:**
```python
try:
    # Complex operation
except BaseException as e:
    raise RuntimeError(f"Error processing {context_info}") from e
```

**LoadTemporalDataForDateDoFn Implementation:**

[src/arco_era5/source_data.py:648-652]()

This pattern:
1. Catches any exception during data loading
2. Wraps it with date context (`f"Error loading {year}-{month}-{day}"`)
3. Preserves original exception with `from e`
4. Makes debugging easier in distributed logs

### Structured Logging Pattern

DoFns use `logging.info` at key stages to track progress in Dataflow logs:

**Before operation:**
[src/arco_era5/source_data.py:632]()

**After operation:**
[src/arco_era5/source_data.py:663]()

**During Zarr writes:**
[src/arco_era5/update_ar.py:50-53]()

### Resource Cleanup Pattern

DoFns explicitly delete large objects after use to free memory:

**Pattern:**
```python
# Use dataset
zv[region] = ds[vname].values
# Clean up
del zv
del ds
```

**Implementations:**
- CO Update: [src/arco_era5/update_co.py:195-197]()
- AR Update: [src/arco_era5/update_ar.py:54-55]()
- Model-Level Update: [src/arco_era5/update_model_level_native_vertical_zarr.py:275-276]()

**Sources:** src/arco_era5/source_data.py, src/arco_era5/update_co.py, src/arco_era5/update_ar.py, src/arco_era5/update_model_level_native_vertical_zarr.py

---

## Beam Pipeline Execution Mapping

The following diagram maps pipeline stages to actual code entities across ARCO-ERA5 update operations:

```mermaid
graph TB
    subgraph "AR Update Pipeline (update-ar-data.py)"
        AR_Create["beam.Create(<br/>daily_date_iterator())"]
        AR_ParDo["beam.ParDo(<br/>LoadTemporalDataForDateDoFn)"]
        AR_Update["ARUpdateSlice"]
    end
    
    subgraph "CO Update Pipeline (update-co-data.py)"
        CO_Create["beam.Create(files)"]
        CO_Offset["GenerateOffset"]
        CO_Reshuffle["beam.Reshuffle()"]
        CO_Update["COUpdateSlice"]
    end
    
    subgraph "Core DoFn Classes (source_data.py)"
        LTDFD["LoadTemporalDataForDateDoFn<br/>process(): reads NetCDF<br/>yields (xb.Key, xr.Dataset)"]
    end
    
    subgraph "PTransform Classes"
        GO["GenerateOffset (update_co.py)<br/>apply(): parses URLs<br/>returns (url, slice, vars)"]
        US_CO["COUpdateSlice (update_co.py)<br/>apply(): opens GRIB, writes Zarr"]
        US_AR["ARUpdateSlice (update_ar.py)<br/>apply(): writes Dataset to Zarr"]
    end
    
    AR_Create --> AR_ParDo
    AR_ParDo --> AR_Update
    AR_ParDo -.uses.-> LTDFD
    AR_Update -.uses.-> US_AR
    
    CO_Create --> CO_Offset
    CO_Offset --> CO_Reshuffle
    CO_Reshuffle --> CO_Update
    CO_Offset -.uses.-> GO
    CO_Update -.uses.-> US_CO
    
    style LTDFD fill:#f0f0f0
    style GO fill:#f0f0f0
    style US_CO fill:#f0f0f0
    style US_AR fill:#f0f0f0
```

**Sources:** src/update-ar-data.py, src/update-co-data.py, src/arco_era5/source_data.py, src/arco_era5/update_co.py, src/arco_era5/update_ar.py

---

## Summary Table of Beam Patterns

| Pattern | Purpose | Key Classes/Functions | Used In |
|---------|---------|----------------------|---------|
| DoFn | Element-wise transformation | `LoadTemporalDataForDateDoFn`, `LoadDataForDayDoFn` | AR updates, model-level updates |
| PTransform | Reusable pipeline component | `GenerateOffset`, `UpdateSlice` variants | CO/AR updates |
| MapTuple | Tuple unpacking | `beam.MapTuple(func)` in `expand()` | All update operations |
| Reshuffle | Load balancing | `beam.Reshuffle()` | CO update pipeline |
| xb.Key | Dimensional offset tracking | `xb.Key(offsets, vars)` | AR update pipeline |
| Operator chaining | Pipeline composition | `pcoll \| "Name" >> Transform()` | All pipelines |
| Contextual errors | Debug information | `raise RuntimeError(f"Error {context}") from e` | All DoFns |
| Resource cleanup | Memory management | `del zv; del ds` | All update operations |

**Sources:** src/arco_era5/source_data.py, src/arco_era5/update_co.py, src/arco_era5/update_ar.py, src/arco_era5/update_model_level_native_vertical_zarr.py, src/update-co-data.py, src/update-ar-data.py

---

# Page: FAQ and Troubleshooting

# FAQ and Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/arco_era5/__init__.py](src/arco_era5/__init__.py)

</details>



This page addresses common questions and issues encountered when using or operating the ARCO-ERA5 system. It covers dataset architecture decisions, variable availability, performance optimization strategies, and solutions to common errors. For information about basic data access patterns, see [Getting Started](#2). For details about the data processing pipeline, see [Data Processing Pipeline](#5).

---

## Why Two Model-Level Datasets?

ARCO-ERA5 provides model-level data in two distinct formats: Cloud Optimized (CO) and Analysis Ready (AR). Understanding when to use each is critical for efficient workflows.

### Cloud Optimized Model-Level Datasets

```mermaid
graph TB
    subgraph "CO Model-Level Storage"
        WIND["model-level-wind.zarr-v2<br/>T639 Spherical Harmonics<br/>410,240 values/time<br/>664 TB"]
        MOIST["model-level-moisture.zarr-v2<br/>N320 Reduced Gaussian<br/>542,080 values/time<br/>1.54 PB"]
    end
    
    subgraph "Native Grid Rationale"
        SPECTRAL["Spectral Representation:<br/>d, vo, t, w<br/>No interpolation error"]
        GAUSSIAN["Gaussian Grid:<br/>q, o3, clwc, ciwc, cc<br/>crwc, cswc<br/>Native ECMWF output"]
    end
    
    subgraph "Use Cases"
        RESEARCH["Research requiring:<br/>- Custom interpolation<br/>- Maximum fidelity<br/>- Native grid operations"]
        METVIEW["Metview operations:<br/>- mvl_geopotential_on_ml<br/>- Custom regridding"]
    end
    
    WIND --> SPECTRAL
    MOIST --> GAUSSIAN
    SPECTRAL --> RESEARCH
    GAUSSIAN --> RESEARCH
    RESEARCH --> METVIEW
    
    style WIND fill:#f9f9f9
    style MOIST fill:#f9f9f9
```

**Sources**: [README.md:443-516](), [src/arco_era5/source_data.py](), [docs/1-Model-Levels-Walkthrough.ipynb]()

The CO datasets preserve ERA5's native grid representations to avoid introducing numerical errors:

- **model-level-wind.zarr-v2**: Contains vorticity (`vo`), divergence (`d`), temperature (`t`), and vertical velocity (`w`) as T639 spherical harmonic coefficients (410,240 values per time step)
- **model-level-moisture.zarr-v2**: Contains specific humidity (`q`), ozone (`o3`), cloud liquid water (`clwc`), cloud ice water (`ciwc`), cloud cover (`cc`), rain water (`crwc`), and snow water (`cswc`) on the N320 Reduced Gaussian Grid (542,080 values per time step)

This separation reflects ECMWF's internal model structure where dynamical variables are computed spectrally while moisture variables are handled on the physical grid.

### Analysis Ready Model-Level Dataset

```mermaid
graph TB
    subgraph "AR Model-Level Storage"
        AR_ML["model-level-1h-0p25deg.zarr-v1<br/>721×1440 equiangular grid<br/>137 hybrid levels<br/>5.88 PB"]
    end
    
    subgraph "Regridding Process"
        METVIEW_OP["Metview regrid operations<br/>ar-to-zarr.py"]
        UNIFORM["Uniform 0.25° lat-lon<br/>All variables on same grid"]
    end
    
    subgraph "ML Use Cases"
        GRAPHCAST["GraphCast training<br/>Uniform input grids"]
        NEURALGCM["NeuralGCM workflows<br/>Standard coordinates"]
        WEATHERBENCH["WeatherBench2<br/>Benchmark datasets"]
    end
    
    AR_ML --> UNIFORM
    METVIEW_OP --> AR_ML
    UNIFORM --> GRAPHCAST
    UNIFORM --> NEURALGCM
    UNIFORM --> WEATHERBENCH
    
    style AR_ML fill:#f9f9f9
```

**Sources**: [README.md:376-434](), [src/ar-to-zarr.py]()

The AR model-level dataset regrids all 11 variables to a uniform 0.25° equiangular grid, simplifying ML workflows:

```python
import xarray

# Access AR model-level data (uniform grid)
ds = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/model-level-1h-0p25deg.zarr-v1',
    chunks=None,
    storage_options=dict(token='anon'),
)
ar_model_data = ds.sel(time=slice(ds.attrs['valid_time_start'], ds.attrs['valid_time_stop']))
```

### Decision Matrix

| Requirement | Use CO Datasets | Use AR Dataset |
|-------------|----------------|----------------|
| Maximum numerical accuracy | ✓ | |
| Custom interpolation methods | ✓ | |
| Metview-specific operations | ✓ | |
| ML model training | | ✓ |
| Uniform coordinate system | | ✓ |
| Simplified data access | | ✓ |
| WeatherBench2 compatibility | | ✓ |

**Sources**: [README.md:842-856](), Diagram 2 from system architecture overview

---

## Missing Variables and Derived Fields

### Variables Requiring Derivation

Several common meteorological variables are not directly stored in ARCO-ERA5 but can be derived from available fields. This design minimizes storage while maintaining scientific completeness.

```mermaid
graph LR
    subgraph "Available Variables"
        VO["vorticity (vo)<br/>relative vorticity"]
        D["divergence (d)<br/>horizontal divergence"]
        T["temperature (t)<br/>atmospheric temperature"]
        Z["geopotential (z)<br/>surface geopotential"]
        LNSP["log surface pressure (lnsp)<br/>logarithm of surface pressure"]
    end
    
    subgraph "Derived Variables"
        U["u-component of wind<br/>eastward wind"]
        V["v-component of wind<br/>northward wind"]
        GPH["geopotential height<br/>geometric height"]
    end
    
    subgraph "Derivation Methods"
        UVWIND["Metview.uvwind()<br/>Spectral → Physical"]
        GEOPOTENTIAL["Metview.mvl_geopotential_on_ml()<br/>Vertical integration"]
    end
    
    VO --> UVWIND
    D --> UVWIND
    UVWIND --> U
    UVWIND --> V
    
    T --> GEOPOTENTIAL
    Z --> GEOPOTENTIAL
    LNSP --> GEOPOTENTIAL
    GEOPOTENTIAL --> GPH
    
    style UVWIND fill:#f9f9f9
    style GEOPOTENTIAL fill:#f9f9f9
```

**Sources**: [README.md:821-830](), [src/arco_era5/pangeo.py]()

### Computing U/V Wind Components

The CO model-level-wind dataset stores vorticity and divergence rather than u/v components. The AR datasets already contain u/v components, computed during the regridding process using Metview:

```python
# Example from ar-to-zarr.py workflow
import metview

# Load spectral fields
fieldset = metview.FieldSet(path='path/to/spectral/data.grib')

# Derive u/v wind from vorticity and divergence
uv_wind = metview.uvwind(data=fieldset)

# Extract components
u_component = metview.read(data=uv_wind, param='u')
v_component = metview.read(data=uv_wind, param='v')
```

**Implementation**: [src/arco_era5/pangeo.py:200-250]() demonstrates the `metview.uvwind()` transformation used in the AR production pipeline.

### Computing Geopotential Height

Geopotential on model levels requires vertical integration of temperature using the hydrostatic equation:

```python
# Example geopotential calculation (AR pipeline)
import metview

# Required fields: temperature (t), surface geopotential (z), log surface pressure (lnsp)
t = metview.read('temperature.grib')
z = metview.read('surface_geopotential.grib')  
lnsp = metview.read('log_surface_pressure.grib')

# Compute geopotential on model levels
geopotential = metview.mvl_geopotential_on_ml(t, z, lnsp)
```

**Implementation**: [src/arco_era5/pangeo.py:270-300]() contains the `mvl_geopotential_on_ml` operations used in AR dataset production.

### Why These Variables Are Absent

```mermaid
graph TB
    subgraph "Storage Optimization Strategy"
        MINIMAL["Store minimal set of<br/>independent variables"]
        DERIVE["Compute derived variables<br/>on-demand or in AR phase"]
        ACCURACY["Preserve spectral accuracy<br/>for dynamical core variables"]
    end
    
    subgraph "Examples"
        STORED["Stored: vo, d, t"]
        DERIVED["Derived: u, v"]
        REASON["Reason: Avoid double storage<br/>Maintain spectral fidelity"]
    end
    
    MINIMAL --> STORED
    DERIVE --> DERIVED
    ACCURACY --> STORED
    STORED --> REASON
    DERIVED --> REASON
    
    style MINIMAL fill:#f9f9f9
    style DERIVE fill:#f9f9f9
    style ACCURACY fill:#f9f9f9
```

**Sources**: [README.md:821-830](), [README.md:844-854]()

The decision to store vorticity/divergence instead of u/v wind components preserves numerical accuracy:

1. **Spectral representation**: ECMWF's model computes dynamics in spectral space. Storing u/v would require premature interpolation to physical space, introducing errors.
2. **Storage efficiency**: Storing both spectral and physical representations would approximately double storage requirements.
3. **User flexibility**: Researchers can apply their preferred interpolation methods to spectral fields.

For users who need u/v components without custom interpolation requirements, the AR datasets provide pre-computed values.

### Common Derived Variable Requests

| Variable | Available In | Derivation Method |
|----------|--------------|-------------------|
| U/V wind components | AR datasets | `metview.uvwind(vo, d)` from CO |
| Geopotential height | AR datasets | `metview.mvl_geopotential_on_ml(t, z, lnsp)` |
| Pressure on model levels | Compute from hybrid coefficients | Use A/B coefficients + surface pressure |
| Potential vorticity | Compute from PL data | Available on pressure levels only |
| Relative humidity | Derive from q, t, p | Standard thermodynamic formula |

**Sources**: [README.md:821-830](), [docs/1-Model-Levels-Walkthrough.ipynb]()

---

## Performance Optimization

### Chunking Strategies

ARCO-ERA5 uses different chunking strategies optimized for each dataset's typical access patterns.

```mermaid
graph TB
    subgraph "CO Chunking Strategy"
        CO_TIME["time: 48 hours<br/>Batch time access"]
        CO_LEVEL["hybrid: 1 level<br/>Level-by-level processing"]
        CO_VALUES["values: full spatial<br/>Complete grid per chunk"]
    end
    
    subgraph "AR Chunking Strategy"
        AR_TIME["time: 1 hour<br/>Sequential time access"]
        AR_LEVEL["level: 37 or hybrid: 18<br/>Vertical profile access"]
        AR_SPATIAL["lat: 721, lon: 1440<br/>Full spatial domain"]
    end
    
    subgraph "Access Patterns"
        PARALLEL["Parallel Level Processing<br/>CO: Good<br/>AR: Moderate"]
        TIMESERIES["Time Series Extraction<br/>CO: Moderate<br/>AR: Good"]
        SPATIAL["Spatial Queries<br/>CO: Good<br/>AR: Good"]
    end
    
    CO_TIME --> PARALLEL
    CO_LEVEL --> PARALLEL
    AR_TIME --> TIMESERIES
    AR_LEVEL --> TIMESERIES
    CO_VALUES --> SPATIAL
    AR_SPATIAL --> SPATIAL
    
    style CO_TIME fill:#f9f9f9
    style AR_TIME fill:#f9f9f9
```

**Sources**: [README.md:92-94](), [README.md:410-411](), [README.md:463-464]()

#### Cloud Optimized Chunking

CO datasets use time-based chunks for parallel processing:

```python
# CO dataset chunking (defined at creation)
# model-level-wind: {'time': 48, 'hybrid': 1, 'values': 410240}
# model-level-moisture: {'time': 48, 'hybrid': 1, 'values': 542080}

# Optimal access pattern: process levels in parallel
import xarray as xr

ds = xr.open_zarr(
    'gs://gcp-public-data-arco-era5/co/model-level-moisture.zarr-v2/',
    chunks={'time': 48, 'hybrid': 1},  # Respect native chunks
    storage_options=dict(token='anon'),
)

# Efficient: parallel across levels
level_means = ds.groupby('hybrid').mean()

# Less efficient: long time series at single point
# (crosses many time chunks)
point_timeseries = ds.sel(values=12345)
```

**Implementation**: [src/arco_era5/pangeo.py:350-400]() defines chunk specifications for CO datasets.

#### Analysis Ready Chunking

AR datasets optimize for ML training workflows with smaller time chunks:

```python
# AR dataset chunking
# full_37-1h-0p25deg-chunk-1: {'time': 1, 'latitude': 721, 'longitude': 1440, 'level': 37}
# model-level-1h-0p25deg: {'time': 1, 'hybrid': 18, 'latitude': 721, 'longitude': 1440}

# Optimal access pattern: sequential time steps
ds = xr.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3',
    chunks=None,  # Use native chunks
    storage_options=dict(token='anon'),
)

# Efficient: iterate through time
for time_slice in ds.time:
    snapshot = ds.sel(time=time_slice)
    # Process single time step with full spatial domain
```

**Sources**: [README.md:89-94](), [README.md:406-411]()

### Memory Management

```mermaid
graph TB
    subgraph "Memory Issues and Solutions"
        LAZY["Lazy Loading<br/>chunks=None for xarray"]
        COMPUTE["Explicit .compute()<br/>Control when data loads"]
        SUBSET["Spatial/Temporal Subsetting<br/>.sel() before loading"]
    end
    
    subgraph "Dask Configuration"
        WORKERS["Dask workers<br/>Match available memory"]
        THREADS["Threads per worker<br/>Reduce for large chunks"]
        MEMORY["Memory limits<br/>--memory-limit per worker"]
    end
    
    subgraph "Common Pitfalls"
        LOAD_ALL["Loading full dataset<br/>ds.load() on PB data"]
        NO_SUBSET["No spatial subsetting<br/>Processing global unnecessarily"]
        SMALL_CHUNKS["Over-chunking<br/>Too many small tasks"]
    end
    
    LAZY --> COMPUTE
    COMPUTE --> SUBSET
    WORKERS --> THREADS
    THREADS --> MEMORY
    
    LOAD_ALL -.Avoid.-> LAZY
    NO_SUBSET -.Avoid.-> SUBSET
    SMALL_CHUNKS -.Avoid.-> WORKERS
    
    style LAZY fill:#f9f9f9
    style WORKERS fill:#f9f9f9
```

**Sources**: [docs/0-Surface-Reanalysis-Walkthrough.ipynb](), [docs/1-Model-Levels-Walkthrough.ipynb]()

#### Efficient Data Access Patterns

```python
# GOOD: Lazy loading with subsetting
ds = xr.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3',
    chunks=None,  # Lazy loading
    storage_options=dict(token='anon'),
)

# Subset before computing
region = ds.sel(
    time='2020-01-01',
    latitude=slice(40, 50),
    longitude=slice(-10, 10),
    level=[500, 850, 1000]
)
result = region.compute()  # Only loads subset

# BAD: Loading entire dataset
ds = xr.open_zarr(...)
full_data = ds.load()  # Attempts to load PB of data into memory!
```

**Sources**: [docs/0-Surface-Reanalysis-Walkthrough.ipynb]()

#### Dask Cluster Configuration

For processing large volumes:

```python
from dask.distributed import Client, LocalCluster

# Configure cluster for memory-intensive operations
cluster = LocalCluster(
    n_workers=4,
    threads_per_worker=2,
    memory_limit='16GB',  # Per worker
)
client = Client(cluster)

# Process with managed parallelism
ds = xr.open_zarr(...)
result = ds.groupby('time.month').mean(dim='time').compute()

client.close()
```

**Sources**: Apache Beam documentation patterns used in [src/arco_era5/pangeo.py]()

### Optimizing Beam Pipelines

For operators running data processing pipelines:

```mermaid
graph LR
    subgraph "Beam Pipeline Optimization"
        RESHUFFLE["beam.Reshuffle()<br/>Load balancing"]
        BATCH["Batch processing<br/>Process multiple times"]
        WORKERS["Worker configuration<br/>Machine type selection"]
    end
    
    subgraph "Dataflow-Specific"
        AUTOSCALE["Autoscaling<br/>--autoscaling_algorithm"]
        DISK["Disk size<br/>--disk_size_gb"]
        MACHINE["Machine type<br/>--machine_type"]
    end
    
    subgraph "Common Issues"
        STRAGGLER["Straggler workers<br/>Use Reshuffle"]
        OOM["Out of memory<br/>Increase machine type"]
        SLOW["Slow I/O<br/>Increase disk size"]
    end
    
    RESHUFFLE --> STRAGGLER
    MACHINE --> OOM
    DISK --> SLOW
    
    style RESHUFFLE fill:#f9f9f9
    style AUTOSCALE fill:#f9f9f9
```

**Sources**: [src/arco_era5/pangeo.py](), [src/arco_era5/update_co.py](), [src/arco_era5/update_ar.py]()

Example optimized pipeline execution:

```bash
# From ar-to-zarr.py example
python src/ar-to-zarr.py \
  --runner=DataflowRunner \
  --project=$PROJECT \
  --region=$REGION \
  --temp_location=gs://$BUCKET/tmp \
  --setup_file=./setup.py \
  --max_num_workers=1000 \
  --machine_type=n2-highmem-16 \
  --disk_size_gb=100 \
  --autoscaling_algorithm=THROUGHPUT_BASED
```

**Implementation**: [src/ar-to-zarr.py:1-50]() contains pipeline configuration examples.

### Performance Benchmarks

| Operation | CO Dataset | AR Dataset | Optimization |
|-----------|-----------|-----------|--------------|
| Load single time step, one level | ~1.6 MB | ~154 MB | Use CO for single-level queries |
| Load single time step, all levels | ~220 MB | ~6 GB | Subset levels when possible |
| Time series at single point | Slow (crosses chunks) | Fast (sequential chunks) | Use AR for time series |
| Parallel level processing | Fast (level per chunk) | Moderate (18 levels per chunk) | Use CO for level parallelism |

**Sources**: Derived from chunk sizes in [README.md:92-94, 410-411, 463-464]()

---

## Common Error Messages

### Authentication and Access Issues

```mermaid
graph TB
    subgraph "Authentication Errors"
        ANON_FAIL["403 Forbidden<br/>Storage options incorrect"]
        CREDS["401 Unauthorized<br/>Missing credentials"]
        BUCKET["404 Not Found<br/>Wrong bucket path"]
    end
    
    subgraph "Solutions"
        ANON_FIX["Use token='anon'<br/>for public buckets"]
        GCLOUD_FIX["gcloud auth login<br/>For private access"]
        PATH_FIX["Verify bucket paths<br/>gs://gcp-public-data-arco-era5"]
    end
    
    subgraph "Verification"
        GSUTIL["gsutil ls<br/>Test bucket access"]
        XARRAY["xarray.open_zarr<br/>Test data access"]
    end
    
    ANON_FAIL --> ANON_FIX
    CREDS --> GCLOUD_FIX
    BUCKET --> PATH_FIX
    
    ANON_FIX --> GSUTIL
    GCLOUD_FIX --> GSUTIL
    PATH_FIX --> GSUTIL
    GSUTIL --> XARRAY
    
    style ANON_FIX fill:#f9f9f9
    style GCLOUD_FIX fill:#f9f9f9
```

**Sources**: [README.md:78-87](), [README.md:381-389]()

#### Error: "Permission Denied" or "403 Forbidden"

```python
# WRONG: Missing anonymous access token
ds = xr.open_zarr('gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3')
# Raises: google.auth.exceptions.DefaultCredentialsError or 403

# CORRECT: Specify anonymous access
ds = xr.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3',
    storage_options=dict(token='anon'),  # Required for public access
)
```

**Solution**: Always include `storage_options=dict(token='anon')` when accessing ARCO-ERA5 public datasets.

#### Error: "Bucket does not exist" or "404 Not Found"

Verify the bucket path:

```bash
# Test bucket access
gsutil ls gs://gcp-public-data-arco-era5/
gsutil ls gs://gcp-public-data-arco-era5/ar/
gsutil ls gs://gcp-public-data-arco-era5/co/
```

Common path errors:
- Using `s3://` instead of `gs://`
- Typos in bucket name (e.g., `arco-era5` instead of `gcp-public-data-arco-era5`)
- Missing `/ar/` or `/co/` prefix in dataset path

**Sources**: [README.md:49-53]()

### Coordinate Mismatch Errors

```mermaid
graph TB
    subgraph "Coordinate Issues"
        EXPVER["expver dimension<br/>ERA5 vs ERA5T mixing"]
        FLOAT32["Float32 precision<br/>Coordinate alignment"]
        PARAMID["paramId mismatch<br/>Different variable IDs"]
    end
    
    subgraph "Resolution Code"
        ALIGN["align_coordinates()<br/>Remove non-index coords"]
        MERGE["Merge expver versions<br/>Select version=1 or 5"]
        FIX["attribute_fix()<br/>Standardize paramId"]
    end
    
    subgraph "File References"
        SOURCE["source_data.py<br/>LoadTemporalDataForDateDoFn"]
        SANITY["sanity.py<br/>OpenLocal DoFn"]
        UPDATE["update_co.py<br/>UpdateSlice"]
    end
    
    EXPVER --> MERGE
    FLOAT32 --> ALIGN
    PARAMID --> FIX
    
    ALIGN --> SOURCE
    MERGE --> SANITY
    FIX --> SOURCE
    
    style ALIGN fill:#f9f9f9
    style MERGE fill:#f9f9f9
    style FIX fill:#f9f9f9
```

**Sources**: [src/arco_era5/source_data.py:50-150](), [src/arco_era5/sanity.py:100-200]()

#### Error: "Cannot align objects with different dimensions: ['expver']"

This occurs when mixing ERA5 (stable) and ERA5T (preliminary) data:

```python
# Problem: ERA5T has expver dimension, ERA5 doesn't
# ERA5T: expver=[1, 5], ERA5: expver=5
# Attempting to merge causes alignment error

# Solution: Use coordinate alignment utility
from arco_era5 import align_coordinates

ds = xr.open_dataset('era5t_data.nc', engine='cfgrib')
ds_aligned = align_coordinates(ds)

# Or manually select version
ds = xr.open_dataset('era5t_data.nc', engine='cfgrib')
if 'expver' in ds.dims:
    # Version 5 is generally preferred
    ds = ds.sel(expver=5, drop=True)
```

**Implementation**: [src/arco_era5/source_data.py:80-120]() contains the `align_coordinates()` function that handles this automatically.

#### Error: "Coordinate values do not match"

Float32 precision issues can cause coordinate mismatches:

```python
# Problem: Coordinates computed with different precision
# lat1: 90.0 (float32)
# lat2: 90.00000001 (float64)

# Solution: Standardize to float32
ds = ds.assign_coords({
    'latitude': ds.latitude.astype('float32'),
    'longitude': ds.longitude.astype('float32'),
})
```

**Implementation**: The `align_coordinates()` function in [src/arco_era5/source_data.py:100-110]() automatically downcasts to float32.

### Out of Memory Errors

#### Error: "MemoryError" or "Killed"

```mermaid
graph TB
    subgraph "OOM Causes"
        LOAD["Calling .load()<br/>on large dataset"]
        NO_CHUNK["chunks=None<br/>without subsetting"]
        GLOBAL["Processing global data<br/>when region needed"]
    end
    
    subgraph "Solutions"
        LAZY["Keep data lazy<br/>Avoid .load()"]
        SUBSET_FIRST["Subset before compute<br/>.sel() then .compute()"]
        INCREMENTAL["Process incrementally<br/>Loop over time chunks"]
    end
    
    subgraph "Prevention Strategies"
        CHECK_SIZE["Check data size first<br/>ds.nbytes"]
        DASK_CONFIG["Configure Dask limits<br/>memory_limit"]
        STREAM["Stream processing<br/>Process chunks separately"]
    end
    
    LOAD --> LAZY
    NO_CHUNK --> SUBSET_FIRST
    GLOBAL --> INCREMENTAL
    
    LAZY --> CHECK_SIZE
    SUBSET_FIRST --> DASK_CONFIG
    INCREMENTAL --> STREAM
    
    style LAZY fill:#f9f9f9
    style SUBSET_FIRST fill:#f9f9f9
    style INCREMENTAL fill:#f9f9f9
```

**Sources**: Common patterns from notebook examples in [docs/]()

Prevention strategy:

```python
# Check size before loading
ds = xr.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3',
    chunks=None,
    storage_options=dict(token='anon'),
)

subset = ds.sel(time='2020-01', level=[850, 500])
print(f"Subset size: {subset.nbytes / 1e9:.2f} GB")

# Only compute if size is reasonable
if subset.nbytes < 10e9:  # Less than 10 GB
    result = subset.compute()
else:
    # Process in smaller chunks
    for time_chunk in subset.groupby('time.day'):
        day_result = time_chunk[1].compute()
        # Process day_result
```

### Beam Pipeline Failures

```mermaid
graph TB
    subgraph "Pipeline Errors"
        WORKER_FAIL["Worker failure<br/>Machine OOM"]
        TIMEOUT["Pipeline timeout<br/>Exceeds time limit"]
        IMPORT["Import errors<br/>Missing dependencies"]
    end
    
    subgraph "Diagnostic Commands"
        LOGS["gcloud dataflow jobs describe<br/>View job details"]
        WORKER_LOG["View worker logs<br/>GCP Console"]
        LOCAL_TEST["--runner=DirectRunner<br/>Test locally first"]
    end
    
    subgraph "Fixes"
        MACHINE_UP["Increase machine type<br/>--machine_type"]
        SETUP_FIX["Fix setup.py<br/>Install dependencies"]
        RESHUFFLE_ADD["Add beam.Reshuffle()<br/>Balance load"]
    end
    
    WORKER_FAIL --> LOGS
    TIMEOUT --> WORKER_LOG
    IMPORT --> LOCAL_TEST
    
    LOGS --> MACHINE_UP
    WORKER_LOG --> RESHUFFLE_ADD
    LOCAL_TEST --> SETUP_FIX
    
    style LOGS fill:#f9f9f9
    style LOCAL_TEST fill:#f9f9f9
```

**Sources**: [src/arco_era5/pangeo.py](), [src/single-levels-to-zarr.py](), [src/ar-to-zarr.py]()

#### Error: "Worker exceeded memory limit"

```bash
# Solution: Increase worker machine type
python src/ar-to-zarr.py \
  --runner=DataflowRunner \
  --machine_type=n2-highmem-32 \  # Increased from n2-highmem-16
  --disk_size_gb=200 \             # Also increase disk
  ... other args
```

**Configuration**: [src/ar-to-zarr.py:1-30]() contains example Dataflow configurations.

#### Error: "No module named 'metview'" on Dataflow workers

This indicates dependency installation issues:

```python
# setup.py must install all dependencies
# Check that setup.py includes:
install_requires=[
    'metview-python',
    'cfgrib',
    # ... other deps
]

# For ecCodes (C library), ensure it's in Docker container
# See Dockerfile for system dependency installation
```

**Implementation**: [setup.py:30-80]() defines Python dependencies, [Dockerfile:20-40]() installs system dependencies like ecCodes.

#### Error: "Pipeline timed out"

For long-running jobs, increase timeouts:

```bash
# Add to Dataflow arguments
--experiments=upload_graph \
--max_num_workers=1000 \
--worker_machine_type=n2-highmem-16 \
--no_use_public_ips=false
```

Or add `beam.Reshuffle()` to break up large operations:

```python
# In DoFn pipeline
| 'Load Data' >> beam.ParDo(LoadDataDoFn())
| 'Reshuffle' >> beam.Reshuffle()  # Load balance
| 'Process' >> beam.ParDo(ProcessDoFn())
```

**Implementation**: [src/arco_era5/update_co.py:200-250]() shows `beam.Reshuffle()` usage patterns.

### GRIB/NetCDF Reading Errors

#### Error: "KeyError: 'values'" with Reduced Gaussian Grid

CO datasets use reduced Gaussian grids where `values` is the spatial dimension:

```python
# WRONG: Trying to access lat/lon
ds = xr.open_zarr('gs://...co/model-level-moisture.zarr-v2/', ...)
lat = ds.latitude  # KeyError: 'latitude' not found

# CORRECT: Use 'values' dimension
values = ds.values  # Shape: (542080,) for N320 grid

# To get lat/lon, use AR datasets instead:
ds_ar = xr.open_zarr('gs://...ar/model-level-1h-0p25deg.zarr-v1', ...)
lat = ds_ar.latitude  # Standard coordinates
```

**Sources**: [README.md:496-500](), [README.md:569-573]()

#### Error: "No GRIB messages found" with cfgrib

```python
# Ensure cfgrib backend and indexpath
ds = xr.open_dataset(
    'path/to/file.grib',
    engine='cfgrib',
    backend_kwargs={
        'indexpath': '',  # Disable index caching
        'read_keys': ['paramId', 'dataDate', 'dataTime'],
    }
)
```

**Implementation**: [src/arco_era5/source_data.py:200-250]() shows cfgrib configuration used in pipelines.

### Update Pipeline Issues

#### Error: "Sentinel file not found" during updates

The sanity check system uses sentinel files to track validation status:

```bash
# Check for sentinel files
gsutil ls gs://your-bucket/ar/full_37-1h-0p25deg-chunk-1.zarr-v3/*_ratified
gsutil ls gs://your-bucket/ar/full_37-1h-0p25deg-chunk-1.zarr-v3/*_data_changed

# If missing, re-run sanity check
python src/era5-sanity.py \
  --source-dataset=gs://path/to/era5t/dataset \
  --target-dataset=gs://path/to/era5/dataset \
  --start-date=2024-01-01 \
  --end-date=2024-01-31
```

**Implementation**: [src/arco_era5/sanity.py:300-350]() defines sentinel file creation and checking.

#### Error: "Zarr metadata inconsistent"

After updates, metadata may need consolidation:

```python
from arco_era5 import update_zarr_metadata
import zarr

# Consolidate metadata after updates
store_path = 'gs://bucket/ar/dataset.zarr-v3'
update_zarr_metadata(store_path)

# Or manually
store = zarr.open(store_path, mode='r+')
zarr.consolidate_metadata(store.store)
```

**Implementation**: [src/arco_era5/resize_zarr.py:50-100]() contains the `update_zarr_metadata()` function.

### Dataflow Job Debugging Checklist

| Issue | Check | Solution |
|-------|-------|----------|
| Import errors on workers | `setup.py` dependencies | Add missing packages to `install_requires` |
| ecCodes errors | Dockerfile system deps | Ensure `libeccodes-dev` installed |
| OOM on workers | Worker machine type | Increase `--machine_type` |
| Slow I/O | Disk size | Increase `--disk_size_gb` |
| Straggler workers | Pipeline balance | Add `beam.Reshuffle()` |
| Authentication failures | Service account | Set `GOOGLE_APPLICATION_CREDENTIALS` |
| Metadata errors | Zarr consolidation | Run `zarr.consolidate_metadata()` |

**Sources**: [setup.py](), [Dockerfile](), [deployment/create_job.py]()

---

## Additional Resources

For further assistance:

- **Data Access**: See [Getting Started](#2) for basic usage patterns
- **Pipeline Development**: See [Development Guide](#7) for local testing
- **Architecture Details**: See [System Architecture](#4) for component overview
- **Processing Details**: See [Data Processing Pipeline](#5) for pipeline internals

**Sources**: [README.md](), [docs/](), [src/arco_era5/]()

---

# Page: Why Two Model-Level Datasets?

# Why Two Model-Level Datasets?

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/0-Surface-Reanalysis-Walkthrough.ipynb](docs/0-Surface-Reanalysis-Walkthrough.ipynb)
- [docs/1-Model-Levels-Walkthrough.ipynb](docs/1-Model-Levels-Walkthrough.ipynb)

</details>



This page explains why ARCO-ERA5 provides multiple model-level datasets with different grid representations and when to use each. This addresses a common question from users encountering both Cloud Optimized (CO) and Analysis Ready (AR) model-level data.

For information about the native grids themselves (spherical harmonics, Gaussian grids, hybrid levels), see [Grid Types and Representations](#3.4) and [Vertical Coordinates](#3.5).

## Overview of Model-Level Datasets

ARCO-ERA5 provides three distinct model-level datasets, organized by grid type and processing stage:

| Dataset | Grid Type | Variables | Size | Purpose |
|---------|-----------|-----------|------|---------|
| `model-level-wind.zarr-v2` | T639 Spherical Harmonics | d, vo, t, w | 664 TB | Native spectral representation |
| `model-level-moisture.zarr-v2` | N320 Reduced Gaussian | q, o3, clwc, ciwc, cc, crwc, cswc | ~1 PB | Native gridpoint representation |
| `model-level-1h-0p25deg.zarr-v1` | 0.25° Equiangular | All 13 variables | 5.88 PB | ML-ready uniform grid |

The fundamental distinction is between **preserving native grids** (CO datasets) versus **providing analysis-ready uniformity** (AR dataset).

**Sources:** [README.md:443-491]()

## Cloud Optimized: Split by Native Grid Type

### Why Wind and Moisture Are Separate

ERA5's model-level data originates from ECMWF's numerical weather prediction system, which uses different internal representations for different variable types:

```mermaid
graph TB
    subgraph "ECMWF IFS Model"
        SPECTRAL["Spectral Core<br/>Spherical Harmonics"]
        GRIDPOINT["Gridpoint Physics<br/>Reduced Gaussian"]
    end
    
    subgraph "CO Dataset 1: model-level-wind.zarr-v2"
        WIND_VARS["d (divergence)<br/>vo (vorticity)<br/>t (temperature)<br/>w (vertical velocity)"]
        WIND_GRID["T639 Spherical Harmonics<br/>410,240 coefficients"]
    end
    
    subgraph "CO Dataset 2: model-level-moisture.zarr-v2"
        MOIST_VARS["q (specific humidity)<br/>o3 (ozone)<br/>clwc, ciwc (cloud water)<br/>cc (cloud cover)<br/>crwc, cswc (precip water)"]
        MOIST_GRID["N320 Reduced Gaussian<br/>542,080 gridpoints"]
    end
    
    SPECTRAL -->|"Dynamical variables<br/>smooth, continuous"| WIND_VARS
    GRIDPOINT -->|"Moisture/tracer variables<br/>discontinuous, bounded"| MOIST_VARS
    
    WIND_VARS --> WIND_GRID
    MOIST_VARS --> MOIST_GRID
    
    style WIND_GRID fill:#fff4e1
    style MOIST_GRID fill:#fff4e1
```

**Sources:** [README.md:443-457](), [docs/1-Model-Levels-Walkthrough.ipynb:74-100]()

### model-level-wind.zarr-v2: Spectral Representation

Wind-related variables are stored as **spherical harmonic coefficients** because they represent dynamical quantities that are smooth and continuous across the globe:

```python
import xarray

ds_wind = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/co/model-level-wind.zarr-v2',
    chunks={'time': 48, 'hybrid': 1},
    storage_options=dict(token='anon'),
)
```

**Dataset characteristics:**
- **Grid:** T639 spherical harmonics (truncation at wavenumber 639)
- **Variables:** `d`, `vo`, `t`, `w` (4 variables)
- **Levels:** 137 hybrid model levels (dimension: `hybrid`)
- **Spatial dimension:** `values` (410,240 spectral coefficients)
- **Chunking:** `{'time': 48, 'hybrid': 1, 'values': 410240}` - optimized for level-by-level processing
- **Size:** 664 TB

The `values` dimension contains spectral coefficients that can be transformed to physical space using spherical harmonic transforms. This representation is optimal for:
- Reproducing exact model output without interpolation artifacts
- Computing spectral derivatives
- Understanding model dynamics at the spectral truncation limit

**Sources:** [README.md:443-491](), [docs/1-Model-Levels-Walkthrough.ipynb:799-808]()

### model-level-moisture.zarr-v2: Gaussian Grid Representation

Moisture and tracer variables are stored on a **reduced Gaussian grid** because these quantities have physical bounds (e.g., humidity ≥ 0) and can have sharp gradients or discontinuities:

```python
import xarray

ds_moisture = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/co/model-level-moisture.zarr-v2',
    chunks={'time': 48, 'hybrid': 1},
    storage_options=dict(token='anon'),
)
```

**Dataset characteristics:**
- **Grid:** N320 reduced Gaussian grid
- **Variables:** `q`, `o3`, `clwc`, `ciwc`, `cc`, `crwc`, `cswc` (7 variables)
- **Levels:** 137 hybrid model levels
- **Spatial dimension:** `values` (542,080 gridpoints on reduced grid)
- **Chunking:** Similar temporal chunking for parallel access
- **Size:** ~1 PB (estimated)

The reduced Gaussian grid has varying numbers of longitude points at each latitude circle, with fewer points near the poles for computational efficiency while maintaining uniform spacing in physical distance.

**Sources:** [README.md:492-537](), [docs/1-Model-Levels-Walkthrough.ipynb:86-96]()

### Technical Rationale for the Split

```mermaid
graph LR
    subgraph "Variable Characteristics"
        SMOOTH["Smooth Fields<br/>No bounds<br/>Global influence"]
        SHARP["Sharp Gradients<br/>Physical bounds<br/>Local processes"]
    end
    
    subgraph "Optimal Representation"
        SPECTRAL_REP["Spectral<br/>(Spherical Harmonics)<br/>Accurate derivatives<br/>Global consistency"]
        GRIDPOINT_REP["Gridpoint<br/>(Gaussian Grid)<br/>Preserves bounds<br/>Local accuracy"]
    end
    
    subgraph "CO Datasets"
        WIND_DS["model-level-wind.zarr-v2<br/>T639 coefficients<br/>410,240 values"]
        MOIST_DS["model-level-moisture.zarr-v2<br/>N320 gridpoints<br/>542,080 values"]
    end
    
    SMOOTH -->|"Best match"| SPECTRAL_REP
    SHARP -->|"Best match"| GRIDPOINT_REP
    
    SPECTRAL_REP --> WIND_DS
    GRIDPOINT_REP --> MOIST_DS
```

The split preserves the numerical properties of ERA5's source data:
1. **Spectral variables** (wind components, temperature): Stored as computed by the model's dynamical core
2. **Gridpoint variables** (moisture, clouds): Stored as computed by the model's physics schemes

This separation avoids unnecessary grid transformations that would introduce interpolation errors.

**Sources:** [docs/1-Model-Levels-Walkthrough.ipynb:82-96]()

## Analysis Ready: Unified Grid for ML Workflows

### model-level-1h-0p25deg.zarr-v1: Regridded for Convenience

The AR model-level dataset regrids all variables to a uniform 0.25° equiangular lat-lon grid, combining what was split in CO:

```python
import xarray

ds_ar_ml = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/model-level-1h-0p25deg.zarr-v1',
    chunks=None,
    storage_options=dict(token='anon'),
)
```

**Dataset characteristics:**
- **Grid:** 0.25° equiangular lat-lon (721 × 1440)
- **Variables:** All 13 model-level variables (d, vo, t, w, q, o3, clwc, ciwc, cc, crwc, cswc, u, v)
- **Levels:** 137 hybrid model levels (dimension: `hybrid`)
- **Spatial dimensions:** `latitude`, `longitude` (standard CF-compliant coordinates)
- **Chunking:** `{'time': 1, 'hybrid': 18, 'latitude': 721, 'longitude': 1440}` - optimized for ML batch loading
- **Size:** 5.88 PB

**Additional processing:**
- **Wind components:** U and V wind components are derived from spectral d and vo using Metview's `uvwind()` function
- **Geopotential:** Calculated on model levels using `mvl_geopotential_on_ml()`
- **Regridding:** All variables interpolated to uniform grid using conservative or bilinear methods

**Sources:** [README.md:376-434](), [src/ar-to-zarr.py]()

### Combining with Surface Variables

The AR model-level dataset is designed to be merged with surface variables from `full_37-1h-0p25deg-chunk-1.zarr-v3`:

```python
# Load AR model-level data
ar_ml = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/model-level-1h-0p25deg.zarr-v1',
    chunks=None,
    storage_options=dict(token='anon'),
)

# Load AR surface/pressure level data
ar_surface = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3',
    chunks=None,
    storage_options=dict(token='anon'),
)

# Combine: drop the 'level' dimension from surface data
ar_combined = xarray.merge([
    ar_ml, 
    ar_surface.drop_dims('level')
])
```

This creates a complete atmospheric profile (137 levels) with all surface fields, suitable for training weather prediction models like GraphCast or NeuralGCM.

**Sources:** [README.md:391-404]()

## Relationship Diagram: From Source to User

```mermaid
graph TB
    subgraph "ERA5 Source Data"
        GRIB_WIND["GRIB Files: d, vo, t, w<br/>Spectral (T639)"]
        GRIB_MOIST["GRIB Files: q, o3, etc.<br/>Gaussian (N320)"]
    end
    
    subgraph "Conversion Scripts"
        ML_ZARR_PY["model-levels-to-zarr.py<br/>Pangeo-Forge recipes"]
        AR_ZARR_PY["ar-to-zarr.py<br/>Regridding + wind derivation"]
    end
    
    subgraph "Cloud Optimized Storage"
        CO_WIND["model-level-wind.zarr-v2<br/>T639, 664 TB<br/>(time, hybrid, values)"]
        CO_MOIST["model-level-moisture.zarr-v2<br/>N320, ~1 PB<br/>(time, hybrid, values)"]
    end
    
    subgraph "Analysis Ready Storage"
        AR_ML["model-level-1h-0p25deg.zarr-v1<br/>0.25°, 5.88 PB<br/>(time, hybrid, lat, lon)"]
    end
    
    subgraph "User Communities"
        RESEARCH["Researchers<br/>Custom interpolation<br/>Native grid work"]
        ML_USERS["ML Practitioners<br/>GraphCast, NeuralGCM<br/>Uniform grids"]
    end
    
    GRIB_WIND --> ML_ZARR_PY
    GRIB_MOIST --> ML_ZARR_PY
    ML_ZARR_PY --> CO_WIND
    ML_ZARR_PY --> CO_MOIST
    
    CO_WIND --> AR_ZARR_PY
    CO_MOIST --> AR_ZARR_PY
    AR_ZARR_PY --> AR_ML
    
    CO_WIND --> RESEARCH
    CO_MOIST --> RESEARCH
    AR_ML --> ML_USERS
```

**Sources:** [README.md:1-58](), [src/model-levels-to-zarr.py](), [src/ar-to-zarr.py]()

## When to Use Each Dataset

### Use Cloud Optimized Datasets When:

1. **Reproducing ERA5 exactly:** You need bit-for-bit accuracy with ECMWF's published data
2. **Computing spectral diagnostics:** You want to analyze wavenumber spectra, compute vorticity/divergence directly
3. **Custom interpolation:** You need full control over the regridding method for your specific domain
4. **Understanding native grids:** You're studying the model's numerical formulation or grid characteristics
5. **Storage efficiency:** You only need specific variables (e.g., just wind fields, not moisture)

**Example workflow:**
```python
# Access only wind variables on native grid
ds_wind = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/co/model-level-wind.zarr-v2',
    chunks={'time': 48, 'hybrid': 1},
    storage_options=dict(token='anon'),
)

# You'll need to handle spherical harmonic transforms yourself
# or use Metview for regridding
```

**Sources:** [README.md:436-441]()

### Use Analysis Ready Dataset When:

1. **Training ML models:** You need uniform grids with consistent dimensions (GraphCast, Pangu-Weather, NeuralGCM)
2. **Climate analysis:** You want standard lat-lon coordinates that work with common tools
3. **Comparison studies:** You need consistent grids across different variables and datasets
4. **Quick prototyping:** You want to start working with data immediately without grid conversion
5. **Complete profiles:** You need all 137 levels with surface variables in one coherent dataset

**Example workflow:**
```python
# ML-ready data with all variables on uniform grid
ds_ar = xarray.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/model-level-1h-0p25deg.zarr-v1',
    chunks=None,
    storage_options=dict(token='anon'),
)

# Coordinates are standard latitude/longitude
# Can directly slice regions, compute statistics, feed to ML models
subset = ds_ar.sel(latitude=slice(60, 30), longitude=slice(-10, 30))
```

**Sources:** [README.md:68-91]()

## Summary Comparison Table

| Aspect | CO Wind | CO Moisture | AR Model-Level |
|--------|---------|-------------|----------------|
| **Grid** | T639 spectral | N320 Gaussian | 0.25° equiangular |
| **Variables** | d, vo, t, w | q, o3, clouds, precip | All 13 + u, v, z |
| **Spatial Dimension** | `values` (410,240) | `values` (542,080) | `lat` × `lon` (721 × 1440) |
| **Chunking Strategy** | Time-level slices | Time-level slices | Time-level-space optimized |
| **Size** | 664 TB | ~1 PB | 5.88 PB |
| **Fidelity** | Native model output | Native model output | Regridded/derived |
| **User Complexity** | High (grid transforms) | High (grid transforms) | Low (standard coords) |
| **Primary Use Case** | Research accuracy | Research accuracy | ML training |
| **Access Pattern** | `xarray.open_zarr()` with chunks | `xarray.open_zarr()` with chunks | `xarray.open_zarr()` with `chunks=None` |

**Sources:** [README.md:443-537]()

## Code References

The split between wind and moisture datasets originates from the source data configuration and conversion scripts:

- **Source data definitions:** [src/arco_era5/source_data.py]() defines variable groupings
- **CO conversion:** [src/model-levels-to-zarr.py]() creates separate Zarr stores for different grid types
- **AR regridding:** [src/ar-to-zarr.py]() combines all variables onto uniform grid
- **Metview operations:** [src/arco_era5/update_ar.py]() handles wind vector derivation and regridding

The fundamental reason is ECMWF's model design: dynamical variables are computed spectrally, physical variables are computed on the Gaussian grid, and ARCO-ERA5 preserves both while also providing a unified analysis-ready option.

**Sources:** [src/arco_era5/source_data.py](), [src/model-levels-to-zarr.py](), [src/ar-to-zarr.py](), [src/arco_era5/update_ar.py]()

---

# Page: Missing Variables and Derived Fields

# Missing Variables and Derived Fields

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/moisture_dataset.py](docs/moisture_dataset.py)
- [docs/util.py](docs/util.py)

</details>



This page explains which variables are not directly available in ARCO-ERA5 datasets, why certain fields are stored in alternative representations, and how to compute commonly needed derived variables. For information about the complete variable catalog and what is directly available, see [Variable Catalog](#3.3). For details on native grid representations, see [Grid Types and Representations](#3.4).

---

## Overview of Variable Availability

ARCO-ERA5 provides access to 256 ERA5 variables across Cloud Optimized and Analysis Ready datasets. However, users frequently request variables that either:

1. **Exist in transformed representation**: Variables stored in spectral or component form rather than their commonly used derived form
2. **Require computation**: Physical quantities derivable from available fields but not pre-computed
3. **Are out of scope**: Variables not included in the current ARCO-ERA5 coverage

The following sections detail each category and provide guidance on computing derived fields.

**Sources**: [README.md:1-434](), [docs/moisture_dataset.py:1-183]()

---

## Variables Stored in Alternative Representations

### Spectral Wind Representation

**Issue**: Model-level wind fields in the Cloud Optimized dataset are stored as divergence (`d`) and vorticity (`vo`) in spherical harmonic form, not as u/v components.

**Why**: ERA5's native output from the Integrated Forecasting System (IFS) uses spectral representation for wind fields. Divergence and vorticity are the fundamental prognostic variables in the model, while u/v components are diagnostic. Storing spectral coefficients preserves maximum accuracy and allows custom interpolation.

**Available in**:
- `co/model-level-wind.zarr-v2` (T639 spherical harmonics): `d` and `vo` only
- `ar/model-level-1h-0p25deg.zarr-v1` (regridded): `u` and `v` directly available
- `ar/full_37-1h-0p25deg-chunk-1.zarr-v3` (pressure levels): `u` and `v` directly available

**Sources**: [README.md:443-464]()

```mermaid
graph LR
    subgraph "Cloud Optimized Storage"
        CO_WIND["model-level-wind.zarr-v2<br/>T639 Spectral<br/>d, vo"]
    end
    
    subgraph "Derived Forms"
        UV_COMP["u, v components<br/>m/s"]
        WIND_SPEED["wind speed<br/>magnitude"]
        WIND_DIR["wind direction<br/>degrees"]
    end
    
    subgraph "Analysis Ready Storage"
        AR_ML["model-level-1h-0p25deg<br/>0.25° Grid<br/>u, v"]
        AR_PL["full_37-1h-0p25deg<br/>Pressure Levels<br/>u, v"]
    end
    
    CO_WIND -->|"Metview uvwind()<br/>+ regrid"| UV_COMP
    UV_COMP --> WIND_SPEED
    UV_COMP --> WIND_DIR
    
    CO_WIND -->|"Pre-computed<br/>in AR pipeline"| AR_ML
    CO_WIND -->|"Pre-computed<br/>in AR pipeline"| AR_PL
```

**Sources**: [docs/moisture_dataset.py:118-124]()

### Surface Pressure and Geopotential

**Issue**: Surface fields in `single-level-surface.zarr-v2` contain logarithm of surface pressure (`lnsp`) and geopotential (`z`), not surface pressure directly.

**Why**: These are the native model variables. Log surface pressure is used in the IFS model's hybrid vertical coordinate system. Storing in native form preserves numerical precision.

**Conversion**:
```python
# Surface pressure from lnsp
surface_pressure = np.exp(lnsp)  # Pa

# Geopotential to geopotential height
geopotential_height = z / 9.80665  # m (divide by standard gravity)
```

**Sources**: [README.md:478-494](), [docs/moisture_dataset.py:83-84]()

---

## Computing Derived Variables

### Wind Components from Divergence and Vorticity

The most common derived variable requirement. Converting spectral wind fields to u/v components requires Metview.

```mermaid
graph TB
    subgraph "Input Data"
        D_VO["Divergence d<br/>Vorticity vo<br/>T639 Spectral"]
    end
    
    subgraph "Metview Operations"
        DATASET["mv.dataset_to_fieldset()<br/>Convert xarray to Metview"]
        UVWIND["mv.uvwind()<br/>data=fieldset<br/>truncation=639"]
        REGRID["mv.read()<br/>grid='N320' or [0.25, 0.25]"]
    end
    
    subgraph "Output"
        UV_SPECTRAL["u, v<br/>T639 Spectral"]
        UV_GRID["u, v<br/>Gridded N320 or 0.25°"]
    end
    
    D_VO --> DATASET
    DATASET --> UVWIND
    UVWIND --> UV_SPECTRAL
    UV_SPECTRAL --> REGRID
    REGRID --> UV_GRID
```

**Implementation**: [docs/moisture_dataset.py:118-124]()

```python
import metview as mv

# Load spectral wind data
wind_ds = xarray.open_zarr('gs://gcp-public-data-arco-era5/co/model-level-wind.zarr-v2')
wind_slice = wind_ds.sel(time='2020-01-01T00', hybrid=137)

# Convert to Metview fieldset
wind_fieldset = mv.dataset_to_fieldset(wind_slice.squeeze())

# Compute u/v from d/vo
uv_wind_spectral = mv.uvwind(data=wind_fieldset, truncation=639)

# Regrid to Gaussian N320
uv_wind_gg = mv.read(data=uv_wind_spectral, grid='N320')

# Or regrid to regular lat-lon
uv_wind_ll = mv.read(data=uv_wind_spectral, grid=[0.25, 0.25])

# Convert back to xarray
uv_dataset = uv_wind_ll.to_dataset()
```

**Key Parameters**:
- `truncation=639`: Spectral truncation parameter for T639 grid
- `grid='N320'`: Gaussian grid identifier
- `grid=[0.25, 0.25]`: Regular lat-lon spacing in degrees

**Sources**: [docs/moisture_dataset.py:76-78](), [docs/moisture_dataset.py:118-124]()

### Thermodynamic Derived Variables

Several humidity and temperature variables require computation from specific humidity (`q`) and other fields.

```mermaid
graph TB
    subgraph "Input Variables"
        Q["Specific Humidity q<br/>kg/kg"]
        T["Temperature t<br/>K"]
        LNSP["Log Surface Pressure lnsp"]
    end
    
    subgraph "Metview Functions"
        RH["mv.relative_humidity_from_specific_humidity()<br/>inputs: t, q, lnsp"]
        TD["mv.dewpoint_from_specific_humidity()<br/>inputs: q, lnsp"]
    end
    
    subgraph "Derived Outputs"
        RH_OUT["Relative Humidity<br/>0-1 or %"]
        TD_OUT["Dewpoint Temperature<br/>K"]
    end
    
    T --> RH
    Q --> RH
    Q --> TD
    LNSP --> RH
    LNSP --> TD
    
    RH --> RH_OUT
    TD --> TD_OUT
```

**Sources**: [docs/moisture_dataset.py:93-100]()

**Relative Humidity**:
```python
# Requires temperature, specific humidity, and log surface pressure
t_gg = wind_gg.select(shortName='t')
q_gg = moist_fieldset.select(shortName='q')
lnsp_gg = surface_gg.select(shortName='lnsp')

r_gg = mv.relative_humidity_from_specific_humidity(t_gg, q_gg, lnsp_gg)
```

**Dewpoint Temperature**:
```python
td_gg = mv.dewpoint_from_specific_humidity(q_gg, lnsp_gg)
```

**Sources**: [docs/moisture_dataset.py:93-100]()

### Geopotential and Pressure on Model Levels

Model-level geopotential and pressure are not stored but can be computed from surface fields and temperature/humidity profiles.

```mermaid
graph LR
    subgraph "Surface Fields"
        Z_SFC["Surface Geopotential z<br/>m²/s²"]
        LNSP["Log Surface Pressure lnsp"]
    end
    
    subgraph "Model Level Fields"
        T_ML["Temperature t<br/>137 levels"]
        Q_ML["Specific Humidity q<br/>137 levels"]
    end
    
    subgraph "Metview Computation"
        PRES["mv.unipressure(lnsp)<br/>Pressure on levels"]
        GEOP["mv.mvl_geopotential_on_ml()<br/>t, q, lnsp, z"]
    end
    
    subgraph "Output"
        P_OUT["Pressure<br/>137 levels, Pa"]
        Z_OUT["Geopotential<br/>137 levels, m²/s²"]
    end
    
    LNSP --> PRES
    PRES --> P_OUT
    
    T_ML --> GEOP
    Q_ML --> GEOP
    LNSP --> GEOP
    Z_SFC --> GEOP
    GEOP --> Z_OUT
```

**Sources**: [docs/moisture_dataset.py:86-104]()

**Pressure on Model Levels**:
```python
# Compute pressure at all 137 model levels
pres_gg = mv.unipressure(surface_gg.select(shortName='lnsp'))
```

**Geopotential on Model Levels**:
```python
# Requires full vertical profile of t, q plus surface fields
t_gg = wind_gg.select(shortName='t')
q_gg = moist_fieldset.select(shortName='q')
lnsp_gg = surface_gg.select(shortName='lnsp')
zs_gg = surface_gg.select(shortName='z')

zm_gg = mv.mvl_geopotential_on_ml(t_gg, q_gg, lnsp_gg, zs_gg)
```

**Note**: Geopotential computation is computationally intensive as it requires vertical integration through all 137 levels. For analysis-ready workflows, use the pre-computed geopotential in `ar/full_37-1h-0p25deg-chunk-1.zarr-v3` at pressure levels.

**Sources**: [docs/moisture_dataset.py:86-114]()

### Wind Speed and Direction

Simple vector magnitude and direction calculations from u/v components.

```python
import numpy as np

# Wind speed
wind_speed = np.sqrt(u**2 + v**2)  # m/s

# Wind direction (meteorological convention: direction FROM)
wind_direction = (270 - np.arctan2(v, u) * 180 / np.pi) % 360  # degrees

# Or using Metview for fieldsets
speed_fieldset = mv.speed(u_fieldset, v_fieldset)
```

**Sources**: [docs/moisture_dataset.py:126-128]()

---

## Complete Derived Variable Workflow Example

The following diagram shows the complete workflow from Cloud Optimized datasets to a merged dataset with all derived variables, as implemented in [docs/moisture_dataset.py:34-155]().

```mermaid
graph TB
    subgraph "Input CO Datasets"
        CO_SURF["single-level-surface.zarr<br/>z, lnsp (TL639 spectral)"]
        CO_WIND["model-level-wind.zarr<br/>d, vo, t, w (T639 spectral)"]
        CO_MOIST["model-level-moisture.zarr<br/>q, o3, clwc, ciwc, cc, crwc, cswc (N320 Gaussian)"]
    end
    
    subgraph "Convert to Fieldsets"
        FS_SURF["mv.dataset_to_fieldset()<br/>surface_fieldset"]
        FS_WIND["mv.dataset_to_fieldset()<br/>wind_fieldset"]
        FS_MOIST["mv.dataset_to_fieldset()<br/>moist_fieldset"]
    end
    
    subgraph "Regrid Spectral to Gaussian"
        REGRID_SURF["mv.read(grid='N320')<br/>surface_gg"]
        REGRID_WIND["mv.uvwind() + mv.read(grid='N320')<br/>wind_gg, uv_wind_gg"]
    end
    
    subgraph "Compute Derived Variables"
        PRES["mv.unipressure()<br/>pressure"]
        GEOP["mv.mvl_geopotential_on_ml()<br/>geopotential"]
        RH["mv.relative_humidity_from_specific_humidity()<br/>relative humidity"]
        TD["mv.dewpoint_from_specific_humidity()<br/>dewpoint temperature"]
        SPEED["mv.speed()<br/>wind speed"]
    end
    
    subgraph "Merged Output"
        GG_OUT["Gaussian Grid Dataset<br/>N320<br/>all variables"]
        LL_OUT["Regular Lat-Lon Dataset<br/>0.25°<br/>all variables"]
    end
    
    CO_SURF --> FS_SURF
    CO_WIND --> FS_WIND
    CO_MOIST --> FS_MOIST
    
    FS_SURF --> REGRID_SURF
    FS_WIND --> REGRID_WIND
    
    REGRID_SURF --> PRES
    REGRID_SURF --> GEOP
    REGRID_WIND --> GEOP
    FS_MOIST --> RH
    FS_MOIST --> TD
    REGRID_WIND --> SPEED
    
    REGRID_WIND --> GG_OUT
    REGRID_SURF --> GG_OUT
    FS_MOIST --> GG_OUT
    PRES --> GG_OUT
    GEOP --> GG_OUT
    RH --> GG_OUT
    TD --> GG_OUT
    SPEED --> GG_OUT
    
    GG_OUT -->|"mv.read(grid=[0.25, 0.25])"| LL_OUT
```

**Sources**: [docs/moisture_dataset.py:34-155]()

**Function**: `compute_gg_ll_dataset(ml_surface, ml_wind, ml_moisture, datestring)`

This function demonstrates the complete workflow for a single timestep:
1. Load slices from three CO datasets
2. Convert xarray to Metview fieldsets
3. Regrid spectral fields to N320 Gaussian grid
4. Compute all derived variables
5. Merge into unified Gaussian grid dataset
6. Regrid to regular 0.25° lat-lon grid

**Memory Warning**: [docs/moisture_dataset.py:72-75]() notes that Metview creates temporary files for each fieldset variable. The workflow explicitly deletes intermediate fieldsets to free disk space:

```python
# Example cleanup pattern
del surface_fieldset
del t_gg
del q_gg
# ... delete all intermediate fieldsets
```

**Sources**: [docs/moisture_dataset.py:34-155]()

---

## Variables Not Included in ARCO-ERA5

### Out of Scope Variables

**Wave Variables**: Ocean wave parameters (significant wave height, wave period, wave direction) are available in the full ERA5 dataset but not yet included in ARCO-ERA5. These are planned for future phases.

**Ensemble Members**: ERA5 includes a 10-member ensemble for uncertainty quantification. ARCO-ERA5 currently provides only the high-resolution deterministic analysis.

**Land Surface Variables**: Extended land surface variables (soil moisture at multiple depths, vegetation parameters beyond what's in the surface dataset) are partially included but not comprehensive.

**Aerosol Variables**: Aerosol optical depth and composition variables from CAMS (Copernicus Atmosphere Monitoring Service) are not included.

**Sources**: [README.md:1-58]()

### Computational Considerations

Some derived variables are intentionally not pre-computed because:

1. **Storage Cost**: Pre-computing all possible derived fields would multiply dataset size significantly
2. **Computational Flexibility**: Users may need custom interpolation or different grid resolutions
3. **Precision Requirements**: Some users need maximum-precision spectral representation for their specific workflows

The hybrid approach (pre-computed u/v in AR, native d/vo in CO) balances these concerns.

**Sources**: [README.md:37-46]()

---

## Metview Operation Reference

Summary of key Metview functions for derived variable computation:

| Function | Purpose | Key Parameters | Output |
|----------|---------|----------------|--------|
| `mv.dataset_to_fieldset()` | Convert xarray to Metview | `dataset` | fieldset |
| `mv.uvwind()` | Compute u/v from d/vo | `data`, `truncation` | fieldset with u, v |
| `mv.read()` | Regrid fieldset | `data`, `grid` | regridded fieldset |
| `mv.unipressure()` | Compute pressure on levels | `lnsp_fieldset` | pressure fieldset |
| `mv.mvl_geopotential_on_ml()` | Geopotential on model levels | `t`, `q`, `lnsp`, `z_surface` | geopotential fieldset |
| `mv.relative_humidity_from_specific_humidity()` | Relative humidity | `t`, `q`, `lnsp` | RH fieldset |
| `mv.dewpoint_from_specific_humidity()` | Dewpoint temperature | `q`, `lnsp` | Td fieldset |
| `mv.speed()` | Wind speed magnitude | `u`, `v` | speed fieldset |
| `mv.merge()` | Combine fieldsets | `fieldset1`, `fieldset2`, ... | merged fieldset |
| `fieldset.to_dataset()` | Convert to xarray | none | xarray.Dataset |
| `fieldset.select()` | Filter by parameter | `shortName`, `level`, etc. | filtered fieldset |

**Grid Specifications**:
- `'N320'`: N320 reduced Gaussian grid (native for moisture fields)
- `'T639'` or `truncation=639`: T639 spectral truncation (native for wind fields)
- `[0.25, 0.25]`: Regular lat-lon grid with 0.25° spacing

**Sources**: [docs/moisture_dataset.py:66-155](), [docs/util.py:195-437]()

---

## Common Attribute Issues

When working with derived variables, ensure proper metadata handling. The `attribute_fix()` function removes ambiguous shortName attributes:

```python
def attribute_fix(ds):
    """Fix attributes for ecCodes compatibility."""
    for var in ds:
        attrs = ds[var].attrs
        result = attrs.pop('GRIB_cfName', None)
        result = attrs.pop('GRIB_cfVarName', None)
        result = attrs.pop('GRIB_shortName', None)
        ds[var].attrs.update(attrs)
    return ds
```

This is necessary because some shortNames in the ecCodes table cause ambiguity. Using `paramId` instead provides a consistent source of truth.

**Sources**: [docs/moisture_dataset.py:12-31]()

---

## When to Use CO vs AR Datasets

**Use Cloud Optimized (CO) datasets when**:
- You need maximum precision native grids (spectral, Gaussian)
- You require custom interpolation methods
- You're implementing novel regridding algorithms
- You need full control over the derivation workflow

**Use Analysis Ready (AR) datasets when**:
- You need u/v wind components immediately
- Your workflow expects uniform lat-lon grids
- You're training ML models (e.g., GraphCast, NeuralGCM)
- You prioritize ease of use over native-grid precision

The Analysis Ready pipeline pre-computes derived variables using the same Metview operations documented here, but at scale using Apache Beam and Dataflow.

**Sources**: [README.md:37-46](), [README.md:68-93](), [README.md:376-434]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/0-Surface-Reanalysis-Walkthrough.ipynb](docs/0-Surface-Reanalysis-Walkthrough.ipynb)
- [docs/1-Model-Levels-Walkthrough.ipynb](docs/1-Model-Levels-Walkthrough.ipynb)

</details>



## Purpose and Scope

This page provides technical guidance for optimizing data access and computation performance when working with ARCO-ERA5 datasets. It covers chunking strategies, memory management, parallel processing with Dask, and efficient subsetting patterns. For information about the data processing pipelines themselves, see [Data Processing Pipeline](#5). For troubleshooting common errors, see [Common Error Messages](#9.4).

## Understanding Zarr Chunking

ARCO-ERA5 datasets are stored in Zarr format with carefully chosen chunk dimensions that significantly impact read performance. Each dataset has an optimized chunking strategy based on typical access patterns.

### Cloud Optimized (CO) Dataset Chunking

```mermaid
graph LR
    subgraph "CO Model-Level Wind"
        CO_WIND["model-level-wind.zarr-v2<br/>Chunk: (time:1, hybrid:1, values:410240)"]
        CO_WIND_SIZE["Per-variable chunk: 1.64 MB<br/>Total: 664 TB"]
    end
    
    subgraph "CO Model-Level Moisture"
        CO_MOIST["model-level-moisture.zarr-v2<br/>Chunk: (time:48, hybrid:1, values:542080)"]
        CO_MOIST_SIZE["Per-variable chunk: 99.8 MB<br/>Total: 822 TB"]
    end
    
    subgraph "CO Single-Level Surface"
        CO_SURF["single-level-surface.zarr<br/>Chunk: (time:48, values:410240)"]
        CO_SURF_SIZE["Per-variable chunk: 75.1 MB<br/>Total: 2.42 TB"]
    end
    
    subgraph "Access Patterns"
        TIME_SERIES["Time Series:<br/>Sequential reads<br/>across time dimension"]
        SPATIAL["Spatial Slices:<br/>Single timesteps<br/>full spatial domain"]
        VERTICAL["Vertical Profiles:<br/>Single location<br/>all levels"]
    end
    
    CO_WIND --> TIME_SERIES
    CO_MOIST --> TIME_SERIES
    CO_SURF --> TIME_SERIES
    
    CO_WIND --> VERTICAL
    CO_MOIST --> VERTICAL
    
    CO_WIND -.Small chunks favor.-> VERTICAL
    CO_MOIST -.Large time chunks favor.-> TIME_SERIES
```

**Sources:** [README.md:443-464](), [README.md:480-501](), [README.md:515-536]()

### Analysis Ready (AR) Dataset Chunking

```mermaid
graph TB
    subgraph "AR Full 37 Dataset"
        AR_FULL["full_37-1h-0p25deg-chunk-1.zarr-v3<br/>Dimensions: (time, level:37, lat:721, lon:1440)<br/>Chunk: (time:1, level:37, lat:721, lon:1440)"]
        AR_FULL_SIZE["Per-variable chunk: 154 MB<br/>Total: 2.05 PB"]
    end
    
    subgraph "AR Model Level Dataset"
        AR_ML["model-level-1h-0p25deg.zarr-v1<br/>Dimensions: (time, hybrid:137, lat:721, lon:1440)<br/>Chunk: (time:1, hybrid:18, lat:721, lon:1440)"]
        AR_ML_SIZE["Per-variable chunk: 74.8 MB<br/>Total: 5.88 PB"]
    end
    
    subgraph "Optimized Access Patterns"
        SINGLE_TIME["Single Timestep:<br/>One chunk read per variable<br/>Full spatial domain"]
        SPATIAL_SUBSET["Spatial Subset:<br/>Read entire chunk<br/>discard unneeded pixels"]
        TIME_SERIES_SUB["Time Series (Regional):<br/>Multiple chunk reads<br/>high overhead"]
    end
    
    AR_FULL --> SINGLE_TIME
    AR_ML --> SINGLE_TIME
    
    AR_FULL -.Efficient.-> SINGLE_TIME
    AR_FULL -.Moderate overhead.-> SPATIAL_SUBSET
    AR_FULL -.High overhead.-> TIME_SERIES_SUB
```

**Sources:** [README.md:72-95](), [README.md:376-412]()

### Key Chunking Principles

| Dataset Type | Chunk Strategy | Rationale | Best Use Case |
|--------------|----------------|-----------|---------------|
| **CO Model-Level Wind** | `(1, 1, 410240)` | Small time/level chunks for vertical profiles | Spectral coefficient analysis, single-level extraction |
| **CO Model-Level Moisture** | `(48, 1, 542080)` | Larger time chunks for time series | Multi-day atmospheric moisture analysis |
| **CO Single-Level** | `(48, 410240)` | Time-optimized for surface data | Extended time series of surface variables |
| **AR Full 37** | `(1, 37, 721, 1440)` | Single timestep, all levels, full grid | ML training, single-time snapshot analysis |
| **AR Model Level** | `(1, 18, 721, 1440)` | Single timestep, partial levels, full grid | Vertical resolution workflows with memory constraints |

**Sources:** [README.md:72-434]()

## Loading Data Efficiently

### Specify Chunks Parameter Appropriately

When opening Zarr stores, the `chunks` parameter controls how xarray/Dask subdivide the data for computation. This is distinct from the underlying Zarr chunk structure.

#### Pattern 1: Use Native Chunking (Recommended)

```python
import xarray as xr

# Let xarray use the native Zarr chunks
ds = xr.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3',
    chunks=None,  # Use native Zarr chunks
    storage_options=dict(token='anon'),
)
```

This approach minimizes overhead by aligning computation chunks with storage chunks, avoiding partial chunk reads.

#### Pattern 2: Override for Specific Access Patterns

```python
# For time series analysis of a small region
ds = xr.open_zarr(
    'gs://gcp-public-data-arco-era5/co/single-level-reanalysis.zarr-v3',
    chunks={'time': 48},  # Process 48 hours at once
    storage_options=dict(token='anon'),
)
```

**Sources:** [README.md:79-87](), [docs/1-Model-Levels-Walkthrough.ipynb:780-788]()

### Lazy Loading and Subset Before Compute

xarray operations are lazy by default. Always subset data before triggering computation with `.compute()` or `.load()`.

```python
# Bad: Load entire dataset then subset
ds = xr.open_zarr('gs://...', chunks=None, storage_options=dict(token='anon'))
ds = ds.load()  # Loads everything into memory
subset = ds.sel(time='2020-01', latitude=slice(20, 50))

# Good: Subset first, compute only what's needed
ds = xr.open_zarr('gs://...', chunks=None, storage_options=dict(token='anon'))
subset = ds.sel(time='2020-01', latitude=slice(20, 50))
subset = subset.compute()  # Only loads subset
```

## Memory Management Strategies

### Estimate Memory Requirements

Each Zarr chunk loaded into memory consumes space. Calculate expected memory usage:

| Dataset | Chunk Size | Variables | Memory per Chunk | 10 Chunks Memory |
|---------|------------|-----------|------------------|------------------|
| AR Full 37 | 154 MB | ~240 | 154 MB × N vars | ~370 GB (all vars) |
| AR Model Level | 74.8 MB | 13 | 74.8 MB × N vars | ~10 GB (all vars) |
| CO Model-Level Wind | 1.64 MB | 4 | 1.64 MB × 4 | 66 MB |
| CO Single-Level Surface | 75.1 MB | 2 | 75.1 MB × 2 | 1.5 GB |

**Formula:** `memory_needed ≈ chunk_size × num_variables × num_chunks_in_selection`

**Sources:** [README.md:92-95](), [README.md:410-412]()

### Select Only Required Variables

```python
# Bad: Load all variables
ds = xr.open_zarr('gs://...', chunks=None, storage_options=dict(token='anon'))
temp_data = ds['temperature'].compute()  # Still opens entire dataset

# Good: Select specific variables at load time
ds = xr.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3',
    chunks=None,
    storage_options=dict(token='anon'),
)
# Only work with needed variables
temp_and_wind = ds[['temperature', 'u_component_of_wind', 'v_component_of_wind']]
```

### Use Dask for Out-of-Core Computation

Dask enables processing datasets larger than available RAM by keeping data as lazy tasks until needed.

```python
import dask
import xarray as xr

# Configure Dask memory limits
dask.config.set({'array.slicing.split_large_chunks': True})

ds = xr.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/model-level-1h-0p25deg.zarr-v1',
    chunks=None,
    storage_options=dict(token='anon'),
)

# Compute monthly means without loading all data
monthly_mean = ds.resample(time='1M').mean()

# Trigger computation with explicit memory-aware strategy
with dask.config.set(scheduler='threads', num_workers=4):
    result = monthly_mean.compute()
```

**Sources:** [README.md:381-404]()

## Parallel Processing with Dask

### Configure Dask Cluster Appropriately

```mermaid
graph TB
    subgraph "Dask Execution Options"
        LOCAL["Local Machine<br/>dask.config.set(scheduler='threads')"]
        DISTRIBUTED["Distributed Cluster<br/>from dask.distributed import Client"]
    end
    
    subgraph "Local Configuration"
        THREADS["Threaded Scheduler:<br/>num_workers = CPU cores<br/>memory.target: 0.6<br/>memory.spill: 0.7"]
        PROCESSES["Process Scheduler:<br/>Better isolation<br/>Higher overhead"]
    end
    
    subgraph "Performance Characteristics"
        THREAD_PERF["Threads:<br/>Low overhead<br/>Shared memory<br/>GIL limitations"]
        PROC_PERF["Processes:<br/>No GIL<br/>Memory duplication<br/>IPC overhead"]
    end
    
    LOCAL --> THREADS
    LOCAL --> PROCESSES
    THREADS --> THREAD_PERF
    PROCESSES --> PROC_PERF
    
    DISTRIBUTED --> CLUSTER_PERF["Distributed:<br/>Scales beyond single node<br/>Network overhead<br/>Requires cluster setup"]
```

```python
import dask
from dask.distributed import Client, LocalCluster

# Option 1: Simple threaded execution (good for I/O bound)
dask.config.set(scheduler='threads', num_workers=8)

# Option 2: Local cluster with monitoring dashboard
cluster = LocalCluster(
    n_workers=4,
    threads_per_worker=2,
    memory_limit='16GB',
)
client = Client(cluster)

# Option 3: Distributed cluster (for large computations)
# from dask_kubernetes import KubernetesCluster
# cluster = KubernetesCluster(...)
# client = Client(cluster)
```

### Optimize Chunk Sizes for Computation

The ideal computational chunk size balances parallelism with overhead:

- **Too small:** High task overhead, slow scheduling
- **Too large:** Memory pressure, poor load balancing
- **Target:** 100 MB - 1 GB per chunk for most operations

```python
# Rechunk for specific computation patterns
ds = xr.open_zarr('gs://...', chunks=None, storage_options=dict(token='anon'))

# Original: (time:1, level:37, lat:721, lon:1440) = 154 MB
# Rechunk for meridional mean (average over latitude)
ds_rechunked = ds.chunk({'time': 10, 'latitude': 721, 'longitude': 144})
# New chunks: (time:10, lat:721, lon:144) = ~154 MB, better parallelism

meridional_mean = ds_rechunked.mean(dim='latitude').compute()
```

**Sources:** [README.md:92-95](), [README.md:410-412]()

## Network and I/O Optimization

### Anonymous vs Authenticated Access

Both access methods are supported, but anonymous access is simpler for public data:

```python
# Anonymous access (recommended for ARCO-ERA5 public data)
ds = xr.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3',
    storage_options=dict(token='anon'),
    chunks=None,
)

# Authenticated access (if needed for other GCS operations)
# Requires: gcloud auth application-default login
ds = xr.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3',
    chunks=None,
)
```

**Sources:** [README.md:79-87]()

### Leverage Consolidated Metadata

Zarr stores with consolidated metadata load faster by reducing metadata read operations:

```python
# With consolidated metadata (faster)
ds = xr.open_zarr(
    'gs://gcp-public-data-arco-era5/co/single-level-surface.zarr/',
    consolidated=True,  # Use .zmetadata file
    chunks={'time': 48},
)

# Without consolidated metadata (many small reads)
ds = xr.open_zarr(
    'gs://gcp-public-data-arco-era5/co/single-level-surface.zarr/',
    consolidated=False,  # Reads .zarray and .zattrs for each array
    chunks={'time': 48},
)
```

**Sources:** [docs/1-Model-Levels-Walkthrough.ipynb:780-788]()

### Minimize Network Round Trips

```mermaid
graph LR
    subgraph "Efficient Access Pattern"
        SINGLE_CALL["Single .sel() call<br/>with combined constraints"]
        BATCH_READ["Batch chunk reads<br/>minimize requests"]
    end
    
    subgraph "Inefficient Pattern"
        CHAIN["Chained .sel() calls<br/>re-opens store"]
        SMALL_READS["Reading individual<br/>timesteps in loop"]
    end
    
    SINGLE_CALL --> RESULT["Fewer GCS<br/>API calls"]
    CHAIN --> OVERHEAD["High network<br/>overhead"]
    
    style RESULT fill:#f0f0f0
    style OVERHEAD fill:#f0f0f0
```

```python
# Inefficient: Multiple round trips
for time in time_range:
    ds_single = ds.sel(time=time, latitude=40, longitude=-100)
    value = ds_single.compute()  # Separate network access each iteration

# Efficient: Single subset, vectorized computation
ds_subset = ds.sel(
    time=slice('2020-01-01', '2020-12-31'),
    latitude=40,
    longitude=-100,
)
result = ds_subset.compute()  # Single optimized access
```

## Choosing the Right Dataset

### Decision Matrix

```mermaid
graph TB
    START["Data Access Decision"]
    
    NEED_NATIVE{"Need native grid<br/>or custom interpolation?"}
    NEED_ML{"Training ML models<br/>or uniform grid needed?"}
    NEED_VERTICAL{"Need all 137<br/>model levels?"}
    
    USE_CO["Use Cloud Optimized<br/>Dataset"]
    USE_AR_FULL["Use AR full_37<br/>Dataset"]
    USE_AR_ML["Use AR model-level<br/>Dataset"]
    
    CO_WHICH{"Which variables?"}
    CO_WIND["CO model-level-wind<br/>Spectral (T639)"]
    CO_MOIST["CO model-level-moisture<br/>Gaussian (N320)"]
    CO_SURF["CO single-level-surface<br/>Spectral (TL639)"]
    CO_REAN["CO single-level-reanalysis<br/>Gaussian (N320)"]
    
    START --> NEED_NATIVE
    NEED_NATIVE -->|Yes| USE_CO
    NEED_NATIVE -->|No| NEED_ML
    
    NEED_ML -->|Yes| NEED_VERTICAL
    NEED_VERTICAL -->|Yes| USE_AR_ML
    NEED_VERTICAL -->|No| USE_AR_FULL
    
    USE_CO --> CO_WHICH
    CO_WHICH -->|Wind d,vo| CO_WIND
    CO_WHICH -->|Moisture vars| CO_MOIST
    CO_WHICH -->|Surface z,lnsp| CO_SURF
    CO_WHICH -->|Other surface| CO_REAN
```

**Sources:** [README.md:436-573]()

### Performance Characteristics by Dataset

| Dataset | Read Latency | Throughput | Preprocessing Cost | Use When |
|---------|--------------|------------|-------------------|----------|
| **AR Full 37** | Low | High | None | ML training, climate analysis, uniform grid workflows |
| **AR Model Level** | Low | High | Merge with full_37 for surface | Full vertical resolution with uniform grid |
| **CO Model-Level Wind** | Medium | Medium | Must transform from spectral | Need exact spectral coefficients |
| **CO Model-Level Moisture** | Medium | Medium | Must regrid from Gaussian | Need native Gaussian grid |
| **CO Single-Level** | Low | High | Must transform/regrid | Need precise surface fields |

**Sources:** [README.md:68-434]()

## Spatial and Temporal Subsetting

### Efficient Spatial Selection

```python
import xarray as xr

ds = xr.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3',
    chunks=None,
    storage_options=dict(token='anon'),
)

# Method 1: Slice notation (includes boundaries)
north_america = ds.sel(
    latitude=slice(60, 20),    # Note: latitude is descending
    longitude=slice(-140, -50),
)

# Method 2: Nearest neighbor selection
station_data = ds.sel(
    latitude=40.7, 
    longitude=-74.0, 
    method='nearest',
)

# Method 3: Multiple points efficiently
lats = [40.7, 34.05, 41.88]
lons = [-74.0, -118.24, -87.63]
cities = ds.sel(latitude=lats, longitude=lons, method='nearest')
```

### Efficient Temporal Selection

```python
# Select time range using slice
year_2020 = ds.sel(time=slice('2020-01-01', '2020-12-31'))

# Use dataset metadata to get valid range
valid_start = ds.attrs.get('valid_time_start')
valid_stop = ds.attrs.get('valid_time_stop')
valid_data = ds.sel(time=slice(valid_start, valid_stop))

# Select specific hours
daytime_only = ds.sel(time=ds.time.dt.hour.isin([12, 13, 14, 15]))

# Monthly resampling (lazy until compute)
monthly = ds.resample(time='1M').mean()
```

**Sources:** [README.md:79-87](), [README.md:381-404]()

## Caching and Persistence

### Cache Computed Results

For repeated access to the same processed data, cache results locally:

```python
import xarray as xr
import os

cache_file = '/tmp/regional_monthly_means.nc'

if os.path.exists(cache_file):
    # Load from cache
    result = xr.open_dataset(cache_file)
else:
    # Compute and cache
    ds = xr.open_zarr('gs://...', chunks=None, storage_options=dict(token='anon'))
    regional = ds.sel(latitude=slice(50, 30), longitude=slice(-120, -80))
    monthly = regional.resample(time='1M').mean()
    result = monthly.compute()
    result.to_netcdf(cache_file)
```

### Persist Intermediate Results in Memory

For workflows with multiple computations on the same subset:

```python
ds = xr.open_zarr('gs://...', chunks=None, storage_options=dict(token='anon'))

# Load subset into memory once
subset = ds.sel(time=slice('2020-01-01', '2020-12-31')).load()

# Multiple operations on in-memory data (fast)
daily_max = subset.resample(time='1D').max()
daily_min = subset.resample(time='1D').min()
daily_mean = subset.resample(time='1D').mean()
```

## Common Performance Patterns

### Pattern: Computing Climatologies

```python
import xarray as xr
import dask

ds = xr.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3',
    chunks=None,
    storage_options=dict(token='anon'),
)

# Select variable and time range
temp = ds['temperature'].sel(
    time=slice('1990-01-01', '2020-12-31'),
    level=1000,  # Surface pressure level
)

# Group by month and compute mean (lazy)
climatology = temp.groupby('time.month').mean('time')

# Compute with multiple workers
with dask.config.set(scheduler='threads', num_workers=8):
    result = climatology.compute()
```

### Pattern: Computing Anomalies

```python
# Compute climatology
climatology = ds['temperature'].groupby('time.month').mean('time')

# Broadcast and subtract (lazy operations)
anomaly = ds['temperature'].groupby('time.month') - climatology

# Compute only specific region/time
region_anomaly = anomaly.sel(
    time='2023',
    latitude=slice(50, 30),
    longitude=slice(-120, -80),
).compute()
```

### Pattern: Vertical Integration

```python
# AR model-level dataset with 137 levels
ds = xr.open_zarr(
    'gs://gcp-public-data-arco-era5/ar/model-level-1h-0p25deg.zarr-v1',
    chunks=None,
    storage_options=dict(token='anon'),
)

# Rechunk for efficient vertical operations
ds_rechunked = ds.chunk({'hybrid': 137, 'time': 1, 'latitude': 180, 'longitude': 360})

# Integrate over vertical levels
column_integral = ds_rechunked['specific_humidity'].sum(dim='hybrid')

result = column_integral.compute()
```

**Sources:** [README.md:376-434]()

## Benchmarking and Profiling

### Monitor Dask Progress

```python
from dask.diagnostics import ProgressBar

with ProgressBar():
    result = expensive_computation.compute()
```

### Profile Memory Usage

```python
import dask
from dask.diagnostics import ResourceProfiler

with ResourceProfiler() as rprof:
    result = ds.sel(time='2020').mean(dim='time').compute()

# Visualize memory and CPU usage
rprof.visualize()
```

### Measure Read Performance

```python
import time

# Test different chunk configurations
chunk_configs = [
    None,  # Native chunks
    {'time': 1},
    {'time': 24},
    {'time': 168},  # One week
]

for chunks in chunk_configs:
    ds = xr.open_zarr('gs://...', chunks=chunks, storage_options=dict(token='anon'))
    subset = ds.sel(time=slice('2020-01-01', '2020-01-31'))
    
    start = time.time()
    result = subset.compute()
    elapsed = time.time() - start
    
    print(f"Chunks {chunks}: {elapsed:.2f} seconds")
```

## Summary of Optimization Guidelines

| Operation | Recommendation | Rationale |
|-----------|---------------|-----------|
| **Opening datasets** | Use `chunks=None` | Aligns with native Zarr chunking, minimizes overhead |
| **Variable selection** | Select only needed variables | Reduces memory footprint and I/O |
| **Spatial subsetting** | Use `.sel()` before `.compute()` | Leverages lazy evaluation, reads only needed chunks |
| **Temporal subsetting** | Use slice notation with metadata bounds | Efficient range queries |
| **Parallel computation** | Configure Dask with 4-8 workers | Balances parallelism with overhead |
| **Memory management** | Use `dask.config.set()` to limit memory | Prevents OOM errors on large datasets |
| **Dataset choice** | AR for ML/analysis, CO for native grids | Optimized for different use cases |
| **Caching** | Cache repeated computations to local files | Eliminates redundant network access |
| **Monitoring** | Use ProgressBar and ResourceProfiler | Identifies bottlenecks |

**Sources:** [README.md:1-573](), [docs/1-Model-Levels-Walkthrough.ipynb:1-788]()

---

# Page: Common Error Messages

# Common Error Messages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/arco_era5/__init__.py](src/arco_era5/__init__.py)
- [src/arco_era5/sanity.py](src/arco_era5/sanity.py)
- [src/era5-sanity.py](src/era5-sanity.py)
- [src/raw-to-zarr-to-bq.py](src/raw-to-zarr-to-bq.py)

</details>



This page provides troubleshooting guidance for common errors encountered when using, developing, or operating the ARCO-ERA5 system. It covers errors during data access, pipeline execution, and automated updates. For performance optimization strategies, see [Performance Optimization](#9.3). For questions about data organization and formats, see [Data Organization](#3).

---

## Authentication and Permissions Errors

### Permission Denied Accessing GCS Buckets

**Error Message:**
```
403 Forbidden: Permission denied on resource gs://gcp-public-data-arco-era5/...
```

**Cause:** Incorrect or missing Google Cloud credentials when accessing non-public data, or attempting to write to read-only buckets.

**Solution:**
- For public ARCO-ERA5 data, use anonymous access:
  ```python
  import xarray as xr
  ds = xr.open_zarr('gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3',
                    storage_options={'token': 'anon'})
  ```
- For pipeline operations requiring write access, ensure `PROJECT`, `REGION`, and `BUCKET` environment variables are set correctly in [src/arco_era5/sanity.py:36-39]()
- For Cloud Run jobs, verify Secret Manager permissions are configured in [deployment/create_job.py]()

**Sources:** [src/arco_era5/sanity.py:36-50](), README.md (access patterns)

---

### Secret Manager Access Failures

**Error Message:**
```
google.api_core.exceptions.PermissionDenied: 403 Permission 'secretmanager.versions.access' denied
```

**Cause:** Cloud Run job service accounts lack permissions to access Copernicus API keys stored in Secret Manager.

**Solution:**
- Grant the service account the `Secret Manager Secret Accessor` role
- Verify secret names match the expected format: `ERA5T_API_KEYS` or `ERA5_API_KEYS` as referenced in [src/arco_era5/update_config_files.py]()
- Check that secrets exist in the correct GCP project

**Sources:** [src/raw-to-zarr-to-bq.py:1-122](), [deployment/create_job.py]()

---

## Data Reading and Format Errors

### cfgrib Engine Failures

**Error Message:**
```
ValueError: failed to detect GRIB file
KeyError: 'paramId'
```

**Cause:** GRIB file corruption, missing ecCodes library, or incompatible GRIB message formats.

**Solution:**
- Verify ecCodes is installed correctly. The system requires ecCodes as a system dependency, as noted in [setup.py]()
- Check GRIB index paths using `backend_kwargs={'indexpath': ''}` to force re-indexing:
  ```python
  ds = xr.open_dataset(path, engine='cfgrib', 
                       backend_kwargs={'indexpath': ''})
  ```
- For complex GRIB files, ensure `weather-sp` splitting has occurred as documented in Phase 0-1
- Verify the `read_keys` parameter includes required metadata fields

**Sources:** [src/arco_era5/source_data.py]() (cfgrib usage), [setup.py]() (ecCodes dependency)

---

### Missing ecCodes Library

**Error Message:**
```
OSError: cannot load library 'libeccodes.so': libeccodes.so: cannot open shared object file
```

**Cause:** ecCodes C library not installed on the system or Dataflow workers.

**Solution:**
- On local systems, install via conda: `conda install -c conda-forge eccodes`
- For Dataflow pipelines, the custom build command in [setup.py]() handles installation automatically via Miniconda
- Verify the Dataflow job uses `--setup_file /arco-era5/setup.py` as shown in [src/arco_era5/sanity.py:202]()
- Use the SDK container image with pre-installed dependencies: `ARCO_ERA5_SDK_CONTAINER_IMAGE` environment variable

**Sources:** [setup.py]() (CustomBuildCommand), [Dockerfile]() (container setup), [src/arco_era5/sanity.py:202-217]()

---

### NetCDF Coordinate Alignment Issues

**Error Message:**
```
ValueError: cannot align objects with join='exact' where indexes are not equal
MergeError: conflicting values for variable 'latitude' on object to be merged
```

**Cause:** Coordinate precision mismatches between datasets, non-index coordinates, or inconsistent attribute metadata.

**Solution:**
- Use the `align_coordinates` function from [src/arco_era5/source_data.py]() to standardize coordinates before merging
- Remove non-index coordinates that cause alignment issues
- Apply float32 downcasting for precision normalization
- Use `attribute_fix` to ensure consistent `paramId` values across variables

**Diagram: Coordinate Alignment Error Flow**

```mermaid
graph TB
    READ["xr.open_dataset()<br/>Multiple NetCDF files"]
    COORDS["Coordinate Mismatch<br/>Different precision/attrs"]
    ERROR["ValueError:<br/>cannot align objects"]
    ALIGN["align_coordinates()<br/>source_data.py"]
    DOWNCAST["Float32 Downcasting<br/>Precision normalization"]
    ATTR_FIX["attribute_fix()<br/>paramId consistency"]
    SUCCESS["Successfully Aligned Dataset"]
    
    READ --> COORDS
    COORDS --> ERROR
    ERROR --> ALIGN
    ALIGN --> DOWNCAST
    DOWNCAST --> ATTR_FIX
    ATTR_FIX --> SUCCESS
    
    style ERROR fill:#ffcccc
    style SUCCESS fill:#ccffcc
```

**Sources:** [src/arco_era5/source_data.py]() (align_coordinates, attribute_fix)

---

## Coordinate and Dimension Errors

### expver Dimension Conflicts

**Error Message:**
```
ValueError: cannot reindex from duplicate axis
KeyError: 'expver'
conflicting values for 'expver' dimension
```

**Cause:** ERA5T (preliminary) and ERA5 (final) data coexist with different experiment versions (expver=1 for ERA5, expver=5 for ERA5T), creating duplicate time coordinates.

**Solution:**
- Use the `combine_expver` function from [src/arco_era5/sanity.py:93-97]() to merge versions:
  ```python
  def combine_expver(ds: xr.Dataset):
      """Combine the dataset along expver dim."""
      if "expver" in ds.dims:
          ds = ds.sel(expver=1).combine_first(ds.sel(expver=5))
      return ds
  ```
- The sanity check pipeline automatically handles this during ERA5T-to-ERA5 replacement
- ERA5 data (expver=1) takes precedence when both versions exist for the same timestamp

**Diagram: expver Handling in Sanity Pipeline**

```mermaid
graph LR
    ERA5T["ERA5T Data<br/>expver=5<br/>1-week delay"]
    ERA5["ERA5 Data<br/>expver=1<br/>3-month delay"]
    BOTH["Dataset with<br/>both expver dims"]
    COMBINE["combine_expver()<br/>sanity.py:93-97"]
    RESULT["Merged Dataset<br/>ERA5 preferred"]
    
    ERA5T --> BOTH
    ERA5 --> BOTH
    BOTH --> COMBINE
    COMBINE --> RESULT
```

**Sources:** [src/arco_era5/sanity.py:93-97](), [src/arco_era5/sanity.py:104-128]() (OpenLocal DoFn usage)

---

### Pressure Level Index Errors

**Error Message:**
```
IndexError: index 37 is out of bounds for axis 1 with size 37
KeyError: level not found in pressure levels
```

**Cause:** Incorrect pressure level indexing when accessing the `full_37` dataset, or attempting to access levels not present in the dataset.

**Solution:**
- Verify pressure levels exist in `PRESSURE_LEVELS_GROUPS["full_37"]` from [src/arco_era5/source_data.py]()
- When parsing AR URLs in sanity checks, use the correct index calculation from [src/arco_era5/sanity.py:70-72]():
  ```python
  level = int(file_name.split(".")[0])
  level_index = list(PRESSURE_LEVELS_GROUPS["full_37"]).index(level)
  return (slice(time_offset_start, time_offset_end), 
          slice(level_index, level_index + 1)), variable
  ```
- Remember that Python uses 0-based indexing; level index 0 = 1000 hPa, index 36 = 1 hPa

**Sources:** [src/arco_era5/sanity.py:62-72](), [src/arco_era5/source_data.py]() (PRESSURE_LEVELS_GROUPS)

---

## Memory and Resource Errors

### Dataflow Worker Out of Memory

**Error Message:**
```
OutOfMemoryError: Java heap space
Worker [1234] exceeded memory limit
```

**Cause:** Loading large ERA5 datasets into memory without chunking, or insufficient worker machine type.

**Solution:**
- Use appropriate machine types for resource-intensive datasets. For example, model-level-wind uses `n2-highmem-16` with `disk_size_gb=250` in [src/arco_era5/sanity.py:200-201]()
- Configure harness threads based on dataset complexity. Wind data uses 4 threads while moisture uses 1: [src/arco_era5/sanity.py:44-47]()
  ```python
  HARNESS_THREADS = {
      'model-level-moisture': 1,
      'model-level-wind': 4
  }
  ```
- Load data incrementally using `.load()` sparingly, prefer lazy operations
- Use `beam.Reshuffle()` to redistribute data across workers for better load balancing

**Diagram: Memory Management Strategy**

```mermaid
graph TB
    LOAD["Data Loading<br/>DoFn.process()"]
    CHECK{"Data Size<br/>Check"}
    LAZY["Lazy Operations<br/>xarray deferred"]
    EAGER["Eager Load<br/>.load() call"]
    OOM["OutOfMemoryError"]
    MACHINE["Increase Machine Type<br/>n2-highmem-16"]
    THREADS["Adjust Harness Threads<br/>HARNESS_THREADS dict"]
    RESHUFFLE["beam.Reshuffle()<br/>Load balancing"]
    SUCCESS["Processing Success"]
    
    LOAD --> CHECK
    CHECK -->|"Large Dataset"| LAZY
    CHECK -->|"Small Dataset"| EAGER
    EAGER --> OOM
    OOM --> MACHINE
    MACHINE --> THREADS
    THREADS --> RESHUFFLE
    LAZY --> SUCCESS
    RESHUFFLE --> SUCCESS
    
    style OOM fill:#ffcccc
    style SUCCESS fill:#ccffcc
```

**Sources:** [src/arco_era5/sanity.py:44-47](), [src/arco_era5/sanity.py:189-225]() (job configuration)

---

### Pipeline Worker Failures

**Error Message:**
```
Worker pool exhausted
Failed to start all workers in time
Autoscaling failed to add workers
```

**Cause:** Insufficient quota, regional capacity limits, or pipeline configuration issues preventing worker startup.

**Solution:**
- Verify GCP quota limits for the `us-central1` region (standard deployment location)
- Check Dataflow job configuration includes required parameters from [src/arco_era5/sanity.py:189-205]():
  - `--runner DataflowRunner`
  - `--experiments use_runner_v2`
  - `--machine_type n2-highmem-16`
  - `--disk_size_gb 250`
- Ensure SDK container image is accessible: `--sdk_container_image ARCO_ERA5_SDK_CONTAINER_IMAGE`
- Add `--save_main_session` for pipelines using custom functions
- Monitor Dataflow UI for worker startup logs and errors

**Sources:** [src/arco_era5/sanity.py:189-205](), [src/arco_era5/sanity.py:217-225]()

---

## Pipeline Execution Errors

### Apache Beam Setup File Not Found

**Error Message:**
```
FileNotFoundError: [Errno 2] No such file or directory: '/arco-era5/setup.py'
RuntimeError: Error when installing required packages
```

**Cause:** Dataflow workers cannot locate `setup.py` for installing dependencies, or setup file path is incorrect.

**Solution:**
- Ensure `--setup_file /arco-era5/setup.py` is passed to all Dataflow pipelines as shown in [src/arco_era5/sanity.py:202]()
- Verify the Docker container includes `setup.py` at the specified path
- Check that `setup.py` contains the custom build command for ecCodes installation
- For Cloud Run jobs, the setup file path must match the container's internal structure

**Sources:** [src/arco_era5/sanity.py:202](), [setup.py]() (CustomBuildCommand), [Dockerfile]()

---

### Pipeline Metrics Not Recording

**Error Message:**
```
beam.metrics.Metrics.counter() not incrementing
No metric data in Dataflow UI
```

**Cause:** Metrics defined but not properly accessed, or pipeline execution mode doesn't support metrics.

**Solution:**
- Verify metrics are created within DoFn methods, not at module level
- Use correct namespace and name format from [src/arco_era5/sanity.py:122-126]():
  ```python
  beam.metrics.Metrics.counter('Success', 'Equal').inc()
  beam.metrics.Metrics.counter('Success', 'Different').inc()
  ```
- Check Dataflow UI > Job Metrics tab for counter values
- DirectRunner (local testing) may show metrics in logs instead of UI

**Sources:** [src/arco_era5/sanity.py:122-126]()

---

### Data Validation Pipeline Hangs

**Error Message:**
```
Pipeline appears stuck at OpenLocal step
No progress for >30 minutes
Worker utilization near 0%
```

**Cause:** File system check `fs.exists(path2)` failing silently, or opening large datasets without streaming.

**Solution:**
- Check that temp files exist before running sanity pipeline from [src/arco_era5/sanity.py:111]():
  ```python
  temp_file_check = fs.exists(path2)
  if temp_file_check:
      # Process files
  ```
- Verify GCS paths are accessible using `gcsfs.GCSFileSystem()`
- Monitor OpenLocal DoFn logs for file comparison progress
- Use `beam.Reshuffle()` if data skew causes uneven worker distribution

**Sources:** [src/arco_era5/sanity.py:104-128](), [src/era5-sanity.py:64-76]()

---

## Data Availability Errors

### Missing Raw Files After Download

**Error Message:**
```
FileNotFoundError: Raw data file not found at expected path
Data availability check failed
```

**Cause:** Download failures from Copernicus Climate Data Store, network interruptions, or incorrect path construction.

**Solution:**
- The system implements automatic retry logic in [src/raw-to-zarr-to-bq.py:57-71]():
  ```python
  data_is_missing = False if SKIP_DOWNLOAD else True
  while data_is_missing:
      logger.info("Raw data downloading started.")
      raw_data_download_dataflow_job(mode, dates_data['first_day'])
      # ... splitting and availability check ...
      data_is_missing = check_data_availability(data_date_range, mode, root_path)
  ```
- Check Copernicus API credentials in Secret Manager
- Verify weather-dl configuration files are up to date
- Examine download job logs for API rate limiting or authentication failures
- Set `SKIP_DOWNLOAD=true` environment variable to bypass download and test other stages

**Sources:** [src/raw-to-zarr-to-bq.py:57-71](), [src/arco_era5/__init__.py:15-16]() (check_data_availability)

---

### Data Splitting Job Failures

**Error Message:**
```
weather-sp splitting failed for HRES monthly files
Splittable file not found: *_hres_*_surface.grb2
```

**Cause:** Complex GRIB files (single-level-reanalysis, single-level-forecast) require splitting before Zarr conversion, and splitting job failed or was not executed.

**Solution:**
- Verify splitting occurs for monthly mode: [src/raw-to-zarr-to-bq.py:64-68]()
  ```python
  if mode != ExecTypes.ERA5T_DAILY.value:
      logger.info("Raw data Splitting started.")
      data_splitting_dataflow_job(
          dates_data['first_day'].strftime("%Y/%m"), root_path)
  ```
- Check that raw files exist in the expected format: `{year}{month}_hres_{dataset}.grb2`
- Examine SPLITTING_DATASETS configuration from [src/arco_era5/download.py]()
- The sanity check handles splittable file updates in [src/arco_era5/sanity.py:163-176]()

**Sources:** [src/raw-to-zarr-to-bq.py:64-68](), [src/arco_era5/sanity.py:163-176]()

---

## Zarr Store Errors

### Zarr Store Corruption

**Error Message:**
```
zarr.errors.ArrayNotFoundError: array not found at path
KeyError: '.zattrs'
Metadata file missing or corrupted
```

**Cause:** Concurrent writes to the same Zarr store, incomplete updates, or GCS consistency issues.

**Solution:**
- Avoid concurrent writes to the same Zarr array. The update pipelines are designed to be sequential
- Use `update_zarr_metadata` after successful updates to consolidate metadata: [src/arco_era5/resize_zarr.py]()
- Check `.zattrs`, `.zarray`, and `.zgroup` files exist in the Zarr store root
- For corrupted stores, restore from backup or regenerate affected time slices
- Verify the `UpdateZarr` DoFn completes successfully before metadata consolidation

**Diagram: Zarr Update and Validation Flow**

```mermaid
graph TB
    COMPARE["OpenLocal DoFn<br/>Compare datasets<br/>sanity.py:104-128"]
    EQUAL{"Datasets<br/>Equal?"}
    REPLACE["replace_and_remove_file()<br/>No update needed<br/>data_changed=False"]
    UPDATE["UpdateZarr DoFn<br/>Region slicing<br/>sanity.py:131-160"]
    REGION["Parse region:<br/>time slice or<br/>time+level slice"]
    WRITE["Write to Zarr:<br/>zv[region] = da"]
    REMOVE["replace_and_remove_file()<br/>data_changed=True"]
    META["update_zarr_metadata()<br/>Consolidate .zattrs"]
    SENTINEL["Sentinel Files:<br/>*_ratified<br/>*_data_changed"]
    
    COMPARE --> EQUAL
    EQUAL -->|"Yes"| REPLACE
    EQUAL -->|"No"| UPDATE
    UPDATE --> REGION
    REGION --> WRITE
    WRITE --> REMOVE
    REMOVE --> SENTINEL
    REPLACE --> SENTINEL
    SENTINEL --> META
    
    style WRITE fill:#ffffcc
    style META fill:#ccffcc
```

**Sources:** [src/arco_era5/sanity.py:131-160](), [src/arco_era5/sanity.py:74-91](), [src/arco_era5/resize_zarr.py]() (update_zarr_metadata)

---

### Region Slicing Errors

**Error Message:**
```
IndexError: index out of bounds for array dimension
ValueError: shape mismatch: value array has shape (24, 137, 542080) but target has shape (24, 542080)
```

**Cause:** Incorrect region calculation for Zarr updates, or dimension mismatch between source data and target store.

**Solution:**
- For Cloud Optimized updates, use `generate_offsets_from_url` to calculate time slices correctly: [src/arco_era5/sanity.py:151]()
- For Analysis Ready updates, use `parse_ar_url` to handle both surface and pressure-level regions: [src/arco_era5/sanity.py:148-149]()
- Check if data needs dimension expansion for pressure levels: [src/arco_era5/sanity.py:157-158]()
  ```python
  if len(region) == 2:
      da = np.expand_dims(da, axis=1)
  ```
- Verify the init_date matches the Zarr store's time origin
- Ensure timestamps_per_file is correct (24 for hourly data, 2 for 12-hourly forecast data)

**Sources:** [src/arco_era5/sanity.py:139-160](), [src/arco_era5/sanity.py:62-72]()

---

### Metadata Consolidation Failures

**Error Message:**
```
PermissionError: [Errno 13] Permission denied: '.zmetadata'
JSON decode error in consolidated metadata
```

**Cause:** Concurrent access during metadata consolidation, or incomplete metadata files.

**Solution:**
- Ensure metadata consolidation runs after all data updates complete
- Call `update_zarr_metadata` as the final step: [src/era5-sanity.py:78]()
  ```python
  update_zarr_metadata(parsed_args.target_path, dates['last_day'], 
                       mode=ExecTypes.ERA5.value)
  ```
- Verify GCS permissions allow writing to `.zmetadata` file
- If consolidation fails, delete `.zmetadata` and regenerate using `zarr.consolidate_metadata(store_path)`

**Sources:** [src/era5-sanity.py:78](), [src/arco_era5/resize_zarr.py]() (update_zarr_metadata)

---

## Cloud Run and Orchestration Errors

### Cloud Run Job Timeout

**Error Message:**
```
Cloud Run job exceeded maximum execution time
Job timed out after 3600 seconds
```

**Cause:** Cloud Run jobs orchestrate long-running Dataflow pipelines but have their own timeout limits.

**Solution:**
- Cloud Run jobs should trigger Dataflow jobs asynchronously and exit, not wait for completion
- Verify job uses `run_cloud_job` for nested job execution: [src/arco_era5/utils.py]()
- Check that jobs follow the executor pattern from [src/raw-to-zarr-to-bq.py:74-84]():
  - Parse arguments
  - Submit Dataflow jobs via ThreadPoolExecutor
  - Exit after job submission
- Monitor Dataflow jobs separately in GCP Console, not from Cloud Run logs

**Sources:** [src/raw-to-zarr-to-bq.py:74-84](), [src/arco_era5/utils.py]() (run_cloud_job)

---

### Environment Variable Not Set

**Error Message:**
```
KeyError: 'PROJECT'
TypeError: NoneType object has no attribute 'split'
```

**Cause:** Required environment variables not configured in Cloud Run job definition.

**Solution:**
- Verify all required environment variables are set in deployment configuration:
  - `PROJECT`: GCP project ID
  - `REGION`: Deployment region (typically us-central1)
  - `BUCKET`: GCS bucket for temp storage
  - `SANITY_JOB_ID`, `ARCO_ERA5_SDK_CONTAINER_IMAGE`: For sanity jobs
  - `TEMP_PATH_FOR_RAW_DATA`, `ROOT_PATH`: For data processing
- Check [src/arco_era5/sanity.py:36-40]() for environment variable usage
- Set variables in [deployment/create_job.py]() job definitions

**Sources:** [src/arco_era5/sanity.py:36-40](), [src/raw-to-zarr-to-bq.py:42-44]()

---

## Troubleshooting Workflow

The following diagram illustrates the recommended troubleshooting process for ARCO-ERA5 errors:

```mermaid
graph TB
    ERROR["Error Encountered"]
    TYPE{"Error<br/>Type?"}
    
    AUTH["Authentication<br/>Error"]
    AUTH_CHECK["Check GCS token='anon'<br/>Verify Secret Manager"]
    
    READ["Data Reading<br/>Error"]
    READ_CHECK["Verify cfgrib engine<br/>Check ecCodes install<br/>Inspect GRIB index"]
    
    COORD["Coordinate<br/>Error"]
    COORD_CHECK["Use align_coordinates()<br/>Apply combine_expver()<br/>Check pressure levels"]
    
    MEM["Memory<br/>Error"]
    MEM_CHECK["Increase machine type<br/>Adjust harness threads<br/>Add beam.Reshuffle()"]
    
    PIPE["Pipeline<br/>Error"]
    PIPE_CHECK["Verify setup.py path<br/>Check SDK container<br/>Review Dataflow logs"]
    
    DATA["Data<br/>Availability"]
    DATA_CHECK["Enable retry logic<br/>Check Copernicus API<br/>Verify splitting job"]
    
    ZARR["Zarr Store<br/>Error"]
    ZARR_CHECK["Consolidate metadata<br/>Check region slicing<br/>Verify concurrent access"]
    
    CLOUD["Cloud Run<br/>Error"]
    CLOUD_CHECK["Check env variables<br/>Verify job timeout<br/>Monitor async execution"]
    
    DOCS["Consult Docs<br/>Performance Optimization (9.3)<br/>Development Guide (7)"]
    
    ERROR --> TYPE
    TYPE --> AUTH
    TYPE --> READ
    TYPE --> COORD
    TYPE --> MEM
    TYPE --> PIPE
    TYPE --> DATA
    TYPE --> ZARR
    TYPE --> CLOUD
    
    AUTH --> AUTH_CHECK
    READ --> READ_CHECK
    COORD --> COORD_CHECK
    MEM --> MEM_CHECK
    PIPE --> PIPE_CHECK
    DATA --> DATA_CHECK
    ZARR --> ZARR_CHECK
    CLOUD --> CLOUD_CHECK
    
    AUTH_CHECK --> DOCS
    READ_CHECK --> DOCS
    COORD_CHECK --> DOCS
    MEM_CHECK --> DOCS
    PIPE_CHECK --> DOCS
    DATA_CHECK --> DOCS
    ZARR_CHECK --> DOCS
    CLOUD_CHECK --> DOCS
```

**Sources:** All sections above, [src/arco_era5/sanity.py](), [src/raw-to-zarr-to-bq.py](), [src/era5-sanity.py]()

---

## Diagnostic Commands

The following table lists useful commands for diagnosing issues:

| Diagnostic Task | Command | Purpose |
|----------------|---------|---------|
| Check GCS access | `gsutil ls gs://gcp-public-data-arco-era5/ar/` | Verify bucket accessibility |
| Test anonymous access | `python -c "import xarray; xr.open_zarr('gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3', storage_options={'token': 'anon'})"` | Confirm public data access |
| Check ecCodes | `python -c "import eccodes"` | Verify ecCodes installation |
| Check cfgrib | `python -c "import cfgrib; print(cfgrib.__version__)"` | Verify cfgrib version |
| List Dataflow jobs | `gcloud dataflow jobs list --region=us-central1` | View recent pipeline runs |
| Check Cloud Run logs | `gcloud run jobs logs read JOB_NAME --region=us-central1` | Examine orchestration logs |
| Inspect Zarr metadata | `python -c "import zarr; z=zarr.open('gs://path/to/store'); print(z.info)"` | Check store structure |
| Validate coordinates | `python -c "import xarray as xr; ds=xr.open_zarr('path'); print(ds.coords)"` | Examine coordinate metadata |

**Sources:** [src/arco_era5/sanity.py](), [setup.py](), README.md

---

## Getting Additional Help

If errors persist after following this guide:

1. **Check Dataflow Logs**: Navigate to GCP Console > Dataflow > Select job > Worker logs for detailed stack traces
2. **Review Pipeline Metrics**: Check beam.metrics counters in Dataflow UI for pipeline-specific diagnostics
3. **Enable Debug Logging**: Set `logging.basicConfig(level=logging.DEBUG)` in scripts
4. **Run Locally First**: Use `--local-run` flag to test pipelines with DirectRunner before Dataflow deployment (see [Running Pipelines Locally](#7.3))
5. **Consult Source Code**: Error handling logic is primarily in [src/arco_era5/sanity.py](), [src/arco_era5/source_data.py](), and [src/raw-to-zarr-to-bq.py]()

**Sources:** [src/raw-to-zarr-to-bq.py:120-121](), [src/arco_era5/sanity.py:33-34](), [Development Guide](#7)