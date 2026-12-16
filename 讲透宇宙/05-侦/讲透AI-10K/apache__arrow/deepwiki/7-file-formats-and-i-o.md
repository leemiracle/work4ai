<!-- source: DeepWiki mcp.deepwiki.com · repo apache/arrow · page 7 File Formats and I/O · fetched 2026-11-19 -->

# File Formats and I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/src/arrow/dataset/dataset.cc](cpp/src/arrow/dataset/dataset.cc)
- [cpp/src/arrow/dataset/dataset.h](cpp/src/arrow/dataset/dataset.h)
- [cpp/src/arrow/dataset/dataset_test.cc](cpp/src/arrow/dataset/dataset_test.cc)
- [cpp/src/arrow/dataset/file_base.cc](cpp/src/arrow/dataset/file_base.cc)
- [cpp/src/arrow/dataset/file_base.h](cpp/src/arrow/dataset/file_base.h)
- [cpp/src/arrow/dataset/file_csv.cc](cpp/src/arrow/dataset/file_csv.cc)
- [cpp/src/arrow/dataset/file_csv.h](cpp/src/arrow/dataset/file_csv.h)
- [cpp/src/arrow/dataset/file_csv_test.cc](cpp/src/arrow/dataset/file_csv_test.cc)
- [cpp/src/arrow/dataset/file_ipc.cc](cpp/src/arrow/dataset/file_ipc.cc)
- [cpp/src/arrow/dataset/file_ipc.h](cpp/src/arrow/dataset/file_ipc.h)
- [cpp/src/arrow/dataset/file_ipc_test.cc](cpp/src/arrow/dataset/file_ipc_test.cc)
- [cpp/src/arrow/dataset/file_orc.cc](cpp/src/arrow/dataset/file_orc.cc)
- [cpp/src/arrow/dataset/file_orc_test.cc](cpp/src/arrow/dataset/file_orc_test.cc)
- [cpp/src/arrow/dataset/file_parquet.cc](cpp/src/arrow/dataset/file_parquet.cc)
- [cpp/src/arrow/dataset/file_parquet.h](cpp/src/arrow/dataset/file_parquet.h)
- [cpp/src/arrow/dataset/file_parquet_test.cc](cpp/src/arrow/dataset/file_parquet_test.cc)
- [cpp/src/arrow/dataset/scanner.cc](cpp/src/arrow/dataset/scanner.cc)
- [cpp/src/arrow/dataset/scanner.h](cpp/src/arrow/dataset/scanner.h)
- [cpp/src/arrow/dataset/scanner_test.cc](cpp/src/arrow/dataset/scanner_test.cc)
- [docs/source/python/api/dataset.rst](docs/source/python/api/dataset.rst)
- [python/pyarrow/_dataset.pxd](python/pyarrow/_dataset.pxd)
- [python/pyarrow/_dataset.pyx](python/pyarrow/_dataset.pyx)
- [python/pyarrow/_dataset_parquet.pyx](python/pyarrow/_dataset_parquet.pyx)
- [python/pyarrow/dataset.py](python/pyarrow/dataset.py)
- [python/pyarrow/includes/libarrow_dataset.pxd](python/pyarrow/includes/libarrow_dataset.pxd)
- [python/pyarrow/tests/test_dataset.py](python/pyarrow/tests/test_dataset.py)
- [ruby/red-arrow-format/lib/arrow-format.rb](ruby/red-arrow-format/lib/arrow-format.rb)
- [ruby/red-arrow-format/lib/arrow-format/array.rb](ruby/red-arrow-format/lib/arrow-format/array.rb)
- [ruby/red-arrow-format/lib/arrow-format/bitmap.rb](ruby/red-arrow-format/lib/arrow-format/bitmap.rb)
- [ruby/red-arrow-format/lib/arrow-format/error.rb](ruby/red-arrow-format/lib/arrow-format/error.rb)
- [ruby/red-arrow-format/lib/arrow-format/field.rb](ruby/red-arrow-format/lib/arrow-format/field.rb)
- [ruby/red-arrow-format/lib/arrow-format/file-reader.rb](ruby/red-arrow-format/lib/arrow-format/file-reader.rb)
- [ruby/red-arrow-format/lib/arrow-format/file-writer.rb](ruby/red-arrow-format/lib/arrow-format/file-writer.rb)
- [ruby/red-arrow-format/lib/arrow-format/readable.rb](ruby/red-arrow-format/lib/arrow-format/readable.rb)
- [ruby/red-arrow-format/lib/arrow-format/record-batch.rb](ruby/red-arrow-format/lib/arrow-format/record-batch.rb)
- [ruby/red-arrow-format/lib/arrow-format/schema.rb](ruby/red-arrow-format/lib/arrow-format/schema.rb)
- [ruby/red-arrow-format/lib/arrow-format/streaming-pull-reader.rb](ruby/red-arrow-format/lib/arrow-format/streaming-pull-reader.rb)
- [ruby/red-arrow-format/lib/arrow-format/streaming-reader.rb](ruby/red-arrow-format/lib/arrow-format/streaming-reader.rb)
- [ruby/red-arrow-format/lib/arrow-format/streaming-writer.rb](ruby/red-arrow-format/lib/arrow-format/streaming-writer.rb)
- [ruby/red-arrow-format/lib/arrow-format/type.rb](ruby/red-arrow-format/lib/arrow-format/type.rb)
- [ruby/red-arrow-format/red-arrow-format.gemspec](ruby/red-arrow-format/red-arrow-format.gemspec)
- [ruby/red-arrow-format/test/test-reader.rb](ruby/red-arrow-format/test/test-reader.rb)
- [ruby/red-arrow-format/test/test-writer.rb](ruby/red-arrow-format/test/test-writer.rb)

</details>



## Purpose and Scope

This document describes Arrow's file format support and I/O system, which enables reading and writing data from various file formats and storage backends. Arrow provides a unified interface for working with Parquet, IPC/Feather, CSV, JSON, and ORC files across multiple filesystems (local disk, S3, GCS, HDFS, Azure).

For information about the Dataset API that uses these formats for multi-file queries, see [Dataset Operations](#7.4). For details on the Acero query engine that processes data from these files, see [Acero Query Engine](#3.5). For cross-language data exchange using the IPC format, see [IPC and Feather](#7.2).

## FileFormat Architecture

Arrow abstracts file formats through a common interface that enables uniform handling of different formats. The C++ implementation defines the `FileFormat` base class, with concrete implementations for each supported format.

### FileFormat Class Hierarchy

```mermaid
graph TB
    FileFormat["FileFormat<br/>(Abstract Base)"]
    
    ParquetFormat["ParquetFileFormat"]
    IpcFormat["IpcFileFormat"]
    CsvFormat["CsvFileFormat"]
    JsonFormat["JsonFileFormat"]
    OrcFormat["OrcFileFormat"]
    
    FileFormat --> ParquetFormat
    FileFormat --> IpcFormat
    FileFormat --> CsvFormat
    FileFormat --> JsonFormat
    FileFormat --> OrcFormat
    
    ParquetFormat --> ParquetReadOpts["ParquetReadOptions<br/>dictionary_columns<br/>coerce_int96_timestamp_unit"]
    ParquetFormat --> ParquetScanOpts["ParquetFragmentScanOptions<br/>buffer_size<br/>pre_buffer<br/>page_checksum_verification"]
    
    IpcFormat --> IpcWriteOpts["IpcFileWriteOptions<br/>metadata_version<br/>codec"]
    
    CsvFormat --> CsvParseOpts["ParseOptions<br/>delimiter, quote_char"]
    CsvFormat --> CsvReadOpts["ReadOptions<br/>column_names, skip_rows"]
    
    JsonFormat --> JsonParseOpts["JsonParseOptions<br/>newlines_in_values"]
```

**Core FileFormat Operations**

The `FileFormat` interface provides:
- **Schema inspection**: Determine the schema of a file without reading all data
- **Fragment creation**: Create scannable fragments from file sources
- **Write options**: Configure format-specific write parameters

Sources: [cpp/src/arrow/dataset/file_base.h:200-250]()

### Python FileFormat Bindings

In Python, file formats are accessed through the `pyarrow.dataset` module:

| Format | Python Class | Key Options |
|--------|-------------|-------------|
| Parquet | `ParquetFileFormat` | `read_options`, `dictionary_columns`, `coerce_int96_timestamp_unit` |
| IPC/Feather | `IpcFileFormat` | `metadata_version`, compression codec |
| CSV | `CsvFileFormat` | `parse_options`, `read_options`, `convert_options` |
| JSON | `JsonFileFormat` | `parse_options`, `read_options` |
| ORC | `OrcFileFormat` | (conditional import) |

Sources: [python/pyarrow/dataset.py:24-98](), [python/pyarrow/_dataset.pyx:1-100]()

## Parquet Format

Parquet is the most feature-rich format in Arrow, providing columnar storage with extensive metadata, compression, and optimization capabilities.

### Parquet File Structure and Metadata

```mermaid
graph TB
    ParquetFile["ParquetFile"]
    FileMetaData["FileMetaData"]
    
    ParquetFile --> FileMetaData
    ParquetFile --> Reader["ParquetReader<br/>Open, ReadRowGroup<br/>iter_batches"]
    
    FileMetaData --> Schema["ParquetSchema<br/>Column descriptors"]
    FileMetaData --> RowGroups["RowGroupMetaData[]<br/>One per row group"]
    FileMetaData --> KVMetadata["KeyValueMetadata<br/>Custom metadata"]
    
    RowGroups --> ColumnChunk["ColumnChunkMetaData<br/>Per-column metadata"]
    
    ColumnChunk --> Statistics["Statistics<br/>min, max, null_count<br/>distinct_count"]
    ColumnChunk --> Encoding["Encodings<br/>PLAIN, DELTA, RLE"]
    ColumnChunk --> Compression["Compression<br/>SNAPPY, GZIP, ZSTD, etc"]
    
    Statistics --> PhysicalType["physical_type<br/>BOOLEAN, INT32, INT64<br/>FLOAT, DOUBLE, BYTE_ARRAY"]
    Statistics --> LogicalType["ParquetLogicalType<br/>String, Timestamp, Decimal"]
```

**Parquet Metadata Classes**

Arrow provides rich access to Parquet metadata:
- `FileMetaData`: Top-level file information including schema, number of rows, created_by
- `RowGroupMetaData`: Information about each row group (subset of rows)
- `ColumnChunkMetaData`: Per-column statistics, compression, encoding
- `Statistics`: Min/max values, null counts for predicate pushdown

Sources: [python/pyarrow/_parquet.pyx:449-650](), [cpp/src/arrow/dataset/file_parquet.h:1-100]()

### Parquet Reading

```mermaid
graph LR
    Source["FileSource<br/>(path or buffer)"]
    
    ParquetFile["ParquetFile<br/>Constructor"]
    ParquetReader["ParquetReader (C++)<br/>Open, metadata caching"]
    
    ReadOps["Read Operations"]
    
    Source --> ParquetFile
    ParquetFile --> ParquetReader
    
    ParquetReader --> ReadOps
    
    ReadOps --> read_row_group["read_row_group(i)<br/>Single row group"]
    ReadOps --> read_row_groups["read_row_groups(list)<br/>Multiple row groups"]
    ReadOps --> iter_batches["iter_batches(batch_size)<br/>Streaming"]
    ReadOps --> read["read()<br/>Entire file as Table"]
    
    read_row_group --> Table["pa.Table"]
    read_row_groups --> Table
    iter_batches --> RecordBatch["pa.RecordBatch<br/>(iterator)"]
    read --> Table
```

**Reading Parquet Files**

The `ParquetFile` class provides multiple ways to read data:

```python
# Open a file
parquet_file = pq.ParquetFile('data.parquet')

# Read entire file
table = parquet_file.read()

# Read specific row group
rg_table = parquet_file.read_row_group(0)

# Stream batches
for batch in parquet_file.iter_batches(batch_size=1024):
    process(batch)

# Read with column selection
table = parquet_file.read(columns=['col1', 'col2'])
```

**Key Read Options**:
- `memory_map`: Use memory mapping for better performance
- `buffer_size`: Control read buffer size
- `pre_buffer`: Enable parallel prefetching (requires threads)
- `columns`: Select specific columns to read
- `use_threads`: Enable parallel column reading

Sources: [python/pyarrow/parquet/core.py:208-310](), [python/pyarrow/parquet/core.py:436-582]()

### Parquet Writing

```mermaid
graph LR
    Table["pa.Table or<br/>pa.RecordBatch"]
    
    WriteTable["pq.write_table()"]
    ParquetWriter["ParquetWriter<br/>(for multiple batches)"]
    
    Table --> WriteTable
    Table --> ParquetWriter
    
    WriteTable --> WriterProps["WriterProperties"]
    ParquetWriter --> WriterProps
    
    WriterProps --> Compression["compression<br/>SNAPPY, GZIP, ZSTD, LZ4"]
    WriterProps --> Version["version<br/>1.0, 2.4, 2.6"]
    WriterProps --> DataPageVer["data_page_version<br/>1.0, 2.0"]
    WriterProps --> RowGroupSize["max_row_group_size"]
    WriterProps --> Dictionary["use_dictionary<br/>per-column control"]
    WriterProps --> Statistics["write_statistics<br/>min/max/null_count"]
    WriterProps --> PageIndex["write_page_index<br/>enable page-level index"]
    
    WriteTable --> Output["Output File<br/>.parquet"]
    ParquetWriter --> Output
```

**Writing Parquet Files**

Two approaches for writing Parquet:

**Single-call write**:
```python
pq.write_table(table, 'output.parquet',
               compression='snappy',
               version='2.6',
               use_dictionary=True,
               write_statistics=True)
```

**Incremental write** (for large datasets):
```python
with pq.ParquetWriter('output.parquet', schema=table.schema) as writer:
    for batch in batches:
        writer.write_batch(batch)
```

**Key Write Properties**:
- `compression`: Per-column or global compression codec
- `version`: Parquet format version (1.0, 2.4, 2.6)
- `data_page_version`: Data page format (1.0 or 2.0)
- `use_dictionary`: Enable dictionary encoding
- `write_statistics`: Write min/max statistics for predicate pushdown
- `write_page_index`: Enable page-level indexing for finer-grained skipping

Sources: [python/pyarrow/_parquet.pyx:1300-1600](), [cpp/src/arrow/dataset/file_parquet.cc:1-200]()

### Parquet Fragment Scanning

The Dataset API uses fragments for efficient Parquet scanning:

```mermaid
graph TB
    ParquetFragment["ParquetFileFragment<br/>File + partition info"]
    
    ParquetFragment --> Metadata["Metadata Access<br/>row_groups property"]
    ParquetFragment --> Splitting["split_by_row_group()<br/>Create per-row-group fragments"]
    
    Metadata --> RowGroupInfo["RowGroupInfo<br/>id, num_rows, statistics"]
    
    Splitting --> RGFragment["ParquetFileFragment<br/>(single row group)<br/>row_groups=[i]"]
    
    ParquetFragment --> Scan["Scan with options"]
    Scan --> FilterPush["Filter Pushdown<br/>Use statistics to skip<br/>row groups"]
    Scan --> ProjectPush["Projection Pushdown<br/>Read only needed columns"]
    
    FilterPush --> ScanTask["ScanTask<br/>Execute() returns batches"]
    ProjectPush --> ScanTask
```

**Fragment-based Reading**

Parquet fragments support:
- **Row group-level splitting**: Each row group becomes a separate fragment for parallel processing
- **Predicate pushdown**: Statistics are used to skip entire row groups
- **Projection pushdown**: Only requested columns are read from disk

Sources: [cpp/src/arrow/dataset/file_parquet.cc:264-450](), [python/pyarrow/_dataset_parquet.pyx:300-500]()

### Parquet Statistics and Predicate Pushdown

```mermaid
graph LR
    Query["Query Filter<br/>age > 25 AND city = 'NYC'"]
    
    Statistics["RowGroupMetaData<br/>Statistics"]
    
    Query --> Evaluate["Evaluate per row group"]
    Statistics --> Evaluate
    
    Evaluate --> Skip["Skip row group<br/>(if stats prove no match)"]
    Evaluate --> Read["Read row group<br/>(if stats might match)"]
    
    Statistics --> MinMax["min/max values<br/>null_count"]
    Statistics --> DistinctCount["distinct_count<br/>(optional)"]
    
    Read --> Filter["Filter in memory<br/>(exact evaluation)"]
```

**Statistics Usage**

The `Statistics` class provides:
- `min`/`max`: Minimum and maximum values (as logical type)
- `min_raw`/`max_raw`: Min/max as physical type
- `null_count`: Number of null values
- `distinct_count`: Approximate distinct value count
- `num_values`: Total non-null values

Example usage:
```python
parquet_file = pq.ParquetFile('data.parquet')
for i in range(parquet_file.num_row_groups):
    rg = parquet_file.metadata.row_group(i)
    stats = rg.column(0).statistics
    if stats.max < threshold:
        # Skip this row group
        continue
```

Sources: [python/pyarrow/_parquet.pyx:64-222](), [cpp/src/arrow/dataset/file_parquet.cc:167-190]()

## IPC and Feather Format

The IPC (Inter-Process Communication) format is Arrow's native serialization format, providing zero-copy reads and efficient streaming. Feather V2 is built on top of IPC.

### IPC Format Structure

```mermaid
graph TB
    IpcFormat["IpcFileFormat or<br/>IpcFileWriteOptions"]
    
    IpcFormat --> StreamMode["Stream Format<br/>Sequential batches<br/>No random access"]
    IpcFormat --> FileMode["File Format<br/>Footer with metadata<br/>Random access support"]
    
    FileMode --> Schema["Schema<br/>(in footer)"]
    FileMode --> Batches["RecordBatch blocks"]
    FileMode --> Dictionaries["Dictionary blocks<br/>(for dictionary columns)"]
    
    StreamMode --> StreamBatches["Batches in sequence<br/>with type indicators"]
    
    IpcFormat --> Codec["Compression<br/>LZ4_FRAME, ZSTD"]
    IpcFormat --> MetadataVer["metadata_version<br/>V4, V5"]
```

**IPC Reading and Writing**

Reading IPC files:
```python
# Read IPC file
with pa.ipc.open_file('data.arrow') as reader:
    schema = reader.schema
    table = reader.read_all()
    # Or read specific batch
    batch = reader.get_batch(0)

# Read IPC stream
with pa.ipc.open_stream('data.arrows') as reader:
    for batch in reader:
        process(batch)
```

Writing IPC files:
```python
# Write file format
with pa.ipc.new_file('output.arrow', schema) as writer:
    for batch in batches:
        writer.write(batch)

# Write stream format
with pa.ipc.new_stream('output.arrows', schema) as writer:
    for batch in batches:
        writer.write(batch)
```

**Key IPC Features**:
- Zero-copy reads when memory-mapped
- Efficient dictionary encoding support
- Streaming capability with the stream format
- Optional compression (LZ4, ZSTD)
- Preserves all Arrow type information exactly

Sources: [python/pyarrow/_dataset.pyx:412-450](), [cpp/src/arrow/dataset/file_base.h:300-400]()

## CSV and JSON Formats

CSV and JSON formats provide text-based data exchange with configurable parsing options.

### CSV Format

```mermaid
graph TB
    CsvFormat["CsvFileFormat"]
    
    CsvFormat --> ParseOpts["ParseOptions"]
    CsvFormat --> ReadOpts["ReadOptions"] 
    CsvFormat --> ConvertOpts["ConvertOptions"]
    
    ParseOpts --> Delimiter["delimiter<br/>(default: ',')"]
    ParseOpts --> QuoteChar["quote_char<br/>(default: '\"')"]
    ParseOpts --> EscapeChar["escape_char"]
    ParseOpts --> Newlines["newlines_in_values"]
    
    ReadOpts --> ColumnNames["column_names<br/>(if no header)"]
    ReadOpts --> SkipRows["skip_rows<br/>skip_rows_after_names"]
    ReadOpts --> Autogenerate["autogenerate_column_names"]
    
    ConvertOpts --> IncludeColumns["include_columns"]
    ConvertOpts --> TypeInference["include_missing_columns<br/>auto_dict_encode"]
    ConvertOpts --> ColumnTypes["column_types<br/>(explicit schema)"]
```

**CSV Reading**

```python
# Basic CSV read
table = pa.csv.read_csv('data.csv')

# With options
from pyarrow import csv
parse_opts = csv.ParseOptions(delimiter=';', quote_char="'")
read_opts = csv.ReadOptions(skip_rows=1, column_names=['a', 'b', 'c'])
convert_opts = csv.ConvertOptions(
    column_types={'a': pa.int64(), 'b': pa.string()}
)
table = pa.csv.read_csv('data.csv',
                        parse_options=parse_opts,
                        read_options=read_opts,
                        convert_options=convert_opts)
```

**CSV Format in Dataset API**:
```python
import pyarrow.dataset as ds

csv_format = ds.CsvFileFormat(
    parse_options=csv.ParseOptions(delimiter='\t'),
    read_options=csv.ReadOptions(skip_rows=1)
)
dataset = ds.dataset('data/', format=csv_format)
```

Sources: [cpp/src/arrow/dataset/file_csv.cc:1-100](), [python/pyarrow/_dataset.pyx:800-900]()

### JSON Format

```mermaid
graph TB
    JsonFormat["JsonFileFormat"]
    
    JsonFormat --> ParseOpts["JsonParseOptions"]
    JsonFormat --> ReadOpts["JsonReadOptions"]
    
    ParseOpts --> NewlinesInValues["newlines_in_values<br/>(allow multiline strings)"]
    ParseOpts --> UnexpectedFields["unexpected_field_behavior<br/>error/ignore/infer"]
    
    ReadOpts --> UseThreads["use_threads"]
    ReadOpts --> BlockSize["block_size<br/>(for parallel parsing)"]
    ReadOpts --> ExplicitSchema["explicit_schema"]
```

**JSON Reading**

```python
# Read line-delimited JSON
table = pa.json.read_json('data.jsonl')

# With options
from pyarrow import json
parse_opts = json.ParseOptions(newlines_in_values=True)
read_opts = json.ReadOptions(use_threads=True, block_size=2**20)
table = pa.json.read_json('data.jsonl',
                          parse_options=parse_opts,
                          read_options=read_opts)
```

**Supported JSON Formats**:
- Line-delimited JSON (JSONL): One JSON object per line
- Newlines in values: Support for multi-line string values

Sources: [python/pyarrow/_dataset.pyx:950-1050](), [cpp/src/arrow/dataset/file_csv.cc:400-500]()

## FileSystem Abstraction

Arrow provides a unified filesystem interface supporting multiple storage backends.

### FileSystem Architecture

```mermaid
graph TB
    FileSystem["FileSystem<br/>(Abstract Base Class)"]
    
    LocalFS["LocalFileSystem"]
    S3FS["S3FileSystem"]
    GcsFS["GcsFileSystem"]
    HdfsFS["HdfsFileSystem"]
    AzureFS["AzureFileSystem"]
    SubTreeFS["SubTreeFileSystem<br/>(wraps another FS)"]
    MockFS["_MockFileSystem<br/>(for testing)"]
    
    FileSystem --> LocalFS
    FileSystem --> S3FS
    FileSystem --> GcsFS
    FileSystem --> HdfsFS
    FileSystem --> AzureFS
    FileSystem --> SubTreeFS
    FileSystem --> MockFS
    
    FileSystem --> Operations["Common Operations"]
    Operations --> GetFileInfo["GetFileInfo(path)<br/>File metadata"]
    Operations --> OpenInput["OpenInputFile(path)<br/>OpenInputStream(path)"]
    Operations --> OpenOutput["OpenOutputStream(path)<br/>OpenAppendStream(path)"]
    Operations --> CreateDir["CreateDir(path, recursive)"]
    Operations --> DeleteFile["DeleteFile(path)"]
    Operations --> Move["Move(src, dest)"]
    Operations --> CopyFile["CopyFile(src, dest)"]
```

**FileSystem Usage**

```python
from pyarrow import fs

# Local filesystem
local_fs = fs.LocalFileSystem()

# S3 filesystem
s3_fs = fs.S3FileSystem(
    region='us-west-2',
    access_key='...',
    secret_key='...'
)

# Read from S3
with s3_fs.open_input_stream('bucket/path/file.parquet') as f:
    table = pq.read_table(f)

# Write to S3
with s3_fs.open_output_stream('bucket/path/output.parquet') as f:
    pq.write_table(table, f)
```

**FileInfo Structure**

The `FileInfo` class represents file metadata:
- `path`: Full file path
- `type`: FileType (File, Directory, NotFound)
- `size`: File size in bytes
- `mtime`: Modification time

Sources: [python/pyarrow/tests/test_dataset.py:116-148](), [cpp/src/arrow/dataset/file_base.cc:61-99]()

## FileSource and FileFragment

The Dataset API uses `FileSource` and `FileFragment` to abstract file reading.

### FileSource Architecture

```mermaid
graph LR
    FileSource["FileSource<br/>Represents data source"]
    
    FileSource --> PathBased["Path-based<br/>filesystem + path"]
    FileSource --> BufferBased["Buffer-based<br/>in-memory buffer"]
    FileSource --> CustomOpen["Custom open function"]
    
    PathBased --> FS["FileSystem"]
    PathBased --> FileInfo["FileInfo<br/>(path, size)"]
    
    BufferBased --> Buffer["pa.Buffer"]
    
    FileSource --> Compression["compression<br/>GZIP, SNAPPY, etc"]
    
    FileSource --> Open["Open()<br/>Returns RandomAccessFile"]
    FileSource --> OpenAsync["OpenAsync()<br/>Returns Future"]
```

**FileSource Creation**

```python
from pyarrow.dataset import _make_file_source

# From filesystem path
source = FileSource(path='data.parquet', 
                   filesystem=LocalFileSystem())

# From buffer
source = FileSource(buffer=buffer)

# With compression
source = FileSource(path='data.parquet.gz',
                   filesystem=LocalFileSystem(),
                   compression='gzip')
```

Sources: [cpp/src/arrow/dataset/file_base.cc:61-98](), [python/pyarrow/_dataset.pyx:104-140]()

### FileFragment Structure

```mermaid
graph TB
    Fragment["Fragment<br/>(Abstract)"]
    
    FileFragment["FileFragment<br/>File-based fragment"]
    InMemFragment["InMemoryFragment<br/>In-memory batches"]
    
    Fragment --> FileFragment
    Fragment --> InMemFragment
    
    FileFragment --> ParquetFragment["ParquetFileFragment<br/>row_groups property"]
    FileFragment --> IpcFragment["IpcFileFragment"]
    FileFragment --> CsvFragment["CsvFileFragment"]
    
    FileFragment --> Components["Fragment Components"]
    Components --> Source["FileSource<br/>(where to read)"]
    Components --> Format["FileFormat<br/>(how to read)"]
    Components --> PartitionExpr["partition_expression<br/>(filter from path)"]
    
    FileFragment --> Operations["Fragment Operations"]
    Operations --> ReadPhysicalSchema["ReadPhysicalSchema()<br/>Inspect file schema"]
    Operations --> Scan["Scan(ScanOptions)<br/>Create scan tasks"]
    Operations --> CountRows["CountRows()<br/>Without reading data"]
```

**FileFragment Usage**

```python
# Create fragment from format
parquet_format = ds.ParquetFileFormat()
fragment = parquet_format.make_fragment(
    'data.parquet',
    filesystem=LocalFileSystem(),
    partition_expression=ds.field('year') == 2023
)

# Inspect schema
schema = fragment.physical_schema

# Scan fragment
for batch in fragment.to_batches():
    process(batch)
```

**Parquet-Specific Fragment Features**:
- `row_groups`: List of row group IDs to scan
- `num_row_groups`: Total number of row groups
- `split_by_row_group()`: Create fragments for each row group
- Statistics-based filtering at row group level

Sources: [python/pyarrow/_dataset.pyx:1200-1400](), [cpp/src/arrow/dataset/file_parquet.cc:500-700]()

## Reading Operations

The reading pipeline in Arrow involves multiple layers of abstraction for flexibility and performance.

### Reading Pipeline

```mermaid
graph TB
    UserAPI["User API Layer<br/>pq.read_table()<br/>ds.dataset().to_table()"]
    
    UserAPI --> Dataset["Dataset<br/>Collection of fragments"]
    
    Dataset --> Scanner["Scanner<br/>Orchestrates scanning"]
    
    Scanner --> ScanOptions["ScanOptions<br/>filter, projection<br/>batch_size, use_threads"]
    
    Scanner --> Fragments["Get Fragments<br/>(parallel discovery)"]
    
    Fragments --> FragmentScan["Fragment.Scan()<br/>Creates ScanTasks"]
    
    FragmentScan --> ScanTask["ScanTask<br/>Execute() yields batches"]
    
    ScanTask --> FileRead["File Reading<br/>Format-specific"]
    
    FileRead --> ParquetRead["Parquet:<br/>ParquetFileReader<br/>ReadRowGroup()"]
    FileRead --> IpcRead["IPC:<br/>RecordBatchFileReader<br/>ReadRecordBatch()"]
    FileRead --> CsvRead["CSV:<br/>CSVReader<br/>StreamingReader"]
    
    ParquetRead --> Batches["RecordBatch Iterator"]
    IpcRead --> Batches
    CsvRead --> Batches
    
    Batches --> Projection["Apply Projection<br/>(if needed)"]
    Projection --> Filter["Apply Filter<br/>(if not pushed down)"]
    Filter --> Result["Return to User"]
```

**Reading with Dataset API**

```python
import pyarrow.dataset as ds

# Create dataset
dataset = ds.dataset('data/', format='parquet')

# Scan with options
scanner = dataset.scanner(
    columns=['col1', 'col2'],
    filter=ds.field('year') == 2023,
    batch_size=8192,
    use_threads=True
)

# Get results
table = scanner.to_table()
# Or stream batches
for batch in scanner.to_batches():
    process(batch)
```

**Read Performance Options**:
- `batch_size`: Control memory usage by limiting batch size
- `batch_readahead`: Number of batches to prefetch
- `fragment_readahead`: Number of files to read ahead
- `use_threads`: Enable parallel reading across files/columns
- `cache_metadata`: Cache file metadata for repeated scans

Sources: [python/pyarrow/_dataset.pyx:295-590](), [cpp/src/arrow/dataset/scanner.cc:1-100]()

### Filter and Projection Pushdown

```mermaid
graph TB
    Query["User Query<br/>filter + projection"]
    
    DatasetSchema["Dataset Schema<br/>(unified schema)"]
    
    Query --> FragmentLevel["Fragment-Level<br/>Optimization"]
    
    FragmentLevel --> SkipFragment["Skip entire fragment<br/>(based on partition)"]
    FragmentLevel --> PushToFormat["Push to format reader"]
    
    PushToFormat --> ParquetPush["Parquet:<br/>Row group skipping<br/>Column pruning"]
    PushToFormat --> IpcPush["IPC:<br/>Column selection"]
    PushToFormat --> CsvPush["CSV:<br/>Column selection<br/>(limited filtering)"]
    
    ParquetPush --> Statistics["Use Statistics<br/>min/max/null_count"]
    
    Statistics --> SkipRG["Skip row group"]
    Statistics --> ReadRG["Read row group<br/>(only needed columns)"]
    
    ReadRG --> InMemoryFilter["In-memory Filter<br/>(final exact filter)"]
```

**Pushdown Examples**

```python
# Filter pushdown
dataset = ds.dataset('data/', format='parquet')
# This filter will skip entire row groups where age.max < 25
filtered = dataset.to_table(filter=ds.field('age') > 25)

# Projection pushdown
# Only 'name' column is read from disk
result = dataset.to_table(columns=['name'])

# Combined
result = dataset.to_table(
    columns=['name', 'age'],
    filter=(ds.field('age') > 25) & (ds.field('city') == 'NYC')
)
```

Sources: [cpp/src/arrow/dataset/file_parquet.cc:167-265](), [cpp/src/arrow/dataset/scanner.cc:200-400]()

## Writing Operations

Arrow supports writing data to various formats with extensive configuration options.

### Writing Pipeline

```mermaid
graph LR
    Input["Input Data<br/>Table or Batches"]
    
    Input --> WriteAPI["Write API"]
    
    WriteAPI --> SingleFile["Single File Write<br/>pq.write_table()"]
    WriteAPI --> Partitioned["Partitioned Write<br/>ds.write_dataset()"]
    
    SingleFile --> Writer["Format Writer"]
    
    Writer --> ParquetWriter["ParquetWriter<br/>write_table()<br/>write_batch()"]
    Writer --> IpcWriter["IpcWriter<br/>write_table()<br/>write_batch()"]
    Writer --> CsvWriter["CSVWriter<br/>write_csv()"]
    
    Partitioned --> DatasetWrite["_filesystemdataset_write()"]
    
    DatasetWrite --> Partition["Apply Partitioning<br/>Hive/Directory/Filename"]
    Partition --> MultipleFiles["Write Multiple Files<br/>(one per partition)"]
    
    MultipleFiles --> FileWriter["FileWriter<br/>(per partition)"]
```

**Partitioned Dataset Writing**

```python
import pyarrow.dataset as ds

# Write partitioned dataset
ds.write_dataset(
    table,
    'output_dir/',
    format='parquet',
    partitioning=ds.partitioning(
        pa.schema([
            ('year', pa.int32()),
            ('month', pa.int32())
        ]),
        flavor='hive'
    ),
    existing_data_behavior='overwrite_or_ignore'
)

# Result: output_dir/year=2023/month=1/data.parquet
#         output_dir/year=2023/month=2/data.parquet
#         etc.
```

**Writing Options**:
- `partitioning`: How to partition data across files
- `partitioning_flavor`: 'hive', 'directory', or 'filename'
- `basename_template`: Template for output filenames
- `existing_data_behavior`: How to handle existing data
- `max_rows_per_file`: Split large partitions into multiple files
- `min_rows_per_group`: Minimum rows per row group (Parquet)
- `max_rows_per_group`: Maximum rows per row group (Parquet)

Sources: [python/pyarrow/_dataset.pyx:2500-2800](), [cpp/src/arrow/dataset/file_parquet.cc:800-1100]()

### File Write Options by Format

```mermaid
graph TB
    WriteOptions["FileWriteOptions<br/>(Abstract)"]
    
    ParquetOpts["ParquetFileWriteOptions"]
    IpcOpts["IpcFileWriteOptions"]
    CsvOpts["CsvFileWriteOptions"]
    
    WriteOptions --> ParquetOpts
    WriteOptions --> IpcOpts
    WriteOptions --> CsvOpts
    
    ParquetOpts --> WriterProps["writer_properties<br/>compression, version<br/>encoding, statistics"]
    ParquetOpts --> ArrowProps["arrow_writer_properties<br/>coerce_timestamps<br/>store_schema"]
    
    IpcOpts --> Codec["codec<br/>LZ4_FRAME, ZSTD"]
    IpcOpts --> MetadataVer["metadata_version"]
    
    CsvOpts --> WriteOpts["write_options<br/>include_header<br/>batch_size"]
```

**Format-Specific Write Configuration**

Parquet:
```python
pq.write_table(
    table, 'output.parquet',
    compression='zstd',
    compression_level=5,
    use_dictionary=True,
    version='2.6',
    data_page_version='2.0',
    write_statistics=True,
    row_group_size=128*1024*1024
)
```

IPC:
```python
with pa.ipc.new_file('output.arrow', schema,
                     options=pa.ipc.IpcWriteOptions(
                         metadata_version='V5',
                         compression='lz4')) as writer:
    writer.write_table(table)
```

CSV:
```python
import pyarrow.csv as csv
csv.write_csv(table, 'output.csv',
              write_options=csv.WriteOptions(
                  include_header=True,
                  delimiter=','
              ))
```

Sources: [python/pyarrow/_parquet.pyx:1200-1400](), [python/pyarrow/_dataset.pyx:1900-2100]()

## Summary

Arrow's file format and I/O system provides:

1. **Unified Format Abstraction**: `FileFormat` interface supports Parquet, IPC/Feather, CSV, JSON, and ORC with consistent APIs

2. **Rich Parquet Support**: Full-featured Parquet implementation with metadata access, statistics-based filtering, row group-level parallelism, and extensive write configuration

3. **Efficient IPC Format**: Zero-copy native format for Arrow data with streaming and random access modes

4. **Flexible Filesystem Support**: Works with local disk, S3, GCS, HDFS, and Azure through unified `FileSystem` interface

5. **Performance Optimizations**: Predicate pushdown, projection pushdown, parallel reading, memory mapping, and prefetching

6. **Dataset API Integration**: Fragment-based reading enables efficient multi-file queries with partitioning support

The system balances ease of use (simple APIs for common cases) with flexibility (extensive configuration for advanced use cases) while maintaining high performance through careful optimization of the I/O path.

Sources: [cpp/src/arrow/dataset/file_base.h:1-600](), [cpp/src/arrow/dataset/file_parquet.h:1-400](), [python/pyarrow/parquet/core.py:1-600](), [python/pyarrow/_dataset.pyx:1-1000]()

---

