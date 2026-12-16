<!-- source: DeepWiki mcp.deepwiki.com · repo langgenius/dify · page 2 System Architecture Overview · fetched 2026-11-13 -->

# System Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/app.py](api/app.py)
- [api/app_factory.py](api/app_factory.py)
- [api/celery_entrypoint.py](api/celery_entrypoint.py)
- [api/controllers/console/app/workflow_comment.py](api/controllers/console/app/workflow_comment.py)
- [api/core/entities/provider_configuration.py](api/core/entities/provider_configuration.py)
- [api/core/memory/token_buffer_memory.py](api/core/memory/token_buffer_memory.py)
- [api/core/prompt/utils/get_thread_messages_length.py](api/core/prompt/utils/get_thread_messages_length.py)
- [api/core/provider_manager.py](api/core/provider_manager.py)
- [api/core/schemas/registry.py](api/core/schemas/registry.py)
- [api/gunicorn.conf.py](api/gunicorn.conf.py)
- [api/models/account.py](api/models/account.py)
- [api/models/api_based_extension.py](api/models/api_based_extension.py)
- [api/models/comment.py](api/models/comment.py)
- [api/models/credential_permission.py](api/models/credential_permission.py)
- [api/models/dataset.py](api/models/dataset.py)
- [api/models/model.py](api/models/model.py)
- [api/models/oauth.py](api/models/oauth.py)
- [api/models/onboarding.py](api/models/onboarding.py)
- [api/models/provider.py](api/models/provider.py)
- [api/models/source.py](api/models/source.py)
- [api/models/task.py](api/models/task.py)
- [api/models/tools.py](api/models/tools.py)
- [api/models/trigger.py](api/models/trigger.py)
- [api/models/web.py](api/models/web.py)
- [api/models/workflow.py](api/models/workflow.py)
- [api/repositories/app/workflow_comment_repository.py](api/repositories/app/workflow_comment_repository.py)
- [api/services/app/workflow_comment_mention_gateway.py](api/services/app/workflow_comment_mention_gateway.py)
- [api/services/app/workflow_comment_service.py](api/services/app/workflow_comment_service.py)
- [api/services/model_load_balancing_service.py](api/services/model_load_balancing_service.py)
- [api/tests/unit_tests/controllers/common/test_fields.py](api/tests/unit_tests/controllers/common/test_fields.py)
- [api/tests/unit_tests/controllers/common/test_session.py](api/tests/unit_tests/controllers/common/test_session.py)
- [api/tests/unit_tests/core/app/task_pipeline/test_message_cycle_manager.py](api/tests/unit_tests/core/app/task_pipeline/test_message_cycle_manager.py)
- [api/tests/unit_tests/core/app/workflow/test_file_runtime.py](api/tests/unit_tests/core/app/workflow/test_file_runtime.py)
- [api/tests/unit_tests/core/file/test_remote_fetcher.py](api/tests/unit_tests/core/file/test_remote_fetcher.py)
- [api/tests/unit_tests/core/memory/test_token_buffer_memory.py](api/tests/unit_tests/core/memory/test_token_buffer_memory.py)
- [api/tests/unit_tests/core/test_provider_manager.py](api/tests/unit_tests/core/test_provider_manager.py)
- [api/tests/unit_tests/models/test_provider.py](api/tests/unit_tests/models/test_provider.py)
- [api/tests/unit_tests/models/test_workflow.py](api/tests/unit_tests/models/test_workflow.py)
- [api/tests/unit_tests/services/test_model_load_balancing_service.py](api/tests/unit_tests/services/test_model_load_balancing_service.py)
- [api/tests/unit_tests/test_app_factory.py](api/tests/unit_tests/test_app_factory.py)

</details>



## Purpose and Scope

This page introduces Dify’s architecture at a high level: how its deployable services, backend, configuration, and persistence integrations fit together. It is a parent page; subsystem details are covered in the child pages linked below.

- Service deployment: [Service Topology and Docker Compose Stack](#2.1)
- Domain entities: [Core Data Models and Domain Entities](#2.2)
- App execution modes: [Application Types and Execution Modes](#2.3)
- Runtime configuration: [Configuration Management System](#2.4)
- Backend startup and requests: [Flask App Factory, Extensions and Request Lifecycle](#2.5)

Sources: [docker/docker-compose.yaml:7-72](), [api/app_factory.py:98-166]()

---

## High-Level Architecture

At a high level, Dify combines a web-facing API with background task processing and supporting services. The API package depends on Flask, Celery, Redis, database drivers, and the separately packaged `dify-agent`; its Python workspace also includes vector-database and tracing-provider packages. Docker Compose configuration defines shared environment and network settings for API and worker processes, while other middleware services provide persistence and specialized execution capabilities. [api/pyproject.toml:6-24](), [api/pyproject.toml:59-108](), [docker/docker-compose.yaml:7-72]()

### Architecture Layers Diagram

```mermaid
graph TB
    subgraph "Clients"
        browser["Browser"]
        api_client["API client"]
    end

    subgraph "Compose deployment"
        web["web"]
        api["api"]
        worker["worker"]
        beat["worker_beat"]
        postgres["db_postgres"]
        redis["redis"]
        sandbox["sandbox"]
        plugin["plugin_daemon"]
        proxy["ssrf_proxy"]
    end

    browser --> web
    browser --> api
    api_client --> api
    api --> postgres
    api --> redis
    worker --> postgres
    worker --> redis
    beat --> redis
    api --> sandbox
    api --> plugin
    sandbox --> proxy
```

Sources: [docker/docker-compose.yaml:7-72](), [docker/docker-compose.middleware.yaml:1-23](), [docker/docker-compose.middleware.yaml:82-131](), [docker/docker-compose.middleware.yaml:157-186](), [docker/.env.example:15]()

The diagram is a conceptual map, not a complete dependency graph: it identifies service names and relationships suggested by the supplied configuration, without claiming every route or connection path. For Compose profiles, dependencies, and container-level details, see [Service Topology and Docker Compose Stack](#2.1). For how Flask is initialized and how requests are handled, see [Flask App Factory, Extensions and Request Lifecycle](#2.5).

Sources: [docker/docker-compose.yaml:7-72](), [api/app_factory.py:100-166]()

---

## Service Topology

### Container Architecture

The Compose configuration uses shared YAML anchors to supply environment files, network membership, and restart policy to API and worker services. It also defines a dedicated KnowledgeFS worker configuration: it runs in the `knowledge-fs-celery` profile, uses worker mode, and waits for the API service to become healthy. [docker/docker-compose.yaml:7-72](), [docker/docker-compose.yaml:140-183]()

### Service Roles and Coordination

The provided Compose files identify separate `api`, `worker`, and `worker_beat` roles, along with supporting middleware such as PostgreSQL, Redis, sandbox, and plugin daemon. The middleware Compose configuration also includes a local sandbox for Agent shell workspaces. The API and worker share Redis and database configuration through environment settings; the default Docker example sets PostgreSQL as the database type and Redis as the host. [docker/docker-compose.yaml:7-72](), [docker/docker-compose.yaml:74-138](), [docker/docker-compose.middleware.yaml:1-23](), [docker/docker-compose.middleware.yaml:82-105](), [docker/docker-compose.middleware.yaml:107-155](), [docker/.env.example:15]()

### Docker Compose Service Topology

```mermaid
graph TB
    subgraph "Application processes"
        api["api"]
        worker["worker"]
        beat["worker_beat"]
        knowledge_worker["KnowledgeFS Celery worker"]
    end

    subgraph "Middleware services"
        postgres["db_postgres"]
        mysql["db_mysql"]
        redis["redis"]
        sandbox["sandbox"]
        local_sandbox["local_sandbox"]
        plugin["plugin_daemon"]
    end

    api --> postgres
    api --> redis
    worker --> postgres
    worker --> redis
    beat --> redis
    knowledge_worker --> api
    sandbox --> proxy["ssrf_proxy"]
    plugin --> redis
```

Sources: [docker/docker-compose.yaml:7-72](), [docker/docker-compose.yaml:140-183](), [docker/docker-compose.middleware.yaml:1-23](), [docker/docker-compose.middleware.yaml:43-105](), [docker/docker-compose.middleware.yaml:107-186]()

The diagram is a high-level service map; the shown files establish the service names and selected configuration, not every runtime connection. For service dependencies, profiles, and the full Compose stack, see [Service Topology and Docker Compose Stack](#2.1).

Sources: [docker/docker-compose.yaml:140-183](), [docker/docker-compose.middleware.yaml:1-186]()

---

## Core Components

The backend is a Flask-based API application. The `create_flask_app_with_configs()` factory constructs a `DifyApp`, loads configuration into it, and installs request hooks; `create_app()` then calls the factory and initializes extensions [api/app_factory.py:98-166]().

At the package level, the API depends on Celery, Flask, Redis, database support, OpenTelemetry instrumentation, and `dify-agent`. The API workspace declares vector-database and trace-provider packages as members, which gives the backend integration points for those subsystems [api/pyproject.toml:6-49](), [api/pyproject.toml:59-108]().

### Natural-Language-to-Code Map: Application Bootstrap

This diagram bridges natural language concepts to concrete code entities in the backend codebase (`api/app_factory.py` and configuration entries).

```mermaid
graph LR
    clients["Browser or API client"] --> api_process["api service"]
    api_process --> factory["create_app()"]
    factory --> flask_factory["create_flask_app_with_configs()"]
    flask_factory --> dify_app["DifyApp"]
    api_process --> config["dify_config"]
    api_process --> async["Celery dependency"]
    async --> worker_process["worker service"]
    api_process --> redis["REDIS_HOST"]
    api_process --> database["DB_TYPE"]
    api_process --> sandbox["CODE_EXECUTION_ENDPOINT"]
```

Sources: [api/app_factory.py:12-20](), [api/app_factory.py:98-166](), [api/pyproject.toml:6-24](), [docker/.env.example:15]()

For the backend factory, extension initialization, and request lifecycle, see [Flask App Factory, Extensions and Request Lifecycle](#2.5). For the domain model layer, see [Core Data Models and Domain Entities](#2.2).

Sources: [api/app_factory.py:98-166](), [api/pyproject.toml:6-24]()

---

## Data Models and Relationships

Dify relies on SQLAlchemy ORM models mapped to relational tables. Key persistence models include `Account` and `Tenant` for multi-tenancy [api/models/account.py:29-175](), `Workflow` for graph-based logic [api/models/workflow.py:169-211](), `Dataset` for knowledge management [api/models/dataset.py:150-201](), `Provider` and `ProviderModel` for LLM integrations [api/models/provider.py:32-150](), and `BuiltinToolProvider` and `ApiToolProvider` for tool extensions [api/models/tools.py:73-170]().

### Natural-Language-to-Code Map: Database Models & Config

This diagram maps domain persistence abstractions to concrete SQLAlchemy models and configuration classes.

```mermaid
graph LR
    relational_storage["Relational database"] --> database_config["DatabaseConfig"]
    database_config --> db_type["DB_TYPE"]
    database_config --> db_host["DB_HOST"]
    database_config --> db_name["DB_DATABASE"]
    database_config --> persistence["SQLAlchemy Base / TypeBase"]
    persistence --> account_model["Account"]
    persistence --> workflow_model["Workflow"]
    persistence --> dataset_model["Dataset"]
    vector_storage["Vector store"] --> vector_config["VectorStoreConfig"]
    vector_config --> vector_selector["VECTOR_STORE"]
```

Sources: [api/models/account.py:29-175](), [api/models/workflow.py:169-211](), [api/models/dataset.py:150-201]()

For the SQLAlchemy schema and relationships—including accounts, tenants, apps, workflows, and datasets—see [Core Data Models and Domain Entities](#2.2).

Sources: [api/models/account.py:29-175](), [api/models/workflow.py:169-211](), [api/models/dataset.py:150-201]()

---

## Configuration Management

Dify’s configuration is organized around Pydantic `BaseSettings` classes. The supplied configuration modules define feature settings such as security and code execution sandbox config, and middleware settings such as database, storage, and vector store configurations [api/configs/feature/__init__.py:18-38](), [api/configs/middleware/__init__.py:54-118]().

Docker deployments combine shared and role-specific environment files, with `docker/.env.example` documenting essential defaults [docker/docker-compose.yaml:7-20](), [docker/.env.example:1-12](). The API factory reads the runtime `dify_config` and places its dumped values into the Flask application configuration [api/app_factory.py:100-107](). For configuration precedence and validation details, see [Configuration Management System](#2.4).

### Configuration Resolution Flow

```mermaid
graph LR
    env_files["docker/envs and .env"] --> env_vars["Environment variables"]
    env_vars --> settings["Pydantic BaseSettings"]
    settings --> dify_config["dify_config"]
    dify_config --> app_config["DifyApp config mapping"]
    app_config --> runtime["API runtime"]
    env_vars --> database_config["DatabaseConfig"]
    env_vars --> storage_config["StorageConfig"]
    env_vars --> vector_config["VectorStoreConfig"]
    env_vars --> sandbox_config["CodeExecutionSandboxConfig"]
```

Sources: [docker/docker-compose.yaml:7-20](), [docker/.env.example:1-12](), [api/configs/feature/__init__.py:18-38](), [api/configs/middleware/__init__.py:54-118](), [api/app_factory.py:100-107]()

| Configuration area | Example identifiers | Architectural role |
|---|---|---|
| Database | `DB_TYPE`, `DB_HOST`, `DB_DATABASE` | Selects and configures the relational database connection. |
| Redis and Celery | `REDIS_HOST`, `CELERY_BROKER_URL` | Configures Redis and the Celery broker. |
| Storage | `STORAGE_TYPE`, `OPENDAL_SCHEME` | Selects a storage backend. |
| Vector store | `VECTOR_STORE`, `VECTOR_INDEX_NAME_PREFIX` | Selects vector-store configuration and index naming. |
| Code execution | `CODE_EXECUTION_ENDPOINT`, `CODE_EXECUTION_API_KEY` | Configures the sandbox client endpoint and credentials. |

Sources: [docker/.env.example:1-15](), [api/configs/middleware/__init__.py:71-118]()

---

## Vector Database and Retrieval-Augmented Generation (RAG)

Vector-store selection is configured through `VectorStoreConfig.VECTOR_STORE`. The middleware settings module imports configuration classes for multiple vector-store implementations; the API package declares vector database providers as workspace packages [api/pyproject.toml:59-97]().

### Vector Configuration Map

```mermaid
graph LR
    env["VECTOR_STORE"] --> config["VectorStoreConfig"]
    config --> provider_packages["api/providers/vdb workspace packages"]
    provider_packages --> retrieval["RAG and retrieval subsystems"]
```

Sources: [api/pyproject.toml:59-97]()

For implementation details on vector backends and retrieval, consult the relevant knowledge-base and RAG pages in the wiki. This parent page limits itself to the system-level configuration and package boundaries described by the supplied files [api/pyproject.toml:59-97]().

Sources: [api/pyproject.toml:59-97]()

---

## Summary

Dify’s supplied deployment and configuration files show a multi-process application architecture: an API process, Celery worker roles, and supporting services such as databases, Redis, sandbox, and plugin daemon. The API package connects these deployment roles to a Flask application factory and a set of configuration modules; vector and trace integrations are represented as workspace packages. Detailed service, model, application-mode, configuration, and request-lifecycle behavior is delegated to the child pages [docker/docker-compose.yaml:7-72](), [api/app_factory.py:98-166](), [api/pyproject.toml:6-24]().

Sources: [docker/docker-compose.yaml:7-72](), [docker/docker-compose.middleware.yaml:1-186](), [api/app_factory.py:98-166](), [api/pyproject.toml:6-24]()

---

## See Also (Child Pages)

- [Service Topology and Docker Compose Stack](#2.1)
- [Core Data Models and Domain Entities](#2.2)
- [Application Types and Execution Modes](#2.3)
- [Configuration Management System](#2.4)
- [Flask App Factory, Extensions and Request Lifecycle](#2.5)

Sources: [docker/docker-compose.yaml:7-72](), [api/app_factory.py:98-166]()

---

