<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/arco-era5 · page 4 System Architecture · fetched 2026-11-24 -->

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

