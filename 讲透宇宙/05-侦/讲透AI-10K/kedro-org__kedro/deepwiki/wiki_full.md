# Page: Kedro Overview

# Kedro Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yml](.readthedocs.yml)
- [CITATION.cff](CITATION.cff)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [kedro/__init__.py](kedro/__init__.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to the Kedro framework, explaining its core purpose, architectural components, and typical usage patterns. It serves as the entry point for understanding how Kedro's various systems work together to create reproducible, maintainable data science pipelines.

For detailed information about specific subsystems, see: [Data Management](#2), [Pipeline System](#3), [Runner System](#4), [Session and Context](#5), [Configuration System](#6), [Command Line Interface](#7), and [Extension Points and Hooks](#9).

## What is Kedro?

Kedro is a Python framework designed to make data science code production-ready by applying software engineering best practices. As defined in the codebase, Kedro "makes it easy to build robust and scalable data pipelines by providing uniform project templates, data abstraction, configuration and pipeline assembly" [kedro/__init__.py:1-4]().

The framework addresses key challenges in data science workflows by providing:

- **Reproducibility**: Standardized project structure and configuration management
- **Maintainability**: Modular pipeline design and clear separation of concerns  
- **Scalability**: Multiple execution strategies and deployment options
- **Collaboration**: Consistent patterns and tooling across teams

**Core Architecture Components**

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["KedroCLI<br/>Command Router"]
        IPython["IPython Integration<br/>Jupyter Support"]
    end
    
    subgraph "Project Management Layer" 
        Session["KedroSession<br/>Lifecycle Management"]
        Context["KedroContext<br/>Project Configuration"]
        Settings["Settings<br/>Project Settings"]
    end
    
    subgraph "Configuration Layer"
        ConfigLoader["OmegaConfigLoader<br/>Config Management"]
        Hooks["Hook Manager<br/>Extension Points"]
    end
    
    subgraph "Pipeline Execution Layer"
        Pipeline["Pipeline<br/>Execution Graph"]
        Node["Node<br/>Computation Unit"]
        Runner["AbstractRunner<br/>Execution Strategy"]
    end
    
    subgraph "Data Management Layer"
        Catalog["DataCatalog<br/>Dataset Registry"]
        Dataset["AbstractDataset<br/>Data Interface"]
        Resolver["CatalogConfigResolver<br/>Pattern Resolution"]
    end
    
    CLI --> Session
    IPython --> Session
    Session --> Context
    Context --> ConfigLoader
    Context --> Hooks
    Context --> Catalog
    Context --> Settings
    
    Pipeline --> Node
    Runner --> Pipeline
    Runner --> Catalog
    
    Catalog --> Dataset
    Catalog --> Resolver
    
    ConfigLoader --> Settings
    Hooks --> Session
    Hooks --> Runner
```

Sources: [kedro/__init__.py:1-4](), README.md, system architecture diagrams

## Typical User Workflow

The following diagram illustrates the standard Kedro workflow from project creation to pipeline execution:

**Kedro Project Lifecycle**

```mermaid
graph LR
    subgraph "Project Setup"
        A["kedro new<br/>Project Creation"]
        B["Project Template<br/>Cookiecutter Structure"]
    end
    
    subgraph "Development Phase"
        C["Define Nodes<br/>Python Functions"]
        D["Configure DataCatalog<br/>catalog.yml"]
        E["Create Pipeline<br/>Pipeline Assembly"]
        F["Set Parameters<br/>parameters.yml"]
    end
    
    subgraph "Execution Phase"
        G["KedroSession.create<br/>Session Initialization"]
        H["KedroContext<br/>Load Configuration"]
        I["Pipeline.run<br/>Execute with Runner"]
        J["DataCatalog<br/>Data I/O Operations"]
    end
    
    subgraph "Management"
        K["kedro run<br/>CLI Execution"]
        L["kedro catalog<br/>Data Management"]
        M["kedro pipeline<br/>Pipeline Management"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    
    F --> G
    G --> H
    H --> I
    I --> J
    
    K --> G
    L --> H  
    M --> E
```

Sources: [README.md:62-68](), CLI commands documentation, project template structure

## Key Framework Features

| Component | Code Entity | Purpose |
|-----------|-------------|---------|
| **Project Template** | `cookiecutter` integration | Standardized project structure with best practices |
| **Data Catalog** | `DataCatalog`, `AbstractDataset` | Lightweight data connectors for various formats and storage systems |
| **Pipeline Abstraction** | `Pipeline`, `Node` | Automatic dependency resolution and visualization support |
| **Configuration Management** | `OmegaConfigLoader` | Environment-specific configuration with parameter interpolation |
| **Execution Strategies** | `SequentialRunner`, `ParallelRunner`, `ThreadRunner` | Multiple pipeline execution approaches |
| **CLI Interface** | `KedroCLI` | Command-line tools for project management and execution |
| **Extension System** | Hook Manager, Plugin System | Customization points for extending framework behavior |

Sources: [README.md:52-61](), system component documentation

## Core Code Entities and Relationships

The following diagram shows the primary code classes and their relationships:

**Primary Framework Classes**

```mermaid
graph TB
    subgraph "Session Management"
        KedroSession["KedroSession"]
        KedroContext["KedroContext"]
    end
    
    subgraph "Data Layer"
        DataCatalog["DataCatalog"]
        AbstractDataset["AbstractDataset"]
        MemoryDataset["MemoryDataset"]
        CachedDataset["CachedDataset"]
    end
    
    subgraph "Pipeline Layer"
        Pipeline["Pipeline"]
        Node["Node"]
        ModularPipeline["ModularPipeline"]
    end
    
    subgraph "Execution Layer"
        AbstractRunner["AbstractRunner"]
        SequentialRunner["SequentialRunner"]
        ParallelRunner["ParallelRunner"]
        ThreadRunner["ThreadRunner"]
    end
    
    subgraph "Configuration"
        OmegaConfigLoader["OmegaConfigLoader"]
        CatalogConfigResolver["CatalogConfigResolver"]
    end
    
    subgraph "CLI"
        KedroCLI["KedroCLI"]
        KedroClickGroup["KedroClickGroup"]
    end
    
    KedroSession --> KedroContext
    KedroContext --> DataCatalog
    KedroContext --> OmegaConfigLoader
    
    DataCatalog --> AbstractDataset
    AbstractDataset --> MemoryDataset
    AbstractDataset --> CachedDataset
    DataCatalog --> CatalogConfigResolver
    
    Pipeline --> Node
    Pipeline --> ModularPipeline
    
    AbstractRunner --> SequentialRunner
    AbstractRunner --> ParallelRunner  
    AbstractRunner --> ThreadRunner
    AbstractRunner --> Pipeline
    AbstractRunner --> DataCatalog
    
    KedroCLI --> KedroClickGroup
    KedroCLI --> KedroSession
```

Sources: Core framework class definitions, inheritance hierarchies

## Installation and Version Support

Kedro is distributed via PyPI and conda-forge, with current version `1.0.0` [kedro/__init__.py:16](). The framework supports Python versions 3.9 through 3.13 [README.md:9](), following CPython maintenance policies.

Installation options:
- PyPI: `uv pip install kedro`
- Conda: `conda install -c conda-forge kedro`
- Development: `uv pip install git+https://github.com/kedro-org/kedro@main`

Sources: [README.md:30-50](), [kedro/__init__.py:16]()

## Framework Governance and Community

Kedro is an open-source project hosted by the LF AI & Data Foundation [README.md:28](). The project is governed by a Technical Steering Committee (TSC) and maintains active community engagement through Slack channels and GitHub discussions [CONTRIBUTING.md:17-22]().

The framework enforces compatibility warnings for unsupported Python versions through custom warning classes `KedroDeprecationWarning` and `KedroPythonVersionWarning` [kedro/__init__.py:19-38]().

Sources: [README.md:28](), [CONTRIBUTING.md:17-22](), [kedro/__init__.py:19-38]()

---

# Page: Data Management: I/O and DataCatalog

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

# Page: Dataset Types and Implementations

# Dataset Types and Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kedro/io/cached_dataset.py](kedro/io/cached_dataset.py)
- [kedro/io/memory_dataset.py](kedro/io/memory_dataset.py)
- [static/img/kedro-catalog-0.19.json](static/img/kedro-catalog-0.19.json)
- [tests/io/test_cached_dataset.py](tests/io/test_cached_dataset.py)
- [tests/io/test_memory_dataset.py](tests/io/test_memory_dataset.py)
- [tests/pipeline/test_node_run.py](tests/pipeline/test_node_run.py)

</details>



This document details the core dataset types available in Kedro's I/O system, focusing on their implementations, behavior, and usage patterns. It covers the built-in dataset classes that extend `AbstractDataset` and their specific characteristics for data handling and caching.

For information about creating custom datasets, see [Creating Custom Datasets](#2.2). For catalog configuration and dataset factory patterns, see [Configuration Resolution and Patterns](#2.4).

## Core Dataset Architecture

Kedro provides several built-in dataset implementations that serve different purposes in the data pipeline ecosystem. These datasets all inherit from `AbstractDataset` and implement the core I/O interface.

```mermaid
classDiagram
    class AbstractDataset {
        +load() Any
        +save(data: Any) void
        +exists() bool
        +release() void
        +_describe() dict
        <<abstract>>
    }
    
    class MemoryDataset {
        -_data: Any
        -_copy_mode: TCopyMode
        +_EPHEMERAL: bool = True
        +load() Any
        +save(data: Any) void
        +_exists() bool
        +_release() void
    }
    
    class CachedDataset {
        -_dataset: AbstractDataset
        -_cache: MemoryDataset
        +_EPHEMERAL: bool = True
        +_SINGLE_PROCESS: bool = True
        +load() Any
        +save(data: Any) void
        +_exists() bool
        +_release() void
    }
    
    AbstractDataset <|-- MemoryDataset
    AbstractDataset <|-- CachedDataset
    CachedDataset --> MemoryDataset : "uses as cache"
    CachedDataset --> AbstractDataset : "wraps any dataset"
```

Sources: [kedro/io/memory_dataset.py:13-154](), [kedro/io/cached_dataset.py:15-127]()

## MemoryDataset Implementation

`MemoryDataset` is the fundamental in-memory dataset implementation that stores Python objects directly in memory. It serves as the foundation for ephemeral data storage within pipelines.

### Core Characteristics

The `MemoryDataset` class has several key attributes that define its behavior:

- **`_EPHEMERAL = True`**: Indicates non-persistent storage
- **Copy mode support**: Configurable data copying behavior
- **Type-aware copying**: Automatic copy mode inference based on data type

```mermaid
flowchart TD
    A["save(data)"] --> B["_infer_copy_mode(data)"]
    B --> C["_copy_with_mode(data, mode)"]
    C --> D["Store in _data"]
    
    E["load()"] --> F["Check _data != _EMPTY"]
    F --> G["_infer_copy_mode(_data)"]
    G --> H["_copy_with_mode(_data, mode)"]
    H --> I["Return copied data"]
    
    F --> J["Raise DatasetError"] 
    
    style J fill:#ffebee
```

Sources: [kedro/io/memory_dataset.py:36-84]()

### Copy Mode Behavior

The `MemoryDataset` supports three copy modes that determine how data is handled during load and save operations:

| Copy Mode | Behavior | Use Case | Implementation |
|-----------|----------|----------|----------------|
| `assign` | Direct reference assignment | Immutable data (strings, DataFrames) | `copied_data = data` |
| `copy` | Shallow copy | Pandas DataFrames, NumPy arrays | `copied_data = data.copy()` |
| `deepcopy` | Deep copy | Nested mutable structures | `copy.deepcopy(data)` |

The copy mode is automatically inferred by `_infer_copy_mode()` based on data type:

```mermaid
flowchart TD
    A["_infer_copy_mode(data)"] --> B{"isinstance(data, pd.DataFrame) or np.ndarray?"}
    B -->|Yes| C["return 'copy'"]
    B -->|No| D{"type(data).__name__ == 'DataFrame' or ibis.Table?"}
    D -->|Yes| E["return 'assign'"]
    D -->|No| F["return 'deepcopy'"]
```

Sources: [kedro/io/memory_dataset.py:86-144]()

## CachedDataset Implementation

`CachedDataset` is a wrapper that adds in-memory caching functionality to any existing dataset. It eliminates redundant I/O operations by storing data in a `MemoryDataset` cache.

### Caching Architecture

The `CachedDataset` combines two datasets: the wrapped dataset for persistence and a `MemoryDataset` for caching:

```mermaid
flowchart LR
    subgraph "CachedDataset Wrapper"
        A["_dataset (wrapped)"]
        B["_cache (MemoryDataset)"]
    end
    
    C["load()"] --> D{"cache.exists()?"}
    D -->|Yes| E["cache.load()"]
    D -->|No| F["_dataset.load()"]
    F --> G["cache.save(data)"]
    G --> H["return data"]
    E --> H
    
    I["save(data)"] --> J["_dataset.save(data)"]
    J --> K["cache.save(data)"]
```

Sources: [kedro/io/cached_dataset.py:106-117]()

### Configuration and Constraints

`CachedDataset` has specific configuration requirements and runtime constraints:

**Configuration Pattern:**
```yaml
test_ds:
  type: CachedDataset
  versioned: true  # Must be specified at wrapper level
  dataset:
    type: pandas.CSVDataset
    filepath: example.csv
```

**Runtime Constraints:**
- **`_SINGLE_PROCESS = True`**: Cannot be used with `ParallelRunner`
- **`_EPHEMERAL = True`**: Cache is not persistent
- **Versioning**: Must be specified at the `CachedDataset` level, not the wrapped dataset

Sources: [kedro/io/cached_dataset.py:19-36](), [kedro/io/cached_dataset.py:82-94]()

## Dataset Factory Integration

Both core dataset types integrate with Kedro's dataset factory system through the `from_config` method and type checking utilities.

### Type Detection

The `_is_memory_dataset()` function enables runtime type checking for `MemoryDataset` instances:

```mermaid
flowchart TD
    A["_is_memory_dataset(ds_or_type)"] --> B{"isinstance(ds_or_type, MemoryDataset)?"}
    B -->|Yes| C["return True"]
    B -->|No| D{"isinstance(ds_or_type, str)?"}
    D -->|Yes| E{"type in ['MemoryDataset', 'kedro.io.memory_dataset.MemoryDataset']?"}
    E -->|Yes| F["return True"]
    E -->|No| G["return False"]
    D -->|No| G
```

Sources: [kedro/io/memory_dataset.py:146-154]()

### Factory Configuration

Both dataset types support configuration through the DataCatalog factory system:

| Dataset | Required Fields | Optional Fields | Special Handling |
|---------|----------------|-----------------|------------------|
| `MemoryDataset` | None | `data`, `copy_mode` | Type inference for copy mode |
| `CachedDataset` | `dataset` | `copy_mode`, `versioned` | Version validation, nested dataset creation |

Sources: [static/img/kedro-catalog-0.19.json:12-64]()

## Usage Patterns and Examples

### Basic MemoryDataset Usage

```python
# Direct instantiation
dataset = MemoryDataset(data=some_data, copy_mode="deepcopy")

# Catalog configuration
datasets:
  temp_data:
    type: MemoryDataset
    copy_mode: assign
```

### CachedDataset Configuration

```python
# Wrapping an existing dataset
cached_ds = CachedDataset(
    dataset=CSVDataset(filepath="data.csv"),
    copy_mode="copy"
)

# YAML configuration
datasets:
  cached_csv:
    type: CachedDataset
    dataset:
      type: pandas.CSVDataset
      filepath: data/input.csv
```

Sources: [kedro/io/memory_dataset.py:18-33](), [kedro/io/cached_dataset.py:19-30](), [tests/io/test_cached_dataset.py:10-35]()

---

# Page: Creating Custom Datasets

# Creating Custom Datasets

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



This document explains how to create custom dataset implementations in Kedro by extending the `AbstractDataset` base class. Custom datasets allow you to integrate with data sources and formats not covered by the built-in dataset types, while maintaining consistency with Kedro's data loading and saving interface.

For information about using existing datasets, see [Dataset Types and Implementations](#2.1). For details about configuring datasets in the catalog, see [Configuration Resolution and Patterns](#2.4).

## AbstractDataset Base Class

All custom datasets must inherit from `AbstractDataset`, which provides the foundation for Kedro's data I/O operations. The base class handles error handling, logging, and method decoration through its `__init_subclass__` mechanism.

```mermaid
classDiagram
    class AbstractDataset {
        <<abstract>>
        +load() DO*
        +save(data DI) None*
        +_describe() dict*
        +exists() bool
        +release() None
        +_exists() bool
        +_release() None
        +from_config() AbstractDataset
        +_init_config() dict
    }
    class AbstractVersionedDataset {
        +resolve_load_version() str
        +resolve_save_version() str
        +_get_load_path() PurePosixPath
        +_get_save_path() PurePosixPath
    }
    class CustomDataset {
        +_load() DO
        +_save(data DI) None
        +_describe() dict
    }
    class CustomVersionedDataset {
        +_load() DO
        +_save(data DI) None
        +_describe() dict
        +_exists() bool
    }
    
    AbstractDataset <|-- AbstractVersionedDataset
    AbstractDataset <|-- CustomDataset
    AbstractVersionedDataset <|-- CustomVersionedDataset
```

Sources: [kedro/io/core.py:108-481](), [kedro/io/core.py:667-876]()

## Required Method Implementation

### Core Abstract Methods

Every custom dataset must implement three abstract methods:

**`load()` Method**: Returns the dataset's data. The return type should match your dataset's output type annotation.

**`save(data)` Method**: Persists the provided data. The input type should match your dataset's input type annotation.

**`_describe()` Method**: Returns a dictionary describing the dataset's configuration, used for string representation and debugging.

```mermaid
sequenceDiagram
    participant "DataCatalog" as catalog
    participant "CustomDataset" as dataset
    participant "Storage" as storage
    
    catalog->>dataset: load()
    dataset->>dataset: _load()
    dataset->>storage: Read data
    storage-->>dataset: Raw data
    dataset-->>catalog: Processed data
    
    catalog->>dataset: save(data)
    dataset->>dataset: _save(data)
    dataset->>storage: Write data
    storage-->>dataset: Confirmation
    dataset-->>catalog: None
```

Sources: [kedro/io/core.py:393-432](), [tests/io/test_core.py:49-73]()

### Implementation Pattern

The basic implementation pattern follows this structure:

```python
class MyDataset(AbstractDataset[InputType, OutputType]):
    def __init__(self, filepath, param1, param2=True):
        self._filepath = PurePosixPath(filepath)
        self._param1 = param1
        self._param2 = param2

    def _load(self) -> OutputType:
        # Load and return data from self._filepath
        pass

    def _save(self, data: InputType) -> None:
        # Save data to self._filepath
        pass

    def _describe(self) -> dict[str, Any]:
        return dict(
            filepath=self._filepath,
            param1=self._param1,
            param2=self._param2
        )
```

The `__init_subclass__` method automatically wraps `_load` and `_save` methods with error handling and logging when the class is defined.

Sources: [kedro/io/core.py:315-363](), [kedro/io/core.py:117-148]()

## Optional Method Implementation

### Existence Checking

The `_exists()` method determines whether the dataset's output already exists:

```python
def _exists(self) -> bool:
    return Path(self._filepath.as_posix()).exists()
```

If not implemented, the base class logs a warning and assumes the output does not exist.

Sources: [kedro/io/core.py:452-457](), [tests/io/test_core.py:59-60]()

### Resource Cleanup

The `_release()` method handles cleanup of cached data or connections:

```python
def _release(self) -> None:
    # Clear any cached data or close connections
    pass
```

Sources: [kedro/io/core.py:473-474]()

## Configuration and Initialization

### Argument Capture

The `__init_subclass__` mechanism automatically captures initialization arguments in the `_init_args` attribute, excluding `self`. This enables the `_init_config()` method to reconstruct the dataset configuration.

```mermaid
flowchart TD
    A["Dataset.__init__(args)"] --> B["Capture args in _init_args"]
    B --> C["Remove 'self' from _init_args"]
    C --> D["Store remaining args"]
    
    E["_init_config()"] --> F["Add 'type' key with class path"]
    F --> G["Add _init_args contents"]
    G --> H["Handle versioning flags"]
    H --> I["Return config dict"]
```

Sources: [kedro/io/core.py:327-341](), [kedro/io/core.py:210-262]()

### Factory Method

The `from_config()` class method creates dataset instances from configuration dictionaries:

```python
@classmethod
def from_config(
    cls,
    name: str,
    config: dict[str, Any],
    load_version: str | None = None,
    save_version: str | None = None,
) -> AbstractDataset:
```

This method delegates to `parse_dataset_definition()` for class resolution and parameter validation.

Sources: [kedro/io/core.py:158-208](), [kedro/io/core.py:514-606]()

## Versioned Datasets

For datasets requiring versioning capabilities, extend `AbstractVersionedDataset` instead of `AbstractDataset`:

```python
class MyVersionedDataset(AbstractVersionedDataset[InputType, OutputType]):
    def __init__(self, filepath: str, version: Version = None):
        protocol, path = get_protocol_and_path(filepath, version)
        super().__init__(
            filepath=PurePosixPath(path),
            version=version,
            exists_function=custom_exists_func,  # optional
            glob_function=custom_glob_func,      # optional
        )
```

### Version Resolution

`AbstractVersionedDataset` provides automatic version resolution:

- **Load version**: Uses `_fetch_latest_load_version()` if not specified
- **Save version**: Uses `_fetch_latest_save_version()` (timestamp-based) if not specified

```mermaid
flowchart LR
    A["resolve_load_version()"] --> B{"version.load set?"}
    B -->|Yes| C["Return version.load"]
    B -->|No| D["_fetch_latest_load_version()"]
    D --> E["glob_function(pattern)"]
    E --> F["Find most recent existing version"]
    
    G["resolve_save_version()"] --> H{"version.save set?"}
    H -->|Yes| I["Return version.save"]
    H -->|No| J["generate_timestamp()"]
```

Sources: [kedro/io/core.py:772-794](), [kedro/io/core.py:744-770]()

## Integration with DataCatalog

Custom datasets integrate seamlessly with `DataCatalog` through the dataset factory pattern and configuration resolution:

```mermaid
flowchart TD
    A["catalog.yml config"] --> B["CatalogConfigResolver"]
    B --> C["parse_dataset_definition()"]
    C --> D["Resolve class from 'type'"]
    D --> E["CustomDataset.from_config()"]
    E --> F["Dataset instance"]
    F --> G["DataCatalog registration"]
    
    H["catalog.load(name)"] --> I["Get dataset instance"]
    I --> J["dataset.load()"]
    
    K["catalog.save(name, data)"] --> L["Get dataset instance"]
    L --> M["dataset.save(data)"]
```

The `DataCatalog` manages dataset lifecycles, including lazy initialization through `_LazyDataset` wrappers and automatic materialization when accessed.

Sources: [kedro/io/data_catalog.py:38-160](), [kedro/io/data_catalog.py:459-606]()

### Error Handling and Validation

The framework provides comprehensive error handling through the `DatasetError` hierarchy:

- `DatasetError`: Base exception for dataset operations
- `DatasetNotFoundError`: When datasets don't exist in catalog
- `VersionNotFoundError`: When requested versions don't exist

The `_validate_dataset_config()` method ensures proper configuration format before instantiation.

Sources: [kedro/io/core.py:60-101](), [kedro/io/data_catalog.py:784-827]()

---

# Page: Data Catalog Commands

# Data Catalog Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/catalog-data/kedro_dataset_factories.md](docs/catalog-data/kedro_dataset_factories.md)
- [docs/getting-started/commands_reference.md](docs/getting-started/commands_reference.md)
- [kedro/framework/cli/catalog.py](kedro/framework/cli/catalog.py)
- [kedro/framework/context/catalog_mixins.py](kedro/framework/context/catalog_mixins.py)
- [tests/framework/cli/test_catalog.py](tests/framework/cli/test_catalog.py)
- [tests/framework/context/test_catalog_commands_mixin.py](tests/framework/context/test_catalog_commands_mixin.py)

</details>



This document covers the CLI commands for inspecting and managing datasets and patterns within the Kedro Data Catalog. These commands provide pipeline-aware catalog inspection capabilities that help users understand how datasets are resolved and categorized within their projects.

For information about the core Data Catalog functionality, see [Data Management: I/O and DataCatalog](#2). For details about creating and managing pipelines, see [Pipeline System](#3).

## Command Architecture

The catalog commands are implemented through a layered architecture that separates CLI concerns from core catalog functionality:

```mermaid
graph TB
    subgraph "CLI Layer"
        catalog_cli["@catalog_cli.group()"]
        describe_cmd["@catalog.command('describe-datasets')"]
        list_cmd["@catalog.command('list-patterns')"] 
        resolve_cmd["@catalog.command('resolve-patterns')"]
    end
    
    subgraph "Session Management"
        create_session["_create_session()"]
        kedro_session["KedroSession.create()"]
        load_context["session.load_context()"]
    end
    
    subgraph "Catalog Commands Implementation"
        catalog_mixins["CatalogCommandsMixin"]
        describe_datasets["catalog.describe_datasets()"]
        list_patterns["catalog.list_patterns()"]
        resolve_patterns["catalog.resolve_patterns()"]
        group_ds_by_type["_group_ds_by_type()"]
    end
    
    subgraph "Core Dependencies"
        data_catalog["DataCatalog"]
        config_resolver["catalog.config_resolver"]
        pipelines_module["kedro.framework.project.pipelines"]
    end
    
    catalog_cli --> describe_cmd
    catalog_cli --> list_cmd
    catalog_cli --> resolve_cmd
    
    describe_cmd --> create_session
    list_cmd --> create_session
    resolve_cmd --> create_session
    
    create_session --> kedro_session
    kedro_session --> load_context
    load_context --> catalog_mixins
    
    catalog_mixins --> describe_datasets
    catalog_mixins --> list_patterns
    catalog_mixins --> resolve_patterns
    
    describe_datasets --> group_ds_by_type
    describe_datasets --> pipelines_module
    resolve_patterns --> config_resolver
    list_patterns --> config_resolver
    
    catalog_mixins --> data_catalog
```

Sources: [kedro/framework/cli/catalog.py:23-107](), [kedro/framework/context/catalog_mixins.py:11-255]()

## Command Overview

The catalog commands provide three main inspection capabilities:

| Command | Purpose | CLI Options | Output |
|---------|---------|-------------|--------|
| `describe-datasets` | Categorize datasets by resolution type | `--pipeline`, `--env` | YAML showing datasets grouped by explicit definitions, factory patterns, and defaults |
| `list-patterns` | List factory patterns by priority | `--env` | YAML list of dataset factory patterns ordered by matching priority |
| `resolve-patterns` | Show resolved dataset configurations | `--pipeline`, `--env` | YAML showing full dataset configurations including factory-resolved datasets |

### CLI Options Details

- `--pipeline` (`-p`): Name of modular pipeline to analyze. Supports multiple pipelines via comma separation through `split_string` callback. If not set, the default project pipeline is used.
- `--env`: Environment name for configuration loading. Uses the `env_option` decorator for consistent behavior across commands.

All commands use `@click.pass_obj` to receive `ProjectMetadata` and create a `KedroSession` with `save_on_close=False` for read-only operations.

Sources: [kedro/framework/cli/catalog.py:33-107]()

## Implementation Architecture

The commands are implemented using a mixin pattern that extends `DataCatalog` functionality through `CatalogCommandsMixin`:

```mermaid
graph TB
    subgraph "CLI Command Execution"
        cli_command["CLI Command Handler"]
        create_session["_create_session(package_name, env=env)"]
        load_context["session.load_context()"]
        catalog_method["context.catalog.{method}()"]
    end
    
    subgraph "Mixin Pattern Implementation"
        catalog_commands_mixin["CatalogCommandsMixin"]
        data_catalog_base["DataCatalog"]
        compose_classes["compose_classes() integration"]
        mixed_catalog["DataCatalog + CatalogCommandsMixin"]
    end
    
    subgraph "Method Dependencies"
        pipelines_registry["kedro.framework.project.pipelines"]
        config_resolver["catalog.config_resolver"]
        pipeline_datasets["pipeline.datasets()"]
        pattern_matching["config_resolver.match_dataset_pattern()"]
    end
    
    cli_command --> create_session
    create_session --> load_context
    load_context --> catalog_method
    
    catalog_method --> catalog_commands_mixin
    catalog_commands_mixin --> data_catalog_base
    data_catalog_base --> compose_classes
    compose_classes --> mixed_catalog
    
    catalog_commands_mixin --> pipelines_registry
    catalog_commands_mixin --> config_resolver
    pipelines_registry --> pipeline_datasets
    config_resolver --> pattern_matching
```

### Mixin Pattern Details

The `CatalogCommandsMixin` provides pipeline-aware functionality without modifying the core `DataCatalog` class. It requires:

- A `_logger` property (provided by `DataCatalog`)
- Access to `self.keys()`, `self.items()`, `self.config_resolver` 
- Integration with `kedro.framework.project.pipelines` module

The mixin is automatically applied when creating a `KedroSession`, ensuring CLI commands have access to these methods without requiring explicit composition in user code.

Sources: [kedro/framework/context/catalog_mixins.py:11-75](), [kedro/framework/cli/catalog.py:18-21]()

## Describe Datasets Command

The `describe-datasets` command categorizes datasets used in specified pipelines into three groups based on their resolution mechanism.

### Command Usage

```bash
kedro catalog describe-datasets [--pipeline PIPELINE] [--env ENV]
```

### Implementation Details

The command delegates to `describe_datasets()` which processes pipeline datasets through a systematic categorization workflow:

```mermaid
graph TB
    subgraph "Pipeline Resolution"
        pipeline_input["pipelines parameter"]
        target_pipelines["target_pipelines = pipelines or _pipelines.keys()"]
        pipeline_objects["_pipelines.get(pipe) or pipe object"]
        dataset_extraction["pl_obj.datasets()"]
    end
    
    subgraph "Dataset Categorization Logic"
        catalog_keys["catalog_ds = set(self.keys())"]
        pipeline_datasets["pipeline_ds from pipelines"]
        pattern_check["self.config_resolver.match_dataset_pattern()"]
        patterns_ds["Datasets matching patterns"]
        default_ds["Datasets with no matches"]
    end
    
    subgraph "Type Grouping and Output"
        group_by_type["_group_ds_by_type()"]
        result_structure["{'datasets': {}, 'factories': {}, 'defaults': {}}"]
        yaml_dump["yaml.dump() output"]
    end
    
    pipeline_input --> target_pipelines
    target_pipelines --> pipeline_objects
    pipeline_objects --> dataset_extraction
    
    dataset_extraction --> pipeline_datasets
    pipeline_datasets --> catalog_keys
    catalog_keys --> pattern_check
    pattern_check --> patterns_ds
    pattern_check --> default_ds
    
    pipeline_datasets --> group_by_type
    patterns_ds --> group_by_type
    default_ds --> group_by_type
    
    group_by_type --> result_structure
    result_structure --> yaml_dump
```

### Categorization Logic

The method categorizes datasets using set operations:

1. **datasets**: `pipeline_ds - patterns_ds - default_ds` (explicitly in catalog)
2. **factories**: `patterns_ds` (resolved via `config_resolver.match_dataset_pattern()`)
3. **defaults**: `default_ds` (no pattern match, fallback to runtime defaults)

Each category is then grouped by dataset type using `_group_ds_by_type()` which maps dataset class names to lists of dataset names.

Sources: [kedro/framework/context/catalog_mixins.py:80-147](), [kedro/framework/cli/catalog.py:45-62]()

## List Patterns Command

The `list-patterns` command displays all dataset factory patterns defined in the catalog, ordered by matching priority.

### Command Usage

```bash
kedro catalog list-patterns [--env ENV]
```

### Implementation

The command delegates to `list_patterns()` which accesses the catalog's configuration resolver:

```mermaid
graph LR
    subgraph "Command Flow"
        cli_cmd["list-patterns CLI"]
        session_ctx["Load session context"]
        catalog_method["catalog.list_patterns()"]
    end
    
    subgraph "Resolution Logic"
        config_resolver["catalog.config_resolver"]
        list_patterns_method["config_resolver.list_patterns()"]
        pattern_priority["Pattern priority ordering"]
    end
    
    subgraph "Output"
        pattern_list["List of patterns"]
        yaml_dump["YAML output"]
    end
    
    cli_cmd --> session_ctx
    session_ctx --> catalog_method
    catalog_method --> config_resolver
    config_resolver --> list_patterns_method
    list_patterns_method --> pattern_priority
    pattern_priority --> pattern_list
    pattern_list --> yaml_dump
```

The patterns are returned in priority order, which determines the matching precedence when multiple patterns could apply to the same dataset name.

Sources: [kedro/framework/context/catalog_mixins.py:143-153](), [kedro/framework/cli/catalog.py:64-78]()

## Resolve Patterns Command

The `resolve-patterns` command resolves dataset factory patterns against pipeline datasets, returning full configurations for all datasets used in the specified pipelines.

### Command Usage

```bash
kedro catalog resolve-patterns [--pipeline PIPELINE] [--env ENV]
```

### Implementation Logic

The command processes both explicitly defined and pattern-resolved datasets through a comprehensive resolution workflow:

```mermaid
graph TB
    subgraph "Pipeline Dataset Collection"
        target_pipelines["target_pipelines = pipelines or _pipelines.keys()"]
        pipeline_datasets["pipeline_datasets = set()"]
        pipeline_update["pipeline_datasets.update(pl_obj.datasets())"]
    end
    
    subgraph "Explicit Dataset Processing"
        catalog_items["for ds_name, ds in self.items()"]
        parameter_filter["if is_parameter(ds_name): continue"]
        init_config["ds._init_config()"]
        unresolve_creds["config_resolver._unresolve_credentials()"]
        explicit_dict["explicit_datasets[ds_name] = unresolved_config"]
    end
    
    subgraph "Pattern Resolution"
        missing_datasets["for ds_name in pipeline_datasets"]
        check_explicit["if ds_name in explicit_datasets: continue"]
        resolve_pattern["config_resolver.resolve_pattern(ds_name)"]
        unresolve_pattern_creds["_unresolve_credentials(ds_name, ds_config)"]
        pattern_dict["explicit_datasets[ds_name] = unresolved_config"]
    end
    
    target_pipelines --> pipeline_datasets
    pipeline_datasets --> pipeline_update
    
    catalog_items --> parameter_filter
    parameter_filter --> init_config
    init_config --> unresolve_creds
    unresolve_creds --> explicit_dict
    
    pipeline_update --> missing_datasets
    missing_datasets --> check_explicit
    check_explicit --> resolve_pattern
    resolve_pattern --> unresolve_pattern_creds
    unresolve_pattern_creds --> pattern_dict
```

### Resolution Process Details

The method builds a comprehensive dataset configuration dictionary by:

1. **Explicit datasets**: Iterating through `self.items()` and extracting `_init_config()` from each dataset instance
2. **Pattern resolution**: For pipeline datasets not in the explicit catalog, calling `config_resolver.resolve_pattern()`
3. **Credential handling**: Using `_unresolve_credentials()` to reverse credential resolution for security
4. **Parameter filtering**: Excluding parameter datasets using `is_parameter()` check

The returned dictionary maps dataset names to their full configuration dictionaries, providing a complete view of how each dataset would be instantiated.

Sources: [kedro/framework/context/catalog_mixins.py:161-208](), [kedro/framework/cli/catalog.py:92-107]()

## Dataset Type Grouping

The `_group_ds_by_type()` utility function categorizes datasets by their implementation type, providing the core grouping logic used by the describe command:

```mermaid
graph TB
    subgraph "Input Processing"
        datasets_set["datasets: set[str]"]
        catalog_param["catalog: DataCatalog"]
        iteration["for ds_name in datasets"]
    end
    
    subgraph "Type Resolution Logic"
        parameter_check["if is_parameter(ds_name): continue"]
        catalog_lookup["if ds_name in catalog"]
        get_type["catalog.get_type(ds_name)"]
        fallback_lookup["catalog.default_runtime_patterns['{default}']['type']"]
        str_type["str_type = resolved type"]
    end
    
    subgraph "Mapping Construction"
        type_mapping["mapping: dict[str, list[str]]"]
        type_key_check["if str_type not in mapping"]
        initialize_list["mapping[str_type] = []"]
        append_dataset["mapping[str_type].append(ds_name)"]
    end
    
    datasets_set --> iteration
    catalog_param --> iteration
    iteration --> parameter_check
    
    parameter_check --> catalog_lookup
    catalog_lookup --> get_type
    get_type --> fallback_lookup
    fallback_lookup --> str_type
    
    str_type --> type_mapping
    type_mapping --> type_key_check
    type_key_check --> initialize_list
    initialize_list --> append_dataset
```

### Type Resolution Strategy

The function resolves dataset types using a fallback hierarchy:

1. **Primary**: `catalog.get_type(ds_name)` for datasets explicitly in the catalog
2. **Fallback**: `catalog.default_runtime_patterns["{default}"]["type"]` for missing datasets

The default runtime pattern typically resolves to `"kedro.io.MemoryDataset"` for standard `DataCatalog` instances.

### Output Format

Returns `dict[str, list[str]]` mapping full class paths to dataset name lists:
```python
{
    "kedro_datasets.pandas.csv_dataset.CSVDataset": ["companies", "reviews"],
    "kedro.io.MemoryDataset": ["intermediate_data", "temp_output"]
}
```

Sources: [kedro/framework/context/catalog_mixins.py:211-255]()

## Integration with Broader System

The catalog commands integrate with several core Kedro components:

- **KedroSession**: Manages project context and configuration loading
- **DataCatalog**: Provides dataset access and pattern resolution
- **Pipeline Registry**: Supplies pipeline objects for dataset analysis
- **ConfigResolver**: Handles pattern matching and resolution logic

This integration ensures the commands work consistently with the broader Kedro ecosystem and provide accurate information about dataset usage and resolution within the project context.

Sources: [kedro/framework/cli/catalog.py:18-21](), [kedro/framework/context/catalog_mixins.py:4-10]()

---

# Page: Configuration Resolution and Patterns

# Configuration Resolution and Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.secrets.baseline](.secrets.baseline)
- [kedro/io/catalog_config_resolver.py](kedro/io/catalog_config_resolver.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/io/conftest.py](tests/io/conftest.py)
- [tests/io/test_catalog_config_resolver.py](tests/io/test_catalog_config_resolver.py)

</details>



This document explains how Kedro's `CatalogConfigResolver` manages dataset factory patterns, resolves credentials, and dynamically generates dataset configurations. The system enables flexible and reusable dataset configurations through pattern matching and credential resolution mechanisms.

For information about the broader data catalog system and dataset management, see [Dataset Types and Implementations](#2.1). For details about data catalog CLI commands, see [Data Catalog Commands](#2.3).

## Purpose and Architecture

The configuration resolution system is centered around the `CatalogConfigResolver` class, which handles three primary responsibilities:

1. **Pattern-based dataset configuration** - Dynamically generate dataset configurations using factory patterns
2. **Credential resolution** - Replace credential references with actual credential values
3. **Configuration validation** - Ensure pattern configurations are valid and consistent

The system operates as an intermediary between raw catalog configuration files and the final resolved dataset configurations used by the `DataCatalog`.

```mermaid
graph TB
    subgraph "Configuration Sources"
        A["catalog.yml"] --> B["Raw Catalog Config"]
        C["credentials.yml"] --> D["Credentials Dict"]
    end
    
    subgraph "CatalogConfigResolver"
        E["Pattern Extraction"] --> F["Pattern Sorting"]
        F --> G["Credential Resolution"]
        G --> H["Pattern Matching"]
        H --> I["Config Generation"]
    end
    
    subgraph "Output"
        J["Resolved Dataset Configs"]
        K["Pattern Registry"]
    end
    
    B --> E
    D --> G
    I --> J
    F --> K
    
    J --> L["DataCatalog"]
    K --> L
```

**Sources:** [kedro/io/catalog_config_resolver.py:76-108]()

## CatalogConfigResolver Class

The `CatalogConfigResolver` class serves as the central coordinator for configuration resolution. It maintains several key data structures:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `_dataset_patterns` | `Patterns` | Sorted dataset factory patterns |
| `_user_catch_all_pattern` | `dict` | User-defined catch-all pattern |
| `_default_runtime_patterns` | `Patterns` | Runtime patterns for fallback |
| `_resolved_configs` | `dict` | Pre-resolved dataset configurations |

The class initialization process extracts and sorts patterns from the catalog configuration:

```mermaid
graph LR
    A["__init__"] --> B["_extract_patterns"]
    B --> C["_sort_patterns"]
    C --> D["_resolve_credentials"]
    
    B --> E["Dataset Patterns"]
    B --> F["Catch-all Pattern"]
    D --> G["Resolved Configs"]
```

**Sources:** [kedro/io/catalog_config_resolver.py:110-151]()

## Pattern System

### Pattern Definition and Recognition

Patterns are dataset name templates containing placeholders in curly braces. The `is_pattern` method identifies patterns by checking for the presence of `{` characters:

```mermaid
graph TD
    A["Dataset Name"] --> B{"`Contains '{' ?`"}
    B -->|Yes| C["Pattern"]
    B -->|No| D["Regular Dataset"]
    
    E["`{namespace}.int_{name}`"] --> C
    F["`companies`"] --> D
```

**Sources:** [kedro/io/catalog_config_resolver.py:184-202]()

### Pattern Specificity and Sorting

Patterns are sorted by specificity to ensure the most specific pattern matches first. The sorting algorithm uses three criteria in order:

1. **Specificity** (characters outside curly braces) - descending
2. **Number of placeholders** - descending  
3. **Alphabetical order** - ascending

The `_pattern_specificity` method calculates specificity by removing placeholders and counting remaining characters:

```mermaid
graph LR
    A["`{namespace}.int_{name}`"] --> B["Remove placeholders"]
    B --> C["`.int_`"] 
    C --> D["Specificity: 5"]
    
    E["`{name}`"] --> F["Remove placeholders"]
    F --> G["``"]
    G --> H["Specificity: 0"]
```

**Sources:** [kedro/io/catalog_config_resolver.py:205-271]()

### Pattern Matching Process

When resolving a dataset name, the resolver tries patterns in order of specificity:

```mermaid
graph TD
    A["Dataset Name"] --> B["match_dataset_pattern"]
    B --> C{"`Match found?`"}
    C -->|Yes| D["Return Pattern"]
    C -->|No| E["match_user_catch_all_pattern"]
    E --> F{"`Match found?`"}
    F -->|Yes| G["Return Pattern + Warning"]
    F -->|No| H["match_runtime_pattern"]
    H --> I["Return Default Pattern"]
```

**Sources:** [kedro/io/catalog_config_resolver.py:421-502]()

## Credential Resolution

### Credential Reference System

The credential resolution system replaces string references to credentials with actual credential dictionaries. The `_resolve_credentials` function recursively traverses configuration structures:

```mermaid
graph LR
    A["Dataset Config"] --> B{"`Key == 'credentials'?`"}
    B -->|Yes| C{"`Value is string?`"}
    C -->|Yes| D["_fetch_credentials"]
    C -->|No| E["Recurse if dict"]
    B -->|No| E
    D --> F["Replace with credential dict"]
    E --> G["Continue processing"]
```

The `_fetch_credentials` function looks up credentials by name and provides helpful error messages if credentials are missing.

**Sources:** [kedro/io/catalog_config_resolver.py:25-74]()

### Credential Unresolving

For certain operations, the system can reverse the credential resolution process using `_unresolve_credentials`. This extracts embedded credentials and replaces them with generated reference keys:

```mermaid
graph TD
    A["Resolved Config"] --> B["Find credentials key"]
    B --> C["Extract credential value"]
    C --> D["Generate reference key"]
    D --> E["Replace with reference"]
    E --> F["Return config + credentials"]
```

**Sources:** [kedro/io/catalog_config_resolver.py:642-698]()

## Configuration Resolution Process

### Pattern Resolution Workflow

The `resolve_pattern` method orchestrates the complete resolution process:

```mermaid
graph TD
    A["resolve_pattern(ds_name)"] --> B{"`Already in _resolved_configs?`"}
    B -->|Yes| C["Return cached config"]
    B -->|No| D["Find matching pattern"]
    D --> E["Get pattern config"]
    E --> F["_resolve_dataset_config"]
    F --> G{"`Catch-all pattern used?`"}
    G -->|Yes| H["Log warning"]
    G -->|No| I["Return resolved config"]
    H --> I
```

**Sources:** [kedro/io/catalog_config_resolver.py:700-751]()

### Dataset Configuration Resolution

The `_resolve_dataset_config` method performs variable substitution using the `parse` library to extract values from the dataset name:

```mermaid
graph LR
    A["`data.int_customers`"] --> B["parse(pattern, ds_name)"]
    B --> C["`{namespace: 'data', name: 'customers'}`"]
    C --> D["Substitute in config"]
    D --> E["`{filepath: 'customers.csv'}`"]
```

**Sources:** [kedro/io/catalog_config_resolver.py:322-362]()

## Pattern Validation

### Configuration Validation

The `_validate_pattern_config` method ensures that all placeholders used in pattern configurations are defined in the pattern name itself:

```mermaid
graph TD
    A["Pattern + Config"] --> B["Extract name placeholders"]
    A --> C["Extract config placeholders"] 
    B --> D["Compare placeholder sets"]
    C --> D
    D --> E{"`Config ⊆ Name?`"}
    E -->|Yes| F["Valid"]
    E -->|No| G["DatasetError"]
```

This prevents configuration errors where patterns reference undefined variables.

**Sources:** [kedro/io/catalog_config_resolver.py:273-321]()

### Multiple Catch-all Detection

The sorting process detects and prevents multiple catch-all patterns (patterns with zero specificity):

```mermaid
graph TD
    A["Sort patterns"] --> B["Identify catch-all patterns"]
    B --> C{"`Count > 1?`"}
    C -->|Yes| D["DatasetError"]
    C -->|No| E["Continue processing"]
```

**Sources:** [kedro/io/catalog_config_resolver.py:264-270]()

## Integration with DataCatalog

The `CatalogConfigResolver` integrates with the broader Kedro I/O system by providing resolved configurations to the `DataCatalog`. The resolver maintains both pattern-based dynamic configurations and pre-resolved static configurations:

```mermaid
graph TB
    subgraph "Catalog Configuration"
        A["Static Dataset Configs"]
        B["Pattern Definitions"]
        C["Credentials"]
    end
    
    subgraph "CatalogConfigResolver"
        D["_resolved_configs"]
        E["_dataset_patterns"]
        F["_user_catch_all_pattern"]
        G["_default_runtime_patterns"]
    end
    
    subgraph "DataCatalog"
        H["Dataset Registry"]
        I["Dynamic Dataset Creation"]
    end
    
    A --> D
    B --> E
    B --> F
    C --> D
    C --> E
    
    D --> H
    E --> I
    F --> I
    G --> I
```

The resolver's `config` property provides access to all pre-resolved configurations, while the `resolve_pattern` method handles dynamic pattern-based resolution for datasets not explicitly defined in the catalog.

**Sources:** [kedro/io/catalog_config_resolver.py:152-177](), [kedro/io/catalog_config_resolver.py:700-751]()

---

# Page: Pipeline System

# Pipeline System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kedro/pipeline/node.py](kedro/pipeline/node.py)
- [kedro/pipeline/pipeline.py](kedro/pipeline/pipeline.py)
- [tests/pipeline/test_node.py](tests/pipeline/test_node.py)
- [tests/pipeline/test_pipeline.py](tests/pipeline/test_pipeline.py)
- [tests/pipeline/test_pipeline_namespaces.py](tests/pipeline/test_pipeline_namespaces.py)
- [tests/pipeline/test_pipeline_with_transcoding.py](tests/pipeline/test_pipeline_with_transcoding.py)

</details>



The Pipeline System is a core component of Kedro that enables the definition, management, and execution of data workflows as directed acyclic graphs (DAGs). It provides the foundation for organizing data processing tasks, managing dependencies between them, and determining their execution order.

For information about data loading and saving, see [Data Management: I/O and DataCatalog](#2). For information about how pipelines are executed, see [Runner System](#4).

## Core Architecture

The Pipeline System consists of three main classes: `Node`, `Pipeline`, and `GroupedNodes`.

**Pipeline System Class Diagram**
```mermaid
classDiagram
    class Node {
        +func: Callable
        +inputs: list[str]
        +outputs: list[str]
        +name: str
        +tags: set[str]
        +namespace: str
        +confirms: list[str]
        +run(inputs: dict): dict
        +tag(tags): Node
    }
    
    class Pipeline {
        +nodes: list[Node]
        +grouped_nodes: list[list[Node]]
        +node_dependencies: dict[Node, set[Node]]
        +inputs(): set[str]
        +outputs(): set[str]
        +datasets(): set[str]
        +describe(): str
        +only_nodes(*node_names): Pipeline
        +only_nodes_with_tags(*tags): Pipeline
        +only_nodes_with_namespaces(namespaces): Pipeline
        +from_inputs(*inputs): Pipeline
        +to_outputs(*outputs): Pipeline
        +from_nodes(*node_names): Pipeline
        +to_nodes(*node_names): Pipeline
        +filter(...): Pipeline
        +group_nodes_by(group_by): list[GroupedNodes]
    }
    
    class GroupedNodes {
        +name: str
        +type: str
        +nodes: list[str]
        +dependencies: list[str]
    }
    
    Pipeline "1" *-- "many" Node: contains
    Pipeline --> GroupedNodes: creates
```

Sources: [kedro/pipeline/pipeline.py:134-610](), [kedro/pipeline/node.py:27-707]()

### Node

A `Node` represents a single processing task within a pipeline. It wraps a Python function with information about its inputs, outputs, and metadata. Nodes are created using the `node()` function.

```python
# Example Node creation using node() function
node(
    func=process_data,          # Function to execute
    inputs="raw_data",          # Input dataset(s)
    outputs="processed_data",   # Output dataset(s)
    name="process_data_node",   # Optional name
    tags=["data_processing"],   # Optional tags
    namespace="preprocessing",  # Optional namespace
    confirms=["validation_ds"]  # Optional confirms
)
```

Key implementation details:
- Inputs and outputs can be specified as strings, lists, or dictionaries
- The `run()` method executes the node's function with provided inputs
- The node validates that the function's signature matches the specified inputs using `inspect.signature()`
- Tags and namespace provide organizational structure and filtering capabilities
- The `confirms` parameter specifies datasets that should be validated by calling their `confirm()` method
- Node names are automatically generated with hash suffixes if not specified

Sources: [kedro/pipeline/node.py:46-707](), [tests/pipeline/test_node.py:46-455]()

### Pipeline

A `Pipeline` is a collection of nodes that forms a directed acyclic graph (DAG). The Pipeline class:
- Maintains the dependency structure between nodes
- Determines the execution order of nodes
- Validates pipeline integrity (no circular dependencies, unique outputs)
- Provides methods to query and manipulate the pipeline

```mermaid
graph TD
    subgraph "Pipeline: Data Processing"
        A["raw_data"] --> N1["clean_data_node"]
        N1 --> B["clean_data"]
        B --> N2["preprocessing_node"]
        N2 --> C["features"]
        C --> N3["model_training_node"]
        N3 --> D["model"]
    end
    
    style N1 fill:#f9f,stroke:#333,stroke-width:2px
    style N2 fill:#f9f,stroke:#333,stroke-width:2px
    style N3 fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: [kedro/pipeline/pipeline.py:134-580](), [tests/pipeline/test_pipeline.py:309-377]()

## Pipeline Construction and Validation

When a pipeline is instantiated, it performs several validation steps:

1. **Node Name Validation**: Ensures all nodes have unique names via `_validate_duplicate_nodes()`
2. **Output Uniqueness**: Checks that no two nodes produce the same output via `_validate_unique_outputs()`
3. **Circular Dependency Detection**: Uses `TopologicalSorter` to detect circular dependencies, raising `CircularDependencyError` if found
4. **Confirm Uniqueness**: Ensures no dataset is confirmed by multiple nodes via `_validate_unique_confirms()`
5. **Transcoding Validation**: Ensures transcoded datasets are referenced consistently via `_validate_transcoded_inputs_outputs()`

The pipeline then builds internal data structures to track dependencies and enable efficient operations:

```python
# Key internal data structures from Pipeline.__init__()
self._nodes_by_name = {node.name: node for node in nodes}  # Node lookup by name
self._nodes_by_input = defaultdict(set)  # Map input names to nodes requiring them 
self._nodes_by_output = {}  # Map output names to nodes producing them
self._toposorter = TopologicalSorter(node_parents)  # For topological sorting
```

The constructor also supports several parameters for creating modular pipelines:
- `inputs`: External input mappings
- `outputs`: External output mappings  
- `parameters`: Parameter mappings
- `namespace`: Namespace prefix for datasets
- `prefix_datasets_with_namespace`: Whether to prefix datasets with namespace

Sources: [kedro/pipeline/pipeline.py:140-294](), [tests/pipeline/test_pipeline.py:538-641]()

## Dependency Management and Execution Order

The `Pipeline` class provides three key properties for determining execution order:

1. `node_dependencies`: Returns a dictionary mapping each node to its parent nodes
2. `nodes`: Returns a topologically sorted list of nodes for sequential execution  
3. `grouped_nodes`: Returns nodes grouped by execution layer for parallel execution

**Pipeline Execution Order and Grouping**
```mermaid
graph TD
    subgraph Layer1["Execution Layer 1"]
        N1["node_1"]
        N4["node_4"]
    end
    
    subgraph Layer2["Execution Layer 2"]
        N2["node_2"]
        N5["node_5"]
    end
    
    subgraph Layer3["Execution Layer 3"]
        N3["node_3"]
    end
    
    N1 --> N2
    N2 --> N3
    N4 --> N5
    N5 --> N3
```

The execution layers are determined by topologically sorting the nodes using the `TopologicalSorter` class from Python's `graphlib` module. Nodes in the same layer have no dependencies on each other and can be executed in parallel.

### Node Grouping

The `group_nodes_by()` method provides different grouping strategies:

- `group_by="namespace"`: Groups nodes by their top-level namespace
- `group_by=None`: Each node is its own group (no grouping)

This method returns a list of `GroupedNodes` objects, each containing:
- `name`: The group name
- `type`: Either "namespace" or "nodes"
- `nodes`: List of node names in the group
- `dependencies`: List of group names this group depends on

Sources: [kedro/pipeline/pipeline.py:498-610](), [tests/pipeline/test_pipeline.py:360-520]()

## Pipeline Operations

Kedro's Pipeline class supports various operations for combining and manipulating pipelines:

| Operation | Description | Method |
|-----------|-------------|--------|
| Addition | Combines two pipelines | `pipeline1 + pipeline2` |
| Subtraction | Removes nodes from a pipeline | `pipeline1 - pipeline2` |
| Intersection | Creates a pipeline with nodes common to both | `pipeline1 & pipeline2` |
| Union | Creates a pipeline with all nodes from both | `pipeline1 | pipeline2` |

These operations create new `Pipeline` instances without modifying the original pipelines, enabling declarative pipeline composition.

Sources: [kedro/pipeline/pipeline.py:349-372](), [tests/pipeline/test_pipeline_integration.py:18-84]()

## Pipeline Filtering

The Pipeline class includes various methods for filtering nodes:

**Individual Filtering Methods**
```python
# Node-based filtering
pipeline.only_nodes("node1", "node2")                    # Only specific nodes
pipeline.only_nodes_with_tags("tag1", "tag2")            # Only nodes with tags
pipeline.only_nodes_with_namespaces(["namespace"])       # Only nodes in namespace

# Dataset-based filtering
pipeline.only_nodes_with_inputs("dataset1", "dataset2")  # Nodes consuming inputs
pipeline.only_nodes_with_outputs("dataset1", "dataset2") # Nodes producing outputs

# Traversal-based filtering
pipeline.from_inputs("dataset1", "dataset2")             # Nodes downstream from inputs
pipeline.to_outputs("dataset1", "dataset2")              # Nodes upstream to outputs
pipeline.from_nodes("node1", "node2")                    # Nodes downstream from nodes
pipeline.to_nodes("node1", "node2")                      # Nodes upstream to nodes
```

**Unified Filtering**

The `filter()` method combines multiple filtering criteria with intersection logic:

```python
# Combined filtering - returns intersection of all filters
pipeline.filter(
    tags=["tag1", "tag2"],
    from_nodes=["node1"],
    to_outputs=["output1"],
    node_namespaces=["preprocessing"]
)
```

**Transcoding Support**

All filtering methods support transcoding notation. If a dataset name without format is provided (e.g., "data"), it matches all transcoded versions (e.g., "data@pandas", "data@spark").

Sources: [kedro/pipeline/pipeline.py:612-1096](), [tests/pipeline/test_pipeline.py:377-516]()

## Dataset Management

The Pipeline system manages three types of datasets:

1. **Free Inputs**: Datasets consumed by the pipeline but not produced by any node
2. **Intermediate Datasets**: Datasets produced and consumed within the pipeline
3. **Outputs**: Datasets produced by the pipeline but not consumed by any node

```python
# Dataset query methods
pipeline.inputs()      # All free inputs
pipeline.outputs()     # All outputs
pipeline.datasets()    # All datasets (inputs, outputs, and intermediates)
```

Sources: [kedro/pipeline/pipeline.py:374-429](), [tests/pipeline/test_pipeline.py:329-343]()

## Transcoding Support

The Pipeline system supports dataset transcoding, which allows nodes to use the same logical dataset in different formats using the `@` notation:

```
dataset_name@format
```

For example, a pipeline might have:
- `customers@pandas` (dataset "customers" in pandas format)
- `customers@spark` (same dataset in Spark format)

The Pipeline class handles this through specialized methods:
- `_strip_transcoding`: Gets the base name (e.g., "customers")
- `_transcode_split`: Splits into base name and format

Sources: [kedro/pipeline/pipeline.py:640-704](), [tests/pipeline/test_pipeline_with_transcoding.py:35-294]()

## Modular Pipelines

Modular pipelines allow complex workflows to be built from reusable, namespaced components. This is achieved through the `Pipeline` constructor's parameters:

**Modular Pipeline Parameters**
- `namespace`: Prefixes all dataset names (except those in inputs/outputs/parameters mappings)
- `inputs`: Maps external input names to internal pipeline dataset names
- `outputs`: Maps internal pipeline dataset names to external output names  
- `parameters`: Maps external parameter names to internal parameter names
- `prefix_datasets_with_namespace`: Controls whether to prefix datasets with namespace

**Modular Pipeline Transformation**
```mermaid
graph TD
    subgraph Original["Original Pipeline"]
        A1["input"] --> N1_1["node1"]
        N1_1 --> B1["intermediate"]
        B1 --> N2_1["node2"] 
        N2_1 --> C1["output"]
    end
    
    subgraph Transformed["Transformed Pipeline (namespace='proc')"]
        A2["external_input"] --> N1_2["proc.node1"]
        N1_2 --> B2["proc.intermediate"]
        B2 --> N2_2["proc.node2"] 
        N2_2 --> C2["external_output"]
    end
```

**Example Usage**
```python
# Create modular pipeline
modular_pipeline = Pipeline(
    nodes=[node1, node2],
    namespace="preprocessing",
    inputs={"raw_data": "external_input"},
    outputs={"processed_data": "external_output"}
)
```

The transformation is handled by the `_map_nodes()` method which processes each node's inputs and outputs according to the mapping rules.

Sources: [kedro/pipeline/pipeline.py:231-240](), [kedro/pipeline/pipeline.py:1098-1380]()

## Integration with Kedro

The Pipeline System integrates with other Kedro components:

1. **DataCatalog**: Provides data for node inputs and stores node outputs
2. **Runner**: Executes nodes in the correct order, following dependencies
3. **KedroSession**: Creates and manages pipelines during a Kedro run
4. **CLI**: Provides commands for running pipelines or specific nodes via `kedro run`

**Pipeline Execution Flow**
```mermaid
sequenceDiagram
    participant CLI as "kedro run CLI"
    participant Session as "KedroSession"
    participant Pipeline as "Pipeline"
    participant Runner as "SequentialRunner"
    participant Node as "Node"
    participant DataCatalog as "DataCatalog"
    
    CLI->>Session: "create()"
    Session->>Pipeline: "Load from registry"
    CLI->>Session: "run()"
    Session->>Runner: "run(pipeline, catalog)"
    
    loop "For each node in pipeline.nodes"
        Runner->>Pipeline: "Get next node"
        Pipeline-->>Runner: "Return Node"
        Runner->>DataCatalog: "load(node.inputs)"
        DataCatalog-->>Runner: "Return input data"
        Runner->>Node: "run(inputs)"
        Node-->>Runner: "Return outputs"
        Runner->>DataCatalog: "save(outputs)"
    end
    
    Runner-->>Session: "Return run results"
    Session-->>CLI: "Return results"
```

The pipeline's `nodes` property provides the topologically sorted execution order, while `grouped_nodes` enables parallel execution in runners like `ParallelRunner`.

Sources: [kedro/framework/cli/run.py:1-30](), [kedro/framework/cli/registry.py:1-53]()

## Pipeline Registry

In a Kedro project, pipelines are registered in the `pipeline_registry.py` file through the `register_pipelines()` function:

```python
def register_pipelines() -> Dict[str, Pipeline]:
    """Register the project's pipelines."""
    data_processing_pipeline = dp.create_pipeline()
    data_science_pipeline = ds.create_pipeline()
    
    return {
        "__default__": data_processing_pipeline + data_science_pipeline,
        "data_processing": data_processing_pipeline,
        "data_science": data_science_pipeline,
    }
```

**Registry CLI Commands**

The registry can be queried using CLI commands:

```bash
# List all registered pipelines
kedro registry list

# Describe a specific pipeline (shows nodes and their functions)
kedro registry describe data_processing

# Describe default pipeline
kedro registry describe
```

The `describe` command uses the pipeline's `nodes` property to show each node's namespace, name, and function name in the format: `namespace.node_name (function_name)`.

Sources: [kedro/framework/cli/registry.py:23-52](), [tests/framework/cli/test_registry.py:28-92]()

## Summary

The Kedro Pipeline System provides a robust foundation for defining, managing, and executing data workflows as directed acyclic graphs. It offers:

1. **Dependency Management**: Automatically determines execution order based on data dependencies
2. **Pipeline Operations**: Combines and manipulates pipelines declaratively
3. **Modular Pipelines**: Creates reusable, namespaced pipeline components
4. **Transcoding Support**: Handles datasets in multiple formats
5. **Integration**: Works seamlessly with other Kedro components

These capabilities enable the creation of complex, maintainable data workflows while enforcing best practices through structure and validation.

Sources: [kedro/pipeline/pipeline.py:134-580](), [kedro/pipeline/node.py:24-337](), [kedro/pipeline/modular_pipeline.py:38-179]()

---

# Page: Modular Pipelines

# Modular Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kedro/framework/cli/pipeline.py](kedro/framework/cli/pipeline.py)
- [kedro/framework/session/__init__.py](kedro/framework/session/__init__.py)
- [kedro/templates/pipeline/{{ cookiecutter.pipeline_name }}/__init__.py](kedro/templates/pipeline/{{ cookiecutter.pipeline_name }}/__init__.py)
- [tests/framework/cli/pipeline/conftest.py](tests/framework/cli/pipeline/conftest.py)
- [tests/framework/session/__init__.py](tests/framework/session/__init__.py)

</details>



This section covers Kedro's modular pipeline system, which allows developers to organize pipeline logic into self-contained, reusable modules within a project. It documents the CLI commands for creating and deleting pipelines, the template system used for pipeline generation, and how modular pipelines integrate with the broader project structure.

For information about the core Pipeline class and Node system, see [Pipeline System](#3). For broader CLI functionality, see [Command Line Interface](#7).

## Overview

Modular pipelines in Kedro are self-contained pipeline modules that encapsulate related data processing logic, configuration, and tests. Each modular pipeline is a Python package within the project's `pipelines/` directory that follows a standardized structure and can be independently developed, tested, and maintained.

The modular pipeline system provides:
- Standardized pipeline organization using cookiecutter templates
- CLI tools for creating and deleting pipeline modules
- Automatic integration with project configuration and testing structure
- Validation of Python package naming conventions

## Pipeline Structure and Organization

### File Structure

Each modular pipeline follows a consistent directory structure within the project:

```mermaid
graph TD
    A["project_root/"] --> B["src/project_name/pipelines/"]
    B --> C["pipeline_name/"]
    C --> D["__init__.py"]
    C --> E["pipeline.py"]
    C --> F["nodes.py"]
    
    A --> G["tests/pipelines/"]
    G --> H["pipeline_name/"]
    H --> I["test_pipeline.py"]
    
    A --> J["conf/base/"]
    J --> K["parameters/pipeline_name.yml"]
    J --> L["catalog/pipeline_name.yml"]
```

The `PipelineArtifacts` class defines the key components of a modular pipeline:

| Component | Path | Purpose |
|-----------|------|---------|
| `pipeline_dir` | `src/{package}/pipelines/{name}/` | Pipeline source code |
| `pipeline_tests` | `tests/pipelines/{name}/` | Pipeline-specific tests |
| `pipeline_conf` | `conf/{env}/` | Configuration files |

Sources: [kedro/framework/cli/pipeline.py:39-45]()

### Pipeline Package Structure

Each modular pipeline is created from a template that includes:

- **`__init__.py`**: Exports the `create_pipeline` function and defines the pipeline version
- **`pipeline.py`**: Contains the pipeline definition and node composition
- **`nodes.py`**: Implements the individual processing functions
- **Configuration files**: Parameter and catalog definitions specific to the pipeline

Sources: [kedro/templates/pipeline/{{ cookiecutter.pipeline_name }}/__init__.py:1-11]()

## CLI Commands for Pipeline Management

### Pipeline Creation

The `kedro pipeline create` command generates new modular pipelines using the cookiecutter template system:

```mermaid
flowchart TD
    A["kedro pipeline create <name>"] --> B["_check_pipeline_name()"]
    B --> C["_ensure_pipelines_init_file()"]
    C --> D["_create_pipeline()"]
    D --> E["cookiecutter template processing"]
    E --> F["_copy_pipeline_tests()"]
    F --> G["_copy_pipeline_configs()"]
    G --> H["Pipeline created successfully"]
    
    B --> I["KedroCliError if invalid name"]
```

**Command Options:**
- `--skip-config`: Skip creation of configuration files
- `--template`: Use custom cookiecutter template path  
- `--env`: Target environment for configuration (defaults to 'base')

**Validation Process:**
The system validates pipeline names using `_assert_pkg_name_ok()` which enforces:
- Must start with letter or underscore
- Minimum 2 characters long
- Only letters, digits, and underscores allowed

Sources: [kedro/framework/cli/pipeline.py:87-145](), [kedro/framework/cli/pipeline.py:47-69]()

### Pipeline Deletion

The `kedro pipeline delete` command removes pipeline artifacts while providing safety checks:

```mermaid
flowchart TD
    A["kedro pipeline delete <name>"] --> B["_get_pipeline_artifacts()"]
    B --> C["Identify files and directories to delete"]
    C --> D{"--yes flag or interactive confirmation?"}
    D -->|No confirmation| E["Deletion aborted"]
    D -->|Confirmed| F["_delete_artifacts()"]
    F --> G["Remove pipeline files"]
    G --> H["Remove test files"]  
    H --> I["Remove config files"]
    I --> J["Warning about pipeline_registry.py"]
```

**Deletion Targets:**
- Pipeline source directory: `src/{package}/pipelines/{name}/`
- Test directory: `tests/pipelines/{name}/`
- Configuration files: `parameters_{name}.yml`, `catalog_{name}.yml`
- Both nested and flat config file structures for backward compatibility

Sources: [kedro/framework/cli/pipeline.py:147-211]()

## Template System

### Template Resolution

Pipeline creation uses a hierarchical template resolution strategy:

1. **Command line path** (highest priority): `--template` option
2. **Project template**: `{project_root}/templates/pipeline/`
3. **Global default**: `{kedro_install}/templates/pipeline/`

```mermaid
graph TD
    A["Template Path Resolution"] --> B{"CLI --template provided?"}
    B -->|Yes| C["Use CLI template path"]
    B -->|No| D{"Project templates/pipeline exists?"}
    D -->|Yes| E["Use project template"]
    D -->|No| F["Use global Kedro template"]
    
    C --> G["cookiecutter processing"]
    E --> G
    F --> G
```

### Cookiecutter Integration

The template system uses cookiecutter with the following context variables:

| Variable | Value | Purpose |
|----------|-------|---------|
| `pipeline_name` | User-provided name | Pipeline directory and file naming |
| `kedro_version` | Current Kedro version | Template compatibility tracking |

Sources: [kedro/framework/cli/pipeline.py:125-134](), [kedro/framework/cli/pipeline.py:225-251]()

## File Synchronization and Management

### Directory Synchronization

The `_sync_dirs()` function handles safe copying of template files with conflict resolution:

```mermaid
flowchart TD
    A["_sync_dirs(source, target)"] --> B["Scan existing files in target"]
    B --> C["Process each source item"]
    C --> D{"File already exists?"}
    D -->|Yes and no overwrite| E["SKIP with warning"]
    D -->|No or overwrite=True| F{"Source is file?"}
    F -->|Yes| G["Copy file"]
    F -->|No| H["Recursive directory copy"]
    
    G --> I["Report OK/FAILED"]
    H --> I
    E --> I
```

**Conflict Resolution Rules:**
1. Skip existing files/directories unless `overwrite=True`
2. Copy all files from source to target
3. Recursively process subdirectories

Sources: [kedro/framework/cli/pipeline.py:254-307]()

### Project Integration

The pipeline management system integrates with several project components:

| Component | Integration Point | Purpose |
|-----------|------------------|---------|
| `settings.py` | `CONF_SOURCE`, `CONFIG_LOADER_ARGS` | Configuration path resolution |
| `pipeline_registry.py` | Manual registration required | Pipeline discovery |
| `pipelines/__init__.py` | Auto-created if missing | Package structure |

Sources: [kedro/framework/cli/pipeline.py:115-117](), [kedro/framework/cli/pipeline.py:371-381]()

## Error Handling and Validation

The modular pipeline system includes comprehensive error handling:

```mermaid
graph TD
    A["Pipeline Operations"] --> B["Package Name Validation"]
    A --> C["Environment Validation"] 
    A --> D["Template Processing"]
    A --> E["File Operations"]
    
    B --> F["KedroCliError: Invalid package name"]
    C --> G["KedroCliError: Environment not found"]
    D --> H["KedroCliError: Template/cookiecutter errors"]
    E --> I["KedroCliError: File operation failures"]
```

**Common Error Scenarios:**
- Invalid Python package names
- Non-existent target environments
- Missing configuration directories
- Template processing failures
- File system permission issues

Sources: [kedro/framework/cli/pipeline.py:47-69](), [kedro/framework/cli/pipeline.py:119-123](), [kedro/framework/cli/pipeline.py:239-242]()

---

# Page: Runner System

# Runner System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kedro/runner/parallel_runner.py](kedro/runner/parallel_runner.py)
- [kedro/runner/runner.py](kedro/runner/runner.py)
- [kedro/runner/sequential_runner.py](kedro/runner/sequential_runner.py)
- [kedro/runner/thread_runner.py](kedro/runner/thread_runner.py)
- [tests/pipeline/test_pipeline_integration.py](tests/pipeline/test_pipeline_integration.py)
- [tests/runner/conftest.py](tests/runner/conftest.py)
- [tests/runner/test_parallel_runner.py](tests/runner/test_parallel_runner.py)
- [tests/runner/test_sequential_runner.py](tests/runner/test_sequential_runner.py)
- [tests/runner/test_thread_runner.py](tests/runner/test_thread_runner.py)

</details>



The Runner System is responsible for executing Kedro pipelines. It handles the execution of nodes in the correct order based on their dependencies, manages dataset loading and saving, and provides different execution strategies to optimize performance. For information about the Pipeline System itself, see [Pipeline System](#3).

## Architecture and Components

The Runner System is designed around the `AbstractRunner` base class, with concrete implementations for different execution strategies.

```mermaid
classDiagram
    AbstractRunner <|-- SequentialRunner
    AbstractRunner <|-- ParallelRunner
    AbstractRunner <|-- ThreadRunner
    
    class AbstractRunner {
        +run(pipeline, catalog, hook_manager, run_id, only_missing_outputs)
        #_run(pipeline, catalog, hook_manager, run_id)
        #_get_executor(max_workers)*
        #_filter_pipeline_for_missing_outputs(pipeline, catalog)
        #_validate_catalog(catalog)
        #_validate_nodes(nodes)
        #_release_datasets(node, catalog, load_counts, pipeline)
        #_suggest_resume_scenario(pipeline, done_nodes, catalog)
    }
    
    class SequentialRunner {
        +__init__(is_async)
        #_get_executor(max_workers)
        #_run(pipeline, catalog, hook_manager, run_id)
    }
    
    class ParallelRunner {
        +__init__(max_workers, is_async)
        #_get_executor(max_workers)
        #_run(pipeline, catalog, hook_manager, run_id)
        #_validate_catalog(catalog)
        #_validate_nodes(nodes)
        #_set_manager_datasets(catalog)
        #_get_required_workers_count(pipeline)
    }
    
    class ThreadRunner {
        +__init__(max_workers, is_async)
        #_get_executor(max_workers)
        #_run(pipeline, catalog, hook_manager, run_id)
        #_get_required_workers_count(pipeline)
    }
```

Sources: [kedro/runner/runner.py:39-404](). [kedro/runner/sequential_runner.py:19-69](). [kedro/runner/parallel_runner.py:39-160](). [kedro/runner/thread_runner.py:21-100]()

### AbstractRunner

`AbstractRunner` is the base class that defines the interface and common logic for all runners. Its key responsibilities include:

1. Running pipelines with the `run()` method
2. Filtering pipelines for missing outputs with `_filter_pipeline_for_missing_outputs()`
3. Managing dataset lifecycle with `_release_datasets()`
4. Suggesting recovery after failures with `_suggest_resume_scenario()`

The abstract method `_run()` must be implemented by subclasses to define their specific execution strategy. The `run()` method accepts an `only_missing_outputs` parameter to skip nodes whose outputs already exist.

Sources: [kedro/runner/runner.py:39-404]()

### Built-in Runner Implementations

Kedro provides three built-in runner implementations:

#### SequentialRunner

Executes nodes one-by-one in sequence. This is the default runner and is suitable for simple pipelines. It returns `None` from `_get_executor()` to indicate sequential execution without an executor pool.

The `SequentialRunner` logs a message about synchronous mode when `is_async=False` to inform users about potential performance gains with the `--async` flag.

Sources: [kedro/runner/sequential_runner.py:19-69]()

#### ParallelRunner

Executes nodes in parallel using multiprocessing via `ProcessPoolExecutor`. This runner is suitable for CPU-bound tasks with independent nodes. It uses a `ParallelRunnerManager` to create shared `MemoryDataset` objects for inter-process communication.

The `ParallelRunner` requires special validation - nodes must be serializable and datasets cannot be marked with `_SINGLE_PROCESS`. It supports configurable multiprocessing context via the `KEDRO_MP_CONTEXT` environment variable.

Sources: [kedro/runner/parallel_runner.py:39-160]()

#### ThreadRunner

Executes nodes in parallel using threads via `ThreadPoolExecutor`. This runner is suitable for I/O-bound tasks. Unlike other runners, `ThreadRunner` does not support asynchronous dataset loading - if `is_async=True` is passed, it issues a warning and sets `is_async=False`.

The `ThreadRunner` automatically calculates the required number of threads based on pipeline structure and validates the `max_workers` parameter.

Sources: [kedro/runner/thread_runner.py:21-100]()

## Execution Flow

The following diagram shows how runners integrate with the Kedro framework:

```mermaid
flowchart TD
    subgraph "Kedro Pipeline Execution"
        A["KedroSession"] --> B["Runner"]
        B --> C["Pipeline"]
        B --> D["DataCatalog"]
        C --> E["Nodes"]
        D --> F["Datasets"]
        B --> G["Task"]
        G --> E
        G --> F
    end
```

Sources: [kedro/runner/runner.py:60-106]()

The execution flow in the `AbstractRunner._run()` method follows these steps:

```mermaid
flowchart TD
    A["Validate catalog and nodes"] --> B["Set manager datasets"]
    B --> C["Calculate load counts and dependencies"]
    C --> D["Get executor pool"]
    D --> E{"Executor is None?"}
    E -- "Yes (Sequential)" --> F["Execute nodes sequentially"]
    E -- "No (Parallel/Thread)" --> G["Initialize execution loop"]
    G --> H["Find ready nodes"]
    H --> I["Submit Task futures"]
    I --> J["Wait for completed futures"]
    J --> K["Process completed nodes"]
    K --> L["Release unused datasets"]
    L --> M{"All nodes executed?"}
    M -- "No" --> H
    M -- "Yes" --> N["Complete execution"]
    F --> N
```

Sources: [kedro/runner/runner.py:216-285]()

## Node Execution Strategies

The three built-in runners employ different execution strategies:

### Sequential Execution

In `SequentialRunner`, nodes are executed one after another:

```mermaid
sequenceDiagram
    participant R as Runner
    participant N1 as Node 1
    participant N2 as Node 2
    participant N3 as Node 3
    
    R->>N1: Execute
    N1-->>R: Complete
    R->>N2: Execute
    N2-->>R: Complete
    R->>N3: Execute
    N3-->>R: Complete
```

### Parallel Execution

In `ParallelRunner` and `ThreadRunner`, independent nodes are executed concurrently:

```mermaid
sequenceDiagram
    participant R as Runner
    participant N1 as Node 1
    participant N2 as Node 2
    participant N3 as Node 3
    participant N4 as Node 4
    
    R->>N1: Execute
    R->>N2: Execute in parallel
    N1-->>R: Complete
    N2-->>R: Complete
    R->>N3: Execute
    R->>N4: Execute in parallel
    N3-->>R: Complete
    N4-->>R: Complete
```

Sources: [kedro/runner/runner.py:172-241](). [kedro/runner/parallel_runner.py:126-160](). [kedro/runner/thread_runner.py:75-100]()

## Runner Comparison

| Runner | Execution Method | Best For | Limitations |
|--------|-----------------|----------|-------------|
| SequentialRunner | Sequential | Simple pipelines, Limited RAM | Slower for pipelines with independent nodes |
| ParallelRunner | Multiprocessing | CPU-bound tasks, Independent nodes | Higher memory usage, Serialization requirements |
| ThreadRunner | Multithreading | I/O-bound tasks | Limited by Python's GIL for CPU-bound tasks |

Sources: [docs/source/nodes_and_pipelines/run_a_pipeline.md:4-47]()

## Dataset Management

An important responsibility of runners is managing dataset lifecycles to optimize memory usage:

```mermaid
flowchart TD
    A["Load Input Datasets"] --> B["Execute Node"]
    B --> C["Save Output Datasets"]
    C --> D["Update Dataset Load Counters"]
    D --> E{"Dataset Still Needed?"}
    E -- "Yes" --> F["Keep Dataset in Memory"]
    E -- "No" --> G["Release Dataset"]
```

The `_release_datasets()` method decrements load counts and releases datasets when they are no longer needed:

Sources: [kedro/runner/runner.py:347-361](). [tests/runner/test_sequential_runner.py:179-253](). [tests/runner/test_parallel_runner.py:284-373](). [tests/runner/test_thread_runner.py:163-247]()

## Error Handling and Recovery

When a node fails, the runner provides a mechanism to suggest how to resume the pipeline:

```mermaid
flowchart TD
    A["Node Execution Fails"] --> B["Identify Completed Nodes"]
    B --> C["Find Nodes with Persisted Inputs"]
    C --> D["Generate from-nodes Command"]
    D --> E["Display Recovery Suggestion"]
```

The implementation uses helper functions to identify the appropriate nodes to resume from. The `_find_nodes_to_resume_from()` function performs breadth-first search to find all nodes that need to run, including those with non-persistent inputs.

Sources: [kedro/runner/runner.py:305-344](). [kedro/runner/runner.py:406-564]()

## Performance Optimization

### Worker Count Calculation

Both `ParallelRunner` and `ThreadRunner` automatically calculate the optimal number of workers based on the pipeline structure. The calculation uses the formula: `len(pipeline.nodes) - len(pipeline.grouped_nodes) + 1`, which accounts for the fact that nodes in the same layer (group) cannot run in parallel due to dependencies.

For `ParallelRunner`, the result is limited by `self._max_workers`. On Windows, the maximum workers is capped at 61 due to `ProcessPoolExecutor` limitations.

Sources: [kedro/runner/parallel_runner.py:105-118](). [kedro/runner/thread_runner.py:55-71]()

### Asynchronous Dataset Loading and Saving

Both `SequentialRunner` and `ParallelRunner` support asynchronous loading and saving of datasets through the `Task` class, which can improve performance for nodes with multiple inputs/outputs. The `is_async` parameter is passed to the `Task` constructor.

`ThreadRunner` explicitly does not support asynchronous mode and will issue a warning if `is_async=True` is passed, setting it to `False` instead.

Sources: [kedro/runner/runner.py:54](). [kedro/runner/sequential_runner.py:58-62](). [kedro/runner/thread_runner.py:45-51]()

## ParallelRunner Specifics

`ParallelRunner` has special requirements due to its use of multiprocessing:

1. **Node Serialization**: All nodes must be serializable using `ForkingPickler.dumps()`. Lambda functions, nested functions, and closures are not allowed.
2. **Dataset Validation**: The catalog must implement `SharedMemoryCatalogProtocol` and call `validate_catalog()` to ensure datasets are compatible with multiprocessing.
3. **Shared Memory**: Uses `ParallelRunnerManager` to create shared `MemoryDataset` objects via `set_manager_datasets()`.

The `_validate_nodes()` method checks serialization by attempting to pickle each node, raising `AttributeError` for unsupported nodes.

Sources: [kedro/runner/parallel_runner.py:74-103](). [tests/runner/test_parallel_runner.py:139-217]()

## Creating Custom Runners

You can create custom runners by extending the `AbstractRunner` class. This requires implementing two abstract methods:

```mermaid
flowchart TD
    A["Extend AbstractRunner"] --> B["Implement _get_executor(max_workers)"]
    B --> C["Override _run() if needed"]
    C --> D["Add custom validation methods"]
    D --> E["Register via entry points or import"]
```

Key methods to implement:
- `_get_executor(max_workers)`: Return an `Executor` instance or `None` for sequential execution
- Optionally override `_validate_catalog()`, `_validate_nodes()`, or `_set_manager_datasets()`

The base `_run()` method in `AbstractRunner` provides common execution logic that works with any executor type.

Sources: [kedro/runner/runner.py:192-195](). [kedro/runner/runner.py:362-377]()

## Best Practices

1. **Choose the appropriate runner for your pipeline:**
   - For simple pipelines: `SequentialRunner` (default)
   - For CPU-bound pipelines with independent nodes: `ParallelRunner`
   - For I/O-bound pipelines: `ThreadRunner`

2. **Enable asynchronous loading/saving for performance:**
   ```bash
   kedro run --async
   ```
   Note: Not supported by `ThreadRunner`

3. **When using ParallelRunner:**
   - Use `SharedMemoryDataCatalog` instead of `DataCatalog`
   - Ensure all nodes use pure functions (no side effects)
   - Avoid lambda functions, nested functions, and closures
   - Ensure datasets are serializable and not marked `_SINGLE_PROCESS`
   - Configure multiprocessing context with `KEDRO_MP_CONTEXT` environment variable

4. **Performance optimization:**
   - Use `only_missing_outputs=True` to skip nodes with existing outputs
   - Let runners auto-calculate worker counts or tune `max_workers` manually
   - Monitor memory usage with dataset release mechanisms

Sources: [kedro/runner/parallel_runner.py:74-103](). [kedro/runner/thread_runner.py:45-51](). [tests/runner/test_parallel_runner.py:139-217]()

## Running a Pipeline

To run a pipeline with a specific runner, use the `kedro run` command with the `--runner` option:

```bash
# Sequential runner (default)
kedro run

# Parallel runner
kedro run --runner=ParallelRunner

# Thread runner
kedro run --runner=ThreadRunner

# With asynchronous loading/saving
kedro run --async

# Custom runner
kedro run --runner=my_package.my_runner.MyCustomRunner
```

Sources: [docs/source/nodes_and_pipelines/run_a_pipeline.md:4-132]()

The Runner System is a core component of Kedro that enables efficient execution of data pipelines while handling dependencies, optimizing resource usage, and providing different performance characteristics to suit various requirements.

---

# Page: Session and Context

# Session and Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kedro/framework/context/context.py](kedro/framework/context/context.py)
- [kedro/framework/hooks/specs.py](kedro/framework/hooks/specs.py)
- [kedro/framework/project/__init__.py](kedro/framework/project/__init__.py)
- [kedro/framework/session/session.py](kedro/framework/session/session.py)
- [kedro/templates/project/{{ cookiecutter.repo_name }}/src/{{ cookiecutter.python_package }}/settings.py](kedro/templates/project/{{ cookiecutter.repo_name }}/src/{{ cookiecutter.python_package }}/settings.py)
- [tests/framework/context/test_context.py](tests/framework/context/test_context.py)
- [tests/framework/project/test_settings.py](tests/framework/project/test_settings.py)
- [tests/framework/session/conftest.py](tests/framework/session/conftest.py)
- [tests/framework/session/test_session.py](tests/framework/session/test_session.py)
- [tests/framework/session/test_session_extension_hooks.py](tests/framework/session/test_session_extension_hooks.py)

</details>



This document covers Kedro's session and context management system, which handles project lifecycle orchestration and configuration access. The `KedroSession` manages the execution lifecycle of Kedro runs, while `KedroContext` provides access to project configuration, catalogs, and parameters.

For information about configuration loading mechanisms, see [Configuration System](#6). For details about pipeline execution strategies, see [Runner System](#4).

## Overview

Kedro's session and context system provides a two-layer architecture for project management:

- **KedroSession**: High-level orchestrator that manages the complete lifecycle of a Kedro run, including initialization, execution, and cleanup
- **KedroContext**: Configuration and resource manager that provides access to catalogs, parameters, and project settings

The session creates and manages the context, ensuring proper initialization order and resource cleanup.

### Session-Context Architecture

```mermaid
graph TB
    subgraph "Session Layer"
        A["KedroSession"] --> B["Session Store"]
        A --> C["Hook Manager"]
        A --> D["Config Loader"]
    end
    
    subgraph "Context Layer"
        E["KedroContext"] --> F["DataCatalog"]
        E --> G["Parameters"]
        E --> H["Credentials"]
    end
    
    subgraph "Configuration"
        I["settings.py"] --> J["CONTEXT_CLASS"]
        I --> K["CONFIG_LOADER_CLASS"]
        I --> L["SESSION_STORE_CLASS"]
    end
    
    A --> |"load_context()"| E
    D --> E
    C --> E
    J --> E
    K --> D
    L --> B
    
    E --> |"catalog property"| F
    E --> |"params property"| G
```

Sources: [kedro/framework/session/session.py:234-250](), [kedro/framework/context/context.py:164-206](), [kedro/framework/project/__init__.py:113-157]()

## KedroSession Lifecycle Management

The `KedroSession` class orchestrates the complete lifecycle of a Kedro project run, from initialization through execution to cleanup.

### Session Creation and Initialization

```mermaid
graph TD
    A["KedroSession.create()"] --> B["generate_timestamp()"]
    A --> C["validate_settings()"]
    A --> D["_create_hook_manager()"]
    A --> E["collect_session_data"]
    
    E --> F["project_path"]
    E --> G["session_id"]
    E --> H["CLI context"]
    E --> I["environment"]
    E --> J["runtime_params"]
    E --> K["git_info"]
    E --> L["username"]
    
    B --> G
    D --> M["Hook Registration"]
    M --> N["settings.HOOKS"]
    M --> O["plugin_entry_points"]
    
    E --> P["Session Store"]
    P --> Q["BaseSessionStore"]
```

Sources: [kedro/framework/session/session.py:131-193](), [kedro/framework/session/session.py:39-62](), [kedro/framework/session/session.py:65-71]()

### Session Run Execution

The session's `run()` method coordinates pipeline execution with comprehensive logging and hook integration:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `pipeline_name` | Name of pipeline to execute | `"__default__"` |
| `runner` | Execution strategy instance | `SequentialRunner()` |
| `tags` | Node filtering by tags | `None` |
| `node_names` | Specific nodes to run | `None` |
| `from_nodes`/`to_nodes` | Pipeline boundaries | `None` |
| `load_versions` | Dataset version constraints | `None` |

```mermaid
graph TD
    A["session.run()"] --> B["Check _run_called"]
    B --> |"if True"| C["KedroSessionError"]
    B --> |"if False"| D["load_context()"]
    
    D --> E["Get pipeline from registry"]
    E --> F["Filter pipeline"]
    F --> G["Create record_data"]
    
    G --> H["before_pipeline_run hook"]
    H --> I["runner.run()"]
    I --> |"success"| J["after_pipeline_run hook"]
    I --> |"error"| K["on_pipeline_error hook"]
    
    J --> L["Return run_result"]
    K --> M["Re-raise exception"]
    
    I --> N["Set _run_called = True"]
```

Sources: [kedro/framework/session/session.py:280-432](), [kedro/framework/session/session.py:332-337]()

## KedroContext Configuration Management

The `KedroContext` class provides centralized access to project configuration and resources, serving as the primary interface for accessing catalogs, parameters, and credentials.

### Context Initialization

```mermaid
graph LR
    A["KedroContext.__init__"] --> B["project_path"]
    A --> C["config_loader"]
    A --> D["env"]
    A --> E["package_name"]
    A --> F["hook_manager"]
    A --> G["runtime_params"]
    
    B --> H["Path normalization"]
    H --> I["_expand_full_path()"]
    
    G --> J["deepcopy()"]
    J --> K["Isolated runtime params"]
```

Sources: [kedro/framework/context/context.py:163-194](), [kedro/framework/context/context.py:144-145]()

### Resource Access Properties

The context provides lazy-loaded access to key project resources:

```mermaid
graph TD
    A["KedroContext"] --> B["catalog property"]
    A --> C["params property"]
    
    B --> D["_get_catalog()"]
    D --> E["config_loader['catalog']"]
    D --> F["_convert_paths_to_absolute_posix()"]
    D --> G["_get_config_credentials()"]
    D --> H["DataCatalog.from_config()"]
    D --> I["_get_parameters()"]
    D --> J["_validate_transcoded_datasets()"]
    D --> K["after_catalog_created hook"]
    
    C --> L["config_loader['parameters']"]
    C --> M["_update_nested_dict()"]
    M --> N["runtime_params override"]
    
    L --> |"MissingConfigException"| O["Warning + empty dict"]
```

Sources: [kedro/framework/context/context.py:196-222](), [kedro/framework/context/context.py:224-273](), [kedro/framework/context/context.py:275-305]()

### Parameter Processing

The context processes parameters into multiple formats for different use cases:

```mermaid
graph TD
    A["_get_parameters()"] --> B["self.params"]
    B --> C["parameters dict"]
    
    C --> D["params:param_name"]
    C --> E["params:nested.param"]
    
    D --> F["Full parameter objects"]
    E --> G["Individual nested values"]
    
    H["Example"] --> I["param_name = {'b': 1}"]
    I --> J["params:param_name = {'b': 1}"]
    I --> K["params:param_name.b = 1"]
```

Sources: [kedro/framework/context/context.py:275-305](), [kedro/framework/context/context.py:281-300]()

## Session-Context Integration Patterns

### Context Loading Pattern

The session creates contexts on-demand using the configured context class and passes all necessary dependencies:

```python
# In KedroSession.load_context()
context_class = settings.CONTEXT_CLASS
context = context_class(
    package_name=self._package_name,
    project_path=self._project_path,
    config_loader=config_loader,
    env=env,
    runtime_params=runtime_params,
    hook_manager=self._hook_manager,
)
```

Sources: [kedro/framework/session/session.py:234-250]()

### Configuration Loader Integration

Both session and context work with the same config loader instance, ensuring consistency:

```mermaid
graph LR
    A["KedroSession"] --> B["_get_config_loader()"]
    B --> C["CONFIG_LOADER_CLASS"]
    C --> D["OmegaConfigLoader"]
    
    A --> |"load_context()"| E["KedroContext"]
    E --> F["config_loader instance"]
    
    F --> G["catalog config"]
    F --> H["parameters config"]
    F --> I["credentials config"]
    
    D --> |"shared instance"| F
```

Sources: [kedro/framework/session/session.py:252-263](), [kedro/framework/context/context.py:239](), [kedro/framework/context/context.py:309-316]()

## Configuration and Customization

### Settings-Based Customization

The session and context system can be customized through project settings:

| Setting | Purpose | Default |
|---------|---------|---------|
| `CONTEXT_CLASS` | Custom context implementation | `KedroContext` |
| `SESSION_STORE_CLASS` | Session data persistence | `BaseSessionStore` |
| `SESSION_STORE_ARGS` | Store configuration | `{}` |
| `CONFIG_LOADER_CLASS` | Configuration loading strategy | `OmegaConfigLoader` |
| `CONFIG_LOADER_ARGS` | Loader configuration | `{"base_env": "base", "default_run_env": "local"}` |

Sources: [kedro/framework/project/__init__.py:119-141](), [kedro/templates/project/{{ cookiecutter.repo_name }}/src/{{ cookiecutter.python_package }}/settings.py:14-46]()

### Hook Integration Points

The session and context provide multiple hook integration points for extending functionality:

```mermaid
graph TD
    A["Session Hooks"] --> B["before_pipeline_run"]
    A --> C["after_pipeline_run"]
    A --> D["on_pipeline_error"]
    
    E["Context Hooks"] --> F["after_context_created"]
    E --> G["after_catalog_created"]
    
    H["Session Run"] --> I["before_pipeline_run hook"]
    I --> J["Context Creation"]
    J --> K["after_context_created hook"]
    K --> L["Catalog Creation"]
    L --> M["after_catalog_created hook"]
    M --> N["Pipeline Execution"]
    N --> O["after_pipeline_run hook"]
```

Sources: [kedro/framework/hooks/specs.py:135-244](), [kedro/framework/hooks/specs.py:294-308](), [kedro/framework/session/session.py:405-431]()

### Error Handling and Session State

The session maintains strict state management to ensure clean execution:

- Only one `run()` call allowed per session instance
- Automatic exception logging to session store
- Context manager protocol for proper cleanup
- Session data persistence through configurable store backends

Sources: [kedro/framework/session/session.py:332-337](), [kedro/framework/session/session.py:214-223](), [kedro/framework/session/session.py:272-278](), [kedro/framework/session/session.py:195-212]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kedro/config/__init__.py](kedro/config/__init__.py)
- [kedro/config/abstract_config.py](kedro/config/abstract_config.py)
- [kedro/config/omegaconf_config.py](kedro/config/omegaconf_config.py)
- [kedro/templates/project/{{ cookiecutter.repo_name }}/tests/test_run.py](kedro/templates/project/{{ cookiecutter.repo_name }}/tests/test_run.py)
- [tests/config/test_omegaconf_config.py](tests/config/test_omegaconf_config.py)

</details>



## Purpose and Scope

The Configuration System provides a flexible framework for loading, merging, and managing configuration files across different environments in Kedro projects. It handles loading of YAML and JSON configuration files from multiple sources, supports variable interpolation, environment-specific overrides, and integrates with OmegaConf for advanced configuration management.

This system primarily manages project-level configurations including data catalogs, parameters, credentials, and custom configuration types. For information about project lifecycle management, see [Session and Context](#5). For data catalog management, see [Data Management: I/O and DataCatalog](#2).

## Architecture Overview

The configuration system is built around a modular architecture with abstract base classes and concrete implementations:

```mermaid
graph TD
    subgraph "Configuration Loading"
        A[AbstractConfigLoader] --> B[OmegaConfigLoader]
        B --> C["OmegaConf Integration"]
    end
    
    subgraph "Configuration Sources"
        D["conf/base/"] --> E["catalog.yml"]
        D --> F["parameters.yml"]
        D --> G["credentials.yml"]
        D --> H["globals.yml"]
        I["conf/local/"] --> J["catalog.yml"]
        I --> K["parameters.yml"]
        I --> L["credentials.yml"]
    end
    
    subgraph "Loading Process"
        M["config_patterns"] --> N["Pattern Matching"]
        N --> O["File Discovery"]
        O --> P["Config Merging"]
        P --> Q["Variable Interpolation"]
    end
    
    subgraph "Output"
        R["Merged Configuration"]
        Q --> R
    end
    
    B --> M
    D --> O
    I --> O
    C --> Q
    
    style A fill:#f9f9f9
    style B fill:#e8f4f8
    style R fill:#f0f8f0
```

Sources: [kedro/config/abstract_config.py:12-41](), [kedro/config/omegaconf_config.py:42-89]()

## AbstractConfigLoader Base Class

The `AbstractConfigLoader` class defines the interface for all configuration loaders in Kedro. It extends `UserDict` to provide dictionary-like access to configuration data:

| Method/Property | Description | Purpose |
|----------------|-------------|---------|
| `__init__` | Initialize with conf_source, env, runtime_params | Set up loader configuration |
| `get` | Retrieve configuration by key with optional default | Safe configuration access |
| `conf_source` | Path to configuration directory | Root configuration location |
| `env` | Current environment name | Environment-specific loading |
| `runtime_params` | Runtime parameter overrides | Dynamic configuration |

The base class also defines key exceptions:
- `BadConfigException`: Raised for syntax or formatting errors
- `MissingConfigException`: Raised when configuration files cannot be found

```mermaid
graph LR
    subgraph "AbstractConfigLoader Interface"
        A["AbstractConfigLoader"] --> B["__init__(conf_source, env, runtime_params)"]
        A --> C["get(key, default)"]
        A --> D["conf_source: str | Path"]
        A --> E["env: str | None"]
        A --> F["runtime_params: dict"]
    end
    
    subgraph "Exception Hierarchy"
        G["BadConfigException"] --> H["Configuration syntax errors"]
        I["MissingConfigException"] --> J["Missing configuration files"]
    end
    
    A --> G
    A --> I
    
    style A fill:#f9f9f9
    style G fill:#ffe6e6
    style I fill:#ffe6e6
```

Sources: [kedro/config/abstract_config.py:12-55]()

## OmegaConfigLoader Implementation

The `OmegaConfigLoader` is the primary configuration loader implementation, built on top of OmegaConf. It provides advanced features including variable interpolation, environment merging, and custom resolvers:

### Key Components

```mermaid
graph TD
    subgraph "OmegaConfigLoader Components"
        A["OmegaConfigLoader"] --> B["config_patterns"]
        A --> C["merge_strategy"]
        A --> D["custom_resolvers"]
        A --> E["_fs: AbstractFileSystem"]
        
        B --> F["catalog: ['catalog*', 'catalog*/**', '**/catalog*']"]
        B --> G["parameters: ['parameters*', 'parameters*/**', '**/parameters*']"]
        B --> H["credentials: ['credentials*', 'credentials*/**', '**/credentials*']"]
        B --> I["globals: ['globals.yml']"]
        
        C --> J["MergeStrategies.SOFT"]
        C --> K["MergeStrategies.DESTRUCTIVE"]
        
        D --> L["globals resolver"]
        D --> M["runtime_params resolver"]
        D --> N["Custom user resolvers"]
    end
    
    style A fill:#e8f4f8
    style B fill:#f0f8f0
    style C fill:#fff8e1
    style D fill:#f3e5f5
```

Sources: [kedro/config/omegaconf_config.py:91-169](), [kedro/config/omegaconf_config.py:135-141]()

### Configuration Loading Process

The loading process follows a systematic approach to discover, load, and merge configuration files:

```mermaid
sequenceDiagram
    participant Client
    participant OmegaConfigLoader
    participant FileSystem
    participant OmegaConf
    
    Client->>OmegaConfigLoader: __getitem__("catalog")
    OmegaConfigLoader->>OmegaConfigLoader: Check config_patterns["catalog"]
    OmegaConfigLoader->>FileSystem: glob(base_path/patterns)
    FileSystem-->>OmegaConfigLoader: List of config files
    OmegaConfigLoader->>OmegaConf: load(file) for each file
    OmegaConf-->>OmegaConfigLoader: Parsed config
    OmegaConfigLoader->>OmegaConfigLoader: _check_duplicates()
    OmegaConfigLoader->>FileSystem: glob(env_path/patterns)
    FileSystem-->>OmegaConfigLoader: Environment config files
    OmegaConfigLoader->>OmegaConfigLoader: _merge_configs()
    OmegaConfigLoader->>OmegaConf: resolve(interpolations)
    OmegaConf-->>OmegaConfigLoader: Resolved config
    OmegaConfigLoader-->>Client: Merged configuration dict
```

Sources: [kedro/config/omegaconf_config.py:176-271](), [kedro/config/omegaconf_config.py:288-381]()

## Configuration Patterns and Environments

### Environment Structure

Kedro's configuration system supports environment-specific configurations with a hierarchical override system:

| Environment | Purpose | Default Patterns |
|------------|---------|------------------|
| `base` | Default configurations | Applied first |
| `local` | Development environment | Overrides base |
| `prod` | Production environment | Overrides base |
| Custom environments | User-defined | Overrides base |

### Configuration Patterns

The system uses glob patterns to discover configuration files:

| Configuration Type | Default Patterns | Purpose |
|-------------------|------------------|---------|
| `catalog` | `["catalog*", "catalog*/**", "**/catalog*"]` | Dataset definitions |
| `parameters` | `["parameters*", "parameters*/**", "**/parameters*"]` | Pipeline parameters |
| `credentials` | `["credentials*", "credentials*/**", "**/credentials*"]` | Sensitive data |
| `globals` | `["globals.yml"]` | Global variables |

Sources: [kedro/config/omegaconf_config.py:135-141]()

### File Discovery and Loading

```mermaid
graph LR
    subgraph "Configuration Discovery"
        A["conf_source"] --> B["base_env/"]
        A --> C["run_env/"]
        
        B --> D["catalog.yml"]
        B --> E["parameters.yml"]
        B --> F["subdirs/nested.yml"]
        
        C --> G["catalog.yml"]
        C --> H["parameters.yml"]
        C --> I["credentials.yml"]
    end
    
    subgraph "Loading Order"
        J["1. Load base configs"] --> K["2. Load env configs"]
        K --> L["3. Merge with strategy"]
        L --> M["4. Apply interpolation"]
    end
    
    D --> J
    E --> J
    F --> J
    G --> K
    H --> K
    I --> K
```

Sources: [kedro/config/omegaconf_config.py:214-271]()

## Variable Interpolation and Resolvers

### Built-in Resolvers

OmegaConfigLoader provides several built-in resolvers for variable interpolation:

| Resolver | Syntax | Purpose | Example |
|----------|--------|---------|---------|
| `globals` | `${globals:key}` | Reference global variables | `${globals:dataset_type}` |
| `runtime_params` | `${runtime_params:key}` | Reference runtime parameters | `${runtime_params:env}` |
| `oc.env` | `${oc.env:VAR}` | Environment variables (credentials only) | `${oc.env:DB_PASSWORD}` |

### Globals Resolver Implementation

```mermaid
graph TD
    subgraph "Globals Resolution Process"
        A["globals.yml"] --> B["_globals cache"]
        C["${globals:key}"] --> D["_get_globals_value()"]
        D --> E["OmegaConf.select()"]
        E --> F["Return value or default"]
        
        B --> E
        
        G["${globals:nested.key,default}"] --> D
        H["InterpolationResolutionError"] --> I["Key not found, no default"]
        
        D --> H
    end
    
    style A fill:#f0f8f0
    style D fill:#e8f4f8
    style H fill:#ffe6e6
```

Sources: [kedro/config/omegaconf_config.py:469-487](), [kedro/config/omegaconf_config.py:454-467]()

### Custom Resolvers

Users can register custom resolvers for advanced interpolation:

```mermaid
graph LR
    subgraph "Custom Resolver Registration"
        A["custom_resolvers dict"] --> B["_register_new_resolvers()"]
        B --> C["OmegaConf.register_new_resolver()"]
        
        D["Custom Function"] --> A
        E["Resolver Name"] --> A
    end
    
    subgraph "Resolution Process"
        F["${custom:arg1,arg2}"] --> G["OmegaConf.resolve()"]
        G --> H["Call custom function"]
        H --> I["Return result"]
    end
    
    C --> G
    
    style A fill:#f3e5f5
    style D fill:#f0f8f0
```

Sources: [kedro/config/omegaconf_config.py:505-511](), [kedro/config/omegaconf_config.py:145-148]()

## Merge Strategies

The configuration system supports different strategies for merging environment-specific configurations with base configurations:

### Strategy Types

| Strategy | Behavior | Use Case |
|----------|----------|----------|
| `DESTRUCTIVE` (default) | Environment configs override entire top-level keys | Simple overrides |
| `SOFT` | Deep merge of nested structures | Preserving nested configurations |

### Merge Strategy Implementation

```mermaid
graph TD
    subgraph "Merge Strategy Selection"
        A["merge_strategy config"] --> B["MergeStrategies enum"]
        B --> C["SOFT"]
        B --> D["DESTRUCTIVE"]
        
        C --> E["_soft_merge()"]
        D --> F["_destructive_merge()"]
        
        E --> G["OmegaConf.merge()"]
        F --> H["dict.update()"]
    end
    
    subgraph "Strategy Effects"
        I["Base: {a: {x: 1, y: 2}}"] --> J["Env: {a: {y: 3}}"]
        
        J --> K["SOFT: {a: {x: 1, y: 3}}"]
        J --> L["DESTRUCTIVE: {a: {y: 3}}"]
    end
    
    G --> K
    H --> L
    
    style C fill:#e8f5e8
    style D fill:#fff3e0
    style K fill:#e8f5e8
    style L fill:#fff3e0
```

Sources: [kedro/config/omegaconf_config.py:31-39](), [kedro/config/omegaconf_config.py:566-587]()

## File System Support

### Supported Protocols

The configuration system supports loading from various file systems and protocols:

| Protocol | Description | Example |
|----------|-------------|---------|
| `file` | Local file system | `/path/to/conf` |
| `s3` | Amazon S3 | `s3://bucket/conf/` |
| `gs` | Google Cloud Storage | `gs://bucket/conf/` |
| `tar` | TAR archives | `config.tar.gz` |
| `zip` | ZIP archives | `config.zip` |
| `http/https` | HTTP protocols | `https://example.com/conf/` |

### File System Initialization

```mermaid
graph TD
    subgraph "File System Detection"
        A["conf_source path"] --> B["_initialise_filesystem_and_protocol()"]
        B --> C["Check MIME type"]
        C --> D["application/x-tar"]
        C --> E["application/zip"]
        C --> F["Parse protocol"]
        
        D --> G["fsspec.filesystem('tar')"]
        E --> H["fsspec.filesystem('zip')"]
        F --> I["fsspec.filesystem(protocol)"]
        F --> J["fsspec.filesystem('file')"]
    end
    
    subgraph "Protocol Types"
        K["CLOUD_PROTOCOLS"] --> L["s3, gs, azure, etc."]
        M["HTTP_PROTOCOLS"] --> N["http, https"]
        O["Archive Types"] --> P["tar, zip"]
    end
    
    G --> O
    H --> O
    I --> K
    I --> M
    J --> Q["Local file system"]
    
    style B fill:#e8f4f8
    style K fill:#f3e5f5
    style M fill:#fff3e0
```

Sources: [kedro/config/omegaconf_config.py:383-410](), [kedro/config/omegaconf_config.py:152-159]()

## Integration Points

### KedroContext Integration

The configuration system integrates with `KedroContext` to provide project-wide configuration access:

```mermaid
graph LR
    subgraph "Integration Flow"
        A["KedroContext"] --> B["CONFIG_LOADER_CLASS"]
        B --> C["OmegaConfigLoader"]
        C --> D["config_loader instance"]
        
        D --> E["catalog config"]
        D --> F["parameters config"]
        D --> G["credentials config"]
        
        E --> H["DataCatalog"]
        F --> I["Pipeline parameters"]
        G --> J["Dataset credentials"]
    end
    
    style A fill:#e1f5fe
    style C fill:#e8f4f8
    style H fill:#f3e5f5
```

Sources: [kedro/config/omegaconf_config.py:79-88]()

### Runtime Parameter Handling

Runtime parameters provide dynamic configuration overrides:

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Parameter injection | `runtime_params` argument | Override configuration at runtime |
| Resolver access | `${runtime_params:key}` | Reference runtime values in configs |
| Parameter-only scope | Limited to `parameters` config type | Prevent unintended propagation |

```mermaid
graph TD
    subgraph "Runtime Parameters Flow"
        A["kedro run --params=..."] --> B["runtime_params dict"]
        B --> C["OmegaConfigLoader(runtime_params)"]
        C --> D["_register_runtime_params_resolver()"]
        D --> E["${runtime_params:key} resolution"]
        E --> F["parameters config only"]
        
        G["Other config types"] --> H["runtime_params ignored"]
    end
    
    style B fill:#fff3e0
    style F fill:#e8f5e8
    style H fill:#f5f5f5
```

Sources: [kedro/config/omegaconf_config.py:462-502](), [kedro/config/omegaconf_config.py:369-373]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [features/run.feature](features/run.feature)
- [features/steps/cli_steps.py](features/steps/cli_steps.py)
- [kedro/framework/cli/cli.py](kedro/framework/cli/cli.py)
- [kedro/framework/cli/jupyter.py](kedro/framework/cli/jupyter.py)
- [kedro/framework/cli/project.py](kedro/framework/cli/project.py)
- [kedro/framework/cli/utils.py](kedro/framework/cli/utils.py)
- [tests/framework/cli/conftest.py](tests/framework/cli/conftest.py)
- [tests/framework/cli/test_cli.py](tests/framework/cli/test_cli.py)
- [tests/framework/cli/test_jupyter.py](tests/framework/cli/test_jupyter.py)
- [tests/framework/cli/test_project.py](tests/framework/cli/test_project.py)

</details>



This document covers the Kedro CLI system architecture, including command discovery, loading mechanisms, and the hierarchical structure of global and project-specific commands. The CLI serves as the primary entry point for all Kedro operations, orchestrating project management, pipeline execution, and integration with external tools.

For information about specific project commands like `kedro run`, see [Project Commands](#7.1). For pipeline management commands, see [Pipeline Management Commands](#7.2). For project creation and templates, see [Project Starters](#7.3).

## Architecture Overview

The Kedro CLI system is built around a hierarchical command structure that dynamically discovers and loads commands from plugins and built-in modules. The system distinguishes between global commands (available anywhere) and project-specific commands (only available within Kedro projects).

The main entry point is the `main()` function in [kedro/framework/cli/cli.py:254-261](), which creates a `KedroCLI` instance and delegates command execution to it.

```mermaid
graph TB
    subgraph "CLI Entry Point"
        main_func["main()"]
        find_kedro_project["find_kedro_project()"]
        KedroCLI_init["KedroCLI.__init__()"]
    end
    
    subgraph "Project Detection"
        is_kedro_project["is_kedro_project()"]
        bootstrap_project["bootstrap_project()"]
        ProjectMetadata["ProjectMetadata"]
    end
    
    subgraph "Command Groups Assembly"
        global_groups_prop["KedroCLI.global_groups"]
        project_groups_prop["KedroCLI.project_groups"]
        CommandCollection_init["CommandCollection.__init__()"]
    end
    
    subgraph "Global Commands"
        cli_info["cli (info, version)"]
        global_commands["global_commands (new, starter)"]
        global_plugins["load_entry_points('global')"]
    end
    
    subgraph "Project Commands"
        project_commands_lazy["project_commands (LazyGroup)"]
        project_plugins["load_entry_points('project')"]
        custom_cli["custom cli.py"]
    end
    
    subgraph "Lazy Command Mapping"
        lazy_run["'run': 'kedro.framework.cli.project.run'"]
        lazy_jupyter["'jupyter': 'kedro.framework.cli.jupyter.jupyter'"]
        lazy_pipeline["'pipeline': 'kedro.framework.cli.pipeline.pipeline'"]
        lazy_catalog["'catalog': 'kedro.framework.cli.catalog.catalog'"]
        lazy_package["'package': 'kedro.framework.cli.project.package'"]
        lazy_ipython["'ipython': 'kedro.framework.cli.project.ipython'"]
        lazy_registry["'registry': 'kedro.framework.cli.registry.registry'"]
    end
    
    main_func --> find_kedro_project
    find_kedro_project --> KedroCLI_init
    KedroCLI_init --> is_kedro_project
    is_kedro_project --> bootstrap_project
    bootstrap_project --> ProjectMetadata
    
    KedroCLI_init --> CommandCollection_init
    CommandCollection_init --> global_groups_prop
    CommandCollection_init --> project_groups_prop
    
    global_groups_prop --> cli_info
    global_groups_prop --> global_plugins
    global_groups_prop --> global_commands
    
    project_groups_prop --> custom_cli
    project_groups_prop --> project_plugins
    project_groups_prop --> project_commands_lazy
    
    project_commands_lazy --> lazy_run
    project_commands_lazy --> lazy_jupyter
    project_commands_lazy --> lazy_pipeline
    project_commands_lazy --> lazy_catalog
    project_commands_lazy --> lazy_package
    project_commands_lazy --> lazy_ipython
    project_commands_lazy --> lazy_registry
```

Sources: [kedro/framework/cli/cli.py:254-261](), [kedro/framework/cli/cli.py:126-141](), [kedro/framework/cli/cli.py:89-104](), [kedro/framework/cli/utils.py:35-43]()

## Command Discovery and Loading

The CLI system uses Python entry points to discover commands from plugins and built-in modules. The `load_entry_points` function handles the discovery process, while `LazyGroup` provides lazy loading of commands to improve startup performance.

```mermaid
graph TB
    subgraph "Entry Point Groups"
        ENTRY_POINT_GROUPS["ENTRY_POINT_GROUPS"]
        global_group["'global': 'kedro.global_commands'"]
        project_group["'project': 'kedro.project_commands'"]
        init_group["'init': 'kedro.init'"]
        hooks_group["'hooks': 'kedro.hooks'"]
        cli_hooks_group["'cli_hooks': 'kedro.cli_hooks'"]
    end
    
    subgraph "Loading Process"
        _get_entry_points["_get_entry_points()"]
        _safe_load_entry_point["_safe_load_entry_point()"]
        load_entry_points["load_entry_points()"]
    end
    
    subgraph "Lazy Loading"
        LazyGroup["LazyGroup"]
        lazy_subcommands["lazy_subcommands dict"]
        _lazy_load["_lazy_load()"]
        import_module["import_module()"]
    end
    
    subgraph "Command Resolution"
        list_commands["list_commands()"]
        get_command["get_command()"]
        resolve_command["resolve_command()"]
    end
    
    ENTRY_POINT_GROUPS --> global_group
    ENTRY_POINT_GROUPS --> project_group
    ENTRY_POINT_GROUPS --> init_group
    ENTRY_POINT_GROUPS --> hooks_group
    ENTRY_POINT_GROUPS --> cli_hooks_group
    
    global_group --> _get_entry_points
    project_group --> _get_entry_points
    _get_entry_points --> _safe_load_entry_point
    _safe_load_entry_point --> load_entry_points
    
    lazy_subcommands --> LazyGroup
    LazyGroup --> list_commands
    LazyGroup --> get_command
    get_command --> _lazy_load
    _lazy_load --> import_module
    
    resolve_command --> get_command
```

Sources: [kedro/framework/cli/utils.py:355-374](), [kedro/framework/cli/utils.py:510-547](), [kedro/framework/cli/utils.py:332-336]()

## Command Groups Structure

The CLI organizes commands into two main categories: global commands and project-specific commands. Each category can contain multiple command groups from different sources.

| Command Type | Description | Entry Point Group | Available When | Examples |
|--------------|-------------|------------------|----------------|----------|
| Global Commands | Available everywhere | `kedro.global_commands` | Always | `info`, `version`, `new`, `starter` |
| Project Commands | Require Kedro project | `kedro.project_commands` | Inside project directory | `run`, `jupyter`, `package`, `pipeline` |
| Init Hooks | Initialization hooks | `kedro.init` | At startup | Plugin initialization |
| CLI Hooks | Command lifecycle hooks | `kedro.cli_hooks` | During command execution | Pre/post command hooks |

### Command Resolution Hierarchy

The `KedroCLI` class manages command resolution through a specific hierarchy where later sources override earlier ones:

```mermaid
graph TB
    subgraph "Global Commands Hierarchy"
        cli_group["cli (info, version)"]
        global_entry_points["load_entry_points('global')"]
        global_commands_group["global_commands (new, starter)"]
    end
    
    subgraph "Project Commands Hierarchy"
        project_commands_builtin["project_commands (built-in)"]
        project_entry_points["load_entry_points('project')"] 
        custom_cli_py["custom cli.py"]
    end
    
    subgraph "LazyGroup Commands"
        lazy_subcommands_dict["`lazy_subcommands = {`<br/>`'registry': 'kedro.framework.cli.registry.registry',`<br/>`'catalog': 'kedro.framework.cli.catalog.catalog',`<br/>`'ipython': 'kedro.framework.cli.project.ipython',`<br/>`'run': 'kedro.framework.cli.project.run',`<br/>`'package': 'kedro.framework.cli.project.package',`<br/>`'jupyter': 'kedro.framework.cli.jupyter.jupyter',`<br/>`'pipeline': 'kedro.framework.cli.pipeline.pipeline'`<br/>`}`"]
    end
    
    subgraph "Override Priority"
        override_arrow1["Lower Priority"]
        override_arrow2["Higher Priority"]
    end
    
    cli_group --> global_entry_points
    global_entry_points --> global_commands_group
    
    project_commands_builtin --> project_entry_points
    project_entry_points --> custom_cli_py
    
    project_commands_builtin --> lazy_subcommands_dict
    
    override_arrow1 --> override_arrow2
```

### Project Command Loading Logic

The project command loading follows this decision tree in [kedro/framework/cli/cli.py:229-251]():

```mermaid
flowchart TD
    check_metadata["self._metadata exists?"]
    return_empty["return []"]
    load_plugins["plugins = load_entry_points('project')"]
    try_import["try: import {package_name}.cli"]
    import_success["Import successful?"]
    has_cli_attr["hasattr(project_cli, 'cli')?"]
    raise_error["raise KedroCliError"]
    return_with_custom["return [user_defined, *plugins, project_commands]"]
    return_without_custom["return [*plugins, project_commands]"]
    
    check_metadata -->|No| return_empty
    check_metadata -->|Yes| load_plugins
    load_plugins --> try_import
    try_import --> import_success
    import_success -->|No (ModuleNotFoundError)| return_without_custom
    import_success -->|Yes| has_cli_attr
    has_cli_attr -->|No| raise_error
    has_cli_attr -->|Yes| return_with_custom
```

Sources: [kedro/framework/cli/cli.py:213-251](), [kedro/framework/cli/cli.py:89-104](), [kedro/framework/cli/cli.py:131-135]()

## Key Components and Responsibilities

### KedroCLI Class

The `KedroCLI` class extends `CommandCollection` and serves as the main orchestrator for command discovery and execution.

**Key Methods:**
- `__init__`: Initializes project metadata and CLI hook manager
- `global_groups`: Returns global command groups from plugins and built-ins
- `project_groups`: Returns project command groups based on project detection
- `main`: Handles command execution with hook integration

### CommandCollection Class

The `CommandCollection` class merges multiple command groups and provides command resolution with suggestion capabilities.

**Key Features:**
- Merges commands from multiple sources with precedence rules
- Provides command suggestions for typos using `difflib.get_close_matches`
- Handles help text aggregation from multiple sources
- Supports grouped command display

### LazyGroup Class

The `LazyGroup` class provides lazy loading of commands to improve CLI startup performance by only importing command modules when they are actually invoked.

**Key Methods and Attributes:**
- `lazy_subcommands`: Dictionary mapping command names to import paths
- `_lazy_load()`: Dynamically imports and returns command objects  
- `list_commands()`: Lists both regular and lazy commands
- `get_command()`: Resolves commands with lazy loading support

```mermaid
graph TB
    subgraph "LazyGroup Initialization"
        LazyGroup_init["LazyGroup.__init__()"]
        lazy_subcommands_param["lazy_subcommands parameter"]
        store_mapping["self.lazy_subcommands = lazy_subcommands"]
    end
    
    subgraph "Command Discovery"
        list_commands_call["list_commands(ctx)"]
        base_commands["base = super().list_commands(ctx)"]
        lazy_keys["lazy = sorted(self.lazy_subcommands.keys())"]
        return_combined["return base + lazy"]
    end
    
    subgraph "Command Resolution"
        get_command_call["get_command(ctx, cmd_name)"]
        check_lazy["cmd_name in self.lazy_subcommands?"]
        _lazy_load_call["self._lazy_load(cmd_name)"]
        super_get_command["super().get_command(ctx, cmd_name)"]
    end
    
    subgraph "Lazy Loading Process"
        import_path_lookup["import_path = self.lazy_subcommands[cmd_name]"]
        rsplit_call["modname, cmd_object_name = import_path.rsplit('.', 1)"]
        import_module_call["mod = import_module(modname)"]
        getattr_call["cmd_object = getattr(mod, cmd_object_name)"]
        return_object["return cmd_object"]
    end
    
    LazyGroup_init --> lazy_subcommands_param
    lazy_subcommands_param --> store_mapping
    
    list_commands_call --> base_commands
    list_commands_call --> lazy_keys
    base_commands --> return_combined
    lazy_keys --> return_combined
    
    get_command_call --> check_lazy
    check_lazy -->|Yes| _lazy_load_call
    check_lazy -->|No| super_get_command
    
    _lazy_load_call --> import_path_lookup
    import_path_lookup --> rsplit_call
    rsplit_call --> import_module_call
    import_module_call --> getattr_call
    getattr_call --> return_object
```

### Actual Lazy Commands Mapping

The project commands `LazyGroup` in [kedro/framework/cli/cli.py:89-104]() defines these lazy command mappings:

| Command | Module Path | Function/Object |
|---------|-------------|-----------------|
| `registry` | `kedro.framework.cli.registry` | `registry` |
| `catalog` | `kedro.framework.cli.catalog` | `catalog` |
| `ipython` | `kedro.framework.cli.project` | `ipython` |
| `run` | `kedro.framework.cli.project` | `run` |
| `package` | `kedro.framework.cli.project` | `package` |
| `jupyter` | `kedro.framework.cli.jupyter` | `jupyter` |
| `pipeline` | `kedro.framework.cli.pipeline` | `pipeline` |

Sources: [kedro/framework/cli/utils.py:510-547](), [kedro/framework/cli/cli.py:89-104](), [kedro/framework/cli/utils.py:526-546]()

## Plugin System Integration

The CLI system integrates with Kedro's plugin architecture through entry points, allowing plugins to register commands and hooks.

### Entry Point Groups

The `ENTRY_POINT_GROUPS` constant defines the available entry point groups:

```python
ENTRY_POINT_GROUPS = {
    "global": "kedro.global_commands",
    "project": "kedro.project_commands", 
    "init": "kedro.init",
    "line_magic": "kedro.line_magic",
    "hooks": "kedro.hooks",
    "cli_hooks": "kedro.cli_hooks",
    "starters": "kedro.starters",
}
```

### Plugin Command Discovery

The `load_entry_points` function discovers and loads commands from plugins:

1. **Discovery**: Uses `importlib_metadata.entry_points()` to find registered entry points
2. **Loading**: Safely loads each entry point using `_safe_load_entry_point`
3. **Error Handling**: Logs warnings for failed entry points without stopping execution
4. **Integration**: Returns loaded command groups for integration with the CLI

### CLI Hooks

The CLI system supports hooks for command lifecycle events through the `_cli_hook_manager` in [kedro/framework/cli/cli.py:135]():

- `before_command_run`: Called before any command execution
- `after_command_run`: Called after command completion with exit code

```mermaid
graph TB
    subgraph "Hook Manager Setup"
        KedroCLI_init["KedroCLI.__init__()"]
        get_cli_hook_manager["get_cli_hook_manager()"]
        cli_hook_manager_attr["self._cli_hook_manager"]
    end
    
    subgraph "Command Execution Flow"
        main_method["KedroCLI.main()"]
        parse_sys_argv["args = sys.argv[1:] if args is None else list(args)"]
        before_hook_call["self._cli_hook_manager.hook.before_command_run()"]
        try_block["try: super().main()"]
        catch_SystemExit["except SystemExit as exc"]
        catch_Exception["except Exception"]
        after_hook_success["hook.after_command_run(exit_code=exc.code)"]
        after_hook_error["hook.after_command_run(exit_code=1)"]
    end
    
    subgraph "Hook Parameters"
        project_metadata_param["project_metadata=self._metadata"]
        command_args_param["command_args=args"]
        exit_code_param["exit_code=exc.code or 1"]
    end
    
    subgraph "Hook Implementations"
        before_command_run_spec["before_command_run(project_metadata, command_args)"]
        after_command_run_spec["after_command_run(project_metadata, command_args, exit_code)"]
    end
    
    KedroCLI_init --> get_cli_hook_manager
    get_cli_hook_manager --> cli_hook_manager_attr
    
    main_method --> parse_sys_argv
    parse_sys_argv --> before_hook_call
    before_hook_call --> try_block
    try_block --> catch_SystemExit
    try_block --> catch_Exception
    catch_SystemExit --> after_hook_success
    catch_Exception --> after_hook_error
    
    before_hook_call --> project_metadata_param
    before_hook_call --> command_args_param
    after_hook_success --> project_metadata_param
    after_hook_success --> command_args_param
    after_hook_success --> exit_code_param
    
    before_hook_call --> before_command_run_spec
    after_hook_success --> after_command_run_spec
    after_hook_error --> after_command_run_spec
```

### Hook Entry Points

Plugins can register CLI hooks using the `kedro.cli_hooks` entry point group defined in [kedro/framework/cli/utils.py:41]():

```python
ENTRY_POINT_GROUPS = {
    # ...
    "cli_hooks": "kedro.cli_hooks",
    # ...
}
```

Sources: [kedro/framework/cli/cli.py:142-211](), [kedro/framework/cli/cli.py:135](), [kedro/framework/cli/utils.py:35-43]()

## Error Handling and User Experience

The CLI system provides comprehensive error handling and user experience features:

### Command Suggestions

The `CommandCollection.resolve_command` method provides suggestions for mistyped commands using `difflib.get_close_matches`:

- **Threshold**: Uses `CUTOFF = 0.5` similarity threshold
- **Limit**: Shows up to `MAX_SUGGESTIONS = 3` suggestions
- **Formatting**: Differentiates between single and multiple suggestions

### Project Detection and Error Messages

The CLI provides helpful messages when project-specific commands are run outside of Kedro projects. The error handling logic is in [kedro/framework/cli/cli.py:177-206]():

- **Detection**: Uses `is_kedro_project()` to check for `pyproject.toml`
- **Error Pattern**: Catches `"click.exceptions.UsageError: No such command"` in traceback
- **Conditional Display**: Only shows project warning when no project groups are available
- **Messaging**: Shows clear error messages with hints about missing files
- **Guidance**: Suggests checking for `pyproject.toml` in current directory

```mermaid
graph TB
    subgraph "Error Detection"
        catch_SystemExit["except SystemExit as exc"]
        catch_exception_check["catch_exception = 'click.exceptions.UsageError: No such command'"]
        traceback_check["catch_exception in traceback.format_exc()"]
        project_groups_check["not self.project_groups"]
    end
    
    subgraph "Error Message Assembly"
        warn_message["warn = 'Kedro project not found in this directory.'"]
        result_message["result = 'Project specific commands such as run or jupyter...'"]
        hint_message["hint = 'Hint: Kedro is looking for pyproject.toml...'"]
        click_echo["click.echo(message + hint)"]
    end
    
    subgraph "Styled Output"
        orange_style["fg=ORANGE, bold=True"]
        cyan_style["fg='cyan'"]
        magenta_style["fg='magenta'"]
        bright_black_style["fg=BRIGHT_BLACK"]
    end
    
    catch_SystemExit --> catch_exception_check
    catch_exception_check --> traceback_check
    traceback_check --> project_groups_check
    project_groups_check --> warn_message
    
    warn_message --> orange_style
    result_message --> cyan_style
    hint_message --> magenta_style
    hint_message --> bright_black_style
    
    warn_message --> click_echo
    result_message --> click_echo
    hint_message --> click_echo
```

Sources: [kedro/framework/cli/cli.py:177-206](), [kedro/framework/cli/cli.py:133-134](), [kedro/utils.py]()

### Error Classes

The `KedroCliError` class provides structured error handling:

- **Verbose Mode**: Controlled by `--verbose` flag
- **Stack Traces**: Shows full traces in verbose mode
- **Formatted Output**: Provides clean error messages in normal mode
- **Color Coding**: Uses click styling for better visibility

Sources: [kedro/framework/cli/utils.py:91-106](), [kedro/framework/cli/utils.py:228-260](), [kedro/framework/cli/cli.py:177-206]()

---

# Page: Project Commands

# Project Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [features/run.feature](features/run.feature)
- [features/steps/cli_steps.py](features/steps/cli_steps.py)
- [kedro/framework/cli/cli.py](kedro/framework/cli/cli.py)
- [kedro/framework/cli/jupyter.py](kedro/framework/cli/jupyter.py)
- [kedro/framework/cli/project.py](kedro/framework/cli/project.py)
- [kedro/framework/cli/utils.py](kedro/framework/cli/utils.py)
- [tests/framework/cli/conftest.py](tests/framework/cli/conftest.py)
- [tests/framework/cli/test_cli.py](tests/framework/cli/test_cli.py)
- [tests/framework/cli/test_jupyter.py](tests/framework/cli/test_jupyter.py)
- [tests/framework/cli/test_project.py](tests/framework/cli/test_project.py)

</details>



This page documents the core project commands available within a Kedro project directory. These commands provide the primary interface for executing pipelines, packaging projects, and launching interactive sessions with project context loaded.

For information about pipeline-specific management commands, see [Pipeline Management Commands](#7.2). For catalog-specific commands, see [Data Catalog Commands](#2.3). For Jupyter integration commands, see [IPython and Jupyter Integration](#8).

## Command Discovery and Execution

Project commands are discovered and loaded through the `KedroCLI` command collection system. The CLI distinguishes between global commands (available anywhere) and project-specific commands (only available within a Kedro project directory).

### Project Command Loading Architecture

```mermaid
graph TD
    CLI["KedroCLI"] --> Detection["Project Detection"]
    Detection --> ProjectCheck{"is_kedro_project()"}
    ProjectCheck -->|True| ProjectGroups["Load Project Groups"]
    ProjectCheck -->|False| GlobalOnly["Global Commands Only"]
    
    ProjectGroups --> PluginCommands["Plugin Commands"]
    ProjectGroups --> ProjectCLI["Project cli.py"]
    ProjectGroups --> BuiltinCommands["Built-in Project Commands"]
    
    BuiltinCommands --> LazyGroup["project_commands LazyGroup"]
    LazyGroup --> RunCommand["run"]
    LazyGroup --> PackageCommand["package"]
    LazyGroup --> IPythonCommand["ipython"]
    LazyGroup --> JupyterCommand["jupyter"]
    LazyGroup --> CatalogCommand["catalog"]
    LazyGroup --> PipelineCommand["pipeline"]
    LazyGroup --> RegistryCommand["registry"]
```

Sources: [kedro/framework/cli/cli.py:126-251](), [kedro/framework/cli/cli.py:89-117]()

The `KedroCLI` class implements a command hierarchy where project commands override plugin commands, which override built-in commands. Project commands are loaded lazily using the `LazyGroup` mechanism to improve startup performance.

### Command Resolution Flow

```mermaid
graph TD
    UserCommand["kedro run"] --> FindProject["find_kedro_project()"]
    FindProject --> Bootstrap["bootstrap_project()"]
    Bootstrap --> CreateCLI["KedroCLI(project_path)"]
    CreateCLI --> ResolveCommand["resolve_command()"]
    ResolveCommand --> LazyLoad["LazyGroup._lazy_load()"]
    LazyLoad --> ImportModule["import_module()"]
    ImportModule --> ExecuteCommand["Execute run()"]
    ExecuteCommand --> KedroSession["KedroSession.create()"]
    KedroSession --> SessionRun["session.run()"]
```

Sources: [kedro/framework/cli/cli.py:254-261](), [kedro/framework/cli/utils.py:510-547]()

## The `run` Command

The `run` command is the primary interface for executing Kedro pipelines. It provides extensive options for filtering, configuring, and controlling pipeline execution.

### Command Definition and Options

The `run` command accepts the following key options:

| Option | Short | Type | Description |
|--------|-------|------|-------------|
| `--from-inputs` | | `str` | Dataset names to use as starting points |
| `--to-outputs` | | `str` | Dataset names to use as end points |
| `--from-nodes` | | `str` | Node names to use as starting points |
| `--to-nodes` | | `str` | Node names to use as end points |
| `--nodes` | `-n` | `str` | Run only specified node names |
| `--runner` | `-r` | `str` | Runner type (SequentialRunner, ParallelRunner, ThreadRunner) |
| `--async` | | `flag` | Load/save datasets asynchronously |
| `--env` | `-e` | `str` | Configuration environment |
| `--tags` | `-t` | `str` | Filter by node tags |
| `--load-versions` | `-lv` | `str` | Specify dataset versions to load |
| `--pipeline` | `-p` | `str` | Named pipeline to execute |
| `--namespaces` | `-ns` | `str` | Filter by node namespaces |
| `--config` | `-c` | `path` | Configuration file for run options |
| `--conf-source` | | `str` | Alternative configuration source |
| `--params` | | `str` | Runtime parameters |

Sources: [kedro/framework/cli/project.py:129-209]()

### Run Command Execution Flow

```mermaid
graph TD
    RunCommand["run()"] --> ParseOptions["Parse CLI Options"]
    ParseOptions --> LoadRunner["load_obj(runner)"]
    LoadRunner --> CreateSession["KedroSession.create()"]
    CreateSession --> SessionContext["Create KedroContext"]
    SessionContext --> SessionRun["session.run()"]
    
    SessionRun --> FilterPipeline["Filter Pipeline"]
    FilterPipeline --> RunnerExecution["Runner.run()"]
    RunnerExecution --> NodeExecution["Execute Nodes"]
    NodeExecution --> DataCatalog["Load/Save via DataCatalog"]
    
    CreateSession --> EnvConfig["env=env"]
    CreateSession --> ConfSource["conf_source=conf_source"]
    CreateSession --> RuntimeParams["runtime_params=params"]
    
    SessionRun --> TagFilter["tags=tuple_tags"]
    SessionRun --> NodeFilter["node_names=tuple_node_names"]
    SessionRun --> FromNodes["from_nodes=from_nodes"]
    SessionRun --> ToNodes["to_nodes=to_nodes"]
    SessionRun --> FromInputs["from_inputs=from_inputs"]
    SessionRun --> ToOutputs["to_outputs=to_outputs"]
    SessionRun --> LoadVersions["load_versions=load_versions"]
    SessionRun --> PipelineName["pipeline_name=pipeline"]
    SessionRun --> Namespaces["namespaces=namespaces"]
```

Sources: [kedro/framework/cli/project.py:210-247]()

### Configuration File Support

The `run` command supports loading options from configuration files using the `--config` option. The configuration file uses the `run` section to specify default values:

```yaml
run:
  pipeline: "training"
  tags: "tag1,tag2"
  node_names: "node1,node2"
  env: "production"
```

The configuration is processed by `_config_file_callback` which uses OmegaConf to load and merge configuration values. Command-line options override configuration file values.

Sources: [kedro/framework/cli/utils.py:418-435](), [kedro/framework/cli/utils.py:437-449]()

## The `package` Command

The `package` command creates distributable artifacts from a Kedro project, including both Python wheels and configuration archives.

### Package Command Implementation

```mermaid
graph TD
    PackageCommand["package()"] --> CheckPyproject{"pyproject.toml exists?"}
    CheckPyproject -->|Yes| NewProject["metadata_dir = project_path"]
    CheckPyproject -->|No| OldProject["metadata_dir = source_dir"]
    
    NewProject --> BuildWheel["build --wheel --outdir dist"]
    OldProject --> BuildWheelOld["build --wheel --outdir ../dist"]
    
    BuildWheel --> CreateTarball["Create conf tarball"]
    BuildWheelOld --> CreateTarball
    CreateTarball --> TarCommand["tar -czf conf-{package}.tar.gz"]
    TarCommand --> ExcludeLocal["--exclude=local/*.yml"]
```

Sources: [kedro/framework/cli/project.py:87-127]()

The packaging process:
1. Determines project structure (new vs. old format)
2. Uses Python's `build` module to create wheels
3. Creates a compressed archive of configuration files
4. Excludes local environment configurations from the archive

## The `ipython` Command

The `ipython` command launches an IPython session with the project context automatically loaded through the `kedro.ipython` extension.

### IPython Command Flow

```mermaid
graph TD
    IPythonCommand["ipython()"] --> CheckModule["_check_module_importable('IPython')"]
    CheckModule --> SetEnv["Set KEDRO_ENV if specified"]
    SetEnv --> CallIPython["call(['ipython', '--ext', 'kedro.ipython', *args])"]
    CallIPython --> IPythonSession["IPython Session"]
    IPythonSession --> LoadExtension["Load kedro.ipython extension"]
    LoadExtension --> ProjectContext["Project context available"]
```

Sources: [kedro/framework/cli/project.py:76-82]()

The command provides a seamless development experience by:
- Validating IPython availability before execution
- Setting the `KEDRO_ENV` environment variable if specified
- Loading the Kedro IPython extension automatically
- Forwarding additional arguments to IPython

## Common Patterns and Utilities

### Option Parsing and Validation

Project commands use several utility functions for parsing complex option formats:

- `split_string()`: Splits comma-separated values
- `split_node_names()`: Splits node names while preserving bracket notation
- `_split_params()`: Parses key=value parameter pairs
- `_split_load_versions()`: Parses dataset:version mappings
- `validate_conf_source()`: Validates configuration source paths

Sources: [kedro/framework/cli/utils.py:274-312](), [kedro/framework/cli/utils.py:451-477](), [kedro/framework/cli/utils.py:479-508]()

### Environment and Configuration Handling

The `env_option` decorator provides consistent environment selection across project commands. The environment affects:
- Configuration loading from environment-specific directories
- Dataset catalog resolution
- Parameter file selection
- Logging configuration

Sources: [kedro/framework/cli/utils.py:314-320]()

### Error Handling and User Experience

Project commands implement comprehensive error handling:
- Module availability checking with helpful error messages
- Configuration file validation with suggestions
- Graceful degradation when optional dependencies are missing
- Verbose error reporting controlled by `--verbose` flag

Sources: [kedro/framework/cli/utils.py:322-330](), [kedro/framework/cli/utils.py:228-260]()

---

# Page: Pipeline Management Commands

# Pipeline Management Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kedro/framework/cli/pipeline.py](kedro/framework/cli/pipeline.py)
- [kedro/framework/session/__init__.py](kedro/framework/session/__init__.py)
- [kedro/templates/pipeline/{{ cookiecutter.pipeline_name }}/__init__.py](kedro/templates/pipeline/{{ cookiecutter.pipeline_name }}/__init__.py)
- [tests/framework/cli/pipeline/conftest.py](tests/framework/cli/pipeline/conftest.py)
- [tests/framework/session/__init__.py](tests/framework/session/__init__.py)

</details>



This page documents the CLI commands used for creating, deleting, and managing modular pipelines in Kedro. These commands help you organize your Kedro projects by breaking down complex data flows into reusable, modular components.

For information about running pipelines, see [Project Commands](#7.1). For details on packaging modular pipelines for distribution, see [Micro-packaging](#7.4).

## Overview of Pipeline Commands

Kedro provides the following commands for pipeline management:

| Command | Description |
|---------|-------------|
| `kedro pipeline create <pipeline_name>` | Creates a new modular pipeline |
| `kedro pipeline delete <pipeline_name>` | Deletes an existing modular pipeline |
| `kedro registry describe <pipeline_name>` | Displays detailed information about a registered pipeline |
| `kedro registry list` | Lists all registered pipelines in the project |

Sources: [docs/source/development/commands_reference.md:69-73]()

## Pipeline Structure

When you create a modular pipeline with Kedro, it establishes a specific structure within your project.

### Pipeline Organization Diagram

```mermaid
graph TD
    subgraph "Project Structure"
        src["src/package_name/"]
        tests["tests/"]
        conf["conf/environment/"]
    end
    
    subgraph "Pipeline Components"
        src --> pipelines["pipelines/"]
        pipelines --> pipeline_dir["pipeline_name/"]
        pipeline_dir --> init["__init__.py"]
        pipeline_dir --> pipeline_module["pipeline.py"]
        pipeline_dir --> nodes_module["nodes.py"]
        
        tests --> test_pipelines["pipelines/"]
        test_pipelines --> test_pipe_dir["pipeline_name/"]
        test_pipe_dir --> test_init["__init__.py"]
        test_pipe_dir --> test_pipeline["test_pipeline.py"]
        
        conf --> params["parameters_pipeline_name.yml"]
        conf --> catalog["catalog_pipeline_name.yml (optional)"]
    end
```

Sources: [kedro/framework/cli/pipeline.py:139-147]()

## Creating a Pipeline with `kedro pipeline create`

The `kedro pipeline create` command generates a new modular pipeline with all necessary files and structure.

### Command Syntax

```
kedro pipeline create <pipeline_name> [OPTIONS]
```

### Options

| Option | Description |
|--------|-------------|
| `--skip-config` | Skip creation of config files for the new pipeline |
| `-t, --template PATH` | Path to cookiecutter template to use for pipeline (overrides default template) |
| `-e, --env TEXT` | Environment to create pipeline configuration in (defaults to `base`) |
| `-v, --verbose` | Increase verbosity of output |

Sources: [kedro/framework/cli/pipeline.py:87-102]()

### Command Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as Kedro CLI
    participant PipelineCLI as pipeline_cli
    participant TemplateSystem as Cookiecutter
    participant ProjectStructure as Project Structure
    
    User->>CLI: kedro pipeline create <name>
    CLI->>PipelineCLI: invoke create_pipeline
    PipelineCLI->>PipelineCLI: validate pipeline name
    PipelineCLI->>PipelineCLI: ensure pipelines dir exists
    PipelineCLI->>TemplateSystem: create pipeline structure
    TemplateSystem->>ProjectStructure: generate pipeline files
    PipelineCLI->>ProjectStructure: copy pipeline tests
    PipelineCLI->>ProjectStructure: copy pipeline configs
    PipelineCLI->>User: display success message
```

Sources: [kedro/framework/cli/pipeline.py:103-144]()

### Created Artifacts

When you run the command, Kedro creates the following files:

1. **Pipeline code**:
   - `src/<package_name>/pipelines/<pipeline_name>/__init__.py`
   - `src/<package_name>/pipelines/<pipeline_name>/pipeline.py`
   - `src/<package_name>/pipelines/<pipeline_name>/nodes.py`

2. **Test files**:
   - `tests/pipelines/<pipeline_name>/__init__.py`
   - `tests/pipelines/<pipeline_name>/test_pipeline.py`

3. **Configuration**:
   - `conf/<env>/parameters_<pipeline_name>.yml`
   - `conf/<env>/catalog_<pipeline_name>.yml` (if needed)

Sources: [kedro/framework/cli/pipeline.py:225-253](), [kedro/framework/cli/pipeline.py:333-353]()

### Example Usage

```bash
# Create a new data_processing pipeline
kedro pipeline create data_processing

# Create a pipeline with configs in the local environment
kedro pipeline create feature_engineering --env=local

# Create a pipeline without config files
kedro pipeline create model_training --skip-config
```

### Pipeline Template

Kedro uses a cookiecutter template to generate the pipeline files. By default, it looks for templates in the following locations, in order of precedence:

1. Template specified via command line (`--template` option)
2. Custom template in `<project_path>/templates/pipeline/`
3. Default template in Kedro's built-in templates

You can customize your pipeline templates by creating your own in your project's `templates/pipeline/` directory.

Sources: [kedro/framework/cli/pipeline.py:125-135]()

## Deleting a Pipeline with `kedro pipeline delete`

The `kedro pipeline delete` command removes a modular pipeline and all its associated files from your project.

### Command Syntax

```
kedro pipeline delete <pipeline_name> [OPTIONS]
```

### Options

| Option | Description |
|--------|-------------|
| `-e, --env TEXT` | Environment to delete pipeline configuration from (defaults to `base`) |
| `-y, --yes` | Confirm deletion of pipeline non-interactively |
| `-v, --verbose` | Increase verbosity of output |

Sources: [kedro/framework/cli/pipeline.py:147-154]()

### Deletion Process

```mermaid
flowchart TD
    start["kedro pipeline delete"]
    get_artifacts["Identify pipeline artifacts"]
    display_artifacts["Display artifacts to be deleted"]
    confirm["Prompt for confirmation (unless -y flag used)"]
    delete["Delete all artifacts"]
    reminder["Remind user to update pipeline_registry.py"]
    
    start --> get_artifacts
    get_artifacts --> display_artifacts
    display_artifacts --> confirm
    confirm -- "Yes" --> delete
    confirm -- "No" --> abort["Abort deletion"]
    delete --> reminder
```

Sources: [kedro/framework/cli/pipeline.py:156-210]()

### Deleted Artifacts

The command removes:

1. **Pipeline code directory**: `src/<package_name>/pipelines/<pipeline_name>/`
2. **Test directory**: `tests/pipelines/<pipeline_name>/`
3. **Configuration files**:
   - `conf/<env>/parameters_<pipeline_name>.yml`
   - `conf/<env>/catalog_<pipeline_name>.yml` (if exists)
   - Legacy configuration paths are also supported

Note: The command does not automatically update your project's `pipeline_registry.py` file. You must manually remove the pipeline from this file if you had registered it.

Sources: [kedro/framework/cli/pipeline.py:171-180](), [kedro/framework/cli/pipeline.py:356-368]()

### Example Usage

```bash
# Delete a pipeline with confirmation prompt
kedro pipeline delete data_processing

# Delete a pipeline without confirmation
kedro pipeline delete feature_engineering --yes

# Delete a pipeline with specific environment configuration
kedro pipeline delete model_training --env=local
```

## Pipeline Registry Commands

The pipeline registry is where all pipelines in a project are defined and made available. Kedro provides commands to interact with this registry.

### Registry Structure

```mermaid
graph TD
    subgraph "Pipeline Registry"
        registry["pipeline_registry.py"]
        register_pipelines["register_pipelines() function"]
    end
    
    subgraph "Pipelines"
        pipeline1["pipeline1.create_pipeline()"]
        pipeline2["pipeline2.create_pipeline()"]
        pipeline3["pipeline3.create_pipeline()"]
    end
    
    subgraph "Default Pipeline"
        default["__default__ pipeline"]
    end
    
    register_pipelines --> pipeline1
    register_pipelines --> pipeline2
    register_pipelines --> pipeline3
    register_pipelines --> default
    
    registry --> register_pipelines
```

Sources: [docs/source/development/commands_reference.md:72-73]()

### Command: `kedro registry list`

Lists all registered pipelines in your project, including the default pipeline and any custom pipelines.

```
kedro registry list
```

This shows all pipelines registered in the `register_pipelines()` function of your project's `src/<package_name>/pipeline_registry.py` file.

Sources: [docs/source/development/commands_reference.md:73]()

### Command: `kedro registry describe`

Provides detailed information about a specific registered pipeline.

```
kedro registry describe [pipeline_name]
```

If no pipeline name is provided, it describes the `__default__` pipeline. The output includes all nodes in the pipeline and their connections.

Sources: [docs/source/development/commands_reference.md:72]()

## Pipeline Integration

After creating a pipeline, you need to register it in your project's `pipeline_registry.py` file to make it available for execution.

### Registering a New Pipeline

To register a newly created pipeline, edit the `register_pipelines()` function in `src/<package_name>/pipeline_registry.py`:

```python
from <package_name>.pipelines import <pipeline_name>

def register_pipelines():
    """Register the project's pipelines."""
    <pipeline_name>_pipeline = <pipeline_name>.create_pipeline()
    
    return {
        "<pipeline_name>": <pipeline_name>_pipeline,
        "__default__": <pipeline_name>_pipeline,  # If you want it as the default
    }
```

Once registered, you can run the pipeline using:

```bash
kedro run --pipeline=<pipeline_name>
```

Sources: [kedro/framework/cli/pipeline.py:206-209]()

## Modular Pipeline Best Practices

1. **Meaningful names**: Use descriptive names for pipelines that reflect their purpose.

2. **Single responsibility**: Each pipeline should focus on a specific part of your data processing workflow.

3. **Reusability**: Design pipelines to be reusable across different projects or contexts.

4. **Testing**: Use the generated test files to ensure your pipeline functions correctly.

5. **Configuration**: Maintain separate parameter files for each pipeline to keep configurations organized.

6. **Documentation**: Add docstrings to your pipeline's `create_pipeline()` function and node functions to document their purpose and behavior.

Sources: [kedro/templates/pipeline/{{ cookiecutter.pipeline_name }}/__init__.py:1-11]()

## Under the Hood

The pipeline management commands are implemented in the Kedro CLI framework and use cookiecutter templates to generate standardized pipeline structures.

### Command Implementation

The commands are defined in `kedro/framework/cli/pipeline.py` and registered with Click, a Python package for creating command-line interfaces. Each command performs validation before executing the requested operation.

All pipeline commands respect the project structure defined in `settings.py` and use the project's configuration source directory (`conf_source`).

Sources: [kedro/framework/cli/pipeline.py:77-86]()

### Template System

Kedro uses cookiecutter templates located in `kedro/templates/pipeline/` for generating new pipelines. The template contains placeholders that are replaced with actual values during pipeline creation.

The template includes:
- Python modules for the pipeline and nodes
- Test files
- Configuration file templates

You can create custom templates in your project's `templates/pipeline/` directory to override the default templates.

Sources: [kedro/framework/cli/pipeline.py:225-251](), [kedro/templates/pipeline/{{ cookiecutter.pipeline_name }}/__init__.py:1-11]()

---

# Page: Project Starters

# Project Starters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/getting-started/install.md](docs/getting-started/install.md)
- [kedro/framework/cli/starters.py](kedro/framework/cli/starters.py)
- [kedro/templates/project/cookiecutter.json](kedro/templates/project/cookiecutter.json)
- [kedro/templates/project/hooks/post_gen_project.py](kedro/templates/project/hooks/post_gen_project.py)
- [kedro/templates/project/hooks/utils.py](kedro/templates/project/hooks/utils.py)
- [kedro/templates/project/prompts.yml](kedro/templates/project/prompts.yml)
- [kedro/templates/project/{{ cookiecutter.repo_name }}/pyproject.toml](kedro/templates/project/{{ cookiecutter.repo_name }}/pyproject.toml)
- [kedro/templates/project/{{ cookiecutter.repo_name }}/requirements.txt](kedro/templates/project/{{ cookiecutter.repo_name }}/requirements.txt)
- [tests/framework/cli/test_starters.py](tests/framework/cli/test_starters.py)

</details>



This document covers Kedro's project starter system, which enables users to create new Kedro projects from templates using the `kedro new` command. The system integrates with cookiecutter to provide customizable project templates with interactive prompts and tool selection.

For information about CLI commands in general, see [Command Line Interface](#7). For details about pipeline management commands specifically, see [Pipeline Management Commands](#7.2).

## Purpose and Architecture

The project starter system allows users to bootstrap new Kedro projects with predefined templates, development tools, and example pipelines. The system supports both official Kedro starters and custom third-party templates.

### Core Components Overview

```mermaid
graph TB
    subgraph "CLI Interface"
        A["`kedro new`"]
        B["`kedro starter list`"]
    end
    
    subgraph "Starter Management"
        C["KedroStarterSpec"]
        D["_OFFICIAL_STARTER_SPECS_DICT"]
        E["_get_starters_dict()"]
    end
    
    subgraph "Template Processing"
        F["cookiecutter integration"]
        G["_get_cookiecutter_dir()"]
        H["_make_cookiecutter_args_and_fetch_template()"]
    end
    
    subgraph "Configuration"
        I["prompts.yml"]
        J["cookiecutter.json"]
        K["_get_extra_context()"]
    end
    
    subgraph "Project Generation"
        L["_create_project()"]
        M["post_gen_project.py"]
        N["setup_template_tools()"]
    end
    
    A --> C
    A --> K
    B --> E
    C --> D
    E --> D
    K --> F
    F --> G
    G --> H
    H --> L
    L --> M
    M --> N
    I --> K
    J --> K
```

Sources: [kedro/framework/cli/starters.py:1-1020]()

## CLI Commands

### kedro new Command

The `new` command creates a new Kedro project with extensive customization options:

```mermaid
graph LR
    subgraph "Command Options"
        A["`--config`"]
        B["`--starter`"]
        C["`--tools`"]
        D["`--name`"]
        E["`--example`"]
        F["`--checkout`"]
        G["`--directory`"]
        H["`--telemetry`"]
    end
    
    subgraph "Processing Functions"
        I["_validate_flag_inputs()"]
        J["_get_prompts_required_and_clear_from_CLI_provided()"]
        K["_get_extra_context()"]
        L["_make_cookiecutter_args_and_fetch_template()"]
    end
    
    subgraph "Output"
        M["Generated Project"]
        N["Tool Configuration"]
        O["Example Pipeline"]
    end
    
    A --> I
    B --> I
    C --> I
    D --> I
    E --> I
    F --> I
    G --> I
    H --> I
    
    I --> J
    J --> K
    K --> L
    L --> M
    L --> N
    L --> O
```

Sources: [kedro/framework/cli/starters.py:263-400]()

### kedro starter list Command

Lists all available project starters, including official Kedro starters and third-party plugins:

| Component | Purpose | Implementation |
|-----------|---------|---------------|
| `list_starters()` | Main command function | [kedro/framework/cli/starters.py:402-424]() |
| `_get_starters_dict()` | Aggregates all available starters | [kedro/framework/cli/starters.py:517-553]() |
| `_OFFICIAL_STARTER_SPECS_DICT` | Official starter definitions | [kedro/framework/cli/starters.py:104-114]() |

Sources: [kedro/framework/cli/starters.py:402-424](), [kedro/framework/cli/starters.py:517-553]()

## Starter Specifications

### KedroStarterSpec Class

The `KedroStarterSpec` class defines starter template specifications:

```python
@define(order=True)
class KedroStarterSpec:
    alias: str
    template_path: str
    directory: str | None = None
    origin: str | None = field(init=False)
```

### Official Starters

| Starter Alias | Directory | Purpose |
|---------------|-----------|---------|
| `astro-airflow-iris` | `astro-airflow-iris` | Airflow integration example |
| `spaceflights-pandas` | `spaceflights-pandas` | Basic pandas data science workflow |
| `spaceflights-pyspark` | `spaceflights-pyspark` | PySpark-based data processing |
| `databricks-iris` | `databricks-iris` | Databricks platform integration |

Sources: [kedro/framework/cli/starters.py:104-114]()

## Template System Architecture

### Template Processing Flow

```mermaid
graph TD
    subgraph "Input Sources"
        A["CLI Arguments"]
        B["Config File"]
        C["Interactive Prompts"]
        D["prompts.yml"]
    end
    
    subgraph "Validation & Processing"
        E["_validate_flag_inputs()"]
        F["_get_prompts_required_and_clear_from_CLI_provided()"]
        G["_fetch_validate_parse_config_from_file()"]
        H["_fetch_validate_parse_config_from_user_prompts()"]
    end
    
    subgraph "Context Generation"
        I["_get_extra_context()"]
        J["_convert_tool_short_names_to_numbers()"]
        K["_convert_tool_numbers_to_readable_names()"]
    end
    
    subgraph "Template Resolution"
        L["_get_cookiecutter_dir()"]
        M["_make_cookiecutter_args_and_fetch_template()"]
        N["_select_checkout_branch_for_cookiecutter()"]
    end
    
    subgraph "Project Creation"
        O["_create_project()"]
        P["cookiecutter.main.cookiecutter()"]
        Q["post_gen_project.py"]
    end
    
    A --> E
    B --> G
    C --> H
    D --> F
    
    E --> I
    F --> I
    G --> I
    H --> I
    
    I --> J
    J --> K
    K --> L
    L --> M
    M --> N
    N --> O
    O --> P
    P --> Q
```

Sources: [kedro/framework/cli/starters.py:556-610](), [kedro/framework/cli/starters.py:774-828]()

### Template Configuration Files

The template system relies on several configuration files:

| File | Purpose | Key Fields |
|------|---------|------------|
| `cookiecutter.json` | Default template variables | `project_name`, `repo_name`, `python_package` |
| `prompts.yml` | Interactive prompt definitions | `title`, `text`, `regex_validator` |
| `pyproject.toml` | Project metadata template | Tool configurations, dependencies |
| `post_gen_project.py` | Post-generation customization | Tool setup, file cleanup |

Sources: [kedro/templates/project/cookiecutter.json:1-8](), [kedro/templates/project/prompts.yml:1-43]()

## Tool Integration System

### Available Tools

The system supports six optional development tools:

```mermaid
graph LR
    subgraph "Tool Categories"
        A["1: Linting (Ruff)"]
        B["2: Testing (pytest)"]
        C["3: Custom Logging"]
        D["4: Documentation (Sphinx)"]
        E["5: Data Structure"]
        F["6: PySpark"]
    end
    
    subgraph "Tool Processing"
        G["TOOLS_SHORTNAME_TO_NUMBER"]
        H["NUMBER_TO_TOOLS_NAME"]
        I["_convert_tool_short_names_to_numbers()"]
        J["_validate_selected_tools()"]
    end
    
    subgraph "Template Customization"
        K["setup_template_tools()"]
        L["_remove_from_toml()"]
        M["_remove_dir()"]
        N["_remove_file()"]
    end
    
    A --> G
    B --> G
    C --> G
    D --> G
    E --> G
    F --> G
    
    G --> I
    H --> I
    I --> J
    J --> K
    K --> L
    K --> M
    K --> N
```

Sources: [kedro/framework/cli/starters.py:116-135](), [kedro/templates/project/hooks/utils.py:182-224]()

### Tool Configuration Mappings

| Tool Shortname | Number | Full Name | Configuration Impact |
|----------------|--------|-----------|---------------------|
| `lint` | `1` | Linting | Adds Ruff configuration to `pyproject.toml` |
| `test` | `2` | Testing | Adds pytest configuration and test directory |
| `log` | `3` | Custom Logging | Includes `conf/logging.yml` |
| `docs` | `4` | Documentation | Adds Sphinx documentation setup |
| `data` | `5` | Data Structure | Creates data directory structure |
| `pyspark` | `6` | PySpark | Adds PySpark configuration files |

Sources: [kedro/framework/cli/starters.py:116-135](), [kedro/templates/project/hooks/utils.py:14-33]()

## Validation and Input Processing

### Input Validation System

```mermaid
graph TB
    subgraph "Validation Patterns"
        A["project_name: ^[\\w -]{2,}$"]
        B["yes_no: (?i)^\\s*(y|yes|n|no)\\s*$"]
        C["tools: Complex regex for ranges/lists"]
    end
    
    subgraph "Validation Functions"
        D["_validate_input_with_regex_pattern()"]
        E["_validate_selected_tools()"]
        F["_validate_flag_inputs()"]
        G["_parse_tools_input()"]
    end
    
    subgraph "Error Handling"
        H["KedroCliError"]
        I["click.secho() messages"]
        J["sys.exit(1)"]
    end
    
    A --> D
    B --> D
    C --> D
    
    D --> H
    E --> H
    F --> H
    G --> E
    
    H --> I
    I --> J
```

Sources: [kedro/framework/cli/starters.py:155-184](), [kedro/framework/cli/starters.py:190-213]()

### Prompt Processing

The `_Prompt` class handles interactive user input with validation:

```python
class _Prompt:
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        self.title = kwargs["title"]
        self.text = kwargs.get("text", "")
        self.regexp = kwargs.get("regex_validator", None)
        self.error_message = kwargs.get("error_message", "")
```

Sources: [kedro/framework/cli/starters.py:966-1003]()

## Post-Generation Customization

### Template Cleanup Process

After project generation, the system customizes the template based on selected tools:

```mermaid
graph TD
    subgraph "Post-Generation Hook"
        A["post_gen_project.py"]
        B["setup_template_tools()"]
    end
    
    subgraph "Tool-Specific Actions"
        C["Remove unused configurations"]
        D["Clean up directories"]
        E["Modify pyproject.toml"]
        F["Update requirements.txt"]
    end
    
    subgraph "File Operations"
        G["_remove_from_toml()"]
        H["_remove_dir()"]
        I["_remove_file()"]
        J["_remove_from_file()"]
    end
    
    subgraph "Special Cases"
        K["_remove_pyspark_starter_files()"]
        L["_remove_extras_from_kedro_datasets()"]
    end
    
    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
    
    C --> G
    D --> H
    E --> I
    F --> J
    
    B --> K
    B --> L
```

Sources: [kedro/templates/project/hooks/post_gen_project.py:1-28](), [kedro/templates/project/hooks/utils.py:182-224]()

### Configuration File Modifications

The system dynamically modifies template files based on tool selection:

| Condition | Action | Implementation |
|-----------|--------|---------------|
| Linting not selected | Remove Ruff config from `pyproject.toml` | `_remove_from_toml()` |
| Testing not selected | Remove pytest config and `tests/` directory | `_remove_dir()` |
| Documentation not selected | Remove Sphinx dependencies | `_remove_from_toml()` |
| Data Structure not selected | Remove `data/` directory | `_remove_dir()` |
| PySpark with no example | Clean up example pipeline files | `_remove_pyspark_starter_files()` |

Sources: [kedro/templates/project/hooks/utils.py:182-224]()

## Error Handling and Edge Cases

### Common Validation Errors

The system provides specific error messages for common input validation failures:

```python
VALIDATION_PATTERNS = {
    "project_name": {
        "regex": r"^[\w -]{2,}$",
        "error_message": "Must contain only alphanumeric symbols, spaces, underscores and hyphens and be at least 2 characters long"
    },
    "tools": {
        "regex": r"^(all|none|(...)$",
        "error_message": "Please select valid options for tools using comma-separated values, ranges, or 'all/none'"
    }
}
```

### Flag Combination Validation

The system validates incompatible flag combinations:

- Cannot use `--checkout` without `--starter`
- Cannot use `--directory` without `--starter`  
- Cannot use `--starter` with `--example` or `--tools`

Sources: [kedro/framework/cli/starters.py:138-153]()

## Plugin Integration

The starter system supports third-party starters through entry points:

```python
for starter_entry_point in _get_entry_points(name="starters"):
    origin = starter_entry_point.module.split(".")[0]
    specs: EntryPoints | list = _safe_load_entry_point(starter_entry_point) or []
    for spec in specs:
        if isinstance(spec, KedroStarterSpec):
            spec.origin = origin
            starter_specs[spec.alias] = spec
```

Sources: [kedro/framework/cli/starters.py:533-552]()

---

# Page: Micro-packaging

# Micro-packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/framework/cli/pipeline/test_pipeline.py](tests/framework/cli/pipeline/test_pipeline.py)

</details>



## Purpose and Scope

Micro-packaging in Kedro refers to the functionality for creating distributable packages from individual pipeline components or entire pipelines. This system allows developers to package their data science pipelines into reusable, shareable formats that can be distributed and deployed across different environments. 

For information about broader project packaging and deployment, see [Project Commands](#7.1). For pipeline creation and management, see [Pipeline Management Commands](#7.2).

## Overview

Micro-packaging enables the creation of lightweight, distributable packages from Kedro pipeline components. This functionality supports modular development practices by allowing teams to:

- Package individual pipelines for reuse across projects
- Create distributable components with their associated configurations
- Share pipeline components between development teams
- Deploy specific pipeline segments to different environments

```mermaid
graph TB
    subgraph "Pipeline Components"
        A[Pipeline_Source] --> B["pipeline.py"]
        A --> C["nodes.py"] 
        A --> D["__init__.py"]
    end
    
    subgraph "Configuration Files"
        E[Config_Files] --> F["parameters_pipeline.yml"]
        E --> G["catalog_pipeline.yml"]
    end
    
    subgraph "Test Files"
        H[Test_Source] --> I["test_pipeline.py"]
        H --> J["__init__.py"]
    end
    
    subgraph "Packaging Process"
        K[_sync_dirs] --> L["Source_Directory"]
        K --> M["Target_Directory"]
        L --> N["Packaged_Component"]
        M --> N
    end
    
    A --> K
    E --> K
    H --> K
    
    style N fill:#f9f9f9
```

**Packaging Architecture**

Sources: [tests/framework/cli/pipeline/test_pipeline.py:10](), [tests/framework/cli/pipeline/test_pipeline.py:555-619]()

## Directory Synchronization

The core of micro-packaging relies on directory synchronization functionality provided by the `_sync_dirs` utility function. This function handles the copying and merging of pipeline components from source to target locations.

### Sync Directory Function

The `_sync_dirs` function supports two primary scenarios:

| Scenario | Behavior |
|----------|----------|
| Target exists | Merges source content with existing target, preserving existing files |
| Target missing | Creates new target directory with complete source content |
| Single file source | Copies individual files to target directory |

```mermaid
graph LR
    subgraph "Source Structure"
        A[source_dir] --> B["existing/"]
        B --> C["source_file"]
        B --> D["common"]
        A --> E["new/"]
        E --> F["source_file"]
    end
    
    subgraph "Target Structure"  
        G[target_dir] --> H["existing/"]
        H --> I["target_file"]
        H --> J["common"]
        G --> K["new/"]
        K --> L["source_file"]
    end
    
    A -->|_sync_dirs| G
    
    style G fill:#f9f9f9
```

**Directory Sync Process**

Sources: [tests/framework/cli/pipeline/test_pipeline.py:571-606](), [tests/framework/cli/pipeline/test_pipeline.py:607-619]()

## Pipeline Component Structure

Micro-packaging operates on standardized pipeline component structures that include source code, configuration files, and test files.

### Component Organization

When packaging pipeline components, the system manages three primary categories of files:

```mermaid
graph TB
    subgraph "Pipeline Component"
        A[PIPELINE_NAME] --> B["Source Files"]
        A --> C["Configuration Files"]
        A --> D["Test Files"]
    end
    
    subgraph "Source Files"
        B --> E["pipelines/PIPELINE_NAME/"]
        E --> F["pipeline.py"]
        E --> G["nodes.py"]
        E --> H["__init__.py"]
    end
    
    subgraph "Configuration Files"
        C --> I["conf/base/"]
        I --> J["parameters_PIPELINE_NAME.yml"]
        I --> K["catalog_PIPELINE_NAME.yml"]
    end
    
    subgraph "Test Files"
        D --> L["tests/pipelines/PIPELINE_NAME/"]
        L --> M["test_pipeline.py"]
        L --> N["__init__.py"]
    end
    
    style A fill:#f9f9f9
```

**Pipeline Component Structure**

Sources: [tests/framework/cli/pipeline/test_pipeline.py:20-33](), [tests/framework/cli/pipeline/test_pipeline.py:174-210]()

## Packaging Operations

The micro-packaging system integrates with Kedro's CLI pipeline management commands to handle the creation, deletion, and synchronization of pipeline components.

### File Management During Packaging

The packaging process handles various file operations:

| Operation | Behavior | Status Messages |
|-----------|----------|-----------------|
| File exists | Skips copying, preserves existing | `SKIPPED` |
| Copy success | Creates new file in target | `OK` |
| Copy failure | Reports error, continues process | `FAILED` |

```mermaid
sequenceDiagram
    participant CLI as "CLI Command"
    participant Sync as "_sync_dirs"
    participant FS as "File System"
    
    CLI->>Sync: "Initiate packaging"
    Sync->>FS: "Check target exists"
    FS-->>Sync: "Target status"
    
    alt Target exists
        Sync->>FS: "Merge with existing"
        FS-->>Sync: "Files preserved"
    else Target missing  
        Sync->>FS: "Create new target"
        FS-->>Sync: "New directory created"
    end
    
    Sync->>FS: "Copy source files"
    FS-->>Sync: "Copy results"
    Sync-->>CLI: "Packaging complete"
```

**Packaging Operation Flow**

Sources: [tests/framework/cli/pipeline/test_pipeline.py:234-251](), [tests/framework/cli/pipeline/test_pipeline.py:571-590]()

## Configuration Integration

Micro-packaging ensures that pipeline-specific configurations are properly included in packaged components, maintaining the relationship between code and configuration.

### Configuration File Handling

The packaging system manages configuration files that are specific to individual pipelines:

- **Parameters**: `parameters_{PIPELINE_NAME}.yml` files containing pipeline-specific parameters
- **Catalog**: `catalog_{PIPELINE_NAME}.yml` files defining pipeline-specific datasets
- **Environment-specific**: Configuration files for different environments (base, local, etc.)

```mermaid
graph TB
    subgraph "Configuration Sources"
        A[conf_dir] --> B["base/"]
        A --> C["local/"]
        B --> D["parameters_PIPELINE_NAME.yml"]
        B --> E["catalog_PIPELINE_NAME.yml"]
        C --> F["parameters_PIPELINE_NAME.yml"]
    end
    
    subgraph "Runtime Integration"
        G[KedroSession] --> H[KedroContext]
        H --> I[DataCatalog]
        H --> J[Parameters]
    end
    
    D --> I
    E --> I
    F --> J
    
    style G fill:#f9f9f9
```

**Configuration Integration Flow**

Sources: [tests/framework/cli/pipeline/test_pipeline.py:187-209](), [tests/framework/cli/pipeline/test_pipeline.py:22-24]()

## Environment Management

Micro-packaging supports environment-specific configurations, allowing packaged components to be deployed across different environments while maintaining appropriate configuration isolation.

### Environment-Specific Packaging

The system supports packaging for specific environments through the environment parameter:

| Environment | Configuration Path | Usage |
|-------------|-------------------|-------|
| `base` | `conf/base/` | Default configuration |
| `local` | `conf/local/` | Local development overrides |
| Custom | `conf/{env}/` | Environment-specific settings |

Sources: [tests/framework/cli/pipeline/test_pipeline.py:48-74](), [tests/framework/cli/pipeline/test_pipeline.py:305-311]()

---

# Page: IPython and Jupyter Integration

# IPython and Jupyter Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kedro/framework/startup.py](kedro/framework/startup.py)
- [kedro/ipython/__init__.py](kedro/ipython/__init__.py)
- [tests/framework/test_startup.py](tests/framework/test_startup.py)
- [tests/ipython/conftest.py](tests/ipython/conftest.py)
- [tests/ipython/dummy_function_fixtures.py](tests/ipython/dummy_function_fixtures.py)
- [tests/ipython/test_ipython.py](tests/ipython/test_ipython.py)

</details>



This page documents the IPython extension, magic commands, and Jupyter integration features that enable interactive work with Kedro projects in notebooks and shells.

For information about running Kedro's command-line interface, see [Command Line Interface](#7).

## Overview

The `kedro.ipython` module provides an IPython extension that enables interactive access to Kedro project components. The extension registers line magics and loads project components (`context`, `catalog`, `session`, `pipelines`) into the IPython namespace.

**Core IPython Extension Architecture**
```mermaid
flowchart TD
    subgraph "IPython Extension Entry Points"
        load_ipython_extension["load_ipython_extension()"]
        magic_reload_kedro["magic_reload_kedro()"]
        magic_load_node["magic_load_node()"]
    end
    
    subgraph "Core Functions"
        reload_kedro["reload_kedro()"]
        _load_node["_load_node()"]
        _find_node["_find_node()"]
        _resolve_project_path["_resolve_project_path()"]
    end
    
    subgraph "Kedro Integration"
        bootstrap_project["bootstrap_project()"]
        KedroSession["KedroSession.create()"]
        configure_project["configure_project()"]
        pipelines["pipelines registry"]
    end
    
    load_ipython_extension --> magic_reload_kedro
    load_ipython_extension --> magic_load_node
    magic_reload_kedro --> reload_kedro
    magic_load_node --> _load_node
    reload_kedro --> _resolve_project_path
    reload_kedro --> bootstrap_project
    reload_kedro --> KedroSession
    _load_node --> _find_node
    _find_node --> pipelines
```

Sources: [kedro/ipython/__init__.py:55-75](), [kedro/ipython/__init__.py:112-154]()

## Integration Methods

There are two primary ways to integrate Kedro with IPython/Jupyter environments:

### Using `kedro jupyter` Command

The `kedro jupyter notebook` (or `lab`) command launches a Jupyter environment with a custom kernel that automatically loads the Kedro IPython extension, making Kedro project components available immediately.

This method:
1. Creates a custom kernel named after your project
2. Loads the Kedro IPython extension automatically
3. Makes project variables (`catalog`, `context`, `pipelines`, `session`) available

```bash
kedro jupyter notebook  # For notebook interface
kedro jupyter lab       # For JupyterLab interface
```

### Using Kedro IPython Extension Directly

For environments where launching via Kedro commands isn't possible (like Databricks or Google Colab), you can manually load the extension:

```python
%load_ext kedro.ipython
%reload_kedro <optional_project_path>
```

This approach works in any IPython-compatible environment and requires specifying the project path if not run from within a Kedro project directory.

Sources: [kedro/ipython/__init__.py:55-75]()

## Extension Initialization Process

The `load_ipython_extension()` function serves as the main entry point for IPython extension loading. The initialization follows this sequence:

**Extension Loading Sequence**
```mermaid
sequenceDiagram
    participant IPython
    participant load_ipython_extension
    participant find_kedro_project
    participant reload_kedro
    participant bootstrap_project
    participant KedroSession
    
    IPython->>load_ipython_extension: Called by %load_ext
    load_ipython_extension->>IPython: register_magic_function(magic_reload_kedro)
    load_ipython_extension->>IPython: register_magic_function(magic_load_node)
    load_ipython_extension->>find_kedro_project: find_kedro_project(Path.cwd())
    alt Project found
        load_ipython_extension->>reload_kedro: reload_kedro()
        reload_kedro->>bootstrap_project: bootstrap_project(project_path)
        reload_kedro->>KedroSession: KedroSession.create()
        KedroSession-->>reload_kedro: session
        reload_kedro->>IPython: push(variables={context, catalog, session, pipelines})
    else Project not found
        load_ipython_extension->>IPython: logger.warning()
    end
```

The extension performs these operations:
1. Registers `magic_reload_kedro` and `magic_load_node` as line magics using `ipython.register_magic_function()`
2. Calls `find_kedro_project(Path.cwd())` to locate the project
3. If found, invokes `reload_kedro()` to initialize project components
4. If not found, logs a warning message

Sources: [kedro/ipython/__init__.py:55-75](), [kedro/ipython/__init__.py:112-154]()

## Available Magic Commands

### `%reload_kedro` Magic

The `magic_reload_kedro` function implements the `%reload_kedro` line magic that reloads the Kedro project and pushes project components into the IPython namespace.

```python
# Basic usage
%reload_kedro

# With project path
%reload_kedro /path/to/project

# With additional parameters
%reload_kedro --env=production --params=key1:value1,key2:value2 --conf-source=custom_conf
```

**Magic Implementation Details**
| Parameter | Type | Description | Argument Processing |
|-----------|------|-------------|-------------------|
| `path` | `str` | Project root path | `nargs="?"`, `default=None` |
| `--env` | `str` | Environment name | Passed to `KedroSession.create()` |
| `--params` | `dict` | Runtime parameters | Processed by `_split_params()` |
| `--conf-source` | `str` | Configuration directory | Passed to `KedroSession.create()` |

The magic uses `@magic_arguments()` decorator and `parse_argstring()` to handle command-line style arguments. It then calls `reload_kedro()` with the parsed parameters.

Sources: [kedro/ipython/__init__.py:78-110](), [kedro/framework/cli/project.py:35-36]()

### `%load_node` Magic

The `magic_load_node` function implements the `%load_node` line magic that extracts a pipeline node's code and generates debugging cells.

```python
%load_node node_name
```

**Node Loading Implementation Flow**
```mermaid
flowchart TD
    subgraph "magic_load_node Function"
        parse_argstring["parse_argstring()"]
        _load_node["_load_node()"]
        _guess_run_environment["_guess_run_environment()"]
        _create_cell_with_text["_create_cell_with_text()"]
        _print_cells["_print_cells()"]
    end
    
    subgraph "_load_node Helper Functions"
        _find_node["_find_node()"]
        _prepare_imports["_prepare_imports()"]
        _prepare_function_body["_prepare_function_body()"]
        _get_node_bound_arguments["_get_node_bound_arguments()"]
        _prepare_node_inputs["_prepare_node_inputs()"]
        _format_node_inputs_text["_format_node_inputs_text()"]
        _prepare_function_call["_prepare_function_call()"]
    end
    
    subgraph "Generated Cell Content"
        inputs_cell["catalog.load() statements"]
        imports_cell["import statements"]
        function_cell["function definition"]
        call_cell["function call"]
    end
    
    parse_argstring --> _load_node
    _load_node --> _find_node
    _load_node --> _prepare_imports
    _load_node --> _prepare_function_body
    _load_node --> _get_node_bound_arguments
    _get_node_bound_arguments --> _prepare_node_inputs
    _prepare_node_inputs --> _format_node_inputs_text
    _get_node_bound_arguments --> _prepare_function_call
    
    _format_node_inputs_text --> inputs_cell
    _prepare_imports --> imports_cell
    _prepare_function_body --> function_cell
    _prepare_function_call --> call_cell
```

The magic generates up to 4 cells:
1. **Input loading cell**: `catalog.load()` statements for node inputs
2. **Imports cell**: Import statements extracted from the node's source file
3. **Function definition cell**: The complete function body
4. **Function call cell**: A function call with properly bound arguments

Sources: [kedro/ipython/__init__.py:220-251](), [kedro/ipython/__init__.py:300-332]()

## Available Kedro Components

The `reload_kedro()` function pushes four key variables into the IPython namespace using `get_ipython().push()`:

| Variable | Type | Source | Description |
|----------|------|--------|-------------|
| `catalog` | `DataCatalog` | `context.catalog` | Dataset registry and I/O operations |
| `context` | `KedroContext` | `session.load_context()` | Project context with catalog and config |
| `pipelines` | `_ProjectPipelines` | `kedro.framework.project.pipelines` | Lazy-loaded pipeline registry |
| `session` | `KedroSession` | `KedroSession.create()` | Session orchestrating pipeline runs |

**Component Initialization and Access**
```mermaid
flowchart LR
    subgraph "reload_kedro Function"
        bootstrap_project["bootstrap_project()"]
        KedroSession_create["KedroSession.create()"]
        load_context["session.load_context()"]
        get_catalog["context.catalog"]
        get_pipelines["pipelines registry"]
        push_variables["get_ipython().push()"]
    end
    
    subgraph "IPython Namespace"
        session_var["session"]
        context_var["context"]
        catalog_var["catalog"]
        pipelines_var["pipelines"]
    end
    
    bootstrap_project --> KedroSession_create
    KedroSession_create --> load_context
    load_context --> get_catalog
    get_catalog --> push_variables
    get_pipelines --> push_variables
    
    push_variables --> session_var
    push_variables --> context_var
    push_variables --> catalog_var
    push_variables --> pipelines_var
```

### Working with Components

```python
# DataCatalog operations
catalog.list()
companies_data = catalog.load("companies")
catalog.save("companies_processed", modified_data)

# Pipeline exploration
pipelines.keys()  # Available pipeline names
pipelines["__default__"].inputs()
pipelines["__default__"].nodes

# Session-based execution
session.run()
session.run(pipeline_name="data_processing", tags=["preprocessing"])
```

Sources: [kedro/ipython/__init__.py:137-144](), [kedro/framework/project/__init__.py:38-42]()

## Debugging in Interactive Environments

Kedro's IPython integration provides several approaches for debugging pipeline nodes:

### Using the `%load_node` Magic

The `%load_node` magic is the most direct way to debug a node:

1. Identify the node that's failing
2. Load it into your notebook: `%load_node failing_node_name`
3. Run the generated cells to see the exact inputs and function behavior
4. Modify code as needed to fix issues

### Using Python Debuggers

For more complex debugging, you can use Python's built-in debugging tools:

1. Load a node with `%load_node`
2. Add the `%debug` or `%pdb` magic before running the cell with the function call
3. Step through code execution using debugger commands:

```python
# After loading a node with %load_node
%debug
function_call(input1, input2)  # This will start the debugger when run
```

For automatic debugging on errors:

```python
%pdb on  # Enable automatic debugging on exceptions
```

Common debugger commands:

| Command | Description |
|---------|-------------|
| `list` | Show current location in code |
| `p variable` | Print variable value |
| `n` | Execute next line |
| `s` | Step into function |
| `c` | Continue execution |
| `q` | Quit debugger |

Sources: [kedro/ipython/__init__.py:220-251](), [kedro/ipython/__init__.py:300-332]()

## Implementation Details

### Project Detection and Session Management

The `_resolve_project_path()` function determines the project path using multiple fallback strategies:

**Project Path Resolution Logic**
```mermaid
flowchart TD
    _resolve_project_path["_resolve_project_path()"]
    path_arg["path argument provided?"]
    local_context["local_namespace['context'] exists?"]
    find_kedro_project["find_kedro_project(Path.cwd())"]
    
    _resolve_project_path --> path_arg
    path_arg -->|Yes| resolve_path["Path(path).expanduser().resolve()"]
    path_arg -->|No| local_context
    local_context -->|Yes| context_path["local_namespace['context'].project_path"]
    local_context -->|No| find_kedro_project
    find_kedro_project --> return_path["Return discovered path or None"]
    
    resolve_path --> return_path
    context_path --> return_path
```

The `reload_kedro()` function orchestrates project initialization:

1. **Path Resolution**: Uses `_resolve_project_path()` with fallback logic
2. **Project Bootstrap**: Calls `bootstrap_project(project_path)` from `kedro.framework.startup`
3. **Module Cache Cleanup**: Removes cached modules with `_remove_cached_modules()`
4. **Session Creation**: Creates `KedroSession` with environment and parameters
5. **Variable Injection**: Pushes variables into IPython namespace using `get_ipython().push()`

### Node Loading Process

The `_load_node()` function generates debugging code through a multi-step process:

**Code Generation Pipeline**
```mermaid
flowchart TD
    subgraph "Node Analysis"
        _find_node["_find_node(node_name, pipelines)"]
        get_function["node.func"]
        _get_node_bound_arguments["_get_node_bound_arguments(node)"]
    end
    
    subgraph "Code Extraction"
        _prepare_imports["_prepare_imports(node_func)"]
        _prepare_function_body["_prepare_function_body(node_func)"]
        _prepare_node_inputs["_prepare_node_inputs(bound_args)"]
        _format_node_inputs_text["_format_node_inputs_text()"]
        _prepare_function_call["_prepare_function_call()"]
    end
    
    subgraph "Cell Generation"
        inputs_cell["Input loading cell"]
        imports_cell["Imports cell"]
        function_cell["Function definition cell"]
        call_cell["Function call cell"]
    end
    
    _find_node --> get_function
    get_function --> _get_node_bound_arguments
    get_function --> _prepare_imports
    get_function --> _prepare_function_body
    _get_node_bound_arguments --> _prepare_node_inputs
    _prepare_node_inputs --> _format_node_inputs_text
    _get_node_bound_arguments --> _prepare_function_call
    
    _format_node_inputs_text --> inputs_cell
    _prepare_imports --> imports_cell
    _prepare_function_body --> function_cell
    _prepare_function_call --> call_cell
```

The `_NodeBoundArguments` class extends `inspect.BoundArguments` to handle variable-length arguments and provides the `input_params_dict` property for generating input loading code.

Sources: [kedro/ipython/__init__.py:156-195](), [kedro/ipython/__init__.py:300-445](), [kedro/ipython/__init__.py:253-281]()

## Environment Detection and Adaptation

The `_guess_run_environment()` function detects the IPython environment to adapt cell generation behavior:

**Environment Detection Logic**
```mermaid
flowchart TD
    _guess_run_environment["_guess_run_environment()"]
    check_vscode["os.environ.get('VSCODE_PID/VSCODE_CWD')"]
    check_databricks["_is_databricks()"]
    check_jupyter["hasattr(get_ipython(), 'kernel')"]
    
    _guess_run_environment --> check_vscode
    check_vscode -->|Found| vscode_env["return 'vscode'"]
    check_vscode -->|Not Found| check_databricks
    check_databricks -->|True| databricks_env["return 'databricks'"]
    check_databricks -->|False| check_jupyter
    check_jupyter -->|True| jupyter_env["return 'jupyter'"]
    check_jupyter -->|False| ipython_env["return 'ipython'"]
```

Based on the detected environment, the `magic_load_node` function chooses the appropriate output method:

| Environment | Output Method | Implementation |
|-------------|---------------|----------------|
| `"ipython"`, `"vscode"`, `"jupyter"` | `_create_cell_with_text()` | Uses `get_ipython().set_next_input()` |
| Others (`"databricks"`, `"colab"`) | `_print_cells()` | Uses `rich.Console().print()` or `print()` |

The `_print_cells()` function uses the Rich library when available (`RICH_INSTALLED: Final = importlib.util.find_spec("rich") is not None`) to provide syntax highlighting with `rich.syntax.Syntax`.

Sources: [kedro/ipython/__init__.py:206-217](), [kedro/ipython/__init__.py:242-250](), [kedro/ipython/__init__.py:283-297]()

## Best Practices

1. **Project Path Management**: 
   - Run `%reload_kedro` with a path argument when working outside your project directory
   - For repeated use, set the path once and then use `%reload_kedro` without arguments

2. **Pipeline Exploration**:
   - Use `pipelines.keys()` to see available pipelines
   - Explore pipeline structure with `pipelines["pipeline_name"].describe()`

3. **Efficient Debugging**:
   - Use `%load_node` to isolate specific nodes
   - Enable `%pdb on` for automatic debugging of exceptions
   - Remember that `%reload_kedro` clears previous session state

4. **Environment-Specific Considerations**:
   - For VS Code: Use Kedro kernel from the kernel selector
   - For Databricks: Load extension manually with absolute project path
   - For Google Colab: Mount your project directory before loading the extension

Sources: [docs/source/notebooks_and_ipython/kedro_and_notebooks.md:402-435](https://github.com/kedro-org/kedro/blob/main/docs/source/notebooks_and_ipython/kedro_and_notebooks.md)

---

# Page: Extension Points and Hooks

# Extension Points and Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kedro/framework/context/context.py](kedro/framework/context/context.py)
- [kedro/framework/hooks/specs.py](kedro/framework/hooks/specs.py)
- [kedro/framework/project/__init__.py](kedro/framework/project/__init__.py)
- [kedro/framework/session/session.py](kedro/framework/session/session.py)
- [kedro/templates/project/{{ cookiecutter.repo_name }}/src/{{ cookiecutter.python_package }}/settings.py](kedro/templates/project/{{ cookiecutter.repo_name }}/src/{{ cookiecutter.python_package }}/settings.py)
- [tests/framework/context/test_context.py](tests/framework/context/test_context.py)
- [tests/framework/project/test_settings.py](tests/framework/project/test_settings.py)
- [tests/framework/session/conftest.py](tests/framework/session/conftest.py)
- [tests/framework/session/test_session.py](tests/framework/session/test_session.py)
- [tests/framework/session/test_session_extension_hooks.py](tests/framework/session/test_session_extension_hooks.py)

</details>



Extension Points and Hooks provide Kedro's mechanism for extending functionality at specific points in the execution lifecycle without modifying core code. This page explains how hooks are defined, implemented, and registered within a Kedro project.

For implementation examples, see [Common use cases](#7).

## Hook System Architecture

Kedro's hook system is built on [pytest's pluggy](https://pluggy.readthedocs.io/en/latest/) library, which provides a robust plugin framework. The system consists of hook specifications (extension points) defined by Kedro, and hook implementations (plugins) created by users.

```mermaid
graph TD
    subgraph "Hook System Components"
        Specs["Hook Specifications"]
        Impl["Hook Implementations"]
        Manager["Hook Manager"]
        Registry["Hook Registry"]
    end
    
    subgraph "Code Entities"
        Specs --> SpecsClass["kedro.framework.hooks.specs.py"]
        Impl --> UserHooks["<package_name>.hooks.py"]
        Manager --> CreateHookManager["_create_hook_manager()"]
        Registry --> Settings["HOOKS in settings.py"]
        Registry --> EntryPoints["kedro.hooks entry points"]
    end
    
    Manager --> Specs
    Impl --> Specs
    Registry --> Impl
    Manager --> Registry
```

Sources: [kedro/framework/hooks/specs.py:1-311](), [kedro/framework/session/session.py:122-125]()

## Hook Specifications

Kedro defines hook specifications that represent points in the execution lifecycle where custom behavior can be injected. These are organized into five namespaces:

| Namespace | Description | Execution Point |
|-----------|-------------|----------------|
| `KedroContextSpecs` | Hooks for `KedroContext` lifecycle | After context creation |
| `DataCatalogSpecs` | Hooks for `DataCatalog` lifecycle | After catalog creation |
| `PipelineSpecs` | Hooks for `Pipeline` lifecycle | Before/after pipeline run, on error |
| `NodeSpecs` | Hooks for `Node` lifecycle | Before/after node run, on error |
| `DatasetSpecs` | Hooks for dataset operations | Before/after dataset load/save |

Below is a complete diagram of all available hook specifications and when they execute:

```mermaid
graph TD
    subgraph "KedroSession Lifecycle"
        Session["KedroSession.create()"] --> Context["load_context()"]
        Context --> Catalog["_get_catalog()"]
        Context --> Run["session.run()"]
        Run --> Pipeline["pipeline execution"]
        Pipeline --> Node["node execution"]
        Node --> Dataset["dataset operations"]
    end
    
    subgraph "Hook Specifications"
        H1["after_context_created"] --> Context
        H2["after_catalog_created"] --> Catalog
        H3["before_pipeline_run"] --> Pipeline
        H4["after_pipeline_run"] --> Pipeline
        H5["on_pipeline_error"] --> Pipeline
        H6["before_node_run"] --> Node
        H7["after_node_run"] --> Node
        H8["on_node_error"] --> Node
        H9["before_dataset_loaded"] --> Dataset
        H10["after_dataset_loaded"] --> Dataset
        H11["before_dataset_saved"] --> Dataset
        H12["after_dataset_saved"] --> Dataset
    end
```

Sources: [kedro/framework/hooks/specs.py:19-312](), [kedro/framework/session/session.py:282-418]()

### Hook Specification Details

Let's look more closely at each hook specification:

#### Context Hooks
- `after_context_created(self, context)`: Called after `KedroContext` is created.

#### Catalog Hooks
- `after_catalog_created(self, catalog, conf_catalog, conf_creds, feed_dict, save_version, load_versions)`: Called after `DataCatalog` is created.

#### Pipeline Hooks
- `before_pipeline_run(self, run_params, pipeline, catalog)`: Called before pipeline execution.
- `after_pipeline_run(self, run_params, run_result, pipeline, catalog)`: Called after pipeline execution.
- `on_pipeline_error(self, error, run_params, pipeline, catalog)`: Called when pipeline execution errors.

#### Node Hooks
- `before_node_run(self, node, catalog, inputs, is_async, session_id)`: Called before node execution.
- `after_node_run(self, node, catalog, inputs, outputs, is_async, session_id)`: Called after node execution.
- `on_node_error(self, error, node, catalog, inputs, is_async, session_id)`: Called when node execution errors.

#### Dataset Hooks
- `before_dataset_loaded(self, dataset_name, node)`: Called before dataset loading.
- `after_dataset_loaded(self, dataset_name, data, node)`: Called after dataset loading.
- `before_dataset_saved(self, dataset_name, data, node)`: Called before dataset saving.
- `after_dataset_saved(self, dataset_name, data, node)`: Called after dataset saving.

Sources: [kedro/framework/hooks/specs.py:19-311]()

## Creating Hook Implementations

To implement hooks, create a class with methods that match the hook specification names and decorate them with the `@hook_impl` decorator:

```python
# src/<package_name>/hooks.py
from kedro.framework.hooks import hook_impl
from kedro.pipeline.node import Node

class ProjectHooks:
    @hook_impl
    def before_node_run(self, node: Node) -> None:
        print(f"About to run node: {node.name}")
        
    @hook_impl
    def after_node_run(self, node: Node, outputs: dict) -> None:
        print(f"Completed node: {node.name}")
```

A single hook implementation doesn't need to implement all specification methods - it can implement any subset needed for your use case.

Sources: [docs/source/hooks/introduction.md:54-98]()

## Hook Registration

Hooks must be registered with Kedro to be called during execution. There are two ways to register hooks:

### Project-Level Registration

Register hooks in your project's `settings.py` file:

```python
# src/<package_name>/settings.py
from <package_name>.hooks import ProjectHooks

HOOKS = (ProjectHooks(),)
```

The `HOOKS` variable takes a tuple of hook implementation instances. When a `KedroSession` is created, these hooks are registered with the hook manager.

Sources: [kedro/templates/project/{{ cookiecutter.repo_name }}/src/{{ cookiecutter.python_package }}/settings.py:5-9](), [kedro/framework/session/session.py:122-124]()

### Plugin-Level Registration

For Kedro plugins, hooks can be registered via entry points in the plugin's `setup.py`:

```python
setup(
    name="kedro-myplugin",
    entry_points={"kedro.hooks": ["myplugin = kedro_myplugin.hooks:hooks"]},
)
```

When a `KedroSession` is created, it automatically discovers and registers hooks from plugins.

Sources: [docs/source/hooks/introduction.md:121-134](), [kedro/framework/session/session.py:124]()

## Hook Execution

The following sequence diagram shows the execution flow and when hooks are invoked during a Kedro pipeline run:

```mermaid
sequenceDiagram
    participant User
    participant KSession as "KedroSession"
    participant KContext as "KedroContext"
    participant KCatalog as "DataCatalog"
    participant Pipeline
    participant Node
    
    User->>KSession: create()
    KSession->>KContext: load_context()
    Note over KContext: after_context_created
    KContext->>KCatalog: _get_catalog()
    Note over KCatalog: after_catalog_created
    
    User->>KSession: run()
    Note over KSession: before_pipeline_run
    
    loop For each node in pipeline
        Note over Node: before_node_run
        
        loop For each input dataset
            Note over KCatalog: before_dataset_loaded
            Node->>KCatalog: load(dataset_name)
            KCatalog-->>Node: data
            Note over KCatalog: after_dataset_loaded
        end
        
        Node->>Node: execute node function
        
        loop For each output dataset
            Note over KCatalog: before_dataset_saved
            Node->>KCatalog: save(dataset_name, data)
            Note over KCatalog: after_dataset_saved
        end
        
        Note over Node: after_node_run
    end
    
    Note over KSession: after_pipeline_run
```

Sources: [kedro/framework/session/session.py:282-418](), [kedro/framework/context/context.py:245-262]()

## Hook Execution Order

Hooks are executed in LIFO (Last-In-First-Out) order, which means the hook implementations registered last will be executed first.

The registration order is:
1. Plugin hooks (in alphabetical order of plugin names)
2. Project hooks (in the order specified in `HOOKS` in settings.py, but in reverse)

You can control execution order using the `tryfirst` and `trylast` arguments:

```python
@hook_impl(tryfirst=True)
def before_node_run(self, node: Node) -> None:
    """This hook will try to run before other hooks."""
    pass
```

Sources: [docs/source/hooks/introduction.md:138-146]()

## Disabling Plugin Hooks

You can disable hooks from specific plugins using the `DISABLE_HOOKS_FOR_PLUGINS` setting:

```python
# src/<package_name>/settings.py
DISABLE_HOOKS_FOR_PLUGINS = ("kedro-viz",)
```

This prevents hooks from the specified plugins from being registered, even if the plugin is installed.

Sources: [kedro/templates/project/{{ cookiecutter.repo_name }}/src/{{ cookiecutter.python_package }}/settings.py:11-12](), [kedro/framework/session/session.py:124]()

## Implementation in the Kedro Framework

Let's look at how hooks are implemented within Kedro's framework:

```mermaid
graph TD
    subgraph "Kedro Session Creation"
        SC["KedroSession.create()"] --> Init["__init__(...)"]
        Init --> CreateHM["_create_hook_manager()"]
        CreateHM --> RegHooks["_register_hooks(hook_manager, settings.HOOKS)"]
        RegHooks --> RegEP["_register_hooks_entry_points(...)"]
    end
    
    subgraph "Kedro Session Execution"
        Run["session.run()"] --> BPR["hook_manager.hook.before_pipeline_run()"]
        BPR --> RunPipeline["runner.run(pipeline, catalog, hook_manager, session_id)"]
        RunPipeline --> APR["hook_manager.hook.after_pipeline_run()"]
        RunPipeline -- error --> OPE["hook_manager.hook.on_pipeline_error()"]
    end
```

In `KedroSession.__init__`, hooks are registered from both settings and entry points:

```python
hook_manager = _create_hook_manager()
_register_hooks(hook_manager, settings.HOOKS)
_register_hooks_entry_points(hook_manager, settings.DISABLE_HOOKS_FOR_PLUGINS)
self._hook_manager = hook_manager
```

During `session.run()`, hooks are invoked at appropriate points:

```python
hook_manager.hook.before_pipeline_run(
    run_params=record_data, pipeline=filtered_pipeline, catalog=catalog
)
try:
    run_result = runner.run(filtered_pipeline, catalog, hook_manager, session_id)
    self._run_called = True
except Exception as error:
    hook_manager.hook.on_pipeline_error(
        error=error, run_params=record_data, pipeline=filtered_pipeline, catalog=catalog,
    )
    raise
    
hook_manager.hook.after_pipeline_run(
    run_params=record_data, run_result=run_result, 
    pipeline=filtered_pipeline, catalog=catalog,
)
```

Sources: [kedro/framework/session/session.py:122-125](), [kedro/framework/session/session.py:395-417]()

## Common Use Cases

Here are some of the most common use cases for hooks:

1. **Logging and Monitoring**: Track execution time, memory usage, or log node inputs/outputs.
2. **Data Validation**: Validate datasets before or after they are loaded or saved.
3. **Credential Management**: Load credentials from external sources like cloud key vaults.
4. **Debugging**: Set up post-mortem debugging when nodes or pipelines fail.
5. **Metrics Collection**: Collect metrics about pipeline execution for monitoring.

For more details and examples, see the [common use cases documentation](../hooks/common_use_cases.md).

Sources: [docs/source/hooks/common_use_cases.md:3-290](), [docs/source/hooks/examples.md:1-291]()

## Summary

Kedro's Extension Points and Hooks system provides a powerful mechanism for extending the framework's functionality at key points in the execution lifecycle. By implementing hooks, you can add custom behavior without modifying Kedro's core code.

Key points:
- Hooks are defined as specifications in `kedro.framework.hooks.specs`
- Hook implementations are created with the `@hook_impl` decorator
- Hooks can be registered in project settings or via plugin entry points
- Hooks execute in LIFO order, with control via `tryfirst` and `trylast`
- Hooks can be disabled for specific plugins

This extensibility mechanism is central to Kedro's design, allowing both core framework extension and project-specific customization.

Sources: [kedro/framework/hooks/specs.py:1-311](), [kedro/framework/session/session.py:105-129](), [docs/source/hooks/introduction.md:1-153]()

---

# Page: Logging System

# Logging System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kedro/logging.py](kedro/logging.py)
- [kedro/utils.py](kedro/utils.py)
- [tests/framework/project/test_logging.py](tests/framework/project/test_logging.py)

</details>



## Purpose and Scope

Kedro's logging system provides enhanced logging capabilities built on Python's standard logging framework, with rich formatting, improved tracebacks, and project-level configuration management. The system is designed to provide better developer experience through colorized output, structured formatting, and integration with Kedro's project lifecycle.

This document covers the logging infrastructure, configuration management, and rich formatting features. For information about project configuration and settings, see [Configuration System](#6). For details about session and context management, see [Session and Context](#5).

## System Architecture

The logging system is built around a custom `RichHandler` that extends the standard Rich logging handler with Kedro-specific features. The system integrates with Kedro's project configuration and provides environment-aware logging setup.

```mermaid
graph TB
    subgraph "Configuration Layer"
        A[KEDRO_LOGGING_CONFIG] --> B["_ProjectLogging"]
        C["conf/logging.yml"] --> B
        D["Default Config"] --> B
    end
    
    subgraph "Handler Layer"
        B --> E["RichHandler"]
        E --> F["rich.logging.RichHandler"]
        E --> G["rich.traceback.install"]
        E --> H["rich.pretty.install"]
    end
    
    subgraph "Application Layer"
        I["Logger instances"] --> E
        J["DataCatalog"] --> I
        K["Pipeline execution"] --> I
        L["CLI commands"] --> I
    end
    
    subgraph "Output Layer"
        E --> M["Console output"]
        E --> N["File output"]
        E --> O["Structured logs"]
    end
    
    subgraph "Environment Detection"
        P["_is_databricks()"] --> E
        Q["Environment variables"] --> B
    end
```

Sources: [kedro/logging.py:16-82](), [tests/framework/project/test_logging.py:17-27](), [kedro/utils.py:102-111]()

## Core Components

### RichHandler Class

The `RichHandler` is the centerpiece of Kedro's logging system, extending Rich's logging handler with additional features:

```mermaid
graph LR
    subgraph "RichHandler Features"
        A["RichHandler.__init__"] --> B["Set markup=True default"]
        A --> C["logging.captureWarnings(True)"]
        A --> D["rich.pretty.install()"]
        A --> E["Traceback configuration"]
        
        F["RichHandler.emit"] --> G["Process rich_format extra"]
        F --> H["Apply color markup"]
        F --> I["Call super().emit()"]
    end
    
    subgraph "Rich Integration"
        J["rich.logging.RichHandler"] --> A
        K["rich.traceback.install"] --> E
        L["rich.pretty.install"] --> D
    end
    
    subgraph "Configuration Mapping"
        M["tracebacks_*"] --> E
        N["Constructor kwargs"] --> O["Traceback install kwargs"]
    end
```

The handler provides several key capabilities:

| Feature | Description | Configuration |
|---------|-------------|---------------|
| **Rich Markup** | Colored text formatting with markup syntax | `markup: True` (default) |
| **Pretty Printing** | Enhanced object representation | Automatically enabled |
| **Rich Tracebacks** | Improved traceback formatting | `rich_tracebacks: True` |
| **Warning Capture** | Redirect warnings to logging | Always enabled |
| **Color Formatting** | Dynamic color application via `rich_format` | Runtime via log record extra |

Sources: [kedro/logging.py:16-82](), [tests/framework/project/test_logging.py:64-138]()

### Configuration System

The logging configuration follows a hierarchical approach with multiple sources:

```mermaid
graph TD
    subgraph "Configuration Sources"
        A["KEDRO_LOGGING_CONFIG env var"] --> B["Custom config file"]
        C["conf/logging.yml"] --> D["Project config"]
        E["Default configuration"] --> F["Built-in settings"]
    end
    
    subgraph "Loading Priority"
        B --> G["_ProjectLogging.data"]
        D --> G
        F --> G
    end
    
    subgraph "Configuration Structure"
        G --> H["version: 1"]
        G --> I["disable_existing_loggers: False"]
        G --> J["handlers.rich"]
        G --> K["loggers.kedro"]
        G --> L["loggers.<project_name>"]
        G --> M["root.handlers"]
    end
    
    subgraph "Handler Configuration"
        J --> N["class: kedro.logging.RichHandler"]
        J --> O["rich_tracebacks: True"]
        J --> P["tracebacks_show_locals: optional"]
        J --> Q["tracebacks_suppress: optional"]
    end
```

Sources: [tests/framework/project/test_logging.py:43-61](), [tests/framework/project/test_logging.py:175-192]()

## Rich Integration Features

### Markup and Formatting

The system supports Rich markup for colored and styled text output:

```mermaid
graph LR
    subgraph "Markup Processing"
        A["Log message with args"] --> B["Check for rich_format extra"]
        B --> C["Apply _format_rich() to args"]
        C --> D["Update LogRecord"]
        D --> E["Emit formatted message"]
    end
    
    subgraph "Format Types"
        F["String markup"] --> G["[red]text[/red]"]
        H["List of colors"] --> I["[blue]arg1[/blue], [red]arg2[/red]"]
    end
    
    subgraph "Validation"
        J["Type checking"] --> K["List required for rich_format"]
        K --> L["TypeError if invalid"]
    end
```

The `_format_rich` function provides the core markup functionality:

- Input: `value` (string) and `markup` (color/style)
- Output: `[markup]value[/markup]` format
- Used by: `RichHandler.emit()` and utility functions

Sources: [kedro/logging.py:62-82](), [kedro/utils.py:163-166](), [tests/framework/project/test_logging.py:154-158]()

### Traceback Enhancement

Rich traceback features provide improved error reporting with configurable options:

| Configuration Option | Purpose | Default |
|----------------------|---------|---------|
| `rich_tracebacks` | Enable/disable rich tracebacks | `True` |
| `tracebacks_show_locals` | Show local variables in tracebacks | Not set |
| `tracebacks_suppress` | Modules/paths to suppress from tracebacks | `[click, sys.executable.parent]` |

The system automatically suppresses Click framework and Python executable paths to reduce noise in tracebacks.

Sources: [kedro/logging.py:42-60](), [tests/framework/project/test_logging.py:90-138]()

## Environment-Specific Behavior

### Databricks Compatibility

The logging system includes special handling for Databricks environments:

```mermaid
graph TD
    subgraph "Environment Detection"
        A["_is_databricks()"] --> B["Check DATABRICKS_RUNTIME_VERSION"]
        B --> C["Return True/False"]
    end
    
    subgraph "Rich Handler Behavior"
        C --> D["If Databricks"]
        C --> E["If not Databricks"]
        D --> F["Skip rich.traceback.install()"]
        D --> G["Enable rich.pretty.install()"]
        E --> H["Enable rich.traceback.install()"]
        E --> I["Enable rich.pretty.install()"]
    end
    
    subgraph "Reason"
        J["Rich traceback incompatibility"] --> F
        K["GitHub issue #2455"] --> J
    end
```

Sources: [kedro/logging.py:56-60](), [kedro/utils.py:102-111](), [tests/framework/project/test_logging.py:141-152]()

### Project Integration

The logging system integrates with Kedro's project configuration:

```mermaid
graph TB
    subgraph "Project Setup"
        A["configure_project(project_name)"] --> B["Update LOGGING.data"]
        B --> C["Add project logger config"]
        C --> D["Set project logger level"]
    end
    
    subgraph "Logger Hierarchy"
        E["root logger"] --> F["kedro logger"]
        E --> G["<project_name> logger"]
        F --> H["INFO level"]
        G --> I["INFO level"]
    end
    
    subgraph "Handler Assignment"
        J["RichHandler"] --> E
        K["Console output"] --> J
        L["Rich formatting"] --> J
    end
```

Sources: [tests/framework/project/test_logging.py:36-41]()

## DataCatalog Integration

The logging system provides special integration with the DataCatalog for dataset operations:

```mermaid
graph LR
    subgraph "DataCatalog Logging"
        A["DataCatalog._use_rich_markup"] --> B["Control markup usage"]
        B --> C["If True: Use rich markup"]
        B --> D["If False: Plain text"]
    end
    
    subgraph "Rich Handler Detection"
        E["_has_rich_handler()"] --> F["Check logger handlers"]
        F --> G["Look for RichHandler instances"]
        G --> H["Return boolean result"]
    end
    
    subgraph "Conditional Formatting"
        I["Dataset operations"] --> J["Check _use_rich_markup"]
        J --> K["Apply appropriate formatting"]
        K --> L["Log with/without markup"]
    end
```

The system includes utility functions to detect Rich handler presence and format messages appropriately based on the handler type.

Sources: [kedro/utils.py:152-161](), [tests/framework/project/test_logging.py:194-219]()

## Configuration Examples

### Default Configuration Structure

```yaml
version: 1
disable_existing_loggers: False
handlers:
  rich:
    class: "kedro.logging.RichHandler"
    rich_tracebacks: True
loggers:
  kedro:
    level: "INFO"
root:
  handlers: ["rich"]
```

### Extended Configuration with Traceback Options

```yaml
version: 1
disable_existing_loggers: False
handlers:
  rich:
    class: "kedro.logging.RichHandler"
    rich_tracebacks: True
    tracebacks_show_locals: True
    tracebacks_suppress: ["custom_module"]
loggers:
  kedro:
    level: "DEBUG"
  my_project:
    level: "INFO"
root:
  handlers: ["rich"]
```

Sources: [tests/framework/project/test_logging.py:17-27](), [tests/framework/project/test_logging.py:99-112]()

---

# Page: Development and Build System

# Development and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [docs/api/io/kedro.io.CatalogConfigResolver.md](docs/api/io/kedro.io.CatalogConfigResolver.md)
- [docs/api/io/kedro.io.CatalogProtocol.md](docs/api/io/kedro.io.CatalogProtocol.md)
- [docs/api/io/kedro.io.SharedMemoryCatalogProtocol.md](docs/api/io/kedro.io.SharedMemoryCatalogProtocol.md)
- [docs/api/io/kedro.io.md](docs/api/io/kedro.io.md)
- [docs/build/run_a_pipeline.md](docs/build/run_a_pipeline.md)
- [docs/catalog-data/advanced_data_catalog_usage.md](docs/catalog-data/advanced_data_catalog_usage.md)
- [docs/catalog-data/data_catalog.md](docs/catalog-data/data_catalog.md)
- [docs/catalog-data/data_catalog_yaml_examples.md](docs/catalog-data/data_catalog_yaml_examples.md)
- [docs/tutorials/test_a_project.md](docs/tutorials/test_a_project.md)
- [features/environment.py](features/environment.py)
- [features/steps/sh_run.py](features/steps/sh_run.py)
- [features/windows_reqs.txt](features/windows_reqs.txt)
- [mkdocs.yml](mkdocs.yml)
- [pyproject.toml](pyproject.toml)

</details>



This document covers Kedro's development environment, build system, testing framework, and documentation generation infrastructure. It explains the tools and configurations that enable code quality, automated testing, and project packaging.

For information about project configuration and runtime settings, see [Configuration System](#6). For details about CLI commands available to end users, see [Command Line Interface](#7).

## Overview

Kedro's development and build system is centered around modern Python tooling with `pyproject.toml` as the primary configuration file. The system supports multiple development workflows including local development, automated testing, documentation generation, and package distribution.

## Build System Architecture

```mermaid
graph TB
    subgraph "Project Configuration"
        A["pyproject.toml"]
        B["requirements.txt"]
        C["Makefile"]
    end
    
    subgraph "Package Management"
        D["setuptools"]
        E["build"]
        F["pip/uv"]
    end
    
    subgraph "Code Quality"
        G["ruff"]
        H["mypy"]
        I["pre-commit"]
    end
    
    subgraph "Testing"
        J["pytest"]
        K["behave"]
        L["coverage"]
    end
    
    subgraph "Documentation"
        M["mkdocs"]
        N["mkdocstrings"]
        O["material theme"]
    end
    
    A --> D
    A --> G
    A --> H
    A --> J
    A --> M
    C --> F
    C --> G
    C --> J
    C --> M
    I --> G
    I --> H
```

**Build System Configuration**

The build system is defined in [pyproject.toml:2-5]() using PEP 518 standards:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `setuptools` | Package building backend | [pyproject.toml:4]() |
| `build` | Build frontend tool | [pyproject.toml:16]() |
| Dynamic versioning | Version from `kedro.__version__` | [pyproject.toml:125]() |

**Project Metadata**

Core project information is centralized in [pyproject.toml:7-53]():
- Dependencies are specified with version constraints
- Python version requirement: `>=3.9` [pyproject.toml:13]()
- Supported Python versions: 3.9-3.13 [pyproject.toml:47-51]()

Sources: [pyproject.toml:1-126](), [Makefile:51-52]()

## Development Workflow Tools

```mermaid
graph LR
    subgraph "Developer Actions"
        A["git commit"]
        B["make install"]
        C["make test"]
        D["make lint"]
        E["make serve-docs"]
    end
    
    subgraph "Automation Layer"
        F["pre-commit hooks"]
        G["pytest execution"]
        H["ruff formatting"]
        I["mkdocs serve"]
    end
    
    subgraph "Tools"
        J["ruff"]
        K["mypy"]
        L["pytest"]
        M["mkdocs"]
        N["behave"]
    end
    
    A --> F
    B --> G
    C --> L
    C --> N
    D --> H
    D --> K
    E --> I
    F --> J
    F --> K
    G --> L
    H --> J
    I --> M
```

**Makefile Commands**

The [Makefile:1-81]() provides standardized development commands:

| Command | Purpose | Implementation |
|---------|---------|----------------|
| `make install` | Install package in development mode | `uv pip install --system -e .` |
| `make test` | Run unit tests with parallelization | `pytest --numprocesses 4 --dist loadfile` |
| `make lint` | Run code quality checks | `pre-commit run -a --hook-stage manual` |
| `make e2e-tests` | Execute end-to-end tests | `behave --tags=-skip` |
| `make serve-docs` | Start documentation server | `mkdocs serve --open` |

**Pre-commit Integration**

Code quality is enforced through pre-commit hooks defined in [.pre-commit-config.yaml:1-50]():

- **Ruff**: Linting and formatting [.pre-commit-config.yaml:7-17]()
- **Standard hooks**: Trailing whitespace, YAML validation [.pre-commit-config.yaml:19-34]()
- **Import linting**: Dependency validation [.pre-commit-config.yaml:36-42]()
- **Secret detection**: Prevents credential commits [.pre-commit-config.yaml:44-49]()

Sources: [Makefile:1-81](), [.pre-commit-config.yaml:1-50]()

## Testing Framework

```mermaid
graph TB
    subgraph "Test Types"
        A["Unit Tests"]
        B["Integration Tests"]
        C["E2E Tests"]
    end
    
    subgraph "Test Runners"
        D["pytest"]
        E["behave"]
        F["coverage"]
    end
    
    subgraph "Test Environment"
        G["features/environment.py"]
        H["test fixtures"]
        I["virtual environments"]
    end
    
    subgraph "CI/CD"
        J["GitHub Actions"]
        K["test matrix"]
        L["coverage reporting"]
    end
    
    A --> D
    B --> D
    C --> E
    D --> F
    E --> G
    G --> I
    D --> J
    E --> J
    F --> L
```

**Pytest Configuration**

Testing is configured in [pyproject.toml:151-167]() with comprehensive settings:

- **Coverage**: 100% requirement [pyproject.toml:132]()
- **Parallel execution**: `--numprocesses 4` for performance
- **Test discovery**: `testpaths = ["tests"]` [pyproject.toml:165-167]()
- **Coverage exclusions**: Templates and specific modules [pyproject.toml:134-143]()

**Behave E2E Testing**

End-to-end testing uses Behave with custom environment setup in [features/environment.py:28-135]():

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `before_all()` | Setup test environment | Install kedro and dependencies |
| `_setup_minimal_env()` | Create isolated environment | Virtual environment with clean PATH |
| `_create_new_venv()` | Fresh Python environment | Using `venv.main()` |

**Test Utilities**

Shell command execution for tests is handled by [features/steps/sh_run.py:10-106]():
- `run()`: Execute commands with output capture
- `ChildTerminatingPopen`: Process management with cleanup
- Cross-platform compatibility for Windows/Unix

Sources: [pyproject.toml:151-167](), [features/environment.py:28-135](), [features/steps/sh_run.py:10-106]()

## Documentation System

```mermaid
graph TB
    subgraph "Documentation Sources"
        A["docs/ markdown files"]
        B["API docstrings"]
        C["mkdocs.yml config"]
    end
    
    subgraph "MkDocs Plugins"
        D["mkdocstrings"]
        E["mermaid2"]
        F["autorefs"]
        G["material theme"]
    end
    
    subgraph "Generated Content"
        H["API documentation"]
        I["User guides"]
        J["LLM context file"]
    end
    
    subgraph "Deployment"
        K["GitHub Pages"]
        L["Read the Docs"]
        M["site/ directory"]
    end
    
    A --> D
    B --> D
    C --> G
    D --> H
    E --> I
    F --> H
    G --> M
    H --> K
    I --> L
    J --> L
```

**MkDocs Configuration**

Documentation is built using MkDocs with Material theme, configured in [mkdocs.yml:1-466]():

- **Theme**: Material design with custom styling [mkdocs.yml:6-49]()
- **Plugins**: API documentation generation [mkdocs.yml:51-94]()
- **Navigation**: Hierarchical structure [mkdocs.yml:293-466]()

**Key Documentation Features**

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| API docs | `mkdocstrings-python` | Auto-generate from docstrings |
| Mermaid diagrams | `mkdocs-mermaid2-plugin` | Technical diagrams |
| LLM context | `mkdocs-llmstxt` | AI assistant integration |
| Cross-references | `mkdocs-autorefs` | Link validation |

**Build Commands**

Documentation workflow through [Makefile:28-44]():
- `make serve-docs`: Development server with live reload
- `make build-docs`: Static site generation
- `make linkcheck`: Validate internal and external links

Sources: [mkdocs.yml:1-466](), [Makefile:28-44]()

## Code Quality Tools

```mermaid
graph LR
    subgraph "Linting Tools"
        A["ruff"]
        B["mypy"]
        C["import-linter"]
    end
    
    subgraph "Configuration"
        D["pyproject.toml [tool.ruff]"]
        E["pyproject.toml [tool.mypy]"]
        F["pyproject.toml [tool.importlinter]"]
    end
    
    subgraph "Checks"
        G["code formatting"]
        H["type checking"]
        I["import dependencies"]
        J["security scanning"]
    end
    
    A --> D
    B --> E
    C --> F
    D --> G
    E --> H
    F --> I
    A --> J
```

**Ruff Configuration**

Ruff handles both linting and formatting, configured in [pyproject.toml:231-254]():

- **Selected rules**: Pyflakes, pycodestyle, isort, pyupgrade, Pylint [pyproject.toml:234-245]()
- **Line length**: 88 characters [pyproject.toml:232]()
- **Import sorting**: First-party package recognition [pyproject.toml:248-249]()

**Type Checking**

MyPy configuration in [pyproject.toml:255-258]():
- Ignore missing imports for external packages
- Exclude template directories and test files
- Strict type checking enabled via Makefile

**Import Dependency Validation**

Architectural constraints enforced through [pyproject.toml:169-230]():

| Contract | Purpose | Layers |
|----------|---------|--------|
| Layer separation | Enforce architectural boundaries | CLI → Context → Library |
| Module independence | Prevent circular dependencies | Pipeline ↔ IO |
| Config isolation | Restrict config module imports | Config ⊥ Runner/IO/Pipeline |

Sources: [pyproject.toml:231-258](), [pyproject.toml:169-230]()

## Package Distribution

The build system supports multiple distribution formats:

**Package Building**

Standard package building via [Makefile:51-52]():
```bash
python -m pip install build && python -m build
```

**Databricks Integration**

Special build process for Databricks deployment [Makefile:66-68]():
- Custom build script: `tools/databricks_build.py`
- Platform-specific packaging requirements

**Dependency Groups**

Optional dependencies defined in [pyproject.toml:55-103]():

| Group | Purpose | Key Dependencies |
|-------|---------|------------------|
| `test` | Development testing | pytest, behave, mypy |
| `docs` | Documentation building | mkdocs, mkdocs-material |
| `jupyter` | Notebook integration | ipylab, notebook |
| `all` | Complete installation | All optional groups |

Sources: [pyproject.toml:55-103](), [Makefile:51-68]()

---

# Page: Contributing to Kedro

# Contributing to Kedro

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yml](.readthedocs.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive guide for contributing to the Kedro project, covering community participation, governance structure, development processes, and technical standards. Kedro welcomes contributions at all levels, from community engagement to code development and project governance.

For information about using Kedro's CLI commands, see [Command Line Interface](#7). For details about the build system and development tools, see [Development and Build System](#11).

## Community and Getting Started

Kedro is an open-source Python framework hosted by the [LF AI & Data Foundation](https://lfaidata.foundation/) with a vibrant global community of contributors and maintainers.

### Join the Community

```mermaid
graph TB
    subgraph "Community Channels"
        A["Kedro Slack"] --> B["Technical Questions"]
        A --> C["News & Announcements"]
        A --> D["Community Showcases"]
        E["Linen Archive"] --> F["Searchable Discussions"]
        G["GitHub Discussions"] --> H["Feature Requests"]
        G --> I["Bug Reports"]
    end
    
    subgraph "Community Events"
        J["Kedro Coffee Chat"] --> K["Bi-weekly Updates"]
        J --> L["Live Q&A Sessions"]
        J --> M["Community Demos"]
    end
    
    subgraph "Community Content"
        N["awesome-kedro"] --> O["Community Projects"]
        N --> P["Tutorials & Blogs"]
        N --> Q["Video Content"]
    end
    
    A --> J
    B --> E
    C --> J
    O --> A
```

**Kedro Community Ecosystem**

The Kedro community provides multiple channels for engagement, learning, and collaboration across different platforms and formats.

### Community Participation Options

| Activity | Platform | Purpose |
|----------|----------|---------|
| Technical Questions | [Slack](https://slack.kedro.org/) | Get help and share knowledge |
| Showcase Projects | [awesome-kedro](https://github.com/kedro-org/awesome-kedro) | Share community creations |
| Live Discussions | [Kedro Coffee Chat](https://github.com/kedro-org/kedro/wiki/Kedro-Coffee-Chat) | Bi-weekly community calls |
| Discussion Archive | [Linen Archive](https://linen-slack.kedro.org/) | Browse past conversations |

Sources: [README.md:101-121](), [CONTRIBUTING.md:5-9]()

## Types of Contributions

Kedro welcomes diverse forms of contribution beyond code development. Contributors can participate at any level based on their skills and interests.

### Contribution Categories

```mermaid
graph TB
    subgraph "Community Contributions"
        A["Answer Questions"] --> B["Slack Support"]
        A --> C["GitHub Discussions"]
        D["Create Content"] --> E["Blog Posts"]
        D --> F["Tutorials"]
        D --> G["Video Demos"]
        H["Share Projects"] --> I["awesome-kedro PR"]
    end
    
    subgraph "Documentation Contributions"
        J["Fix Typos"] --> K["README Updates"]
        J --> L["Documentation Pages"]
        M["Improve Guides"] --> N["User Documentation"]
        M --> O["API Documentation"]
        M --> P["Tutorial Content"]
    end
    
    subgraph "Code Contributions"
        Q["Bug Reports"] --> R["Issue Creation"]
        Q --> S["Reproduction Cases"]
        T["Bug Fixes"] --> U["Pull Requests"]
        V["Feature Development"] --> W["New Functionality"]
        V --> X["Performance Improvements"]
    end
    
    subgraph "Project Governance"
        Y["Review PRs"] --> Z["Code Review"]
        Y --> AA["Documentation Review"]
        BB["TSC Participation"] --> CC["Technical Decisions"]
        BB --> DD["Project Direction"]
    end
```

**Kedro Contribution Ecosystem**

Contributors can engage across multiple dimensions, from community support to technical development and project governance.

### Getting Started with Contributions

| Contribution Type | Getting Started | Impact Level |
|------------------|----------------|--------------|
| Community Support | Join Slack, answer questions | Immediate |
| Documentation | Fix typos, improve clarity | High visibility |
| Bug Reports | Create detailed issue reports | Development priority |
| Code Development | Fork repo, create PR | Core functionality |
| Content Creation | Write blogs, create tutorials | Community growth |

Sources: [CONTRIBUTING.md:11-15](), [README.md:96-98]()

## Governance and Technical Steering Committee

Kedro operates under a formal governance structure as an incubating project within the LF AI & Data Foundation, a sub-organization of the Linux Foundation.

### Technical Steering Committee Structure

```mermaid
graph TB
    subgraph "LF AI & Data Foundation"
        A["Linux Foundation"] --> B["LF AI & Data"]
        B --> C["Kedro Project"]
    end
    
    subgraph "Project Governance"
        C --> D["Technical Steering Committee"]
        D --> E["Current Maintainers"]
        D --> F["Technical Charter"]
        F --> G["Decision Making Process"]
        F --> H["Membership Criteria"]
    end
    
    subgraph "Maintainer Responsibilities"
        E --> I["Code Review"]
        E --> J["Technical Direction"]
        E --> K["Community Leadership"]
        E --> L["Release Management"]
    end
    
    subgraph "Community to TSC Pipeline"
        M["Community Contributors"] --> N["Regular Contributions"]
        N --> O["Recognition Process"]
        O --> P["TSC Invitation"]
        P --> Q["Maintainer Status"]
    end
    
    Q --> E
```

**Kedro Governance Structure**

The Technical Steering Committee provides project leadership and technical direction, with a clear path for community members to become maintainers.

### Becoming a Maintainer

The path to maintainership involves consistent contribution and community recognition:

| Stage | Requirements | Recognition |
|-------|--------------|-------------|
| Contributor | Submit PRs, engage community | Community participation |
| Regular Contributor | Consistent contributions, code reviews | Established expertise |
| Maintainer Candidate | Technical leadership, community trust | TSC nomination |
| TSC Member | Formal invitation process | Project governance role |

Sources: [CONTRIBUTING.md:17-22]()

## Development Process and Standards

Kedro maintains high standards for code quality, documentation, and testing through established development processes and automated tooling.

### Development Workflow

```mermaid
graph TB
    subgraph "Development Setup"
        A["Fork Repository"] --> B["Clone Locally"]
        B --> C["Install Dependencies"]
        C --> D["uv pip install kedro[dev]"]
    end
    
    subgraph "Development Process"
        E["Create Feature Branch"] --> F["Implement Changes"]
        F --> G["Write Tests"]
        G --> H["Update Documentation"]
        H --> I["Run Quality Checks"]
    end
    
    subgraph "Quality Assurance"
        I --> J["pytest Tests"]
        I --> K["ruff Linting"]
        I --> L["MyPy Type Checking"]
        I --> M["Documentation Build"]
        J --> N["Pre-commit Hooks"]
    end
    
    subgraph "Submission Process"
        N --> O["Create Pull Request"]
        O --> P["CI/CD Pipeline"]
        P --> Q["Code Review"]
        Q --> R["Merge Approval"]
    end
    
    D --> E
    R --> S["Merge to main/develop"]
```

**Kedro Development Workflow**

The development process ensures code quality through automated testing, linting, and peer review before merging contributions.

### Code Quality Standards

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `pytest` | Unit and integration testing | Test-driven development |
| `ruff` | Linting and formatting | Code style enforcement |
| `MyPy` | Static type checking | Type safety validation |
| `pre-commit` | Pre-commit hooks | Quality gate enforcement |
| `MkDocs` | Documentation generation | API and user documentation |

Sources: [README.md:59](), [.readthedocs.yml:17-23]()

## Documentation and Build System

Kedro uses MkDocs for documentation generation with automated build and deployment processes integrated into the development workflow.

### Documentation Infrastructure

```mermaid
graph TB
    subgraph "Documentation Sources"
        A["API Documentation"] --> B["mkdocstrings"]
        C["User Guides"] --> D["Markdown Files"]
        E["Tutorials"] --> F["Step-by-step Guides"]
    end
    
    subgraph "Build System"
        G["mkdocs.yml"] --> H["MkDocs Configuration"]
        H --> I["Documentation Build"]
        I --> J["Static Site Generation"]
    end
    
    subgraph "Deployment Pipeline"
        K[".readthedocs.yml"] --> L["Read the Docs Config"]
        L --> M["Automated Deployment"]
        M --> N["docs.kedro.org"]
    end
    
    subgraph "Quality Assurance"
        O["Documentation Review"] --> P["Technical Accuracy"]
        O --> Q["Style Consistency"]
        O --> R["Link Validation"]
    end
    
    B --> I
    D --> I
    F --> I
    J --> M
    P --> M
```

**Documentation Build and Deployment Pipeline**

The documentation system automatically builds and deploys documentation from source files using MkDocs and Read the Docs integration.

### Build Configuration Details

The documentation build process uses specific tooling and configuration:

- **Build Tool**: MkDocs with mkdocstrings for API documentation
- **Python Version**: 3.9 for consistent builds
- **Deployment**: Read the Docs with automated updates
- **Dependencies**: Installed via `uv pip install .[docs]`

Sources: [.readthedocs.yml:1-32]()

## Contribution Workflow

### Complete Contribution Process

```mermaid
graph TB
    subgraph "Development Phase"
        A["Fork Repository"] --> B["Create Feature Branch"]
        B --> C["Implement Changes"]
        C --> D["Write/Update Tests"]
        D --> E["Update Documentation"]
    end
    
    subgraph "Quality Assurance"
        F["Pre-commit Hooks"] --> G["Linting Checks"]
        G --> H["Style Validation"]
        H --> I["Spell Checking"]
        I --> J["Test Execution"]
    end
    
    subgraph "Submission Process"
        K["Create Pull Request"] --> L["CI/CD Pipeline"]
        L --> M["Merge Gatekeeper"]
        M --> N["Status Check Validation"]
        N --> O["Merge Approval"]
    end
    
    subgraph "Review Process"
        P["Code Review"] --> Q["Documentation Review"]
        Q --> R["Test Coverage Review"]
        R --> S["Architecture Review"]
    end
    
    E --> F
    J --> K
    K --> P
    O --> T["Merge to Main/Develop"]
```

**Complete Contribution Workflow**

The contribution process ensures code quality through automated checks, peer review, and gatekeeper validation before merging to protected branches.

Sources: [.github/workflows/merge-gatekeeper.yml:1-28](), [features/tools.feature:1-12](), [.github/styles/Kedro/ignore.txt:1-52]()