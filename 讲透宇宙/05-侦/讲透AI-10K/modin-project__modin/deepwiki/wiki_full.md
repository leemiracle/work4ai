# Page: Overview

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

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [modin/__init__.py](modin/__init__.py)
- [modin/__main__.py](modin/__main__.py)
- [modin/_version.py](modin/_version.py)
- [modin/core/storage_formats/base/query_compiler.py](modin/core/storage_formats/base/query_compiler.py)
- [modin/core/storage_formats/pandas/query_compiler.py](modin/core/storage_formats/pandas/query_compiler.py)
- [modin/pandas/base.py](modin/pandas/base.py)
- [modin/pandas/dataframe.py](modin/pandas/dataframe.py)
- [modin/pandas/groupby.py](modin/pandas/groupby.py)
- [modin/pandas/series.py](modin/pandas/series.py)
- [versioneer.py](versioneer.py)

</details>



## Purpose and Scope

This document describes Modin's high-level architecture, focusing on the layered design that enables distributed pandas execution. It covers the major architectural components, their interactions, and how data flows through the system. For detailed information about specific subsystems, see:
- User-facing API details: [User-Facing API](#2)
- Query compiler internals: [Query Compiler Layer](#3)
- Partition management: [Distributed Execution Layer](#4)
- Backend engine configuration: [Backend System](#5)

---

## Layered Architecture

Modin employs a 7-layer architecture that cleanly separates user-facing pandas API from distributed execution concerns. Each layer has well-defined responsibilities and interfaces.

### Architecture Layers

```mermaid
graph TB
    subgraph Layer1["Layer 1: User Interface"]
        USER["User Code<br/>import modin.pandas as pd"]
        API["modin.pandas API<br/>DataFrame, Series, read_*, etc."]
    end
    
    subgraph Layer2["Layer 2: API Abstraction"]
        BPD["BasePandasDataset<br/>(base.py)"]
        DF["DataFrame<br/>(dataframe.py)"]
        SR["Series<br/>(series.py)"]
        LOC["Indexing<br/>_LocIndexer, _iLocIndexer"]
        IO["I/O Functions<br/>read_csv, read_parquet"]
    end
    
    subgraph Layer3["Layer 3: Query Compiler"]
        BQC["BaseQueryCompiler<br/>(base/query_compiler.py)"]
        PQC["PandasQueryCompiler<br/>(pandas/query_compiler.py)"]
        QCC["QueryCompilerCaster<br/>(query_compiler_caster.py)"]
    end
    
    subgraph Layer4["Layer 4: Distributed Execution"]
        PDF["PandasDataframe<br/>Partition manager"]
        PM["PartitionManager<br/>map, reduce operations"]
        META["ModinIndex, ModinDtypes<br/>Lazy metadata"]
    end
    
    subgraph Layer5["Layer 5: Backend Engines"]
        RAY["Ray"]
        DASK["Dask"]
        UNI["Unidist/MPI"]
        PY["Python"]
    end
    
    USER --> API
    API --> DF
    API --> SR
    DF --> BPD
    SR --> BPD
    BPD --> LOC
    
    DF --> PQC
    SR --> PQC
    BPD --> BQC
    PQC --> BQC
    
    PQC --> PDF
    PDF --> PM
    PDF --> META
    
    PM --> RAY
    PM --> DASK
    PM --> UNI
    PM --> PY
    
    style Layer1 fill:#f9f9f9
    style Layer2 fill:#f0f0f0
    style Layer3 fill:#e8e8e8
    style Layer4 fill:#e0e0e0
    style Layer5 fill:#d8d8d8
```

**Sources:** [Diagram 1 from context](), [modin/pandas/dataframe.py:98-142](), [modin/pandas/base.py:210-243](), [modin/core/storage_formats/pandas/query_compiler.py:278-299]()

### Layer Responsibilities

| Layer | Primary Components | Responsibility |
|-------|-------------------|----------------|
| **Layer 1: User Interface** | User code imports | Entry point for pandas-compatible API |
| **Layer 2: API Abstraction** | `DataFrame`, `Series`, `BasePandasDataset` | Implement pandas API surface, handle user-facing operations |
| **Layer 3: Query Compiler** | `BaseQueryCompiler`, `PandasQueryCompiler` | Translate operations into abstract algebra, manage backend switching |
| **Layer 4: Distributed Execution** | `PandasDataframe`, `PartitionManager` | Manage partitions, coordinate distributed computation |
| **Layer 5: Backend Engines** | Ray, Dask, Unidist, Python | Execute parallel tasks on workers |

**Sources:** [modin/pandas/dataframe.py:1-100](), [modin/pandas/base.py:1-220](), [modin/core/storage_formats/base/query_compiler.py:162-195]()

---

## Core Components

### BasePandasDataset: Common DataFrame/Series Logic

`BasePandasDataset` is the abstract base class that implements functionality shared between `DataFrame` and `Series`. It holds the `_query_compiler` reference and delegates most operations to it.

```mermaid
graph TB
    BPD["BasePandasDataset<br/>(base.py:210)"]
    DF["DataFrame<br/>(dataframe.py:101)"]
    SER["Series<br/>(series.py:87)"]
    QC["_query_compiler<br/>BaseQueryCompiler"]
    
    BPD -->|"inherits"| DF
    BPD -->|"inherits"| SER
    BPD -->|"holds reference"| QC
    
    BPD -->|"implements"| CORE_OPS["Core Operations:<br/>aggregate, apply,<br/>align, fillna,<br/>dropna, etc."]
    BPD -->|"implements"| BIN_OPS["Binary Operations:<br/>_binary_op<br/>add, sub, mul, etc."]
    BPD -->|"implements"| FALLBACK["Fallback:<br/>_default_to_pandas"]
```

Key attributes and methods:
- `_query_compiler`: Reference to the query compiler managing the data
- `_pandas_class`: The pandas class being emulated (`pandas.DataFrame` or `pandas.Series`)
- `_binary_op()`: Handles binary operations between datasets
- `_default_to_pandas()`: Fallback mechanism for unimplemented operations
- `_create_or_update_from_compiler()`: Factory method for creating new instances

**Sources:** [modin/pandas/base.py:210-263](), [modin/pandas/base.py:485-543](), [modin/pandas/base.py:544-627]()

### Query Compiler: Operation Translation Layer

The query compiler layer translates pandas operations into abstract dataframe algebra operations. `BaseQueryCompiler` defines the interface, while `PandasQueryCompiler` provides the concrete implementation for the pandas storage format.

```mermaid
graph LR
    subgraph "Query Compiler Layer"
        BQC["BaseQueryCompiler<br/>(abstract interface)"]
        PQC["PandasQueryCompiler<br/>(concrete implementation)"]
        NQC["NativeQueryCompiler<br/>(small data fallback)"]
        QCC["QueryCompilerCaster<br/>(backend switching mixin)"]
    end
    
    subgraph "Core Responsibilities"
        TRANSLATE["Translate pandas ops<br/>to dataframe algebra"]
        OPTIMIZE["Apply optimizations"]
        DELEGATE["Delegate to<br/>_modin_frame"]
    end
    
    BQC -->|"inherits"| PQC
    BQC -->|"inherits"| NQC
    PQC -->|"mixes in"| QCC
    
    PQC --> TRANSLATE
    PQC --> OPTIMIZE
    PQC --> DELEGATE
    
    PQC -->|"owns"| MF["_modin_frame<br/>PandasDataframe"]
```

Key properties:
- `_modin_frame`: Reference to the `PandasDataframe` that manages partitions
- `storage_format`: Storage format identifier (e.g., "pandas")
- `engine`: Execution engine identifier (e.g., "ray", "dask")
- `index`, `columns`, `dtypes`: Metadata accessors (lazy evaluation)

**Sources:** [modin/core/storage_formats/base/query_compiler.py:162-240](), [modin/core/storage_formats/pandas/query_compiler.py:278-302](), [modin/core/storage_formats/pandas/query_compiler.py:408-410]()

### PandasDataframe: Partition Management

The `PandasDataframe` class (not shown in provided files but referenced throughout) manages the 2D array of partitions and coordinates distributed operations through the partition manager.

**Sources:** [modin/core/storage_formats/pandas/query_compiler.py:294](), [Diagram 5 from context]()

---

## Operation Lifecycle

This diagram shows how a typical operation flows through the architecture layers, from user code to distributed execution and back.

```mermaid
sequenceDiagram
    participant U as User Code
    participant DF as DataFrame
    participant BPD as BasePandasDataset
    participant PQC as PandasQueryCompiler
    participant PDF as PandasDataframe
    participant PM as PartitionManager
    participant BE as Backend Engine
    
    U->>DF: df.sum()
    DF->>BPD: (inherits method)
    BPD->>PQC: _query_compiler.sum()
    
    alt Operation Implemented
        PQC->>PDF: aggregate operation
        PDF->>PM: map_partitions(sum_func)
        PM->>BE: distribute tasks
        BE-->>PM: partial results
        PM->>PM: tree_reduce combine
        PM-->>PDF: result partitions
        PDF-->>PQC: new PandasDataframe
        PQC-->>BPD: new QueryCompiler
        BPD-->>DF: new DataFrame
        DF-->>U: result
    else Operation Not Implemented
        PQC->>BPD: raise NotImplementedError
        BPD->>BPD: _default_to_pandas()
        BPD->>BPD: convert to pandas
        BPD->>BPD: pandas_df.sum()
        BPD->>BPD: convert back to Modin
        BPD-->>DF: new DataFrame
        DF-->>U: result (with warning)
    end
```

### Operation Flow Details

1. **User API Layer**: User calls a method like `df.sum()` on a Modin DataFrame
2. **API Abstraction**: The `DataFrame` class inherits the method from `BasePandasDataset`
3. **Query Compiler Translation**: `BasePandasDataset` delegates to `_query_compiler.sum()`
4. **Algebra Generation**: `PandasQueryCompiler` translates to dataframe algebra operations
5. **Partition Operations**: `PandasDataframe` applies operations to the partition array
6. **Task Distribution**: `PartitionManager` distributes tasks to backend engine workers
7. **Result Assembly**: Results flow back up through the layers, creating new instances at each level

**Sources:** [Diagram 2 from context](), [modin/pandas/base.py:717-768](), [modin/pandas/dataframe.py:423-482]()

---

## Key Design Patterns

### Delegation Pattern

Modin uses a consistent delegation pattern where each layer delegates to the layer below:

```
User Code → DataFrame/Series → BasePandasDataset → QueryCompiler → PandasDataframe → PartitionManager → Backend
```

Each class holds a reference to the next layer:
- `DataFrame`/`Series` hold `_query_compiler` ([modin/pandas/dataframe.py:154](), [modin/pandas/series.py:182]())
- `PandasQueryCompiler` holds `_modin_frame` ([modin/core/storage_formats/pandas/query_compiler.py:294]())
- Operations return new instances rather than modifying in place (immutability)

**Sources:** [modin/pandas/base.py:222](), [modin/pandas/dataframe.py:154](), [modin/core/storage_formats/pandas/query_compiler.py:297-299]()

### Default-to-Pandas Fallback

When an operation is not yet implemented in Modin's distributed layer, the system falls back to pandas:

```mermaid
graph TD
    START["Operation Called"]
    CHECK{"Is operation<br/>implemented?"}
    MODIN["Execute in Modin<br/>(distributed)"]
    FALLBACK["_default_to_pandas()"]
    CONVERT_TO["Convert to pandas<br/>_to_pandas()"]
    EXEC["Execute with pandas"]
    CONVERT_BACK["Convert back to Modin<br/>from_pandas()"]
    WARN["Emit warning"]
    RESULT["Return result"]
    
    START --> CHECK
    CHECK -->|Yes| MODIN
    CHECK -->|No| FALLBACK
    FALLBACK --> CONVERT_TO
    CONVERT_TO --> EXEC
    EXEC --> CONVERT_BACK
    CONVERT_BACK --> WARN
    MODIN --> RESULT
    WARN --> RESULT
```

The `_default_to_pandas()` method is defined in `BasePandasDataset` and handles:
1. Converting Modin objects to pandas using `_to_pandas()`
2. Executing the pandas operation
3. Converting the result back to Modin using `from_pandas()`
4. Emitting a warning to inform users

**Sources:** [modin/pandas/base.py:544-627](), [modin/core/storage_formats/base/query_compiler.py:290-321]()

### Lazy Metadata Evaluation

Modin delays metadata computation (index, columns, dtypes) until actually needed. This is managed through:
- `ModinIndex`: Lazy index computation
- `ModinDtypes`: Lazy dtype computation  
- `DtypesDescriptor`: Tracks which dtypes are known vs. need computation

This avoids unnecessary synchronization and data materialization.

**Sources:** [Diagram 5 from context](), [modin/core/storage_formats/pandas/query_compiler.py:304-367]()

---

## Backend Engine Integration

The architecture supports multiple execution engines through a pluggable backend system. The query compiler layer is engine-agnostic; engine-specific code lives in the partition manager layer.

### Backend Selection

Engine selection is controlled through configuration:

```mermaid
graph TB
    CONFIG["modin.config.Engine"]
    BACKEND["modin.config.Backend"]
    EXEC["Execution namedtuple<br/>(engine, storage_format)"]
    
    subgraph "Available Engines"
        RAY["Ray Engine"]
        DASK["Dask Engine"]
        UNI["Unidist/MPI Engine"]
        PY["Python Engine"]
    end
    
    CONFIG --> EXEC
    EXEC --> BACKEND
    BACKEND --> RAY
    BACKEND --> DASK
    BACKEND --> UNI
    BACKEND --> PY
    
    ENV["Environment Variable<br/>MODIN_ENGINE"]
    API["Programmatic API<br/>modin.config.Engine.put()"]
    
    ENV --> CONFIG
    API --> CONFIG
```

Users can set the engine via:
- Environment variable: `MODIN_ENGINE=ray`
- Programmatic API: `modin.config.Engine.put("ray")`
- Function: `modin.set_execution(engine="ray")`

**Sources:** [modin/__init__.py:37-66](), [Diagram 3 from context](), [README.md:132-160]()

### Engine-Specific Partition Managers

Each backend engine has its own partition manager implementation that knows how to:
- Create partitions on remote workers
- Apply functions to partitions
- Move data between partitions
- Collect results back to the driver

The `PartitionManager` base class defines the interface for operations like:
- `map_partitions()`: Apply function to each partition
- `map_axis_partitions()`: Axis-wise operations
- `broadcast_apply()`: Broadcast one partition to others
- `groupby_reduce()`: MapReduce-style operations
- `concat()`: Combine partitions

**Sources:** [Diagram 5 from context]()

---

## Summary

Modin's architecture achieves its goal of being a drop-in pandas replacement through:

1. **Clean Layer Separation**: User API → Query Compiler → Distributed Execution → Backend
2. **Abstraction**: Query compiler provides backend-agnostic operation interface
3. **Delegation**: Each layer delegates to the next, maintaining clear responsibilities
4. **Fallback**: Unimplemented operations default to pandas transparently
5. **Lazy Evaluation**: Metadata is computed only when needed
6. **Pluggable Backends**: Engine selection happens at configuration time

This design allows users to import `modin.pandas` instead of `pandas` and get distributed execution with minimal code changes, while developers can incrementally implement operations at the distributed layer.

**Sources:** [modin/pandas/dataframe.py:98-142](), [modin/pandas/base.py:210-243](), [modin/core/storage_formats/pandas/query_compiler.py:278-302](), [modin/core/storage_formats/base/query_compiler.py:162-240]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/requirements-doc.txt](docs/requirements-doc.txt)
- [environment-dev.yml](environment-dev.yml)
- [modin/__init__.py](modin/__init__.py)
- [modin/__main__.py](modin/__main__.py)
- [modin/_version.py](modin/_version.py)
- [modin/pandas/__init__.py](modin/pandas/__init__.py)
- [modin/pandas/series_utils.py](modin/pandas/series_utils.py)
- [modin/tests/pandas/test_api.py](modin/tests/pandas/test_api.py)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements/env_unidist_linux.yml](requirements/env_unidist_linux.yml)
- [requirements/env_unidist_win.yml](requirements/env_unidist_win.yml)
- [requirements/requirements-no-engine.yml](requirements/requirements-no-engine.yml)
- [setup.py](setup.py)
- [versioneer.py](versioneer.py)

</details>



This page provides a comprehensive guide on how to install Modin, a drop-in replacement for pandas that accelerates DataFrame operations by distributing computation. It covers installation methods, engine selection, and basic setup to get you started with Modin.

## Overview

Modin enables you to speed up your pandas workflows by changing just one line of code - the import statement. It leverages parallel computation engines like Ray, Dask, or Unidist to distribute operations across cores or nodes.

```mermaid
flowchart TD
    subgraph "Installation Methods"
        PIP["pip install"]
        CONDA["conda install"]
    end
    
    subgraph "Engine Options"
        RAY["Ray Engine"]
        DASK["Dask Engine"]
        UNIDIST["Unidist Engine"]
        PYTHON["Python Engine (single-node)"]
    end
    
    subgraph "Usage"
        IMPORT["import modin.pandas as pd"]
        DATAFRAME["pd.DataFrame operations"]
    end
    
    PIP --> |"modin[ray]"| RAY
    PIP --> |"modin[dask]"| DASK
    PIP --> |"modin[mpi]"| UNIDIST
    PIP --> |"modin[all]"| ALL["All Engines"]
    
    CONDA --> |"modin-ray"| RAY
    CONDA --> |"modin-dask"| DASK
    CONDA --> |"modin-mpi"| UNIDIST
    CONDA --> |"modin-all"| ALL
    
    RAY --> IMPORT
    DASK --> IMPORT
    UNIDIST --> IMPORT
    PYTHON --> IMPORT
    
    IMPORT --> DATAFRAME
```

Sources: [README.md:55-78](), [setup.py:8-18]()

## Installation Methods

### Using pip

Modin can be installed with pip on Linux, Windows, and macOS with various engine options:

```bash
# Recommended: Install Modin with all engines
pip install "modin[all]"

# Install Modin with specific engines
pip install "modin[ray]"     # Install with Ray engine
pip install "modin[dask]"    # Install with Dask engine  
pip install "modin[mpi]"     # Install with MPI through unidist
```

Note: Since Modin 0.30.0, a reduced set of Ray dependencies is used. If you need the dashboard and cluster launcher, install `ray[default]` separately after installing Modin.

Sources: [README.md:55-80](), [setup.py:54-69]()

### Using conda

You can install Modin from conda-forge:

```bash
# Install Modin with all engines
conda install -c conda-forge modin-all

# Install Modin with specific engines
conda install -c conda-forge modin-ray   # Install with Ray engine
conda install -c conda-forge modin-dask  # Install with Dask engine
conda install -c conda-forge modin-mpi   # Install with MPI through unidist
```

To speed up conda installation, we recommend using the libmamba solver:

```bash
# Install libmamba solver in the base environment
conda install -n base conda-libmamba-solver

# Use it during Modin installation
conda install -c conda-forge modin-ray --solver=libmamba
```

Sources: [README.md:85-127]()

## Engine Selection

### Engine Selection Architecture

```mermaid
flowchart TD
    subgraph "Configuration Methods"
        ENV["Environment Variables"]
        CONFIG["modin.config API"]
    end
    
    subgraph "Engine Selection Process"
        SELECT["Engine Selection"]
        INIT["Engine Initialization"]
    end
    
    subgraph "Engine Implementation"
        RAYENG["Ray Engine\n(modin.core.execution.ray)"]
        DASKENG["Dask Engine\n(modin.core.execution.dask)"]
        UNIDISTENG["Unidist Engine\n(modin.core.execution.unidist)"]
    end
    
    ENV -->|"MODIN_ENGINE=ray"| SELECT
    ENV -->|"MODIN_ENGINE=dask"| SELECT
    ENV -->|"MODIN_ENGINE=unidist\nUNIDIST_BACKEND=mpi"| SELECT
    
    CONFIG -->|"Engine.put('ray')"| SELECT
    CONFIG -->|"Engine.put('dask')"| SELECT
    CONFIG -->|"Engine.put('unidist')"| SELECT
    
    SELECT --> INIT
    INIT -->|"initialize_ray()"| RAYENG
    INIT -->|"initialize_dask()"| DASKENG
    INIT -->|"initialize_unidist()"| UNIDISTENG
```

Sources: [modin/pandas/__init__.py:105-135](), [modin/__init__.py:37-66]()

### Using Environment Variables

After installation, you can select which engine Modin should use via environment variables:

```bash
# Use Ray as the execution engine
export MODIN_ENGINE=ray

# Use Dask as the execution engine 
export MODIN_ENGINE=dask

# Use Unidist as the execution engine
export MODIN_ENGINE=unidist
export UNIDIST_BACKEND=mpi  # Currently only MPI is supported with Unidist
```

These settings can be applied before running your Python script.

Sources: [README.md:129-145](), [modin/pandas/__init__.py:105-135]()

### Using Python API

You can also set the engine programmatically within your Python code:

```python
# Import the configuration module
import modin.config as modin_cfg

# Set Ray as the engine
modin_cfg.Engine.put("ray")

# Or set Dask as the engine
modin_cfg.Engine.put("dask")

# Or set Unidist (with MPI backend)
modin_cfg.Engine.put("unidist")
import unidist.config as unidist_cfg
unidist_cfg.Backend.put("mpi")

# Then import modin.pandas
import modin.pandas as pd
```

**Important**: You should set the engine before importing `modin.pandas` and should not change it after performing any operations with Modin.

Sources: [README.md:147-160](), [modin/__init__.py:37-66]()

## Using Modin

After installation, using Modin is as simple as replacing your pandas import statement:

```python
# Instead of:
# import pandas as pd

# Use:
import modin.pandas as pd

# Then use pandas as usual
df = pd.read_csv("your_dataset.csv")
```

Modin transparently distributes the computation across multiple cores or nodes depending on the selected engine, without requiring any changes to your pandas code.

### Modin Engine Initialization Process

```mermaid
sequenceDiagram
    participant User as User Code
    participant Import as Import Statement
    participant Init as _initialize_engine()
    participant Ray as Ray Engine
    participant Dask as Dask Engine
    participant Unidist as Unidist Engine
    
    User->>Import: import modin.pandas as pd
    Import->>Init: Check which engine to use
    
    alt MODIN_ENGINE=ray
        Init->>Ray: initialize_ray()
        Ray-->>Init: Ray initialized
    else MODIN_ENGINE=dask
        Init->>Dask: initialize_dask()
        Dask-->>Init: Dask initialized
    else MODIN_ENGINE=unidist
        Init->>Unidist: initialize_unidist()
        Unidist-->>Init: Unidist initialized
    end
    
    Init-->>Import: Engine initialized
    Import-->>User: Import complete, ready to use
```

Sources: [modin/pandas/__init__.py:105-135]()

## Version Compatibility

Modin maintains compatibility with specific pandas versions. The current version supports pandas 2.2.x:

```python
# From modin/pandas/__init__.py
__pandas_version__ = "2.2"
```

If your installed pandas version doesn't match the supported version, you'll see a warning:

```
UserWarning: The pandas version installed (X.Y.Z) does not match the supported pandas version in Modin (2.2.X). This may cause undesired side effects!
```

Sources: [modin/pandas/__init__.py:19-28](), [setup.py:54-56]()

## Dependencies

Modin requires several dependencies, including:

| Dependency | Version | Purpose |
|------------|---------|---------|
| pandas | >=2.2,<2.3 | Base DataFrame functionality |
| numpy | >=1.22.4 | Numerical computations |
| fsspec | >=2022.11.0 | Filesystem interface |
| packaging | >=21.0 | Version handling |
| psutil | >=5.8.0 | System utilization information |

Engine-specific dependencies:

| Engine | Dependencies |
|--------|--------------|
| Ray | ray>=2.1.0,!=2.5.0, pyarrow>=10.0.1 |
| Dask | dask>=2.22.0, distributed>=2.22.0 |
| Unidist (MPI) | unidist[mpi]>=0.2.1 |

Sources: [setup.py:8-18](), [setup.py:54-69](), [environment-dev.yml:7-13](), [requirements-dev.txt:1-6]()

## Troubleshooting

### MPI Installation

To use the MPI engine through unidist, you need to have a working MPI implementation installed beforehand:

```bash
# On Ubuntu/Debian
sudo apt-get install mpich

# On CentOS/RHEL
sudo yum install mpich-devel

# On macOS with Homebrew
brew install mpich
```

Without this, installation of `modin[mpi]` may fail. For more details, refer to the unidist documentation.

Sources: [README.md:73-78]()

### Engine Auto-Detection

Modin automatically detects which engine(s) you have installed and uses that for scheduling computation. If multiple engines are installed, you should explicitly set which one to use via environment variables or the configuration API.

Sources: [README.md:83-84]()

### Ray Dashboard Access

Since Modin 0.30.0, a reduced set of Ray dependencies is used by default. If you need the Ray dashboard and cluster launcher:

```bash
# For pip users
pip install "ray[default]"

# For conda users
conda install -c conda-forge ray-default
```

Sources: [README.md:79-81](), [README.md:103-106]()

## Running on a Cluster

For information about running Modin on a cluster, please refer to the Using Modin on a Cluster guide in the documentation.

Modin can run on Ray or Dask clusters with minimal configuration changes, making it possible to scale from a laptop to a cluster with the same code.

---

# Page: User-Facing API

# User-Facing API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modin/core/storage_formats/base/query_compiler.py](modin/core/storage_formats/base/query_compiler.py)
- [modin/core/storage_formats/pandas/query_compiler.py](modin/core/storage_formats/pandas/query_compiler.py)
- [modin/pandas/base.py](modin/pandas/base.py)
- [modin/pandas/dataframe.py](modin/pandas/dataframe.py)
- [modin/pandas/groupby.py](modin/pandas/groupby.py)
- [modin/pandas/series.py](modin/pandas/series.py)

</details>



The user-facing API is Modin's pandas-compatible interface that users interact with when working with distributed dataframes. This API is designed to be a drop-in replacement for pandas, allowing users to import `modin.pandas` instead of `pandas` and get distributed computation with minimal code changes.

## API Structure Overview

The user-facing API consists primarily of the `DataFrame` and `Series` classes, which inherit common functionality from `BasePandasDataset`. These classes mirror the pandas API while delegating actual computation to the query compiler layer.

**Class Hierarchy**

```mermaid
classDiagram
    class BasePandasDataset {
        +_query_compiler: BaseQueryCompiler
        +_siblings: list
        +index: pandas.Index
        +_create_or_update_from_compiler()
        +_binary_op()
        +_default_to_pandas()
        +_reduce_dimension()
        +_validate_other()
        +aggregate()
        +apply()
    }
    
    class DataFrame {
        +columns: pandas.Index
        +ndim: int
        +dtypes: pandas.Series
        +empty: bool
        +shape: tuple
        +T: DataFrame
        +groupby()
        +merge()
        +join()
        +pivot_table()
        +transpose()
    }
    
    class Series {
        +name: Hashable
        +dtype
        +_parent: DataFrame
        +_parent_axis: int
        +to_frame()
        +to_list()
        +value_counts()
    }
    
    BasePandasDataset <|-- DataFrame
    BasePandasDataset <|-- Series
    BasePandasDataset o-- BaseQueryCompiler
```

Sources:
- [modin/pandas/base.py:209-243](modin/pandas/base.py)
- [modin/pandas/dataframe.py:98-142](modin/pandas/dataframe.py)
- [modin/pandas/series.py:84-115](modin/pandas/series.py)

## DataFrame Class

The `DataFrame` class is Modin's distributed representation of `pandas.DataFrame`. It provides the same API as pandas while internally dividing data into partitions for parallel computation.

**Key Components**

| Component | Type | Description |
|-----------|------|-------------|
| `_query_compiler` | `BaseQueryCompiler` | Handles the actual data operations and partitioning |
| `_siblings` | `list` | Other dataframes sharing the same query compiler (for shallow copies) |
| `columns` | `pandas.Index` | Column labels, accessed via `_get_columns()` and `_set_columns()` |
| `index` | `pandas.Index` | Row labels, inherited from `BasePandasDataset` |
| `dtypes` | `pandas.Series` | Data types of each column |

**Constructor Parameters**

The `DataFrame.__init__` method accepts:
- `data`: DataFrame, Series, pandas.DataFrame, ndarray, Iterable, or dict
- `index`: Index or array-like (optional)
- `columns`: Index or array-like (optional)
- `dtype`: str, np.dtype, or pandas.ExtensionDtype (optional)
- `copy`: bool (optional)
- `query_compiler`: BaseQueryCompiler (optional, internal use)

**Prioritization Logic**: When both `data` and `query_compiler` are provided, the constructor prioritizes:
1. Modin DataFrame or Series passed as `data`
2. Query compiler from the `query_compiler` parameter
3. Various pandas/NumPy/Python data structures passed as `data`

Sources:
- [modin/pandas/dataframe.py:98-269](modin/pandas/dataframe.py)
- [modin/pandas/dataframe.py:313-343](modin/pandas/dataframe.py)

## Series Class

The `Series` class is Modin's distributed representation of `pandas.Series`. Like DataFrame, it provides pandas-compatible API while utilizing distributed computation.

**Key Components**

| Component | Type | Description |
|-----------|------|-------------|
| `_query_compiler` | `BaseQueryCompiler` | Columnarized query compiler (single column) |
| `name` | `Hashable` | Series name, accessed via `_get_name()` and `_set_name()` |
| `_parent` | `DataFrame` | Parent dataframe if Series was derived from one |
| `_parent_axis` | `int` | Axis used to select this series (0 for row, 1 for column) |
| `dtype` | Data type of the series |

**Special Behavior**

The Series class has special handling for:
- **Name property**: Returns `None` if the internal name is `MODIN_UNNAMED_SERIES_LABEL` [modin/pandas/series.py:186-197]()
- **Attribute access**: Attempts to access index labels as attributes via `__getattr__` [modin/pandas/series.py:380-402]()
- **Array protocol**: Implements `__array__()` to return flattened numpy array [modin/pandas/series.py:249-252]()
- **Parent tracking**: Maintains reference to parent DataFrame for propagating updates

Sources:
- [modin/pandas/series.py:84-184](modin/pandas/series.py)
- [modin/pandas/series.py:186-223](modin/pandas/series.py)

## BasePandasDataset: Common Functionality

`BasePandasDataset` is the abstract base class that provides common functionality for both DataFrame and Series. It implements operations that work identically for both types, delegating to the query compiler for distributed execution.

**Core Responsibilities**

| Method | Purpose |
|--------|---------|
| `_create_or_update_from_compiler()` | Abstract method for creating/updating from a query compiler |
| `_binary_op(op, other, **kwargs)` | Handles binary operations like add, sub, mul, etc. |
| `_default_to_pandas(op, *args, **kwargs)` | Falls back to pandas for unimplemented operations |
| `_validate_other(other, axis, ...)` | Validates operands in inter-dataframe operations |
| `_reduce_dimension(query_compiler)` | Reduces DataFrame to Series or Series to scalar |
| `_build_repr_df(num_rows, num_cols)` | Builds pandas DataFrame for string representation |

**Key Properties and Attributes**

- `_query_compiler`: The query compiler instance that manages distributed operations
- `_siblings`: List of other DataFrame/Series objects sharing the same query compiler
- `index`: Row labels (property with getter/setter)
- `_is_dataframe`: Cached property indicating if this is a DataFrame
- `__constructor__`: Cached property returning the class constructor

Sources:
- [modin/pandas/base.py:209-263](modin/pandas/base.py)
- [modin/pandas/base.py:265-334](modin/pandas/base.py)
- [modin/pandas/base.py:485-542](modin/pandas/base.py)

## Operation Delegation Pattern

User-facing API methods delegate to the query compiler through a consistent pattern. Understanding this pattern is key to understanding how Modin operations work.

**Method Delegation Flow**

```mermaid
sequenceDiagram
    participant User
    participant DF as "DataFrame/Series"
    participant BPD as "BasePandasDataset"
    participant QC as "Query Compiler"
    participant Result as "New DataFrame/Series"
    
    User->>DF: "df.sum()"
    DF->>BPD: "sum() inherited method"
    BPD->>QC: "_query_compiler.sum()"
    
    alt "Operation Implemented"
        QC->>QC: "Execute distributed operation"
        QC-->>BPD: "new_query_compiler"
        BPD->>Result: "_create_or_update_from_compiler(new_qc)"
        Result-->>User: "result"
    else "Operation Not Implemented"
        QC->>BPD: "_default_to_pandas()"
        BPD->>BPD: "Convert to pandas"
        BPD->>BPD: "Execute on pandas"
        BPD->>BPD: "Convert back to Modin"
        BPD-->>User: "result (with warning)"
    end
```

**Common Operation Patterns**

| Operation Type | Implementation Location | Example Methods |
|----------------|------------------------|-----------------|
| Binary operations | `BasePandasDataset._binary_op()` | `add`, `sub`, `mul`, `div` |
| Aggregations | Query compiler, wrapped by BasePandasDataset | `sum`, `mean`, `std`, `count` |
| Indexing | `_LocIndexer`, `_iLocIndexer` classes | `loc`, `iloc` |
| GroupBy | `DataFrameGroupBy` class | `groupby().agg()` |
| String operations | Query compiler via `str` accessor | `str.upper()`, `str.contains()` |
| DateTime operations | Query compiler via `dt` accessor | `dt.year`, `dt.floor()` |

Sources:
- [modin/pandas/base.py:485-542](modin/pandas/base.py)
- [modin/pandas/base.py:544-626](modin/pandas/base.py)
- [modin/pandas/base.py:707-733](modin/pandas/base.py)

## Binary Operations Implementation

Binary operations (like `add`, `sub`, `mul`) follow a standardized pattern implemented in `BasePandasDataset._binary_op()`.

**Binary Operation Flow**

```mermaid
graph TB
    UserCall["User: df.add(other)"]
    ValidateOther["_validate_other(other, axis)"]
    BinaryOp["_binary_op('add', other, **kwargs)"]
    QCOp["query_compiler.add(other_qc, **kwargs)"]
    CreateResult["_create_or_update_from_compiler(new_qc)"]
    
    UserCall --> BinaryOp
    BinaryOp --> ValidateOther
    ValidateOther --> QCOp
    QCOp --> CreateResult
    CreateResult --> Return["Return DataFrame/Series"]
    
    ValidateOther -.Check dtype compatibility.-> ValidateOther
    ValidateOther -.Check axis alignment.-> ValidateOther
```

**Key Steps**:
1. **Validation**: `_validate_other()` ensures operands are compatible in terms of shape and dtypes
2. **Axis handling**: Determines which axis to operate along
3. **Query compiler call**: Delegates to the query compiler's binary operation method
4. **Result creation**: Wraps the resulting query compiler in a new DataFrame/Series

Sources:
- [modin/pandas/base.py:485-542](modin/pandas/base.py)
- [modin/pandas/base.py:336-439](modin/pandas/base.py)
- [modin/pandas/dataframe.py:642-655](modin/pandas/dataframe.py)

## Default-to-Pandas Mechanism

When an operation is not yet implemented in Modin's distributed execution layer, the system falls back to pandas through the `_default_to_pandas()` method.

**Default-to-Pandas Process**

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant MAPI as "Modin Pandas API"
    participant DF as "DataFrame"
    participant QC as "Query Compiler"
    participant MF as "PandasDataframe"
    participant PM as "Partition Manager"
    participant Parts as "Partitions"
    participant Engine as "Execution Engine"
    
    User->>MAPI: df.operation(args)
    MAPI->>DF: operation(args)
    DF->>QC: operation(args)
    
    alt New operation
        QC->>MF: Execute distributed operation
        MF->>PM: Apply to partitions
        PM->>Parts: Execute on each partition
        Parts->>Engine: Submit tasks
        Engine-->>Parts: Return results
        Parts-->>PM: Collect results
        PM-->>MF: Combine results
        MF-->>QC: Create new Query Compiler
        QC-->>DF: Return result
        DF-->>MAPI: Return DataFrame/Series
        MAPI-->>User: Return result
    else Default to pandas
        QC->>QC: default_to_pandas
        QC->>QC: Convert to pandas & execute
        QC-->>DF: Return result
        DF-->>MAPI: Return DataFrame/Series
        MAPI-->>User: Return result
    end
```

Sources:
- [modin/pandas/base.py:491-633](modin/pandas/base.py)
- [modin/core/storage_formats/pandas/query_compiler.py:400-550](modin/core/storage_formats/pandas/query_compiler.py)

## Execution Engines

Modin supports multiple execution engines that determine how partitioned tasks are executed:

- **Ray**: Distributed Python framework with task-based parallel execution
- **Dask**: Parallel computing library with task scheduling
- **Unidist**: Unified distributed computing interface supporting both Ray and Dask
- **Python**: Single-machine reference implementation

Each engine has its own partition implementation but shares the same high-level API and query compilation process.

## Summary

Modin's architecture is designed for modularity and flexibility, with clear separation between:

1. **User API Layer**: DataFrame and Series classes providing pandas-compatible interface
2. **Query Compilation Layer**: Translates pandas operations to distributed execution
3. **Data Management Layer**: Handles data storage and partitioning
4. **Execution Layer**: Runs operations across multiple partitions using various execution engines
5. **Metadata Management**: Efficiently handles index and dtype information

This layered architecture enables Modin to achieve distributed performance while maintaining pandas API compatibility, with different execution engines plugged in as needed for various deployment scenarios.

---

# Page: DataFrame and Series

# DataFrame and Series

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/requirements-doc.txt](docs/requirements-doc.txt)
- [environment-dev.yml](environment-dev.yml)
- [modin/core/storage_formats/base/query_compiler.py](modin/core/storage_formats/base/query_compiler.py)
- [modin/core/storage_formats/pandas/query_compiler.py](modin/core/storage_formats/pandas/query_compiler.py)
- [modin/pandas/__init__.py](modin/pandas/__init__.py)
- [modin/pandas/base.py](modin/pandas/base.py)
- [modin/pandas/dataframe.py](modin/pandas/dataframe.py)
- [modin/pandas/groupby.py](modin/pandas/groupby.py)
- [modin/pandas/series.py](modin/pandas/series.py)
- [modin/pandas/series_utils.py](modin/pandas/series_utils.py)
- [modin/tests/pandas/test_api.py](modin/tests/pandas/test_api.py)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements/env_unidist_linux.yml](requirements/env_unidist_linux.yml)
- [requirements/env_unidist_win.yml](requirements/env_unidist_win.yml)
- [requirements/requirements-no-engine.yml](requirements/requirements-no-engine.yml)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This page documents Modin's `DataFrame` and `Series` classes, which provide the primary user-facing API for distributed pandas operations. These classes closely mirror the pandas API while internally delegating operations to the query compiler layer for distributed execution.

For information about indexing operations (`loc`, `iloc`, `at`, `iat`), see [Indexing System](#2.2). For general operations like `merge`, `concat`, and I/O functions, see [General Operations and I/O API](#2.3).

---

## Class Hierarchy and Inheritance

The `DataFrame` and `Series` classes share substantial common functionality through inheritance from `BasePandasDataset`, which implements operations that work identically for both data structures.

**Class Hierarchy Diagram**

```mermaid
graph TB
    QCC["QueryCompilerCaster<br/>(Backend switching mixin)"]
    CL["ClassLogger<br/>(Logging support)"]
    BPD["BasePandasDataset<br/>modin/pandas/base.py<br/>Common DataFrame/Series logic"]
    DF["DataFrame<br/>modin/pandas/dataframe.py<br/>2D tabular data"]
    SER["Series<br/>modin/pandas/series.py<br/>1D labeled array"]
    
    QCC --> BPD
    CL --> BPD
    BPD --> DF
    BPD --> SER
    
    BPD -.has-a.-> QC["_query_compiler<br/>BaseQueryCompiler"]
    BPD -.has-a.-> SIBS["_siblings<br/>list[BasePandasDataset]"]
```

**Sources:** [modin/pandas/base.py:209-217](), [modin/pandas/dataframe.py:98-101](), [modin/pandas/series.py:84-87]()

---

## BasePandasDataset: Common Functionality

`BasePandasDataset` is an abstract base class that implements the majority of operations shared between `DataFrame` and `Series`. It serves as the central abstraction for user-facing operations.

### Core Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `_query_compiler` | `BaseQueryCompiler` | Handles all distributed operations |
| `_siblings` | `list[BasePandasDataset]` | Other objects sharing the same query compiler (for shallow copies) |
| `_pandas_class` | `type` | Reference to corresponding pandas class |
| `_is_dataframe` | `bool` | Cached property indicating if this is a DataFrame |
| `_extensions` | `EXTENSION_DICT_TYPE` | Backend-specific extensions |
| `_pinned` | `bool` | Whether backend switching is disabled |

**Sources:** [modin/pandas/base.py:210-227]()

### Key Properties

**Index and Columns Access**

```mermaid
graph LR
    USER["User Code"]
    BPD["BasePandasDataset"]
    QC["QueryCompiler"]
    
    USER -->|"df.index"| BPD
    USER -->|"df.columns"| BPD
    BPD -->|"_get_index()"| QC
    BPD -->|"_get_columns()"| QC
    QC -->|"Returns"| IDX["pandas.Index"]
```

The `index` property is defined in `BasePandasDataset` using `_get_index()` and `_set_index()` methods, which directly access the query compiler's index metadata. For `DataFrame`, the `columns` property is similarly defined.

**Sources:** [modin/pandas/base.py:667-689](), [modin/pandas/dataframe.py:313-335]()

### Common Operations

`BasePandasDataset` implements numerous operations that work identically for both `DataFrame` and `Series`:

**Binary Operations**

The `_binary_op()` method handles element-wise binary operations between datasets. It validates the operands, determines the axis, and delegates to the query compiler.

```mermaid
graph TD
    ADD["df.add(other)"]
    BINOP["_binary_op('add', other, ...)"]
    VALIDATE["_validate_other(other, axis)"]
    QC_OP["query_compiler.add(other, ...)"]
    RESULT["New DataFrame/Series"]
    
    ADD --> BINOP
    BINOP --> VALIDATE
    VALIDATE --> QC_OP
    QC_OP --> RESULT
```

**Sources:** [modin/pandas/base.py:485-542]()

**Aggregation Operations**

Methods like `sum()`, `mean()`, `min()`, `max()` are implemented in `BasePandasDataset` and delegate to the query compiler. The `aggregate()` method provides a unified interface for applying one or more aggregation functions.

**Sources:** [modin/pandas/base.py:717-801]()

**Default to Pandas Fallback**

When an operation is not implemented in the distributed layer, `_default_to_pandas()` converts the dataset to pandas, performs the operation, and converts back to Modin. This ensures API completeness while allowing incremental implementation.

```mermaid
graph TD
    OP["Unimplemented Operation"]
    DEF["_default_to_pandas(op, ...)"]
    CONV1["_to_pandas()"]
    PANDAS_OP["op(pandas_obj, ...)"]
    CONV2["from_pandas(result)"]
    RESULT["Modin DataFrame/Series"]
    
    OP --> DEF
    DEF --> CONV1
    CONV1 --> PANDAS_OP
    PANDAS_OP --> CONV2
    CONV2 --> RESULT
```

**Sources:** [modin/pandas/base.py:544-626]()

### Sibling Tracking

Modin tracks "siblings" - multiple objects that share the same query compiler due to shallow copying. This enables efficient inplace updates across all objects that reference the same data.

**Sources:** [modin/pandas/base.py:265-280](), [modin/pandas/base.py:321-334]()

---

## DataFrame Class

`DataFrame` represents a 2-dimensional labeled data structure, equivalent to `pandas.DataFrame`.

### Constructor

**Constructor Signature Diagram**

```mermaid
graph TB
    INIT["DataFrame.__init__()"]
    
    PARAMS["<b>Parameters:</b><br/>data: DataFrame, Series, dict, array, etc.<br/>index: Index or array-like<br/>columns: Index or array-like<br/>dtype: dtype specifier<br/>copy: bool<br/>query_compiler: BaseQueryCompiler"]
    
    LOGIC["<b>Initialization Logic:</b><br/>1. Handle Modin DataFrame/Series input<br/>2. Use query_compiler if provided<br/>3. Convert pandas/NumPy data<br/>4. Handle dict with Series values"]
    
    RESULT["DataFrame instance<br/>with _query_compiler"]
    
    INIT --> PARAMS
    PARAMS --> LOGIC
    LOGIC --> RESULT
```

The constructor handles multiple input types with the following priority:
1. **Modin objects**: If `data` is a Modin `DataFrame` or `Series`, copy its query compiler
2. **Query compiler**: If `query_compiler` parameter is provided, use it directly  
3. **Other data**: Convert pandas DataFrames, NumPy arrays, dicts, or other structures via `from_pandas()`

**Special handling for Series values in dicts:**
When constructing from a dictionary where all values are Modin `Series`, the constructor uses `concat()` to efficiently combine them rather than converting to pandas.

**Sources:** [modin/pandas/dataframe.py:147-268]()

### DataFrame-Specific Properties

| Property | Return Type | Description |
|----------|-------------|-------------|
| `columns` | `pandas.Index` | Column labels |
| `ndim` | `int` | Always returns 2 |
| `dtypes` | `pandas.Series` | Data types of each column |
| `shape` | `tuple[int, int]` | (rows, columns) |
| `axes` | `list[pandas.Index]` | `[index, columns]` |
| `T` | `DataFrame` | Transposed DataFrame |

**Sources:** [modin/pandas/dataframe.py:313-389](), [modin/pandas/dataframe.py:625-640]()

### Key DataFrame Methods

**GroupBy Operations**

The `groupby()` method returns a `DataFrameGroupBy` object that supports grouped aggregations and transformations. It handles complex scenarios including multi-column grouping, external groupers, and axis selection.

```mermaid
graph TD
    CALL["df.groupby(by, ...)"]
    PROCESS["<b>Process 'by' parameter:</b><br/>- Callable → apply to index<br/>- Column name → extract column<br/>- Series → use query compiler<br/>- List → multi-column groupby"]
    DGBY["DataFrameGroupBy(df, by, ...)"]
    OPS["<b>GroupBy Operations:</b><br/>.agg(), .apply(), .transform()<br/>.sum(), .mean(), .count(), etc."]
    
    CALL --> PROCESS
    PROCESS --> DGBY
    DGBY --> OPS
```

**Sources:** [modin/pandas/dataframe.py:484-617]()

**Transpose and Reshape**

Methods like `transpose()`, `melt()`, `pivot()`, and `pivot_table()` change the structure of the DataFrame. The `T` property provides convenient access to transposed data.

**Sources:** [modin/pandas/dataframe.py:625-640]()

**Binary Operations**

DataFrame implements element-wise binary operations (`add`, `sub`, `mul`, `div`, etc.) with support for axis alignment, level matching, and fill values.

**Sources:** [modin/pandas/dataframe.py:642-655](), [modin/pandas/base.py:707-715]()

---

## Series Class

`Series` represents a 1-dimensional labeled array, equivalent to `pandas.Series`.

### Constructor

**Series Constructor Flow**

```mermaid
graph TD
    INIT["Series.__init__()"]
    CHECK_MODIN["data is Modin Series?"]
    CHECK_ARRAY["data is modin.numpy.array?"]
    CHECK_QC["query_compiler provided?"]
    PANDAS_CONV["Create pandas.Series<br/>then from_pandas()"]
    COLUMNARIZE["query_compiler.columnarize()"]
    SET_NAME["Set series name"]
    
    INIT --> CHECK_MODIN
    CHECK_MODIN -->|Yes| COPY_QC["Copy query compiler"]
    CHECK_MODIN -->|No| CHECK_ARRAY
    CHECK_ARRAY -->|Yes| COPY_QC
    CHECK_ARRAY -->|No| CHECK_QC
    CHECK_QC -->|Yes| COLUMNARIZE
    CHECK_QC -->|No| PANDAS_CONV
    PANDAS_CONV --> COLUMNARIZE
    COPY_QC --> COLUMNARIZE
    COLUMNARIZE --> SET_NAME
```

The Series constructor ensures the internal representation is always columnar (a DataFrame with a single column) by calling `columnarize()` on the query compiler.

**Sources:** [modin/pandas/series.py:122-184]()

### Series Name Property

The Series `name` property has special handling:
- Internally stored as a column name in the query compiler
- Returns `None` if the column is named `MODIN_UNNAMED_SERIES_LABEL` 
- Setting `name` to `None` uses `MODIN_UNNAMED_SERIES_LABEL` internally

**Sources:** [modin/pandas/series.py:186-216]()

### Series-Specific Properties

| Property | Return Type | Description |
|----------|-------------|-------------|
| `name` | `Hashable` | Name of the Series |
| `dtype` | `dtype` | Data type of the Series |
| `values` | `ndarray` or `ExtensionArray` | Underlying data as array |
| `array` | `ExtensionArray` | Underlying data as pandas array |

**Sources:** [modin/pandas/series.py:186-630]()

### Series Accessors

Series provides specialized accessor interfaces for string, datetime, and categorical operations:

**Accessor Architecture**

```mermaid
graph TB
    SERIES["Series"]
    STR["StringMethods<br/>series_utils.py<br/>String operations"]
    DT["DatetimeProperties<br/>series_utils.py<br/>Datetime operations"]
    CAT["CategoryMethods<br/>series_utils.py<br/>Categorical operations"]
    LIST["ListAccessor<br/>series_utils.py<br/>List-like operations"]
    STRUCT["StructAccessor<br/>series_utils.py<br/>Struct operations"]
    
    SERIES -->|".str"| STR
    SERIES -->|".dt"| DT
    SERIES -->|".cat"| CAT
    SERIES -->|".list"| LIST
    SERIES -->|".struct"| STRUCT
    
    STR -->|"Methods"| STR_OPS["contains(), split(), replace()<br/>upper(), lower(), strip(), etc."]
    DT -->|"Properties"| DT_OPS["year, month, day, hour, etc."]
    CAT -->|"Methods"| CAT_OPS["set_categories(), codes, etc."]
    LIST -->|"Methods"| LIST_OPS["flatten(), len(), __getitem__()"]
    STRUCT -->|"Methods"| STRUCT_OPS["field(), explode(), dtypes"]
```

**String Accessor (`.str`)**

The `StringMethods` accessor provides string operations on Series of string dtype:

```python
# Available via Series.str
series.str.upper()
series.str.contains(pattern)
series.str.split(sep)
series.str.replace(old, new)
```

Operations are implemented by delegating to the query compiler's `str_*` methods, which apply pandas string operations in a distributed manner.

**Sources:** [modin/pandas/series_utils.py:196-291]()

**Datetime Accessor (`.dt`)**

The `DatetimeProperties` accessor provides access to datetime components and operations:

```python
# Available via Series.dt
series.dt.year
series.dt.month
series.dt.day_name()
series.dt.tz_localize(tz)
```

**Sources:** [modin/pandas/series_utils.py:294-495]()

**Categorical Accessor (`.cat`)**

The `CategoryMethods` accessor enables categorical data operations:

```python
# Available via Series.cat
series.cat.categories
series.cat.codes
series.cat.add_categories(new_categories)
series.cat.set_categories(new_categories)
```

**Sources:** [modin/pandas/series_utils.py:103-193]()

**List and Struct Accessors**

For Arrow-backed list and struct dtypes:

```python
# List operations
series.list.flatten()
series.list.len()
series.list[0]

# Struct operations
series.struct.field(name)
series.struct.explode()
```

**Sources:** [modin/pandas/series_utils.py:42-101]()

---

## Internal Architecture

### Query Compiler Delegation

Both `DataFrame` and `Series` delegate all computational operations to the `_query_compiler` attribute. This abstraction separates the user-facing API from the underlying distributed execution.

**Operation Delegation Flow**

```mermaid
sequenceDiagram
    participant User
    participant DataFrame
    participant BasePandasDataset
    participant QueryCompiler
    participant PandasDataframe
    
    User->>DataFrame: df.sum()
    DataFrame->>BasePandasDataset: Inherited method
    BasePandasDataset->>QueryCompiler: _query_compiler.sum()
    QueryCompiler->>PandasDataframe: Execute distributed operation
    PandasDataframe-->>QueryCompiler: Result partitions
    QueryCompiler-->>BasePandasDataset: New QueryCompiler
    BasePandasDataset-->>DataFrame: New DataFrame
    DataFrame-->>User: Result
```

**Sources:** [modin/pandas/base.py:210-263]()

### Object Creation and Updates

**Creating New Objects**

The abstract method `_create_or_update_from_compiler()` is implemented by both `DataFrame` and `Series` to create new instances from query compiler results:

```mermaid
graph LR
    QC["QueryCompiler Result"]
    METHOD["_create_or_update_from_compiler(qc, inplace=False)"]
    NEW["New DataFrame/Series"]
    UPDATE["Update existing object"]
    
    QC --> METHOD
    METHOD -->|"inplace=False"| NEW
    METHOD -->|"inplace=True"| UPDATE
```

**Sources:** [modin/pandas/base.py:244-263]()

**Inplace Updates with Siblings**

When performing inplace operations, `_update_inplace()` updates both the current object and all its siblings to reference the new query compiler:

```mermaid
graph TD
    UPDATE["_update_inplace(new_qc)"]
    SELF["Update self._query_compiler"]
    SIBS["For each sibling:"]
    UPDATE_SIB["sib._query_compiler = new_qc"]
    FREE["old_qc.free()"]
    
    UPDATE --> SELF
    SELF --> SIBS
    SIBS --> UPDATE_SIB
    UPDATE_SIB --> FREE
```

**Sources:** [modin/pandas/base.py:321-334]()

### Backend Switching Integration

Both classes inherit backend switching capabilities from `QueryCompilerCaster`, enabling dynamic movement of data between execution engines (Ray, Dask, Unidist, etc.):

| Method | Description |
|--------|-------------|
| `get_backend()` | Returns current backend string (e.g., "ray", "dask") |
| `set_backend(backend, inplace)` | Moves data to specified backend |
| `pin_backend()` | Disables automatic backend switching |
| `unpin_backend()` | Re-enables automatic backend switching |
| `is_backend_pinned()` | Checks if backend is pinned |

**Sources:** [modin/pandas/base.py:210-217](), [modin/core/storage_formats/pandas/query_compiler_caster.py:1-100]()

---

## Constructor Parameter Summary

### DataFrame Constructor Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `data` | various | `None` | Data source (DataFrame, Series, dict, array, etc.) |
| `index` | Index/array-like | `None` | Row labels |
| `columns` | Index/array-like | `None` | Column labels |
| `dtype` | dtype | `None` | Data type to enforce |
| `copy` | bool | `False` | Whether to copy input data |
| `query_compiler` | BaseQueryCompiler | `None` | Direct query compiler (internal use) |

**Sources:** [modin/pandas/dataframe.py:147-155]()

### Series Constructor Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `data` | various | `None` | Data source (Series, array, dict, scalar, etc.) |
| `index` | Index/array-like | `None` | Row labels |
| `dtype` | dtype | `None` | Data type to enforce |
| `name` | Hashable | `None` | Name for the Series |
| `copy` | bool | `None` | Whether to copy input data |
| `fastpath` | bool | `lib.no_default` | Internal pandas parameter |
| `query_compiler` | BaseQueryCompiler | `None` | Direct query compiler (internal use) |

**Sources:** [modin/pandas/series.py:122-130]()

---

## API Compatibility Testing

Modin maintains comprehensive API compatibility tests to ensure that `DataFrame` and `Series` match the pandas API:

**Test Coverage Areas:**
- Top-level module API equality
- DataFrame method signatures and parameters
- Series method signatures and parameters  
- Accessor interfaces (`.str`, `.dt`, `.cat`, `.list`, `.struct`)
- GroupBy API compatibility

**Sources:** [modin/tests/pandas/test_api.py:1-363]()

---

# Page: Indexing System

# Indexing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/release_notes/release_notes-0.15.0.rst](docs/release_notes/release_notes-0.15.0.rst)
- [docs/supported_apis/defaulting_to_pandas.rst](docs/supported_apis/defaulting_to_pandas.rst)
- [modin/error_message.py](modin/error_message.py)
- [modin/pandas/general.py](modin/pandas/general.py)
- [modin/pandas/indexing.py](modin/pandas/indexing.py)
- [modin/pandas/io.py](modin/pandas/io.py)
- [modin/pandas/utils.py](modin/pandas/utils.py)
- [modin/utils.py](modin/utils.py)

</details>



The Modin indexing system provides efficient, pandas-compatible access to DataFrames and Series through the familiar `.loc` and `.iloc` accessors. This page details how Modin implements label-based and position-based indexing to retrieve and modify data while maintaining the distributed nature of the underlying computations.

## Overview

Modin's indexing system implements pandas' indexing semantics while adapting the operations to work with distributed data. The indexing system is responsible for:

1. Converting user-facing pandas indexing syntax into Modin's internal representation
2. Translating logical indices into physical partition locations
3. Supporting various types of indexers (scalars, slices, arrays, boolean masks)
4. Handling both data retrieval (`__getitem__`) and data assignment (`__setitem__`) operations

```mermaid
graph TD
    subgraph "Modin Indexing System"
        User([User Code]) -->|"df.loc[...] or df.iloc[...]"| Indexer
        Indexer -->|"Parse locators"| RowCol["Row/Column Locators"]
        RowCol -->|"Compute lookups"| Lookup["Partition Lookups"]
        Lookup -->|"Retrieve data"| QC["Query Compiler"]
        QC -->|"Execute operations"| Result["DataFrame/Series Result"]
        
        Indexer -->|"Instance of"| LB["_LocationIndexerBase"]
        LB --> Loc["_LocIndexer\n(Label-based)"]
        LB --> ILoc["_iLocIndexer\n(Position-based)"]
    end
```

Sources: [modin/pandas/indexing.py:281-650]()

## Core Components

The indexing system consists of several key components that work together to enable both label-based and integer-based indexing.

### _LocationIndexerBase

The abstract base class provides the framework for indexing operations and is extended by both `.loc` and `.iloc` implementations. It:

- Maintains a reference to the parent DataFrame/Series and its query compiler 
- Defines the interface for `__getitem__` and `__setitem__` operations
- Provides helper methods for handling different types of locators
- Manages backend-related operations

```mermaid
classDiagram
    class _LocationIndexerBase {
        +df: DataFrame/Series
        +qc: BaseQueryCompiler
        +__init__(modin_df)
        +__getitem__(key)
        +__setitem__(key, item)
        +_get_pandas_object_from_qc_view()
        +_setitem_positional()
        +_determine_setitem_axis()
        +_parse_row_and_column_locators()
        +_multiindex_possibly_contains_key()
    }
    
    class _LocIndexer {
        +__getitem__(key)
        +__setitem__(key, item)
        +_helper_for__getitem__()
        +_setitem_with_new_columns()
        +_set_item_existing_loc()
        +_check_missing_loc()
        +_compute_enlarge_labels()
    }
    
    class _iLocIndexer {
        +__getitem__(key)
        +__setitem__(key, item)
        +_compute_lookup()
        +_check_dtypes()
    }
    
    _LocationIndexerBase <|-- _LocIndexer
    _LocationIndexerBase <|-- _iLocIndexer
```

Sources: [modin/pandas/indexing.py:281-650]()

### _LocIndexer

The implementation of label-based indexing (`.loc`), which:

- Handles indices by label names
- Supports label-based lookups and assignments
- Can expand DataFrames when new rows/columns are specified
- Manages special cases like MultiIndex lookups

Sources: [modin/pandas/indexing.py:652-1011]()

### _iLocIndexer

The implementation of integer-based indexing (`.iloc`), which:

- Handles indices by integer position
- Enforces strict integer-based lookups
- Performs type checking to ensure only integer locators are used
- Computes internal positions from integer indices

Sources: [modin/pandas/indexing.py:1013-1212]()

## Indexing Operations

### Getting Data (Retrieval)

The `__getitem__` operation follows this general flow:

```mermaid
sequenceDiagram
    participant User as User Code
    participant Index as Indexer (.loc/.iloc)
    participant QC as Query Compiler
    participant Storage as Storage Backend
    
    User->>Index: df.loc[row_idx, col_idx]
    Index->>Index: Parse row/column locators
    Index->>Index: Validate inputs
    alt Boolean Mask Indexing
        Index->>QC: Special optimized path
    else Standard Indexing
        Index->>QC: Convert labels to positions (for .loc)
        Index->>QC: take_2d_labels/take_2d_positional
        QC->>Storage: Execute data retrieval
        Storage->>QC: Return data
    end
    QC->>Index: Return query compiler view
    Index->>Index: Convert to DataFrame/Series
    Index->>User: Return result
```

Sources: [modin/pandas/indexing.py:662-796](), [modin/pandas/indexing.py:1025-1082]()

### Setting Data (Assignment)

The `__setitem__` operation handles data assignment:

```mermaid
sequenceDiagram
    participant User as User Code
    participant Index as Indexer (.loc/.iloc)
    participant QC as Query Compiler
    participant Storage as Storage Backend
    
    User->>Index: df.loc[row_idx, col_idx] = value
    Index->>Index: Parse row/column locators
    
    alt .loc with new columns/rows
        Index->>Index: Check for missing locations
        Index->>QC: Reindex to add new columns/rows
    end
    
    Index->>Index: Get positions from labels (.loc)
    Index->>Index: Compute lookups directly (.iloc)
    Index->>Index: Determine axis for operation
    
    alt Axis-specific assignment
        Index->>QC: Specialized column/row assignment
    else Standard assignment
        Index->>QC: write_items or setitem
    end
    
    QC->>Storage: Execute data assignment
    Index->>User: Complete assignment
```

Sources: [modin/pandas/indexing.py:807-852](), [modin/pandas/indexing.py:1084-1124]()

## Key Concepts

### Label vs Position Based Indexing

Modin supports two main types of indexing, consistent with pandas:

| Accessor | Type | Description | Key Types Supported |
|----------|------|-------------|---------------------|
| `.loc`   | Label-based | Selects data by label values | Labels, boolean arrays, callables |
| `.iloc`  | Position-based | Selects data by integer position | Integers, slices, boolean arrays |

Sources: [modin/pandas/indexing.py:652-796](), [modin/pandas/indexing.py:1013-1082]()

### Handling Different Locator Types

The indexing system supports various types of locators:

1. **Scalars**: Single label or position
2. **Slices**: Range of labels or positions 
3. **Lists/Arrays**: Collection of labels or positions
4. **Boolean Masks**: Boolean arrays for filtering rows/columns
5. **Callables**: Functions that return valid locators when applied to the DataFrame

Helper functions like `is_scalar`, `is_slice`, `is_boolean_array`, and others determine the type of locator and handle it appropriately.

Sources: [modin/pandas/indexing.py:59-130](), [modin/pandas/utils.py:110-134]()

### Boolean Masking Optimization

Modin has special optimizations for boolean masking operations, which are common in data analysis:

```python
# This operation gets optimized
filtered_df = df.loc[df['column'] > 5]
```

The optimization avoids materializing the entire boolean mask when possible, which can significantly improve performance for large DataFrames.

Sources: [modin/pandas/indexing.py:578-616]()

### MultiIndex Support

The indexing system has special handling for hierarchical indices (MultiIndex):

- Detects if an index is a MultiIndex
- Properly handles tuple-based lookups for multiple index levels
- Correctly manages level dropping for MultiIndex selections
- Preserves MultiIndex structure when needed

Sources: [modin/pandas/indexing.py:618-649](), [modin/pandas/indexing.py:726-796]()

## Special Cases and Implementation Details

### Computation of Lookups

The `_compute_lookup` method in `_iLocIndexer` demonstrates how integer-based indices are converted to internal positions:

1. Handles special cases like full-axis slices with `slice(None)`
2. Converts boolean masks to numeric indices with `boolean_mask_to_numeric`
3. Optimizes for range-like objects
4. Handles negative indices by computing based on axis length

Sources: [modin/pandas/indexing.py:1126-1189]()

### Handling New Labels in .loc

When using `.loc` to assign data with new labels, Modin:

1. Checks if new labels are being introduced with `_check_missing_loc`
2. Expands the DataFrame/Series by reindexing if needed
3. Handles column addition with `_setitem_with_new_columns`
4. Supports row addition by inserting at the end

Sources: [modin/pandas/indexing.py:830-889]()

### Broadcasting Items for Assignment

The `broadcast_item` utility function handles the complex logic of broadcasting items for assignment operations, similar to numpy's broadcasting:

1. Reshapes the item to match the target shape
2. Handles index alignment between the item and target
3. Optimizes for common patterns
4. Preserves dtype information

Sources: [modin/pandas/utils.py:260-406]()

## Usage Examples

### Label-based Indexing (.loc)

```python
# Scalar lookup
value = df.loc['row_label', 'col_label']

# Slice of rows with all columns
subset = df.loc['row1':'row5', :]

# Boolean mask selection
mask = df['col'] > 0
filtered = df.loc[mask]

# Assignment with .loc
df.loc['row_label', 'col_label'] = 100

# Adding a new column
df.loc[:, 'new_column'] = [1, 2, 3, 4]
```

### Position-based Indexing (.iloc)

```python
# Integer position lookup
value = df.iloc[0, 0]

# Slice of positions
subset = df.iloc[0:5, 0:3]

# List of positions
subset = df.iloc[[0, 2, 4], [1, 3]]

# Assignment with .iloc
df.iloc[0, 0] = 100

# Assigning to a slice
df.iloc[0:5, 0] = [1, 2, 3, 4, 5]
```

## Relationship to Other Components

The indexing system interacts with several other components in the Modin architecture:

```mermaid
graph TD
    Indexing["Indexing System\n(.loc, .iloc)"] --> QC["Query Compiler"]
    QC --> PartitionMgr["Partition Manager"]
    PartitionMgr --> Partitions["Partitions"]
    Partitions --> Engine["Execution Engine\n(Ray/Dask/etc)"]
    
    DataframeOps["DataFrame Operations"] --> Indexing
    
    Indexing --> IMethods["Index Methods\n(get_indexer, etc)"]
    
    subgraph "Frontend"
        DataframeOps
    end
    
    subgraph "Core"
        Indexing
        QC
    end
    
    subgraph "Backend"
        PartitionMgr
        Partitions
        Engine
    end
```

Sources: [modin/pandas/indexing.py:281-321]()

The indexing system is a critical bridge between Modin's pandas-like API and its distributed execution engine, allowing users to work with distributed data using familiar indexing patterns while handling the complexity of distributed operations behind the scenes.

---

# Page: General Operations and I/O API

# General Operations and I/O API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/release_notes/release_notes-0.15.0.rst](docs/release_notes/release_notes-0.15.0.rst)
- [docs/supported_apis/defaulting_to_pandas.rst](docs/supported_apis/defaulting_to_pandas.rst)
- [modin/core/storage_formats/base/query_compiler.py](modin/core/storage_formats/base/query_compiler.py)
- [modin/core/storage_formats/pandas/query_compiler.py](modin/core/storage_formats/pandas/query_compiler.py)
- [modin/error_message.py](modin/error_message.py)
- [modin/pandas/base.py](modin/pandas/base.py)
- [modin/pandas/dataframe.py](modin/pandas/dataframe.py)
- [modin/pandas/general.py](modin/pandas/general.py)
- [modin/pandas/groupby.py](modin/pandas/groupby.py)
- [modin/pandas/indexing.py](modin/pandas/indexing.py)
- [modin/pandas/io.py](modin/pandas/io.py)
- [modin/pandas/series.py](modin/pandas/series.py)
- [modin/pandas/utils.py](modin/pandas/utils.py)
- [modin/utils.py](modin/utils.py)

</details>



## Purpose and Scope

This page documents the user-facing general operations and I/O functions in Modin's pandas API. These are functions that operate on DataFrames and Series but are called as standalone functions rather than methods on DataFrame/Series objects. Examples include `merge()`, `concat()`, `pivot_table()`, and all I/O operations like `read_csv()`, `read_parquet()`, etc.

For information about DataFrame and Series methods (e.g., `df.merge()`, `df.to_csv()`), see [DataFrame and Series](#2.1). For information about indexing operations (e.g., `df.loc[]`, `df.iloc[]`), see [Indexing System](#2.2).

---

## General Operations Overview

General operations are implemented in [modin/pandas/general.py:1-999]() and provide pandas-compatible functions for combining, reshaping, and manipulating DataFrames and Series. These operations are decorated with `@wrap_free_function_in_argument_caster` to enable automatic backend switching.

### Key General Operations

| Operation | Function | Description |
|-----------|----------|-------------|
| Merge | `merge()`, `merge_asof()`, `merge_ordered()` | Database-style joins between DataFrames |
| Concatenate | `concat()` | Stack DataFrames along rows or columns |
| Pivot | `pivot()`, `pivot_table()` | Reshape data from long to wide format |
| Missing Data | `isna()`, `notna()`, `isnull()`, `notnull()` | Detect missing values |
| Cutting | `cut()`, `qcut()` | Bin continuous values into discrete intervals |
| Unique | `unique()` | Find unique values across DataFrames |

```mermaid
graph TB
    subgraph "User Code"
        USER["pd.merge(left, right)"]
        USER2["pd.concat([df1, df2])"]
        USER3["pd.read_csv(path)"]
    end
    
    subgraph "modin/pandas/general.py"
        MERGE["merge()"]
        CONCAT["concat()"]
        PIVOT["pivot_table()"]
        ISNA["isna()"]
    end
    
    subgraph "modin/pandas/io.py"
        READ_CSV["read_csv()"]
        READ_PARQUET["read_parquet()"]
        READ_JSON["read_json()"]
    end
    
    subgraph "Decorator Layer"
        CASTER["@wrap_free_function_in_argument_caster"]
    end
    
    subgraph "DataFrame Methods"
        DF_MERGE["df.merge()"]
        QC_MERGE["query_compiler.merge()"]
    end
    
    subgraph "Factory Dispatcher"
        FACTORY["FactoryDispatcher.read_csv()"]
    end
    
    USER --> MERGE
    USER2 --> CONCAT
    USER3 --> READ_CSV
    
    MERGE --> CASTER
    CONCAT --> CASTER
    PIVOT --> CASTER
    ISNA --> CASTER
    
    READ_CSV --> CASTER
    READ_PARQUET --> CASTER
    READ_JSON --> CASTER
    
    MERGE --> DF_MERGE
    DF_MERGE --> QC_MERGE
    
    READ_CSV --> FACTORY
```

**Sources**: [modin/pandas/general.py:1-999](), [modin/pandas/io.py:1-999](), [modin/core/storage_formats/pandas/query_compiler_caster.py:1-999]()

---

## Merge Operations

Merge operations combine two DataFrames based on common columns or indices. The implementation delegates to DataFrame methods after validation.

### merge() Function

The `merge()` function [modin/pandas/general.py:82-128]() performs database-style joins:

```mermaid
sequenceDiagram
    participant User
    participant merge_func as "merge() in general.py"
    participant DataFrame
    participant QueryCompiler
    participant MergeImpl
    
    User->>merge_func: merge(left, right, how="inner")
    merge_func->>merge_func: Validate left is DataFrame/Series
    merge_func->>merge_func: Convert Series to DataFrame if needed
    merge_func->>DataFrame: left.merge(right, ...)
    DataFrame->>QueryCompiler: _query_compiler.merge()
    QueryCompiler->>MergeImpl: Execute merge logic
    MergeImpl-->>QueryCompiler: Result query compiler
    QueryCompiler-->>DataFrame: New DataFrame
    DataFrame-->>merge_func: Merged DataFrame
    merge_func-->>User: Result
```

**Key Parameters**:
- `how`: Join type - "inner", "outer", "left", "right", "cross"
- `on`: Column(s) to join on
- `left_on`/`right_on`: Separate join columns for left/right
- `left_index`/`right_index`: Join on index instead of columns
- `suffixes`: Suffix to apply to overlapping column names

**Sources**: [modin/pandas/general.py:82-128](), [modin/core/storage_formats/pandas/query_compiler.py:657-669]()

### merge_asof() Function

The `merge_asof()` function [modin/pandas/general.py:169-238]() performs merge by nearest key rather than exact match, useful for time-series data:

- Requires sorted data on merge key
- Supports `direction` parameter: "backward", "forward", "nearest"
- Uses `tolerance` to limit match distance

**Sources**: [modin/pandas/general.py:169-238]()

### merge_ordered() Function

The `merge_ordered()` function [modin/pandas/general.py:130-167]() is specialized for ordered data with optional filling/interpolation.

**Sources**: [modin/pandas/general.py:130-167]()

---

## Concat Operation

The `concat()` function [modin/pandas/general.py:279-363]() stacks multiple DataFrames along a particular axis.

```mermaid
graph LR
    subgraph "Input DataFrames"
        DF1["DataFrame 1"]
        DF2["DataFrame 2"]
        DF3["DataFrame 3"]
    end
    
    subgraph "concat() Function"
        CONCAT["concat(objs, axis)"]
        VALIDATE["Validate all objects"]
        EXTRACT["Extract query_compilers"]
    end
    
    subgraph "Query Compiler Layer"
        QC_CONCAT["query_compiler.concat()"]
    end
    
    subgraph "PandasDataframe"
        FRAME_CONCAT["_modin_frame.concat()"]
        PARTITION_MGMT["Partition Management"]
    end
    
    DF1 --> CONCAT
    DF2 --> CONCAT
    DF3 --> CONCAT
    
    CONCAT --> VALIDATE
    VALIDATE --> EXTRACT
    EXTRACT --> QC_CONCAT
    QC_CONCAT --> FRAME_CONCAT
    FRAME_CONCAT --> PARTITION_MGMT
```

**Key Parameters**:
- `objs`: List of DataFrame/Series objects to concatenate
- `axis`: Axis to concatenate along (0 for rows, 1 for columns)
- `join`: How to handle indexes on other axis - "outer" or "inner"
- `ignore_index`: Reset index in result
- `keys`: Create hierarchical index using passed keys
- `sort`: Sort non-concatenation axis if it is not already aligned

**Sources**: [modin/pandas/general.py:279-363](), [modin/core/storage_formats/pandas/query_compiler.py:482-503]()

---

## Pivot Operations

Pivot operations reshape data from long to wide format.

### pivot_table() Function

The `pivot_table()` function [modin/pandas/general.py:240-273]() creates a spreadsheet-style pivot table with aggregation:

- `values`: Column(s) to aggregate
- `index`: Column(s) to use for row keys
- `columns`: Column(s) to use for column keys
- `aggfunc`: Aggregation function(s) - "mean", "sum", "count", etc.
- `fill_value`: Value to replace missing values
- `margins`: Add row/column totals

**Sources**: [modin/pandas/general.py:240-273]()

### pivot() Function

The `pivot()` function [modin/pandas/general.py:275-277]() reshapes data without aggregation (requires unique index/column combinations).

**Sources**: [modin/pandas/general.py:275-277]()

---

## I/O Operations Overview

I/O operations in Modin provide distributed reading and writing of data files. The implementation uses a multi-phase architecture to parallelize file I/O across workers.

### Supported I/O Functions

| Format | Read Function | Write Method | Notes |
|--------|--------------|--------------|-------|
| CSV | `read_csv()` | `df.to_csv()` | Parallelized via byte-based partitioning |
| Parquet | `read_parquet()` | `df.to_parquet()` | Parallelized via row-group partitioning |
| JSON | `read_json()` | `df.to_json()` | Parallelized for line-delimited JSON |
| Excel | `read_excel()` | `df.to_excel()` | Defaults to pandas (not parallelized) |
| SQL | `read_sql()`, `read_sql_query()` | `df.to_sql()` | Parallelized with LIMIT/OFFSET |
| Feather | `read_feather()` | `df.to_feather()` | Parallelized via row-group partitioning |
| XML | `read_xml()` | N/A | Defaults to pandas |
| Pickle | `read_pickle()` | `df.to_pickle()` | Modin-specific serialization |

**Sources**: [modin/pandas/io.py:1-999]()

---

## I/O Architecture

The I/O system follows a three-phase architecture for parallel data reading:

```mermaid
graph TB
    subgraph "Phase 1: Dispatcher Layer"
        READ_FUNC["read_csv() / read_parquet()"]
        FACTORY["FactoryDispatcher"]
        FILE_DISP["FileDispatcher"]
        TEXT_DISP["TextFileDispatcher"]
        COL_DISP["ColumnStoreDispatcher"]
        SQL_DISP["SQLDispatcher"]
    end
    
    subgraph "Phase 2: Partitioning Logic"
        BYTE_PART["Byte-based partitioning<br/>(CSV, JSON)"]
        ROW_PART["Row-group partitioning<br/>(Parquet, Feather)"]
        QUERY_PART["LIMIT/OFFSET queries<br/>(SQL)"]
    end
    
    subgraph "Phase 3: Worker Parsing"
        CSV_PARSER["PandasCSVParser"]
        PARQ_PARSER["PandasParquetParser"]
        SQL_PARSER["PandasSQLParser"]
        JSON_PARSER["PandasJSONParser"]
    end
    
    subgraph "Phase 4: Result Assembly"
        BUILD_QC["build_query_compiler()"]
        PANDAS_DF["PandasDataframe"]
        QC["QueryCompiler"]
    end
    
    READ_FUNC --> FACTORY
    FACTORY --> FILE_DISP
    FILE_DISP --> TEXT_DISP
    FILE_DISP --> COL_DISP
    FILE_DISP --> SQL_DISP
    
    TEXT_DISP --> BYTE_PART
    COL_DISP --> ROW_PART
    SQL_DISP --> QUERY_PART
    
    BYTE_PART --> CSV_PARSER
    BYTE_PART --> JSON_PARSER
    ROW_PART --> PARQ_PARSER
    QUERY_PART --> SQL_PARSER
    
    CSV_PARSER --> BUILD_QC
    PARQ_PARSER --> BUILD_QC
    SQL_PARSER --> BUILD_QC
    JSON_PARSER --> BUILD_QC
    
    BUILD_QC --> PANDAS_DF
    PANDAS_DF --> QC
```

**Sources**: Diagram 4 from high-level architecture, [modin/pandas/io.py:1-999]()

---

## read_csv() Implementation

The `read_csv()` function [modin/pandas/io.py:164-235]() reads CSV files with parallel execution:

### Function Signature

```python
def read_csv(
    filepath_or_buffer,
    sep=no_default,
    delimiter=None,
    header="infer",
    names=no_default,
    index_col=None,
    usecols=None,
    dtype=None,
    engine=None,
    # ... many more parameters matching pandas
) -> DataFrame | TextFileReader
```

### Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant read_csv as "read_csv()"
    participant Factory as "FactoryDispatcher"
    participant TextDisp as "TextFileDispatcher"
    participant Parser as "PandasCSVParser"
    participant Workers as "Backend Workers"
    
    User->>read_csv: read_csv("file.csv")
    read_csv->>read_csv: Parse parameters
    read_csv->>Factory: FactoryDispatcher.read_csv()
    Factory->>TextDisp: Dispatch to TextFileDispatcher
    TextDisp->>TextDisp: Determine file size
    TextDisp->>TextDisp: Compute byte partitions
    TextDisp->>TextDisp: Adjust for line boundaries
    TextDisp->>Workers: Deploy PandasCSVParser tasks
    Workers->>Parser: Parse byte range
    Parser->>Parser: Read with pandas.read_csv()
    Parser-->>Workers: Partition data
    Workers-->>TextDisp: Collect partitions
    TextDisp->>TextDisp: build_query_compiler()
    TextDisp->>TextDisp: Assemble metadata
    TextDisp-->>Factory: QueryCompiler
    Factory-->>read_csv: QueryCompiler
    read_csv-->>User: DataFrame
```

**Key Features**:
- **Byte-based partitioning**: File is split by byte ranges that respect row boundaries
- **Line boundary awareness**: Ensures partitions don't split rows
- **Quoted field handling**: Respects CSV quoting rules when finding boundaries
- **Chunk iteration**: Returns `TextFileReader` when `iterator=True` or `chunksize` is set

**Sources**: [modin/pandas/io.py:164-235](), [modin/pandas/io.py:106-134]()

---

## read_parquet() Implementation

The `read_parquet()` function [modin/pandas/io.py:312-345]() reads Parquet files with row-group-level parallelism:

### Partitioning Strategy

```mermaid
graph TB
    subgraph "Parquet File Structure"
        FILE["Parquet File"]
        META["File Metadata"]
        RG1["Row Group 1<br/>1M rows"]
        RG2["Row Group 2<br/>1M rows"]
        RG3["Row Group 3<br/>1M rows"]
    end
    
    subgraph "ColumnStoreDispatcher"
        DISP["Determine row groups"]
        SPLIT["Split into tasks"]
    end
    
    subgraph "Worker Parsing"
        W1["Worker 1<br/>Read RG1"]
        W2["Worker 2<br/>Read RG2"]
        W3["Worker 3<br/>Read RG3"]
    end
    
    subgraph "Engines"
        PYARROW["PyArrow Engine"]
        FASTPARQ["FastParquet Engine"]
    end
    
    FILE --> META
    META --> DISP
    DISP --> SPLIT
    
    SPLIT --> W1
    SPLIT --> W2
    SPLIT --> W3
    
    W1 --> PYARROW
    W2 --> PYARROW
    W3 --> PYARROW
    
    W1 -.alternative.-> FASTPARQ
```

**Key Features**:
- **Row-group partitioning**: Each row group becomes a partition
- **Column pruning**: Only read specified columns if `columns` parameter is provided
- **Multiple engines**: Supports PyArrow and FastParquet backends
- **Filter pushdown**: Can push down filters to reduce data read

**Sources**: [modin/pandas/io.py:312-345]()

---

## read_sql() Implementation

The `read_sql()` function [modin/pandas/io.py:654-705]() reads from SQL databases with query-level parallelism:

### Execution Strategy

```mermaid
graph LR
    subgraph "SQL Database"
        DB["Database"]
        TABLE["Table with N rows"]
    end
    
    subgraph "SQLDispatcher"
        COUNT["Count total rows"]
        SPLIT["Generate queries with<br/>LIMIT/OFFSET"]
    end
    
    subgraph "Worker Queries"
        Q1["SELECT * LIMIT 1000 OFFSET 0"]
        Q2["SELECT * LIMIT 1000 OFFSET 1000"]
        Q3["SELECT * LIMIT 1000 OFFSET 2000"]
    end
    
    subgraph "Engines"
        PANDAS_SQL["pandas.read_sql()"]
        CONNECTORX["ConnectorX Engine"]
    end
    
    DB --> COUNT
    COUNT --> SPLIT
    SPLIT --> Q1
    SPLIT --> Q2
    SPLIT --> Q3
    
    Q1 --> PANDAS_SQL
    Q2 --> PANDAS_SQL
    Q3 --> PANDAS_SQL
    
    Q1 -.alternative.-> CONNECTORX
```

**Key Features**:
- **Automatic row counting**: Determines total rows to partition work
- **LIMIT/OFFSET queries**: Each worker gets a subset of rows
- **ConnectorX support**: Optional high-performance SQL reader
- **Connection pooling**: Reuses database connections across workers

**Sources**: [modin/pandas/io.py:654-705]()

---

## FileDispatcher Hierarchy

The I/O system uses a hierarchy of dispatcher classes to handle different file formats:

```mermaid
classDiagram
    class FileDispatcher {
        <<abstract>>
        +file_exists()
        +file_size()
        +build_partition()
        +build_query_compiler()
    }
    
    class TextFileDispatcher {
        +_read()
        +_partitioning()
        +_compute_boundaries()
    }
    
    class ColumnStoreDispatcher {
        +_read()
        +_get_row_groups()
    }
    
    class SQLDispatcher {
        +_read()
        +_count_rows()
        +_generate_queries()
    }
    
    class CSVDispatcher {
        +_read_csv()
    }
    
    class JSONDispatcher {
        +_read_json()
    }
    
    class ParquetDispatcher {
        +_read_parquet()
    }
    
    class FeatherDispatcher {
        +_read_feather()
    }
    
    FileDispatcher <|-- TextFileDispatcher
    FileDispatcher <|-- ColumnStoreDispatcher
    FileDispatcher <|-- SQLDispatcher
    
    TextFileDispatcher <|-- CSVDispatcher
    TextFileDispatcher <|-- JSONDispatcher
    
    ColumnStoreDispatcher <|-- ParquetDispatcher
    ColumnStoreDispatcher <|-- FeatherDispatcher
```

**Sources**: Diagram 4 from high-level architecture, [modin/core/io/]() directory structure

---

## Worker-Side Parsers

Parser classes execute on workers to read data chunks:

| Parser Class | Format | Engine |
|--------------|--------|--------|
| `PandasCSVParser` | CSV | pandas |
| `PandasJSONParser` | JSON | pandas |
| `PandasParquetParser` | Parquet | PyArrow/FastParquet |
| `PandasFeatherParser` | Feather | PyArrow |
| `PandasSQLParser` | SQL | pandas/ConnectorX |
| `PandasExcelParser` | Excel | pandas |

Each parser:
1. Receives partition metadata (byte ranges, row groups, or queries)
2. Reads data using appropriate engine
3. Returns pandas DataFrame for that partition
4. Provides consistent metadata (dtypes, index info)

**Sources**: Diagram 4 from high-level architecture

---

## Result Assembly

After workers parse data, the dispatcher assembles results into a QueryCompiler:

```mermaid
graph TB
    subgraph "Worker Results"
        P1["Partition 1<br/>pandas.DataFrame"]
        P2["Partition 2<br/>pandas.DataFrame"]
        P3["Partition 3<br/>pandas.DataFrame"]
    end
    
    subgraph "Assembly Phase"
        COLLECT["Collect partitions"]
        INDEX["build_index()"]
        DTYPES["build_dtypes()"]
        FRAME["PandasDataframe()"]
    end
    
    subgraph "Metadata"
        IDX["Index: ModinIndex"]
        COLS["Columns: pandas.Index"]
        DTYPE["Dtypes: ModinDtypes"]
    end
    
    subgraph "Result"
        QC["QueryCompiler"]
        DF["DataFrame"]
    end
    
    P1 --> COLLECT
    P2 --> COLLECT
    P3 --> COLLECT
    
    COLLECT --> INDEX
    COLLECT --> DTYPES
    INDEX --> FRAME
    DTYPES --> FRAME
    
    INDEX --> IDX
    DTYPES --> DTYPE
    
    FRAME --> QC
    QC --> DF
```

**Key Steps**:
1. **Partition collection**: Gather all worker results
2. **Index building**: Construct unified index from partition indices
3. **Dtype inference**: Determine column dtypes (may be lazy)
4. **Frame creation**: Build `PandasDataframe` with 2D partition array
5. **QueryCompiler wrapping**: Wrap frame in `QueryCompiler`

**Sources**: Diagram 4 from high-level architecture

---

## Fallback to Pandas

When I/O operations encounter unsupported parameters or formats, they fall back to pandas:

```mermaid
graph TB
    subgraph "User Call"
        USER["read_csv(path, param=value)"]
    end
    
    subgraph "Dispatcher Check"
        CHECK{"Parameter<br/>supported?"}
        PARALLEL["Parallel read"]
        FALLBACK["Fallback decision"]
    end
    
    subgraph "Fallback Execution"
        PANDAS["pandas.read_csv()"]
        CONVERT["from_pandas()"]
    end
    
    subgraph "Result"
        DF["DataFrame"]
    end
    
    USER --> CHECK
    CHECK -->|Yes| PARALLEL
    CHECK -->|No| FALLBACK
    
    FALLBACK --> PANDAS
    PANDAS --> CONVERT
    CONVERT --> DF
    
    PARALLEL --> DF
```

**Common Fallback Scenarios**:
- Unsupported compression formats
- Custom file objects without seek support
- Complex header parsing configurations
- Deprecated parameter combinations
- Excel files (not parallelized)

A warning is issued when defaulting to pandas: "Defaulting to pandas implementation." See [docs/supported_apis/defaulting_to_pandas.rst:1-34]() for more information.

**Sources**: [modin/error_message.py:56-80](), [modin/pandas/io.py:1-999]()

---

## Backend Integration with @wrap_free_function_in_argument_caster

All general operations and I/O functions are decorated with `@wrap_free_function_in_argument_caster` [modin/pandas/general.py:84](), [modin/pandas/io.py:138]() to enable automatic backend switching:

```mermaid
graph TB
    subgraph "Decorator Wrapping"
        CALL["User calls pd.merge()"]
        DECORATOR["@wrap_free_function_in_argument_caster"]
        INSPECT["Inspect arguments"]
        EXTRACT["Extract QueryCompilers"]
    end
    
    subgraph "Backend Decision"
        CHECK_BACKEND["Check argument backends"]
        SAME{"All same<br/>backend?"}
        SWITCH["Switch if needed"]
    end
    
    subgraph "Execution"
        EXEC["Execute function"]
        WRAP["Wrap result in DataFrame"]
    end
    
    CALL --> DECORATOR
    DECORATOR --> INSPECT
    INSPECT --> EXTRACT
    EXTRACT --> CHECK_BACKEND
    CHECK_BACKEND --> SAME
    SAME -->|Yes| EXEC
    SAME -->|No| SWITCH
    SWITCH --> EXEC
    EXEC --> WRAP
```

This decorator:
1. Extracts `QueryCompiler` objects from DataFrame/Series arguments
2. Determines if backend switching is needed
3. Performs automatic switching if beneficial
4. Executes the operation
5. Wraps results back into DataFrame/Series objects

**Sources**: [modin/core/storage_formats/pandas/query_compiler_caster.py:1-999](), [modin/pandas/general.py:84]()

---

## Write Operations

Write operations are implemented as methods on DataFrame/Series objects:

| Method | Description | Parallelization |
|--------|-------------|-----------------|
| `df.to_csv()` | Write to CSV file | Parallel write with partition assembly |
| `df.to_parquet()` | Write to Parquet file | Parallel write per partition |
| `df.to_json()` | Write to JSON file | Parallel for line-delimited format |
| `df.to_sql()` | Write to SQL database | Parallel batch inserts |
| `df.to_pickle()` | Serialize to pickle | Modin-specific format |
| `df.to_excel()` | Write to Excel file | Single-threaded (not parallelized) |
| `df.to_feather()` | Write to Feather file | Parallel write per partition |

Write operations generally:
1. Execute any pending computations (materialize lazy frames)
2. Write each partition to disk/database
3. Combine results if necessary (e.g., CSV assembly)

**Sources**: [modin/pandas/dataframe.py:1-9999]() (write methods)

---

## Summary

The General Operations and I/O API in Modin provides:

1. **General Operations**: pandas-compatible functions for merging, concatenating, and pivoting data
2. **Parallel I/O**: Distributed reading/writing of CSV, Parquet, JSON, SQL, and other formats
3. **Format Dispatchers**: Specialized logic for partitioning different file formats
4. **Worker Parsers**: Efficient parsing on distributed workers
5. **Backend Integration**: Automatic backend switching via decorators
6. **Fallback Safety**: Graceful degradation to pandas for unsupported features

All operations maintain pandas compatibility while leveraging distributed execution when possible.

**Sources**: [modin/pandas/general.py:1-999](), [modin/pandas/io.py:1-999](), [modin/core/storage_formats/pandas/query_compiler.py:1-999](), Diagram 4 from high-level architecture

---

# Page: API Compatibility and Support

# API Compatibility and Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/supported_apis/dataframe_supported.rst](docs/supported_apis/dataframe_supported.rst)
- [docs/supported_apis/series_supported.rst](docs/supported_apis/series_supported.rst)
- [modin/core/storage_formats/base/query_compiler.py](modin/core/storage_formats/base/query_compiler.py)
- [modin/core/storage_formats/pandas/query_compiler.py](modin/core/storage_formats/pandas/query_compiler.py)
- [modin/pandas/base.py](modin/pandas/base.py)
- [modin/pandas/dataframe.py](modin/pandas/dataframe.py)
- [modin/pandas/groupby.py](modin/pandas/groupby.py)
- [modin/pandas/series.py](modin/pandas/series.py)

</details>



This document describes Modin's compatibility with the pandas API, including implementation status classifications, the default-to-pandas fallback mechanism, and how to determine which operations are fully supported versus partially supported or defaulted to pandas.

For information about the actual DataFrame and Series API methods, see [DataFrame and Series](#2.1). For details about how operations are translated to distributed execution, see [Query Compiler Architecture](#3.1).

---

## Implementation Status Classification

Modin uses a four-tier classification system to indicate the implementation status of each pandas API method:

| Status | Meaning | Description |
|--------|---------|-------------|
| **Y** | Yes | Fully implemented in Modin with distributed execution |
| **P** | Partial | Implemented but some parameters or edge cases default to pandas |
| **D** | Default | Always defaults to pandas (not yet optimized for distributed execution) |
| **N** | No | Not implemented at all |

These classifications are documented in the API reference tables at [docs/supported_apis/dataframe_supported.rst]() and [docs/supported_apis/series_supported.rst]().

### Status Examples

**Fully Implemented (Y)**:
```python
# These operations execute distributedly
df.sum()
df.groupby('col').mean()
df.drop_duplicates()
```

**Partially Implemented (P)**:
```python
# Basic case - distributed
df.mean()

# With 'level' parameter - defaults to pandas
df.mean(level=0)  # Falls back to pandas
```

**Default to Pandas (D)**:
```python
# Always executes in pandas
df.boxplot()
df.ewm().mean()
df.from_dict(data)
```

Sources: [docs/supported_apis/dataframe_supported.rst:1-500](), [docs/supported_apis/series_supported.rst:1-400]()

---

## Default-to-Pandas Mechanism

When Modin encounters an operation it cannot execute distributedly, it falls back to pandas by materializing the data, executing the operation in pandas, and converting the result back to Modin format.

### Fallback Architecture

```mermaid
graph TB
    User["User calls df.operation()"]
    Check["Method implementation<br/>in DataFrame/Series"]
    Distributed["Execute distributedly<br/>via QueryCompiler"]
    DefaultCheck{"Can execute<br/>distributedly?"}
    Materialize["_to_pandas()<br/>Convert to pandas"]
    PandasExec["Execute in pandas"]
    Convert["from_pandas()<br/>Convert back to Modin"]
    Warn["ErrorMessage.default_to_pandas()<br/>Issue warning"]
    Result["Return result to user"]
    
    User --> Check
    Check --> DefaultCheck
    DefaultCheck -->|Yes| Distributed
    DefaultCheck -->|No| Warn
    Warn --> Materialize
    Materialize --> PandasExec
    PandasExec --> Convert
    Convert --> Result
    Distributed --> Result
```

Sources: [modin/pandas/base.py:544-627]()

### BasePandasDataset._default_to_pandas

The core fallback mechanism is implemented in the `BasePandasDataset._default_to_pandas` method:

```python
def _default_to_pandas(self, op, *args, reason: str = None, **kwargs):
    """Convert dataset to pandas type and call a pandas function on it."""
    # Issue warning
    self._query_compiler._maybe_warn_on_default(
        message=f"`{type(self).__name__}.{op}`",
        reason=reason,
    )
    
    # Convert args/kwargs to pandas
    args = try_cast_to_pandas(args)
    kwargs = try_cast_to_pandas(kwargs)
    pandas_obj = self._to_pandas()
    
    # Execute in pandas
    if callable(op):
        result = op(pandas_obj, *args, **kwargs)
    elif isinstance(op, str):
        attr = getattr(self._pandas_class, op)
        if isinstance(attr, property):
            result = getattr(pandas_obj, op)
        else:
            result = attr(pandas_obj, *args, **kwargs)
    
    # Convert result back to Modin
    if isinstance(result, pandas.DataFrame):
        return DataFrame(result)
    elif isinstance(result, pandas.Series):
        return Series(result)
    # ... handle other return types
```

Sources: [modin/pandas/base.py:544-627]()

### When Fallback Occurs

**1. Unimplemented Operations**

Methods explicitly marked as defaulting to pandas:

```python
# DataFrame.boxplot always defaults to pandas
def boxplot(self, column=None, by=None, ax=None, ...):
    return to_pandas(self).boxplot(
        column=column, by=by, ax=ax, ...
    )
```

**2. Unsupported Parameters**

Operations that support some but not all parameter combinations:

```python
# DataFrame.apply with unsupported parameters
def apply(self, func, axis=0, raw=False, result_type=None, args=(), 
          by_row="compat", engine="python", engine_kwargs=None, **kwargs):
    if by_row != "compat" or engine != "python" or engine_kwargs:
        # Defaults to pandas for unsupported parameters
        return self._default_to_pandas(
            pandas.DataFrame.apply,
            func=func, axis=axis, raw=raw, result_type=result_type,
            args=args, by_row=by_row, engine=engine,
            engine_kwargs=engine_kwargs, **kwargs
        )
    # Otherwise, execute distributedly
    ...
```

**3. Complex Edge Cases**

Operations that cannot be efficiently distributed for certain input patterns:

```python
# Binary operations with 'level' parameter
def _binary_op(self, op, other, **kwargs):
    if kwargs.get("level", None) is not None:
        # Level-based operations default to pandas
        return self._default_to_pandas(
            getattr(self._pandas_class, op), other, **kwargs
        )
    # Otherwise, execute distributedly
    ...
```

Sources: [modin/pandas/dataframe.py:438-451, 686-698](), [modin/pandas/base.py:511-517]()

---

## API Coverage Overview

### DataFrame Implementation Status

```mermaid
graph LR
    subgraph "DataFrame API Methods"
        Attributes["Properties<br/>T, dtypes, shape, etc."]
        Indexing["Indexing<br/>loc, iloc, at, iat"]
        Computation["Computation<br/>sum, mean, groupby, etc."]
        Reshaping["Reshaping<br/>pivot, melt, transpose"]
        Combining["Combining<br/>merge, join, concat"]
        TimeSeries["Time Series<br/>resample, shift"]
        IO["I/O<br/>to_csv, to_parquet"]
        Plotting["Plotting<br/>plot, hist, boxplot"]
    end
    
    Attributes --> Y1["Mostly Y"]
    Indexing --> Y2["Mostly Y"]
    Computation --> Y3["Y/P mix"]
    Reshaping --> Y4["Y/P mix"]
    Combining --> Y5["Y/P mix"]
    TimeSeries --> D1["Mostly D"]
    IO --> Y6["Mostly Y"]
    Plotting --> D2["All D"]
    
    Y1 -.->|"Distributed"| DistExec["Distributed Execution"]
    Y2 -.->|"Distributed"| DistExec
    Y3 -.->|"Distributed"| DistExec
    Y4 -.->|"Distributed"| DistExec
    Y5 -.->|"Distributed"| DistExec
    Y6 -.->|"Distributed"| DistExec
    
    D1 -.->|"Fallback"| PandasExec["Pandas Execution"]
    D2 -.->|"Fallback"| PandasExec
```

### Common Patterns by Category

**Fully Supported Operations (Y)**:
- Basic arithmetic: `add`, `sub`, `mul`, `div`
- Aggregations: `sum`, `mean`, `min`, `max`, `count`
- Filtering: `drop`, `dropna`, `drop_duplicates`
- Reductions: `all`, `any`
- Reshaping: `transpose`, `melt`, `pivot`

**Partially Supported Operations (P)**:
- `apply` - defaults to pandas for certain `engine` and `by_row` parameters
- `fillna` - defaults to pandas when `value` is a DataFrame
- `mean`, `median`, `std` - default to pandas when `level` parameter is specified
- `join` - defaults to pandas for `validate` parameter
- `reset_index` - defaults to pandas for non-default `names` or `allow_duplicates`

**Always Default to Pandas (D)**:
- Plotting methods: `plot`, `hist`, `boxplot`
- Exponential weighted functions: `ewm`
- Advanced time series: `asfreq`, `interpolate`
- Some constructors: `from_dict`, `from_records`

Sources: [docs/supported_apis/dataframe_supported.rst:16-500](), [docs/supported_apis/series_supported.rst:16-400]()

---

## Checking Implementation Status

### _DEFAULT_BEHAVIOUR Set

Operations in the `_DEFAULT_BEHAVIOUR` set are excluded from automatic attribute lookup and fallback logic:

```python
_DEFAULT_BEHAVIOUR = {
    "__init__", "__class__", "_get_index", "_set_index",
    "_pandas_class", "_get_axis_number", "empty", "index",
    "columns", "name", "dtypes", "dtype", "groupby",
    "_default_to_pandas", "_query_compiler", "_to_pandas",
    # ... other core methods
}
```

These methods have custom implementations and do not follow the standard fallback pattern.

Sources: [modin/pandas/base.py:123-158]()

### Runtime Behavior Detection

```mermaid
graph TB
    UserCall["User calls method"]
    AttrLookup["__getattribute__ called"]
    InDefault{"In _DEFAULT_BEHAVIOUR?"}
    CustomImpl["Execute custom implementation"]
    HasImpl{"Method implemented<br/>in Modin?"}
    DistExec["Execute distributedly"]
    CheckParams{"Parameters<br/>supported?"}
    DefaultPandas["Call _default_to_pandas"]
    Result["Return result"]
    
    UserCall --> AttrLookup
    AttrLookup --> InDefault
    InDefault -->|Yes| CustomImpl
    InDefault -->|No| HasImpl
    CustomImpl --> Result
    HasImpl -->|Yes| CheckParams
    HasImpl -->|No| DefaultPandas
    CheckParams -->|Yes| DistExec
    CheckParams -->|No| DefaultPandas
    DistExec --> Result
    DefaultPandas --> Result
```

Sources: [modin/pandas/base.py:380-390]()

---

## Warning System

### ErrorMessage.default_to_pandas

When operations default to pandas, Modin issues warnings through the `ErrorMessage` system:

```python
class BaseQueryCompiler:
    _should_warn_on_default_to_pandas: bool = True
    
    @classmethod
    def _maybe_warn_on_default(cls, *, message: str = "", reason: str = "") -> None:
        """If configured to warn on default to pandas, warn."""
        if cls._should_warn_on_default_to_pandas:
            ErrorMessage.default_to_pandas(message=message, reason=reason)
```

### Warning Output Example

```
UserWarning: `DataFrame.apply` defaults to pandas for empty DataFrame
```

The warning includes:
- **Class name**: `DataFrame` or `Series`
- **Method name**: The operation being performed
- **Reason** (optional): Why the fallback occurred (e.g., "for empty DataFrame", "unsupported parameter")

### Controlling Warnings

Warnings can be controlled through standard Python warning filters:

```python
import warnings

# Suppress all default-to-pandas warnings
warnings.filterwarnings('ignore', category=UserWarning, module='modin')

# Re-enable warnings
warnings.filterwarnings('default', category=UserWarning, module='modin')
```

Sources: [modin/core/storage_formats/base/query_compiler.py:207-223](), [modin/pandas/base.py:563-571]()

---

## Query Compiler Operation Translation

When operations are fully supported (Y status), they follow this path:

```mermaid
graph TB
    DFMethod["DataFrame/Series method"]
    BaseMethod["BasePandasDataset base implementation"]
    QCMethod["QueryCompiler method"]
    AlgebraOp["Algebra operator<br/>Map/Reduce/Binary/etc."]
    PDFMethod["PandasDataframe method"]
    PMMethod["PartitionManager method"]
    BackendExec["Backend execution<br/>Ray/Dask/Unidist"]
    
    DFMethod -->|"df.sum()"| BaseMethod
    BaseMethod -->|"_query_compiler.sum()"| QCMethod
    QCMethod -->|"TreeReduce.register()"| AlgebraOp
    AlgebraOp --> PDFMethod
    PDFMethod --> PMMethod
    PMMethod --> BackendExec
    
    Note1["Y status: Full path used"]
    Note2["P/D status: May shortcut<br/>to _default_to_pandas"]
    
    Note1 -.-> QCMethod
    Note2 -.-> BaseMethod
```

### Implementation Hierarchy

**Y Status Methods**:
1. User calls method on DataFrame/Series
2. Method delegates to `_query_compiler` method
3. QueryCompiler translates to algebra operations
4. Operations execute on partitions via PartitionManager
5. Backend (Ray/Dask) executes in parallel
6. Results aggregated and returned

**P/D Status Methods**:
1. User calls method on DataFrame/Series
2. Implementation checks parameters
3. If unsupported, calls `_default_to_pandas`
4. Data materialized to single pandas object
5. Operation executes in pandas
6. Result converted back to Modin

Sources: [modin/pandas/base.py:717-768](), [modin/core/storage_formats/pandas/query_compiler.py:278-300]()

---

## Operation-Specific Implementation Notes

### Apply and Aggregate

The `apply` and `aggregate` methods have complex compatibility:

```python
def apply(self, func, axis=0, raw=False, result_type=None, args=(),
          by_row="compat", engine="python", engine_kwargs=None, **kwargs):
    # Defaults to pandas for unsupported parameters
    if by_row != "compat" or engine != "python" or engine_kwargs:
        return self._default_to_pandas(
            pandas.DataFrame.apply,
            func=func, axis=axis, raw=raw, result_type=result_type,
            args=args, by_row=by_row, engine=engine,
            engine_kwargs=engine_kwargs, **kwargs
        )
    
    # Cast UDFs to handle Modin objects
    func = cast_function_modin2pandas(func)
    axis = self._get_axis_number(axis)
    
    # Execute distributedly
    query_compiler = super(DataFrame, self).apply(
        func, axis=axis, raw=raw, result_type=result_type,
        args=args, **kwargs
    )
    # ... determine output type and return
```

**Implementation Notes**:
- Dictionary `func` parameter defaults to pandas
- NumPy operations default to pandas
- String function names are looked up in both the object and NumPy

Sources: [modin/pandas/dataframe.py:423-482](), [modin/pandas/series.py:684-762]()

### GroupBy Operations

GroupBy has varied implementation status:

```python
class DataFrameGroupBy:
    def mean(self, numeric_only=False, engine=None, engine_kwargs=None):
        # Defaults to pandas for non-cython engines
        if engine not in ("cython", None) and engine_kwargs is not None:
            return self._default_to_pandas(
                lambda df: df.mean(
                    numeric_only=numeric_only,
                    engine=engine,
                    engine_kwargs=engine_kwargs,
                )
            )
        # Otherwise execute distributedly
        return self._wrap_aggregation(
            type(self._query_compiler).groupby_mean,
            agg_kwargs=dict(numeric_only=numeric_only),
            numeric_only=numeric_only,
        )
```

**Status by Operation**:
- Basic aggregations (`mean`, `sum`, `min`, `max`): **Y**
- Advanced aggregations (`skew`, `sem`): **P** (some parameters default)
- Window functions (`ewm`): **D**
- `sample`: **D**
- `value_counts`: **D**

Sources: [modin/pandas/groupby.py:514-529, 442-459, 482-512]()

### Binary Operations

Binary operations between DataFrames have special handling:

```python
def _binary_op(self, op, other, **kwargs):
    """Do binary operation between two datasets."""
    # Check for level parameter
    if kwargs.get("level", None) is not None:
        # Defaults to pandas for level-based operations
        return self._default_to_pandas(
            getattr(self._pandas_class, op), other, **kwargs
        )
    
    # Validate other operand
    other = self._validate_other(other, axis, dtype_check=True)
    
    # Execute distributedly via query compiler
    new_query_compiler = getattr(self._query_compiler, op)(other, **kwargs)
    return self._create_or_update_from_compiler(new_query_compiler)
```

**Implementation Notes**:
- All basic arithmetic operators fully supported: **Y**
- `level` parameter causes fallback: **P**
- Cross-backend operations may trigger automatic switching

Sources: [modin/pandas/base.py:485-542]()

---

## Empty DataFrame Behavior

Modin defaults to pandas for operations on empty DataFrames to avoid edge case complexity:

```python
def __getattribute__(self, item: str) -> Any:
    """Override to default to pandas for empty DataFrames."""
    attr = super().__getattribute__(item)
    
    if item not in _DEFAULT_BEHAVIOUR and not self._query_compiler.lazy_shape:
        # Default to pandas for empty DataFrames
        if callable(attr) and self._df.empty and hasattr(self._pandas_class, item):
            def default_handler(*args, **kwargs):
                return self._default_to_pandas(item, *args, **kwargs)
            return default_handler
    
    return attr
```

This applies to both DataFrame and GroupBy operations when the underlying data is empty.

Sources: [modin/pandas/groupby.py:354-390]()

---

## Contributing to API Coverage

### Implementing a New Operation

To upgrade an operation from D to Y status:

1. **Add QueryCompiler method** in [modin/core/storage_formats/pandas/query_compiler.py]()
2. **Implement algebra operation** using Map/Reduce/Binary operators
3. **Add frontend method** in DataFrame/Series classes
4. **Update API tables** in docs/supported_apis/
5. **Add tests** to verify pandas compatibility

### From P to Y

To remove parameter restrictions (upgrade P to Y):

1. **Identify unsupported parameter combinations** that cause fallback
2. **Implement distributed version** for those parameters
3. **Remove `_default_to_pandas` call** from conditional branches
4. **Update documentation** to reflect full support

### Testing Requirements

All operations must pass compatibility tests that compare Modin results against pandas:

```python
def test_operation(self):
    modin_df = pd.DataFrame(data)
    pandas_df = pandas.DataFrame(data)
    
    # Compare results
    df_equals(modin_df.operation(), pandas_df.operation())
```

Sources: Test infrastructure described in testing overview diagrams

---

## Performance Considerations

### When Default-to-Pandas Is Acceptable

Defaulting to pandas is acceptable for:
- Plotting operations (not compute-intensive)
- Operations on very small DataFrames (<1000 rows)
- Operations requiring global communication (already expensive)

### When to Prioritize Distributed Implementation

Distributed implementation is most valuable for:
- Operations on large DataFrames (>1M rows)
- Embarrassingly parallel operations (element-wise, groupby)
- Operations in hot code paths
- Core pandas functionality (arithmetic, filtering, aggregations)

### Measuring Fallback Impact

```python
import warnings

# Track fallback warnings
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    result = df.operation()
    
    # Check if operation defaulted to pandas
    fallback_warnings = [warning for warning in w 
                        if "defaults to pandas" in str(warning.message)]
    if fallback_warnings:
        print(f"Operation defaulted to pandas: {len(fallback_warnings)} times")
```

---

## Summary

| Concept | Key Implementation | Status Check |
|---------|-------------------|--------------|
| **Fallback Mechanism** | `BasePandasDataset._default_to_pandas` | Warnings in console output |
| **Status Classification** | Y/P/D/N in API docs | Check docs/supported_apis/*.rst |
| **Parameter Support** | Conditional `_default_to_pandas` calls | Read method implementation |
| **Empty DataFrame** | `__getattribute__` check | Automatic for empty data |
| **Warning Control** | Python warnings module | Use warnings.filterwarnings |

Sources: [modin/pandas/base.py:123-627](), [docs/supported_apis/dataframe_supported.rst](), [docs/supported_apis/series_supported.rst]()

---

# Page: Query Compiler Layer

# Query Compiler Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modin/core/storage_formats/base/query_compiler.py](modin/core/storage_formats/base/query_compiler.py)
- [modin/core/storage_formats/pandas/query_compiler.py](modin/core/storage_formats/pandas/query_compiler.py)
- [modin/pandas/base.py](modin/pandas/base.py)
- [modin/pandas/dataframe.py](modin/pandas/dataframe.py)
- [modin/pandas/groupby.py](modin/pandas/groupby.py)
- [modin/pandas/series.py](modin/pandas/series.py)

</details>



The Query Compiler Layer serves as the central abstraction layer in Modin's architecture, translating high-level DataFrame/Series operations from the user-facing API into efficient distributed execution plans. This layer decouples the pandas-compatible API from the underlying execution engine, enabling Modin to support multiple backends while maintaining API compatibility.

For information about the user-facing API that calls into query compilers, see [User-Facing API](#2). For details about the distributed execution layer that query compilers delegate to, see [Distributed Execution Layer](#4).

## Query Compiler Role and Responsibilities

The query compiler acts as a translator between two worlds:
- **User API Layer**: DataFrame and Series operations expressed in pandas-compatible syntax
- **Execution Layer**: Distributed operations on partitioned data structures

When a user calls `df.sum()` or `df.merge(other)`, the DataFrame's `_query_compiler` attribute handles the translation. The query compiler determines whether to execute the operation distributedly, default to pandas, or switch backends based on cost calculations.

**Key Responsibilities:**
1. Translate pandas operations into DataFrame Algebra operations (Map, Reduce, Binary, etc.)
2. Manage metadata (index, columns, dtypes) with lazy evaluation support
3. Provide fallback mechanisms when operations aren't implemented
4. Enable backend switching through cost calculation interfaces
5. Maintain the relationship with the underlying `_modin_frame` storage structure

Sources: [modin/core/storage_formats/base/query_compiler.py:162-195](), [modin/pandas/base.py:210-223]()

## BaseQueryCompiler Interface

```mermaid
classDiagram
    class BaseQueryCompiler {
        <<abstract>>
        +_modin_frame: PandasDataframe
        +_shape_hint: Optional[str]
        +lazy_row_labels: bool
        +lazy_row_count: bool
        +lazy_column_types: bool
        +lazy_column_labels: bool
        +lazy_column_count: bool
        +storage_format: str
        +engine: str
        +to_pandas() pandas.DataFrame
        +from_pandas(df, data_cls) BaseQueryCompiler
        +default_to_pandas(pandas_op, *args, **kwargs) Self
        +move_to(target_backend) BaseQueryCompiler
        +move_to_cost(other_qc_type, ...) int
        +stay_cost(...) int
        +move_to_me_cost(...) int
        +copy() BaseQueryCompiler
        +concat(axis, other, **kwargs) BaseQueryCompiler
    }
    
    class PandasQueryCompiler {
        +_modin_frame: PandasDataframe
        +add(other, **kwargs) PandasQueryCompiler
        +sub(other, **kwargs) PandasQueryCompiler
        +sum(axis, **kwargs) PandasQueryCompiler
        +merge(right, **kwargs) PandasQueryCompiler
        +groupby_sum(...) PandasQueryCompiler
        +reindex(axis, labels, **kwargs) PandasQueryCompiler
    }
    
    class NativeQueryCompiler {
        +_pandas_frame: pandas.DataFrame
        +to_pandas() pandas.DataFrame
        +from_pandas(df, data_cls) NativeQueryCompiler
    }
    
    BaseQueryCompiler <|-- PandasQueryCompiler
    BaseQueryCompiler <|-- NativeQueryCompiler
```

`BaseQueryCompiler` defines the abstract interface that all query compilers must implement. It provides over 400 methods covering the full pandas API surface, with most methods defaulting to pandas unless overridden.

**Core Abstract Properties:**
- `storage_format`: The storage format name (e.g., "Pandas", "Native")
- `engine`: The execution engine name (e.g., "Ray", "Dask", "Python")
- `lazy_*` properties: Flags indicating which metadata computations are deferred

**Core Abstract Methods:**
- `to_pandas()`: Convert to pandas DataFrame/Series
- `from_pandas(df, data_cls)`: Create query compiler from pandas
- `finalize()`: Trigger deferred computations
- `execute()`: Wait for all computations without materialization
- `free()`: Clean up resources

Sources: [modin/core/storage_formats/base/query_compiler.py:162-265](), [modin/core/storage_formats/base/query_compiler.py:536-541]()

## PandasQueryCompiler Implementation

```mermaid
graph TB
    subgraph "PandasQueryCompiler Structure"
        PQC["PandasQueryCompiler"]
        MF["_modin_frame<br/>(PandasDataframe)"]
        HINT["_shape_hint<br/>('row', 'column', None)"]
        
        PQC --> MF
        PQC --> HINT
    end
    
    subgraph "DataFrame Algebra Operations"
        BINARY["Binary.register()<br/>add, sub, mul, eq, etc."]
        MAP["Map.register()<br/>apply, fillna, etc."]
        REDUCE["Reduce.register()<br/>sum, mean, etc."]
        TREEREDUCE["TreeReduce.register()<br/>aggregations"]
        FOLD["Fold.register()<br/>cumsum, etc."]
        GROUPBY["GroupByReduce<br/>groupby operations"]
    end
    
    subgraph "Operation Translation"
        USEROP["User Operation<br/>df.add(other)"]
        BINOP["Binary Operation<br/>pandas.DataFrame.add"]
        MODINOP["n_ary_op() on _modin_frame"]
        PARTOP["partition operations"]
        
        USEROP --> BINOP
        BINOP --> MODINOP
        MODINOP --> PARTOP
    end
    
    PQC --> BINARY
    PQC --> MAP
    PQC --> REDUCE
    PQC --> TREEREDUCE
    PQC --> FOLD
    PQC --> GROUPBY
```

`PandasQueryCompiler` is the primary implementation for the pandas storage format. It translates DataFrame operations into DataFrame Algebra operations that are executed by the `PandasDataframe` class.

**Core Components:**

1. **_modin_frame**: The underlying `PandasDataframe` that manages the 2D partition structure
2. **_shape_hint**: Optional hint indicating if this represents a row ("row"), column ("column"), or general DataFrame (None)
3. **Algebra Operations**: Registered functions that define how to execute operations distributedly

**Initialization:**
```python
def __init__(self, modin_frame: PandasDataframe, shape_hint: Optional[str] = None):
    self._modin_frame = modin_frame
    self._shape_hint = shape_hint
```

Sources: [modin/core/storage_formats/pandas/query_compiler.py:278-302](), [modin/core/storage_formats/pandas/query_compiler.py:297-300]()

### DataFrame Algebra Registration

`PandasQueryCompiler` uses a registration pattern to define operations. Each operation is registered with metadata about how to execute it:

```mermaid
graph LR
    REG["Binary.register()"]
    FUNC["pandas.DataFrame.add"]
    INFER["infer_dtypes='try_sample'"]
    METHOD["PandasQueryCompiler.add()"]
    
    REG --> FUNC
    REG --> INFER
    REG --> METHOD
    
    METHOD --> FRAME["_modin_frame.n_ary_op()"]
```

**Binary Operations** (element-wise operations between two DataFrames):
```python
add = Binary.register(pandas.DataFrame.add, infer_dtypes="try_sample")
sub = Binary.register(pandas.DataFrame.sub, infer_dtypes="try_sample")
mul = Binary.register(pandas.DataFrame.mul, infer_dtypes="try_sample")
eq = Binary.register(pandas.DataFrame.eq, infer_dtypes="bool")
```

**Map Operations** (apply function to each partition):
```python
abs = Map.register(pandas.DataFrame.abs, infer_dtypes="copy")
fillna = Map.register(pandas.DataFrame.fillna)
```

**Reduce Operations** (aggregate across an axis):
```python
sum = Reduce.register(pandas.DataFrame.sum)
mean = Reduce.register(pandas.DataFrame.mean)
```

The registration system automatically handles:
- Index/column alignment
- Dtype inference
- Partition-wise function application
- Result assembly

Sources: [modin/core/storage_formats/pandas/query_compiler.py:535-605](), [modin/core/dataframe/algebra:49-56]()

## Operation Translation Flow

```mermaid
sequenceDiagram
    participant User
    participant DF as DataFrame
    participant QC as PandasQueryCompiler
    participant MF as _modin_frame
    participant PM as PartitionManager
    participant Part as Partitions
    
    User->>DF: df.add(other)
    DF->>QC: _query_compiler.add(other._query_compiler)
    Note over QC: Binary.register(pandas.DataFrame.add)
    QC->>MF: _modin_frame.n_ary_op(add_func, [other_frame])
    MF->>PM: map_partitions(add_func)
    PM->>Part: execute add on each partition
    Part-->>PM: result partitions
    PM-->>MF: new partition structure
    MF-->>QC: new PandasDataframe
    QC-->>DF: new PandasQueryCompiler
    DF-->>User: new DataFrame
```

The operation translation follows a consistent pattern:

1. **User API Call**: User invokes operation on DataFrame/Series
2. **Query Compiler Method**: DataFrame delegates to `_query_compiler` method
3. **Algebra Operation**: Query compiler executes registered algebra operation
4. **Frame Operation**: Algebra operation calls `_modin_frame` methods
5. **Partition Operation**: Frame applies function across partitions
6. **Result Assembly**: Partitions are assembled into new frame structure
7. **Return Path**: New query compiler wraps result, returns to user

**Example: Binary Operation (add)**

When executing `df1.add(df2)`:

1. `DataFrame.add()` calls `self._query_compiler.add(other._query_compiler)`
2. `PandasQueryCompiler.add()` invokes `Binary.register(pandas.DataFrame.add)`
3. Binary operation performs:
   - Index/column alignment (outer join by default)
   - Calls `_modin_frame.n_ary_op(add_func, [other_frame])`
   - Function applied to aligned partitions
4. Returns new `PandasQueryCompiler` with result frame

Sources: [modin/pandas/dataframe.py:642-655](), [modin/core/storage_formats/pandas/query_compiler.py:535](), [modin/core/dataframe/algebra/binary.py:1-200]()

## Binary Operations and Aggregations

### Binary Operations

Binary operations handle element-wise operations between two DataFrames or between a DataFrame and a scalar. The `Binary` algebra class manages index alignment and operation application.

**Registration Pattern:**
```python
# In PandasQueryCompiler
add = Binary.register(pandas.DataFrame.add, infer_dtypes="try_sample")
eq = Binary.register(pandas.DataFrame.eq, infer_dtypes="bool")
```

**Key Parameters:**
- `join_type`: How to align indices ("outer", "inner", "left", "right")
- `labels`: How to handle resulting labels ("keep", "replace", "drop")
- `infer_dtypes`: Strategy for inferring result dtypes ("try_sample", "bool", "common_cast")

**Special Cases:**

Series comparison operations have separate registrations to handle the `fill_value` parameter:
```python
series_eq = Binary.register(_series_logical_binop(pandas.Series.eq), infer_dtypes="bool")
series_ge = Binary.register(_series_logical_binop(pandas.Series.ge), infer_dtypes="bool")
```

Sources: [modin/core/storage_formats/pandas/query_compiler.py:535-605](), [modin/core/storage_formats/pandas/query_compiler.py:258-276]()

### Aggregation Operations

Aggregations reduce data along an axis. `PandasQueryCompiler` implements aggregations through various patterns:

**Simple Aggregations** (sum, mean, min, max):
```python
def sum(self, axis, skipna, level, numeric_only, min_count, **kwargs):
    # Delegates to Reduce operation
    return self._modin_frame.reduce(
        axis=axis,
        function=lambda df: df.sum(skipna=skipna, numeric_only=numeric_only, min_count=min_count),
        ...
    )
```

**Complex Aggregations** (corr, cov):
These use specialized builders like `CorrCovBuilder` that coordinate multi-step operations:

```mermaid
graph TB
    CORR["df.corr()"]
    BUILDER["CorrCovBuilder"]
    STEP1["1. Compute means"]
    STEP2["2. Compute deviations"]
    STEP3["3. Compute products"]
    STEP4["4. Sum and normalize"]
    RESULT["Correlation matrix"]
    
    CORR --> BUILDER
    BUILDER --> STEP1
    STEP1 --> STEP2
    STEP2 --> STEP3
    STEP3 --> STEP4
    STEP4 --> RESULT
```

**GroupBy Aggregations:**

GroupBy operations use the `GroupbyReduceImpl` which implements the split-apply-combine pattern:
```python
def groupby_sum(self, by, axis, groupby_kwargs, agg_args, agg_kwargs, **kwargs):
    return GroupbyReduceImpl.build_qc_method(pandas.core.groupby.DataFrameGroupBy.sum)(
        self, by=by, axis=axis, groupby_kwargs=groupby_kwargs, ...
    )
```

Sources: [modin/core/storage_formats/pandas/query_compiler.py:734-747](), [modin/core/storage_formats/pandas/aggregations.py:1-500](), [modin/core/storage_formats/pandas/groupby.py:1-300]()

## Metadata Management

Query compilers manage metadata (index, columns, dtypes) with support for lazy evaluation. This enables performance optimization by deferring expensive computations.

```mermaid
graph TB
    subgraph "Metadata Properties"
        INDEX["index<br/>(pandas.Index)"]
        COLS["columns<br/>(pandas.Index)"]
        DTYPES["dtypes<br/>(pandas.Series)"]
        AXLEN["get_axis_len(axis)<br/>(int)"]
    end
    
    subgraph "Lazy Flags"
        LRI["lazy_row_labels<br/>(bool)"]
        LRC["lazy_row_count<br/>(bool)"]
        LCL["lazy_column_labels<br/>(bool)"]
        LCC["lazy_column_count<br/>(bool)"]
        LCT["lazy_column_types<br/>(bool)"]
    end
    
    subgraph "Storage"
        FRAME["_modin_frame.index"]
        FCOLS["_modin_frame.columns"]
        FDTYPE["_modin_frame.dtypes"]
    end
    
    INDEX -.lazy if true.-> LRI
    INDEX --> FRAME
    COLS -.lazy if true.-> LCL
    COLS --> FCOLS
    DTYPES -.lazy if true.-> LCT
    DTYPES --> FDTYPE
    AXLEN -.lazy if true.-> LRC
    AXLEN -.lazy if true.-> LCC
```

**Property Accessors:**

The query compiler provides properties for accessing metadata:
```python
index: pandas.Index = property(_get_axis(0), _set_axis(0))
columns: pandas.Index = property(_get_axis(1), _set_axis(1))

@property
def dtypes(self) -> pandas.Series:
    return self._modin_frame.dtypes
```

**Lazy Evaluation:**

For `PandasQueryCompiler`, lazy properties delegate to `_modin_frame`:
```python
@property
def lazy_row_labels(self):
    return not self.frame_has_materialized_index

@property
def lazy_column_types(self):
    return not self.frame_has_materialized_dtypes
```

When metadata is lazy, operations avoid triggering computation until necessary. For example, `len(df)` may trigger index materialization if `lazy_row_count` is True.

Sources: [modin/core/storage_formats/pandas/query_compiler.py:304-367](), [modin/core/storage_formats/pandas/query_compiler.py:408-434]()

## Default to Pandas Fallback

When an operation is not implemented distributedly, the query compiler falls back to pandas. This ensures API completeness while allowing incremental implementation of distributed operations.

```mermaid
graph LR
    OP["Operation Call"]
    CHECK{"Implemented?"}
    DIST["Distributed Execution"]
    FALLBACK["default_to_pandas()"]
    TOPD["to_pandas()"]
    PANDOP["pandas operation"]
    FROMPD["from_pandas()"]
    RESULT["Result"]
    
    OP --> CHECK
    CHECK -->|Yes| DIST
    CHECK -->|No| FALLBACK
    DIST --> RESULT
    FALLBACK --> TOPD
    TOPD --> PANDOP
    PANDOP --> FROMPD
    FROMPD --> RESULT
```

**Fallback Implementation:**

```python
def default_to_pandas(self, pandas_op, *args, **kwargs) -> Self:
    """Execute operation by converting to pandas, applying operation, converting back."""
    op_name = getattr(pandas_op, "__name__", str(pandas_op))
    self._maybe_warn_on_default(message=op_name)  # Warning logged
    
    # Convert arguments to pandas
    args = try_cast_to_pandas(args)
    kwargs = try_cast_to_pandas(kwargs)
    
    # Execute on pandas
    result = pandas_op(try_cast_to_pandas(self), *args, **kwargs)
    
    # Convert result back to query compiler
    return self.__wrap_in_qc(result)
```

**Warning Configuration:**

The class-level flag `_should_warn_on_default_to_pandas` controls whether warnings are emitted. This can be configured via `modin.config.ProgressBar`:

```python
@classmethod
def _maybe_warn_on_default(cls, *, message: str = "", reason: str = "") -> None:
    if cls._should_warn_on_default_to_pandas:
        ErrorMessage.default_to_pandas(message=message, reason=reason)
```

**Common Fallback Scenarios:**
1. Operations with unsupported parameters
2. Complex operations not yet optimized for distribution
3. Operations on empty DataFrames (optimization)
4. Operations involving UDFs with complex behavior

Sources: [modin/core/storage_formats/base/query_compiler.py:290-321](), [modin/core/storage_formats/base/query_compiler.py:210-222](), [modin/pandas/base.py:544-626]()

## Backend Cost Calculation Interface

Query compilers provide cost calculation methods to support automatic backend switching. These methods enable the system to make intelligent decisions about when to move data between backends.

```mermaid
graph TB
    subgraph "Cost Methods"
        STC["stay_cost()<br/>Cost of executing here"]
        MTC["move_to_cost()<br/>Cost of moving to target"]
        MTMC["move_to_me_cost()<br/>Cost of receiving from source"]
    end
    
    subgraph "Decision Factors"
        ROWS["Row count<br/>(_max_shape()[0])"]
        MAXSIZE["Max size engine can handle<br/>(_engine_max_size())"]
        OVERHEAD["Per-row overhead<br/>(_OPERATION_PER_ROW_OVERHEAD)"]
        INIT["Initialization overhead<br/>(_OPERATION_INITIALIZATION_OVERHEAD)"]
        THRESH["Transfer threshold<br/>(_transfer_threshold())"]
    end
    
    subgraph "Cost Range"
        ZERO["COST_ZERO = 0"]
        LOW["COST_LOW = 250"]
        MED["COST_MEDIUM = 500"]
        HIGH["COST_HIGH = 750"]
        IMP["COST_IMPOSSIBLE = 1000"]
    end
    
    STC --> ROWS
    STC --> MAXSIZE
    STC --> OVERHEAD
    STC --> INIT
    
    MTC --> ROWS
    MTC --> THRESH
    
    MTMC --> ROWS
    MTMC --> MAXSIZE
```

**Cost Calculation Methods:**

1. **stay_cost**: Cost of executing the operation on the current backend
   ```python
   def stay_cost(self, api_cls_name, operation, arguments) -> Optional[int]:
       return self._stay_cost_rows(
           self._max_shape()[0],
           self._OPERATION_PER_ROW_OVERHEAD,
           self._engine_max_size(),
           self._OPERATION_INITIALIZATION_OVERHEAD,
       )
   ```

2. **move_to_cost**: Cost of transferring data to another backend
   ```python
   def move_to_cost(self, other_qc_type, api_cls_name, operation, arguments) -> Optional[int]:
       if isinstance(self, other_qc_type):
           return QCCoercionCost.COST_ZERO
       if self._transfer_threshold() <= 0:
           return QCCoercionCost.COST_ZERO
       cost = int((QCCoercionCost.COST_IMPOSSIBLE * self._max_shape()[0] 
                   / self._transfer_threshold()))
       return min(cost, QCCoercionCost.COST_IMPOSSIBLE)
   ```

3. **move_to_me_cost**: Cost of receiving data from another backend
   ```python
   @classmethod
   def move_to_me_cost(cls, other_qc, api_cls_name, operation, arguments) -> Optional[int]:
       row_count = other_qc._max_shape()[0]
       return cls._stay_cost_rows(row_count, cls._OPERATION_PER_ROW_OVERHEAD,
                                   cls._engine_max_size(), 
                                   cls._OPERATION_INITIALIZATION_OVERHEAD)
   ```

**Cost Calculation Formula:**
```python
def _stay_cost_rows(cls, rows, per_row_overhead, max_size, op_init_overhead) -> int:
    if rows > max_size:
        return COST_IMPOSSIBLE
    cost_all_rows = rows * per_row_overhead
    normalized_cost = (cost_all_rows / max_size) * COST_IMPOSSIBLE
    total_cost = normalized_cost + op_init_overhead
    return min(int(total_cost), COST_IMPOSSIBLE)
```

These costs are used by `QueryCompilerCaster` to make backend switching decisions. See [Backend Switching and Cost Calculation](#5.2) for details on how these costs are used.

Sources: [modin/core/storage_formats/base/query_compiler.py:324-506](), [modin/core/storage_formats/base/query_compiler.py:116-140](), [modin/core/storage_formats/base/query_compiler.py:376-407]()

## Query Compiler Method Categories

`BaseQueryCompiler` defines over 400 methods organized into functional categories. Here's a breakdown of the major categories:

| Category | Example Methods | Implementation Location |
|----------|----------------|------------------------|
| **Binary Operations** | `add`, `sub`, `mul`, `eq`, `gt`, `lt` | [query_compiler.py:535-605]() |
| **Unary Operations** | `abs`, `sqrt`, `log`, `round` | Map operations |
| **Reductions** | `sum`, `mean`, `min`, `max`, `std`, `var` | Reduce operations |
| **Indexing** | `getitem`, `setitem`, `loc`, `iloc` | [query_compiler.py:2000-2500]() |
| **Joins** | `merge`, `join`, `concat` | [query_compiler.py:657-709]() |
| **Reindexing** | `reindex`, `reset_index`, `set_index` | [query_compiler.py:713-920]() |
| **Sorting** | `sort_values`, `sort_index`, `nlargest`, `nsmallest` | [query_compiler.py:3000-3200]() |
| **GroupBy** | `groupby_sum`, `groupby_mean`, `groupby_agg` | [groupby.py:1-500]() |
| **String Operations** | `str_upper`, `str_contains`, `str_split` | String accessor methods |
| **DateTime Operations** | `dt_year`, `dt_month`, `dt_strftime` | DateTime accessor methods |
| **I/O Operations** | `to_csv`, `to_parquet`, `to_sql` | I/O dispatcher layer |
| **Window Operations** | `rolling_sum`, `expanding_mean` | Window operations |
| **Filling** | `fillna`, `ffill`, `bfill`, `interpolate` | [query_compiler.py:1500-1700]() |
| **Reshaping** | `pivot`, `melt`, `stack`, `unstack` | [query_compiler.py:3500-3800]() |

**Method Naming Conventions:**
- DataFrame methods: `method_name` (e.g., `sum`, `merge`)
- Series-specific methods: `series_method_name` (e.g., `series_eq`, `series_corr`)
- GroupBy methods: `groupby_method_name` (e.g., `groupby_sum`, `groupby_mean`)
- Accessor methods: `accessor_method_name` (e.g., `str_upper`, `dt_year`)

Sources: [modin/core/storage_formats/base/query_compiler.py:1-4000](), [modin/core/storage_formats/pandas/query_compiler.py:1-8000]()

## Relationship with PandasDataframe

The query compiler maintains a tight relationship with `PandasDataframe`, which manages the actual partition structure:

```mermaid
graph TB
    subgraph "PandasQueryCompiler"
        QC["PandasQueryCompiler"]
        MF_REF["_modin_frame"]
    end
    
    subgraph "PandasDataframe"
        PDF["PandasDataframe"]
        PARTS["_partitions<br/>(2D NumPy array)"]
        INDEX["_index_cache<br/>(ModinIndex)"]
        COLS["_columns_cache<br/>(ModinIndex)"]
        DTYPES["_dtypes<br/>(ModinDtypes)"]
    end
    
    subgraph "Operations"
        BINOP["n_ary_op()<br/>Binary operations"]
        MAP["map()<br/>Map operations"]
        REDUCE["reduce()<br/>Reductions"]
        APPLY["apply_full_axis()<br/>Axis operations"]
    end
    
    MF_REF --> PDF
    PDF --> PARTS
    PDF --> INDEX
    PDF --> COLS
    PDF --> DTYPES
    
    QC --> BINOP
    QC --> MAP
    QC --> REDUCE
    QC --> APPLY
    
    BINOP --> PDF
    MAP --> PDF
    REDUCE --> PDF
    APPLY --> PDF
```

**Key Methods Called on _modin_frame:**

1. **n_ary_op**: Operations involving multiple DataFrames
   ```python
   def merge(self, right, **kwargs):
       return MergeImpl.row_axis_merge(self, right, kwargs)
   # Internally calls self._modin_frame.n_ary_op(...)
   ```

2. **map**: Apply function to each partition
   ```python
   def abs(self):
       return self._modin_frame.map(lambda df: df.abs())
   ```

3. **reduce**: Aggregate along axis
   ```python
   def sum(self, axis, **kwargs):
       return self._modin_frame.reduce(
           axis=axis,
           function=lambda df: df.sum(**kwargs)
       )
   ```

4. **apply_full_axis**: Operations requiring full axis visibility
   ```python
   def sort_values(self, by, axis, **kwargs):
       return self._modin_frame.apply_full_axis(
           axis=axis,
           func=lambda df: df.sort_values(by=by, **kwargs)
       )
   ```

**Metadata Synchronization:**

Query compiler metadata properties delegate to the frame:
```python
@property
def index(self) -> pandas.Index:
    return self._modin_frame.index

@index.setter
def index(self, new_index):
    self._modin_frame.index = new_index
```

Sources: [modin/core/storage_formats/pandas/query_compiler.py:297-302](), [modin/core/storage_formats/pandas/query_compiler.py:408-428](), [modin/core/dataframe/pandas/dataframe/dataframe.py:1-3000]()

## NativeQueryCompiler

`NativeQueryCompiler` is a lightweight implementation that directly wraps a pandas DataFrame without partitioning. It's used for small datasets where distributed execution overhead outweighs benefits.

```mermaid
graph LR
    subgraph "NativeQueryCompiler"
        NQC["NativeQueryCompiler"]
        PDF_REF["_pandas_frame<br/>(pandas.DataFrame)"]
    end
    
    subgraph "Direct Pandas Operations"
        TOPD["to_pandas()<br/>returns _pandas_frame"]
        FROMPD["from_pandas()<br/>stores pandas.DataFrame"]
        OPS["All operations<br/>execute directly on pandas"]
    end
    
    NQC --> PDF_REF
    NQC --> TOPD
    NQC --> FROMPD
    NQC --> OPS
```

**Key Characteristics:**

1. **No Partitioning**: Stores entire DataFrame in memory as single pandas object
2. **Direct Execution**: Operations execute directly on pandas without translation
3. **Small Data Optimization**: Used when data fits comfortably in memory
4. **Fallback Path**: Can be used as fallback for failed distributed operations

**Implementation Pattern:**
```python
class NativeQueryCompiler(BaseQueryCompiler):
    def __init__(self, pandas_frame: pandas.DataFrame):
        self._pandas_frame = pandas_frame
    
    def to_pandas(self) -> pandas.DataFrame:
        return self._pandas_frame
    
    @classmethod
    def from_pandas(cls, df: pandas.DataFrame, data_cls):
        return cls(df.copy())
    
    def add(self, other, **kwargs):
        result = self._pandas_frame.add(other.to_pandas(), **kwargs)
        return self.__constructor__(result)
```

**When NativeQueryCompiler is Used:**
- Data smaller than threshold (typically < 1MB)
- Operations on result of `default_to_pandas()`
- Explicit user request via `modin.config.Engine.put("native")`
- Automatic switching based on cost calculations

Sources: [modin/core/storage_formats/native/query_compiler.py:1-200]() (implied), architecture diagrams

## Query Compiler Construction Patterns

Query compilers are created through several patterns:

**1. From Pandas:**
```python
qc = PandasQueryCompiler.from_pandas(pandas_df, PandasDataframe)
```

**2. From Existing Frame:**
```python
def copy(self):
    return self.__constructor__(self._modin_frame.copy(), self._shape_hint)
```

**3. From Operation Result:**
```python
def add(self, other, **kwargs):
    new_frame = self._modin_frame.n_ary_op(add_func, [other._modin_frame])
    return self.__constructor__(new_frame)
```

**4. From I/O:**
```python
# In read_csv dispatcher
partitions = parallel_read_csv(...)
frame = PandasDataframe(partitions, index, columns, dtypes)
qc = PandasQueryCompiler(frame)
```

**Constructor Pattern:**

Query compilers use `__constructor__` property for type preservation:
```python
@cached_property
def __constructor__(self) -> type[Self]:
    return type(self)

# Usage in methods
def operation(self):
    result_frame = ...
    return self.__constructor__(result_frame)  # Returns same type as self
```

This pattern ensures subclasses of `PandasQueryCompiler` properly propagate their type through operation chains.

Sources: [modin/core/storage_formats/pandas/query_compiler.py:385-391](), [modin/core/storage_formats/pandas/query_compiler.py:465-502]()

---

# Page: Query Compiler Architecture

# Query Compiler Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modin/core/storage_formats/base/query_compiler.py](modin/core/storage_formats/base/query_compiler.py)
- [modin/core/storage_formats/pandas/query_compiler.py](modin/core/storage_formats/pandas/query_compiler.py)
- [modin/pandas/base.py](modin/pandas/base.py)
- [modin/pandas/dataframe.py](modin/pandas/dataframe.py)
- [modin/pandas/groupby.py](modin/pandas/groupby.py)
- [modin/pandas/series.py](modin/pandas/series.py)

</details>



## Purpose and Scope

The Query Compiler layer serves as the critical abstraction between Modin's user-facing pandas API and its distributed execution engine. It translates high-level DataFrame/Series operations into efficient distributed execution plans that can be executed across partitioned data. This document explains the Query Compiler's architecture, its interface contract, and how operations flow through this layer.

For information about:
- Concrete implementations (PandasQueryCompiler, NativeQueryCompiler), see [PandasQueryCompiler and NativeQueryCompiler](#3.2)
- Binary operations and aggregations implementation details, see [Binary Operations and Aggregations](#3.3)
- Partition-level execution, see [PandasDataframe and Partition Structure](#4.1)

---

## Architectural Role

The Query Compiler sits between the API layer and the execution layer, providing a clean separation of concerns:

```mermaid
graph TB
    subgraph "API Layer"
        DF["DataFrame / Series<br/>(modin.pandas)"]
    end
    
    subgraph "Query Compiler Layer"
        BQC["BaseQueryCompiler<br/>(Abstract Interface)"]
        PQC["PandasQueryCompiler<br/>(Pandas Storage)"]
        NQC["NativeQueryCompiler<br/>(Small Data)"]
    end
    
    subgraph "Execution Layer"
        MF["_modin_frame<br/>(PandasDataframe)"]
        PM["PartitionManager"]
        PART["Partitions"]
    end
    
    DF -->|"delegates operations"| BQC
    BQC -.implements.-> PQC
    BQC -.implements.-> NQC
    PQC -->|"holds reference"| MF
    MF --> PM
    PM --> PART
    
    DF -->|"_query_compiler property"| PQC
```

**Sources:** [modin/pandas/base.py:210-223](), [modin/core/storage_formats/base/query_compiler.py:162-196](), [modin/core/storage_formats/pandas/query_compiler.py:278-300]()

---

## BaseQueryCompiler Interface

`BaseQueryCompiler` defines the abstract contract that all query compiler implementations must satisfy. It provides a pandas-compatible API at the query compiler level.

### Core Properties

| Property | Type | Description |
|----------|------|-------------|
| `_modin_frame` | PandasDataframe | The underlying distributed dataframe holding partitioned data |
| `_shape_hint` | Optional[str] | Shape hint: "row", "column", or None for optimization |
| `storage_format` | str | Storage format identifier (e.g., "pandas") |
| `engine` | str | Execution engine identifier (e.g., "ray", "dask") |

**Sources:** [modin/core/storage_formats/base/query_compiler.py:196-207](), [modin/core/storage_formats/pandas/query_compiler.py:294-302]()

### Lazy Evaluation Flags

The Query Compiler exposes flags indicating whether metadata computations are deferred:

```mermaid
graph LR
    subgraph "Lazy Evaluation Properties"
        LRL["lazy_row_labels<br/>(index computation)"]
        LRC["lazy_row_count<br/>(len(df) computation)"]
        LCT["lazy_column_types<br/>(dtypes computation)"]
        LCL["lazy_column_labels<br/>(columns computation)"]
        LCC["lazy_column_count<br/>(column width)"]
    end
    
    subgraph "Usage"
        API["API Layer<br/>(DataFrame/Series)"]
        API -->|"checks before<br/>materializing"| LRL
        API -->|"checks before<br/>materializing"| LRC
        API -->|"checks before<br/>materializing"| LCT
    end
```

**Sources:** [modin/core/storage_formats/base/query_compiler.py:536-541](), [modin/core/storage_formats/pandas/query_compiler.py:304-367]()

These flags allow the frontend to avoid unnecessary execution. For example:
- `lazy_row_labels = True` means `df.index` triggers computation
- `lazy_row_count = True` means `len(df)` triggers computation

**Sources:** [modin/core/storage_formats/pandas/query_compiler.py:304-328]()

---

## The _modin_frame Relationship

Every query compiler holds a reference to a `_modin_frame` object, which represents the distributed dataframe at the partition level.

```mermaid
graph TB
    subgraph "Query Compiler Layer"
        QC["PandasQueryCompiler"]
        QC_MF["_modin_frame: PandasDataframe"]
        QC_SH["_shape_hint: Optional[str]"]
    end
    
    subgraph "PandasDataframe Structure"
        PDF["PandasDataframe"]
        PARTS["_partitions: ndarray"]
        INDEX["_index_cache: ModinIndex"]
        COLS["_columns_cache: ModinIndex"]
        DTYPES["_dtypes: ModinDtypes"]
    end
    
    QC --> QC_MF
    QC --> QC_SH
    QC_MF -.is a.-> PDF
    PDF --> PARTS
    PDF --> INDEX
    PDF --> COLS
    PDF --> DTYPES
```

**Key Methods for Frame Interaction:**

| Method | Purpose |
|--------|---------|
| `self._modin_frame.map(func)` | Apply function to each partition |
| `self._modin_frame.reduce(axis, func)` | Reduce along an axis |
| `self._modin_frame.apply_full_axis(axis, func)` | Apply to full axis spans |
| `self._modin_frame.concat(axis, other_frames)` | Concatenate frames |

**Sources:** [modin/core/storage_formats/pandas/query_compiler.py:294-300](), [modin/pandas/base.py:222]()

---

## Operation Translation Pattern

The Query Compiler translates high-level operations into distributed execution plans. Here's the typical flow:

```mermaid
sequenceDiagram
    participant User
    participant DataFrame
    participant QC as QueryCompiler
    participant MF as _modin_frame
    participant Algebra as DataFrame Algebra
    participant PM as PartitionManager
    
    User->>DataFrame: df.sum()
    DataFrame->>QC: self._query_compiler.sum()
    QC->>Algebra: Reduce.register(sum_func)
    Algebra->>MF: apply_reduce(axis, func)
    MF->>PM: map_partitions(sum_func)
    PM->>PM: execute on partitions
    PM-->>MF: partial results
    MF->>MF: tree_reduce to combine
    MF-->>QC: new PandasDataframe
    QC-->>DataFrame: new QueryCompiler
    DataFrame-->>User: new DataFrame
```

**Sources:** [modin/core/storage_formats/pandas/query_compiler.py:535-565](), [modin/pandas/base.py:485-542]()

### DataFrame Algebra Pattern

Operations are implemented using the DataFrame Algebra pattern, which provides reusable operation templates:

**Binary Operations:**
```python
# Example from PandasQueryCompiler
add = Binary.register(pandas.DataFrame.add, infer_dtypes="try_sample")
eq = Binary.register(pandas.DataFrame.eq, infer_dtypes="bool")
```

**Reduction Operations:**
```python
# Example pattern (not actual code)
sum = Reduce.register(pandas.DataFrame.sum)
mean = Reduce.register(pandas.DataFrame.mean)
```

**Sources:** [modin/core/storage_formats/pandas/query_compiler.py:535-584]()

---

## Metadata Management

Query Compilers expose metadata through properties that delegate to the `_modin_frame`:

### Index and Columns

```mermaid
graph LR
    subgraph "Query Compiler Properties"
        QC_INDEX["index property"]
        QC_COLUMNS["columns property"]
    end
    
    subgraph "PandasDataframe Caches"
        MF_INDEX["_index_cache<br/>(ModinIndex)"]
        MF_COLS["_columns_cache<br/>(ModinIndex)"]
    end
    
    subgraph "Actual Data"
        PARTITIONS["Partition Blocks"]
    end
    
    QC_INDEX -->|"delegates to"| MF_INDEX
    QC_COLUMNS -->|"delegates to"| MF_COLS
    MF_INDEX -.lazy compute from.-> PARTITIONS
    MF_COLS -.lazy compute from.-> PARTITIONS
```

**Index Property Implementation:**
- Getter: `_get_axis(0)` returns `self._modin_frame.index`
- Setter: `_set_axis(0)` assigns to `self._modin_frame.index`

**Sources:** [modin/core/storage_formats/pandas/query_compiler.py:408-409](), [modin/core/storage_formats/pandas/query_compiler.py:91-133]()

### Dtypes

The `dtypes` property returns column data types:

```python
# From PandasQueryCompiler
@property
def dtypes(self) -> pandas.Series:
    return self._modin_frame.dtypes
```

This delegates to the `ModinDtypes` object in `_modin_frame`, which may compute types lazily.

**Sources:** [modin/core/storage_formats/pandas/query_compiler.py:429-434]()

---

## Key Query Compiler Methods

### Construction and Conversion

| Method | Description |
|--------|-------------|
| `__init__(modin_frame, shape_hint)` | Initialize with a PandasDataframe |
| `from_pandas(df, data_cls)` | Class method to build from pandas DataFrame |
| `to_pandas()` | Convert to pandas DataFrame (may trigger computation) |
| `copy()` | Create a copy of the query compiler |

**Sources:** [modin/core/storage_formats/pandas/query_compiler.py:297-300](), [modin/core/storage_formats/pandas/query_compiler.py:382-387](), [modin/core/storage_formats/pandas/query_compiler.py:465-466]()

### Execution Control

```python
def finalize(self):
    """Finalize deferred operations."""
    self._modin_frame.finalize()

def execute(self):
    """Wait for all computations without materializing."""
    self.finalize()
    self._modin_frame.wait_computations()
```

**Sources:** [modin/core/storage_formats/pandas/query_compiler.py:375-380]()

---

## Default to Pandas Pattern

When an operation is not implemented distributedly, Query Compilers fall back to pandas:

```mermaid
graph TB
    START["Operation Called"]
    CHECK{"Operation<br/>Implemented?"}
    DIST["Execute Distributed"]
    DEFAULT["default_to_pandas()"]
    CONVERT["to_pandas()"]
    EXEC["Execute on Pandas"]
    WRAP["from_pandas()"]
    RESULT["Return Result"]
    
    START --> CHECK
    CHECK -->|Yes| DIST
    CHECK -->|No| DEFAULT
    DEFAULT --> CONVERT
    CONVERT --> EXEC
    EXEC --> WRAP
    WRAP --> RESULT
    DIST --> RESULT
```

The `default_to_pandas` method handles this fallback:

```python
def default_to_pandas(self, pandas_op, *args, **kwargs):
    """Fallback to pandas for the passed function."""
    # Convert args/kwargs to pandas
    result = pandas_op(try_cast_to_pandas(self), *args, **kwargs)
    # Wrap result back in query compiler
    return self.__wrap_in_qc(result)
```

**Sources:** [modin/core/storage_formats/base/query_compiler.py:290-321]()

---

## Backend Switching and Cost Calculation

Query Compilers support backend switching through cost-based analysis:

### Cost Methods

| Method | Purpose |
|--------|---------|
| `stay_cost(api_cls_name, operation, arguments)` | Cost of executing operation on current backend |
| `move_to_cost(other_qc_type, ...)` | Cost of transferring data to another backend |
| `move_to_me_cost(other_qc, ...)` | Class method: cost of receiving data from another QC |

**Cost Calculation Pattern:**
```python
# Simplified from BaseQueryCompiler
def stay_cost(self, api_cls_name, operation, arguments):
    return self._stay_cost_rows(
        self._max_shape()[0],  # Number of rows
        self._OPERATION_PER_ROW_OVERHEAD,
        self.__class__._engine_max_size(),
        self._OPERATION_INITIALIZATION_OVERHEAD,
    )
```

**Sources:** [modin/core/storage_formats/base/query_compiler.py:409-455](), [modin/core/storage_formats/base/query_compiler.py:323-373]()

---

## Operation Categories

Query Compilers implement several categories of operations:

```mermaid
graph TB
    subgraph "Operation Categories"
        BIN["Binary Operations<br/>add, sub, mul, div, eq, gt, ..."]
        AGG["Aggregations<br/>sum, mean, std, min, max, ..."]
        GB["GroupBy Operations<br/>groupby_sum, groupby_mean, ..."]
        IDX["Indexing Operations<br/>getitem, setitem, loc, iloc"]
        META["Metadata Operations<br/>add_prefix, add_suffix, reindex"]
        JOIN["Join/Concat Operations<br/>merge, join, concat"]
    end
    
    QC["BaseQueryCompiler<br/>Abstract Interface"]
    
    QC --> BIN
    QC --> AGG
    QC --> GB
    QC --> IDX
    QC --> META
    QC --> JOIN
```

**Example Implementations:**

**Binary Operations (registered via DataFrame Algebra):**
```python
add = Binary.register(pandas.DataFrame.add, infer_dtypes="try_sample")
eq = Binary.register(pandas.DataFrame.eq, infer_dtypes="bool")
```

**Metadata Operations:**
```python
def add_prefix(self, prefix, axis=1):
    return self.__constructor__(
        self._modin_frame.rename(new_col_labels=lambda x: f"{prefix}{x}")
    )
```

**Sources:** [modin/core/storage_formats/pandas/query_compiler.py:535-576](), [modin/core/storage_formats/pandas/query_compiler.py:439-457]()

---

## Query Compiler Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created
    Created --> Operating: from_pandas() or from DataFrame
    Operating --> Operating: Operations create new QC instances
    Operating --> Executing: finalize() / execute()
    Executing --> Materialized: to_pandas()
    Operating --> Materialized: to_pandas()
    Materialized --> [*]
    Operating --> Freed: free()
    Freed --> [*]
    
    note right of Created
        Query compilers are typically
        created with a PandasDataframe
    end note
    
    note right of Operating
        Most operations return new
        QueryCompiler instances
        (immutable pattern)
    end note
```

**Key Lifecycle Methods:**

1. **Creation:**
   - `from_pandas(df, data_cls)` - Build from pandas DataFrame
   - `from_arrow(at, data_cls)` - Build from Arrow table
   - Direct construction with `__init__(modin_frame, shape_hint)`

2. **Operation:**
   - Operations typically return new QueryCompiler instances
   - Original query compiler remains unchanged (immutable pattern)

3. **Execution:**
   - `finalize()` - Trigger deferred operations
   - `execute()` - Wait for computations

4. **Materialization:**
   - `to_pandas()` - Convert to pandas DataFrame
   - `to_numpy()` - Convert to NumPy array

5. **Cleanup:**
   - `free()` - Release resources

**Sources:** [modin/core/storage_formats/pandas/query_compiler.py:385-404](), [modin/core/storage_formats/base/query_compiler.py:699-722]()

---

## Summary

The Query Compiler architecture provides:

1. **Abstraction Layer**: Clean separation between API and execution
2. **Operation Translation**: Converts pandas operations to distributed plans
3. **Metadata Management**: Lazy and efficient handling of index/columns/dtypes
4. **Backend Agnostic**: Interface works across Ray, Dask, Unidist, Python engines
5. **Fallback Support**: Graceful degradation to pandas for unimplemented operations
6. **Cost-Based Switching**: Intelligent backend selection based on operation costs

The `BaseQueryCompiler` defines the contract, `PandasQueryCompiler` provides the main implementation for pandas storage format, and the `_modin_frame` relationship connects to the partition-level execution layer.

**Sources:** [modin/core/storage_formats/base/query_compiler.py:162-196](), [modin/core/storage_formats/pandas/query_compiler.py:278-300]()

---

# Page: PandasQueryCompiler and NativeQueryCompiler

# PandasQueryCompiler and NativeQueryCompiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modin/core/dataframe/algebra/binary.py](modin/core/dataframe/algebra/binary.py)
- [modin/core/storage_formats/base/query_compiler.py](modin/core/storage_formats/base/query_compiler.py)
- [modin/core/storage_formats/pandas/aggregations.py](modin/core/storage_formats/pandas/aggregations.py)
- [modin/core/storage_formats/pandas/merge.py](modin/core/storage_formats/pandas/merge.py)
- [modin/core/storage_formats/pandas/native_query_compiler.py](modin/core/storage_formats/pandas/native_query_compiler.py)
- [modin/core/storage_formats/pandas/query_compiler.py](modin/core/storage_formats/pandas/query_compiler.py)
- [modin/pandas/base.py](modin/pandas/base.py)
- [modin/pandas/dataframe.py](modin/pandas/dataframe.py)
- [modin/pandas/groupby.py](modin/pandas/groupby.py)
- [modin/pandas/series.py](modin/pandas/series.py)
- [modin/tests/core/storage_formats/pandas/test_internals.py](modin/tests/core/storage_formats/pandas/test_internals.py)
- [modin/tests/pandas/dataframe/test_binary.py](modin/tests/pandas/dataframe/test_binary.py)
- [modin/tests/pandas/dataframe/test_default.py](modin/tests/pandas/dataframe/test_default.py)
- [modin/tests/pandas/dataframe/test_indexing.py](modin/tests/pandas/dataframe/test_indexing.py)
- [modin/tests/pandas/dataframe/test_join_sort.py](modin/tests/pandas/dataframe/test_join_sort.py)
- [modin/tests/pandas/dataframe/test_map_metadata.py](modin/tests/pandas/dataframe/test_map_metadata.py)
- [modin/tests/pandas/native_df_interoperability/test_indexing.py](modin/tests/pandas/native_df_interoperability/test_indexing.py)
- [modin/tests/pandas/test_series.py](modin/tests/pandas/test_series.py)

</details>



This document describes the two concrete implementations of the Query Compiler abstraction in Modin: `PandasQueryCompiler` for distributed execution and `NativeQueryCompiler` for small data fallback. These classes translate user-facing pandas API calls into executable operations on their respective storage formats. For an overview of the Query Compiler Layer architecture, see [Query Compiler Architecture](#3.1). For information about binary operations and aggregations, see [Binary Operations and Aggregations](#3.3).

## Query Compiler Implementations Overview

Modin provides two query compiler implementations that handle different execution strategies:

| Query Compiler | Storage Format | Engine | Use Case | Optimization Strategy |
|---------------|----------------|--------|----------|----------------------|
| `PandasQueryCompiler` | `PandasDataframe` (distributed partitions) | Ray/Dask/Unidist/Python | Large datasets | Distributed parallel execution |
| `NativeQueryCompiler` | `pandas.DataFrame` (single in-memory object) | Native | Small datasets, empty frames | Minimal overhead, direct pandas calls |

Sources: [modin/core/storage_formats/pandas/query_compiler.py:279-302](), [modin/core/storage_formats/pandas/native_query_compiler.py:93-128]()

## Class Hierarchy

```mermaid
classDiagram
    class BaseQueryCompiler {
        <<abstract>>
        +storage_format* str
        +engine* str
        +lazy_row_labels bool
        +lazy_column_labels bool
        +_modin_frame
        +default_to_pandas(pandas_op, args, kwargs)
        +move_to_cost(other_qc_type, operation, arguments)
        +stay_cost(operation, arguments)
        +to_pandas()
        +execute()
        +copy()
    }
    
    class PandasQueryCompiler {
        -_modin_frame: PandasDataframe
        -_shape_hint: Optional[str]
        +storage_format "Pandas"
        +engine "Ray/Dask/Unidist/Python"
        +add()
        +merge()
        +groupby_*()
        +concat()
        +map()
        +Binary.register()
        +Map.register()
        +TreeReduce.register()
    }
    
    class NativeQueryCompiler {
        -_modin_frame: pandas.DataFrame
        -_should_warn_on_default_to_pandas False
        +storage_format "Native"
        +engine "Native"
        +_OPERATION_INITIALIZATION_OVERHEAD 0
        +_OPERATION_PER_ROW_OVERHEAD 0
        +frame_has_materialized_dtypes True
        +frame_has_index_cache True
    }
    
    class PandasDataframe {
        -_partitions: np.ndarray
        -_index_cache: ModinIndex
        -_columns_cache: ModinIndex
        -_dtypes: ModinDtypes
        +to_pandas()
        +map()
        +concat()
        +groupby_reduce()
    }
    
    class pandas_DataFrame {
        <<pandas>>
    }
    
    BaseQueryCompiler <|-- PandasQueryCompiler
    BaseQueryCompiler <|-- NativeQueryCompiler
    PandasQueryCompiler o-- PandasDataframe
    NativeQueryCompiler o-- pandas_DataFrame
```

**Diagram: Query Compiler Class Hierarchy**

This diagram shows the inheritance structure and composition relationships between query compiler implementations and their underlying storage formats.

Sources: [modin/core/storage_formats/base/query_compiler.py:162-194](), [modin/core/storage_formats/pandas/query_compiler.py:278-302](), [modin/core/storage_formats/pandas/native_query_compiler.py:92-128]()

## PandasQueryCompiler: Distributed Execution

### Architecture and Responsibilities

`PandasQueryCompiler` is the primary query compiler for distributed execution. It translates pandas-compatible operations into DataFrame Algebra operations that execute on a `PandasDataframe` with distributed partitions.

**Key Components:**

- **`_modin_frame`**: A `PandasDataframe` instance managing 2D partition arrays
- **`_shape_hint`**: Optional hint indicating if the frame is a row or column ("row", "column", or None)
- **Algebra Operators**: Uses `Binary`, `Map`, `Reduce`, `TreeReduce`, `Fold`, and `GroupByReduce` operators

Sources: [modin/core/storage_formats/pandas/query_compiler.py:279-302]()

### Operation Translation Architecture

```mermaid
graph TB
    subgraph "User API Layer"
        USER["df.sum()"]
    end
    
    subgraph "PandasQueryCompiler"
        QC["PandasQueryCompiler"]
        
        subgraph "Operation Categories"
            BIN["Binary Operations<br/>add, sub, mul, eq, etc.<br/>Binary.register()"]
            MAP["Map Operations<br/>abs, round, fillna<br/>Map.register()"]
            RED["Reduce Operations<br/>sum, mean, std<br/>TreeReduce.register()"]
            GB["GroupBy Operations<br/>groupby_sum, groupby_mean<br/>GroupbyReduceImpl"]
            MERGE["Merge Operations<br/>merge, join<br/>MergeImpl"]
        end
    end
    
    subgraph "DataFrame Algebra Layer"
        ALG["Algebra Operators"]
        BIN_OP["Binary<br/>align + apply"]
        MAP_OP["Map<br/>partition-wise"]
        RED_OP["TreeReduce<br/>map + reduce"]
        GB_OP["GroupByReduce<br/>map-reduce pattern"]
    end
    
    subgraph "PandasDataframe"
        PDF["PandasDataframe"]
        PARTS["_partitions: np.ndarray"]
        PM["PandasDataframePartitionManager"]
        
        subgraph "Partition Operations"
            MAP_PART["map_partitions()"]
            AXIS_PART["map_axis_partitions()"]
            BROAD["broadcast_apply()"]
            GB_RED["groupby_reduce()"]
        end
    end
    
    subgraph "Execution Engines"
        RAY["Ray"]
        DASK["Dask"]
        UNIDIST["Unidist"]
        PYTHON["Python"]
    end
    
    USER --> QC
    QC --> BIN
    QC --> MAP
    QC --> RED
    QC --> GB
    QC --> MERGE
    
    BIN --> BIN_OP
    MAP --> MAP_OP
    RED --> RED_OP
    GB --> GB_OP
    
    BIN_OP --> ALG
    MAP_OP --> ALG
    RED_OP --> ALG
    GB_OP --> ALG
    
    ALG --> PDF
    PDF --> PARTS
    PDF --> PM
    
    PM --> MAP_PART
    PM --> AXIS_PART
    PM --> BROAD
    PM --> GB_RED
    
    MAP_PART --> RAY
    MAP_PART --> DASK
    MAP_PART --> UNIDIST
    MAP_PART --> PYTHON
```

**Diagram: PandasQueryCompiler Operation Translation Pipeline**

This diagram illustrates how user operations flow through the query compiler to distributed execution.

Sources: [modin/core/storage_formats/pandas/query_compiler.py:535-625](), [modin/core/dataframe/algebra/binary.py:1-280](), [modin/core/dataframe/algebra/map.py]()

### Binary Operations

Binary operations (arithmetic, comparison, logical) are registered using the `Binary.register()` pattern, which handles alignment, broadcasting, and dtype inference:

```mermaid
graph LR
    subgraph "Binary Operation Registration"
        REG["Binary.register(pandas.DataFrame.add)"]
        
        subgraph "Configuration"
            DTYPE["infer_dtypes='try_sample'"]
            JOIN["join_type='outer'"]
            LABELS["labels='keep'"]
        end
    end
    
    subgraph "Execution Flow"
        ALIGN["1. Align Indices<br/>outer/inner/left/right join"]
        INFER["2. Infer Result Dtypes<br/>common_cast/try_sample/bool"]
        APPLY["3. Apply Operation<br/>partition-wise"]
        BUILD["4. Build Result Frame<br/>new dtypes, new shape"]
    end
    
    subgraph "Dtype Inference Methods"
        COMMON["common_cast:<br/>find_common_type()"]
        SAMPLE["try_sample:<br/>execute on 1-row sample"]
        BOOL["bool:<br/>force boolean dtype"]
    end
    
    REG --> DTYPE
    REG --> JOIN
    REG --> LABELS
    
    REG --> ALIGN
    ALIGN --> INFER
    INFER --> APPLY
    APPLY --> BUILD
    
    INFER --> COMMON
    INFER --> SAMPLE
    INFER --> BOOL
```

**Diagram: Binary Operation Registration and Execution**

Sources: [modin/core/storage_formats/pandas/query_compiler.py:535-625](), [modin/core/dataframe/algebra/binary.py:35-280]()

**Example Registrations:**

```python
# From query_compiler.py
add = Binary.register(pandas.DataFrame.add, infer_dtypes="try_sample")
eq = Binary.register(pandas.DataFrame.eq, infer_dtypes="bool")
combine = Binary.register(pandas.DataFrame.combine, infer_dtypes="common_cast")
```

**Dtype Inference Strategies:**

| Strategy | Description | Use Case |
|----------|-------------|----------|
| `"common_cast"` | Uses `pandas.core.dtypes.cast.find_common_type()` | Safe fallback, guaranteed to work |
| `"try_sample"` | Executes operation on 1-row sample | More accurate, faster for simple ops |
| `"bool"` | Forces boolean result dtype | Comparison/logical operations |

Sources: [modin/core/storage_formats/pandas/query_compiler.py:535-625](), [modin/core/dataframe/algebra/binary.py:225-280]()

### Aggregation Operations

Aggregations use `TreeReduce` for efficient parallel computation with a map-reduce pattern:

```mermaid
graph TB
    subgraph "User API"
        CALL["df.sum(axis=0)"]
    end
    
    subgraph "PandasQueryCompiler"
        SUM_METHOD["sum(axis, skipna, numeric_only, ...)"]
        TREE["TreeReduce.register(map_func, reduce_func)"]
    end
    
    subgraph "Map Phase - Partition Level"
        MAP_FUNC["map_func: pandas.DataFrame.sum<br/>Execute on each partition"]
        PART1["Partition[0,0]<br/>partial_sum_1"]
        PART2["Partition[0,1]<br/>partial_sum_2"]
        PART3["Partition[1,0]<br/>partial_sum_3"]
        PART4["Partition[1,1]<br/>partial_sum_4"]
    end
    
    subgraph "Reduce Phase - Tree Aggregation"
        RED_FUNC["reduce_func: pandas.concat + sum<br/>Combine partial results"]
        LEVEL1A["sum(part1, part2)"]
        LEVEL1B["sum(part3, part4)"]
        FINAL["sum(level1a, level1b)"]
    end
    
    subgraph "Result"
        SERIES["pandas.Series<br/>Final aggregation"]
    end
    
    CALL --> SUM_METHOD
    SUM_METHOD --> TREE
    
    TREE --> MAP_FUNC
    MAP_FUNC --> PART1
    MAP_FUNC --> PART2
    MAP_FUNC --> PART3
    MAP_FUNC --> PART4
    
    PART1 --> LEVEL1A
    PART2 --> LEVEL1A
    PART3 --> LEVEL1B
    PART4 --> LEVEL1B
    
    LEVEL1A --> RED_FUNC
    LEVEL1B --> RED_FUNC
    RED_FUNC --> FINAL
    
    FINAL --> SERIES
```

**Diagram: TreeReduce Aggregation Execution Pattern**

Sources: [modin/core/storage_formats/pandas/query_compiler.py:1800-2100](), [modin/core/dataframe/algebra/tree_reduce.py]()

### GroupBy Operations

GroupBy operations use specialized implementations via `GroupbyReduceImpl`:

**Implementation Methods:**

| Method | Description | Pattern |
|--------|-------------|---------|
| `groupby_sum()` | Sum by groups | Map-reduce with partial aggregations |
| `groupby_mean()` | Mean by groups | Two-pass: sum and count, then divide |
| `groupby_agg()` | Multiple aggregations | Parallel execution per function |
| `groupby_apply()` | UDF application | Full shuffle or default to pandas |

Sources: [modin/core/storage_formats/pandas/query_compiler.py:3500-4000](), [modin/core/storage_formats/pandas/groupby.py:1-500]()

### Lazy Metadata Management

`PandasQueryCompiler` exposes lazy metadata properties that defer computation:

```python
# From query_compiler.py:305-367
@property
def lazy_row_labels(self):
    """Whether the row labels are computed lazily."""
    return not self.frame_has_materialized_index

@property
def lazy_column_types(self):
    """Whether the dtypes are computed lazily."""
    return not self.frame_has_materialized_dtypes
```

**Metadata Caching:**

- **Index/Columns**: Stored as `ModinIndex` with lazy materialization
- **Dtypes**: Stored as `ModinDtypes` or `DtypesDescriptor` with partial knowledge
- **Shape**: Row/column lengths cached after first access

Sources: [modin/core/storage_formats/pandas/query_compiler.py:305-367]()

## NativeQueryCompiler: Direct Pandas Execution

### Purpose and Design

`NativeQueryCompiler` is optimized for small datasets and empty DataFrames by executing operations directly on pandas with minimal overhead.

**Key Design Principles:**

1. **Zero Partitioning Overhead**: Data stored as single `pandas.DataFrame`
2. **Direct Execution**: All operations delegate to pandas immediately
3. **No Warning Spam**: `_should_warn_on_default_to_pandas = False`
4. **Shallow Copies**: Configurable via `NativePandasDeepCopy` for performance

Sources: [modin/core/storage_formats/pandas/native_query_compiler.py:93-128]()

### Architecture

```mermaid
graph TB
    subgraph "User API"
        USER["df.sum()"]
    end
    
    subgraph "NativeQueryCompiler"
        NQC["NativeQueryCompiler"]
        FRAME["_modin_frame: pandas.DataFrame"]
        
        subgraph "Properties"
            STORAGE["storage_format = 'Native'"]
            ENGINE["engine = 'Native'"]
            NO_WARN["_should_warn_on_default_to_pandas = False"]
            MAT_DTYPES["frame_has_materialized_dtypes = True"]
            MAT_INDEX["frame_has_index_cache = True"]
        end
        
        subgraph "Metadata Access"
            INDEX["index property<br/>_modin_frame.index"]
            COLS["columns property<br/>_modin_frame.columns"]
            DTYPES["dtypes property<br/>_modin_frame.dtypes"]
        end
    end
    
    subgraph "Operation Execution"
        DEFAULT["default_to_pandas()<br/>No conversion needed"]
        DIRECT["Direct pandas call"]
        PANDAS["pandas.DataFrame.sum()"]
        RESULT["pandas result"]
        WRAP["Wrap in new NativeQueryCompiler"]
    end
    
    USER --> NQC
    NQC --> FRAME
    NQC --> STORAGE
    NQC --> ENGINE
    NQC --> NO_WARN
    NQC --> MAT_DTYPES
    NQC --> MAT_INDEX
    
    NQC --> INDEX
    NQC --> COLS
    NQC --> DTYPES
    
    INDEX --> FRAME
    COLS --> FRAME
    DTYPES --> FRAME
    
    NQC --> DEFAULT
    DEFAULT --> DIRECT
    DIRECT --> PANDAS
    PANDAS --> RESULT
    RESULT --> WRAP
```

**Diagram: NativeQueryCompiler Direct Execution Architecture**

Sources: [modin/core/storage_formats/pandas/native_query_compiler.py:93-247]()

### Configuration and Thresholds

`NativeQueryCompiler` is automatically selected based on data size thresholds:

```python
# Configuration variables
NativePandasMaxRows = 1000  # Max rows for native execution
NativePandasTransferThreshold = 1000  # Threshold for backend switching
NativePandasDeepCopy = False  # Whether to perform deep copies
```

**Decision Logic:**

1. If `len(df) <= NativePandasMaxRows` → Use `NativeQueryCompiler`
2. If empty DataFrame → Use `NativeQueryCompiler`
3. Otherwise → Use `PandasQueryCompiler`

Sources: [modin/core/storage_formats/pandas/native_query_compiler.py:27-31](), [modin/config/envvars.py]()

### Differences from PandasQueryCompiler

| Aspect | PandasQueryCompiler | NativeQueryCompiler |
|--------|---------------------|---------------------|
| **Storage** | `PandasDataframe` with 2D partition array | Single `pandas.DataFrame` |
| **Partitioning** | Yes, distributed across workers | No partitioning |
| **Lazy Metadata** | Yes, for index/columns/dtypes | No, all immediately available |
| **Operation Cost** | High initialization, parallelizable | Low initialization, sequential |
| **Optimal Data Size** | Large datasets (>1000 rows) | Small datasets (<1000 rows), empty frames |
| **Backend Switching** | Can switch to Native | Can switch to Pandas/Ray/Dask |
| **Default to Pandas Warning** | Yes (`_should_warn_on_default_to_pandas = True`) | No (`_should_warn_on_default_to_pandas = False`) |

Sources: [modin/core/storage_formats/pandas/query_compiler.py:279-302](), [modin/core/storage_formats/pandas/native_query_compiler.py:93-128]()

### Metadata Access Patterns

```python
# From native_query_compiler.py:134-194

@property
def frame_has_materialized_dtypes(self) -> bool:
    """All dtypes immediately available."""
    return True

@property
def frame_has_index_cache(self) -> bool:
    """Index immediately available."""
    return True

def set_frame_dtypes_cache(self, dtypes):
    """No-op: dtypes assigned directly on frame."""
    pass
```

All metadata operations are no-ops or direct accessors to the underlying `pandas.DataFrame`.

Sources: [modin/core/storage_formats/pandas/native_query_compiler.py:134-194]()

## Backend Switching and Cost Calculation

Both query compilers participate in Modin's backend switching mechanism via cost calculation methods.

### Cost Calculation Interface

```mermaid
graph TB
    subgraph "QueryCompilerCaster Mixin"
        CASTER["QueryCompilerCaster"]
        SET_BACKEND["set_backend(backend, inplace)"]
        PIN["pin_backend() / unpin_backend()"]
    end
    
    subgraph "Cost Calculation"
        STAY["stay_cost()<br/>Cost to execute on current backend"]
        MOVE_TO["move_to_cost(other_qc_type)<br/>Cost to transfer data"]
        CALC["BackendCostCalculator"]
    end
    
    subgraph "PandasQueryCompiler Costs"
        PQC_STAY["stay_cost:<br/>Based on operation + data size"]
        PQC_MOVE["move_to_cost:<br/>Transfer cost via _transfer_threshold()"]
    end
    
    subgraph "NativeQueryCompiler Costs"
        NQC_STAY["stay_cost:<br/>0 (minimal overhead)"]
        NQC_MOVE["move_to_cost:<br/>Low (small data)"]
    end
    
    subgraph "Decision"
        COMPARE["Compare total costs:<br/>stay_cost vs move_to_cost + other.stay_cost"]
        SWITCH["Switch if move + execute < stay"]
    end
    
    CASTER --> SET_BACKEND
    CASTER --> PIN
    
    SET_BACKEND --> CALC
    CALC --> STAY
    CALC --> MOVE_TO
    
    STAY --> PQC_STAY
    STAY --> NQC_STAY
    
    MOVE_TO --> PQC_MOVE
    MOVE_TO --> NQC_MOVE
    
    PQC_STAY --> COMPARE
    NQC_STAY --> COMPARE
    PQC_MOVE --> COMPARE
    NQC_MOVE --> COMPARE
    
    COMPARE --> SWITCH
```

**Diagram: Backend Switching Cost Calculation**

Sources: [modin/core/storage_formats/base/query_compiler.py:324-448](), [modin/core/storage_formats/pandas/query_compiler_caster.py]()

### Cost Calculation Implementations

**PandasQueryCompiler:**

```python
# Default implementation uses shape-based costs
def stay_cost(self, api_cls_name, operation, arguments) -> Optional[int]:
    """Cost of executing operation on current backend."""
    return 0  # Override in subclasses
```

**NativeQueryCompiler:**

```python
# From native_query_compiler.py:103-104
_OPERATION_INITIALIZATION_OVERHEAD = 0
_OPERATION_PER_ROW_OVERHEAD = 0

# All operations have zero overhead
def stay_cost(self, api_cls_name, operation, arguments) -> Optional[int]:
    return 0
```

**Transfer Threshold:**

```python
@classmethod
def _transfer_threshold(cls) -> int:
    """Max rows this backend can handle before transfer cost becomes prohibitive."""
    # NativeQueryCompiler
    return NativePandasTransferThreshold.get()  # Default: 1000
    
    # PandasQueryCompiler
    return sys.maxsize  # Can handle arbitrary size
```

Sources: [modin/core/storage_formats/pandas/native_query_compiler.py:103-104](), [modin/core/storage_formats/base/query_compiler.py:362-373]()

### Automatic Backend Selection Example

```mermaid
sequenceDiagram
    participant User
    participant DataFrame
    participant NativeQC as NativeQueryCompiler
    participant PandasQC as PandasQueryCompiler
    participant Calculator as BackendCostCalculator
    
    User->>DataFrame: df.sum() on 500 rows
    DataFrame->>NativeQC: execute sum()
    
    alt Data small enough for native
        NativeQC->>NativeQC: stay_cost() = 0
        NativeQC->>Calculator: Should switch?
        Calculator->>Calculator: move_cost + other.stay_cost > 0
        Calculator->>NativeQC: Stay on Native
        NativeQC->>NativeQC: pandas_df.sum()
        NativeQC-->>User: Result
    end
    
    User->>DataFrame: df.sum() on 10000 rows
    DataFrame->>NativeQC: execute sum()
    
    alt Data too large for native
        NativeQC->>Calculator: Should switch?
        Calculator->>PandasQC: move_to_cost()
        PandasQC-->>Calculator: Low cost
        Calculator->>PandasQC: stay_cost() for sum
        PandasQC-->>Calculator: Low cost (parallelizable)
        Calculator->>NativeQC: Switch to Pandas
        NativeQC->>PandasQC: Transfer data
        PandasQC->>PandasQC: TreeReduce.sum()
        PandasQC-->>User: Result
    end
```

**Diagram: Automatic Backend Selection Sequence**

Sources: [modin/core/storage_formats/pandas/query_compiler_caster.py](), [modin/core/storage_formats/base/query_compiler.py:324-448]()

## Key Implementation Files

| Component | File Path | Key Classes/Functions |
|-----------|-----------|----------------------|
| **PandasQueryCompiler** | [modin/core/storage_formats/pandas/query_compiler.py:279-6687]() | `PandasQueryCompiler`, operation registrations |
| **NativeQueryCompiler** | [modin/core/storage_formats/pandas/native_query_compiler.py:93-247]() | `NativeQueryCompiler` |
| **BaseQueryCompiler** | [modin/core/storage_formats/base/query_compiler.py:162-700]() | `BaseQueryCompiler`, cost calculation interface |
| **Binary Operations** | [modin/core/dataframe/algebra/binary.py:1-280]() | `Binary.register()`, dtype inference |
| **QueryCompilerCaster** | [modin/core/storage_formats/pandas/query_compiler_caster.py]() | Backend switching logic |
| **GroupBy Implementation** | [modin/core/storage_formats/pandas/groupby.py:1-500]() | `GroupbyReduceImpl`, `PivotTableImpl` |
| **Merge Implementation** | [modin/core/storage_formats/pandas/merge.py:35-300]() | `MergeImpl.range_partitioning_merge()` |
| **Aggregations** | [modin/core/storage_formats/pandas/aggregations.py:31-250]() | `CorrCovBuilder` |

Sources: File paths listed in table above

## Summary

`PandasQueryCompiler` and `NativeQueryCompiler` provide complementary execution strategies:

- **PandasQueryCompiler** translates operations into DataFrame Algebra for distributed execution on `PandasDataframe` partitions, optimized for large datasets with parallel processing capabilities.

- **NativeQueryCompiler** executes operations directly on `pandas.DataFrame` with zero partitioning overhead, optimized for small datasets and empty frames where distributed execution would add unnecessary complexity.

The backend switching mechanism automatically selects the appropriate implementation based on data size and operation costs, providing transparent optimization without user intervention.

---

# Page: Binary Operations and Aggregations

# Binary Operations and Aggregations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modin/core/dataframe/algebra/binary.py](modin/core/dataframe/algebra/binary.py)
- [modin/core/storage_formats/pandas/aggregations.py](modin/core/storage_formats/pandas/aggregations.py)
- [modin/core/storage_formats/pandas/merge.py](modin/core/storage_formats/pandas/merge.py)
- [modin/core/storage_formats/pandas/native_query_compiler.py](modin/core/storage_formats/pandas/native_query_compiler.py)
- [modin/tests/core/storage_formats/pandas/test_internals.py](modin/tests/core/storage_formats/pandas/test_internals.py)
- [modin/tests/pandas/dataframe/test_binary.py](modin/tests/pandas/dataframe/test_binary.py)
- [modin/tests/pandas/dataframe/test_default.py](modin/tests/pandas/dataframe/test_default.py)
- [modin/tests/pandas/dataframe/test_indexing.py](modin/tests/pandas/dataframe/test_indexing.py)
- [modin/tests/pandas/dataframe/test_join_sort.py](modin/tests/pandas/dataframe/test_join_sort.py)
- [modin/tests/pandas/dataframe/test_map_metadata.py](modin/tests/pandas/dataframe/test_map_metadata.py)
- [modin/tests/pandas/native_df_interoperability/test_indexing.py](modin/tests/pandas/native_df_interoperability/test_indexing.py)
- [modin/tests/pandas/test_series.py](modin/tests/pandas/test_series.py)

</details>



This page documents how binary operations (e.g., `add`, `subtract`, `merge`) and aggregations (e.g., `sum`, `corr`, `cov`, `groupby`) are implemented at the Query Compiler layer. These operations form the core computational primitives that the user-facing API (see [DataFrame and Series](#2.1)) translates into distributed execution.

For information about how these operations are exposed at the user API level, see [DataFrame and Series](#2.1). For details on the underlying partition management that executes these operations, see [Partition Manager Operations](#4.2).

---

## Binary Operations Architecture

Binary operations in Modin are operations that combine two operands (DataFrames, Series, or scalars) to produce a result. These include arithmetic operations (`add`, `sub`, `mul`, `div`), comparison operations (`eq`, `ne`, `gt`, `lt`), and logical operations (`and`, `or`, `xor`).

### Binary Operator Builder

The `Binary` class serves as a template builder for creating binary operation methods at the query compiler level. It provides a `register()` class method that generates optimized implementations for various binary operations.

**Diagram: Binary Operation Flow**

```mermaid
graph TB
    User["User calls df1.add(df2)"]
    API["BasePandasDataset.add()"]
    QC["QueryCompiler binary operation"]
    Binary["Binary.register() generates caller"]
    
    subgraph "Binary Operation Logic"
        CheckBroadcast["Check if broadcast needed"]
        ComputeDtypes["try_compute_new_dtypes()"]
        
        subgraph "Execution Paths"
            Path1["Both QueryCompilers:<br/>broadcast_apply() or n_ary_op()"]
            Path2["QC + scalar/list/dict:<br/>map() or apply_full_axis()"]
        end
    end
    
    Result["New QueryCompiler with result"]
    
    User --> API
    API --> QC
    QC --> Binary
    Binary --> CheckBroadcast
    CheckBroadcast --> ComputeDtypes
    ComputeDtypes --> Path1
    ComputeDtypes --> Path2
    Path1 --> Result
    Path2 --> Result
```

Sources: [modin/core/dataframe/algebra/binary.py:293-461]()

### Binary Operation Registration

The `Binary.register()` method creates a callable that applies a binary function between operands. Key parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `func` | `Callable` | Binary function to execute on pandas DataFrames |
| `join_type` | `str` | Type of join: `'left'`, `'right'`, `'outer'`, `'inner'`, `None` |
| `sort` | `bool` | Whether to sort index and columns |
| `labels` | `str` | How to handle labels: `'keep'`, `'replace'`, `'drop'` |
| `infer_dtypes` | `str` | How to infer result dtypes: `'common_cast'`, `'try_sample'`, `'bool'`, `None` |

**Example operation flow:**

```mermaid
sequenceDiagram
    participant QC1 as QueryCompiler (left)
    participant Binary as Binary.register
    participant QC2 as QueryCompiler (right)
    participant MF as ModinFrame
    participant PM as PartitionManager
    
    QC1->>Binary: Call registered operation
    Binary->>Binary: Determine execution path
    alt Both are QueryCompilers
        Binary->>QC1: Access _modin_frame
        Binary->>QC2: Access _modin_frame
        Binary->>MF: n_ary_op() or broadcast_apply()
        MF->>PM: Distribute work to partitions
        PM-->>MF: Result partitions
        MF-->>Binary: New ModinFrame
    else Scalar/list/dict operand
        Binary->>MF: map() or apply_full_axis()
        MF->>PM: Apply func to partitions
        PM-->>MF: Result partitions
        MF-->>Binary: New ModinFrame
    end
    Binary-->>QC1: New QueryCompiler
```

Sources: [modin/core/dataframe/algebra/binary.py:296-461]()

### Dtype Inference for Binary Operations

Modin attempts to precompute dtypes for binary operations to avoid expensive computation later. The `try_compute_new_dtypes()` function determines result dtypes based on the inference method:

**Dtype Inference Methods:**

```mermaid
graph LR
    Start["try_compute_new_dtypes()"]
    
    subgraph "Inference Methods"
        Bool["infer_dtypes='bool'<br/>All boolean dtypes"]
        CommonCast["infer_dtypes='common_cast'<br/>Find common type via<br/>pandas.core.dtypes.cast"]
        TrySample["infer_dtypes='try_sample'<br/>Create small sample DFs<br/>and run func"]
        None["infer_dtypes=None<br/>Compute on demand"]
    end
    
    Start --> Bool
    Start --> CommonCast
    Start --> TrySample
    Start --> None
    
    Bool --> BuildSeries["maybe_build_dtypes_series()"]
    CommonCast --> ComputeCast["maybe_compute_dtypes_common_cast()"]
    TrySample --> ComputeCast
    None --> Return["Return None"]
    
    BuildSeries --> Result["pandas.Series with dtypes"]
    ComputeCast --> Result
    Return --> NoDtypes["Dtypes computed lazily"]
```

Sources: [modin/core/dataframe/algebra/binary.py:225-291]()

The `maybe_compute_dtypes_common_cast()` function handles dtype computation for common cases:

1. **Both QueryCompilers**: Finds common columns, computes common dtype for matching columns, assigns NaN dtype for mismatched columns
2. **QC + dict**: Similar logic using dictionary keys as columns
3. **QC + list/tuple/ndarray/scalar**: Creates uniform dtype based on operand type

For the `'try_sample'` method, small pandas DataFrames are created with the dtypes of the operands, and the function is executed on them to determine the output dtype. If this fails (e.g., with strings), it falls back to `'common_cast'`.

Sources: [modin/core/dataframe/algebra/binary.py:35-174](), [modin/core/dataframe/algebra/binary.py:264-279]()

---

## Aggregation Operations

Aggregations are operations that reduce data along one or both axes to produce summary statistics. Simple aggregations include `sum`, `mean`, `min`, `max`, while complex aggregations include `corr`, `cov`, and `groupby` operations.

### Simple Aggregations

Simple aggregations (defined in the query compiler) typically follow a map-reduce pattern where each partition computes a partial result, and results are combined in a tree-reduce operation. These are implemented directly in the `PandasQueryCompiler` class and delegate to `PandasDataframe` methods.

**Simple Aggregation Pattern:**

```mermaid
graph TB
    QC["QueryCompiler.sum(axis=0)"]
    PDF["PandasDataframe"]
    PM["PartitionManager.map_partitions()"]
    
    subgraph "Map Phase"
        P1["Partition 1:<br/>partial_sum_1"]
        P2["Partition 2:<br/>partial_sum_2"]
        P3["Partition 3:<br/>partial_sum_3"]
        P4["Partition 4:<br/>partial_sum_4"]
    end
    
    subgraph "Reduce Phase"
        R1["Tree reduce:<br/>combine partial sums"]
    end
    
    Result["Final sum result"]
    
    QC --> PDF
    PDF --> PM
    PM --> P1
    PM --> P2
    PM --> P3
    PM --> P4
    P1 --> R1
    P2 --> R1
    P3 --> R1
    P4 --> R1
    R1 --> Result
```

Sources: [modin/core/dataframe/pandas/dataframe/dataframe.py]() (referenced in high-level diagrams)

### Complex Aggregations: Correlation and Covariance

The `CorrCovBuilder` class provides sophisticated MapReduce implementations for computing correlation and covariance matrices. This is necessary because these operations require computing pairwise statistics between all columns.

**CorrCovBuilder Architecture:**

```mermaid
graph TB
    QC["PandasQueryCompiler.corr()"]
    Builder["CorrCovBuilder.build_corr_method()"]
    
    subgraph "Method Factory"
        CreateMethod["Create corr_method function"]
        CheckBackend["Check if backend='pyarrow'<br/>or method!='pearson'"]
        FallbackDefault["Fallback to<br/>default_to_pandas()"]
        BuildMapReduce["Build MapReduce kernels"]
    end
    
    subgraph "Execution"
        Map["Map Phase:<br/>_CorrCovKernels.map()"]
        
        subgraph "Map Computations"
            M1["Sum of pairwise multiplications<br/>M[col1,col2] = sum(col1*col2)"]
            M2["Sum for each column"]
            M3["Sum of squares for each column"]
            M4["Count of values per column"]
        end
        
        Combine["combine_and_apply()"]
        Reduce["Reduce Phase:<br/>_CorrCovKernels.reduce()"]
        
        subgraph "Reduce Computation"
            R1["Compute correlation from<br/>aggregated statistics"]
            R2["Handle min_periods constraint"]
        end
    end
    
    Result["Correlation matrix<br/>as new QueryCompiler"]
    
    QC --> Builder
    Builder --> CreateMethod
    CreateMethod --> CheckBackend
    CheckBackend -->|Not supported| FallbackDefault
    CheckBackend -->|Supported| BuildMapReduce
    BuildMapReduce --> Map
    Map --> M1
    Map --> M2
    Map --> M3
    Map --> M4
    M1 --> Combine
    M2 --> Combine
    M3 --> Combine
    M4 --> Combine
    Combine --> Reduce
    Reduce --> R1
    Reduce --> R2
    R1 --> Result
    R2 --> Result
    FallbackDefault --> Result
```

Sources: [modin/core/storage_formats/pandas/aggregations.py:31-149]()

**Map Phase Details:**

The map phase computes required components for correlation calculation:

1. **Pairwise multiplication sums**: Matrix where `M[col1, col2] = sum(col1[i] * col2[i])`
2. **Column sums**: Sum of values in each column (handling NaNs)
3. **Sum of squares**: Sum of squared values for each column
4. **Value counts**: Number of non-NaN values in each column

For partitions without NaN values, computation is straightforward using `df.sum()` and `(df**2).sum()`. For partitions with NaN values, the implementation computes multiple sums per column to exclude NaN positions in other columns individually.

```mermaid
graph LR
    subgraph "Map Output Structure"
        MultiIndex["MultiIndex DataFrame"]
        Level1["Level 0: 'mul'<br/>Pairwise multiplication sums"]
        Level2["Level 0: 'sum'<br/>Column sums"]
        Level3["Level 0: 'pow2_sum'<br/>Sum of squares"]
        Level4["Level 0: 'count'<br/>Value counts"]
    end
    
    MultiIndex --> Level1
    MultiIndex --> Level2
    MultiIndex --> Level3
    MultiIndex --> Level4
```

Sources: [modin/core/storage_formats/pandas/aggregations.py:154-224]()

**Reduce Phase:**

The reduce phase combines the aggregated statistics from all partitions to compute the final correlation matrix. This involves:

1. Summing the pairwise multiplication matrices
2. Summing the column sums
3. Summing the sum of squares
4. Summing the counts
5. Computing correlation using the formula: `corr(X,Y) = (sum(X*Y) - sum(X)*sum(Y)/n) / sqrt((sum(X^2) - sum(X)^2/n) * (sum(Y^2) - sum(Y)^2/n))`
6. Applying the `min_periods` constraint to filter out correlations with insufficient data

Sources: [modin/core/storage_formats/pandas/aggregations.py:86-100]()

---

## Merge and Join Operations

Merge and join operations are specialized binary operations that combine DataFrames based on key columns or indices. The `MergeImpl` class provides two primary implementation strategies.

### Implementation Strategies

**Merge Implementation Strategy Selection:**

```mermaid
graph TB
    MergeCall["df.merge(other, **kwargs)"]
    CheckStrategy["Check merge parameters"]
    
    Decision{"Implementation<br/>Selection"}
    
    RangePartition["Range Partitioning Merge"]
    RowAxis["Row-Axis Merge"]
    DefaultPandas["default_to_pandas()"]
    
    subgraph "Range Partitioning Conditions"
        RPCond1["how in ['left', 'inner']"]
        RPCond2["Merge on single column"]
        RPCond3["Column exists in both DFs"]
        RPCond4["Not merging on index"]
    end
    
    subgraph "Row-Axis Conditions"
        RACond1["how in ['left', 'inner']"]
        RACond2["OR how='right' and<br/>right has partitions"]
        RACond3["Not using index for merge"]
    end
    
    MergeCall --> CheckStrategy
    CheckStrategy --> Decision
    Decision -->|Meets conditions| RangePartition
    Decision -->|Meets conditions| RowAxis
    Decision -->|Complex case| DefaultPandas
    
    RangePartition --> RPCond1
    RangePartition --> RPCond2
    RangePartition --> RPCond3
    RangePartition --> RPCond4
    
    RowAxis --> RACond1
    RowAxis --> RACond2
    RowAxis --> RACond3
```

Sources: [modin/core/storage_formats/pandas/merge.py:35-253]()

### Range Partitioning Merge

Range partitioning merge is used when merging on a single column and leverages the `_apply_func_to_range_partitioning_broadcast()` method. This approach:

1. Partitions both DataFrames by the merge key
2. Broadcasts matching partitions
3. Performs local merge operations
4. Resets the index of the result

**Range Partitioning Merge Flow:**

```mermaid
sequenceDiagram
    participant User
    participant MergeImpl
    participant LeftQC as Left QueryCompiler
    participant RightQC as Right QueryCompiler
    participant LeftMF as Left ModinFrame
    participant RightMF as Right ModinFrame
    
    User->>MergeImpl: range_partitioning_merge(left, right, kwargs)
    MergeImpl->>MergeImpl: Validate parameters
    MergeImpl->>MergeImpl: _compute_result_metadata()
    MergeImpl->>LeftMF: _apply_func_to_range_partitioning_broadcast()
    
    Note over LeftMF,RightMF: Partition both frames by merge key
    LeftMF->>RightMF: Get matching partitions
    
    loop For each partition pair
        LeftMF->>LeftMF: pandas.merge(left_part, right_part)
    end
    
    LeftMF-->>MergeImpl: New ModinFrame
    MergeImpl->>LeftQC: Create QueryCompiler
    MergeImpl->>LeftQC: reset_index(drop=True)
    LeftQC-->>User: Result QueryCompiler
```

Sources: [modin/core/storage_formats/pandas/merge.py:38-101]()

### Row-Axis Merge

Row-axis merge is the more common strategy for `left` and `inner` joins. It works by:

1. Broadcasting the right DataFrame to all partitions of the left DataFrame
2. Applying `pandas.merge()` on each partition
3. Optionally sorting the result if requested
4. Resetting the index unless merging on index levels

**Row-Axis Merge Flow:**

```mermaid
graph TB
    Start["row_axis_merge(left, right, kwargs)"]
    
    subgraph "Preprocessing"
        CheckRevert["If how='right',<br/>swap left and right"]
        Combine["Combine right DataFrame<br/>into single partition"]
        CheckRebalance["Check if left needs<br/>rebalancing"]
        Rebalance["left.repartition(axis=0)"]
    end
    
    subgraph "Execution"
        BroadcastApply["broadcast_apply_full_axis()"]
        
        subgraph "Per Partition"
            P1["Partition 1: pandas.merge()"]
            P2["Partition 2: pandas.merge()"]
            P3["Partition 3: pandas.merge()"]
            P4["Partition 4: pandas.merge()"]
        end
        
        MergePartitioning["Compute num_splits using<br/>merge_partitioning()"]
    end
    
    subgraph "Post-processing"
        CheckSort{"sort=True?"}
        Sort["Sort by merge keys"]
        CheckKeepIndex{"Keep index?"}
        ResetIndex["reset_index(drop=True)"]
    end
    
    Result["New QueryCompiler"]
    
    Start --> CheckRevert
    CheckRevert --> Combine
    Combine --> CheckRebalance
    CheckRebalance -->|Too few partitions| Rebalance
    CheckRebalance -->|Good partitioning| BroadcastApply
    Rebalance --> BroadcastApply
    
    BroadcastApply --> MergePartitioning
    MergePartitioning --> P1
    MergePartitioning --> P2
    MergePartitioning --> P3
    MergePartitioning --> P4
    
    P1 --> CheckSort
    P2 --> CheckSort
    P3 --> CheckSort
    P4 --> CheckSort
    
    CheckSort -->|Yes| Sort
    CheckSort -->|No| CheckKeepIndex
    Sort --> CheckKeepIndex
    CheckKeepIndex -->|No| ResetIndex
    CheckKeepIndex -->|Yes| Result
    ResetIndex --> Result
```

Sources: [modin/core/storage_formats/pandas/merge.py:103-252]()

**Key Implementation Details:**

| Aspect | Implementation |
|--------|----------------|
| **Broadcast Strategy** | Right DataFrame combined into single partition via `combine()`, then broadcast to all left partitions |
| **Rebalancing** | Triggered when `left.partitions.shape[0] < 0.3 * NPartitions` and enough rows exist |
| **Partitioning** | Uses `merge_partitioning()` to determine optimal number of result partitions |
| **Sorting** | If `sort=True`, sorts by merge keys using `sort_rows_by_column_values()` or `sort_index()` |
| **Index Handling** | Checks if merging on index levels; if not, resets index to match pandas behavior |

Sources: [modin/core/storage_formats/pandas/merge.py:121-250]()

### Metadata Computation for Merge

The `_compute_result_metadata()` method attempts to precompute columns and dtypes for merge results:

```mermaid
graph TB
    Start["_compute_result_metadata()"]
    CheckCache["Check if columns<br/>are materialized"]
    
    subgraph "Column Computation"
        OnCols{"Merging on<br/>what?"}
        OnIndex["on index levels:<br/>Use pandas.merge to get columns"]
        OnColumns["on columns:<br/>Use join_columns()"]
    end
    
    subgraph "Dtype Computation"
        ComputeDtypes["Combine dtypes from<br/>left and right"]
        HandleSuffixes["Apply suffixes to<br/>duplicate columns"]
    end
    
    Result["Return (new_columns, new_dtypes)"]
    
    Start --> CheckCache
    CheckCache -->|Not available| Return["Return (None, None)"]
    CheckCache -->|Available| OnCols
    OnCols --> OnIndex
    OnCols --> OnColumns
    OnIndex --> ComputeDtypes
    OnColumns --> ComputeDtypes
    ComputeDtypes --> HandleSuffixes
    HandleSuffixes --> Result
```

Sources: [modin/core/storage_formats/pandas/merge.py:254-319]()

---

## GroupBy Operations

GroupBy operations are complex aggregations that first split data into groups, then apply aggregation functions to each group. While the full GroupBy implementation is extensive, at the query compiler level, these operations follow a specialized pattern:

1. **Split**: Partition data based on grouping keys
2. **Apply**: Execute aggregation function on each group
3. **Combine**: Merge results from all partitions

GroupBy operations are typically handled by the `groupby_reduce()` method in the partition manager, which implements a MapReduce pattern optimized for grouped data.

Sources: Referenced in [modin/tests/pandas/test_series.py]() and [modin/tests/pandas/dataframe/test_binary.py]()

---

## Test Coverage

The binary operations and aggregations are extensively tested across multiple test modules:

| Test Module | Coverage |
|-------------|----------|
| `test_binary.py` | Binary operations with various operand types, dtype inference, comparison operations |
| `test_series.py` | Series-level binary operations, aggregations, math functions |
| `test_default.py` | DataFrame-level operations including `corr`, `cov`, `dot`, `matmul` |
| `test_join_sort.py` | Merge and join operations with different strategies |
| `test_internals.py` | Low-level partition behavior for binary operations |

Sources: [modin/tests/pandas/dataframe/test_binary.py:1-500](), [modin/tests/pandas/test_series.py:1-500](), [modin/tests/pandas/dataframe/test_default.py:1-700](), [modin/tests/pandas/dataframe/test_join_sort.py:1-500]()

---

# Page: Distributed Execution Layer

# Distributed Execution Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/release_notes/release_notes-0.16.0.rst](docs/release_notes/release_notes-0.16.0.rst)
- [modin/core/dataframe/algebra/__init__.py](modin/core/dataframe/algebra/__init__.py)
- [modin/core/dataframe/algebra/default2pandas/groupby.py](modin/core/dataframe/algebra/default2pandas/groupby.py)
- [modin/core/dataframe/algebra/groupby.py](modin/core/dataframe/algebra/groupby.py)
- [modin/core/dataframe/pandas/dataframe/dataframe.py](modin/core/dataframe/pandas/dataframe/dataframe.py)
- [modin/core/dataframe/pandas/dataframe/utils.py](modin/core/dataframe/pandas/dataframe/utils.py)
- [modin/core/dataframe/pandas/metadata/__init__.py](modin/core/dataframe/pandas/metadata/__init__.py)
- [modin/core/dataframe/pandas/metadata/dtypes.py](modin/core/dataframe/pandas/metadata/dtypes.py)
- [modin/core/dataframe/pandas/metadata/index.py](modin/core/dataframe/pandas/metadata/index.py)
- [modin/core/dataframe/pandas/partitioning/partition_manager.py](modin/core/dataframe/pandas/partitioning/partition_manager.py)
- [modin/core/dataframe/pandas/utils.py](modin/core/dataframe/pandas/utils.py)
- [modin/tests/pandas/test_io.py](modin/tests/pandas/test_io.py)

</details>



The Distributed Execution Layer sits between the Query Compiler and Backend Engines in Modin's architecture. This layer is responsible for managing the physical distribution of data across partitions, orchestrating distributed operations, and maintaining metadata caches to minimize unnecessary computation.

The key components of this layer are:
- `PandasDataframe` - manages 2D arrays of partitions and metadata caches
- `PandasDataframePartitionManager` - provides distributed operations (map, reduce, broadcast, etc.)
- `ModinIndex` and `ModinDtypes` - lazy metadata evaluation
- Partition objects - concrete data blocks and virtual partition compositions

```mermaid
flowchart TB
    subgraph "Query Compiler Layer"
        QC["PandasQueryCompiler"]
    end

    subgraph "Distributed Execution Layer"
        PDF["PandasDataframe<br/>_partitions: np.ndarray<br/>_index_cache: ModinIndex<br/>_columns_cache: ModinIndex<br/>_dtypes: ModinDtypes"]
        PM["PandasDataframePartitionManager<br/>map_partitions()<br/>broadcast_apply()<br/>groupby_reduce()<br/>concat()"]
        
        subgraph "Metadata"
            MI["ModinIndex<br/>Lazy index evaluation"]
            MD["ModinDtypes<br/>Lazy dtype evaluation"]
            DD["DtypesDescriptor<br/>Partial dtype knowledge"]
        end
        
        subgraph "Partitions"
            BP["Block Partitions<br/>Concrete data blocks"]
            VP["Virtual Partitions<br/>Row/Column spans"]
        end
    end

    subgraph "Backend Engines"
        BE["Ray / Dask / Unidist / Python"]
    end

    QC --> PDF
    PDF --> PM
    PDF --> MI
    PDF --> MD
    MD --> DD
    PM --> BP
    PM --> VP
    BP --> BE
    VP --> BE
```

Sources:
- modin/core/dataframe/pandas/dataframe/dataframe.py
- modin/core/dataframe/pandas/partitioning/partition_manager.py
- modin/core/dataframe/pandas/metadata/index.py
- modin/core/dataframe/pandas/metadata/dtypes.py

## Overview

The Distributed Execution Layer abstracts the partitioned representation of DataFrames from the Query Compiler, which operates on logical operations. This layer translates logical operations into distributed execution patterns that work across multiple partitions.

**Data Distribution**: Data is stored in a 2D NumPy array of partition objects (`PandasDataframe._partitions`). Each partition holds a fragment of the DataFrame (a pandas DataFrame). Operations are applied to partitions in parallel through the backend engine.

**Lazy Metadata**: The layer maintains caches for index, columns, and dtypes that are computed lazily. This avoids triggering expensive computations until the metadata is actually needed. Metadata is synchronized across partitions through deferred propagation.

**Operation Patterns**: The `PandasDataframePartitionManager` provides several operation patterns:
- `map_partitions` - apply function to each partition independently
- `broadcast_apply` - broadcast one DataFrame to another and apply binary function
- `map_axis_partitions` - apply function along an axis (row-wise or column-wise)
- `groupby_reduce` - MapReduce pattern for groupby aggregations
- `concat` - concatenate multiple DataFrames

Sources:
- [modin/core/dataframe/pandas/dataframe/dataframe.py:82-189]()
- [modin/core/dataframe/pandas/partitioning/partition_manager.py:95-111]()

## PandasDataframe

`PandasDataframe` is an abstract class that represents DataFrames using the pandas storage format. It manages the 2D partitioned structure and provides methods for common DataFrame operations.

**Class Structure**:

| Attribute | Type | Description |
|-----------|------|-------------|
| `_partitions` | `np.ndarray` | 2D array of partition objects |
| `_index_cache` | `ModinIndex` | Cached/lazy index |
| `_columns_cache` | `ModinIndex` | Cached/lazy columns |
| `_dtypes` | `ModinDtypes` | Cached/lazy dtypes |
| `_row_lengths_cache` | `list[int]` | Heights of each row partition |
| `_column_widths_cache` | `list[int]` | Widths of each column partition |
| `_deferred_index` | `bool` | Flag for deferred index sync |
| `_deferred_column` | `bool` | Flag for deferred column sync |

```mermaid
classDiagram
    class PandasDataframe {
        +np.ndarray _partitions
        +ModinIndex _index_cache
        +ModinIndex _columns_cache
        +ModinDtypes _dtypes
        +list _row_lengths_cache
        +list _column_widths_cache
        +bool _deferred_index
        +bool _deferred_column
        
        +take_2d_labels_or_positional()
        +map_partitions()
        +broadcast_apply()
        +tree_reduce()
        +synchronize_labels()
        +_propagate_index_objs()
    }
    
    class ModinIndex {
        +get()
        +is_materialized
        +copy()
    }
    
    class ModinDtypes {
        +get()
        +is_materialized
        +set_index()
    }
    
    class PandasDataframePartitionManager {
        +map_partitions()
        +broadcast_apply()
        +groupby_reduce()
        +concat()
    }
    
    PandasDataframe --> ModinIndex
    PandasDataframe --> ModinDtypes
    PandasDataframe --> PandasDataframePartitionManager
```

**Key Methods**:

- `__init__()` - constructs PandasDataframe with partitions and metadata
- `take_2d_labels_or_positional()` - selects rows/columns by label or position
- `synchronize_labels()` - marks index/columns for deferred propagation
- `_propagate_index_objs()` - applies index/column objects to partitions lazily
- `_filter_empties()` - removes empty partitions to avoid excess computation
- `_validate_axes_lengths()` - validates that cached lengths match actual data

Sources:
- [modin/core/dataframe/pandas/dataframe/dataframe.py:82-189]()
- [modin/core/dataframe/pandas/dataframe/dataframe.py:230-342]()
- [modin/core/dataframe/pandas/dataframe/dataframe.py:516-814]()

## Partition Structure

Data in `PandasDataframe` is stored as a 2D NumPy array where each element is a partition object. Partitions come in two types:

**Block Partitions**: Concrete data blocks that hold actual pandas DataFrames. These are the fundamental units of data storage.

**Virtual Partitions**: Compositions that span multiple block partitions. There are two types:
- **Column Partitions** - span full column axis (all rows, subset of columns)
- **Row Partitions** - span full row axis (all columns, subset of rows)

Virtual partitions enable efficient axis-wise operations without physically reorganizing data.

```mermaid
flowchart TB
    subgraph "Block Partitions (2D Grid)"
        B00["Block[0,0]"]
        B01["Block[0,1]"]
        B02["Block[0,2]"]
        B10["Block[1,0]"]
        B11["Block[1,1]"]
        B12["Block[1,2]"]
    end
    
    subgraph "Virtual Column Partitions"
        C0["Col[0]<br/>spans B00, B10"]
        C1["Col[1]<br/>spans B01, B11"]
        C2["Col[2]<br/>spans B02, B12"]
    end
    
    subgraph "Virtual Row Partitions"
        R0["Row[0]<br/>spans B00, B01, B02"]
        R1["Row[1]<br/>spans B10, B11, B12"]
    end
    
    B00 -.-> C0
    B10 -.-> C0
    B01 -.-> C1
    B11 -.-> C1
    B02 -.-> C2
    B12 -.-> C2
    
    B00 -.-> R0
    B01 -.-> R0
    B02 -.-> R0
    B10 -.-> R1
    B11 -.-> R1
    B12 -.-> R1
```

**Partition Lifecycle**:

1. **Creation**: Partitions are created by I/O operations or from pandas DataFrames
2. **Operations**: Functions are applied via `apply()` method, potentially adding to call queue
3. **Materialization**: Results are retrieved via `to_pandas()` or `get()` when needed
4. **Cleanup**: Empty partitions are filtered out via `_filter_empties()`

**Dynamic vs Static Partitioning**: The system supports both static partitioning (fixed partition boundaries) and dynamic partitioning (adaptive boundaries based on data distribution). This is controlled by the `DynamicPartitioning` configuration.

Sources:
- [modin/core/dataframe/pandas/dataframe/dataframe.py:161-189]()
- [modin/core/dataframe/pandas/dataframe/dataframe.py:865-914]()
- [modin/core/dataframe/pandas/partitioning/partition_manager.py:216-300]()

## Partition Manager Operations

`PandasDataframePartitionManager` provides the core distributed operations for manipulating partitioned DataFrames. It is an abstract base class with engine-specific implementations.

**Operation Categories**:

| Operation Type | Methods | Description |
|----------------|---------|-------------|
| Element-wise | `map_partitions()`, `lazy_map_partitions()` | Apply function to each partition independently |
| Axis-wise | `map_axis_partitions()`, `broadcast_axis_partitions()` | Apply function along row or column axis |
| Broadcast | `broadcast_apply()`, `broadcast_apply_select_indices()` | Broadcast one frame to another |
| Reduction | `groupby_reduce()` | MapReduce pattern for aggregations |
| Concatenation | `concat()` | Combine multiple DataFrames |

### map_partitions

Applies a function to each partition independently. With `DynamicPartitioning` enabled, it intelligently chooses between block-wise and axis-wise execution.

```mermaid
sequenceDiagram
    participant PM as "PartitionManager"
    participant Config as "DynamicPartitioning"
    participant Axis as "axis_partition()"
    participant Block as "base_map_partitions()"
    
    PM->>Config: Check DynamicPartitioning
    alt Dynamic enabled
        PM->>PM: Choose axis (rows vs cols)
        PM->>Axis: map_axis_partitions()
        Note over Axis: Combine partitions along axis,<br/>then split for parallelism
    else Static
        PM->>Block: base_map_partitions()
        Note over Block: Apply to each block<br/>independently
    end
```

**Example Usage**:
```python
# Apply function to each partition
new_partitions = cls.map_partitions(
    partitions=frame._partitions,
    map_func=lambda df: df.fillna(0),
)
```

Sources:
- [modin/core/dataframe/pandas/partitioning/partition_manager.py:706-769]()
- [modin/core/dataframe/pandas/partitioning/partition_manager.py:615-654]()

### broadcast_apply

Broadcasts one DataFrame to another and applies a binary operation. The right DataFrame is broadcasted to each partition of the left DataFrame.

```mermaid
flowchart LR
    subgraph "Left Frame (3x3)"
        L00["L[0,0]"]
        L01["L[0,1]"]
        L02["L[0,2]"]
        L10["L[1,0]"]
        L11["L[1,1]"]
        L12["L[1,2]"]
        L20["L[2,0]"]
        L21["L[2,1]"]
        L22["L[2,2]"]
    end
    
    subgraph "Right Frame (1x3) - Broadcasted"
        R0["R[0]"]
        R1["R[1]"]
        R2["R[2]"]
    end
    
    R0 -.->|broadcast| L00
    R0 -.->|broadcast| L10
    R0 -.->|broadcast| L20
    
    R1 -.->|broadcast| L01
    R1 -.->|broadcast| L11
    R1 -.->|broadcast| L21
    
    R2 -.->|broadcast| L02
    R2 -.->|broadcast| L12
    R2 -.->|broadcast| L22
```

**Example Usage**:
```python
# Broadcast right to left and apply addition
result = cls.broadcast_apply(
    axis=0,  # broadcast along rows
    apply_func=lambda left, right: left + right,
    left=left_partitions,
    right=right_partitions,
)
```

Sources:
- [modin/core/dataframe/pandas/partitioning/partition_manager.py:658-704]()
- [modin/core/dataframe/pandas/partitioning/partition_manager.py:443-494]()

### groupby_reduce

Implements the MapReduce pattern for groupby aggregations. The map phase groups data and applies the map function, then the reduce phase combines groups across partitions.

```mermaid
flowchart TB
    subgraph "Map Phase"
        P0["Partition 0"]
        P1["Partition 1"]
        P2["Partition 2"]
        
        P0 --> M0["groupby().map_func()"]
        P1 --> M1["groupby().map_func()"]
        P2 --> M2["groupby().map_func()"]
    end
    
    subgraph "Shuffle/Reduce Phase"
        M0 --> S0["Shuffle by group"]
        M1 --> S1["Shuffle by group"]
        M2 --> S2["Shuffle by group"]
        
        S0 --> R0["reduce_func()"]
        S1 --> R0
        S2 --> R0
    end
    
    R0 --> Result["Final Result"]
```

**Implementation Details**:

The `groupby_reduce()` method:
1. Broadcasts `by` partitions to data partitions if needed
2. Applies map function with `broadcast_apply()` or `map_partitions()`
3. Uses `map_axis_partitions()` with reduce function to combine groups
4. Maintains group ordering through index levels

Sources:
- [modin/core/dataframe/pandas/partitioning/partition_manager.py:303-357]()
- [modin/core/dataframe/algebra/groupby.py:302-450]()

### Dynamic Partitioning

When `DynamicPartitioning` is enabled, the partition manager adaptively chooses between block-wise and axis-wise execution strategies based on partition layout and CPU count.

**Decision Logic**:

```python
if abs(partitions.shape[0] - CpuCount.get()) < abs(partitions.shape[1] - CpuCount.get()):
    axis = 1  # Row-wise is closer to CPU count
else:
    axis = 0  # Column-wise is closer to CPU count
```

**Partitioning Strategies**:

| Strategy | Description | When Used |
|----------|-------------|-----------|
| Static | Fixed partition boundaries | `DynamicPartitioning=False` |
| Block-wise | Each block processed independently | Small operations, balanced data |
| Axis-wise | Combine along axis, then split | Better CPU utilization |
| Dynamic | Adaptive choice | `DynamicPartitioning=True` |

Sources:
- [modin/core/dataframe/pandas/partitioning/partition_manager.py:734-768]()
- [modin/core/dataframe/pandas/partitioning/partition_manager.py:684-703]()

## Engine Selection and Configuration

Modin allows you to select and configure the execution engine based on your needs.

### Selecting an Engine

The execution engine can be selected through environment variables or at runtime:

```python
# Using environment variable
# export MODIN_ENGINE=ray  # Before starting Python

# Or at runtime (must be done before importing modin.pandas)
import modin
modin.config.Engine.put("ray")  # Options: "Ray", "Dask", "Unidist", "Python"

# Then import modin.pandas
import modin.pandas as pd
```

### Engine-Specific Configuration

Each engine has its own configuration options:

- **Ray**: Number of CPUs, object store memory size, custom resources
- **Dask**: Number of workers, threads per worker, memory limits
- **Unidist**: Currently only supports MPI backend
- **Python**: No specific configuration options

```mermaid
flowchart TD
    subgraph "Configuration System"
        EngineParam["Engine Parameter"]
        CPUParam["CpuCount Parameter"]
        NPartitionsParam["NPartitions Parameter"]
        MemoryParam["Memory Parameter"]
    end

    subgraph "Engine Selection"
        EngineParam -->|"configures"| SelectedEngine["Selected Engine"]
    end

    subgraph "Engine Configuration"
        CPUParam -->|"configures"| Workers["Worker Count"]
        NPartitionsParam -->|"configures"| Partitioning["Data Partitioning"]
        MemoryParam -->|"configures"| ResourceAllocation["Resource Allocation"]
    end

    SelectedEngine -->|"initializes"| Ray
    SelectedEngine -->|"initializes"| Dask
    SelectedEngine -->|"initializes"| Unidist
    SelectedEngine -->|"initializes"| Python
```

Sources:
- modin/core/execution/ray/common/utils.py
- modin/core/execution/dask/common/utils.py
- modin/core/execution/unidist/common/utils.py
- modin/core/execution/utils.py

### Lazy Execution Mode

Ray engine supports lazy execution mode to batch operations:

```python
# Using environment variable
# export MODIN_LAZY_EXECUTION=On  # Options: On, Off, Auto

# Or at runtime
import modin
modin.config.LazyExecution.put("On")
```

Sources:
- [modin/core/execution/ray/implementations/pandas_on_ray/partitioning/partition.py:377-415]()

## Progress Tracking

Modin provides progress bars for monitoring the execution of distributed operations. This is implemented in the `modin_aqp` (Automatic Query Progress) module.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant PartMgr as "Partition Manager"
    participant AQP as "Modin AQP"
    participant Engine as "Execution Engine"
    
    User->>PartMgr: Execute operation
    PartMgr->>AQP: Create progress bar
    AQP->>AQP: Start progress tracking thread
    
    loop Until completion
        AQP->>Engine: Check task status
        Engine->>AQP: Return completed tasks
        AQP->>AQP: Update progress bar
    end
    
    AQP->>User: Display final progress
    PartMgr->>User: Return result
```

Sources:
- modin/core/execution/modin_aqp.py
- modin/core/execution/ray/implementations/pandas_on_ray/partitioning/partition_manager.py
- modin/core/execution/unidist/implementations/pandas_on_unidist/partitioning/partition_manager.py

## Summary

Modin's execution engines provide a flexible foundation for distributed DataFrame operations. The ability to switch between engines allows users to leverage different distributed computing frameworks based on their specific needs and environment.

Each engine implements the same interface, making it possible to write code that works across all engines. This abstraction layer shields users from the complexity of distributed computing while enabling efficient parallel execution.

The execution engines are a critical component in Modin's architecture, working closely with the partitioning system and query compiler to provide a seamless pandas-like API with improved performance through parallelization.

---

# Page: PandasDataframe and Partition Structure

# Partition System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/release_notes/release_notes-0.16.0.rst](docs/release_notes/release_notes-0.16.0.rst)
- [modin/core/dataframe/algebra/__init__.py](modin/core/dataframe/algebra/__init__.py)
- [modin/core/dataframe/algebra/default2pandas/groupby.py](modin/core/dataframe/algebra/default2pandas/groupby.py)
- [modin/core/dataframe/algebra/groupby.py](modin/core/dataframe/algebra/groupby.py)
- [modin/core/dataframe/pandas/dataframe/dataframe.py](modin/core/dataframe/pandas/dataframe/dataframe.py)
- [modin/core/dataframe/pandas/dataframe/utils.py](modin/core/dataframe/pandas/dataframe/utils.py)
- [modin/core/dataframe/pandas/metadata/__init__.py](modin/core/dataframe/pandas/metadata/__init__.py)
- [modin/core/dataframe/pandas/metadata/dtypes.py](modin/core/dataframe/pandas/metadata/dtypes.py)
- [modin/core/dataframe/pandas/metadata/index.py](modin/core/dataframe/pandas/metadata/index.py)
- [modin/core/dataframe/pandas/partitioning/partition_manager.py](modin/core/dataframe/pandas/partitioning/partition_manager.py)
- [modin/core/dataframe/pandas/utils.py](modin/core/dataframe/pandas/utils.py)
- [modin/tests/pandas/test_io.py](modin/tests/pandas/test_io.py)

</details>



## Purpose and Scope

The Partition System is a core component in Modin that enables distributed dataframe computation by managing how data is split, distributed, and processed across multiple compute resources. This page explains how data is partitioned in Modin, how operations are performed on partitions, and how different execution engines implement the partitioning system.

This document focuses specifically on the partition abstractions and their implementations across different execution engines. For information about the query compiler that uses these partitions, see [Query Compiler](#2.2). For details about specific engine implementations, see [Ray Engine](#3.2), [Dask Engine](#3.3), and other engine-specific pages.

## Partition Types and Hierarchy

Modin uses two primary types of partitions to manage distributed data:

1. **Block Partitions (DataFrame Partitions)**: These are the fundamental units of data storage, representing a rectangular subset of the dataframe. Each block contains a portion of the dataframe's data, typically implemented as a pandas DataFrame.

2. **Axis Partitions (Virtual Partitions)**: These are logical groupings of block partitions along either the row or column axis. They don't directly store data but coordinate operations across multiple block partitions.

```mermaid
graph TD
    subgraph "Partition Types"
        BlockPartition["Block Partition<br>(Data Container)"] --- AxisPartition
        AxisPartition["Axis Partition<br>(Virtual Partition)"] --- RowPartition["Row Partition<br>(axis=1)"]
        AxisPartition --- ColumnPartition["Column Partition<br>(axis=0)"]
    end
```

Sources: [modin/core/dataframe/pandas/partitioning/partition.py](), [modin/core/dataframe/pandas/partitioning/axis_partition.py]()

The partition system is built with a class hierarchy that defines interfaces and implements them for different execution engines:

```mermaid
classDiagram
    class PandasDataframePartition {
        <<Abstract>>
        +apply(func, *args, **kwargs)
        +add_to_apply_calls(func, *args, **kwargs)
        +drain_call_queue()
        +wait()
        +mask(row_labels, col_labels)
        +length(materialize)
        +width(materialize)
    }
    
    class PandasDataframeAxisPartition {
        <<Abstract>>
        +axis: None
        +apply(func, *args, **kwargs)
        +deploy_axis_func(...)
        +deploy_splitting_func(...)
        +force_materialization()
    }
    
    class PandasOnRayDataframePartition {
        +execution_wrapper: RayWrapper
        +_data_ref: ObjectRef
        +apply(func, *args, **kwargs)
        +drain_call_queue()
    }
    
    class PandasOnDaskDataframePartition {
        +execution_wrapper: DaskWrapper
        +_data: Future
        +call_queue: list
        +apply(func, *args, **kwargs)
        +drain_call_queue()
    }
    
    class PandasOnUnidistDataframePartition {
        +execution_wrapper: UnidistWrapper
        +_data: ObjectRef
        +call_queue: list
        +apply(func, *args, **kwargs)
        +drain_call_queue()
    }
    
    class PandasOnPythonDataframePartition {
        +execution_wrapper: PythonWrapper
        +_data: pandas.DataFrame
        +call_queue: list
        +apply(func, *args, **kwargs)
        +drain_call_queue()
    }
    
    class PandasOnRayDataframeVirtualPartition {
        +partition_type: PandasOnRayDataframePartition
        +axis: None
        +deploy_axis_func(...)
        +deploy_splitting_func(...)
    }
    
    class PandasOnRayDataframeColumnPartition {
        +axis: 0
    }
    
    class PandasOnRayDataframeRowPartition {
        +axis: 1
    }
    
    PandasDataframePartition <|-- PandasOnRayDataframePartition
    PandasDataframePartition <|-- PandasOnDaskDataframePartition
    PandasDataframePartition <|-- PandasOnUnidistDataframePartition
    PandasDataframePartition <|-- PandasOnPythonDataframePartition
    
    PandasDataframeAxisPartition <|-- PandasOnRayDataframeVirtualPartition
    
    PandasOnRayDataframeVirtualPartition <|-- PandasOnRayDataframeColumnPartition
    PandasOnRayDataframeVirtualPartition <|-- PandasOnRayDataframeRowPartition
```

Sources: 
- [modin/core/dataframe/pandas/partitioning/partition.py]()
- [modin/core/dataframe/pandas/partitioning/axis_partition.py]()
- [modin/core/execution/ray/implementations/pandas_on_ray/partitioning/partition.py]()
- [modin/core/execution/ray/implementations/pandas_on_ray/partitioning/virtual_partition.py]()
- [modin/core/execution/dask/implementations/pandas_on_dask/partitioning/partition.py]()

## DataFrames as Partitioned Grids

A Modin DataFrame consists of a grid of block partitions, which can be accessed either directly or through axis partitions:

```mermaid
graph TD
    subgraph "Modin DataFrame Structure"
        DF["DataFrame"] --> RowParts["Row Partitions"]
        DF --> ColParts["Column Partitions"]
        
        RowParts --> RP1["Row Partition 1"]
        RowParts --> RP2["Row Partition 2"]
        RowParts --> RPn["..."]
        
        ColParts --> CP1["Column Partition 1"]
        ColParts --> CP2["Column Partition 2"]
        ColParts --> CPm["..."]
        
        subgraph "Block Partitions Grid"
            RP1 -.-> BP11["Block (1,1)"]
            RP1 -.-> BP12["Block (1,2)"]
            RP1 -.-> BP1m["..."]
            
            RP2 -.-> BP21["Block (2,1)"]
            RP2 -.-> BP22["Block (2,2)"]
            RP2 -.-> BP2m["..."]
            
            RPn -.-> BPn1["..."]
            RPn -.-> BPn2["..."]
            RPn -.-> BPnm["..."]
            
            CP1 -.-> BP11
            CP1 -.-> BP21
            CP1 -.-> BPn1
            
            CP2 -.-> BP12
            CP2 -.-> BP22
            CP2 -.-> BPn2
            
            CPm -.-> BP1m
            CPm -.-> BP2m
            CPm -.-> BPnm
        end
    end
```

Sources:
- [modin/core/dataframe/pandas/partitioning/axis_partition.py:32-100]()
- [modin/core/dataframe/base/partitioning/axis_partition.py:23-40]()

## Block Partition Interface

Block partitions act as wrappers around the actual data (typically pandas DataFrames) and provide a common interface for all operations. The core methods include:

1. **`apply(func, *args, **kwargs)`**: Apply a function to the data in the partition
2. **`add_to_apply_calls(func, *args, **kwargs)`**: Queue a function for deferred execution
3. **`drain_call_queue()`**: Execute all queued operations
4. **`wait()`**: Wait for asynchronous operations to complete
5. **`mask(row_labels, col_labels)`**: Create a new partition with a subset of the data
6. **`length()`**, **`width()`**: Get the dimensions of the partition

Block partitions also maintain metadata about:
- The length and width of the contained data
- The IP address of the worker where the data is stored

Sources:
- [modin/core/dataframe/pandas/partitioning/partition.py:33-393]()

## Axis Partition Interface

Axis partitions coordinate operations across multiple block partitions along either rows or columns. Key methods include:

1. **`apply(func, *args, num_splits=None, **kwargs)`**: Apply a function along the full axis
2. **`deploy_axis_func(...)`**: Deploy a function across the axis on the execution engine
3. **`deploy_splitting_func(...)`**: Split data according to specific logic
4. **`force_materialization()`**: Combine all partitions into a single partition

Sources:
- [modin/core/dataframe/pandas/partitioning/axis_partition.py:33-100]()
- [modin/core/dataframe/pandas/partitioning/axis_partition.py:199-309]()

## Execution Flow of Partition Operations

Operations on partitions follow an execution flow that can use either immediate (eager) or deferred execution:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant QC as "Query Compiler"
    participant DF as "Modin DataFrame"
    participant AP as "Axis Partition"
    participant BP as "Block Partition"
    participant Eng as "Execution Engine"
    
    User->>QC: Operation (e.g., df.sum())
    QC->>DF: Distribute operation
    DF->>AP: Apply along axis
    
    alt Eager Execution
        AP->>BP: apply(func)
        BP->>Eng: Execute immediately
        Eng-->>BP: Return result
        BP-->>AP: Return result
        AP-->>DF: Combine results
        DF-->>QC: Return combined result
        QC-->>User: Return result
    else Deferred Execution
        AP->>BP: add_to_apply_calls(func)
        BP->>BP: Add to call queue
        BP-->>AP: Return reference
        AP-->>DF: Return references
        DF-->>QC: Return references
        QC-->>User: Return DataFrame with deferred ops
        
        Note over User,Eng: Later, when result is needed...
        
        User->>QC: Access result
        QC->>DF: Materialize
        DF->>AP: Materialize
        AP->>BP: drain_call_queue()
        BP->>Eng: Execute all queued operations
        Eng-->>BP: Return result
        BP-->>AP: Return result
        AP-->>DF: Combine results
        DF-->>QC: Return combined result
        QC-->>User: Return result
    end
```

Sources:
- [modin/core/execution/ray/implementations/pandas_on_ray/partitioning/partition.py:383-413]()
- [modin/core/dataframe/pandas/partitioning/partition.py:114-138]()
- [modin/core/dataframe/pandas/partitioning/partition.py:174-176]()

## Engine-Specific Partition Implementations

Each execution engine has its own partition implementation with unique features:

### Ray Implementation

The Ray implementation uses Ray's task-based parallelism and object store:
- `PandasOnRayDataframePartition`: Wraps Ray ObjectRefs to pandas DataFrames
- Uses `DeferredExecution` for optimized task scheduling
- Manages metadata through `MetaList`

```python
# Example from Ray's partition.apply implementation
def apply(self, func, *args, **kwargs):
    log = get_logger()
    self._is_debug(log) and log.debug(f"ENTER::Partition.apply::{self._identity}")
    de = DeferredExecution(self._data_ref, func, args, kwargs)
    data, meta, meta_offset = de.exec()
    self._is_debug(log) and log.debug(f"EXIT::Partition.apply::{self._identity}")
    return self.__constructor__(data, meta=meta, meta_offset=meta_offset)
```

Sources:
- [modin/core/execution/ray/implementations/pandas_on_ray/partitioning/partition.py:35-60]()
- [modin/core/execution/ray/implementations/pandas_on_ray/partitioning/partition.py:99-127]()
- [modin/core/execution/ray/common/deferred_execution.py]()

### Dask Implementation

The Dask implementation builds on Dask's task graph and futures:
- `PandasOnDaskDataframePartition`: Wraps Dask Futures to pandas DataFrames
- Uses a call queue for deferred execution
- Deploys tasks through the `DaskWrapper`

```python
# Example from Dask's partition.apply implementation
def apply(self, func, *args, **kwargs):
    log = get_logger()
    self._is_debug(log) and log.debug(f"ENTER::Partition.apply::{self._identity}")
    call_queue = self.call_queue + [[func, args, kwargs]]
    if len(call_queue) > 1:
        futures = self.execution_wrapper.deploy(
            func=apply_list_of_funcs,
            f_args=(call_queue, self._data),
            num_returns=2,
            pure=False,
        )
    else:
        # Handle single function case efficiently
        func, f_args, f_kwargs = call_queue[0]
        futures = self.execution_wrapper.deploy(
            func=apply_func,
            f_args=(self._data, func, *f_args),
            f_kwargs=f_kwargs,
            num_returns=2,
            pure=False,
        )
    return self.__constructor__(futures[0], ip=futures[1])
```

Sources:
- [modin/core/execution/dask/implementations/pandas_on_dask/partitioning/partition.py:26-60]()
- [modin/core/execution/dask/implementations/pandas_on_dask/partitioning/partition.py:67-115]()
- [modin/core/execution/dask/common/engine_wrapper.py:69-125]()

### Unidist Implementation

The Unidist implementation provides an abstraction layer over distributed frameworks:
- `PandasOnUnidistDataframePartition`: Wraps Unidist ObjectRefs to pandas DataFrames
- Similar to Ray but with Unidist-specific functionality
- Uses remote functions like `_apply_func` and `_apply_list_of_funcs`

Sources:
- [modin/core/execution/unidist/implementations/pandas_on_unidist/partitioning/partition.py:30-60]()
- [modin/core/execution/unidist/implementations/pandas_on_unidist/partitioning/partition.py:69-108]()
- [modin/core/execution/unidist/common/engine_wrapper.py:26-56]()

### Python Implementation

The Python implementation executes operations locally:
- `PandasOnPythonDataframePartition`: Directly wraps pandas DataFrames
- Simplified implementation for non-distributed use cases
- Useful for testing and small datasets

Sources:
- [modin/core/execution/python/implementations/pandas_on_python/partitioning/partition.py:22-50]()
- [modin/core/execution/python/implementations/pandas_on_python/partitioning/partition.py:76-123]()

## Engine Interaction Model

The following diagram shows how the different implementations interact with their respective execution engines:

```mermaid
graph TD
    subgraph "Common Partition Interface"
        BlockPartition["Block Partition Interface<br>PandasDataframePartition"]
        AxisPartition["Axis Partition Interface<br>PandasDataframeAxisPartition"]
    end
    
    subgraph "Engine-Specific Implementations"
        BlockPartition --> RayBP["PandasOnRayDataframePartition"]
        BlockPartition --> DaskBP["PandasOnDaskDataframePartition"]
        BlockPartition --> UnidistBP["PandasOnUnidistDataframePartition"]
        BlockPartition --> PythonBP["PandasOnPythonDataframePartition"]
        
        AxisPartition --> RayAP["PandasOnRayDataframeVirtualPartition"]
        AxisPartition --> DaskAP["PandasOnDaskDataframeVirtualPartition"]
        AxisPartition --> UnidistAP["PandasOnUnidistDataframeVirtualPartition"]
        AxisPartition --> PythonAP["PandasOnPythonDataframeAxisPartition"]
    end
    
    subgraph "Execution Engine Wrappers"
        RayBP --> RayWrapper["RayWrapper"]
        RayAP --> RayWrapper
        
        DaskBP --> DaskWrapper["DaskWrapper"]
        DaskAP --> DaskWrapper
        
        UnidistBP --> UnidistWrapper["UnidistWrapper"]
        UnidistAP --> UnidistWrapper
        
        PythonBP --> PythonWrapper["PythonWrapper"]
        PythonAP --> PythonWrapper
    end
    
    subgraph "Remote Execution"
        RayWrapper --> RayWorkers["Ray Workers/Cluster"]
        DaskWrapper --> DaskWorkers["Dask Workers/Cluster"]
        UnidistWrapper --> UnidistWorkers["Unidist Workers/Cluster"]
        PythonWrapper --> LocalProcess["Local Process"]
    end
```

Sources:
- [modin/core/execution/ray/common/engine_wrapper.py:59-90]()
- [modin/core/execution/dask/common/engine_wrapper.py:69-125]()
- [modin/core/execution/unidist/common/engine_wrapper.py:55-124]()

## Eager vs. Deferred Execution

Modin supports two execution modes for partition operations:

1. **Eager Execution**: Operations are executed immediately when `apply()` is called
2. **Deferred Execution**: Operations are queued using `add_to_apply_calls()` and executed later when `drain_call_queue()` is called

Deferred execution improves performance by:
- Batching operations to reduce communication overhead
- Allowing for optimization of execution plans
- Reducing memory pressure by avoiding intermediate results

The execution mode can be configured using the `LazyExecution` configuration parameter.

Sources:
- [modin/core/execution/ray/implementations/pandas_on_ray/partitioning/partition.py:383-413]()

## Summary

The Partition System is the backbone of Modin's distributed processing capabilities:

1. It divides dataframes into manageable blocks for parallel processing
2. It provides a unified interface across different execution engines
3. It abstracts away the complexities of distributed execution
4. It supports both eager and deferred execution models

This system allows Modin to scale pandas operations across multiple cores or nodes while maintaining the same API, enabling seamless performance improvements without code changes.

Sources:
- [modin/core/dataframe/pandas/partitioning/partition.py]()
- [modin/core/dataframe/pandas/partitioning/axis_partition.py]()
- [modin/core/execution/ray/implementations/pandas_on_ray/partitioning/partition.py]()
- [modin/core/execution/dask/implementations/pandas_on_dask/partitioning/partition.py]()
- [modin/core/execution/unidist/implementations/pandas_on_unidist/partitioning/partition.py]()
- [modin/core/execution/python/implementations/pandas_on_python/partitioning/partition.py]()

---

# Page: Partition Manager Operations

# Partition Manager Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/release_notes/release_notes-0.16.0.rst](docs/release_notes/release_notes-0.16.0.rst)
- [modin/core/dataframe/algebra/__init__.py](modin/core/dataframe/algebra/__init__.py)
- [modin/core/dataframe/algebra/default2pandas/groupby.py](modin/core/dataframe/algebra/default2pandas/groupby.py)
- [modin/core/dataframe/algebra/groupby.py](modin/core/dataframe/algebra/groupby.py)
- [modin/core/dataframe/pandas/dataframe/dataframe.py](modin/core/dataframe/pandas/dataframe/dataframe.py)
- [modin/core/dataframe/pandas/dataframe/utils.py](modin/core/dataframe/pandas/dataframe/utils.py)
- [modin/core/dataframe/pandas/metadata/__init__.py](modin/core/dataframe/pandas/metadata/__init__.py)
- [modin/core/dataframe/pandas/metadata/dtypes.py](modin/core/dataframe/pandas/metadata/dtypes.py)
- [modin/core/dataframe/pandas/metadata/index.py](modin/core/dataframe/pandas/metadata/index.py)
- [modin/core/dataframe/pandas/partitioning/partition_manager.py](modin/core/dataframe/pandas/partitioning/partition_manager.py)
- [modin/core/dataframe/pandas/utils.py](modin/core/dataframe/pandas/utils.py)
- [modin/tests/pandas/test_io.py](modin/tests/pandas/test_io.py)

</details>



## Purpose and Scope

This page documents the operations provided by `PandasDataframePartitionManager` for manipulating partitions across distributed backends. The partition manager serves as the execution interface between `PandasDataframe` (see [4.1](#4.1)) and the backend engines (see [5.1](#5.1)), translating high-level data operations into distributed tasks.

This page covers:
- Operation patterns: map, broadcast, groupby-reduce, and concatenation
- Dynamic vs. static partitioning strategies
- Function preprocessing and execution wrappers
- Partition rebalancing and shuffling

For information about the partition structure itself (block vs. virtual partitions), see [PandasDataframe and Partition Structure](#4.1). For metadata tracking (indices, dtypes, lengths), see [Metadata Management](#4.3).

**Sources:** [modin/core/dataframe/pandas/partitioning/partition_manager.py:95-112]()

---

## Partition Manager Architecture

The `PandasDataframePartitionManager` is an abstract base class that defines the interface for partition manipulation. Each backend (Ray, Dask, Unidist, Python) provides a concrete implementation.

**Class Hierarchy and Key Attributes**

```mermaid
graph TB
    subgraph "Partition Manager"
        PM["PandasDataframePartitionManager<br/>(Abstract Base)"]
        
        subgraph "Class Attributes"
            PC["_partition_class<br/>Block partition type"]
            CPC["_column_partitions_class<br/>Column axis partition type"]
            RPC["_row_partition_class<br/>Row axis partition type"]
            EW["_execution_wrapper<br/>Backend-specific wrapper"]
        end
        
        subgraph "Core Operations"
            MAP["map_partitions()<br/>Apply to each partition"]
            BCAST["broadcast_apply()<br/>Broadcast right to left"]
            GROUPBY["groupby_reduce()<br/>MapReduce pattern"]
            CONCAT["concat()<br/>Combine partitions"]
            AXIS["map_axis_partitions()<br/>Operate along full axis"]
        end
    end
    
    PM --> PC
    PM --> CPC
    PM --> RPC
    PM --> EW
    
    PM --> MAP
    PM --> BCAST
    PM --> GROUPBY
    PM --> CONCAT
    PM --> AXIS
    
    subgraph "Backend Implementations"
        RAY["PandasOnRayDataframePartitionManager"]
        DASK["PandasOnDaskDataframePartitionManager"]
        UNI["PandasOnUnidistDataframePartitionManager"]
        PY["PandasOnPythonDataframePartitionManager"]
    end
    
    PM -.inherits.-> RAY
    PM -.inherits.-> DASK
    PM -.inherits.-> UNI
    PM -.inherits.-> PY
```

**Sources:** [modin/core/dataframe/pandas/partitioning/partition_manager.py:95-111](), [modin/core/dataframe/pandas/dataframe/dataframe.py:114]()

---

## Operation Categories

The partition manager provides five primary operation categories, each optimized for different access patterns:

| Operation Type | Methods | Use Case | Partitioning Strategy |
|---------------|---------|----------|---------------------|
| **Map** | `map_partitions`, `lazy_map_partitions`, `base_map_partitions` | Independent operations on each partition (e.g., `df.fillna()`) | Block-wise or axis-wise depending on dynamic mode |
| **Broadcast** | `broadcast_apply`, `base_broadcast_apply`, `broadcast_axis_partitions` | Binary operations between frames (e.g., `df + other`) | Row-wise or column-wise broadcast |
| **Axis** | `map_axis_partitions`, `broadcast_axis_partitions` | Operations along full axis (e.g., `df.sum(axis=0)`) | Virtual column/row partitions |
| **GroupBy-Reduce** | `groupby_reduce` | Aggregations with grouping (e.g., `df.groupby().mean()`) | MapReduce with tree reduction |
| **Concatenation** | `concat`, axis-specific concat | Combining partitions (e.g., `pd.concat([df1, df2])`) | Alignment and merging |

**Sources:** [modin/core/dataframe/pandas/partitioning/partition_manager.py:95-769]()

---

## Map Operations

Map operations apply a function independently to each partition without data movement between partitions. The partition manager provides both eager and lazy variants.

**Map Operation Flow**

```mermaid
graph LR
    subgraph "Input"
        PARTS["partitions<br/>(2D NumPy array)"]
        FUNC["map_func<br/>(callable)"]
        ARGS["func_args, func_kwargs<br/>(optional)"]
    end
    
    subgraph "Preprocessing"
        PRE["preprocess_func()"]
        SERIAL["Serialize function<br/>for backend"]
    end
    
    subgraph "Execution Strategy"
        DYNAMIC{"DynamicPartitioning<br/>enabled?"}
        BLOCKWISE["base_map_partitions()<br/>Apply to each block"]
        AXISWISE["map_axis_partitions()<br/>Combine by axis first"]
        COLUMNAR["map_partitions_joined_by_column()<br/>Split by column chunks"]
    end
    
    subgraph "Output"
        RESULT["new_partitions<br/>(2D NumPy array)"]
    end
    
    PARTS --> DYNAMIC
    FUNC --> PRE
    PRE --> SERIAL
    
    DYNAMIC -->|"No"| BLOCKWISE
    DYNAMIC -->|"Yes"| AXISCHOICE{"Choose axis<br/>based on CPU count"}
    AXISCHOICE -->|"axis=0 &<br/>column_splits>1"| COLUMNAR
    AXISCHOICE -->|"else"| AXISWISE
    
    BLOCKWISE --> RESULT
    AXISWISE --> RESULT
    COLUMNAR --> RESULT
```

**Key Methods:**

1. **`map_partitions(partitions, map_func, func_args=None, func_kwargs=None)`** [partition_manager.py:708-769]()
   - Entry point for map operations
   - Chooses between block-wise and axis-wise based on `DynamicPartitioning.get()`
   - When dynamic: selects axis closer to `CpuCount.get()` for better load balancing

2. **`base_map_partitions(partitions, map_func, func_args=None, func_kwargs=None)`** [partition_manager.py:615-654]()
   - Applies function to every partition independently
   - Creates new partition array with results
   - Used when dynamic partitioning is disabled

3. **`lazy_map_partitions(partitions, map_func, func_args=None, func_kwargs=None, enumerate_partitions=False)`** [partition_manager.py:773-841]()
   - Adds function to partition call queues without immediate execution
   - Enables function fusion and deferred computation
   - Returns partitions with updated call queues

**Example: Block-wise vs. Axis-wise Selection**

```python
# In map_partitions():
if abs(partitions.shape[0] - CpuCount.get()) < abs(partitions.shape[1] - CpuCount.get()):
    axis = 1  # Combine by rows (create row partitions)
else:
    axis = 0  # Combine by columns (create column partitions)
```

This heuristic chooses the axis whose partition count is closest to the CPU count, maximizing parallelism.

**Sources:** [modin/core/dataframe/pandas/partitioning/partition_manager.py:708-769](), [modin/core/dataframe/pandas/partitioning/partition_manager.py:615-654](), [modin/core/dataframe/pandas/partitioning/partition_manager.py:773-841]()

---

## Broadcast Operations

Broadcast operations transmit data from one set of partitions to another, typically for binary operations between DataFrames of different shapes.

**Broadcast Patterns**

```mermaid
graph TB
    subgraph "broadcast_apply Entry Point"
        BA["broadcast_apply(axis, apply_func, left, right)"]
    end
    
    subgraph "Strategy Selection"
        DYN{"DynamicPartitioning?"}
        
        subgraph "Static: Block-wise"
            BBM["base_broadcast_apply()"]
            CONCAT["Concatenate right axis parts"]
            APPLY["Apply func(left_part, right_combined)"]
        end
        
        subgraph "Dynamic: Axis-wise"
            BXP["broadcast_axis_partitions()"]
            AXPART["Create axis partitions"]
            BCAST2["Broadcast along axis^1"]
        end
    end
    
    subgraph "Output"
        RES["new_partitions (2D array)"]
    end
    
    BA --> DYN
    DYN -->|"No"| BBM
    DYN -->|"Yes"| BXP
    
    BBM --> CONCAT
    CONCAT --> APPLY
    APPLY --> RES
    
    BXP --> AXPART
    AXPART --> BCAST2
    BCAST2 --> RES
```

**Key Methods:**

1. **`broadcast_apply(axis, apply_func, left, right)`** [partition_manager.py:658-704]()
   - High-level broadcast interface
   - Chooses implementation based on `DynamicPartitioning.get()`
   - Static mode: block-wise via `base_broadcast_apply`
   - Dynamic mode: axis-wise via `broadcast_axis_partitions` with `axis^1`

2. **`base_broadcast_apply(axis, apply_func, left, right)`** [partition_manager.py:443-494]()
   - Materializes entire right partitions and broadcasts to left
   - Creates axis partitions from right: `rt_axis_parts = cls.axis_partition(right, axis ^ 1)`
   - Applies function to each left partition with corresponding right axis partition

3. **`broadcast_axis_partitions(axis, apply_func, left, right, keep_partitioning=False, num_splits=None, ...)`** [partition_manager.py:498-611]()
   - Broadcasts along full axis (entire rows or columns)
   - Parameters:
     - `keep_partitioning`: preserve partition boundaries if possible
     - `num_splits`: output partition count (default: `NPartitions.get()`)
     - `apply_indices`: subset of axis indices to apply to
     - `broadcast_all`: whether to pass all right partitions to each left partition
     - `enumerate_partitions`: pass partition index to function
     - `lengths`: manual partition lengths for custom splitting

4. **`broadcast_apply_select_indices(axis, apply_func, left, right, left_indices, right_indices, keep_remaining=False)`** [partition_manager.py:361-439]()
   - Selective broadcast to specific partition indices
   - `left_indices`: dict mapping left partition index → internal indices to modify
   - `right_indices`: dict mapping left partition index → dict of right partition indices to broadcast
   - Used for operations like partial column assignment

**Broadcast Axis Convention:**

The `axis` parameter in broadcast operations follows pandas convention:
- `axis=0`: broadcast along rows (right is row-aligned with left)
- `axis=1`: broadcast along columns (right is column-aligned with left)

However, implementation creates axis partitions along `axis ^ 1` (the perpendicular axis) for efficiency.

**Sources:** [modin/core/dataframe/pandas/partitioning/partition_manager.py:658-704](), [modin/core/dataframe/pandas/partitioning/partition_manager.py:443-494](), [modin/core/dataframe/pandas/partitioning/partition_manager.py:498-611](), [modin/core/dataframe/pandas/partitioning/partition_manager.py:361-439]()

---

## GroupBy-Reduce Operations

GroupBy operations use a MapReduce pattern with tree reduction for aggregations over grouped data.

**GroupBy-Reduce Pattern**

```mermaid
graph TB
    subgraph "Input"
        DF["partitions<br/>(data to group)"]
        BY["by<br/>(grouping keys)"]
        MFUNC["map_func"]
        RFUNC["reduce_func"]
    end
    
    subgraph "Map Phase"
        BCAST{"by is<br/>ModinFrame?"}
        BCAST_APPLY["broadcast_apply()<br/>Broadcast by to data"]
        MAP_PARTS["map_partitions()<br/>No broadcast needed"]
        
        MAPEXEC["Execute map_func<br/>on GroupBy object"]
        MAPRES["Partial aggregation<br/>results per partition"]
    end
    
    subgraph "Reduce Phase"
        AXIS_MAP["map_axis_partitions()"]
        TREERED["Tree reduction<br/>of partial results"]
        COMBINE["Combine groups<br/>with reduce_func"]
        
        FINAL["Final aggregation<br/>result"]
    end
    
    DF --> BCAST
    BY --> BCAST
    
    BCAST -->|"Yes"| BCAST_APPLY
    BCAST -->|"No"| MAP_PARTS
    
    BCAST_APPLY --> MAPEXEC
    MAP_PARTS --> MAPEXEC
    
    MFUNC --> MAPEXEC
    MAPEXEC --> MAPRES
    
    MAPRES --> AXIS_MAP
    RFUNC --> AXIS_MAP
    AXIS_MAP --> TREERED
    TREERED --> COMBINE
    COMBINE --> FINAL
```

**`groupby_reduce` Method** [partition_manager.py:303-357]()

```python
@classmethod
def groupby_reduce(cls, axis, partitions, by, map_func, reduce_func, apply_indices=None):
    """
    Parameters
    ----------
    axis : {0, 1}
        Axis to groupby over (0 for rows, 1 for columns)
    partitions : NumPy 2D array
        Partitions of the ModinFrame to groupby
    by : NumPy 2D array or None
        Partitions of 'by' data to broadcast
    map_func : callable
        Map function (applied at each partition)
    reduce_func : callable
        Reduce function (combines partial results)
    apply_indices : list of ints, optional
        Subset of columns/rows to apply function to
    
    Returns
    -------
    NumPy array
        Partitions with applied groupby result
    """
```

**Execution Flow:**

1. **Apply Indices Filtering:** If `apply_indices` specified, slice partitions to subset
2. **Map Phase:**
   - If `by` is not None: use `broadcast_apply(axis, map_func, left=partitions, right=by)`
   - If `by` is None: use `map_partitions(partitions, map_func)`
3. **Reduce Phase:**
   - Calculate `num_splits = min(len(partitions), NPartitions.get())`
   - Use `map_axis_partitions(axis, mapped_partitions, reduce_func, enumerate_partitions=True, num_splits=num_splits)`

**Integration with GroupByReduce Algebra:** 

The GroupByReduce algebra operator (see [modin/core/dataframe/algebra/groupby.py:33-450]()) builds the map and reduce functions, then calls `PandasDataframe.groupby_reduce()` which delegates to the partition manager's `groupby_reduce` method.

**Sources:** [modin/core/dataframe/pandas/partitioning/partition_manager.py:303-357](), [modin/core/dataframe/algebra/groupby.py:104-450]()

---

## Dynamic Partitioning Strategy

Dynamic partitioning automatically chooses between block-wise and axis-wise execution based on data layout and available CPU resources.

**Decision Logic**

| Condition | Strategy | Rationale |
|-----------|----------|-----------|
| `DynamicPartitioning.get() == False` | Block-wise (base operations) | Preserve existing partition boundaries |
| `DynamicPartitioning.get() == True` | Axis-wise or columnar | Better parallelism and load balancing |
| Partition shape close to CPU count | Axis aligned with shape | Maximize worker utilization |
| Column splits > 1 possible | Columnar partitioning | Fine-grained parallelism for wide data |

**Dynamic Strategy Selection Flow**

```mermaid
graph TD
    START["Operation Request<br/>(e.g., map_partitions)"]
    
    CHECK_DYN{"DynamicPartitioning<br/>enabled?"}
    
    BLOCKWISE["Block-wise Execution<br/>base_map_partitions()"]
    
    subgraph "Dynamic Mode"
        CHOOSE_AXIS{"Which axis closer<br/>to CPU count?"}
        
        AXIS0["axis = 0<br/>(row-wise)"]
        AXIS1["axis = 1<br/>(column-wise)"]
        
        CHECK_COL{"axis==0 and<br/>column_splits > 1?"}
        
        COLUMNAR["Columnar Partitioning<br/>map_partitions_joined_by_column()"]
        AXISWISE["Axis Partitioning<br/>map_axis_partitions()"]
    end
    
    RESULT["Execute and Return"]
    
    START --> CHECK_DYN
    CHECK_DYN -->|"No"| BLOCKWISE
    CHECK_DYN -->|"Yes"| CHOOSE_AXIS
    
    CHOOSE_AXIS -->|"partitions.shape[0]<br/>closer to CpuCount"| AXIS1
    CHOOSE_AXIS -->|"partitions.shape[1]<br/>closer to CpuCount"| AXIS0
    
    AXIS0 --> CHECK_COL
    AXIS1 --> AXISWISE
    
    CHECK_COL -->|"Yes"| COLUMNAR
    CHECK_COL -->|"No"| AXISWISE
    
    BLOCKWISE --> RESULT
    COLUMNAR --> RESULT
    AXISWISE --> RESULT
```

**Configuration:**

- **`DynamicPartitioning`** [modin/config/__init__.py](): Enable/disable dynamic mode
- **`CpuCount`** [modin/config/__init__.py](): Number of CPUs for parallelism decisions
- **`NPartitions`** [modin/config/__init__.py](): Default target partition count

**Broadcast Apply Behavior:**

For `broadcast_apply`, dynamic mode differs from `map_partitions`:
- Does NOT use columnar approach (slower for broadcast)
- Uses `broadcast_axis_partitions` with `axis=axis^1` and `broadcast_all=False`

**Sources:** [modin/core/dataframe/pandas/partitioning/partition_manager.py:684-769](), [modin/config/__init__.py:30-40]()

---

## Function Preprocessing

The partition manager preprocesses functions before execution to handle serialization, backend-specific wrapping, and persistent pickling.

**Preprocessing Pipeline**

```mermaid
graph LR
    INPUT["User Function"]
    
    CHECK{"Already<br/>preprocessed?"}
    
    PERSIST["PersistentPickle<br/>Optimization"]
    SERIALIZE["Partition Class<br/>preprocess_func()"]
    WRAPPED["Backend Wrapper<br/>(Ray/Dask specific)"]
    
    OUTPUT["Preprocessed Function<br/>Ready for execution"]
    
    INPUT --> CHECK
    CHECK -->|"Yes (is_future)"| OUTPUT
    CHECK -->|"No"| PERSIST
    
    PERSIST --> SERIALIZE
    SERIALIZE --> WRAPPED
    WRAPPED --> OUTPUT
```

**`preprocess_func` Method** [partition_manager.py:143-185]()

Key behaviors:
1. **Check if already preprocessed:** Skip if `_execution_wrapper.is_future(map_func)` returns True
2. **PersistentPickle optimization:** Temporarily enable persistent pickling to convert Modin objects to pandas once on main process rather than repeatedly on workers
3. **Delegate to partition class:** Call `_partition_class.preprocess_func(map_func)` for backend-specific serialization
4. **Return wrapped function:** Backend execution wrapper formats function for distributed execution

**PersistentPickle Behavior:**

```python
old_value = PersistentPickle.get()
need_update = not PersistentPickle.get() and Engine.get() != "Dask"
if need_update:
    PersistentPickle.put(True)
try:
    result = cls._partition_class.preprocess_func(map_func)
finally:
    if need_update:
        PersistentPickle.put(old_value)
```

This temporarily enables persistent pickling to optimize serialization of Modin objects in function closures. The Dask engine is excluded because it causes coroutine errors.

**Sources:** [modin/core/dataframe/pandas/partitioning/partition_manager.py:143-185]()

---

## Partition Utilities

The partition manager provides utility methods for creating and managing partition objects.

**Utility Methods**

| Method | Purpose | Returns |
|--------|---------|---------|
| `column_partitions(partitions, full_axis=True)` | Create column-wise virtual partitions | List of `_column_partitions_class` objects |
| `row_partitions(partitions)` | Create row-wise virtual partitions | List of `_row_partition_class` objects |
| `axis_partition(partitions, axis, full_axis=True)` | Create axis partitions (columns if axis=0, rows if axis=1) | List of axis partition objects |
| `materialize_futures(input_list)` | Materialize all futures in a list | List with futures replaced by values |
| `wait_partitions(partitions)` | Wait for partition computations to complete | None |
| `create_partition_from_metadata(dtypes=None, **metadata)` | Create partition containing empty DataFrame with metadata | NumPy 2D array with single partition |

**Virtual Partition Creation** [partition_manager.py:216-300]()

Virtual partitions group multiple block partitions for axis-wise operations:

```python
# Column partitions: one per column of the partition grid
column_parts = cls.column_partitions(partitions, full_axis=True)
# Each column_parts[i] wraps partitions[:, i] (all blocks in column i)

# Row partitions: one per row of the partition grid  
row_parts = cls.row_partitions(partitions)
# Each row_parts[i] wraps partitions[i, :] (all blocks in row i)
```

**Note:** Row partitions must always be `full_axis=True`. Virtual row partitions are not yet fully supported in Modin (see NotImplementedError at [partition_manager.py:290-295]()).

**Sources:** [modin/core/dataframe/pandas/partitioning/partition_manager.py:216-300](), [modin/core/dataframe/pandas/partitioning/partition_manager.py:113-140]()

---

## Benchmark Mode and Execution Control

The `@wait_computations_if_benchmark_mode` decorator ensures synchronous execution when benchmarking is enabled.

**Decorator Behavior** [partition_manager.py:52-92]()

```mermaid
graph TD
    CALL["Function Called<br/>(e.g., map_partitions)"]
    
    EXECUTE["Execute Function<br/>Get result partitions"]
    
    CHECK{"BenchmarkMode<br/>enabled?"}
    
    FINALIZE["finalize(partitions)<br/>Drain call queues"]
    WAIT["wait_partitions()<br/>Wait for completion"]
    
    RETURN["Return Result"]
    
    CALL --> EXECUTE
    EXECUTE --> CHECK
    
    CHECK -->|"Yes"| FINALIZE
    CHECK -->|"No"| RETURN
    
    FINALIZE --> WAIT
    WAIT --> RETURN
```

**Purpose:**

Without this decorator, partition operations may return immediately with lazy futures, making benchmarks measure queueing time rather than execution time. The decorator:

1. Calls `cls.finalize(partitions)` to drain all deferred call queues
2. Calls `cls.wait_partitions(partitions.flatten())` to wait for all tasks to complete
3. Ensures accurate benchmark measurements of actual execution time

**Applied Methods:**

All major partition manager methods are decorated:
- `broadcast_apply_select_indices`
- `base_broadcast_apply`
- `broadcast_axis_partitions`
- `base_map_partitions`
- `broadcast_apply`
- `map_partitions`
- `lazy_map_partitions`

**Sources:** [modin/core/dataframe/pandas/partitioning/partition_manager.py:52-92](), [modin/config/envvars.py]()

---

## Shuffle and Range Partitioning

For operations requiring data redistribution (like sorting), Modin uses shuffle functions to build range-based partitioning.

**Shuffle Interface** [dataframe/utils.py:35-108]()

```mermaid
graph LR
    subgraph "ShuffleFunctions Interface"
        SF["ShuffleFunctions<br/>(Abstract Base)"]
        
        SAMPLE["sample_fn(partition)<br/>Pick samples"]
        PIVOT["pivot_fn(samples)<br/>Determine quantiles"]
        SPLIT["split_fn(partition)<br/>Split by ranges"]
    end
    
    subgraph "Implementation"
        SSF["ShuffleSortFunctions<br/>(Concrete)"]
        
        PICK["pick_samples_for_quantiles()"]
        QUANT["pick_pivots_from_samples_for_sort()"]
        RANGES["split_partitions_using_pivots_for_sort()"]
    end
    
    SF --> SAMPLE
    SF --> PIVOT
    SF --> SPLIT
    
    SSF -.implements.-> SF
    
    SSF --> PICK
    SSF --> QUANT
    SSF --> RANGES
```

**Three-Phase Shuffle Process:**

1. **Sampling Phase (`sample_fn`):** Each partition samples data with probability `(1/m) * ln(n*t)` where:
   - `m = total_length / num_partitions`
   - `t = num_partitions`
   - `n = total_length`
   - Based on TeraSort algorithm

2. **Pivot Phase (`pivot_fn`):** Combine samples from all partitions and compute quantiles:
   - For numeric data: use `method="linear"` 
   - For object data: use `method="inverted_cdf"` to avoid arithmetic operations
   - Store pivots for splitting

3. **Split Phase (`split_fn`):** Partition data into bins defined by pivots:
   - Use `np.digitize()` for numeric data
   - Use `np.searchsorted()` for object data
   - Handle NA values separately
   - Support ascending/descending order

**Integration with Partition Manager:**

The `ShuffleFunctions` object is created by higher-level operations (e.g., sort in PandasDataframe) and its methods are passed to the partition manager for distributed execution.

**Sources:** [modin/core/dataframe/pandas/dataframe/utils.py:35-463]()

---

## Summary

The `PandasDataframePartitionManager` provides the core execution interface for distributed DataFrame operations:

| Capability | Key Methods | Strategy |
|------------|-------------|----------|
| **Independent Operations** | `map_partitions`, `lazy_map_partitions` | Block-wise or axis-wise depending on dynamic mode |
| **Binary Operations** | `broadcast_apply`, `broadcast_axis_partitions` | Efficient data broadcasting with minimal transfers |
| **Aggregations** | `groupby_reduce`, `map_axis_partitions` | MapReduce with tree reduction |
| **Data Redistribution** | ShuffleFunctions interface | TeraSort-inspired sampling and range partitioning |
| **Optimization** | Dynamic partitioning, function preprocessing | Adaptive execution based on data layout |

The partition manager abstracts backend differences, allowing the same high-level operations to execute on Ray, Dask, Unidist, or Python backends with backend-specific optimizations handled transparently.

**Sources:** [modin/core/dataframe/pandas/partitioning/partition_manager.py:95-769]()

---

# Page: Metadata Management

# Metadata Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/release_notes/release_notes-0.16.0.rst](docs/release_notes/release_notes-0.16.0.rst)
- [modin/core/dataframe/algebra/__init__.py](modin/core/dataframe/algebra/__init__.py)
- [modin/core/dataframe/algebra/default2pandas/groupby.py](modin/core/dataframe/algebra/default2pandas/groupby.py)
- [modin/core/dataframe/algebra/groupby.py](modin/core/dataframe/algebra/groupby.py)
- [modin/core/dataframe/pandas/dataframe/dataframe.py](modin/core/dataframe/pandas/dataframe/dataframe.py)
- [modin/core/dataframe/pandas/dataframe/utils.py](modin/core/dataframe/pandas/dataframe/utils.py)
- [modin/core/dataframe/pandas/metadata/__init__.py](modin/core/dataframe/pandas/metadata/__init__.py)
- [modin/core/dataframe/pandas/metadata/dtypes.py](modin/core/dataframe/pandas/metadata/dtypes.py)
- [modin/core/dataframe/pandas/metadata/index.py](modin/core/dataframe/pandas/metadata/index.py)
- [modin/core/dataframe/pandas/partitioning/partition_manager.py](modin/core/dataframe/pandas/partitioning/partition_manager.py)
- [modin/core/dataframe/pandas/utils.py](modin/core/dataframe/pandas/utils.py)
- [modin/tests/pandas/test_io.py](modin/tests/pandas/test_io.py)

</details>



This document explains how Modin manages metadata (index labels, column labels, dtypes, and partition dimensions) using lazy evaluation and caching strategies to minimize unnecessary computation and data transfer. The metadata management system is a critical component of the Distributed Execution Layer that enables query optimization and deferred computation.

For information about the partition structure and data distribution, see [PandasDataframe and Partition Structure](#4.1). For partition operations that utilize this metadata, see [Partition Manager Operations](#4.2).

---

## Overview

Modin's metadata management system provides lazy evaluation for dataframe metadata to avoid premature materialization of distributed data. The system consists of three primary components:

| Component | Purpose | Storage Format |
|-----------|---------|----------------|
| `ModinIndex` | Lazy index/column labels | `pandas.Index`, callable, or `PandasDataframe` reference |
| `ModinDtypes` | Lazy dtype information | `pandas.Series`, callable, or `DtypesDescriptor` |
| `DtypesDescriptor` | Partial dtype knowledge | Dictionary of known/unknown columns with optional defaults |

These components work together with caching mechanisms in `PandasDataframe` to minimize computation while maintaining accurate metadata for query planning.

**Sources:** [modin/core/dataframe/pandas/metadata/__init__.py:14-30](), [modin/core/dataframe/pandas/dataframe/dataframe.py:49-54]()

---

## Metadata Cache Architecture

```mermaid
graph TB
    subgraph PandasDataframe["PandasDataframe Metadata Caches"]
        INDEX["_index_cache: ModinIndex"]
        COLS["_columns_cache: ModinIndex"]
        DTYPES["_dtypes: ModinDtypes"]
        ROWLEN["_row_lengths_cache: list[int]"]
        COLWIDTH["_column_widths_cache: list[int]"]
        DEFIDX["_deferred_index: bool"]
        DEFCOL["_deferred_column: bool"]
    end
    
    subgraph Properties["Public Properties"]
        INDEX_PROP["index property"]
        COLS_PROP["columns property"]
        DTYPES_PROP["dtypes property"]
        ROWLEN_PROP["row_lengths property"]
        COLWIDTH_PROP["column_widths property"]
    end
    
    subgraph Materialization["Materialization Methods"]
        GET_INDEX["_get_index()"]
        GET_COLS["_get_columns()"]
        COMPUTE_DTYPES["_compute_dtypes()"]
        COMPUTE_LABELS["_compute_axis_labels_and_lengths()"]
    end
    
    subgraph Synchronization["Synchronization"]
        SYNC["synchronize_labels()"]
        PROPAGATE["_propagate_index_objs()"]
    end
    
    INDEX_PROP --> INDEX
    COLS_PROP --> COLS
    DTYPES_PROP --> DTYPES
    ROWLEN_PROP --> ROWLEN
    COLWIDTH_PROP --> COLWIDTH
    
    INDEX --> GET_INDEX
    COLS --> GET_COLS
    DTYPES --> COMPUTE_DTYPES
    
    GET_INDEX --> COMPUTE_LABELS
    GET_COLS --> COMPUTE_LABELS
    COMPUTE_DTYPES --> PARTITIONS["self._partitions"]
    
    DEFIDX --> SYNC
    DEFCOL --> SYNC
    SYNC --> PROPAGATE
    PROPAGATE --> PARTITIONS
```

The `PandasDataframe` class maintains several metadata caches that are lazily computed and synchronized with partitions as needed. The `_deferred_index` and `_deferred_column` flags track whether index/column synchronization is pending.

**Sources:** [modin/core/dataframe/pandas/dataframe/dataframe.py:116-123](), [modin/core/dataframe/pandas/dataframe/dataframe.py:916-933]()

---

## ModinIndex: Lazy Index Evaluation

`ModinIndex` wraps index or column labels with support for lazy evaluation. It can hold materialized `pandas.Index` objects, callables that compute indices on demand, or references to `PandasDataframe` objects from which indices are extracted.

### ModinIndex Internal State

```mermaid
graph LR
    subgraph ModinIndex["ModinIndex Internal State"]
        VALUE["_value"]
        AXIS["_axis: int"]
        DTYPES_CACHE["_dtypes: pandas.Series"]
        LENGTHS["_lengths_cache: list[int]"]
        INDEX_ID["_index_id: UUID"]
        LENGTHS_ID["_lengths_id: UUID"]
        IS_DEFAULT["_is_default_callable: bool"]
    end
    
    subgraph ValueTypes["_value Can Be"]
        PANDAS_IDX["pandas.Index<br/>(materialized)"]
        CALLABLE["callable() -> (Index, lengths)"]
        DF_REF["PandasDataframe reference<br/>(via callable)"]
        NONE["None<br/>(incomplete)"]
    end
    
    VALUE -.type.-> PANDAS_IDX
    VALUE -.type.-> CALLABLE
    VALUE -.type.-> DF_REF
    VALUE -.type.-> NONE
    
    subgraph Operations["Key Operations"]
        GET["get(return_lengths=False)"]
        IS_MAT["is_materialized property"]
        EQUALS["equals(other)"]
        UPDATE_REF["maybe_specify_new_frame_ref()"]
    end
    
    GET --> VALUE
    IS_MAT --> VALUE
    EQUALS --> INDEX_ID
    UPDATE_REF --> VALUE
```

**Sources:** [modin/core/dataframe/pandas/metadata/index.py:24-71]()

### ModinIndex Construction and Materialization

The `ModinIndex` constructor accepts different types of values:

| Input Type | Behavior | Use Case |
|------------|----------|----------|
| `pandas.Index` | Store directly as materialized | Known index labels |
| `PandasDataframe` | Create callable to extract from partitions | Computed indices (requires `axis` parameter) |
| `callable() -> (Index, list[int])` | Store callable for lazy evaluation | Custom index computation |
| `None` | Incomplete index, must call `maybe_specify_new_frame_ref()` | Placeholder for later completion |

When `get()` is called on an unmaterialized index, it invokes the callable and caches both the index and partition lengths:

```python
# From ModinIndex.get()
if callable(self._value):
    index, self._lengths_cache = self._value()
    self._value = ensure_index(index)
```

**Sources:** [modin/core/dataframe/pandas/metadata/index.py:47-70](), [modin/core/dataframe/pandas/metadata/index.py:177-205]()

### Index Comparison Optimization

`ModinIndex` uses unique identifiers (`_index_id` and `_lengths_id`) to enable fast equality checks without materialization:

```mermaid
sequenceDiagram
    participant Caller
    participant ModinIndex1 as ModinIndex (self)
    participant ModinIndex2 as ModinIndex (other)
    
    Caller->>ModinIndex1: equals(other)
    ModinIndex1->>ModinIndex2: Compare _index_id
    
    alt IDs match
        ModinIndex1-->>Caller: Return True (no materialization)
    else IDs differ
        ModinIndex1->>ModinIndex1: self.get()
        ModinIndex2->>ModinIndex2: other.get()
        ModinIndex1->>ModinIndex1: self._value.equals(other._value)
        ModinIndex1-->>Caller: Return comparison result
    end
```

The `compare_partition_lengths_if_possible()` method similarly compares `_lengths_id` before materializing length caches, enabling partition structure comparison without computing indices.

**Sources:** [modin/core/dataframe/pandas/metadata/index.py:207-262]()

### Frame Reference Updates

To prevent memory leaks from holding references to old `PandasDataframe` objects, `ModinIndex` provides `maybe_specify_new_frame_ref()` to update the internal dataframe reference without materialization:

```python
def maybe_specify_new_frame_ref(self, value, axis):
    # Only update if using default callable
    if not callable(self._value) or not self._is_default_callable:
        return self
    
    new_index = self.copy(copy_lengths=True)
    new_index._value = self._get_default_callable(value, axis)
    return new_index
```

This is called when creating new dataframe objects to ensure they reference themselves rather than parent frames.

**Sources:** [modin/core/dataframe/pandas/metadata/index.py:108-143]()

---

## ModinDtypes: Lazy Dtype Management

`ModinDtypes` wraps dtype information with lazy evaluation support. It can hold a materialized `pandas.Series` of dtypes, a `DtypesDescriptor` for partial dtype knowledge, or a callable that computes dtypes.

### ModinDtypes Structure

```mermaid
graph TB
    subgraph ModinDtypes["ModinDtypes"]
        VALUE_DT["_value"]
    end
    
    subgraph ValueTypes["_value Types"]
        SERIES["pandas.Series<br/>(column -> dtype)"]
        DESCRIPTOR["DtypesDescriptor<br/>(partial knowledge)"]
        CALLABLE["callable() -> pandas.Series"]
    end
    
    VALUE_DT -.type.-> SERIES
    VALUE_DT -.type.-> DESCRIPTOR
    VALUE_DT -.type.-> CALLABLE
    
    subgraph Methods["ModinDtypes Methods"]
        GET["get() -> pandas.Series"]
        IS_MAT["is_materialized property"]
        GET_SET["get_dtypes_set() -> set"]
        COPY["copy()"]
        SET_INDEX["set_index(new_columns)"]
        UPDATE_PARENT["maybe_specify_new_frame_ref()"]
    end
    
    GET --> VALUE_DT
    IS_MAT --> VALUE_DT
    GET_SET --> VALUE_DT
```

**Sources:** [modin/core/dataframe/pandas/metadata/dtypes.py:649-831]()

### Dtype Materialization

When `ModinDtypes.get()` is called, it materializes dtypes based on the internal representation:

1. **If `_value` is `pandas.Series`**: Return directly
2. **If `_value` is `DtypesDescriptor`**: Call `descriptor.materialize()` and convert to Series
3. **If `_value` is `callable`**: Invoke callable and cache result

The materialization process may trigger dtype computation from partitions via `PandasDataframe._compute_dtypes()`.

**Sources:** [modin/core/dataframe/pandas/metadata/dtypes.py:774-790]()

---

## DtypesDescriptor: Partial Dtype Knowledge

`DtypesDescriptor` represents partial dtype information, tracking which columns have known dtypes, which have unknown dtypes, and optional default dtypes for remaining columns. This enables dtype optimization when only some dtypes are known.

### DtypesDescriptor Components

| Attribute | Type | Purpose |
|-----------|------|---------|
| `_known_dtypes` | `dict[label, dtype]` | Columns with materialized dtypes |
| `_cols_with_unknown_dtypes` | `list[label]` | Columns requiring computation |
| `_remaining_dtype` | `dtype` or `None` | Default dtype for unlisted columns |
| `_schema_is_known` | `bool` | Whether all dtypes are known |
| `_columns_order` | `dict[int, label]` | Column position mapping |
| `_know_all_names` | `bool` | Whether all column names are known |
| `_parent_df` | `PandasDataframe` | Reference for computing missing dtypes |

**Sources:** [modin/core/dataframe/pandas/metadata/dtypes.py:31-135]()

### DtypesDescriptor Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Partial: Create with partial info
    Partial --> Extended: columns_order computed
    Extended --> Partial: New columns discovered
    Partial --> Materializing: materialize() called
    Materializing --> Computing: _materialize_cols_with_unknown_dtypes()
    Computing --> ApplyRemaining: Apply _remaining_dtype
    ApplyRemaining --> Complete: _schema_is_known = True
    Complete --> [*]
    
    note right of Partial
        _known_dtypes: {...}
        _cols_with_unknown_dtypes: [...]
        _remaining_dtype: dtype or None
        _schema_is_known: False
    end note
    
    note right of Complete
        _known_dtypes: complete dict
        _cols_with_unknown_dtypes: []
        _remaining_dtype: None
        _schema_is_known: True
    end note
```

**Sources:** [modin/core/dataframe/pandas/metadata/dtypes.py:396-441]()

### Dtype Descriptor Operations

**Lazy Subsetting** - `lazy_get(ids, numeric_index=False)` extracts a descriptor for column subset without materialization:

```python
result = {}
unknown_cols = []
for col in ids:
    if col in self._cols_with_unknown_dtypes:
        unknown_cols.append(col)
    elif col in self._known_dtypes:
        result[col] = self._known_dtypes[col]
    elif self._remaining_dtype is not None:
        result[col] = self._remaining_dtype
    else:
        unknown_cols.append(col)
```

**Concatenation** - `concat(values, axis)` combines descriptors:
- `axis=0`: Concatenate column names (like `pd.concat([df1, df2], axis=1)`)
- `axis=1`: Merge dtypes with union of columns (like `pd.concat([df1, df2], axis=0)`)

**Sources:** [modin/core/dataframe/pandas/metadata/dtypes.py:204-257](), [modin/core/dataframe/pandas/metadata/dtypes.py:548-627]()

---

## Metadata Caching in PandasDataframe

The `PandasDataframe` class maintains metadata caches that interact with the lazy evaluation system:

### Setting Metadata Caches

```mermaid
graph TB
    subgraph Setters["Cache Setter Methods"]
        SET_IDX["set_index_cache(index)"]
        SET_COLS["set_columns_cache(columns)"]
        SET_DTYPES["set_dtypes_cache(dtypes)"]
    end
    
    subgraph InputHandling["Input Type Handling"]
        MODIN_IDX["ModinIndex input"]
        PD_INDEX["pandas.Index/list input"]
        NONE_INPUT["None input"]
        
        MODIN_DT["ModinDtypes input"]
        PD_SERIES["pandas.Series input"]
        CALLABLE_DT["callable input"]
    end
    
    subgraph Actions["Actions Taken"]
        UPDATE_REF["maybe_specify_new_frame_ref()"]
        CREATE_MODIN["Create new ModinIndex/ModinDtypes"]
        CREATE_FROM_DF["Create from self reference"]
        CREATE_DESC["Create DtypesDescriptor"]
    end
    
    SET_IDX --> MODIN_IDX
    SET_IDX --> PD_INDEX
    SET_IDX --> NONE_INPUT
    
    MODIN_IDX --> UPDATE_REF
    PD_INDEX --> CREATE_MODIN
    NONE_INPUT --> CREATE_FROM_DF
    
    SET_DTYPES --> MODIN_DT
    SET_DTYPES --> PD_SERIES
    SET_DTYPES --> CALLABLE_DT
    SET_DTYPES --> NONE_INPUT
    
    NONE_INPUT --> CREATE_DESC
```

When setting dtypes cache to `None`, the system attempts to create a `DtypesDescriptor` with all columns marked as unknown, enabling partial dtype tracking:

```python
def set_dtypes_cache(self, dtypes):
    if dtypes is None and self.has_materialized_columns:
        self._dtypes = ModinDtypes(
            DtypesDescriptor(
                cols_with_unknown_dtypes=self.columns.tolist(),
                parent_df=self
            )
        )
```

**Sources:** [modin/core/dataframe/pandas/dataframe/dataframe.py:415-438](), [modin/core/dataframe/pandas/dataframe/dataframe.py:517-547]()

### Accessing Metadata

Properties like `index`, `columns`, and `dtypes` trigger materialization when needed:

```mermaid
sequenceDiagram
    participant User
    participant DataFrame as PandasDataframe
    participant Cache as _index_cache
    participant Compute as _compute_axis_labels_and_lengths
    participant PM as PartitionManager
    
    User->>DataFrame: df.index
    DataFrame->>DataFrame: _get_index()
    
    alt has_index_cache
        DataFrame->>Cache: get(return_lengths=True)
        Cache-->>DataFrame: (index, lengths)
    else no cache
        DataFrame->>Compute: _compute_axis_labels_and_lengths(axis=0)
        Compute->>PM: get_indices(axis=0, partitions)
        PM-->>Compute: (new_index, internal_idx)
        Compute-->>DataFrame: (index, lengths)
        DataFrame->>DataFrame: set_index_cache(index)
    end
    
    DataFrame->>DataFrame: Update _row_lengths_cache if None
    DataFrame-->>User: return index
```

**Sources:** [modin/core/dataframe/pandas/dataframe/dataframe.py:726-742](), [modin/core/dataframe/pandas/dataframe/dataframe.py:841-863]()

---

## Deferred Label Synchronization

Modin uses deferred synchronization to batch index and column updates. When labels change, the `synchronize_labels()` method sets deferred flags instead of immediately updating all partitions.

### Synchronization Mechanism

```mermaid
graph TB
    subgraph TriggerSync["Synchronization Triggers"]
        SET_IDX["_set_index(new_index)"]
        SET_COLS["_set_columns(new_columns)"]
    end
    
    subgraph DeferredFlags["Deferred Flags"]
        DEF_IDX["_deferred_index = True"]
        DEF_COL["_deferred_column = True"]
    end
    
    subgraph Propagation["Propagation (Lazy)"]
        PROPAGATE["_propagate_index_objs(axis)"]
        ADD_CALLS["Add set_axis to partition call queues"]
    end
    
    subgraph Decorators["Lazy Decorator"]
        LAZY_DEC["@lazy_metadata_decorator"]
        CHECK_FLAGS["Check deferred flags"]
        CALL_PROPAGATE["Call _propagate_index_objs"]
    end
    
    SET_IDX --> DEF_IDX
    SET_COLS --> DEF_COL
    
    DEF_IDX --> LAZY_DEC
    DEF_COL --> LAZY_DEC
    
    LAZY_DEC --> CHECK_FLAGS
    CHECK_FLAGS --> CALL_PROPAGATE
    CALL_PROPAGATE --> PROPAGATE
    
    PROPAGATE --> ADD_CALLS
```

The `@lazy_metadata_decorator` checks deferred flags before executing operations and calls `_propagate_index_objs()` if synchronization is pending.

**Sources:** [modin/core/dataframe/pandas/dataframe/dataframe.py:916-933](), [modin/core/dataframe/pandas/dataframe/utils.py:622-680]()

### Label Propagation Implementation

The `_propagate_index_objs()` method adds `set_axis` calls to partition call queues without immediate execution:

```python
def _propagate_index_objs(self, axis=None):
    cum_row_lengths = np.cumsum([0] + self.row_lengths)
    cum_col_widths = np.cumsum([0] + self.column_widths)
    
    for i in range(len(self._partitions)):
        for j in range(len(self._partitions[i])):
            self._partitions[i][j] = self._partitions[i][j].add_to_apply_calls(
                apply_idx_objs,
                idx=self.index[slice(cum_row_lengths[i], cum_row_lengths[i + 1])],
                cols=self.columns[slice(cum_col_widths[j], cum_col_widths[j + 1])],
                length=self.row_lengths[i],
                width=self.column_widths[j],
            )
```

This approach batches label updates with other operations, reducing communication overhead.

**Sources:** [modin/core/dataframe/pandas/dataframe/dataframe.py:934-1038]()

---

## Metadata in Partition Operations

Partition operations utilize cached metadata to avoid unnecessary computation:

### Length Caching

Row lengths and column widths are cached at the `PandasDataframe` level:

```python
@property
def row_lengths(self):
    if self._row_lengths_cache is None:
        row_parts = self._partitions.T[0]
        self._row_lengths_cache = self._get_lengths(row_parts, Axis.ROW_WISE)
    return self._row_lengths_cache
```

These caches enable efficient partition slicing and rebalancing without querying partition dimensions.

**Sources:** [modin/core/dataframe/pandas/dataframe/dataframe.py:241-257](), [modin/core/dataframe/pandas/dataframe/dataframe.py:294-310]()

### Dtype Optimization

Operations that preserve or can infer dtypes avoid recomputation:

1. **Binary operations with scalar**: If result dtype is known (e.g., comparison always returns bool), set dtypes without materialization
2. **Concatenation**: Merge `DtypesDescriptor` objects to preserve partial dtype knowledge
3. **Column selection**: Use `DtypesDescriptor.lazy_get()` to extract subset descriptors

**Sources:** [modin/core/dataframe/pandas/dataframe/dataframe.py:440-471](), [modin/core/dataframe/pandas/metadata/dtypes.py:548-627]()

### Metadata Validation

The `_validate_axes_lengths()` method ensures metadata consistency:

```python
def _validate_axes_lengths(self):
    if self._row_lengths_cache is not None and self.has_materialized_index:
        num_rows = sum(self._row_lengths_cache)
        if num_rows > 0:
            ErrorMessage.catch_bugs_and_request_email(
                num_rows != len(self.index),
                f"Row lengths: {num_rows} != {len(self.index)}"
            )
```

This catches mismatches between cached partition dimensions and materialized indices.

**Sources:** [modin/core/dataframe/pandas/dataframe/dataframe.py:191-228]()

---

## Optimization Strategies

### Avoiding Index Materialization

Several operations use `has_materialized_index` checks to avoid triggering index computation:

```python
def __len__(self):
    if self.has_materialized_index:
        _len = len(self.index)
    else:
        _len = sum(self.row_lengths)  # Use cached lengths
    return _len
```

Operations like `take_2d_labels_or_positional` are decorated with `@lazy_metadata_decorator(apply_axis=None)` to defer index propagation.

**Sources:** [modin/core/dataframe/pandas/dataframe/dataframe.py:280-292](), [modin/core/dataframe/pandas/dataframe/dataframe.py:1040-1047]()

### Empty Partition Filtering

The `_filter_empties()` method removes empty partitions and updates metadata caches:

```python
def _filter_empties(self, compute_metadata=True):
    if not compute_metadata and (
        self._row_lengths_cache is None or self._column_widths_cache is None
    ):
        return  # Avoid triggering computation
    
    new_col_widths = [w for w in self.column_widths if w != 0]
    new_row_lengths = [r for r in self.row_lengths if r != 0]
    
    # Reset lengths_id if partitioning changed
    if new_col_widths != self.column_widths:
        self.set_columns_cache(self.copy_columns_cache(copy_lengths=False))
```

This optimization prevents processing empty data while maintaining accurate dimension caches.

**Sources:** [modin/core/dataframe/pandas/dataframe/dataframe.py:865-914]()

### Metadata Copying

Copy operations preserve lazy state when possible:

```python
def copy_dtypes_cache(self):
    if self.has_dtypes_cache:
        dtypes_cache = self._dtypes.copy()  # Preserves descriptor state
    return dtypes_cache

def copy_index_cache(self, copy_lengths=False):
    if self.has_index_cache:
        idx_cache = self._index_cache.copy(copy_lengths)  # Preserves lazy callable
    return idx_cache
```

The `copy_lengths` parameter enables selective propagation of partition dimension information.

**Sources:** [modin/core/dataframe/pandas/dataframe/dataframe.py:379-391](), [modin/core/dataframe/pandas/dataframe/dataframe.py:588-606]()

---

## Integration with Query Compiler

The query compiler layer interacts with metadata through the `PandasDataframe`:

```mermaid
graph TB
    subgraph QC["PandasQueryCompiler"]
        MODIN_FRAME["_modin_frame: PandasDataframe"]
        INDEX_PROP["index property"]
        COLS_PROP["columns property"]
        DTYPES_PROP["dtypes property"]
    end
    
    subgraph Frame["PandasDataframe"]
        INDEX_CACHE["_index_cache"]
        COLS_CACHE["_columns_cache"]
        DTYPES_CACHE["_dtypes"]
    end
    
    subgraph LazyWrappers["Lazy Wrappers"]
        MODIN_IDX["ModinIndex"]
        MODIN_DT["ModinDtypes"]
        DESC["DtypesDescriptor"]
    end
    
    MODIN_FRAME --> INDEX_CACHE
    MODIN_FRAME --> COLS_CACHE
    MODIN_FRAME --> DTYPES_CACHE
    
    INDEX_CACHE --> MODIN_IDX
    COLS_CACHE --> MODIN_IDX
    DTYPES_CACHE --> MODIN_DT
    DTYPES_CACHE --> DESC
    
    INDEX_PROP --> MODIN_FRAME
    COLS_PROP --> MODIN_FRAME
    DTYPES_PROP --> MODIN_FRAME
```

Query compiler operations that create new frames update metadata appropriately:

```python
def new_qc_from_result(result_df):
    # Update proxy references to prevent memory leaks
    dtypes = result_df._maybe_update_proxies(result_df._dtypes)
    result_df.set_dtypes_cache(dtypes)
    return PandasQueryCompiler(result_df)
```

**Sources:** [modin/core/dataframe/pandas/dataframe/dataframe.py:393-413](), [modin/core/storage_formats/pandas/query_compiler.py]()

---

## Summary

Modin's metadata management system provides:

1. **Lazy Evaluation**: Metadata is computed only when needed via callable wrappers and deferred flags
2. **Partial Knowledge**: `DtypesDescriptor` tracks known, unknown, and default dtypes separately
3. **Efficient Comparison**: UUID-based identity checks avoid materialization for equality tests
4. **Batched Synchronization**: Label propagation is deferred and batched with other operations
5. **Memory Management**: Frame references are updated to prevent holding stale dataframes in memory
6. **Dimension Caching**: Row lengths and column widths are cached separately from index labels

This design minimizes data transfer and computation while maintaining accurate metadata for query optimization and distributed execution planning.

**Sources:** [modin/core/dataframe/pandas/metadata/__init__.py:14-30](), [modin/core/dataframe/pandas/dataframe/dataframe.py:82-189]()

---

# Page: Backend System

# Backend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [modin/__init__.py](modin/__init__.py)
- [modin/__main__.py](modin/__main__.py)
- [modin/_version.py](modin/_version.py)
- [modin/conftest.py](modin/conftest.py)
- [modin/core/storage_formats/base/query_compiler_calculator.py](modin/core/storage_formats/base/query_compiler_calculator.py)
- [modin/core/storage_formats/pandas/query_compiler_caster.py](modin/core/storage_formats/pandas/query_compiler_caster.py)
- [modin/pandas/api/extensions/extensions.py](modin/pandas/api/extensions/extensions.py)
- [modin/tests/pandas/extensions/conftest.py](modin/tests/pandas/extensions/conftest.py)
- [modin/tests/pandas/extensions/test_base_extensions.py](modin/tests/pandas/extensions/test_base_extensions.py)
- [modin/tests/pandas/extensions/test_dataframe_extensions.py](modin/tests/pandas/extensions/test_dataframe_extensions.py)
- [modin/tests/pandas/extensions/test_pd_extensions.py](modin/tests/pandas/extensions/test_pd_extensions.py)
- [modin/tests/pandas/extensions/test_series_extensions.py](modin/tests/pandas/extensions/test_series_extensions.py)
- [modin/tests/pandas/native_df_interoperability/test_compiler_caster.py](modin/tests/pandas/native_df_interoperability/test_compiler_caster.py)
- [versioneer.py](versioneer.py)

</details>



## Purpose and Scope

The Backend System manages Modin's multi-engine architecture, enabling dynamic selection and switching between different distributed execution engines (Ray, Dask, Unidist, Python, Native). This system provides the infrastructure for cost-based backend optimization and extensibility through backend-specific implementations.

This page covers the overall backend architecture and registration mechanisms. For details on specific aspects:
- For configuration and selection of engines, see [Engine Configuration and Selection](#5.1)
- For automatic switching and cost calculation, see [Backend Switching and Cost Calculation](#5.2)
- For registering backend-specific implementations, see [API Extensions System](#5.3)
- For configuration parameters, see [Configuration System](#7)

## Backend Architecture Overview

```mermaid
graph TB
    subgraph "Configuration Layer"
        ENV[Environment Variables<br/>MODIN_ENGINE, MODIN_BACKEND]
        API[Programmatic API<br/>set_execution, Engine.put]
        AUTO[Auto-detection]
    end
    
    subgraph "Backend Management"
        BACKEND[Backend Parameter]
        ENGINE[Engine Parameter]
        STORAGE[StorageFormat Parameter]
        EXEC[Execution namedtuple<br/>engine + storage_format]
    end
    
    subgraph "Query Compiler Layer"
        QCC[QueryCompilerCaster<br/>Mixin for switching]
        PIN[Backend Pinning State<br/>_pinned flag]
        METHODS[set_backend<br/>get_backend<br/>pin_backend]
    end
    
    subgraph "Factory System"
        FACTORY[BaseFactory subclasses]
        IO[IO Classes with<br/>query_compiler_cls]
        DISPATCHER[FactoryDispatcher]
    end
    
    subgraph "Cost Calculation"
        BCC[BackendCostCalculator]
        COSTS[stay_cost<br/>move_to_cost<br/>move_to_me_cost]
    end
    
    subgraph "Backend Engines"
        RAY[Ray Backend]
        DASK[Dask Backend]
        UNIDIST[Unidist Backend]
        PYTHON[Python Backend]
        NATIVE[Native Backend]
    end
    
    ENV --> BACKEND
    API --> BACKEND
    AUTO --> ENGINE
    
    BACKEND --> EXEC
    ENGINE --> EXEC
    STORAGE --> EXEC
    
    EXEC --> FACTORY
    FACTORY --> IO
    FACTORY --> QCC
    
    QCC --> PIN
    QCC --> METHODS
    QCC --> BCC
    
    BCC --> COSTS
    
    DISPATCHER --> FACTORY
    DISPATCHER --> RAY
    DISPATCHER --> DASK
    DISPATCHER --> UNIDIST
    DISPATCHER --> PYTHON
    DISPATCHER --> NATIVE
```

**Backend Architecture Overview**

The backend system operates through several coordinated layers: configuration sources feed into backend parameters, which determine the factory and query compiler used. The QueryCompilerCaster mixin provides switching capabilities, while BackendCostCalculator evaluates optimal backend choices.

Sources: [modin/__init__.py:37-66](), [modin/core/storage_formats/pandas/query_compiler_caster.py:161-326](), [modin/core/storage_formats/base/query_compiler_calculator.py:76-332]()

## Supported Backends

Modin supports five execution backends, each with different characteristics:

| Backend | Engine | Storage Format | Description | Use Case |
|---------|--------|----------------|-------------|----------|
| **Ray** | Ray | Pandas | Ray-based distributed execution | Production distributed computing |
| **Dask** | Dask | Pandas | Dask-based distributed execution | Integration with Dask ecosystem |
| **Unidist** | Unidist | Pandas | MPI-based distributed execution | HPC environments |
| **Python** | Python | Pandas/Base | Single-threaded pandas fallback | Testing and small datasets |
| **Native** | Native | Native | Small data optimization | Automatic fallback for small data |

Sources: [README.md:129-167](), [modin/tests/pandas/native_df_interoperability/test_compiler_caster.py:342-358]()

## Core Backend Components

### QueryCompilerCaster

`QueryCompilerCaster` is an abstract base class that provides backend switching capabilities to query compilers and user-facing objects (DataFrame, Series).

```mermaid
graph TB
    QCC[QueryCompilerCaster<br/>Abstract Base Class]
    
    subgraph "Abstract Methods"
        GET_QC["_get_query_compiler()<br/>Returns: BaseQueryCompiler"]
        IS_PIN["is_backend_pinned()<br/>Returns: bool"]
        SET_PIN["_set_backend_pinned(pinned, inplace)<br/>Updates pin state"]
        GET_BE["get_backend()<br/>Returns: str"]
        SET_BE["set_backend(backend, inplace)<br/>Switches backend"]
        COPY["_copy_into(other)<br/>Copies data"]
    end
    
    subgraph "Concrete Methods"
        PIN["pin_backend(inplace)<br/>Prevents auto-switching"]
        UNPIN["unpin_backend(inplace)<br/>Allows auto-switching"]
        MOVE["move_to(backend, inplace)<br/>Alias for set_backend"]
        GET_EXT["_get_extension(name, extensions)<br/>Retrieves extension"]
    end
    
    subgraph "Subclasses"
        BPD[BasePandasDataset]
        DF[DataFrame]
        SER[Series]
    end
    
    QCC --> GET_QC
    QCC --> IS_PIN
    QCC --> SET_PIN
    QCC --> GET_BE
    QCC --> SET_BE
    QCC --> COPY
    
    QCC --> PIN
    QCC --> UNPIN
    QCC --> MOVE
    QCC --> GET_EXT
    
    BPD -.inherits.-> QCC
    DF -.inherits.-> BPD
    SER -.inherits.-> BPD
```

**QueryCompilerCaster Class Hierarchy**

The `QueryCompilerCaster` mixin is applied to classes via `__init_subclass__`, which automatically wraps all methods with argument casting logic.

Sources: [modin/core/storage_formats/pandas/query_compiler_caster.py:161-326]()

### Backend Registration and Factories

Backends are registered through a factory system that associates execution configurations with factory classes:

```mermaid
graph TB
    subgraph "Backend Registration"
        REG["Backend.register_backend(name, execution)"]
        EXEC["Execution(engine, storage_format)"]
    end
    
    subgraph "Factory Creation"
        FACTORY["CustomFactory extends BaseFactory"]
        IO["CustomIO extends BaseIO"]
        QC["CustomQueryCompiler"]
    end
    
    subgraph "Registration in factories module"
        SET_ATTR["setattr(factories, name+'Factory', CustomFactory)"]
        ENGINE_OPT["Engine.add_option(name)"]
    end
    
    subgraph "Factory Retrieval"
        GET_FACT["FactoryDispatcher.get_factory()"]
        PREPARE["Factory.prepare()"]
        IO_CLS["factory.io_cls"]
    end
    
    REG --> EXEC
    FACTORY --> IO
    IO --> QC
    
    FACTORY --> SET_ATTR
    EXEC --> ENGINE_OPT
    
    GET_FACT --> PREPARE
    PREPARE --> IO_CLS
```

**Backend Registration Flow**

Example backend registration from test code:

```python
# Register backend components
class CustomQueryCompiler(NativeQueryCompiler):
    def get_backend(self) -> str:
        return "CustomBackend"

class CustomIO(BaseIO):
    query_compiler_cls = CustomQueryCompiler

class CustomFactory(BaseFactory):
    @classmethod
    def prepare(cls):
        cls.io_cls = CustomIO

# Register in factories module
setattr(factories, "CustomBackendFactory", CustomFactory)

# Register execution mapping
Engine.add_option("CustomEngine")
Backend.register_backend(
    "CustomBackend",
    Execution(engine="CustomEngine", storage_format="Native")
)
```

Sources: [modin/conftest.py:224-238](), [modin/tests/pandas/native_df_interoperability/test_compiler_caster.py:324-358](), [modin/tests/pandas/extensions/conftest.py:23-49]()

## Backend Switching State Machine

Objects can be in different states with respect to backend switching:

```mermaid
stateDiagram-v2
    [*] --> Unpinned: Create object
    Unpinned --> Pinned: pin_backend()
    Pinned --> Unpinned: unpin_backend()
    
    Unpinned --> Switching: Auto-switch conditions met
    Switching --> Unpinned: Switch complete
    
    Unpinned --> Manual: set_backend() called
    Manual --> Unpinned: Switch complete
    
    Pinned --> Pinned: set_backend() has no effect<br/>on pinned state
    
    note right of Unpinned
        AutoSwitchBackend enabled:
        - Pre-op switching
        - Post-op switching
        - Cost-based optimization
    end note
    
    note right of Pinned
        AutoSwitchBackend disabled OR
        pin_backend() called:
        - No automatic switching
        - Manual set_backend() still works
    end note
```

**Backend Pinning State Machine**

Backend pinning prevents automatic backend switching while still allowing manual switches via `set_backend()`. This is controlled by the `_pinned` flag on objects.

Sources: [modin/core/storage_formats/pandas/query_compiler_caster.py:198-259](), [modin/tests/pandas/native_df_interoperability/test_compiler_caster.py:754-776]()

## Backend Selection Through set_execution

The `set_execution` function provides synchronized setting of engine and storage format:

```mermaid
sequenceDiagram
    participant User
    participant set_execution
    participant Engine
    participant StorageFormat
    participant Backend
    
    User->>set_execution: set_execution(engine, storage_format)
    
    alt engine is not None
        set_execution->>Engine: _put_nocallback(engine)
        Engine-->>set_execution: old_engine
    end
    
    alt storage_format is not None
        set_execution->>StorageFormat: _put_nocallback(storage_format)
        StorageFormat-->>set_execution: old_storage_format
    end
    
    alt old_engine is not None
        set_execution->>Engine: _check_callbacks(old_engine)
    end
    
    alt old_storage_format is not None
        set_execution->>StorageFormat: _check_callbacks(old_storage_format)
    end
    
    set_execution->>Backend: get()
    Backend-->>set_execution: old_backend
    
    set_execution->>Backend: get_backend_for_execution(Execution(engine, storage_format))
    Backend-->>set_execution: new_backend
    
    set_execution->>Backend: _put_nocallback(new_backend)
    set_execution->>Backend: _check_callbacks(old_backend)
    
    set_execution-->>User: (old_engine, old_storage_format)
```

**set_execution Synchronization Flow**

The function ensures that both Engine and StorageFormat are set before triggering callbacks, preventing inconsistent intermediate states.

Sources: [modin/__init__.py:37-66]()

## Active Backend Management

The Backend parameter maintains a list of active backends that are candidates for automatic switching:

```mermaid
graph LR
    subgraph "Backend Management"
        ACTIVE["Backend.get_active_backends()<br/>Returns: list[str]"]
        SET["Backend.set_active_backends(backends)"]
        NORMALIZE["Backend.normalize(backend)<br/>Title-cases backend name"]
    end
    
    subgraph "Filtering"
        ALL["all_switchable_backends()"]
        FILTER["Filter out Ray, Dask, Unidist"]
    end
    
    subgraph "Usage"
        CALC["BackendCostCalculator"]
        PRE["Pre-op switch evaluation"]
        POST["Post-op switch evaluation"]
    end
    
    ACTIVE --> ALL
    ALL --> FILTER
    FILTER --> CALC
    
    SET --> ACTIVE
    NORMALIZE --> ACTIVE
    
    CALC --> PRE
    CALC --> POST
```

**Active Backend Management**

By default, Ray, Dask, and Unidist are filtered from automatic switching considerations to avoid initializing distributed engines unnecessarily.

Sources: [modin/core/storage_formats/base/query_compiler_calculator.py:35-54](), [modin/tests/pandas/native_df_interoperability/test_compiler_caster.py:376-398]()

## Execution Configuration Components

The configuration system uses several synchronized parameters:

```mermaid
graph TB
    subgraph "Configuration Parameters"
        ENGINE["Engine Parameter<br/>Values: Ray, Dask, Unidist, Python, Native"]
        STORAGE["StorageFormat Parameter<br/>Values: Pandas, Native, Base"]
        BACKEND["Backend Parameter<br/>Combined engine+storage"]
    end
    
    subgraph "Execution Namedtuple"
        EXEC["Execution(engine, storage_format)"]
    end
    
    subgraph "Synchronization"
        SYNC["Bidirectional synchronization<br/>Engine ↔ Backend<br/>StorageFormat ↔ Backend"]
    end
    
    ENGINE --> EXEC
    STORAGE --> EXEC
    EXEC --> BACKEND
    
    ENGINE --> SYNC
    STORAGE --> SYNC
    BACKEND --> SYNC
```

**Configuration Parameter Synchronization**

The Engine, StorageFormat, and Backend parameters maintain synchronized state through bidirectional mappings. When one is updated, the others are automatically updated to maintain consistency.

Sources: [modin/__init__.py:37-66]()

## Backend Context Management

Backend switching can be controlled through configuration contexts:

```python
from modin.config import context as config_context

# Temporarily switch backend for a block of code
with config_context(Backend="Pandas"):
    df = pd.DataFrame([1, 2, 3])
    # df uses Pandas backend
    
# df retains Pandas backend outside context
# New operations use default backend

# Disable auto-switching temporarily
with config_context(AutoSwitchBackend=False):
    df1 = pd.DataFrame([1, 2, 3])  # Backend1
    df2 = pd.DataFrame([4, 5, 6])  # Backend2
    result = pd.concat([df1, df2])  # No auto-switching
```

Sources: [modin/tests/pandas/native_df_interoperability/test_compiler_caster.py:376-398](), [modin/tests/pandas/extensions/test_dataframe_extensions.py:110-158]()

## Backend Representation in Query Compilers

Each query compiler implementation provides backend identification:

```mermaid
classDiagram
    class BaseQueryCompiler {
        <<abstract>>
        +get_backend() str
        +stay_cost(api_cls_name, operation, arguments) float
        +move_to_cost(other_qc_type, api_cls_name, operation, arguments) float
        +move_to_me_cost(other_qc, api_cls_name, operation, arguments)$ float
        +max_cost()$ float
    }
    
    class PandasQueryCompiler {
        +get_backend() str
        storage_format = "Pandas"
    }
    
    class NativeQueryCompiler {
        +get_backend() str
        storage_format = "Native"
    }
    
    class CloudQC {
        +get_backend() "Cloud"
        +move_to_cost(...) QCCoercionCost
        +stay_cost(...) QCCoercionCost
        +max_cost()$ QCCoercionCost
    }
    
    class ClusterQC {
        +get_backend() "Cluster"
        +move_to_cost(...) QCCoercionCost
    }
    
    BaseQueryCompiler <|-- PandasQueryCompiler
    BaseQueryCompiler <|-- NativeQueryCompiler
    NativeQueryCompiler <|-- CloudQC
    NativeQueryCompiler <|-- ClusterQC
```

**Query Compiler Backend Identification**

Each query compiler implementation overrides `get_backend()` to return its backend identifier. The costing methods enable intelligent backend switching decisions.

Sources: [modin/tests/pandas/native_df_interoperability/test_compiler_caster.py:66-255]()

## Backend Extensions Dictionary

Each QueryCompilerCaster subclass maintains an extensions dictionary mapping backend names to implementations:

```mermaid
graph TB
    subgraph "Extensions Dictionary Structure"
        EXT_DICT["_extensions: defaultdict"]
        NONE_KEY["None key<br/>Default implementation<br/>for all backends"]
        BACKEND_KEYS["Backend-specific keys<br/>'Pandas', 'Ray', 'Native', etc."]
    end
    
    subgraph "Method Resolution Order"
        LOOKUP["_get_extension(name, extensions)"]
        CHECK_BACKEND["Check extensions[backend][name]"]
        CHECK_DEFAULT["Check extensions[None][name]"]
        SENTINEL["Return sentinel if not found"]
    end
    
    subgraph "Method Wrapping"
        WRAPPER["wrap_function_in_argument_caster()"]
        DISPATCH["Dispatches to correct<br/>backend implementation"]
    end
    
    EXT_DICT --> NONE_KEY
    EXT_DICT --> BACKEND_KEYS
    
    LOOKUP --> CHECK_BACKEND
    CHECK_BACKEND --> CHECK_DEFAULT
    CHECK_DEFAULT --> SENTINEL
    
    WRAPPER --> LOOKUP
```

**Extensions Dictionary and Method Resolution**

When a method is called, the wrapper looks up the implementation in extensions[backend] first, then falls back to extensions[None] for default implementation.

Sources: [modin/core/storage_formats/pandas/query_compiler_caster.py:327-350](), [modin/pandas/api/extensions/extensions.py:36-132]()

## Relationship to Configuration System

The Backend System is tightly integrated with Modin's configuration system:

- **Engine Parameter**: Controls which distributed engine to use
- **StorageFormat Parameter**: Controls data storage format
- **Backend Parameter**: Combined engine+storage configuration
- **AutoSwitchBackend Parameter**: Enables/disables automatic backend switching
- **BackendMergeCastInPlace Parameter**: Controls in-place casting during merge operations
- **BackendJoinConsiderAllBackends Parameter**: Whether to consider all backends for join operations

For full details on configuration parameters and their interactions, see [Configuration System](#7).

Sources: [modin/core/storage_formats/pandas/query_compiler_caster.py:34](), [modin/core/storage_formats/base/query_compiler_calculator.py:26]()

---

# Page: Engine Configuration and Selection

# Engine Configuration and Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/flow/modin/config.rst](docs/flow/modin/config.rst)
- [modin/__init__.py](modin/__init__.py)
- [modin/__main__.py](modin/__main__.py)
- [modin/_version.py](modin/_version.py)
- [modin/config/__init__.py](modin/config/__init__.py)
- [modin/config/envvars.py](modin/config/envvars.py)
- [modin/config/pubsub.py](modin/config/pubsub.py)
- [modin/tests/config/test_envvars.py](modin/tests/config/test_envvars.py)
- [modin/tests/config/test_parameter.py](modin/tests/config/test_parameter.py)
- [modin/tests/pandas/test_groupby.py](modin/tests/pandas/test_groupby.py)
- [modin/tests/pandas/utils.py](modin/tests/pandas/utils.py)
- [versioneer.py](versioneer.py)

</details>



This page documents Modin's engine configuration system, which allows users to select and configure the distributed execution engine that powers their pandas operations. The system supports multiple engines (Ray, Dask, Unidist, Python, Native) and provides flexible configuration through environment variables or programmatic API.

For information about automatic backend switching based on workload characteristics, see [Backend Switching and Cost Calculation](#5.2). For details about the distributed execution layer that uses these engines, see [PandasDataframe and Partition Structure](#4.1) and [Partition Manager Operations](#4.2).

## Supported Engines

Modin supports five execution engines, each with different characteristics and use cases:

| Engine | Description | Initialization Required | Typical Use Case |
|--------|-------------|------------------------|------------------|
| `Ray` | Distributed execution using Ray | Yes | Production workloads, cluster computing |
| `Dask` | Distributed execution using Dask | Yes | Integration with existing Dask workflows |
| `Unidist` | Distributed execution using Unidist (MPI backend) | Yes | HPC environments with MPI |
| `Python` | Single-threaded execution using Python multiprocessing | No | Testing, debugging |
| `Native` | Delegates directly to pandas | No | Small data fallback, compatibility mode |

**Engine Selection Diagram**

```mermaid
graph TB
    subgraph "Engine Types"
        RAY["Ray Engine<br/>('Ray')<br/>Distributed, cluster-capable"]
        DASK["Dask Engine<br/>('Dask')<br/>Distributed, integrates with Dask ecosystem"]
        UNIDIST["Unidist Engine<br/>('Unidist')<br/>MPI-based for HPC"]
        PYTHON["Python Engine<br/>('Python')<br/>Single-node, no initialization"]
        NATIVE["Native Engine<br/>('Native')<br/>Direct pandas delegation"]
    end
    
    subgraph "Characteristics"
        INIT_REQ["Requires Initialization:<br/>Ray, Dask, Unidist"]
        NO_INIT["No Initialization:<br/>Python, Native<br/>(NOINIT_ENGINES)"]
    end
    
    subgraph "Storage Formats"
        PANDAS_FMT["Pandas Storage Format<br/>Used with Ray, Dask, Unidist, Python"]
        NATIVE_FMT["Native Storage Format<br/>Used with Native engine"]
    end
    
    RAY --> INIT_REQ
    DASK --> INIT_REQ
    UNIDIST --> INIT_REQ
    PYTHON --> NO_INIT
    NATIVE --> NO_INIT
    
    RAY --> PANDAS_FMT
    DASK --> PANDAS_FMT
    UNIDIST --> PANDAS_FMT
    PYTHON --> PANDAS_FMT
    NATIVE --> NATIVE_FMT
```

Sources: [modin/config/envvars.py:195-333](), [modin/config/envvars.py:335-395](), [README.md:129-167]()

## Configuration Architecture

The engine configuration system consists of three main classes that work together:

**Configuration Class Relationships**

```mermaid
graph TB
    subgraph "Configuration Classes"
        ENGINE["Engine<br/>(MODIN_ENGINE)<br/>choices: Ray, Dask, Python, Unidist, Native"]
        STORAGE["StorageFormat<br/>(MODIN_STORAGE_FORMAT)<br/>choices: Pandas, Native<br/>default: Pandas"]
        BACKEND["Backend<br/>(MODIN_BACKEND)<br/>choices: Ray, Dask, Python_Test, Unidist, Pandas"]
    end
    
    subgraph "Execution Namedtuple"
        EXEC["Execution(storage_format, engine)<br/>Immutable pairing"]
    end
    
    subgraph "Mappings"
        B2E["_BACKEND_TO_EXECUTION<br/>dict[str, Execution]"]
        E2B["_EXECUTION_TO_BACKEND<br/>dict[Execution, str]"]
    end
    
    ENGINE -.synchronized with.-> BACKEND
    STORAGE -.synchronized with.-> BACKEND
    BACKEND --> EXEC
    EXEC --> ENGINE
    EXEC --> STORAGE
    
    BACKEND --> B2E
    BACKEND --> E2B
    B2E -.bidirectional mapping.-> E2B
```

Sources: [modin/config/envvars.py:195-645](), [modin/config/envvars.py:398]()

### Key Classes

#### `Engine` Class

The `Engine` class manages the execution engine selection. It maintains a set of valid choices and handles auto-detection when no explicit configuration is provided.

**Key Methods and Attributes:**
- `choices = ("Ray", "Dask", "Python", "Unidist", "Native")` - Valid engine options
- `NOINIT_ENGINES = {"Python", "Native"}` - Engines that don't require initialization
- `_get_default()` - Auto-detects available engine by trying to import in order: Ray → Dask → Unidist
- `put(value)` - Sets engine and synchronizes with Backend
- `get()` - Retrieves current engine, potentially from environment or Backend config

Sources: [modin/config/envvars.py:195-333]()

#### `StorageFormat` Class

The `StorageFormat` class manages the data storage format. Currently supports "Pandas" (distributed pandas DataFrames) and "Native" (direct pandas delegation).

**Key Methods and Attributes:**
- `varname = "MODIN_STORAGE_FORMAT"`
- `default = "Pandas"`
- `choices = ("Pandas", "Native")`
- `put(value)` - Sets storage format and synchronizes with Backend
- `get()` - Retrieves current storage format

Sources: [modin/config/envvars.py:335-395]()

#### `Backend` Class

The `Backend` class provides a unified interface for Engine + StorageFormat combinations. It maintains bidirectional mappings between backend names and execution configurations.

**Key Methods and Attributes:**
- `_BACKEND_TO_EXECUTION` - Maps backend names to Execution tuples
- `_EXECUTION_TO_BACKEND` - Maps Execution tuples to backend names
- `register_backend(name, execution)` - Registers new backend combinations
- `get_backend_for_execution(execution)` - Converts Execution to backend name
- `get_execution_for_backend(backend)` - Converts backend name to Execution

**Built-in Backend Registrations:**
```python
Backend.register_backend("Ray", Execution("Pandas", "Ray"))
Backend.register_backend("Dask", Execution("Pandas", "Dask"))
Backend.register_backend("Python_Test", Execution("Pandas", "Python"))
Backend.register_backend("Unidist", Execution("Pandas", "Unidist"))
Backend.register_backend("Pandas", Execution("Native", "Native"))
```

Sources: [modin/config/envvars.py:401-651]()

## Configuration Methods

### Environment Variables

The primary method for configuring the engine is through environment variables. These must be set before importing Modin.

**Environment Variable Configuration**

```mermaid
graph LR
    subgraph "Environment Variables"
        MODIN_ENGINE["MODIN_ENGINE<br/>Ray | Dask | Unidist | Python | Native"]
        MODIN_STORAGE["MODIN_STORAGE_FORMAT<br/>Pandas | Native"]
        MODIN_BACKEND["MODIN_BACKEND<br/>Ray | Dask | Unidist | Python_Test | Pandas"]
        MODIN_DEBUG["MODIN_DEBUG<br/>Forces Python engine"]
    end
    
    subgraph "Configuration Classes"
        ENGINE_CLS["Engine class"]
        STORAGE_CLS["StorageFormat class"]
        BACKEND_CLS["Backend class"]
    end
    
    subgraph "Validation"
        ENV_CHECK["EnvironmentVariableDisallowingExecutionAndBackendBothSet<br/>Prevents conflicting configs"]
    end
    
    MODIN_ENGINE --> ENGINE_CLS
    MODIN_STORAGE --> STORAGE_CLS
    MODIN_BACKEND --> BACKEND_CLS
    MODIN_DEBUG --> ENGINE_CLS
    
    ENGINE_CLS --> ENV_CHECK
    STORAGE_CLS --> ENV_CHECK
    BACKEND_CLS --> ENV_CHECK
```

**Example Usage:**
```bash
# Set engine only
export MODIN_ENGINE=ray

# Set backend (sets both engine and storage format)
export MODIN_BACKEND=Dask

# For Unidist, also set backend
export MODIN_ENGINE=unidist
export UNIDIST_BACKEND=mpi
```

**Important Constraint:** The system prevents setting both `MODIN_BACKEND` and (`MODIN_ENGINE` or `MODIN_STORAGE_FORMAT`) simultaneously, as this would create ambiguous configuration. This is enforced by the `EnvironmentVariableDisallowingExecutionAndBackendBothSet` base class.

Sources: [modin/config/envvars.py:169-186](), [README.md:129-167]()

### Programmatic API

Modin provides two programmatic methods for configuring the engine at runtime:

#### Using Config API Directly

```python
import modin.config as cfg

# Set engine directly
cfg.Engine.put("ray")

# Set storage format directly
cfg.StorageFormat.put("Pandas")

# Set backend (recommended - sets both engine and storage format)
cfg.Backend.put("Dask")

# For Unidist
cfg.Engine.put("unidist")
import unidist.config
unidist.config.Backend.put("mpi")
```

#### Using `set_execution()` Helper

```python
from modin import set_execution

# Set both engine and storage format atomically
old_engine, old_storage = set_execution(
    engine="ray",
    storage_format="Pandas"
)

# Returns old values for easy restoration
```

The `set_execution()` function is the recommended approach when changing both Engine and StorageFormat, as it handles the update atomically and properly triggers all callbacks.

**`set_execution()` Implementation Flow:**

```mermaid
sequenceDiagram
    participant User
    participant set_execution
    participant Engine
    participant StorageFormat
    participant Backend
    participant Callbacks
    
    User->>set_execution: set_execution(engine, storage_format)
    
    set_execution->>Engine: _put_nocallback(engine)
    Engine-->>set_execution: old_engine
    
    set_execution->>StorageFormat: _put_nocallback(storage_format)
    StorageFormat-->>set_execution: old_storage_format
    
    set_execution->>Engine: _check_callbacks(old_engine)
    Engine->>Callbacks: notify subscribers
    
    set_execution->>StorageFormat: _check_callbacks(old_storage_format)
    StorageFormat->>Callbacks: notify subscribers
    
    set_execution->>Backend: get_backend_for_execution(Execution)
    Backend-->>set_execution: backend_name
    
    set_execution->>Backend: _put_nocallback(backend_name)
    set_execution->>Backend: _check_callbacks(old_backend)
    Backend->>Callbacks: notify subscribers
    
    set_execution-->>User: (old_engine, old_storage_format)
```

Sources: [modin/__init__.py:37-66](), [modin/config/envvars.py:280-295](), [modin/config/envvars.py:339-354]()

## Auto-Detection Mechanism

When no explicit configuration is provided, Modin automatically detects available engines in priority order. This occurs in the `Engine._get_default()` method.

**Auto-Detection Priority Flow**

```mermaid
graph TD
    START["Engine._get_default() called"]
    
    CHECK_DEBUG{"IsDebug.get() or<br/>has_custom_engine?"}
    CHECK_RAY{"Try import ray<br/>Check ray.__version__<br/>>= MIN_RAY_VERSION"}
    CHECK_DASK{"Try import dask, distributed<br/>Check versions<br/>>= MIN_DASK_VERSION"}
    CHECK_UNIDIST{"Try import unidist<br/>Check unidist.__version__<br/>>= MIN_UNIDIST_VERSION"}
    
    RETURN_PYTHON["Return 'Python'"]
    RETURN_RAY["Return 'Ray'"]
    RETURN_DASK["Return 'Dask'"]
    RETURN_UNIDIST["Return 'Unidist'"]
    RAISE_ERROR["Raise ImportError:<br/>'Please refer to installation<br/>documentation to install an engine'"]
    
    START --> CHECK_DEBUG
    CHECK_DEBUG -->|Yes| RETURN_PYTHON
    CHECK_DEBUG -->|No| CHECK_RAY
    
    CHECK_RAY -->|Success| RETURN_RAY
    CHECK_RAY -->|ImportError| CHECK_DASK
    CHECK_RAY -->|Version Error| RAISE_ERROR
    
    CHECK_DASK -->|Success| RETURN_DASK
    CHECK_DASK -->|ImportError| CHECK_UNIDIST
    CHECK_DASK -->|Version Error| RAISE_ERROR
    
    CHECK_UNIDIST -->|Success| RETURN_UNIDIST
    CHECK_UNIDIST -->|ImportError| RAISE_ERROR
    CHECK_UNIDIST -->|Version Error| RAISE_ERROR
```

**Priority Order:**
1. If `IsDebug=True` or custom engine registered → Python
2. If Ray available and version compatible → Ray
3. If Dask available and version compatible → Dask
4. If Unidist available and version compatible → Unidist
5. Otherwise → Raise ImportError

**Version Requirements:**
- Ray: `>= MIN_RAY_VERSION` (defined in `modin.utils`)
- Dask: `>= MIN_DASK_VERSION` (both `dask` and `distributed` packages)
- Unidist: `>= MIN_UNIDIST_VERSION`

Sources: [modin/config/envvars.py:212-269](), [modin/config/envvars.py:189-193]()

## Configuration State Synchronization

The Engine, StorageFormat, and Backend classes maintain synchronized state through bidirectional updates. When one is changed, the others update automatically.

**Synchronization Examples**

```mermaid
graph TB
    subgraph "Example 1: Setting Engine"
        E1["User calls:<br/>Engine.put('Dask')"]
        E2["Engine._value = 'Dask'"]
        E3["Engine.put() calls:<br/>Backend.put(<br/>get_backend_for_execution(<br/>Execution('Pandas', 'Dask')))"]
        E4["Backend._value = 'Dask'"]
        E5["Backend triggers callbacks"]
        
        E1 --> E2 --> E3 --> E4 --> E5
    end
    
    subgraph "Example 2: Setting Backend"
        B1["User calls:<br/>Backend.put('Ray')"]
        B2["Backend calls:<br/>set_execution(<br/>Execution('Pandas', 'Ray'))"]
        B3["set_execution sets:<br/>Engine._value = 'Ray'<br/>StorageFormat._value = 'Pandas'"]
        B4["All callbacks triggered"]
        
        B1 --> B2 --> B3 --> B4
    end
```

**Key Synchronization Methods:**

1. **`Engine.put(value)`** [modin/config/envvars.py:280-295]()
   - Normalizes value
   - Calls `Backend.put(Backend.get_backend_for_execution(Execution(...)))`
   - Backend.put() internally calls set_execution to update everything

2. **`StorageFormat.put(value)`** [modin/config/envvars.py:339-354]()
   - Similar to Engine.put(), synchronizes through Backend

3. **`Backend.put(value)`** [modin/config/envvars.py:423-433]()
   - Converts backend name to Execution tuple
   - Calls `set_execution(execution.engine, execution.storage_format)`
   - This updates Engine and StorageFormat values and triggers all callbacks

Sources: [modin/config/envvars.py:280-295](), [modin/config/envvars.py:339-354](), [modin/config/envvars.py:423-433](), [modin/__init__.py:37-66]()

## Backend Registration System

The Backend class supports registering custom backend configurations beyond the built-in ones.

**Backend Registration Architecture**

```mermaid
graph TB
    subgraph "Registration API"
        REG["Backend.register_backend(name, execution)"]
        ACTIVATE["Backend.activate(backend)"]
        SET_ACTIVE["Backend.set_active_backends(choices)"]
        GET_ACTIVE["Backend.get_active_backends()"]
    end
    
    subgraph "Storage"
        B2E["_BACKEND_TO_EXECUTION<br/>{'Ray': Execution('Pandas', 'Ray'),<br/>'Dask': Execution('Pandas', 'Dask'),<br/>...}"]
        E2B["_EXECUTION_TO_BACKEND<br/>{Execution('Pandas', 'Ray'): 'Ray',<br/>Execution('Pandas', 'Dask'): 'Dask',<br/>...}"]
        CHOICES["choices tuple<br/>Active backends available<br/>for switching"]
    end
    
    subgraph "Built-in Backends"
        BUILTIN["Ray<br/>Dask<br/>Python_Test<br/>Unidist<br/>Pandas"]
    end
    
    REG --> B2E
    REG --> E2B
    REG --> CHOICES
    ACTIVATE --> CHOICES
    SET_ACTIVE --> CHOICES
    GET_ACTIVE --> CHOICES
    
    BUILTIN --> B2E
    BUILTIN --> E2B
```

**Registration Methods:**

1. **`Backend.register_backend(name, execution)`** [modin/config/envvars.py:450-472]()
   ```python
   # Register a new backend
   Backend.register_backend(
       "CustomBackend",
       Execution(storage_format="Pandas", engine="Ray")
   )
   ```
   - Validates that name and execution are not already registered
   - Adds to both `_BACKEND_TO_EXECUTION` and `_EXECUTION_TO_BACKEND` mappings
   - Adds to `choices` tuple

2. **`Backend.activate(backend)`** [modin/config/envvars.py:520-538]()
   ```python
   # Activate a previously registered but inactive backend
   Backend.activate("CustomBackend")
   ```
   - Makes a registered backend available for switching
   - Adds to `choices` tuple if not already present

3. **`Backend.set_active_backends(new_choices)`** [modin/config/envvars.py:494-517]()
   ```python
   # Set the available backends for switching
   Backend.set_active_backends(("Ray", "Dask"))
   ```
   - Dynamically modifies which backends can be used
   - All backends in new_choices must already be registered

**Validation Rules:**
- Backend names are normalized (case-insensitive, title-cased)
- Cannot register the same backend name twice
- Cannot register the same Execution tuple twice
- Cannot add options to Backend directly - must use `register_backend()`

Sources: [modin/config/envvars.py:450-550](), [modin/config/envvars.py:647-651]()

## Configuration Value Sources

The configuration system tracks where each parameter value came from using `ValueSource` enum.

**Value Source Priority**

```mermaid
graph TD
    GET["Parameter.get() called"]
    
    CHECK_CACHED{"Is _value set<br/>(not _UNSET)?"}
    CHECK_ENV{"Check<br/>_get_value_from_config()<br/>(environment variable)"}
    
    USE_CACHED["Return cached _value"]
    USE_ENV["Use env value<br/>_value_source = GOT_FROM_CFG_SOURCE"]
    USE_DEFAULT["Use default<br/>_value_source = DEFAULT"]
    
    USER_PUT["User called put()"]
    SET_BY_USER["_value_source = SET_BY_USER"]
    
    GET --> CHECK_CACHED
    CHECK_CACHED -->|Yes| USE_CACHED
    CHECK_CACHED -->|No| CHECK_ENV
    
    CHECK_ENV -->|Found| USE_ENV
    CHECK_ENV -->|Not found| USE_DEFAULT
    
    USER_PUT --> SET_BY_USER
```

**ValueSource Values:**
- `DEFAULT` (0) - Using parameter's default value
- `SET_BY_USER` (1) - Set via `put()` method
- `GOT_FROM_CFG_SOURCE` (2) - Read from environment variable

**Usage Example:**
```python
import modin.config as cfg

# Check where Engine value came from
source = cfg.Engine.get_value_source()

if source == cfg.ValueSource.DEFAULT:
    print("Using default (auto-detected) engine")
elif source == cfg.ValueSource.SET_BY_USER:
    print("Engine was set programmatically")
elif source == cfg.ValueSource.GOT_FROM_CFG_SOURCE:
    print("Engine was set via MODIN_ENGINE environment variable")
```

Sources: [modin/config/pubsub.py:184-193](), [modin/config/pubsub.py:312-326](), [modin/config/pubsub.py:329-348]()

## Debug Mode

The `IsDebug` configuration forces the Python engine, bypassing auto-detection. This is useful for testing and debugging.

**Debug Mode Behavior:**
- Set via `MODIN_DEBUG` environment variable
- When `IsDebug.get() == True`, `Engine._get_default()` returns "Python"
- Prevents engine initialization, making startup faster for testing

```python
import os
os.environ["MODIN_DEBUG"] = "True"

import modin.config as cfg
print(cfg.Engine.get())  # Will always be "Python"
```

Sources: [modin/config/envvars.py:189-193](), [modin/config/envvars.py:224]()

## Custom Engine Registration

Beyond the built-in engines, Modin allows registering custom engines using `Engine.add_option()`. This is used internally for testing and can be used for experimental engines.

**Custom Engine Registration:**
```python
# Add a custom engine
custom_engine_name = cfg.Engine.add_option("CustomEngine")

# Engine is automatically added to NOINIT_ENGINES
assert custom_engine_name in cfg.Engine.NOINIT_ENGINES

# Set has_custom_engine flag
assert cfg.Engine.has_custom_engine == True
```

When a custom engine is registered:
1. Added to `choices` tuple
2. Added to `NOINIT_ENGINES` set (assumes no initialization needed)
3. Sets `has_custom_engine = True`
4. `Engine._get_default()` will return "Python" instead of attempting auto-detection

Sources: [modin/config/envvars.py:272-277](), [modin/config/envvars.py:204-208]()

## Configuration Context Manager

The `context` manager allows temporary configuration changes that automatically revert when the context exits.

```python
from modin.config import context, Engine

print(Engine.get())  # 'Ray' (default)

with context(Engine="Python"):
    print(Engine.get())  # 'Python'
    # Operations here use Python engine

print(Engine.get())  # 'Ray' (restored)

# Multiple configs at once
with context(Engine="Dask", StorageFormat="Pandas"):
    # Operations here use Dask engine with Pandas storage format
    pass
```

**Context Manager Implementation:**

The context manager:
1. Saves old values for all specified configs
2. Sets new values using `put()`
3. On exit, restores old values
4. Properly handles nested contexts

Sources: [modin/config/pubsub.py:465-507](), [docs/flow/modin/config.rst:60-85]()

## Complete Configuration Flow

**End-to-End Configuration Resolution**

```mermaid
graph TD
    START["User imports modin.pandas"]
    
    subgraph "Configuration Resolution"
        CHECK_USER{"User called<br/>Engine.put() or<br/>Backend.put()?"}
        CHECK_ENV{"MODIN_ENGINE or<br/>MODIN_BACKEND in<br/>environment?"}
        AUTO_DETECT["Engine._get_default()<br/>Auto-detection"]
        
        USE_USER["Use user-specified value<br/>_value_source = SET_BY_USER"]
        USE_ENV["Use environment value<br/>_value_source = GOT_FROM_CFG_SOURCE"]
        USE_AUTO["Use auto-detected value<br/>_value_source = DEFAULT"]
    end
    
    subgraph "Validation"
        NORMALIZE["Normalize value<br/>(case-insensitive)"]
        VERIFY["Verify value in choices"]
        SYNC["Synchronize<br/>Engine/StorageFormat/Backend"]
    end
    
    subgraph "Engine Initialization"
        INIT_CHECK{"Engine in<br/>NOINIT_ENGINES?"}
        INIT_ENGINE["Initialize engine<br/>(Ray/Dask/Unidist)"]
        NO_INIT["Skip initialization<br/>(Python/Native)"]
    end
    
    START --> CHECK_USER
    CHECK_USER -->|Yes| USE_USER
    CHECK_USER -->|No| CHECK_ENV
    CHECK_ENV -->|Yes| USE_ENV
    CHECK_ENV -->|No| AUTO_DETECT --> USE_AUTO
    
    USE_USER --> NORMALIZE
    USE_ENV --> NORMALIZE
    USE_AUTO --> NORMALIZE
    
    NORMALIZE --> VERIFY
    VERIFY --> SYNC
    SYNC --> INIT_CHECK
    
    INIT_CHECK -->|No| INIT_ENGINE
    INIT_CHECK -->|Yes| NO_INIT
```

Sources: [modin/config/envvars.py:195-333](), [modin/config/envvars.py:298-332](), [modin/config/pubsub.py:329-348]()

---

# Page: Backend Switching and Cost Calculation

# Backend Switching and Cost Calculation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modin/conftest.py](modin/conftest.py)
- [modin/core/storage_formats/base/query_compiler_calculator.py](modin/core/storage_formats/base/query_compiler_calculator.py)
- [modin/core/storage_formats/pandas/query_compiler_caster.py](modin/core/storage_formats/pandas/query_compiler_caster.py)
- [modin/pandas/api/extensions/extensions.py](modin/pandas/api/extensions/extensions.py)
- [modin/tests/pandas/extensions/conftest.py](modin/tests/pandas/extensions/conftest.py)
- [modin/tests/pandas/extensions/test_base_extensions.py](modin/tests/pandas/extensions/test_base_extensions.py)
- [modin/tests/pandas/extensions/test_dataframe_extensions.py](modin/tests/pandas/extensions/test_dataframe_extensions.py)
- [modin/tests/pandas/extensions/test_pd_extensions.py](modin/tests/pandas/extensions/test_pd_extensions.py)
- [modin/tests/pandas/extensions/test_series_extensions.py](modin/tests/pandas/extensions/test_series_extensions.py)
- [modin/tests/pandas/native_df_interoperability/test_compiler_caster.py](modin/tests/pandas/native_df_interoperability/test_compiler_caster.py)

</details>



## Purpose and Scope

This page documents Modin's backend switching mechanism and cost-based optimization system. It covers how Modin automatically moves data between backends (e.g., from a local machine backend to a cloud backend) based on cost calculations, and how users can control this behavior through explicit backend switching and pinning.

For information on configuring which backends are available, see [Engine Configuration and Selection](#5.1). For information on registering backend-specific API implementations, see [API Extensions System](#5.3).

## Overview

Backend switching enables Modin to optimize performance by moving data between different execution backends based on operational costs. The system consists of two main components:

1. **QueryCompilerCaster**: A mixin providing backend switching methods (`move_to()`, `set_backend()`, `pin_backend()`)
2. **BackendCostCalculator**: A cost evaluator that determines the optimal backend for operations

The switching system operates at two points:
- **Pre-operation switching**: Before an operation executes, evaluate whether to move input data to a different backend
- **Post-operation switching**: After an operation completes, evaluate whether to move the result to a different backend

**Sources:** [modin/core/storage_formats/pandas/query_compiler_caster.py:161-314](), [modin/core/storage_formats/base/query_compiler_calculator.py:76-332]()

## QueryCompilerCaster Mixin

### Architecture

```mermaid
graph TB
    subgraph "QueryCompilerCaster Mixin"
        QCC["QueryCompilerCaster ABC<br/>modin/core/storage_formats/pandas/<br/>query_compiler_caster.py"]
        
        GET_BACKEND["get_backend()"]
        SET_BACKEND["set_backend(backend, inplace)"]
        MOVE_TO["move_to(backend, inplace)"]
        PIN["pin_backend(inplace)"]
        UNPIN["unpin_backend(inplace)"]
        IS_PINNED["is_backend_pinned()"]
        GET_QC["_get_query_compiler()"]
        COPY_INTO["_copy_into(other)"]
        
        QCC --> GET_BACKEND
        QCC --> SET_BACKEND
        QCC --> MOVE_TO
        QCC --> PIN
        QCC --> UNPIN
        QCC --> IS_PINNED
        QCC --> GET_QC
        QCC --> COPY_INTO
        
        MOVE_TO -.alias.-> SET_BACKEND
    end
    
    subgraph "Implementations"
        DF["DataFrame"]
        SERIES["Series"]
        BPD["BasePandasDataset"]
        
        DF --> BPD
        SERIES --> BPD
        BPD -.implements.-> QCC
    end
    
    subgraph "Backend State"
        PINNED["_pinned: bool<br/>Prevents automatic switching"]
        QC["_query_compiler<br/>Contains backend info"]
    end
    
    BPD --> PINNED
    BPD --> QC
```

**Sources:** [modin/core/storage_formats/pandas/query_compiler_caster.py:161-326]()

### Key Methods

| Method | Purpose | Returns |
|--------|---------|---------|
| `get_backend()` | Get current backend name | `str` |
| `set_backend(backend, inplace)` | Switch to specified backend | `Self` or `None` |
| `move_to(backend, inplace)` | Alias for `set_backend()` | `Self` or `None` |
| `pin_backend(inplace)` | Prevent automatic backend switching | `Self` or `None` |
| `unpin_backend(inplace)` | Allow automatic backend switching | `Self` or `None` |
| `is_backend_pinned()` | Check if backend is pinned | `bool` |

The `inplace` parameter controls whether the operation modifies the object in place (`inplace=True`, returns `None`) or returns a new object with the updated backend (`inplace=False`, returns new object).

**Sources:** [modin/core/storage_formats/pandas/query_compiler_caster.py:229-313]()

### Usage Examples

```python
import modin.pandas as pd

# Create DataFrame on default backend
df = pd.DataFrame({"a": [1, 2, 3]})

# Explicitly move to different backend (returns new DataFrame)
df_cloud = df.set_backend("CloudBackend")

# Move in place (modifies df)
df.set_backend("CloudBackend", inplace=True)

# Prevent automatic switching
df_pinned = df.pin_backend()

# Allow automatic switching again
df_unpinned = df_pinned.unpin_backend()
```

**Sources:** [modin/tests/pandas/native_df_interoperability/test_compiler_caster.py:450-496]()

## Backend Cost Calculation

### Cost Methods

Each `QueryCompiler` subclass implements three cost methods that return numeric costs or `None`:

```mermaid
graph LR
    subgraph "Cost Method API"
        STAY["stay_cost(api_cls_name, operation, arguments)<br/>Cost to execute on current backend"]
        MOVE["move_to_cost(other_qc_cls, api_cls_name, operation, arguments)<br/>Cost to transfer to another backend"]
        MOVE_ME["move_to_me_cost(other_qc, api_cls_name, operation, arguments)<br/>classmethod<br/>Cost to receive from another backend"]
    end
    
    subgraph "Return Values"
        NUMERIC["Numeric cost value<br/>Lower is better"]
        NULL["None<br/>No cost information available"]
    end
    
    STAY --> NUMERIC
    STAY --> NULL
    MOVE --> NUMERIC
    MOVE --> NULL
    MOVE_ME --> NUMERIC
    MOVE_ME --> NULL
    
    subgraph "Cost Constants"
        ZERO["QCCoercionCost.COST_ZERO = 0"]
        LOW["QCCoercionCost.COST_LOW = 250"]
        MEDIUM["QCCoercionCost.COST_MEDIUM = 500"]
        HIGH["QCCoercionCost.COST_HIGH = 750"]
        IMPOSSIBLE["QCCoercionCost.COST_IMPOSSIBLE = 1000"]
    end
```

**Sources:** [modin/core/storage_formats/base/query_compiler.py]() (QCCoercionCost constants), [modin/tests/pandas/native_df_interoperability/test_compiler_caster.py:66-241]()

### Cost Calculation Algorithm

The `BackendCostCalculator` aggregates costs across all query compiler arguments to determine the optimal backend:

```mermaid
graph TB
    START["BackendCostCalculator.__init__<br/>operation_arguments<br/>api_cls_name<br/>operation<br/>query_compilers[]"]
    
    INIT_BACKENDS["Initialize backend data<br/>for each QC's backend"]
    
    START --> INIT_BACKENDS
    
    PREOP{"preop_switch<br/>&&<br/>BackendJoinConsiderAllBackends?"}
    
    INIT_BACKENDS --> PREOP
    
    ADD_ALL["Add all_switchable_backends()<br/>to backend_data"]
    
    CALC["calculate()"]
    
    PREOP -->|Yes| ADD_ALL
    PREOP -->|No| CALC
    ADD_ALL --> CALC
    
    subgraph "For each QC in query_compilers"
        STAY["qc.stay_cost(...)<br/>Add to backend_from cost"]
        
        subgraph "For each target backend"
            MOVE["qc.move_to_cost(qc_cls_to, ...)<br/>If not None, add to backend_to cost"]
            MOVE_ME["qc_cls_to.move_to_me_cost(qc, ...)<br/>If move_to_cost is None<br/>add to backend_to cost"]
        end
        
        STAY --> MOVE
        MOVE --> MOVE_ME
    end
    
    CALC --> STAY
    
    FILTER["Filter backends where<br/>cost > max_cost"]
    
    MOVE_ME --> FILTER
    
    SELECT["Select backend with<br/>minimum total cost"]
    
    FILTER --> SELECT
    
    FALLBACK{"Any backends<br/>remaining?"}
    
    SELECT --> FALLBACK
    
    FALLBACK -->|No| IGNORE_MAX["Ignore max_cost,<br/>select minimum"]
    FALLBACK -->|Yes| RESULT["Return selected backend"]
    
    IGNORE_MAX --> RESULT
```

**Formula for total cost of choosing backend B:**

```
total_cost(B) = 
    sum(stay_cost for all QCs already on B) +
    sum(move_to_cost/move_to_me_cost for all QCs not on B)
```

**Special case**: If `stay_cost >= COST_IMPOSSIBLE`, the operation cannot execute on the current backend, so only the `move_to_me_cost` is considered (transfer cost is ignored).

**Sources:** [modin/core/storage_formats/base/query_compiler_calculator.py:141-288]()

### Algorithm Example

Consider an operation with two DataFrames: one on `Backend_A` and one on `Backend_B`. The calculator evaluates:

| Target Backend | Cost Components | Total |
|----------------|-----------------|-------|
| Backend_A | `qc_a.stay_cost()` + `qc_b.move_to_cost(Backend_A)` | 0 + 250 = 250 |
| Backend_B | `qc_a.move_to_cost(Backend_B)` + `qc_b.stay_cost()` | 500 + 0 = 500 |
| Backend_C | `qc_a.move_to_cost(Backend_C)` + `qc_b.move_to_cost(Backend_C)` | 750 + 750 = 1500 |

Result: Choose `Backend_A` (lowest total cost of 250).

**Sources:** [modin/tests/pandas/native_df_interoperability/test_compiler_caster.py:561-588]()

## Pre-Operation Switching

Pre-operation switching evaluates whether to move input data to a different backend before executing an operation.

### Registration

Operations are registered for pre-operation switching using `register_function_for_pre_op_switch()`:

```python
from modin.core.storage_formats.pandas.query_compiler_caster import (
    register_function_for_pre_op_switch
)

# Register a method for pre-operation switching
register_function_for_pre_op_switch(
    class_name="DataFrame",  # or None for module-level functions
    backend="MyBackend",
    method="sum"
)
```

**Sources:** [modin/core/storage_formats/pandas/query_compiler_caster.py:46]()

### Switching Logic

```mermaid
sequenceDiagram
    participant User
    participant Wrapper as "Wrapped Method"
    participant PreOp as "_maybe_switch_backend_pre_op"
    participant Calculator as "BackendCostCalculator"
    participant QC as "Query Compiler"
    
    User->>Wrapper: df.merge(other_df)
    
    Wrapper->>PreOp: function_name="merge"<br/>input_qc=df._query_compiler<br/>arguments={...}
    
    PreOp->>PreOp: Check if merge is in<br/>_CLASS_AND_BACKEND_TO_PRE_OP_SWITCH_METHODS
    
    alt Registered for pre-op switch
        PreOp->>Calculator: BackendCostCalculator(...)
        Calculator->>Calculator: calculate()
        Calculator-->>PreOp: result_backend
        
        PreOp->>PreOp: Create cast_to_qc function
        
        PreOp-->>Wrapper: result_backend, cast_to_qc
        
        Wrapper->>Wrapper: visit_nested_args(arguments, cast_to_qc)<br/>Cast all QC arguments
        
        Wrapper->>QC: Execute operation on result_backend
    else Not registered
        PreOp-->>Wrapper: input_backend, no-op cast function
        Wrapper->>QC: Execute operation on input_backend
    end
    
    QC-->>User: Result
```

**Sources:** [modin/core/storage_formats/pandas/query_compiler_caster.py:598-658]()

### In-Place Casting

For binary operations (e.g., `merge`, `concat`), Modin may cast arguments in place if `BackendMergeCastInPlace` is enabled (default):

```python
df1 = pd.DataFrame({"a": [1, 2]}).set_backend("Backend_A")
df2 = pd.DataFrame({"b": [3, 4]}).set_backend("Backend_B")

# If Backend_A has lower cost, df2 is cast in place to Backend_A
result = df1.merge(df2)
assert df2.get_backend() == "Backend_A"  # df2 was modified
```

**Sources:** [modin/tests/pandas/native_df_interoperability/test_compiler_caster.py:703-717]()

## Post-Operation Switching

Post-operation switching evaluates whether to move the result of an operation to a different backend after execution.

### Registration

Operations are registered for post-operation switching using `register_function_for_post_op_switch()`:

```python
from modin.core.storage_formats.pandas.query_compiler_caster import (
    register_function_for_post_op_switch
)

# Register a method for post-operation switching
register_function_for_post_op_switch(
    class_name="DataFrame",  # or None for module-level functions
    backend="BigDataCloud",
    method="sum"
)
```

**Sources:** [modin/core/storage_formats/pandas/query_compiler_caster.py:45]()

### Switching Logic

Post-operation switching only applies to **nullary** (0 arguments) and **unary** (1 argument) operations:

```mermaid
sequenceDiagram
    participant User
    participant Wrapper as "Wrapped Method"
    participant QC as "Query Compiler"
    participant PostOp as "_maybe_switch_backend_post_op"
    participant Calculator as "_get_backend_for_auto_switch"
    
    User->>Wrapper: df.sum()
    
    Wrapper->>QC: Execute operation
    QC-->>Wrapper: result (DataFrame/Series)
    
    Wrapper->>PostOp: result=result<br/>function_name="sum"<br/>qc_list=[input_qc]<br/>pin_backend=False
    
    alt Operation registered for post-op switch
        PostOp->>PostOp: Check if sum is in<br/>_CLASS_AND_BACKEND_TO_POST_OP_SWITCH_METHODS
        
        PostOp->>Calculator: input_qc=result._query_compiler
        Calculator->>Calculator: Evaluate costs for all backends
        Calculator-->>PostOp: best_backend
        
        PostOp->>PostOp: result.move_to(best_backend)
        PostOp-->>Wrapper: result (on best_backend)
    else Not registered or >1 argument
        PostOp-->>Wrapper: result (unchanged)
    end
    
    Wrapper-->>User: result
```

**Sources:** [modin/core/storage_formats/pandas/query_compiler_caster.py:660-732]()

### Use Case Example

A cloud backend with high per-row overhead may prefer to move aggregation results (small data) to a local backend:

```python
# BigDataCloud backend registers sum() for post-op switching
register_function_for_post_op_switch(
    class_name="DataFrame",
    backend="BigDataCloud",
    method="sum"
)

# Large DataFrame on BigDataCloud
df = pd.DataFrame({"a": range(10000)})
assert df.get_backend() == "BigDataCloud"

# Aggregation produces small result, which switches to SmallDataLocal
result = df.sum()  # Returns Series with 1 element
assert result.get_backend() == "SmallDataLocal"
```

**Sources:** [modin/tests/pandas/native_df_interoperability/test_compiler_caster.py:809-940]()

## Backend Pinning

Backend pinning prevents Modin from automatically switching an object's backend, even if cost calculations suggest a switch would be beneficial.

### Pinning API

```mermaid
graph LR
    subgraph "Pinning Methods"
        PIN["df.pin_backend(inplace=False)<br/>Returns pinned DataFrame"]
        UNPIN["df.unpin_backend(inplace=False)<br/>Returns unpinned DataFrame"]
        CHECK["df.is_backend_pinned()<br/>Returns bool"]
    end
    
    subgraph "Effects"
        NO_AUTO["Automatic switching disabled<br/>for pre-op and post-op"]
        EXPLICIT["Explicit set_backend()<br/>still works"]
        PROPAGATE["Pin state propagates<br/>to operation results"]
    end
    
    PIN --> NO_AUTO
    PIN --> PROPAGATE
    NO_AUTO --> EXPLICIT
```

**Sources:** [modin/core/storage_formats/pandas/query_compiler_caster.py:229-259]()

### Pin Propagation

Pin state propagates through operations:

```python
df = pd.DataFrame({"a": [1, 2, 3]}).pin_backend()
assert df.is_backend_pinned() == True

# Pin propagates to results
df2 = df + 1
assert df2.is_backend_pinned() == True

# Unpinning a derived object doesn't affect original
df2.unpin_backend(inplace=True)
assert df.is_backend_pinned() == True
assert df2.is_backend_pinned() == False
```

**Sources:** [modin/tests/pandas/native_df_interoperability/test_compiler_caster.py:941-983]()

### Interaction with AutoSwitchBackend Config

Backend pinning takes precedence over the `AutoSwitchBackend` configuration:

| `AutoSwitchBackend` | `is_backend_pinned()` | Automatic Switching Enabled? |
|---------------------|----------------------|------------------------------|
| True | False | Yes |
| True | True | No (pin takes precedence) |
| False | False | No |
| False | True | No |

**Sources:** [modin/tests/pandas/native_df_interoperability/test_compiler_caster.py:941-983]()

## Cost-Based Switching Configuration

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `AutoSwitchBackend` | bool | False | Enable automatic backend switching |
| `BackendMergeCastInPlace` | bool | True | Allow in-place casting during merge/join |
| `BackendJoinConsiderAllBackends` | bool | False | Consider all active backends for pre-op switches (not just input backends) |

**Sources:** [modin/config/envvars.py]() (configuration), [modin/core/storage_formats/base/query_compiler_calculator.py:127-139]()

### Active Backends

The `all_switchable_backends()` function returns backends that are candidates for automatic switching:

```python
from modin.core.storage_formats.base.query_compiler_calculator import (
    all_switchable_backends
)

# Returns list of active backends, excluding Ray/Dask/Unidist
backends = all_switchable_backends()
```

Currently excludes Ray, Dask, and Unidist to avoid starting distributed processes in the middle of execution.

**Sources:** [modin/core/storage_formats/base/query_compiler_calculator.py:35-54]()

## Logging and Metrics

### Cost Calculation Logging

When multiple backends are considered, the calculator logs its decision:

```
INFO: BackendCostCalculator results for pd.concat: 
      *Cluster:500/750, Cloud:1250/1000, Pico:1000/250
```

Format: `[*]backend:cost/max_cost` where `*` indicates the selected backend.

**Sources:** [modin/core/storage_formats/base/query_compiler_calculator.py:263-265]()

### Post-Operation Switching Logging

Post-operation switches log their decisions:

```
INFO: After modin.pandas function read_json, considered moving to backend 
      Small_Data_Local with (transfer_cost 250 + other_execution_cost 100), 
      stay_cost 500, and move-stay delta -150
INFO: Chose to move to backend Small_Data_Local
```

Or if no switch occurs:

```
INFO: Chose not to switch backends after operation read_json
```

**Sources:** [modin/core/storage_formats/pandas/query_compiler_caster.py:851-866]()

### Metrics Emission

The system emits StatsD-style metrics for monitoring:

```python
# Automatic switching metrics
emit_metric(f"hybrid.auto.api.{class_name}.{operation}.group.{group_id}", 1)
emit_metric(f"hybrid.auto.current.{backend}.group.{group_id}.stay_cost", cost)
emit_metric(f"hybrid.auto.candidate.{backend}.group.{group_id}.move_to_cost", cost)
emit_metric(f"hybrid.auto.decision.{backend}.group.{group_id}", 1)

# Merge operation metrics
emit_metric(f"hybrid.merge.candidate.{backend}.group.{group_id}.rows", rows)
emit_metric(f"hybrid.merge.candidate.{backend}.group.{group_id}.cost", cost)
emit_metric(f"hybrid.merge.decision.{backend}.group.{group_id}", 1)
```

**Sources:** [modin/core/storage_formats/pandas/query_compiler_caster.py:773-800](), [modin/core/storage_formats/base/query_compiler_calculator.py:267-286]()

---

# Page: API Extensions System

# API Extensions System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modin/conftest.py](modin/conftest.py)
- [modin/core/storage_formats/base/query_compiler_calculator.py](modin/core/storage_formats/base/query_compiler_calculator.py)
- [modin/core/storage_formats/pandas/query_compiler_caster.py](modin/core/storage_formats/pandas/query_compiler_caster.py)
- [modin/pandas/api/extensions/extensions.py](modin/pandas/api/extensions/extensions.py)
- [modin/tests/pandas/extensions/conftest.py](modin/tests/pandas/extensions/conftest.py)
- [modin/tests/pandas/extensions/test_base_extensions.py](modin/tests/pandas/extensions/test_base_extensions.py)
- [modin/tests/pandas/extensions/test_dataframe_extensions.py](modin/tests/pandas/extensions/test_dataframe_extensions.py)
- [modin/tests/pandas/extensions/test_pd_extensions.py](modin/tests/pandas/extensions/test_pd_extensions.py)
- [modin/tests/pandas/extensions/test_series_extensions.py](modin/tests/pandas/extensions/test_series_extensions.py)
- [modin/tests/pandas/native_df_interoperability/test_compiler_caster.py](modin/tests/pandas/native_df_interoperability/test_compiler_caster.py)

</details>



The API Extensions System provides a mechanism for registering backend-specific implementations of DataFrame, Series, and module-level operations. This system enables different backends to provide optimized implementations of operations while maintaining a unified API surface. Extensions can be registered for individual backends or as default implementations for all backends.

For information about configuring and selecting backends, see [Engine Configuration and Selection](#5.1). For information about the cost-based backend switching mechanism that works with the extensions system, see [Backend Switching and Cost Calculation](#5.2).

## Extension Dictionary Structure

The extensions system stores registered implementations in nested dictionaries that map backend names to method implementations. The structure is defined by the `EXTENSION_DICT_TYPE`:

```python
defaultdict[Optional[str], dict[str, Any]]
```

The outer key is the backend name (or `None` for default implementations), and the inner dictionary maps attribute names to their implementations.

**Extension Dictionaries by Scope**

| Dictionary | Scope | Location |
|------------|-------|----------|
| `DataFrame._extensions` | DataFrame methods and properties | [modin/pandas/dataframe.py]() |
| `Series._extensions` | Series methods and properties | [modin/pandas/series.py]() |
| `BasePandasDataset._extensions` | Methods shared by DataFrame and Series | [modin/pandas/base.py]() |
| `_GENERAL_EXTENSIONS` | Module-level functions (e.g., `pd.concat`, `pd.read_csv`) | [modin/core/storage_formats/pandas/query_compiler_caster.py:82-83]() |
| `DataFrameGroupBy._extensions` | DataFrame groupby methods | [modin/pandas/groupby.py]() |
| `SeriesGroupBy._extensions` | Series groupby methods | [modin/pandas/groupby.py]() |

Each dictionary contains two types of entries:
- `extensions[None]`: Default implementations used when no backend-specific implementation exists
- `extensions[backend_name]`: Backend-specific implementations (e.g., `extensions["Ray"]`, `extensions["Pandas"]`)

**Sources:** [modin/core/storage_formats/pandas/query_compiler_caster.py:78-83](), [modin/pandas/api/extensions/extensions.py:37-42]()

## Registration Decorators

### Core Registration Functions

The extensions system provides decorator functions for registering implementations at different API levels:

#### Diagram: Extension Registration Flow

```mermaid
graph TB
    USER["User Code:<br/>@register_*_accessor"]
    
    subgraph "Registration Decorators"
        DF_REG["register_dataframe_accessor<br/>(name, backend)"]
        SER_REG["register_series_accessor<br/>(name, backend)"]
        BASE_REG["register_base_accessor<br/>(name, backend)"]
        PD_REG["register_pd_accessor<br/>(name, backend)"]
        DFGB_REG["register_dataframe_groupby_accessor<br/>(name, backend)"]
        SERGB_REG["register_series_groupby_accessor<br/>(name, backend)"]
    end
    
    subgraph "Core Registration Logic"
        SET_ATTR["_set_attribute_on_obj<br/>(name, extensions, backend, obj)"]
        VALIDATE["Check _NON_EXTENDABLE_ATTRIBUTES"]
        STORE["Store in extensions[backend][name]"]
        WRAP["wrap_function_in_argument_caster"]
    end
    
    subgraph "Extension Dictionaries"
        DF_EXT["DataFrame._extensions"]
        SER_EXT["Series._extensions"]
        BASE_EXT["BasePandasDataset._extensions"]
        GEN_EXT["_GENERAL_EXTENSIONS"]
        DFGB_EXT["DataFrameGroupBy._extensions"]
        SERGB_EXT["SeriesGroupBy._extensions"]
    end
    
    USER --> DF_REG
    USER --> SER_REG
    USER --> BASE_REG
    USER --> PD_REG
    USER --> DFGB_REG
    USER --> SERGB_REG
    
    DF_REG --> SET_ATTR
    SER_REG --> SET_ATTR
    BASE_REG --> SET_ATTR
    PD_REG --> SET_ATTR
    DFGB_REG --> SET_ATTR
    SERGB_REG --> SET_ATTR
    
    SET_ATTR --> VALIDATE
    VALIDATE --> STORE
    STORE --> WRAP
    
    DF_REG -.stores in.-> DF_EXT
    SER_REG -.stores in.-> SER_EXT
    BASE_REG -.stores in.-> BASE_EXT
    PD_REG -.stores in.-> GEN_EXT
    DFGB_REG -.stores in.-> DFGB_EXT
    SERGB_REG -.stores in.-> SERGB_EXT
```

**Sources:** [modin/pandas/api/extensions/extensions.py:135-407]()

#### Registration Function Signatures

```python
# Register DataFrame method or property
register_dataframe_accessor(name: str, *, backend: Optional[str] = None)

# Register Series method or property
register_series_accessor(name: str, *, backend: Optional[str] = None)

# Register BasePandasDataset method (inherited by both DataFrame and Series)
register_base_accessor(name: str, *, backend: Optional[str] = None)

# Register module-level function (e.g., pd.concat, pd.read_csv)
register_pd_accessor(name: str, *, backend: Optional[str] = None)

# Register DataFrameGroupBy method
register_dataframe_groupby_accessor(name: str, *, backend: Optional[str] = None)

# Register SeriesGroupBy method
register_series_groupby_accessor(name: str, *, backend: Optional[str] = None)
```

The `backend` parameter determines the scope of the registration:
- `backend=None`: Registers as default implementation for all backends
- `backend="BackendName"`: Registers only for the specified backend (e.g., `"Ray"`, `"Pandas"`, `"Dask"`)

**Sources:** [modin/pandas/api/extensions/extensions.py:135-407]()

### Registration Examples

#### Example 1: Backend-Specific DataFrame Method

```python
@register_dataframe_accessor("custom_sum", backend="Ray")
def ray_optimized_sum(self, axis=0):
    # Ray-specific optimized implementation
    return self._query_compiler.custom_sum_impl(axis=axis)
```

This registers a `custom_sum` method only for DataFrames on the Ray backend. When called on a Ray DataFrame, this implementation executes. On other backends, the method is not available.

**Sources:** [modin/tests/pandas/extensions/test_dataframe_extensions.py:28-38]()

#### Example 2: Default Implementation for All Backends

```python
@register_series_accessor("moving_average")
def default_moving_average(self, window=3):
    return self.rolling(window=window).mean()
```

This registers a `moving_average` method for all backends. Any Series object can call this method regardless of backend.

**Sources:** [modin/tests/pandas/extensions/test_series_extensions.py:27-37]()

#### Example 3: Module-Level Function Override

```python
@register_pd_accessor("concat", backend="Pandas")
def pandas_concat(*args, **kwargs):
    # Custom concat implementation for Pandas backend
    return custom_pandas_concat_logic(*args, **kwargs)
```

This overrides the `pd.concat` function only when the current backend is Pandas.

**Sources:** [modin/tests/pandas/extensions/test_pd_extensions.py:127-144]()

#### Example 4: Property Registration

```python
@register_dataframe_accessor("custom_columns", backend="Ray")
@property
def custom_columns(self):
    return self._query_compiler.columns[::-1]
```

Properties can be registered using the `@property` decorator. The extension system recognizes properties and handles them appropriately during attribute access.

**Sources:** [modin/tests/pandas/extensions/test_dataframe_extensions.py:192-211]()

### Non-Extendable Attributes

Certain attributes cannot be extended because they are used internally by the extensions system itself. These are defined in `_NON_EXTENDABLE_ATTRIBUTES`:

```python
_NON_EXTENDABLE_ATTRIBUTES = {
    "__getattribute__", "__setattr__", "__delattr__", "__getattr__",
    "_getattribute__from_extension_impl", "_getattr__from_extension_impl",
    "get_backend", "move_to", "set_backend",
    "_get_extension", "_query_compiler", "_get_query_compiler",
    "_copy_into", "_update_inplace",
    "is_backend_pinned", "_set_backend_pinned", "pin_backend", "unpin_backend",
    "__dict__"
}
```

Attempting to register an extension with any of these names raises a `ValueError`.

**Sources:** [modin/core/storage_formats/pandas/query_compiler_caster.py:85-107]()

## Extension Lookup and Dispatch

### Lookup Resolution Order

When an attribute is accessed on a DataFrame, Series, or other extensible object, the system follows this resolution order:

#### Diagram: Extension Lookup Flow

```mermaid
graph TB
    ACCESS["Attribute Access:<br/>df.method_name()"]
    
    subgraph "Python Attribute Lookup"
        GETATTR["__getattribute__"]
        EXTENSION_CHECK["_getattribute__from_extension_impl"]
        FALLBACK["object.__getattribute__"]
    end
    
    subgraph "Extension Resolution"
        GET_EXT["_get_extension(name, extensions)"]
        BACKEND_CHECK["Check extensions[backend][name]"]
        DEFAULT_CHECK["Check extensions[None][name]"]
        SENTINEL["Return sentinel"]
    end
    
    subgraph "Result"
        CALLABLE_CHECK{"Is callable<br/>extension?"}
        WRAP_CHECK{"Already wrapped?"}
        PROPERTY_CHECK{"Is property?"}
        INVOKE_PROP["Call property.__get__"]
        RETURN_EXT["Return extension"]
        GET_WRAPPED["Get wrapped method"]
        INVOKE["Invoke wrapped method"]
    end
    
    ACCESS --> GETATTR
    GETATTR --> EXTENSION_CHECK
    EXTENSION_CHECK --> GET_EXT
    
    GET_EXT --> BACKEND_CHECK
    BACKEND_CHECK -->|Found| CALLABLE_CHECK
    BACKEND_CHECK -->|Not found| DEFAULT_CHECK
    DEFAULT_CHECK -->|Found| CALLABLE_CHECK
    DEFAULT_CHECK -->|Not found| SENTINEL
    
    SENTINEL --> FALLBACK
    
    CALLABLE_CHECK -->|No| PROPERTY_CHECK
    CALLABLE_CHECK -->|Yes| WRAP_CHECK
    
    PROPERTY_CHECK -->|Yes| INVOKE_PROP
    PROPERTY_CHECK -->|No| RETURN_EXT
    
    WRAP_CHECK -->|No| RETURN_EXT
    WRAP_CHECK -->|Yes| GET_WRAPPED
    GET_WRAPPED --> INVOKE
    
    INVOKE_PROP --> RETURN_EXT
```

**Sources:** [modin/core/storage_formats/pandas/query_compiler_caster.py:327-391](), [modin/core/storage_formats/pandas/query_compiler_caster.py:393-438]()

### Method Wrapping and Argument Casting

When a callable extension is registered, the system wraps it with `wrap_function_in_argument_caster`. This wrapper:

1. **Identifies the appropriate backend** based on query compiler arguments
2. **Retrieves the correct extension implementation** for that backend
3. **Casts arguments** to the selected backend if needed
4. **Invokes the extension** with casted arguments
5. **Handles backend switching** (pre-operation and post-operation)

#### Diagram: Method Wrapping and Invocation

```mermaid
graph TB
    CALL["User calls:<br/>df.method(*args, **kwargs)"]
    
    subgraph "Wrapper: wrap_function_in_argument_caster"
        EXTRACT_QC["Extract query compilers<br/>from arguments"]
        CALC["BackendCostCalculator<br/>determines target backend"]
        PRE_SWITCH["_maybe_switch_backend_pre_op"]
        GET_BACKEND_EXT["_get_extension_for_method<br/>for target backend"]
        CAST_ARGS["Cast arguments<br/>visit_nested_args"]
        INVOKE_EXT["Invoke extension implementation"]
        POST_SWITCH["_maybe_switch_backend_post_op"]
    end
    
    subgraph "Backend Selection"
        QC_LIST["List of QueryCompilers"]
        SINGLE["Single backend?"]
        MULTI["Multiple backends?"]
        COST_CALC["Cost-based selection"]
        FIRST_BACKEND["Use first QC backend"]
    end
    
    CALL --> EXTRACT_QC
    EXTRACT_QC --> QC_LIST
    
    QC_LIST --> SINGLE
    QC_LIST --> MULTI
    
    SINGLE --> FIRST_BACKEND
    MULTI --> CALC
    CALC --> COST_CALC
    
    COST_CALC --> PRE_SWITCH
    FIRST_BACKEND --> PRE_SWITCH
    
    PRE_SWITCH --> GET_BACKEND_EXT
    GET_BACKEND_EXT --> CAST_ARGS
    CAST_ARGS --> INVOKE_EXT
    INVOKE_EXT --> POST_SWITCH
    POST_SWITCH --> RESULT["Return result"]
```

**Sources:** [modin/core/storage_formats/pandas/query_compiler_caster.py:869-1009](), [modin/core/storage_formats/pandas/query_compiler_caster.py:1011-1149]()

### Argument Casting Process

The `visit_nested_args` function recursively traverses arguments to cast any `QueryCompilerCaster` objects to the target backend:

```python
def visit_nested_args(arguments, fn: callable):
    # Handles tuple, list, dict, FrozenList, ValuesView, pandas.NamedAgg
    # Recursively applies fn to all elements
```

This ensures that when a method is invoked, all DataFrame/Series arguments are on the same backend, preventing expensive cross-backend operations.

**Sources:** [modin/core/storage_formats/pandas/query_compiler_caster.py:441-488]()

## Pre/Post-Operation Backend Switching

The extensions system integrates with automatic backend switching by allowing operations to be designated as switch points.

### Switch Point Registration

#### Pre-Operation Switch Points

Pre-operation switch points evaluate whether to switch backends *before* executing an operation:

```python
register_function_for_pre_op_switch(
    class_name: Optional[str],
    backend: str,
    method: str
)
```

This registers a method as a candidate for pre-operation switching. Before the method executes, the cost calculator evaluates all active backends and may switch arguments to a more optimal backend.

**Example Use Case:** A join operation on large datasets might benefit from switching to a cloud backend before execution.

**Sources:** [modin/core/storage_formats/pandas/query_compiler_caster.py:1152-1197]()

#### Post-Operation Switch Points

Post-operation switch points evaluate whether to switch backends *after* executing an operation:

```python
register_function_for_post_op_switch(
    class_name: Optional[str],
    backend: str,
    method: str
)
```

This is useful when an operation produces a result significantly smaller than the input (e.g., aggregations) and moving the result to a different backend would be beneficial.

**Example Use Case:** After aggregating a large dataset down to a single row, switch to a local backend for further operations.

**Sources:** [modin/core/storage_formats/pandas/query_compiler_caster.py:1199-1245]()

### Switch Point Storage

Switch points are stored in module-level dictionaries indexed by `BackendAndClassName`:

```python
BackendAndClassName = namedtuple("BackendAndClassName", ["backend", "class_name"])

_CLASS_AND_BACKEND_TO_PRE_OP_SWITCH_METHODS: defaultdict[BackendAndClassName, set[str]]
_CLASS_AND_BACKEND_TO_POST_OP_SWITCH_METHODS: defaultdict[BackendAndClassName, set[str]]
```

The `class_name` field is:
- The class name for instance methods (e.g., `"DataFrame"`, `"Series"`)
- `None` for module-level functions (e.g., `pd.read_csv`, `pd.concat`)

**Sources:** [modin/core/storage_formats/pandas/query_compiler_caster.py:129-139]()

### Switch Point Example

```python
# Register that read_json should consider switching after execution
register_function_for_post_op_switch(
    class_name=None,  # module-level function
    backend="Big_Data_Cloud",
    method="read_json"
)
```

After this registration, when `pd.read_json` completes on the `Big_Data_Cloud` backend, the system evaluates whether to move the resulting DataFrame to another backend (e.g., `Small_Data_Local`) based on the result size and cost calculations.

**Sources:** [modin/tests/pandas/native_df_interoperability/test_compiler_caster.py:821-827]()

## QueryCompilerCaster ABC

The `QueryCompilerCaster` abstract base class provides the foundation for the extensions system. All extensible classes (DataFrame, Series, BasePandasDataset) inherit from this class.

### Core Methods

#### Diagram: QueryCompilerCaster Interface

```mermaid
graph TB
    subgraph "QueryCompilerCaster ABC"
        subgraph "Abstract Methods"
            GET_QC["_get_query_compiler()<br/>→ BaseQueryCompiler"]
            GET_BACKEND["get_backend()<br/>→ str"]
            SET_BACKEND["set_backend(backend, inplace)<br/>→ Optional[Self]"]
            IS_PINNED["is_backend_pinned()<br/>→ bool"]
            SET_PINNED["_set_backend_pinned(pinned, inplace)<br/>→ Optional[Self]"]
            COPY_INTO["_copy_into(other)<br/>→ None"]
        end
        
        subgraph "Concrete Methods"
            GET_EXT["_get_extension(name, extensions)<br/>→ Any"]
            GETATTR_EXT["_getattribute__from_extension_impl<br/>(item, extensions)"]
            PIN["pin_backend(inplace)<br/>→ Optional[Self]"]
            UNPIN["unpin_backend(inplace)<br/>→ Optional[Self]"]
            MOVE["move_to(backend, inplace)<br/>→ Optional[Self]"]
        end
    end
    
    subgraph "Implementations"
        DF["DataFrame"]
        SER["Series"]
        BASE["BasePandasDataset"]
    end
    
    GET_QC -.implemented by.-> DF
    GET_QC -.implemented by.-> SER
    GET_BACKEND -.implemented by.-> BASE
    SET_BACKEND -.implemented by.-> BASE
    
    PIN --> SET_PINNED
    UNPIN --> SET_PINNED
    MOVE --> SET_BACKEND
```

**Sources:** [modin/core/storage_formats/pandas/query_compiler_caster.py:161-325]()

### Backend Pinning

Backend pinning prevents automatic backend switching for a specific DataFrame or Series:

```python
# Pin the backend to prevent automatic switching
df_pinned = df.pin_backend()

# Operations on pinned dataframes don't trigger automatic backend switches
result = df_pinned.groupby('col').sum()  # Stays on same backend

# Unpin to allow automatic switching again
df_unpinned = df_pinned.unpin_backend()
```

Pinning state is propagated through operations: if any input to an operation is pinned, the result is also pinned.

**Sources:** [modin/core/storage_formats/pandas/query_compiler_caster.py:229-259](), [modin/tests/pandas/native_df_interoperability/test_compiler_caster.py:941-982]()

## Extension Lifecycle

### Initialization During Class Definition

When a class inheriting from `QueryCompilerCaster` is defined, the `__init_subclass__` method automatically applies argument casting to all methods:

```python
@classmethod
def __init_subclass__(cls, **kwargs: Dict) -> None:
    super().__init_subclass__(**kwargs)
    apply_argument_cast_to_class(cls)
```

The `apply_argument_cast_to_class` function:
1. Iterates over all methods and properties in the class
2. Stores the original implementation in `cls._extensions[None][method_name]`
3. Wraps the method with `wrap_function_in_argument_caster`
4. Replaces the class method with the wrapped version

**Sources:** [modin/core/storage_formats/pandas/query_compiler_caster.py:165-182](), [modin/core/storage_formats/pandas/query_compiler_caster.py:527-595]()

### Runtime Extension Registration

Extensions can be registered at runtime using the decorator functions. The registration process:

1. Validates the attribute name is not in `_NON_EXTENDABLE_ATTRIBUTES`
2. Stores the extension in the appropriate dictionary: `extensions[backend][name] = implementation`
3. If the extension is callable and not already in the class namespace, wraps it and adds it to the class
4. For module-level class overrides (e.g., `pd.Index`), deletes the original attribute to force `__getattr__` lookup

**Sources:** [modin/pandas/api/extensions/extensions.py:37-132]()

### Extension Resolution at Access Time

When an attribute is accessed:

1. Python calls `__getattribute__`
2. `__getattribute__` calls `_getattribute__from_extension_impl`
3. Extension lookup checks `extensions[current_backend][name]`, then `extensions[None][name]`
4. If found and not callable, returns the extension directly (or calls `__get__` for properties)
5. If callable, returns the wrapper that will dispatch to the correct backend implementation when invoked
6. If not found, falls back to normal attribute lookup

**Sources:** [modin/core/storage_formats/pandas/query_compiler_caster.py:352-391]()

## Integration with Backend Cost Calculation

The extensions system integrates deeply with backend cost calculation (see [Backend Switching and Cost Calculation](#5.2)):

1. **Query Compiler Extraction**: The wrapper extracts all `QueryCompiler` objects from method arguments
2. **Cost Calculation**: If multiple backends are present, `BackendCostCalculator` determines the optimal target backend
3. **Argument Casting**: All arguments are cast to the target backend
4. **Extension Selection**: The wrapper retrieves the extension implementation for the target backend
5. **Invocation**: The backend-specific implementation executes
6. **Post-Operation Switch**: For registered post-op switch points, the result may be moved to a different backend

This seamless integration allows the extensions system to provide backend-specific optimizations while maintaining API compatibility.

**Sources:** [modin/core/storage_formats/pandas/query_compiler_caster.py:1011-1149](), [modin/core/storage_formats/base/query_compiler_calculator.py:76-331]()

---

# Page: I/O System

# I/O System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modin/core/io/column_stores/column_store_dispatcher.py](modin/core/io/column_stores/column_store_dispatcher.py)
- [modin/core/io/column_stores/feather_dispatcher.py](modin/core/io/column_stores/feather_dispatcher.py)
- [modin/core/io/column_stores/parquet_dispatcher.py](modin/core/io/column_stores/parquet_dispatcher.py)
- [modin/core/io/file_dispatcher.py](modin/core/io/file_dispatcher.py)
- [modin/core/io/sql/sql_dispatcher.py](modin/core/io/sql/sql_dispatcher.py)
- [modin/core/io/text/excel_dispatcher.py](modin/core/io/text/excel_dispatcher.py)
- [modin/core/io/text/json_dispatcher.py](modin/core/io/text/json_dispatcher.py)
- [modin/core/io/text/text_file_dispatcher.py](modin/core/io/text/text_file_dispatcher.py)
- [modin/core/storage_formats/pandas/parsers.py](modin/core/storage_formats/pandas/parsers.py)
- [modin/core/storage_formats/pandas/utils.py](modin/core/storage_formats/pandas/utils.py)
- [modin/db_conn.py](modin/db_conn.py)

</details>



The I/O System in Modin is responsible for reading and writing data from various formats, providing efficient, parallelized data ingestion and storage capabilities. This system allows Modin to load data much faster than pandas by distributing the work across multiple cores or machines, while maintaining a pandas-compatible API.

## Overview of the I/O Architecture

Modin's I/O system employs a layered architecture that handles data ingestion and storage through a series of specialized components:

```mermaid
flowchart TD
    User["User Code"] -->|"read_csv(), read_parquet(), etc."| APILayer["Pandas API Layer"]
    APILayer --> FactoryDispatcher["FactoryDispatcher"]
    FactoryDispatcher --> ExecutionFactories["Execution-Specific Factories"]
    ExecutionFactories --> IOClasses["Execution-Specific IO Classes"]
    
    subgraph "Format-Specific Dispatchers"
        IOClasses --> TextFileDisp["TextFileDispatcher"]
        IOClasses --> ColumnStoreDisp["ColumnStoreDispatcher"]
        IOClasses --> SQLDisp["SQLDispatcher"]
    end
    
    TextFileDisp --> CSVDisp["CSVDispatcher"]
    TextFileDisp --> JSONDisp["JSONDispatcher"]
    TextFileDisp --> ExcelDisp["ExcelDispatcher"]
    ColumnStoreDisp --> ParquetDisp["ParquetDispatcher"]
    ColumnStoreDisp --> FeatherDisp["FeatherDispatcher"]
    
    subgraph "Parsers"
        CSVDisp --> CSVParser["PandasCSVParser"]
        JSONDisp --> JSONParser["PandasJSONParser"]
        ExcelDisp --> ExcelParser["PandasExcelParser"]
        ParquetDisp --> ParquetParser["PandasParquetParser"]
    end
    
    Parsers --> Workers["Worker Tasks"]
    Workers --> QueryCompiler["Query Compiler"]
    QueryCompiler --> DataFrame["Modin DataFrame"]
```

Sources: [modin/pandas/io.py](modin/pandas/io.py), [modin/core/execution/dispatching/factories/dispatcher.py](modin/core/execution/dispatching/factories/dispatcher.py), [modin/core/io/file_dispatcher.py](modin/core/io/file_dispatcher.py)

## Key Components

### Factory Dispatcher System

The Factory Dispatcher pattern is central to Modin's I/O system, enabling it to route I/O operations to the appropriate execution engine (Ray, Dask, Unidist) while maintaining a consistent API.

```mermaid
classDiagram
    class FactoryDispatcher {
        +get_factory()
        +read_csv()
        +read_parquet()
        +read_json()
        +read_sql()
        +to_csv()
        +to_parquet()
    }
    
    class BaseFactory {
        +_read_csv()
        +_read_parquet()
        +_read_json()
        +_read_sql()
        +_to_csv()
        +_to_parquet()
    }
    
    class PandasOnRayFactory {
        +io_cls: PandasOnRayIO
        +prepare()
    }
    
    class PandasOnDaskFactory {
        +io_cls: PandasOnDaskIO
        +prepare()
    }
    
    class PandasOnUnidistFactory {
        +io_cls: PandasOnUnidistIO
        +prepare()
    }
    
    FactoryDispatcher --> BaseFactory
    BaseFactory <|-- PandasOnRayFactory
    BaseFactory <|-- PandasOnDaskFactory
    BaseFactory <|-- PandasOnUnidistFactory
```

The `FactoryDispatcher` class routes I/O operations to the appropriate factory implementation based on the current execution engine (Ray, Dask, Unidist). Each factory then delegates to its corresponding I/O class for execution-specific implementation.

Sources: [modin/core/execution/dispatching/factories/dispatcher.py](modin/core/execution/dispatching/factories/dispatcher.py), [modin/core/execution/dispatching/factories/factories.py](modin/core/execution/dispatching/factories/factories.py)

### Dispatcher Hierarchy

Modin uses a hierarchy of dispatchers to handle different file formats:

```mermaid
classDiagram
    class FileDispatcher {
        +read()
        +deploy()
        +parse()
        +materialize()
        +build_query_compiler()
    }
    
    class TextFileDispatcher {
        +get_path_or_buffer()
        +build_partition()
        +partitioned_file()
        +offset()
        +rows_skipper_builder()
    }
    
    class ColumnStoreDispatcher {
        +build_columns()
        +build_query_compiler()
    }
    
    class SQLDispatcher {
        +read_sql_table()
        +read_sql_query()
    }
    
    class CSVDispatcher {
        +_read()
        +_validate_kwargs()
    }
    
    class ParquetDispatcher {
        +_read()
        +_determine_partitioning()
        +call_deploy()
        +get_dataset()
    }
    
    FileDispatcher <|-- TextFileDispatcher
    FileDispatcher <|-- ColumnStoreDispatcher
    FileDispatcher <|-- SQLDispatcher
    
    TextFileDispatcher <|-- CSVDispatcher
    TextFileDispatcher <|-- JSONDispatcher
    TextFileDispatcher <|-- ExcelDispatcher
    
    ColumnStoreDispatcher <|-- ParquetDispatcher
    ColumnStoreDispatcher <|-- FeatherDispatcher
    
    class JSONDispatcher
    class ExcelDispatcher
    class FeatherDispatcher
```

Sources: [modin/core/io/file_dispatcher.py](modin/core/io/file_dispatcher.py), [modin/core/io/text/text_file_dispatcher.py](modin/core/io/text/text_file_dispatcher.py), [modin/core/io/column_stores/column_store_dispatcher.py](modin/core/io/column_stores/column_store_dispatcher.py), [modin/core/io/sql/sql_dispatcher.py](modin/core/io/sql/sql_dispatcher.py)

### Parser System

Parsers are responsible for the actual parsing of data on worker nodes:

```mermaid
classDiagram
    class PandasParser {
        +generic_parse()
        +get_dtypes()
        +single_worker_read()
    }
    
    class PandasCSVParser {
        +parse()
        +read_callback()
    }
    
    class PandasJSONParser {
        +parse()
    }
    
    class PandasParquetParser {
        +parse()
        +_read_row_group_chunk()
    }
    
    class PandasExcelParser {
        +parse()
        +get_sheet_data()
    }
    
    PandasParser <|-- PandasCSVParser
    PandasParser <|-- PandasJSONParser
    PandasParser <|-- PandasParquetParser
    PandasParser <|-- PandasExcelParser
```

Sources: [modin/core/storage_formats/pandas/parsers.py](modin/core/storage_formats/pandas/parsers.py)

## Parallelized Reading Process

Modin's I/O system parallelizes data loading by splitting files into chunks that can be processed independently. The specifics vary by file format:

### Text Files (CSV, JSON, etc.)

For text-based formats, files are split by byte offsets:

```mermaid
sequenceDiagram
    participant User
    participant API as "Pandas API Layer"
    participant Dispatcher as "TextFileDispatcher"
    participant Parser as "Parser"
    participant Workers as "Worker Nodes"
    participant QC as "Query Compiler"
    
    User->>API: read_csv(file)
    API->>Dispatcher: _read(file, **kwargs)
    Dispatcher->>Dispatcher: partitioned_file(file)
    Note over Dispatcher: Calculates byte ranges for each partition
    
    loop For each partition
        Dispatcher->>Workers: deploy(parse, start, end, **kwargs)
    end
    
    loop In parallel on each worker
        Workers->>Parser: parse(file, start, end, **kwargs)
        Parser->>Parser: Read bytes from start to end
        Parser->>Parser: Parse into DataFrame
        Parser-->>Workers: Return DataFrame partition
    end
    
    Workers-->>Dispatcher: Return partition results
    Dispatcher->>QC: build_query_compiler(partitions)
    QC-->>API: Return query compiler
    API-->>User: Return DataFrame
```

Sources: [modin/core/io/text/text_file_dispatcher.py:147-348](modin/core/io/text/text_file_dispatcher.py), [modin/core/storage_formats/pandas/parsers.py:165-231](modin/core/storage_formats/pandas/parsers.py)

### Columnar Stores (Parquet, Feather)

For columnar stores like Parquet, parallelization often happens at the row group level:

```mermaid
sequenceDiagram
    participant User
    participant API as "Pandas API Layer"
    participant Dispatcher as "ParquetDispatcher"
    participant Parser as "PandasParquetParser"
    participant Workers as "Worker Nodes"
    participant QC as "Query Compiler"
    
    User->>API: read_parquet(file)
    API->>Dispatcher: _read(file, **kwargs)
    Dispatcher->>Dispatcher: get_dataset(file)
    Note over Dispatcher: Creates appropriate Dataset object
    
    Dispatcher->>Dispatcher: _determine_partitioning()
    Note over Dispatcher: Divides row groups among partitions
    
    Dispatcher->>Dispatcher: build_columns()
    Note over Dispatcher: Divides columns into column partitions
    
    loop For each (row partition, column partition)
        Dispatcher->>Workers: deploy(parse, files_for_parser, columns, **kwargs)
    end
    
    loop In parallel on each worker
        Workers->>Parser: parse(files_for_parser, columns, **kwargs)
        Parser->>Parser: Read specified row groups and columns
        Parser->>Parser: Parse into DataFrame
        Parser-->>Workers: Return DataFrame partition
    end
    
    Workers-->>Dispatcher: Return partition results
    Dispatcher->>Dispatcher: build_index()
    Dispatcher->>QC: build_query_compiler(partitions)
    QC-->>API: Return query compiler
    API-->>User: Return DataFrame
```

Sources: [modin/core/io/column_stores/parquet_dispatcher.py:348-801](modin/core/io/column_stores/parquet_dispatcher.py), [modin/core/storage_formats/pandas/parsers.py:700-956](modin/core/storage_formats/pandas/parsers.py)

## Supported I/O Functions

Modin supports a wide range of I/O functions with varying degrees of optimization:

| Function | Optimized? | Notes |
|----------|------------|-------|
| `read_csv` | Yes | Fully parallelized |
| `read_parquet` | Yes | Fully parallelized |
| `read_json` | Yes | Fully parallelized |
| `read_excel` | Yes | Mostly parallelized |
| `read_hdf` | No | Defaults to pandas |
| `read_feather` | Yes | Fully parallelized |
| `read_sql` | Yes | Fully parallelized |
| `read_fwf` | Yes | Fully parallelized |
| `read_stata` | Yes | Fully parallelized |
| `read_sas` | Yes | Parallelized |
| `read_pickle` | Yes | Parallelized |
| `read_html` | No | Defaults to pandas |
| `read_xml` | No | Defaults to pandas |
| `to_csv` | Yes | Parallelized on some engines |
| `to_parquet` | Yes | Parallelized |
| `to_sql` | Yes | Parallelized |

Sources: [modin/pandas/io.py:134-803](modin/pandas/io.py), [docs/supported_apis/io_supported.rst](docs/supported_apis/io_supported.rst)

## Experimental I/O Features

Modin includes experimental I/O features that extend pandas functionality:

```mermaid
flowchart LR
    subgraph "Experimental I/O Functions"
        read_csv_glob["read_csv_glob()"]
        read_parquet_glob["read_parquet_glob()"]
        read_json_glob["read_json_glob()"]
        read_pickle_glob["read_pickle_glob()"]
        read_xml_glob["read_xml_glob()"]
        read_sql_distributed["read_sql_distributed()"]
        read_custom_text["read_custom_text()"]
    end
    
    subgraph "Experimental Writing Functions"
        to_pickle_glob["to_pickle_glob()"]
        to_parquet_glob["to_parquet_glob()"]
        to_json_glob["to_json_glob()"]
        to_xml_glob["to_xml_glob()"]
    end
    
    Modin["modin.experimental.pandas"] --> read_csv_glob
    Modin --> read_parquet_glob
    Modin --> read_json_glob
    Modin --> read_pickle_glob
    Modin --> read_xml_glob
    Modin --> read_sql_distributed
    Modin --> read_custom_text
    
    DataFrame["DataFrame.modin"] --> to_pickle_glob
    DataFrame --> to_parquet_glob
    DataFrame --> to_json_glob
    DataFrame --> to_xml_glob
```

These features provide additional capabilities like:
- Reading multiple files using glob patterns
- Distributed SQL queries with partitioning options
- Custom text file reading with user-defined parser functions

Sources: [modin/experimental/pandas/__init__.py](modin/experimental/pandas/__init__.py), [modin/experimental/pandas/io.py](modin/experimental/pandas/io.py), [modin/pandas/accessor.py:207-365](modin/pandas/accessor.py), [docs/usage_guide/advanced_usage/index.rst:36-62](docs/usage_guide/advanced_usage/index.rst)

## Execution Engine Integration

The I/O system integrates with different execution engines through engine-specific I/O classes:

```mermaid
classDiagram
    class BaseIO {
        +read_csv()
        +read_parquet()
        +read_json()
        +from_pandas()
        +to_csv()
        +to_parquet()
    }
    
    class PandasOnRayIO {
        +frame_cls: PandasOnRayDataframe
        +frame_partition_cls: PandasOnRayDataframePartition
        +query_compiler_cls: PandasQueryCompiler
        +read_csv()
        +from_ray()
        +to_ray()
    }
    
    class PandasOnDaskIO {
        +frame_cls: PandasOnDaskDataframe
        +frame_partition_cls: PandasOnDaskDataframePartition
        +query_compiler_cls: PandasQueryCompiler
        +read_csv()
        +from_dask()
        +to_dask()
    }
    
    class PandasOnUnidistIO {
        +frame_cls: PandasOnUnidistDataframe
        +frame_partition_cls: PandasOnUnidistDataframePartition
        +query_compiler_cls: PandasQueryCompiler
        +read_csv()
    }
    
    BaseIO <|-- PandasOnRayIO
    BaseIO <|-- PandasOnDaskIO
    BaseIO <|-- PandasOnUnidistIO
```

Each execution engine provides its own implementation for reading and writing data, with engine-specific optimizations.

Sources: [modin/core/io/io.py](modin/core/io/io.py), [modin/core/execution/ray/implementations/pandas_on_ray/io/io.py](modin/core/execution/ray/implementations/pandas_on_ray/io/io.py), [modin/core/execution/dask/implementations/pandas_on_dask/io/io.py](modin/core/execution/dask/implementations/pandas_on_dask/io/io.py), [modin/core/execution/unidist/implementations/pandas_on_unidist/io/io.py](modin/core/execution/unidist/implementations/pandas_on_unidist/io/io.py)

## Using the I/O System

### Basic Usage

The I/O system provides a pandas-compatible API that automatically leverages parallel execution:

```python
# Import modin.pandas instead of pandas
import modin.pandas as pd

# Read data using familiar pandas API
df = pd.read_csv("large_file.csv")

# Write data
df.to_parquet("output.parquet")
```

### Experimental Features

Experimental features can be accessed through the `modin.experimental.pandas` module:

```python
import modin.experimental.pandas as pd

# Read all CSV files in a directory
df = pd.read_csv_glob("data/*.csv")

# Distributed SQL query with partitioning
df = pd.read_sql(
    "SELECT * FROM large_table",
    connection,
    partition_column="id",
    lower_bound=0,
    upper_bound=1000000,
    max_sessions=4
)
```

Sources: [modin/experimental/pandas/io.py:33-120](modin/experimental/pandas/io.py), [docs/usage_guide/advanced_usage/index.rst:36-62](docs/usage_guide/advanced_usage/index.rst)

## Conclusion

Modin's I/O system provides a powerful framework for parallel data ingestion and storage, allowing users to efficiently work with large datasets using a familiar pandas API. The system's layered architecture and support for multiple execution engines enable flexibility and performance across different environments.

---

# Page: I/O Architecture and File Dispatchers

# I/O Architecture and File Dispatchers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modin/core/io/column_stores/column_store_dispatcher.py](modin/core/io/column_stores/column_store_dispatcher.py)
- [modin/core/io/column_stores/feather_dispatcher.py](modin/core/io/column_stores/feather_dispatcher.py)
- [modin/core/io/column_stores/parquet_dispatcher.py](modin/core/io/column_stores/parquet_dispatcher.py)
- [modin/core/io/file_dispatcher.py](modin/core/io/file_dispatcher.py)
- [modin/core/io/sql/sql_dispatcher.py](modin/core/io/sql/sql_dispatcher.py)
- [modin/core/io/text/excel_dispatcher.py](modin/core/io/text/excel_dispatcher.py)
- [modin/core/io/text/json_dispatcher.py](modin/core/io/text/json_dispatcher.py)
- [modin/core/io/text/text_file_dispatcher.py](modin/core/io/text/text_file_dispatcher.py)
- [modin/core/storage_formats/pandas/parsers.py](modin/core/storage_formats/pandas/parsers.py)
- [modin/core/storage_formats/pandas/utils.py](modin/core/storage_formats/pandas/utils.py)
- [modin/db_conn.py](modin/db_conn.py)

</details>



## Purpose and Scope

This document describes the dispatcher layer of Modin's distributed I/O system, which determines how to partition input data sources for parallel reading. Dispatchers are responsible for analyzing file structure, computing partition boundaries, deploying remote read tasks, and assembling results into query compilers. 

This page focuses on the dispatcher architecture and partitioning strategies. For information about worker-side parsers that execute the actual data reading, see [Parsers and Format Support](#6.2).

**Sources:** [modin/core/io/file_dispatcher.py:14-355]()

---

## Dispatcher Class Hierarchy

Modin's I/O system uses a three-tier class hierarchy to handle different file format types:

```mermaid
graph TB
    FileDispatcher["FileDispatcher<br/>(file_dispatcher.py)"]
    
    TextFileDispatcher["TextFileDispatcher<br/>(text_file_dispatcher.py)"]
    ColumnStoreDispatcher["ColumnStoreDispatcher<br/>(column_store_dispatcher.py)"]
    SQLDispatcher["SQLDispatcher<br/>(sql_dispatcher.py)"]
    
    CSVDispatcher["CSVDispatcher"]
    JSONDispatcher["JSONDispatcher<br/>(json_dispatcher.py)"]
    ExcelDispatcher["ExcelDispatcher<br/>(excel_dispatcher.py)"]
    FWFDispatcher["FWFDispatcher"]
    
    ParquetDispatcher["ParquetDispatcher<br/>(parquet_dispatcher.py)"]
    FeatherDispatcher["FeatherDispatcher<br/>(feather_dispatcher.py)"]
    
    FileDispatcher --> TextFileDispatcher
    FileDispatcher --> ColumnStoreDispatcher
    FileDispatcher --> SQLDispatcher
    
    TextFileDispatcher --> CSVDispatcher
    TextFileDispatcher --> JSONDispatcher
    TextFileDispatcher --> ExcelDispatcher
    TextFileDispatcher --> FWFDispatcher
    
    ColumnStoreDispatcher --> ParquetDispatcher
    ColumnStoreDispatcher --> FeatherDispatcher
```

### Base FileDispatcher

The `FileDispatcher` class provides common functionality for all I/O operations:

| Method | Purpose |
|--------|---------|
| `read()` | High-level entry point that calls `_read()` and handles errors |
| `_read()` | Abstract method implemented by subclasses for format-specific reading |
| `deploy()` | Deploys remote tasks to backend workers |
| `parse()` | Abstract method for worker-side parsing |
| `materialize()` | Retrieves results from workers |
| `build_partition()` | Constructs partition objects from remote references |
| `file_exists()` | Checks if a file path exists (supports S3, fsspec URLs) |
| `file_size()` | Returns file size in bytes |
| `get_path()` | Normalizes file paths (handles URLs, absolute paths) |

**Sources:** [modin/core/io/file_dispatcher.py:116-355]()

---

## Core Dispatcher Architecture

### The Read Flow

All dispatchers follow a common pattern:

```mermaid
sequenceDiagram
    participant User
    participant Dispatcher
    participant Workers
    participant QueryCompiler
    
    User->>Dispatcher: read(file_path, **kwargs)
    Dispatcher->>Dispatcher: _read()
    Dispatcher->>Dispatcher: Analyze file structure
    Dispatcher->>Dispatcher: Determine partitioning
    Dispatcher->>Workers: deploy(parse, partition_args)
    Workers-->>Dispatcher: partition_ids, index_ids, dtype_ids
    Dispatcher->>Dispatcher: build_partition()
    Dispatcher->>Dispatcher: build_index()
    Dispatcher->>Dispatcher: build_query_compiler()
    Dispatcher->>QueryCompiler: Create QueryCompiler(frame)
    QueryCompiler-->>User: Return query compiler
```

### Key Class Attributes

Every dispatcher subclass must set these attributes:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `frame_cls` | Class | The `PandasDataframe` class for creating distributed frames |
| `frame_partition_cls` | Class | Partition wrapper class (e.g., `PandasOnRayDataframePartition`) |
| `query_compiler_cls` | Class | The `PandasQueryCompiler` class |

These are set by the backend-specific wrapper classes that inherit from dispatchers.

**Sources:** [modin/core/io/file_dispatcher.py:131-133](), [modin/core/io/file_dispatcher.py:136-174]()

### Deploy-Parse-Materialize Pattern

Dispatchers use a three-step pattern for distributed reading:

1. **Deploy**: Send parse tasks to workers with partition-specific parameters
   - Returns remote object references (not actual data)
   - Each task returns: `[df_chunks..., index, dtypes]`

2. **Parse**: Workers execute parser functions on their assigned data chunks
   - Handled by parser classes (covered in page [6.2](#6.2))
   - Returns split dataframes, indices, and dtypes

3. **Materialize**: Retrieve specific results from workers when needed
   - Used selectively (e.g., for indices, dtypes, row counts)
   - Most data stays distributed as remote references

**Sources:** [modin/core/io/file_dispatcher.py:293-316]()

---

## Text File Dispatchers

### Byte-Based Partitioning Strategy

`TextFileDispatcher` handles CSV, JSON, Excel, and fixed-width format (FWF) files using byte-based partitioning:

```mermaid
graph TB
    subgraph "File Partitioning Process"
        File["Input File<br/>(text data)"]
        Analyze["partitioned_file()<br/>Calculate byte ranges"]
        Splits["Partition Splits<br/>[(start, end), ...]"]
        Deploy["_launch_tasks()<br/>Deploy parse tasks"]
        Workers["Workers read<br/>byte ranges"]
    end
    
    File --> Analyze
    Analyze --> Splits
    Splits --> Deploy
    Deploy --> Workers
    
    subgraph "Boundary Detection"
        QuoteCheck["Quote counting<br/>(if is_quoting=True)"]
        LineCheck["_read_rows()<br/>Find line boundaries"]
        Offset["offset()<br/>Skip to next line"]
    end
    
    Analyze --> QuoteCheck
    QuoteCheck --> LineCheck
    LineCheck --> Offset
```

### Core Partitioning Method

The `partitioned_file()` method computes byte ranges for each partition:

```python
# Simplified logic from text_file_dispatcher.py:207-348
def partitioned_file(f, num_partitions, nrows, skiprows, 
                     quotechar, is_quoting, encoding, newline, 
                     header_size, pre_reading):
    """
    Returns:
        result: List of (start_byte, end_byte) tuples
        pd_df_metadata: Optional DataFrame for metadata extraction
    """
```

**Key parameters:**
- `num_partitions`: Target number of partitions (from `NPartitions.get()`)
- `nrows`: Optional row limit for reading
- `skiprows`: Rows to skip at the beginning
- `quotechar`: Quote character for CSV parsing (default: `"`)
- `is_quoting`: Whether to handle quoted fields that span multiple lines
- `header_size`: Number of header rows
- `pre_reading`: Rows to read before main partitioning (for metadata)

**Sources:** [modin/core/io/text/text_file_dispatcher.py:206-348]()

### Quote and Line Boundary Handling

Text files require careful boundary detection to avoid splitting rows:

#### The `offset()` Method

Moves file pointer forward while respecting line and quote boundaries:

```python
# From text_file_dispatcher.py:150-204
def offset(f, offset_size, quotechar, is_quoting, encoding, newline):
    """
    1. Read offset_size bytes
    2. If is_quoting=True, count quotes to check if inside quoted field
    3. Call _read_rows() to advance to next complete line
    4. Returns: outside_quotes (bool) - whether we ended outside quotes
    """
```

#### The `_read_rows()` Method

Reads exact number of rows, handling multi-line quoted fields:

```python
# From text_file_dispatcher.py:351-419
def _read_rows(f, nrows, quotechar, is_quoting, 
               outside_quotes, encoding, newline):
    """
    For each line:
        - Count quotes in line (modulo 2 check)
        - Toggle outside_quotes flag if odd number
        - Only count as complete row if outside_quotes=True
    Returns: (outside_quotes, rows_read)
    """
```

This ensures that a field like `"line1\nline2"` is not split across partitions.

**Sources:** [modin/core/io/text/text_file_dispatcher.py:149-419]()

### CSV and FWF Dispatchers

CSV and FWF dispatchers share the same partitioning logic through `TextFileDispatcher.generic_parse()`:

**Partitioning steps:**
1. Skip header and `skiprows` 
2. Compute partition byte ranges using `partitioned_file()`
3. For each partition: extract header bytes + partition data bytes
4. Workers parse using `pandas.read_csv()` or `pandas.read_fwf()`

**Key considerations:**
- Header is replicated to all workers (small overhead)
- Handles encodings like UTF-16 that may have multi-byte characters
- Supports `compression` parameter (decompressed before partitioning)

**Sources:** [modin/core/io/text/text_file_dispatcher.py:476-648](), [modin/core/storage_formats/pandas/parsers.py:165-231]()

### JSON Dispatcher

`JSONDispatcher` requires `lines=True` (JSON Lines format):

```python
# From json_dispatcher.py:61-64
if not kwargs.get("lines", False):
    return cls.single_worker_read(
        path_or_buf, reason="`lines` argument not supported", **kwargs
    )
```

**Partitioning approach:**
1. Read first line to extract column names
2. Use `partitioned_file()` to split by bytes (each line is a JSON object)
3. Workers parse with `pandas.read_json(lines=True)`

**Sources:** [modin/core/io/text/json_dispatcher.py:27-119]()

### Excel Dispatcher

`ExcelDispatcher` uses `openpyxl` for parallel reading:

**Partitioning strategy:**
1. Open Excel file as ZIP archive
2. Parse XML sheet structure to extract header
3. Partition XML by byte ranges (similar to CSV)
4. Adjust row numbers in XML chunks (`update_row_nums` regex)
5. Workers use `openpyxl.worksheet.WorksheetReader` to parse

**Limitations:**
- Only supports `openpyxl` engine
- Only reads one sheet at a time
- Does not support `skiprows` parameter

**Sources:** [modin/core/io/text/excel_dispatcher.py:31-286]()

### OpenFile Context Manager

All text dispatchers use the `OpenFile` context manager for consistent file handling:

```python
# From file_dispatcher.py:35-114
class OpenFile:
    """
    Context manager that:
    - Uses fsspec.open() for file access
    - Handles S3 buckets (tries anon=False, then anon=True on credential error)
    - Supports compression parameter
    - Works with local files, S3, HTTP, etc.
    """
```

**Sources:** [modin/core/io/file_dispatcher.py:35-114]()

---

## Columnar Store Dispatchers

### Column-Based Partitioning Strategy

`ColumnStoreDispatcher` handles Parquet and Feather files using column-based parallelization:

```mermaid
graph TB
    subgraph "Columnar Partitioning"
        File["Parquet/Feather File"]
        Metadata["Extract metadata:<br/>- Column names<br/>- Row groups (Parquet)<br/>- Index info"]
        ColSplit["build_columns()<br/>Split columns into partitions"]
        Deploy["call_deploy()<br/>Each partition reads subset of columns"]
        Workers["Workers read<br/>all rows, specific columns"]
    end
    
    File --> Metadata
    Metadata --> ColSplit
    ColSplit --> Deploy
    Deploy --> Workers
    
    subgraph "Result Assembly"
        Workers --> BuildPartition["build_partition()"]
        BuildPartition --> BuildIndex["build_index()"]
        BuildIndex --> BuildDtypes["build_dtypes()"]
        BuildDtypes --> QC["Query Compiler"]
    end
```

### Column Splitting Algorithm

The `build_columns()` method distributes columns across partitions:

```python
# From column_store_dispatcher.py:148-191
def build_columns(columns, num_row_parts=None):
    """
    Splits columns into chunks for parallel reading.
    
    Parameters:
        columns: List of column names to read
        num_row_parts: Number of row partitions (for alignment)
    
    Returns:
        col_partitions: List of column name lists
        column_widths: Number of columns in each partition
    
    Strategy:
        - For columnar formats, use min_block_size=1 (maximize parallelism)
        - If num_row_parts provided, adjust to avoid over-partitioning
        - Use compute_chunksize() for even distribution
    """
```

**Example:** Reading 100 columns with `NPartitions=4`:
- `column_chunksize = 100 // 4 = 25`
- `col_partitions = [[cols 0-24], [cols 25-49], [cols 50-74], [cols 75-99]]`
- `column_widths = [25, 25, 25, 25]`

**Sources:** [modin/core/io/column_stores/column_store_dispatcher.py:148-191]()

### Parquet Dispatcher

`ParquetDispatcher` implements row-group-based partitioning for rows and column-based for columns:

#### Dataset Abstraction

Modin uses `ColumnStoreDataset` to abstract PyArrow and FastParquet differences:

```python
# From parquet_dispatcher.py:42-296
class ColumnStoreDataset:
    """Base class for engine-specific dataset implementations"""
    
class PyArrowDataset(ColumnStoreDataset):
    """Uses pyarrow.parquet.ParquetDataset"""
    
class FastParquetDataset(ColumnStoreDataset):
    """Uses fastparquet.ParquetFile"""
```

**Common interface:**
- `files`: List of parquet file paths
- `row_groups_per_file`: Number of row groups in each file
- `columns`: Column names
- `pandas_metadata`: Pandas-specific metadata (index info)
- `to_pandas_dataframe(columns)`: Read specific columns

**Sources:** [modin/core/io/column_stores/parquet_dispatcher.py:42-296]()

#### Row Group Partitioning

The `_determine_partitioning()` method assigns row groups to partitions:

```python
# From parquet_dispatcher.py:349-421
def _determine_partitioning(dataset):
    """
    Algorithm:
    1. Count total row groups across all files
    2. Compute num_splits = min(NPartitions.get(), num_row_groups)
    3. Divide row groups evenly: part_size = num_row_groups // num_splits
    4. Handle remainder by giving some partitions one extra row group
    5. Create ParquetFileToRead objects specifying:
       - File path
       - Row group range (start, end)
    
    Returns: List of lists of ParquetFileToRead objects
             partition_files[i] = files/row groups for partition i
    """
```

**Example:** 3 files with [5, 3, 2] row groups, `NPartitions=4`:
- Total row groups: 10
- `part_sizes = [2, 2, 3, 3]` (distribute remainder)
- Partition 0: file0[0:2]
- Partition 1: file0[2:4]
- Partition 2: file0[4:5], file1[0:2]
- Partition 3: file1[2:3], file2[0:2]

**Sources:** [modin/core/io/column_stores/parquet_dispatcher.py:349-421]()

#### Deployment and Index Building

```python
# From parquet_dispatcher.py:423-477
def call_deploy(partition_files, col_partitions, storage_options, engine):
    """
    Creates 2D grid of tasks:
    - Rows: row group partitions
    - Columns: column partitions
    
    Each task reads:
    - Specific row groups from files
    - Specific subset of columns
    """

# From parquet_dispatcher.py:517-627
def build_index(dataset, partition_ids, index_columns, filters):
    """
    Handles three index cases:
    1. RangeIndex (no stored columns): Create unified RangeIndex
    2. Column-based index (no filters): Read index columns directly
    3. Column-based index (with filters): Materialize from partitions
    
    Returns: (index, needs_index_sync)
    """
```

The `needs_index_sync` flag indicates whether partition indices need synchronization with the frame index (true for RangeIndex or when index columns are empty).

**Sources:** [modin/core/io/column_stores/parquet_dispatcher.py:423-627]()

#### Partition Normalization

Parquet reads often create under-partitioned rows and over-partitioned columns. The `_normalize_partitioning()` method rebalances:

```python
# From parquet_dispatcher.py:629-736
def _normalize_partitioning(remote_parts, row_lengths, column_widths):
    """
    Row expansion (if actual_row_nparts < 1.5 * desired_row_nparts):
        - Split each row partition into multiple parts
        - Use _column_partitions_class.apply() for splitting
        
    Column shrinking (if actual_col_nparts > 1.5 * desired_col_nparts):
        - Combine column partitions
        - Use _row_partition_class.apply() for merging
        
    Target partition counts from:
        - MinRowPartitionSize.get()
        - MinColumnPartitionSize.get()
        - NPartitions.get()
    """
```

**Sources:** [modin/core/io/column_stores/parquet_dispatcher.py:629-736]()

### Feather Dispatcher

`FeatherDispatcher` is simpler than Parquet because Feather files are single-file:

**Reading strategy:**
1. Use `pyarrow.ipc.open_file()` to read metadata
2. Extract column names (filter out index columns)
3. Use `ColumnStoreDispatcher.build_query_compiler()` with column partitioning
4. Set `use_threads=False` to avoid nested parallelism

**Limitations:**
- Only supports `pyarrow` engine
- No row-group partitioning (reads all rows in each partition)
- Column-only parallelization

**Sources:** [modin/core/io/column_stores/feather_dispatcher.py:23-84]()

---

## SQL Dispatcher

### LIMIT/OFFSET Partitioning

`SQLDispatcher` partitions database queries using SQL `LIMIT` and `OFFSET` clauses:

```mermaid
graph TB
    subgraph "SQL Partitioning Strategy"
        Query["Original SQL query<br/>or table name"]
        RowCount["row_count_query()<br/>SELECT COUNT(*)"]
        ColNames["column_names_query()<br/>SELECT * WHERE 1=0"]
        Compute["Compute:<br/>limit = ceil(row_count / num_partitions)"]
        Deploy["Deploy partition queries"]
    end
    
    Query --> RowCount
    Query --> ColNames
    RowCount --> Compute
    Compute --> Deploy
    
    subgraph "Partition Queries"
        P0["Partition 0:<br/>LIMIT n OFFSET 0"]
        P1["Partition 1:<br/>LIMIT n OFFSET n"]
        P2["Partition 2:<br/>LIMIT n OFFSET 2n"]
        Pn["Partition N:<br/>LIMIT n OFFSET Nn"]
    end
    
    Deploy --> P0
    Deploy --> P1
    Deploy --> P2
    Deploy --> Pn
```

### ModinDatabaseConnection

The `ModinDatabaseConnection` class encapsulates database connection creation:

```python
# From db_conn.py:38-182
class ModinDatabaseConnection:
    """
    Purpose: Pickleable connection specification
    
    Supported libraries:
        - psycopg2 (PostgreSQL)
        - sqlalchemy (multiple backends)
    
    Key methods:
        - get_connection(): Create actual connection
        - column_names_query(sql): Generate column extraction query
        - row_count_query(sql): Generate COUNT(*) query
        - partition_query(sql, limit, offset): Generate partition query
    
    Dialect handling:
        - PostgreSQL/MySQL: LIMIT n OFFSET m
        - Microsoft SQL: OFFSET m ROWS FETCH NEXT n ROWS ONLY
    """
```

**Why needed:** SQLAlchemy Engine/Connection objects are not pickleable, so workers cannot receive them directly. Instead, each worker creates its own connection using stored arguments.

**Sources:** [modin/db_conn.py:38-182]()

### Partition Query Generation

The `partition_query()` method creates dialect-specific SQL:

```python
# From db_conn.py:156-181
def partition_query(query, limit, offset):
    """
    PostgreSQL/MySQL:
        SELECT * FROM (query) AS _MODIN_COUNT_QUERY 
        LIMIT {limit} OFFSET {offset}
    
    Microsoft SQL Server:
        SELECT * FROM (query) AS _MODIN_COUNT_QUERY 
        ORDER BY(SELECT NULL)
        OFFSET {offset} ROWS FETCH NEXT {limit} ROWS ONLY
    """
```

**Note:** The `ORDER BY(SELECT NULL)` is required by SQL Server syntax but doesn't actually order results.

**Sources:** [modin/db_conn.py:156-181]()

### SQL Read Flow

```python
# Simplified from sql_dispatcher.py:47-129
def _read(sql, con, index_col, **kwargs):
    # 1. Convert to ModinDatabaseConnection if needed
    if isinstance(con, str):
        con = ModinDatabaseConnection("sqlalchemy", con)
    
    # 2. Get row count and column names
    row_count = pandas.read_sql(con.row_count_query(sql), con.get_connection())
    columns = pandas.read_sql(con.column_names_query(sql), con.get_connection())
    
    # 3. Compute partition size
    num_partitions = NPartitions.get()
    limit = math.ceil(row_count / num_partitions)
    
    # 4. Deploy partition queries
    for part in range(num_partitions):
        offset = part * limit
        partition_query = con.partition_query(sql, limit, offset)
        deploy(parse, sql=partition_query, con=con, ...)
    
    # 5. Build index (RangeIndex or from index_col)
    # 6. Create frame and query compiler
```

**Sources:** [modin/core/io/sql/sql_dispatcher.py:32-129]()

---

## Fallback to Pandas

All dispatchers implement `single_worker_read()` for unsupported cases:

```python
# From parsers.py:288-329
def single_worker_read(fname, *args, reason: str, **kwargs):
    """
    Called when:
        - Unsupported parameters detected
        - File format not parallelizable
        - File doesn't exist
        - Buffer/file-like object passed (not path)
    
    Behavior:
        1. Log warning with reason
        2. Call pandas.read_*() directly
        3. Wrap result in query compiler using from_pandas()
    
    Special handling:
        - TextFileReader (chunksize): Wrap read() method
        - Dict result (Excel sheets): Wrap each dataframe
    """
```

### Common Fallback Triggers

| Dispatcher | Unsupported Parameters | Other Triggers |
|------------|----------------------|----------------|
| CSV/FWF | `chunksize`, `iterator`, `dialect`, `lineterminator`, `escapechar` | Non-file buffers, header/skiprows conflicts |
| JSON | `lines=False` | Non-file buffers |
| Excel | `engine != "openpyxl"`, `skiprows`, `sheet_name=None` or list | Non-path inputs |
| Parquet | Custom `filters` with certain operations, `filesystem` parameter | Partitioned columns in directory |
| SQL | Non-ModinDatabaseConnection, non-sqlalchemy engines | - |

**Sources:** [modin/core/storage_formats/pandas/parsers.py:288-329](), [modin/core/io/text/text_file_dispatcher.py:650-726]()

---

## Partitioning Utilities

### Compute Chunksize

Used across all dispatchers to calculate partition sizes:

```python
# From utils.py:28-58
def compute_chunksize(axis_len, num_splits, min_block_size):
    """
    Formula:
        chunksize = ceil(axis_len / num_splits)
        chunksize = max(chunksize, min_block_size)
    
    Purpose:
        - Ensures even distribution
        - Prevents too-small partitions
        - Respects MinRowPartitionSize / MinColumnPartitionSize
    """
```

**Sources:** [modin/core/storage_formats/pandas/utils.py:28-58]()

### Get Length List

Computes individual partition lengths:

```python
# From utils.py:156-183
def get_length_list(axis_len, num_splits, min_block_size):
    """
    Returns list of lengths for each partition.
    
    Example:
        axis_len=100, num_splits=4, min_block_size=1
        chunksize = 25
        returns [25, 25, 25, 25]
        
        axis_len=105, num_splits=4, min_block_size=1
        chunksize = 27 (ceil(105/4))
        returns [27, 27, 27, 24]
    """
```

**Sources:** [modin/core/storage_formats/pandas/utils.py:156-183]()

---

## Summary

The I/O dispatcher architecture provides a flexible, extensible system for parallel data reading:

**Key Design Principles:**
1. **Format-specific partitioning**: Text files use byte ranges, columnar files use row groups/columns, SQL uses LIMIT/OFFSET
2. **Lazy evaluation**: Deploy returns remote references, not data
3. **Boundary awareness**: Text dispatchers respect line and quote boundaries
4. **Graceful degradation**: Falls back to pandas for unsupported cases
5. **Backend agnostic**: Dispatchers work with Ray, Dask, Unidist, or Python backends

**Main Classes:**
- `FileDispatcher`: Base class with common utilities
- `TextFileDispatcher`: CSV, JSON, Excel, FWF (byte-based)
- `ColumnStoreDispatcher`: Parquet, Feather (column-based)
- `SQLDispatcher`: Database queries (LIMIT/OFFSET)

**Next Steps:** For information about how workers parse the data chunks identified by dispatchers, see [Parsers and Format Support](#6.2).

---

# Page: Parsers and Format Support

# Parsers and Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modin/core/io/column_stores/column_store_dispatcher.py](modin/core/io/column_stores/column_store_dispatcher.py)
- [modin/core/io/column_stores/feather_dispatcher.py](modin/core/io/column_stores/feather_dispatcher.py)
- [modin/core/io/column_stores/parquet_dispatcher.py](modin/core/io/column_stores/parquet_dispatcher.py)
- [modin/core/io/file_dispatcher.py](modin/core/io/file_dispatcher.py)
- [modin/core/io/sql/sql_dispatcher.py](modin/core/io/sql/sql_dispatcher.py)
- [modin/core/io/text/excel_dispatcher.py](modin/core/io/text/excel_dispatcher.py)
- [modin/core/io/text/json_dispatcher.py](modin/core/io/text/json_dispatcher.py)
- [modin/core/io/text/text_file_dispatcher.py](modin/core/io/text/text_file_dispatcher.py)
- [modin/core/storage_formats/pandas/parsers.py](modin/core/storage_formats/pandas/parsers.py)
- [modin/core/storage_formats/pandas/utils.py](modin/core/storage_formats/pandas/utils.py)
- [modin/db_conn.py](modin/db_conn.py)

</details>



## Purpose and Scope

This document describes the worker-side parsing system in Modin's distributed I/O architecture. It covers the parser classes that execute on distributed workers to read data chunks, the engine-specific implementations for different file formats (PyArrow, FastParquet, ConnectorX), and how parsed results are assembled into QueryCompilers. 

For information about the dispatcher layer that determines how to partition input data and coordinates worker tasks, see [I/O Architecture and File Dispatchers](#6.1). For the user-facing I/O API, see [General Operations and I/O API](#2.3).

---

## Parser Architecture Overview

Parsers in Modin execute on distributed workers to read assigned chunks of data. Each parser class inherits from `PandasParser` and implements a format-specific `parse()` method that is deployed to workers via the backend engine (Ray, Dask, or Unidist).

### Parser Class Hierarchy

```mermaid
graph TB
    subgraph "Base Parser"
        PandasParser["PandasParser<br/>(Base Class)"]
        
        GenericParse["generic_parse()<br/>Text format common logic"]
        GetDtypes["get_dtypes()<br/>Combine partition dtypes"]
        SingleWorker["single_worker_read()<br/>Fallback to pandas"]
        TypesMapper["get_types_mapper()<br/>dtype_backend support"]
    end
    
    subgraph "Text Format Parsers"
        CSV["PandasCSVParser<br/>CSV files"]
        FWF["PandasFWFParser<br/>Fixed-width files"]
        JSON["PandasJSONParser<br/>JSON lines"]
        Excel["PandasExcelParser<br/>Excel sheets"]
    end
    
    subgraph "Columnar Format Parsers"
        Parquet["PandasParquetParser<br/>Parquet files"]
        Feather["PandasFeatherParser<br/>Feather files"]
        HDF["PandasHDFParser<br/>HDF5 stores"]
    end
    
    subgraph "SQL Parser"
        SQL["PandasSQLParser<br/>Database queries"]
    end
    
    PandasParser --> GenericParse
    PandasParser --> GetDtypes
    PandasParser --> SingleWorker
    PandasParser --> TypesMapper
    
    PandasParser --> CSV
    PandasParser --> FWF
    PandasParser --> JSON
    PandasParser --> Excel
    
    PandasParser --> Parquet
    PandasParser --> Feather
    PandasParser --> HDF
    
    PandasParser --> SQL
    
    CSV -.uses.-> GenericParse
    FWF -.uses.-> GenericParse
    JSON -.uses.-> GenericParse
    
    style PandasParser fill:#f9f9f9
    style GenericParse fill:#e1f5ff
    style Parquet fill:#ffe1e1
```

**Parser Deployment Flow**

```mermaid
sequenceDiagram
    participant Dispatcher as FileDispatcher
    participant Deploy as deploy() method
    participant Worker as Worker Process
    participant Parser as Parser Class
    participant Pandas as pandas.read_*
    
    Dispatcher->>Deploy: deploy(func=parse, f_kwargs={...})
    Deploy->>Worker: Remote task with parse function
    Worker->>Parser: parse(fname, start, end, **kwargs)
    Parser->>Parser: Process chunk parameters
    Parser->>Pandas: pandas.read_csv/parquet/etc(...)
    Pandas-->>Parser: DataFrame chunk
    Parser->>Parser: _split_result_for_readers()
    Parser-->>Worker: [df_parts, index, dtypes]
    Worker-->>Deploy: Object references
    Deploy-->>Dispatcher: partition_ids, index_ids, dtypes_ids
```

Sources: [modin/core/storage_formats/pandas/parsers.py:162-330](), [modin/core/io/file_dispatcher.py:293-299]()

---

## Text Format Parsers

Text format parsers handle CSV, FWF, JSON, and Excel files using byte-based partitioning with quote-awareness.

### Generic Parse Function

The `generic_parse()` method provides common logic for text-based formats:

```mermaid
graph TB
    Start["parse(fname, **kwargs)"]
    CheckSplit{"start/end<br/>provided?"}
    SingleWorker["Single worker:<br/>callback(fname, **kwargs)"]
    OpenFile["OpenFile(fname, 'rb')"]
    ReadHeader["Read header bytes<br/>(handle BOM/encoding)"]
    SeekStart["bio.seek(start)"]
    ReadChunk["to_read = header + bio.read(end-start)"]
    Callback["callback(BytesIO(to_read), **kwargs)"]
    SplitResult["_split_result_for_readers()<br/>Split DataFrame by columns"]
    Return["Return [df_parts, index, dtypes]"]
    
    Start --> CheckSplit
    CheckSplit -->|No| SingleWorker
    CheckSplit -->|Yes| OpenFile
    OpenFile --> ReadHeader
    ReadHeader --> SeekStart
    SeekStart --> ReadChunk
    ReadChunk --> Callback
    Callback --> SplitResult
    SplitResult --> Return
    SingleWorker --> Return
```

**Key Features:**
- **Byte-range reading**: Each partition reads `[start, end)` bytes
- **Header handling**: First partition's header is prepended to all chunks
- **Encoding support**: Special handling for UTF-16/32 with BOM detection
- **Quote awareness**: Partitioning respects quoted fields (handled by dispatcher)
- **Column splitting**: Results split into `num_splits` column partitions

Sources: [modin/core/storage_formats/pandas/parsers.py:166-231]()

### CSV Parser

```python
class PandasCSVParser(PandasParser):
    @staticmethod
    def parse(fname, common_read_kwargs, **kwargs):
        return PandasParser.generic_parse(
            fname,
            callback=PandasCSVParser.read_callback,
            **common_read_kwargs,
            **kwargs,
        )
    
    @staticmethod
    def read_callback(*args, **kwargs):
        return pandas.read_csv(*args, **kwargs)
```

The CSV parser delegates to `generic_parse()` with `pandas.read_csv` as the callback. The dispatcher determines byte ranges using `TextFileDispatcher.partitioned_file()`.

Sources: [modin/core/storage_formats/pandas/parsers.py:358-387]()

### JSON Parser

```python
class PandasJSONParser(PandasParser):
    @staticmethod
    def parse(fname, **kwargs):
        # Extract start/end, read bytes
        columns = kwargs.pop("columns")
        pandas_df = pandas.read_json(BytesIO(to_read), **kwargs)
        
        # Verify columns match across partitions
        if not pandas_df.columns.equals(columns):
            raise ModinAssumptionError(...)
        
        return _split_result_for_readers(...) + [
            len(pandas_df), pandas_df.dtypes, partition_columns
        ]
```

JSON parsing requires `lines=True` format. The dispatcher pre-computes columns from the first line to ensure consistency across partitions.

Sources: [modin/core/storage_formats/pandas/parsers.py:648-678]()

### Excel Parser

Excel parsing uses `openpyxl` to read XML worksheets from `.xlsx` files:

| Component | Purpose |
|-----------|---------|
| `ZipFile` | Access worksheet XML inside `.xlsx` archive |
| `WorksheetReader` | Parse XML into cell objects |
| `get_sheet_data()` | Extract cell values with type conversion |
| `TextParser` | Convert cells to DataFrame with pandas logic |

**Row Number Adjustment**: Excel row numbers are rewritten to start from 1 in each partition to avoid `TextParser` inserting empty rows for "missing" rows.

Sources: [modin/core/storage_formats/pandas/parsers.py:422-645](), [modin/core/io/text/excel_dispatcher.py:110-285]()

---

## Columnar Format Parsers

Columnar formats (Parquet, Feather) use row-group-based or column-based partitioning rather than byte ranges.

### Parquet Parser

The Parquet parser supports two engines: PyArrow and FastParquet.

**ParquetFileToRead Structure**:
```python
class ParquetFileToRead(NamedTuple):
    path: Any                    # File path or handle
    row_group_start: int         # First row group to read
    row_group_end: int           # Last row group (exclusive)
```

**Parse Function Signature**:
```python
def parse(files_for_parser, engine, **kwargs):
    """
    Parameters
    ----------
    files_for_parser : list[ParquetFileToRead]
        Multiple files/row-groups assigned to this partition
    engine : {"pyarrow", "fastparquet"}
    columns : list, optional
        Columns to read
    filters : list, optional
        Row filters to apply
    storage_options : dict
        fsspec parameters
    """
```

```mermaid
graph TB
    Parse["parse(files_for_parser, engine, **kwargs)"]
    CheckType{"Single path<br/>or list?"}
    PandasRead["pandas.read_parquet()<br/>(single worker)"]
    Loop["For each ParquetFileToRead"]
    OpenFile["fsspec.open(path, **storage_options)"]
    ReadChunk["_read_row_group_chunk()"]
    PyArrow{"engine ==<br/>'pyarrow'?"}
    
    subgraph "PyArrow Path"
        CheckFilters{"filters<br/>provided?"}
        UseDataset["Use pyarrow.dataset API<br/>with filters_to_expression()"]
        UseParquetFile["Use ParquetFile.read_row_groups()"]
    end
    
    subgraph "FastParquet Path"
        FPSlice["ParquetFile(f)[start:end]<br/>.to_pandas()"]
    end
    
    Concat["pandas.concat(chunks)"]
    Return["return df, df.index, len(df)"]
    
    Parse --> CheckType
    CheckType -->|str/PathLike| PandasRead
    CheckType -->|list| Loop
    Loop --> OpenFile
    OpenFile --> ReadChunk
    ReadChunk --> PyArrow
    PyArrow -->|Yes| CheckFilters
    CheckFilters -->|Yes| UseDataset
    CheckFilters -->|No| UseParquetFile
    PyArrow -->|No| FPSlice
    UseDataset --> Concat
    UseParquetFile --> Concat
    FPSlice --> Concat
    PandasRead --> Return
    Concat --> Return
```

**PyArrow with Filters**: When filters are provided, the parser uses `pyarrow.dataset` API to apply predicate pushdown, reading only necessary data. It handles pandas metadata to include index columns in the read operation.

**Types Mapper**: Both engines support `dtype_backend` parameter via `get_types_mapper()`:
- `"numpy_nullable"`: Maps Arrow types to pandas nullable dtypes
- `"pyarrow"`: Wraps columns in `pandas.ArrowDtype`

Sources: [modin/core/storage_formats/pandas/parsers.py:680-823](), [modin/core/storage_formats/pandas/parsers.py:332-353]()

### Feather Parser

```python
class PandasFeatherParser(PandasParser):
    @staticmethod
    def parse(fname, **kwargs):
        from pyarrow import feather
        
        num_splits = kwargs.pop("num_splits", None)
        if num_splits is None:
            return pandas.read_feather(fname, **kwargs)
        
        to_pandas_kwargs = PandasParser.get_types_mapper(
            kwargs["dtype_backend"]
        )
        
        with OpenFile(fname, **storage_options) as file:
            df = feather.read_table(file, **kwargs).to_pandas(
                **to_pandas_kwargs
            )
        
        return _split_result_for_readers(...) + [
            len(df), df.dtypes
        ]
```

Feather uses PyArrow's `read_table()` and splits the result by columns into `num_splits` partitions.

Sources: [modin/core/storage_formats/pandas/parsers.py:844-879]()

---

## Engine-Specific Dataset Implementations

For Parquet, Modin provides engine-agnostic wrappers around PyArrow and FastParquet.

### ColumnStoreDataset Base Class

```mermaid
classDiagram
    class ColumnStoreDataset {
        +str path
        +dict storage_options
        +_fs Filesystem
        +_fs_path str
        +dataset ParquetDataset/ParquetFile
        +pandas_metadata property
        +columns property
        +engine property
        +files property
        +row_groups_per_file property
        +fs property
        +fs_path property
        +to_pandas_dataframe(columns)
        #_init_dataset()*
        #_get_files(files)
    }
    
    class PyArrowDataset {
        +str engine = "pyarrow"
        +ParquetDataset dataset
        +_init_dataset()
        +to_pandas_dataframe(columns)
    }
    
    class FastParquetDataset {
        +str engine = "fastparquet"
        +ParquetFile dataset
        +_init_dataset()
        +to_pandas_dataframe(columns)
        +_get_fastparquet_files()
    }
    
    ColumnStoreDataset <|-- PyArrowDataset
    ColumnStoreDataset <|-- FastParquetDataset
```

**Key Properties**:

| Property | PyArrowDataset | FastParquetDataset |
|----------|---------------|-------------------|
| `pandas_metadata` | `dataset.schema.pandas_metadata` | `json.loads(dataset.key_value_metadata["pandas"])` |
| `columns` | `dataset.schema.names` | `dataset.columns` |
| `files` | `dataset.files` (absolute paths) | `fs.find()` filtered by `.parquet`/`.parq` extension |
| `row_groups_per_file` | `ParquetFile(f).num_row_groups` | `ParquetFile(f).info["row_groups"]` |

**Filesystem Handling**: Both implementations use `fsspec.core.url_to_fs()` to handle local files, S3, HDFS, and other storage backends transparently.

Sources: [modin/core/io/column_stores/parquet_dispatcher.py:42-296]()

### Engine Selection Logic

```python
@classmethod
def get_dataset(cls, path, engine, storage_options):
    if engine == "auto":
        engine_classes = [PyArrowDataset, FastParquetDataset]
        
        error_msgs = ""
        for engine_class in engine_classes:
            try:
                return engine_class(path, storage_options)
            except ImportError as err:
                error_msgs += "\n - " + str(err)
        
        raise ImportError("Unable to find a usable engine...")
    elif engine == "pyarrow":
        return PyArrowDataset(path, storage_options)
    elif engine == "fastparquet":
        return FastParquetDataset(path, storage_options)
```

The `"auto"` mode attempts PyArrow first, falling back to FastParquet if PyArrow is not installed.

Sources: [modin/core/io/column_stores/parquet_dispatcher.py:303-347]()

---

## Result Assembly Process

After workers parse their assigned data chunks, the dispatcher assembles results into a `QueryCompiler`.

### Assembly Components

```mermaid
graph TB
    subgraph "Worker Results"
        PartitionIDs["partition_ids<br/>List[List[ObjectRef]]<br/>DataFrame chunks"]
        IndexIDs["index_ids<br/>List[ObjectRef]<br/>Index objects or lengths"]
        DtypesIDs["dtypes_ids<br/>List[ObjectRef]<br/>Dtype series"]
    end
    
    subgraph "Assembly Steps"
        BuildPartitions["build_partition()<br/>Create Partition objects"]
        BuildIndex["build_index()<br/>Combine indices"]
        GetDtypes["get_dtypes()<br/>Reconcile dtypes"]
        BuildColumns["build_columns()<br/>Split column names"]
    end
    
    subgraph "Result"
        Frame["PandasDataframe<br/>2D partition array"]
        QC["QueryCompiler"]
    end
    
    PartitionIDs --> BuildPartitions
    IndexIDs --> BuildIndex
    DtypesIDs --> GetDtypes
    
    BuildPartitions --> Frame
    BuildIndex --> Frame
    GetDtypes --> Frame
    BuildColumns --> Frame
    
    Frame --> QC
```

### build_partition()

Creates a 2D NumPy array of `Partition` objects:

```python
@classmethod
def build_partition(cls, partition_ids, row_lengths, column_widths):
    """
    Parameters
    ----------
    partition_ids : list[list[ObjectRef]]
        partition_ids[row][col] = ObjectRef to DataFrame chunk
    row_lengths : list[int]
        Number of rows in each row partition
    column_widths : list[int]
        Number of columns in each column partition
    
    Returns
    -------
    np.ndarray
        2D array of frame_partition_cls instances
    """
    return np.array([
        [
            cls.frame_partition_cls(
                partition_ids[i][j],
                length=row_lengths[i],
                width=column_widths[j],
            )
            for j in range(len(partition_ids[i]))
        ]
        for i in range(len(partition_ids))
    ])
```

For text formats, `partition_ids` is 2D where `partition_ids[i]` contains the column-split results from row partition `i`. For columnar formats, the shape is often `(num_row_parts, num_col_parts)`.

Sources: [modin/core/io/text/text_file_dispatcher.py:84-115](), [modin/core/io/column_stores/column_store_dispatcher.py:74-105]()

### build_index()

Combines index objects from all partitions:

**For RangeIndex** (common case):
```python
# Workers return lengths, not index objects
row_lengths = cls.materialize(index_ids)
new_index = pandas.RangeIndex(sum(row_lengths))
```

**For explicit indices**:
```python
# Workers return actual index objects
index_objs = cls.materialize(index_ids)
row_lengths = [len(o) for o in index_objs]
new_index = index_objs[0].append(index_objs[1:])
```

**Parquet-specific**: The Parquet dispatcher has special logic for handling RangeIndex metadata and filters:
- Materializes indices to compute total length after filtering
- Reconstructs RangeIndex with correct `start`, `step`, `stop` from metadata
- Returns `(index, needs_index_sync)` where `needs_index_sync=True` indicates partitions need index synchronization

Sources: [modin/core/io/column_stores/parquet_dispatcher.py:518-627](), [modin/core/io/column_stores/column_store_dispatcher.py:108-146]()

### get_dtypes()

Reconciles dtypes across all partitions:

```python
@classmethod
def get_dtypes(cls, dtypes_ids, columns):
    """
    Returns
    -------
    pandas.Series or None
        Series with dtype for each column, or None if no partitions
    """
    if len(dtypes_ids) == 0:
        return None
    
    # Each element is a Series[column_name -> dtype]
    partitions_dtypes = cls.materialize(dtypes_ids)
    
    if all([len(dtype) == 0 for dtype in partitions_dtypes]):
        return None
    
    combined_part_dtypes = pandas.concat(partitions_dtypes, axis=1)
    frame_dtypes = combined_part_dtypes.iloc[:, 0]
    
    # Check if dtypes differ across partitions
    if not combined_part_dtypes.eq(frame_dtypes, axis=0).all(axis=None):
        # Find common dtype for each column
        frame_dtypes = combined_part_dtypes.apply(
            lambda row: find_common_type_cat(row.values),
            axis=1,
        ).squeeze(axis=0)
    
    frame_dtypes.index = columns
    return frame_dtypes
```

**find_common_type_cat()**: Handles categorical dtypes specially, using `union_categoricals()` to merge categories across partitions.

Sources: [modin/core/storage_formats/pandas/parsers.py:234-286](), [modin/core/storage_formats/pandas/parsers.py:131-160]()

### build_query_compiler()

Final assembly into a `QueryCompiler`:

```python
# Text format example (CSV)
new_frame = cls.frame_cls(
    partitions,              # 2D partition array
    new_index,               # Combined index
    column_names,            # Column names
    row_lengths,             # Partition row counts
    column_widths,           # Partition column counts
    dtypes=dtypes,           # Reconciled dtypes
)
new_frame.synchronize_labels(axis=0)  # Sync RangeIndex
return cls.query_compiler_cls(new_frame)
```

**synchronize_labels()**: Called when the index is a RangeIndex to ensure each partition's index aligns with the global RangeIndex.

Sources: [modin/core/io/text/csv_dispatcher.py:398-410](), [modin/core/io/column_stores/parquet_dispatcher.py:791-801]()

---

## Partitioning Normalization

For Parquet, the dispatcher may repartition results to match Modin's default partitioning scheme:

```mermaid
graph TB
    Check["_normalize_partitioning()"]
    CheckRow{"Actual row parts<br/>< 1.5 * desired?"}
    SplitRows["Split each row partition<br/>into multiple parts"]
    CheckCol{"Actual col parts<br/>> 1.5 * desired?"}
    MergeCols["Merge column partitions"]
    Done["Return normalized partitions"]
    
    Check --> CheckRow
    CheckRow -->|Yes| SplitRows
    CheckRow -->|No| CheckCol
    SplitRows --> CheckCol
    CheckCol -->|Yes| MergeCols
    CheckCol -->|No| Done
    MergeCols --> Done
```

**Row Expansion**: Uses `_column_partitions_class.apply()` with `num_splits` to split partitions vertically.

**Column Merging**: Uses `_row_partition_class.apply()` with `num_splits` to merge partitions horizontally.

This ensures the result has roughly `NPartitions.get()` partitions while respecting `MinRowPartitionSize` and `MinColumnPartitionSize`.

Sources: [modin/core/io/column_stores/parquet_dispatcher.py:630-736]()

---

## SQL Parser

SQL parsing uses LIMIT/OFFSET queries to partition data:

```python
class PandasSQLParser(PandasParser):
    @staticmethod
    def parse(num_splits, sql, con, index_col, read_sql_engine, **kwargs):
        """
        Parameters
        ----------
        sql : str
            SQL query already includes LIMIT/OFFSET
        con : ModinDatabaseConnection
            Connection wrapper
        index_col : str or list
            Columns to use as index
        read_sql_engine : {"connectorx", "pandas"}
            Which engine to use for reading
        """
        if read_sql_engine == "connectorx":
            import connectorx as cx
            df = cx.read_sql(con.get_string(), sql, **kwargs)
            df = df.to_pandas()
        else:
            df = pandas.read_sql(sql, con.get_connection(), **kwargs)
        
        return _split_result_for_readers(...) + [
            [df.index] if index_col else [len(df)],
            df.dtypes
        ]
```

**Partitioning**: The `SQLDispatcher` computes row count, divides by `NPartitions.get()`, and creates queries like:
```sql
SELECT * FROM (original_query) AS _MODIN_COUNT_QUERY 
LIMIT {limit} OFFSET {offset}
```

**Index Handling**: If `index_col` is specified, workers return the actual index; otherwise they return the length for RangeIndex construction.

Sources: [modin/core/storage_formats/pandas/parsers.py:881-915](), [modin/core/io/sql/sql_dispatcher.py:47-129](), [modin/db_conn.py:156-181]()

---

## Summary Table

| Parser | Format | Partitioning Strategy | Returns | Special Handling |
|--------|--------|----------------------|---------|------------------|
| `PandasCSVParser` | CSV | Byte ranges (quote-aware) | `[df_parts, index, dtypes]` | Header prepending, encoding, BOM |
| `PandasFWFParser` | Fixed-width | Byte ranges | `[df_parts, index, dtypes]` | Via `generic_parse()` |
| `PandasJSONParser` | JSON lines | Byte ranges | `[df_parts, index, dtypes, columns]` | Column consistency check |
| `PandasExcelParser` | Excel | Byte ranges in worksheet XML | `[df_parts, index, dtypes]` | Row number rewriting, openpyxl |
| `PandasParquetParser` | Parquet | Row groups | `(df, index, len)` | Filters, multiple files, metadata handling |
| `PandasFeatherParser` | Feather | Columns | `[df_parts, len, dtypes]` | PyArrow table API |
| `PandasHDFParser` | HDF5 | Rows | `[df_parts, len, dtypes]` | Uses pandas HDF store |
| `PandasSQLParser` | SQL | LIMIT/OFFSET | `[df_parts, [index], dtypes]` | ConnectorX or pandas |

Sources: [modin/core/storage_formats/pandas/parsers.py:1-1500]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/flow/modin/config.rst](docs/flow/modin/config.rst)
- [modin/config/__init__.py](modin/config/__init__.py)
- [modin/config/envvars.py](modin/config/envvars.py)
- [modin/config/pubsub.py](modin/config/pubsub.py)
- [modin/tests/config/test_envvars.py](modin/tests/config/test_envvars.py)
- [modin/tests/config/test_parameter.py](modin/tests/config/test_parameter.py)
- [modin/tests/pandas/test_groupby.py](modin/tests/pandas/test_groupby.py)
- [modin/tests/pandas/utils.py](modin/tests/pandas/utils.py)

</details>



The Configuration System provides a centralized mechanism for managing Modin's runtime behavior through parameters that can be set via environment variables or programmatic API. This system controls execution engines, resource allocation, feature flags, and various behavioral settings.

For backend switching logic and cost-based optimization, see [Backend Switching and Cost Calculation](#5.2). For details on individual engine implementations, see [Engine Configuration and Selection](#5.1).

---

## Core Architecture

The configuration system is built on a publish-subscribe pattern with three main layers: the base `Parameter` class providing common functionality, the `EnvironmentVariable` subclass for environment-based configuration, and concrete configuration classes for specific settings.

### Configuration Class Hierarchy

```mermaid
graph TB
    Parameter["Parameter<br/>(pubsub.py:195-463)"]
    EnvVar["EnvironmentVariable<br/>(envvars.py:38-77)"]
    EnvSib["EnvWithSibilings<br/>(envvars.py:79-167)"]
    EnvDisallow["EnvironmentVariableDisallowing<br/>ExecutionAndBackendBothSet<br/>(envvars.py:169-186)"]
    
    subgraph "Execution Configuration"
        Engine["Engine<br/>(envvars.py:195-333)"]
        Storage["StorageFormat<br/>(envvars.py:335-396)"]
        Backend["Backend<br/>(envvars.py:401-651)"]
    end
    
    subgraph "Resource Configuration"
        CpuCount["CpuCount<br/>(envvars.py:767-816)"]
        NPartitions["NPartitions<br/>(envvars.py:837-884)"]
        Memory["Memory<br/>(envvars.py:824-834)"]
        GpuCount["GpuCount<br/>(envvars.py:818-822)"]
    end
    
    subgraph "Feature Flags"
        ProgressBar["ProgressBar<br/>(envvars.py:919-948)"]
        BenchmarkMode["BenchmarkMode<br/>(envvars.py:950-969)"]
        LogMode["LogMode<br/>(envvars.py:971-987)"]
        AutoSwitch["AutoSwitchBackend<br/>(envvars.py:654-675)"]
    end
    
    subgraph "Engine-Specific"
        RayCluster["IsRayCluster<br/>(envvars.py:705-708)"]
        RayResources["RayInitCustomResources<br/>(envvars.py:724-739)"]
        DaskThreads["DaskThreadsPerWorker"]
    end
    
    Parameter --> EnvVar
    EnvVar --> EnvSib
    EnvVar --> EnvDisallow
    EnvDisallow --> Engine
    EnvDisallow --> Storage
    EnvDisallow --> Backend
    EnvVar --> CpuCount
    EnvVar --> NPartitions
    EnvVar --> Memory
    EnvVar --> GpuCount
    EnvVar --> ProgressBar
    EnvVar --> BenchmarkMode
    EnvVar --> LogMode
    EnvVar --> AutoSwitch
    EnvVar --> RayCluster
    EnvVar --> RayResources
    EnvVar --> DaskThreads
```

**Sources:** [modin/config/pubsub.py:195-463](), [modin/config/envvars.py:38-77](), [modin/config/envvars.py:169-186]()

---

## Parameter Base Class

The `Parameter` class [modin/config/pubsub.py:195-463]() provides the foundation for all configuration variables with get/put operations, type validation, and callback mechanisms.

### Core Attributes and Methods

| Attribute/Method | Type | Purpose |
|-----------------|------|---------|
| `type` | TypeDescriptor | Defines parameter type (str, bool, int, dict, ExactStr) |
| `choices` | Optional[Tuple[str, ...]] | Valid values for the parameter |
| `default` | Optional[Any] | Default value when not set |
| `_value` | Any | Current parameter value (_UNSET if not initialized) |
| `_value_source` | Optional[ValueSource] | Tracks whether value is from default, user, or config |
| `_subs` | list | Subscribers notified on value changes |
| `_once` | DefaultDict | Callbacks triggered once when specific value is set |
| `get()` | classmethod | Retrieve current parameter value |
| `put(value)` | classmethod | Set parameter value and trigger callbacks |
| `subscribe(callback)` | classmethod | Register callback for all value changes |
| `once(value, callback)` | classmethod | Register callback for specific value |
| `add_option(choice)` | classmethod | Add new valid choice to parameter |

### Type Descriptors

The system supports five type descriptors [modin/config/pubsub.py:122-177]():

```mermaid
graph LR
    subgraph "Type System"
        Types["_TYPE_PARAMS<br/>Dict[type, TypeDescriptor]"]
        
        StrType["str<br/>normalize: title case<br/>decode: strip & title<br/>help: case-insensitive string"]
        ExactStrType["ExactStr<br/>normalize: identity<br/>decode: identity<br/>help: exact string"]
        BoolType["bool<br/>normalize: bool()<br/>decode: true/yes/1<br/>help: boolean flag"]
        IntType["int<br/>normalize: int()<br/>decode: int(strip())<br/>help: integer value"]
        DictType["dict<br/>normalize: parse KEY=VALUE<br/>decode: parse KEY=VALUE<br/>help: KEY=VALUE,KEY2=VALUE2"]
    end
    
    Types --> StrType
    Types --> ExactStrType
    Types --> BoolType
    Types --> IntType
    Types --> DictType
```

Each `TypeDescriptor` [modin/config/pubsub.py:94-116]() contains:
- **decode**: Convert string from environment variable to typed value
- **normalize**: Bring variations to single form (e.g., "true"/"True"/"1" → True)
- **verify**: Check if value satisfies type requirements
- **help**: User-facing description of valid values

**Sources:** [modin/config/pubsub.py:94-177](), [modin/config/pubsub.py:195-463]()

---

## Value Sources and Resolution

Configuration values are resolved through a three-tier priority system tracked by the `ValueSource` enum [modin/config/pubsub.py:184-193]():

```mermaid
graph TB
    Start["Parameter.get() called"]
    
    CheckValue{"_value is<br/>_UNSET?"}
    CheckConfig{"Config source<br/>has value?"}
    
    GetFromConfig["Read from _get_value_from_config()"]
    UseDefault["Use _get_default()"]
    SetSource1["_value_source = GOT_FROM_CFG_SOURCE"]
    SetSource2["_value_source = DEFAULT"]
    Return["Return _value"]
    
    Start --> CheckValue
    CheckValue -->|"Yes"| GetFromConfig
    CheckValue -->|"No"| Return
    GetFromConfig --> CheckConfig
    CheckConfig -->|"Yes"| SetSource1
    CheckConfig -->|"No"| UseDefault
    UseDefault --> SetSource2
    SetSource1 --> Return
    SetSource2 --> Return
```

### ValueSource Enumeration

| Value | Priority | Description |
|-------|----------|-------------|
| `DEFAULT` | Lowest | Value from `_get_default()` method |
| `GOT_FROM_CFG_SOURCE` | Medium | Value from environment variable or config file |
| `SET_BY_USER` | Highest | Value explicitly set via `.put()` method |

When `.put()` is called [modin/config/pubsub.py:351-363](), the value source is always set to `SET_BY_USER`, overriding any environment variable or default value.

**Sources:** [modin/config/pubsub.py:184-193](), [modin/config/pubsub.py:329-363]()

---

## Execution Configuration: Engine, StorageFormat, Backend

The execution configuration is the most complex part of the system, involving three interconnected parameters that must remain synchronized.

### Backend-Engine-StorageFormat Relationship

```mermaid
graph TB
    subgraph "Configuration Classes"
        Backend["Backend<br/>varname: MODIN_BACKEND<br/>choices: Ray, Dask, Python_Test, Unidist, Pandas"]
        Engine["Engine<br/>varname: MODIN_ENGINE<br/>choices: Ray, Dask, Python, Unidist, Native"]
        Storage["StorageFormat<br/>varname: MODIN_STORAGE_FORMAT<br/>choices: Pandas, Native"]
    end
    
    subgraph "Mappings"
        Execution["Execution namedtuple<br/>(storage_format, engine)"]
        BackToExec["_BACKEND_TO_EXECUTION<br/>dict[str, Execution]"]
        ExecToBack["_EXECUTION_TO_BACKEND<br/>dict[Execution, str]"]
    end
    
    subgraph "Registered Backends"
        Ray["'Ray' ⟷ Execution('Pandas', 'Ray')"]
        Dask["'Dask' ⟷ Execution('Pandas', 'Dask')"]
        Python["'Python_Test' ⟷ Execution('Pandas', 'Python')"]
        Unidist["'Unidist' ⟷ Execution('Pandas', 'Unidist')"]
        PandasBackend["'Pandas' ⟷ Execution('Native', 'Native')"]
    end
    
    Backend --> Execution
    Execution --> Engine
    Execution --> Storage
    
    Backend -.uses.-> BackToExec
    Backend -.uses.-> ExecToBack
    
    BackToExec --> Ray
    BackToExec --> Dask
    BackToExec --> Python
    BackToExec --> Unidist
    BackToExec --> PandasBackend
```

The `Execution` namedtuple [modin/config/envvars.py:398]() combines `storage_format` and `engine` into a single logical unit. The `Backend` class maintains bidirectional mappings between backend names and execution configurations:

- `_BACKEND_TO_EXECUTION` [modin/config/envvars.py:417](): Maps backend name → Execution
- `_EXECUTION_TO_BACKEND` [modin/config/envvars.py:418](): Maps Execution → backend name

### Synchronization Logic

When any of the three parameters (Backend, Engine, StorageFormat) is modified, the others automatically synchronize:

**Setting Engine** [modin/config/envvars.py:280-295]():
```
Engine.put(value) → Backend.put(Backend.get_backend_for_execution(Execution(engine=value, storage_format=StorageFormat.get())))
```

**Setting StorageFormat** [modin/config/envvars.py:339-354]():
```
StorageFormat.put(value) → Backend.put(Backend.get_backend_for_execution(Execution(engine=Engine.get(), storage_format=value)))
```

**Setting Backend** [modin/config/envvars.py:423-433]():
```
Backend.put(value) → set_execution(execution.engine, execution.storage_format)
                  → Engine._value = execution.engine
                  → StorageFormat._value = execution.storage_format
```

This ensures that `Backend.get() == get_backend_for_execution(Execution(StorageFormat.get(), Engine.get()))` always holds true.

### Environment Variable Conflict Detection

The `EnvironmentVariableDisallowingExecutionAndBackendBothSet` class [modin/config/envvars.py:169-186]() prevents ambiguous configuration by raising an error when both `MODIN_BACKEND` and (`MODIN_ENGINE` or `MODIN_STORAGE_FORMAT`) are set in the environment:

```python
if Backend.varname in os.environ and (
    Engine.varname in os.environ or StorageFormat.varname in os.environ
):
    raise ValueError("Can't specify both execution and backend in environment")
```

This validation occurs in `_get_value_from_config()` [modin/config/envvars.py:177-186]() before any value is read.

### Backend Registration

Custom backends can be registered [modin/config/envvars.py:450-472]():

```python
Backend.register_backend(
    name="CustomBackend",
    execution=Execution(storage_format="Pandas", engine="Ray")
)
```

The registration process:
1. Normalizes the backend name
2. Validates that neither name nor execution is already registered
3. Adds bidirectional mapping entries
4. Adds name to `Backend.choices` tuple

**Sources:** [modin/config/envvars.py:195-651](), [modin/config/envvars.py:169-186]()

---

## Resource Configuration Parameters

Resource parameters control parallelism and memory allocation for the execution engine.

### Resource Parameter Specifications

| Parameter | Environment Variable | Default | Purpose |
|-----------|---------------------|---------|---------|
| `CpuCount` | `MODIN_CPUS` | `multiprocessing.cpu_count()` | Number of CPUs for engine initialization |
| `NPartitions` | `MODIN_NPARTITIONS` | `CpuCount.get()` | Number of partitions per axis |
| `Memory` | `MODIN_MEMORY` | None | Memory allocation in bytes |
| `GpuCount` | `MODIN_GPUS` | None | Number of GPUs to utilize |
| `MinRowPartitionSize` | `MODIN_MIN_ROW_PARTITION_SIZE` | 32 | Minimum rows per partition |
| `MinColumnPartitionSize` | `MODIN_MIN_COLUMN_PARTITION_SIZE` | 32 | Minimum columns per partition |

### Dynamic Resource Detection

`CpuCount` and `NPartitions` support a special `._put()` method [modin/config/envvars.py:773-788](), [modin/config/envvars.py:843-858]() that only sets the value if it hasn't been explicitly set by the user:

```python
@classmethod
def _put(cls, value: int) -> None:
    if cls.get_value_source() == ValueSource.DEFAULT:
        cls.put(value)
```

This allows engine initialization code to update these parameters based on cluster resources without overriding user-specified values.

### Validation

All resource parameters implement validation in their `.get()` or `.put()` methods [modin/config/envvars.py:804-815]():

```python
@classmethod
def get(cls) -> int:
    cpu_count = super().get()
    if cpu_count <= 0:
        raise ValueError(f"`CpuCount` should be > 0; current value: {cpu_count}")
    return cpu_count
```

**Sources:** [modin/config/envvars.py:767-884](), [modin/config/envvars.py:1099-1221]()

---

## Feature Flags and Behavioral Settings

Feature flags control optional functionality and debugging features.

### Major Feature Flags

```mermaid
graph TB
    subgraph "Feature Flags"
        AutoSwitch["AutoSwitchBackend<br/>MODIN_AUTO_SWITCH_BACKENDS<br/>default: False"]
        ShowProgress["ShowBackendSwitchProgress<br/>MODIN_BACKEND_SWITCH_PROGRESS<br/>default: True"]
        ProgressBar["ProgressBar<br/>MODIN_PROGRESS_BAR<br/>default: False"]
        BenchmarkMode["BenchmarkMode<br/>MODIN_BENCHMARK_MODE<br/>default: False"]
        IsDebug["IsDebug<br/>MODIN_DEBUG<br/>Forces Python engine"]
        IsExperimental["IsExperimental<br/>MODIN_EXPERIMENTAL<br/>Enables experimental features"]
    end
    
    subgraph "Logging"
        LogMode["LogMode<br/>MODIN_LOG_MODE<br/>choices: enable, disable<br/>default: disable"]
        LogInterval["LogMemoryInterval<br/>MODIN_LOG_MEMORY_INTERVAL<br/>default: 5"]
        LogFileSize["LogFileSize<br/>MODIN_LOG_FILE_SIZE<br/>default: 10"]
    end
    
    subgraph "Mutual Exclusions"
        ProgressBar -.incompatible.-> BenchmarkMode
    end
```

### Mutual Exclusion Enforcement

Some feature flags are mutually exclusive [modin/config/envvars.py:936-947](), [modin/config/envvars.py:957-968]():

```python
# ProgressBar.put()
if value and BenchmarkMode.get():
    raise ValueError("ProgressBar isn't compatible with BenchmarkMode")

# BenchmarkMode.put()
if value and ProgressBar.get():
    raise ValueError("BenchmarkMode isn't compatible with ProgressBar")
```

### Convenience Methods

Boolean feature flags provide `.enable()` and `.disable()` methods [modin/config/envvars.py:667-674]():

```python
@classmethod
def enable(cls) -> None:
    cls.put(True)

@classmethod
def disable(cls) -> None:
    cls.put(False)
```

**Sources:** [modin/config/envvars.py:654-697](), [modin/config/envvars.py:919-987]()

---

## Engine-Specific Configuration

Certain parameters only apply to specific execution engines.

### Ray-Specific Parameters

| Parameter | Variable | Purpose |
|-----------|----------|---------|
| `IsRayCluster` | `MODIN_RAY_CLUSTER` | Whether running on pre-initialized Ray cluster |
| `RayRedisAddress` | `MODIN_REDIS_ADDRESS` | Redis address for Ray cluster |
| `RayRedisPassword` | `MODIN_REDIS_PASSWORD` | Redis password (default: random token) |
| `RayInitCustomResources` | `MODIN_RAY_INIT_CUSTOM_RESOURCES` | Custom resources for Ray initialization |
| `RayTaskCustomResources` | `MODIN_RAY_TASK_CUSTOM_RESOURCES` | Custom resources required per task/actor |
| `LazyExecution` | `MODIN_LAZY_EXECUTION` | Lazy execution mode for Ray |

### Dask-Specific Parameters

| Parameter | Variable | Purpose |
|-----------|----------|---------|
| `DaskThreadsPerWorker` | `MODIN_DASK_THREADS_PER_WORKER` | Number of threads per Dask worker |

### Native Pandas-Specific Parameters

| Parameter | Variable | Purpose |
|-----------|----------|---------|
| `NativePandasMaxRows` | `MODIN_NATIVE_PANDAS_MAX_ROWS` | Maximum rows before switching from Native backend |
| `NativePandasTransferThreshold` | `MODIN_NATIVE_PANDAS_TRANSFER_THRESHOLD` | Threshold for data transfer |
| `NativePandasDeepCopy` | `MODIN_NATIVE_PANDAS_DEEP_COPY` | Whether to deep copy in Native backend |

**Sources:** [modin/config/envvars.py:705-765](), [modin/config/envvars.py:1223-1305]()

---

## Publish-Subscribe Pattern

The configuration system implements a publish-subscribe pattern [modin/config/pubsub.py:288-439]() allowing components to react to configuration changes.

### Subscription Mechanisms

```mermaid
graph TB
    Parameter["Parameter Class"]
    
    subgraph "Subscription Types"
        Subscribe["subscribe(callback)<br/>Called on every change<br/>+ immediately on subscribe"]
        Once["once(value, callback)<br/>Called when parameter<br/>equals specific value"]
    end
    
    subgraph "Internal State"
        Subs["_subs: list[Callable]<br/>Persistent subscribers"]
        OnceCallbacks["_once: DefaultDict[value, list[Callable]]<br/>Value-specific callbacks"]
    end
    
    subgraph "Trigger Flow"
        Put["put(new_value)"]
        CheckCallbacks["_check_callbacks(old_value)"]
        NotifySubs["Notify all _subs"]
        NotifyOnce["Notify _once[new_value]<br/>then clear"]
    end
    
    Parameter --> Subscribe
    Parameter --> Once
    Subscribe --> Subs
    Once --> OnceCallbacks
    
    Put --> CheckCallbacks
    CheckCallbacks --> NotifySubs
    CheckCallbacks --> NotifyOnce
    NotifySubs --> Subs
    NotifyOnce --> OnceCallbacks
```

### Subscribe Method

The `.subscribe()` method [modin/config/pubsub.py:288-298]() registers a callback that is:
1. Immediately invoked with the parameter class
2. Added to `_subs` list for future notifications
3. Called on every subsequent value change

Example usage:
```python
def on_engine_change(param):
    print(f"Engine changed to: {param.get()}")

Engine.subscribe(on_engine_change)
# Immediately prints current engine
# Prints again whenever Engine.put() is called
```

### Once Method

The `.once()` method [modin/config/pubsub.py:382-400]() registers a callback that fires only when the parameter equals a specific value:

```python
def initialize_ray(param):
    import ray
    ray.init()

Engine.once("Ray", initialize_ray)
# initialize_ray called only when Engine becomes "Ray"
```

If the parameter already equals the target value, the callback is invoked immediately. Otherwise, it's stored in `_once[value]` and triggered by `_check_callbacks()` [modin/config/pubsub.py:424-438]() when the value changes.

### Callback Execution Order

When `put(new_value)` is called:
1. `_put_nocallback()` updates the value [modin/config/pubsub.py:403-421]()
2. `_check_callbacks()` checks if value actually changed [modin/config/pubsub.py:424-438]()
3. All subscribers in `_subs` are notified
4. Callbacks in `_once[new_value]` are notified and removed from the dict

**Sources:** [modin/config/pubsub.py:288-439]()

---

## Context Manager

The `context` context manager [modin/config/pubsub.py:465-508]() provides temporary configuration changes that automatically revert when the context exits.

### Context Manager Implementation

```python
@contextlib.contextmanager
def context(**config: dict[str, Any]) -> Iterator[None]:
    import modin.config as cfg
    
    old_values = {}
    for name, val in config.items():
        var = getattr(cfg, name)
        old_values[var] = var.get()
        var.put(val)
    try:
        yield
    finally:
        for var, val in old_values.items():
            var.put(val)
```

### Usage Patterns

**Single Parameter:**
```python
import modin.config as cfg

print(cfg.RangePartitioning.get())  # False

with cfg.context(RangePartitioning=True):
    print(cfg.RangePartitioning.get())  # True
    # Operations here use range partitioning

print(cfg.RangePartitioning.get())  # False (restored)
```

**Multiple Parameters:**
```python
with cfg.context(RangePartitioning=True, ProgressBar=True):
    # Both configs active here
    pass
# Both restored to previous values
```

**Nested Contexts:**
```python
with cfg.context(NPartitions=8):
    print(cfg.NPartitions.get())  # 8
    
    with cfg.context(NPartitions=16):
        print(cfg.NPartitions.get())  # 16
    
    print(cfg.NPartitions.get())  # 8
```

### Callback Behavior in Contexts

The context manager triggers callbacks on entry and exit:
- On entry: `.put()` calls notify all subscribers
- On exit: `.put()` with old value notifies subscribers again

This can cause side effects if subscribers perform non-idempotent operations.

**Sources:** [modin/config/pubsub.py:465-508](), [modin/tests/config/test_envvars.py:219-270]()

---

## Configuration Access Patterns

### Reading Configuration

All parameters provide a `.get()` method that returns the current value:

```python
import modin.config as cfg

engine = cfg.Engine.get()        # Returns "Ray", "Dask", etc.
npartitions = cfg.NPartitions.get()  # Returns int
is_debug = cfg.IsDebug.get()     # Returns bool
```

### Writing Configuration

Parameters can be set using `.put()`:

```python
cfg.Engine.put("Dask")
cfg.NPartitions.put(16)
cfg.ProgressBar.put(True)
```

### Environment Variable Setting

Configuration can be set via environment variables before importing modin:

```python
import os
os.environ["MODIN_ENGINE"] = "Dask"
os.environ["MODIN_NPARTITIONS"] = "16"

import modin.pandas as pd
# Uses Dask engine with 16 partitions
```

### Checking Value Source

To determine where a value came from:

```python
from modin.config import ValueSource

source = cfg.Engine.get_value_source()
if source == ValueSource.SET_BY_USER:
    print("User explicitly set the engine")
elif source == ValueSource.GOT_FROM_CFG_SOURCE:
    print("Engine from environment variable")
elif source == ValueSource.DEFAULT:
    print("Using default engine")
```

**Sources:** [modin/config/pubsub.py:329-363](), [modin/config/envvars.py:43-62]()

---

## Deprecation System

The configuration system supports deprecating parameters with optional replacement suggestions using `DeprecationDescriptor` [modin/config/pubsub.py:36-92]().

### Deprecation Descriptor

```python
class DeprecationDescriptor:
    _parameter: type[Parameter]
    _new_parameter: Optional[type[Parameter]]
    _when_removed: str
    
    def deprecation_message(self, use_envvar_names: bool = False) -> str:
        # Generates message like:
        # "'OldParam' is deprecated and will be removed in 0.25.0 version. Use 'NewParam' instead."
```

### Deprecation Behavior

When a parameter has `_deprecation_descriptor` set [modin/config/pubsub.py:227-232]():
1. Both `.get()` and `.put()` call `_warn_if_deprecated()`
2. A `FutureWarning` is raised with the deprecation message
3. The parameter continues to function normally

Example from `MinPartitionSize` [modin/config/envvars.py:1125-1146]():
```python
@classmethod
def get(cls) -> int:
    from modin.error_message import ErrorMessage
    
    ErrorMessage.single_warning(
        "`MinPartitionSize` is deprecated and will be removed in a future version. "
        + "Use `MinRowPartitionSize` and `MinColumnPartitionSize` instead.",
        FutureWarning,
    )
    # ... continues to return value
```

**Sources:** [modin/config/pubsub.py:36-92](), [modin/config/pubsub.py:227-232]()

---

## Command-Line Interface

The configuration module can be invoked as a script to display all available configurations:

```bash
python -m modin.config
```

This executes [modin/config/__main__.py]() which iterates through all `EnvironmentVariable` subclasses and calls their `.get_help()` method [modin/config/envvars.py:65-76]() to display:
- Environment variable name
- Description from docstring
- Type requirements
- Valid choices (if applicable)

Example output format:
```
MODIN_ENGINE: Distribution engine to run queries by.
    Provide a case-insensitive string (valid examples are: Ray, Dask, Python, Unidist, Native)

MODIN_CPUS: How many CPU cores to use during initialization of the Modin engine.
    Provide an integer value
```

**Sources:** [modin/config/envvars.py:65-76](), [docs/flow/modin/config.rst:9-10]()

---

## Complete Configuration Reference

### Execution Parameters

| Parameter | Environment Variable | Default | Type | Choices |
|-----------|---------------------|---------|------|---------|
| `IsDebug` | `MODIN_DEBUG` | None | bool | True/False |
| `Engine` | `MODIN_ENGINE` | Auto-detect | str | Ray, Dask, Python, Unidist, Native |
| `StorageFormat` | `MODIN_STORAGE_FORMAT` | Pandas | str | Pandas, Native |
| `Backend` | `MODIN_BACKEND` | Auto-detect | str | Ray, Dask, Python_Test, Unidist, Pandas |
| `AutoSwitchBackend` | `MODIN_AUTO_SWITCH_BACKENDS` | False | bool | True/False |
| `ShowBackendSwitchProgress` | `MODIN_BACKEND_SWITCH_PROGRESS` | True | bool | True/False |

### Resource Parameters

| Parameter | Environment Variable | Default | Type |
|-----------|---------------------|---------|------|
| `CpuCount` | `MODIN_CPUS` | `cpu_count()` | int |
| `GpuCount` | `MODIN_GPUS` | None | int |
| `Memory` | `MODIN_MEMORY` | None | int |
| `NPartitions` | `MODIN_NPARTITIONS` | `CpuCount` | int |
| `MinRowPartitionSize` | `MODIN_MIN_ROW_PARTITION_SIZE` | 32 | int |
| `MinColumnPartitionSize` | `MODIN_MIN_COLUMN_PARTITION_SIZE` | 32 | int |

### Feature Flags

| Parameter | Environment Variable | Default | Type | Choices |
|-----------|---------------------|---------|------|---------|
| `IsExperimental` | `MODIN_EXPERIMENTAL` | None | bool | True/False |
| `ProgressBar` | `MODIN_PROGRESS_BAR` | False | bool | True/False |
| `BenchmarkMode` | `MODIN_BENCHMARK_MODE` | False | bool | True/False |
| `PersistentPickle` | `MODIN_PERSISTENT_PICKLE` | False | bool | True/False |
| `ModinNumpy` | `MODIN_NUMPY` | None | bool | True/False |
| `RangePartitioning` | `MODIN_RANGE_PARTITIONING` | None | bool | True/False |
| `AsyncReadMode` | `MODIN_ASYNC_READ_MODE` | False | bool | True/False |
| `DynamicPartitioning` | `MODIN_DYNAMIC_PARTITIONING` | False | bool | True/False |

### Logging Parameters

| Parameter | Environment Variable | Default | Type | Choices |
|-----------|---------------------|---------|------|---------|
| `LogMode` | `MODIN_LOG_MODE` | disable | str | enable, disable |
| `LogMemoryInterval` | `MODIN_LOG_MEMORY_INTERVAL` | 5 | int | >0 |
| `LogFileSize` | `MODIN_LOG_FILE_SIZE` | 10 | int | >0 (MB) |
| `MetricsMode` | `MODIN_METRICS_MODE` | enable | str | enable, disable |

### Engine-Specific Parameters

**Ray:**
- `IsRayCluster` (`MODIN_RAY_CLUSTER`): bool
- `RayRedisAddress` (`MODIN_REDIS_ADDRESS`): ExactStr
- `RayRedisPassword` (`MODIN_REDIS_PASSWORD`): ExactStr (default: random token)
- `RayInitCustomResources` (`MODIN_RAY_INIT_CUSTOM_RESOURCES`): dict
- `RayTaskCustomResources` (`MODIN_RAY_TASK_CUSTOM_RESOURCES`): dict
- `LazyExecution` (`MODIN_LAZY_EXECUTION`): str (choices: Auto, On, Off)

**Dask:**
- `DaskThreadsPerWorker` (`MODIN_DASK_THREADS_PER_WORKER`): int

**Native Pandas:**
- `NativePandasMaxRows` (`MODIN_NATIVE_PANDAS_MAX_ROWS`): int (default: 500,000)
- `NativePandasTransferThreshold` (`MODIN_NATIVE_PANDAS_TRANSFER_THRESHOLD`): int (default: 1,000,000)
- `NativePandasDeepCopy` (`MODIN_NATIVE_PANDAS_DEEP_COPY`): bool (default: False)

**Sources:** [modin/config/__init__.py:70-134](), [modin/config/envvars.py:189-1305]()

---

# Page: Parameters and Environment Variables

# Parameters and Environment Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/flow/modin/config.rst](docs/flow/modin/config.rst)
- [modin/config/__init__.py](modin/config/__init__.py)
- [modin/config/envvars.py](modin/config/envvars.py)
- [modin/config/pubsub.py](modin/config/pubsub.py)
- [modin/tests/config/test_envvars.py](modin/tests/config/test_envvars.py)
- [modin/tests/config/test_parameter.py](modin/tests/config/test_parameter.py)
- [modin/tests/pandas/test_groupby.py](modin/tests/pandas/test_groupby.py)
- [modin/tests/pandas/utils.py](modin/tests/pandas/utils.py)

</details>



## Purpose and Scope

This page documents Modin's configuration parameter system, including the `Parameter` and `EnvironmentVariable` base classes, the type system for value encoding/decoding, the publish-subscribe pattern for configuration change notifications, and all available configuration parameters organized by category.

For information about programmatic configuration APIs and command-line interfaces, see [Configuration API and CLI](#7.2). For details on how backend selection works, see [Backend Switching and Cost Calculation](#5.2).

## Core Architecture

### Parameter Base Class

The `Parameter` class provides the abstract interface for all configuration entities in Modin. It implements a publish-subscribe pattern where callbacks can be registered to execute when configuration values change.

**Class Hierarchy**

```mermaid
graph TB
    Parameter["Parameter<br/>(abstract base)"]
    EnvVar["EnvironmentVariable<br/>(abstract)"]
    EnvDisallow["EnvironmentVariableDisallowingExecutionAndBackendBothSet<br/>(abstract)"]
    EnvSiblings["EnvWithSibilings<br/>(abstract)"]
    
    subgraph "Concrete Parameters"
        Engine["Engine"]
        StorageFormat["StorageFormat"]
        Backend["Backend"]
        CpuCount["CpuCount"]
        NPartitions["NPartitions"]
        ProgressBar["ProgressBar"]
        IsDebug["IsDebug"]
        Other["...30+ more parameters"]
    end
    
    Parameter --> EnvVar
    EnvVar --> EnvDisallow
    EnvVar --> EnvSiblings
    EnvDisallow --> Engine
    EnvDisallow --> StorageFormat
    EnvDisallow --> Backend
    EnvVar --> CpuCount
    EnvVar --> NPartitions
    EnvVar --> ProgressBar
    EnvVar --> IsDebug
    EnvVar --> Other
```

Sources: [modin/config/pubsub.py:195-463](), [modin/config/envvars.py:38-77]()

**Key Attributes and State**

| Attribute | Type | Description |
|-----------|------|-------------|
| `type` | Type | Data type of the parameter (str, bool, int, dict, ExactStr) |
| `choices` | Optional[Tuple[str, ...]] | Allowed values for the parameter |
| `default` | Optional[Any] | Default value if not set |
| `_value` | Any | Current value (initialized to `_UNSET`) |
| `_value_source` | Optional[ValueSource] | How the value was obtained |
| `_subs` | list | List of subscriber callbacks |
| `_once` | DefaultDict | Callbacks to execute once when value matches specific value |
| `_deprecation_descriptor` | Optional[DeprecationDescriptor] | Indicates if parameter is deprecated |

Sources: [modin/config/pubsub.py:195-224]()

### EnvironmentVariable Class

The `EnvironmentVariable` class extends `Parameter` to read configuration values from environment variables. Each subclass defines a `varname` attribute that specifies the environment variable name.

```mermaid
graph LR
    EnvVar["EnvironmentVariable"]
    OS["os.environ"]
    TypeParams["_TYPE_PARAMS[type]"]
    
    EnvVar -->|"reads from"| OS
    EnvVar -->|"decodes using"| TypeParams
    
    subgraph "Value Flow"
        Raw["Raw string value<br/>from environment"]
        Verify["verify(value)"]
        Decode["decode(value)"]
        Normalized["Normalized value"]
        
        Raw --> Verify
        Verify -->|"valid"| Decode
        Decode --> Normalized
        Verify -->|"invalid"| Error["ValueError"]
    end
```

Sources: [modin/config/envvars.py:38-77]()

**Reading from Environment Variables**

The `_get_value_from_config()` method implements the environment variable reading logic:

```python
# Simplified logic from EnvironmentVariable._get_value_from_config()
if cls.varname not in os.environ:
    return _UNSET
raw = os.environ[cls.varname]
if not _TYPE_PARAMS[cls.type].verify(raw):
    raise ValueError(f"Unsupported raw value: {raw}")
return _TYPE_PARAMS[cls.type].decode(raw)
```

Sources: [modin/config/envvars.py:43-62]()

### Type System

Modin's configuration system supports five data types, each with custom encoding, normalization, and verification logic defined in the `_TYPE_PARAMS` dictionary.

**Type Descriptors**

```mermaid
graph TB
    subgraph "TypeDescriptor Structure"
        TD["TypeDescriptor<br/>(NamedTuple)"]
        Decode["decode(str) -> object<br/>Parse raw string"]
        Normalize["normalize(object) -> object<br/>Standardize format"]
        Verify["verify(object) -> bool<br/>Validate value"]
        Help["help: str<br/>User-facing description"]
        
        TD --> Decode
        TD --> Normalize
        TD --> Verify
        TD --> Help
    end
    
    subgraph "Supported Types"
        StrType["str<br/>Case-insensitive<br/>'ray' -> 'Ray'"]
        ExactStrType["ExactStr<br/>No transformation"]
        BoolType["bool<br/>'true'/'yes'/'1' -> True"]
        IntType["int<br/>'42' -> 42"]
        DictType["dict<br/>'k1=v1,k2=v2' -> {'k1':'v1','k2':'v2'}"]
    end
```

Sources: [modin/config/pubsub.py:94-177]()

**Type Processing Examples**

| Type | Input | `verify()` | `decode()` | `normalize()` | Output |
|------|-------|------------|------------|---------------|--------|
| `str` | `"  ray  "` | ✓ | `"Ray"` | `"Ray"` | `"Ray"` |
| `str` | `"DASK"` | ✓ | `"Dask"` | `"Dask"` | `"Dask"` |
| `ExactStr` | `"  test  "` | ✓ | `"  test  "` | `"  test  "` | `"  test  "` |
| `bool` | `"True"` | ✓ | `True` | `True` | `True` |
| `bool` | `"yes"` | ✓ | `True` | `True` | `True` |
| `bool` | `"1"` | ✓ | `True` | `True` | `True` |
| `int` | `"  42  "` | ✓ | `42` | `42` | `42` |
| `dict` | `"key1=val1,key2=123"` | ✓ | `{"key1":"val1","key2":123}` | same | `{"key1":"val1","key2":123}` |

Sources: [modin/config/pubsub.py:122-177]()

### Value Sources

The `ValueSource` enum tracks how a configuration value was obtained, which is important for determining precedence when multiple sources are available.

```mermaid
graph TB
    ValueSource["ValueSource (IntEnum)"]
    
    Default["DEFAULT = 0<br/>From _get_default()"]
    SetByUser["SET_BY_USER = 1<br/>From put() call"]
    GotFromCfg["GOT_FROM_CFG_SOURCE = 2<br/>From environment variable"]
    
    ValueSource --> Default
    ValueSource --> SetByUser
    ValueSource --> GotFromCfg
    
    Precedence["Precedence (highest to lowest):<br/>1. SET_BY_USER<br/>2. GOT_FROM_CFG_SOURCE<br/>3. DEFAULT"]
```

Sources: [modin/config/pubsub.py:184-193]()

## Configuration Value Lifecycle

### Reading Values with `get()`

The `get()` method follows a multi-stage process to retrieve configuration values:

```mermaid
graph TB
    Start["get() called"]
    CheckValue{"_value == _UNSET?"}
    CheckCfg["_get_value_from_config()"]
    CheckCfgResult{"config_value == _UNSET?"}
    UseDefault["_value = _get_default()<br/>_value_source = DEFAULT"]
    UseCfg["_value = config_value<br/>_value_source = GOT_FROM_CFG_SOURCE"]
    ReturnValue["return _value"]
    
    Start --> CheckValue
    CheckValue -->|"Yes"| CheckCfg
    CheckValue -->|"No"| ReturnValue
    CheckCfg --> CheckCfgResult
    CheckCfgResult -->|"Yes (not in env)"| UseDefault
    CheckCfgResult -->|"No (in env)"| UseCfg
    UseDefault --> ReturnValue
    UseCfg --> ReturnValue
```

Sources: [modin/config/pubsub.py:328-349]()

**Example: Reading Engine Configuration**

```python
# From Engine.get() - special override with backend synchronization
# 1. Check if already set
if cls._value is not _UNSET:
    return cls._value

# 2. Try to read from environment
engine_config_value = cls._get_value_from_config()  # Reads MODIN_ENGINE
backend_config_value = Backend._get_value_from_config()  # Reads MODIN_BACKEND

# 3. Determine value with precedence
cls._value = (
    engine_config_value if engine_config_value is not _UNSET
    else (Backend.get_execution_for_backend(backend_config_value).engine
          if backend_config_value is not _UNSET
          else cls._get_default())
)
```

Sources: [modin/config/envvars.py:297-332]()

### Setting Values with `put()`

The `put()` method sets a new value, validates it, normalizes it, and triggers callbacks:

```mermaid
sequenceDiagram
    participant User
    participant Parameter
    participant TypeParams as _TYPE_PARAMS
    participant Subscribers
    participant OnceCallbacks as _once callbacks
    
    User->>Parameter: put(value)
    Parameter->>TypeParams: verify(value)
    TypeParams-->>Parameter: True/False
    
    alt Invalid value
        Parameter-->>User: raise ValueError
    else Valid value
        Parameter->>TypeParams: normalize(value)
        TypeParams-->>Parameter: normalized_value
        Parameter->>Parameter: oldvalue = get()
        Parameter->>Parameter: _value = normalized_value
        Parameter->>Parameter: _value_source = SET_BY_USER
        
        alt oldvalue != new value
            Parameter->>Subscribers: Execute all subscribers
            Parameter->>OnceCallbacks: Execute matching once callbacks
        end
    end
```

Sources: [modin/config/pubsub.py:350-363](), [modin/config/pubsub.py:402-438]()

### Context Manager for Temporary Configuration

The `context()` function allows temporarily changing configuration values within a specific code block:

```python
# Example usage pattern
with context(RangePartitioning=True, NPartitions=16):
    # Configuration changes are active here
    df.merge(...)  # Uses RangePartitioning=True and NPartitions=16
# Configuration reverts to original values
```

**Context Manager Implementation**

```mermaid
graph TB
    Start["context(**config) called"]
    SaveOld["Save old values:<br/>old_values[var] = var.get()"]
    SetNew["Set new values:<br/>var.put(new_value)"]
    Yield["yield (execute context block)"]
    Restore["Restore old values:<br/>var.put(old_value)"]
    End["Context exits"]
    
    Start --> SaveOld
    SaveOld --> SetNew
    SetNew --> Yield
    Yield --> Restore
    Restore --> End
    
    Exception["Exception during block"]
    Yield -.->|"exception"| Exception
    Exception --> Restore
```

Sources: [modin/config/pubsub.py:465-508]()

## Publish-Subscribe Pattern

The configuration system uses a publish-subscribe pattern to notify components when configuration values change. This enables dynamic behavior adjustments without restarting the application.

**Subscription Mechanisms**

```mermaid
graph TB
    Parameter["Parameter"]
    
    subgraph "Subscription Types"
        Subscribe["subscribe(callback)<br/>Execute on every change"]
        Once["once(value, callback)<br/>Execute once when value matches"]
    end
    
    subgraph "Internal State"
        Subs["_subs: list<br/>Permanent subscribers"]
        OnceDict["_once: dict[value -> list[callback]]<br/>One-time subscribers"]
    end
    
    subgraph "Execution Flow"
        Put["put(new_value)"]
        CheckChange{"old_value != new_value?"}
        ExecuteSubs["Execute all _subs callbacks"]
        ExecuteOnce["Execute _once[new_value] callbacks<br/>and remove them"]
    end
    
    Parameter --> Subscribe
    Parameter --> Once
    Subscribe --> Subs
    Once --> OnceDict
    Put --> CheckChange
    CheckChange -->|"Yes"| ExecuteSubs
    ExecuteSubs --> ExecuteOnce
```

Sources: [modin/config/pubsub.py:287-438]()

**Example: Engine Initialization Subscription**

```python
# From modin.core.execution.dispatching.factories.dispatcher
def _initialize_engine(parameter: Parameter) -> None:
    """Initialize the execution engine when Engine config changes."""
    # Implementation initializes Ray/Dask/Unidist based on Engine.get()
    ...

# Subscribe to Engine changes
Engine.subscribe(_initialize_engine)
# _initialize_engine is immediately called with current Engine value
# and will be called again whenever Engine.put() is called
```

Sources: [modin/tests/config/test_envvars.py:297-321]()

## Key Configuration Parameters

### General Execution Settings

| Parameter | Environment Variable | Type | Default | Choices | Description |
|-----------|---------------------|------|---------|---------|-------------|
| `IsDebug` | `MODIN_DEBUG` | bool | - | - | Force Modin engine to be "Python" unless specified by `MODIN_ENGINE` |
| `Engine` | `MODIN_ENGINE` | str | Auto-detect | Ray, Dask, Python, Unidist, Native | Distribution engine to run queries |
| `StorageFormat` | `MODIN_STORAGE_FORMAT` | str | Pandas | Pandas, Native | Storage format for partitions |
| `Backend` | `MODIN_BACKEND` | str | - | Ray, Dask, Python_Test, Unidist, Pandas | Combined Engine + StorageFormat alias |
| `IsExperimental` | `MODIN_EXPERIMENTAL` | bool | - | - | Enable experimental features |

Sources: [modin/config/envvars.py:189-651]()

### Resource Configuration

| Parameter | Environment Variable | Type | Default | Description |
|-----------|---------------------|------|---------|-------------|
| `CpuCount` | `MODIN_CPUS` | int | `multiprocessing.cpu_count()` | Number of CPU cores to use during engine initialization |
| `GpuCount` | `MODIN_GPUS` | int | - | Number of GPU devices to utilize |
| `Memory` | `MODIN_MEMORY` | int | - | Memory in bytes for execution engine (Ray: Plasma store; Dask: per worker) |
| `NPartitions` | `MODIN_NPARTITIONS` | int | `CpuCount.get()` | Number of partitions along each axis |
| `MinRowPartitionSize` | `MODIN_MIN_ROW_PARTITION_SIZE` | int | 32 | Minimum rows per partition |
| `MinColumnPartitionSize` | `MODIN_MIN_COLUMN_PARTITION_SIZE` | int | 32 | Minimum columns per partition |

Sources: [modin/config/envvars.py:767-1230]()

### Backend Switching

| Parameter | Environment Variable | Type | Default | Description |
|-----------|---------------------|------|---------|-------------|
| `AutoSwitchBackend` | `MODIN_AUTO_SWITCH_BACKENDS` | bool | False | Allow automatic backend switching based on data characteristics |
| `ShowBackendSwitchProgress` | `MODIN_BACKEND_SWITCH_PROGRESS` | bool | True | Show progress messages during backend switches |
| `BackendJoinConsiderAllBackends` | `MODIN_BACKEND_JOIN_CONSIDER_ALL_BACKENDS` | bool | False | Consider all backends during join operations |
| `BackendMergeCastInPlace` | `MODIN_BACKEND_MERGE_CAST_IN_PLACE` | bool | False | Cast merged data in place to avoid copies |

Sources: [modin/config/envvars.py:654-697](), [modin/config/envvars.py:1734-1835]()

### Feature Flags

| Parameter | Environment Variable | Type | Default | Description |
|-----------|---------------------|------|---------|-------------|
| `ProgressBar` | `MODIN_PROGRESS_BAR` | bool | False | Display progress bar for operations |
| `BenchmarkMode` | `MODIN_BENCHMARK_MODE` | bool | False | Execute operations synchronously for accurate benchmarking |
| `RangePartitioning` | `MODIN_RANGE_PARTITIONING` | bool | False | Use range-based partitioning for groupby operations |
| `DynamicPartitioning` | `MODIN_DYNAMIC_PARTITIONING` | bool | False | Enable dynamic partition rebalancing |
| `AsyncReadMode` | `MODIN_ASYNC_READ_MODE` | bool | False | Enable asynchronous reading for I/O operations |
| `LazyExecution` | `MODIN_LAZY_EXECUTION` | str | Auto | Lazy execution mode (On, Off, Auto) for Ray engine |
| `PersistentPickle` | `MODIN_PERSISTENT_PICKLE` | bool | False | Use persistent serialization (slower but saveable to disk) |

Sources: [modin/config/envvars.py:919-1096](), [modin/config/envvars.py:1399-1484]()

### Ray-Specific Configuration

| Parameter | Environment Variable | Type | Default | Description |
|-----------|---------------------|------|---------|-------------|
| `IsRayCluster` | `MODIN_RAY_CLUSTER` | bool | - | Whether Modin is running on pre-initialized Ray cluster |
| `RayRedisAddress` | `MODIN_REDIS_ADDRESS` | ExactStr | - | Redis address for Ray cluster connection |
| `RayRedisPassword` | `MODIN_REDIS_PASSWORD` | ExactStr | Random hex | Redis password |
| `RayInitCustomResources` | `MODIN_RAY_INIT_CUSTOM_RESOURCES` | dict | None | Custom resources for Ray node initialization |
| `RayTaskCustomResources` | `MODIN_RAY_TASK_CUSTOM_RESOURCES` | dict | None | Custom resources to request in Ray tasks/actors |

Sources: [modin/config/envvars.py:705-765]()

### Dask-Specific Configuration

| Parameter | Environment Variable | Type | Default | Description |
|-----------|---------------------|------|---------|-------------|
| `DaskThreadsPerWorker` | `MODIN_DASK_THREADS_PER_WORKER` | int | 1 | Number of threads per Dask worker |

Sources: [modin/config/envvars.py:1649-1656]()

### Native Pandas Configuration

| Parameter | Environment Variable | Type | Default | Description |
|-----------|---------------------|------|---------|-------------|
| `NativePandasMaxRows` | `MODIN_NATIVE_PANDAS_MAX_ROWS` | int | 100,000 | Maximum rows before switching from Native to distributed execution |
| `NativePandasTransferThreshold` | `MODIN_NATIVE_PANDAS_TRANSFER_THRESHOLD` | int | 10,000,000 | Size threshold for transferring data between backends |
| `NativePandasDeepCopy` | `MODIN_NATIVE_PANDAS_DEEP_COPY` | bool | False | Use deep copy when converting to/from native pandas |

Sources: [modin/config/envvars.py:1659-1731]()

### I/O Configuration

| Parameter | Environment Variable | Type | Default | Description |
|-----------|---------------------|------|---------|-------------|
| `ReadSqlEngine` | `MODIN_READ_SQL_ENGINE` | str | Pandas | SQL reading engine (Pandas, Connectorx) |
| `AsyncReadMode` | `MODIN_ASYNC_READ_MODE` | bool | False | Enable asynchronous parallel reading |

Sources: [modin/config/envvars.py:1838-1920]()

### Logging and Metrics

| Parameter | Environment Variable | Type | Default | Description |
|-----------|---------------------|------|---------|-------------|
| `LogMode` | `MODIN_LOG_MODE` | str | disable | Logging mode (enable, disable) |
| `LogMemoryInterval` | `MODIN_LOG_MEMORY_INTERVAL` | int | 5 | Memory profiling interval in seconds |
| `LogFileSize` | `MODIN_LOG_FILE_SIZE` | int | 10 | Maximum log file size in MB |
| `MetricsMode` | `MODIN_METRICS_MODE` | str | enable | Metrics collection mode (enable, disable) |

Sources: [modin/config/envvars.py:971-1086]()

### Testing Configuration

| Parameter | Environment Variable | Type | Default | Description |
|-----------|---------------------|------|---------|-------------|
| `TestDatasetSize` | `MODIN_TEST_DATASET_SIZE` | str | - | Dataset size for tests (Small, Normal, Big) |
| `TrackFileLeaks` | `MODIN_TEST_TRACK_FILE_LEAKS` | bool | Platform-dependent | Track open file handle leaks during testing |
| `TestReadFromPostgres` | `MODIN_TEST_READ_FROM_POSTGRES` | bool | False | Enable PostgreSQL read tests |
| `TestReadFromSqlServer` | `MODIN_TEST_READ_FROM_SQL_SERVER` | bool | False | Enable SQL Server read tests |
| `GithubCI` | `MODIN_GITHUB_CI` | bool | False | Indicate running in GitHub CI environment |

Sources: [modin/config/envvars.py:886-901](), [modin/config/envvars.py:1968-2054]()

## Backend Execution Configuration

The `Backend`, `Engine`, and `StorageFormat` parameters are special because they maintain synchronized state. Setting any one of them updates the others to maintain consistency.

### Sibling Synchronization Mechanism

```mermaid
graph TB
    subgraph "EnvWithSibilings Pattern"
        Put["put(value) called on parameter"]
        UpdateSelf["Update own value"]
        CheckFlag{"_update_sibling?"}
        DisableFlag["_update_sibling = False"]
        UpdateSibling["Call sibling.put(value)"]
        EnableFlag["_update_sibling = True"]
        
        Put --> UpdateSelf
        UpdateSelf --> CheckFlag
        CheckFlag -->|"True"| DisableFlag
        DisableFlag --> UpdateSibling
        UpdateSibling --> EnableFlag
        CheckFlag -->|"False"| End["(avoid infinite recursion)"]
    end
    
    subgraph "Backend Registration"
        Execution["Execution(storage_format, engine)"]
        BackendName["Backend name (e.g., 'Ray')"]
        Register["Backend.register_backend()"]
        
        BackendName --> Register
        Execution --> Register
        Register --> Mapping1["_BACKEND_TO_EXECUTION"]
        Register --> Mapping2["_EXECUTION_TO_BACKEND"]
    end
```

Sources: [modin/config/envvars.py:79-167](), [modin/config/envvars.py:449-473]()

### Execution-to-Backend Mappings

Modin maintains bidirectional mappings between backend names and execution configurations:

| Backend Name | Engine | StorageFormat | Notes |
|--------------|--------|---------------|-------|
| `Ray` | Ray | Pandas | Default for Ray installations |
| `Dask` | Dask | Pandas | Default for Dask installations |
| `Python_Test` | Python | Pandas | For testing only |
| `Unidist` | Unidist | Pandas | For MPI/Unidist installations |
| `Pandas` | Native | Native | Pure pandas fallback |

Sources: [modin/config/envvars.py:647-651]()

### Backend/Engine/StorageFormat Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant Backend
    participant Engine
    participant StorageFormat
    participant Execution as Execution namedtuple
    
    Note over User,Execution: Setting Backend directly
    User->>Backend: put("Ray")
    Backend->>Backend: get_execution_for_backend("Ray")
    Backend->>Execution: Returns Execution("Pandas", "Ray")
    Backend->>Engine: _put_nocallback("Ray")
    Backend->>StorageFormat: _put_nocallback("Pandas")
    Backend->>Backend: Execute subscribers
    Backend->>Engine: Execute subscribers
    Backend->>StorageFormat: Execute subscribers
    
    Note over User,Execution: Setting Engine (Backend updates automatically)
    User->>Engine: put("Dask")
    Engine->>StorageFormat: Get current value
    Engine->>Backend: put(get_backend_for_execution(Execution("Pandas", "Dask")))
    Backend->>Backend: Execution flow as above
    
    Note over User,Execution: Reading when environment variables set
    User->>Engine: get()
    Engine->>Engine: Check MODIN_ENGINE env var
    Engine->>Backend: Check MODIN_BACKEND env var
    alt MODIN_ENGINE set
        Engine->>Engine: Use MODIN_ENGINE value
    else MODIN_BACKEND set
        Backend->>Backend: get_execution_for_backend(MODIN_BACKEND)
        Backend->>Engine: Return execution.engine
    else Neither set
        Engine->>Engine: Use auto-detected default
    end
```

Sources: [modin/config/envvars.py:280-295](), [modin/config/envvars.py:422-433](), [modin/config/envvars.py:297-332]()

### Environment Variable Conflict Detection

The `EnvironmentVariableDisallowingExecutionAndBackendBothSet` class prevents ambiguous configuration by raising an error if both `MODIN_BACKEND` and execution parameters (`MODIN_ENGINE` or `MODIN_STORAGE_FORMAT`) are set simultaneously:

```python
# From EnvironmentVariableDisallowingExecutionAndBackendBothSet._get_value_from_config()
if Backend.varname in os.environ and (
    Engine.varname in os.environ or StorageFormat.varname in os.environ
):
    raise ValueError("Can't specify both execution and backend in environment")
```

Sources: [modin/config/envvars.py:169-186]()

## Special Parameter Behaviors

### CpuCount and NPartitions Defaults

`CpuCount` defaults to the system's CPU count, and `NPartitions` defaults to `CpuCount.get()`. Both can be internally adjusted from cluster resources:

```python
# CpuCount._put() - for internal use only
if cls.get_value_source() == ValueSource.DEFAULT:
    cls.put(value)  # Only updates if user hasn't set it
```

Sources: [modin/config/envvars.py:772-815](), [modin/config/envvars.py:842-883]()

### ProgressBar and BenchmarkMode Mutual Exclusion

These two parameters are mutually exclusive and enforce this constraint in their `put()` methods:

```python
# ProgressBar.put()
if value and BenchmarkMode.get():
    raise ValueError("ProgressBar isn't compatible with BenchmarkMode")

# BenchmarkMode.put()
if value and ProgressBar.get():
    raise ValueError("BenchmarkMode isn't compatible with ProgressBar")
```

Sources: [modin/config/envvars.py:936-968]()

### Ray Custom Resources

`RayTaskCustomResources` allows limiting parallelism by specifying resource requirements for tasks:

```python
# Example: Limit parallelism to 1000 concurrent tasks
RayTaskCustomResources.put({"special_hardware": 0.001})
# Each task requires 0.001 of "special_hardware"
# With 1.0 total, maximum 1000 tasks can run concurrently
```

Sources: [modin/config/envvars.py:741-764]()

## Example Usage Patterns

### Environment Variable Configuration

```python
# Set environment variables before importing Modin
import os
os.environ["MODIN_ENGINE"] = "Ray"
os.environ["MODIN_CPUS"] = "8"
os.environ["MODIN_NPARTITIONS"] = "16"

import modin.pandas as pd
# Modin will use Ray engine with 8 CPUs and 16 partitions
```

### Programmatic Configuration

```python
import modin.config as cfg

# Check current values
print(cfg.Engine.get())  # 'Ray'
print(cfg.NPartitions.get())  # 16

# Change configuration
cfg.ProgressBar.put(True)
cfg.MinRowPartitionSize.put(64)

# Check value source
print(cfg.Engine.get_value_source())  # ValueSource.GOT_FROM_CFG_SOURCE
print(cfg.ProgressBar.get_value_source())  # ValueSource.SET_BY_USER
```

### Context Manager for Temporary Changes

```python
import modin.config as cfg

print(cfg.RangePartitioning.get())  # False

# Temporarily enable range partitioning
with cfg.context(RangePartitioning=True, MinRowPartitionSize=128):
    print(cfg.RangePartitioning.get())  # True
    print(cfg.MinRowPartitionSize.get())  # 128
    df.groupby(...).sum()  # Uses range partitioning
    
print(cfg.RangePartitioning.get())  # False (restored)
print(cfg.MinRowPartitionSize.get())  # 32 (restored)
```

### Subscribe to Configuration Changes

```python
import modin.config as cfg

def on_engine_change(parameter):
    print(f"Engine changed to: {parameter.get()}")

# Subscribe to Engine changes
cfg.Engine.subscribe(on_engine_change)
# Callback is immediately executed with current value

cfg.Engine.put("Dask")
# Output: "Engine changed to: Dask"
```

### One-Time Callback Execution

```python
import modin.config as cfg

def initialize_ray_cluster(parameter):
    print("Initializing Ray cluster...")
    # Initialization logic

# Execute callback when Engine is set to "Ray"
cfg.Engine.once("Ray", initialize_ray_cluster)

cfg.Engine.put("Dask")  # Callback not executed
cfg.Engine.put("Ray")   # Callback executed once
cfg.Engine.put("Ray")   # Callback not executed again (already executed)
```

Sources: [modin/config/pubsub.py:382-400](), [modin/tests/config/test_parameter.py:45-72]()

---

# Page: Configuration API and CLI

# Configuration API and CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/flow/modin/config.rst](docs/flow/modin/config.rst)
- [modin/__init__.py](modin/__init__.py)
- [modin/__main__.py](modin/__main__.py)
- [modin/_version.py](modin/_version.py)
- [modin/config/__init__.py](modin/config/__init__.py)
- [modin/config/__main__.py](modin/config/__main__.py)
- [modin/config/envvars.py](modin/config/envvars.py)
- [modin/config/pubsub.py](modin/config/pubsub.py)
- [modin/tests/config/test_envvars.py](modin/tests/config/test_envvars.py)
- [modin/tests/config/test_parameter.py](modin/tests/config/test_parameter.py)
- [modin/tests/pandas/test_groupby.py](modin/tests/pandas/test_groupby.py)
- [modin/tests/pandas/utils.py](modin/tests/pandas/utils.py)
- [versioneer.py](versioneer.py)

</details>



## Purpose and Overview

Modin provides two main interfaces for interacting with its configuration system:

1. **Programmatic Configuration API**: Classes and functions in the `modin.config` module allow runtime configuration through methods like `Engine.put()`, `Backend.put()`, and the `set_execution()` function. These enable dynamic configuration changes during program execution.

2. **Command-Line Interface**: The `python -m modin.config` command provides visibility into all configuration parameters, their current values, descriptions, and available options. This tool can also export configuration information to CSV format for documentation purposes.

Both interfaces operate on the same underlying parameter system defined in [modin/config/envvars.py](). For information about the environment variables that control Modin's behavior, see page 7.1. For automatic backend switching, see page 5.2.

Sources: [modin/config/envvars.py:1-651](), [modin/__init__.py:37-66](), [modin/config/__main__.py:1-105]()

## Programmatic Configuration API

### Setting Configuration Values

Modin configuration parameters expose a `put()` method for programmatically setting values. The most commonly used parameters are `Engine`, `StorageFormat`, and `Backend`:

```python
import modin.config as cfg

# Set the execution engine
cfg.Engine.put("Ray")     # Options: "Ray", "Dask", "Unidist", "Python", "Native"

# Set the storage format
cfg.StorageFormat.put("Pandas")  # Options: "Pandas", "Native"

# Set the backend (combination of engine and storage format)
cfg.Backend.put("Ray")    # Options: "Ray", "Dask", "Unidist", "Python_Test", "Pandas"
```

The `Engine`, `StorageFormat`, and `Backend` parameters are synchronized. Setting one may automatically update the others to maintain consistency. For example, setting `Engine.put("Ray")` will automatically update `Backend` to `"Ray"`.

**Key Configuration Parameters:**

| Parameter | Environment Variable | Description |
|-----------|---------------------|-------------|
| `Engine` | `MODIN_ENGINE` | Distribution engine for query execution |
| `StorageFormat` | `MODIN_STORAGE_FORMAT` | Single-node storage format |
| `Backend` | `MODIN_BACKEND` | Combination of engine and storage format |
| `CpuCount` | `MODIN_CPUS` | Number of CPUs to use |
| `NPartitions` | `MODIN_NPARTITIONS` | Number of partitions along each axis |
| `ProgressBar` | `MODIN_PROGRESS_BAR` | Whether to show progress bar |
| `BenchmarkMode` | `MODIN_BENCHMARK_MODE` | Synchronous execution for benchmarking |

Sources: [modin/config/envvars.py:195-333](), [modin/config/envvars.py:335-395](), [modin/config/envvars.py:401-651]()

### Reading Configuration Values

Configuration parameters provide a `get()` method to retrieve their current values:

```python
import modin.config as cfg

# Get current engine
current_engine = cfg.Engine.get()
print(f"Current engine: {current_engine}")

# Get current number of partitions
num_partitions = cfg.NPartitions.get()
print(f"Number of partitions: {num_partitions}")

# Check if progress bar is enabled
progress_enabled = cfg.ProgressBar.get()
```

The `get()` method returns the value from the first available source in this priority order:
1. User-set value (via `put()`)
2. Environment variable value
3. Default value

Sources: [modin/config/pubsub.py:329-348](), [modin/config/envvars.py:298-332]()

### The set_execution Function

The `set_execution()` function provides atomic updates to both `Engine` and `StorageFormat` simultaneously. This is necessary because not all engine/storage format combinations are valid:

```python
from modin import set_execution

# Set both engine and storage format atomically
old_engine, old_storage = set_execution(engine="Dask", storage_format="Pandas")

# This ensures the Backend parameter is updated consistently
```

**Function Signature and Behavior:**

```mermaid
graph TB
    User["User Code"] -->|"set_execution(engine, storage_format)"| SetExec["set_execution()"]
    
    SetExec -->|"1. Update Engine._value"| UpdateEngine["Engine._put_nocallback()"]
    SetExec -->|"2. Update StorageFormat._value"| UpdateStorage["StorageFormat._put_nocallback()"]
    SetExec -->|"3. Execute callbacks"| Callbacks["_check_callbacks()"]
    SetExec -->|"4. Synchronize Backend"| UpdateBackend["Backend._put_nocallback()"]
    
    Callbacks --> EngineCallbacks["Engine subscribers"]
    Callbacks --> StorageCallbacks["StorageFormat subscribers"]
    UpdateBackend --> BackendCallbacks["Backend subscribers"]
    
    SetExec -->|"returns"| OldValues["(old_engine, old_storage_format)"]
```

The function defers callback execution until both values are set, ensuring subscribers see a consistent state. It returns the previous values of both parameters, allowing easy restoration.

Sources: [modin/__init__.py:37-66](), [modin/config/envvars.py:280-295]()

### Context Manager for Temporary Configuration

The `context()` function allows temporary configuration changes that are automatically reverted when the context exits:

```python
import modin.config as cfg

# Check default value
print(cfg.RangePartitioning.get())  # False

# Temporarily enable range partitioning
with cfg.context(RangePartitioning=True):
    print(cfg.RangePartitioning.get())  # True
    # Operations here use range partitioning
    df.merge(...)

# Automatically reverted after context
print(cfg.RangePartitioning.get())  # False

# Multiple parameters can be set at once
with cfg.context(RangePartitioning=True, BenchmarkMode=True):
    # Both parameters are temporarily set
    pass
```

**Context Manager Architecture:**

```mermaid
graph TB
    Enter["Context Entry"] -->|"for each config"| SaveOld["Save old_value = var.get()"]
    SaveOld --> PutNew["var.put(new_value)"]
    
    PutNew --> UserCode["User Code Executes"]
    
    UserCode --> Exit["Context Exit"]
    Exit -->|"for each config"| Restore["var.put(old_value)"]
    
    subgraph "Nested Contexts"
        Outer["with context(A=1)"] --> OuterCode["Code with A=1"]
        OuterCode --> Inner["with context(A=2, B=3)"]
        Inner --> InnerCode["Code with A=2, B=3"]
        InnerCode --> RestoreInner["Restore A=1, B unchanged"]
        RestoreInner --> RestoreOuter["Restore A to original"]
    end
```

The context manager supports nesting, with each context restoring its previous values when exiting.

Sources: [modin/config/pubsub.py:465-503]()

### Subscribe and Callback Mechanisms

Configuration parameters support a publish-subscribe pattern through the `subscribe()` and `once()` methods:

```python
import modin.config as cfg

# Subscribe to all changes
def on_engine_change(param):
    print(f"Engine changed to: {param.get()}")

cfg.Engine.subscribe(on_engine_change)

# Execute callback only when a specific value is set
def on_ray_selected(param):
    print("Ray engine selected, initializing...")

cfg.Engine.once("Ray", on_ray_selected)
```

**Callback Execution Flow:**

| Method | When Callback Executes |
|--------|----------------------|
| `subscribe(callback)` | Immediately upon subscription, then on every value change |
| `once(value, callback)` | When parameter is set to the specified value (only once) |

Callbacks receive the `Parameter` class as their argument and can call `get()` to retrieve the current value.

Sources: [modin/config/pubsub.py:288-298](), [modin/config/pubsub.py:382-400]()

### Backend Activation and Registration

The `Backend` parameter provides methods for managing available backends:

```python
import modin.config as cfg

# Register a custom backend
cfg.Backend.register_backend(
    "MyBackend", 
    cfg.Execution(storage_format="Pandas", engine="MyEngine")
)

# Activate a previously registered backend
cfg.Backend.activate("MyBackend")

# Get list of active backends
active = cfg.Backend.get_active_backends()
print(active)  # tuple of backend names

# Set active backends
cfg.Backend.set_active_backends(("Ray", "Dask"))
```

**Backend Registration Architecture:**

```mermaid
graph TB
    Register["Backend.register_backend(name, execution)"] -->|"adds to"| Maps["_BACKEND_TO_EXECUTION<br/>_EXECUTION_TO_BACKEND"]
    
    Maps --> BToe["Backend → Execution<br/>{'Ray': Execution('Pandas', 'Ray')}"]
    Maps --> EtoB["Execution → Backend<br/>{Execution('Pandas', 'Ray'): 'Ray'}"]
    
    Activate["Backend.activate(backend)"] -->|"adds to"| Choices["Backend.choices tuple"]
    SetActive["Backend.set_active_backends(choices)"] -->|"replaces"| Choices
    
    GetActive["Backend.get_active_backends()"] -->|"returns"| Choices
    
    Put["Backend.put(name)"] -->|"validates against"| Choices
    Put -->|"if valid, sets via"| SetExecution["set_execution(engine, storage_format)"]
```

Only backends in the `choices` tuple are available for selection. The `register_backend()` method adds to the registry, while `activate()` and `set_active_backends()` control which backends are available.

Sources: [modin/config/envvars.py:450-551]()

## Command-Line Interface

### Viewing Configuration Help

The Configuration CLI is accessible by executing the Modin configuration module directly from the command line:

```bash
python -m modin.config
```

This command displays information about all available configuration parameters, including their current values and descriptions.

Sources: [modin/config/__main__.py:14-40]()

### CLI Output Format

When executed without any arguments, the Configuration CLI displays detailed information about all available configuration parameters. For each parameter, it shows:

- The parameter name and environment variable
- A description of what the parameter controls
- Valid choices (if applicable)
- The current value of the parameter

```bash
python -m modin.config
```

Example output:
```
MODIN_ENGINE: Distribution engine to run queries by.
	Provide a case-insensitive string (valid examples are: Ray, Dask, Python, Unidist, Native)
	Current value: Ray

MODIN_CPUS: How many CPU cores to use during initialization of the Modin engine.
	Provide an integer value
	Current value: 8

MODIN_PROGRESS_BAR: Whether or not to show the progress bar.
	Provide a boolean flag (any of 'true', 'yes' or '1' in case insensitive manner is considered positive)
	Current value: False
```

The CLI implementation iterates through all concrete `Parameter` subclasses defined in `modin.config`, filtering out abstract base classes:

```python
for objname in sorted(cfg.__all__):
    obj = getattr(cfg, objname)
    if (isinstance(obj, type) and 
        issubclass(obj, cfg.Parameter) and 
        not obj.is_abstract):
        print(f"{obj.get_help()}\n\tCurrent value: {obj.get()}")
```

Sources: [modin/config/__main__.py:30-40]()

### Exporting Configuration Data

The Configuration CLI allows exporting all configuration information to a CSV file for reference or documentation purposes. This is done using the `--export-path` flag:

```bash
python -m modin.config --export-path=modin_config.csv
```

The exported CSV file contains comprehensive information about each configuration parameter:
- Config Name
- Environment Variable Name
- Default Value
- Description
- Available Options

Sources: [modin/config/__main__.py:42-87](), [modin/config/__main__.py:90-104]()

## Configuration System Architecture

Both the programmatic API and CLI interact with the same underlying parameter system. The following diagram shows how configuration values flow through the system:

**Configuration Value Priority and Flow:**

```mermaid
graph TB
    subgraph "Configuration Sources (Priority Order)"
        UserSet["User-Set Value<br/>(Engine.put())"]
        EnvVar["Environment Variable<br/>(MODIN_ENGINE)"]
        Default["Default Value<br/>(Engine._get_default())"]
    end
    
    subgraph "Parameter Class (e.g., Engine)"
        GetValue["Engine.get()"]
        PutValue["Engine.put(value)"]
        ValueAttr["Engine._value"]
        SourceAttr["Engine._value_source"]
    end
    
    subgraph "Value Sources"
        SetByUser["ValueSource.SET_BY_USER"]
        FromCfg["ValueSource.GOT_FROM_CFG_SOURCE"]
        DefaultSrc["ValueSource.DEFAULT"]
    end
    
    subgraph "Callbacks and Synchronization"
        Callbacks["_check_callbacks()"]
        Subscribers["Subscriber Functions"]
        OnceCallbacks["Once Callbacks"]
        Sibling["Synchronize Siblings<br/>(Engine ↔ Backend)"]
    end
    
    GetValue -->|"if _value is _UNSET"| CheckEnv["Check Environment Variable"]
    CheckEnv -->|"if set"| EnvVar
    CheckEnv -->|"if not set"| Default
    
    EnvVar --> ValueAttr
    Default --> ValueAttr
    
    PutValue --> Normalize["Normalize Value"]
    Normalize --> ValueAttr
    PutValue --> Callbacks
    
    Callbacks --> Subscribers
    Callbacks --> OnceCallbacks
    Callbacks --> Sibling
    
    UserSet --> SetByUser
    EnvVar --> FromCfg
    Default --> DefaultSrc
    
    SetByUser --> SourceAttr
    FromCfg --> SourceAttr
    DefaultSrc --> SourceAttr
```

The `Parameter` base class in [modin/config/pubsub.py:195-463]() defines the core configuration behavior, while `EnvironmentVariable` in [modin/config/envvars.py:38-77]() extends it to support environment variable-based configuration.

Sources: [modin/config/pubsub.py:195-463](), [modin/config/envvars.py:38-77](), [modin/config/__main__.py:30-40]()

## CLI Implementation Details

The Configuration CLI is implemented in [modin/config/__main__.py:1-105](). The core functionality is provided by two main functions:

**CLI Function Flow:**

```mermaid
graph TD
    Main["__main__"] -->|"parse arguments"| ParseArgs["argparse.ArgumentParser"]
    ParseArgs -->|"--export-path provided"| ExportPath["export_config_help(filename)"]
    ParseArgs -->|"no arguments"| PrintHelp["print_config_help()"]
    
    PrintHelp -->|"for each Parameter subclass"| IterParams["Iterate cfg.__all__"]
    IterParams -->|"filter"| CheckType["isinstance(obj, type)<br/>issubclass(obj, Parameter)<br/>not obj.is_abstract"]
    CheckType -->|"if True"| GetInfo["obj.get_help()<br/>obj.get()"]
    GetInfo --> PrintLine["print() to console"]
    
    ExportPath -->|"for each Parameter"| CollectData["Build configs_data list"]
    CollectData --> DataDict["dict with:<br/>Config Name<br/>Env Variable<br/>Default Value<br/>Description<br/>Options"]
    DataDict --> CreateDF["pandas.DataFrame()"]
    CreateDF --> WriteCSV["df.to_csv(filename)"]
    
    subgraph "Special Handling"
        CollectData --> DefaultOverrides["default_values dict<br/>(RayRedisPassword, CpuCount, NPartitions)"]
        CollectData --> DocProcess["Clean __doc__<br/>(remove Notes underlining)"]
    end
```

The `print_config_help()` function at [modin/config/__main__.py:30-40]() iterates through all exported configuration parameters, while `export_config_help()` at [modin/config/__main__.py:42-87]() creates a pandas DataFrame and exports it to CSV.

Sources: [modin/config/__main__.py:30-105]()

## Parameter Synchronization and Sibling Relationships

Some configuration parameters maintain synchronized relationships. The most important example is the relationship between `Engine`, `StorageFormat`, and `Backend`:

**Parameter Sibling Synchronization:**

```mermaid
graph TB
    subgraph "Configuration Parameters"
        Engine["Engine<br/>(Ray, Dask, etc.)"]
        Storage["StorageFormat<br/>(Pandas, Native)"]
        Backend["Backend<br/>(Ray, Dask, Pandas, etc.)"]
    end
    
    subgraph "Synchronization Mappings"
        BackendToExec["_BACKEND_TO_EXECUTION<br/>Backend → (Engine, StorageFormat)"]
        ExecToBackend["_EXECUTION_TO_BACKEND<br/>(Engine, StorageFormat) → Backend"]
    end
    
    Backend -->|"get_execution_for_backend()"| BackendToExec
    BackendToExec -->|"returns Execution()"| Engine
    BackendToExec -->|"returns Execution()"| Storage
    
    Engine -->|"put()"| CreateExec["Create Execution<br/>(new_engine, current_storage)"]
    Storage -->|"put()"| CreateExec
    
    CreateExec -->|"get_backend_for_execution()"| ExecToBackend
    ExecToBackend -->|"returns backend name"| Backend
    
    Backend -->|"put()"| SetExecution["set_execution(engine, storage)"]
    SetExecution --> Engine
    SetExecution --> Storage
```

When `Engine.put()` is called, it automatically triggers `Backend.put()` with the corresponding backend name. Similarly, setting the `Backend` updates both `Engine` and `StorageFormat` via `set_execution()`.

The synchronization is implemented through:
- `Backend._BACKEND_TO_EXECUTION`: Maps backend names to `Execution(storage_format, engine)` tuples
- `Backend._EXECUTION_TO_BACKEND`: Reverse mapping from execution tuples to backend names
- `Engine.put()` at [modin/config/envvars.py:280-295]() calls `Backend.put()`
- `StorageFormat.put()` at [modin/config/envvars.py:339-354]() calls `Backend.put()`
- `Backend.put()` at [modin/config/envvars.py:423-433]() calls `set_execution()`

Sources: [modin/config/envvars.py:280-295](), [modin/config/envvars.py:339-354](), [modin/config/envvars.py:401-651]()

## Examples

### Basic Usage

To view all Modin configuration parameters and their current values:

```bash
python -m modin.config
```

### Exporting to CSV

To export configuration information to a CSV file named `modin_config.csv`:

```bash
python -m modin.config --export-path=modin_config.csv
```

The resulting CSV file contains detailed information about all configuration parameters, making it useful for documentation or reference purposes.

Sources: [modin/config/__main__.py:90-104]()

## Integration with Modin's Configuration System

The Configuration CLI serves as a diagnostic and informational tool within Modin's broader configuration system. While it doesn't modify configuration parameters directly, it provides visibility into the current state of the configuration system.

```mermaid
graph TD
    subgraph "Configuration Tools"
        CLI["Configuration CLI<br>(modin.config.__main__)"]
        EnvVars["Environment Variables<br>(MODIN_*)"]
        ProgrammaticAPI["Programmatic API<br>(modin.config.*)"]
    end
    
    subgraph "Configuration Parameters"
        Engine["Engine<br>(MODIN_ENGINE)"]
        StorageFormat["StorageFormat<br>(MODIN_STORAGE_FORMAT)"]
        Backend["Backend<br>(MODIN_BACKEND)"]
        NPartitions["NPartitions<br>(MODIN_NPARTITIONS)"]
        OtherParams["Other Parameters"]
    end
    
    CLI -->|"displays info about"| ConfigParams["All Parameters"]
    EnvVars -->|"sets"| ConfigParams
    ProgrammaticAPI -->|"gets/sets"| ConfigParams
    ConfigParams --> Engine
    ConfigParams --> StorageFormat
    ConfigParams --> Backend
    ConfigParams --> NPartitions
    ConfigParams --> OtherParams
    
    ModinSystem["Modin System"] -->|"reads"| ConfigParams
```

This diagram shows how the Configuration CLI fits into Modin's broader configuration ecosystem, providing visibility into parameters that can be set through environment variables or the programmatic API.

Sources: [modin/config/__main__.py:27-39]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/mamba-env/action.yml](.github/actions/mamba-env/action.yml)
- [.github/actions/python-only/action.yml](.github/actions/python-only/action.yml)
- [.github/actions/upload-coverage/action.yml](.github/actions/upload-coverage/action.yml)
- [.github/workflows/ci-notebooks.yml](.github/workflows/ci-notebooks.yml)
- [.github/workflows/ci-required.yml](.github/workflows/ci-required.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/fuzzydata-test.yml](.github/workflows/fuzzydata-test.yml)
- [.github/workflows/publish-to-pypi.yml](.github/workflows/publish-to-pypi.yml)
- [docs/release_notes/release_notes-0.14.0.rst](docs/release_notes/release_notes-0.14.0.rst)
- [setup.cfg](setup.cfg)

</details>



This guide provides information for developers contributing to the Modin codebase. It covers development environment setup, testing infrastructure, and the CI/CD pipeline. For information about the architecture and system design, see [Architecture Overview](#1.1). For details on implementing specific features, see the relevant component pages.

## Scope

This page covers:
- Setting up a development environment with required dependencies
- Configuration of development tools (pytest, flake8, mypy, coverage)
- Organization of the test suite and testing utilities
- CI/CD workflows and test execution strategies
- Code quality checks and release processes

---

## Development Environment Setup

### Core Dependencies

Modin's development environment is managed through conda/mamba and pip. The primary environment file is `environment-dev.yml`, which includes all dependencies needed for development and testing.

**Key dependency categories:**

| Category | Tools | Purpose |
|----------|-------|---------|
| Test Framework | pytest, pytest-cov, pytest-xdist | Test execution and parallelization |
| Code Quality | flake8, black, isort, mypy, pydocstyle | Linting and formatting |
| Documentation | sphinx, numpydoc | Doc generation and validation |
| Engines | ray, dask, unidist, mpi4py | Distributed execution backends |

### Installation Methods

```mermaid
graph TB
    DEV[Developer] --> CHOICE{Installation Type}
    
    CHOICE -->|Full Environment| CONDA[Conda/Mamba Install]
    CHOICE -->|Minimal| PIP[Pip Install]
    
    CONDA --> ENV_FILE["environment-dev.yml<br/>All engines + dev tools"]
    ENV_FILE --> MAMBA["mamba env create"]
    MAMBA --> INSTALL_MODIN["pip install -e ."]
    
    PIP --> REQUIREMENTS["requirements-dev.txt<br/>Basic dev tools"]
    REQUIREMENTS --> PIP_INSTALL["pip install -r requirements-dev.txt<br/>pip install -e '.[all]'"]
    
    CHOICE -->|Engine-Specific| ENGINE_ENV["Engine Environment"]
    ENGINE_ENV --> UNIDIST_LINUX["requirements/env_unidist_linux.yml"]
    ENGINE_ENV --> UNIDIST_WIN["requirements/env_unidist_win.yml"]
    
    INSTALL_MODIN --> VERIFY["Verify Installation:<br/>import modin.pandas as pd"]
    PIP_INSTALL --> VERIFY
    UNIDIST_LINUX --> VERIFY
    UNIDIST_WIN --> VERIFY
```

**Sources:** [environment-dev.yml](), [requirements-dev.txt](), [requirements/env_unidist_linux.yml](), [setup.cfg:1-71]()

### Version Management

Modin uses `versioneer` for automatic version management based on git tags. The version configuration is defined in `setup.cfg`:

```
[versioneer]
VCS = git
style = pep440
versionfile_source = modin/_version.py
versionfile_build = modin/_version.py
tag_prefix =
parentdir_prefix = modin-
```

Version information is automatically generated at build time and stored in `modin/_version.py`.

**Sources:** [setup.cfg:6-12](), [versioneer.py:18]()

---

## Development Tools Configuration

### pytest Configuration

The test framework is configured in `setup.cfg` with the following key settings:

```ini
[tool:pytest]
addopts = --cov-config=setup.cfg --cov=modin --cov-append --cov-report= -m "not exclude_by_default"
xfail_strict=true
markers =
    exclude_in_sanity
    exclude_by_default
filterwarnings =
    error:.*defaulting to pandas.*:UserWarning
```

**Key features:**
- **Coverage tracking:** Automatically collects coverage data for all test runs
- **Strict xfail:** Tests marked as expected to fail will fail the build if they pass
- **Custom markers:** `exclude_in_sanity` for slow tests, `exclude_by_default` for special tests
- **Warning filters:** Treats "defaulting to pandas" warnings as errors to catch unimplemented operations

**Sources:** [setup.cfg:14-21]()

### Code Quality Tools

```mermaid
graph TB
    subgraph "Linting Pipeline"
        CODE[Source Code] --> FLAKE8["flake8<br/>Style checking"]
        CODE --> MYPY["mypy<br/>Type checking"]
        CODE --> BLACK["black<br/>Code formatting"]
        CODE --> ISORT["isort<br/>Import sorting"]
        CODE --> PYDOC["pydocstyle<br/>Docstring validation"]
    end
    
    subgraph "Configuration Files"
        SETUP["setup.cfg"]
        MYPY_INI["mypy.ini"]
    end
    
    SETUP --> FLAKE8_CFG["[flake8]<br/>max-line-length=88<br/>ignore=E203,E266,E501,W503"]
    SETUP --> ISORT_CFG["[isort]<br/>profile=black"]
    SETUP --> COV_CFG["[coverage:run]<br/>parallel=True<br/>relative_files=true"]
    
    MYPY_INI --> MYPY
    FLAKE8_CFG --> FLAKE8
    ISORT_CFG --> ISORT
    
    FLAKE8 --> PASS{All Checks Pass?}
    MYPY --> PASS
    BLACK --> PASS
    ISORT --> PASS
    PYDOC --> PASS
    
    PASS -->|Yes| CI_SUCCESS[CI Success]
    PASS -->|No| CI_FAIL[CI Failure]
```

**flake8 configuration:**
- Max line length: 88 (matching black)
- Ignored codes: E203, E266, E501, W503 (black compatibility)
- Selected checkers: B, C, E, F, W, T, B9, NIC
- Per-file ignores for specific patterns

**isort configuration:**
- Profile: `black` (ensures compatibility with black formatting)

**mypy configuration:**
- Type checking enforcement on annotated code
- Configuration in `mypy.ini`

**Sources:** [setup.cfg:23-35](), [.github/workflows/ci.yml:49-75](), [.github/workflows/ci-required.yml:96-106]()

### Coverage Configuration

```mermaid
graph TB
    subgraph "Coverage Collection"
        TEST1["Test Run 1"] --> COV1[".coverage.uuid1"]
        TEST2["Test Run 2"] --> COV2[".coverage.uuid2"]
        TEST3["Test Run N"] --> COV3[".coverage.uuidN"]
    end
    
    subgraph "Coverage Configuration"
        SOURCE["[coverage:run]<br/>source=modin/*"]
        OMIT["omit=<br/>modin/sql/*<br/>modin/tests/*<br/>modin/_version.py"]
        PARALLEL["parallel=True"]
        RELATIVE["relative_files=true"]
    end
    
    COV1 --> MERGE["coverage combine"]
    COV2 --> MERGE
    COV3 --> MERGE
    
    SOURCE --> COV1
    OMIT --> COV1
    PARALLEL --> COV1
    RELATIVE --> COV1
    
    MERGE --> REPORT["coverage xml"]
    REPORT --> CODECOV["Upload to Codecov"]
    
    subgraph "Exclusions"
        EXCLUDE["[coverage:report]<br/>exclude_lines=<br/>pragma: no cover<br/>raise NotImplementedError<br/>raise AssertionError"]
    end
    
    EXCLUDE --> REPORT
```

**Key configuration details:**
- **Parallel mode:** Enables concurrent test execution with separate coverage files
- **Relative files:** Required for cross-platform coverage merging (Linux/Windows)
- **Omitted paths:** Experimental APIs, tests, and generated files
- **Excluded patterns:** Defensive code and abstract methods

**Sources:** [setup.cfg:37-71](), [.github/workflows/ci.yml:788-828]()

---

## Testing Infrastructure

### Test Organization Structure

```mermaid
graph TB
    subgraph "Test Directory Structure"
        TESTS["modin/tests/"]
        
        TESTS --> PANDAS["pandas/<br/>API compatibility tests"]
        TESTS --> CORE["core/<br/>Internal implementation tests"]
        TESTS --> CONFIG["config/<br/>Configuration tests"]
        TESTS --> NUMPY["numpy/<br/>NumPy API tests"]
        TESTS --> EXPERIMENTAL["experimental/<br/>Experimental features"]
        TESTS --> INTERCHANGE["interchange/<br/>Dataframe protocol tests"]
        
        PANDAS --> DF_TESTS["dataframe/<br/>test_*.py"]
        PANDAS --> SERIES["test_series.py"]
        PANDAS --> IO["test_io.py"]
        PANDAS --> GROUPBY["test_groupby.py"]
        PANDAS --> API["test_api.py"]
        
        CORE --> STORAGE["storage_formats/<br/>base/test_internals.py<br/>pandas/test_internals.py"]
        CORE --> DISPATCHER["test_dispatcher.py"]
        
        EXPERIMENTAL --> XGBOOST["xgboost/<br/>test_*.py"]
        EXPERIMENTAL --> PIPELINE["test_pipeline.py"]
        EXPERIMENTAL --> FUZZY["test_fuzzydata.py"]
    end
    
    subgraph "Test Categories"
        CAT1["API Compatibility<br/>Compare Modin vs pandas"]
        CAT2["Internals<br/>Partition management"]
        CAT3["I/O Operations<br/>read_*/to_* functions"]
        CAT4["Engine-Specific<br/>Ray/Dask/Unidist"]
    end
    
    PANDAS --> CAT1
    CORE --> CAT2
    IO --> CAT3
    XGBOOST --> CAT4
```

**Sources:** [.github/workflows/ci.yml:459-541]()

### Test Utility Functions

```mermaid
graph LR
    subgraph "Test Creation"
        CREATE["create_test_dfs()"]
        CREATE_SERIES["create_test_series()"]
    end
    
    subgraph "Comparison Utilities"
        EVAL["eval_general()<br/>Execute on Modin & pandas"]
        EQUALS["df_equals()<br/>Compare results"]
        ASSERT["Custom assertions"]
    end
    
    subgraph "Test Patterns"
        PATTERN1["1. Generate paired objects<br/>create_test_dfs()"]
        PATTERN2["2. Execute operation<br/>eval_general()"]
        PATTERN3["3. Compare results<br/>df_equals()"]
    end
    
    CREATE --> MODIN_DF["Modin DataFrame"]
    CREATE --> PANDAS_DF["pandas DataFrame"]
    
    MODIN_DF --> EVAL
    PANDAS_DF --> EVAL
    
    EVAL --> MODIN_RESULT["Modin Result"]
    EVAL --> PANDAS_RESULT["pandas Result"]
    
    MODIN_RESULT --> EQUALS
    PANDAS_RESULT --> EQUALS
    
    EQUALS --> CHECK{Match?}
    CHECK -->|Yes| PASS["Test Pass"]
    CHECK -->|No| FAIL["Test Fail:<br/>Values/dtype/index/columns differ"]
    
    PATTERN1 --> PATTERN2
    PATTERN2 --> PATTERN3
```

**Key utilities:**
- **`create_test_dfs(data)`:** Creates both Modin and pandas DataFrames with identical data
- **`create_test_series(data)`:** Creates both Modin and pandas Series with identical data
- **`eval_general(modin_obj, pandas_obj, operation)`:** Executes the same operation on both objects
- **`df_equals(modin_df, pandas_df)`:** Comprehensive comparison checking values, dtypes, index, columns

**Sources:** [.github/workflows/ci.yml:488-515]()

### Test Markers and Filtering

The test suite uses pytest markers to categorize tests:

| Marker | Purpose | Usage |
|--------|---------|-------|
| `exclude_in_sanity` | Tests that are too slow for sanity checks | Quick validation on PRs |
| `exclude_by_default` | Special tests (e.g., requires external services) | Run only when needed |

**Sanity test pattern:**
```bash
pytest -m "not exclude_in_sanity" modin/tests/pandas/test_series.py
```

**Sources:** [setup.cfg:17-19](), [.github/workflows/ci.yml:676-677]()

---

## CI/CD Workflows

### Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        PR["Pull Request"]
        PUSH["Push to main"]
        SCHEDULE["Scheduled<br/>(Wed/Thu)"]
    end
    
    subgraph "Required Checks (ci-required.yml)"
        TITLE["PR Title Validation<br/>FEAT/FIX/DOCS/REFACTOR/TEST/PERF-#N:"]
        DOCS["Build Docs<br/>sphinx-build"]
        PYDOC["Pydocstyle<br/>Docstring validation"]
        BLACK["Black + isort<br/>Code formatting"]
    end
    
    subgraph "Main Test Suite (ci.yml)"
        FILTER["execution-filter<br/>Path-based engine selection"]
        LINT["Linting<br/>mypy + flake8"]
        NO_ENGINE["No-engine tests<br/>test_api.py, test_headers.py"]
        INTERNALS["Internal tests<br/>test_dispatcher.py, config/"]
        
        FILTER --> FULL_MATRIX["Full Test Matrix"]
        FILTER --> SANITY["Sanity Tests"]
    end
    
    subgraph "Specialized Tests"
        NOTEBOOKS["ci-notebooks.yml<br/>Tutorial validation"]
        FUZZY["fuzzydata-test.yml<br/>Fuzzy data testing"]
        CODEQL["codeql.yml<br/>Security analysis"]
    end
    
    PR --> TITLE
    PR --> FILTER
    PUSH --> FULL_MATRIX
    SCHEDULE --> FULL_MATRIX
    
    TITLE --> DOCS
    DOCS --> PYDOC
    PYDOC --> BLACK
    
    FILTER --> DECISION{Engine Changed?}
    DECISION -->|Yes| FULL_MATRIX
    DECISION -->|No| SANITY
```

**Sources:** [.github/workflows/ci.yml:1-31](), [.github/workflows/ci-required.yml:1-21]()

### Test Matrix Strategy

The main CI workflow (`ci.yml`) uses a multi-dimensional test matrix:

```mermaid
graph TB
    subgraph "Test Matrix Dimensions"
        OS["Operating System<br/>ubuntu | windows"]
        PYTHON["Python Version<br/>3.9 | 3.10 | 3.11"]
        ENGINE["Engine<br/>python | ray | dask | native"]
        GROUP["Test Group<br/>group_1 | group_2 | group_3 | group_4"]
    end
    
    subgraph "Matrix Generation"
        EVENT{Event Type}
        EVENT -->|push| ALL["All Engines<br/>[python, ray, dask, native]"]
        EVENT -->|pull_request| FILTER["execution-filter job"]
        
        FILTER --> PATHS{Changed Paths}
        PATHS -->|modin/core/execution/ray/**| ADD_RAY["Add ray"]
        PATHS -->|modin/core/execution/dask/**| ADD_DASK["Add dask"]
        PATHS -->|modin/core/execution/unidist/**| ADD_UNIDIST["Add unidist"]
        PATHS -->|Other| BASE["[python, native]"]
        
        ADD_RAY --> ENGINES["engines = [python, native, ray]"]
        ADD_DASK --> ENGINES
        BASE --> ENGINES
    end
    
    subgraph "Optimization"
        ENGINES --> EXCLUSIONS["Exclude Combinations:<br/>python + group_2/3/4<br/>native + group_2/3/4"]
        EXCLUSIONS --> FINAL["Final Matrix:<br/>~24 jobs (push)<br/>~6 jobs (PR)"]
    end
    
    OS --> FINAL
    PYTHON --> FINAL
    GROUP --> FINAL
```

**Matrix optimization strategies:**

1. **Path-based filtering:** Only test engines affected by code changes
2. **Engine-specific grouping:** `python` and `native` engines run all tests in one job
3. **Conditional exclusions:** Skip unnecessary matrix combinations
4. **Scheduled variations:** Different Python versions on different days

**Sources:** [.github/workflows/ci.yml:259-294](), [.github/workflows/ci.yml:369-397]()

### execution-filter Job

The `execution-filter` job analyzes changed files to determine which engines need full testing:

```mermaid
graph TB
    CHECKOUT["Checkout Code"] --> PATHS["dorny/paths-filter@v3"]
    
    PATHS --> FILTER_DEF["Filter Definition"]
    
    subgraph "Path Patterns"
        SHARED["shared:<br/>modin/core/execution/dispatching/**"]
        RAY["ray:<br/>shared + modin/core/execution/ray/**"]
        DASK["dask:<br/>shared + modin/core/execution/dask/**"]
        UNIDIST["unidist:<br/>shared + modin/core/execution/unidist/**"]
        EXP["experimental:<br/>modin/experimental/**"]
    end
    
    FILTER_DEF --> SHARED
    FILTER_DEF --> RAY
    FILTER_DEF --> DASK
    FILTER_DEF --> UNIDIST
    FILTER_DEF --> EXP
    
    SHARED --> OUTPUT["Output Variables:<br/>ray: true/false<br/>dask: true/false<br/>unidist: true/false<br/>experimental: true/false"]
    RAY --> OUTPUT
    DASK --> OUTPUT
    UNIDIST --> OUTPUT
    
    OUTPUT --> ENGINES["engines = python + native<br/>+ (ray if ray=true)<br/>+ (dask if dask=true)"]
    
    ENGINES --> CONSUMER["test-all job<br/>test-sanity job<br/>test-all-unidist job"]
```

**Logic:**
- If files in `modin/core/execution/ray/**` changed → test Ray engine
- If files in `modin/core/execution/dask/**` changed → test Dask engine
- If files in `modin/core/execution/unidist/**` changed → test Unidist engine
- Otherwise → only test `python` and `native` engines (fast)

**Sources:** [.github/workflows/ci.yml:259-294]()

### Test Execution Patterns

#### Full Tests (test-all)

```mermaid
graph TB
    START["test-all job"] --> SETUP["Environment Setup"]
    
    SETUP --> SERVICES["Docker Services:<br/>moto (S3 mock)<br/>postgres"]
    SERVICES --> ENGINE_CONFIG["Set Engine:<br/>MODIN_ENGINE=${{matrix.engine}}"]
    
    ENGINE_CONFIG --> CHECKS{Engine Type}
    
    CHECKS -->|native| NATIVE_FORMAT["MODIN_STORAGE_FORMAT=Native"]
    CHECKS -->|ray on ubuntu| RAY_MEMORY["MODIN_MEMORY=1000000000"]
    CHECKS -->|ray on windows| RAY_CLUSTER["Start ray cluster<br/>MODIN_RAY_CLUSTER=True"]
    
    NATIVE_FORMAT --> TESTS
    RAY_MEMORY --> TESTS
    RAY_CLUSTER --> TESTS
    
    subgraph "Test Execution Sequence"
        TESTS["Partitioned Tests<br/>test_benchmark_mode.py<br/>test_partition_api.py<br/>xgboost tests"]
        
        TESTS --> GROUP{Test Group}
        
        GROUP -->|python/native| ALL_GROUPS["All Tests<br/>One Job"]
        GROUP -->|ray/dask| CURRENT_GROUP["Current Group Only<br/>group_1/2/3/4"]
        
        ALL_GROUPS --> ADDITIONAL["Additional Tests<br/>test_io.py<br/>interchange protocol<br/>integrations"]
        CURRENT_GROUP --> ADDITIONAL
        
        ADDITIONAL --> COVERAGE["Upload Coverage"]
    end
    
    COVERAGE --> CLEANUP["Cleanup:<br/>Stop ray cluster (if windows)"]
```

**Test groups breakdown:**
- **group_1:** Core dataframe operations (binary, default, iter, reduce, udf, window, pickle)
- **group_2:** Series operations, metadata, rolling, expanding
- **group_3:** Reshape, general functions, concat
- **group_4:** I/O operations, interchange protocol, integrations

**Sources:** [.github/workflows/ci.yml:369-551]()

#### Sanity Tests (test-sanity)

Sanity tests run a subset of tests for engines where full testing is skipped:

```bash
# Example sanity test execution
MODIN_ENGINE=ray python -m pytest -m "not exclude_in_sanity" modin/tests/pandas/test_series.py
```

**Sanity test selection:**
- DataFrame core operations: binary, default, iter, reduce, udf, window, pickle
- Series tests (marked subset)
- NumPy API tests
- I/O tests (marked subset)
- Interchange protocol tests

**Sources:** [.github/workflows/ci.yml:552-708]()

### Coverage Collection Pipeline

```mermaid
graph TB
    subgraph "Test Execution"
        JOB1["Job 1: test-internals"] --> COV1["Upload .coverage.uuid1"]
        JOB2["Job 2: test-all ubuntu ray"] --> COV2["Upload .coverage.uuid2"]
        JOB3["Job 3: test-all windows dask"] --> COV3["Upload .coverage.uuid3"]
        JOBN["Job N: ..."] --> COVN["Upload .coverage.uuidN"]
    end
    
    COV1 --> ARTIFACT1["Artifact: coverage-data-uuid1"]
    COV2 --> ARTIFACT2["Artifact: coverage-data-uuid2"]
    COV3 --> ARTIFACT3["Artifact: coverage-data-uuid3"]
    COVN --> ARTIFACTN["Artifact: coverage-data-uuidN"]
    
    subgraph "Coverage Aggregation"
        ARTIFACT1 --> MERGE["merge-coverage-artifacts job"]
        ARTIFACT2 --> MERGE
        ARTIFACT3 --> MERGE
        ARTIFACTN --> MERGE
        
        MERGE --> COMBINED["Single Artifact:<br/>coverage-data"]
    end
    
    subgraph "Coverage Upload"
        COMBINED --> DOWNLOAD["Download coverage-data"]
        DOWNLOAD --> COMBINE["python -m coverage combine"]
        COMBINE --> XML["python -m coverage xml"]
        XML --> CODECOV["Upload to codecov.io"]
    end
    
    subgraph "UUID Generation"
        UUID["Generate UUID:<br/>python -c 'import uuid; print(uuid.uuid4())'"]
        UUID --> RENAME["mv .coverage .coverage.$UUID"]
    end
    
    RENAME --> COV1
    RENAME --> COV2
    RENAME --> COV3
```

**UUID strategy rationale:**
- Each job generates a unique coverage file name to avoid conflicts
- Artifacts are uploaded separately to prevent race conditions
- Merge job combines all artifacts into a single downloadable artifact
- Upload job combines coverage data and sends to Codecov

**Sources:** [.github/actions/upload-coverage/action.yml:1-19](), [.github/workflows/ci.yml:788-828]()

### Environment Setup Actions

Modin uses reusable GitHub Actions for environment setup:

#### mamba-env Action

```yaml
# Usage in workflows
- uses: ./.github/actions/mamba-env
  with:
    environment-file: environment-dev.yml
    python-version: ${{matrix.python-version}}
```

**Features:**
- Caches conda packages by week and environment file hash
- Uses Miniforge3 with mamba for faster package resolution
- Installs Modin in development mode (`pip install .`)
- Lists installed packages for debugging

**Sources:** [.github/actions/mamba-env/action.yml:1-49]()

#### python-only Action

```yaml
# Usage for simple tasks
- uses: ./.github/actions/python-only
  with:
    python-version: "3.9"
```

**Features:**
- Minimal Python installation for linting/docs
- Caches pip packages
- Used for tasks that don't need full environment

**Sources:** [.github/actions/python-only/action.yml:1-16]()

---

## Release Process

### PyPI Publishing Workflow

```mermaid
graph TB
    subgraph "Trigger Conditions"
        SCHEDULE["Scheduled:<br/>Wed 00:42 UTC"]
        TAG["Git Tag Push"]
        MANUAL["Manual Dispatch"]
    end
    
    SCHEDULE --> RELEASE["publish-to-pypi.yml"]
    TAG --> RELEASE
    MANUAL --> RELEASE
    
    subgraph "Build Process"
        RELEASE --> CHECKOUT["Checkout Code<br/>fetch-depth=0"]
        CHECKOUT --> TAG_CHECK{Event Type}
        
        TAG_CHECK -->|push| LATEST_TAG["Checkout latest tag:<br/>git describe --tags"]
        TAG_CHECK -->|other| CURRENT["Use current commit"]
        
        LATEST_TAG --> PYTHON["Set up Python 3.9"]
        CURRENT --> PYTHON
        
        PYTHON --> BUILD["Build Distribution:<br/>python setup.py sdist bdist_wheel"]
        BUILD --> WHEEL["modin-*.whl<br/>modin-*.tar.gz"]
    end
    
    subgraph "Publication"
        WHEEL --> ARTIFACT["Upload Artifact:<br/>modin-wheel-and-source-tarball"]
        ARTIFACT --> CONDITION{Event == 'push'?}
        
        CONDITION -->|Yes| PYPI["Publish to PyPI:<br/>pypa/gh-action-pypi-publish"]
        CONDITION -->|No| SKIP["Skip Publication"]
        
        PYPI --> TRUSTED["Trusted Publishing<br/>(id-token: write)"]
    end
```

**Publishing strategy:**
1. **Scheduled builds:** Weekly builds on Wednesday (testing)
2. **Tag-based releases:** When a tag is pushed, build and publish to PyPI
3. **Manual dispatch:** Allows on-demand builds without publishing

**Security:**
- Uses PyPI trusted publishing (no manual token management)
- Requires `id-token: write` permission
- Only publishes on tag push events

**Sources:** [.github/workflows/publish-to-pypi.yml:1-46]()

---

## Additional Testing Workflows

### Notebook Testing

```mermaid
graph TB
    TRIGGER["PR with changes to:<br/>modin/** or examples/tutorial/**"] --> MATRIX["Test Matrix"]
    
    subgraph "Matrix Configuration"
        MATRIX --> EXEC["Execution Modes:<br/>pandas_on_ray<br/>pandas_on_dask<br/>pandas_on_unidist"]
    end
    
    subgraph "Environment Setup"
        EXEC --> CACHE["Cache datasets:<br/>taxi.csv"]
        CACHE --> DEPS["Install dependencies:<br/>requirements.txt"]
        DEPS --> KERNEL["Setup kernel (unidist only):<br/>mpi4py configuration"]
    end
    
    subgraph "Test Execution"
        KERNEL --> FORMAT["Format Check:<br/>black + flake8"]
        FORMAT --> PYTEST["pytest on notebooks:<br/>nbconvert execution"]
        PYTEST --> VALIDATE["Validate output cells"]
    end
```

**Key aspects:**
- Tests tutorial notebooks for all execution modes
- Uses cached datasets to avoid repeated downloads
- Validates that notebooks execute without errors
- Checks code formatting in test files

**Sources:** [.github/workflows/ci-notebooks.yml:1-80]()

### Fuzzy Data Testing

```mermaid
graph TB
    TRIGGER["PR with changes to core code"] --> MATRIX["Engine Matrix:<br/>ray, dask"]
    
    MATRIX --> RUN["pytest modin/tests/experimental/test_fuzzydata.py"]
    
    subgraph "Fuzzy Testing"
        RUN --> GENERATE["Generate random DataFrames"]
        GENERATE --> OPERATIONS["Apply random operations"]
        OPERATIONS --> COMPARE["Compare Modin vs pandas"]
        COMPARE --> LOG["Log results to file"]
    end
    
    LOG --> ARTIFACT["Upload log artifact:<br/>fuzzydata-test-workflow-{engine}"]
    
    subgraph "Test Configuration"
        WARN["Ignore UserWarnings:<br/>-Wignore::UserWarning"]
        VERBOSE["Log level: INFO"]
    end
    
    WARN --> RUN
    VERBOSE --> RUN
```

**Purpose:** Find edge cases and unexpected behavior through randomized testing.

**Sources:** [.github/workflows/fuzzydata-test.yml:1-52]()

### Security Analysis

CodeQL workflow provides automated security scanning:

```mermaid
graph TB
    EVENT["Push/PR to main"] --> INIT["Initialize CodeQL"]
    
    INIT --> CONFIG["Load config:<br/>.github/workflows/codeql/codeql-config.yml"]
    CONFIG --> QUERIES["Queries:<br/>security-and-quality"]
    
    QUERIES --> BUILD["Autobuild"]
    BUILD --> ANALYZE["Perform Analysis"]
    ANALYZE --> RESULTS["Security Results:<br/>Visible in GitHub Security tab"]
```

**Sources:** [.github/workflows/codeql.yml:1-48]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/requirements-doc.txt](docs/requirements-doc.txt)
- [environment-dev.yml](environment-dev.yml)
- [modin/pandas/__init__.py](modin/pandas/__init__.py)
- [modin/pandas/series_utils.py](modin/pandas/series_utils.py)
- [modin/tests/pandas/test_api.py](modin/tests/pandas/test_api.py)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements/env_unidist_linux.yml](requirements/env_unidist_linux.yml)
- [requirements/env_unidist_win.yml](requirements/env_unidist_win.yml)
- [requirements/requirements-no-engine.yml](requirements/requirements-no-engine.yml)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This document describes how to configure a development environment for contributing to Modin, including dependency management, environment files, version control with Versioneer, and development tool configuration (pytest, flake8, isort, coverage). For information about the testing infrastructure and test organization, see [Testing Infrastructure](#8.2). For CI/CD workflows and automation, see [CI/CD Workflows](#8.3).

---

## Purpose and Scope

This page covers the technical setup required for Modin development, including:
- Installing dependencies (required, optional, test, and linter packages)
- Creating development environments with conda or pip
- Configuring development tools (pytest, flake8, isort, black, coverage)
- Understanding the version management system (Versioneer)
- Setting up engine-specific environments for Ray, Dask, and Unidist

This documentation is intended for developers who want to contribute code, run tests, or modify Modin's codebase.

---

## Development Dependency Structure

Modin's dependencies are organized into four categories: required, optional (including engine-specific), test, and code quality tools.

### Dependency Categories and Locations

```mermaid
graph TB
    subgraph "Dependency Definitions"
        SETUP["setup.py<br/>Package metadata & pip dependencies"]
        ENV_DEV["environment-dev.yml<br/>Full conda environment"]
        REQ_DEV["requirements-dev.txt<br/>Full pip requirements"]
        REQ_NO_ENGINE["requirements/requirements-no-engine.yml<br/>No distributed engines"]
        ENV_UNIDIST_LINUX["requirements/env_unidist_linux.yml<br/>Unidist + MPI (Linux)"]
        ENV_UNIDIST_WIN["requirements/env_unidist_win.yml<br/>Unidist + MPI (Windows)"]
    end
    
    subgraph "Required Dependencies"
        PANDAS["pandas>=2.2,<2.4"]
        NUMPY["numpy>=1.22.4"]
        FSSPEC["fsspec>=2022.11.0"]
        PACKAGING["packaging>=21.0"]
        PSUTIL["psutil>=5.8.0"]
        TYPING_EXT["typing-extensions"]
    end
    
    subgraph "Optional Engine Dependencies"
        RAY_DEPS["ray>=2.10.0,<3<br/>pyarrow>=10.0.1"]
        DASK_DEPS["dask>=2.22.0<br/>distributed>=2.22.0"]
        UNIDIST_DEPS["unidist[mpi]>=0.2.1<br/>mpich/msmpi"]
    end
    
    subgraph "Test Dependencies"
        PYTEST["pytest>=7.3.2<br/>pytest-cov>=4.0.0<br/>pytest-xdist>=3.2.0<br/>pytest-benchmark>=4.0.0"]
        COVERAGE["coverage>=7.1.0"]
        MOTO["moto>=4.1.0<br/>(AWS mocking)"]
        FUZZYDATA["fuzzydata>=0.0.11"]
        ASV["asv==0.5.1<br/>(benchmarking)"]
    end
    
    subgraph "Code Quality Tools"
        LINTERS["black>=24.1.0<br/>flake8>=6.0.0<br/>mypy>=1.0.0<br/>isort>=5.12"]
        STUBS["pandas-stubs>=2.0.0<br/>numpydoc==1.6.0"]
        FLAKE_PLUGINS["flake8-no-implicit-concat>=0.3.4<br/>flake8-print>=5.0.0"]
    end
    
    subgraph "Optional I/O Dependencies"
        IO_LIBS["xarray>=2022.12.0<br/>scipy>=1.10.0<br/>s3fs>=2022.11.0<br/>sqlalchemy>=2.0.0<br/>fastparquet>=2022.12.0<br/>connectorx>=0.2.6a4<br/>openpyxl, xlrd, lxml<br/>matplotlib, pytables"]
    end
    
    SETUP --> PANDAS
    SETUP --> NUMPY
    SETUP --> FSSPEC
    SETUP --> PACKAGING
    SETUP --> PSUTIL
    SETUP --> TYPING_EXT
    
    SETUP -.extras_require["ray"].-> RAY_DEPS
    SETUP -.extras_require["dask"].-> DASK_DEPS
    SETUP -.extras_require["mpi"].-> UNIDIST_DEPS
    
    ENV_DEV --> PANDAS
    ENV_DEV --> RAY_DEPS
    ENV_DEV --> DASK_DEPS
    ENV_DEV --> PYTEST
    ENV_DEV --> COVERAGE
    ENV_DEV --> LINTERS
    ENV_DEV --> IO_LIBS
    
    REQ_DEV --> PANDAS
    REQ_DEV --> RAY_DEPS
    REQ_DEV --> DASK_DEPS
    REQ_DEV --> PYTEST
    REQ_DEV --> LINTERS
    
    ENV_UNIDIST_LINUX --> UNIDIST_DEPS
    ENV_UNIDIST_WIN --> UNIDIST_DEPS
```

**Sources:** [setup.py:1-71](), [environment-dev.yml:1-75](), [requirements-dev.txt:1-63]()

### Required Dependencies

The core dependencies required by all Modin installations are defined in [setup.py:53-60]():

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `pandas` | `>=2.2,<2.4` | Core DataFrame API compatibility |
| `numpy` | `>=1.22.4` | Numerical operations |
| `fsspec` | `>=2022.11.0` | Filesystem abstraction for I/O |
| `packaging` | `>=21.0` | Version parsing and comparison |
| `psutil` | `>=5.8.0` | System resource monitoring |
| `typing-extensions` | No constraint | Type hints compatibility |

Modin validates the pandas version at import time in [modin/pandas/__init__.py:19-29]() and issues a warning if the installed pandas version is outside the supported range.

**Sources:** [setup.py:53-60](), [modin/pandas/__init__.py:19-29]()

### Engine-Specific Dependencies

Modin supports multiple distributed execution engines, each with its own dependencies defined in [setup.py:8-17]():

```python
dask_deps = ["dask>=2.22.0", "distributed>=2.22.0"]
ray_deps = ["ray>=2.10.0,<3", "pyarrow>=10.0.1"]
mpi_deps = ["unidist[mpi]>=0.2.1"]
```

These are exposed as extras in [setup.py:61-69]():
- `pip install modin[ray]` - Install with Ray engine
- `pip install modin[dask]` - Install with Dask engine
- `pip install modin[mpi]` - Install with Unidist/MPI engine
- `pip install modin[all]` - Install Ray + Dask + optional features (excludes MPI)

**Note:** MPI is excluded from `all` extras because it requires a working MPI implementation to be installed beforehand ([setup.py:13-16]()).

**Sources:** [setup.py:8-17](), [setup.py:61-69]()

### Test and Development Dependencies

Development dependencies are organized in [environment-dev.yml:46-63]() and [requirements-dev.txt:42-63]():

**Testing Framework:**
- `pytest>=7.3.2` - Test runner
- `pytest-cov>=4.0.0` - Coverage plugin
- `pytest-xdist>=3.2.0` - Parallel test execution
- `pytest-benchmark>=4.0.0` - Performance benchmarking
- `coverage>=7.1.0` - Coverage measurement
- `moto>=4.1.0` - AWS service mocking
- `fuzzydata>=0.0.11` - Fuzzy data generation for testing

**Code Quality Tools:**
- `black>=24.1.0` - Code formatting
- `flake8>=6.0.0` - Linting
- `flake8-no-implicit-concat>=0.3.4` - String concatenation checks
- `flake8-print>=5.0.0` - Print statement detection
- `mypy>=1.0.0` - Static type checking
- `pandas-stubs>=2.0.0` - Type stubs for pandas
- `isort>=5.12` - Import sorting
- `numpydoc==1.6.0` - Docstring style checking (must match CI version)

**Sources:** [environment-dev.yml:46-63](), [requirements-dev.txt:42-63]()

---

## Environment Setup Methods

### Development Environment Diagram

```mermaid
graph LR
    subgraph "Environment Creation Methods"
        CONDA["conda env create<br/>-f environment-dev.yml"]
        PIP["pip install<br/>-r requirements-dev.txt"]
        SETUP_DEV["pip install -e .[all]"]
    end
    
    subgraph "Environment Files"
        ENV_DEV_YML["environment-dev.yml<br/>Full conda environment<br/>Ray + Dask + tools"]
        REQ_DEV_TXT["requirements-dev.txt<br/>Full pip requirements<br/>Ray + Dask + tools"]
        SETUP_PY["setup.py<br/>Package definition<br/>extras_require"]
    end
    
    subgraph "Specialized Environments"
        NO_ENGINE["requirements-no-engine.yml<br/>No distributed engines<br/>Testing fallback behavior"]
        UNIDIST_LINUX["env_unidist_linux.yml<br/>Unidist + mpich<br/>Linux MPI setup"]
        UNIDIST_WIN["env_unidist_win.yml<br/>Unidist + msmpi<br/>Windows MPI setup"]
    end
    
    subgraph "Resulting Environment"
        ENV["Development Environment"]
        MODIN_PKG["modin package (editable)"]
        ENGINES["Ray, Dask, (Unidist)"]
        TOOLS["pytest, flake8, mypy, black, isort, coverage"]
        IO_SUPPORT["I/O libraries:<br/>pyarrow, connectorx, sqlalchemy,<br/>fastparquet, xarray, etc."]
    end
    
    CONDA --> ENV_DEV_YML
    PIP --> REQ_DEV_TXT
    SETUP_DEV --> SETUP_PY
    
    ENV_DEV_YML --> ENV
    REQ_DEV_TXT --> ENV
    SETUP_PY --> ENV
    
    NO_ENGINE --> ENV
    UNIDIST_LINUX --> ENV
    UNIDIST_WIN --> ENV
    
    ENV --> MODIN_PKG
    ENV --> ENGINES
    ENV --> TOOLS
    ENV --> IO_SUPPORT
```

**Sources:** [environment-dev.yml:1-75](), [requirements-dev.txt:1-63](), [setup.py:1-71]()

### Using Conda (Recommended)

The primary development environment is defined in [environment-dev.yml:1-75](). This file includes all dependencies managed by conda-forge:

```bash
# Create the environment
conda env create -f environment-dev.yml

# Activate the environment
conda activate modin

# Install Modin in editable mode
pip install -e .
```

The conda environment includes:
- All required and optional dependencies
- Ray and Dask engines (but not Unidist/MPI by default)
- Complete I/O library support
- All testing and linting tools
- Workarounds for known issues (e.g., grpcio version exclusions in [environment-dev.yml:20-21]())

**Sources:** [environment-dev.yml:1-75]()

### Using Pip

For pip-only environments, use [requirements-dev.txt:1-63]():

```bash
# Create a virtual environment
python -m venv modin-dev
source modin-dev/bin/activate  # or `modin-dev\Scripts\activate` on Windows

# Install development dependencies
pip install -r requirements-dev.txt

# Install Modin in editable mode
pip install -e .
```

**Note:** The requirements-dev.txt file includes `psycopg2-binary` ([requirements-dev.txt:28]()) instead of `psycopg2` for easier installation without PostgreSQL development headers.

**Sources:** [requirements-dev.txt:1-63]()

### Engine-Specific Environments

#### Unidist/MPI on Linux

The [requirements/env_unidist_linux.yml:1-71]() file sets up Unidist with mpich:

```bash
conda env create -f requirements/env_unidist_linux.yml
conda activate modin_on_unidist
pip install -e .
```

Key dependencies:
- `unidist-mpi>=0.2.1` ([env_unidist_linux.yml:10]())
- `mpich` ([env_unidist_linux.yml:11]()) - MPI implementation for Linux

**Sources:** [requirements/env_unidist_linux.yml:1-71]()

#### Unidist/MPI on Windows

The [requirements/env_unidist_win.yml:1-72]() file uses msmpi for Windows:

```bash
conda env create -f requirements/env_unidist_win.yml
conda activate modin_on_unidist
pip install -e .
```

Key difference: Uses `msmpi` ([env_unidist_win.yml:11]()) instead of mpich.

**Sources:** [requirements/env_unidist_win.yml:1-72]()

#### No-Engine Environment

The [requirements/requirements-no-engine.yml:1-56]() environment excludes Ray, Dask, and Unidist to test fallback behavior:

```bash
conda env create -f requirements/requirements-no-engine.yml
```

This is used to verify that Modin correctly falls back to native/Python execution when no distributed engine is available.

**Sources:** [requirements/requirements-no-engine.yml:1-56]()

---

## Version Management with Versioneer

Modin uses [Versioneer](https://github.com/python-versioneer/python-versioneer) for automatic version management based on git tags.

### Versioneer Configuration

The Versioneer configuration is defined in [setup.cfg:6-12]():

```ini
[versioneer]
VCS = git
style = pep440
versionfile_source = modin/_version.py
versionfile_build = modin/_version.py
tag_prefix =
parentdir_prefix = modin-
```

Key settings:
- **VCS**: Uses git for version control
- **style**: Follows PEP 440 version numbering
- **versionfile_source/build**: Version info stored in `modin/_version.py`
- **tag_prefix**: No prefix on git tags (e.g., `0.23.0` not `v0.23.0`)
- **parentdir_prefix**: Expected directory name prefix

**Sources:** [setup.cfg:6-12]()

### Versioneer Integration in setup.py

Versioneer is integrated into the setup process in [setup.py:3-40]():

```python
import versioneer

# Get version from git tags
version = versioneer.get_version()
cmdclass = versioneer.get_cmdclass()

# Custom build commands to include .pth file
class AddPthFileBuild(cmdclass["build_py"]):
    # ...

class AddPthFileSDist(cmdclass["sdist"]):
    # ...

cmdclass["build_py"] = AddPthFileBuild
cmdclass["sdist"] = AddPthFileSDist

setup(
    name="modin",
    version=versioneer.get_version(),
    cmdclass=cmdclass,
    # ...
)
```

The custom build classes ([setup.py:26-40]()) extend Versioneer's commands to include the `modin-autoimport-pandas.pth` file in distributions, which enables automatic pandas import before Ray initialization when the appropriate environment variable is set.

**Sources:** [setup.py:3-40]()

---

## Development Tools Configuration

### Configuration File Structure

```mermaid
graph TB
    subgraph "setup.cfg"
        VERSIONEER_CFG["[versioneer]<br/>Version management<br/>lines 6-12"]
        PYTEST_CFG["[tool:pytest]<br/>Test configuration<br/>lines 14-21"]
        ISORT_CFG["[isort]<br/>Import sorting<br/>lines 23-24"]
        FLAKE8_CFG["[flake8]<br/>Linting rules<br/>lines 26-35"]
        COVERAGE_CFG["[coverage:run]<br/>[coverage:report]<br/>Coverage settings<br/>lines 37-71"]
    end
    
    subgraph "Tool Invocations"
        PYTEST_CMD["pytest modin/tests/<br/>--cov=modin<br/>--cov-config=setup.cfg"]
        ISORT_CMD["isort --check<br/>--profile black<br/>modin/"]
        FLAKE8_CMD["flake8 modin/<br/>--max-line-length=88"]
        BLACK_CMD["black --check<br/>modin/"]
        MYPY_CMD["mypy modin/"]
        COVERAGE_CMD["coverage combine<br/>coverage report"]
    end
    
    subgraph "Test Execution"
        TEST_RUNNER["pytest runner"]
        XDIST["pytest-xdist<br/>Parallel execution<br/>-n auto"]
        COV_PLUGIN["pytest-cov<br/>Coverage collection<br/>--cov=modin"]
        MARKERS["Test markers:<br/>exclude_in_sanity<br/>exclude_by_default"]
    end
    
    subgraph "Coverage Output"
        COV_DATA[".coverage data files"]
        COV_MERGE["coverage combine"]
        COV_REPORT["coverage report"]
        CODECOV["Upload to Codecov"]
    end
    
    PYTEST_CFG --> PYTEST_CMD
    ISORT_CFG --> ISORT_CMD
    FLAKE8_CFG --> FLAKE8_CMD
    COVERAGE_CFG --> COVERAGE_CMD
    
    PYTEST_CMD --> TEST_RUNNER
    TEST_RUNNER --> XDIST
    TEST_RUNNER --> COV_PLUGIN
    TEST_RUNNER --> MARKERS
    
    COV_PLUGIN --> COV_DATA
    COV_DATA --> COV_MERGE
    COV_MERGE --> COV_REPORT
    COV_REPORT --> CODECOV
```

**Sources:** [setup.cfg:1-71]()

### pytest Configuration

The pytest configuration in [setup.cfg:14-21]() defines test execution behavior:

```ini
[tool:pytest]
addopts = --cov-config=setup.cfg --cov=modin --cov-append --cov-report= -m "not exclude_by_default"
xfail_strict=true
markers =
    exclude_in_sanity
    exclude_by_default
filterwarnings =
    error:.*defaulting to pandas.*:UserWarning
```

**Key settings:**
- **addopts**: Default options for every pytest run
  - `--cov-config=setup.cfg`: Use coverage configuration from setup.cfg
  - `--cov=modin`: Measure coverage for the modin package
  - `--cov-append`: Append to existing coverage data
  - `--cov-report=`: Suppress immediate coverage report
  - `-m "not exclude_by_default"`: Skip tests marked as `exclude_by_default`
- **xfail_strict=true**: Tests marked `xfail` that pass will fail
- **markers**: Custom test markers for selective execution
  - `exclude_in_sanity`: Skip in sanity checks
  - `exclude_by_default`: Skip unless explicitly requested
- **filterwarnings**: Convert "defaulting to pandas" warnings to errors

**Sources:** [setup.cfg:14-21]()

### flake8 Configuration

The flake8 linting configuration in [setup.cfg:26-35]():

```ini
[flake8]
max-line-length = 88
ignore = E203, E266, E501, W503
select = B,C,E,F,W,T,B9,NIC
per-file-ignores =
    modin/pandas/__init__.py:E402,F401
    stress_tests/kaggle/*:E402
    modin/experimental/pandas/__init__.py:E402
    modin/_version.py:T201
    modin/tests/*:E402
```

**Key settings:**
- **max-line-length**: 88 characters (matching black formatter)
- **ignore**: Disabled checks
  - E203: Whitespace before ':' (conflicts with black)
  - E266: Too many leading '#' for block comment
  - E501: Line too long (black handles this)
  - W503: Line break before binary operator
- **select**: Enabled check categories (flake8-bugbear, flake8-comprehensions, etc.)
- **per-file-ignores**: File-specific exceptions
  - E402: Module level import not at top of file (common in `__init__.py`)
  - F401: Imported but unused (common in public API files)
  - T201: Print statement found

**Sources:** [setup.cfg:26-35]()

### isort Configuration

The isort configuration in [setup.cfg:23-24]():

```ini
[isort]
profile = black
```

This configures isort to be compatible with black formatting, ensuring imports are sorted in a way that black won't reformat.

**Sources:** [setup.cfg:23-24]()

### Coverage Configuration

The coverage configuration in [setup.cfg:37-71]() controls which code is measured and reported:

```ini
[coverage:run]
source =
    # modin sources
    modin/*
omit =
    # These are not covered by any test because it is an experimental API
    modin/sql/*
    modin/experimental/sql*
    # This is not used yet
    modin/pandas/index/*
    # Skip tests
    modin/tests/*
    # Plotting is not tested
    modin/pandas/plotting.py
    # Skip CLI part
    modin/__main__.py
    # Skip third-party stuff
    modin/_version.py
parallel = True
relative_files = true

[coverage:report]
exclude_lines =
    # Have to re-enable the standard pragma
    pragma: no cover
    # Don't complain if tests don't hit defensive assertion code:
    raise AssertionError
    raise NotImplementedError
    raise ImportError
    assert
    pass
```

**Key settings:**
- **source**: Measure coverage for `modin/*`
- **omit**: Exclude from coverage
  - Experimental SQL API
  - Unused index implementation
  - Test files themselves
  - Plotting module (not tested)
  - CLI module
  - Auto-generated version file
- **parallel**: Enable parallel coverage data collection (required for pytest-xdist)
- **relative_files**: Use relative file paths (recommended by Codecov for multi-OS testing)
- **exclude_lines**: Don't count as uncovered
  - Defensive assertions
  - Abstract method stubs
  - Pass statements

**Sources:** [setup.cfg:37-71]()

---

## Package Configuration in setup.py

### Setup Function Structure

The [setup.py:42-71]() file defines the package metadata and installation configuration:

```python
setup(
    name="modin",
    version=versioneer.get_version(),
    cmdclass=cmdclass,
    description="Modin: Make your pandas code run faster by changing one line of code.",
    packages=find_packages(exclude=["scripts", "scripts.*"]),
    include_package_data=True,
    license="Apache 2",
    url="https://github.com/modin-project/modin",
    long_description=long_description,
    long_description_content_type="text/markdown",
    install_requires=[
        "pandas>=2.2,<2.4",
        "packaging>=21.0",
        "numpy>=1.22.4",
        "fsspec>=2022.11.0",
        "psutil>=5.8.0",
        "typing-extensions",
    ],
    extras_require={
        "dask": dask_deps,
        "ray": ray_deps,
        "mpi": mpi_deps,
        "consortium-standard": consortium_standard_deps,
        "spreadsheet": spreadsheet_deps,
        "all": all_deps,
    },
    python_requires=">=3.9",
)
```

**Key configuration:**
- **packages**: Auto-discover packages, excluding `scripts/`
- **include_package_data**: Include files specified in MANIFEST.in
- **install_requires**: Core dependencies always installed
- **extras_require**: Optional dependency groups installable via `pip install modin[extra]`
- **python_requires**: Minimum Python 3.9

**Sources:** [setup.py:42-71]()

### Auto-Import PTH File

Modin includes a special `.pth` file for auto-importing pandas before Ray initialization. The custom build commands in [setup.py:26-40]() ensure this file is included in distributions:

```python
extra_files = ["modin-autoimport-pandas.pth"]

class AddPthFileBuild(cmdclass["build_py"]):
    def _get_data_files(self):
        return (super()._get_data_files() or []) + [
            (".", ".", self.build_lib, extra_files)
        ]

class AddPthFileSDist(cmdclass["sdist"]):
    def make_distribution(self):
        self.filelist.extend(extra_files)
        return super().make_distribution()
```

This addresses the "import pandas before Ray init" issue mentioned in the comment ([setup.py:20-21]()).

**Sources:** [setup.py:19-40]()

---

## Development Workflow Tools Summary

### Tool Usage Reference

| Tool | Configuration | Command Example | Purpose |
|------|--------------|-----------------|---------|
| **pytest** | [setup.cfg:14-21]() | `pytest modin/tests/` | Run test suite |
| **pytest-xdist** | Via pytest | `pytest -n auto` | Parallel test execution |
| **coverage** | [setup.cfg:37-71]() | `coverage report` | Measure code coverage |
| **black** | Max line 88 | `black modin/` | Format code |
| **isort** | [setup.cfg:23-24]() | `isort --check modin/` | Sort imports |
| **flake8** | [setup.cfg:26-35]() | `flake8 modin/` | Lint code |
| **mypy** | CLI only | `mypy modin/` | Type checking |
| **versioneer** | [setup.cfg:6-12]() | Automatic | Version from git tags |

**Sources:** [setup.cfg:1-71]()

### Example Development Workflow

1. **Setup environment:**
   ```bash
   conda env create -f environment-dev.yml
   conda activate modin
   pip install -e .
   ```

2. **Make changes to code**

3. **Format code:**
   ```bash
   black modin/
   isort modin/
   ```

4. **Run linters:**
   ```bash
   flake8 modin/
   mypy modin/
   ```

5. **Run tests:**
   ```bash
   pytest modin/tests/ -n auto
   ```

6. **Check coverage:**
   ```bash
   coverage report
   ```

This workflow ensures code quality matches CI requirements. For more details on the testing infrastructure, see [Testing Infrastructure](#8.2). For CI/CD automation details, see [CI/CD Workflows](#8.3).

**Sources:** [setup.cfg:14-71](), [environment-dev.yml:1-75]()

---

# Page: Testing Infrastructure

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/mamba-env/action.yml](.github/actions/mamba-env/action.yml)
- [.github/actions/python-only/action.yml](.github/actions/python-only/action.yml)
- [.github/actions/upload-coverage/action.yml](.github/actions/upload-coverage/action.yml)
- [.github/workflows/ci-notebooks.yml](.github/workflows/ci-notebooks.yml)
- [.github/workflows/ci-required.yml](.github/workflows/ci-required.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/fuzzydata-test.yml](.github/workflows/fuzzydata-test.yml)
- [.github/workflows/publish-to-pypi.yml](.github/workflows/publish-to-pypi.yml)
- [docs/release_notes/release_notes-0.14.0.rst](docs/release_notes/release_notes-0.14.0.rst)
- [modin/core/dataframe/algebra/binary.py](modin/core/dataframe/algebra/binary.py)
- [modin/core/storage_formats/pandas/aggregations.py](modin/core/storage_formats/pandas/aggregations.py)
- [modin/core/storage_formats/pandas/merge.py](modin/core/storage_formats/pandas/merge.py)
- [modin/core/storage_formats/pandas/native_query_compiler.py](modin/core/storage_formats/pandas/native_query_compiler.py)
- [modin/tests/core/storage_formats/pandas/test_internals.py](modin/tests/core/storage_formats/pandas/test_internals.py)
- [modin/tests/pandas/dataframe/test_binary.py](modin/tests/pandas/dataframe/test_binary.py)
- [modin/tests/pandas/dataframe/test_default.py](modin/tests/pandas/dataframe/test_default.py)
- [modin/tests/pandas/dataframe/test_indexing.py](modin/tests/pandas/dataframe/test_indexing.py)
- [modin/tests/pandas/dataframe/test_join_sort.py](modin/tests/pandas/dataframe/test_join_sort.py)
- [modin/tests/pandas/dataframe/test_map_metadata.py](modin/tests/pandas/dataframe/test_map_metadata.py)
- [modin/tests/pandas/native_df_interoperability/test_indexing.py](modin/tests/pandas/native_df_interoperability/test_indexing.py)
- [modin/tests/pandas/test_series.py](modin/tests/pandas/test_series.py)

</details>



This page describes Modin's testing framework and Continuous Integration/Continuous Deployment (CI/CD) infrastructure. It covers the organization of tests, how tests are executed across different environments, how the CI/CD pipeline works, and how to run tests locally.

## Testing System

Modin has a comprehensive testing system that ensures code quality and functionality across multiple operating systems, Python versions, and execution engines.

### Test Organization

Tests in Modin are primarily located in the `modin/tests/` directory and are organized by component and functionality.

```mermaid
graph TD
    Tests["modin/tests/"] --> Core["Core Tests"]
    Tests --> Pandas["Pandas Tests"]
    Tests --> Numpy["NumPy Tests"]
    Tests --> Experimental["Experimental Tests"]
    Tests --> Interchange["Interchange Tests"]
    
    Core --> CoreStorage["Storage Format Tests"]
    Core --> CoreExecution["Execution Engine Tests"]
    Core --> CoreIO["I/O Tests"]
    
    Pandas --> PandasDataframe["DataFrame Tests"]
    Pandas --> PandasSeries["Series Tests"]
    Pandas --> PandasIO["I/O Tests"]
    Pandas --> PandasGroupby["GroupBy Tests"]
    Pandas --> PandasIntegrations["Integrations Tests"]
    
    Experimental --> ExpXGBoost["XGBoost Tests"]
    Experimental --> ExpFuzzydata["Fuzzydata Tests"]
    Experimental --> ExpSpreadsheet["Spreadsheet Tests"]
    
    Benchmarks["asv_bench/"] --> ASVBenchmarks["Benchmarks"]
    ASVBenchmarks --> ASVIO["I/O Benchmarks"]
    ASVBenchmarks --> ASVScalability["Scalability Benchmarks"]
```

Sources: [.github/workflows/ci.yml:89-93](), [.github/workflows/ci.yml:146-161](), [.github/workflows/ci.yml:193-197]()

### Test Types

Modin includes several types of tests:

1. **Unit Tests**: Test individual components in isolation
2. **Integration Tests**: Test how components work together
3. **API Tests**: Verify API compatibility with pandas
4. **Benchmarking Tests**: Measure performance using ASV (Airspeed Velocity)
5. **Notebook Tests**: Ensure Jupyter notebooks run correctly
6. **Fuzzy Data Tests**: Test with dynamically generated data

Sources: [.github/workflows/ci.yml:90-94](), [.github/workflows/ci-notebooks.yml:19-80](), [.github/workflows/fuzzydata-test.yml:26-52]()

### Test Execution

Tests in Modin are executed using pytest and can be run with different execution engines:

| Execution Engine | Description |
|------------------|-------------|
| Ray              | Tests with Ray as the distributed execution backend |
| Dask             | Tests with Dask as the distributed execution backend |
| Unidist          | Tests with Unidist (with different backends like MPI) |
| Python           | Tests with the Python (non-distributed) execution engine |
| Native           | Tests with the Native storage format |

Tests are also categorized into groups to facilitate parallel execution in the CI pipeline.

Sources: [.github/workflows/ci.yml:171-172](), [.github/workflows/ci.yml:302-303](), [.github/workflows/ci.yml:375-376]()

## Continuous Integration (CI)

Modin uses GitHub Actions for its CI pipeline, running tests on every pull request and push to ensure code quality.

### CI Workflow Architecture

```mermaid
graph TD
    PR["Pull Request"] --> PythonFilter["Python Version Filter"]
    PythonFilter --> CodeQuality["Code Quality Checks"]
    PythonFilter --> TestJobs["Test Jobs"]
    
    CodeQuality --> LintMypy["Mypy Type Checking"]
    CodeQuality --> LintFlake8["Flake8 Linting"]
    CodeQuality --> LintBlack["Black Formatting"]
    CodeQuality --> LintPydocstyle["Pydocstyle Checks"]
    
    TestJobs --> TestAPINoEngine["API & No-Engine Tests"]
    TestJobs --> TestCleanInstall["Clean Installation Tests"]
    TestJobs --> TestInternals["Internal Component Tests"]
    TestJobs --> TestExecution["Execution Engine Tests"]
    TestJobs --> TestExperimental["Experimental Feature Tests"]
    TestJobs --> TestNotebooks["Jupyter Notebook Tests"]
    TestJobs --> TestFuzzydata["Fuzzy Data Tests"]
    
    TestExecution --> ExecutionFilter["Execution Filter"]
    ExecutionFilter --> TestMatrix["Test Matrix"]
    
    TestMatrix --> OS["Operating Systems:
    - Ubuntu
    - Windows"]
    TestMatrix --> PythonVer["Python Versions:
    - 3.9
    - 3.10
    - 3.11"]
    TestMatrix --> Engine["Execution Engines:
    - Ray
    - Dask
    - Unidist
    - Python
    - Native"]
    TestMatrix --> Group["Test Groups:
    - Group 1
    - Group 2
    - Group 3
    - Group 4"]
    
    TestJobs --> MergeCoverage["Merge Coverage"]
    MergeCoverage --> UploadCoverage["Upload Coverage to Codecov"]
```

Sources: [.github/workflows/ci.yml:31-47](), [.github/workflows/ci.yml:49-76](), [.github/workflows/ci.yml:255-290](), [.github/workflows/ci.yml:365-376]()

### Key CI Workflows

1. **Main CI Pipeline** (`ci.yml`): Runs tests across different environments and execution engines

2. **Notebook Tests** (`ci-notebooks.yml`): Tests Jupyter notebooks with different execution backends

3. **Fuzzy Data Tests** (`fuzzydata-test.yml`): Uses dynamically generated data to test robustness

4. **Required Checks** (`ci-required.yml`): Required checks that must pass for all PRs:
   - PR title format validation
   - Documentation building
   - Code style and documentation checks

5. **Code Quality** (`codeql.yml`): Security and code quality scanning

Sources: [.github/workflows/ci.yml:1-825](), [.github/workflows/ci-notebooks.yml:1-80](), [.github/workflows/fuzzydata-test.yml:1-52](), [.github/workflows/ci-required.yml:1-95](), [.github/workflows/codeql.yml:1-48]()

### Test Matrix

Tests are run across multiple dimensions to ensure comprehensive coverage:

| Dimension | Options |
|-----------|---------|
| Operating System | Ubuntu, Windows |
| Python Version | 3.9, 3.10, 3.11 (selected based on schedule) |
| Execution Engine | Ray, Dask, Unidist, Python, Native |
| Test Group | Group 1, Group 2, Group 3, Group 4 |

The CI system intelligently filters which tests to run based on the files changed in the PR. For example, changes to Ray-specific code will only trigger Ray-related tests.

Sources: [.github/workflows/ci.yml:32-47](), [.github/workflows/ci.yml:255-266](), [.github/workflows/ci.yml:367-393]()

### Code Quality Checks

Several code quality tools are used to maintain high standards:

| Tool | Purpose | Configuration |
|------|---------|--------------|
| Flake8 | Syntax and style checking | Including plugins for print statement detection and implicit concatenation |
| Mypy | Static type checking | Configured in `mypy.ini` |
| Black | Code formatting | Ensures consistent style |
| Isort | Import sorting | Organizes imports properly |
| Pydocstyle | Documentation style checking | Validates docstring format |

Sources: [.github/workflows/ci-required.yml:38-95](), [.github/workflows/ci.yml:49-75]()

### Coverage Reporting

Code coverage is tracked and reported to Codecov:

1. Coverage data is collected during test runs using pytest-cov
2. Coverage artifacts from different jobs are uploaded
3. Artifacts are merged in a dedicated job
4. Combined coverage data is uploaded to Codecov

Sources: [.github/actions/upload-coverage/action.yml:1-19](), [.github/workflows/ci.yml:784-824]()

## Continuous Deployment (CD)

### Release Process

The release process involves:

1. Creating and pushing a tag for the release
2. Automated build and publication to PyPI

Sources: [.github/workflows/publish-to-pypi.yml:1-46]()

### PyPI Publication

Modin packages are published to PyPI automatically through GitHub Actions:

```mermaid
graph TD
    TagPush["Tag Push or Schedule"] --> CheckoutCode["Checkout Code"]
    CheckoutCode --> BuildWheel["Build Python Wheel"]
    BuildWheel --> PublishPyPI["Publish to PyPI"]
```

The publication workflow is triggered when:
- A new tag is pushed
- On a weekly schedule (Wednesday at 00:42 UTC)
- Manually through workflow dispatch

Sources: [.github/workflows/publish-to-pypi.yml:3-8](), [.github/workflows/publish-to-pypi.yml:21-45]()

## Running Tests Locally

To run Modin tests locally:

1. Install development dependencies:
   ```bash
   pip install -r requirements-dev.txt
   ```

2. Run tests using pytest:
   ```bash
   python -m pytest modin/tests/
   ```

3. To run tests for a specific execution engine:
   ```bash
   MODIN_ENGINE=ray python -m pytest modin/tests/
   ```

4. To run a specific test group:
   ```bash
   python -m pytest modin/tests/pandas/test_dataframe.py
   ```

5. To run tests in parallel (speeds up execution):
   ```bash
   python -m pytest -n 4 modin/tests/
   ```

Sources: [.github/workflows/ci.yml:193-197](), [.github/workflows/ci.yml:484-506]()

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/mamba-env/action.yml](.github/actions/mamba-env/action.yml)
- [.github/actions/python-only/action.yml](.github/actions/python-only/action.yml)
- [.github/actions/upload-coverage/action.yml](.github/actions/upload-coverage/action.yml)
- [.github/workflows/ci-notebooks.yml](.github/workflows/ci-notebooks.yml)
- [.github/workflows/ci-required.yml](.github/workflows/ci-required.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/fuzzydata-test.yml](.github/workflows/fuzzydata-test.yml)
- [.github/workflows/publish-to-pypi.yml](.github/workflows/publish-to-pypi.yml)
- [docs/release_notes/release_notes-0.14.0.rst](docs/release_notes/release_notes-0.14.0.rst)

</details>



This document describes Modin's continuous integration and continuous deployment (CI/CD) infrastructure built on GitHub Actions. The CI/CD system ensures code quality through automated testing across multiple configurations, maintains documentation standards, and handles release processes. For information about the testing framework and test utilities themselves, see [Testing Infrastructure](#8.2). For setting up a development environment, see [Development Environment Setup](#8.1).

## Overview

Modin's CI/CD infrastructure consists of multiple GitHub Actions workflows that execute on pull requests, pushes to main, and scheduled intervals. The system is designed to:

- Run comprehensive tests across multiple operating systems, Python versions, and execution engines
- Minimize CI time through intelligent filtering and parallelization
- Enforce code quality standards (linting, type checking, formatting)
- Collect and aggregate test coverage
- Automate release publishing to PyPI
- Validate documentation builds and notebooks

The primary workflow is `ci.yml`, which manages a complex test matrix and orchestrates test execution across different configurations.

**Sources:** [.github/workflows/ci.yml:1-31]()

## Workflow Structure

### Main CI Workflow (`ci.yml`)

The main CI workflow is triggered by pull requests, pushes, and scheduled runs (Wednesdays and Thursdays at 2:30 AM UTC). It uses concurrency control to cancel outdated jobs in the same branch.

```mermaid
graph TB
    subgraph Triggers
        PR[Pull Request]
        PUSH[Push]
        SCHED_WED["Schedule (Wed 2:30 AM)"]
        SCHED_THU["Schedule (Thu 2:30 AM)"]
    end
    
    subgraph "Filter Jobs"
        PY_FILTER["python-filter<br/>Select Python version"]
        EXEC_FILTER["execution-filter<br/>Determine engines to test"]
    end
    
    subgraph "Quality Checks"
        LINT_MYPY["lint-mypy<br/>Type checking"]
        LINT_FLAKE["lint-flake8<br/>Style checking"]
        TEST_API["test-api-and-no-engine<br/>API tests"]
    end
    
    subgraph "Installation & Basic Tests"
        CLEAN["test-clean-install<br/>ubuntu/windows"]
        INTERNALS["test-internals<br/>Core component tests"]
        DEFAULTS["test-defaults<br/>BaseOnPython execution"]
        BENCHMARKS["test-asv-benchmarks<br/>Benchmark validation"]
    end
    
    subgraph "Full Test Matrix"
        UNIDIST["test-all-unidist<br/>Full Unidist tests"]
        ALL["test-all<br/>OS × Python × Engine × Groups"]
        SANITY["test-sanity<br/>Subset for filtered engines"]
    end
    
    subgraph "Specialized Tests"
        EXPERIMENTAL["test-experimental<br/>Experimental features"]
        SPREADSHEET["test-spreadsheet<br/>Spreadsheet API"]
        NATIVE["test-native-dataframe-interoperability<br/>Native DF tests"]
    end
    
    subgraph "Coverage & Reporting"
        MERGE["merge-coverage-artifacts<br/>Combine coverage files"]
        UPLOAD["upload-coverage<br/>Upload to Codecov"]
    end
    
    PR --> PY_FILTER
    PUSH --> PY_FILTER
    SCHED_WED --> PY_FILTER
    SCHED_THU --> PY_FILTER
    
    PY_FILTER --> LINT_MYPY
    PY_FILTER --> LINT_FLAKE
    PY_FILTER --> TEST_API
    
    LINT_FLAKE --> EXEC_FILTER
    LINT_FLAKE --> CLEAN
    LINT_FLAKE --> INTERNALS
    LINT_FLAKE --> DEFAULTS
    LINT_FLAKE --> BENCHMARKS
    
    EXEC_FILTER --> UNIDIST
    EXEC_FILTER --> ALL
    EXEC_FILTER --> SANITY
    
    LINT_FLAKE --> EXPERIMENTAL
    LINT_FLAKE --> SPREADSHEET
    LINT_FLAKE --> NATIVE
    
    TEST_API --> MERGE
    INTERNALS --> MERGE
    DEFAULTS --> MERGE
    UNIDIST --> MERGE
    ALL --> MERGE
    SANITY --> MERGE
    EXPERIMENTAL --> MERGE
    NATIVE --> MERGE
    
    MERGE --> UPLOAD
```

**Sources:** [.github/workflows/ci.yml:1-47](), [.github/workflows/ci.yml:259-368](), [.github/workflows/ci.yml:788-829]()

### Python Version Selection

The `python-filter` job selects which Python version to use based on the event trigger. Regular PR/push events use Python 3.9, while scheduled runs alternate between 3.10 (Wednesday) and 3.11 (Thursday).

```mermaid
graph LR
    TRIGGER{Event Type}
    TRIGGER -->|"schedule == Wed"| PY310["Python 3.10"]
    TRIGGER -->|"schedule == Thu"| PY311["Python 3.11"]
    TRIGGER -->|"PR or push"| PY39["Python 3.9"]
```

**Sources:** [.github/workflows/ci.yml:32-47]()

## Execution Filtering System

The `execution-filter` job implements intelligent test selection by analyzing which files changed in a pull request. This significantly reduces CI time by running full tests only for affected engines.

### Path-Based Engine Detection

The filter uses the `dorny/paths-filter` action to detect changes in engine-specific directories:

| Filter | Paths Monitored | Purpose |
|--------|----------------|---------|
| `shared` | `modin/core/execution/dispatching/**` | Common execution code |
| `ray` | `shared` + `modin/core/execution/ray/**` | Ray engine code |
| `dask` | `shared` + `modin/core/execution/dask/**` | Dask engine code |
| `unidist` | `shared` + `modin/core/execution/unidist/**` | Unidist engine code |
| `experimental` | `modin/experimental/**` | Experimental features |

**Sources:** [.github/workflows/ci.yml:259-294]()

### Engine Selection Logic

The filter outputs:
- Boolean flags (`ray`, `dask`, `unidist`) indicating whether each engine needs full testing
- `engines` array containing engines to test fully (always includes `python` and `native`, plus conditional `ray`/`dask`)
- `experimental` flag for experimental feature tests

```mermaid
graph TB
    CHANGED["Changed Files"]
    
    subgraph "Detection Logic"
        CHECK_RAY["Check ray/<br/>or dispatching/"]
        CHECK_DASK["Check dask/<br/>or dispatching/"]
        CHECK_UNIDIST["Check unidist/<br/>or dispatching/"]
        CHECK_EXP["Check experimental/"]
    end
    
    subgraph "Test Strategy"
        FULL_RAY["Full Ray tests<br/>test-all"]
        FULL_DASK["Full Dask tests<br/>test-all"]
        FULL_UNIDIST["Full Unidist tests<br/>test-all-unidist"]
        SANITY_RAY["Sanity Ray tests<br/>test-sanity"]
        SANITY_DASK["Sanity Dask tests<br/>test-sanity"]
        SANITY_UNIDIST["Sanity Unidist tests<br/>test-sanity"]
    end
    
    CHANGED --> CHECK_RAY
    CHANGED --> CHECK_DASK
    CHANGED --> CHECK_UNIDIST
    CHANGED --> CHECK_EXP
    
    CHECK_RAY -->|"Changed"| FULL_RAY
    CHECK_RAY -->|"Not changed"| SANITY_RAY
    
    CHECK_DASK -->|"Changed"| FULL_DASK
    CHECK_DASK -->|"Not changed"| SANITY_DASK
    
    CHECK_UNIDIST -->|"Changed"| FULL_UNIDIST
    CHECK_UNIDIST -->|"Not changed"| SANITY_UNIDIST
```

**Sources:** [.github/workflows/ci.yml:271-294]()

## Test Matrix Architecture

### Main Test Matrix (`test-all`)

The `test-all` job implements a multi-dimensional matrix strategy that tests across:

- **Operating Systems**: `ubuntu`, `windows`
- **Python Versions**: From `python-filter` output
- **Engines**: Filtered by `execution-filter` (push events test all engines)
- **Test Groups**: `group_1`, `group_2`, `group_3`, `group_4`

**Matrix Exclusions**: Python and native engines only use `group_1` (all tests run in one job), while ray and dask use all four groups for parallelization.

```mermaid
graph TB
    subgraph "Matrix Dimensions"
        OS["OS<br/>ubuntu, windows"]
        ENGINE["Engine<br/>python, ray, dask, native"]
        GROUP["Test Group<br/>group_1, group_2, group_3, group_4"]
    end
    
    subgraph "Job Generation"
        MATRIX["Matrix Strategy"]
        EXCLUDE["Exclusions<br/>python/native: groups 2-4"]
    end
    
    subgraph "Job Instances"
        J1["ubuntu-ray-group_1"]
        J2["ubuntu-ray-group_2"]
        J3["ubuntu-ray-group_3"]
        J4["ubuntu-ray-group_4"]
        J5["ubuntu-dask-group_1"]
        J6["windows-python-group_1"]
        MORE["... more combinations"]
    end
    
    OS --> MATRIX
    ENGINE --> MATRIX
    GROUP --> MATRIX
    
    MATRIX --> EXCLUDE
    
    EXCLUDE --> J1
    EXCLUDE --> J2
    EXCLUDE --> J3
    EXCLUDE --> J4
    EXCLUDE --> J5
    EXCLUDE --> J6
    EXCLUDE --> MORE
```

**Sources:** [.github/workflows/ci.yml:369-398]()

### Test Group Distribution

The test suite is divided into four groups for parallel execution. Each group contains specific test modules to balance execution time:

| Group | Tests Included | Execution Condition |
|-------|----------------|---------------------|
| `group_1` | Dataframe tests, default categories | All engines or `test_task == group_1` |
| `group_2` | Aggregation, join, map operations | Ray/Dask only or `test_task == group_2` |
| `group_3` | Indexing, iteration, sort tests | Ray/Dask only or `test_task == group_3` |
| `group_4` | I/O, groupby, interchange tests | Ray/Dask only or `test_task == group_4` |

Test groups are implemented using composite actions at [.github/actions/run-core-tests/group_1]() through [group_4]().

**Sources:** [.github/workflows/ci.yml:488-515]()

### Parallel Execution Configuration

The workflow uses `pytest-xdist` for parallelization with the `-n` flag. Windows with Ray engine uses `-n 1` due to worker process issues, while other configurations use `-n 2`.

**Sources:** [.github/workflows/ci.yml:490-511]()

## Environment Setup

### Mamba Environment Action

The reusable action `mamba-env` sets up the Conda environment using Miniforge and Mamba:

```mermaid
graph LR
    INPUT["Inputs<br/>python-version<br/>environment-file<br/>activate-environment"]
    
    subgraph "Setup Steps"
        CACHE["Cache conda packages<br/>Key: OS + week + env file hash"]
        MINICONDA["setup-miniconda<br/>Miniforge3 + mamba"]
        INSTALL["pip install .<br/>Install Modin"]
        LIST["conda list<br/>Display packages"]
    end
    
    OUTPUT["Environment Ready"]
    
    INPUT --> CACHE
    CACHE --> MINICONDA
    MINICONDA --> INSTALL
    INSTALL --> LIST
    LIST --> OUTPUT
```

The cache key includes the current week (`$(/bin/date -u '+%Y.w%W')`) to periodically refresh dependencies even when the environment file doesn't change.

**Sources:** [.github/actions/mamba-env/action.yml:1-49]()

### Python-Only Action

For jobs that don't require the full environment (linting, documentation), the `python-only` action installs just Python with pip caching:

**Sources:** [.github/actions/python-only/action.yml:1-16]()

## Sanity Test Strategy

The `test-sanity` job runs a subset of tests for engines not fully tested by `test-all`. This provides quick verification without the full test suite overhead.

### Sanity Job Conditions

The job runs on pull requests when at least one of these conditions is true:
- `needs.execution-filter.outputs.ray != 'true'` (Ray not fully tested)
- `needs.execution-filter.outputs.dask != 'true'` (Dask not fully tested)
- `needs.execution-filter.outputs.unidist != 'true'` (Unidist not fully tested)

The matrix excludes engines that are already fully tested.

**Sources:** [.github/workflows/ci.yml:552-589]()

### Sanity Test Selection

Sanity tests include:
- Benchmark mode tests
- Partition API tests
- Selected DataFrame tests (binary, default, iter, reduce, udf, window, pickle)
- Series tests (with `exclude_in_sanity` marker for non-Ray)
- Rolling, expanding, reshape, concat tests
- NumPy API tests
- I/O tests (excluding `exclude_in_sanity` marker)
- Interchange protocol tests

```mermaid
graph TB
    FILTER["execution-filter<br/>Determines engines"]
    
    subgraph "Sanity Tests"
        BENCH["test_benchmark_mode.py"]
        PART["test_partition_api.py"]
        DF["Selected DataFrame tests<br/>binary, default, iter, reduce, udf, window, pickle"]
        SERIES["test_series.py<br/>(exclude_in_sanity for non-Ray)"]
        ROLL["Rolling/expanding/reshape/concat"]
        NUMPY["NumPy tests"]
        IO["I/O tests<br/>(exclude_in_sanity)"]
        INTER["Interchange protocol"]
    end
    
    RESULT["Quick validation<br/>without full suite"]
    
    FILTER --> BENCH
    FILTER --> PART
    FILTER --> DF
    FILTER --> SERIES
    FILTER --> ROLL
    FILTER --> NUMPY
    FILTER --> IO
    FILTER --> INTER
    
    BENCH --> RESULT
    PART --> RESULT
    DF --> RESULT
    SERIES --> RESULT
    ROLL --> RESULT
    NUMPY --> RESULT
    IO --> RESULT
    INTER --> RESULT
```

**Sources:** [.github/workflows/ci.yml:644-704]()

## Required Checks Workflow (`ci-required.yml`)

This workflow runs mandatory checks that must pass for every pull request:

### PR Title Validation

Uses `Slashgear/action-check-pr-title` to enforce the format: `^(?:FEAT|DOCS|FIX|REFACTOR|TEST|PERF)-#\d+:`

Valid prefixes:
- `FEAT` - New features
- `DOCS` - Documentation changes
- `FIX` - Bug fixes
- `REFACTOR` - Code refactoring
- `TEST` - Test changes
- `PERF` - Performance improvements

**Sources:** [.github/workflows/ci-required.yml:13-20]()

### Documentation Build

Validates that documentation builds successfully using Sphinx:

```bash
cd docs && sphinx-build -T -E -W -b html . build
```

Flags:
- `-T` - Show full traceback on exception
- `-E` - Don't use cached environment
- `-W` - Turn warnings into errors
- `-b html` - Build HTML output

**Sources:** [.github/workflows/ci-required.yml:22-36]()

### Linting Checks

#### Pydocstyle

Runs `doc_checker.py` on various modules to validate docstring compliance with NumPy style guide:

**Sources:** [.github/workflows/ci-required.yml:38-94]()

#### Black and Isort

Validates code formatting:
- `black --check --diff` - Verify Black formatting
- `isort . --check-only` - Verify import sorting

**Sources:** [.github/workflows/ci-required.yml:96-106]()

## Specialized Workflows

### Notebook Testing (`ci-notebooks.yml`)

Tests tutorial notebooks across different executions:

```mermaid
graph TB
    TRIGGER["PR with notebook changes"]
    
    subgraph "Execution Matrix"
        EXEC1["pandas_on_ray"]
        EXEC2["pandas_on_dask"]
        EXEC3["pandas_on_unidist"]
    end
    
    subgraph "Test Steps"
        CACHE["Cache datasets<br/>taxi.csv"]
        DEPS["Install dependencies"]
        KERNEL["Setup kernel<br/>(unidist only)"]
        LINT["Black/flake8 validation"]
        RUN["pytest notebooks"]
    end
    
    TRIGGER --> EXEC1
    TRIGGER --> EXEC2
    TRIGGER --> EXEC3
    
    EXEC1 --> CACHE
    EXEC2 --> CACHE
    EXEC3 --> CACHE
    
    CACHE --> DEPS
    DEPS --> KERNEL
    KERNEL --> LINT
    LINT --> RUN
```

For `pandas_on_unidist`, the workflow uses `requirements/env_unidist_linux.yml` and sets up a custom Jupyter kernel for MPI execution.

**Sources:** [.github/workflows/ci-notebooks.yml:1-80]()

### Fuzzy Data Testing (`fuzzydata-test.yml`)

Runs tests with randomized/fuzzy data to catch edge cases:

**Sources:** [.github/workflows/fuzzydata-test.yml:1-52]()

### CodeQL Security Analysis (`codeql.yml`)

Performs static security analysis:
- Runs on pushes to main and pull requests
- Uses `github/codeql-action` with `security-and-quality` queries
- Analyzes Python code for vulnerabilities

**Sources:** [.github/workflows/codeql.yml:1-48]()

## Coverage Collection and Reporting

### Coverage Upload Action

Each test job uploads its coverage data with a unique UUID:

```mermaid
graph LR
    TEST["Test Job<br/>Generates .coverage"]
    UUID["Generate UUID<br/>python uuid.uuid4()"]
    RENAME["Rename file<br/>.coverage.$UUID"]
    UPLOAD["Upload artifact<br/>coverage-data-$UUID"]
    
    TEST --> UUID
    UUID --> RENAME
    RENAME --> UPLOAD
```

**Sources:** [.github/actions/upload-coverage/action.yml:1-19]()

### Coverage Merging and Upload

The coverage workflow has two stages:

#### Merge Stage (`merge-coverage-artifacts`)

Runs after all test jobs (using `needs` and `if: always()`) to merge coverage artifacts:

```bash
actions/upload-artifact/merge@v4
  name: coverage-data
  pattern: coverage-data-*
  delete-merged: true
```

**Sources:** [.github/workflows/ci.yml:788-803]()

#### Upload Stage (`upload-coverage`)

Combines coverage files and uploads to Codecov:

```bash
python -m coverage combine
python -m coverage xml
codecov/codecov-action@v4
```

The `fail_ci_if_error` flag is only set for push events, not pull requests.

**Sources:** [.github/workflows/ci.yml:804-829]()

## Release Process

### PyPI Publishing Workflow (`publish-to-pypi.yml`)

Triggered by:
- Push of git tags
- Schedule (Wednesdays at 00:42)
- Manual `workflow_dispatch`

```mermaid
graph TB
    subgraph "Triggers"
        TAG["Push tag"]
        SCHED["Schedule<br/>Wed 00:42"]
        MANUAL["workflow_dispatch"]
    end
    
    subgraph "Build Steps"
        CHECKOUT["Checkout code<br/>fetch tags"]
        TAG_CHECK["Checkout latest tag<br/>(for push events)"]
        PYTHON["Setup Python 3.9"]
        TOOLS["Install build tools<br/>build, wheel"]
        BUILD["Build wheel + sdist<br/>python3 setup.py"]
        ARTIFACT["Upload artifact"]
    end
    
    PUBLISH["Publish to PyPI<br/>pypa/gh-action-pypi-publish<br/>(push events only)"]
    
    TAG --> CHECKOUT
    SCHED --> CHECKOUT
    MANUAL --> CHECKOUT
    
    CHECKOUT --> TAG_CHECK
    TAG_CHECK --> PYTHON
    PYTHON --> TOOLS
    TOOLS --> BUILD
    BUILD --> ARTIFACT
    ARTIFACT --> PUBLISH
```

The workflow uses trusted publishing with OIDC tokens (`id-token: write` permission) for secure PyPI authentication.

**Sources:** [.github/workflows/publish-to-pypi.yml:1-46]()

## Service Dependencies

Several jobs require external services configured via GitHub Actions services:

### Moto S3 Mock Server

Many tests use a local S3-compatible server for testing file I/O:

```yaml
services:
  moto:
    image: motoserver/moto:5.0.13
    ports:
      - 5000:5000
    env:
      AWS_ACCESS_KEY_ID: foobar_key
      AWS_SECRET_ACCESS_KEY: foobar_secret
```

**Sources:** [.github/workflows/ci.yml:410-419]()

### PostgreSQL Database

Ubuntu jobs set up PostgreSQL for SQL testing:

```bash
sudo docker run --name some-postgres \
  -e POSTGRES_USER=sa \
  -e POSTGRES_PASSWORD=Strong.Pwd-123 \
  -e POSTGRES_DB=postgres \
  -d -p 2345:5432 postgres
```

**Sources:** [.github/workflows/ci.yml:447-453]()

### SQL Server

Ubuntu jobs run a setup script to configure SQL Server:

```bash
chmod +x ./.github/workflows/sql_server/set_up_sql_server.sh
./.github/workflows/sql_server/set_up_sql_server.sh
```

**Sources:** [.github/workflows/ci.yml:523-526]()

## Environment Variables and Configuration

### Global Environment Variables

All workflows set:
- `MODIN_GITHUB_CI=true` - Indicates CI environment

### Job-Specific Variables

| Job | Variable | Purpose |
|-----|----------|---------|
| `test-all` | `MODIN_ENGINE` | Set to matrix engine (ray, dask, python, native) |
| `test-all` | `MODIN_STORAGE_FORMAT=Native` | For native engine |
| `test-all` | `MODIN_MEMORY=1000000000` | Limit Ray memory on Ubuntu |
| `test-all` | `MODIN_RAY_CLUSTER=True` | Use existing cluster on Windows |
| `test-all-unidist` | `UNIDIST_BACKEND=mpi` | Unidist backend selection |
| `test-sanity` | `PYTEST_COMMAND` | Engine-specific pytest command (mpiexec for unidist) |
| `test-experimental` | `MODIN_EXPERIMENTAL=True` | Enable experimental features |
| `test-defaults` | `MODIN_TEST_DATASET_SIZE=small` | Use small datasets |
| `test-asv-benchmarks` | `MODIN_MEMORY=1000000000` | Memory limit |

**Sources:** [.github/workflows/ci.yml:28-29](), [.github/workflows/ci.yml:402-429](), [.github/workflows/ci.yml:307-314](), [.github/workflows/ci.yml:594-609]()

## Optimization Strategies

### Path-Based Filtering

The workflow configuration specifies paths to monitor, avoiding unnecessary CI runs:

```yaml
paths:
  - .github/workflows/**
  - .github/actions/**
  - modin/**
  - requirements/**
  - scripts/**
  - environment-dev.yml
  - requirements-dev.txt
  - setup.cfg
  - setup.py
  - versioneer.py
```

**Sources:** [.github/workflows/ci.yml:3-18]()

### Concurrency Control

Workflows use concurrency groups to cancel outdated jobs:

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: ${{ startsWith(github.ref, 'refs/pull/') }}
```

This cancels old CI runs when new commits are pushed to a PR branch.

**Sources:** [.github/workflows/ci.yml:23-27]()

### Conditional Package Installation

XGBoost tests only install XGBoost when needed:

```yaml
- name: xgboost tests
  run: |
    mamba install "xgboost>=1.7.1,<2.0.0" scikit-learn -c conda-forge
    python -m pytest ...
  if: matrix.engine != 'native' && matrix.os != 'windows' && ...
```

**Sources:** [.github/workflows/ci.yml:465-474]()

### Retry Mechanism

Flaky tests (especially unidist to_csv tests) use `nick-fields/retry` action:

```yaml
- uses: nick-fields/retry@v3
  with:
    timeout_minutes: 15
    max_attempts: 3
    command: |
      mpiexec -n 1 ... python -m pytest modin/tests/pandas/test_io.py
```

**Sources:** [.github/workflows/ci.yml:350-358](), [.github/workflows/ci.yml:694-701]()

## Job Dependencies

The workflow uses `needs` to establish job dependencies and execution order:

```mermaid
graph TB
    PY_FILTER["python-filter"]
    LINT_FLAKE["lint-flake8"]
    LINT_MYPY["lint-mypy"]
    EXEC_FILTER["execution-filter"]
    
    CLEAN["test-clean-install"]
    INTERNALS["test-internals"]
    ALL["test-all"]
    SANITY["test-sanity"]
    EXPERIMENTAL["test-experimental"]
    
    MERGE["merge-coverage-artifacts"]
    UPLOAD["upload-coverage"]
    
    PY_FILTER --> LINT_MYPY
    PY_FILTER --> LINT_FLAKE
    
    LINT_FLAKE --> CLEAN
    LINT_FLAKE --> INTERNALS
    LINT_FLAKE --> EXEC_FILTER
    LINT_FLAKE --> EXPERIMENTAL
    
    EXEC_FILTER --> ALL
    EXEC_FILTER --> SANITY
    
    INTERNALS --> MERGE
    ALL --> MERGE
    SANITY --> MERGE
    EXPERIMENTAL --> MERGE
    
    MERGE --> UPLOAD
    PY_FILTER --> UPLOAD
```

**Sources:** [.github/workflows/ci.yml:49-51](), [.github/workflows/ci.yml:96-97](), [.github/workflows/ci.yml:789](), [.github/workflows/ci.yml:805]()