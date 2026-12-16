<!-- source: DeepWiki mcp.deepwiki.com · repo mlflow/mlflow · page 2 Tracking System · fetched 2026-11-19 -->

# Tracking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/requirements.txt](dev/requirements.txt)
- [dev/update_ml_package_versions.py](dev/update_ml_package_versions.py)
- [dev/update_requirements.py](dev/update_requirements.py)
- [docs/api_reference/source/conf.py](docs/api_reference/source/conf.py)
- [docs/api_reference/source/rest-api.rst](docs/api_reference/source/rest-api.rst)
- [docs/api_reference/source/testcode_block.py](docs/api_reference/source/testcode_block.py)
- [docs/docs/genai/prompt-registry/create-and-edit-prompts.mdx](docs/docs/genai/prompt-registry/create-and-edit-prompts.mdx)
- [docs/docs/genai/prompt-registry/index.mdx](docs/docs/genai/prompt-registry/index.mdx)
- [docs/docs/genai/prompt-registry/structured-output.mdx](docs/docs/genai/prompt-registry/structured-output.mdx)
- [docs/docs/prompts/index.mdx](docs/docs/prompts/index.mdx)
- [docs/static/images/llms/prompt-registry/compare-prompt-versions.png](docs/static/images/llms/prompt-registry/compare-prompt-versions.png)
- [docs/static/images/llms/prompt-registry/create-prompt-alias.png](docs/static/images/llms/prompt-registry/create-prompt-alias.png)
- [docs/static/images/llms/prompt-registry/create-prompt-ui.png](docs/static/images/llms/prompt-registry/create-prompt-ui.png)
- [docs/static/images/llms/prompt-registry/create-prompt-with-structured-output.png](docs/static/images/llms/prompt-registry/create-prompt-with-structured-output.png)
- [docs/static/images/llms/prompt-registry/prompt-aliases-list.png](docs/static/images/llms/prompt-registry/prompt-aliases-list.png)
- [docs/static/images/llms/prompt-registry/registered-prompt.png](docs/static/images/llms/prompt-registry/registered-prompt.png)
- [docs/static/images/llms/prompt-registry/update-prompt-ui.png](docs/static/images/llms/prompt-registry/update-prompt-ui.png)
- [mlflow/__init__.py](mlflow/__init__.py)
- [mlflow/entities/model_registry/prompt.py](mlflow/entities/model_registry/prompt.py)
- [mlflow/entities/model_registry/prompt_version.py](mlflow/entities/model_registry/prompt_version.py)
- [mlflow/genai/prompts/__init__.py](mlflow/genai/prompts/__init__.py)
- [mlflow/java/client/src/main/java/org/mlflow/api/proto/Service.java](mlflow/java/client/src/main/java/org/mlflow/api/proto/Service.java)
- [mlflow/ml-package-versions.yml](mlflow/ml-package-versions.yml)
- [mlflow/ml_package_versions.py](mlflow/ml_package_versions.py)
- [mlflow/prompt/registry_utils.py](mlflow/prompt/registry_utils.py)
- [mlflow/protos/service.proto](mlflow/protos/service.proto)
- [mlflow/protos/service_pb2.py](mlflow/protos/service_pb2.py)
- [mlflow/protos/service_pb2.pyi](mlflow/protos/service_pb2.pyi)
- [mlflow/server/handlers.py](mlflow/server/handlers.py)
- [mlflow/server/js/src/experiment-tracking/pages/prompts/utils.test.ts](mlflow/server/js/src/experiment-tracking/pages/prompts/utils.test.ts)
- [mlflow/store/model_registry/abstract_store.py](mlflow/store/model_registry/abstract_store.py)
- [mlflow/store/tracking/abstract_store.py](mlflow/store/tracking/abstract_store.py)
- [mlflow/store/tracking/gateway/abstract_mixin.py](mlflow/store/tracking/gateway/abstract_mixin.py)
- [mlflow/store/tracking/gateway/config_resolver.py](mlflow/store/tracking/gateway/config_resolver.py)
- [mlflow/store/tracking/gateway/entities.py](mlflow/store/tracking/gateway/entities.py)
- [mlflow/store/tracking/gateway/rest_mixin.py](mlflow/store/tracking/gateway/rest_mixin.py)
- [mlflow/store/tracking/gateway/sqlalchemy_mixin.py](mlflow/store/tracking/gateway/sqlalchemy_mixin.py)
- [mlflow/store/tracking/rest_store.py](mlflow/store/tracking/rest_store.py)
- [mlflow/store/tracking/sqlalchemy_store.py](mlflow/store/tracking/sqlalchemy_store.py)
- [mlflow/tracking/_model_registry/client.py](mlflow/tracking/_model_registry/client.py)
- [mlflow/tracking/_model_registry/fluent.py](mlflow/tracking/_model_registry/fluent.py)
- [mlflow/tracking/_tracking_service/client.py](mlflow/tracking/_tracking_service/client.py)
- [mlflow/tracking/client.py](mlflow/tracking/client.py)
- [mlflow/tracking/fluent.py](mlflow/tracking/fluent.py)
- [mlflow/utils/env_pack.py](mlflow/utils/env_pack.py)
- [mlflow/utils/search_logged_model_utils.py](mlflow/utils/search_logged_model_utils.py)
- [requirements/core-requirements.yaml](requirements/core-requirements.yaml)
- [requirements/doc-requirements.txt](requirements/doc-requirements.txt)
- [requirements/extra-ml-requirements.txt](requirements/extra-ml-requirements.txt)
- [requirements/gateway-requirements.yaml](requirements/gateway-requirements.yaml)
- [requirements/skinny-requirements.yaml](requirements/skinny-requirements.yaml)
- [requirements/tracing-requirements.yaml](requirements/tracing-requirements.yaml)
- [tests/autologging/test_autologging_utils.py](tests/autologging/test_autologging_utils.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/entities/test_prompt.py](tests/entities/test_prompt.py)
- [tests/genai/prompts/test_prompts.py](tests/genai/prompts/test_prompts.py)
- [tests/genai/utils/test_prompt_cache.py](tests/genai/utils/test_prompt_cache.py)
- [tests/server/test_handlers.py](tests/server/test_handlers.py)
- [tests/store/tracking/sqlalchemy_store/test_sqlalchemy_store_runs.py](tests/store/tracking/sqlalchemy_store/test_sqlalchemy_store_runs.py)
- [tests/store/tracking/test_gateway_sql_store.py](tests/store/tracking/test_gateway_sql_store.py)
- [tests/store/tracking/test_rest_store.py](tests/store/tracking/test_rest_store.py)
- [tests/tracking/_model_registry/test_model_registry_fluent.py](tests/tracking/_model_registry/test_model_registry_fluent.py)
- [tests/tracking/_tracking_service/test_tracking_service_client.py](tests/tracking/_tracking_service/test_tracking_service_client.py)
- [tests/tracking/fluent/test_fluent.py](tests/tracking/fluent/test_fluent.py)
- [tests/tracking/fluent/test_fluent_autolog.py](tests/tracking/fluent/test_fluent_autolog.py)
- [tests/tracking/test_client.py](tests/tracking/test_client.py)
- [tests/tracking/test_rest_tracking.py](tests/tracking/test_rest_tracking.py)
- [tests/utils/test_env_pack.py](tests/utils/test_env_pack.py)

</details>



The MLflow Tracking System provides a comprehensive framework for logging, managing, and querying metadata related to machine learning experiments. It supports the structured recording of experiments, runs, parameters, metrics, tags, artifacts, datasets, and prompts. This system enables users to capture detailed information during model development, facilitates rich search and query capabilities, and constitutes the foundation for other MLflow components such as the Model Registry, Prompt Registry, and workspace management.

**Scope**: This page delivers a high-level overview of the tracking system architecture, components, and data model. Detailed technical explanations and implementation specifics are deferred to dedicated child pages covering the client API, storage backends, REST API, search mechanisms, model and prompt registries, workspace management, and dataset abstractions.

---

## System Architecture

The tracking system is designed with a layered, modular architecture that separates client-facing APIs, service logic, and storage backends. This modular design allows flexible deployment, extensibility, and supports different storage technologies.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Client_Layer"
        FluentAPI["mlflow.tracking.fluent"]
        MlflowClient["mlflow.tracking.client.MlflowClient"]
    end
    
    subgraph "Service_Layer"
        TrackingServiceClient["mlflow.tracking._tracking_service.client.TrackingServiceClient"]
        ModelRegistryClient["mlflow.tracking._model_registry.client.ModelRegistryClient"]
        WorkspaceProviderClient["mlflow.tracking._workspace.client.WorkspaceProviderClient"]
    end
    
    subgraph "Storage_Layer"
        TrackingStore["mlflow.store.tracking.abstract_store.AbstractStore"]
        SqlAlchemyStore["mlflow.store.tracking.sqlalchemy_store.SqlAlchemyStore"]
        FileStore["mlflow.store.tracking.file_store.FileStore"]
        RestStore["mlflow.store.tracking.rest_store.RestStore"]
        ArtifactRepo["mlflow.store.artifact.artifact_repo.ArtifactRepository"]
    end
    
    subgraph "Storage_Backends"
        Database["SQL Database"]
        Filesystem["Local Filesystem"]
        CloudStorage["Cloud Storage"]
    end
    
    FluentAPI --> MlflowClient
    MlflowClient --> TrackingServiceClient
    MlflowClient --> ModelRegistryClient
    MlflowClient --> WorkspaceProviderClient
    
    TrackingServiceClient --> TrackingStore
    TrackingStore --> SqlAlchemyStore
    TrackingStore --> FileStore
    TrackingStore --> RestStore
    
    TrackingServiceClient --> ArtifactRepo
    
    SqlAlchemyStore --> Database
    FileStore --> Filesystem
    ArtifactRepo --> Filesystem
    ArtifactRepo --> CloudStorage
```

This design encapsulates user interactions in the client layer, which binds to service clients communicating with backend storage implementations. The storage layer includes:

- **SqlAlchemyStore**: SQL database storage using SQLAlchemy ORM supporting multiple dialects (Postgres, MySQL, SQLite, MSSQL).
- **FileStore**: Legacy filesystem-based store persisting experiment metadata as YAML/JSON files.
- **RestStore**: Backend store communicating over REST APIs to a tracking server.
- **ArtifactRepository**: Abstraction for storing run artifacts, supporting local and cloud storage.

Sources: [mlflow/tracking/client.py:123-127](), [mlflow/store/tracking/sqlalchemy_store.py:19-164](), [mlflow/store/tracking/abstract_store.py:1-20]()

---

## Core Components and Child Pages Overview

The tracking system is organized into several key functional areas, each detailed in its respective child page:

### 2.1. Client and Fluent API
`MlflowClient` provides core CRUD operations for experiments, runs, registered models, and model versions. The fluent API (`mlflow.tracking.fluent`) builds on top, managing active runs with thread-local contexts and higher-level utilities for logging parameters, metrics, and artifacts interactively. For details, see [Client and Fluent API](#2.1).

Sources: [mlflow/tracking/client.py:2-5](), [mlflow/tracking/_tracking_service/client.py:84-99]()

### 2.2. Storage Backends
Storage backends implement the `AbstractStore` interface to persist tracking data. `SqlAlchemyStore` is the primary backend supporting robust SQL database persistence with migrations and multi-dialect compatibility. `FileStore` provides legacy local filesystem-based storage. `RestStore` allows communication over HTTP REST APIs to central tracking servers. For details, see [Storage Backends](#2.2).

Sources: [mlflow/store/tracking/abstract_store.py:1-20](), [mlflow/store/tracking/sqlalchemy_store.py:19-164]()

### 2.3. REST API and Server Handlers
The server layer exposes REST endpoints for tracking operations, with handlers that parse requests, validate Protobuf messages, coordinate backend store calls, and formulate responses. This layer manages error handling, authentication, and GraphQL schema generation. For details, see [REST API and Server Handlers](#2.3).

Sources: [mlflow/server/handlers.py:22-228](), [mlflow/protos/service.proto:1-70]()

### 2.4. Search and Query System
MLflow tracking supports search and filtering over experiments, runs, and traces using a SQL-like filter string syntax allowing predicates on attributes, tags, metrics, and parameters. This enables powerful querying and ordering to find relevant entities. For details, see [Search and Query System](#2.4).

Sources: [mlflow/store/tracking/abstract_store.py:88-152]()

### 2.5. Model Registry
The Model Registry subsystem manages registered models with versioning, lifecycle states, aliases, and tags. It integrates tightly with tracking, typically backed by `SqlAlchemyStore` or Unity Catalog implementations. For details, see [Model Registry](#2.5).

Sources: [mlflow/tracking/client.py:124-124]()

### 2.6. Prompt Registry
For GenAI workloads, the prompt registry supports registering, versioning, caching, and Jinja2-based templating of prompts. It integrates with the tracking system to record prompt history and rendering context. The `PromptVersion` entity [mlflow/entities/model_registry/prompt_version.py:155-156]() represents a specific version of a prompt, including its template and associated metadata. The `PromptCache` [mlflow/prompt/registry_utils.py:36-52]() is used for efficient lookup of prompts. For details, see [Prompt Registry](#2.6).

Sources: [mlflow/prompt/registry_utils.py:84-86](), [mlflow/entities/model_registry/prompt_version.py:155-156](), [mlflow/prompt/registry_utils.py:36-52]()

### 2.7. Workspace Management
Workspace-aware tracking supports multi-tenancy with workspace-scoped storage, query isolation, and permission models. This is implemented via `WorkspaceAwareSqlAlchemyStore` and corresponding server middlewares. For details, see [Workspace Management](#2.7).

Sources: [mlflow/server/handlers.py:81-204]()

### 2.8. Datasets and Data Sources
MLflow Data (`mlflow.data`) provides abstractions for datasets, registry of various data sources (pandas, Spark, HuggingFace, Delta), digest calculations, and integration into tracking. For details, see [Datasets and Data Sources](#2.8).

Sources: [tests/tracking/test_rest_tracking.py:27-27]()

---

## Data Model

MLflow’s tracking data model organizes metadata hierarchically:

- **Experiment**: A named container grouping runs. Stores metadata like experiment ID, name, artifact location, lifecycle stage, and tags.
- **Run**: An individual execution session with run info, parameters, metrics, tags, inputs, and outputs.

Other entities include assessments, datasets, traces, logged models, and scoring configurations enabling extensive metadata capture.

### Entity Relationships

```mermaid
graph TB
    SqlExperiment["SqlExperiment<br/>(mlflow.store.tracking.dbmodels.models.SqlExperiment)"]
    SqlRun["SqlRun<br/>(mlflow.store.tracking.dbmodels.models.SqlRun)"]
    SqlMetric["SqlMetric<br/>(mlflow.store.tracking.dbmodels.models.SqlMetric)"]
    SqlParam["SqlParam<br/>(mlflow.store.tracking.dbmodels.models.SqlParam)"]
    SqlTag["SqlTag<br/>(mlflow.store.tracking.dbmodels.models.SqlTag)"]
    SqlInput["SqlInput<br/>(mlflow.store.tracking.dbmodels.models.SqlInput)"]

    SqlExperiment --> SqlRun
    SqlRun --> SqlMetric
    SqlRun --> SqlParam
    SqlRun --> SqlTag
    SqlRun --> SqlInput
```

Sources: [mlflow/store/tracking/sqlalchemy_store.py:131-172]()

---

# Natural Language to Code Entity Bridging Diagrams

## Diagram 1: Tracking System Client and Service Layer Classes

```mermaid
graph TB
    ClientModule["mlflow.tracking.fluent"]
    MlflowClientClass["MlflowClient<br/>(mlflow/tracking/client.py)"]
    TrackingServiceClientClass["TrackingServiceClient<br/>(mlflow/tracking/_tracking_service/client.py)"]
    ModelRegistryClientClass["ModelRegistryClient<br/>(mlflow/tracking/_model_registry/client.py)"]
    WorkspaceProviderClientClass["WorkspaceProviderClient<br/>(mlflow/tracking/_workspace/client.py)"]

    ClientModule --> MlflowClientClass
    MlflowClientClass --> TrackingServiceClientClass
    MlflowClientClass --> ModelRegistryClientClass
    MlflowClientClass --> WorkspaceProviderClientClass
```

This diagram highlights the primary client-facing API (`mlflow.tracking.fluent`), which depends on the `MlflowClient` class for handling core experiment and model registry operations. `MlflowClient` communicates with back-end service clients including tracking, model registry, and workspace provider clients, enabling a layered architecture.

Sources: [mlflow/tracking/client.py:123-128](), [mlflow/tracking/_tracking_service/client.py:84-99]()

## Diagram 2: Tracking Storage Backend Classes and URI Routing

```mermaid
graph LR
    TrackingURIString["Tracking URI String"]
    FileStoreClass["FileStore<br/>(mlflow/store/tracking/file_store.py)"]
    SqlAlchemyStoreClass["SqlAlchemyStore<br/>(mlflow/store/tracking/sqlalchemy_store.py)"]
    RestStoreClass["RestStore<br/>(mlflow/store/tracking/rest_store.py)"]

    TrackingURIString --> FileStoreClass
    TrackingURIString --> SqlAlchemyStoreClass
    TrackingURIString --> RestStoreClass
```

The tracking URI string determines which storage backend is used for persistence. The key store implementations are the `FileStore` for local filesystem persistence, `SqlAlchemyStore` for SQL-backed storage, and `RestStore` for REST client-server communication. These implementations conform to the `AbstractStore` interface.

Sources: [mlflow/store/tracking/sqlalchemy_store.py:19-25](), [mlflow/store/tracking/rest_store.py:198-202]()

---

# References

- [mlflow/tracking/client.py]()
- [mlflow/tracking/_tracking_service/client.py]()
- [mlflow/tracking/fluent.py]()
- [mlflow/store/tracking/abstract_store.py]()
- [mlflow/store/tracking/sqlalchemy_store.py]()
- [mlflow/store/tracking/rest_store.py]()
- [mlflow/server/handlers.py]()
- [mlflow/protos/service.proto]()
- [mlflow/entities/model_registry/prompt_version.py]()
- [mlflow/prompt/registry_utils.py]()

---

