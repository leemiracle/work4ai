<!-- source: DeepWiki mcp.deepwiki.com · repo fivetran/great_expectations · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [great_expectations/checkpoint/checkpoint.py](great_expectations/checkpoint/checkpoint.py)
- [great_expectations/core/batch.py](great_expectations/core/batch.py)
- [great_expectations/core/batch_definition.py](great_expectations/core/batch_definition.py)
- [great_expectations/core/batch_manager.py](great_expectations/core/batch_manager.py)
- [great_expectations/core/expectation_suite.py](great_expectations/core/expectation_suite.py)
- [great_expectations/core/validation_definition.py](great_expectations/core/validation_definition.py)
- [great_expectations/data_context/data_context/abstract_data_context.py](great_expectations/data_context/data_context/abstract_data_context.py)
- [great_expectations/data_context/data_context/cloud_data_context.py](great_expectations/data_context/data_context/cloud_data_context.py)
- [great_expectations/data_context/data_context/context_factory.py](great_expectations/data_context/data_context/context_factory.py)
- [great_expectations/data_context/data_context/ephemeral_data_context.py](great_expectations/data_context/data_context/ephemeral_data_context.py)
- [great_expectations/data_context/data_context/file_data_context.py](great_expectations/data_context/data_context/file_data_context.py)
- [great_expectations/data_context/data_context/serializable_data_context.py](great_expectations/data_context/data_context/serializable_data_context.py)
- [great_expectations/data_context/store/__init__.py](great_expectations/data_context/store/__init__.py)
- [great_expectations/data_context/store/checkpoint_store.py](great_expectations/data_context/store/checkpoint_store.py)
- [great_expectations/data_context/store/configuration_store.py](great_expectations/data_context/store/configuration_store.py)
- [great_expectations/data_context/store/datasource_store.py](great_expectations/data_context/store/datasource_store.py)
- [great_expectations/data_context/store/expectations_store.py](great_expectations/data_context/store/expectations_store.py)
- [great_expectations/data_context/store/inline_store_backend.py](great_expectations/data_context/store/inline_store_backend.py)
- [great_expectations/data_context/store/store.py](great_expectations/data_context/store/store.py)
- [great_expectations/data_context/store/store_backend.py](great_expectations/data_context/store/store_backend.py)
- [great_expectations/data_context/types/base.py](great_expectations/data_context/types/base.py)
- [great_expectations/data_context/types/resource_identifiers.py](great_expectations/data_context/types/resource_identifiers.py)
- [great_expectations/util.py](great_expectations/util.py)
- [great_expectations/validator/v1_validator.py](great_expectations/validator/v1_validator.py)
- [tests/checkpoint/test_checkpoint.py](tests/checkpoint/test_checkpoint.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/core/test_batch_definition.py](tests/core/test_batch_definition.py)
- [tests/core/test_expectation_suite.py](tests/core/test_expectation_suite.py)
- [tests/core/test_serialization.py](tests/core/test_serialization.py)
- [tests/core/test_validation_definition.py](tests/core/test_validation_definition.py)
- [tests/data_context/store/test_configuration_store.py](tests/data_context/store/test_configuration_store.py)
- [tests/data_context/store/test_expectations_store.py](tests/data_context/store/test_expectations_store.py)
- [tests/data_context/store/test_store.py](tests/data_context/store/test_store.py)
- [tests/data_context/test_data_context.py](tests/data_context/test_data_context.py)
- [tests/data_context/test_data_context_config_ui.py](tests/data_context/test_data_context_config_ui.py)
- [tests/data_context/test_data_context_state_management.py](tests/data_context/test_data_context_state_management.py)
- [tests/data_context/test_get_data_context.py](tests/data_context/test_get_data_context.py)
- [tests/data_context/test_project_manager.py](tests/data_context/test_project_manager.py)
- [tests/integration/test_script_runner.py](tests/integration/test_script_runner.py)
- [tests/test_ge_utils.py](tests/test_ge_utils.py)
- [tests/test_utils.py](tests/test_utils.py)
- [tests/validator/test_v1_validator.py](tests/validator/test_v1_validator.py)

</details>



The Great Expectations (GX) core architecture is designed around a decoupled, modular system that separates object configuration from persistence and execution. At the center is the `DataContext`, which orchestrates the lifecycle of major entities like `ExpectationSuite`, `BatchDefinition`, `ValidationDefinition`, and `Checkpoint`.

### System Overview Diagram
The following diagram illustrates the relationship between the user-facing API, the management factories, and the underlying persistence layer.

```mermaid
graph TD
    subgraph "Public API Space"
        User["User Script"]
        GX_CTX["gx.get_context()"]
    end

    subgraph "Management Layer (Code Entity Space)"
        DC["AbstractDataContext"]
        PM["ProjectManager"]
        
        subgraph "Factories"
            SF["SuiteFactory"]
            CF["CheckpointFactory"]
            VDF["ValidationDefinitionFactory"]
        end
    end

    subgraph "Persistence Layer"
        Store["Store (e.g., ExpectationsStore)"]
        SB["StoreBackend (e.g., TupleFilesystemStoreBackend)"]
        Config["great_expectations.yml"]
    end

    User --> GX_CTX
    GX_CTX --> PM
    PM --> DC
    DC --> SF & CF & VDF
    SF --> Store
    Store --> SB
    SB --> Config
```
**Sources:** [great_expectations/data_context/data_context/abstract_data_context.py:135-177](), [great_expectations/data_context/data_context/context_factory.py:43-44](), [great_expectations/data_context/store/store.py:62-73]()

---

### DataContext: The Central Hub
The `AbstractDataContext` is the primary entry point for managing a GX project. It handles the initialization of configurations, variable substitution, and provides access to factories for CRUD operations.

*   **Modes**: GX supports different modes including `FileDataContext` (filesystem-backed) and `EphemeralDataContext` (in-memory).
*   **Lifecycle**: Contexts are typically instantiated via `gx.get_context()`, which uses a `ProjectManager` to manage the singleton instance.

For details, see [DataContext: Modes and Lifecycle](#2.1).

**Sources:** [great_expectations/data_context/data_context/abstract_data_context.py:191-213](), [great_expectations/data_context/data_context/file_data_context.py:16-18](), [great_expectations/data_context/data_context/ephemeral_data_context.py:68-70]()

---

### Store and Persistence Layer
GX uses a specialized `Store` pattern to decouple how objects are represented in memory from how they are persisted.

| Component | Responsibility |
| :--- | :--- |
| **Store** | Handles serialization/deserialization (e.g., `ExpectationsStore`, `CheckpointStore`). |
| **StoreBackend** | Manages the actual I/O (e.g., `TupleFilesystemStoreBackend`, `InMemoryStoreBackend`). |
| **Identifier** | Strongly typed keys used to locate objects (e.g., `ExpectationSuiteIdentifier`). |

For details, see [Store and Persistence Layer](#2.2).

**Sources:** [great_expectations/data_context/store/store.py:62-102](), [great_expectations/data_context/store/store_backend.py:20-30]()

---

### Configuration and Variable Substitution
The configuration system allows GX to remain portable across environments. It uses `DataContextConfig` to define the project structure and supports dynamic variable substitution using `${VAR}` syntax.

*   **Config Providers**: The `_ConfigurationProvider` aggregates variables from environment variables, `config_variables.yml`, and runtime overrides.
*   **Marshmallow Integration**: Configurations are validated and serialized using Marshmallow schemas (e.g., `dataContextConfigSchema`).

For details, see [Configuration System and Variable Substitution](#2.3).

**Sources:** [great_expectations/data_context/types/base.py:87-121](), [great_expectations/data_context/data_context/abstract_data_context.py:47-52](), [great_expectations/data_context/types/base.py:66-69]()

---

### Factory Pattern for CRUD Objects
Modern GX (v1.0+) utilizes a Factory pattern to manage the lifecycle of top-level objects. These factories (`SuiteFactory`, `CheckpointFactory`, etc.) provide a consistent API for `add()`, `get()`, `delete()`, and `list()`.

```mermaid
sequenceDiagram
    participant U as User
    participant F as SuiteFactory
    participant S as ExpectationsStore
    participant B as StoreBackend

    U->>F: add(ExpectationSuite)
    F->>F: is_fresh() check
    F->>S: add_expectation(suite)
    S->>B: set(key, value)
    B-->>U: Saved Object
```

*   **Freshness**: The `is_fresh()` check ensures that an object being saved does not conflict with unsaved changes in its dependencies (e.g., a Checkpoint referencing an unsaved Suite).
*   **Identifiers**: Objects are serialized using `identifier_bundle()` which captures the name and unique ID for store operations.

For details, see [Factory Pattern and CRUD Objects](#2.4).

**Sources:** [great_expectations/core/factory.py:54-58](), [great_expectations/checkpoint/checkpoint.py:130-132](), [great_expectations/core/expectation_suite.py:109-110]()

---

