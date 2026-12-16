<!-- source: DeepWiki mcp.deepwiki.com · repo dagster-io/dagster · page 2 Core Definitions System · fetched 2026-11-19 -->

# Core Definitions System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/examples/full-pipelines/datastage/defining-assets.md](docs/docs/examples/full-pipelines/datastage/defining-assets.md)
- [docs/docs/integrations/libraries/adbc.md](docs/docs/integrations/libraries/adbc.md)
- [docs/docs/migration/airflow-to-dagster/basic-migration.md](docs/docs/migration/airflow-to-dagster/basic-migration.md)
- [docs/docs/migration/airflow-to-dagster/index.md](docs/docs/migration/airflow-to-dagster/index.md)
- [docs/docs/migration/migrating-to-dagster.md](docs/docs/migration/migrating-to-dagster.md)
- [docs/docs/migration/prefect-to-dagster.md](docs/docs/migration/prefect-to-dagster.md)
- [docs/docs/migration/python-to-dagster.md](docs/docs/migration/python-to-dagster.md)
- [docs/docs/migration/upgrading.md](docs/docs/migration/upgrading.md)
- [docs/sphinx/sections/api/dagster/pipes.rst](docs/sphinx/sections/api/dagster/pipes.rst)
- [docs/static/images/integrations/adbc.svg](docs/static/images/integrations/adbc.svg)
- [docs/vercel.ts](docs/vercel.ts)
- [examples/docs_projects/project_mini/src/project_mini/defs/migrating_to_dagster/__init__.py](examples/docs_projects/project_mini/src/project_mini/defs/migrating_to_dagster/__init__.py)
- [examples/docs_projects/project_mini/src/project_mini/defs/migrating_to_dagster/airflow_migration.py](examples/docs_projects/project_mini/src/project_mini/defs/migrating_to_dagster/airflow_migration.py)
- [examples/docs_projects/project_mini/src/project_mini/defs/migrating_to_dagster/prefect_migration.py](examples/docs_projects/project_mini/src/project_mini/defs/migrating_to_dagster/prefect_migration.py)
- [examples/docs_projects/project_mini/src/project_mini/defs/migrating_to_dagster/python_script.py](examples/docs_projects/project_mini/src/project_mini/defs/migrating_to_dagster/python_script.py)
- [python_modules/dagster/dagster/__init__.py](python_modules/dagster/dagster/__init__.py)
- [python_modules/dagster/dagster/_core/definitions/decorators/repository_decorator.py](python_modules/dagster/dagster/_core/definitions/decorators/repository_decorator.py)
- [python_modules/dagster/dagster/_core/definitions/definitions_class.py](python_modules/dagster/dagster/_core/definitions/definitions_class.py)
- [python_modules/dagster/dagster/_core/definitions/repository_definition/repository_data.py](python_modules/dagster/dagster/_core/definitions/repository_definition/repository_data.py)
- [python_modules/dagster/dagster/_core/definitions/repository_definition/repository_data_builder.py](python_modules/dagster/dagster/_core/definitions/repository_definition/repository_data_builder.py)
- [python_modules/dagster/dagster/_core/definitions/repository_definition/repository_definition.py](python_modules/dagster/dagster/_core/definitions/repository_definition/repository_definition.py)
- [python_modules/dagster/dagster/components/__init__.py](python_modules/dagster/dagster/components/__init__.py)
- [python_modules/dagster/dagster_tests/core_tests/definitions_tests/test_definitions_object.py](python_modules/dagster/dagster_tests/core_tests/definitions_tests/test_definitions_object.py)
- [python_modules/dagster/dagster_tests/definitions_tests/test_definitions_class.py](python_modules/dagster/dagster_tests/definitions_tests/test_definitions_class.py)
- [python_modules/dagster/dagster_tests/definitions_tests/test_repository_definition.py](python_modules/dagster/dagster_tests/definitions_tests/test_repository_definition.py)

</details>



The Core Definitions System is the foundational layer that transforms user-defined Python code into executable data pipelines. It provides a decorator-based API (`@asset`, `@job`, `@op`) and a container class (`Definitions`) that organize assets, jobs, schedules, sensors, and resources into a unified structure.

For detailed asset functionality, see [Asset Definitions and Decorators](#2.2). For job and op specifics, see [Job and Op Definitions](#2.3). For resource management, see [Resources and I/O Managers](#2.4).

## Overview of Definition Flow

The system operates in three layers:

1.  **User API Layer**: Decorators and classes users write (`@asset`, `@job`, `Definitions`)
2.  **Internal Representation Layer**: Core definition objects (`AssetsDefinition`, `JobDefinition`, `RepositoryDefinition`)
3.  **Execution Layer**: Runtime objects that execute the defined pipelines

### High-Level Architecture

Title: **Core Definitions System Architecture**

```mermaid
graph TB
    subgraph "User_API_Layer"
        AssetDecorator["@asset decorator"]
        JobDecorator["@job decorator"]
        OpDecorator["@op decorator"]
        DefsClass["Definitions class"]
    end
    
    subgraph "Internal_Representation"
        AssetsDefinition["AssetsDefinition"]
        JobDefinition["JobDefinition"]
        OpDefinition["OpDefinition"]
        RepositoryDefinition["RepositoryDefinition"]
    end
    
    subgraph "Graph_Construction"
        AssetGraph["AssetGraph"]
        GraphDefinition["GraphDefinition"]
    end
    
    subgraph "Resource_Management"
        ResourceAttachment["Resource Binding"]
        IOManagerBinding["IO Manager Resolution"]
    end
    
    AssetDecorator --> AssetsDefinition
    JobDecorator --> JobDefinition
    OpDecorator --> OpDefinition
    DefsClass --> RepositoryDefinition
    
    AssetsDefinition --> AssetGraph
    JobDefinition --> GraphDefinition
    OpDefinition --> GraphDefinition
    
    RepositoryDefinition --> AssetGraph
    RepositoryDefinition --> ResourceAttachment
    ResourceAttachment --> IOManagerBinding
```

**Sources:** [python_modules/dagster/dagster/_core/definitions/definitions_class.py:326-459](), [python_modules/dagster/dagster/_core/definitions/assets/definition/assets_definition.py:1-100](), [python_modules/dagster/dagster/_core/definitions/job_definition.py:1-100]()

## Decorator System

Dagster provides decorators that transform Python functions into executable pipeline components. These decorators handle dependency inference, configuration schema validation, and metadata attachment.

### Asset Decorator Flow

The `@asset` decorator transforms a Python function into an `AssetsDefinition`. This involves inspecting the function signature to determine upstream dependencies and wrapping the logic in an internal execution node.

Title: **@asset Decorator Processing Flow**

```mermaid
graph TB
    UserFunc["User Function<br/>def my_asset(upstream): return data"]
    
    AssetDecorator["asset() decorator<br/>dagster/__init__.py"]
    
    Builder["AssetsDefinition.from_op()<br/>assets_definition.py"]
    
    OpCreation["OpDefinition<br/>op_definition.py"]
    
    AssetsDefinition["AssetsDefinition<br/>keys_by_output_name<br/>keys_by_input_name<br/>node_def: OpDefinition"]
    
    UserFunc --> AssetDecorator
    AssetDecorator --> Builder
    Builder --> OpCreation
    OpCreation --> AssetsDefinition
```

**Decorator Processing Steps:**

1.  **Function Registration**: The `@asset` decorator (exported from `dagster.__init__`) marks a function as an asset producer [python_modules/dagster/dagster/__init__.py:124-126]().
2.  **Internal Conversion**: The function is typically converted into an `AssetsDefinition` which holds the asset keys, dependencies, and the underlying computation logic [python_modules/dagster/dagster/_core/definitions/assets/definition/assets_definition.py:1-100]().
3.  **Dependency Mapping**: Input parameters in the function signature are mapped to upstream `AssetKey` objects via `AssetIn` [python_modules/dagster/dagster/__init__.py:127-128]().
4.  **Job Integration**: Assets can be grouped into jobs using `define_asset_job` which creates an `UnresolvedAssetJobDefinition` that later resolves against an `AssetGraph` [python_modules/dagster/dagster/_core/definitions/definitions_class.py:44-44](), [python_modules/dagster/dagster/_core/definitions/repository_definition/repository_data_builder.py:118-138]().

**Sources:** [python_modules/dagster/dagster/__init__.py:124-128](), [python_modules/dagster/dagster/_core/definitions/definitions_class.py:44-44](), [python_modules/dagster/dagster/_core/definitions/repository_definition/repository_data_builder.py:118-138]()

## Core Components

### Definitions Class

The `Definitions` class is the top-level container that organizes all pipeline components. It serves as the modern entry point for Dagster tools to discover and load user code, replacing the older `RepositoryDefinition` for most use cases.

Title: **Definitions Class Structure**

```mermaid
graph TB
    subgraph "Definitions_Container"
        Defs["Definitions"]
        Assets["assets: TAssets"]
        Jobs["jobs: TJobs"]
        Schedules["schedules: TSchedules"]
        Sensors["sensors: TSensors"]
        Resources["resources: Mapping[str, Any]"]
    end
    
    Defs --> Assets
    Defs --> Jobs
    Defs --> Schedules
    Defs --> Sensors
    Defs --> Resources
    
    subgraph "Internal_Transformation"
        RepoCreation["create_repository_using_definitions_args()"]
        RepoDef["RepositoryDefinition"]
        CachingData["CachingRepositoryData"]
    end
    
    Defs --> RepoCreation
    RepoCreation --> RepoDef
    RepoDef --> CachingData
```

**Key Methods and Attributes:**

| Method / Attribute | Purpose |
| :--- | :--- |
| `Definitions(assets, ...)` | Constructor for the primary user-facing definitions object [python_modules/dagster/dagster/_core/definitions/definitions_class.py:326](). |
| `get_repository_def()` | Returns the internal `RepositoryDefinition` representation [python_modules/dagster/dagster/_core/definitions/definitions_class.py:461](). |
| `resolve_job_def(name)` | Resolves a named job, ensuring resources are properly attached [python_modules/dagster/dagster/_core/definitions/definitions_class.py:478](). |
| `load_asset_value(key)` | Utility to load the current value of an asset from storage [python_modules/dagster/dagster/_core/definitions/definitions_class.py:610](). |
| `resources` | Mapping of resource keys to resource implementations or `ConfigurableResource` instances [python_modules/dagster/dagster/_core/definitions/definitions_class.py:79](). |

**Sources:** [python_modules/dagster/dagster/_core/definitions/definitions_class.py:72-120](), [python_modules/dagster/dagster/_core/definitions/definitions_class.py:326-478](), [python_modules/dagster/dagster/_core/definitions/definitions_class.py:610-620]()

### Repository and Code Location Organization

While `Definitions` is the primary user API, Dagster internally uses `RepositoryDefinition` to manage groups of assets and jobs within a process.

*   **RepositoryDefinition**: A collection of jobs, assets, schedules, and sensors. It uses `RepositoryData` (often `CachingRepositoryData`) to store and look up definitions by name [python_modules/dagster/dagster/_core/definitions/repository_definition/repository_definition.py:96-118](), [python_modules/dagster/dagster/_core/definitions/repository_definition/repository_data.py:37-42]().
*   **Lazy Loading**: Repositories support lazy definition through functional dictionaries, allowing large repositories to load only the definitions requested by the system [python_modules/dagster/dagster_tests/definitions_tests/test_repository_definition.py:31-58]().
*   **Validation**: The system ensures name uniqueness for ops and graphs within a repository to prevent execution ambiguity [python_modules/dagster/dagster_tests/definitions_tests/test_repository_definition.py:72-102]().

For details, see [Definitions and Repository Organization](#2.1).

**Sources:** [python_modules/dagster/dagster/_core/definitions/repository_definition/repository_definition.py:96-118](), [python_modules/dagster/dagster/_core/definitions/repository_definition/repository_data.py:37-42](), [python_modules/dagster/dagster_tests/definitions_tests/test_repository_definition.py:31-102]()

### Resource and I/O Manager Resolution

The definitions system handles the "binding" of resources to the execution units that require them.

*   **Top-level Resources**: Resources provided to `Definitions` are automatically made available to all assets and jobs in that collection [python_modules/dagster/dagster/_core/definitions/definitions_class.py:141-145]().
*   **I/O Managers**: The system can explicitly replace default I/O managers in jobs if a top-level `io_manager` resource is provided to the `Definitions` object [python_modules/dagster/dagster/_core/definitions/definitions_class.py:127-135]().
*   **Pythonic Config**: Modern resources use `ConfigurableResource` or `ConfigurableIOManager`, which provide strongly-typed configuration schemas [python_modules/dagster/dagster/__init__.py:74-77]().

For details, see [Resources and I/O Managers](#2.4).

**Sources:** [python_modules/dagster/dagster/_core/definitions/definitions_class.py:127-145](), [python_modules/dagster/dagster/__init__.py:74-77]()

---

