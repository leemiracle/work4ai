<!-- source: DeepWiki mcp.deepwiki.com · repo apache/arrow · page 5 R Package · fetched 2026-11-19 -->

# R Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/scripts/PKGBUILD](ci/scripts/PKGBUILD)
- [ci/scripts/r_windows_build.sh](ci/scripts/r_windows_build.sh)
- [cpp/cmake_modules/FindThriftAlt.cmake](cpp/cmake_modules/FindThriftAlt.cmake)
- [dev/release/01-prepare-test.rb](dev/release/01-prepare-test.rb)
- [dev/release/01-prepare.sh](dev/release/01-prepare.sh)
- [dev/release/post-01-tag.sh](dev/release/post-01-tag.sh)
- [dev/release/post-02-upload.sh](dev/release/post-02-upload.sh)
- [dev/release/post-04-website.sh](dev/release/post-04-website.sh)
- [dev/release/test-helper.rb](dev/release/test-helper.rb)
- [dev/release/utils-prepare.sh](dev/release/utils-prepare.sh)
- [dev/release/utils-update-docs-versions.py](dev/release/utils-update-docs-versions.py)
- [docs/source/_static/versions.json](docs/source/_static/versions.json)
- [r/DESCRIPTION](r/DESCRIPTION)
- [r/NAMESPACE](r/NAMESPACE)
- [r/NEWS.md](r/NEWS.md)
- [r/R/arrow-package.R](r/R/arrow-package.R)
- [r/R/arrowExports.R](r/R/arrowExports.R)
- [r/R/dataset-scan.R](r/R/dataset-scan.R)
- [r/R/dataset-write.R](r/R/dataset-write.R)
- [r/R/dplyr.R](r/R/dplyr.R)
- [r/R/query-engine.R](r/R/query-engine.R)
- [r/configure.win](r/configure.win)
- [r/man/Scanner.Rd](r/man/Scanner.Rd)
- [r/man/write_dataset.Rd](r/man/write_dataset.Rd)
- [r/man/write_delim_dataset.Rd](r/man/write_delim_dataset.Rd)
- [r/pkgdown/assets/versions.html](r/pkgdown/assets/versions.html)
- [r/pkgdown/assets/versions.json](r/pkgdown/assets/versions.json)
- [r/src/Makevars.in](r/src/Makevars.in)
- [r/src/Makevars.ucrt](r/src/Makevars.ucrt)
- [r/src/arrowExports.cpp](r/src/arrowExports.cpp)
- [r/src/compute-exec.cpp](r/src/compute-exec.cpp)
- [r/src/dataset.cpp](r/src/dataset.cpp)
- [r/tests/testthat/test-compressed.R](r/tests/testthat/test-compressed.R)
- [r/tests/testthat/test-dataset-write.R](r/tests/testthat/test-dataset-write.R)
- [r/tests/testthat/test-dataset.R](r/tests/testthat/test-dataset.R)

</details>



The Arrow R package provides an interface to the Arrow C++ library, enabling efficient columnar data processing in R. The package is structured as a standard R package with C++ integration via the cpp11 package, R6 object wrappers around C++ classes, and deep integration with the dplyr ecosystem.

## Package Structure and Installation

### Package Organization

The R package follows standard R package conventions with additional complexity for C++ integration:

Directory Structure:
- `r/R/` - R source code, including R6 class definitions and dplyr methods
- `r/src/` - C++ source code for bindings to Arrow C++
- `r/inst/include/` - Header files for C++ integration
- `r/tools/` - Build-time scripts (e.g., `nixlibs.R` for fetching Arrow C++)
- `r/configure` and `r/configure.win` - Platform-specific configuration scripts
- `r/tests/testthat/` - Test suite
- `r/vignettes/` - Long-form documentation

Sources: [r/DESCRIPTION:1-154](), [r/configure.win:1-200]()

### Build Configuration

Title: R Package Build Process

```mermaid
graph TD
    Install["R CMD INSTALL"] --> Configure["configure / configure.win"]
    Configure --> PkgConfig["pkg-config search"]
    Configure --> Download["Download prebuilt libarrow"]
    Configure --> Bundled["Build from bundled source"]
    
    PkgConfig -->|found| LinkSystem["Link to system libarrow"]
    PkgConfig -->|not found| Download
    Download -->|success| LinkBinary["Link to downloaded binary"]
    Download -->|failure| Bundled
    
    LinkSystem --> Makevars["Generate Makevars"]
    LinkBinary --> Makevars
    Bundled --> Makevars
    
    Makevars --> Compile["Compile C++ code"]
    Compile --> Link["Link shared library"]
    Link --> Package["arrow.so / arrow.dll"]
```

Sources: [r/configure.win:1-200](), [ci/scripts/PKGBUILD:1-150]()

The configuration process:

1. **configure / configure.win** scripts detect or obtain Arrow C++ library
2. Platform-specific detection:
   - Linux/macOS: Uses `pkg-config` to find system Arrow installation
   - Windows: Uses prebuilt binaries from rwinlib or Apache nightly builds
   - All platforms: Can download prebuilt binaries via `tools/nixlibs.R`
3. Environment variables control build behavior:
   - `ARROW_HOME` - Path to custom Arrow C++ installation
   - `LIBARROW_BINARY` - Control binary downloads (true/false)
   - `ARROW_USE_PKG_CONFIG` - Enable/disable pkg-config usage
   - `FORCE_BUNDLED_BUILD` - Force source build
   - `ARROW_R_DEV` - Enable development mode

Sources: [r/configure.win:20-200](), [ci/scripts/PKGBUILD:56-150]()

### Installation Methods

| Method | Description | Use Case |
|--------|-------------|----------|
| `install.packages("arrow")` | Install from CRAN | Standard installation, gets prebuilt binaries on Windows/macOS |
| Build from source | Requires C++20 compiler | Custom builds, development, or unsupported platforms |
| Nightly builds | Install from `https://nightlies.apache.org/arrow/r/` | Testing latest features |

System Requirements:
- C++20 compiler (as of version 23.0.0)
- CMake >= 3.26 for full source builds
- On Linux: libcurl and openssl for AWS S3 support

Sources: [r/NEWS.md:29-44](), [r/DESCRIPTION:31-32]()

## C++ Integration Layer

### cpp11 Binding Mechanism

The R package uses the cpp11 package (not Rcpp) for C++/R interfacing. The binding layer consists of:

Title: C++ to R Binding Architecture

```mermaid
graph LR
    R_Function["R Function Call"] --> arrowExports_R["arrowExports.R wrapper"]
    arrowExports_R --> _Call[".Call()"]
    _Call --> arrowExports_cpp["arrowExports.cpp bridge"]
    arrowExports_cpp --> Arrow_CPP["Arrow C++ function"]
    Arrow_CPP --> CPP_Object["std::shared_ptr<ArrowObject>"]
    CPP_Object --> External_Ptr["R external pointer"]
    External_Ptr --> R_Object["R6 object with ptr field"]
```

Sources: [r/src/arrowExports.cpp:1-100](), [r/R/arrowExports.R:1-100]()

The integration consists of:

1. **arrowExports.cpp** - Generated C++ file containing bridge functions
   - Functions follow pattern: `_arrow_FunctionName(SEXP args...)`
   - Use `BEGIN_CPP11` and `END_CPP11` macros for exception handling
   - Convert R SEXP objects to C++ types using `arrow::r::Input<T>::type`
   - Return values converted via `cpp11::as_sexp()`

2. **arrowExports.R** - Generated R wrappers
   - Each C++ function gets an R wrapper calling `.Call()`
   - Example: `Array__Slice1 <- function(array, offset) { .Call('_arrow_Array__Slice1', array, offset) }`

3. **Code generation** - `data-raw/codegen.R` generates both files from C++ source annotations

Sources: [r/src/arrowExports.cpp:1-700](), [r/R/arrowExports.R:1-700]()

### Memory Management

Memory is managed through shared pointers and external pointers:

- C++ objects are wrapped in `std::shared_ptr<T>`
- These are converted to R external pointers (SEXP type EXTPTRSXP)
- R6 objects store external pointers in `$ptr` field
- Reference counting: Both R and C++ maintain references
- Garbage collection: R finalizers clean up when R object is GC'd

Key C++ helper functions:
- `gc_memory_pool()` - Returns Arrow memory pool for GC-managed allocations
- `r_vec_size` - Type alias for R vector sizes
- `ValueOrStop()` - Convert Arrow Result<T> to value or stop with error

Sources: [r/src/arrowExports.cpp:427-433](), [r/R/arrow-package.R:121-170]()

## Core Data Structures

### R6 Class Hierarchy

The R package uses R6 classes to wrap Arrow C++ objects. All classes inherit from `ArrowObject`:

Title: Arrow R6 Class Hierarchy

```mermaid
classDiagram
    class ArrowObject {
        +pointer() ExternalPtr
        +.$ptr ExternalPtr
        +print()
        +invalidate()
    }
    
    class Schema {
        +field(i) Field
        +names character
        +WithMetadata(metadata) Schema
        +.$schema Schema
    }
    
    class Field {
        +.$name character
        +.$type DataType
        +.$nullable logical
    }
    
    class DataType {
        +.$id integer
        +ToString() character
        +Equals(other) logical
    }
    
    class Array {
        +.$type DataType
        +.$length integer
        +.$null_count integer
        +Slice(offset, length) Array
        +as_vector() vector
        +cast(target_type) Array
        +View(type) Array
    }
    
    class ChunkedArray {
        +.$type DataType
        +.$num_chunks integer
        +chunk(i) Array
        +chunks() list
        +as_vector() vector
    }
    
    class RecordBatch {
        +.$schema Schema
        +.$num_rows double
        +.$num_columns integer
        +column(i) Array
        +to_data_frame() data.frame
    }
    
    class Table {
        +.$schema Schema
        +.$num_rows double
        +.$num_columns integer
        +column(i) ChunkedArray
        +to_data_frame() data.frame
    }
    
    class RecordBatchReader {
        +.$schema Schema
        +read_next_batch() RecordBatch
        +read_table() Table
    }
    
    ArrowObject <|-- Schema
    ArrowObject <|-- Field
    ArrowObject <|-- DataType
    ArrowObject <|-- Array
    ArrowObject <|-- ChunkedArray
    ArrowObject <|-- RecordBatch
    ArrowObject <|-- Table
    ArrowObject <|-- RecordBatchReader
    
    Schema *-- Field
    Field *-- DataType
    Array *-- DataType
    ChunkedArray *-- Array
    RecordBatch *-- Schema
    Table *-- Schema
```

Sources: [r/NAMESPACE:3-184](), [r/R/arrowExports.R:31-213]()

### Array and ChunkedArray

`Array` represents a contiguous sequence of values of a single type. Key C++ bindings:

- `Array__Slice1(array, offset)` - Slice from offset to end
- `Array__Slice2(array, offset, length)` - Slice with length
- `Array__IsNull(x, i)` - Check if element i is null
- `Array__type(x)` - Get DataType
- `Array__as_vector(array)` - Convert to R vector

`ChunkedArray` is a sequence of `Array` objects of the same type:

- `ChunkedArray__chunk(chunked_array, i)` - Get i-th chunk
- `ChunkedArray__chunks(chunked_array)` - Get all chunks
- `ChunkedArray__from_list(chunks, s_type)` - Create from list of Arrays

Sources: [r/R/arrowExports.R:31-405](), [r/src/arrowExports.cpp:68-425]()

### RecordBatch and Table

`RecordBatch` is a collection of equal-length `Array` objects with a `Schema`:

- `RecordBatch__to_dataframe(batch, use_threads)` - Convert to R data.frame
- `RecordBatch__cast(batch, schema, options)` - Cast to new schema
- Supports `$num_rows`, `$schema`, `$column(i)` methods

`Table` is a collection of equal-length `ChunkedArray` objects:

- `Table__to_dataframe(table, use_threads)` - Convert to R data.frame
- `Table__cast(table, schema, options)` - Cast to new schema
- `Table__from_ExecPlanReader(reader)` - Create from execution plan

Sources: [r/R/arrowExports.R:207-213](), [r/src/compute-exec.cpp:200-207]()

### Data Type System

Arrow data types are represented by `DataType` R6 objects. Constructor functions:

| R Function | Arrow Type | C++ Type |
|------------|------------|----------|
| `int8()`, `int16()`, `int32()`, `int64()` | Integer types | Int8Type, Int16Type, Int32Type, Int64Type |
| `uint8()`, `uint16()`, `uint32()`, `uint64()` | Unsigned integer | UInt8Type, etc. |
| `float32()`, `float64()` | Floating point | FloatType, DoubleType |
| `boolean()` | Boolean | BooleanType |
| `utf8()`, `large_utf8()` | String | StringType, LargeStringType |
| `binary()`, `large_binary()` | Binary | BinaryType, LargeBinaryType |
| `timestamp(unit, timezone)` | Timestamp | TimestampType |
| `date32()`, `date64()` | Date | Date32Type, Date64Type |
| `time32(unit)`, `time64(unit)` | Time | Time32Type, Time64Type |
| `list_of(type)` | List | ListType |
| `struct(...)` | Struct | StructType |
| `dictionary(index_type, value_type)` | Dictionary | DictionaryType |

Sources: [r/NAMESPACE:298-426]()

## Key Features

### Data Type System

The package provides constructors for all Arrow data types:

- Integer types: `int8()`, `int16()`, `int32()`, `int64()`
- Floating point: `float16()`, `float32()`, `float64()`
- Boolean: `boolean()`
- String: `utf8()`, `large_utf8()`
- Binary: `binary()`, `large_binary()`
- Temporal: `date32()`, `date64()`, `timestamp()`, `time32()`, `time64()`
- Nested: `list_of()`, `struct()`, `map_of()`
- Dictionary: `dictionary()`

These functions create `DataType` objects that can be used to define schemas and control type conversions.

### Data Import/Export

The package provides efficient functions for reading and writing data in various formats:

| Format | Read Functions | Write Functions |
|--------|---------------|----------------|
| Parquet | `read_parquet()` | `write_parquet()` |
| Feather/IPC | `read_feather()`, `read_ipc_file()`, `read_ipc_stream()` | `write_feather()`, `write_ipc_file()`, `write_ipc_stream()` |
| CSV | `read_csv_arrow()`, `read_csv2_arrow()`, `read_tsv_arrow()`, `read_delim_arrow()` | `write_csv_arrow()` |
| JSON | `read_json_arrow()` | - |

These functions use Arrow's native readers and writers, which are often faster than their R counterparts, especially for large datasets.

Sources: [r/NAMESPACE](), [r/NEWS.md]()

### Dataset API

The Dataset API provides a powerful way to work with potentially large, multi-file datasets:

```mermaid
graph TD
    DS["open_dataset()"] --> FSDs["FileSystemDataset"]
    FSDs --> Scanner["Scanner"]
    Scanner --> RBReader["RecordBatchReader"]
    RBReader --> RB["RecordBatch"]
    RB --> DF["data.frame/tibble"]
    
    DS --> Query["arrow_dplyr_query"]
    Query --> Scanner
    
    subgraph "Dataset Operations"
        Filter["filter()"]
        Select["select()"]
        Project["project()"]
        Aggregate["group_by() + summarize()"]
        
        Filter --> Query
        Select --> Query
        Project --> Query
        Aggregate --> Query
    end
```

Key functions:
- `open_dataset()`: Create a Dataset from a directory of files
- `open_csv_dataset()`, `open_tsv_dataset()`, `open_delim_dataset()`: Create a Dataset from CSV/TSV/delimited files  
- `write_dataset()`: Write a Dataset to a directory, with optional partitioning

Sources: [r/R/dataset.R](), [r/R/dataset-scan.R](), [r/tests/testthat/test-dataset.R]()

### dplyr Integration

One of the most powerful features of the R package is its comprehensive integration with dplyr. This allows users to write familiar dplyr syntax that executes efficiently within Arrow:

```mermaid
graph TD
    User["dplyr Code"] --> ADQ["arrow_dplyr_query Object"]
    ADQ --> Plan["Execution Plan"]
    Plan --> AceroExec["Acero Execution"]
    AceroExec --> Result["R Data Frame"]
    
    subgraph "Query Components"
        selected_columns["selected_columns"]
        filtered_rows["filtered_rows"]
        group_by_vars["group_by_vars"]
        arrange_vars["arrange_vars"]
        aggregations["aggregations"]
        joins["joins"]
        
        selected_columns --> ADQ
        filtered_rows --> ADQ
        group_by_vars --> ADQ
        arrange_vars --> ADQ
        aggregations --> ADQ
        joins --> ADQ
    end
```

Supported dplyr verbs include:
- `filter()`, `select()`, `mutate()`, `transmute()`
- `arrange()`, `group_by()`, `summarize()`
- `left_join()`, `right_join()`, `inner_join()`, `full_join()`
- `union()`, `union_all()`
- `distinct()`, `count()`, `tally()`
- Various slice operations (`slice_head()`, `slice_tail()`, etc.)

The integration is implemented through a special `arrow_dplyr_query` class that tracks the query state. Computation is deferred until the data is needed via a call like `collect()`.

Sources: [r/R/dplyr.R](), [r/R/arrow-package.R:37-107](), [r/R/query-engine.R]()

### Compute Functions

The package provides R wrappers around Arrow's compute functions for efficient data processing within Arrow:

- Mathematical operations: arithmetic, rounding, etc.
- String operations: substring, matching, case conversion
- Temporal operations: date/time extraction and manipulation
- Aggregations: sum, mean, min, max, etc.
- Boolean operations: logical comparisons and combinations

Users can also register custom scalar functions with `register_scalar_function()`.

Sources: [r/src/compute.cpp](), [r/R/compute.R]()

## Installation

The R Arrow package can be installed from CRAN:

```r
install.packages("arrow")
```

On Windows and macOS, this installs pre-compiled binaries with the Arrow C++ library included. On Linux, the installation process is more complex:

1. It tries to find an existing Arrow C++ library on the system
2. If not found, it either downloads a pre-built binary or builds from source
3. Building from source requires a C++17 compiler and various system dependencies

Environment variables can control the installation process:
- `ARROW_HOME`: Path to a custom Arrow C++ installation
- `LIBARROW_BINARY`: Control binary downloads
- `FORCE_BUNDLED_BUILD`: Force building Arrow C++ from source

Sources: [r/configure](), [r/tools/nixlibs.R](), [r/vignettes/install.Rmd]()

## Integration with R Ecosystem

The R Arrow package tightly integrates with the R ecosystem:

- **dplyr**: Maps dplyr operations to efficient Arrow computations
- **tibble**: Tables are converted to tibbles for a modern data frame experience
- **vctrs**: Used for type handling and vector behavior
- **lubridate**: Time-related computations supported in dplyr expressions

This integration allows Arrow to be used seamlessly within existing R workflows, enabling gradual adoption without requiring full rewrites of code.

## Usage Examples

### Basic Table Operations

```r
library(arrow)

# Create an Arrow Table from a data frame
tbl <- arrow_table(mtcars)

# Access Table properties
tbl$num_rows
tbl$schema
tbl$column_names

# Convert back to R data frame
df <- as.data.frame(tbl)
```

### Working with Datasets

```r
library(arrow)
library(dplyr)

# Open a dataset of Parquet files
ds <- open_dataset("path/to/dataset")

# Perform operations with dplyr
result <- ds %>%
  filter(year > 2010) %>%
  select(id, value, region) %>%
  group_by(region) %>%
  summarize(avg_value = mean(value)) %>%
  arrange(desc(avg_value)) %>%
  collect() # Executes the query and returns an R data frame
```

### File I/O

```r
library(arrow)

# Write data to Parquet
write_parquet(mtcars, "mtcars.parquet")

# Read Parquet file
cars <- read_parquet("mtcars.parquet")

# Write partitioned dataset
write_dataset(
  diamonds, 
  "diamonds_dataset",
  partitioning = c("cut", "color"),
  format = "parquet"
)
```

Sources: [r/NEWS.md](), [r/README.md]()

## Conclusion

The Arrow R package provides a powerful bridge between R and the Arrow ecosystem. It combines the ease of use of R's data manipulation syntax (especially through dplyr) with the performance benefits of Arrow's columnar memory format and computational engine. This enables R users to efficiently work with larger-than-memory datasets while maintaining a familiar workflow.

---

