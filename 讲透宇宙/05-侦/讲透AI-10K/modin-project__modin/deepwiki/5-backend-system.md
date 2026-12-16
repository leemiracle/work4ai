<!-- source: DeepWiki mcp.deepwiki.com · repo modin-project/modin · page 5 Backend System · fetched 2026-11-19 -->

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

