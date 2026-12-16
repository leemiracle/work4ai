<!-- source: DeepWiki mcp.deepwiki.com · repo kedro-org/kedro · page 2 Data Management: I/O and DataCatalog · fetched 2026-11-19 -->

# Data Management: I/O and DataCatalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RELEASE.md](RELEASE.md)
- [kedro/io/__init__.py](kedro/io/__init__.py)
- [kedro/io/core.py](kedro/io/core.py)
- [kedro/io/data_catalog.py](kedro/io/data_catalog.py)
- [tests/io/test_core.py](tests/io/test_core.py)
- [tests/io/test_data_catalog.py](tests/io/test_data_catalog.py)

</details>



## Purpose and Scope

This page covers Kedro's data management system, which provides a unified interface for loading, saving, and managing datasets across various storage backends and formats. The system is built around the `DataCatalog` class that serves as a centralized registry for datasets, and the `AbstractDataset` base class that defines the interface for all dataset implementations.

This documentation focuses on the core I/O architecture, catalog functionality, and dataset management. For specific dataset implementations, see [Dataset Types and Implementations](#2.1). For guidance on creating custom datasets, see [Creating Custom Datasets](#2.2). For CLI operations, see [Data Catalog Commands](#2.3). For advanced configuration patterns, see [Configuration Resolution and Patterns](#2.4).

## System Architecture Overview

The data management system consists of several key components that work together to provide a flexible and extensible data access layer:

```mermaid
graph TB
    subgraph "DataCatalog Core"
        DC["DataCatalog"]
        LD["_LazyDataset"]
        CCR["CatalogConfigResolver"]
    end
    
    subgraph "Dataset Layer"
        AD["AbstractDataset"]
        AVD["AbstractVersionedDataset"] 
        MD["MemoryDataset"]
        CD["CachedDataset"]
        SDA["SharedMemoryDataset"]
    end
    
    subgraph "Configuration"
        YAML["catalog.yml"]
        CREDS["credentials.yml"]
        PATTERNS["Factory Patterns"]
    end
    
    subgraph "External Systems"
        FS["File Systems"]
        DB["Databases"]
        CLOUD["Cloud Storage"]
        API["APIs"]
    end
    
    DC --> LD
    DC --> CCR
    LD --> AD
    AD --> AVD
    AD --> MD
    AD --> CD
    AD --> SDA
    
    CCR --> YAML
    CCR --> CREDS
    CCR --> PATTERNS
    
    AD --> FS
    AD --> DB
    AD --> CLOUD
    AD --> API
    
    DC -.->|"dict-like access"| USER["User Code"]
    DC -.->|"load/save"| USER
```

Sources: [kedro/io/data_catalog.py:162-300](), [kedro/io/core.py:108-149](), [kedro/io/catalog_config_resolver.py]()

## DataCatalog Core Functionality

The `DataCatalog` class serves as the central hub for dataset management, implementing the `CatalogProtocol` interface and providing both programmatic and dict-like access to datasets.

### Key Capabilities

The `DataCatalog` provides several core capabilities:

| Capability | Description | Key Methods |
|------------|-------------|-------------|
| **Dataset Registry** | Centralized storage and retrieval of dataset instances | `__getitem__`, `__setitem__`, `get` |
| **Lazy Loading** | Deferred dataset instantiation until first access | `_LazyDataset`, `materialize` |
| **Pattern Matching** | Dynamic dataset creation via factory patterns | `CatalogConfigResolver.resolve_pattern` |
| **Dict Interface** | Python dictionary-like access patterns | `keys()`, `values()`, `items()`, `__contains__` |
| **Versioning** | Load and save version management | `load_versions`, `save_version` |
| **Configuration** | YAML-based dataset definitions | `from_config`, `to_config` |

### Dataset Lifecycle in DataCatalog

```mermaid
sequenceDiagram
    participant User
    participant DataCatalog as "DataCatalog"
    participant LazyDataset as "_LazyDataset"
    participant AbstractDataset as "AbstractDataset"
    participant Storage as "Storage Backend"
    
    User->>DataCatalog: catalog["dataset_name"]
    DataCatalog->>DataCatalog: Check _datasets cache
    
    alt Dataset not materialized
        DataCatalog->>LazyDataset: Check _lazy_datasets
        LazyDataset->>AbstractDataset: materialize()
        AbstractDataset->>AbstractDataset: from_config()
        DataCatalog->>DataCatalog: Cache in _datasets
    end
    
    DataCatalog->>User: Return dataset instance
    User->>AbstractDataset: load() or save(data)
    AbstractDataset->>Storage: Read/Write operations
    Storage->>AbstractDataset: Data or confirmation
    AbstractDataset->>User: Return data or None
```

Sources: [kedro/io/data_catalog.py:459-487](), [kedro/io/data_catalog.py:38-160](), [kedro/io/data_catalog.py:555-606]()

## AbstractDataset Base Class

The `AbstractDataset` class defines the contract that all dataset implementations must follow, providing a consistent interface for data operations across different storage backends.

### Core Abstract Methods

Every dataset implementation must provide these methods:

```python
# Required abstract methods from AbstractDataset
def load(self) -> Any:
    """Load data from the dataset source"""
    
def save(self, data: Any) -> None:
    """Save data to the dataset destination"""
    
def _describe(self) -> dict[str, Any]:
    """Return dataset configuration for string representation"""
```

### Built-in Functionality

The base class provides several built-in capabilities:

| Feature | Implementation | Location |
|---------|----------------|----------|
| **Error Handling** | Wraps load/save methods with consistent error handling | `_load_wrapper`, `_save_wrapper` |
| **Logging** | Automatic debug logging for load/save operations | [kedro/io/core.py:273-288]() |
| **Existence Checking** | Optional `exists()` method with fallback behavior | `exists()`, `_exists()` |
| **Resource Management** | Optional `release()` method for cleanup operations | `release()`, `_release()` |
| **String Representation** | Pretty-printed representation using `_describe()` | `__repr__`, `_pretty_repr` |
| **Configuration Capture** | Automatic capture of initialization arguments | `_init_config` |

### Dataset Creation Pattern

```mermaid
graph LR
    CONFIG["Dataset Config"] --> PARSE["parse_dataset_definition()"]
    PARSE --> CLASS["Dataset Class"]
    PARSE --> ARGS["Constructor Args"]
    CLASS --> INSTANCE["Dataset Instance"]
    ARGS --> INSTANCE
    
    INSTANCE --> VALIDATE["Validation Checks"]
    VALIDATE --> READY["Ready for Use"]
    
    subgraph "from_config Flow"
        CONFIG
        PARSE
        CLASS
        ARGS
        INSTANCE
        VALIDATE
        READY
    end
```

Sources: [kedro/io/core.py:158-208](), [kedro/io/core.py:514-606](), [kedro/io/core.py:315-363]()

## Versioning System

Kedro provides built-in versioning capabilities through the `AbstractVersionedDataset` class and `Version` namedtuple, enabling temporal dataset management and reproducible data pipelines.

### Version Structure

The versioning system uses a `Version` namedtuple with load and save components:

```python
Version = namedtuple("Version", ["load", "save"])
```

| Component | Purpose | Behavior |
|-----------|---------|----------|
| `load` | Specify which version to load | `None` loads latest available version |
| `save` | Specify version for saving | `None` generates timestamp-based version |

### Versioned Dataset Behavior

Versioned datasets automatically manage file paths using a structured directory layout:

```
dataset_path/
├── 2023-01-01T10.30.00.000Z/
│   └── dataset_file.csv
├── 2023-01-01T15.45.30.000Z/
│   └── dataset_file.csv
└── 2023-01-02T09.15.20.000Z/
    └── dataset_file.csv
```

The `AbstractVersionedDataset` class provides several key methods for version management:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `resolve_load_version()` | Determine which version to load | Returns pinned version or fetches latest |
| `resolve_save_version()` | Determine version for saving | Returns pinned version or generates timestamp |
| `_get_versioned_path()` | Construct versioned file path | Combines base path with version directory |
| `_fetch_latest_load_version()` | Find most recent available version | Cached method using glob patterns |

Sources: [kedro/io/core.py:667-876](), [kedro/io/core.py:494-502](), [kedro/io/core.py:772-794]()

## Configuration and Pattern Resolution

The `DataCatalog` integrates with `CatalogConfigResolver` to support flexible dataset configuration through YAML files and dynamic pattern matching.

### Configuration Sources

| Source | Purpose | Example |
|--------|---------|---------|
| **catalog.yml** | Dataset definitions | `type: pandas.CSVDataset, filepath: data.csv` |
| **credentials.yml** | Authentication details | `aws_access_key_id: ${AWS_KEY}` |
| **Factory Patterns** | Dynamic dataset creation | `{namespace}.{dataset}: {type: MemoryDataset}` |

### Pattern Resolution Process

```mermaid
graph TD
    REQUEST["Dataset Request"] --> CHECK_CACHE["Check _datasets cache"]
    CHECK_CACHE --> FOUND_CACHE["Return cached dataset"]
    CHECK_CACHE --> CHECK_LAZY["Check _lazy_datasets"]
    
    CHECK_LAZY --> FOUND_LAZY["Materialize lazy dataset"]
    CHECK_LAZY --> RESOLVE_PATTERN["resolve_pattern()"]
    
    RESOLVE_PATTERN --> MATCH_DATASET["match_dataset_pattern()"]
    RESOLVE_PATTERN --> MATCH_USER["match_user_catch_all_pattern()"]
    RESOLVE_PATTERN --> MATCH_RUNTIME["match_runtime_pattern()"]
    
    MATCH_DATASET --> CREATE_CONFIG["Create dataset config"]
    MATCH_USER --> CREATE_CONFIG
    MATCH_RUNTIME --> CREATE_CONFIG
    
    CREATE_CONFIG --> ADD_LAZY["Add to _lazy_datasets"]
    ADD_LAZY --> MATERIALIZE["Materialize on access"]
    
    FOUND_LAZY --> CACHE_DATASET["Cache in _datasets"]
    MATERIALIZE --> CACHE_DATASET
    CACHE_DATASET --> RETURN["Return dataset instance"]
    
    MATCH_DATASET -.-> NOT_FOUND["DatasetNotFoundError"]
    MATCH_USER -.-> NOT_FOUND
    MATCH_RUNTIME -.-> NOT_FOUND
```

Sources: [kedro/io/data_catalog.py:590-594](), [kedro/io/catalog_config_resolver.py](), [kedro/io/data_catalog.py:260-280]()

## DataCatalog Integration Points

The `DataCatalog` provides several integration mechanisms for different parts of the Kedro framework:

### Framework Integration

| Integration Point | Purpose | Key Methods |
|------------------|---------|-------------|
| **Pipeline Execution** | Dataset access during node execution | `load()`, `save()`, `exists()` |
| **CLI Operations** | Catalog inspection and management | `keys()`, `filter()`, `to_config()` |
| **Interactive Sessions** | Jupyter/IPython integration | `_ipython_key_completions_()` |
| **Configuration System** | YAML-based setup and credentials | `from_config()`, `CatalogConfigResolver` |

### Dict-like Interface

The `DataCatalog` implements Python's mapping protocol for intuitive access:

```python
# All supported dict-like operations
catalog["dataset_name"]           # __getitem__
catalog["new_dataset"] = data     # __setitem__
"dataset_name" in catalog         # __contains__
len(catalog)                      # __len__
list(catalog)                     # __iter__
catalog.keys()                    # keys()
catalog.values()                  # values()  
catalog.items()                   # items()
```

### Memory Management

The catalog provides several mechanisms for efficient memory usage:

| Feature | Implementation | Benefit |
|---------|----------------|---------|
| **Lazy Loading** | `_LazyDataset` instances | Deferred instantiation until access |
| **Dataset Caching** | `_datasets` dictionary | Avoid re-instantiation |
| **Resource Release** | `release()` method propagation | Explicit cleanup for memory-intensive datasets |
| **Shared Memory** | `SharedMemoryDataset` support | Cross-process data sharing |

Sources: [kedro/io/data_catalog.py:442-554](), [kedro/io/data_catalog.py:608-610](), [kedro/io/data_catalog.py:326-353]()

---

