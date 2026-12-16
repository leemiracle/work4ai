<!-- source: DeepWiki mcp.deepwiki.com · repo apache/airflow · page 9 API and UI Layer · fetched 2026-11-19 -->

# API and UI Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [airflow-core/src/airflow/api_fastapi/core_api/datamodels/assets.py](airflow-core/src/airflow/api_fastapi/core_api/datamodels/assets.py)
- [airflow-core/src/airflow/api_fastapi/core_api/datamodels/dag_run.py](airflow-core/src/airflow/api_fastapi/core_api/datamodels/dag_run.py)
- [airflow-core/src/airflow/api_fastapi/core_api/openapi/_private_ui.yaml](airflow-core/src/airflow/api_fastapi/core_api/openapi/_private_ui.yaml)
- [airflow-core/src/airflow/api_fastapi/core_api/openapi/v2-rest-api-generated.yaml](airflow-core/src/airflow/api_fastapi/core_api/openapi/v2-rest-api-generated.yaml)
- [airflow-core/src/airflow/api_fastapi/core_api/routes/public/assets.py](airflow-core/src/airflow/api_fastapi/core_api/routes/public/assets.py)
- [airflow-core/src/airflow/api_fastapi/core_api/routes/public/dag_run.py](airflow-core/src/airflow/api_fastapi/core_api/routes/public/dag_run.py)
- [airflow-core/src/airflow/api_fastapi/core_api/services/public/dag_run.py](airflow-core/src/airflow/api_fastapi/core_api/services/public/dag_run.py)
- [airflow-core/src/airflow/ui/openapi-gen/queries/common.ts](airflow-core/src/airflow/ui/openapi-gen/queries/common.ts)
- [airflow-core/src/airflow/ui/openapi-gen/queries/ensureQueryData.ts](airflow-core/src/airflow/ui/openapi-gen/queries/ensureQueryData.ts)
- [airflow-core/src/airflow/ui/openapi-gen/queries/prefetch.ts](airflow-core/src/airflow/ui/openapi-gen/queries/prefetch.ts)
- [airflow-core/src/airflow/ui/openapi-gen/queries/queries.ts](airflow-core/src/airflow/ui/openapi-gen/queries/queries.ts)
- [airflow-core/src/airflow/ui/openapi-gen/queries/suspense.ts](airflow-core/src/airflow/ui/openapi-gen/queries/suspense.ts)
- [airflow-core/src/airflow/ui/openapi-gen/requests/schemas.gen.ts](airflow-core/src/airflow/ui/openapi-gen/requests/schemas.gen.ts)
- [airflow-core/src/airflow/ui/openapi-gen/requests/services.gen.ts](airflow-core/src/airflow/ui/openapi-gen/requests/services.gen.ts)
- [airflow-core/src/airflow/ui/openapi-gen/requests/types.gen.ts](airflow-core/src/airflow/ui/openapi-gen/requests/types.gen.ts)
- [airflow-core/tests/unit/api_fastapi/core_api/routes/public/test_assets.py](airflow-core/tests/unit/api_fastapi/core_api/routes/public/test_assets.py)
- [airflow-core/tests/unit/api_fastapi/core_api/routes/public/test_dag_run.py](airflow-core/tests/unit/api_fastapi/core_api/routes/public/test_dag_run.py)
- [airflow-core/tests/unit/api_fastapi/test_lazy_response_fields.py](airflow-core/tests/unit/api_fastapi/test_lazy_response_fields.py)
- [airflow-ctl/src/airflowctl/api/datamodels/generated.py](airflow-ctl/src/airflowctl/api/datamodels/generated.py)

</details>



This page provides an overview of the modern API and UI architecture in Apache Airflow. The system is built on a **FastAPI** backend and a **React** frontend, unified by an **OpenAPI** specification that enables automated code generation for type safety and efficient development [airflow-core/src/airflow/api_fastapi/core_api/openapi/v2-rest-api-generated.yaml:1-20](), [airflow-core/src/airflow/ui/openapi-gen/requests/types.gen.ts:1-12]().

For detailed technical implementation, see the child pages:  
* [OpenAPI-Driven Development](#9.1) — Specification details and code generation pipelines.  
* [React UI and Internationalization](#9.2) — Frontend architecture, components, and internationalization.  
* [REST API Endpoints and Data Models](#9.3) — Core API v2 implementation and Pydantic models.  
* [FAB Provider Web Assets](#9.4) — Legacy Flask AppBuilder integration and migration.  
* [Authentication and Authorization](#9.5) — Auth managers, JWT handling, and RBAC.

---

## System Architecture

Airflow’s API and UI adopt a decoupled design pattern. The backend is a stateless RESTful service implemented in **FastAPI**, exposing both stable public APIs and UI-specific internal endpoints [airflow-core/src/airflow/api_fastapi/core_api/openapi/v2-rest-api-generated.yaml:4-6](), [airflow-core/src/airflow/api_fastapi/core_api/openapi/_private_ui.yaml:4-7](). The frontend is a React single-page application (SPA) that consumes these APIs using generated Axios clients and React Query hooks [airflow-core/src/airflow/ui/openapi-gen/queries/queries.ts:1-5](), [airflow-core/src/airflow/ui/openapi-gen/requests/services.gen.ts:1-5](), ensuring type safety and easy maintenance.

Diagram: Airflow API and UI Architecture
```mermaid
graph TB
    subgraph "FrontendLayer"
        UI["ReactComponents"]
        RQ["ReactQueryHooks\n(airflow-ui/openapi-gen/queries/queries.ts)"]
        Client["GeneratedAxiosClient\n(airflow-ui/openapi-gen/requests/services.gen.ts)"]
    end
    
    subgraph "FastAPIBackend"
        App["FastAPIApplication"]
        Router["APIRouters\n(Public & UI)"]
        Models["PydanticSchemas\n(airflow/api_fastapi)"]
    end
    
    subgraph "PersistenceLayer"
        Core["AirflowCoreModels"]
        DB["SQLAlchemyDatabase"]
    end
    
    subgraph "OpenAPISpecification"
        OAS["OpenAPISpec\n(v2-rest-api-generated.yaml)"]
        Gen["CodegenTools\n(@hey-api/openapi-ts)"]
    end

    UI --> RQ
    RQ --> Client
    Client --> App
    App --> Router
    Router --> Models
    Router --> Core
    Core --> DB
    
    OAS -.-> Gen
    Gen -.-> Client
    Gen -.-> RQ
```

Sources:  
[airflow-core/src/airflow/api_fastapi/core_api/openapi/v2-rest-api-generated.yaml:1-20]()  
[airflow-core/src/airflow/ui/openapi-gen/requests/services.gen.ts:1-5]()  
[airflow-core/src/airflow/ui/openapi-gen/queries/queries.ts:1-5]()

---

## Backend: FastAPI and REST API

The backend serves all API endpoints using **FastAPI**, a modern async web framework providing automatic OpenAPI and JSON Schema generation.

- **Public REST API (`/api/v2`)**  
  Stable, backward-compatible routes intended for external users and integrations [airflow-core/src/airflow/api_fastapi/core_api/openapi/v2-rest-api-generated.yaml:4-6](). These endpoints cover managing DAGs, DAG runs, task instances, connections, pools, variables, assets, XComs, and more [airflow-core/src/airflow/api_fastapi/core_api/openapi/v2-rest-api-generated.yaml:21-25](). The OpenAPI YAML for this API is found at `src/airflow/api_fastapi/core_api/openapi/v2-rest-api-generated.yaml`.  
  See [airflow-core/src/airflow/api_fastapi/core_api/openapi/v2-rest-api-generated.yaml:1-20]()

- **UI-Specific API (`/ui`)**  
  Internal endpoints designed specifically for UI performance and advanced workflows [airflow-core/src/airflow/api_fastapi/core_api/openapi/_private_ui.yaml:4-7](). These are not guaranteed to be stable and may change with UI updates. Their specification resides in `_private_ui.yaml` [airflow-core/src/airflow/api_fastapi/core_api/openapi/_private_ui.yaml:1-10]().

For details on endpoints and request/response models, see [REST API Endpoints and Data Models](#9.3).

Sources:  
[airflow-core/src/airflow/api_fastapi/core_api/openapi/v2-rest-api-generated.yaml:1-20]()  
[airflow-core/src/airflow/api_fastapi/core_api/openapi/_private_ui.yaml:1-10]()

---

## Frontend: React UI

The Airflow UI is a React-based single-page application providing interactive DAG visualization, monitoring, and management features. It leverages **TanStack React Query** for robust server-state management and caching, paired with state management libraries. React Query hooks are automatically generated from the backend OpenAPI definitions, ensuring strict contract adherence across the stack [airflow-core/src/airflow/ui/openapi-gen/queries/queries.ts:1-35]().

For details, see [React UI and Internationalization](#9.2).

Sources:  
[airflow-core/src/airflow/ui/openapi-gen/requests/types.gen.ts:1-25]()  
[airflow-core/src/airflow/ui/openapi-gen/queries/queries.ts:1-35]()

---

## Code Generation Pipeline

Airflow employs a comprehensive OpenAPI-driven development workflow to bridge backend API definitions to strongly typed frontend code artifacts. FastAPI auto-generates specifications which are subsequently processed by tools like `@hey-api/openapi-ts` [airflow-core/src/airflow/ui/openapi-gen/requests/types.gen.ts:1-2]() and `@7nohe/openapi-react-query-codegen` [airflow-core/src/airflow/ui/openapi-gen/queries/queries.ts:1-2]().

Diagram: Code Generation Pipeline
```classDiagram
    class PydanticModel {
        +class AssetResponse
        +fields: id, name, uri, group
    }
    class OpenAPISpec {
        +file: v2-rest-api-generated.yaml
    }
    class TypeScriptTypes {
        +file: types.gen.ts
    }
    class APIService {
        +file: services.gen.ts
    }
    class ReactQueryHooks {
        +file: queries.ts
    }
    
    PydanticModel --> OpenAPISpec : "fastapi_introspection"
    OpenAPISpec --> TypeScriptTypes : "@hey-api/openapi-ts"
    OpenAPISpec --> APIService : "@hey-api/openapi-ts"
    APIService --> ReactQueryHooks : "@7nohe/openapi-react-query-codegen"
```

For details, see [OpenAPI-Driven Development](#9.1).

Sources:  
[airflow-core/src/airflow/api_fastapi/core_api/openapi/v2-rest-api-generated.yaml:1-20]()  
[airflow-core/src/airflow/ui/openapi-gen/requests/types.gen.ts:1-5]()  
[airflow-core/src/airflow/ui/openapi-gen/requests/services.gen.ts:1-5]()  
[airflow-core/src/airflow/ui/openapi-gen/queries/queries.ts:1-5]()

---

## Authentication and Security

Airflow supports multiple authentication managers that seamlessly integrate with the API and UI layers, including **Simple Auth Manager**, **Flask AppBuilder (FAB) Auth Manager**, **Keycloak**, and **AWS Auth Manager**. JWT tokens are generated and verified via dedicated endpoints like `/ui/auth/token` under OAuth2 bearer authentication schemes [airflow-core/src/airflow/api_fastapi/core_api/openapi/_private_ui.yaml:55-84]().

For details, see [Authentication and Authorization](#9.5).

Sources:  
[airflow-core/src/airflow/api_fastapi/core_api/openapi/_private_ui.yaml:22-84]()

---

## Links to Child Pages

| Child Page | Description |
|------------|--------------|
| [OpenAPI-Driven Development](#9.1) | Explanation of the OpenAPI specs, code generation pipeline, and type safety mechanisms. Covers files like `v2-rest-api-generated.yaml`, `hey-api/openapi-ts`, and the `airflowctl` generated client. |
| [React UI and Internationalization](#9.2) | React application architecture, component overview, DAG grid and gantt views, graph visualization, and i18n integration with `i18next`. Includes build and packaging details. |
| [REST API Endpoints and Data Models](#9.3) | Detailed documentation of core API v2 endpoints including DAG runs, task instances, connections, variables, pools, assets, XCom, and human-in-the-loop endpoints, with request/response model schemas and auth considerations. |
| [FAB Provider Web Assets](#9.4) | Documentation of the Flask AppBuilder provider’s UI assets, webpack configuration, legacy jQuery UI components, and timezone handling in UI. Covers the security manager and login flows. |
| [Authentication and Authorization](#9.5) | Comprehensive details on auth manager interfaces, implementations (Simple, FAB, Keycloak, AWS), JWT token lifecycle, RBAC, and auth middleware integration. |

Sources:  
[airflow-core/src/airflow/api_fastapi/core_api/openapi/v2-rest-api-generated.yaml:1-20]()  
[airflow-core/src/airflow/api_fastapi/core_api/openapi/_private_ui.yaml:1-90]()

---

