<!-- source: DeepWiki mcp.deepwiki.com · repo dask/dask · extra page CSV and Text I/O · fetched 2026-11-19 -->

# CSV and Text I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/bytes/core.py](dask/bytes/core.py)
- [dask/bytes/tests/test_local.py](dask/bytes/tests/test_local.py)
- [dask/bytes/tests/test_s3.py](dask/bytes/tests/test_s3.py)
- [dask/dataframe/io/csv.py](dask/dataframe/io/csv.py)
- [dask/dataframe/io/hdf.py](dask/dataframe/io/hdf.py)
- [dask/dataframe/io/io.py](dask/dataframe/io/io.py)
- [dask/dataframe/io/tests/test_csv.py](dask/dataframe/io/tests/test_csv.py)
- [dask/dataframe/io/tests/test_hdf.py](dask/dataframe/io/tests/test_hdf.py)
- [dask/dataframe/io/tests/test_io.py](dask/dataframe/io/tests/test_io.py)

</details>



## Purpose and Scope

This document covers CSV and text file I/O operations in Dask DataFrame, including reading delimited text files (`read_csv`, `read_table`, `read_fwf`) and writing DataFrames to CSV format (`to_csv`). These operations enable parallel reading and writing of text-based data formats by partitioning files into byte-aligned chunks.

For Parquet I/O operations, see [Parquet I/O](#3.1.6.1). For HDF5 and SQL operations, see [HDF5 and SQL I/O](#3.1.6.3).

## Architecture Overview

### Read Pipeline: Files to DataFrame

The CSV reading pipeline transforms byte streams from storage into partitioned Dask DataFrames through several stages:

```mermaid
graph TB
    FILES["File Paths / URLs<br/>(local, S3, GCS, etc.)"]
    FSSPEC["fsspec.open_files()<br/>Storage abstraction"]
    READ_BYTES["read_bytes()<br/>dask.bytes module<br/>Byte-level partitioning"]
    SAMPLE["Sample extraction<br/>Header detection<br/>Dtype inference"]
    BLOCKS["block_lists<br/>Delayed byte chunks<br/>Per-file partitioning"]
    PANDAS_READ["pandas_read_text()<br/>BytesIO + pd.read_csv/table"]
    TEXT_TO_PANDAS["text_blocks_to_pandas()<br/>Coordinates block reading"]
    FROM_MAP["dd.from_map()<br/>Creates DataFrame"]
    DASK_DF["Dask DataFrame<br/>Partitioned by blocksize"]
    
    FILES --> FSSPEC
    FSSPEC --> READ_BYTES
    READ_BYTES --> SAMPLE
    READ_BYTES --> BLOCKS
    SAMPLE --> TEXT_TO_PANDAS
    BLOCKS --> TEXT_TO_PANDAS
    TEXT_TO_PANDAS --> PANDAS_READ
    PANDAS_READ --> FROM_MAP
    FROM_MAP --> DASK_DF
    
    style READ_BYTES fill:#f9f9f9,stroke:#333
    style PANDAS_READ fill:#f9f9f9,stroke:#333
    style TEXT_TO_PANDAS fill:#f9f9f9,stroke:#333
```

**Sources:** [dask/dataframe/io/csv.py:418-636](), [dask/bytes/core.py:14-187]()

### Write Pipeline: DataFrame to CSV Files

```mermaid
graph TB
    DASK_DF["Dask DataFrame<br/>Multiple partitions"]
    TO_DELAYED["df.to_delayed()<br/>Convert to delayed tasks"]
    OPEN_FILES["fsspec.open_files()<br/>File handles per partition"]
    WRITE_CSV["_write_csv()<br/>pd.DataFrame.to_csv"]
    OUTPUT["Output CSV files<br/>One per partition or single file"]
    
    DASK_DF --> TO_DELAYED
    TO_DELAYED --> WRITE_CSV
    OPEN_FILES --> WRITE_CSV
    WRITE_CSV --> OUTPUT
    
    style TO_DELAYED fill:#f9f9f9,stroke:#333
    style WRITE_CSV fill:#f9f9f9,stroke:#333
```

**Sources:** [dask/dataframe/io/csv.py:764-967]()

## Reading CSV and Text Files

### Core Read Functions

Dask provides three main functions for reading text-based files, all implemented using the same underlying infrastructure:

| Function | Pandas Equivalent | Purpose | Key Parameter |
|----------|------------------|---------|---------------|
| `read_csv` | `pd.read_csv` | Comma-separated values | `sep=','` (default) |
| `read_table` | `pd.read_table` | Tab-separated or custom delimiters | `sep='\t'` (default) |
| `read_fwf` | `pd.read_fwf` | Fixed-width format files | Column widths |

All three functions are created by the `make_reader()` factory function [dask/dataframe/io/csv.py:714-745]() and delegate to `read_pandas()` for the actual implementation [dask/dataframe/io/csv.py:418-636]().

```mermaid
graph LR
    make_reader["make_reader(reader, reader_name, file_type)"]
    read_pandas["read_pandas()<br/>Core implementation"]
    
    read_csv["dd.read_csv"]
    read_table["dd.read_table"]
    read_fwf["dd.read_fwf"]
    
    pd_read_csv["pd.read_csv"]
    pd_read_table["pd.read_table"]
    pd_read_fwf["pd.read_fwf"]
    
    make_reader --> read_csv
    make_reader --> read_table
    make_reader --> read_fwf
    
    read_csv --> read_pandas
    read_table --> read_pandas
    read_fwf --> read_pandas
    
    read_pandas --> pd_read_csv
    read_pandas --> pd_read_table
    read_pandas --> pd_read_fwf
    
    style read_pandas fill:#f9f9f9,stroke:#333
    style make_reader fill:#f9f9f9,stroke:#333
```

**Sources:** [dask/dataframe/io/csv.py:714-756]()

### Blocksize and Byte-Based Partitioning

CSV files are partitioned by splitting them at byte boundaries aligned with line terminators. This is handled by `dask.bytes.read_bytes` [dask/bytes/core.py:14-187]().

#### Blocksize Calculation

The `blocksize` parameter controls partition size. If not specified, Dask automatically calculates it based on system resources:

```mermaid
graph TB
    AUTO["blocksize='default'"]
    INFER["_infer_block_size()"]
    PSUTIL["psutil.virtual_memory().total<br/>psutil.cpu_count()"]
    CALC["auto_blocksize(total_memory, cpu_count)<br/>Returns: min(memory / cpu / 10, 64MB)"]
    AUTO_SIZE["AUTO_BLOCKSIZE constant<br/>~32MB default"]
    
    USER_STR["blocksize='64MB'"]
    PARSE["parse_bytes()<br/>Convert to integer"]
    
    USER_INT["blocksize=67108864"]
    
    READ_BYTES["read_bytes(blocksize=...)<br/>Split file at line boundaries"]
    
    AUTO --> INFER
    INFER --> PSUTIL
    PSUTIL --> CALC
    CALC --> AUTO_SIZE
    AUTO_SIZE --> READ_BYTES
    
    USER_STR --> PARSE
    PARSE --> READ_BYTES
    USER_INT --> READ_BYTES
    
    style AUTO_SIZE fill:#f9f9f9,stroke:#333
    style CALC fill:#f9f9f9,stroke:#333
```

**Code Implementation:**
- Blocksize inference: [dask/dataframe/io/csv.py:394-415]()
- Auto blocksize calculation: [dask/dataframe/io/csv.py:394-397]()
- Byte partitioning logic: [dask/bytes/core.py:88-143]()

**Key Constraints:**
- Compressed files (`gzip`, `bz2`, `xz`, `zip`) do not support blocksize splitting; `blocksize=None` is forced to prevent errors [dask/dataframe/io/csv.py:503-511](), [dask/bytes/core.py:106-110]().
- `read_bytes` will shrink the blocksize to ensure an even distribution of partitions across the file [dask/bytes/core.py:124-127]().

### Header and Sample Processing

Before creating partitions, Dask samples the beginning of the file to infer metadata:

```mermaid
graph TB
    SAMPLE_BYTES["Sample bytes<br/>(first 256KB default)"]
    SPLIT["Split by line terminator<br/>Extract header + data rows"]
    HEADER["Header row<br/>Column names"]
    SAMPLE_ROWS["Sample rows<br/>(10 rows default)"]
    
    PD_READ["pd.read_csv(BytesIO(sample),<br/>nrows=sample_rows)"]
    META["DataFrame metadata<br/>dtypes, columns, index"]
    
    DTYPE_CHECK["Check specified dtypes<br/>vs inferred dtypes"]
    ASSUME_MISSING["assume_missing=True?<br/>Convert int -> float"]
    
    COERCE["coerce_dtypes()<br/>Force dtype conversions"]
    
    SAMPLE_BYTES --> SPLIT
    SPLIT --> HEADER
    SPLIT --> SAMPLE_ROWS
    HEADER --> PD_READ
    SAMPLE_ROWS --> PD_READ
    PD_READ --> META
    META --> DTYPE_CHECK
    DTYPE_CHECK --> ASSUME_MISSING
    ASSUME_MISSING --> COERCE
    
    style PD_READ fill:#f9f9f9,stroke:#333
    style COERCE fill:#f9f9f9,stroke:#333
```

**Sources:** 
- Sample extraction in `read_bytes`: [dask/bytes/core.py:163-184]()
- Metadata handling in `read_pandas`: [dask/dataframe/io/csv.py:548-599]()
- Dtype inference: [dask/dataframe/io/csv.py:607-615]()
- Dtype coercion: [dask/dataframe/io/csv.py:91-178]()

### Block Reading and Coordination

Each partition reads a byte range from the file. The function `pandas_read_text` manages prepending headers to byte blocks that don't contain them [dask/dataframe/io/csv.py:39-88]().

```mermaid
graph TB
    BLOCK_LISTS["block_lists<br/>List[List[Delayed]]<br/>Grouped by file"]
    FLATTEN["flatten(block_lists)<br/>Single list of blocks"]
    FIRST_MASK["block_mask()<br/>[True, False, False, True, False]<br/>Marks first block per file"]
    LAST_MASK["block_mask_last()<br/>[False, False, True, False, True]<br/>Marks last block per file"]
    
    READ_CSV["_read_csv(block, part, columns, ...)"]
    
    FIRST_CHECK{"is_first?"}
    HEADER_WRITE["Write header to BytesIO<br/>Include skiprows"]
    NO_HEADER["Skip header<br/>Remove skiprows from kwargs"]
    
    LAST_CHECK{"is_last?"}
    KEEP_FOOTER["Keep skipfooter"]
    DROP_FOOTER["Remove skipfooter"]
    
    PANDAS_READ["pandas_read_text(reader, block, header, kwargs)"]
    
    BLOCK_LISTS --> FLATTEN
    FLATTEN --> FIRST_MASK
    FLATTEN --> LAST_MASK
    FIRST_MASK --> READ_CSV
    LAST_MASK --> READ_CSV
    
    READ_CSV --> FIRST_CHECK
    FIRST_CHECK -->|Yes| HEADER_WRITE
    FIRST_CHECK -->|No| NO_HEADER
    
    READ_CSV --> LAST_CHECK
    LAST_CHECK -->|Yes| KEEP_FOOTER
    LAST_CHECK -->|No| DROP_FOOTER
    
    HEADER_WRITE --> PANDAS_READ
    NO_HEADER --> PANDAS_READ
    
    style READ_CSV fill:#f9f9f9,stroke:#333
    style PANDAS_READ fill:#f9f9f9,stroke:#333
```

**Sources:**
- Block mask functions: [dask/dataframe/io/csv.py:364-391]()
- Block reading logic: [dask/dataframe/io/csv.py:293-361]()
- Pandas text reading: [dask/dataframe/io/csv.py:39-88]()

### Multiple Files and Globbing

Dask can read multiple files in parallel using glob patterns. `read_bytes` handles the filesystem expansion via `fsspec.get_fs_token_paths` [dask/bytes/core.py:83]().

| Pattern | Description | Example |
|---------|-------------|---------|
| Wildcard | `*` matches any characters | `data/*.csv` |
| List | Explicit file list | `['file1.csv', 'file2.csv']` |
| URL schemes | Remote storage | `s3://bucket/*.csv`, `gcs://bucket/*.csv` |

**Implementation Details:**
- File expansion: [dask/dataframe/io/csv.py:488-490]()
- Each file is processed independently into block lists: [dask/dataframe/io/csv.py:521-529]()
- Blocks from all files are flattened and coordinated: [dask/dataframe/io/csv.py:243-270]()

### Compression Support

Supported compression formats are inferred from the filename or provided explicitly.

**Compression Inference:**
When `compression='infer'` (default), the format is detected from file extensions [dask/dataframe/io/csv.py:484-497]().
- `.gz` → `gzip`
- `.bz2` → `bz2`
- `.xz` → `xz`
- `.zip` → `zip`

**Limitation:** Compressed files cannot be split by blocksize because standard compression formats are not efficiently seekable for random access. `read_bytes` will raise a `ValueError` if chunked reads are attempted on compressed files [dask/bytes/core.py:106-110]().

### Path Column

The `include_path_column` parameter adds a column containing the source file path for each row:

```python
df = dd.read_csv('data/*.csv', include_path_column='source_file')
# Adds a categorical column 'source_file' with file paths
```

**Implementation:**
- Path information is passed through the pipeline: [dask/dataframe/io/csv.py:531-536]()
- Paths are stored as categorical dtype for efficiency: [dask/dataframe/io/csv.py:248-260](), [dask/dataframe/io/csv.py:82-87]().

## Writing CSV Files

### to_csv Function

The `to_csv()` method writes a Dask DataFrame to CSV files. It can write to a single file sequentially or multiple files in parallel [dask/dataframe/io/csv.py:764-967]().

```mermaid
graph TB
    DASK_DF["Dask DataFrame<br/>N partitions"]
    OPTIMIZE["df.optimize()<br/>Graph optimization"]
    TO_DELAYED["df.to_delayed()<br/>List of N delayed partitions"]
    
    MODE{"single_file=True?"}
    
    SINGLE_FIRST["open_file(filename, mode)<br/>First partition with header"]
    SINGLE_APPEND["open_file(filename, append mode)<br/>Remaining partitions without header"]
    SINGLE_LINK["_link() dependencies<br/>Enforce sequential writes"]
    
    MULTI_FILES["open_files(filename, num=N)<br/>N file handles"]
    MULTI_HEADER{"header_first_partition_only?"}
    MULTI_WRITE["_write_csv() in parallel<br/>Each partition → one file"]
    
    COMPUTE{"compute=True?"}
    EXECUTE["dask.compute(*values)<br/>Execute all writes"]
    RETURN_DELAYED["Return Delayed objects"]
    
    DASK_DF --> OPTIMIZE
    OPTIMIZE --> TO_DELAYED
    TO_DELAYED --> MODE
    
    MODE -->|Single| SINGLE_FIRST
    MODE -->|Single| SINGLE_APPEND
    SINGLE_FIRST --> SINGLE_LINK
    SINGLE_APPEND --> SINGLE_LINK
    
    MODE -->|Multiple| MULTI_FILES
    MULTI_FILES --> MULTI_HEADER
    MULTI_HEADER --> MULTI_WRITE
    
    SINGLE_LINK --> COMPUTE
    MULTI_WRITE --> COMPUTE
    
    COMPUTE -->|Yes| EXECUTE
    COMPUTE -->|No| RETURN_DELAYED
    
    style OPTIMIZE fill:#f9f9f9,stroke:#333
    style SINGLE_LINK fill:#f9f9f9,stroke:#333
    style MULTI_WRITE fill:#f9f9f9,stroke:#333
```

**Sources:** [dask/dataframe/io/csv.py:764-967]()

### Output Modes

| Mode | Description | File Pattern | Result |
|------|-------------|--------------|--------|
| **Multiple files** | Each partition → separate file | `'data-*.csv'` | `data-0.csv`, `data-1.csv`, ... |
| **Single file** | All partitions → one file (sequential) | `'data.csv'` | `data.csv` |
| **Directory** | Default naming in directory | `'output_dir/'` | `output_dir/0.part`, `output_dir/1.part`, ... |

**Sources:** [dask/dataframe/io/csv.py:834-876]()

### Implementation: _write_csv

The core write function uses `fsspec` file objects to write pandas DataFrames [dask/dataframe/io/csv.py:758-761]().

```python
def _write_csv(df, fil, *, depend_on=None, **kwargs):
    with fil as f:
        df.to_csv(f, **kwargs)
    return os.path.normpath(fil.path)
```

## Error Messages and Diagnostics

### Mismatched Dtypes Error

The `coerce_dtypes` function provides detailed diagnostics when inferred dtypes fail to match the actual data in a partition [dask/dataframe/io/csv.py:91-178]().

```
Mismatched dtypes found in `pd.read_csv`/`pd.read_table`.

+--------------+---------+----------+
| Column       | Found   | Expected |
+--------------+---------+----------+
| amount       | float64 | int64    |
+--------------+---------+----------+

Usually this is due to dask's dtype inference failing, and
*may* be fixed by specifying dtypes manually by adding:

dtype={'amount': 'float64'}
```

**Sources:** [dask/dataframe/io/csv.py:123-177]()

## Code Entity Reference

### Primary Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `read_csv` | [dask/dataframe/io/csv.py:748-751]() | Read comma-separated files |
| `read_table` | [dask/dataframe/io/csv.py:754]() | Read tab-separated files |
| `read_fwf` | [dask/dataframe/io/csv.py:755]() | Read fixed-width format files |
| `to_csv` | [dask/dataframe/io/csv.py:764-967]() | Write DataFrame to CSV files |
| `read_bytes` | [dask/bytes/core.py:14-187]() | Byte-level partitioning of files |

### Internal Pipeline Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `read_pandas` | [dask/dataframe/io/csv.py:418-636]() | Core CSV reading implementation |
| `pandas_read_text` | [dask/dataframe/io/csv.py:39-88]() | Convert bytes to pandas DataFrame |
| `text_blocks_to_pandas` | [dask/dataframe/io/csv.py:180-290]() | Coordinate block reading |
| `coerce_dtypes` | [dask/dataframe/io/csv.py:91-178]() | Enforce and validate dtypes |
| `_write_csv` | [dask/dataframe/io/csv.py:758-761]() | Write single partition to file |

**Sources:** [dask/dataframe/io/csv.py:1-967](), [dask/bytes/core.py:1-195]()

---

