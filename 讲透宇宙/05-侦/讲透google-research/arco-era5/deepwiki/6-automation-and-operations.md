<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/arco-era5 · page 6 Automation and Operations · fetched 2026-11-24 -->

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

