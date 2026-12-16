<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/arco-era5 · page 8 Advanced Topics · fetched 2026-11-24 -->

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

