<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/arco-era5 · page 7 Development Guide · fetched 2026-11-24 -->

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

