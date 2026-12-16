<!-- source: DeepWiki mcp.deepwiki.com · repo sktime/sktime · page 6 Data Handling · fetched 2026-11-19 -->

# Data Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sktime/datatypes/__init__.py](sktime/datatypes/__init__.py)
- [sktime/datatypes/_check.py](sktime/datatypes/_check.py)
- [sktime/datatypes/_convert.py](sktime/datatypes/_convert.py)
- [sktime/datatypes/_examples.py](sktime/datatypes/_examples.py)
- [sktime/datatypes/_registry.py](sktime/datatypes/_registry.py)
- [sktime/datatypes/tests/test_check.py](sktime/datatypes/tests/test_check.py)
- [sktime/datatypes/tests/test_convert.py](sktime/datatypes/tests/test_convert.py)
- [sktime/datatypes/tests/test_lookup.py](sktime/datatypes/tests/test_lookup.py)
- [sktime/datatypes/tests/test_vectorize.py](sktime/datatypes/tests/test_vectorize.py)

</details>



Data handling in sktime provides a unified abstraction layer for working with different time series data formats and structures. This system enables sktime estimators to accept multiple input formats (pandas DataFrames, numpy arrays, dask, polars, etc.) while internally operating on consistent representations. The data handling system comprises type checking, validation, conversion, and vectorization utilities that allow seamless interoperability between different data representations and enable broadcasting Series-level operations to Panel and Hierarchical data structures.

For detailed information on type checking and conversion functions, see [Type Checking and Conversion](#6.1). For vectorization of operations over collections of time series, see [Vectorization](#6.2). For dataset loading utilities, see [Dataset Loading and I/O](#6.3).

## Core Concepts: Scitypes and Mtypes

sktime distinguishes between **scitypes** (scientific types) and **mtypes** (machine types). Scitypes represent abstract data structures (Series, Panel, Hierarchical, Table), while mtypes represent concrete in-memory formats (pd.DataFrame, numpy3D, pd-multiindex, etc.).

**Scitypes:**
- `Series`: A single univariate or multivariate time series [sktime/datatypes/_series/_check.py:57-81]()
- `Panel`: A collection of time series (all with the same variables) [sktime/datatypes/_panel/_check.py:84-117]()
- `Hierarchical`: A nested collection of time series with hierarchical structure.
- `Table`: Tabular data without time dimension [sktime/datatypes/_table/_check.py:47-75]()

**Example mtypes for Panel scitype:**
- `df-list`: List of pandas DataFrames [sktime/datatypes/_panel/_check.py:87-117]()
- `numpy3D`: 3D numpy array (instances × variables × timepoints) [sktime/datatypes/_panel/_examples.py:57-69]()
- `pd-multiindex`: pandas DataFrame with MultiIndex (instance, timepoint) [sktime/datatypes/_panel/_examples.py:100-117]()
- `nested_univ`: pandas DataFrame with Series in cells [sktime/datatypes/_panel/_examples.py:119-142]()

Sources: [sktime/datatypes/_registry.py:1-50](), [sktime/datatypes/_check.py:1-37](), [sktime/datatypes/_panel/_check.py:84-152]()

## Data Type System Architecture

```mermaid
graph TB
    subgraph "User Input"
        INPUT["Various Formats<br/>pd.DataFrame, numpy, dask, polars"]
    end
    
    subgraph "Type Inference Layer"
        MTYPE["mtype()<br/>Infer concrete type"]
        SCITYPE["scitype()<br/>Infer abstract type"]
        CHECK_MTYPE["check_is_mtype()<br/>Validate format"]
        CHECK_SCITYPE["check_is_scitype()<br/>Validate scitype"]
    end
    
    subgraph "Conversion Layer"
        CONVERT["convert()<br/>from_type → to_type"]
        CONVERT_TO["convert_to()<br/>Auto-infer from_type"]
        CONVERT_DICT["convert_dict registry<br/>Conversion functions"]
    end
    
    subgraph "Validation Layer"
        CHECK_DICT["check_dict registry<br/>Validation functions"]
        METADATA["Metadata extraction<br/>is_univariate, n_instances, etc."]
    end
    
    subgraph "Vectorization Layer"
        VECDF["VectorizedDF<br/>Iterate Panel/Hierarchical"]
        VECITER["__iter__()<br/>Yield Series/Panel"]
        VECRECON["reconstruct()<br/>Rebuild collection"]
    end
    
    subgraph "Estimator Usage"
        ESTIMATOR["BaseEstimator<br/>_check_X, _convert_X"]
        FIT["fit() / predict()"]
    end
    
    INPUT --> MTYPE
    INPUT --> CHECK_MTYPE
    MTYPE --> CONVERT
    CHECK_MTYPE --> METADATA
    SCITYPE --> CHECK_SCITYPE
    
    CONVERT --> CONVERT_DICT
    CONVERT_TO --> MTYPE
    CONVERT_TO --> CONVERT_DICT
    
    CHECK_MTYPE --> CHECK_DICT
    CHECK_DICT --> METADATA
    
    CONVERT --> VECDF
    VECDF --> VECITER
    VECITER --> FIT
    VECRECON --> ESTIMATOR
    
    ESTIMATOR --> MTYPE
    ESTIMATOR --> CONVERT_TO
    ESTIMATOR --> VECDF
```

Sources: [sktime/datatypes/_check.py:1-80](), [sktime/datatypes/_convert.py:1-90](), [sktime/datatypes/_vectorize.py:1-109]()

## Type Checking and Validation System

The type checking system validates data against mtype specifications and extracts metadata. The core functions are implemented in `sktime.datatypes._check`:

**Key Functions:**
- `check_is_mtype(obj, mtype, scitype)` - Validates object against mtype specification [sktime/datatypes/_check.py:122-130]()
- `mtype(obj, as_scitype)` - Infers the mtype of an object [sktime/datatypes/_check.py:14-16]()
- `check_raise(obj, mtype)` - Validates or raises TypeError with detailed message [sktime/datatypes/_check.py:10-12]()

**Metadata Returned:**
- `is_univariate` - Whether data has single variable [sktime/datatypes/_series/_check.py:30-31]()
- `is_equally_spaced` - Whether time index is equally spaced [sktime/datatypes/_series/_check.py:31-32]()
- `is_equal_length` - Whether all series have same length (Panel/Hierarchical) [sktime/datatypes/_panel/_check.py:32-33]()
- `n_instances` - Number of instances (Panel/Hierarchical/Table) [sktime/datatypes/_table/_check.py:32-33]()
- `n_features` - Number of variables [sktime/datatypes/_series/_check.py:34-35]()
- `has_nans` - Whether data contains missing values [sktime/datatypes/_series/_check.py:33-34]()

Sources: [sktime/datatypes/_check.py:122-300](), [sktime/datatypes/_panel/_check.py:1-39](), [sktime/datatypes/_series/_check.py:1-36]()

## Check Registry and Validation

```mermaid
graph LR
    subgraph "Registry Generation"
        CLASSES["Mtype Classes<br/>SeriesPdDataFrame<br/>PanelDfList<br/>TablePdDataFrame"]
        GENERATE["generate_check_dict()<br/>Build registry"]
        CHECK_DICT["check_dict<br/>{(mtype, scitype): checker}"]
    end
    
    subgraph "Check Execution"
        REQUEST["check_is_mtype(obj, 'pd-multiindex', 'Panel')"]
        LOOKUP["Lookup in check_dict"]
        CHECKER["PanelPdMultiIndex._check()"]
        VALIDATE["Validate structure<br/>MultiIndex levels<br/>Column uniqueness<br/>Index monotonicity"]
        METADATA_OUT["Return (valid, msg, metadata)"]
    end
    
    CLASSES --> GENERATE
    GENERATE --> CHECK_DICT
    REQUEST --> LOOKUP
    LOOKUP --> CHECK_DICT
    CHECK_DICT --> CHECKER
    CHECKER --> VALIDATE
    VALIDATE --> METADATA_OUT
```

Each mtype has a corresponding check class that implements the `_check()` method. These classes are registered in `check_dict` and looked up at runtime via `get_check_dict()`.

Sources: [sktime/datatypes/_check.py:39-78](), [sktime/datatypes/_panel/_check.py:84-192](), [sktime/datatypes/_series/_check.py:57-146](), [sktime/datatypes/_table/_check.py:47-136]()

## Data Conversion System

The conversion system transforms objects between different mtypes while preserving semantic content. Conversions may be lossy (e.g., losing column names) or lossless.

**Key Functions:**
- `convert(obj, from_type, to_type, as_scitype)` - Explicit conversion [sktime/datatypes/_convert.py:89-120]().
- `convert_to(obj, to_type, as_scitype)` - Automatic from_type inference [sktime/datatypes/_convert.py:30-43]().
- `convert_identity(obj)` - Identity conversion with dtype coercion [sktime/datatypes/_series/_convert.py:58-61]().

**Conversion Registry:**
The `convert_dict` maps `(from_mtype, to_mtype, scitype)` triples to conversion functions [sktime/datatypes/_convert.py:81-86]().

```python
# Example entries for Series
convert_dict[("pd.Series", "pd.DataFrame", "Series")] = convert_UvS_to_MvS_as_Series
convert_dict[("pd.DataFrame", "pd.Series", "Series")] = convert_MvS_to_UvS_as_Series
```

Sources: [sktime/datatypes/_series/_convert.py:55-116](), [sktime/datatypes/_panel/_convert.py:43-81](), [sktime/datatypes/_convert.py:81-86]()

## Vectorization with VectorizedDF

`VectorizedDF` enables iteration over instances in Panel or Hierarchical data, allowing Series-level operations to be broadcast across collections. It manages the iteration and subsequent reconstruction of the data structure.

**Key Features:**
- `__iter__()` - Iterate over instances as specified scitype.
- `reconstruct(df_list)` - Rebuild collection from transformed instances.
- `get_time_index(X)` - Helper to extract time index across different mtypes [sktime/datatypes/_utilities.py:20-65]().
- `get_cutoff(obj)` - Get the latest time point of a series or panel [sktime/datatypes/_utilities.py:172-203]().

Sources: [sktime/datatypes/_vectorize.py:21-110](), [sktime/datatypes/_utilities.py:20-203]()

## Dataset Loading and I/O

sktime provides a robust module for loading built-in datasets and reading standard time series formats.

**Built-in Loaders:**
- `load_airline()`: Univariate forecasting dataset [sktime/datasets/_single_problem_loaders.py:92]().
- `load_UCR_UEA_dataset(name)`: Load from the UCR/UEA archive [sktime/datasets/_single_problem_loaders.py:67-142]().
- `load_fpp3(name)`: Load datasets from the FPP3 collection [sktime/datasets/_fpp3_loaders.py:73]().

**Format Readers:**
- `load_from_tsfile()`: Read `.ts` files [sktime/datasets/_readers_writers/ts.py:81]().
- `load_tsf_to_dataframe()`: Read `.tsf` files [sktime/datasets/_readers_writers/tsf.py:87]().
- `load_from_arff_to_dataframe()`: Read `.arff` files [sktime/datasets/_readers_writers/arff.py:75-76]().

**Dataset Metadata:**
The `BaseDataset` class and its children (e.g., `Airline`, `Longley`) provide structured access to dataset metadata and split loading [sktime/datasets/forecasting.py:129-140]().

Sources: [sktime/datasets/__init__.py:1-140](), [sktime/datasets/_single_problem_loaders.py:1-116](), [sktime/datasets/_data_io.py:1-146]()

## Summary of Data Utilities

| Utility | Module/Class | Purpose |
|---------|--------------|---------|
| **Type Checking** | `check_is_mtype` | Validates mtype/scitype compliance [sktime/datatypes/_check.py:122](). |
| **Conversion** | `convert_to` | Transforms data between mtypes [sktime/datatypes/_convert.py:89](). |
| **Vectorization** | `VectorizedDF` | Applies Series logic to Panel/Hierarchical data [sktime/datatypes/_vectorize.py:21](). |
| **Index Retrieval** | `get_time_index` | Extracts time index from various formats [sktime/datatypes/_utilities.py:20](). |
| **Cutoff Retrieval** | `get_cutoff` | Finds latest time point in a dataset [sktime/datatypes/_utilities.py:172](). |
| **Dataset Loading** | `load_UCR_UEA_dataset` | Downloads/loads standard archive data [sktime/datasets/_single_problem_loaders.py:67](). |

Sources: [sktime/datatypes/_check.py:122](), [sktime/datatypes/_utilities.py:20-172](), [sktime/datasets/_single_problem_loaders.py:67]()

---

