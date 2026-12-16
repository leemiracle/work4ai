<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/flood-forecasting · page 3 Data Pipeline · fetched 2026-11-24 -->

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [googlehydrology/datasetzoo/caravan.py](googlehydrology/datasetzoo/caravan.py)
- [googlehydrology/datasetzoo/mfdata_loader.py](googlehydrology/datasetzoo/mfdata_loader.py)
- [googlehydrology/datasetzoo/multimet.py](googlehydrology/datasetzoo/multimet.py)
- [googlehydrology/run.py](googlehydrology/run.py)
- [googlehydrology/utils/logging_utils.py](googlehydrology/utils/logging_utils.py)
- [googlehydrology/utils/tqdm.py](googlehydrology/utils/tqdm.py)

</details>



The data pipeline in `googlehydrology` is designed to ingest large-scale hydrological datasets, such as **Caravan** (NetCDF/CSV) and **MultiMet** (Zarr/GCS), and transform them into normalized PyTorch tensors suitable for training and inference. The pipeline emphasizes lazy loading via `dask` and `xarray` to manage memory when handling thousands of basins simultaneously [googlehydrology/run.py:95-104]().

### Data Flow Overview

The following diagram illustrates the lifecycle of data as it moves from raw storage into the model.

**Data Ingestion and Transformation Flow**
```mermaid
graph TD
    subgraph "Raw Storage"
        A1["Caravan NetCDF/CSV"]
        A2["MultiMet Zarr/GCS"]
    end

    subgraph "Dataset Loading (Code Space)"
        B1["caravan.py: load_caravan_timeseries_together"]
        B2["multimet.py: Multimet(Dataset)"]
        B3["mfdata_loader.py (Subprocess)"]
    end

    subgraph "Processing & Validation"
        C1["validate_samples.py"]
        C2["scaler.py: Scaler"]
        C3["union_features.py"]
    end

    subgraph "Batching"
        D1["multimet.py: MultimetDataLoader"]
        D2["collate_fn"]
    end

    A1 --> B1
    A1 --> B3
    B3 --> B1
    A2 --> B2
    B1 --> B2
    B2 --> C1
    B2 --> C2
    C1 --> D1
    C2 --> D1
    C3 -.-> B2
    D1 --> D2
    D2 --> E["PyTorch Tensors (x_s, x_d, y)"]
```
**Sources:** [googlehydrology/datasetzoo/multimet.py:63-119](), [googlehydrology/datasetzoo/caravan.py:153-160](), [googlehydrology/datasetzoo/mfdata_loader.py:39-47]()

---

### Caravan Dataset Loader
The Caravan loader handles the ingestion of static attributes and dynamic timeseries data. It supports loading from both CSV and NetCDF formats [googlehydrology/datasetzoo/caravan.py:153-176](). To optimize memory during the concatenation of thousands of basin files, it uses a batched loading strategy [googlehydrology/datasetzoo/caravan.py:177-180]().

Key functions include:
*   `load_caravan_attributes`: Loads basin-indexed static features [googlehydrology/datasetzoo/caravan.py:34-39]().
*   `load_caravan_timeseries_together`: Aggregates timeseries data across multiple basins into a single `xarray.Dataset` [googlehydrology/datasetzoo/caravan.py:153-160]().

For details, see [Caravan Dataset Loader](#3.1).

**Sources:** [googlehydrology/datasetzoo/caravan.py:34-129](), [googlehydrology/datasetzoo/caravan.py:153-210]()

---

### Multimet Dataset and DataLoader
The `Multimet` class is the primary `torch.utils.data.Dataset` implementation for forecast models [googlehydrology/datasetzoo/multimet.py:119-124](). It coordinates the loading of hindcast inputs, forecast inputs, and target variables. The `MultimetDataLoader` is a specialized wrapper that manages `dask` compute graphs to trigger data fetching only when a batch is requested, preventing memory overflow during large-scale training [googlehydrology/datasetzoo/multimet.py:63-86]().

**System Component Mapping**
```mermaid
graph LR
    subgraph "multimet.py Entities"
        M1["Multimet(Dataset)"]
        M2["MultimetDataLoader"]
        M3["SampleIndexer"]
    end

    subgraph "Data Structures"
        S1["x_s (Static)"]
        S2["x_d_hindcast"]
        S3["x_d_forecast"]
        S4["y (Target)"]
    end

    M1 -- "Provides" --> M3
    M2 -- "Triggers" --> M1
    M1 -- "Returns Dict of" --> S1
    M1 -- "Returns Dict of" --> S2
    M1 -- "Returns Dict of" --> S3
    M1 -- "Returns Dict of" --> S4
```
**Sources:** [googlehydrology/datasetzoo/multimet.py:51-60](), [googlehydrology/datasetzoo/multimet.py:119-150]()

For details, see [Multimet Dataset and DataLoader](#3.2).

---

### Sample Validation and Data Utilities
Before data enters the model, it undergoes rigorous validation. The `validate_samples.py` utility checks for:
*   **NaN Handling**: Strategies like `masked_mean` or `unioning` for missing data [googlehydrology/datasetzoo/multimet.py:176-188]().
*   **Lead-time Availability**: Ensuring forecast products cover the required `lead_time` [googlehydrology/datasetzoo/multimet.py:155]().
*   **All-zero Detection**: Optionally filtering out basins or time periods with invalid zero-values [googlehydrology/datasetzoo/multimet.py:159]().

For details, see [Sample Validation and Data Utilities](#3.3).

**Sources:** [googlehydrology/datasetzoo/multimet.py:41-41](), [googlehydrology/datasetzoo/multimet.py:176-192]()

---

### Feature Normalization (Scaler)
The `Scaler` class in `googlehydrology/datautils/scaler.py` manages the normalization lifecycle. It calculates means and standard deviations during the training phase and saves them to a `scaler.nc` NetCDF file in the run directory [googlehydrology/datasetzoo/multimet.py:130-132](). This ensures that validation and inference use the exact same transformation parameters as training.

Key features:
*   Supports `mean_std`, `minmax`, and `none` normalization types.
*   Dask-aware computation for large datasets.
*   Handles different feature groups (statics vs. dynamics) [googlehydrology/datasetzoo/multimet.py:177-180]().

For details, see [Feature Normalization (Scaler)](#3.4).

**Sources:** [googlehydrology/datasetzoo/multimet.py:38-38](), [googlehydrology/datasetzoo/multimet.py:143-150]()

---

