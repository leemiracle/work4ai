<!-- source: DeepWiki mcp.deepwiki.com · repo modin-project/modin · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/img/modin_in_the_cloud_architecture.png](docs/img/modin_in_the_cloud_architecture.png)
- [docs/index.rst](docs/index.rst)
- [modin/__init__.py](modin/__init__.py)
- [modin/__main__.py](modin/__main__.py)
- [modin/_version.py](modin/_version.py)
- [versioneer.py](versioneer.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to Modin, a distributed DataFrame library designed as a drop-in replacement for pandas. It covers Modin's architecture, core components, and execution model. For installation instructions and configuration details, see [Installation and Setup](#1.2). For detailed architecture documentation, see [Architecture Overview](#1.1).

Modin enables users to scale pandas workflows by simply changing their import statement from `import pandas as pd` to `import modin.pandas as pd`. The library transparently distributes data and computation across available CPU cores or cluster resources while maintaining pandas API compatibility.

**Sources:** [README.md:21-28](), [README.md:193-201](), [docs/index.rst:26-46]()

---

## What is Modin

Modin is a distributed DataFrame library that provides a pandas-compatible API while leveraging parallel and distributed computing engines. It addresses pandas' single-threaded limitations by:

- Distributing DataFrame operations across multiple CPU cores
- Supporting out-of-core computation for datasets larger than memory
- Enabling cluster deployment for massive datasets
- Maintaining full API compatibility with pandas code

The library achieves speedups of up to 4x on a laptop with 4 cores, with greater improvements on larger machines or clusters. Modin supports datasets from 1MB to 1TB+ without requiring code changes.

**Key Statistics:**
| Component | Coverage |
|-----------|----------|
| `pd.DataFrame` API | 90.8% |
| `pd.Series` API | 88.05% |
| Supported Engines | Ray, Dask, Unidist/MPI, Python, Native |

**Sources:** [README.md:21-28](), [README.md:203-215](), [README.md:172-184]()

---

## Architecture Layers

Modin implements a modular, layered architecture that separates concerns and enables pluggable components:

```mermaid
graph TB
    subgraph "Layer 1: User Interface"
        USER["User Code"]
        PANDAS_API["modin.pandas module<br/>DataFrame, Series, read_csv, etc."]
    end
    
    subgraph "Layer 2: API Implementation"
        BPD["BasePandasDataset<br/>modin/pandas/base.py"]
        DATAFRAME["DataFrame<br/>modin/pandas/dataframe.py"]
        SERIES["Series<br/>modin/pandas/series.py"]
        IO_API["I/O Functions<br/>modin/pandas/io.py"]
    end
    
    subgraph "Layer 3: Query Compiler"
        QC["BaseQueryCompiler<br/>modin/core/storage_formats/base/query_compiler.py"]
        PQC["PandasQueryCompiler<br/>modin/core/storage_formats/pandas/query_compiler.py"]
    end
    
    subgraph "Layer 4: Distributed Execution"
        PDF["PandasDataframe<br/>modin/core/dataframe/pandas/dataframe/dataframe.py"]
        PM["PandasDataframePartitionManager<br/>modin/core/dataframe/pandas/partitioning/"]
        PARTITION["Partition Objects<br/>Block & Virtual Partitions"]
    end
    
    subgraph "Layer 5: Backend Engines"
        RAY["Ray Engine<br/>modin/core/execution/ray/"]
        DASK["Dask Engine<br/>modin/core/execution/dask/"]
        UNIDIST["Unidist Engine<br/>modin/core/execution/unidist/"]
    end
    
    USER --> PANDAS_API
    PANDAS_API --> DATAFRAME
    PANDAS_API --> SERIES
    PANDAS_API --> IO_API
    
    DATAFRAME --> BPD
    SERIES --> BPD
    
    BPD --> QC
    IO_API --> QC
    
    QC --> PQC
    
    PQC --> PDF
    PDF --> PM
    PM --> PARTITION
    
    PM --> RAY
    PM --> DASK
    PM --> UNIDIST
```

**Sources:** [README.md:237-242](), Diagram 1 from high-level architecture

---

## Core Components

### Entry Point and Configuration

The main entry point is `modin.__init__.py`, which provides the `set_execution()` function for configuring the execution engine and storage format. The `__version__` attribute is managed by versioneer.

```mermaid
graph LR
    USER["User Import<br/>import modin.pandas"]
    INIT["modin/__init__.py<br/>set_execution()"]
    CONFIG["modin/config/<br/>Engine, StorageFormat, Backend"]
    PANDAS_MOD["modin/pandas/__init__.py<br/>DataFrame, Series, read_*"]
    
    USER --> INIT
    INIT --> CONFIG
    USER --> PANDAS_MOD
    CONFIG -.configures.-> PANDAS_MOD
```

**Sources:** [modin/__init__.py:37-66](), [modin/__init__.py:69]()

### Data Abstraction Layer

The `BasePandasDataset` class in `modin/pandas/base.py` provides common functionality for both `DataFrame` and `Series`. It wraps a `QueryCompiler` instance (`_query_compiler` attribute) and delegates operations to it.

| Class | Location | Purpose |
|-------|----------|---------|
| `BasePandasDataset` | modin/pandas/base.py | Common DataFrame/Series logic |
| `DataFrame` | modin/pandas/dataframe.py | DataFrame-specific methods |
| `Series` | modin/pandas/series.py | Series-specific methods |

**Sources:** [modin/__init__.py:1-12]() (license header pattern), Diagram 1 analysis

### Query Compiler Layer

The query compiler abstracts DataFrame operations from their execution. The `BaseQueryCompiler` defines the interface, while `PandasQueryCompiler` implements it for the pandas storage format.

**Key Responsibilities:**
- Translates pandas API calls to partition operations
- Manages operation chaining and optimization
- Maintains metadata (index, columns, dtypes)
- Handles fallback to pandas for unimplemented operations via `_default_to_pandas()`

**Sources:** Diagram 2 from high-level architecture, Diagram 1 analysis

### Execution Layer

The execution layer manages data distribution and parallel computation:

```mermaid
graph TB
    QC["PandasQueryCompiler"]
    PDF["PandasDataframe<br/>_partitions: 2D array<br/>_index_cache: ModinIndex<br/>_columns_cache: ModinIndex<br/>_dtypes: ModinDtypes"]
    PM["PandasDataframePartitionManager<br/>map_partitions()<br/>map_axis_partitions()<br/>broadcast_apply()<br/>groupby_reduce()"]
    
    BLOCK["Block Partitions<br/>Concrete data blocks"]
    VIRTUAL["Virtual Partitions<br/>Column/Row views"]
    
    BACKEND["Backend Implementation<br/>Ray/Dask/Unidist specific"]
    
    QC --> PDF
    PDF --> PM
    PM --> BLOCK
    PM --> VIRTUAL
    PM --> BACKEND
```

The `PandasDataframe` maintains a 2D NumPy array of partition objects. The `PandasDataframePartitionManager` provides methods to apply functions across partitions using various strategies (map, broadcast, reduce).

**Sources:** Diagram 5 from high-level architecture, Diagram 1 analysis

---

## Operation Execution Flow

When a user calls a DataFrame method, the operation flows through multiple layers:

```mermaid
sequenceDiagram
    participant User
    participant DF as "DataFrame"
    participant BPD as "BasePandasDataset"
    participant QC as "PandasQueryCompiler"
    participant PDF as "PandasDataframe"
    participant PM as "PartitionManager"
    participant Engine as "Ray/Dask Backend"
    
    User->>DF: df.sum()
    DF->>BPD: inherited method
    BPD->>QC: _query_compiler.sum()
    
    alt Distributed Implementation
        QC->>PDF: aggregate operation
        PDF->>PM: map_partitions(sum_func)
        PM->>Engine: deploy tasks
        Engine-->>PM: partial results
        PM->>PM: tree_reduce()
        PM-->>QC: result partitions
        QC-->>BPD: new QueryCompiler
        BPD-->>User: new DataFrame
    else Fallback
        QC->>BPD: _default_to_pandas()
        BPD->>BPD: to_pandas(), execute, from_pandas()
        BPD-->>User: result with warning
    end
```

**Key Execution Patterns:**
1. **Map Operations**: Apply function to each partition independently
2. **Axis Operations**: Operations along rows or columns
3. **Broadcast Operations**: Join small data with large data
4. **Tree Reduce**: Hierarchical aggregation for scalability

**Sources:** Diagram 2 from high-level architecture

---

## Backend Engine System

Modin supports multiple execution backends through a pluggable architecture. The active backend is configured via environment variables or the programmatic API.

```mermaid
graph TB
    subgraph "Configuration Sources"
        ENV["Environment Variables<br/>MODIN_ENGINE=ray/dask/unidist<br/>UNIDIST_BACKEND=mpi"]
        API["Programmatic API<br/>modin.config.Engine.put()<br/>set_execution()"]
    end
    
    subgraph "Configuration Management"
        ENGINE_PARAM["Engine Parameter<br/>modin/config/envvars.py"]
        STORAGE_PARAM["StorageFormat Parameter"]
        BACKEND_PARAM["Backend Parameter<br/>Execution namedtuple"]
    end
    
    subgraph "Backend Implementations"
        RAY_IMPL["Ray Implementation<br/>modin/core/execution/ray/"]
        DASK_IMPL["Dask Implementation<br/>modin/core/execution/dask/"]
        UNIDIST_IMPL["Unidist Implementation<br/>modin/core/execution/unidist/"]
        PYTHON_IMPL["Python Implementation<br/>Single-threaded fallback"]
    end
    
    ENV --> ENGINE_PARAM
    API --> ENGINE_PARAM
    
    ENGINE_PARAM --> BACKEND_PARAM
    STORAGE_PARAM --> BACKEND_PARAM
    
    BACKEND_PARAM -.selects.-> RAY_IMPL
    BACKEND_PARAM -.selects.-> DASK_IMPL
    BACKEND_PARAM -.selects.-> UNIDIST_IMPL
    BACKEND_PARAM -.selects.-> PYTHON_IMPL
```

**Supported Engines:**
- **Ray**: Default for most use cases, supports distributed clusters
- **Dask**: Alternative distributed computing framework
- **Unidist**: MPI-based execution for HPC environments
- **Python**: Single-threaded reference implementation
- **Native**: Experimental native engine

Users can switch engines by setting `MODIN_ENGINE` environment variable or calling `modin.config.Engine.put("ray")` before importing `modin.pandas`.

**Sources:** [README.md:129-166](), [modin/__init__.py:37-66](), Diagram 3 from high-level architecture

---

## I/O System Architecture

Modin's I/O system enables parallel reading of files by distributing work across partitions:

```mermaid
graph TB
    READ["read_csv()<br/>read_parquet()<br/>read_sql()<br/>modin/pandas/io.py"]
    
    subgraph "Dispatcher Layer"
        FD["FileDispatcher<br/>Base class"]
        TFD["TextFileDispatcher<br/>CSV, JSON, Excel"]
        CSD["ColumnStoreDispatcher<br/>Parquet, Feather"]
        SQLD["SQLDispatcher<br/>Database queries"]
    end
    
    subgraph "Worker Parsing"
        CSV_P["PandasCSVParser"]
        PARQ_P["PandasParquetParser"]
        SQL_P["PandasSQLParser"]
    end
    
    subgraph "Result Assembly"
        BUILD["build_query_compiler()<br/>Combine partitions<br/>Construct metadata"]
    end
    
    READ --> FD
    FD --> TFD
    FD --> CSD
    FD --> SQLD
    
    TFD --> CSV_P
    CSD --> PARQ_P
    SQLD --> SQL_P
    
    CSV_P --> BUILD
    PARQ_P --> BUILD
    SQL_P --> BUILD
    
    BUILD --> QC["PandasQueryCompiler"]
```

**Partitioning Strategies:**
- **Text files**: Byte-based partitioning with line boundary detection
- **Columnar formats**: Row group-based partitioning
- **SQL databases**: LIMIT/OFFSET query generation

For unsupported parameters, Modin falls back to single-worker pandas execution via `single_worker_read()`.

**Sources:** Diagram 4 from high-level architecture

---

## Basic Usage Pattern

The typical usage pattern requires only changing the import statement:

```python
# Traditional pandas
import pandas as pd
df = pd.read_csv("large_file.csv")
result = df.groupby("column").sum()

# Modin (same code, parallel execution)
import modin.pandas as pd
df = pd.read_csv("large_file.csv")  # Parallel read
result = df.groupby("column").sum()  # Distributed computation
```

The `modin.pandas` module provides the same API surface as pandas, with operations automatically distributed across available cores or cluster resources.

**Configuration Example:**
```python
import modin.config as cfg
cfg.Engine.put("ray")  # Use Ray backend
cfg.NPartitions.put(16)  # Use 16 partitions

import modin.pandas as pd
# Operations now use Ray with 16 partitions
```

**Sources:** [README.md:30-32](), [README.md:147-158](), [docs/index.rst:33-46]()

---

## Version Information

Modin uses versioneer for version management. The version is dynamically computed from Git tags and stored in the `__version__` attribute. The command `python -m modin --versions` displays version information for all components.

**Sources:** [modin/__init__.py:69](), [modin/__main__.py:19-35](), [modin/_version.py:667-716]()

---

## Next Steps

- For detailed architecture documentation, see [Architecture Overview](#1.1)
- For installation instructions, see [Installation and Setup](#1.2)
- For user-facing API documentation, see [User-Facing API](#2)
- For query compiler details, see [Query Compiler Layer](#3)
- For backend configuration, see [Backend System](#5)

---

