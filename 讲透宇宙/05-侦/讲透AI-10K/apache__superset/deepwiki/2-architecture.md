<!-- source: DeepWiki mcp.deepwiki.com · repo apache/superset · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [RESOURCES/STANDARD_ROLES.md](RESOURCES/STANDARD_ROLES.md)
- [UPDATING.md](UPDATING.md)
- [docs/static/feature-flags.json](docs/static/feature-flags.json)
- [superset-core/CHANGELOG.md](superset-core/CHANGELOG.md)
- [superset-core/README.md](superset-core/README.md)
- [superset-core/pyproject.toml](superset-core/pyproject.toml)
- [superset-extensions-cli/README.md](superset-extensions-cli/README.md)
- [superset-extensions-cli/pyproject.toml](superset-extensions-cli/pyproject.toml)
- [superset-extensions-cli/src/superset_extensions_cli/templates/gitignore.j2](superset-extensions-cli/src/superset_extensions_cli/templates/gitignore.j2)
- [superset-frontend/package-lock.json](superset-frontend/package-lock.json)
- [superset-frontend/package.json](superset-frontend/package.json)
- [superset-frontend/packages/generator-superset/package.json](superset-frontend/packages/generator-superset/package.json)
- [superset-frontend/packages/superset-core/CHANGELOG.md](superset-frontend/packages/superset-core/CHANGELOG.md)
- [superset-frontend/packages/superset-core/README.md](superset-frontend/packages/superset-core/README.md)
- [superset-frontend/packages/superset-core/package.json](superset-frontend/packages/superset-core/package.json)
- [superset-frontend/packages/superset-ui-chart-controls/package.json](superset-frontend/packages/superset-ui-chart-controls/package.json)
- [superset-frontend/packages/superset-ui-core/package.json](superset-frontend/packages/superset-ui-core/package.json)
- [superset-frontend/packages/superset-ui-core/src/utils/featureFlags.ts](superset-frontend/packages/superset-ui-core/src/utils/featureFlags.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/package.json](superset-frontend/plugins/plugin-chart-ag-grid-table/package.json)
- [superset-frontend/plugins/plugin-chart-cartodiagram/package.json](superset-frontend/plugins/plugin-chart-cartodiagram/package.json)
- [superset-frontend/plugins/plugin-chart-echarts/package.json](superset-frontend/plugins/plugin-chart-echarts/package.json)
- [superset-frontend/plugins/plugin-chart-handlebars/package.json](superset-frontend/plugins/plugin-chart-handlebars/package.json)
- [superset-frontend/plugins/plugin-chart-partition/package.json](superset-frontend/plugins/plugin-chart-partition/package.json)
- [superset-frontend/plugins/plugin-chart-pivot-table/package.json](superset-frontend/plugins/plugin-chart-pivot-table/package.json)
- [superset-frontend/plugins/plugin-chart-point-cluster-map/package.json](superset-frontend/plugins/plugin-chart-point-cluster-map/package.json)
- [superset-frontend/plugins/plugin-chart-table/package.json](superset-frontend/plugins/plugin-chart-table/package.json)
- [superset-frontend/plugins/preset-chart-deckgl/package.json](superset-frontend/plugins/preset-chart-deckgl/package.json)
- [superset-frontend/src/views/routes.tsx](superset-frontend/src/views/routes.tsx)
- [superset/config.py](superset/config.py)
- [superset/initialization/__init__.py](superset/initialization/__init__.py)
- [superset/migrations/versions/2026-09-03_00-00_b3e9c1a75d24_retire_semantic_layer_views_connections_pvms.py](superset/migrations/versions/2026-09-03_00-00_b3e9c1a75d24_retire_semantic_layer_views_connections_pvms.py)
- [superset/queries/saved_queries/api.py](superset/queries/saved_queries/api.py)
- [superset/queries/saved_queries/filters.py](superset/queries/saved_queries/filters.py)
- [superset/security/manager.py](superset/security/manager.py)
- [superset/views/base.py](superset/views/base.py)
- [superset/views/core.py](superset/views/core.py)
- [tests/integration_tests/core_tests.py](tests/integration_tests/core_tests.py)
- [tests/integration_tests/queries/saved_queries/api_tests.py](tests/integration_tests/queries/saved_queries/api_tests.py)
- [tests/integration_tests/queries/saved_queries/commands_tests.py](tests/integration_tests/queries/saved_queries/commands_tests.py)
- [tests/integration_tests/security/guest_token_security_tests.py](tests/integration_tests/security/guest_token_security_tests.py)
- [tests/integration_tests/security_tests.py](tests/integration_tests/security_tests.py)
- [tests/integration_tests/superset_test_config.py](tests/integration_tests/superset_test_config.py)
- [tests/integration_tests/superset_test_config_thumbnails.py](tests/integration_tests/superset_test_config_thumbnails.py)
- [tests/unit_tests/security/manager_test.py](tests/unit_tests/security/manager_test.py)
- [tests/unit_tests/views/test_base.py](tests/unit_tests/views/test_base.py)

</details>



## Purpose and Scope

This document provides a high-level overview of Apache Superset's system architecture, describing how the major components—frontend application, backend services, asynchronous processing, Model Context Protocol (MCP) services, and deployment layers—interact to deliver an enterprise business intelligence platform [UPDATING.md:27-52](). Superset implements a three-tier architecture comprising a React-based presentation layer, a Flask-based application and REST API layer, and a pluggable database abstraction layer [superset/initialization/__init__.py:162-182]().

As a parent page, this section summarizes each core subsystem. For deep technical details, refer to the child pages:
- Frontend implementation and monorepo: see [Frontend Architecture](#2.1) [superset-frontend/package.json:1-42]()
- Backend Flask services and APIs: see [Backend Architecture](#2.2) [superset/initialization/__init__.py:162-182]()
- Authentication, RBAC, and polymorphic subjects: see [Security Model](#2.3) [superset/security/manager.py:44-55]()
- End-to-end query execution and caching: see [Data Flow and Query Processing](#2.4) [UPDATING.md:27-36]()
- Real-time WebSocket streaming and coordination: see [Real-time Communication](#2.5) [UPDATING.md:78-113]()

---

## System Overview

Apache Superset relies on stateless web servers, asynchronous task queues powered by Celery, and a distributed coordination layer for caching and real-time events [UPDATING.md:27-68](). 

Title: High-Level System Architecture Component Diagram
```mermaid
graph TB
    subgraph "Client_Tier"
        Browser["Web Browser"]
        AIClient["AI Agent / CLI"]
    end
    
    subgraph "Presentation_Tier"
        ReactApp["React Application<br/>superset-frontend/src"]
    end
    
    subgraph "Application_Tier"
        FlaskApp["Flask Application<br/>superset/initialization"]
        RESTAPI["REST API Layer<br/>superset/views/base.py"]
        SecurityMgr["Security Manager<br/>superset/security/manager.py"]
        MCPService["MCP Service<br/>(Model Context Protocol)"]
    end
    
    subgraph "Async_Processing_Tier"
        WSServer["WebSocket Server<br/>superset-websocket"]
        CeleryWorkers["Celery Workers<br/>superset.tasks"]
    end
    
    subgraph "Data_Tier"
        MetadataDB[("Metadata Database<br/>PostgreSQL/MySQL")]
        CacheLayer[("Cache & Coordination<br/>Redis")]
        DataSources[("Data Sources<br/>50+ SQL Databases")]
    end
    
    Browser --> ReactApp
    Browser --> WSServer
    AIClient --> MCPService
    
    ReactApp --> FlaskApp
    FlaskApp --> RESTAPI
    FlaskApp --> SecurityMgr
    
    RESTAPI --> CacheLayer
    RESTAPI --> DataSources
    FlaskApp --> MetadataDB
    SecurityMgr --> MetadataDB
    
    FlaskApp --> WSServer
    WSServer --> CacheLayer
    
    FlaskApp --> CeleryWorkers
    CeleryWorkers --> MetadataDB
    CeleryWorkers --> DataSources

    FlaskApp --> MCPService
    MCPService --> DataSources
    MCPService --> MetadataDB
```
Sources: [superset/initialization/__init__.py:162-182](), [superset/security/manager.py:44-55](), [UPDATING.md:27-68]()

### Core Architectural Principles
- **Stateless Web Tier**: Flask processes incoming requests without sticky sessions, allowing seamless horizontal scaling behind standard load balancers [superset/initialization/__init__.py:94-110]().
- **Pluggable Database Dialects**: Database access is abstracted via `BaseEngineSpec`, supporting tailored SQL dialect generation, OAuth2, and SSH tunneling [superset/views/base.py:58-61]().
- **Decoupled Asynchronous Processing**: Long-running analytics queries are offloaded to Celery workers, preventing request timeouts on the web servers [UPDATING.md:27-36]().
- **Distributed Coordination**: Redis handles caching, distributed locking, and event publishing for real-time updates [UPDATING.md:60-68]().

Sources: [superset/views/base.py:58-61](), [superset/initialization/__init__.py:94-110](), [UPDATING.md:27-68]()

---

## Frontend Architecture

The frontend is built as a React monorepo managed via npm workspaces, organizing reusable packages, visualization plugins, and core views under `superset-frontend/` [superset-frontend/package.json:1-42](). It relies on Webpack for bundling assets and utilizes `@apache-superset/core` for shared utility functions, authentication wrappers, and component extension registries [superset-frontend/packages/superset-core/package.json:1-86]().

For detailed information on the monorepo layout, build configurations, and main application components, see [Frontend Architecture](#2.1).

Sources: [superset-frontend/package.json:1-42](), [superset-frontend/packages/superset-core/package.json:1-86]()

---

## Backend Architecture

The backend is structured around Flask and Flask-AppBuilder, providing a comprehensive set of REST APIs, security management, and business logic encapsulated through the Command pattern [superset/security/manager.py:44-55](). The application initializes core extensions, database connections, and celery tasks during startup via `SupersetAppInitializer` [superset/initialization/__init__.py:94-121]().

For detailed information regarding REST endpoints, query processing engines, and database abstraction layers, see [Backend Architecture](#2.2).

Sources: [superset/initialization/__init__.py:94-121](), [superset/security/manager.py:44-55]()

---

## Security Model

Superset implements a multi-layered security architecture encompassing authentication backends (OAuth2, LDAP, Remote User, Database), Role-Based Access Control (RBAC), and Row-Level Security (RLS) filters [superset/security/manager.py:44-55](). It supports embedded analytics via cryptographically signed `GuestToken` payloads and uses a polymorphic `Subject` model (users, roles, groups) to govern entity ownership and permissions [superset/security/manager.py:131-148]().

Title: System-to-Code Mapping for Security and Authorization
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        UserReq["Incoming User Request"]
        RBACCheck["Role-Based Access Check"]
        GuestAuth["Embedded Guest Authentication"]
    end
    
    subgraph "Code_Entity_Space"
        FlaskRoute["superset/views/core.py:Superset"]
        SecManager["superset/security/manager.py:SupersetSecurityManager"]
        GuestModel["superset/security/guest_token.py:GuestToken"]
        SecException["superset/exceptions.py:SupersetSecurityException"]
    end
    
    UserReq --> FlaskRoute
    FlaskRoute --> SecManager
    SecManager --> RBACCheck
    SecManager --> GuestAuth
    GuestAuth --> GuestModel
    RBACCheck -->|Access Denied| SecException
```
Sources: [superset/security/manager.py:44-55](), [superset/security/guest_token.py:85-93](), [superset/views/core.py:124-136]()

For complete details on authentication backends, permissions, scopes, and guest user grants, see [Security Model](#2.3).

Sources: [superset/security/manager.py:44-148](), [superset/security/guest_token.py:85-93](), [superset/views/core.py:124-136]()

---

## Data Flow and Query Processing

Data queries flow from user interactions in dashboards or SQL Lab through serialization models (`QueryContext`/`QueryObject`), security validations, and cache checks before reaching target database engines [superset/security/manager.py:177-194](). Async query execution is supported via the Global Task Framework (GTF), where tasks execute asynchronously and client progress is polled or streamed via WebSockets [UPDATING.md:27-36]().

Title: System-to-Code Mapping for Query Execution and Caching
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        ExploreView["Explore Chart Request"]
        CacheLookup["Cache Check"]
        DBExecution["Database Execution"]
    end
    
    subgraph "Code_Entity_Space"
        QueryCtxClass["superset/common/query_context.py"]
        CacheMgr["superset/extensions.py:cache_manager"]
        EngineSpec["superset/db_engine_specs/base.py:BaseEngineSpec"]
    end
    
    ExploreView --> QueryCtxClass
    QueryCtxClass --> CacheLookup
    CacheLookup --> CacheMgr
    CacheMgr -->|Cache Miss| DBExecution
    DBExecution --> EngineSpec
```
Sources: [superset/views/base.py:58-61](), [superset/security/manager.py:177-194](), [UPDATING.md:27-36]()

For detailed documentation on caching tiers, pandas post-processing, and semantic layer abstractions, see [Data Flow and Query Processing](#2.4).

Sources: [superset/views/base.py:58-61](), [superset/security/manager.py:177-194](), [UPDATING.md:27-36]()

---

## Real-time Communication

Superset integrates an optional Node.js WebSocket server sidecar (`superset-websocket`) that communicates with Flask via Redis Pub/Sub channels [UPDATING.md:88-130](). This sidecar pushes real-time event updates, entity change notifications, and async task status progressions directly to connected browser clients [UPDATING.md:88-130]().

For architecture specifics, JWT authentication channels, and distributed coordination locks, see [Real-time Communication](#2.5).

Sources: [UPDATING.md:88-130]()

---

