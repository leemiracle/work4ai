<!-- source: DeepWiki mcp.deepwiki.com · repo apache/arrow · page 4 Python (PyArrow) · fetched 2026-11-19 -->

# Python (PyArrow)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/src/arrow/compute/api_scalar.cc](cpp/src/arrow/compute/api_scalar.cc)
- [cpp/src/arrow/compute/api_scalar.h](cpp/src/arrow/compute/api_scalar.h)
- [cpp/src/arrow/compute/function_test.cc](cpp/src/arrow/compute/function_test.cc)
- [cpp/src/arrow/compute/kernels/codegen_internal.cc](cpp/src/arrow/compute/kernels/codegen_internal.cc)
- [cpp/src/arrow/compute/kernels/codegen_internal.h](cpp/src/arrow/compute/kernels/codegen_internal.h)
- [cpp/src/arrow/compute/kernels/codegen_internal_test.cc](cpp/src/arrow/compute/kernels/codegen_internal_test.cc)
- [cpp/src/arrow/compute/kernels/copy_data_internal.h](cpp/src/arrow/compute/kernels/copy_data_internal.h)
- [cpp/src/arrow/compute/kernels/scalar_arithmetic.cc](cpp/src/arrow/compute/kernels/scalar_arithmetic.cc)
- [cpp/src/arrow/compute/kernels/scalar_arithmetic_test.cc](cpp/src/arrow/compute/kernels/scalar_arithmetic_test.cc)
- [cpp/src/arrow/compute/kernels/scalar_compare.cc](cpp/src/arrow/compute/kernels/scalar_compare.cc)
- [cpp/src/arrow/compute/kernels/scalar_compare_test.cc](cpp/src/arrow/compute/kernels/scalar_compare_test.cc)
- [cpp/src/arrow/compute/kernels/scalar_if_else.cc](cpp/src/arrow/compute/kernels/scalar_if_else.cc)
- [cpp/src/arrow/compute/kernels/scalar_if_else_benchmark.cc](cpp/src/arrow/compute/kernels/scalar_if_else_benchmark.cc)
- [cpp/src/arrow/compute/kernels/scalar_if_else_test.cc](cpp/src/arrow/compute/kernels/scalar_if_else_test.cc)
- [cpp/src/arrow/compute/kernels/scalar_string_ascii.cc](cpp/src/arrow/compute/kernels/scalar_string_ascii.cc)
- [cpp/src/arrow/compute/kernels/scalar_string_internal.h](cpp/src/arrow/compute/kernels/scalar_string_internal.h)
- [cpp/src/arrow/compute/kernels/scalar_string_test.cc](cpp/src/arrow/compute/kernels/scalar_string_test.cc)
- [cpp/src/arrow/compute/kernels/scalar_string_utf8.cc](cpp/src/arrow/compute/kernels/scalar_string_utf8.cc)
- [cpp/src/arrow/compute/kernels/scalar_temporal_binary.cc](cpp/src/arrow/compute/kernels/scalar_temporal_binary.cc)
- [cpp/src/arrow/compute/kernels/scalar_temporal_test.cc](cpp/src/arrow/compute/kernels/scalar_temporal_test.cc)
- [cpp/src/arrow/compute/kernels/scalar_temporal_unary.cc](cpp/src/arrow/compute/kernels/scalar_temporal_unary.cc)
- [cpp/src/arrow/compute/kernels/temporal_internal.h](cpp/src/arrow/compute/kernels/temporal_internal.h)
- [cpp/src/arrow/compute/kernels/vector_replace.cc](cpp/src/arrow/compute/kernels/vector_replace.cc)
- [cpp/src/arrow/compute/kernels/vector_replace_test.cc](cpp/src/arrow/compute/kernels/vector_replace_test.cc)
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
- [cpp/src/arrow/util/converter.h](cpp/src/arrow/util/converter.h)
- [cpp/src/arrow/util/date_internal.h](cpp/src/arrow/util/date_internal.h)
- [docs/source/cpp/compute.rst](docs/source/cpp/compute.rst)
- [docs/source/python/api/arrays.rst](docs/source/python/api/arrays.rst)
- [docs/source/python/api/compute.rst](docs/source/python/api/compute.rst)
- [docs/source/python/api/dataset.rst](docs/source/python/api/dataset.rst)
- [docs/source/python/api/datatypes.rst](docs/source/python/api/datatypes.rst)
- [docs/source/python/extending_types.rst](docs/source/python/extending_types.rst)
- [python/pyarrow/__init__.py](python/pyarrow/__init__.py)
- [python/pyarrow/_compute.pyx](python/pyarrow/_compute.pyx)
- [python/pyarrow/_dataset.pxd](python/pyarrow/_dataset.pxd)
- [python/pyarrow/_dataset.pyx](python/pyarrow/_dataset.pyx)
- [python/pyarrow/_dataset_parquet.pyx](python/pyarrow/_dataset_parquet.pyx)
- [python/pyarrow/array.pxi](python/pyarrow/array.pxi)
- [python/pyarrow/compute.py](python/pyarrow/compute.py)
- [python/pyarrow/dataset.py](python/pyarrow/dataset.py)
- [python/pyarrow/includes/libarrow.pxd](python/pyarrow/includes/libarrow.pxd)
- [python/pyarrow/includes/libarrow_dataset.pxd](python/pyarrow/includes/libarrow_dataset.pxd)
- [python/pyarrow/lib.pxd](python/pyarrow/lib.pxd)
- [python/pyarrow/lib.pyx](python/pyarrow/lib.pyx)
- [python/pyarrow/public-api.pxi](python/pyarrow/public-api.pxi)
- [python/pyarrow/scalar.pxi](python/pyarrow/scalar.pxi)
- [python/pyarrow/src/arrow/python/common.h](python/pyarrow/src/arrow/python/common.h)
- [python/pyarrow/src/arrow/python/helpers.cc](python/pyarrow/src/arrow/python/helpers.cc)
- [python/pyarrow/src/arrow/python/helpers.h](python/pyarrow/src/arrow/python/helpers.h)
- [python/pyarrow/src/arrow/python/inference.cc](python/pyarrow/src/arrow/python/inference.cc)
- [python/pyarrow/src/arrow/python/python_to_arrow.cc](python/pyarrow/src/arrow/python/python_to_arrow.cc)
- [python/pyarrow/table.pxi](python/pyarrow/table.pxi)
- [python/pyarrow/tests/strategies.py](python/pyarrow/tests/strategies.py)
- [python/pyarrow/tests/test_array.py](python/pyarrow/tests/test_array.py)
- [python/pyarrow/tests/test_compute.py](python/pyarrow/tests/test_compute.py)
- [python/pyarrow/tests/test_convert_builtin.py](python/pyarrow/tests/test_convert_builtin.py)
- [python/pyarrow/tests/test_dataset.py](python/pyarrow/tests/test_dataset.py)
- [python/pyarrow/tests/test_extension_type.py](python/pyarrow/tests/test_extension_type.py)
- [python/pyarrow/tests/test_misc.py](python/pyarrow/tests/test_misc.py)
- [python/pyarrow/tests/test_scalars.py](python/pyarrow/tests/test_scalars.py)
- [python/pyarrow/tests/test_table.py](python/pyarrow/tests/test_table.py)
- [python/pyarrow/tests/test_types.py](python/pyarrow/tests/test_types.py)
- [python/pyarrow/types.pxi](python/pyarrow/types.pxi)
- [python/pyarrow/types.py](python/pyarrow/types.py)

</details>



PyArrow is the Python language binding for Apache Arrow, providing a Python interface to the Arrow C++ library. It enables efficient data interchange between Python and Arrow's columnar memory format, with zero-copy reads, pandas integration, and access to the Arrow compute engine and dataset API.

For information about the core C++ implementation that PyArrow wraps, see [Core C++ Implementation](#3). For details on other language bindings, see [Other Language Bindings](#6).

## Architecture Overview

PyArrow is implemented as a Cython extension module that wraps the Arrow C++ library. The binding layer translates between Python objects and C++ types, enabling efficient data manipulation while maintaining a Pythonic API.

**PyArrow Architecture: Python to C++ Bridge**

```mermaid
graph TB
    subgraph "Python Layer"
        PyAPI["Python API<br/>━━━━━━━━━━<br/>pyarrow.array()<br/>pyarrow.table()<br/>pyarrow.compute"]
        PyClasses["Python Extension Types<br/>━━━━━━━━━━<br/>Array, ChunkedArray<br/>Table, RecordBatch<br/>DataType, Schema"]
    end
    
    subgraph "Cython Binding Layer"
        CythonDecl["Cython Declarations<br/>━━━━━━━━━━<br/>libarrow.pxd<br/>CArray, CTable<br/>CDataType, CSchema"]
        CythonImpl["Cython Implementation<br/>━━━━━━━━━━<br/>array.pxi, table.pxi<br/>types.pxi<br/>Wrapper functions"]
    end
    
    subgraph "C++ Arrow Library"
        CppCore["Arrow C++ Core<br/>━━━━━━━━━━<br/>arrow::Array<br/>arrow::Table<br/>arrow::DataType<br/>arrow::compute"]
    end
    
    PyAPI --> PyClasses
    PyClasses --> CythonImpl
    CythonImpl --> CythonDecl
    CythonDecl --> CppCore
```

Sources: [python/pyarrow/includes/libarrow.pxd:1-1502](), [python/pyarrow/array.pxi:1-400](), [python/pyarrow/table.pxi:1-1000](), [python/pyarrow/types.pxi:1-250]()

### Cython Integration

PyArrow uses Cython (`.pyx` and `.pxi` files) to create Python extension types that wrap C++ shared pointers. The key patterns include:

- **Declaration files** (`.pxd`): Define C++ class signatures for Cython
- **Implementation files** (`.pxi`): Implement Python extension types wrapping C++ objects
- **Wrapper functions**: Convert between Python and C++ types (e.g., `pyarrow_wrap_array`, `pyarrow_unwrap_array`)

The primary declaration file is `libarrow.pxd`, which exposes C++ types like `CArray`, `CDataType`, `CTable`, etc. to Cython code.

Sources: [python/pyarrow/includes/libarrow.pxd:119-290](), [python/pyarrow/lib.pxd:1-500]()

## Core Data Structures

PyArrow provides Python wrappers for Arrow's core data structures. Each Python class holds a `shared_ptr` to the underlying C++ object, enabling efficient memory management and zero-copy operations.

**Core Data Structure Hierarchy**

```mermaid
graph TB
    subgraph "Array Types"
        Array["Array<br/>━━━━━━━━━━<br/>class Array(_Weakrefable)<br/>cdef CArray* array<br/>Methods: length(), type<br/>slice(), to_pylist()"]
        ChunkedArray["ChunkedArray<br/>━━━━━━━━━━<br/>class ChunkedArray<br/>cdef CChunkedArray* chunked_array<br/>Properties: chunks, num_chunks<br/>Methods: combine_chunks()"]
    end
    
    subgraph "Tabular Types"
        RecordBatch["RecordBatch<br/>━━━━━━━━━━<br/>class RecordBatch<br/>cdef CRecordBatch* batch<br/>Properties: schema, columns<br/>Methods: to_pandas()"]
        Table["Table<br/>━━━━━━━━━━<br/>class Table<br/>cdef CTable* table<br/>Properties: schema, columns<br/>Methods: to_pandas()<br/>from_pandas()"]
    end
    
    subgraph "Schema Types"
        DataType["DataType<br/>━━━━━━━━━━<br/>class DataType<br/>cdef CDataType* type<br/>Properties: id, num_fields<br/>Methods: field()"]
        Field["Field<br/>━━━━━━━━━━<br/>class Field<br/>cdef CField* field<br/>Properties: name, type<br/>nullable"]
        Schema["Schema<br/>━━━━━━━━━━<br/>class Schema<br/>cdef CSchema* schema<br/>Properties: names, types<br/>Methods: field()"]
    end
    
    ChunkedArray --> Array
    RecordBatch --> Array
    Table --> ChunkedArray
    Table --> Schema
    RecordBatch --> Schema
    Schema --> Field
    Field --> DataType
```

Sources: [python/pyarrow/array.pxi:382-800](), [python/pyarrow/table.pxi:24-890](), [python/pyarrow/types.pxi:209-400]()

### Array

The `Array` class wraps `arrow::Array` from C++. It represents a contiguous, immutable sequence of values of a single type.

Key implementation details:
- Cython class in `array.pxi` with `cdef shared_ptr[CArray] sp_array` member
- Creation via `pa.array()` function which calls `_sequence_to_array` or `_ndarray_to_array`
- Supports slicing, indexing, and conversion to Python lists via `to_pylist()`
- PyCapsule protocol support via `__arrow_c_array__` for zero-copy interchange

Sources: [python/pyarrow/array.pxi:382-700](), [python/pyarrow/array.pxi:129-380]()

### ChunkedArray

The `ChunkedArray` class wraps `arrow::ChunkedArray`, representing a logical array composed of multiple contiguous Array chunks.

Key features:
- Defined in `table.pxi` starting at line 24
- Holds `cdef shared_ptr[CChunkedArray] sp_chunked_array`
- Properties: `chunks` (list of Arrays), `num_chunks`, `type`, `null_count`
- Methods: `combine_chunks()` to flatten into single Array, `slice()`, `getitem()`

Sources: [python/pyarrow/table.pxi:24-890]()

### RecordBatch and Table

Both represent two-dimensional columnar data:
- **RecordBatch**: Contiguous batch with fixed schema (wraps `arrow::RecordBatch`)
- **Table**: Logical table composed of ChunkedArrays (wraps `arrow::Table`)

Tables support operations like:
- `select()`, `filter()`, `sort_by()` for data manipulation
- `to_pandas()` and `from_pandas()` for pandas integration
- `to_batches()` for iteration
- Schema-based column access

Sources: [python/pyarrow/table.pxi:900-2000](), [python/pyarrow/tests/test_table.py:1-300]()

## Type System

PyArrow's type system mirrors Arrow's type hierarchy, with Python classes wrapping C++ DataType instances.

**Type System Class Hierarchy**

```mermaid
graph TB
    DataType["DataType<br/>━━━━━━━━━━<br/>cdef CDataType* type<br/>cdef shared_ptr[CDataType] sp_type"]
    
    subgraph "Primitive Types"
        Int64Type["Int64Type<br/>pa.int64()"]
        Float64Type["Float64Type<br/>pa.float64()"]
        BooleanType["BooleanType<br/>pa.bool_()"]
        StringType["StringType<br/>pa.string()"]
    end
    
    subgraph "Temporal Types"
        TimestampType["TimestampType<br/>━━━━━━━━━━<br/>CTimestampType<br/>unit, timezone"]
        Date32Type["Date32Type<br/>CDate32Type"]
        DurationType["DurationType<br/>CDurationType<br/>unit"]
    end
    
    subgraph "Nested Types"
        ListType["ListType<br/>━━━━━━━━━━<br/>CListType<br/>value_type, value_field"]
        StructType["StructType<br/>━━━━━━━━━━<br/>CStructType<br/>fields[]"]
        MapType["MapType<br/>━━━━━━━━━━<br/>CMapType<br/>key_type, item_type"]
    end
    
    subgraph "Dictionary Type"
        DictionaryType["DictionaryType<br/>━━━━━━━━━━<br/>CDictionaryType<br/>index_type, value_type<br/>ordered"]
    end
    
    DataType --> Int64Type
    DataType --> Float64Type
    DataType --> BooleanType
    DataType --> StringType
    DataType --> TimestampType
    DataType --> Date32Type
    DataType --> DurationType
    DataType --> ListType
    DataType --> StructType
    DataType --> MapType
    DataType --> DictionaryType
```

Sources: [python/pyarrow/types.pxi:209-1500](), [python/pyarrow/includes/libarrow.pxd:120-600]()

### DataType Class

The base `DataType` class is defined in `types.pxi`:

```python
cdef class DataType(_Weakrefable):
    cdef void init(self, const shared_ptr[CDataType]& type)
    cpdef Field field(self, i)
    @property
    def id(self)
    @property  
    def num_fields(self)
```

Factory functions like `pa.int64()`, `pa.string()`, `pa.timestamp()` create type instances. The C++ type enum is exposed as `Type` in Python (e.g., `Type_INT64`, `Type_STRING`).

Sources: [python/pyarrow/types.pxi:209-300](), [python/pyarrow/includes/libarrow.pxd:120-174]()

### Schema and Field

A `Schema` is a collection of `Field` objects, each having a name, type, and nullability:

- **Field**: Wraps `arrow::Field`, defined in `types.pxi`
  - Properties: `name`, `type`, `nullable`, `metadata`
  - Methods: `with_type()`, `with_name()`, `with_nullable()`, `with_metadata()`

- **Schema**: Wraps `arrow::Schema`
  - Properties: `names` (list of field names), `types`, `metadata`
  - Methods: `field(i)`, `get_field_by_name()`, `add_field()`, `remove_field()`

Sources: [python/pyarrow/types.pxi:1200-1600](), [python/pyarrow/includes/libarrow.pxd:530-644]()

## Compute Functions

PyArrow exposes Arrow's compute engine through the `pyarrow.compute` module, providing 300+ vectorized functions for data transformation and analysis.

**Compute Function Architecture**

```mermaid
graph TB
    subgraph "Python API"
        ComputePy["compute.py<br/>━━━━━━━━━━<br/>Exported functions:<br/>add(), multiply(), sum()<br/>filter(), cast()<br/>Generated wrappers"]
        CallFunction["call_function()<br/>━━━━━━━━━━<br/>Main entry point<br/>Dispatches to C++"]
    end
    
    subgraph "Cython Layer"
        ComputePyx["_compute.pyx<br/>━━━━━━━━━━<br/>Function class<br/>ScalarFunction<br/>VectorFunction<br/>ScalarAggregateFunction"]
        FunctionRegistry["FunctionRegistry<br/>━━━━━━━━━━<br/>GetFunctionRegistry()<br/>GetFunction(name)"]
    end
    
    subgraph "Options Classes"
        FunctionOptions["FunctionOptions<br/>━━━━━━━━━━<br/>CastOptions<br/>FilterOptions<br/>ScalarAggregateOptions<br/>etc."]
    end
    
    subgraph "C++ Compute Layer"
        CppCallFunction["arrow::compute::CallFunction<br/>━━━━━━━━━━<br/>ExecContext<br/>Kernel selection<br/>Execution"]
        CppRegistry["CFunctionRegistry<br/>━━━━━━━━━━<br/>Kernel registry<br/>300+ functions"]
    end
    
    ComputePy --> CallFunction
    CallFunction --> ComputePyx
    ComputePyx --> FunctionRegistry
    ComputePyx --> FunctionOptions
    FunctionRegistry --> CppRegistry
    ComputePyx --> CppCallFunction
```

Sources: [python/pyarrow/compute.py:1-800](), [python/pyarrow/_compute.pyx:1-3000]()

### Function Invocation

Compute functions can be invoked in multiple ways:

1. **Via `call_function()`**: Direct function name lookup
   ```python
   result = pa.compute.call_function("add", [array1, array2])
   ```

2. **Via generated wrappers**: Pythonic functions with type checking
   ```python
   result = pc.add(array1, array2)
   result = pc.sum(array, options=pc.ScalarAggregateOptions(skip_nulls=False))
   ```

3. **Via method syntax**: Convenience methods on Array/ChunkedArray
   ```python
   result = array.sum()
   result = array.cast(pa.int32())
   ```

The implementation in `_compute.pyx` wraps C++ function classes:
- `Function`: Base class wrapping `arrow::compute::Function`
- `ScalarFunction`: Element-wise operations
- `VectorFunction`: Vector operations (e.g., `unique`, `sort_indices`)
- `ScalarAggregateFunction`: Aggregations (e.g., `sum`, `mean`, `min_max`)
- `HashAggregateFunction`: Grouped aggregations (not directly exposed)

Sources: [python/pyarrow/_compute.pyx:43-200](), [python/pyarrow/compute.py:90-250]()

### Function Options

Many compute functions accept options to control their behavior. Option classes are defined in `_compute.pyx` and exposed in `compute.py`:

| Option Class | Purpose | Example Parameters |
|--------------|---------|-------------------|
| `CastOptions` | Type casting behavior | `to_type`, `safe`, `allow_int_overflow` |
| `FilterOptions` | Null handling in filter | `null_selection_behavior` |
| `ScalarAggregateOptions` | Aggregation behavior | `skip_nulls`, `min_count` |
| `SortOptions` | Sorting parameters | `sort_keys`, `null_placement` |
| `RoundOptions` | Rounding mode | `ndigits`, `round_mode` |

Options can be passed as:
- Option class instances: `options=pc.CastOptions(safe=False)`
- Dictionaries: `options={'safe': False}`
- Keyword arguments: `safe=False`

Sources: [python/pyarrow/_compute.pyx:700-1500](), [python/pyarrow/compute.py:30-90](), [python/pyarrow/tests/test_compute.py:140-240]()

## Dataset API

The Dataset API enables querying data split across multiple files with partitioning support, predicate pushdown, and schema evolution.

**Dataset System Architecture**

```mermaid
graph TB
    subgraph "Python Dataset API"
        DatasetPy["dataset.py<br/>━━━━━━━━━━<br/>Helper functions:<br/>dataset(), write_dataset()"]
        DatasetClass["Dataset<br/>━━━━━━━━━━<br/>class Dataset<br/>Methods: scanner()<br/>to_table(), head()"]
        ScannerClass["Scanner<br/>━━━━━━━━━━<br/>class Scanner<br/>to_table(), to_batches()<br/>count_rows()"]
    end
    
    subgraph "Cython Dataset Layer"
        DatasetPyx["_dataset.pyx<br/>━━━━━━━━━━<br/>cdef class Dataset<br/>cdef CDataset* dataset<br/>cdef shared_ptr[CDataset] wrapped"]
        FileSystemDataset["FileSystemDataset<br/>━━━━━━━━━━<br/>cdef CFileSystemDataset<br/>Properties: files, format<br/>partition_expression"]
        Fragment["Fragment<br/>━━━━━━━━━━<br/>ParquetFileFragment<br/>IpcFileFragment<br/>CsvFileFragment"]
    end
    
    subgraph "Dataset Components"
        FileFormat["FileFormat<br/>━━━━━━━━━━<br/>ParquetFileFormat<br/>IpcFileFormat<br/>CsvFileFormat"]
        Partitioning["Partitioning<br/>━━━━━━━━━━<br/>DirectoryPartitioning<br/>HivePartitioning"]
        ScannerBuilder["ScannerBuilder<br/>━━━━━━━━━━<br/>Filter, projection<br/>batch_size"]
    end
    
    DatasetPy --> DatasetClass
    DatasetClass --> DatasetPyx
    DatasetPyx --> FileSystemDataset
    FileSystemDataset --> Fragment
    FileSystemDataset --> FileFormat
    FileSystemDataset --> Partitioning
    DatasetClass --> ScannerClass
    ScannerClass --> ScannerBuilder
```

Sources: [python/pyarrow/_dataset.pyx:162-600](), [python/pyarrow/dataset.py:1-1000]()

### Dataset Class

The `Dataset` class (in `_dataset.pyx`) wraps `arrow::dataset::Dataset`:

```python
cdef class Dataset(_Weakrefable):
    cdef shared_ptr[CDataset] wrapped
    cdef CDataset* dataset
    
    def scanner(self, columns=None, filter=None, batch_size=131072, ...):
        # Creates Scanner for querying
    
    def get_fragments(self, Expression filter=None):
        # Returns iterator over fragments
    
    def to_table(self, **kwargs):
        # Convenience: scanner().to_table()
```

Concrete implementations:
- `FileSystemDataset`: Multi-file dataset with partitioning
- `UnionDataset`: Union of multiple datasets
- `InMemoryDataset`: Dataset from in-memory table

Sources: [python/pyarrow/_dataset.pyx:162-400]()

### Scanner

The `Scanner` executes queries against a dataset:

```python
cdef class Scanner(_Weakrefable):
    cdef shared_ptr[CScanner] wrapped
    cdef CScanner* scanner
    
    def to_table(self):
        # Materialize full result
    
    def to_batches(self):
        # Iterator over RecordBatch
    
    def count_rows(self):
        # Count without materializing
```

Scanner configuration (via `ScannerBuilder`):
- **Projection**: Column selection or computed columns
- **Filter**: Predicate for row filtering
- **Batch size**: Control memory usage
- **Fragment/batch readahead**: Parallel I/O tuning

Sources: [python/pyarrow/_dataset.pyx:1200-1600](), [python/pyarrow/tests/test_dataset.py:286-428]()

### File Formats and Partitioning

**File Formats**:
- `ParquetFileFormat`: Parquet files with row group filtering
- `IpcFileFormat`: Arrow IPC/Feather files
- `CsvFileFormat`: CSV with configurable parsing

**Partitioning Schemes**:
- `DirectoryPartitioning`: Path segments map to partition columns
- `HivePartitioning`: Hive-style `key=value` path structure
- `PartitioningFactory`: Auto-detect partitioning from file paths

Example usage:
```python
import pyarrow.dataset as ds
dataset = ds.dataset(
    "s3://bucket/data",
    format="parquet",
    partitioning=ds.HivePartitioning(pa.schema([("year", pa.int32())]))
)
```

Sources: [python/pyarrow/_dataset.pyx:600-1200](), [python/pyarrow/tests/test_dataset.py:336-500]()

## Filesystem Integration

PyArrow provides filesystem abstractions for local and cloud storage, integrated with the Dataset API for transparent data access.

**Filesystem Architecture**

```mermaid
graph TB
    subgraph "Python Filesystem API"
        FSClasses["Filesystem Classes<br/>━━━━━━━━━━<br/>LocalFileSystem<br/>S3FileSystem<br/>AzureFileSystem<br/>GcsFileSystem<br/>PyFileSystem"]
    end
    
    subgraph "Cython Layer"
        FSCython["_fs.pyx<br/>━━━━━━━━━━<br/>cdef class FileSystem<br/>cdef shared_ptr[CFileSystem]<br/>Methods: open_input_file()<br/>open_output_stream()"]
    end
    
    subgraph "C++ Filesystem Layer"
        CppFS["arrow::fs::FileSystem<br/>━━━━━━━━━━<br/>Virtual interface<br/>GetFileInfo(), OpenInputStream()"]
        LocalFS["LocalFileSystem"]
        S3FS["S3FileSystem<br/>AWS SDK integration"]
        AzureFS["AzureFileSystem<br/>Azure SDK integration"]
    end
    
    subgraph "Dataset Integration"
        FileSource["FileSource<br/>━━━━━━━━━━<br/>Path, Buffer, or File<br/>Filesystem reference"]
        DatasetFS["FileSystemDataset<br/>Uses FileSystem<br/>for file access"]
    end
    
    FSClasses --> FSCython
    FSCython --> CppFS
    CppFS --> LocalFS
    CppFS --> S3FS
    CppFS --> AzureFS
    DatasetFS --> FSCython
    DatasetFS --> FileSource
```

Sources: [python/pyarrow/includes/libarrow.pxd:1100-1300](), [python/pyarrow/_dataset.pyx:104-141]()

### Filesystem Classes

Key filesystem implementations:

- **LocalFileSystem**: Native OS filesystem access
- **S3FileSystem**: AWS S3 with authentication and configuration
- **AzureFileSystem**: Azure Blob Storage
- **GcsFileSystem**: Google Cloud Storage (via fsspec or native)
- **PyFileSystem**: Python-based filesystem (wraps fsspec)

Configuration example:
```python
from pyarrow import fs

# S3 with credentials
s3 = fs.S3FileSystem(
    access_key='...', 
    secret_key='...',
    region='us-east-1'
)

# Use with dataset
dataset = ds.dataset('bucket/data', filesystem=s3, format='parquet')
```

Sources: [python/pyarrow/tests/test_dataset.py:45-217]()

## Pandas Interoperability

PyArrow provides efficient conversion between Arrow and pandas DataFrames, with support for zero-copy scenarios and Arrow-backed pandas extension types.

**Pandas Conversion Path**

```mermaid
graph LR
    subgraph "Pandas Side"
        DataFrame["pandas.DataFrame<br/>━━━━━━━━━━<br/>Column-oriented<br/>NumPy arrays"]
        ExtArray["ArrowExtensionArray<br/>━━━━━━━━━━<br/>pandas ExtensionArray<br/>backed by Arrow"]
    end
    
    subgraph "PyArrow Side"
        Table["pa.Table<br/>━━━━━━━━━━<br/>ChunkedArray columns"]
        Array["pa.Array"]
    end
    
    subgraph "Conversion Functions"
        ToPandas["to_pandas()<br/>━━━━━━━━━━<br/>Arrow → pandas<br/>Options: strings_to_categorical<br/>zero_copy_only"]
        FromPandas["from_pandas()<br/>━━━━━━━━━━<br/>pandas → Arrow<br/>preserve_index<br/>safe casting"]
    end
    
    DataFrame -->|from_pandas| FromPandas
    FromPandas --> Table
    Table -->|to_pandas| ToPandas
    ToPandas --> DataFrame
    ExtArray -.->|Zero-copy| Array
```

Sources: [python/pyarrow/table.pxi:490-548](), [python/pyarrow/tests/test_array.py:287-316]()

### Conversion Methods

**Arrow to pandas**:
```python
# Table to DataFrame
table = pa.table({'a': [1, 2, 3], 'b': ['x', 'y', 'z']})
df = table.to_pandas()

# With options
df = table.to_pandas(
    strings_to_categorical=True,
    zero_copy_only=False,
    self_destruct=False
)
```

**pandas to Arrow**:
```python
# DataFrame to Table
df = pd.DataFrame({'a': [1, 2, 3], 'b': ['x', 'y', 'z']})
table = pa.Table.from_pandas(df)

# With schema
schema = pa.schema([('a', pa.int32()), ('b', pa.string())])
table = pa.Table.from_pandas(df, schema=schema)
```

### Zero-Copy Scenarios

Zero-copy conversion is possible when:
- Numeric types match (e.g., `int64` → `int64`)
- No null values (or pandas 1.0+ nullable types)
- Data is contiguous in memory
- No type conversions needed

The `zero_copy_only=True` option enforces this, raising an error if copying would be required.

Sources: [python/pyarrow/array.pxi:494-563](), [python/pyarrow/tests/test_array.py:178-276]()

## Memory Management

PyArrow uses reference-counted shared pointers to manage C++ objects, with Python objects holding references to prevent premature deallocation.

Key patterns:
- Each Python extension type (Array, Table, etc.) holds a `shared_ptr[C...]` member
- Wrapping functions (`pyarrow_wrap_*`) create Python objects from C++ shared_ptr
- Unwrapping functions (`pyarrow_unwrap_*`) extract C++ shared_ptr from Python objects
- Buffers use `arrow::Buffer` with custom allocators (default, jemalloc, mimalloc)

Memory pools can be specified for allocations:
```python
pool = pa.default_memory_pool()
# or pa.system_memory_pool(), pa.jemalloc_memory_pool()

arr = pa.array([1, 2, 3], memory_pool=pool)
total_allocated = pa.total_allocated_bytes()
```

Sources: [python/pyarrow/includes/libarrow.pxd:352-448](), [python/pyarrow/tests/test_array.py:40-53]()

## PyCapsule Protocol (C Data Interface)

PyArrow implements the Arrow C Data Interface via PyCapsule protocol, enabling zero-copy data exchange with other Arrow implementations without serialization.

Methods:
- `__arrow_c_array__()`: Export Array as PyCapsule
- `__arrow_c_schema__()`: Export DataType/Schema as PyCapsule  
- `Array._import_from_c_capsule()`: Import from PyCapsule
- `__arrow_c_stream__()`: Export streaming data (Table, RecordBatchReader)

This enables interoperability with:
- DuckDB
- Polars  
- ADBC drivers
- R arrow package
- Other C Data Interface consumers

Sources: [python/pyarrow/array.pxi:256-280](), [python/pyarrow/types.pxi:120-158]()

---

