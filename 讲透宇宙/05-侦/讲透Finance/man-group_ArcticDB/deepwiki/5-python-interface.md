<!-- source: DeepWiki mcp.deepwiki.com · repo man-group/ArcticDB · page 5 Python Interface · fetched 2026-11-12 -->

# Python Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/arcticdb/python/python_module.cpp](cpp/arcticdb/python/python_module.cpp)
- [cpp/arcticdb/storage/failure_simulation.cpp](cpp/arcticdb/storage/failure_simulation.cpp)
- [cpp/arcticdb/storage/failure_simulation.hpp](cpp/arcticdb/storage/failure_simulation.hpp)
- [cpp/arcticdb/storage/python_bindings.cpp](cpp/arcticdb/storage/python_bindings.cpp)
- [cpp/arcticdb/storage/storage_override.hpp](cpp/arcticdb/storage/storage_override.hpp)
- [cpp/arcticdb/util/configs_map.cpp](cpp/arcticdb/util/configs_map.cpp)
- [cpp/arcticdb/util/configs_map.hpp](cpp/arcticdb/util/configs_map.hpp)
- [cpp/arcticdb/util/storage_lock.hpp](cpp/arcticdb/util/storage_lock.hpp)
- [cpp/arcticdb/util/test/test_storage_lock.cpp](cpp/arcticdb/util/test/test_storage_lock.cpp)
- [cpp/proto/arcticc/pb2/storage.proto](cpp/proto/arcticc/pb2/storage.proto)
- [python/arcticdb/adapters/arctic_library_adapter.py](python/arcticdb/adapters/arctic_library_adapter.py)
- [python/arcticdb/adapters/azure_library_adapter.py](python/arcticdb/adapters/azure_library_adapter.py)
- [python/arcticdb/adapters/in_memory_library_adapter.py](python/arcticdb/adapters/in_memory_library_adapter.py)
- [python/arcticdb/adapters/lmdb_library_adapter.py](python/arcticdb/adapters/lmdb_library_adapter.py)
- [python/arcticdb/adapters/mongo_library_adapter.py](python/arcticdb/adapters/mongo_library_adapter.py)
- [python/arcticdb/adapters/s3_library_adapter.py](python/arcticdb/adapters/s3_library_adapter.py)
- [python/arcticdb/arctic.py](python/arcticdb/arctic.py)
- [python/tests/scripts/test_update_storage.py](python/tests/scripts/test_update_storage.py)
- [python/tests/stress/arcticdb/version_store/test_stress_multicolumn.py](python/tests/stress/arcticdb/version_store/test_stress_multicolumn.py)

</details>



The Python Interface is the primary way users interact with ArcticDB's core functionality. It provides a Pythonic API that allows users to connect to storage backends, manage libraries, and perform data operations like reading, writing, and querying DataFrames. This document describes the architecture, components, and interactions within the Python layer of ArcticDB.

For information about specific Library operations, see [Library Class](#3.2). For details about the storage system that the Python interface communicates with, see [Storage System](#4).

## Architecture Overview

The Python Interface serves as a bridge between users and ArcticDB's C++ core functionality. It provides classes for storage connections, library management, and data operations while abstracting away the underlying complexity.

```mermaid
graph TD
    User["User Code"] --> Arctic["Arctic Class"]
    Arctic --> LibAdapter["Library Adapters"]
    Arctic --> LibMgr["Library Manager"]
    LibAdapter --> Storage["Storage Backends"]
    LibMgr --> Library["Library Class"]
    Library --> NVS["NativeVersionStore"]
    NVS --> CppCore["C++ Core"]
    CppCore --> Storage
    
    classDef userCode fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef pythonLayer fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef cppLayer fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef storageLayer fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class User userCode;
    class Arctic,LibAdapter,LibMgr,Library pythonLayer;
    class NVS,CppCore cppLayer;
    class Storage storageLayer;
```

Sources: [python/arcticdb/arctic.py:30-326](), [cpp/arcticdb/storage/python_bindings.cpp:109-398]()

## Core Components

### Arctic Class

The `Arctic` class serves as the main entry point to ArcticDB. It manages library creation, retrieval, and deletion, and establishes the connection to the specified storage backend.

```mermaid
classDiagram
    class Arctic {
        +__init__(uri, encoding_version)
        +get_library(name, create_if_missing, library_options)
        +create_library(name, library_options, enterprise_library_options)
        +delete_library(name)
        +has_library(name)
        +list_libraries()
        +get_uri()
        +modify_library_option(library, option, option_value)
        -_library_adapter
        -_library_manager
        -_uri
        -_encoding_version
    }
    
    class LibraryManager {
        +get_library()
        +write_library_config()
        +list_libraries()
        +has_library()
        +remove_library_config()
    }
    
    class ArcticLibraryAdapter {
        <<abstract>>
        +supports_uri()
        +add_library_to_env()
        +get_library_config()
        +get_storage_override()
    }
    
    Arctic *-- LibraryManager : has
    Arctic *-- ArcticLibraryAdapter : has
    
    ArcticLibraryAdapter <|-- S3LibraryAdapter
    ArcticLibraryAdapter <|-- AzureLibraryAdapter
    ArcticLibraryAdapter <|-- LMDBLibraryAdapter
    ArcticLibraryAdapter <|-- MongoLibraryAdapter
    ArcticLibraryAdapter <|-- InMemoryLibraryAdapter
    ArcticLibraryAdapter <|-- GCPXMLLibraryAdapter
```

The `Arctic` class is initialized with a URI that specifies the storage backend and connection parameters. It selects the appropriate adapter based on the URI scheme.

```python
# Example initialization
arctic = Arctic('s3://endpoint:bucket?region=us-east-1')
```

Key methods include:

- `get_library()`: Retrieves a library by name, optionally creating it if missing
- `create_library()`: Creates a new library
- `delete_library()`: Removes a library and its data
- `list_libraries()`: Returns all available libraries
- `modify_library_option()`: Changes configuration options for a library

Sources: [python/arcticdb/arctic.py:30-326]()

### Library Adapters

Library adapters translate between the generic ArcticDB interface and specific storage backend implementations. The adapters follow a common interface defined by the `ArcticLibraryAdapter` abstract base class.

| Adapter | URI Scheme | Purpose |
|---------|------------|---------|
| S3LibraryAdapter | s3:// or s3s:// | AWS S3 and compatible stores |
| AzureLibraryAdapter | azure:// | Azure Blob Storage |
| LMDBLibraryAdapter | lmdb:// | Local disk storage |
| MongoLibraryAdapter | mongodb:// | MongoDB storage |
| InMemoryLibraryAdapter | mem:// | In-memory storage (for testing) |
| GCPXMLLibraryAdapter | Not explicitly shown | Google Cloud Storage |

Each adapter is responsible for:

1. Parsing connection URIs
2. Configuring storage settings
3. Managing library configs in storage
4. Providing storage overrides for operations

Sources: [python/arcticdb/adapters/arctic_library_adapter.py:49-105](), [python/arcticdb/adapters/s3_library_adapter.py:68-310](), [python/arcticdb/adapters/lmdb_library_adapter.py:101-173](), [python/arcticdb/adapters/azure_library_adapter.py:37-161](), [python/arcticdb/adapters/mongo_library_adapter.py:27-67](), [python/arcticdb/adapters/in_memory_library_adapter.py:18-52]()

### Python Extensions

The Python Extensions component provides the bridge between Python and ArcticDB's C++ core through pybind11 bindings. The main module `arcticdb_ext` is defined in the C++ codebase and exposes various submodules and functionality.

#### Module Structure

The `arcticdb_ext` module is organized into several submodules:

| Submodule | Purpose | Key Classes |
|-----------|---------|-------------|
| storage | Storage system bindings | LibraryManager, StorageOverride, Library |
| version_store | Version store operations | NativeVersionStore bindings |
| exceptions | Exception hierarchy | ArcticException, StorageException, UserInputException |
| log | Logging configuration | LogLevel, LoggerId configuration |
| async | Asynchronous operations | Task scheduler bindings |
| codec | Data encoding/decoding | Compression and encoding utilities |

#### Exception Handling

The Python extensions provide a comprehensive exception hierarchy that maps C++ exceptions to Python:

```mermaid
classDiagram
    class ArcticException {
        <<base>>
    }
    class InternalException {
    }
    class StorageException {
    }
    class UserInputException {
    }
    class LMDBMapFullException {
    }
    class SchemaException {
    }
    class NormalizationException {
    }
    
    ArcticException <|-- InternalException
    ArcticException <|-- StorageException
    ArcticException <|-- UserInputException
    StorageException <|-- LMDBMapFullException
    ArcticException <|-- SchemaException
    ArcticException <|-- NormalizationException
```

#### Type Handler System

The extensions register type handlers for converting between Python and C++ types, supporting various output formats and data types including pandas DataFrames, numpy arrays, and Arrow data.

Sources: [cpp/arcticdb/python/python_module.cpp:321-384](), [cpp/arcticdb/python/python_module.cpp:195-262](), [cpp/arcticdb/python/python_module.cpp:307-319]()

### Library Manager

The `LibraryManager` class is the C++ component responsible for handling library configurations and instances. It's exposed to Python through bindings and is used by the `Arctic` class to manage libraries.

Key responsibilities:

1. Storing and retrieving library configurations
2. Creating library instances
3. Tracking open libraries
4. Managing library options

Sources: [cpp/arcticdb/storage/library_manager.cpp:83-271](), [cpp/arcticdb/storage/library_manager.hpp:35-75](), [cpp/arcticdb/storage/python_bindings.cpp:322-375]()

## Data Flow

Data flows through the ArcticDB Python Interface in distinct patterns for read and write operations.

### Write Flow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant LC as "Library"
    participant NVS as "NativeVersionStore"
    participant Norm as "Normalizer"
    participant LVE as "LocalVersionedEngine"
    participant VM as "VersionMap"
    participant AS as "AsyncStore"
    participant Store as "Storage Backend"
    
    User->>LC: write(symbol, data)
    LC->>NVS: write(symbol, data)
    NVS->>Norm: normalize(data)
    Norm-->>NVS: normalized_data
    NVS->>LVE: write(symbol, normalized_data)
    LVE->>VM: write_version()
    VM->>AS: write(keys, segments)
    AS->>Store: write_batch(data)
    Store-->>AS: confirm
    AS-->>VM: confirm
    VM-->>LVE: confirm
    LVE-->>NVS: confirm
    NVS-->>LC: version_info
    LC-->>User: version_info
```

Sources: [python/arcticdb/arctic.py:168-217](), [cpp/arcticdb/storage/python_bindings.cpp:322-375]()

### Read Flow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant LC as "Library"
    participant NVS as "NativeVersionStore"
    participant VM as "VersionMap"
    participant AS as "AsyncStore"
    participant Store as "Storage Backend"
    participant Norm as "Normalizer"
    
    User->>LC: read(symbol, as_of)
    LC->>NVS: read(symbol, as_of)
    NVS->>VM: get_version(symbol, as_of)
    VM-->>NVS: version_info
    NVS->>AS: read(keys)
    AS->>Store: read_batch(keys)
    Store-->>AS: segments
    AS-->>NVS: segments
    NVS->>Norm: denormalize(segments)
    Norm-->>NVS: dataframe
    NVS-->>LC: dataframe
    LC-->>User: dataframe
```

Sources: [python/arcticdb/arctic.py:115-167](), [cpp/arcticdb/storage/python_bindings.cpp:322-375]()

## Python-C++ Bridge

The Python Interface interacts with the C++ core through several bridging components.

```mermaid
graph TD
    subgraph "Python Layer"
        Arctic["Arctic Class"]
        Lib["Library Class"]
        NVS["NativeVersionStore"]
    end
    
    subgraph "Bridge Components"
        Bindings["Python Bindings"]
        LibMgr["LibraryManager"]
        PBUtil["Protobuf Utilities"]
    end
    
    subgraph "C++ Core"
        Library["Library (C++)"]
        AsyncStore["AsyncStore"]
        VersionMap["VersionMap"]
        Storage["Storage Implementations"]
    end
    
    Arctic --> NVS
    Lib --> NVS
    NVS --> Bindings
    Bindings --> LibMgr
    Bindings --> Library
    LibMgr --> Library
    Library --> AsyncStore
    Library --> VersionMap
    AsyncStore --> Storage
```

The key bridging components include:

1. **arcticdb_ext Module**: The main Python extension module created via pybind11
2. **NativeVersionStore**: The Python class that directly interfaces with C++ version store operations
3. **LibraryManager**: C++ class exposed to Python for managing library configurations and instances
4. **Storage Bindings**: Classes like `StorageOverride`, `S3Override`, `AzureOverride` for storage configuration
5. **Exception Translation**: Automatic translation between C++ and Python exceptions
6. **Type Handlers**: Registration system for converting between Python and C++ data types

Sources: [cpp/arcticdb/python/python_module.cpp:321-384](), [cpp/arcticdb/storage/python_bindings.cpp:109-398]()

## Storage Backend Configuration

The Python Interface supports multiple storage backends through a URI-based configuration. The URI format varies by backend:

| Storage Type | URI Format | Example |
|--------------|------------|---------|
| S3 | s3[s]://endpoint:bucket?options | s3://s3.amazonaws.com:mybucket?region=us-east-1&aws_auth=true |
| Azure | azure://connection_string | azure://BlobEndpoint=https://example.blob.core.windows.net;Container=container;SharedAccessSignature=sig |
| LMDB | lmdb://path?options | lmdb:///tmp/arcticdb?map_size=2GB |
| MongoDB | mongodb://connection_string | mongodb://localhost:27017/database |
| In-memory | mem:// | mem:// |

The URI is parsed by the appropriate adapter based on its scheme. Each adapter extracts relevant configuration parameters and uses them to configure the underlying storage.

Sources: [python/arcticdb/adapters/s3_library_adapter.py:68-310](), [python/arcticdb/adapters/azure_library_adapter.py:37-161](), [python/arcticdb/adapters/lmdb_library_adapter.py:101-174](), [python/arcticdb/adapters/mongo_library_adapter.py:27-68](), [python/arcticdb/adapters/in_memory_library_adapter.py:18-52]()

## Common Usage Patterns

Using the ArcticDB Python Interface typically follows these steps:

1. **Initialize an Arctic instance**:
   ```python
   import arcticdb as adb
   ac = adb.Arctic('s3://endpoint:bucket')
   ```

2. **Create or get a library**:
   ```python
   # Create a new library
   ac.create_library('mylib')
   # Or get existing (or create if missing)
   lib = ac.get_library('mylib', create_if_missing=True)
   ```

3. **Write data**:
   ```python
   import pandas as pd
   df = pd.DataFrame(...)
   lib.write('mysymbol', df)
   ```

4. **Read data**:
   ```python
   # Read latest version
   result = lib.read('mysymbol')
   # Read with filtering
   result = lib.read('mysymbol', date_range=(start_date, end_date), columns=['col1', 'col2'])
   ```

5. **Update or append data**:
   ```python
   # Update specific timespan
   lib.update('mysymbol', new_df)
   # Append to timeseries
   lib.append('mysymbol', append_df)
   ```

Sources: [python/arcticdb/arctic.py:49-326]()

## Summary

The Python Interface provides a user-friendly API for interacting with ArcticDB. It consists of several key components:

1. The `Arctic` class for managing storage connections and libraries
2. Library adapters for different storage backends
3. The `Library` class for data operations
4. Integration with the C++ core through NativeVersionStore and Python bindings

These components work together to provide a seamless experience for storing, retrieving, and manipulating large DataFrames backed by various storage technologies.

---

