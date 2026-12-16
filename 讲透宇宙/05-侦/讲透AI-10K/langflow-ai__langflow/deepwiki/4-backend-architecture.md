<!-- source: DeepWiki mcp.deepwiki.com · repo langflow-ai/langflow · page 4 Backend Architecture · fetched 2026-11-19 -->

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/backend/base/langflow/__main__.py](src/backend/base/langflow/__main__.py)
- [src/backend/base/langflow/alembic/versions/b1c2d3e4f5a6_add_sso_plugin_tables_sso_user_profile_.py](src/backend/base/langflow/alembic/versions/b1c2d3e4f5a6_add_sso_plugin_tables_sso_user_profile_.py)
- [src/backend/base/langflow/api/router.py](src/backend/base/langflow/api/router.py)
- [src/backend/base/langflow/api/utils/zip_utils.py](src/backend/base/langflow/api/utils/zip_utils.py)
- [src/backend/base/langflow/api/v1/__init__.py](src/backend/base/langflow/api/v1/__init__.py)
- [src/backend/base/langflow/api/v2/__init__.py](src/backend/base/langflow/api/v2/__init__.py)
- [src/backend/base/langflow/initial_setup/setup.py](src/backend/base/langflow/initial_setup/setup.py)
- [src/backend/base/langflow/main.py](src/backend/base/langflow/main.py)
- [src/backend/base/langflow/plugin_routes.py](src/backend/base/langflow/plugin_routes.py)
- [src/backend/base/langflow/services/database/models/__init__.py](src/backend/base/langflow/services/database/models/__init__.py)
- [src/backend/base/langflow/services/database/models/auth/__init__.py](src/backend/base/langflow/services/database/models/auth/__init__.py)
- [src/backend/base/langflow/services/database/models/auth/sso.py](src/backend/base/langflow/services/database/models/auth/sso.py)
- [src/backend/base/langflow/services/database/service.py](src/backend/base/langflow/services/database/service.py)
- [src/backend/base/langflow/services/settings/base.py](src/backend/base/langflow/services/settings/base.py)
- [src/backend/base/langflow/services/utils.py](src/backend/base/langflow/services/utils.py)
- [src/backend/base/langflow/utils/util.py](src/backend/base/langflow/utils/util.py)
- [src/backend/tests/conftest.py](src/backend/tests/conftest.py)
- [src/backend/tests/unit/api/v1/test_deployments_routes.py](src/backend/tests/unit/api/v1/test_deployments_routes.py)
- [src/backend/tests/unit/api/v1/test_extensions_route_guard.py](src/backend/tests/unit/api/v1/test_extensions_route_guard.py)
- [src/backend/tests/unit/services/authorization/test_route_ceiling_guards.py](src/backend/tests/unit/services/authorization/test_route_ceiling_guards.py)
- [src/backend/tests/unit/test_api_key.py](src/backend/tests/unit/test_api_key.py)
- [src/backend/tests/unit/test_cli.py](src/backend/tests/unit/test_cli.py)
- [src/backend/tests/unit/test_database.py](src/backend/tests/unit/test_database.py)
- [src/backend/tests/unit/test_database_windows_postgres_integration.py](src/backend/tests/unit/test_database_windows_postgres_integration.py)
- [src/backend/tests/unit/test_initial_setup.py](src/backend/tests/unit/test_initial_setup.py)
- [src/backend/tests/unit/test_plugin_routes.py](src/backend/tests/unit/test_plugin_routes.py)
- [src/backend/tests/unit/test_setup_superuser_flow.py](src/backend/tests/unit/test_setup_superuser_flow.py)
- [src/backend/tests/unit/test_sso_models.py](src/backend/tests/unit/test_sso_models.py)
- [src/backend/tests/unit/test_user.py](src/backend/tests/unit/test_user.py)
- [src/backend/tests/unit/test_windows_postgres_helper.py](src/backend/tests/unit/test_windows_postgres_helper.py)

</details>





## Purpose and Scope

This page introduces the Langflow FastAPI backend and shows how its application entry points, route groups, service dependencies, and workflow host fit together. It is a parent overview; subsystem behavior and implementation details are covered in the linked child pages. The application module imports API routers, service accessors, and initialization utilities, while the base router assembles versioned API routes and workflow hosting [src/backend/base/langflow/main.py:18-72](), [src/backend/base/langflow/api/router.py:1-6]().

For details, see [Application Lifecycle](#4.1), [Service Layer](#4.2), [API Endpoints](#4.3), [Flow Execution Engine](#4.4), [Component Loading](#4.5), [Graph Processing](#4.6), [Event Streaming](#4.7), [Database Layer](#4.8), [Authentication and Security](#4.9), [Memory and Message Management](#4.10), [Flow Storage and Filesystem Sync](#4.11), [Initial Setup and Data Provisioning](#4.12), [Agentic Assistant and Knowledge Bases](#4.13), [Job and Task Services](#4.14), [Flow Versioning](#4.15), [V2 Workflow API and OpenAI Responses Compatibility](#4.16), [Deployments API](#4.17), [Global Variables and Credential Storage](#4.18), and [Instance Migration and Storage Upgrade](#4.19).

Sources: [src/backend/base/langflow/main.py:18-72](), [src/backend/base/langflow/api/router.py:1-6]()

---

## Overall Backend Structure and Component Relationships

The backend’s FastAPI application is defined in `langflow.main`; its imports connect the app to API routers, service dependency accessors, and initialization utilities [src/backend/base/langflow/main.py:18-72](). The CLI entry point imports `setup_app` from `langflow.main`, while `langflow.api.router` composes the API route groups and integrates the LFX workflow router and host [src/backend/base/langflow/__main__.py:58-67](), [src/backend/base/langflow/api/router.py:1-6]().

| Layer | Code entities | Role |
|---|---|---|
| CLI | `langflow.__main__.app`, `ProcessManager` | CLI commands and backend process lifecycle [src/backend/base/langflow/__main__.py:58-70](), [src/backend/base/langflow/__main__.py:102-145]() |
| Application | `langflow.main` | FastAPI-related imports, middleware, routers, service accessors, and initialization hooks [src/backend/base/langflow/main.py:18-72]() |
| API routing | `router_v1`, `router_v2`, `create_workflow_router` | Composes versioned API routes and workflow routing [src/backend/base/langflow/api/router.py:1-6](), [src/backend/base/langflow/api/router.py:66-72]() |
| Services | `get_db_service`, `get_settings_service`, `initialize_services` | Service access and initialization integration points [src/backend/base/langflow/main.py:61-72]() |
| Persistence | `DatabaseService`, Alembic | Database engine and schema-migration implementation [src/backend/base/langflow/services/database/service.py:14-43]() |
| Setup and provisioning | `initial_setup.setup` | Starter project, bundle, and filesystem synchronization utilities [src/backend/base/langflow/main.py:49-55](), [src/backend/base/langflow/initial_setup/setup.py:62-64]() |
| Workflow hosting | `WorkflowHost`, `LangflowWorkflowHost` | Workflow router and host integration points [src/backend/base/langflow/api/router.py:3-6](), [src/backend/base/langflow/api/router.py:59-64]() |

Sources: [src/backend/base/langflow/__main__.py:58-70](), [src/backend/base/langflow/main.py:18-72](), [src/backend/base/langflow/api/router.py:1-6](), [src/backend/base/langflow/services/database/service.py:14-43](), [src/backend/base/langflow/initial_setup/setup.py:62-64]()

### Backend Components Interaction Diagram

This diagram connects user-facing concepts to the corresponding code entities: the CLI starts app setup, the app module imports routing and service integration points, and the API router connects route groups with the workflow host [src/backend/base/langflow/__main__.py:58-67](), [src/backend/base/langflow/main.py:39-72](), [src/backend/base/langflow/api/router.py:1-6]().

```mermaid
graph TB
    CLI["langflow CLI"] --> SetupApp["setup_app"]
    SetupApp --> MainModule["langflow.main"]
    MainModule --> Router["langflow.api.router"]
    MainModule --> ServiceAccessors["get_db_service / get_settings_service"]
    Router --> RouterV1["router_v1"]
    Router --> RouterV2["router_v2"]
    Router --> WorkflowRouter["create_workflow_router"]
    WorkflowRouter --> WorkflowHost["WorkflowHost"]
```

Sources: [src/backend/base/langflow/__main__.py:58-67](), [src/backend/base/langflow/main.py:39-72](), [src/backend/base/langflow/api/router.py:1-6](), [src/backend/base/langflow/api/router.py:66-72]()

### API and Code Entity Map

The route names below map backend capabilities to the router identifiers defined in `langflow.api.router`. The router includes route groups for flows, folders, projects, store, monitoring, memories, variables, and other API areas [src/backend/base/langflow/api/router.py:8-63](), [src/backend/base/langflow/api/router.py:90-149]().

```mermaid
graph LR
    User["Backend API capabilities"] --> V1["router_v1 /v1"]
    User --> V2["router_v2 /v2"]
    V1 --> Flows["flows_router"]
    V1 --> Folders["folders_router"]
    V1 --> Projects["projects_router"]
    V1 --> Store["store_router"]
    V1 --> Monitor["monitor_router"]
    V1 --> Memories["memories_router"]
    V1 --> Variables["variables_router"]
    V2 --> WorkflowPublic["workflow_public_router_v2"]
    V2 --> WorkflowBackground["workflow_background_router_v2"]
    V2 --> FilesV2["files_router_v2"]
```

Sources: [src/backend/base/langflow/api/router.py:8-63](), [src/backend/base/langflow/api/router.py:90-149]()

---

## Application Lifecycle

The application module imports FastAPI, middleware, route modules, service accessors, and initialization utilities. The CLI delegates application setup to `langflow.main.setup_app`; graceful process termination delegates the web application’s shutdown work to the FastAPI lifespan context [src/backend/base/langflow/main.py:18-72](), [src/backend/base/langflow/__main__.py:58-67](), [src/backend/base/langflow/__main__.py:129-145]().

For details on app construction, lifespan startup and shutdown, and service initialization, see [Application Lifecycle](#4.1).

Sources: [src/backend/base/langflow/main.py:18-72](), [src/backend/base/langflow/__main__.py:58-67](), [src/backend/base/langflow/__main__.py:129-145]()

---

## Service Layer and Database Architecture

The app module imports service accessors such as `get_db_service`, `get_settings_service`, and `get_telemetry_service`, as well as `initialize_services` and `teardown_services`. `DatabaseService` is defined in the database service module, which imports SQLAlchemy and Alembic facilities and provides database-related migration support [src/backend/base/langflow/main.py:61-72](), [src/backend/base/langflow/services/database/service.py:14-43]().

For the service manager and factories, see [Service Layer](#4.2). For database engines, schema management, and migrations, see [Database Layer](#4.8).

Sources: [src/backend/base/langflow/main.py:61-72](), [src/backend/base/langflow/services/database/service.py:14-43]()

---

## API Endpoints and Routing

`langflow.api.router` groups endpoints under `router_v1` and `router_v2`. The v1 group includes route modules for flows, folders, projects, store, monitoring, memories, variables, and other capabilities; v2 includes workflow and file routers. Deployment and migration routers are included conditionally according to feature flags [src/backend/base/langflow/api/router.py:66-88](), [src/backend/base/langflow/api/router.py:90-149]().

For route behavior and schemas, see [API Endpoints](#4.3). Related details are covered in [V2 Workflow API and OpenAI Responses Compatibility](#4.16), [Deployments API](#4.17), and [Instance Migration and Storage Upgrade](#4.19).

Sources: [src/backend/base/langflow/api/router.py:66-88](), [src/backend/base/langflow/api/router.py:90-149]()

---

## Flow Execution Engine and Graph Processing

The API router imports `WorkflowHost` and `create_workflow_router`, and the v2 route composition includes workflow execution routers and `LangflowWorkflowHost` [src/backend/base/langflow/api/router.py:1-6](), [src/backend/base/langflow/api/router.py:59-64](). These are the integration points between the HTTP API and workflow hosting; graph construction, component loading, execution ordering, and event delivery are documented in the execution-focused child pages.

For details, see [Flow Execution Engine](#4.4), [Component Loading](#4.5), [Graph Processing](#4.6), and [Event Streaming](#4.7).

Sources: [src/backend/base/langflow/api/router.py:1-6](), [src/backend/base/langflow/api/router.py:59-64]()

---

## Security, Authentication, and State Management

The route composition includes authentication-related routes, API keys, authorization roles and shares, audit routes, variables, memory, and file APIs [src/backend/base/langflow/api/router.py:8-63](), [src/backend/base/langflow/api/router.py:103-138](). The application module also imports middleware and migration-pause handling, while service dependencies expose database and settings access [src/backend/base/langflow/main.py:39-72]().

For policy and implementation details, see [Authentication and Security](#4.9), including [External Connections and OAuth](#4.9.1); [Memory and Message Management](#4.10), including [Memory Bases](#4.10.1); [Flow Storage and Filesystem Sync](#4.11); and [Global Variables and Credential Storage](#4.18).

Sources: [src/backend/base/langflow/api/router.py:8-63](), [src/backend/base/langflow/api/router.py:103-138](), [src/backend/base/langflow/main.py:39-72]()

---

*This page is a high-level map of the backend and its code entities. For implementation details, follow the linked child pages.*

Sources: [src/backend/base/langflow/main.py:18-72](), [src/backend/base/langflow/api/router.py:1-6]()

---

