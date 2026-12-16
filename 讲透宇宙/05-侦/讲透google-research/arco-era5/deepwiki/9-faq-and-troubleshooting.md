<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/arco-era5 · page 9 FAQ and Troubleshooting · fetched 2026-11-24 -->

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

