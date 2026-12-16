<!-- source: DeepWiki mcp.deepwiki.com · repo man-group/ArcticDB · page 9 Development Tools · fetched 2026-11-12 -->

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/arcticdb/codec/python_bindings.cpp](cpp/arcticdb/codec/python_bindings.cpp)
- [cpp/arcticdb/log/log.cpp](cpp/arcticdb/log/log.cpp)
- [cpp/arcticdb/processing/unsorted_aggregation.cpp](cpp/arcticdb/processing/unsorted_aggregation.cpp)
- [cpp/arcticdb/toolbox/library_tool.cpp](cpp/arcticdb/toolbox/library_tool.cpp)
- [cpp/arcticdb/toolbox/library_tool.hpp](cpp/arcticdb/toolbox/library_tool.hpp)
- [cpp/arcticdb/toolbox/python_bindings.cpp](cpp/arcticdb/toolbox/python_bindings.cpp)
- [cpp/arcticdb/util/error_code.hpp](cpp/arcticdb/util/error_code.hpp)
- [cpp/arcticdb/util/name_validation.cpp](cpp/arcticdb/util/name_validation.cpp)
- [cpp/arcticdb/util/name_validation.hpp](cpp/arcticdb/util/name_validation.hpp)
- [docs/mkdocs/docs/error_messages.md](docs/mkdocs/docs/error_messages.md)
- [python/arcticdb/toolbox/library_tool.py](python/arcticdb/toolbox/library_tool.py)
- [python/tests/integration/toolbox/test_library_tool.py](python/tests/integration/toolbox/test_library_tool.py)
- [python/tests/unit/arcticdb/version_store/test_unicode.py](python/tests/unit/arcticdb/version_store/test_unicode.py)

</details>



This document covers ArcticDB's development and debugging utilities, including low-level data access tools, error handling systems, and diagnostic utilities. These tools are primarily intended for debugging, testing, and advanced library management operations.

For information about the main Python API, see [Python Interface](#5). For testing infrastructure, see [Testing Framework](#8.1).

## LibraryTool - Low-Level Data Access

The `LibraryTool` provides direct access to ArcticDB's internal data structures and storage keys, enabling debugging and advanced data manipulation operations.

### Core Functionality

```mermaid
graph TB
    subgraph "LibraryTool Interface"
        PythonTool["LibraryTool<br/>(Python)"]
        CppTool["LibraryTool<br/>(C++)"]
    end
    
    subgraph "Key Operations"
        FindKeys["find_keys()"]
        ReadSegment["read_to_segment()"]
        ReadDataframe["read_to_dataframe()"]
        WriteSegment["write()"]
        RemoveKey["remove()"]
    end
    
    subgraph "Storage Access"
        Store["Store"]
        AsyncStore["AsyncStore"]
        VersionEngine["LocalVersionedEngine"]
    end
    
    subgraph "Data Inspection"
        ReadDescriptor["read_descriptor()"]
        ReadTimeseries["read_timeseries_descriptor()"]
        KeyExists["key_exists()"]
        CountKeys["count_keys()"]
    end
    
    PythonTool --> CppTool
    CppTool --> FindKeys
    CppTool --> ReadSegment
    CppTool --> WriteSegment
    CppTool --> RemoveKey
    CppTool --> ReadDescriptor
    CppTool --> ReadTimeseries
    CppTool --> KeyExists
    CppTool --> CountKeys
    
    FindKeys --> Store
    ReadSegment --> Store
    WriteSegment --> Store
    RemoveKey --> Store
    ReadDescriptor --> AsyncStore
    
    Store --> VersionEngine
    AsyncStore --> VersionEngine
```

**LibraryTool Key Operations and Storage Access**

The `LibraryTool` class provides both C++ and Python interfaces for low-level operations. The C++ implementation resides in [cpp/arcticdb/toolbox/library_tool.hpp:33-80]() and [cpp/arcticdb/toolbox/library_tool.cpp:28-169](), while the Python wrapper extends functionality in [python/arcticdb/toolbox/library_tool.py:34-204]().

**Key Management Operations:**

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `find_keys(KeyType)` | Find all keys of a specific type | `std::vector<VariantKey>` |
| `find_keys_for_id(KeyType, StreamId)` | Find keys for a specific symbol | `std::vector<VariantKey>` |
| `count_keys(KeyType)` | Count keys of a specific type | `int` |
| `key_exists(VariantKey)` | Check if a key exists | `bool` |
| `batch_key_exists(std::vector<VariantKey>)` | Batch key existence check | `std::vector<bool>` |

**Data Access Operations:**

| Method | Purpose | Description |
|--------|---------|-------------|
| `read_to_segment(VariantKey)` | Read raw segment data | Returns `Segment` for low-level access |
| `read_to_dataframe(VariantKey)` | Read as DataFrame | Converts segment to pandas DataFrame |
| `read_descriptor(VariantKey)` | Read stream descriptor | Returns field metadata |
| `read_timeseries_descriptor(VariantKey)` | Read timeseries descriptor | Returns DataFrame column information |

Sources: [cpp/arcticdb/toolbox/library_tool.hpp:33-80](), [cpp/arcticdb/toolbox/library_tool.cpp:28-169](), [python/arcticdb/toolbox/library_tool.py:34-204]()

### Advanced Data Manipulation

The LibraryTool provides specialized methods for handling incomplete data and debugging storage issues:

```mermaid
graph LR
    subgraph "Incomplete Data Management"
        AppendData["append_incomplete()"]
        OverwriteAppend["overwrite_append_data()"]
        UpdateColumnType["update_append_data_column_type()"]
    end
    
    subgraph "Segment Operations"
        ReadSegmentMem["read_to_segment_in_memory()"]
        SegmentToDF["segment_in_memory_to_dataframe()"]
        OverwriteSegment["overwrite_segment_in_memory()"]
    end
    
    subgraph "Storage Keys"
        AppendRef["APPEND_REF"]
        AppendData2["APPEND_DATA"]
        TableData["TABLE_DATA"]
        TableIndex["TABLE_INDEX"]
    end
    
    AppendData --> AppendRef
    OverwriteAppend --> AppendData2
    UpdateColumnType --> AppendData2
    ReadSegmentMem --> TableData
    ReadSegmentMem --> TableIndex
    SegmentToDF --> ReadSegmentMem
    OverwriteSegment --> ReadSegmentMem
```

**Advanced LibraryTool Operations**

**Incomplete Data Operations:**
- `append_incomplete(symbol, df)` - Adds data to the incomplete segment chain
- `update_append_data_column_type(key, column, type)` - Changes column types in append data
- `overwrite_append_data_with_dataframe(key, df)` - Replaces append data with new DataFrame

**Segment-Level Operations:**
- `read_to_segment_in_memory(key)` - Returns `SegmentInMemory` for direct manipulation
- `segment_in_memory_to_dataframe(segment)` - Converts segments to DataFrames
- `overwrite_segment_in_memory(key, segment)` - Replaces segment data

Sources: [python/arcticdb/toolbox/library_tool.py:177-204](), [python/tests/integration/toolbox/test_library_tool.py:252-365]()

## Error Handling System

ArcticDB implements a comprehensive categorized error system for precise error classification and handling:

```mermaid
graph TD
    subgraph "Error Categories"
        Internal["INTERNAL<br/>1xxx"]
        Normalization["NORMALIZATION<br/>2xxx"]
        MissingData["MISSING_DATA<br/>3xxx"]
        Schema["SCHEMA<br/>4xxx"]
        Storage["STORAGE<br/>5xxx"]
        Sorting["SORTING<br/>6xxx"]
        UserInput["USER_INPUT<br/>7xxx"]
        Compatibility["COMPATIBILITY<br/>8xxx"]
        Codec["CODEC<br/>9xxx"]
    end
    
    subgraph "Exception Hierarchy"
        ArcticException["ArcticException"]
        CategoryExceptions["ArcticCategorizedException<T>"]
        SpecificExceptions["ArcticSpecificException<T>"]
    end
    
    subgraph "Error Infrastructure"
        ErrorCode["ErrorCode enum"]
        ErrorCodeData["ErrorCodeData"]
        ThrowError["throw_error<T>()"]
    end
    
    Internal --> CategoryExceptions
    Normalization --> CategoryExceptions
    MissingData --> CategoryExceptions
    Schema --> CategoryExceptions
    Storage --> CategoryExceptions
    Sorting --> CategoryExceptions
    UserInput --> CategoryExceptions
    Compatibility --> CategoryExceptions
    Codec --> CategoryExceptions
    
    CategoryExceptions --> SpecificExceptions
    ArcticException --> CategoryExceptions
    
    ErrorCode --> ErrorCodeData
    ErrorCodeData --> ThrowError
    ThrowError --> SpecificExceptions
```

**ArcticDB Error Classification System**

### Error Categories and Codes

The error system categorizes failures into logical groups with specific numeric ranges:

| Category | Range | Purpose | Example Errors |
|----------|-------|---------|----------------|
| `INTERNAL` | 1000-1999 | Internal system failures | `E_ASSERTION_FAILURE`, `E_RUNTIME_ERROR` |
| `NORMALIZATION` | 2000-2999 | Data conversion issues | `E_INCOMPATIBLE_OBJECTS`, `E_WRONG_SHAPE` |
| `MISSING_DATA` | 3000-3999 | Data not found | `E_NO_SUCH_VERSION`, `E_NO_SYMBOL_DATA` |
| `SCHEMA` | 4000-4999 | Schema violations | `E_DESCRIPTOR_MISMATCH`, `E_COLUMN_DOESNT_EXIST` |
| `STORAGE` | 5000-5999 | Storage backend errors | `E_KEY_NOT_FOUND`, `E_LMDB_MAP_FULL` |
| `SORTING` | 6000-6999 | Data ordering issues | `E_UNSORTED_DATA` |
| `USER_INPUT` | 7000-7999 | Invalid user input | `E_INVALID_CHAR_IN_NAME`, `E_NAME_TOO_LONG` |
| `COMPATIBILITY` | 8000-8999 | Version compatibility | `E_UNRECOGNISED_COLUMN_STATS_VERSION` |
| `CODEC` | 9000-9999 | Encoding/decoding failures | `E_DECODE_ERROR`, `E_LZ4_ENCODING` |

### Exception Hierarchy

```cpp
// Template-based exception system
template<ErrorCategory error_category>
struct ArcticCategorizedException : public ArcticException;

template<ErrorCode specific_code>
struct ArcticSpecificException : public ArcticCategorizedException<get_error_category(specific_code)>;

// Convenience aliases
using StorageException = ArcticCategorizedException<ErrorCategory::STORAGE>;
using NoSuchVersionException = ArcticSpecificException<ErrorCode::E_NO_SUCH_VERSION>;
```

Sources: [cpp/arcticdb/util/error_code.hpp:18-278](), [docs/mkdocs/docs/error_messages.md:8-185]()

## Name Validation System

ArcticDB enforces naming constraints for symbols and libraries to ensure compatibility across different storage backends:

```mermaid
graph TD
    subgraph "Validation Functions"
        VerifySymbol["verify_symbol_key()"]
        VerifySnapshot["verify_snapshot_id()"]
        VerifyLibrary["verify_library_path()"]
        VerifyLibraryWrite["verify_library_path_on_write()"]
    end
    
    subgraph "Validation Rules"
        CharacterRange["ASCII 32-126"]
        UnsupportedChars["No *, <, >"]
        LengthLimit["Max 255 characters"]
        EmptyCheck["Non-empty strings"]
        PrefixSuffix["No invalid prefixes/suffixes"]
    end
    
    subgraph "Storage Compatibility"
        S3Rules["S3: No *, <, >"]
        LMDBRules["LMDB: No leading /"]
        MongoRules["Mongo: No leading /"]
        GeneralRules["General: ASCII printable"]
    end
    
    VerifySymbol --> CharacterRange
    VerifySymbol --> UnsupportedChars
    VerifySymbol --> LengthLimit
    VerifySymbol --> EmptyCheck
    
    VerifyLibrary --> PrefixSuffix
    VerifyLibraryWrite --> S3Rules
    
    S3Rules --> UnsupportedChars
    LMDBRules --> PrefixSuffix
    MongoRules --> PrefixSuffix
    GeneralRules --> CharacterRange
```

**Name Validation Rules and Storage Backend Compatibility**

### Validation Rules

| Constraint | Rule | Error Code |
|------------|------|------------|
| Character Set | ASCII 32-126 only | `E_INVALID_CHAR_IN_NAME` |
| Length | Maximum 255 characters | `E_NAME_TOO_LONG` |
| Empty Names | Must be non-empty | `E_EMPTY_NAME` |
| S3 Characters | No `*`, `<`, `>` characters | `E_INVALID_CHAR_IN_NAME` |
| Path Separators | No leading `/` for LMDB/Mongo | `E_INVALID_CHAR_IN_NAME` |

### Bypass Mechanism

The validation can be bypassed for backward compatibility:

```cpp
// Environment variable to disable strict checking
if (ConfigsMap::instance()->get_int("VersionStore.NoStrictSymbolCheck")) {
    // Skip validation for legacy symbol names
}
```

Sources: [cpp/arcticdb/util/name_validation.cpp:16-168](), [cpp/arcticdb/util/name_validation.hpp:17-41]()

## Storage and Migration Tools

### StorageMover

The `StorageMover` class provides utilities for migrating data between different storage backends:

```mermaid
graph LR
    subgraph "Storage Migration"
        SourceLib["Source Library"]
        TargetLib["Target Library"]
        StorageMover["StorageMover"]
    end
    
    subgraph "Migration Operations"
        GetKeys["get_all_source_keys()"]
        IncrementalCopy["incremental_copy()"]
        WriteKeys["write_keys_from_source_to_target()"]
        CloneSymbol["clone_all_keys_for_symbol()"]
    end
    
    subgraph "S3 Tools"
        S3Tool["S3StorageTool"]
        ListBucket["list_bucket()"]
        DeleteBucket["delete_bucket()"]
        GetObject["get_object()"]
        SetObject["write_object()"]
    end
    
    SourceLib --> StorageMover
    TargetLib --> StorageMover
    StorageMover --> GetKeys
    StorageMover --> IncrementalCopy
    StorageMover --> WriteKeys
    StorageMover --> CloneSymbol
    
    S3Tool --> ListBucket
    S3Tool --> DeleteBucket
    S3Tool --> GetObject
    S3Tool --> SetObject
```

**Storage Migration and S3 Management Tools**

### Key Migration Methods

| Method | Purpose |
|--------|---------|
| `get_all_source_keys()` | Retrieve all keys from source storage |
| `get_keys_in_source_only()` | Find keys missing in target |
| `incremental_copy()` | Copy only new/changed keys |
| `write_keys_from_source_to_target()` | Bulk key transfer |
| `clone_all_keys_for_symbol()` | Copy all data for a specific symbol |

### S3StorageTool

Provides direct S3 operations for bucket management and debugging:

```cpp
// S3 tool configuration
S3StorageTool tool(bucket_name, credential_name, credential_key, endpoint);
tool.list_bucket();     // List all objects
tool.delete_bucket();   // Clear bucket contents
tool.get_object(key);   // Retrieve specific object
tool.set_object(key, data); // Write object data
```

Sources: [cpp/arcticdb/toolbox/python_bindings.cpp:92-141]()

## Query Statistics and Monitoring

ArcticDB includes a query statistics system for performance monitoring and debugging:

```mermaid
graph TD
    subgraph "Query Stats API"
        Enable["query_stats.enable()"]
        Disable["query_stats.disable()"]
        Reset["query_stats.reset_stats()"]
        GetStats["query_stats.get_stats()"]
        IsEnabled["query_stats.is_enabled()"]
    end
    
    subgraph "Statistics Collection"
        QueryStats["QueryStats singleton"]
        StatsData["Performance metrics"]
        ThreadSafe["Thread-safe collection"]
    end
    
    subgraph "Usage Pattern"
        EnableStats["1. Enable collection"]
        RunQueries["2. Execute operations"]
        CollectStats["3. Retrieve statistics"]
        ResetStats["4. Reset for next test"]
    end
    
    Enable --> QueryStats
    Disable --> QueryStats
    Reset --> QueryStats
    GetStats --> StatsData
    IsEnabled --> QueryStats
    
    QueryStats --> ThreadSafe
    ThreadSafe --> StatsData
    
    EnableStats --> RunQueries
    RunQueries --> CollectStats
    CollectStats --> ResetStats
```

**Query Statistics Collection System**

### Statistics API

The query statistics system provides a singleton interface for collecting performance data:

```python
# Enable statistics collection
arcticdb_ext.tools.query_stats.enable()

# Check if enabled
if arcticdb_ext.tools.query_stats.is_enabled():
    # Perform operations
    lib.read("symbol")
    
    # Retrieve collected statistics
    stats = arcticdb_ext.tools.query_stats.get_stats()
    
    # Reset for next measurement
    arcticdb_ext.tools.query_stats.reset_stats()
```

Sources: [cpp/arcticdb/toolbox/python_bindings.cpp:153-170]()

## Python Integration

The development tools are exposed through comprehensive Python bindings that provide access to both high-level convenience functions and low-level C++ functionality:

```mermaid
graph TD
    subgraph "Python Module Structure"
        ToolsModule["arcticdb_ext.tools"]
        LibraryToolPy["LibraryTool (Python)"]
        LibraryToolCpp["LibraryTool (C++)"]
        QueryStatsModule["query_stats submodule"]
    end
    
    subgraph "Binding Layer"
        PyBind11["pybind11 bindings"]
        DataConversion["Python ↔ C++ conversion"]
        MemoryManagement["Memory management"]
    end
    
    subgraph "Utility Functions"
        MemUsage["print_mem_usage()"]
        EnvInspect["inspect_env_variable()"]
        LibConfig["read_unaltered_lib_cfg()"]
    end
    
    ToolsModule --> LibraryToolPy
    LibraryToolPy --> LibraryToolCpp
    ToolsModule --> QueryStatsModule
    
    LibraryToolCpp --> PyBind11
    QueryStatsModule --> PyBind11
    PyBind11 --> DataConversion
    PyBind11 --> MemoryManagement
    
    ToolsModule --> MemUsage
    ToolsModule --> EnvInspect
    ToolsModule --> LibConfig
```

**Python Bindings Architecture for Development Tools**

### Python Enhancement Layer

The Python wrapper extends the C++ `LibraryTool` with convenience methods:

```python
class LibraryTool(LibraryToolImpl):
    def read_to_dataframe(self, key: VariantKey) -> pd.DataFrame:
        """Convert segment to DataFrame with string handling."""
        return self.segment_in_memory_to_dataframe(
            self.read_to_segment_in_memory(key)
        )
    
    def dataframe_to_keys(self, df: pd.DataFrame, id: Union[str, int], 
                         filter_key_type: Optional[KeyType] = None) -> List[AtomKey]:
        """Convert DataFrame rows to AtomKey objects."""
        # Implementation converts each row to an AtomKey
```

### Integration with Version Store

The LibraryTool integrates closely with the version store for normalization operations:

```python
def normalize_dataframe_with_nvs_defaults(self, df: pd.DataFrame):
    """Normalize DataFrame using version store defaults."""
    write_options = self._nvs._lib_cfg.lib_desc.version.write_options
    dynamic_schema = resolve_defaults("dynamic_schema", write_options, False)
    dynamic_strings = self._nvs._resolve_dynamic_strings({})
    return normalize_dataframe(df, dynamic_schema=dynamic_schema, 
                             dynamic_strings=dynamic_strings)
```

Sources: [python/arcticdb/toolbox/library_tool.py:164-176](), [cpp/arcticdb/toolbox/python_bindings.cpp:24-171]()

---

