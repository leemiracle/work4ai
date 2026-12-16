# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.flaskenv](.flaskenv)
- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/cosmetic.md](.github/ISSUE_TEMPLATE/cosmetic.md)
- [.github/ISSUE_TEMPLATE/sip.md](.github/ISSUE_TEMPLATE/sip.md)
- [.github/workflows/check-python-deps.yml](.github/workflows/check-python-deps.yml)
- [.github/workflows/mirror-service-images.yml](.github/workflows/mirror-service-images.yml)
- [.github/workflows/superset-app-cli.yml](.github/workflows/superset-app-cli.yml)
- [.github/workflows/sync-requirements-for-python-dep-upgrade-pr.yml](.github/workflows/sync-requirements-for-python-dep-upgrade-pr.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.rat-excludes](.rat-excludes)
- [CHANGELOG.md](CHANGELOG.md)
- [CHANGELOG/3.1.3.md](CHANGELOG/3.1.3.md)
- [CHANGELOG/4.0.1.md](CHANGELOG/4.0.1.md)
- [CHANGELOG/4.0.2.md](CHANGELOG/4.0.2.md)
- [CHANGELOG/4.1.0.md](CHANGELOG/4.1.0.md)
- [CHANGELOG/4.1.1.md](CHANGELOG/4.1.1.md)
- [CHANGELOG/4.1.2.md](CHANGELOG/4.1.2.md)
- [CHANGELOG/4.1.3.md](CHANGELOG/4.1.3.md)
- [CHANGELOG/4.1.4.md](CHANGELOG/4.1.4.md)
- [CHANGELOG/6.0.0.md](CHANGELOG/6.0.0.md)
- [CHANGELOG/6.1.0.md](CHANGELOG/6.1.0.md)
- [README.md](README.md)
- [RELEASING/Dockerfile.from_local_tarball](RELEASING/Dockerfile.from_local_tarball)
- [RELEASING/Dockerfile.from_svn_tarball](RELEASING/Dockerfile.from_svn_tarball)
- [RELEASING/Dockerfile.make_docs](RELEASING/Dockerfile.make_docs)
- [RELEASING/Dockerfile.make_tarball](RELEASING/Dockerfile.make_tarball)
- [RELEASING/README.md](RELEASING/README.md)
- [RELEASING/from_tarball_entrypoint.sh](RELEASING/from_tarball_entrypoint.sh)
- [RESOURCES/INTHEWILD.yaml](RESOURCES/INTHEWILD.yaml)
- [docs/.gitignore](docs/.gitignore)
- [docs/docusaurus.config.ts](docs/docusaurus.config.ts)
- [docs/package.json](docs/package.json)
- [docs/src/pages/inTheWild.tsx](docs/src/pages/inTheWild.tsx)
- [docs/src/pages/index.tsx](docs/src/pages/index.tsx)
- [docs/src/resources/data.js](docs/src/resources/data.js)
- [docs/src/styles/custom.css](docs/src/styles/custom.css)
- [docs/src/theme.d.ts](docs/src/theme.d.ts)
- [docs/src/types/yaml.d.ts](docs/src/types/yaml.d.ts)
- [docs/src/webpack.extend.ts](docs/src/webpack.extend.ts)
- [docs/static/img/databases/ibm-db2.svg](docs/static/img/databases/ibm-db2.svg)
- [docs/static/img/databases/mariadb.png](docs/static/img/databases/mariadb.png)
- [docs/static/img/databases/mysql.png](docs/static/img/databases/mysql.png)
- [docs/static/img/databases/tdengine.png](docs/static/img/databases/tdengine.png)
- [docs/static/img/logos/cirrus.svg](docs/static/img/logos/cirrus.svg)
- [docs/static/img/logos/club25deagosto.svg](docs/static/img/logos/club25deagosto.svg)
- [docs/static/img/logos/hifadih.png](docs/static/img/logos/hifadih.png)
- [docs/static/img/logos/hpe.png](docs/static/img/logos/hpe.png)
- [docs/static/img/logos/pattern_logo.png](docs/static/img/logos/pattern_logo.png)
- [docs/static/img/logos/plaidcloud.svg](docs/static/img/logos/plaidcloud.svg)
- [docs/static/img/logos/userguiding.svg](docs/static/img/logos/userguiding.svg)
- [docs/static/img/logos/veremes.svg](docs/static/img/logos/veremes.svg)
- [docs/static/img/logos/xnet.png](docs/static/img/logos/xnet.png)
- [docs/static/llms.txt](docs/static/llms.txt)
- [docs/tsconfig.json](docs/tsconfig.json)
- [docs/yarn.lock](docs/yarn.lock)
- [pyproject.toml](pyproject.toml)
- [requirements/README.md](requirements/README.md)
- [requirements/base.in](requirements/base.in)
- [requirements/base.txt](requirements/base.txt)
- [requirements/development.in](requirements/development.in)
- [requirements/development.txt](requirements/development.txt)
- [requirements/translations.txt](requirements/translations.txt)
- [scripts/eslint.sh](scripts/eslint.sh)
- [scripts/uv-pip-compile.sh](scripts/uv-pip-compile.sh)
- [setup.py](setup.py)
- [superset-embedded-sdk/.npmrc](superset-embedded-sdk/.npmrc)
- [superset-frontend/.npmrc](superset-frontend/.npmrc)
- [superset-websocket/.npmrc](superset-websocket/.npmrc)
- [superset/db_engine_specs/cockroachdb.py](superset/db_engine_specs/cockroachdb.py)
- [tests/unit_tests/db_engine_specs/test_crdb.py](tests/unit_tests/db_engine_specs/test_crdb.py)

</details>



Apache Superset is an open-source enterprise business intelligence and data exploration platform designed to enable users to visualize data, create interactive dashboards, and execute SQL queries against a wide variety of relational and analytical databases. This document provides a high-level technical overview of Superset's architecture, core capabilities, technology stack, configuration systems, and request flow pipelines.

For version history, refer to the `CHANGELOG/` directory [CHANGELOG.md:20-53](). Community adoption and production users are documented in [RESOURCES/INTHEWILD.yaml:1-245]().

## Core Capabilities

Apache Superset provides five primary operational capabilities across its frontend and backend codebases:

| Capability | Description | Primary Components / Classes |
|------------|-------------|----------------------------|
| **Dashboard Builder** | Drag-and-drop interface for creating interactive dashboards with native filters and cross-filtering | `Dashboard`, `DashboardRestApi`, React dashboard controllers in `superset-frontend/src/dashboard/` |
| **Chart Explorer** | Visual chart builder with 40+ visualization types via a pluggable plugin architecture | `Slice`, `ChartRestApi`, chart plugins in `superset-frontend/plugins/` |
| **SQL Lab** | Web-based SQL IDE with query history, result visualization, and CSV/Excel export | `Query`, `SQLLabView`, SQL Lab React components in `superset-frontend/src/SqlLab/` |
| **Semantic Layer** | Virtual datasets with computed columns, metrics, and time grain definitions | `SqlaTable`, `TableColumn`, `SqlMetric`, `superset/semantic_layers/` |
| **Alerts & Reports** | Scheduled email/Slack delivery of dashboard screenshots and chart data payloads | `ReportSchedule`, Celery tasks in `superset/tasks/` |

Sources: [pyproject.toml:36-129](), [setup.py:60-72]()

## High-Level Architecture

The following diagram illustrates Superset's end-to-end architecture, bridging natural language system concepts to exact code entities in the repository:

```mermaid
graph TB
    subgraph "Browser Client"
        Browser["Web Browser<br/>(Chrome, Firefox, Safari)"]
    end
    
    subgraph "Frontend Layer<br/>superset-frontend/"
        SpaEntry["superset-frontend/src/index.tsx<br/>Port 9000 (dev)"]
        DashboardView["DashboardContainer.tsx<br/>src/dashboard/"]
        ExploreView["ExploreViewContainer.tsx<br/>src/explore/"]
        SQLLabView["SqlLab.tsx<br/>src/SqlLab/"]
        ChartPlugins["Chart Plugins<br/>plugins/plugin-chart-*"]
        
        SpaEntry --> DashboardView
        SpaEntry --> ExploreView
        SpaEntry --> SQLLabView
        ChartPlugins --> DashboardView
        ChartPlugins --> ExploreView
    end
    
    subgraph "Backend Layer<br/>superset/"
        FlaskApp["SupersetApp<br/>superset/app.py"]
        DashboardAPI["DashboardRestApi<br/>superset/dashboards/api.py"]
        ChartAPI["ChartRestApi<br/>superset/charts/api.py"]
        DatasetAPI["DatasetRestApi<br/>superset/datasets/api.py"]
        QueryEngine["QueryContext<br/>superset/common/query_context.py"]
        SecurityMgr["SupersetSecurityManager<br/>superset/security/manager.py"]
        
        FlaskApp --> DashboardAPI
        FlaskApp --> ChartAPI
        FlaskApp --> DatasetAPI
        FlaskApp --> SecurityMgr
        DashboardAPI --> QueryEngine
        ChartAPI --> QueryEngine
        SecurityMgr --> QueryEngine
    end
    
    subgraph "Async Layer"
        WebSocketServer["WebSocket Server<br/>superset-websocket/"]
        CeleryWorkers["Celery Workers<br/>superset/tasks/scheduler.py"]
        Redis["Redis Cache<br/>Cache + Message Broker"]
        
        WebSocketServer --> Redis
        CeleryWorkers --> Redis
    end

    subgraph "AI / Agent Layer"
        MCPService["FastMCP Server<br/>superset/initialization/"]
    end
    
    subgraph "Data Layer"
        DatabaseModel["Database Model<br/>superset/models/core.py"]
        EngineSpec["BaseEngineSpec<br/>superset/db_engine_specs/base.py"]
        SqlaTable["SqlaTable<br/>superset/connectors/sqla/models.py"]
        
        DatabaseModel --> EngineSpec
        SqlaTable --> DatabaseModel
    end
    
    subgraph "External Databases"
        Postgres[(PostgreSQL)]
        MySQL[(MySQL)]
        BigQuery[(BigQuery)]
        Snowflake[(Snowflake)]
        Others[(20+ others)]
    end
    
    Browser --> SpaEntry
    SpaEntry --> FlaskApp
    FlaskApp --> WebSocketServer
    FlaskApp --> Redis
    QueryEngine --> SqlaTable
    EngineSpec --> Postgres
    EngineSpec --> MySQL
    EngineSpec --> BigQuery
    EngineSpec --> Snowflake
    EngineSpec --> Others
    FlaskApp --> CeleryWorkers
    FlaskApp --> MCPService
```

Sources: [pyproject.toml:36-129](), [setup.py:60-72]()

## Application Entry Points

Superset defines multiple entry points depending on the execution context and client transport:

### Backend Entry Points

| Entry Point | Location | Purpose |
|-------------|----------|---------|
| **WSGI Application** | `superset.app:create_app()` | Main Flask application factory |
| **CLI Commands** | `superset.cli.main:superset()` | Command-line management interface |
| **Celery Worker** | `celery` | Asynchronous background worker tasks |
| **WebSocket Server** | `superset-websocket/` | Real-time async query events (Node.js) |
| **MCP Service** | `FastMCP` | AI Agent Model Context Protocol interface |

### Frontend Entry Points

| Entry Point | Location | Bundle Output |
|-------------|----------|---------------|
| **Main SPA** | `superset-frontend/src/index.tsx` | `spa.[hash].entry.js` |
| **Embedded Mode** | `superset-frontend/src/embedded/index.tsx` | `embedded.[hash].entry.js` |

Sources: [setup.py:23-72]()

## Technology Stack

```mermaid
graph LR
    subgraph "Frontend Stack"
        React["React 18+"]
        Redux["Redux + Toolkit"]
        AntD["Ant Design 5.x"]
        ECharts["Apache ECharts"]
        DeckGL["Deck.gl"]
        Webpack["Webpack 5"]
        
        React --> Redux
        React --> AntD
        ECharts --> React
        DeckGL --> React
    end
    
    subgraph "Backend Stack"
        Flask["Flask 2.3.3"]
        SQLAlchemy["SQLAlchemy 2.0"]
        Celery["Celery 5.6.3"]
        Marshmallow["Marshmallow 3.x/4.x"]
        FastMCP["FastMCP"]
        
        Flask --> SQLAlchemy
        Flask --> Marshmallow
        Flask --> FastMCP
    end
    
    subgraph "Infrastructure"
        PostgreSQL["PostgreSQL<br/>(Metadata DB)"]
        RedisCache["Redis 5.x<br/>(Cache + Broker)"]
        Gunicorn["Gunicorn 26.2.0"]
        Docker["Docker + uv"]
        
        Flask --> PostgreSQL
        Flask --> RedisCache
        Celery --> RedisCache
        Gunicorn --> Flask
    end
    
    subgraph "Data Sources"
        SQLDBs["SQL Databases<br/>(20+ types)"]
        SQLAlchemy --> SQLDBs
    end
```

Sources: [requirements/base.txt:51-172](), [pyproject.toml:36-129]()

### Key Dependencies

**Backend:**
- **Flask 2.3.3**: Core web application framework [requirements/base.txt:108-108]()
- **Flask-AppBuilder 5.2.2**: Security, RBAC, and REST API scaffold [requirements/base.txt:123-123]()
- **SQLAlchemy 2.0**: Database abstraction layer and ORM [pyproject.toml:114-114]()
- **Celery 5.6.3**: Distributed task queue for asynchronous jobs [requirements/base.txt:51-51]()
- **Pandas 2.3.3**: Dataframe manipulation and post-processing [pyproject.toml:91-91]()
- **SQLGlot 30.x**: SQL parsing, validation, and dialect translation [pyproject.toml:120-120]()
- **uv**: Fast Python package manager [requirements/base.txt:1-2]()
- **FastMCP**: Model Context Protocol service for AI integration [pyproject.toml:161-167]()

**Infrastructure:**
- **Redis 5.0.0+**: Primary caching backend and message broker [pyproject.toml:107-107]()
- **Gunicorn 26.2.0**: Production WSGI HTTP server [requirements/base.txt:171-171]()

Sources: [requirements/base.txt:1-268](), [pyproject.toml:36-129]()

## Configuration System

Configuration is driven by `superset/config.py` and overloaded via environment variables or external configuration files.

```mermaid
graph TD
    DefaultConfig["DEFAULT_FEATURE_FLAGS<br/>superset/config.py"]
    SupersetConfig["SUPERSET_CONFIG environment variable<br/>Points to custom config file"]
    CustomConfig["superset_config.py<br/>User overrides"]
    EnvVars["Environment Variables<br/>SUPERSET_SECRET_KEY, etc."]
    
    DefaultConfig -->|"Loaded first"| SupersetConfig
    SupersetConfig -->|"Imported via python import"| CustomConfig
    EnvVars -->|"Highest priority override"| CustomConfig
    
    CustomConfig --> RuntimeConfig["Runtime Configuration<br/>flask.current_app.config"]
```

Key configuration areas:

| Category | Key Settings | File Reference |
|----------|-------------|------------------|
| **Database** | `SQLALCHEMY_DATABASE_URI` | [pyproject.toml:114-114]() |
| **Caching** | `CACHE_CONFIG`, `DATA_CACHE_CONFIG` | [requirements/base.txt:129-130]() |
| **Security** | `AUTH_TYPE`, `SECRET_KEY` | [requirements/base.txt:123-127]() |
| **Async Tasks** | `CELERY_CONFIG` | [requirements/base.txt:51-51]() |

Sources: [pyproject.toml:36-129](), [requirements/base.txt:51-172]()

## Request Flow Architecture

The following sequence diagram illustrates how a chart data request flows from the React frontend to the target SQL database:

```mermaid
sequenceDiagram
    participant Browser as "Web Browser"
    participant FlaskAPI as "ChartDataRestApi<br/>superset/charts/api.py"
    participant Security as "SupersetSecurityManager<br/>superset/security/manager.py"
    participant QueryCtx as "QueryContext<br/>superset/common/query_context.py"
    participant Cache as "Redis Cache"
    participant EngineSpec as "BaseEngineSpec<br/>superset/db_engine_specs/base.py"
    participant Database as "External SQL Database"
    
    Browser->>FlaskAPI: "POST /api/v1/chart/data"
    FlaskAPI->>Security: "check permissions (RBAC + RLS)"
    Security-->>FlaskAPI: "authorized"
    
    FlaskAPI->>QueryCtx: "QueryContext.get_payload()"
    QueryCtx->>Cache: "check cache key"
    
    alt Cache Hit
        Cache-->>QueryCtx: "cached results payload"
        QueryCtx-->>FlaskAPI: "return data"
        FlaskAPI-->>Browser: "JSON response"
    else Cache Miss
        QueryCtx->>EngineSpec: "execute_sql()"
        EngineSpec->>Database: "SQL query execution"
        Database-->>EngineSpec: "Raw ResultSet"
        EngineSpec->>EngineSpec: "process_data() via pandas"
        EngineSpec-->>QueryCtx: "DataFrame result"
        QueryCtx->>Cache: "store cached payload"
        QueryCtx-->>FlaskAPI: "return data"
        FlaskAPI-->>Browser: "JSON response"
    end
```

Sources: [pyproject.toml:36-129](), [requirements/base.txt:123-127]()

## Key Architectural Patterns

### 1. Database Engine Abstraction
Superset utilizes `BaseEngineSpec` [pyproject.toml:120-120]() to encapsulate database-specific SQL dialect translation, connection properties, and query execution quirks across 20+ supported databases.

### 2. Security Model (RBAC & RLS)
Security is coordinated via `SupersetSecurityManager`, extending Flask-AppBuilder to handle granular Role-Based Access Control and Row-Level Security filters.

### 3. Asynchronous Task Execution
Background workers leverage Celery and Redis to handle long-running queries, alert schedules, and asynchronous report generation.

Sources: [requirements/base.txt:51-127](), [pyproject.toml:36-129]()

---

# Page: Architecture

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

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [superset-frontend/packages/superset-ui-chart-controls/src/utils/D3Formatting.ts](superset-frontend/packages/superset-ui-chart-controls/src/utils/D3Formatting.ts)
- [superset-frontend/packages/superset-ui-core/package.json](superset-frontend/packages/superset-ui-core/package.json)
- [superset-frontend/packages/superset-ui-core/src/number-format/factories/createLengthFormatter.ts](superset-frontend/packages/superset-ui-core/src/number-format/factories/createLengthFormatter.ts)
- [superset-frontend/packages/superset-ui-core/src/number-format/factories/createMemoryFormatter.ts](superset-frontend/packages/superset-ui-core/src/number-format/factories/createMemoryFormatter.ts)
- [superset-frontend/packages/superset-ui-core/src/number-format/factories/createThroughputFormatter.ts](superset-frontend/packages/superset-ui-core/src/number-format/factories/createThroughputFormatter.ts)
- [superset-frontend/packages/superset-ui-core/src/number-format/index.ts](superset-frontend/packages/superset-ui-core/src/number-format/index.ts)
- [superset-frontend/packages/superset-ui-core/test/number-format/factories/createLengthFormatter.test.ts](superset-frontend/packages/superset-ui-core/test/number-format/factories/createLengthFormatter.test.ts)
- [superset-frontend/packages/superset-ui-core/test/number-format/factories/createMemoryFormatter.test.ts](superset-frontend/packages/superset-ui-core/test/number-format/factories/createMemoryFormatter.test.ts)
- [superset-frontend/packages/superset-ui-core/test/number-format/factories/createThroughputFormatter.test.ts](superset-frontend/packages/superset-ui-core/test/number-format/factories/createThroughputFormatter.test.ts)
- [superset-frontend/packages/superset-ui-core/test/number-format/index.test.ts](superset-frontend/packages/superset-ui-core/test/number-format/index.test.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/package.json](superset-frontend/plugins/plugin-chart-ag-grid-table/package.json)
- [superset-frontend/plugins/plugin-chart-cartodiagram/package.json](superset-frontend/plugins/plugin-chart-cartodiagram/package.json)
- [superset-frontend/plugins/plugin-chart-echarts/package.json](superset-frontend/plugins/plugin-chart-echarts/package.json)
- [superset-frontend/plugins/plugin-chart-handlebars/package.json](superset-frontend/plugins/plugin-chart-handlebars/package.json)
- [superset-frontend/plugins/plugin-chart-partition/package.json](superset-frontend/plugins/plugin-chart-partition/package.json)
- [superset-frontend/plugins/plugin-chart-pivot-table/package.json](superset-frontend/plugins/plugin-chart-pivot-table/package.json)
- [superset-frontend/plugins/plugin-chart-point-cluster-map/package.json](superset-frontend/plugins/plugin-chart-point-cluster-map/package.json)
- [superset-frontend/plugins/plugin-chart-table/package.json](superset-frontend/plugins/plugin-chart-table/package.json)
- [superset-frontend/plugins/preset-chart-deckgl/package.json](superset-frontend/plugins/preset-chart-deckgl/package.json)
- [superset-frontend/src/components/Datasource/components/DatasourceEditor/tests/DatasourceEditorMetricFormatWarning.test.tsx](superset-frontend/src/components/Datasource/components/DatasourceEditor/tests/DatasourceEditorMetricFormatWarning.test.tsx)
- [superset-frontend/src/constants.test.ts](superset-frontend/src/constants.test.ts)
- [superset-frontend/src/constants.ts](superset-frontend/src/constants.ts)
- [superset-frontend/src/dashboard/hooks/useDownloadScreenshot.test.ts](superset-frontend/src/dashboard/hooks/useDownloadScreenshot.test.ts)
- [superset-frontend/src/dashboard/hooks/useDownloadScreenshot.ts](superset-frontend/src/dashboard/hooks/useDownloadScreenshot.ts)
- [superset-frontend/src/setup/setupFormatters.test.ts](superset-frontend/src/setup/setupFormatters.test.ts)
- [superset-frontend/src/setup/setupFormatters.ts](superset-frontend/src/setup/setupFormatters.ts)
- [superset-frontend/src/types/bootstrapTypes.ts](superset-frontend/src/types/bootstrapTypes.ts)

</details>



## Overview

Apache Superset's frontend is a React 18-based single-page application built using TypeScript and Webpack 5. The codebase is organized as a monorepo at `superset-frontend/` using npm workspaces and Lerna for managing multiple packages [superset-frontend/package.json:34-38](). The architecture emphasizes modularity through separate packages for core UI components (`packages/superset-ui-core/`) and chart plugins (`plugins/`).

The build system generates static assets that are served by the Flask backend from `superset/static/assets/`. Webpack produces multiple entry bundles [superset-frontend/package.json:41-43]():
- `spa` - Main application entry point.
- `menu` - Top navigation and menu systems.
- `embedded` - Embedded dashboard SDK and runtime.
- `theme` - Global styles and theme definitions.

The frontend communicates with the Flask backend via REST APIs and receives real-time updates through a Node.js WebSocket server for async query progress.

Sources:
- [superset-frontend/package.json:1-160]()
- [superset-frontend/package-lock.json:1-15]()

## Package Structure and Monorepo Organization

The frontend follows a monorepo pattern managed by npm workspaces [superset-frontend/package.json:34-38](). The monorepo consists of three workspace categories: `packages/*`, `plugins/*`, and `src/setup/*`.

**Monorepo Directory Structure**

```mermaid
graph TB
    root["superset-frontend/"]
    
    root --> packages["packages/"]
    root --> plugins["plugins/"]
    root --> src["src/"]
    root --> nodeModules["node_modules/"]
    
    packages --> supersetCore["superset-core/<br/>@apache-superset/core"]
    packages --> supersetUICore["superset-ui-core/<br/>@superset-ui/core"]
    packages --> chartControls["superset-ui-chart-controls/<br/>@superset-ui/chart-controls"]
    packages --> switchboard["superset-ui-switchboard/<br/>@superset-ui/switchboard"]
    packages --> generator["generator-superset/<br/>@superset-ui/generator-superset"]
    
    plugins --> echarts["plugin-chart-echarts/<br/>@superset-ui/plugin-chart-echarts"]
    plugins --> table["plugin-chart-table/<br/>@superset-ui/plugin-chart-table"]
    plugins --> agGrid["plugin-chart-ag-grid-table/<br/>@superset-ui/plugin-chart-ag-grid-table"]
    plugins --> legacyPresets["legacy-preset-chart-nvd3"]
    
    src --> views["views/"]
    src --> dashboard["dashboard/"]
    src --> explore["explore/"]
    src --> sqlLab["SqlLab/"]
    
    root --> config["Configuration Files"]
    config --> packageJson["package.json"]
    config --> lerna["lerna.json"]
```

Sources:
- [superset-frontend/package.json:34-38]()
- [superset-frontend/package-lock.json:11-15]()

### Core Packages

| Package | Purpose |
|---------|---------|
| `@apache-superset/core` | Shared UI elements, APIs, and utility functions [superset-frontend/packages/superset-core/package.json:4-5](). Includes modules for `authentication`, `chat`, `navigation`, and `theme` [superset-frontend/packages/superset-core/package.json:22-65](). |
| `@superset-ui/core` | Core utilities, theming, data formatting, and visualization primitives [superset-frontend/packages/superset-ui-core/package.json:4-21](). |
| `@superset-ui/chart-controls` | Reusable chart configuration controls for the Explore view [superset-frontend/package.json:52](). |
| `@superset-ui/switchboard` | PostMessage API for communication in embedded scenarios [superset-frontend/package.json:73](). |
| `@superset-ui/generator-superset` | Scaffolder for Superset plugins using Yeoman [superset-frontend/packages/generator-superset/package.json:4-9](). |

### Chart Plugin Packages

Chart plugins are separate npm packages in `superset-frontend/plugins/` that implement standard visualization interfaces:

- **ECharts Family** (`plugin-chart-echarts`): Core visualizations including timeseries and bar charts [superset-frontend/plugins/plugin-chart-echarts/package.json:4]().
- **Table Visualizations**: `plugin-chart-table` [superset-frontend/plugins/plugin-chart-table/package.json:4](), `plugin-chart-pivot-table` [superset-frontend/plugins/plugin-chart-pivot-table/package.json:4](), and `plugin-chart-ag-grid-table` [superset-frontend/package.json:64]().
- **Custom Renderers**: `plugin-chart-handlebars` for template-based rendering [superset-frontend/plugins/plugin-chart-handlebars/package.json:4]().

Sources:
- [superset-frontend/package.json:52-73]()
- [superset-frontend/packages/superset-ui-core/package.json:1-134]()
- [superset-frontend/packages/superset-core/package.json:1-130]()

## Application Bootstrap and Data Flow

The application initializes through several context providers that manage global state, theming, and error boundaries.

**Application Bootstrap Pipeline**

```mermaid
graph TD
    entry["App.tsx"]
    
    entry --> rootProvider["RootContextProviders"]
    
    subgraph "Context Stack"
        rootProvider --> errorBoundary["ErrorBoundary"]
        errorBoundary --> reduxProvider["Redux Provider"]
        reduxProvider --> themeController["ThemeController"]
        themeController --> themeProvider["ThemeProvider"]
    end
    
    themeProvider --> router["React Router"]
    router --> dashboard["DashboardContainer"]
```

The application entry point is managed via view rendering pipelines that bootstrap the React tree [superset-frontend/package.json:41-43](). It wraps the entire application with `RootContextProviders`, which sets up error boundaries, Redux state stores, and the theming context.

### Theme Management
The `ThemeController` manages the application's visual state, coordinating between system-defined themes and user preferences [superset-frontend/src/theme/ThemeController.ts:25-40](). It utilizes the `ThemeProvider` to inject Emotion-based theme variables into the component tree [superset-frontend/src/theme/ThemeProvider.tsx:30-45]().

### Data Masking and Filters
Data flow within dashboards is governed by active filters and data masking. The system calculates effective form data for charts by combining native filter state and cross-filter parameters [superset-frontend/src/dashboard/util/charts/getFormDataWithExtraFilters.ts:25-45]().

Sources:
- [superset-frontend/src/theme/ThemeController.ts:25-40]()
- [superset-frontend/src/theme/ThemeProvider.tsx:30-45]()
- [superset-frontend/src/dashboard/util/charts/getFormDataWithExtraFilters.ts:25-45]()

## Core Technology Stack

### Runtime Dependencies

The application relies on a modern React ecosystem:
- **UI Framework**: React 18.3.0 [superset-frontend/package.json:121](), Ant Design [superset-frontend/package.json:83](), and Emotion for CSS-in-JS [superset-frontend/package.json:30-32]().
- **State Management**: Redux Toolkit [superset-frontend/package.json:47]() and Redux [superset-frontend/package.json:143]().
- **Visualization**: ECharts [superset-frontend/package.json:91](), Deck.gl [superset-frontend/package.json:19-25](), and D3 scales/formats [superset-frontend/package.json:87]().
- **Data Handling**: Lodash [superset-frontend/package.json:108](), Day.js [superset-frontend/package.json:88](), and Immer [superset-frontend/package.json:102]().

### Development and Quality Tools

- **Linter**: `oxlint` for high-performance static analysis [superset-frontend/package.json:56]().
- **Bundler**: Webpack 5 configured for production and development modes [superset-frontend/package.json:41-42]().
- **Testing**: Jest for unit/integration tests [superset-frontend/package.json:87]() and Playwright for E2E testing [superset-frontend/package.json:75-79]().
- **Documentation**: Storybook for component isolation [superset-frontend/package.json:83]().

Sources:
- [superset-frontend/package.json:39-160]()
- [superset-frontend/package-lock.json:1-160]()

## Build System and Scripts

The build system is orchestrated through npm scripts in the root `package.json`. It supports standard development workflows including hot reloading and type checking.

| Script | Command | Purpose |
|--------|---------|---------|
| `build` | `webpack --mode production` | Production bundle generation [superset-frontend/package.json:41](). |
| `dev` | `webpack --mode development --watch` | Development mode with file watching [superset-frontend/package.json:52](). |
| `dev-server` | `webpack-dev-server --mode development` | Local dev server with Hot Module Replacement (HMR) [superset-frontend/package.json:53](). |
| `type` | `tsc --noEmit` | TypeScript type checking [superset-frontend/package.json:89](). |
| `lint` | `oxlint --config oxlint.json` | High-speed linting [superset-frontend/package.json:56](). |

The monorepo lifecycle is managed by Lerna, particularly for versioning and publishing the plugin packages [superset-frontend/package.json:69-74]().

Sources:
- [superset-frontend/package.json:39-92]()

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [RESOURCES/STANDARD_ROLES.md](RESOURCES/STANDARD_ROLES.md)
- [UPDATING.md](UPDATING.md)
- [docs/static/feature-flags.json](docs/static/feature-flags.json)
- [superset-frontend/packages/superset-ui-core/src/utils/featureFlags.ts](superset-frontend/packages/superset-ui-core/src/utils/featureFlags.ts)
- [superset-frontend/src/embedded/originValidation.test.ts](superset-frontend/src/embedded/originValidation.test.ts)
- [superset-frontend/src/embedded/originValidation.ts](superset-frontend/src/embedded/originValidation.ts)
- [superset-frontend/src/preamble.test.ts](superset-frontend/src/preamble.test.ts)
- [superset-frontend/src/preamble.ts](superset-frontend/src/preamble.ts)
- [superset-frontend/src/views/routes.tsx](superset-frontend/src/views/routes.tsx)
- [superset/config.py](superset/config.py)
- [superset/connectors/sqla/models.py](superset/connectors/sqla/models.py)
- [superset/db_engine_specs/base.py](superset/db_engine_specs/base.py)
- [superset/db_engine_specs/bigquery.py](superset/db_engine_specs/bigquery.py)
- [superset/db_engine_specs/postgres.py](superset/db_engine_specs/postgres.py)
- [superset/db_engine_specs/snowflake.py](superset/db_engine_specs/snowflake.py)
- [superset/embedded/view.py](superset/embedded/view.py)
- [superset/initialization/__init__.py](superset/initialization/__init__.py)
- [superset/jinja_context.py](superset/jinja_context.py)
- [superset/migrations/versions/2026-07-31_10-00_16755d4ca4ae_drop__customer_location_uc_take_2.py](superset/migrations/versions/2026-07-31_10-00_16755d4ca4ae_drop__customer_location_uc_take_2.py)
- [superset/migrations/versions/2026-09-03_00-00_b3e9c1a75d24_retire_semantic_layer_views_connections_pvms.py](superset/migrations/versions/2026-09-03_00-00_b3e9c1a75d24_retire_semantic_layer_views_connections_pvms.py)
- [superset/models/helpers.py](superset/models/helpers.py)
- [superset/models/sql_lab.py](superset/models/sql_lab.py)
- [superset/queries/saved_queries/api.py](superset/queries/saved_queries/api.py)
- [superset/queries/saved_queries/filters.py](superset/queries/saved_queries/filters.py)
- [superset/security/manager.py](superset/security/manager.py)
- [superset/templates/superset/spa.html](superset/templates/superset/spa.html)
- [superset/translations/utils.py](superset/translations/utils.py)
- [superset/utils/core.py](superset/utils/core.py)
- [superset/views/base.py](superset/views/base.py)
- [superset/views/core.py](superset/views/core.py)
- [superset/views/css_templates.py](superset/views/css_templates.py)
- [superset/views/dashboard/views.py](superset/views/dashboard/views.py)
- [superset/views/log/api.py](superset/views/log/api.py)
- [superset/views/log/schemas.py](superset/views/log/schemas.py)
- [tests/integration_tests/cache_tests.py](tests/integration_tests/cache_tests.py)
- [tests/integration_tests/conftest.py](tests/integration_tests/conftest.py)
- [tests/integration_tests/core_tests.py](tests/integration_tests/core_tests.py)
- [tests/integration_tests/dashboard_tests.py](tests/integration_tests/dashboard_tests.py)
- [tests/integration_tests/dashboards/security/security_dataset_tests.py](tests/integration_tests/dashboards/security/security_dataset_tests.py)
- [tests/integration_tests/datasource_tests.py](tests/integration_tests/datasource_tests.py)
- [tests/integration_tests/db_engine_specs/base_engine_spec_tests.py](tests/integration_tests/db_engine_specs/base_engine_spec_tests.py)
- [tests/integration_tests/db_engine_specs/bigquery_tests.py](tests/integration_tests/db_engine_specs/bigquery_tests.py)
- [tests/integration_tests/embedded/test_view.py](tests/integration_tests/embedded/test_view.py)
- [tests/integration_tests/log_api_tests.py](tests/integration_tests/log_api_tests.py)
- [tests/integration_tests/queries/saved_queries/api_tests.py](tests/integration_tests/queries/saved_queries/api_tests.py)
- [tests/integration_tests/queries/saved_queries/commands_tests.py](tests/integration_tests/queries/saved_queries/commands_tests.py)
- [tests/integration_tests/security/guest_token_security_tests.py](tests/integration_tests/security/guest_token_security_tests.py)
- [tests/integration_tests/security_tests.py](tests/integration_tests/security_tests.py)
- [tests/integration_tests/sqla_models_tests.py](tests/integration_tests/sqla_models_tests.py)
- [tests/integration_tests/superset_test_config.py](tests/integration_tests/superset_test_config.py)
- [tests/integration_tests/superset_test_config_thumbnails.py](tests/integration_tests/superset_test_config_thumbnails.py)
- [tests/integration_tests/utils_tests.py](tests/integration_tests/utils_tests.py)
- [tests/unit_tests/connectors/sqla/models_test.py](tests/unit_tests/connectors/sqla/models_test.py)
- [tests/unit_tests/db_engine_specs/test_base.py](tests/unit_tests/db_engine_specs/test_base.py)
- [tests/unit_tests/db_engine_specs/test_bigquery.py](tests/unit_tests/db_engine_specs/test_bigquery.py)
- [tests/unit_tests/db_engine_specs/test_postgres.py](tests/unit_tests/db_engine_specs/test_postgres.py)
- [tests/unit_tests/db_engine_specs/test_snowflake.py](tests/unit_tests/db_engine_specs/test_snowflake.py)
- [tests/unit_tests/extension_tests.py](tests/unit_tests/extension_tests.py)
- [tests/unit_tests/jinja_context_test.py](tests/unit_tests/jinja_context_test.py)
- [tests/unit_tests/models/helpers_test.py](tests/unit_tests/models/helpers_test.py)
- [tests/unit_tests/models/sql_lab_test.py](tests/unit_tests/models/sql_lab_test.py)
- [tests/unit_tests/models/test_time_filter_timezone.py](tests/unit_tests/models/test_time_filter_timezone.py)
- [tests/unit_tests/security/manager_test.py](tests/unit_tests/security/manager_test.py)
- [tests/unit_tests/translations/__init__.py](tests/unit_tests/translations/__init__.py)
- [tests/unit_tests/translations/utils_test.py](tests/unit_tests/translations/utils_test.py)
- [tests/unit_tests/utils/test_core.py](tests/unit_tests/utils/test_core.py)
- [tests/unit_tests/views/test_base.py](tests/unit_tests/views/test_base.py)
- [tests/unit_tests/views/test_bootstrap_auth.py](tests/unit_tests/views/test_bootstrap_auth.py)

</details>



## Purpose and Scope

This document covers the backend architecture of Apache Superset, focusing on the Flask-based server-side components, configuration system, security framework, database abstraction layer, query processing engine, and background task processing. The backend serves as the core engine handling authentication, data connections, API endpoints, and orchestrating asynchronous query execution via the Global Task Framework (GTF).

For information about the frontend React application and build system, see [Frontend Architecture](#2.1). For details on real-time communication features, see [Real-time Communication](#2.5). For data flow and query processing specifics, see [Data Flow and Query Processing](#2.4).

Sources: [superset/config.py:17-22](), [UPDATING.md:27-53]()

## Architecture Overview

Superset's backend follows a layered architecture pattern built on Flask and Flask-AppBuilder. The system is organized into distinct layers: configuration, security, REST APIs, query processing and execution, database abstraction, and data models.

### High-Level Backend Architecture

```mermaid
graph TB
    subgraph ConfigLayer["Configuration Layer"]
        ConfigPy["superset/config.py<br/>Global settings"]
        FeatureFlags["FEATURE_FLAGS<br/>140+ toggles"]
        CacheConfig["Cache Manager<br/>Multi-layer caching"]
    end
    
    subgraph SecurityLayer["Security Layer"]
        SecurityMgr["SupersetSecurityManager<br/>RBAC + RLS"]
        AuthSystems["Auth Backends<br/>DB, LDAP, OAuth"]
        GuestUsers["GuestUser<br/>Embedded analytics"]
    end
    
    subgraph APILayer["API Layer"]
        DashboardAPI["DashboardRestApi"]
        ChartAPI["ChartRestApi"]
        DatasetAPI["DatasetRestApi"]
        DatabaseAPI["DatabaseRestApi"]
        ChartDataAPI["ChartDataRestApi"]
    end
    
    subgraph QueryProcessing["Query Processing"]
        QueryContext["QueryContext<br/>Modern architecture"]
        GTF["Global Task Framework (GTF)<br/>Async execution"]
        Explorable["Explorable Interface"]
    end
    
    subgraph DatabaseAbstraction["Database Abstraction"]
        BaseSpec["BaseEngineSpec"]
        PostgresSpec["PostgresEngineSpec"]
        BigQuerySpec["BigQueryEngineSpec"]
        TrinoSpec["TrinoEngineSpec"]
        OtherSpecs["20+ other engines"]
    end
    
    subgraph DataModels["Data Models"]
        Dashboard["Dashboard"]
        Slice["Slice (Chart)"]
        SqlaTable["SqlaTable (Dataset)"]
        Database["Database<br/>+ SSH Tunnels"]
    end
    
    ConfigPy --> FeatureFlags
    ConfigPy --> SecurityMgr
    ConfigPy --> CacheConfig
    
    SecurityMgr --> AuthSystems
    SecurityMgr --> GuestUsers
    
    DashboardAPI --> Dashboard
    ChartAPI --> Slice
    DatasetAPI --> SqlaTable
    DatabaseAPI --> Database
    ChartDataAPI --> QueryContext
    
    QueryContext --> GTF
    GTF --> Explorable
    
    Explorable --> SqlaTable
    SqlaTable --> Database
    
    Database --> BaseSpec
    BaseSpec --> PostgresSpec
    BaseSpec --> BigQuerySpec
    BaseSpec --> TrinoSpec
    BaseSpec --> OtherSpecs
    
    SecurityMgr --> GTF
    CacheConfig --> GTF
```

The architecture implements clear separation of concerns across layers:

| Layer | Key Components | Responsibility |
|-------|---------------|----------------|
| Configuration | `config.py`, Feature Flags | Global settings, feature toggles [superset/config.py:17-22]() |
| Security | `SupersetSecurityManager` | Authentication, authorization, RLS, guest tokens [superset/security/manager.py:35-46]() |
| API | REST API classes (FAB / Marshmallow) | HTTP request handling, validation [superset/initialization/__init__.py:160-181]() |
| Query Processing | `QueryContext`, Global Task Framework (GTF) | Query orchestration, synchronous and async execution [UPDATING.md:27-36]() |
| Database Abstraction | `BaseEngineSpec` subclasses | Database-specific SQL dialect translation, reflection [superset/db_engine_specs/base.py:129-160]() |
| Data Models | SQLAlchemy ORM models (`Model`) | Data persistence, relationships [superset/connectors/sqla/models.py:175-223]() |

Sources: [superset/config.py:1-100](), [superset/security/manager.py:20-100](), [superset/connectors/sqla/models.py:1-100](), [UPDATING.md:27-53]()

## Flask Application Structure

The backend is organized as a Flask application with Flask-AppBuilder (FAB) providing the foundation for views, security, and database management. The main application is initialized via the `SupersetAppInitializer` class.

```mermaid
graph TB
    subgraph AppInit["Application Initialization"]
        SupersetApp["SupersetApp"]
        Initializer["SupersetAppInitializer"]
        AppBuilder["flask_appbuilder.appbuilder"]
    end
    
    subgraph CoreViews["Core Views"]
        Superset["superset.views.core.Superset"]
        BaseSupersetView["BaseSupersetView"]
        ExploreView["ExploreView"]
        ApiViews["REST API Views"]
    end
    
    subgraph SecurityLayer["Security Layer"]
        SecurityManager["SupersetSecurityManager"]
        Auth["Authentication"]
        Permissions["Permission System"]
    end
    
    subgraph Extensions["Extensions"]
        DB["SQLAlchemy (db)"]
        Cache["cache_manager"]
        Celery["celery_app"]
        Migrate["flask_migrate"]
    end
    
    SupersetApp --> Initializer
    Initializer --> AppBuilder
    AppBuilder --> Superset
    Superset --> BaseSupersetView
    BaseSupersetView --> ExploreView
    BaseSupersetView --> ApiViews
    AppBuilder --> SecurityManager
    SecurityManager --> Auth
    SecurityManager --> Permissions
    SupersetApp --> DB
    SupersetApp --> Cache
    SupersetApp --> Celery
    SupersetApp --> Migrate
```

Key components of the application initialization and view routing include:
- **SupersetApp**: Main Flask application instance container.
- **SupersetAppInitializer**: Manages configuration validation, database URI resolution, Celery setup with `AppContextTask`, and registration of REST APIs and views [superset/initialization/__init__.py:83-151]().
- **BaseSupersetView**: Base class for Superset views supplying common bootstrap payloads and error handling wrappers [superset/views/base.py:86-103]().
- **Superset View**: Core controller handling frontend exploration entry points, slice redirects, and localized packs [superset/views/core.py:124-152]().

Sources: [superset/initialization/__init__.py:83-180](), [superset/views/core.py:134-182](), [superset/views/base.py:1-130]()

## Configuration System

Superset's configuration system uses `superset/config.py` as the default baseline, which can be overridden by supplying a `superset_config.py` module via `PYTHONPATH` [superset/config.py:17-21]().

| Configuration Category | Key Symbols | Description |
|------------------------|-------------|-------------|
| Core Settings | `superset/config.py` | Default application settings and paths [superset/config.py:17-22]() |
| Custom Overrides | `superset_config` | User overrides loaded at runtime [superset/config.py:19-21]() |
| Feature Flags | `FEATURE_FLAGS` | Dictionary controlling experimental and optional features |
| Database | `SQLALCHEMY_DATABASE_URI` | SQLAlchemy connection URI for metadata DB [superset/initialization/__init__.py:105-118]() |
| Distributed Coordination | `DISTRIBUTED_COORDINATION_CONFIG` | Redis settings for locks, pub/sub, and GTF state [UPDATING.md:62-67]() |
| Frontend Settings | `FRONTEND_CONF_KEYS` | Whitelist of config values exposed to the SPA client [superset/views/base.py:80-141]() |

Sources: [superset/config.py:17-183](), [superset/initialization/__init__.py:98-118](), [UPDATING.md:62-67]()

## Security Architecture

Superset extends Flask-AppBuilder's security layer to implement robust Role-Based Access Control (RBAC), Row-Level Security (RLS), polymorphic Subject references, and embedded guest token authorization.

```mermaid
graph TB
    subgraph SecurityMgr["Security Manager"]
        SupersetSecurityManager["superset.security.manager.SupersetSecurityManager"]
        RoleBasedAccess["RBAC System"]
        PermissionSystem["PermissionView System"]
    end
    
    subgraph AuthMethods["Authentication Methods"]
        DBAuth["AUTH_DB"]
        OAuthAuth["AUTH_OAuth"]
        SAMLAuth["AUTH_SAML"]
        GuestAuth["GuestToken (JWT)"]
    end
    
    subgraph Authorization["Authorization"]
        Roles["Role Model"]
        Permissions["Permission Model"]
        ViewMenus["ViewMenu Model"]
        DataAccess["datasource_access"]
    end
    
    subgraph RLS["Row Level Security"]
        RLSFilters["RowLevelSecurityFilter"]
        SQLFiltering["apply_rls()"]
        JinjaRLS["process_jinja_sql()"]
    end
    
    SupersetSecurityManager --> RoleBasedAccess
    SupersetSecurityManager --> PermissionSystem
    RoleBasedAccess --> DBAuth
    RoleBasedAccess --> OAuthAuth
    RoleBasedAccess --> SAMLAuth
    RoleBasedAccess --> GuestAuth
    PermissionSystem --> Roles
    PermissionSystem --> Permissions
    PermissionSystem --> ViewMenus
    PermissionSystem --> DataAccess
    DataAccess --> RLSFilters
    RLSFilters --> SQLFiltering
    RLSFilters --> JinjaRLS
```

Key security mechanisms include:
- **SupersetSecurityManager**: Coordinates authentication pipelines, permission validation, and audit logging [superset/security/manager.py:35-46]().
- **Guest Tokens & Embedded Analytics**: Issues scoped JWT tokens allowing guest users (`GuestUser`) limited access to dashboards, charts, and associated datasets, requiring explicit `can_read Task` and `can_read Realtime` grants for asynchronous rendering [UPDATING.md:78-86]().
- **Row-Level Security (RLS)**: Enforces dynamic predicate filtering on datasets using `apply_rls()` and `RowLevelSecurityFilter` [superset/models/helpers.py:159]().
- **Subject Resolution**: Evaluates dataset editors and resource ownership through extensible resolvers (`get_extra_editor_subject_ids`) [superset/security/manager.py:151-171]().

Sources: [superset/security/manager.py:35-203](), [superset/models/helpers.py:159](), [UPDATING.md:78-86]()

## Database Abstraction Layer

The database abstraction layer normalizes SQL generation, dialect behaviors, metadata reflection, and connection properties across dozens of disparate SQL dialects via `BaseEngineSpec` [superset/db_engine_specs/base.py:162-202]().

```mermaid
graph TB
    subgraph EngineSpecPlugin["Engine Spec Plugin System"]
        BaseEngineSpec["superset.db_engine_specs.base.BaseEngineSpec"]
        EngineRegistry["get_available_engine_specs()"]
    end
    
    subgraph SpecImplementations["Spec Implementations"]
        PostgresSpec["PostgresEngineSpec"]
        BigQuerySpec["BigQueryEngineSpec"]
        TrinoSpec["TrinoEngineSpec"]
        PrestoSpec["PrestoBaseEngineSpec"]
        GSheetsSpec["GSheetsEngineSpec"]
    end
    
    subgraph SpecCapabilities["Engine Spec Capabilities"]
        SQLGeneration["time_grain_expressions"]
        TypeMapping["column_type_mappings"]
        ConnectionHandling["adjust_engine_params()"]
        MetadataOps["get_columns()"]
    end
    
    BaseEngineSpec --> EngineRegistry
    EngineRegistry --> PostgresSpec
    EngineRegistry --> BigQuerySpec
    EngineRegistry --> TrinoSpec
    EngineRegistry --> PrestoSpec
    EngineRegistry --> GSheetsSpec
    
    BaseEngineSpec --> SQLGeneration
    BaseEngineSpec --> TypeMapping
    BaseEngineSpec --> ConnectionHandling
    BaseEngineSpec --> MetadataOps
```

Key classes and responsibilities:
- **BaseEngineSpec**: Base class providing default dialect translation, timestamp expression compilation (`TimestampExpression`), and error handling [superset/db_engine_specs/base.py:162-192]().
- **Engine Plugins**: Specialized subclasses (e.g., PostgreSQL, BigQuery, Snowflake, Trino) customize type mappings, SQL pagination, and OAuth2 authentication flows.

Sources: [superset/db_engine_specs/base.py:129-202](), [tests/unit_tests/db_engine_specs/test_base.py:1-50]()

## Query Processing Engine and Global Task Framework

Superset handles data exploration queries through `QueryContext` and `QueryObject` abstractions, supported by `sqlglot`-based parsing (`SQLScript`, `SQLStatement`) [superset/models/helpers.py:118](). 

As documented in `UPDATING.md`, Global Async Queries (GAQ) are re-platformed onto the **Global Task Framework (GTF)** [UPDATING.md:27-35](). Async chart data requests execute as distributed GTF tasks using Redis-backed distributed coordination (`DISTRIBUTED_COORDINATION_CONFIG`). Clients poll completion status via `GET /api/v1/task/status_changes` or receive real-time updates via the WebSocket transport (`realtime` Pub/Sub channel).

Sources: [superset/models/helpers.py:118](), [UPDATING.md:27-53]()

## REST APIs and Command Pattern

Superset REST APIs are built using Flask-AppBuilder and Marshmallow serialization schemas. Business logic is strictly separated from HTTP presentation by implementing the **Command Pattern** (e.g., in `superset/commands/`), ensuring reusable, testable transaction workflows for dashboards, datasets, databases, and permalinks.

Sources: [superset/initialization/__init__.py:160-184](), [superset/views/core.py:53-70]()

## Background Processing (Celery & Scheduled Tasks)

Background tasks—such as report execution, asynchronous query execution via GTF, and cache warming—are managed through Celery workers and beat schedulers.
- **CELERY_CONFIG**: Configures broker and result backends.
- **AppContextTask**: Guarantees that every background task execution acquires a valid Flask application context (`with superset_app.app_context():`) before accessing SQLAlchemy sessions [superset/initialization/__init__.py:145-171]().

Sources: [superset/initialization/__init__.py:145-171](), [UPDATING.md:27-53]()

---

# Page: Security Model

# Security Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [RESOURCES/STANDARD_ROLES.md](RESOURCES/STANDARD_ROLES.md)
- [UPDATING.md](UPDATING.md)
- [docs/admin_docs/configuration/aws-iam.mdx](docs/admin_docs/configuration/aws-iam.mdx)
- [docs/admin_docs/configuration/importing-exporting-datasources.mdx](docs/admin_docs/configuration/importing-exporting-datasources.mdx)
- [docs/admin_docs/configuration/mcp-server.mdx](docs/admin_docs/configuration/mcp-server.mdx)
- [docs/admin_docs/configuration/sql-templating.mdx](docs/admin_docs/configuration/sql-templating.mdx)
- [docs/admin_docs/installation/pypi.mdx](docs/admin_docs/installation/pypi.mdx)
- [docs/admin_docs/security/security.mdx](docs/admin_docs/security/security.mdx)
- [docs/admin_docs_versioned_docs/version-6.1.0/installation/pypi.mdx](docs/admin_docs_versioned_docs/version-6.1.0/installation/pypi.mdx)
- [docs/developer_docs/contributing/development-setup.md](docs/developer_docs/contributing/development-setup.md)
- [docs/developer_docs/contributing/issue-reporting.md](docs/developer_docs/contributing/issue-reporting.md)
- [docs/developer_docs/extensions/extension-points/chat.md](docs/developer_docs/extensions/extension-points/chat.md)
- [docs/developer_docs/sidebars.js](docs/developer_docs/sidebars.js)
- [docs/docs/using-superset/exploring-data.mdx](docs/docs/using-superset/exploring-data.mdx)
- [docs/docs/using-superset/using-ai-with-superset.mdx](docs/docs/using-superset/using-ai-with-superset.mdx)
- [docs/static/feature-flags.json](docs/static/feature-flags.json)
- [superset-frontend/packages/superset-core/src/chat/index.ts](superset-frontend/packages/superset-core/src/chat/index.ts)
- [superset-frontend/packages/superset-core/src/contributions/index.ts](superset-frontend/packages/superset-core/src/contributions/index.ts)
- [superset-frontend/packages/superset-core/src/navigation/index.ts](superset-frontend/packages/superset-core/src/navigation/index.ts)
- [superset-frontend/packages/superset-ui-core/src/components/Result/index.tsx](superset-frontend/packages/superset-ui-core/src/components/Result/index.tsx)
- [superset-frontend/packages/superset-ui-core/src/utils/featureFlags.ts](superset-frontend/packages/superset-ui-core/src/utils/featureFlags.ts)
- [superset-frontend/src/features/apiKeys/ApiKeyCreateModal.tsx](superset-frontend/src/features/apiKeys/ApiKeyCreateModal.tsx)
- [superset-frontend/src/features/apiKeys/ApiKeyList.tsx](superset-frontend/src/features/apiKeys/ApiKeyList.tsx)
- [superset-frontend/src/features/apiKeys/apiKeyScopes.test.ts](superset-frontend/src/features/apiKeys/apiKeyScopes.test.ts)
- [superset-frontend/src/features/apiKeys/apiKeyScopes.ts](superset-frontend/src/features/apiKeys/apiKeyScopes.ts)
- [superset-frontend/src/features/roles/RoleFormItems.test.tsx](superset-frontend/src/features/roles/RoleFormItems.test.tsx)
- [superset-frontend/src/features/roles/RoleFormItems.tsx](superset-frontend/src/features/roles/RoleFormItems.tsx)
- [superset-frontend/src/features/roles/RoleListAddModal.test.tsx](superset-frontend/src/features/roles/RoleListAddModal.test.tsx)
- [superset-frontend/src/features/roles/RoleListAddModal.tsx](superset-frontend/src/features/roles/RoleListAddModal.tsx)
- [superset-frontend/src/features/roles/RoleListDuplicateModal.test.tsx](superset-frontend/src/features/roles/RoleListDuplicateModal.test.tsx)
- [superset-frontend/src/features/roles/RoleListDuplicateModal.tsx](superset-frontend/src/features/roles/RoleListDuplicateModal.tsx)
- [superset-frontend/src/features/roles/RoleListEditModal.test.tsx](superset-frontend/src/features/roles/RoleListEditModal.test.tsx)
- [superset-frontend/src/features/roles/RoleListEditModal.tsx](superset-frontend/src/features/roles/RoleListEditModal.tsx)
- [superset-frontend/src/features/roles/types.ts](superset-frontend/src/features/roles/types.ts)
- [superset-frontend/src/features/roles/utils.test.ts](superset-frontend/src/features/roles/utils.test.ts)
- [superset-frontend/src/features/roles/utils.ts](superset-frontend/src/features/roles/utils.ts)
- [superset-frontend/src/pages/RolesList/RolesList.test.tsx](superset-frontend/src/pages/RolesList/RolesList.test.tsx)
- [superset-frontend/src/pages/SavedQueryList/SavedQueryList.test.tsx](superset-frontend/src/pages/SavedQueryList/SavedQueryList.test.tsx)
- [superset-frontend/src/pages/UserRegistrations/UserRegistrations.test.tsx](superset-frontend/src/pages/UserRegistrations/UserRegistrations.test.tsx)
- [superset-frontend/src/pages/UserRegistrations/index.tsx](superset-frontend/src/pages/UserRegistrations/index.tsx)
- [superset-frontend/src/pages/UsersList/UsersList.test.tsx](superset-frontend/src/pages/UsersList/UsersList.test.tsx)
- [superset-frontend/src/utils/fetchOptions.ts](superset-frontend/src/utils/fetchOptions.ts)
- [superset-frontend/src/views/routes.tsx](superset-frontend/src/views/routes.tsx)
- [superset/config.py](superset/config.py)
- [superset/initialization/__init__.py](superset/initialization/__init__.py)
- [superset/migrations/versions/2026-09-03_00-00_b3e9c1a75d24_retire_semantic_layer_views_connections_pvms.py](superset/migrations/versions/2026-09-03_00-00_b3e9c1a75d24_retire_semantic_layer_views_connections_pvms.py)
- [superset/queries/saved_queries/api.py](superset/queries/saved_queries/api.py)
- [superset/queries/saved_queries/filters.py](superset/queries/saved_queries/filters.py)
- [superset/security/api.py](superset/security/api.py)
- [superset/security/api_key_scopes.py](superset/security/api_key_scopes.py)
- [superset/security/guest_token.py](superset/security/guest_token.py)
- [superset/security/manager.py](superset/security/manager.py)
- [superset/views/base.py](superset/views/base.py)
- [superset/views/core.py](superset/views/core.py)
- [tests/integration_tests/core_tests.py](tests/integration_tests/core_tests.py)
- [tests/integration_tests/queries/saved_queries/api_tests.py](tests/integration_tests/queries/saved_queries/api_tests.py)
- [tests/integration_tests/queries/saved_queries/commands_tests.py](tests/integration_tests/queries/saved_queries/commands_tests.py)
- [tests/integration_tests/security/api_tests.py](tests/integration_tests/security/api_tests.py)
- [tests/integration_tests/security/guest_token_security_tests.py](tests/integration_tests/security/guest_token_security_tests.py)
- [tests/integration_tests/security_tests.py](tests/integration_tests/security_tests.py)
- [tests/integration_tests/superset_test_config.py](tests/integration_tests/superset_test_config.py)
- [tests/integration_tests/superset_test_config_thumbnails.py](tests/integration_tests/superset_test_config_thumbnails.py)
- [tests/unit_tests/security/api_test.py](tests/unit_tests/security/api_test.py)
- [tests/unit_tests/security/guest_token_audit_test.py](tests/unit_tests/security/guest_token_audit_test.py)
- [tests/unit_tests/security/manager_test.py](tests/unit_tests/security/manager_test.py)
- [tests/unit_tests/views/test_base.py](tests/unit_tests/views/test_base.py)

</details>



This section documents Superset's comprehensive security architecture, covering authentication backends, role-based access control (RBAC), resource access validation, row-level security (RLS), guest user support for embedded analytics, API keys and scopes, and the polymorphic Subject model that replaced the legacy Owner model.

Sources: [superset/security/manager.py:18-88](), [superset/config.py:44-59]()

## Authentication System

Superset integrates tightly with Flask-AppBuilder (FAB) to handle authentication, supporting multiple pluggable backends configured via `AUTH_TYPE` in `superset/config.py`.

### Authentication Backends

The primary authentication backends supported by Superset include:
- **Database Authentication (`AUTH_DB`)**: Standard username and password validation against records stored in the metadata database [superset/config.py:45-45]().
- **LDAP Authentication (`AUTH_LDAP`)**: Integration with corporate LDAP or Active Directory directories [superset/views/base.py:38-38]().
- **OAuth 2.0 Authentication (`AUTH_OAUTH`)**: Integration with external identity providers such as Google, GitHub, or Keycloak using OAuth/OpenID Connect [superset/views/base.py:38-38]().
- **Remote User Authentication (`AUTH_REMOTE_USER`)**: Proxy-based header authentication where the web server (e.g., Nginx or Apache) validates credentials and passes user identity via HTTP headers [superset/config.py:43-43]().

Title: Authentication Pipeline and Session Management
```mermaid
graph TB
    subgraph "Authentication Pipeline"
        User["Client Request"] --> AuthCheck["AUTH_TYPE Check (config.py)"]

        AuthCheck --> DB["AUTH_DB (SQLAlchemy Model)"]
        AuthCheck --> LDAP["AUTH_LDAP (FAB Manager)"]
        AuthCheck --> OAuth["AUTH_OAuth (JWT / OAuth2)"]
        AuthCheck --> Remote["AUTH_REMOTE_USER (Proxy Headers)"]

        DB --> SSM["SupersetSecurityManager"]
        LDAP --> SSM
        OAuth --> SSM
        Remote --> SSM

        SSM --> Session["Flask Session / JWT Token"]
        SSM --> GuestUser["GuestUser (Embedded Mode)"]
    end
```

Sources: [superset/config.py:43-50](), [superset/security/manager.py:44-60](), [superset/views/base.py:38-41]()

### Security Manager Initialization

The core security orchestration is handled by `SupersetSecurityManager`, defined in [superset/security/manager.py:44-48](), which inherits from FAB's `SecurityManager`. It is instantiated during application startup by `SupersetAppInitializer` [superset/initialization/__init__.py:79-79]().

When registering views, `SupersetSecurityManager.register_views()` ensures that `AUTH_REMOTE_USER` does not improperly shadow header-driven logins with `SupersetAuthView` [tests/unit_tests/security/manager_test.py:98-110](). For interactive login configurations (`AUTH_DB`), `SupersetAuthView` is correctly registered at `/login/` [tests/unit_tests/security/manager_test.py:121-136]().

Title: Security Manager Class Hierarchy
```mermaid
graph TD
    subgraph "Security Manager Hierarchy"
        SSM["SupersetSecurityManager (superset/security/manager.py)"] --> FABSM["flask_appbuilder.security.sqla.manager.SecurityManager"]

        SSM --> register_views["register_views()"]
        SSM --> get_guest_user_from_request["get_guest_user_from_request()"]
        SSM --> raise_for_access["raise_for_access()"]

        register_views --> AuthView["SupersetAuthView (superset/views/auth.py)"]
    end
```

Sources: [superset/security/manager.py:44-88](), [tests/unit_tests/security/manager_test.py:98-136]()

## Authorization Model and Role-Based Access Control (RBAC)

Superset implements a hierarchical Role-Based Access Control (RBAC) model managed through FAB permissions (`Permission`, `ViewMenu`, `PermissionView`, `Role`) [superset/security/manager.py:49-59]().

### Polymorphic Subject Model

Superset features a polymorphic Subject model that unifies users, roles, and groups under a shared abstraction (`Subject`), moving away from the legacy single-owner model. This allows resources such as Dashboards, Charts, and Datasets to be governed collectively by groups or roles [superset/security/manager.py:128-148]().

- **Extra Editors Resolution**: Resources can dynamically resolve additional editor subject IDs via the `EXTRA_EDITORS_RESOLVER` hook configured in `config.py`. The helper function `get_extra_editor_subject_ids()` evaluates this callable to determine which subjects hold secondary modification rights [superset/security/manager.py:160-171]().
- **Batch Resolution**: For list views and bulk operations, `get_extra_editors_by_pk()` efficiently retrieves extra editor associations across primary keys in a single batched query [superset/security/manager.py:174-201]().

### Standard Built-in Roles

Superset ships with pre-configured system roles defined in `RESOURCES/STANDARD_ROLES.md`:
- **Admin**: Full administrative privileges across the entire instance, including user management and security settings [RESOURCES/STANDARD_ROLES.md:20-22]().
- **Alpha**: Broad access to all datasets and datasources, but without administrative permissions to modify user roles or security definitions [RESOURCES/STANDARD_ROLES.md:20-22]().
- **Gamma**: Restricted access limited strictly to datasets and views explicitly granted via secondary permissions or roles [RESOURCES/STANDARD_ROLES.md:20-22]().
- **sql_lab**: Dedicated role granting execution and exploration access within the SQL Lab IDE [RESOURCES/STANDARD_ROLES.md:20-22]().
- **Public**: Minimal read-only permissions for unauthenticated users accessing embedded public dashboards [RESOURCES/STANDARD_ROLES.md:20-22]().

Sources: [superset/security/manager.py:128-201](), [RESOURCES/STANDARD_ROLES.md:20-25]()

## Resource Access Control and Validation

When users query datasets, explore charts, or load dashboards, the backend validates access rights via the security manager.

### Access Validation Logic

The primary enforcement hook is `raise_for_access()`, which inspects query contexts, datasources, and databases to verify that the active user or guest session possesses sufficient permissions [tests/unit_tests/security/manager_test.py:176-194]().

Title: Access Validation Flow
```mermaid
graph TD
    subgraph "Access Enforcement"
        Request["Query / Resource Request"] --> CheckAdmin["Is User Admin?"]
        CheckAdmin -->|Yes| Allow["Grant Access"]
        CheckAdmin -->|No| CheckAll["Has all_database_access?"]

        CheckAll -->|Yes| Allow
        CheckAll -->|No| CheckDB["can_access_database()"]

        CheckDB -->|False| Deny["Raise SupersetSecurityException"]
        CheckDB -->|True| CheckSchema["can_access_schema()"]

        CheckSchema -->|False| CheckDataset["can_access_datasource()"]
        CheckSchema -->|True| Allow

        CheckDataset -->|False| Deny
        CheckDataset -->|True| Allow
    end
```

Sources: [superset/security/manager.py:109-118](), [tests/unit_tests/security/manager_test.py:176-194]()

## Guest User Support for Embedded Analytics

Superset provides robust support for embedding dashboards and charts into external applications using short-lived **Guest Tokens**.

### Guest Token Architecture

Host applications mint guest tokens via the Security API by sending a JSON payload containing user metadata, resource definitions, and row-level security (RLS) rules [superset/security/guest_token.py:82-88]().

- **GuestToken**: A structured definition encapsulating `GuestTokenUser`, `GuestTokenResources`, and `GuestTokenRlsRule` items [superset/security/guest_token.py:82-93]().
- **GuestUser**: A lightweight, transient user object instantiated during request processing from the validated JWT [superset/security/guest_token.py:92-93]().
- **Revocation Versioning**: Guest tokens support instant global invalidation via `GUEST_TOKEN_REVOCATION_VERSION`, ensuring compromised or outdated tokens can be rejected immediately [superset/security/guest_token.py:82-85]().

Sources: [superset/security/guest_token.py:78-93](), [tests/integration_tests/security/guest_token_security_tests.py:1-40]()

## Row-Level Security (RLS) and API Keys/Scopes

### Row-Level Security (RLS) Filters

Row-Level Security restricts query output dynamically by appending SQL predicates based on user roles or guest token rules [superset/security/manager.py:99-100]().
- **Evaluation**: RLS rules are resolved and injected into SQLAlchemy queries prior to database execution.
- **Jinja Templating Integration**: RLS clauses support Jinja templating, enabling runtime context injection via functions such as `current_user_id()`, `current_username()`, `current_user_email()`, and `current_user_rls_rules()` [superset/jinja_context.py:180-205]().

### API Keys and Scopes

Superset supports API key authentication (`FAB_API_KEY_ENABLED`), allowing programmatic clients and external services to authenticate securely against REST API endpoints using scoped API keys [superset-frontend/packages/superset-ui-core/src/utils/featureFlags.ts:54-54]().

Sources: [superset/security/manager.py:99-105](), [superset/jinja_context.py:180-205](), [superset-frontend/packages/superset-ui-core/src/utils/featureFlags.ts:50-60]()

## Audit Logging

All security-sensitive operations and access attempts are recorded via the configured event logger (`EVENT_LOGGER`) [superset/config.py:93-93]().
- **DBEventLogger**: Default backend that persists security events, audit trails, and user actions directly to the metadata database [superset/config.py:93-93]().
- **Decorators**: Methods across views and commands are decorated with `@event_logger.log_this` to track execution metrics and security auditing data [superset/security/manager.py:189-204]().

Sources: [superset/config.py:87-94](), [superset/security/manager.py:189-221]()

---

# Page: Data Flow and Query Processing

# Data Flow and Query Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/using-superset/embedding.mdx](docs/docs/using-superset/embedding.mdx)
- [superset/charts/data/api.py](superset/charts/data/api.py)
- [superset/charts/data/dashboard_filter_context.py](superset/charts/data/dashboard_filter_context.py)
- [superset/charts/schemas.py](superset/charts/schemas.py)
- [superset/commands/database/ssh_tunnel/exceptions.py](superset/commands/database/ssh_tunnel/exceptions.py)
- [superset/commands/database/uploaders/columnar_reader.py](superset/commands/database/uploaders/columnar_reader.py)
- [superset/common/query_actions.py](superset/common/query_actions.py)
- [superset/common/query_context.py](superset/common/query_context.py)
- [superset/common/query_context_processor.py](superset/common/query_context_processor.py)
- [superset/common/query_object.py](superset/common/query_object.py)
- [superset/daos/base.py](superset/daos/base.py)
- [superset/daos/database.py](superset/daos/database.py)
- [superset/daos/exceptions.py](superset/daos/exceptions.py)
- [superset/dataframe.py](superset/dataframe.py)
- [superset/result_set.py](superset/result_set.py)
- [superset/superset_typing.py](superset/superset_typing.py)
- [superset/tasks/async_queries.py](superset/tasks/async_queries.py)
- [superset/utils/error_sanitization.py](superset/utils/error_sanitization.py)
- [superset/utils/json.py](superset/utils/json.py)
- [superset/utils/pandas_postprocessing/__init__.py](superset/utils/pandas_postprocessing/__init__.py)
- [superset/utils/pandas_postprocessing/boxplot.py](superset/utils/pandas_postprocessing/boxplot.py)
- [superset/utils/pandas_postprocessing/select.py](superset/utils/pandas_postprocessing/select.py)
- [superset/views/error_handling.py](superset/views/error_handling.py)
- [tests/integration_tests/charts/data/api_tests.py](tests/integration_tests/charts/data/api_tests.py)
- [tests/integration_tests/dao/base_dao_test.py](tests/integration_tests/dao/base_dao_test.py)
- [tests/integration_tests/dao/conftest.py](tests/integration_tests/dao/conftest.py)
- [tests/integration_tests/query_context_tests.py](tests/integration_tests/query_context_tests.py)
- [tests/integration_tests/result_set_tests.py](tests/integration_tests/result_set_tests.py)
- [tests/unit_tests/charts/dao/dao_tests.py](tests/unit_tests/charts/dao/dao_tests.py)
- [tests/unit_tests/charts/data/malformed_adhoc_metric_test.py](tests/unit_tests/charts/data/malformed_adhoc_metric_test.py)
- [tests/unit_tests/charts/test_chart_data_api.py](tests/unit_tests/charts/test_chart_data_api.py)
- [tests/unit_tests/charts/test_dashboard_filter_context.py](tests/unit_tests/charts/test_dashboard_filter_context.py)
- [tests/unit_tests/charts/test_schemas.py](tests/unit_tests/charts/test_schemas.py)
- [tests/unit_tests/commands/databases/columnar_reader_test.py](tests/unit_tests/commands/databases/columnar_reader_test.py)
- [tests/unit_tests/common/test_query_actions.py](tests/unit_tests/common/test_query_actions.py)
- [tests/unit_tests/common/test_query_actions_drill_detail.py](tests/unit_tests/common/test_query_actions_drill_detail.py)
- [tests/unit_tests/common/test_query_context_processor.py](tests/unit_tests/common/test_query_context_processor.py)
- [tests/unit_tests/dao/base_dao_test.py](tests/unit_tests/dao/base_dao_test.py)
- [tests/unit_tests/daos/test_base_relationship_filters.py](tests/unit_tests/daos/test_base_relationship_filters.py)
- [tests/unit_tests/dashboards/dao_tests.py](tests/unit_tests/dashboards/dao_tests.py)
- [tests/unit_tests/dataframe_test.py](tests/unit_tests/dataframe_test.py)
- [tests/unit_tests/mcp_service/chart/tool/test_get_chart_info.py](tests/unit_tests/mcp_service/chart/tool/test_get_chart_info.py)
- [tests/unit_tests/pandas_postprocessing/test_boxplot.py](tests/unit_tests/pandas_postprocessing/test_boxplot.py)
- [tests/unit_tests/pandas_postprocessing/test_select.py](tests/unit_tests/pandas_postprocessing/test_select.py)
- [tests/unit_tests/queries/query_object_test.py](tests/unit_tests/queries/query_object_test.py)
- [tests/unit_tests/result_set_test.py](tests/unit_tests/result_set_test.py)
- [tests/unit_tests/tasks/test_async_queries.py](tests/unit_tests/tasks/test_async_queries.py)
- [tests/unit_tests/utils/json_tests.py](tests/unit_tests/utils/json_tests.py)
- [tests/unit_tests/utils/test_error_sanitization.py](tests/unit_tests/utils/test_error_sanitization.py)
- [tests/unit_tests/views/test_error_handling.py](tests/unit_tests/views/test_error_handling.py)

</details>



## Purpose and Scope

This document explains how data requests flow through Apache Superset from user interaction to database execution and visualization rendering. It covers the complete query pipeline including `QueryContext` [superset/common/query_context.py:32-32] and `QueryObject` [superset/common/query_object.py:81-82] processing, caching strategies (`QueryCacheManager`) [superset/common/utils/query_cache_manager.py:39-39](), security checks, SQL parsing and generation (`sqlglot`) [superset/common/query_object.py:39-39](), and result formatting (`SupersetResultSet`) [superset/result_set.py:176-176]().

For information on access control and security models, refer to page 2.3. For details on the React frontend architecture, see page 2.1. For real-time notifications, see page 2.5.

## High-Level Data Flow

Superset processes chart and dashboard data requests through two execution pipelines managed by `ChartDataRestApi` [superset/charts/data/api.py:78-78] and `QueryContextProcessor` [superset/common/query_context_processor.py:116-120]():

1. **Synchronous Path**: Direct execution within the Flask request context for fast queries.
2. **Asynchronous Path**: Deferred execution via Celery workers (`submit_chart_data_query_tasks`) [superset/charts/data/api.py:58-58]() with WebSocket updates.

### Overall Request Flow Diagram

```mermaid
graph TB
    User["User Request"]
    Frontend["React Frontend"]
    API["ChartDataRestApi.get_data()<br/>superset/charts/data/api.py"]
    
    subgraph "Request Processing"
        Deserialize["ChartDataQueryContextSchema.load()<br/>superset/charts/schemas.py"]
        Security["Security Checks<br/>security_manager.can_access"]
        CacheCheck["QueryCacheManager.get()<br/>superset/common/utils/query_cache_manager.py"]
    end
    
    subgraph "Execution Decision"
        Decision{{"ChartDataRestApi._should_run_async()"}}
        SyncPath["Synchronous Command<br/>ChartDataCommand"]
        AsyncPath["Celery Task Submission<br/>submit_chart_data_query_tasks"]
    end
    
    subgraph "Query Execution"
        QCP["QueryContextProcessor.get_df_payload()<br/>superset/common/query_context_processor.py"]
        Datasource["SqlaTable.query()<br/>superset/connectors/sqla/models.py"]
        Engine["Database.get_sqla_engine()"]
    end
    
    subgraph "Result Processing"
        PostProcess["apply_post_processing()<br/>superset/utils/pandas_postprocessing"]
        CacheStore["set_and_log_cache()<br/>superset/utils/cache.py"]
        Format["QueryContextProcessor.get_data()<br/>superset/common/query_context_processor.py"]
    end
    
    User --> Frontend
    Frontend --> API
    API --> Deserialize
    Deserialize --> Security
    Security --> CacheCheck
    
    CacheCheck -->|"Cache Miss"| Decision
    CacheCheck -->|"Cache Hit"| Format
    
    Decision -->|"Sync"| SyncPath
    Decision -->|"Async"| AsyncPath
    
    SyncPath --> QCP
    AsyncPath --> QCP
    
    QCP --> Datasource
    Datasource --> Engine
    Engine --> PostProcess
    PostProcess --> CacheStore
    CacheStore --> Format
    Format --> Frontend
```

Sources: [superset/charts/data/api.py:78-181](), [superset/common/query_context_processor.py:116-136](), [superset/common/utils/query_cache_manager.py:39-39]()

## Query Execution Modes

Data retrieval supports both synchronous and asynchronous execution depending on timeout configurations, database capabilities (`allow_run_async`), and client options (`async_mode`) [tests/unit_tests/charts/test_chart_data_api.py:109-127]().

### Synchronous Execution Mode

Synchronous queries execute inline within `ChartDataCommand` [superset/commands/chart/data/get_data_command.py:42-42]() invoked via `ChartDataRestApi.get_data()` [superset/charts/data/api.py:89-93](). 

```mermaid
sequenceDiagram
    participant Browser as React Frontend
    participant API as ChartDataRestApi
    participant QCP as QueryContextProcessor
    participant Cache as QueryCacheManager
    participant DS as SqlaTable
    participant DB as Database Engine
    
    Browser->>API: GET /api/v1/chart/<pk>/data/
    API->>API: Parse chart.query_context
    API->>QCP: get_df_payload(query_obj)
    QCP->>Cache: query_cache_key() & get()
    
    alt Cache Hit
        Cache-->>QCP: Cached DataFrame payload
    else Cache Miss
        QCP->>DS: query(query_obj)
        DS->>DS: get_sqla_query()
        DS->>DB: get_sqla_engine()
        DB->>DB: Execute SQL statement
        DB-->>DS: Cursor result & description
        DS-->>QCP: SupersetResultSet / QueryResult
        QCP->>QCP: apply_post_processing()
        QCP->>Cache: set_and_log_cache()
    end
    
    QCP-->>API: DataFrame payload dict
    API-->>Browser: JSON response (200 OK)
```

Sources: [superset/charts/data/api.py:89-181](), [superset/common/query_context_processor.py:116-136](), [superset/common/utils/query_cache_manager.py:39-39]()

### Asynchronous Execution Mode

When `async_mode` is enabled [tests/unit_tests/charts/test_chart_data_api.py:109-127]() and cache backends support it (non-`NullCache`), long-running queries are dispatched to Celery workers via `submit_chart_data_query_tasks` [superset/charts/data/api.py:58-58](). The client polls or listens via WebSockets for job completion.

Sources: [superset/charts/data/api.py:58-58](), [tests/unit_tests/charts/test_chart_data_api.py:79-127]()

## Core Components and Data Structures

### QueryContext and QueryObject

Requests are structured around two central classes defined in the common package:
* `QueryContext`: Holds global chart configuration, result format (`ChartDataResultFormat`), result type (`ChartDataResultType`), and a list of `QueryObject` instances [superset/common/query_context.py:32-35]().
* `QueryObject`: Represents an individual dataset query specifying `metrics`, `columns`, `filters`, `orderby`, `row_limit`, and `post_processing` [superset/common/query_object.py:81-115]().

### Datasource Layer

Datasets are modeled as `SqlaTable` (inheriting from `BaseDatasource` and `ExploreMixin`), which translates `QueryObject` specifications into SQLAlchemy queries [superset/connectors/sqla/models.py:36-52]().

Sources: [superset/common/query_context.py:32-35](), [superset/common/query_object.py:81-115](), [superset/connectors/sqla/models.py:36-52]()

## Caching Strategy and QueryCacheManager

`QueryCacheManager` coordinates cache lookups and storage [superset/common/utils/query_cache_manager.py:39-39](). Cache keys are generated dynamically based on:
1. The serialized `QueryObject` definition hash (`QueryObject.cache_key()`).
2. Datasource unique identifier and metadata.
3. User permissions, Row-Level Security (RLS) rules, and Jinja template contexts (`ExtraCache`) [tests/unit_tests/common/test_query_context_processor.py:118-135]().

The `_resolve_forced_query` method manages forced refreshes using an idempotency nonce to prevent duplicate execution across async polling calls [superset/common/query_context_processor.py:155-170]().

Sources: [superset/common/query_context_processor.py:138-170](), [superset/common/utils/query_cache_manager.py:39-39](), [tests/unit_tests/common/test_query_context_processor.py:118-135]()

## SQL Parsing and Execution

SQL compilation relies on robust parsing and dialect handling:
* **Validation & Sanitization**: `QueryObject.validate()` and `sql.parse` ensure clause integrity and prevent injection [superset/common/query_object.py:39-39]().
* **Transpilation & Dialects**: Utilizes `sqlglot` for parsing, structural manipulation, and cross-dialect transpilation [superset/common/query_object.py:39-39]().
* **Jinja Templating**: Dynamic expressions (such as `current_user_id()`, `url_param()`) are evaluated via `JinjaTemplateProcessor` prior to database execution.

Sources: [superset/common/query_object.py:39-42](), [superset/sql/parse.py:29-30]()

## Result Processing and Formatting

Once raw database cursors return records, `SupersetResultSet` wraps the output using `PyArrow` (`pa.Table`) and Pandas DataFrames [superset/result_set.py:176-182]().

```mermaid
graph TB
    Cursor["Database Cursor & Description"]
    ResultSet["SupersetResultSet<br/>superset/result_set.py"]
    Arrow["PyArrow Table (pa.Table)"]
    DataFrame["Pandas DataFrame"]
    Stringify["stringify_values()<br/>Handles JSON/UUID/Dates"]
    FormatDecision{{"Result Format"}}
    JSONResp["JSON Payload"]
    CSVResp["CSV Export (df_to_escaped_csv)"]
    XLSXResp["XLSX Export (df_to_excel)"]

    Cursor --> ResultSet
    ResultSet --> Arrow
    Arrow --> DataFrame
    DataFrame --> Stringify
    Stringify --> FormatDecision
    
    FormatDecision -->|"JSON"| JSONResp
    FormatDecision -->|"CSV"| CSVResp
    FormatDecision -->|"XLSX"| XLSXResp
```

* **Data Coercion**: `stringify_values()` handles complex types (arrays, JSON structures, UUID extension types, and out-of-bounds timestamps) to guarantee clean serialization [superset/result_set.py:70-128]().
* **Post-Processing**: `QueryContextProcessor` applies post-processing operations (pivot, rolling window, contribution analysis, Prophet forecasting) via Pandas pipelines before emitting final responses [superset/common/query_context_processor.py:76-113]().

Sources: [superset/common/query_context_processor.py:76-165](), [superset/result_set.py:70-182](), [tests/unit_tests/common/test_query_context_processor.py:137-176]()

---

# Page: Real-time Communication

# Real-time Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [superset-websocket/.oxfmtrc.json](superset-websocket/.oxfmtrc.json)
- [superset-websocket/README.md](superset-websocket/README.md)
- [superset-websocket/config.example.json](superset-websocket/config.example.json)
- [superset-websocket/oxlint.json](superset-websocket/oxlint.json)
- [superset-websocket/package-lock.json](superset-websocket/package-lock.json)
- [superset-websocket/package.json](superset-websocket/package.json)
- [superset-websocket/spec/index.test.ts](superset-websocket/spec/index.test.ts)
- [superset-websocket/src/config.ts](superset-websocket/src/config.ts)
- [superset-websocket/src/index.ts](superset-websocket/src/index.ts)
- [superset-websocket/tsconfig.json](superset-websocket/tsconfig.json)
- [superset-websocket/utils/README.md](superset-websocket/utils/README.md)
- [superset-websocket/utils/client-ws-app/README.md](superset-websocket/utils/client-ws-app/README.md)
- [superset-websocket/utils/client-ws-app/app.js](superset-websocket/utils/client-ws-app/app.js)
- [superset-websocket/utils/client-ws-app/bin/www](superset-websocket/utils/client-ws-app/bin/www)
- [superset-websocket/utils/client-ws-app/package-lock.json](superset-websocket/utils/client-ws-app/package-lock.json)
- [superset-websocket/utils/client-ws-app/package.json](superset-websocket/utils/client-ws-app/package.json)
- [superset-websocket/utils/loadtest.js](superset-websocket/utils/loadtest.js)

</details>



The real-time communication system enables asynchronous delivery of query results, task status updates, and entity-change event notifications from the Superset backend to connected frontend clients. This page documents the Node.js WebSocket server implementation that handles bidirectional communication channels for long-running queries, dashboards, and event streaming via Redis Pub-Sub.

## Overview

The Superset WebSocket server is a standalone Node.js and TypeScript application that runs alongside the Flask backend [superset-websocket/package.json:2-5](). It acts as a shared transport for authenticated realtime sockets, broadcasting opaque entity-change nudges and fanning out targeted task-status events to JWT-bound socket routing keys [superset-websocket/README.md:22-25]().

**Key characteristics:**
- Standalone Node.js/TypeScript application [superset-websocket/package.json:2-5]()
- Default port 8080 (configurable via environment variables or config files) [superset-websocket/src/config.ts:61-61]()
- Cookie-based JWT authentication (`superset-ws-token` by default) [superset-websocket/src/config.ts:68-68](), [superset-websocket/README.md:104-106]()
- Single Redis **Pub/Sub** channel (`realtime` or prefixed) for low-latency event distribution [superset-websocket/README.md:42-45]()
- Horizontal scalability across multiple server instances
- Connection health monitoring via WebSocket ping/pong frames and garbage collection routines [superset-websocket/src/config.ts:52-53]()

Sources: [superset-websocket/package.json:1-46](), [superset-websocket/src/index.ts:1-125](), [superset-websocket/src/config.ts:59-95](), [superset-websocket/README.md:20-50]()

## Architecture and Data Flow

```mermaid
graph TB
    subgraph "Browser Clients"
        Browser1["Browser Tab 1"]
        Browser2["Browser Tab 2"]
    end
    
    subgraph "Superset Flask Backend"
        FlaskApp["Flask Application"]
        TaskManager["superset/tasks/manager.py"]
    end
    
    subgraph "WebSocket Server (Node.js)"
        HTTPServer["http.createServer()"]
        WSServer["WebSocketServer"]
        
        subgraph "Registries and State"
            ChannelsReg["channels: Record<string, ChannelValue>"]
            SocketsReg["sockets: Record<string, SocketInstance>"]
        end
        
        RedisSubscriber["redisSubscriber (Pub/Sub)"]
        EventProcessor["message event handler"]
        ChannelSender["sendToChannel() / broadcast()"]
        ConnHandler["wsConnection()"]
        UpgradeHandler["httpUpgrade()"]
    end
    
    subgraph "Redis Store"
        PubSubChannel["Redis Pub/Sub Channel: realtime"]
    end
    
    TaskManager -->|"redis.publish()"| PubSubChannel
    
    Browser1 -->|"HTTP Upgrade + JWT Cookie"| UpgradeHandler
    
    UpgradeHandler -->|"jwt.verify()"| ConnHandler
    ConnHandler -->|"trackClient()"| ChannelsReg
    ConnHandler -->|"trackClient()"| SocketsReg
    
    PubSubChannel -->|"redisSubscriber.on('message')"| RedisSubscriber
    RedisSubscriber -->|"RealtimeEnvelope"| EventProcessor
    EventProcessor -->|"Route by Scope & Routes"| ChannelSender
    ChannelSender -->|"ws.send(JSON.stringify)"| WSServer
    WSServer -->|"WebSocket message"| Browser1
```

**WebSocket Server Event Flow**

The WebSocket server processes events through the following flow:
1. The Superset Flask backend publishes realtime events to a single Redis Pub-Sub channel (`<REALTIME_CHANNEL_PREFIX>realtime`) via `TaskManager` [superset-websocket/README.md:42-49]().
2. The Node.js server maintains a dedicated `redisSubscriber` connection listening to this Pub-Sub channel [superset-websocket/src/index.ts:183-186]().
3. Incoming messages are parsed as a self-describing `RealtimeEnvelope` (`{ topic, scope, routes?, payload }`) [superset-websocket/src/index.ts:78-83]().
4. The server routes messages based on `scope` (`authenticated_global` broadcasts to all sockets, while `principal` or `tab` scopes target specific `routes`) [superset-websocket/README.md:62-74]().
5. Messages are serialized and pushed to matching sockets across the active `channels` and `sockets` registries [superset-websocket/src/index.ts:93-104]().

Sources: [superset-websocket/src/index.ts:78-104](), [superset-websocket/src/index.ts:183-186](), [superset-websocket/README.md:40-99]()

## Redis Pub-Sub Architecture and Message Envelope

Unlike historical stream-based designs, the realtime layer uses a best-effort, fire-and-forget Redis **Pub-Sub** architecture [superset-websocket/README.md:42-45](). Because it accelerates authoritative REST/poll paths rather than guaranteeing historical log replay, messages missed during a disconnect are reconciled by frontend catch-up / REST refetches [superset-websocket/README.md:45-48]().

### Message Envelope Structure

Every message published to the Redis Pub-Sub channel is a self-describing JSON envelope:

```json
{
  "topic": "string",
  "scope": "authenticated_global | principal | tab",
  "routes": ["user:5", "guest:abc"],
  "payload": {}
}
```
[superset-websocket/src/index.ts:78-83](), [superset-websocket/README.md:55-56]()

- **`topic`**: The semantic stream the browser dispatches on (e.g., `task.status`, `entity.changed`) [superset-websocket/README.md:58-61]().
- **`scope`**: Delivery breadth used by the server routing logic [superset-websocket/README.md:62-70]().
- **`routes`**: Server-side routing keys (e.g., `user:<id>`, `guest:<hmac>`, or per-tab keys like `user:<id>:<tabId>`). Omitted for broadcasts [superset-websocket/README.md:71-74]().
- **`payload`**: Feature-defined data forwarded verbatim to browser clients [superset-websocket/README.md:75-75]().

Sources: [superset-websocket/src/index.ts:78-83](), [superset-websocket/README.md:40-99]()

## Connection Establishment and JWT Authentication

Browser clients connect over HTTP, attaching the JWT authentication cookie set by the Flask backend (`superset-ws-token` by default) [superset-websocket/README.md:102-106]().

```mermaid
sequenceDiagram
    participant Browser
    participant HTTPUpgrade as httpUpgrade()
    participant JWTVerify as jwt.verify()
    participant WSConnection as wsConnection()
    participant Registries as trackClient()
    
    Browser->>HTTPUpgrade: HTTP GET / + Cookie (superset-ws-token)
    HTTPUpgrade->>JWTVerify: jwt.verify(token, opts.jwtSecret)
    
    alt Token Valid & Authorized
        JWTVerify-->>HTTPUpgrade: RealtimeJwtPayload (channel, principal_type, sub)
        HTTPUpgrade->>WSConnection: handleUpgrade()
        WSConnection->>Registries: sockets[socketId] = SocketInstance
        WSConnection->>Registries: channels[channel].sockets.push(socketId)
        WSConnection-->>Browser: WebSocket Connection Established
    else Token Invalid / Expired
        JWTVerify-->>HTTPUpgrade: Error / Verification Failed
        HTTPUpgrade-->>Browser: HTTP 401 Unauthorized
    end
```

**Connection Flow Components:**
1. **HTTP Upgrade Inspection:** Incoming upgrade requests are intercepted to extract and parse cookies using `parseCookie` [superset-websocket/src/index.ts:28-28]().
2. **JWT Validation:** The server verifies the token signature against `jwtSecret` (and fallback `previousJwtSecret`) using allowed algorithms [superset-websocket/src/config.ts:45-47](). Superset mints tokens only for principals possessing read access to the `Realtime` resource [superset-websocket/README.md:110-112]().
3. **Channel Binding:** Sockets are bound to their principal channel (e.g., `user:<id>` or `guest:<id>`) extracted from the JWT claims [superset-websocket/README.md:115-118](). If a browser advertises a `tab_id` on the connect URL, the socket is also registered under a per-tab channel (`<channel>:<tabId>`) [superset-websocket/src/index.ts:94-97](), [superset-websocket/README.md:118-122]().

Sources: [superset-websocket/src/index.ts:24-30](), [superset-websocket/src/config.ts:45-48](), [superset-websocket/README.md:101-125]()

## Connection Management and Health Monitoring

The WebSocket server maintains runtime stability through active ping/pong heartbeat intervals and channel garbage collection.

| Mechanism | Configuration Key | Default Interval | Purpose |
|-----------|-------------------|------------------|---------|
| Ping/Pong | `pingSocketsIntervalMs` [superset-websocket/src/config.ts:52-52]() | 20,000 ms | Detects and terminates unresponsive WebSocket connections |
| Channel GC | `gcChannelsIntervalMs` [superset-websocket/src/config.ts:53-53]() | 120,000 ms | Prunes empty channel entries from memory |
| Response Timeout | `socketResponseTimeoutMs` [superset-websocket/src/config.ts:51-51]() | 60,000 ms | Bounds pending operations |

**Cleanup Logic:**
- Unresponsive sockets are cleaned when their last observed `pongTs` exceeds the timeout threshold [superset-websocket/src/index.ts:99-99]().
- Empty channels containing zero active connections are periodically purged to prevent memory leaks [superset-websocket/src/index.ts:102-104]().

Sources: [superset-websocket/src/index.ts:93-104](), [superset-websocket/src/config.ts:51-56]()

## Metrics and Monitoring

The server integrates with StatsD via the `hot-shots` library to export operational metrics [superset-websocket/src/index.ts:30-30](). 

**Configured metrics:**
- Connection creation and termination counts.
- Error counters for failed `ws.send()` invocations or invalid JWT verifications.
- StatsD global tags defined in `opts.statsd.globalTags` [superset-websocket/src/config.ts:42-42]().

Sources: [superset-websocket/src/index.ts:30-30](), [superset-websocket/src/config.ts:39-43](), [superset-websocket/package.json:13-13]()

---

# Page: Frontend Systems

# Frontend Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [superset-frontend/packages/superset-ui-core/src/components/Menu/index.tsx](superset-frontend/packages/superset-ui-core/src/components/Menu/index.tsx)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/package.json](superset-frontend/plugins/plugin-chart-ag-grid-table/package.json)
- [superset-frontend/plugins/plugin-chart-cartodiagram/package.json](superset-frontend/plugins/plugin-chart-cartodiagram/package.json)
- [superset-frontend/plugins/plugin-chart-echarts/package.json](superset-frontend/plugins/plugin-chart-echarts/package.json)
- [superset-frontend/plugins/plugin-chart-handlebars/package.json](superset-frontend/plugins/plugin-chart-handlebars/package.json)
- [superset-frontend/plugins/plugin-chart-partition/package.json](superset-frontend/plugins/plugin-chart-partition/package.json)
- [superset-frontend/plugins/plugin-chart-pivot-table/package.json](superset-frontend/plugins/plugin-chart-pivot-table/package.json)
- [superset-frontend/plugins/plugin-chart-point-cluster-map/package.json](superset-frontend/plugins/plugin-chart-point-cluster-map/package.json)
- [superset-frontend/plugins/plugin-chart-table/package.json](superset-frontend/plugins/plugin-chart-table/package.json)
- [superset-frontend/plugins/preset-chart-deckgl/package.json](superset-frontend/plugins/preset-chart-deckgl/package.json)
- [superset-frontend/src/features/home/EmptyState.tsx](superset-frontend/src/features/home/EmptyState.tsx)
- [superset-frontend/src/features/home/LanguagePicker.stories.tsx](superset-frontend/src/features/home/LanguagePicker.stories.tsx)
- [superset-frontend/src/features/home/LanguagePicker.test.tsx](superset-frontend/src/features/home/LanguagePicker.test.tsx)
- [superset-frontend/src/features/home/LanguagePicker.tsx](superset-frontend/src/features/home/LanguagePicker.tsx)
- [superset-frontend/src/features/home/Menu.test.tsx](superset-frontend/src/features/home/Menu.test.tsx)
- [superset-frontend/src/features/home/Menu.tsx](superset-frontend/src/features/home/Menu.tsx)
- [superset-frontend/src/features/home/RightMenu.test.tsx](superset-frontend/src/features/home/RightMenu.test.tsx)
- [superset-frontend/src/features/home/RightMenu.tsx](superset-frontend/src/features/home/RightMenu.tsx)
- [superset-frontend/src/features/home/SubMenu.tsx](superset-frontend/src/features/home/SubMenu.tsx)
- [superset-frontend/src/features/home/commonMenuData.ts](superset-frontend/src/features/home/commonMenuData.ts)
- [superset-frontend/src/features/tags/BulkTagModal.test.tsx](superset-frontend/src/features/tags/BulkTagModal.test.tsx)
- [superset-frontend/src/hooks/useThemeMenuItems.test.tsx](superset-frontend/src/hooks/useThemeMenuItems.test.tsx)
- [superset-frontend/src/hooks/useThemeMenuItems.tsx](superset-frontend/src/hooks/useThemeMenuItems.tsx)
- [superset-frontend/src/utils/common.test.tsx](superset-frontend/src/utils/common.test.tsx)

</details>



The Superset frontend is a React/TypeScript application organized as an npm monorepo. It utilizes a plugin-based architecture for visualizations and a centralized state management system to coordinate complex interactions between SQL Lab, the Explore chart builder, and interactive Dashboards.

**Child Pages:**
- [Build System and Monorepo](#3.1) — Document the Lerna/npm-workspace monorepo structure, Webpack build configuration, npm scripts, and package versioning system
- [Core UI Components and Extension API](#3.2) — Describe the core @superset-ui packages that provide reusable UI components, utilities, and extension points for plugins. Covers the ExtensionsRegistry, SuperChart, Select, ListView, Icons, AsyncAceEditor, theme system, and the embedded SDK.
- [Dashboard System](#3.3) — Explain the dashboard rendering system, including layout management, tab support, CSS/JSON position models, slice headers, properties modal, drill-by/drill-to-detail, and integration with filters and charts
- [Native Filters](#3.4) — Document the native filter system including filter configuration, cascading dependencies, filter plugins, filter badges, and data masking
- [SQL Lab Interface](#3.5) — Describe the SQL Lab query IDE, including the editor, table explore tree, query execution, result display, query history, and backend persistence
- [Chart Plugins and Visualization](#3.6) — Overview of the chart plugin architecture, including plugin types (ECharts, Deck.gl, table, legacy), plugin registration, and the data transformation pipeline. Links to child pages for specific plugin families.
- [Explore Interface and Chart Builder](#3.7) — Document the Explore view for creating and editing charts, including the control panel container, adhoc filter/metric controls, date filter control, datasource editor, save modal, and data preview panes
- [List Views, Home, and CRUD Pages](#3.8) — Document the list view pages (charts, dashboards, datasets, databases, saved queries, tags, themes, archived), the home page, menus, and the shared CRUD hooks/utilities they build on

---

## Monorepo Structure and Workspace Organization

The frontend codebase is managed as a monorepo located in the `superset-frontend/` directory. It uses npm workspaces to manage internal dependencies between the core application, shared libraries, and visualization plugins.

### Frontend Entity Map
```mermaid
graph TB
    subgraph "superset-frontend/ (Root)"
        RootPkg["package.json<br/>(scripts & workspaces)"]
        LernaJson["lerna.json"]
    end

    subgraph "Packages (@superset-ui/* & @apache-superset/*)"
        Core["@superset-ui/core<br/>(superset-ui-core)"]
        ApacheCore["@apache-superset/core<br/>(superset-core)"]
        ChartControls["@superset-ui/chart-controls"]
        Switchboard["@superset-ui/switchboard"]
        GeneratorSuperset["@superset-ui/generator-superset"]
    end

    subgraph "Plugins (@superset-ui/plugin-*)"
        Echarts["plugin-chart-echarts"]
        Table["plugin-chart-table"]
        PivotTable["plugin-chart-pivot-table"]
        Handlebars["plugin-chart-handlebars"]
        PointClusterMap["plugin-chart-point-cluster-map"]
        PresetDeckgl["preset-chart-deckgl"]
    end

    subgraph "Main Application (src/)"
        Views["views/ (SPA Routes)"]
        Features["features/ (Modals & Logic)"]
        Dashboard["dashboard/ (Grid & Layout)"]
        Explore["explore/ (Chart Builder)"]
    end

    RootPkg -.-> Core
    RootPkg -.-> ApacheCore
    RootPkg -.-> Echarts
    RootPkg -.-> Table
    RootPkg -.-> PivotTable
    RootPkg -.-> Handlebars
    RootPkg -.-> PointClusterMap
    RootPkg -.-> PresetDeckgl
    RootPkg -.-> ChartControls
    RootPkg -.-> Switchboard
    RootPkg -.-> GeneratorSuperset
    RootPkg -.-> Views
    Core --> Echarts
    ChartControls --> Explore
```
Sources: [superset-frontend/package.json:1-38](), [superset-frontend/package-lock.json:1-17](), [superset-frontend/package-lock.json:52-73]()

**Workspace Configuration:**
The monorepo structure is defined in `superset-frontend/package.json` [superset-frontend/package.json:34-38](), which includes `packages/*`, `plugins/*`, and `src/setup/*`. Internal packages like `@apache-superset/core` are linked via local file paths in the lockfile [superset-frontend/package-lock.json:11-17]().

---

## Core UI and Shared Libraries

Shared logic and UI elements are abstracted into internal packages to ensure consistency across different subsystems (SQL Lab, Explore, Dashboard).

| Package | Purpose | Key Entry Point |
|:---|:---|:---|
| `@superset-ui/core` | Core types, theme definitions, and base UI components. | [superset-frontend/packages/superset-ui-core/package.json:24-31]() |
| `@apache-superset/core` | Internal UI elements, APIs, and utility functions. | [superset-frontend/packages/superset-core/package.json:11-17]() |
| `@superset-ui/chart-controls` | Shared control definitions (e.g., metric selectors) used in Explore. | [superset-frontend/package.json:129]() |
| `@superset-ui/generator-superset` | Scaffolding tool for Superset development. | [superset-frontend/packages/generator-superset/package.json:25-26]() |
Sources: [superset-frontend/packages/superset-ui-core/package.json:24-31](), [superset-frontend/packages/superset-core/package.json:11-17](), [superset-frontend/package.json:129](), [superset-frontend/packages/generator-superset/package.json:25-26]()

The `@superset-ui/core` package provides foundational components like `Menu` and `Icons` [superset-frontend/packages/superset-ui-core/package.json:52-95](), while `@apache-superset/core` handles domain-specific exports like `translation`, `theme`, and `sqlLab` [superset-frontend/packages/superset-core/package.json:50-69]().

For details, see [Core UI Components and Extension API](#3.2).

---

## Major UI Subsystems

### SQL Lab Interface
SQL Lab is the interactive SQL IDE. It manages complex state including query editors, execution history, and table metadata previews. 
- **Key Components:** Managed under `src/SqlLab` (referenced via [superset-frontend/packages/superset-core/package.json:50-53]()).
- **Functionality:** Handles query execution and backend persistence. The interface is accessible via the main navigation [superset-frontend/src/features/home/RightMenu.tsx:166-170]().

For details, see [SQL Lab Interface](#3.5).

### Dashboard System
The Dashboard system renders a grid of charts and markdown components. 
- **Key Features:** Layout management, cross-filtering, and tab support.
- **State:** Utilizes Redux for dashboard information and user permissions [superset-frontend/src/features/home/RightMenu.tsx:143-150]().

For details, see [Dashboard System](#3.3).

### Explore and Visualization Plugins
The Explore interface is the primary tool for building charts. It uses a dynamic "Control Panel" system where chart plugins define their own configuration UI.
- **Plugin Architecture:** Visualization types are registered as independent packages, such as `@superset-ui/plugin-chart-echarts` [superset-frontend/plugins/plugin-chart-echarts/package.json:2-4]() and `@superset-ui/plugin-chart-table` [superset-frontend/plugins/plugin-chart-table/package.json:2-4](). Other examples include `@superset-ui/plugin-chart-pivot-table` [superset-frontend/plugins/plugin-chart-pivot-table/package.json:2-4]() and `@superset-ui/plugin-chart-point-cluster-map` [superset-frontend/plugins/plugin-chart-point-cluster-map/package.json:2-4]().
- **Data Pipeline:** Plugins like Handlebars allow users to write custom templates to render data [superset-frontend/plugins/plugin-chart-handlebars/package.json:2-4]().

For details, see [Chart Plugins and Visualization](#3.6) and [Explore Interface and Chart Builder](#3.7).

---

## State Management and Data Flow

Superset uses **Redux** for global state management. The `RightMenu` component demonstrates how the frontend consumes state for user permissions, feature flags, and navigation [superset-frontend/src/features/home/RightMenu.tsx:143-158]().

### UI State and API Bridge
```mermaid
graph LR
    subgraph "UI Component Space"
        RightMenuComp["RightMenu.tsx"]
        SubMenuComp["SubMenu.tsx"]
    end

    subgraph "Redux State Space"
        StateUser["state.user"]
        StateCommon["state.common.conf"]
        StateDash["state.dashboardInfo"]
    end

    subgraph "API Space"
        SClient["SupersetClient"]
        ExtReg["getExtensionsRegistry()"]
    end

    RightMenuComp --> StateUser
    RightMenuComp --> StateCommon
    RightMenuComp --> SClient
    RightMenuComp --> ExtReg
    SubMenuComp --> StateDash
```
Sources: [superset-frontend/src/features/home/RightMenu.tsx:143-158](), [superset-frontend/src/features/home/RightMenu.tsx:181-205]()

**Permissions and Access:**
The frontend checks for permissions like `can_sqllab` or `can_write` on `Dashboard` to toggle UI elements like the "Connect database" or "Create dataset" buttons [superset-frontend/src/features/home/RightMenu.tsx:166-170]().

---

## Build and Development Tooling

The frontend uses **Webpack** for bundling and **Lerna** for monorepo versioning and publishing.

- **Build Scripts:** `npm run build` for production and `npm run dev-server` for local development [superset-frontend/package.json:41-53]().
- **Testing:** Uses **Jest** for unit tests [superset-frontend/package.json:50-51]() and **Playwright** for end-to-end testing [superset-frontend/package.json:75-79]().
- **Code Quality:** Enforced via **oxlint** for fast linting [superset-frontend/package.json:56-59]() and **TypeScript** for static type checking [superset-frontend/package.json:89]().
- **Plugins:** Specific scripts exist for building and versioning plugins [superset-frontend/package.json:67-74]().

For details, see [Build System and Monorepo](#3.1).
Sources: [superset-frontend/package.json:39-92]()

---

# Page: Build System and Monorepo

# Build System and Monorepo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.envrc.example](.envrc.example)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [docker-compose-image-tag.yml](docker-compose-image-tag.yml)
- [docker-compose-light.yml](docker-compose-light.yml)
- [docker-compose-non-dev.yml](docker-compose-non-dev.yml)
- [docker-compose.yml](docker-compose.yml)
- [docker/.env](docker/.env)
- [docker/.env-local.example](docker/.env-local.example)
- [docker/docker-bootstrap.sh](docker/docker-bootstrap.sh)
- [docker/docker-frontend.sh](docker/docker-frontend.sh)
- [docker/entrypoints/docker-ci.sh](docker/entrypoints/docker-ci.sh)
- [requirements/translations.in](requirements/translations.in)
- [scripts/__init__.py](scripts/__init__.py)
- [scripts/change_detector.py](scripts/change_detector.py)
- [scripts/docker-compose-up.sh](scripts/docker-compose-up.sh)
- [superset-core/CHANGELOG.md](superset-core/CHANGELOG.md)
- [superset-core/README.md](superset-core/README.md)
- [superset-core/pyproject.toml](superset-core/pyproject.toml)
- [superset-extensions-cli/README.md](superset-extensions-cli/README.md)
- [superset-extensions-cli/pyproject.toml](superset-extensions-cli/pyproject.toml)
- [superset-extensions-cli/src/superset_extensions_cli/templates/gitignore.j2](superset-extensions-cli/src/superset_extensions_cli/templates/gitignore.j2)
- [superset-frontend/.gitignore](superset-frontend/.gitignore)
- [superset-frontend/package-lock.json](superset-frontend/package-lock.json)
- [superset-frontend/package.json](superset-frontend/package.json)
- [superset-frontend/packages/generator-superset/package.json](superset-frontend/packages/generator-superset/package.json)
- [superset-frontend/packages/superset-core/CHANGELOG.md](superset-frontend/packages/superset-core/CHANGELOG.md)
- [superset-frontend/packages/superset-core/README.md](superset-frontend/packages/superset-core/README.md)
- [superset-frontend/packages/superset-core/package.json](superset-frontend/packages/superset-core/package.json)
- [superset-frontend/packages/superset-ui-chart-controls/package.json](superset-frontend/packages/superset-ui-chart-controls/package.json)
- [superset-frontend/packages/superset-ui-core/package.json](superset-frontend/packages/superset-ui-core/package.json)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/package.json](superset-frontend/plugins/plugin-chart-ag-grid-table/package.json)
- [superset-frontend/plugins/plugin-chart-cartodiagram/package.json](superset-frontend/plugins/plugin-chart-cartodiagram/package.json)
- [superset-frontend/plugins/plugin-chart-echarts/package.json](superset-frontend/plugins/plugin-chart-echarts/package.json)
- [superset-frontend/plugins/plugin-chart-handlebars/package.json](superset-frontend/plugins/plugin-chart-handlebars/package.json)
- [superset-frontend/plugins/plugin-chart-partition/package.json](superset-frontend/plugins/plugin-chart-partition/package.json)
- [superset-frontend/plugins/plugin-chart-pivot-table/package.json](superset-frontend/plugins/plugin-chart-pivot-table/package.json)
- [superset-frontend/plugins/plugin-chart-point-cluster-map/package.json](superset-frontend/plugins/plugin-chart-point-cluster-map/package.json)
- [superset-frontend/plugins/plugin-chart-table/package.json](superset-frontend/plugins/plugin-chart-table/package.json)
- [superset-frontend/plugins/preset-chart-deckgl/package.json](superset-frontend/plugins/preset-chart-deckgl/package.json)
- [superset-frontend/tools/webpack.proxy-config.test.js](superset-frontend/tools/webpack.proxy-config.test.js)
- [superset-frontend/webpack.config.js](superset-frontend/webpack.config.js)
- [superset-frontend/webpack.proxy-config.js](superset-frontend/webpack.proxy-config.js)
- [tests/unit_tests/docker_compose_image_tag_test.py](tests/unit_tests/docker_compose_image_tag_test.py)
- [tests/unit_tests/scheduled_docker_image_refresh_test.py](tests/unit_tests/scheduled_docker_image_refresh_test.py)
- [tests/unit_tests/scripts/change_detector_test.py](tests/unit_tests/scripts/change_detector_test.py)

</details>



## Purpose and Scope

This document details the frontend monorepo architecture and build system for Apache Superset. It covers the Lerna-managed workspace structure under `superset-frontend/`, Webpack 5 configuration, package versioning strategies, module federation, and local package linking via npm workspaces. For backend containerization and orchestration, see [Deployment](#5). For frontend development workflows, see [Development Workflow](#7.1).

---

## Monorepo Architecture

The Superset frontend is organized as an npm workspaces monorepo managed via **Lerna**, containing core libraries, chart controls, setup utilities, and dozens of chart plugins located under `superset-frontend/packages/` and `superset-frontend/plugins/`.

### Workspace Structure

```mermaid
graph TB
    Root["superset-frontend/"]
    
    subgraph "CorePackages"
        CoreUI["@superset-ui/core<br/>packages/superset-ui-core/"]
        ApacheCore["@apache-superset/core<br/>packages/superset-core/"]
        ChartControls["@superset-ui/chart-controls<br/>packages/superset-ui-chart-controls/"]
        Switchboard["@superset-ui/switchboard<br/>packages/superset-ui-switchboard/"]
        Generator["@superset-ui/generator-superset<br/>packages/generator-superset/"]
    end
    
    subgraph "ChartPlugins"
        Echarts["@superset-ui/plugin-chart-echarts<br/>plugins/plugin-chart-echarts/"]
        Table["@superset-ui/plugin-chart-table<br/>plugins/plugin-chart-table/"]
        AgGrid["@superset-ui/plugin-chart-ag-grid-table<br/>plugins/plugin-chart-ag-grid-table/"]
        DeckGL["@superset-ui/preset-chart-deckgl<br/>plugins/preset-chart-deckgl/"]
        Handlebars["@superset-ui/plugin-chart-handlebars<br/>plugins/plugin-chart-handlebars/"]
        PivotTable["@superset-ui/plugin-chart-pivot-table<br/>plugins/plugin-chart-pivot-table/"]
        PointClusterMap["@superset-ui/plugin-chart-point-cluster-map<br/>plugins/plugin-chart-point-cluster-map/"]
        Cartodiagram["@superset-ui/plugin-chart-cartodiagram<br/>plugins/plugin-chart-cartodiagram/"]
    end
    
    subgraph "SetupPackages"
        Setup["src/setup/*<br/>(Setup scripts)"]
    end
    
    Root --> CoreUI
    Root --> ApacheCore
    Root --> ChartControls
    Root --> Switchboard
    Root --> Generator
    Root --> Echarts
    Root --> Table
    Root --> AgGrid
    Root --> DeckGL
    Root --> Handlebars
    Root --> PivotTable
    Root --> PointClusterMap
    Root --> Cartodiagram
    Root --> Setup
```

**Sources:** [superset-frontend/package.json:34-38](), [superset-frontend/package-lock.json:11-15]()

### Package Dependency Model

Local packages are linked using standard `file:` or workspace protocols inside `package.json`, enabling real-time cross-package referencing during development.

| Package Type | Purpose | Version | Example |
|--------------|---------|---------|---------|
| **Core UI Packages** | Reusable UI components, theme utilities, and APIs | 0.20.4 | `@superset-ui/core` [superset-frontend/packages/superset-ui-core/package.json:3]() |
| **Apache Core** | Foundation utilities, authentication, navigation primitives | 0.1.0 | `@apache-superset/core` [superset-frontend/packages/superset-core/package.json:3]() |
| **Chart Controls** | Shared chart control panels and properties | 0.20.3 | `@superset-ui/chart-controls` [superset-frontend/packages/superset-ui-chart-controls/package.json:3]() |
| **Chart Plugins** | Visualization rendering plugins (ECharts, Table, Deck.gl) | 0.20.3 | `@superset-ui/plugin-chart-echarts` [superset-frontend/plugins/plugin-chart-echarts/package.json:3]() |
| **Generator** | Scaffolding tool for generating custom packages/plugins | 0.20.3 | `@superset-ui/generator-superset` [superset-frontend/packages/generator-superset/package.json:3]() |

```mermaid
graph LR
    MainApp["MainApplication<br/>superset-frontend/src/"]
    
    CoreUI["@superset-ui/core"]
    ApacheCore["@apache-superset/core"]
    ChartControls["@superset-ui/chart-controls"]
    
    Echarts["plugin-chart-echarts"]
    Table["plugin-chart-table"]
    DeckGL["preset-chart-deckgl"]
    Handlebars["plugin-chart-handlebars"]
    PivotTable["plugin-chart-pivot-table"]
    PointClusterMap["plugin-chart-point-cluster-map"]
    Cartodiagram["plugin-chart-cartodiagram"]
    
    MainApp --> CoreUI
    MainApp --> ApacheCore
    MainApp --> Echarts
    MainApp --> Table
    MainApp --> DeckGL
    MainApp --> Handlebars
    MainApp --> PivotTable
    MainApp --> PointClusterMap
    MainApp --> Cartodiagram
    
    Echarts --> CoreUI
    Echarts --> ChartControls
    Table --> CoreUI
    Table --> ChartControls
    DeckGL --> CoreUI
    DeckGL --> ChartControls
    Handlebars --> CoreUI
    Handlebars --> ChartControls
    PivotTable --> CoreUI
    PivotTable --> ChartControls
    PointClusterMap --> CoreUI
    PointClusterMap --> ChartControls
    Cartodiagram --> CoreUI
    Cartodiagram --> ChartControls
    
    ChartControls --> CoreUI
    CoreUI --> ApacheCore
```

**Sources:** [superset-frontend/package.json:93-131](), [superset-frontend/packages/superset-ui-core/package.json:3](), [superset-frontend/package-lock.json:17-73](), [superset-frontend/packages/superset-core/package.json:3](), [superset-frontend/packages/superset-ui-chart-controls/package.json:3](), [superset-frontend/plugins/plugin-chart-echarts/package.json:3](), [superset-frontend/plugins/plugin-chart-table/package.json:3](), [superset-frontend/plugins/preset-chart-deckgl/package.json:3](), [superset-frontend/plugins/plugin-chart-handlebars/package.json:3](), [superset-frontend/plugins/plugin-chart-pivot-table/package.json:3](), [superset-frontend/plugins/plugin-chart-point-cluster-map/package.json:3](), [superset-frontend/plugins/plugin-chart-cartodiagram/package.json:3](), [superset-frontend/packages/generator-superset/package.json:3]()

---

## Lerna Configuration and Versioning

Superset uses **Lerna** to orchestrate multi-package releases, dependency version bumping, and changelog generation across the workspace.

### Versioning Workflow

```mermaid
graph TB
    subgraph "VersionManagement"
        Conventional["ConventionalCommits<br/>--conventional-commits"]
        CreateVersion["lerna version"]
        GitTag["GitTag<br/>plugins-and-packages-vX.Y.Z"]
        GitHubRelease["GitHubRelease"]
    end
    
    subgraph "PublishingPipeline"
        Build["npm run plugins:build"]
        Publish["lerna publish from-package"]
        NPM["npmRegistry"]
    end
    
    Conventional --> CreateVersion
    CreateVersion --> GitTag
    CreateVersion --> GitHubRelease
    Build --> Publish
    Publish --> NPM
```

### Key npm Scripts

From [superset-frontend/package.json:39-92]():

| Script | Command | Purpose |
|--------|---------|---------|
| `plugins:create-conventional-version` | `lerna version --conventional-commits` | Auto-detect version increments based on conventional commit logs [superset-frontend/package.json:69]() |
| `plugins:create-minor-version` | `lerna version minor` | Bump all workspace packages to next minor version [superset-frontend/package.json:70]() |
| `plugins:create-patch-version` | `lerna version patch` | Bump all workspace packages to next patch version [superset-frontend/package.json:71]() |
| `plugins:publish-all` | `lerna publish from-package` | Publish workspace packages to the npm registry [superset-frontend/package.json:72]() |
| `plugins:release-conventional` | Build + Conventional Version + Publish | Automated release workflow [superset-frontend/package.json:73]() |
| `prune` | Clean build targets (`lib`, `esm`) | Remove generated build artifacts prior to rebuilding [superset-frontend/package.json:82]() |

**Sources:** [superset-frontend/package.json:69-74](), [superset-frontend/package.json:82]()

---

## Webpack 5 Build System

The build system utilizes **Webpack 5** configured in [superset-frontend/webpack.config.js](), providing advanced code splitting, module federation, and asset management.

### Entry Points and Output Structure

```mermaid
graph LR
    subgraph "EntryPoints"
        SPA["spa<br/>src/views/index.tsx"]
        Embedded["embedded<br/>src/embedded/index.tsx"]
    end
    
    subgraph "OutputBundles"
        SPAJS["spa.[hash].entry.js"]
        EmbeddedJS["embedded.[hash].entry.js"]
        Chunks["[hash].chunk.js<br/>(Code-split chunks)"]
    end
    
    SPA --> SPAJS
    Embedded --> EmbeddedJS
    SPA --> Chunks
    Embedded --> Chunks
```

**Build Output Rules:**
- **Development Naming:** Uses `[name].[contenthash:8].entry.js` and `[name].[contenthash:8].chunk.js` [superset-frontend/webpack.config.js:76-83]().
- **Production Naming:** Uses `[name].[chunkhash].entry.js` for long-term browser caching [superset-frontend/webpack.config.js:78-86]().
- **Output Destination:** Compiled files are written to `../superset/static/assets/` [superset-frontend/webpack.config.js:49]().

**Sources:** [superset-frontend/webpack.config.js:49](), [superset-frontend/webpack.config.js:76-99]()

### Module Federation and Optimization

- **Module Federation:** Exposes shared dependencies (`react`, `react-dom`, `antd`, `@apache-superset/core`) to allow remote entry integration [superset-frontend/webpack.config.js:170-194]().
- **Memory Allocation:** Build scripts define `NODE_OPTIONS=--max_old_space_size=8192` to prevent JavaScript heap exhaustion during massive monorepo builds [superset-frontend/package.json:41-42]().

**Sources:** [superset-frontend/package.json:41-42](), [superset-frontend/webpack.config.js:170-194]()

---

## Transpilation, Compilation, and Type Checking

### Pipeline Flow

```mermaid
graph LR
    subgraph "SourceFiles"
        TSX["*.tsx files"]
        TS["*.ts files"]
    end
    
    subgraph "Transpilation"
        BabelLoader["Babel / SWC Loader<br/>- JSX conversion<br/>- TypeScript downleveling"]
    end
    
    subgraph "Validation"
        TypeCheck["ForkTsCheckerWebpackPlugin<br/>(Async type checking)"]
        Refresh["ReactRefreshWebpackPlugin<br/>(HMR support)"]
    end
    
    TSX --> BabelLoader
    TS --> BabelLoader
    BabelLoader --> TypeCheck
    BabelLoader --> Refresh
```

**Sources:** [superset-frontend/webpack.config.js:36-37](), [superset-frontend/webpack.config.js:201-211]()

### TypeScript Validation

Type checking is decoupled from the asset bundling pass via `ForkTsCheckerWebpackPlugin` during Webpack compilation [superset-frontend/webpack.config.js:36](), and verified independently across packages via `tsc --noEmit` [superset-frontend/package.json:89]().

**Sources:** [superset-frontend/package.json:89](), [superset-frontend/webpack.config.js:36]()

---

## Development vs Production Modes

Mode configuration is resolved via arguments passed to Webpack [superset-frontend/webpack.config.js:58-72]():

```javascript
const {
  mode = 'development',
} = parsedArgs;

const isDevMode = mode !== 'production';
const isDevServer = process.argv[1]?.includes('webpack-dev-server') ?? false;
```

- **Development Mode:** Enables `ReactRefreshWebpackPlugin` for Hot Module Replacement (HMR) and source maps [superset-frontend/webpack.config.js:201-211]().
- **Production Mode:** Enables asset cleaning (`output.clean = true`) [superset-frontend/webpack.config.js:101-103](), code minification, and CSS extraction via `MiniCssExtractPlugin` and `LightningCSS` [superset-frontend/webpack.config.js:28-30]().

**Sources:** [superset-frontend/webpack.config.js:28-30](), [superset-frontend/webpack.config.js:58-72](), [superset-frontend/webpack.config.js:101-103](), [superset-frontend/webpack.config.js:201-211]()

---

## npm Scripts and Build Commands

Core scripts defined in [superset-frontend/package.json:39-92]():

| Script | Command | Purpose |
|--------|---------|---------|
| `build` | `cross-env ... webpack --mode production` | Production asset build [superset-frontend/package.json:41]() |
| `build-dev` | `cross-env ... webpack --mode development` | Development asset build [superset-frontend/package.json:42]() |
| `dev` | `webpack --mode=development --watch` | Local watch mode compilation [superset-frontend/package.json:52]() |
| `dev-server` | `webpack-dev-server` | Webpack Dev Server with HMR [superset-frontend/package.json:53]() |
| `type` | `tsc --noEmit` | Comprehensive TypeScript check across packages [superset-frontend/package.json:89]() |
| `lint` | `oxlint` | High-performance linting [superset-frontend/package.json:56]() |

**Sources:** [superset-frontend/package.json:41-56](), [superset-frontend/package.json:89]()

---

## Plugin Build System and Module Formats

Packages and chart plugins generate dual module outputs supporting both CommonJS (`lib/`) and ES Modules (`esm/`) as declared in package export maps:

[superset-frontend/packages/superset-ui-core/package.json:24-31]():
```json
{
  "main": "lib/index.js",
  "module": "esm/index.js",
  "exports": {
    ".": {
      "import": "./esm/index.js",
      "require": "./lib/index.js",
      "types": "./lib/index.d.ts"
    }
  }
}
```

**Sources:** [superset-frontend/packages/superset-ui-core/package.json:24-31](), [superset-frontend/packages/superset-core/package.json:11-17]()

---

# Page: Core UI Components and Extension API

# Core UI Components and Extension API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [docs/admin_docs/configuration/networking-settings.mdx](docs/admin_docs/configuration/networking-settings.mdx)
- [docs/admin_docs/configuration/timezones.mdx](docs/admin_docs/configuration/timezones.mdx)
- [docs/admin_docs/installation/docker-compose.mdx](docs/admin_docs/installation/docker-compose.mdx)
- [docs/admin_docs/installation/kubernetes.mdx](docs/admin_docs/installation/kubernetes.mdx)
- [superset-embedded-sdk/README.md](superset-embedded-sdk/README.md)
- [superset-embedded-sdk/babel.config.js](superset-embedded-sdk/babel.config.js)
- [superset-embedded-sdk/package-lock.json](superset-embedded-sdk/package-lock.json)
- [superset-embedded-sdk/package.json](superset-embedded-sdk/package.json)
- [superset-embedded-sdk/release-if-necessary.js](superset-embedded-sdk/release-if-necessary.js)
- [superset-embedded-sdk/src/const.ts](superset-embedded-sdk/src/const.ts)
- [superset-embedded-sdk/src/guestTokenRefresh.test.ts](superset-embedded-sdk/src/guestTokenRefresh.test.ts)
- [superset-embedded-sdk/src/guestTokenRefresh.ts](superset-embedded-sdk/src/guestTokenRefresh.ts)
- [superset-embedded-sdk/src/index.ts](superset-embedded-sdk/src/index.ts)
- [superset-embedded-sdk/src/withTimeout.test.ts](superset-embedded-sdk/src/withTimeout.test.ts)
- [superset-embedded-sdk/src/withTimeout.ts](superset-embedded-sdk/src/withTimeout.ts)
- [superset-embedded-sdk/tsconfig.json](superset-embedded-sdk/tsconfig.json)
- [superset-frontend/cypress-base/cypress/e2e/explore/utils.ts](superset-frontend/cypress-base/cypress/e2e/explore/utils.ts)
- [superset-frontend/packages/superset-core/src/commands/index.ts](superset-frontend/packages/superset-core/src/commands/index.ts)
- [superset-frontend/packages/superset-core/src/editors/index.ts](superset-frontend/packages/superset-core/src/editors/index.ts)
- [superset-frontend/packages/superset-core/src/sqlLab/index.ts](superset-frontend/packages/superset-core/src/sqlLab/index.ts)
- [superset-frontend/packages/superset-ui-core/src/components/AsyncAceEditor/AsyncAceEditor.test.tsx](superset-frontend/packages/superset-ui-core/src/components/AsyncAceEditor/AsyncAceEditor.test.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/AsyncAceEditor/emojiWidthPatch.test.ts](superset-frontend/packages/superset-ui-core/src/components/AsyncAceEditor/emojiWidthPatch.test.ts)
- [superset-frontend/packages/superset-ui-core/src/components/AsyncAceEditor/emojiWidthPatch.ts](superset-frontend/packages/superset-ui-core/src/components/AsyncAceEditor/emojiWidthPatch.ts)
- [superset-frontend/packages/superset-ui-core/src/components/AsyncAceEditor/index.tsx](superset-frontend/packages/superset-ui-core/src/components/AsyncAceEditor/index.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/Badge/index.tsx](superset-frontend/packages/superset-ui-core/src/components/Badge/index.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/Collapse/Collapse.tsx](superset-frontend/packages/superset-ui-core/src/components/Collapse/Collapse.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/DropdownContainer/types.ts](superset-frontend/packages/superset-ui-core/src/components/DropdownContainer/types.ts)
- [superset-frontend/packages/superset-ui-core/src/components/Icons/AntdEnhanced.tsx](superset-frontend/packages/superset-ui-core/src/components/Icons/AntdEnhanced.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/PageHeaderWithActions/index.tsx](superset-frontend/packages/superset-ui-core/src/components/PageHeaderWithActions/index.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/ProgressBar/ProgressBar.test.tsx](superset-frontend/packages/superset-ui-core/src/components/ProgressBar/ProgressBar.test.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/ProgressBar/index.tsx](superset-frontend/packages/superset-ui-core/src/components/ProgressBar/index.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/Select/Select.stories.tsx](superset-frontend/packages/superset-ui-core/src/components/Select/Select.stories.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/Select/Select.test.tsx](superset-frontend/packages/superset-ui-core/src/components/Select/Select.test.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/Select/Select.tsx](superset-frontend/packages/superset-ui-core/src/components/Select/Select.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/Select/constants.ts](superset-frontend/packages/superset-ui-core/src/components/Select/constants.ts)
- [superset-frontend/packages/superset-ui-core/src/components/Select/styles.tsx](superset-frontend/packages/superset-ui-core/src/components/Select/styles.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/Select/types.ts](superset-frontend/packages/superset-ui-core/src/components/Select/types.ts)
- [superset-frontend/packages/superset-ui-core/src/components/Table/index.tsx](superset-frontend/packages/superset-ui-core/src/components/Table/index.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/TableCollection/TableCollection.test.tsx](superset-frontend/packages/superset-ui-core/src/components/TableCollection/TableCollection.test.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/TableCollection/index.tsx](superset-frontend/packages/superset-ui-core/src/components/TableCollection/index.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/TableCollection/utils.tsx](superset-frontend/packages/superset-ui-core/src/components/TableCollection/utils.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/TelemetryPixel/TelemetryPixel.test.tsx](superset-frontend/packages/superset-ui-core/src/components/TelemetryPixel/TelemetryPixel.test.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/TelemetryPixel/index.tsx](superset-frontend/packages/superset-ui-core/src/components/TelemetryPixel/index.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/antdDomContract.test.tsx](superset-frontend/packages/superset-ui-core/src/components/antdDomContract.test.tsx)
- [superset-frontend/packages/superset-ui-core/src/connection/index.ts](superset-frontend/packages/superset-ui-core/src/connection/index.ts)
- [superset-frontend/packages/superset-ui-core/src/query/getClientErrorObject.ts](superset-frontend/packages/superset-ui-core/src/query/getClientErrorObject.ts)
- [superset-frontend/packages/superset-ui-core/src/query/index.ts](superset-frontend/packages/superset-ui-core/src/query/index.ts)
- [superset-frontend/packages/superset-ui-core/src/ui-overrides/types.ts](superset-frontend/packages/superset-ui-core/src/ui-overrides/types.ts)
- [superset-frontend/packages/superset-ui-core/src/utils/html.test.tsx](superset-frontend/packages/superset-ui-core/src/utils/html.test.tsx)
- [superset-frontend/packages/superset-ui-core/src/utils/html.tsx](superset-frontend/packages/superset-ui-core/src/utils/html.tsx)
- [superset-frontend/packages/superset-ui-core/src/utils/lruCache.ts](superset-frontend/packages/superset-ui-core/src/utils/lruCache.ts)
- [superset-frontend/packages/superset-ui-core/src/utils/tooltip.ts](superset-frontend/packages/superset-ui-core/src/utils/tooltip.ts)
- [superset-frontend/packages/superset-ui-core/test/query/getClientErrorObject.test.ts](superset-frontend/packages/superset-ui-core/test/query/getClientErrorObject.test.ts)
- [superset-frontend/packages/superset-ui-core/test/utils/lruCache.test.ts](superset-frontend/packages/superset-ui-core/test/utils/lruCache.test.ts)
- [superset-frontend/packages/superset-ui-core/test/utils/tooltip.test.ts](superset-frontend/packages/superset-ui-core/test/utils/tooltip.test.ts)
- [superset-frontend/playwright/components/ListView/BulkSelect.ts](superset-frontend/playwright/components/ListView/BulkSelect.ts)
- [superset-frontend/playwright/components/ListView/index.ts](superset-frontend/playwright/components/ListView/index.ts)
- [superset-frontend/playwright/components/modals/DeleteConfirmationModal.ts](superset-frontend/playwright/components/modals/DeleteConfirmationModal.ts)
- [superset-frontend/playwright/pages/ChartListPage.ts](superset-frontend/playwright/pages/ChartListPage.ts)
- [superset-frontend/playwright/pages/DashboardListPage.ts](superset-frontend/playwright/pages/DashboardListPage.ts)
- [superset-frontend/playwright/pages/DatasetListPage.ts](superset-frontend/playwright/pages/DatasetListPage.ts)
- [superset-frontend/playwright/pages/EmbeddedPage.ts](superset-frontend/playwright/pages/EmbeddedPage.ts)
- [superset-frontend/playwright/tests/chart/chart-list.spec.ts](superset-frontend/playwright/tests/chart/chart-list.spec.ts)
- [superset-frontend/playwright/tests/dashboard/dashboard-list.spec.ts](superset-frontend/playwright/tests/dashboard/dashboard-list.spec.ts)
- [superset-frontend/playwright/tests/dataset/create-dataset.spec.ts](superset-frontend/playwright/tests/dataset/create-dataset.spec.ts)
- [superset-frontend/playwright/tests/dataset/dataset-list.spec.ts](superset-frontend/playwright/tests/dataset/dataset-list.spec.ts)
- [superset-frontend/playwright/utils/constants.ts](superset-frontend/playwright/utils/constants.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/renderers/NumericCellRenderer.tsx](superset-frontend/plugins/plugin-chart-ag-grid-table/src/renderers/NumericCellRenderer.tsx)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/test/NumericCellRenderer.test.tsx](superset-frontend/plugins/plugin-chart-ag-grid-table/test/NumericCellRenderer.test.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/utils/forecast.ts](superset-frontend/plugins/plugin-chart-echarts/src/utils/forecast.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/utils/forecast.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/utils/forecast.test.ts)
- [superset-frontend/spec/helpers/ProviderWrapper.tsx](superset-frontend/spec/helpers/ProviderWrapper.tsx)
- [superset-frontend/src/SqlLab/components/ColumnElement/index.tsx](superset-frontend/src/SqlLab/components/ColumnElement/index.tsx)
- [superset-frontend/src/SqlLab/components/EditorWrapper/EditorWrapper.test.tsx](superset-frontend/src/SqlLab/components/EditorWrapper/EditorWrapper.test.tsx)
- [superset-frontend/src/SqlLab/components/EditorWrapper/index.tsx](superset-frontend/src/SqlLab/components/EditorWrapper/index.tsx)
- [superset-frontend/src/SqlLab/components/EditorWrapper/useKeywords.test.ts](superset-frontend/src/SqlLab/components/EditorWrapper/useKeywords.test.ts)
- [superset-frontend/src/SqlLab/components/EditorWrapper/useKeywords.ts](superset-frontend/src/SqlLab/components/EditorWrapper/useKeywords.ts)
- [superset-frontend/src/SqlLab/components/EstimateQueryCostButton/EstimateQueryCostButton.test.tsx](superset-frontend/src/SqlLab/components/EstimateQueryCostButton/EstimateQueryCostButton.test.tsx)
- [superset-frontend/src/SqlLab/components/ExploreCtasResultsButton/ExploreCtasResultsButton.test.tsx](superset-frontend/src/SqlLab/components/ExploreCtasResultsButton/ExploreCtasResultsButton.test.tsx)
- [superset-frontend/src/SqlLab/components/ExploreCtasResultsButton/index.tsx](superset-frontend/src/SqlLab/components/ExploreCtasResultsButton/index.tsx)
- [superset-frontend/src/SqlLab/components/ExploreResultsButton/ExploreResultsButton.test.tsx](superset-frontend/src/SqlLab/components/ExploreResultsButton/ExploreResultsButton.test.tsx)
- [superset-frontend/src/SqlLab/components/ExploreResultsButton/index.tsx](superset-frontend/src/SqlLab/components/ExploreResultsButton/index.tsx)
- [superset-frontend/src/SqlLab/components/QueryLimitSelect/QueryLimitSelect.test.tsx](superset-frontend/src/SqlLab/components/QueryLimitSelect/QueryLimitSelect.test.tsx)
- [superset-frontend/src/SqlLab/components/QueryLimitSelect/index.tsx](superset-frontend/src/SqlLab/components/QueryLimitSelect/index.tsx)
- [superset-frontend/src/SqlLab/components/SaveDatasetActionButton/index.tsx](superset-frontend/src/SqlLab/components/SaveDatasetActionButton/index.tsx)
- [superset-frontend/src/SqlLab/components/TableExploreTree/TableExploreTree.test.tsx](superset-frontend/src/SqlLab/components/TableExploreTree/TableExploreTree.test.tsx)
- [superset-frontend/src/SqlLab/components/TableExploreTree/TreeNodeRenderer.tsx](superset-frontend/src/SqlLab/components/TableExploreTree/TreeNodeRenderer.tsx)
- [superset-frontend/src/SqlLab/components/TableExploreTree/index.tsx](superset-frontend/src/SqlLab/components/TableExploreTree/index.tsx)
- [superset-frontend/src/SqlLab/components/TableExploreTree/useTreeData.ts](superset-frontend/src/SqlLab/components/TableExploreTree/useTreeData.ts)
- [superset-frontend/src/components/FilterableTable/useCellContentParser.test.ts](superset-frontend/src/components/FilterableTable/useCellContentParser.test.ts)
- [superset-frontend/src/components/FilterableTable/useCellContentParser.ts](superset-frontend/src/components/FilterableTable/useCellContentParser.ts)
- [superset-frontend/src/components/FilterableTable/utils.test.tsx](superset-frontend/src/components/FilterableTable/utils.test.tsx)
- [superset-frontend/src/components/FilterableTable/utils.tsx](superset-frontend/src/components/FilterableTable/utils.tsx)
- [superset-frontend/src/components/JsonModal/JsonModal.test.tsx](superset-frontend/src/components/JsonModal/JsonModal.test.tsx)
- [superset-frontend/src/components/JsonModal/index.tsx](superset-frontend/src/components/JsonModal/index.tsx)
- [superset-frontend/src/components/JsonModal/types.ts](superset-frontend/src/components/JsonModal/types.ts)
- [superset-frontend/src/components/ListView/ActionsBar.tsx](superset-frontend/src/components/ListView/ActionsBar.tsx)
- [superset-frontend/src/components/ListView/ListView.test.tsx](superset-frontend/src/components/ListView/ListView.test.tsx)
- [superset-frontend/src/components/ListView/ListView.tsx](superset-frontend/src/components/ListView/ListView.tsx)
- [superset-frontend/src/components/ListView/utils.ts](superset-frontend/src/components/ListView/utils.ts)
- [superset-frontend/src/components/UiConfigContext/index.tsx](superset-frontend/src/components/UiConfigContext/index.tsx)
- [superset-frontend/src/core/authentication/index.ts](superset-frontend/src/core/authentication/index.ts)
- [superset-frontend/src/core/commands/index.ts](superset-frontend/src/core/commands/index.ts)
- [superset-frontend/src/core/editors/AceEditorProvider.test.tsx](superset-frontend/src/core/editors/AceEditorProvider.test.tsx)
- [superset-frontend/src/core/editors/AceEditorProvider.tsx](superset-frontend/src/core/editors/AceEditorProvider.tsx)
- [superset-frontend/src/core/extensions/index.ts](superset-frontend/src/core/extensions/index.ts)
- [superset-frontend/src/core/index.ts](superset-frontend/src/core/index.ts)
- [superset-frontend/src/core/models.ts](superset-frontend/src/core/models.ts)
- [superset-frontend/src/core/sqlLab/index.ts](superset-frontend/src/core/sqlLab/index.ts)
- [superset-frontend/src/core/sqlLab/models.ts](superset-frontend/src/core/sqlLab/models.ts)
- [superset-frontend/src/core/utils.ts](superset-frontend/src/core/utils.ts)
- [superset-frontend/src/dashboard/actions/dashboardState.test.ts](superset-frontend/src/dashboard/actions/dashboardState.test.ts)
- [superset-frontend/src/dashboard/actions/dashboardState.ts](superset-frontend/src/dashboard/actions/dashboardState.ts)
- [superset-frontend/src/dashboard/actions/sliceEntities.ts](superset-frontend/src/dashboard/actions/sliceEntities.ts)
- [superset-frontend/src/dashboard/components/Header/useHeaderAutoRefresh.test.tsx](superset-frontend/src/dashboard/components/Header/useHeaderAutoRefresh.test.tsx)
- [superset-frontend/src/dashboard/components/Header/useHeaderAutoRefresh.ts](superset-frontend/src/dashboard/components/Header/useHeaderAutoRefresh.ts)
- [superset-frontend/src/dashboard/components/gridComponents/Markdown/Markdown.test.tsx](superset-frontend/src/dashboard/components/gridComponents/Markdown/Markdown.test.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FilterControls/FilterControl.tsx](superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FilterControls/FilterControl.tsx)
- [superset-frontend/src/embedded/EmbeddedContextProviders.tsx](superset-frontend/src/embedded/EmbeddedContextProviders.tsx)
- [superset-frontend/src/embedded/api.tsx](superset-frontend/src/embedded/api.tsx)
- [superset-frontend/src/embedded/getInitialThemeMode.test.ts](superset-frontend/src/embedded/getInitialThemeMode.test.ts)
- [superset-frontend/src/embedded/getInitialThemeMode.ts](superset-frontend/src/embedded/getInitialThemeMode.ts)
- [superset-frontend/src/embedded/index.test.tsx](superset-frontend/src/embedded/index.test.tsx)
- [superset-frontend/src/embedded/index.tsx](superset-frontend/src/embedded/index.tsx)
- [superset-frontend/src/embedded/utils.test.ts](superset-frontend/src/embedded/utils.test.ts)
- [superset-frontend/src/embedded/utils.ts](superset-frontend/src/embedded/utils.ts)
- [superset-frontend/src/explore/components/controls/ColorSchemeControl/ColorSchemeControl.test.tsx](superset-frontend/src/explore/components/controls/ColorSchemeControl/ColorSchemeControl.test.tsx)
- [superset-frontend/src/explore/components/controls/ColorSchemeControl/index.tsx](superset-frontend/src/explore/components/controls/ColorSchemeControl/index.tsx)
- [superset-frontend/src/features/alerts/components/RecipientIcon.tsx](superset-frontend/src/features/alerts/components/RecipientIcon.tsx)
- [superset-frontend/src/features/home/ActivityTable.tsx](superset-frontend/src/features/home/ActivityTable.tsx)
- [superset-frontend/src/features/home/types.ts](superset-frontend/src/features/home/types.ts)
- [superset-frontend/src/filters/components/Select/SelectFilterPlugin.test.tsx](superset-frontend/src/filters/components/Select/SelectFilterPlugin.test.tsx)
- [superset-frontend/src/filters/components/Select/SelectFilterPlugin.tsx](superset-frontend/src/filters/components/Select/SelectFilterPlugin.tsx)
- [superset-frontend/src/filters/components/Select/buildQuery.test.ts](superset-frontend/src/filters/components/Select/buildQuery.test.ts)
- [superset-frontend/src/filters/components/Select/buildQuery.ts](superset-frontend/src/filters/components/Select/buildQuery.ts)
- [superset-frontend/src/hooks/apiResources/catalogs.test.ts](superset-frontend/src/hooks/apiResources/catalogs.test.ts)
- [superset-frontend/src/pages/Home/Home.test.tsx](superset-frontend/src/pages/Home/Home.test.tsx)
- [superset-frontend/src/pages/Home/index.tsx](superset-frontend/src/pages/Home/index.tsx)
- [superset-frontend/src/utils/localStorageHelpers.ts](superset-frontend/src/utils/localStorageHelpers.ts)
- [superset-frontend/src/views/RootContextProviders.tsx](superset-frontend/src/views/RootContextProviders.tsx)
- [superset-frontend/src/views/index.tsx](superset-frontend/src/views/index.tsx)
- [superset-frontend/src/views/menu.test.tsx](superset-frontend/src/views/menu.test.tsx)
- [superset-frontend/src/views/menu.tsx](superset-frontend/src/views/menu.tsx)
- [superset/mcp_service/dashboard/tool/get_dashboard_datasets.py](superset/mcp_service/dashboard/tool/get_dashboard_datasets.py)
- [superset/reports/notifications/__init__.py](superset/reports/notifications/__init__.py)
- [tests/unit_tests/mcp_service/dashboard/tool/test_get_dashboard_datasets.py](tests/unit_tests/mcp_service/dashboard/tool/test_get_dashboard_datasets.py)
- [tests/unit_tests/security/test_embedded_guest_chart_access.py](tests/unit_tests/security/test_embedded_guest_chart_access.py)
- [tests/unit_tests/tasks/test_deletion_retention.py](tests/unit_tests/tasks/test_deletion_retention.py)

</details>



This page describes the core UI component libraries, the theming system, and the extension APIs that provide shared functionality across the Superset frontend application. It covers the `@superset-ui/core` package, the `ExtensionsRegistry`, core components like `Select`, `ListView`, `SuperChart`, `Icons`, and `AsyncAceEditor`, as well as the Embedded SDK for third-party integrations.

---

## Core Package Architecture

The frontend codebase is organized into a monorepo where `@superset-ui/core` serves as the foundational package for UI development, providing standardized components, utilities, and the plugin architecture.

### UI System Overview

```mermaid
graph TB
    subgraph "Application Layer"
        Dash["DashboardSystem"]
        Exp["ExploreInterface"]
        Emb["EmbeddedApp[superset-frontend/src/embedded/index.tsx]"]
        ChartList["ChartList[superset-frontend/src/pages/ChartList/index.tsx]"]
        DashboardList["DashboardList[superset-frontend/src/pages/DashboardList/index.tsx]"]
    end

    subgraph "Core UI Layer (@superset-ui/core)"
        subgraph "Components"
            Select["Select[superset-frontend/packages/superset-ui-core/src/components/Select/Select.tsx]"]
            LV["ListView[superset-frontend/src/components/ListView/ListView.tsx]"]
            SC["SuperChart[superset-frontend/packages/superset-ui-core/src/chart/components/SuperChart.tsx]"]
            Icons["Icons[superset-frontend/packages/superset-ui-core/src/components/Icons/AntdEnhanced.tsx]"]
            Editor["AsyncAceEditor[superset-frontend/packages/superset-ui-core/src/components/AsyncAceEditor/index.tsx]"]
        end
        subgraph "Infrastructure"
            Theme["ThemeController[superset-frontend/src/embedded/EmbeddedContextProviders.tsx]"]
            Reg["ExtensionsRegistry[superset-frontend/packages/superset-ui-core/src/ui-overrides/ExtensionsRegistry.ts]"]
        end
    end

    subgraph "Styling & Tokens"
        Antd["Ant Design Tokens"]
        Emotion["EmotionStyled"]
    end

    Dash --> Select
    Exp --> SC
    Emb --> Theme
    Select --> Emotion
    Theme --> Antd
    ChartList --> LV
    DashboardList --> LV
    LV --> Select
    LV --> SC
    LV --> Icons
```
Sources: [superset-frontend/packages/superset-ui-core/src/components/Select/Select.tsx:110-152](), [superset-frontend/src/pages/ChartList/index.tsx:68-74](), [superset-frontend/src/pages/DashboardList/index.tsx:60-64](), [superset-frontend/src/embedded/EmbeddedContextProviders.tsx:47-48](), [superset-frontend/packages/superset-ui-core/src/chart/components/SuperChart.tsx:1-10](), [superset-frontend/src/components/ListView/ListView.tsx:55-137](), [superset-frontend/packages/superset-ui-core/src/components/Icons/AntdEnhanced.tsx:1-25](), [superset-frontend/packages/superset-ui-core/src/components/AsyncAceEditor/index.tsx:1-20]()

---

## Core UI Components

### Standardized Select Component
The `Select` component in `@superset-ui/core` is a customized version of Ant Design's Select component [superset-frontend/packages/superset-ui-core/src/components/Select/Select.tsx:98-109](). It provides a standardized API supporting both static and asynchronous data loading for various use cases within Superset.

- **One-Line Mode**: Optimized for space-constrained headers, it manages `stableMaxTagCount` and measures width to ensure the dropdown aligns with the collapsed input [superset-frontend/packages/superset-ui-core/src/components/Select/Select.tsx:169-194]().
- **Sorting and Tokenization**: Implements `makeQuoteAwareTokenizer` for handling complex input strings and `sortSelectedFirstHelper` to keep active selections visible [superset-frontend/packages/superset-ui-core/src/components/Select/Select.tsx:43-60]().
- **Virtualization**: Uses `VIRTUAL_THRESHOLD` (set to 100) to maintain performance when rendering large option sets [superset-frontend/packages/superset-ui-core/src/components/Select/constants.ts:1-78]().
- **Filter Plugin Integration**: The `SelectFilterPlugin` utilizes this component for native filters, handling data masking, search, and inverse selection logic [superset-frontend/src/filters/components/Select/SelectFilterPlugin.tsx:119-151]().

Sources: [superset-frontend/packages/superset-ui-core/src/components/Select/Select.tsx:98-194](), [superset-frontend/packages/superset-ui-core/src/components/Select/constants.ts:1-78](), [superset-frontend/src/filters/components/Select/SelectFilterPlugin.tsx:119-151]()

### ListView and TableCollection
The `ListView` component provides the standard interface for resource management (Dashboards, Charts, Saved Queries) [superset-frontend/src/components/ListView/ListView.tsx:55-137]().
- **Architecture**: It uses list state hooks and `TableCollection` for rendering data grids [superset-frontend/src/components/ListView/ListView.tsx:31-54]().
- **Styling**: Utilizes Emotion `styled` blocks for layout containers, bulk action bars, and pagination controls [superset-frontend/src/components/ListView/ListView.tsx:55-212]().

Sources: [superset-frontend/src/components/ListView/ListView.tsx:31-212]()

### SuperChart Component
The `SuperChart` component is a core building block for rendering visualizations across Superset. It acts as a wrapper around various chart plugins, providing a consistent interface for data fetching, error handling, and rendering.
- **Dynamic Plugin Loading**: It leverages the chart metadata registry to dynamically load and render different chart types [superset-frontend/packages/superset-ui-core/src/chart/components/SuperChart.tsx:1-50]().
- **Error Boundary**: Integrates error handling boundaries to gracefully isolate chart rendering crashes.

Sources: [superset-frontend/packages/superset-ui-core/src/chart/components/SuperChart.tsx:1-50]()

### Icons and AsyncAceEditor
- **Icons**: Provided via `AntdEnhanced.tsx` and related icon packages, wrapping design system icons for consistent sizing and styling [superset-frontend/packages/superset-ui-core/src/components/Icons/AntdEnhanced.tsx:1-40]().
- **AsyncAceEditor**: Located in `packages/superset-ui-core/src/components/AsyncAceEditor/index.tsx`, this component lazily loads the Ace editor for SQL Lab and query control panels, reducing initial bundle weight.

Sources: [superset-frontend/packages/superset-ui-core/src/components/Icons/AntdEnhanced.tsx:1-40](), [superset-frontend/packages/superset-ui-core/src/components/AsyncAceEditor/index.tsx:1-30]()

---

## Extension API and Registry

Superset provides extension points through the `ExtensionsRegistry` and the `getExtensionsRegistry` utility. This allows the core application to be extended with custom components without modifying the main codebase [superset-frontend/packages/superset-ui-core/src/ui-overrides/ExtensionsRegistry.ts:1-31]().

- **ExtensionsRegistry**: A singleton instance that manages UI overrides and extensions, allowing developers to register custom components or modify existing ones at runtime [superset-frontend/packages/superset-ui-core/src/ui-overrides/ExtensionsRegistry.ts:1-31]().
- **Database & Dataset Extensions**: Defined in `types.ts`, supporting custom connection panels, SQL form extensions, and delete-related actions [superset-frontend/packages/superset-ui-core/src/ui-overrides/types.ts:98-158]().

Sources: [superset-frontend/packages/superset-ui-core/src/ui-overrides/ExtensionsRegistry.ts:1-31](), [superset-frontend/packages/superset-ui-core/src/ui-overrides/types.ts:98-158]()

---

## Theming System

Superset's theming system allows for customization of the application's appearance using Emotion and Ant Design tokens.
- **ThemeController**: Manages theme configurations, supporting light, dark, and system modes across embedded and standard views [superset-frontend/src/embedded/EmbeddedContextProviders.tsx:40-60]().
- **Theme Tokens**: Provided via `@apache-superset/core/theme` for consistent color palettes, typography, and spacing.

Sources: [superset-frontend/src/embedded/EmbeddedContextProviders.tsx:40-60]()

---

## Embedded SDK

The `@superset-ui/embedded-sdk` allows third-party applications to securely embed Superset dashboards using an iframe-based architecture and Guest Tokens [superset-embedded-sdk/src/index.ts:35-130]().

### SDK Methods and Communication

```mermaid
graph TD
    subgraph "HostApplication"
        HostApp["HostAppLogic"]
        EmbedFn["embedDashboard()[superset-embedded-sdk/src/index.ts]"]
    end

    subgraph "@superset-ui/embedded-sdk"
        SB_Host["SwitchboardHost"]
        TokenRef["guestTokenRefresh[superset-embedded-sdk/src/guestTokenRefresh.ts]"]
    end

    subgraph "SupersetIframe"
        SB_Guest["SwitchboardGuest"]
        EmbIndex["EmbeddedApp[superset-frontend/src/embedded/index.tsx]"]
        Store["ReduxStore"]
        LazyDashboardPage["LazyDashboardPage"]
    end

    HostApp --> EmbedFn
    EmbedFn --> SB_Host
    SB_Host <== "PostMessage" ==> SB_Guest
    TokenRef --> SB_Host
    SB_Guest --> EmbIndex
    EmbIndex --> Store
    EmbIndex --> LazyDashboardPage
    Store -- "observeDataMask" --> SB_Guest
```
Sources: [superset-embedded-sdk/src/index.ts:129-142](), [superset-frontend/src/embedded/index.tsx:106-132](), [superset-embedded-sdk/README.md:43-75]()

---

## Summary of Core Entities

| Code Entity | File Path | Role |
|-------------|-----------|------|
| `Select` | `packages/superset-ui-core/src/components/Select/Select.tsx` | Specialized dropdown with virtualization and async support. |
| `ListView` | `src/components/ListView/ListView.tsx` | Main component for resource list views (CRUD). |
| `SuperChart` | `packages/superset-ui-core/src/chart/components/SuperChart.tsx` | Generic component for rendering various chart types. |
| `AsyncAceEditor` | `packages/superset-ui-core/src/components/AsyncAceEditor/index.tsx` | Lazily loaded code editor for SQL queries and templates. |
| `embedDashboard` | `superset-embedded-sdk/src/index.ts` | Entry point for embedding Superset in external apps. |
| `ExtensionsRegistry` | `packages/superset-ui-core/src/ui-overrides/ExtensionsRegistry.ts` | Registry for application-level UI overrides. |
| `ThemeController` | `src/embedded/EmbeddedContextProviders.tsx` | Manages theme configuration for embedded content. |

Sources: [superset-frontend/packages/superset-ui-core/src/components/Select/Select.tsx:93-134](), [superset-frontend/src/components/ListView/ListView.tsx:54-136](), [superset-frontend/packages/superset-ui-core/src/chart/components/SuperChart.tsx:1-10](), [superset-embedded-sdk/src/index.ts:129-142](), [superset-frontend/packages/superset-ui-core/src/ui-overrides/ExtensionsRegistry.ts:1-30](), [superset-frontend/src/embedded/EmbeddedContextProviders.tsx:48-48](), [superset-frontend/packages/superset-ui-core/src/components/AsyncAceEditor/index.tsx:1-30]()

---

# Page: Dashboard System

# Dashboard System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [superset-frontend/cypress-base/cypress/e2e/dashboard/shared_dashboard_functions.ts](superset-frontend/cypress-base/cypress/e2e/dashboard/shared_dashboard_functions.ts)
- [superset-frontend/cypress-base/cypress/e2e/explore/chart.test.js](superset-frontend/cypress-base/cypress/e2e/explore/chart.test.js)
- [superset-frontend/packages/superset-ui-core/src/components/Label/Label.test.tsx](superset-frontend/packages/superset-ui-core/src/components/Label/Label.test.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/Label/index.tsx](superset-frontend/packages/superset-ui-core/src/components/Label/index.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/Tooltip/index.tsx](superset-frontend/packages/superset-ui-core/src/components/Tooltip/index.tsx)
- [superset-frontend/packages/superset-ui-core/src/query/types/Filter.ts](superset-frontend/packages/superset-ui-core/src/query/types/Filter.ts)
- [superset-frontend/spec/fixtures/mockChartQueries.js](superset-frontend/spec/fixtures/mockChartQueries.js)
- [superset-frontend/spec/fixtures/mockDashboardFormData.ts](superset-frontend/spec/fixtures/mockDashboardFormData.ts)
- [superset-frontend/spec/fixtures/mockExploreFormData.ts](superset-frontend/spec/fixtures/mockExploreFormData.ts)
- [superset-frontend/spec/fixtures/mockNativeFilters.ts](superset-frontend/spec/fixtures/mockNativeFilters.ts)
- [superset-frontend/src/components/Chart/ChartContextMenu/ChartContextMenu.test.tsx](superset-frontend/src/components/Chart/ChartContextMenu/ChartContextMenu.test.tsx)
- [superset-frontend/src/components/Chart/ChartContextMenu/ChartContextMenu.tsx](superset-frontend/src/components/Chart/ChartContextMenu/ChartContextMenu.tsx)
- [superset-frontend/src/components/Chart/ChartContextMenu/useContextMenu.test.tsx](superset-frontend/src/components/Chart/ChartContextMenu/useContextMenu.test.tsx)
- [superset-frontend/src/components/Chart/DrillBy/DrillByChart.test.tsx](superset-frontend/src/components/Chart/DrillBy/DrillByChart.test.tsx)
- [superset-frontend/src/components/Chart/DrillBy/DrillByChart.tsx](superset-frontend/src/components/Chart/DrillBy/DrillByChart.tsx)
- [superset-frontend/src/components/Chart/DrillBy/DrillByModal.test.tsx](superset-frontend/src/components/Chart/DrillBy/DrillByModal.test.tsx)
- [superset-frontend/src/components/Chart/DrillBy/DrillByModal.tsx](superset-frontend/src/components/Chart/DrillBy/DrillByModal.tsx)
- [superset-frontend/src/components/Chart/DrillBy/useResultsTableView.test.ts](superset-frontend/src/components/Chart/DrillBy/useResultsTableView.test.ts)
- [superset-frontend/src/components/Chart/DrillBy/useResultsTableView.tsx](superset-frontend/src/components/Chart/DrillBy/useResultsTableView.tsx)
- [superset-frontend/src/components/Chart/DrillDetail/DrillDetailPane.test.tsx](superset-frontend/src/components/Chart/DrillDetail/DrillDetailPane.test.tsx)
- [superset-frontend/src/components/Chart/DrillDetail/DrillDetailPane.tsx](superset-frontend/src/components/Chart/DrillDetail/DrillDetailPane.tsx)
- [superset-frontend/src/components/Chart/types.ts](superset-frontend/src/components/Chart/types.ts)
- [superset-frontend/src/components/ErrorMessage/BasicErrorAlert.tsx](superset-frontend/src/components/ErrorMessage/BasicErrorAlert.tsx)
- [superset-frontend/src/components/ErrorMessage/PreformattedErrorDescription.tsx](superset-frontend/src/components/ErrorMessage/PreformattedErrorDescription.tsx)
- [superset-frontend/src/components/LastQueriedLabel/index.tsx](superset-frontend/src/components/LastQueriedLabel/index.tsx)
- [superset-frontend/src/components/Modal/StandardModal.tsx](superset-frontend/src/components/Modal/StandardModal.tsx)
- [superset-frontend/src/components/RowCountLabel/RowCountLabel.test.tsx](superset-frontend/src/components/RowCountLabel/RowCountLabel.test.tsx)
- [superset-frontend/src/components/RowCountLabel/index.tsx](superset-frontend/src/components/RowCountLabel/index.tsx)
- [superset-frontend/src/dashboard/components/DashboardBuilder/DashboardBuilder.test.tsx](superset-frontend/src/dashboard/components/DashboardBuilder/DashboardBuilder.test.tsx)
- [superset-frontend/src/dashboard/components/DashboardBuilder/DashboardBuilder.tsx](superset-frontend/src/dashboard/components/DashboardBuilder/DashboardBuilder.tsx)
- [superset-frontend/src/dashboard/components/DashboardBuilder/state.ts](superset-frontend/src/dashboard/components/DashboardBuilder/state.ts)
- [superset-frontend/src/dashboard/components/Header/Header.test.tsx](superset-frontend/src/dashboard/components/Header/Header.test.tsx)
- [superset-frontend/src/dashboard/components/Header/HeadlessAutoRefresh.test.tsx](superset-frontend/src/dashboard/components/Header/HeadlessAutoRefresh.test.tsx)
- [superset-frontend/src/dashboard/components/Header/HeadlessAutoRefresh.tsx](superset-frontend/src/dashboard/components/Header/HeadlessAutoRefresh.tsx)
- [superset-frontend/src/dashboard/components/Header/index.tsx](superset-frontend/src/dashboard/components/Header/index.tsx)
- [superset-frontend/src/dashboard/components/Header/useHeaderActionsDropdownMenu.tsx](superset-frontend/src/dashboard/components/Header/useHeaderActionsDropdownMenu.tsx)
- [superset-frontend/src/dashboard/components/PropertiesModal/PropertiesModal.test.tsx](superset-frontend/src/dashboard/components/PropertiesModal/PropertiesModal.test.tsx)
- [superset-frontend/src/dashboard/components/PropertiesModal/index.tsx](superset-frontend/src/dashboard/components/PropertiesModal/index.tsx)
- [superset-frontend/src/dashboard/components/PropertiesModal/sections/AccessSection.tsx](superset-frontend/src/dashboard/components/PropertiesModal/sections/AccessSection.tsx)
- [superset-frontend/src/dashboard/components/PropertiesModal/sections/AdvancedSection.tsx](superset-frontend/src/dashboard/components/PropertiesModal/sections/AdvancedSection.tsx)
- [superset-frontend/src/dashboard/components/PropertiesModal/sections/BasicInfoSection.test.tsx](superset-frontend/src/dashboard/components/PropertiesModal/sections/BasicInfoSection.test.tsx)
- [superset-frontend/src/dashboard/components/PropertiesModal/sections/BasicInfoSection.tsx](superset-frontend/src/dashboard/components/PropertiesModal/sections/BasicInfoSection.tsx)
- [superset-frontend/src/dashboard/components/PropertiesModal/sections/StylingSection.test.tsx](superset-frontend/src/dashboard/components/PropertiesModal/sections/StylingSection.test.tsx)
- [superset-frontend/src/dashboard/components/PropertiesModal/sections/StylingSection.tsx](superset-frontend/src/dashboard/components/PropertiesModal/sections/StylingSection.tsx)
- [superset-frontend/src/dashboard/components/SliceHeader/SliceHeader.test.tsx](superset-frontend/src/dashboard/components/SliceHeader/SliceHeader.test.tsx)
- [superset-frontend/src/dashboard/components/SliceHeader/SliceInfo.test.tsx](superset-frontend/src/dashboard/components/SliceHeader/SliceInfo.test.tsx)
- [superset-frontend/src/dashboard/components/SliceHeader/SliceInfo.tsx](superset-frontend/src/dashboard/components/SliceHeader/SliceInfo.tsx)
- [superset-frontend/src/dashboard/components/SliceHeader/index.tsx](superset-frontend/src/dashboard/components/SliceHeader/index.tsx)
- [superset-frontend/src/dashboard/components/SliceHeaderControls/SliceHeaderControls.subdirectory.test.tsx](superset-frontend/src/dashboard/components/SliceHeaderControls/SliceHeaderControls.subdirectory.test.tsx)
- [superset-frontend/src/dashboard/components/SliceHeaderControls/SliceHeaderControls.test.tsx](superset-frontend/src/dashboard/components/SliceHeaderControls/SliceHeaderControls.test.tsx)
- [superset-frontend/src/dashboard/components/SliceHeaderControls/index.tsx](superset-frontend/src/dashboard/components/SliceHeaderControls/index.tsx)
- [superset-frontend/src/dashboard/components/SliceHeaderControls/types.ts](superset-frontend/src/dashboard/components/SliceHeaderControls/types.ts)
- [superset-frontend/src/dashboard/components/SyncDashboardState/index.tsx](superset-frontend/src/dashboard/components/SyncDashboardState/index.tsx)
- [superset-frontend/src/dashboard/components/URLShortLinkButton/index.tsx](superset-frontend/src/dashboard/components/URLShortLinkButton/index.tsx)
- [superset-frontend/src/dashboard/components/gridComponents/Chart/Chart.test.tsx](superset-frontend/src/dashboard/components/gridComponents/Chart/Chart.test.tsx)
- [superset-frontend/src/dashboard/components/gridComponents/Chart/Chart.tsx](superset-frontend/src/dashboard/components/gridComponents/Chart/Chart.tsx)
- [superset-frontend/src/dashboard/components/menu/ShareMenuItems/ShareMenuItems.test.tsx](superset-frontend/src/dashboard/components/menu/ShareMenuItems/ShareMenuItems.test.tsx)
- [superset-frontend/src/dashboard/components/menu/ShareMenuItems/index.tsx](superset-frontend/src/dashboard/components/menu/ShareMenuItems/index.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FilterBar.test.tsx](superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FilterBar.test.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FilterBarSettings/FilterBarSettings.test.tsx](superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FilterBarSettings/FilterBarSettings.test.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FilterBarSettings/index.tsx](superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FilterBarSettings/index.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FilterControls/FilterControls.overflow.test.tsx](superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FilterControls/FilterControls.overflow.test.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FilterControls/FilterControls.test.tsx](superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FilterControls/FilterControls.test.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FilterControls/FilterControls.tsx](superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FilterControls/FilterControls.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FilterControls/types.ts](superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FilterControls/types.ts)
- [superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FiltersDropdownContent/FiltersDropdownContent.test.tsx](superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FiltersDropdownContent/FiltersDropdownContent.test.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FiltersDropdownContent/index.tsx](superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FiltersDropdownContent/index.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FiltersOutOfScopeCollapsible/index.tsx](superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FiltersOutOfScopeCollapsible/index.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FilterBar/Header/index.tsx](superset-frontend/src/dashboard/components/nativeFilters/FilterBar/Header/index.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FilterBar/Horizontal.tsx](superset-frontend/src/dashboard/components/nativeFilters/FilterBar/Horizontal.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FilterBar/HorizontalFilterBar.test.tsx](superset-frontend/src/dashboard/components/nativeFilters/FilterBar/HorizontalFilterBar.test.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FilterBar/Vertical.tsx](superset-frontend/src/dashboard/components/nativeFilters/FilterBar/Vertical.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FilterBar/index.tsx](superset-frontend/src/dashboard/components/nativeFilters/FilterBar/index.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FilterBar/types.ts](superset-frontend/src/dashboard/components/nativeFilters/FilterBar/types.ts)
- [superset-frontend/src/dashboard/components/nativeFilters/FilterBar/useFilterControlFactory.tsx](superset-frontend/src/dashboard/components/nativeFilters/FilterBar/useFilterControlFactory.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FilterCard/FilterCard.test.tsx](superset-frontend/src/dashboard/components/nativeFilters/FilterCard/FilterCard.test.tsx)
- [superset-frontend/src/dashboard/containers/Dashboard.ts](superset-frontend/src/dashboard/containers/Dashboard.ts)
- [superset-frontend/src/dashboard/containers/DashboardPage.test.tsx](superset-frontend/src/dashboard/containers/DashboardPage.test.tsx)
- [superset-frontend/src/dashboard/containers/DashboardPage.tsx](superset-frontend/src/dashboard/containers/DashboardPage.tsx)
- [superset-frontend/src/dashboard/types.ts](superset-frontend/src/dashboard/types.ts)
- [superset-frontend/src/dashboard/util/resolveCssImports.test.ts](superset-frontend/src/dashboard/util/resolveCssImports.test.ts)
- [superset-frontend/src/dashboard/util/resolveCssImports.ts](superset-frontend/src/dashboard/util/resolveCssImports.ts)
- [superset-frontend/src/explore/components/ChartPills.tsx](superset-frontend/src/explore/components/ChartPills.tsx)
- [superset-frontend/src/explore/components/DataTableControl/FilterInput.test.tsx](superset-frontend/src/explore/components/DataTableControl/FilterInput.test.tsx)
- [superset-frontend/src/explore/components/DataTableControl/index.tsx](superset-frontend/src/explore/components/DataTableControl/index.tsx)
- [superset-frontend/src/explore/components/DataTablesPane/components/DataTableControls.tsx](superset-frontend/src/explore/components/DataTablesPane/components/DataTableControls.tsx)
- [superset-frontend/src/explore/components/DataTablesPane/components/SamplesPane.tsx](superset-frontend/src/explore/components/DataTablesPane/components/SamplesPane.tsx)
- [superset-frontend/src/explore/components/DataTablesPane/components/SingleQueryResultPane.tsx](superset-frontend/src/explore/components/DataTablesPane/components/SingleQueryResultPane.tsx)
- [superset-frontend/src/explore/components/DataTablesPane/components/useResultsPane.tsx](superset-frontend/src/explore/components/DataTablesPane/components/useResultsPane.tsx)
- [superset-frontend/src/explore/components/DataTablesPane/test/DataTableControls.test.tsx](superset-frontend/src/explore/components/DataTablesPane/test/DataTableControls.test.tsx)
- [superset-frontend/src/explore/components/DataTablesPane/test/DataTablesPane.test.tsx](superset-frontend/src/explore/components/DataTablesPane/test/DataTablesPane.test.tsx)
- [superset-frontend/src/explore/components/DataTablesPane/test/SamplesPane.test.tsx](superset-frontend/src/explore/components/DataTablesPane/test/SamplesPane.test.tsx)
- [superset-frontend/src/explore/components/DataTablesPane/test/useResultsPane.test.tsx](superset-frontend/src/explore/components/DataTablesPane/test/useResultsPane.test.tsx)
- [superset-frontend/src/explore/components/DataTablesPane/types.ts](superset-frontend/src/explore/components/DataTablesPane/types.ts)
- [superset-frontend/src/explore/components/PropertiesModal/PropertiesModal.test.tsx](superset-frontend/src/explore/components/PropertiesModal/PropertiesModal.test.tsx)
- [superset-frontend/src/explore/components/PropertiesModal/index.tsx](superset-frontend/src/explore/components/PropertiesModal/index.tsx)
- [superset-frontend/src/explore/controlUtils/getFormDataFromDashboardContext.test.ts](superset-frontend/src/explore/controlUtils/getFormDataFromDashboardContext.test.ts)
- [superset-frontend/src/explore/controlUtils/getFormDataWithDashboardContext.ts](superset-frontend/src/explore/controlUtils/getFormDataWithDashboardContext.ts)
- [superset-frontend/src/features/datasets/metadataBar/useDatasetMetadataBar.test.tsx](superset-frontend/src/features/datasets/metadataBar/useDatasetMetadataBar.test.tsx)
- [superset-frontend/src/features/datasets/metadataBar/useDatasetMetadataBar.tsx](superset-frontend/src/features/datasets/metadataBar/useDatasetMetadataBar.tsx)
- [superset-frontend/src/features/versionHistory/DashboardVersionHistory.test.tsx](superset-frontend/src/features/versionHistory/DashboardVersionHistory.test.tsx)
- [superset-frontend/src/filters/components/Select/SelectFilterPlugin.stories.tsx](superset-frontend/src/filters/components/Select/SelectFilterPlugin.stories.tsx)
- [superset-frontend/src/hooks/apiResources/datasets.test.ts](superset-frontend/src/hooks/apiResources/datasets.test.ts)
- [superset-frontend/src/hooks/apiResources/datasets.ts](superset-frontend/src/hooks/apiResources/datasets.ts)
- [superset-frontend/src/hooks/usePermissions.ts](superset-frontend/src/hooks/usePermissions.ts)
- [superset-frontend/src/types/DashboardContextForExplore.ts](superset-frontend/src/types/DashboardContextForExplore.ts)
- [superset-frontend/src/utils/colorScheme.ts](superset-frontend/src/utils/colorScheme.ts)
- [superset-frontend/src/utils/simpleFilterToAdhoc.ts](superset-frontend/src/utils/simpleFilterToAdhoc.ts)
- [superset/views/datasource/views.py](superset/views/datasource/views.py)
- [tests/unit_tests/views/datasource/views_test.py](tests/unit_tests/views/datasource/views_test.py)

</details>



The dashboard system in Apache Superset is a sophisticated React-based orchestration layer that manages data visualization layout, real-time filtering, layout persistence, and interactive data exploration. It utilizes a hierarchical JSON position model to define grid layouts and a Redux-driven state management system (`RootState`) to synchronize filters, data masks, and layouts across disparate chart components.

## Architecture Overview

The dashboard system is built around a hierarchical component structure that manages layout, chart rendering, and user interactions. The system supports both edit and view modes, with native filtering capabilities, drag-and-drop functionality for dashboard construction, and advanced chart interaction features like drill-by and drill-to-detail.

### Code-to-System Mapping
The following diagram maps internal code entities to their functional roles within the dashboard rendering lifecycle.

Title: "Dashboard Component Hierarchy"
```mermaid
graph TD
    DashboardBuilder["DashboardBuilder (DashboardBuilder.tsx)"] --> DashboardWrapper["DashboardWrapper"]
    DashboardBuilder --> FilterBar["FilterBar (FilterBar/index.tsx)"]
    DashboardBuilder --> DashboardHeader["DashboardHeader (Header/index.tsx)"]
    DashboardBuilder --> BuilderComponentPane["BuilderComponentPane"]
    
    DashboardWrapper --> DashboardContainer["DashboardContainer (DashboardContainer.tsx)"]
    DashboardContainer --> DashboardComponent["DashboardComponent (DashboardComponent.tsx)"]
    DashboardComponent --> ChartHolder["dashboard-component-chart-holder"]
    ChartHolder --> SliceHeader["SliceHeader (SliceHeader/index.tsx)"]
    ChartHolder --> Chart["Chart (gridComponents/Chart/Chart.tsx)"]
    
    SliceHeader --> SliceHeaderControls["SliceHeaderControls (SliceHeaderControls/index.tsx)"]
    SliceHeaderControls --> ViewQuery["ViewQueryModal"]
    SliceHeaderControls --> DrillDetail["DrillDetailModal"]
    SliceHeaderControls --> ShareMenu["ShareMenuItems"]
    
    FilterBar --> ActionButtons["ActionButtons"]
    FilterBar --> FilterControls["FilterControls (FilterControls.tsx)"]
    
    subgraph "Redux State (RootState)"
        DashboardState["dashboardState"]
        DashboardLayout["dashboardLayout"]
        DataMask["dataMask"]
        NativeFilters["nativeFilters"]
    end
    
    DashboardBuilder -.-> DashboardState
    FilterBar -.-> DataMask
    FilterBar -.-> NativeFilters
    DashboardComponent -.-> DashboardLayout
```
Sources: [superset-frontend/src/dashboard/components/DashboardBuilder/DashboardBuilder.tsx:28-73](), [superset-frontend/src/dashboard/components/nativeFilters/FilterBar/index.tsx:175-250](), [superset-frontend/src/dashboard/types.ts:42-64](), [superset-frontend/src/dashboard/components/SliceHeader/index.tsx:145-186]()

---

## Dashboard Builder & Layout Management

The `DashboardBuilder` component serves as the primary orchestrator for the dashboard interface, managing layout, filtering, and mode switching between edit and view states [superset-frontend/src/dashboard/components/DashboardBuilder/DashboardBuilder.tsx:43-93]().

### Component Structure & JSON Position Model

The dashboard layout is stored as a hierarchical, flat object graph inside Redux under `dashboardLayout.present`, where each node is identified by a unique string ID (e.g., `DASHBOARD_ROOT_ID`, `DASHBOARD_GRID_ID`, or tab / row / chart IDs) [superset-frontend/src/dashboard/types.ts:109-112](). 

Title: "Dashboard Layout Model"
```mermaid
graph LR
    subgraph "Layout Hierarchy"
        ROOT_ID["DASHBOARD_ROOT_ID (constants.ts)"] --> GRID_ID["DASHBOARD_GRID_ID"]
        ROOT_ID --> TABS["Top Level Tabs"]
        GRID_ID --> ROW1["Row Components"]
        GRID_ID --> ROW2["Row Components"]
        ROW1 --> CHART1["Chart Components"]
        ROW2 --> CHART2["Chart Components"]
    end
    
    subgraph "Layout Constants (src/dashboard/constants.ts)"
        BUILDER_WIDTH["BUILDER_SIDEPANEL_WIDTH (320px)"]
        FILTER_WIDTH["OPEN_FILTER_BAR_WIDTH (260px)"]
        CLOSED_WIDTH["CLOSED_FILTER_BAR_WIDTH (32px)"]
    end
```

The `DashboardBuilder` manages layout spacing and sidebars using defined constants:
- `BUILDER_SIDEPANEL_WIDTH` (320px) - Width of the component palette in edit mode [superset-frontend/src/dashboard/constants.ts:66]().
- `OPEN_FILTER_BAR_WIDTH` (260px) - Default width for the expanded filter bar [superset-frontend/src/dashboard/constants.ts:66]().
- `CLOSED_FILTER_BAR_WIDTH` (32px) - Width of the collapsed filter bar [superset-frontend/src/dashboard/constants.ts:66]().

### Tab Support & Navigation

Dashboards support top-level tabs and nested tabs via `DashboardLayout` component nodes. Tab navigation updates the active tab state in Redux (`setActiveTab`) and synchronizes direct paths using utilities like `getDirectPathToTabIndex` [superset-frontend/src/dashboard/components/DashboardBuilder/DashboardBuilder.tsx:51-60](). The filter and scoping engines evaluate whether target charts reside within the currently active tab tree.

Sources: [superset-frontend/src/dashboard/constants.ts:66](), [superset-frontend/src/dashboard/util/constants.ts:71-73](), [superset-frontend/src/dashboard/components/DashboardBuilder/DashboardBuilder.tsx:28-75]()

---

## Slice Headers & Chart Controls

Each chart rendered within a dashboard container is accompanied by a `SliceHeader` and `SliceHeaderControls` component [superset-frontend/src/dashboard/components/SliceHeader/index.tsx:51-51](). These components provide user actions and metadata displays.

### Slice Header Capabilities
- **Editable Title**: Allows inline renaming of charts when edit mode is active [superset-frontend/src/dashboard/components/SliceHeader/index.tsx:46-46]().
- **Badges & Indicators**: Displays native filters badges (`MemoizedFiltersBadge`), row counts, cache freshness timestamps, and cross-filter selection state [superset-frontend/src/dashboard/components/SliceHeader/index.tsx:54-59]().
- **Action Menu (`SliceHeaderControls`)**: Provides dropdown options to force refresh charts, export data to CSV/XLSX/Excel pivot, toggle full-size mode, view query text, explore in the chart builder, and access drill-down features [superset-frontend/src/dashboard/components/SliceHeaderControls/index.tsx:131-141]().
- **Extension Registry**: Supports custom header plugins via `extensionsRegistry.get('dashboard.slice.header')` and custom menu injections via `dashboard.slice.header.menu` [superset-frontend/src/dashboard/components/SliceHeader/index.tsx:195-197](), [superset-frontend/src/dashboard/components/SliceHeaderControls/SliceHeaderControls.test.tsx:191-193]().

Sources: [superset-frontend/src/dashboard/components/SliceHeader/index.tsx:46-61](), [superset-frontend/src/dashboard/components/SliceHeaderControls/index.tsx:131-153]()

---

## Properties Modal

The `PropertiesModal` component manages dashboard metadata, custom CSS styling, color schemes, refresh frequency, and security/access permissions (such as editors and viewers) [superset-frontend/src/dashboard/components/PropertiesModal/index.tsx:73-162]().

### Key Sections & State Management
- **Basic Info**: Edits dashboard title, description, slug, and certification details [superset-frontend/src/dashboard/components/PropertiesModal/index.tsx:94-101]().
- **Styling & Theme**: Configures color schemes and custom CSS with live validation via `AsyncAceEditor` and JSON metadata parsing [superset-frontend/src/dashboard/components/PropertiesModal/index.tsx:128-154]().
- **Access Control**: Integrates with `SubjectPicker` to manage editors and viewers polymorphic subjects [superset-frontend/src/dashboard/components/PropertiesModal/index.tsx:42-46]().
- **Async & Refresh**: Controls auto-refresh intervals and async query execution behavior [superset-frontend/src/dashboard/components/PropertiesModal/index.tsx:152-155]().

Sources: [superset-frontend/src/dashboard/components/PropertiesModal/index.tsx:73-162]()

---

## Drill-by and Drill-to-Detail

Superset dashboards provide robust interactive context menus for deep-dive analysis directly from dashboard charts.

### Context Menu & Drill Architecture
- **`ChartContextMenu`**: Intercepts right-click or click interactions on chart data points to present context-aware menu options including cross-filtering, drill-to-detail, and drill-by [superset-frontend/src/components/Chart/ChartContextMenu/ChartContextMenu.tsx:59-76]().
- **`DrillByModal`**: Allows users to dynamically regroup chart metrics by additional dataset columns, opening a modal interface with breadcrumb navigation and custom query execution [superset-frontend/src/components/Chart/DrillBy/DrillByModal.tsx:159-177]().
- **Drill-to-Detail**: Retrieves underlying row-level records via `ResultsPaneOnDashboard` and `DrillDetailModal`, honoring dataset security permissions and row-level security constraints [superset-frontend/src/dashboard/components/SliceHeaderControls/index.tsx:59-67]().

Sources: [superset-frontend/src/components/Chart/ChartContextMenu/ChartContextMenu.tsx:59-76](), [superset-frontend/src/components/Chart/DrillBy/DrillByModal.tsx:159-177]()

---

## Integration with Filters and Charts

The Dashboard System relies heavily on native filters and data masking to synchronize state across charts.

### Data Masking Pipeline

When a user interacts with the `FilterBar`, filter selections are propagated through the application state:

1.  **Selection**: User changes a value in a native filter component.
2.  **Local State**: `FilterBar` updates its internal state (`dataMaskSelected`) using `useImmer` [superset-frontend/src/dashboard/components/nativeFilters/FilterBar/index.tsx:183-184]().
3.  **Application**: Upon clicking "Apply", `publishDataMask` runs a debounced update that writes state to URL params (via Rison/permalinks) and backend cache keys (`createFilterKey`) [superset-frontend/src/dashboard/components/nativeFilters/FilterBar/index.tsx:97-173]().
4.  **Redux Dispatch**: The `updateDataMask` action dispatches the `extraFormData` and `filterState` to Redux [superset-frontend/src/dataMask/actions/index.ts]().
5.  **Chart Query Trigger**: Charts subscribed to `RootState.dataMask` recalculate their query context and execute data requests with the injected filter payloads.

Title: "Filter Data Flow"
```mermaid
graph TD
    UserInteraction["User Selects Filter Value"] --> FilterBarLocal["FilterBar Local State (dataMaskSelected)"]
    FilterBarLocal --> ApplyAction["ActionButtons: onApply"]
    ApplyAction --> PublishMask["publishDataMask (debounce)"]
    PublishMask --> KVStore["createFilterKey (FilterBar/keyValue.ts)"]
    KVStore --> ReduxUpdate["updateDataMask Action"]
    ReduxUpdate --> DataMaskReducer["dataMask Reducer"]
    DataMaskReducer --> GlobalState["Redux RootState.dataMask"]
    GlobalState --> ChartContainer["DashboardContainer / Chart Query"]
```

Sources: [superset-frontend/src/dashboard/components/nativeFilters/FilterBar/index.tsx:97-173](), [superset-frontend/src/dashboard/components/nativeFilters/FilterBar/keyValue.ts]()

---

## Key Classes and Functions

| Entity | Location | Role |
| :--- | :--- | :--- |
| `DashboardBuilder` | `DashboardBuilder.tsx` | Main layout and grid orchestrator; manages sidebars and mode styling [superset-frontend/src/dashboard/components/DashboardBuilder/DashboardBuilder.tsx:43-93](). |
| `DashboardPage` | `DashboardPage.tsx` | Entry point for dashboard views; handles data fetching via API hooks and state hydration [superset-frontend/src/dashboard/containers/DashboardPage.tsx:130-178](). |
| `FilterBar` | `FilterBar/index.tsx` | Manages native filters, scoping, and data mask synchronization [superset-frontend/src/dashboard/components/nativeFilters/FilterBar/index.tsx:175-180](). |
| `SliceHeaderControls` | `SliceHeaderControls/index.tsx` | Provides chart-level actions (export, refresh, fullscreen, share) [superset-frontend/src/dashboard/components/SliceHeaderControls/index.tsx:106-153](). |
| `PropertiesModal` | `PropertiesModal/index.tsx` | Manages dashboard metadata, color schemes, custom CSS, and access control [superset-frontend/src/dashboard/components/PropertiesModal/index.tsx:73-93](). |
| `ChartContextMenu` | `ChartContextMenu.tsx` | Handles drill-by, cross-filtering, and drill-to-detail interaction context [superset-frontend/src/components/Chart/ChartContextMenu/ChartContextMenu.tsx:59-76](). |
| `DrillByModal` | `DrillByModal.tsx` | Modal dialog for dynamic column regrouping and drill-by data exploration [superset-frontend/src/components/Chart/DrillBy/DrillByModal.tsx:159-177](). |

Sources: [superset-frontend/src/dashboard/components/DashboardBuilder/DashboardBuilder.tsx:43-93](), [superset-frontend/src/dashboard/containers/DashboardPage.tsx:130-178](), [superset-frontend/src/dashboard/components/nativeFilters/FilterBar/index.tsx:97-180](), [superset-frontend/src/dashboard/components/SliceHeaderControls/index.tsx:106-153](), [superset-frontend/src/dashboard/components/PropertiesModal/index.tsx:73-93](), [superset-frontend/src/components/Chart/ChartContextMenu/ChartContextMenu.tsx:59-76](), [superset-frontend/src/components/Chart/DrillBy/DrillByModal.tsx:159-177]()

---

# Page: Native Filters

# Native Filters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [superset-core/src/superset_core/semantic_layers/layer.py](superset-core/src/superset_core/semantic_layers/layer.py)
- [superset-core/tests/semantic_layers/test_types.py](superset-core/tests/semantic_layers/test_types.py)
- [superset-frontend/cypress-base/cypress/e2e/dashboard/utils.ts](superset-frontend/cypress-base/cypress/e2e/dashboard/utils.ts)
- [superset-frontend/cypress-base/cypress/e2e/explore/utils.ts](superset-frontend/cypress-base/cypress/e2e/explore/utils.ts)
- [superset-frontend/cypress-base/cypress/support/directories.ts](superset-frontend/cypress-base/cypress/support/directories.ts)
- [superset-frontend/oxlint.json](superset-frontend/oxlint.json)
- [superset-frontend/packages/superset-ui-core/src/chart/types/Base.ts](superset-frontend/packages/superset-ui-core/src/chart/types/Base.ts)
- [superset-frontend/packages/superset-ui-core/src/components/Collapse/Collapse.tsx](superset-frontend/packages/superset-ui-core/src/components/Collapse/Collapse.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/Select/Select.stories.tsx](superset-frontend/packages/superset-ui-core/src/components/Select/Select.stories.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/Select/Select.test.tsx](superset-frontend/packages/superset-ui-core/src/components/Select/Select.test.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/Select/Select.tsx](superset-frontend/packages/superset-ui-core/src/components/Select/Select.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/Select/constants.ts](superset-frontend/packages/superset-ui-core/src/components/Select/constants.ts)
- [superset-frontend/packages/superset-ui-core/src/components/Select/styles.tsx](superset-frontend/packages/superset-ui-core/src/components/Select/styles.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/Select/types.ts](superset-frontend/packages/superset-ui-core/src/components/Select/types.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/utils/xAxisDrillByFilter.ts](superset-frontend/plugins/plugin-chart-echarts/src/utils/xAxisDrillByFilter.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/utils/xAxisDrillByFilter.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/utils/xAxisDrillByFilter.test.ts)
- [superset-frontend/spec/fixtures/mockStore.js](superset-frontend/spec/fixtures/mockStore.js)
- [superset-frontend/src/components/ImportModal/styles.ts](superset-frontend/src/components/ImportModal/styles.ts)
- [superset-frontend/src/dashboard/actions/dashboardLayout.ts](superset-frontend/src/dashboard/actions/dashboardLayout.ts)
- [superset-frontend/src/dashboard/components/CustomizationsBadge/index.tsx](superset-frontend/src/dashboard/components/CustomizationsBadge/index.tsx)
- [superset-frontend/src/dashboard/components/FiltersBadge/DetailsPanel/DetailsPanel.test.tsx](superset-frontend/src/dashboard/components/FiltersBadge/DetailsPanel/DetailsPanel.test.tsx)
- [superset-frontend/src/dashboard/components/FiltersBadge/DetailsPanel/index.tsx](superset-frontend/src/dashboard/components/FiltersBadge/DetailsPanel/index.tsx)
- [superset-frontend/src/dashboard/components/FiltersBadge/FilterIndicator/FilterIndicator.test.tsx](superset-frontend/src/dashboard/components/FiltersBadge/FilterIndicator/FilterIndicator.test.tsx)
- [superset-frontend/src/dashboard/components/FiltersBadge/FilterIndicator/index.tsx](superset-frontend/src/dashboard/components/FiltersBadge/FilterIndicator/index.tsx)
- [superset-frontend/src/dashboard/components/FiltersBadge/FiltersBadge.test.tsx](superset-frontend/src/dashboard/components/FiltersBadge/FiltersBadge.test.tsx)
- [superset-frontend/src/dashboard/components/FiltersBadge/Styles.tsx](superset-frontend/src/dashboard/components/FiltersBadge/Styles.tsx)
- [superset-frontend/src/dashboard/components/FiltersBadge/index.tsx](superset-frontend/src/dashboard/components/FiltersBadge/index.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FilterBar/CrossFilters/ScopingModal/useCrossFiltersScopingModal.test.ts](superset-frontend/src/dashboard/components/nativeFilters/FilterBar/CrossFilters/ScopingModal/useCrossFiltersScopingModal.test.ts)
- [superset-frontend/src/dashboard/components/nativeFilters/FilterBar/CrossFilters/Vertical.tsx](superset-frontend/src/dashboard/components/nativeFilters/FilterBar/CrossFilters/Vertical.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FilterBar/CrossFilters/selectors.ts](superset-frontend/src/dashboard/components/nativeFilters/FilterBar/CrossFilters/selectors.ts)
- [superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FilterControls/FilterControl.tsx](superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FilterControls/FilterControl.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FilterControls/FilterValue.test.tsx](superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FilterControls/FilterValue.test.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FilterControls/FilterValue.tsx](superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FilterControls/FilterValue.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FilterControls/state.test.ts](superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FilterControls/state.test.ts)
- [superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FilterControls/state.ts](superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FilterControls/state.ts)
- [superset-frontend/src/dashboard/components/nativeFilters/FilterBar/Header/Header.test.tsx](superset-frontend/src/dashboard/components/nativeFilters/FilterBar/Header/Header.test.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FilterBar/utils.test.ts](superset-frontend/src/dashboard/components/nativeFilters/FilterBar/utils.test.ts)
- [superset-frontend/src/dashboard/components/nativeFilters/FilterBar/utils.ts](superset-frontend/src/dashboard/components/nativeFilters/FilterBar/utils.ts)
- [superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/ConfigModalSidebar/ConfigModalSidebar.tsx](superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/ConfigModalSidebar/ConfigModalSidebar.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/DraggableFilter.test.tsx](superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/DraggableFilter.test.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/DraggableFilter.tsx](superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/DraggableFilter.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/FilterConfigPane.test.tsx](superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/FilterConfigPane.test.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/FilterTitleContainer.tsx](superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/FilterTitleContainer.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/FilterTitlePane.tsx](superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/FilterTitlePane.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/FiltersConfigForm/DependencyList.tsx](superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/FiltersConfigForm/DependencyList.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/FiltersConfigForm/FiltersConfigForm.tsx](superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/FiltersConfigForm/FiltersConfigForm.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/FiltersConfigModal.test.tsx](superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/FiltersConfigModal.test.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/FiltersConfigModal.tsx](superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/FiltersConfigModal.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/Footer/CancelConfirmationAlert.tsx](superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/Footer/CancelConfirmationAlert.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/ItemTitleContainer.tsx](superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/ItemTitleContainer.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/NativeFiltersModal.test.tsx](superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/NativeFiltersModal.test.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/NewItemDropdown.tsx](superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/NewItemDropdown.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/dependencyGraph.ts](superset-frontend/src/dashboard/components/nativeFilters/dependencyGraph.ts)
- [superset-frontend/src/dashboard/components/nativeFilters/selectors.test.ts](superset-frontend/src/dashboard/components/nativeFilters/selectors.test.ts)
- [superset-frontend/src/dashboard/components/nativeFilters/selectors.ts](superset-frontend/src/dashboard/components/nativeFilters/selectors.ts)
- [superset-frontend/src/dataMask/reducer.test.ts](superset-frontend/src/dataMask/reducer.test.ts)
- [superset-frontend/src/dataMask/reducer.ts](superset-frontend/src/dataMask/reducer.ts)
- [superset-frontend/src/explore/components/controls/ColorSchemeControl/ColorSchemeControl.test.tsx](superset-frontend/src/explore/components/controls/ColorSchemeControl/ColorSchemeControl.test.tsx)
- [superset-frontend/src/explore/components/controls/ColorSchemeControl/index.tsx](superset-frontend/src/explore/components/controls/ColorSchemeControl/index.tsx)
- [superset-frontend/src/explore/components/controls/ColumnConfigControl/ColumnConfigControl.tsx](superset-frontend/src/explore/components/controls/ColumnConfigControl/ColumnConfigControl.tsx)
- [superset-frontend/src/explore/components/controls/ColumnConfigControl/types.ts](superset-frontend/src/explore/components/controls/ColumnConfigControl/types.ts)
- [superset-frontend/src/explore/components/controls/DndColumnSelectControl/DndColumnSelectPopoverTitle.tsx](superset-frontend/src/explore/components/controls/DndColumnSelectControl/DndColumnSelectPopoverTitle.tsx)
- [superset-frontend/src/explore/components/controls/MetricControl/AdhocMetricEditPopoverTitle.tsx](superset-frontend/src/explore/components/controls/MetricControl/AdhocMetricEditPopoverTitle.tsx)
- [superset-frontend/src/filters/components/Range/RangeFilterPlugin.test.tsx](superset-frontend/src/filters/components/Range/RangeFilterPlugin.test.tsx)
- [superset-frontend/src/filters/components/Range/RangeFilterPlugin.tsx](superset-frontend/src/filters/components/Range/RangeFilterPlugin.tsx)
- [superset-frontend/src/filters/components/Range/types.ts](superset-frontend/src/filters/components/Range/types.ts)
- [superset-frontend/src/filters/components/Select/SelectFilterPlugin.test.tsx](superset-frontend/src/filters/components/Select/SelectFilterPlugin.test.tsx)
- [superset-frontend/src/filters/components/Select/SelectFilterPlugin.tsx](superset-frontend/src/filters/components/Select/SelectFilterPlugin.tsx)
- [superset-frontend/src/filters/components/Select/buildQuery.test.ts](superset-frontend/src/filters/components/Select/buildQuery.test.ts)
- [superset-frontend/src/filters/components/Select/buildQuery.ts](superset-frontend/src/filters/components/Select/buildQuery.ts)
- [superset-frontend/src/filters/components/Time/TimeFilterPlugin.tsx](superset-frontend/src/filters/components/Time/TimeFilterPlugin.tsx)
- [superset/semantic_layers/models.py](superset/semantic_layers/models.py)
- [tests/unit_tests/semantic_layers/models_test.py](tests/unit_tests/semantic_layers/models_test.py)
- [tests/unit_tests/semantic_layers/values_endpoint_test.py](tests/unit_tests/semantic_layers/values_endpoint_test.py)

</details>



## Purpose and Scope

Native Filters is a dashboard-level filtering system that allows users to create interactive filter controls that apply to multiple charts simultaneously. Filters can be of various types (select, range, time, etc.), support dependencies between filters, and have configurable scopes that determine which charts they affect. This document covers the filter configuration interface, filter plugin implementations, data flow, and state management.

For information about cross-filtering (chart-to-chart interactions), see the dashboard cross-filtering documentation. For SQL Lab query filtering, see [SQL Lab Interface](#3.5).

**Sources:** `[superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/FiltersConfigModal.tsx:83-90]()`, `[superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/FiltersConfigForm/FiltersConfigForm.tsx:126-177]()`

---

## Architecture Overview

Native Filters consist of three main layers: the configuration modal for defining filters, the filter bar that displays filter controls to users, and the filter plugins that implement the actual filter UI and behavior.

### Component Hierarchy

```mermaid
graph TB
    FiltersConfigModal["FiltersConfigModal<br/>FiltersConfigModal.tsx:98-362"]
    FiltersConfigForm["FiltersConfigForm<br/>FiltersConfigForm.tsx:250-1090"]
    ConfigModalSidebar["ConfigModalSidebar<br/>ConfigModalSidebar.tsx"]
    
    subgraph "Form Components"
        DatasetSelect["DatasetSelect<br/>DatasetSelect.tsx"]
        ColumnSelect["ColumnSelect<br/>ColumnSelect.tsx"]
        FilterScope["FilterScope<br/>FilterScope/FilterScope.tsx"]
        DefaultValue["DefaultValue<br/>DefaultValue.tsx"]
        DependencyList["DependencyList<br/>DependencyList.tsx"]
    end
    
    subgraph "Runtime Components"
        FilterControl["FilterControl<br/>FilterControl.tsx:45-191"]
        FilterValue["FilterValue<br/>FilterValue.tsx:101-199"]
        SuperChart["SuperChart<br/>@superset-ui/core"]
    end
    
    subgraph "Filter Plugin Implementations"
        SelectFilterPlugin["SelectFilterPlugin<br/>SelectFilterPlugin.tsx:119-227"]
        TimeFilterPlugin["TimeFilterPlugin<br/>TimeFilterPlugin.tsx:70-138"]
        RangeFilterPlugin["RangeFilterPlugin<br/>RangeFilterPlugin.tsx:233-300"]
    end
    
    FiltersConfigModal --> ConfigModalSidebar
    FiltersConfigModal --> FiltersConfigForm
    
    FiltersConfigForm --> DatasetSelect
    FiltersConfigForm --> ColumnSelect
    FiltersConfigForm --> FilterScope
    FiltersConfigForm --> DefaultValue
    FiltersConfigForm --> DependencyList
    
    FilterControl --> FilterValue
    FilterValue --> SuperChart
    
    SuperChart --> SelectFilterPlugin
    SuperChart --> TimeFilterPlugin
    SuperChart --> RangeFilterPlugin
```

**Sources:** `[superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/FiltersConfigModal.tsx:98-107]()`, `[superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FilterControls/FilterControl.tsx:45-191]()`, `[superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FilterControls/FilterValue.tsx:101-199]()`, `[superset-frontend/src/filters/components/Select/SelectFilterPlugin.tsx:119-227]()`

### State Flow Architecture

```mermaid
graph TB
    FormInstance["Form.useForm<NativeFiltersForm><br/>FiltersConfigModal.tsx:106"]
    
    subgraph "Redux State Structure"
        nativeFilters["state.nativeFilters.filters<br/>FilterValue.tsx:121-124"]
        dataMask["state.dataMask<br/>SelectFilterPlugin.tsx:161"]
        dashboardState["state.dashboardState<br/>isRefreshing, isFiltersRefreshing"]
    end
    
    subgraph "Key Functions"
        setNativeFilterFieldValues["setNativeFilterFieldValues()<br/>FiltersConfigForm/utils.ts:39-57"]
        getFormData["getFormData()<br/>nativeFilters/utils.ts:48-116"]
        mergeExtraFormData["mergeExtraFormData()<br/>nativeFilters/utils.ts:118-145"]
        getSelectExtraFormData["getSelectExtraFormData()<br/>filters/utils.ts:33-59"]
        getRangeExtraFormData["getRangeExtraFormData()<br/>filters/utils.ts:61-74"]
    end
    
    subgraph "API Integration"
        getChartDataRequest["getChartDataRequest()<br/>FilterValue.tsx:49"]
        cachedSupersetGet["cachedSupersetGet()<br/>FiltersConfigForm.tsx:76"]
        waitForAsyncData["waitForAsyncData()<br/>FilterValue.tsx:52"]
    end
    
    FormInstance --> setNativeFilterFieldValues
    setNativeFilterFieldValues --> nativeFilters
    
    nativeFilters --> getFormData
    getFormData --> getChartDataRequest
    
    SelectFilterPlugin --> getSelectExtraFormData
    RangeFilterPlugin --> getRangeExtraFormData
    
    getSelectExtraFormData --> dataMask
    getRangeExtraFormData --> dataMask
    
    dataMask --> mergeExtraFormData
    mergeExtraFormData --> Charts["Chart Query Execution"]
    
    getChartDataRequest --> waitForAsyncData
    cachedSupersetGet --> ColumnSelect
```

**Sources:** `[superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/FiltersConfigModal.tsx:103-107]()`, `[superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FilterControls/FilterControl.tsx:45-191]()`, `[superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FilterControls/FilterValue.tsx:101-199]()`, `[superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/FiltersConfigForm/FiltersConfigForm.tsx:76-86]()`, `[superset-frontend/src/filters/components/Select/SelectFilterPlugin.tsx:161-227]()`

---

## Filter Configuration Modal

### Opening and Managing the Modal

The `FiltersConfigModal` component manages the complete filter configuration experience. It maintains both the original filter configuration from Redux and a local form state that tracks changes using `useItemStateManager`.

```mermaid
graph TB
    Open["Modal Opens<br/>isOpen=true"]
    Init["Initialize State<br/>useFilterConfiguration()<br/>useItemStateManager()"]
    
    Form["Antd Form Instance<br/>Form.useForm()"]
    FilterList["Sidebar List<br/>ConfigModalSidebar.tsx"]
    Current["Current Item ID<br/>currentItemId state"]
    
    subgraph "User Actions"
        Add["Add Filter<br/>useFilterOperations()"]
        Edit["Edit Filter<br/>setActiveItem()"]
        Remove["Remove Filter<br/>useRemoveCurrentFilter()"]
    end
    
    Validate["Validate Form<br/>form.validateFields()"]
    Save["Save Changes<br/>useModalSaveLogic()"]
    
    Open --> Init
    Init --> Form
    Form --> FilterList
    Form --> Current
    
    Add --> FilterList
    Edit --> Current
    Remove --> FilterList
    
    FilterList --> Validate
    Validate --> Save
    Save -->|onSave prop| Backend["Backend API"]
```

The modal tracks changes through `useItemStateManager`, identifying `modified`, `newIds`, and `removedItems`.

**Sources:** `[superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/FiltersConfigModal.tsx:103-213]()`, `[superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/hooks.ts:54-150]()`

### Filter Configuration Form Structure

Each filter is configured through `FiltersConfigForm`, which consists of two main tabs: Configuration (Settings) and Scoping.

### Form Field Hierarchy

```mermaid
graph TB
    Tabs["Tabs component<br/>FiltersConfigForm.tsx:210-219"]
    
    subgraph "Configuration Tab"
        StyledContainer["StyledContainer<br/>Name, Type inputs"]
        StyledSettings["StyledSettings<br/>Dataset, Column, Panels"]
        
        FilterNameInput["Input: filters[id].name<br/>FiltersConfigForm.tsx:777"]
        FilterTypeSelect["Select: filters[id].filterType<br/>FiltersConfigForm.tsx:788"]
        
        DatasetSelectComponent["DatasetSelect<br/>filters[id].dataset<br/>FiltersConfigForm.tsx:872"]
        ColumnSelectComponent["ColumnSelect<br/>filters[id].column<br/>FiltersConfigForm.tsx:890"]
        
        CollapseComponent["Collapse component<br/>FilterPanels keys"]
        
        ConfigPanel["FilterPanels.configuration<br/>Dependencies, Pre-filter"]
        DependencyListComponent["DependencyList<br/>filters[id].dependencies<br/>FiltersConfigForm.tsx:933"]
        AdhocFilterControl["AdhocFilterControl<br/>filters[id].adhoc_filters<br/>FiltersConfigForm.tsx:995"]
        
        SettingsPanel["FilterPanels.settings<br/>Control checkboxes"]
        ControlCheckboxes["Checkbox controls<br/>getControlItemsMap()"]
        DefaultValueComponent["DefaultValue<br/>filters[id].defaultDataMask<br/>FiltersConfigForm.tsx:1082"]
    end
    
    subgraph "Scoping Tab"
        FilterScopeComponent["FilterScope<br/>filters[id].scope<br/>FiltersConfigForm.tsx:1092"]
    end
    
    Tabs --> StyledContainer
    Tabs --> FilterScopeComponent
    
    StyledContainer --> FilterNameInput
    StyledContainer --> FilterTypeSelect
    
    StyledSettings --> DatasetSelectComponent
    StyledSettings --> ColumnSelectComponent
    StyledSettings --> CollapseComponent
    
    CollapseComponent --> ConfigPanel
    CollapseComponent --> SettingsPanel
    
    ConfigPanel --> DependencyListComponent
    ConfigPanel --> AdhocFilterControl
    
    SettingsPanel --> ControlCheckboxes
    SettingsPanel --> DefaultValueComponent
```

### NativeFiltersForm Type Structure

| Field Path | Type | Description |
|------------|------|-------------|
| `filters[id].name` | `string` | Display name of the filter |
| `filters[id].filterType` | `string` | Plugin type (e.g., `filter_select`) |
| `filters[id].dataset` | `object` | `{ value: number, label: string }` |
| `filters[id].column` | `string` | Column name to filter on |
| `filters[id].scope` | `NativeFilterScope` | Chart/tab scoping configuration |
| `filters[id].dependencies` | `string[]` | IDs of parent filters |
| `filters[id].controlValues` | `object` | Plugin-specific configuration |
| `filters[id].defaultDataMask` | `DataMask` | Default selection state |

**Sources:** `[superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/types.ts:27-63]()`, `[superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/FiltersConfigForm/FiltersConfigForm.tsx:746-1106]()`

### Form Field Dependencies and Validation

The form implements complex validation and auto-refresh logic:

| Field Change | Effect |
|--------------|--------|
| `filterType` | Resets `column`, `defaultDataMask`, and `controlValues` |
| `dataset` | Resets `column`, `defaultDataMask`, triggers column fetch |
| `column` | Resets `defaultDataMask`, triggers data refresh |
| `dependencies` | Validates for circular dependencies, triggers data refresh |

The `useBackendFormUpdate` hook marks the form as dirty and triggers updates when core configuration fields change.

**Sources:** `[superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/FiltersConfigForm/state.ts:27-49]`, `[superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/FiltersConfigForm/FiltersConfigForm.tsx:638-660]`

---

## Filter Types

### Select Filter (`filter_select`)

The most commonly used filter type, supporting single or multiple value selection.

### SelectFilterPlugin Implementation

```mermaid
graph TB
    PluginFilterSelectProps["PluginFilterSelectProps<br/>SelectFilterPlugin.tsx:119"]
    
    subgraph "State Management"
        useImmerReducer["useImmerReducer(reducer, initialState)<br/>SelectFilterPlugin.tsx:161"]
        reducer["reducer(draft, action)<br/>SelectFilterPlugin.tsx:69-94"]
        dataMaskState["dataMask state<br/>{extraFormData, filterState}"]
    end
    
    subgraph "Data Processing"
        ensureIsArray["ensureIsArray(formData.groupby)<br/>SelectFilterPlugin.tsx:153"]
        getDataRecordFormatter["getDataRecordFormatter()<br/>SelectFilterPlugin.tsx:171"]
        labelFormatter["labelFormatter useMemo<br/>SelectFilterPlugin.tsx:169-175"]
    end
    
    subgraph "Key Functions"
        updateDataMask["updateDataMask(values)<br/>SelectFilterPlugin.tsx:216-240"]
        getSelectExtraFormData["getSelectExtraFormData()<br/>filters/utils.ts:33-59"]
    end
    
    subgraph "UI Components"
        StyledSpace["StyledSpace<br/>SelectFilterPlugin.tsx:96-114"]
        SelectComponent["Select component<br/>Select.tsx:110-152"]
    end
    
    PluginFilterSelectProps --> useImmerReducer
    useImmerReducer --> reducer
    reducer --> dataMaskState
    
    updateDataMask --> getSelectExtraFormData
    getSelectExtraFormData --> dataMaskState
    
    dataMaskState --> setDataMask["setDataMask hook<br/>SelectFilterPlugin.tsx:128"]
    
    StyledSpace --> SelectComponent
```

**Key Configuration Options:**

| Option | Type | Description |
|--------|------|-------------|
| `multiSelect` | boolean | Allow selecting multiple values |
| `enableEmptyFilter` | boolean | When no values selected, apply "1=0" to required filters |
| `inverseSelection` | boolean | Use `NOT IN` operator instead of `IN` |
| `searchAllOptions` | boolean | Fetch options from backend during search |
| `defaultToFirstItem` | boolean | Auto-select first available option |

**Sources:** `[superset-frontend/src/filters/components/Select/SelectFilterPlugin.tsx:69-164]`, `[superset-frontend/src/filters/components/Select/SelectFilterPlugin.tsx:216-240]`, `[superset-frontend/packages/superset-ui-core/src/components/Select/Select.tsx:110-152]`

### Range Filter (`filter_range`)

Allows users to select a numerical range. It supports single exact values, minimums, maximums, or a full range.

### RangeFilterPlugin Implementation

```mermaid
graph TD
    PluginFilterRangeProps["PluginFilterRangeProps<br/>RangeFilterPlugin.tsx:233"]
    
    subgraph "State Management"
        valueState["value: RangeValue<br/>[min, max]"]
        errorMessageState["errorMessage: string | null"]
    end
    
    subgraph "Data Processing"
        calculateStep["calculateStep(minValue, maxValue)<br/>RangeFilterPlugin.tsx:148-162"]
        validateRange["validateRange(values, min, max, ...)<br/>RangeFilterPlugin.tsx:164-231"]
        getLabel["getLabel(lower, upper, enableSingleExactValue)<br/>RangeFilterPlugin.tsx:123-144"]
    end
    
    subgraph "Key Functions"
        handleRangeChange["handleRangeChange(newValues)<br/>RangeFilterPlugin.tsx:260-270"]
        handleInputNumberChange["handleInputNumberChange(index, val)<br/>RangeFilterPlugin.tsx:272-284"]
        handleApply["handleApply()<br/>RangeFilterPlugin.tsx:286-298"]
    end
    
    subgraph "UI Components"
        InputNumber["InputNumber<br/>RangeFilterPlugin.tsx:309, 319"]
        Slider["Slider<br/>RangeFilterPlugin.tsx:330"]
        Tooltip["Tooltip<br/>RangeFilterPlugin.tsx:304"]
    end
    
    PluginFilterRangeProps --> valueState
    PluginFilterRangeProps --> errorMessageState
    
    valueState --> InputNumber
    valueState --> Slider
    
    InputNumber --> handleInputNumberChange
    Slider --> handleRangeChange
    
    handleRangeChange --> validateRange
    handleInputNumberChange --> validateRange
    
    handleApply --> setDataMask["setDataMask hook<br/>RangeFilterPlugin.tsx:240"]
    
    validateRange --> errorMessageState
    getLabel --> Tooltip
```

**Key Configuration Options:**

| Option | Type | Description |
|--------|------|-------------|
| `rangeDisplayMode` | `RangeDisplayMode` | How the range is displayed (e.g., `Slider`, `Text`) |
| `enableSingleValue` | `SingleValueType` | Allow only a single value (e.g., `Minimum`, `Maximum`, `Exact`) |
| `minValue`, `maxValue` | `number` | Min/max bounds for the range |
| `step` | `number` | Step size for the slider |

**Sources:** `[superset-frontend/src/filters/components/Range/RangeFilterPlugin.tsx:123-162]`, `[superset-frontend/src/filters/components/Range/RangeFilterPlugin.tsx:164-231]`, `[superset-frontend/src/filters/components/Range/RangeFilterPlugin.tsx:233-300]`

### Time Filter (`filter_time`)

Provides time range selection using the `DateFilterControl` component. The `DateFilterLabel` component handles the display and interaction for the time range. It uses `fetchTimeRange` to evaluate human-readable time expressions into actual date ranges.

```mermaid
graph TD
    Extension["getExtensionsRegistry()<br/>'filter.dateFilterControl'"]
    Component["DateFilterComponent<br/>DateFilterControl or Extension"]
    DateFilterLabel["DateFilterLabel<br/>DateFilterLabel.tsx:143"]
    
    Change["handleTimeRangeChange()<br/>TimeFilterPlugin.tsx:91"]
    
    fetchTimeRange["fetchTimeRange()<br/>DateFilterLabel.tsx:174"]
    parse_human_datetime["parse_human_datetime()<br/>superset/utils/date_parser.py:91"]
    get_since_until["get_since_until()<br/>superset/utils/date_parser.py:300"]
    
    FormData["extraFormData<br/>time_range: string"]
    
    Component --> Change
    Change --> FormData
    
    DateFilterLabel --> fetchTimeRange
    fetchTimeRange --> parse_human_datetime
    fetchTimeRange --> get_since_until
```

**Sources:** `[superset-frontend/src/filters/components/Time/TimeFilterPlugin.tsx:70-138]`, `[superset-frontend/src/explore/components/controls/DateFilterControl/DateFilterLabel.tsx:143-213]`, `[superset/utils/date_parser.py:91-110]`, `[superset/utils/date_parser.py:300-319]`

---

## Filter Dependencies

Filters can depend on other filters, creating cascading relationships where a child filter's options are limited based on parent filter selections.

```mermaid
graph TB
    DependencyList["DependencyList Component<br/>DependencyList.tsx"]
    
    Validate["Circular Dependency Check<br/>FiltersConfigForm/utils.ts"]
    
    FormData["Form Field<br/>filters[id].dependencies"]
    
    subgraph "Runtime Application"
        useFilterDependencies["useFilterDependencies()<br/>FilterControls/state.ts:51"]
        Query["Apply to Filter Query<br/>extra_form_data in formData"]
    end
    
    DependencyList --> FormData
    FormData --> Validate
    
    FormData --> useFilterDependencies
    useFilterDependencies --> Query
```

**Sources:** `[superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/FiltersConfigForm/DependencyList.tsx:1-50]`, `[superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FilterControls/state.ts:51-68]`

---

## Data Flow

### Applying Filters to Charts

When a user changes a filter value, the `setDataMask` hook updates the Redux store. Charts then merge this mask into their query.

### Filter Application Flow

```mermaid
graph TB
    UserAction["User changes filter value"]
    
    subgraph "Plugin Level"
        setDataMask["setDataMask hook<br/>provided by FilterValue"]
        dispatchDataMask["dispatchDataMask<br/>useImmerReducer action"]
    end
    
    subgraph "Redux State Updates"
        dataMaskSlice["dataMask slice<br/>state.dataMask[filterId]"]
    end
    
    subgraph "Chart Query Building"
        getFormData["getFormData()<br/>nativeFilters/utils.ts:48"]
        mergeExtraFormData["mergeExtraFormData()<br/>nativeFilters/utils.ts:118"]
        EXTRA_FORM_DATA_APPEND_KEYS["APPEND_KEYS<br/>['filters', 'adhoc_filters']"]
        EXTRA_FORM_DATA_OVERRIDE_KEYS["OVERRIDE_KEYS<br/>['time_range', 'time_grain_sqla']"]
        QueryFormData["QueryFormData<br/>with extra_form_data"]
    end
    
    UserAction --> setDataMask
    setDataMask --> dispatchDataMask
    dispatchDataMask --> dataMaskSlice
    
    dataMaskSlice --> mergeExtraFormData
    mergeExtraFormData --> EXTRA_FORM_DATA_APPEND_KEYS
    mergeExtraFormData --> EXTRA_FORM_DATA_OVERRIDE_KEYS
    
    EXTRA_FORM_DATA_APPEND_KEYS --> QueryFormData
    EXTRA_FORM_DATA_OVERRIDE_KEYS --> QueryFormData
    
    QueryFormData --> ChartDataAPI["/api/v1/chart/data"]
```

**ExtraFormData Merge Strategy:**

- `APPEND_KEYS`: `['filters', 'adhoc_filters']` - Values are concatenated to existing lists.
- `OVERRIDE_KEYS`: `['time_range', 'time_grain_sqla', 'granularity_sqla']` - Last value from active filters wins.

**Sources:** `[superset-frontend/src/dashboard/components/nativeFilters/utils.ts:48-145]`, `[superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FilterControls/FilterValue.tsx:212-258]`

---

## State Management

### Redux State Structure

```mermaid
graph TB
    subgraph "nativeFilters Slice"
        Config["filters: Filter[]<br/>Filter configuration"]
    end
    
    subgraph "dataMask Slice"
        DataMask["dataMask: DataMaskStateWithId<br/>[filterId]: DataMask"]
        
        ExtraForm["extraFormData: ExtraFormData<br/>Query modifications"]
        FilterState["filterState: object<br/>value, label"]
        OwnState["ownState: JsonObject<br/>Plugin-specific state"]
    end
    
    subgraph "dashboardState Slice"
        Refreshing["isRefreshing: boolean"]
        FiltersRefreshing["isFiltersRefreshing: boolean"]
    end
    
    Config -->|defines structure| DataMask
    DataMask --> ExtraForm
    DataMask --> FilterState
    DataMask --> OwnState
```

**Sources:** `[superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FilterControls/FilterValue.tsx:121-139]`, `[superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FilterControls/FilterValue.tsx:150-158]`

### Filter Indicators (Badges)

The dashboard uses filter indicators to show which filters are applied to specific charts. This is determined by the filter's scope and the chart's position in the dashboard layout. The `setInScopeStatusOfFilters` action is dispatched to update the Redux state regarding which filters are in scope for which charts.

**Sources:** `[superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FilterControls/FilterValue.tsx:177-185]`, `[superset-frontend/src/dashboard/components/FiltersBadge/index.tsx:46-51]`

---

## Extension Points

### Custom Filter Plugins

New filter types can be registered by implementing the chart plugin interface with `Behavior.NativeFilter`.

### Filter Plugin Interface

```mermaid
graph TB
    subgraph "Plugin Registration"
        ChartPlugin["ChartPlugin class<br/>@superset-ui/core"]
        BehaviorNativeFilter["Behavior.NativeFilter"]
    end
    
    subgraph "Required Hooks Implementation"
        setDataMask["setDataMask(dataMask: DataMask)"]
        setHoveredFilter["setHoveredFilter()"]
        setFocusedFilter["setFocusedFilter()"]
        setFilterActive["setFilterActive(isActive: boolean)"]
    end
    
    subgraph "Control Panel Configuration"
        getControlItemsMap["getControlItemsMap()<br/>FiltersConfigForm/getControlItemsMap.tsx:61"]
    end
    
    ChartPlugin --> BehaviorNativeFilter
    
    ChartPlugin --> getControlItemsMap
```

**Sources:** `[superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FilterControls/FilterValue.tsx:139-144]`, `[superset-frontend/src/dashboard/components/nativeFilters/FilterBar/FilterControls/FilterValue.tsx:157-162]`

---

# Page: SQL Lab Interface

# SQL Lab Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [superset-frontend/src/SqlLab/actions/sqlLab.test.ts](superset-frontend/src/SqlLab/actions/sqlLab.test.ts)
- [superset-frontend/src/SqlLab/actions/sqlLab.ts](superset-frontend/src/SqlLab/actions/sqlLab.ts)
- [superset-frontend/src/SqlLab/components/EditorAutoSync/EditorAutoSync.test.tsx](superset-frontend/src/SqlLab/components/EditorAutoSync/EditorAutoSync.test.tsx)
- [superset-frontend/src/SqlLab/components/EditorAutoSync/index.tsx](superset-frontend/src/SqlLab/components/EditorAutoSync/index.tsx)
- [superset-frontend/src/SqlLab/components/PopEditorTab/PopEditorTab.test.tsx](superset-frontend/src/SqlLab/components/PopEditorTab/PopEditorTab.test.tsx)
- [superset-frontend/src/SqlLab/components/PopEditorTab/index.tsx](superset-frontend/src/SqlLab/components/PopEditorTab/index.tsx)
- [superset-frontend/src/SqlLab/components/QueryHistory/QueryHistory.test.tsx](superset-frontend/src/SqlLab/components/QueryHistory/QueryHistory.test.tsx)
- [superset-frontend/src/SqlLab/components/QueryHistory/index.tsx](superset-frontend/src/SqlLab/components/QueryHistory/index.tsx)
- [superset-frontend/src/SqlLab/components/QueryHistory/mergeQueryStatus.test.ts](superset-frontend/src/SqlLab/components/QueryHistory/mergeQueryStatus.test.ts)
- [superset-frontend/src/SqlLab/components/QueryHistory/mergeQueryStatus.ts](superset-frontend/src/SqlLab/components/QueryHistory/mergeQueryStatus.ts)
- [superset-frontend/src/SqlLab/components/QueryTable/QueryTable.test.tsx](superset-frontend/src/SqlLab/components/QueryTable/QueryTable.test.tsx)
- [superset-frontend/src/SqlLab/components/QueryTable/index.tsx](superset-frontend/src/SqlLab/components/QueryTable/index.tsx)
- [superset-frontend/src/SqlLab/components/QueryTable/styles.ts](superset-frontend/src/SqlLab/components/QueryTable/styles.ts)
- [superset-frontend/src/SqlLab/components/ResultSet/ResultSet.test.tsx](superset-frontend/src/SqlLab/components/ResultSet/ResultSet.test.tsx)
- [superset-frontend/src/SqlLab/components/ResultSet/index.tsx](superset-frontend/src/SqlLab/components/ResultSet/index.tsx)
- [superset-frontend/src/SqlLab/components/SaveDatasetActionButton/SaveDatasetActionButton.test.tsx](superset-frontend/src/SqlLab/components/SaveDatasetActionButton/SaveDatasetActionButton.test.tsx)
- [superset-frontend/src/SqlLab/components/SaveDatasetModal/SaveDatasetModal.test.tsx](superset-frontend/src/SqlLab/components/SaveDatasetModal/SaveDatasetModal.test.tsx)
- [superset-frontend/src/SqlLab/components/SaveDatasetModal/index.tsx](superset-frontend/src/SqlLab/components/SaveDatasetModal/index.tsx)
- [superset-frontend/src/SqlLab/components/SaveQuery/SaveQuery.test.tsx](superset-frontend/src/SqlLab/components/SaveQuery/SaveQuery.test.tsx)
- [superset-frontend/src/SqlLab/components/SaveQuery/index.tsx](superset-frontend/src/SqlLab/components/SaveQuery/index.tsx)
- [superset-frontend/src/SqlLab/components/ShareSqlLabQuery/ShareSqlLabQuery.test.tsx](superset-frontend/src/SqlLab/components/ShareSqlLabQuery/ShareSqlLabQuery.test.tsx)
- [superset-frontend/src/SqlLab/components/ShareSqlLabQuery/index.tsx](superset-frontend/src/SqlLab/components/ShareSqlLabQuery/index.tsx)
- [superset-frontend/src/SqlLab/components/SouthPane/Results.test.tsx](superset-frontend/src/SqlLab/components/SouthPane/Results.test.tsx)
- [superset-frontend/src/SqlLab/components/SouthPane/Results.tsx](superset-frontend/src/SqlLab/components/SouthPane/Results.tsx)
- [superset-frontend/src/SqlLab/components/SouthPane/SouthPane.test.tsx](superset-frontend/src/SqlLab/components/SouthPane/SouthPane.test.tsx)
- [superset-frontend/src/SqlLab/components/SouthPane/index.tsx](superset-frontend/src/SqlLab/components/SouthPane/index.tsx)
- [superset-frontend/src/SqlLab/components/SqlEditor/SqlEditor.test.tsx](superset-frontend/src/SqlLab/components/SqlEditor/SqlEditor.test.tsx)
- [superset-frontend/src/SqlLab/components/SqlEditor/index.tsx](superset-frontend/src/SqlLab/components/SqlEditor/index.tsx)
- [superset-frontend/src/SqlLab/components/SqlEditorLeftBar/index.tsx](superset-frontend/src/SqlLab/components/SqlEditorLeftBar/index.tsx)
- [superset-frontend/src/SqlLab/fixtures.ts](superset-frontend/src/SqlLab/fixtures.ts)
- [superset-frontend/src/SqlLab/hooks/useQueryEditor/index.ts](superset-frontend/src/SqlLab/hooks/useQueryEditor/index.ts)
- [superset-frontend/src/SqlLab/hooks/useQueryEditor/useQueryEditor.test.ts](superset-frontend/src/SqlLab/hooks/useQueryEditor/useQueryEditor.test.ts)
- [superset-frontend/src/SqlLab/reducers/getInitialState.test.ts](superset-frontend/src/SqlLab/reducers/getInitialState.test.ts)
- [superset-frontend/src/SqlLab/reducers/getInitialState.ts](superset-frontend/src/SqlLab/reducers/getInitialState.ts)
- [superset-frontend/src/SqlLab/reducers/sqlLab.test.ts](superset-frontend/src/SqlLab/reducers/sqlLab.test.ts)
- [superset-frontend/src/SqlLab/reducers/sqlLab.ts](superset-frontend/src/SqlLab/reducers/sqlLab.ts)
- [superset-frontend/src/SqlLab/types.ts](superset-frontend/src/SqlLab/types.ts)
- [superset-frontend/src/components/FilterableTable/FilterableTable.test.tsx](superset-frontend/src/components/FilterableTable/FilterableTable.test.tsx)
- [superset-frontend/src/components/FilterableTable/index.tsx](superset-frontend/src/components/FilterableTable/index.tsx)
- [superset-frontend/src/components/Tag/utils.tsx](superset-frontend/src/components/Tag/utils.tsx)
- [superset-frontend/src/features/allEntities/AllEntitiesTable.test.tsx](superset-frontend/src/features/allEntities/AllEntitiesTable.test.tsx)
- [superset-frontend/src/features/allEntities/AllEntitiesTable.tsx](superset-frontend/src/features/allEntities/AllEntitiesTable.tsx)
- [superset-frontend/src/features/tags/BulkTagModal.tsx](superset-frontend/src/features/tags/BulkTagModal.tsx)
- [superset-frontend/src/features/tags/TagModal.test.tsx](superset-frontend/src/features/tags/TagModal.test.tsx)
- [superset-frontend/src/features/tags/TagModal.tsx](superset-frontend/src/features/tags/TagModal.tsx)
- [superset-frontend/src/hooks/apiResources/queries.ts](superset-frontend/src/hooks/apiResources/queries.ts)
- [superset-frontend/src/hooks/apiResources/queryApi.ts](superset-frontend/src/hooks/apiResources/queryApi.ts)
- [superset-frontend/src/hooks/apiResources/sqlEditorTabs.test.ts](superset-frontend/src/hooks/apiResources/sqlEditorTabs.test.ts)
- [superset-frontend/src/hooks/apiResources/sqlEditorTabs.ts](superset-frontend/src/hooks/apiResources/sqlEditorTabs.ts)
- [superset-frontend/src/hooks/apiResources/sqlLab.ts](superset-frontend/src/hooks/apiResources/sqlLab.ts)
- [superset-frontend/src/pages/AllEntities/index.tsx](superset-frontend/src/pages/AllEntities/index.tsx)
- [superset-frontend/src/pages/GroupsList/GroupsList.test.tsx](superset-frontend/src/pages/GroupsList/GroupsList.test.tsx)
- [superset-frontend/src/pages/RowLevelSecurityList/RowLevelSecurityList.test.tsx](superset-frontend/src/pages/RowLevelSecurityList/RowLevelSecurityList.test.tsx)
- [superset/commands/dataset/create.py](superset/commands/dataset/create.py)
- [superset/connectors/sqla/utils.py](superset/connectors/sqla/utils.py)
- [superset/mcp_service/dataset/tool/create_virtual_dataset.py](superset/mcp_service/dataset/tool/create_virtual_dataset.py)
- [superset/views/all_entities.py](superset/views/all_entities.py)
- [superset/views/chart/views.py](superset/views/chart/views.py)
- [superset/views/database/views.py](superset/views/database/views.py)
- [superset/views/sql_lab/views.py](superset/views/sql_lab/views.py)
- [superset/views/tags.py](superset/views/tags.py)
- [tests/unit_tests/commands/dataset/test_create.py](tests/unit_tests/commands/dataset/test_create.py)
- [tests/unit_tests/connectors/sqla/test_utils.py](tests/unit_tests/connectors/sqla/test_utils.py)
- [tests/unit_tests/connectors/sqla/utils_test.py](tests/unit_tests/connectors/sqla/utils_test.py)

</details>



## Purpose and Scope

SQL Lab is Superset's interactive SQL query IDE that allows users to write, execute, and save SQL queries against connected databases. This document covers the frontend architecture, including query editor components, state management, query execution flow, result display, and backend persistence mechanisms.

For information about the backend query execution system, see [Query Context and Execution (4.3)](). For database connectivity and engine-specific implementations, see [Database Engine Abstraction (4.2)]().

Sources: [superset-frontend/src/SqlLab/components/SqlEditor/index.tsx:1-51]()

## Architecture Overview

SQL Lab is implemented as a Redux-managed application with multiple interconnected components forming the user interface for SQL query authoring and execution.

### Component Hierarchy

```mermaid
graph TB
    SqlLab["SqlLab Container"]
    TabbedEditors["TabbedSqlEditors"]
    SqlEditor["SqlEditor"]
    
    subgraph "Editor Components"
        LeftBar["SqlEditorLeftBar"]
        AceWrapper["EditorWrapper"]
        Toolbar["StyledToolbar"]
        SouthPane["SouthPane"]
    end
    
    subgraph "Action Buttons"
        RunButton["RunQueryActionButton"]
        SaveButton["SaveQuery"]
        ShareButton["ShareSqlLabQuery"]
        EstimateButton["EstimateQueryCostButton"]
        ScheduleButton["ScheduleQueryButton"]
    end
    
    subgraph "Modals"
        SaveDatasetModal["SaveDatasetModal"]
        StreamingModal["StreamingExportModal"]
    end
    
    subgraph "Support Components"
        TableExploreTree["TableExploreTree"]
        DatabaseSelector["DatabaseSelector"]
        TableSelector["TableSelector"]
        QueryLimitSelect["QueryLimitSelect"]
        TemplateParamsEditor["TemplateParamsEditor"]
    end
    
    SqlLab --> TabbedEditors
    TabbedEditors --> SqlEditor
    
    SqlEditor --> LeftBar
    SqlEditor --> AceWrapper
    SqlEditor --> Toolbar
    SqlEditor --> SouthPane
    
    Toolbar --> RunButton
    Toolbar --> SaveButton
    Toolbar --> ShareButton
    Toolbar --> EstimateButton
    Toolbar --> ScheduleButton
    
    SqlEditor --> SaveDatasetModal
    SouthPane --> StreamingModal
    
    LeftBar --> DatabaseSelector
    LeftBar --> TableExploreTree
    Toolbar --> QueryLimitSelect
    Toolbar --> TemplateParamsEditor
    SaveDatasetModal --> TableSelector
```

Sources: [superset-frontend/src/SqlLab/components/SqlEditor/index.tsx:111-124](), [superset-frontend/src/SqlLab/components/SqlEditorLeftBar/index.tsx:218-231](), [superset-frontend/src/SqlLab/components/SouthPane/index.tsx:205-231]()

### State Management Structure

SQL Lab state is managed through Redux with the following key slices defined in the `SqlLabRootState` type:

| State Slice | Description | File Reference |
|-------------|-------------|----------------|
| `queries` | Dictionary of `Query` objects indexed by query ID | [superset-frontend/src/SqlLab/types.ts:101-124]() |
| `queryEditors` | Array of `QueryEditor` objects representing open tabs | [superset-frontend/src/SqlLab/types.ts:101-124]() |
| `tabHistory` | Stack of recently accessed editor IDs | [superset-frontend/src/SqlLab/types.ts:101-124]() |
| `tables` | Array of `Table` objects tracking schema browser state | [superset-frontend/src/SqlLab/types.ts:101-124]() |
| `unsavedQueryEditor` | Temporary state for active editor changes before persistence | [superset-frontend/src/SqlLab/types.ts:101-124]() |
| `activeSouthPaneTab` | The currently selected tab in the results pane | [superset-frontend/src/SqlLab/types.ts:101-124]() |

Sources: [superset-frontend/src/SqlLab/types.ts:101-124]()

## Query Editor Components

### SqlEditor Component

The `SqlEditor` component is the primary functional component for writing and executing SQL queries. It manages the layout using a `Splitter` for the north (editor) and south (results) panes [superset-frontend/src/SqlLab/components/SqlEditor/index.tsx:61-64].

**Key Responsibilities**:
- **Query Execution**: Coordinates query execution via `runQueryFromSqlEditor`. [superset-frontend/src/SqlLab/actions/sqlLab.ts:1-87]()
- **Layout Management**: Persists editor height and layout percentages via `persistEditorHeight`. [superset-frontend/src/SqlLab/actions/sqlLab.ts:1-87]()
- **Keyboard Shortcuts**: Manages keyboard interactions via `Mousetrap`. [superset-frontend/src/SqlLab/components/SqlEditor/index.tsx:53-55]()
- **SQL Formatting**: Integrates `formatQuery` action to prettify SQL code. [superset-frontend/src/SqlLab/actions/sqlLab.ts:1-87]()

Sources: [superset-frontend/src/SqlLab/components/SqlEditor/index.tsx:61-126](), [superset-frontend/src/SqlLab/actions/sqlLab.ts:1-87]()

### SqlEditorLeftBar

The left sidebar provides database and schema navigation. It utilizes a `Popover` containing a `DatabaseSelector` to switch the editor's context [superset-frontend/src/SqlLab/components/SqlEditorLeftBar/index.tsx:189-212].

**Components**:
- **DatabaseSelector**: Fetches databases and handles catalog/schema selection [superset-frontend/src/SqlLab/components/SqlEditorLeftBar/index.tsx:144-165].
- **TableExploreTree**: Renders the hierarchy of tables and columns within the selected schema [superset-frontend/src/SqlLab/components/SqlEditorLeftBar/index.tsx:222-222].

Sources: [superset-frontend/src/SqlLab/components/SqlEditorLeftBar/index.tsx:67-236]()

## Query Execution and Results

### SouthPane and ResultSet

The `SouthPane` component manages the bottom half of the interface, hosting `Results`, `Query history`, and `Table preview` tabs [superset-frontend/src/SqlLab/components/SouthPane/index.tsx:166-213].

**ResultSet Implementation**:
The `ResultSet` component is responsible for displaying data returned by a query.
- **Table Rendering**: Uses `FilterableTable` (or a registered extension) to render data rows [superset-frontend/src/SqlLab/components/ResultSet/index.tsx:209-211].
- **Data Export**: Supports CSV downloading and streaming via `useStreamingExport` [superset-frontend/src/SqlLab/components/ResultSet/index.tsx:88-89].
- **Explore Integration**: Provides buttons to transition to chart creation [superset-frontend/src/SqlLab/components/ResultSet/index.tsx:92-93].

Sources: [superset-frontend/src/SqlLab/components/SouthPane/index.tsx:100-235](), [superset-frontend/src/SqlLab/components/ResultSet/index.tsx:160-220]()

### Backend Data Flow

The backend handles SQL execution via Celery tasks for asynchronous processing or direct execution for synchronous queries.

```mermaid
graph LR
    subgraph "Frontend Components"
        RunAction["runQueryFromSqlEditor"]
        ExecuteAPI["/api/v1/sqllab/execute/"]
    end
    
    subgraph "Backend Entities"
        Task["get_sql_results (Celery Task)"]
        Exec["execute_sql_statements"]
        QueryModel["Query (SQLAlchemy Model)"]
        DB["Database (SQLAlchemy Model)"]
    end
    
    RunAction --> ExecuteAPI
    ExecuteAPI --> Task
    Task --> Exec
    Exec --> QueryModel
    QueryModel --> DB
```

Sources: [superset-frontend/src/SqlLab/components/SqlEditor/index.tsx:77-87](), [superset-frontend/src/SqlLab/actions/sqlLab.ts:1-87]()

## Persistence and Dataset Creation

### SaveDatasetModal

Users can promote a SQL query to a Superset Dataset.
- **New Dataset**: Calls `createDatasource` which POSTs to the dataset API [superset-frontend/src/SqlLab/actions/sqlLab.ts:30-50].
- **Overwrite Dataset**: Calls `updateDataset` which performs a `PUT` request to `api/v1/dataset/${datasetId}` [superset-frontend/src/SqlLab/components/SaveDatasetModal/index.tsx:178-196].
- **Template Params**: Sanitizes Jinja template parameters before saving via `sanitizeTemplateParams` [superset-frontend/src/SqlLab/components/SaveDatasetModal/index.tsx:204-219].

Sources: [superset-frontend/src/SqlLab/components/SaveDatasetModal/index.tsx:169-219](), [superset-frontend/src/SqlLab/actions/sqlLab.ts:30-50]()

## Implementation Details

### FilterableTable
Provides a high-performance grid using `GridTable`.
- **Sorting**: Implements `sortResults` to handle numeric and null values correctly, parsing numbers from strings using `ONLY_NUMBER_REGEX` [superset-frontend/src/components/FilterableTable/index.tsx:31-58].
- **Filtering**: Implements `hasMatch` for client-side text searching across all columns [superset-frontend/src/components/FilterableTable/index.tsx:75-92].

Sources: [superset-frontend/src/components/FilterableTable/index.tsx:31-142]()

### DatabaseSelector
A core component for selecting database connections.
- **API Interaction**: Uses client hooks to fetch databases and Rison-encoded filters.
- **Resource Management**: Populates catalogs and schemas for downstream selectors via `SqlEditorLeftBar` [superset-frontend/src/SqlLab/components/SqlEditorLeftBar/index.tsx:72-125].

Sources: [superset-frontend/src/SqlLab/components/SqlEditorLeftBar/index.tsx:67-125]()

---

# Page: Chart Plugins and Visualization

# Chart Plugins and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [superset-frontend/packages/superset-ui-chart-controls/src/types.ts](superset-frontend/packages/superset-ui-chart-controls/src/types.ts)
- [superset-frontend/packages/superset-ui-chart-controls/src/utils/getColorFormatters.ts](superset-frontend/packages/superset-ui-chart-controls/src/utils/getColorFormatters.ts)
- [superset-frontend/packages/superset-ui-chart-controls/test/utils/getColorFormatters.test.ts](superset-frontend/packages/superset-ui-chart-controls/test/utils/getColorFormatters.test.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/controlPanel.tsx](superset-frontend/plugins/plugin-chart-ag-grid-table/src/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/externalAPIs.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/externalAPIs.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/test/controlPanel.test.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/test/controlPanel.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/MixedTimeseries/controlPanel.tsx](superset-frontend/plugins/plugin-chart-echarts/src/MixedTimeseries/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/MixedTimeseries/transformProps.ts](superset-frontend/plugins/plugin-chart-echarts/src/MixedTimeseries/transformProps.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/MixedTimeseries/types.ts](superset-frontend/plugins/plugin-chart-echarts/src/MixedTimeseries/types.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Area/controlPanel.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Area/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/EchartsTimeseries.test.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/EchartsTimeseries.test.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Regular/Bar/controlPanel.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Regular/Bar/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Regular/Line/controlPanel.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Regular/Line/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Regular/Scatter/controlPanel.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Regular/Scatter/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Regular/SmoothLine/controlPanel.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Regular/SmoothLine/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Step/controlPanel.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Step/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/TimeseriesLegend.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/TimeseriesLegend.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/constants.ts](superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/constants.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/transformProps.ts](superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/transformProps.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/transformers.ts](superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/transformers.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/types.ts](superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/types.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/constants.ts](superset-frontend/plugins/plugin-chart-echarts/src/constants.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/controls.tsx](superset-frontend/plugins/plugin-chart-echarts/src/controls.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/utils/series.ts](superset-frontend/plugins/plugin-chart-echarts/src/utils/series.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/MixedTimeseries/transformProps.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/MixedTimeseries/transformProps.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/Timeseries/Bar/controlPanel.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/Timeseries/Bar/controlPanel.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/Timeseries/Bar/transformProps.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/Timeseries/Bar/transformProps.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/Timeseries/EchartsTimeseries.test.tsx](superset-frontend/plugins/plugin-chart-echarts/test/Timeseries/EchartsTimeseries.test.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/test/Timeseries/transformProps.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/Timeseries/transformProps.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/Timeseries/transformers.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/Timeseries/transformers.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/utils/series.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/utils/series.test.ts)
- [superset-frontend/plugins/plugin-chart-table/src/TableChart.tsx](superset-frontend/plugins/plugin-chart-table/src/TableChart.tsx)
- [superset-frontend/plugins/plugin-chart-table/src/controlPanel.tsx](superset-frontend/plugins/plugin-chart-table/src/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-table/src/transformProps.ts](superset-frontend/plugins/plugin-chart-table/src/transformProps.ts)
- [superset-frontend/plugins/plugin-chart-table/src/types.ts](superset-frontend/plugins/plugin-chart-table/src/types.ts)
- [superset-frontend/plugins/plugin-chart-table/src/utils/isEqualColumns.ts](superset-frontend/plugins/plugin-chart-table/src/utils/isEqualColumns.ts)
- [superset-frontend/plugins/plugin-chart-table/test/TableChart.test.tsx](superset-frontend/plugins/plugin-chart-table/test/TableChart.test.tsx)
- [superset-frontend/plugins/plugin-chart-table/test/controlPanel.test.ts](superset-frontend/plugins/plugin-chart-table/test/controlPanel.test.ts)
- [superset-frontend/plugins/plugin-chart-table/test/testData.ts](superset-frontend/plugins/plugin-chart-table/test/testData.ts)
- [superset-frontend/src/explore/components/controls/ConditionalFormattingControl/ConditionalFormattingControl.tsx](superset-frontend/src/explore/components/controls/ConditionalFormattingControl/ConditionalFormattingControl.tsx)
- [superset-frontend/src/explore/components/controls/ConditionalFormattingControl/FormattingPopover.tsx](superset-frontend/src/explore/components/controls/ConditionalFormattingControl/FormattingPopover.tsx)
- [superset-frontend/src/explore/components/controls/ConditionalFormattingControl/FormattingPopoverContent.test.tsx](superset-frontend/src/explore/components/controls/ConditionalFormattingControl/FormattingPopoverContent.test.tsx)
- [superset-frontend/src/explore/components/controls/ConditionalFormattingControl/FormattingPopoverContent.tsx](superset-frontend/src/explore/components/controls/ConditionalFormattingControl/FormattingPopoverContent.tsx)
- [superset-frontend/src/explore/components/controls/ConditionalFormattingControl/constants.ts](superset-frontend/src/explore/components/controls/ConditionalFormattingControl/constants.ts)
- [superset-frontend/src/explore/components/controls/ConditionalFormattingControl/types.ts](superset-frontend/src/explore/components/controls/ConditionalFormattingControl/types.ts)

</details>



This page provides an overview of the chart plugin architecture in Apache Superset's frontend. Chart plugins encapsulate the logic needed to transform raw query data and user configurations into interactive visualizations. Superset supports a variety of plugin families, including ECharts-based visualizations, Deck.gl geospatial plugins, tabular renderers, and legacy chart types.

For deep technical details on specific plugin families, refer to the child pages:
- For ECharts plugins, timeseries transforms, BigNumber, and specialized charts, see [ECharts Plugin Family](#3.6.1).
- For tabular plugins, `plugin-chart-table`, AG Grid, pivot tables, and conditional formatting, see [Table, AG Grid, and Pivot Table Plugins](#3.6.2).

## Architecture Overview

The chart plugin system is built on top of the `@superset-ui` core packages and utilizes registry patterns to load and register visualization plugins dynamically. Each plugin defines its own control panel configuration, type definitions, and transformation pipeline.

Title: Chart Plugin Architecture and Registration
```mermaid
graph TB
    subgraph "Chart Plugin System"
        ChartRegistry["ChartRegistry"]
        BasePlugin["BaseChartPlugin"]
        
        subgraph "Visualization Plugins"
            TimeseriesPlugin["TimeseriesChartPlugin"]
            MixedTimeseriesPlugin["MixedTimeseriesPlugin"]
            TablePlugin["TableChartPlugin"]
        end
        
        subgraph "Transform Layer"
            TimeseriesTransform["transformProps.ts"]
            MixedTransform["transformProps.ts"]
            TableTransform["transformProps.ts"]
            SeriesUtils["utils/series.ts"]
        end
        
        subgraph "Control Panels"
            TimeseriesControls["Timeseries/controlPanel.tsx"]
            TableControls["Table/controlPanel.tsx"]
            CommonControls["@superset-ui/chart-controls"]
        end
        
        subgraph "Rendering Engine"
            EChartsInstance["ECharts Instance"]
            ReactTable["react-table (for Tables)"]
        end
    end
    
    ChartRegistry --> BasePlugin
    BasePlugin --> TimeseriesPlugin
    BasePlugin --> MixedTimeseriesPlugin
    BasePlugin --> TablePlugin
    
    TimeseriesPlugin --> TimeseriesTransform
    MixedTimeseriesPlugin --> MixedTransform
    TablePlugin --> TableTransform
    
    TimeseriesTransform --> SeriesUtils
    MixedTransform --> SeriesUtils
    
    TimeseriesPlugin --> TimeseriesControls
    TablePlugin --> TableControls
    TimeseriesControls --> CommonControls
    
    TimeseriesTransform --> EChartsInstance
    TableTransform --> ReactTable
```
Sources: [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/transformProps.ts:183-200](), [superset-frontend/plugins/plugin-chart-table/src/TableChart.tsx:89-95](), [superset-frontend/packages/superset-ui-chart-controls/src/types.ts:225-227]()

## The Data Transformation Pipeline

The core mechanism connecting backend queries to frontend rendering is the transformation pipeline. Each plugin implements a `transformProps` function that accepts raw `ChartProps` (including `queriesData` and `formData`) and computes the options required by the underlying rendering library (such as ECharts configuration objects or table columns and data rows).

Title: Data Transformation Pipeline Flow
```mermaid
graph LR
    subgraph "Input Entities"
        ChartProps["chartProps (EchartsTimeseriesChartProps)"]
        FormData["formData (EchartsTimeseriesFormData)"]
        QueriesData["queriesData (TimeseriesChartDataResponseResult[])"]
    end
    
    subgraph "Transformation Logic"
        MainTransform["transformProps()"]
        ExtractData["extractSeries()"]
        Forecast["rebaseForecastDatum()"]
        Annotation["getAnnotationData()"]
    end
    
    subgraph "Output Configuration"
        EChartsOptions["echartOptions (EChartsCoreOption)"]
        TransformedProps["TimeseriesChartTransformedProps"]
    end
    
    ChartProps --> MainTransform
    MainTransform --> ExtractData
    ExtractData --> Forecast
    MainTransform --> Annotation
    
    Forecast --> EChartsOptions
    Annotation --> EChartsOptions
    EChartsOptions --> TransformedProps
```
The pipeline generally follows these stages:
1. **Data Extraction & Validation**: Extract query responses, label maps, and column mappings from `queriesData` [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/transformProps.ts:209-216]().
2. **Series Processing**: Convert raw data records into structured series options using utilities like `extractSeries` [superset-frontend/plugins/plugin-chart-echarts/src/utils/series.ts:77-80]().
3. **Annotations & Forecasting**: Layer external events, intervals, or statistical forecasts onto the primary series.
4. **Final Assembly**: Merge custom user options and produce the final transformed props structure consumed by the React component.

Sources: [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/transformProps.ts:183-218](), [superset-frontend/plugins/plugin-chart-echarts/src/utils/series.ts:77-88]()

## Plugin Families Summary

Superset organizes its visualization plugins into several families:

- **ECharts Plugin Family**: Houses modern charting plugins built on Apache ECharts, including Timeseries, Mixed Timeseries, Pie, BigNumber, Treemap, Funnel, and Gauge. For full details on their layout, transform logic, and control panels, see [ECharts Plugin Family](#3.6.1).
- **Tabular Plugin Family**: Includes standard tables (`plugin-chart-table`), AG Grid implementations, and pivot tables. These use libraries like `react-table` and support advanced features such as conditional formatting, server-side pagination, and comparison columns. For details, see [Table, AG Grid, and Pivot Table Plugins](#3.6.2).
- **Geospatial and Legacy Plugins**: Deck.gl plugins provide high-performance map visualizations (scatterplots, paths, hexbins, arcs), while legacy plugins maintain backward compatibility for older viz types.

Sources: [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/transformProps.ts:183-200](), [superset-frontend/plugins/plugin-chart-table/src/TableChart.tsx:89-95]()

---

# Page: ECharts Plugin Family

# ECharts Plugin Family

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberPeriodOverPeriod/PopKPI.tsx](superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberPeriodOverPeriod/PopKPI.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberPeriodOverPeriod/buildQuery.ts](superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberPeriodOverPeriod/buildQuery.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberPeriodOverPeriod/controlPanel.ts](superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberPeriodOverPeriod/controlPanel.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberPeriodOverPeriod/transformProps.ts](superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberPeriodOverPeriod/transformProps.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberPeriodOverPeriod/types.ts](superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberPeriodOverPeriod/types.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberTotal/controlPanel.ts](superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberTotal/controlPanel.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberTotal/transformProps.test.ts](superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberTotal/transformProps.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberTotal/transformProps.ts](superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberTotal/transformProps.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberViz.test.tsx](superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberViz.test.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberViz.tsx](superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberViz.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberWithTrendline/controlPanel.tsx](superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberWithTrendline/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberWithTrendline/transformProps.test.ts](superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberWithTrendline/transformProps.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberWithTrendline/transformProps.ts](superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberWithTrendline/transformProps.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/constants.tsx](superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/constants.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/sharedControls.ts](superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/sharedControls.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/types.ts](superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/types.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/utils.ts](superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/utils.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/BoxPlot/EchartsBoxPlot.tsx](superset-frontend/plugins/plugin-chart-echarts/src/BoxPlot/EchartsBoxPlot.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Funnel/controlPanel.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Funnel/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Funnel/transformProps.ts](superset-frontend/plugins/plugin-chart-echarts/src/Funnel/transformProps.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/Funnel/types.ts](superset-frontend/plugins/plugin-chart-echarts/src/Funnel/types.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/Gantt/EchartsGantt.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Gantt/EchartsGantt.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Gantt/transformProps.ts](superset-frontend/plugins/plugin-chart-echarts/src/Gantt/transformProps.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/Gauge/controlPanel.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Gauge/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Gauge/transformProps.ts](superset-frontend/plugins/plugin-chart-echarts/src/Gauge/transformProps.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/Graph/EchartsGraph.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Graph/EchartsGraph.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Heatmap/Heatmap.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Heatmap/Heatmap.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Histogram/Histogram.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Histogram/Histogram.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/MixedTimeseries/EchartsMixedTimeseries.tsx](superset-frontend/plugins/plugin-chart-echarts/src/MixedTimeseries/EchartsMixedTimeseries.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/MixedTimeseries/controlPanel.tsx](superset-frontend/plugins/plugin-chart-echarts/src/MixedTimeseries/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/MixedTimeseries/transformProps.ts](superset-frontend/plugins/plugin-chart-echarts/src/MixedTimeseries/transformProps.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/MixedTimeseries/types.ts](superset-frontend/plugins/plugin-chart-echarts/src/MixedTimeseries/types.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/Pie/controlPanel.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Pie/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Pie/transformProps.ts](superset-frontend/plugins/plugin-chart-echarts/src/Pie/transformProps.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/Pie/types.ts](superset-frontend/plugins/plugin-chart-echarts/src/Pie/types.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/Sankey/Sankey.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Sankey/Sankey.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/EchartsSunburst.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/EchartsSunburst.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/buildQuery.ts](superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/buildQuery.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/controlPanel.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/images/Sunburst1.png](superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/images/Sunburst1.png)
- [superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/images/Sunburst2.png](superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/images/Sunburst2.png)
- [superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/images/thumbnail.png](superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/images/thumbnail.png)
- [superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/index.ts](superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/index.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/transformProps.ts](superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/transformProps.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/types.ts](superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/types.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Area/controlPanel.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Area/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/EchartsTimeseries.test.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/EchartsTimeseries.test.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/EchartsTimeseries.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/EchartsTimeseries.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Regular/Bar/controlPanel.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Regular/Bar/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Regular/Line/controlPanel.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Regular/Line/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Regular/Scatter/controlPanel.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Regular/Scatter/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Regular/SmoothLine/controlPanel.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Regular/SmoothLine/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Step/controlPanel.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Step/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/TimeseriesLegend.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/TimeseriesLegend.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/constants.ts](superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/constants.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/transformProps.ts](superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/transformProps.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/transformers.ts](superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/transformers.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/types.ts](superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/types.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/Tree/EchartsTree.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Tree/EchartsTree.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Treemap/EchartsTreemap.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Treemap/EchartsTreemap.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Treemap/constants.ts](superset-frontend/plugins/plugin-chart-echarts/src/Treemap/constants.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/Treemap/controlPanel.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Treemap/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Treemap/transformProps.ts](superset-frontend/plugins/plugin-chart-echarts/src/Treemap/transformProps.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/Treemap/types.ts](superset-frontend/plugins/plugin-chart-echarts/src/Treemap/types.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/constants.ts](superset-frontend/plugins/plugin-chart-echarts/src/constants.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/controls.tsx](superset-frontend/plugins/plugin-chart-echarts/src/controls.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/utils/eventHandlers.ts](superset-frontend/plugins/plugin-chart-echarts/src/utils/eventHandlers.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/utils/series.ts](superset-frontend/plugins/plugin-chart-echarts/src/utils/series.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/utils/treeBuilder.ts](superset-frontend/plugins/plugin-chart-echarts/src/utils/treeBuilder.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/BigNumber/BigNumberPeriodOverPeriod/buildQuery.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/BigNumber/BigNumberPeriodOverPeriod/buildQuery.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/BigNumber/transformProps.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/BigNumber/transformProps.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/Funnel/transformProps.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/Funnel/transformProps.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/Gantt/transformProps.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/Gantt/transformProps.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/Gauge/transformProps.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/Gauge/transformProps.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/MixedTimeseries/EchartsMixedTimeseries.test.tsx](superset-frontend/plugins/plugin-chart-echarts/test/MixedTimeseries/EchartsMixedTimeseries.test.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/test/MixedTimeseries/transformProps.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/MixedTimeseries/transformProps.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/Pie/transformProps.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/Pie/transformProps.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/Sunburst/transformProps.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/Sunburst/transformProps.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/Timeseries/Bar/controlPanel.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/Timeseries/Bar/controlPanel.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/Timeseries/Bar/transformProps.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/Timeseries/Bar/transformProps.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/Timeseries/EchartsTimeseries.test.tsx](superset-frontend/plugins/plugin-chart-echarts/test/Timeseries/EchartsTimeseries.test.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/test/Timeseries/transformProps.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/Timeseries/transformProps.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/Timeseries/transformers.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/Timeseries/transformers.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/Treemap/transformProps.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/Treemap/transformProps.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/utils/eventHandlers.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/utils/eventHandlers.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/utils/series.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/utils/series.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/utils/treeBuilder.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/utils/treeBuilder.test.ts)
- [superset-frontend/src/explore/components/controls/ColumnConfigControl/ColumnConfigConstants.test.tsx](superset-frontend/src/explore/components/controls/ColumnConfigControl/ColumnConfigConstants.test.tsx)
- [superset-frontend/src/explore/components/controls/ColumnConfigControl/ColumnConfigItem.tsx](superset-frontend/src/explore/components/controls/ColumnConfigControl/ColumnConfigItem.tsx)
- [superset-frontend/src/explore/components/controls/ColumnConfigControl/constants.tsx](superset-frontend/src/explore/components/controls/ColumnConfigControl/constants.tsx)
- [superset/migrations/versions/2023-12-15_17-58_06dd9ff00fe8_add_percent_calculation_type_funnel_.py](superset/migrations/versions/2023-12-15_17-58_06dd9ff00fe8_add_percent_calculation_type_funnel_.py)

</details>



## Purpose and Scope
This page provides a deep technical dive into `plugin-chart-echarts`, the core family of Apache ECharts-based visualization plugins within Apache Superset (`superset-frontend/plugins/plugin-chart-echarts`). It details the architecture of data transformation pipelines (`transformProps`), data series transformers, BigNumber KPIs, categorical/hierarchical plugins (Pie, Sunburst, Funnel, Treemap, Gauge), event handling for cross-filtering and context menus, and control panel configurations.

---

## 1. Timeseries and Mixed Timeseries Architecture

The timeseries visualization subsystem handles regular, area, step, scatter, and bar timeseries charts, alongside multi-query mixed timeseries (`plugin-chart-echarts/src/Timeseries/` and `plugin-chart-echarts/src/MixedTimeseries/`). 

### Data Transformation Pipeline: `transformProps`
The data transformation pipeline converts raw Superset query responses (`ChartDataResponseResult[]`) and form configuration data (`QueryFormData`) into fully typed ECharts options objects (`EChartsCoreOption`).

```
┌────────────────────────┐       ┌────────────────────────┐
│ ChartProps (FormData,  │       │ Raw Query Data &       │
│ Datasource, QueriesData│──────>│ Label Maps             │
└────────────────────────┘       └────────────────────────>
                                              │
                                              ▼
                                 ┌────────────────────────┐
                                 │ transformProps()       │
                                 │ - Extracts series      │
                                 │ - Resolves axis types  │
                                 │ - Applies formatting   │
                                 └────────────────────────>
                                              │
                                              ▼
                                 ┌────────────────────────┐
                                 │ ECharts Option Object  │
                                 │ (xAxis, yAxis, series) │
                                 └────────────────────────┘
```

The core function `transformProps` coordinates series extraction, metric formattings, forecast processing, annotation overlay mapping, and custom legend generation:
- **Timeseries transformProps:** `superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/transformProps.ts:1-1751`
- **Mixed Timeseries transformProps:** `superset-frontend/plugins/plugin-chart-echarts/src/MixedTimeseries/transformProps.ts:140-1071`

### Series Extraction & Transformers
Series extraction utilizes utilities under `superset-frontend/plugins/plugin-chart-echarts/src/utils/series.ts` to parse records, sort rows by metric or dimension name, handle temporal dimensions (`DTTM_ALIAS`), and build distinct series identifiers.

Individual series are generated and styled via `transformSeries` (`superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/transformers.ts:1-1078`), which handles:
- Color assignment via `CategoricalColorScale` or time-shift comparison colors (`transformSeries` in `superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/transformers.ts:1-1078`).
- Stacking logic and baseline series allocation (`getBaselineSeriesForStream` in `superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/transformers.ts:1-1078`).
- Bar/Line data label positioning and automatic collision prevention layouts (`getAutoBarLabelLayout` in `superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/transformers.ts:155-176`).

Sources:
- `superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/transformProps.ts`
- `superset-frontend/plugins/plugin-chart-echarts/src/MixedTimeseries/transformProps.ts`
- `superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/transformers.ts`
- `superset-frontend/plugins/plugin-chart-echarts/src/utils/series.ts`

---

## 2. BigNumber KPIs

The BigNumber family comprises multiple specialized KPI plugins (`BigNumberViz`, `BigNumberTotal`, `BigNumberWithTrendline`, and `BigNumberPeriodOverPeriod`).

```
┌────────────────────────┐
│ Query Data (Metric,    │
│ Previous Period / Base)│
└───────────┬────────────┘
            │
            ▼
┌────────────────────────┐
│ transformProps         │
│ - Format primary value │
│ - Compute delta/ratio  │
│ - Build sparkline data │
└───────────┬────────────┘
            │
            ▼
┌────────────────────────┐
│ PopKPI / BigNumberViz  │
└────────────────────────>
```

- **BigNumber Single Value & Total:** Calculates scalar metric results, formats them utilizing currency/number formatters, and optionally renders sparklines.
- **Period over Period (`BigNumberPeriodOverPeriod`):** Computes difference ratios between primary metrics and baseline temporal windows, feeding structured delta values into `PopKPI` components (`superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberPeriodOverPeriod/PopKPI.tsx`).
- **Trendline Integration (`BigNumberWithTrendline`):** Transforms secondary temporal query arrays into lightweight ECharts line/area sparklines bound beneath the primary numeric header.

Sources:
- `superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberViz.tsx`
- `superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberPeriodOverPeriod/transformProps.ts`
- `superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberWithTrendline/transformProps.ts`
- `superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberPeriodOverPeriod/PopKPI.tsx`

---

## 3. Categorical and Hierarchical Plugins

The ECharts plugin family includes specialized visualizations for part-to-whole, hierarchical, and multi-variable structures:

```
                  ┌────────────────────────┐
                  │ Categorical / Tree     │
                  │ Transforms             │
                  └───────────┬────────────┘
                              │
         ┌────────────────────┼────────────────────┐
         ▼                    ▼                    ▼
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│ Pie / Funnel    │  │ Sunburst /      │  │ Gauge           │
│ Transforms      │  │ Treemap         │  │ Transforms      │
└─────────────────┘  └─────────────────┘  └─────────────────┘
```

- **Pie / Donut:** Maps group-by dimensions and metric values into ECharts `pie` series configurations, supporting inner radius configurations for donut variants (`superset-frontend/plugins/plugin-chart-echarts/src/Pie/transformProps.ts`).
- **Sunburst & Treemap:** Consumes hierarchical tree builders (`superset-frontend/plugins/plugin-chart-echarts/src/utils/treeBuilder.ts`) to structure multi-level grouping arrays into nested ECharts node dictionaries (`superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/transformProps.ts`, `superset-frontend/plugins/plugin-chart-echarts/src/Treemap/transformProps.ts`).
- **Funnel:** Formats sequential stage-based datasets into proportional decreasing trapezoidal segments (`superset-frontend/plugins/plugin-chart-echarts/src/Funnel/transformProps.ts`).
- **Gauge:** Transforms single-value metrics against min/max bounds and configured axis split intervals into radial gauge pointer options (`superset-frontend/plugins/plugin-chart-echarts/src/Gauge/transformProps.ts`).

Sources:
- `superset-frontend/plugins/plugin-chart-echarts/src/Pie/transformProps.ts`
- `superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/transformProps.ts`
- `superset-frontend/plugins/plugin-chart-echarts/src/Treemap/transformProps.ts`
- `superset-frontend/plugins/plugin-chart-echarts/src/Funnel/transformProps.ts`
- `superset-frontend/plugins/plugin-chart-echarts/src/Gauge/transformProps.ts`
- `superset-frontend/plugins/plugin-chart-echarts/src/utils/treeBuilder.ts`

---

## 4. Event Handlers and Interactivity

Interactivity within ECharts plugins is handled through registered event callbacks (`superset-frontend/plugins/plugin-chart-echarts/src/utils/eventHandlers.ts`) that bridge native ECharts events (`click`, `contextmenu`, `legendselectchanged`) with Superset's dashboard and cross-filtering layers.

```
┌────────────────────────┐
│ ECharts Instance       │
│ (User Click / Context) │
└───────────┬────────────┘
            │
            ▼
┌────────────────────────┐
│ eventHandlers.ts       │
│ - parse ECElementEvent │
│ - extract filters      │
└───────────┬────────────┘
            │
            ▼
┌────────────────────────┐
│ setDataMask /          │
│ onContextMenu Hooks    │
└────────────────────────┘
```

- **Cross-Filtering:** Click events on chart series or category axes extract dimension keys and values, constructing native filter payloads dispatched via `setDataMask`.
- **Context Menus:** Right-click (`contextmenu`) events invoke `onContextMenu` handlers, opening drill-to-detail modals, external URL actions, or cross-filter scoped actions.
- **Legend State Syncing:** Legend toggle actions update internal component state or trigger dashboard-level visibility persistence via `onLegendStateChanged`.

Sources:
- `superset-frontend/plugins/plugin-chart-echarts/src/utils/eventHandlers.ts`
- `superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/EchartsTimeseries.tsx`

---

## 5. Control Panels

Each ECharts plugin defines a modular control panel configuration (`controlPanel.ts` or `controlPanel.tsx`) that dictates the layout of the Explore control sidebar.

```
┌────────────────────────┐
│ Control Panel Schema   │
│ (Sections, Rows, Items)│
└───────────┬────────────┘
            │
            ▼
┌────────────────────────┐
│ Shared Controls        │
│ (Metrics, Groupby,     │
│ Axis, Legend, Colors)  │
└───────────┬────────────┘
            │
            ▼
┌────────────────────────┐
│ Explore Control        │
│ Container Render       │
└────────────────────────┘
```

- **Section Layouts:** Reusable control sections (`legendSection`, `richTooltipSection`, `seriesOrderSection`) are imported from `superset-frontend/plugins/plugin-chart-echarts/src/controls.tsx` and standard chart-control packages.
- **Conditional Visibility:** Controls utilize runtime inspection functions against `ControlPanelsContainerProps` (e.g., hiding or showing axis title margins based on `orientation` selectors like `OrientationType.Vertical` vs `OrientationType.Horizontal`) (`superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Regular/Bar/controlPanel.tsx`).

Sources:
- `superset-frontend/plugins/plugin-chart-echarts/src/controls.tsx`
- `superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Regular/Bar/controlPanel.tsx`
- `superset-frontend/plugins/plugin-chart-echarts/src/MixedTimeseries/controlPanel.tsx`

---

# Page: Table, AG Grid, and Pivot Table Plugins

# Table, AG Grid, and Pivot Table Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/using-superset/creating-your-first-dashboard.mdx](docs/docs/using-superset/creating-your-first-dashboard.mdx)
- [superset-frontend/packages/superset-ui-chart-controls/src/types.ts](superset-frontend/packages/superset-ui-chart-controls/src/types.ts)
- [superset-frontend/packages/superset-ui-chart-controls/src/utils/getColorFormatters.ts](superset-frontend/packages/superset-ui-chart-controls/src/utils/getColorFormatters.ts)
- [superset-frontend/packages/superset-ui-chart-controls/src/utils/getTotalsMetrics.test.ts](superset-frontend/packages/superset-ui-chart-controls/src/utils/getTotalsMetrics.test.ts)
- [superset-frontend/packages/superset-ui-chart-controls/src/utils/getTotalsMetrics.ts](superset-frontend/packages/superset-ui-chart-controls/src/utils/getTotalsMetrics.ts)
- [superset-frontend/packages/superset-ui-chart-controls/src/utils/index.ts](superset-frontend/packages/superset-ui-chart-controls/src/utils/index.ts)
- [superset-frontend/packages/superset-ui-chart-controls/test/utils/getColorFormatters.test.ts](superset-frontend/packages/superset-ui-chart-controls/test/utils/getColorFormatters.test.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/AgGridTable/index.tsx](superset-frontend/plugins/plugin-chart-ag-grid-table/src/AgGridTable/index.tsx)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/AgGridTableChart.tsx](superset-frontend/plugins/plugin-chart-ag-grid-table/src/AgGridTableChart.tsx)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/buildQuery.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/src/buildQuery.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/consts.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/src/consts.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/controlPanel.tsx](superset-frontend/plugins/plugin-chart-ag-grid-table/src/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/styles/index.tsx](superset-frontend/plugins/plugin-chart-ag-grid-table/src/styles/index.tsx)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/transformProps.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/src/transformProps.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/types.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/src/types.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/externalAPIs.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/externalAPIs.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/getCellStyle.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/getCellStyle.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/getColumnStateSignature.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/getColumnStateSignature.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/getRowBasicColorFormatter.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/getRowBasicColorFormatter.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/htmlTextFilterValueGetter.test.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/htmlTextFilterValueGetter.test.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/htmlTextFilterValueGetter.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/htmlTextFilterValueGetter.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/reconcileColumnState.test.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/reconcileColumnState.test.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/reconcileColumnState.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/reconcileColumnState.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/useColDefs.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/useColDefs.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/test/AgGridTableChart.test.tsx](superset-frontend/plugins/plugin-chart-ag-grid-table/test/AgGridTableChart.test.tsx)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/test/buildQuery.test.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/test/buildQuery.test.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/test/controlPanel.test.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/test/controlPanel.test.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/test/transformProps.test.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/test/transformProps.test.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/test/utils/getCellStyle.test.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/test/utils/getCellStyle.test.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/test/utils/getColumnStateSignature.test.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/test/utils/getColumnStateSignature.test.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/test/utils/getRowBasicColorFormatter.test.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/test/utils/getRowBasicColorFormatter.test.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/test/utils/useColDefs.test.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/test/utils/useColDefs.test.ts)
- [superset-frontend/plugins/plugin-chart-pivot-table/src/PivotTableChart.tsx](superset-frontend/plugins/plugin-chart-pivot-table/src/PivotTableChart.tsx)
- [superset-frontend/plugins/plugin-chart-pivot-table/src/plugin/controlPanel.tsx](superset-frontend/plugins/plugin-chart-pivot-table/src/plugin/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-pivot-table/src/plugin/transformProps.ts](superset-frontend/plugins/plugin-chart-pivot-table/src/plugin/transformProps.ts)
- [superset-frontend/plugins/plugin-chart-pivot-table/src/plugin/utilities.ts](superset-frontend/plugins/plugin-chart-pivot-table/src/plugin/utilities.ts)
- [superset-frontend/plugins/plugin-chart-pivot-table/src/react-pivottable/PivotTable.tsx](superset-frontend/plugins/plugin-chart-pivot-table/src/react-pivottable/PivotTable.tsx)
- [superset-frontend/plugins/plugin-chart-pivot-table/src/react-pivottable/TableRenderers.tsx](superset-frontend/plugins/plugin-chart-pivot-table/src/react-pivottable/TableRenderers.tsx)
- [superset-frontend/plugins/plugin-chart-pivot-table/src/react-pivottable/utilities.ts](superset-frontend/plugins/plugin-chart-pivot-table/src/react-pivottable/utilities.ts)
- [superset-frontend/plugins/plugin-chart-pivot-table/src/types.ts](superset-frontend/plugins/plugin-chart-pivot-table/src/types.ts)
- [superset-frontend/plugins/plugin-chart-pivot-table/test/plugin/transformProps.test.ts](superset-frontend/plugins/plugin-chart-pivot-table/test/plugin/transformProps.test.ts)
- [superset-frontend/plugins/plugin-chart-pivot-table/test/plugin/utilities.test.ts](superset-frontend/plugins/plugin-chart-pivot-table/test/plugin/utilities.test.ts)
- [superset-frontend/plugins/plugin-chart-pivot-table/test/react-pivottable/tableRenders.test.tsx](superset-frontend/plugins/plugin-chart-pivot-table/test/react-pivottable/tableRenders.test.tsx)
- [superset-frontend/plugins/plugin-chart-pivot-table/test/react-pivottable/utilities.test.ts](superset-frontend/plugins/plugin-chart-pivot-table/test/react-pivottable/utilities.test.ts)
- [superset-frontend/plugins/plugin-chart-table/src/DataTable/DataTable.tsx](superset-frontend/plugins/plugin-chart-table/src/DataTable/DataTable.tsx)
- [superset-frontend/plugins/plugin-chart-table/src/DataTable/hooks/useSticky.tsx](superset-frontend/plugins/plugin-chart-table/src/DataTable/hooks/useSticky.tsx)
- [superset-frontend/plugins/plugin-chart-table/src/DataTable/utils/getScrollBarSize.ts](superset-frontend/plugins/plugin-chart-table/src/DataTable/utils/getScrollBarSize.ts)
- [superset-frontend/plugins/plugin-chart-table/src/Styles.tsx](superset-frontend/plugins/plugin-chart-table/src/Styles.tsx)
- [superset-frontend/plugins/plugin-chart-table/src/TableChart.tsx](superset-frontend/plugins/plugin-chart-table/src/TableChart.tsx)
- [superset-frontend/plugins/plugin-chart-table/src/buildQuery.ts](superset-frontend/plugins/plugin-chart-table/src/buildQuery.ts)
- [superset-frontend/plugins/plugin-chart-table/src/controlPanel.tsx](superset-frontend/plugins/plugin-chart-table/src/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-table/src/transformProps.ts](superset-frontend/plugins/plugin-chart-table/src/transformProps.ts)
- [superset-frontend/plugins/plugin-chart-table/src/types.ts](superset-frontend/plugins/plugin-chart-table/src/types.ts)
- [superset-frontend/plugins/plugin-chart-table/src/utils/isEqualColumns.ts](superset-frontend/plugins/plugin-chart-table/src/utils/isEqualColumns.ts)
- [superset-frontend/plugins/plugin-chart-table/test/DataTable/utils/getScrollBarSize.test.ts](superset-frontend/plugins/plugin-chart-table/test/DataTable/utils/getScrollBarSize.test.ts)
- [superset-frontend/plugins/plugin-chart-table/test/TableChart.test.tsx](superset-frontend/plugins/plugin-chart-table/test/TableChart.test.tsx)
- [superset-frontend/plugins/plugin-chart-table/test/buildQuery.test.ts](superset-frontend/plugins/plugin-chart-table/test/buildQuery.test.ts)
- [superset-frontend/plugins/plugin-chart-table/test/controlPanel.test.ts](superset-frontend/plugins/plugin-chart-table/test/controlPanel.test.ts)
- [superset-frontend/plugins/plugin-chart-table/test/testData.ts](superset-frontend/plugins/plugin-chart-table/test/testData.ts)
- [superset-frontend/src/explore/components/controls/ConditionalFormattingControl/ConditionalFormattingControl.tsx](superset-frontend/src/explore/components/controls/ConditionalFormattingControl/ConditionalFormattingControl.tsx)
- [superset-frontend/src/explore/components/controls/ConditionalFormattingControl/FormattingPopover.tsx](superset-frontend/src/explore/components/controls/ConditionalFormattingControl/FormattingPopover.tsx)
- [superset-frontend/src/explore/components/controls/ConditionalFormattingControl/FormattingPopoverContent.test.tsx](superset-frontend/src/explore/components/controls/ConditionalFormattingControl/FormattingPopoverContent.test.tsx)
- [superset-frontend/src/explore/components/controls/ConditionalFormattingControl/FormattingPopoverContent.tsx](superset-frontend/src/explore/components/controls/ConditionalFormattingControl/FormattingPopoverContent.tsx)
- [superset-frontend/src/explore/components/controls/ConditionalFormattingControl/constants.ts](superset-frontend/src/explore/components/controls/ConditionalFormattingControl/constants.ts)
- [superset-frontend/src/explore/components/controls/ConditionalFormattingControl/types.ts](superset-frontend/src/explore/components/controls/ConditionalFormattingControl/types.ts)
- [superset/migrations/versions/2026-08-05_00-00_1a27941d5352_restore_pivot_table_percent_display.py](superset/migrations/versions/2026-08-05_00-00_1a27941d5352_restore_pivot_table_percent_display.py)
- [tests/integration_tests/non_additive_totals_tests.py](tests/integration_tests/non_additive_totals_tests.py)

</details>



This page documents the tabular chart visualization plugins in Apache Superset: `plugin-chart-table`, `plugin-chart-ag-grid-table`, and `plugin-chart-pivot-table`. It covers component structure, data transformation pipelines, query construction (`buildQuery`), advanced rendering via `react-table` and AG Grid, and conditional formatting controls.

---

## 1. Standard Table Plugin (`plugin-chart-table`)

The standard table plugin renders tabular data using `react-table` combined with a custom wrapper component `DataTable` supporting client-side pagination, global filtering, column reordering, and sticky headers.

### Core Components and Rendering Pipeline
- **`TableChart.tsx`**: The top-level component that receives transformed properties (`TableChartTransformedProps`), sets up event handlers (such as cross-filtering and sorting), and manages table own state [`superset-frontend/plugins/plugin-chart-table/src/TableChart.tsx:1-242()`]().
- **`DataTable.tsx`**: Wraps `useTable`, `usePagination`, `useSortBy`, `useGlobalFilter`, `useColumnOrder`, and the custom sticky header hook `useSticky` [`superset-frontend/plugins/plugin-chart-table/src/DataTable/DataTable.tsx:1-149()`]().
- **`transformProps.ts`**: Processes raw query responses, handles time formatting via `DateWithFormatter`, computes comparison columns (Main, Comparison, Delta, Percent Difference), and maps number/currency formatters [`superset-frontend/plugins/plugin-chart-table/src/transformProps.ts:1-210()`]().

```mermaid
graph TD
    A["TableChartProps"] --> B["transformProps.ts"]
    B --> C["TableChart.tsx"]
    C --> D["DataTable.tsx"]
    D --> E["react-table hooks"]
    E --> F["useSticky.tsx"]
    
    subnames1["Entity Mappings"]
    style A fill:none,stroke:none
    style F fill:none,stroke:none
    
    classDef default stroke:#000,fill:none;
```
*Sources: `superset-frontend/plugins/plugin-chart-table/src/TableChart.tsx:1-242()`, `superset-frontend/plugins/plugin-chart-table/src/DataTable/DataTable.tsx:1-149()`, `superset-frontend/plugins/plugin-chart-table/src/transformProps.ts:1-210()`*

---

## 2. AG Grid Table Plugin (`plugin-chart-ag-grid-table`)

The AG Grid table plugin (`plugin-chart-ag-grid-table`) integrates AG Grid enterprise/community features into Superset for high-performance rendering of large datasets, advanced filtering models, and complex column state management.

### Implementation Details
- **`AgGridTableChart.tsx`**: Main component mounting the AG Grid React wrapper.
- **`transformProps.ts`**: Normalizes data records, calculates comparison metrics, and formats values similarly to the standard table plugin but tailored for AG Grid row data models [`superset-frontend/plugins/plugin-chart-ag-grid-table/src/transformProps.ts:1-200()`]().
- **`useColDefs.ts`**: Generates column definitions, applying header sanitization, sorting configuration, and conditional cell styles.

```mermaid
graph TD
    A["QueryResponse"] --> B["transformProps.ts"]
    B --> C["AgGridTableChart.tsx"]
    C --> D["useColDefs.ts"]
    D --> E["AG Grid Instance"]
    
    subnames2["Code Entities"]
    style A fill:none,stroke:none
    style E fill:none,stroke:none
    
    classDef default stroke:#000,fill:none;
```
*Sources: `superset-frontend/plugins/plugin-chart-ag-grid-table/src/transformProps.ts:1-200()`, `superset-frontend/plugins/plugin-chart-ag-grid-table/src/AgGridTableChart.tsx`*

---

## 3. Pivot Table Plugin (`plugin-chart-pivot-table`)

The pivot table plugin (`plugin-chart-pivot-table`) uses a customized version of `react-pivottable` to construct multidimensional cross-tabulations.

### Key Architectural Elements
- **`PivotTableChart.tsx`**: Manages layout properties, dimensions, aggregators, and container sizing [`superset-frontend/plugins/plugin-chart-pivot-table/src/PivotTableChart.tsx:1-227()`]().
- **Currency-Aware Formatters**: `createCurrencyAwareFormatter` handles `AUTO` currency mode by inspecting aggregator metadata or falling back to API-detected currencies [`superset-frontend/plugins/plugin-chart-pivot-table/src/PivotTableChart.tsx:122-177()`]().

```mermaid
graph TD
    A["PivotTableProps"] --> B["PivotTableChart.tsx"]
    B --> C["createCurrencyAwareFormatter"]
    C --> D["react-pivottable PivotTable"]
    
    subnames3["Pivot Mapping"]
    style A fill:none,stroke:none
    style D fill:none,stroke:none
    
    classDef default stroke:#000,fill:none;
```
*Sources: `superset-frontend/plugins/plugin-chart-pivot-table/src/PivotTableChart.tsx:1-227()`*

---

## 4. Query Construction Logic (`buildQuery`)

Both table plugins implement a custom `buildQuery` function leveraging `buildQueryContext` from `@superset-ui/core`.

### Query Modes and Post-Processing
- **`QueryMode.Raw`**: Disables time inclusion, querying physical columns directly via `all_columns` [`superset-frontend/plugins/plugin-chart-table/src/buildQuery.ts:49-79()`]().
- **`QueryMode.Aggregate`**: Applies Group By dimensions, metrics, time comparisons, and the percent-metric contribution post-processing rule [`superset-frontend/plugins/plugin-chart-table/src/buildQuery.ts:68-181()`]().
- **Contribution Rule**: `contributionPostProcessing` computes percentage of total values across specified metrics and renames columns with a `%` prefix [`superset-frontend/plugins/plugin-chart-table/src/buildQuery.ts:168-175()`]().

```mermaid
graph TD
    A["TableChartFormData"] --> B["buildQuery.ts"]
    B --> C{"QueryMode"}
    C -->|Raw| D["all_columns query"]
    C -->|Aggregate| E["groupby & metrics query"]
    E --> F["contributionPostProcessing"]
    E --> G["timeCompareOperator"]
    
    subnames4["Query Flow"]
    style A fill:none,stroke:none
    style G fill:none,stroke:none
    
    classDef default stroke:#000,fill:none;
```
*Sources: `superset-frontend/plugins/plugin-chart-table/src/buildQuery.ts:1-189()`, `superset-frontend/plugins/plugin-chart-ag-grid-table/src/buildQuery.ts:1-183()`*

---

## 5. Conditional Formatting Controls

Conditional formatting configuration is managed through the chart controls subsystem and rendered via popover controls.

### Implementation Summary
- **`getColorFormatters.ts`**: Parses user-defined rules (operators like `None`, `<`, `>`, `==`, etc., bounds, and color schemes) to generate cell-level color formatters.
- **`FormattingPopover.tsx`**: Provides the UI interface in Explore view for specifying thresholds, color gradients, and text styles.

```sources
Sources: 
- superset-frontend/plugins/plugin-chart-table/src/TableChart.tsx:1-242()
- superset-frontend/plugins/plugin-chart-table/src/DataTable/DataTable.tsx:1-149()
- superset-frontend/plugins/plugin-chart-table/src/transformProps.ts:1-210()
- superset-frontend/plugins/plugin-chart-table/src/buildQuery.ts:1-189()
- superset-frontend/plugins/plugin-chart-ag-grid-table/src/transformProps.ts:1-200()
- superset-frontend/plugins/plugin-chart-pivot-table/src/PivotTableChart.tsx:1-227()
```

---

# Page: Explore Interface and Chart Builder

# Explore Interface and Chart Builder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [superset-frontend/packages/superset-ui-chart-controls/src/sections/matrixify.tsx](superset-frontend/packages/superset-ui-chart-controls/src/sections/matrixify.tsx)
- [superset-frontend/packages/superset-ui-core/src/chart/components/Matrixify/MatrixifyGridCell.tsx](superset-frontend/packages/superset-ui-core/src/chart/components/Matrixify/MatrixifyGridCell.tsx)
- [superset-frontend/packages/superset-ui-core/src/chart/components/Matrixify/MatrixifyGridRenderer.test.tsx](superset-frontend/packages/superset-ui-core/src/chart/components/Matrixify/MatrixifyGridRenderer.test.tsx)
- [superset-frontend/packages/superset-ui-core/src/chart/components/Matrixify/MatrixifyGridRenderer.tsx](superset-frontend/packages/superset-ui-core/src/chart/components/Matrixify/MatrixifyGridRenderer.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/Loading/index.tsx](superset-frontend/packages/superset-ui-core/src/components/Loading/index.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/Select/AsyncSelect.test.tsx](superset-frontend/packages/superset-ui-core/src/components/Select/AsyncSelect.test.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/Select/AsyncSelect.tsx](superset-frontend/packages/superset-ui-core/src/components/Select/AsyncSelect.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/Select/utils.test.ts](superset-frontend/packages/superset-ui-core/src/components/Select/utils.test.ts)
- [superset-frontend/packages/superset-ui-core/src/components/Select/utils.tsx](superset-frontend/packages/superset-ui-core/src/components/Select/utils.tsx)
- [superset-frontend/packages/superset-ui-core/src/connection/callApi/callApi.ts](superset-frontend/packages/superset-ui-core/src/connection/callApi/callApi.ts)
- [superset-frontend/packages/superset-ui-core/test/connection/callApi/callApi.test.ts](superset-frontend/packages/superset-ui-core/test/connection/callApi/callApi.test.ts)
- [superset-frontend/playwright/tests/recently-archived/recently-archived.spec.ts](superset-frontend/playwright/tests/recently-archived/recently-archived.spec.ts)
- [superset-frontend/plugins/plugin-chart-table/src/DataTable/components/GlobalFilter.tsx](superset-frontend/plugins/plugin-chart-table/src/DataTable/components/GlobalFilter.tsx)
- [superset-frontend/src/chartCustomizations/components/DynamicGroupBy/controlPanel.test.ts](superset-frontend/src/chartCustomizations/components/DynamicGroupBy/controlPanel.test.ts)
- [superset-frontend/src/chartCustomizations/components/DynamicGroupBy/controlPanel.ts](superset-frontend/src/chartCustomizations/components/DynamicGroupBy/controlPanel.ts)
- [superset-frontend/src/chartCustomizations/components/TimeColumn/controlPanel.test.ts](superset-frontend/src/chartCustomizations/components/TimeColumn/controlPanel.test.ts)
- [superset-frontend/src/chartCustomizations/components/TimeColumn/controlPanel.ts](superset-frontend/src/chartCustomizations/components/TimeColumn/controlPanel.ts)
- [superset-frontend/src/chartCustomizations/components/TimeGrain/controlPanel.test.ts](superset-frontend/src/chartCustomizations/components/TimeGrain/controlPanel.test.ts)
- [superset-frontend/src/chartCustomizations/components/TimeGrain/controlPanel.ts](superset-frontend/src/chartCustomizations/components/TimeGrain/controlPanel.ts)
- [superset-frontend/src/components/Datasource/DatasourceModal/DatasourceModal.test.tsx](superset-frontend/src/components/Datasource/DatasourceModal/DatasourceModal.test.tsx)
- [superset-frontend/src/components/Datasource/DatasourceModal/DatasourceModal.useModal.test.tsx](superset-frontend/src/components/Datasource/DatasourceModal/DatasourceModal.useModal.test.tsx)
- [superset-frontend/src/components/Datasource/DatasourceModal/index.tsx](superset-frontend/src/components/Datasource/DatasourceModal/index.tsx)
- [superset-frontend/src/components/Datasource/components/DatasourceEditor/DatasourceEditor.tsx](superset-frontend/src/components/Datasource/components/DatasourceEditor/DatasourceEditor.tsx)
- [superset-frontend/src/components/Datasource/components/DatasourceEditor/datasetCertification.ts](superset-frontend/src/components/Datasource/components/DatasourceEditor/datasetCertification.ts)
- [superset-frontend/src/components/Datasource/components/DatasourceEditor/tests/DatasourceEditorDatasetCertification.test.tsx](superset-frontend/src/components/Datasource/components/DatasourceEditor/tests/DatasourceEditorDatasetCertification.test.tsx)
- [superset-frontend/src/components/Datasource/components/DatasourceEditor/tests/datasetCertification.test.ts](superset-frontend/src/components/Datasource/components/DatasourceEditor/tests/datasetCertification.test.ts)
- [superset-frontend/src/components/Datasource/components/DatasourceEditor/tests/hydrateMetricExtra.test.ts](superset-frontend/src/components/Datasource/components/DatasourceEditor/tests/hydrateMetricExtra.test.ts)
- [superset-frontend/src/components/Datasource/components/Fieldset/index.tsx](superset-frontend/src/components/Datasource/components/Fieldset/index.tsx)
- [superset-frontend/src/components/Datasource/index.ts](superset-frontend/src/components/Datasource/index.ts)
- [superset-frontend/src/components/Datasource/types.ts](superset-frontend/src/components/Datasource/types.ts)
- [superset-frontend/src/components/Datasource/utils/index.ts](superset-frontend/src/components/Datasource/utils/index.ts)
- [superset-frontend/src/components/Tag/utils.test.tsx](superset-frontend/src/components/Tag/utils.test.tsx)
- [superset-frontend/src/components/TagsList/TagsList.test.tsx](superset-frontend/src/components/TagsList/TagsList.test.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/ConfigModal/SharedStyles.test.tsx](superset-frontend/src/dashboard/components/nativeFilters/ConfigModal/SharedStyles.test.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/ConfigModal/SharedStyles.tsx](superset-frontend/src/dashboard/components/nativeFilters/ConfigModal/SharedStyles.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FilterBar/ActionButtons/ActionButtons.test.tsx](superset-frontend/src/dashboard/components/nativeFilters/FilterBar/ActionButtons/ActionButtons.test.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FilterBar/ActionButtons/index.tsx](superset-frontend/src/dashboard/components/nativeFilters/FilterBar/ActionButtons/index.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/FiltersConfigForm/DatasetSelect.test.tsx](superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/FiltersConfigForm/DatasetSelect.test.tsx)
- [superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/FiltersConfigForm/DatasetSelect.tsx](superset-frontend/src/dashboard/components/nativeFilters/FiltersConfigModal/FiltersConfigForm/DatasetSelect.tsx)
- [superset-frontend/src/dashboard/util/permissionUtils.test.ts](superset-frontend/src/dashboard/util/permissionUtils.test.ts)
- [superset-frontend/src/dashboard/util/permissionUtils.ts](superset-frontend/src/dashboard/util/permissionUtils.ts)
- [superset-frontend/src/explore/actions/hydrateExplore.test.ts](superset-frontend/src/explore/actions/hydrateExplore.test.ts)
- [superset-frontend/src/explore/actions/hydrateExplore.ts](superset-frontend/src/explore/actions/hydrateExplore.ts)
- [superset-frontend/src/explore/components/Control.test.tsx](superset-frontend/src/explore/components/Control.test.tsx)
- [superset-frontend/src/explore/components/Control.tsx](superset-frontend/src/explore/components/Control.tsx)
- [superset-frontend/src/explore/components/ControlHeader.test.tsx](superset-frontend/src/explore/components/ControlHeader.test.tsx)
- [superset-frontend/src/explore/components/ControlHeader.tsx](superset-frontend/src/explore/components/ControlHeader.tsx)
- [superset-frontend/src/explore/components/ControlPanelsContainer.test.tsx](superset-frontend/src/explore/components/ControlPanelsContainer.test.tsx)
- [superset-frontend/src/explore/components/ControlPanelsContainer.tsx](superset-frontend/src/explore/components/ControlPanelsContainer.tsx)
- [superset-frontend/src/explore/components/ExploreChartHeader/ExploreChartHeader.test.tsx](superset-frontend/src/explore/components/ExploreChartHeader/ExploreChartHeader.test.tsx)
- [superset-frontend/src/explore/components/ExploreChartHeader/index.tsx](superset-frontend/src/explore/components/ExploreChartHeader/index.tsx)
- [superset-frontend/src/explore/components/ExploreContentPopover.tsx](superset-frontend/src/explore/components/ExploreContentPopover.tsx)
- [superset-frontend/src/explore/components/ExploreViewContainer/ExploreViewContainer.test.tsx](superset-frontend/src/explore/components/ExploreViewContainer/ExploreViewContainer.test.tsx)
- [superset-frontend/src/explore/components/ExploreViewContainer/index.tsx](superset-frontend/src/explore/components/ExploreViewContainer/index.tsx)
- [superset-frontend/src/explore/components/SaveModal.test.tsx](superset-frontend/src/explore/components/SaveModal.test.tsx)
- [superset-frontend/src/explore/components/SaveModal.tsx](superset-frontend/src/explore/components/SaveModal.tsx)
- [superset-frontend/src/explore/components/controls/DatasourceControl/DatasourceControl.test.tsx](superset-frontend/src/explore/components/controls/DatasourceControl/DatasourceControl.test.tsx)
- [superset-frontend/src/explore/components/controls/DateFilterControl/DateFilterLabel.tsx](superset-frontend/src/explore/components/controls/DateFilterControl/DateFilterLabel.tsx)
- [superset-frontend/src/explore/components/controls/DateFilterControl/components/CustomFrame.tsx](superset-frontend/src/explore/components/controls/DateFilterControl/components/CustomFrame.tsx)
- [superset-frontend/src/explore/components/controls/DateFilterControl/tests/CalendarFrame.test.tsx](superset-frontend/src/explore/components/controls/DateFilterControl/tests/CalendarFrame.test.tsx)
- [superset-frontend/src/explore/components/controls/DateFilterControl/tests/CustomFrame.test.tsx](superset-frontend/src/explore/components/controls/DateFilterControl/tests/CustomFrame.test.tsx)
- [superset-frontend/src/explore/components/controls/DateFilterControl/tests/DateFilterLabel.test.tsx](superset-frontend/src/explore/components/controls/DateFilterControl/tests/DateFilterLabel.test.tsx)
- [superset-frontend/src/explore/components/controls/DateFilterControl/types.ts](superset-frontend/src/explore/components/controls/DateFilterControl/types.ts)
- [superset-frontend/src/explore/components/controls/DateFilterControl/utils/constants.ts](superset-frontend/src/explore/components/controls/DateFilterControl/utils/constants.ts)
- [superset-frontend/src/explore/components/controls/DndColumnSelectControl/DndAdhocFilterOption.tsx](superset-frontend/src/explore/components/controls/DndColumnSelectControl/DndAdhocFilterOption.tsx)
- [superset-frontend/src/explore/components/controls/FilterControl/AdhocFilter/AdhocFilter.test.ts](superset-frontend/src/explore/components/controls/FilterControl/AdhocFilter/AdhocFilter.test.ts)
- [superset-frontend/src/explore/components/controls/FilterControl/AdhocFilter/index.ts](superset-frontend/src/explore/components/controls/FilterControl/AdhocFilter/index.ts)
- [superset-frontend/src/explore/components/controls/FilterControl/AdhocFilterEditPopover/AdhocFilterEditPopover.test.tsx](superset-frontend/src/explore/components/controls/FilterControl/AdhocFilterEditPopover/AdhocFilterEditPopover.test.tsx)
- [superset-frontend/src/explore/components/controls/FilterControl/AdhocFilterEditPopover/index.tsx](superset-frontend/src/explore/components/controls/FilterControl/AdhocFilterEditPopover/index.tsx)
- [superset-frontend/src/explore/components/controls/FilterControl/AdhocFilterEditPopoverSimpleTabContent/AdhocFilterEditPopoverSimpleTabContent.test.tsx](superset-frontend/src/explore/components/controls/FilterControl/AdhocFilterEditPopoverSimpleTabContent/AdhocFilterEditPopoverSimpleTabContent.test.tsx)
- [superset-frontend/src/explore/components/controls/FilterControl/AdhocFilterEditPopoverSimpleTabContent/index.tsx](superset-frontend/src/explore/components/controls/FilterControl/AdhocFilterEditPopoverSimpleTabContent/index.tsx)
- [superset-frontend/src/explore/components/controls/FilterControl/AdhocFilterOption/AdhocFilterOption.test.tsx](superset-frontend/src/explore/components/controls/FilterControl/AdhocFilterOption/AdhocFilterOption.test.tsx)
- [superset-frontend/src/explore/components/controls/FilterControl/AdhocFilterOption/index.tsx](superset-frontend/src/explore/components/controls/FilterControl/AdhocFilterOption/index.tsx)
- [superset-frontend/src/explore/components/controls/FilterControl/utils/translateToSQL.ts](superset-frontend/src/explore/components/controls/FilterControl/utils/translateToSQL.ts)
- [superset-frontend/src/explore/components/controls/FilterControl/utils/useDatePickerInAdhocFilter.tsx](superset-frontend/src/explore/components/controls/FilterControl/utils/useDatePickerInAdhocFilter.tsx)
- [superset-frontend/src/explore/components/controls/MatrixifyDimensionControl.test.tsx](superset-frontend/src/explore/components/controls/MatrixifyDimensionControl.test.tsx)
- [superset-frontend/src/explore/components/controls/MatrixifyDimensionControl.tsx](superset-frontend/src/explore/components/controls/MatrixifyDimensionControl.tsx)
- [superset-frontend/src/explore/exploreUtils/exploreHistory.test.ts](superset-frontend/src/explore/exploreUtils/exploreHistory.test.ts)
- [superset-frontend/src/explore/exploreUtils/exploreHistory.ts](superset-frontend/src/explore/exploreUtils/exploreHistory.ts)
- [superset-frontend/src/explore/types.ts](superset-frontend/src/explore/types.ts)
- [superset-frontend/src/features/datasets/DatasetSelectLabel/index.tsx](superset-frontend/src/features/datasets/DatasetSelectLabel/index.tsx)
- [superset-frontend/src/features/datasets/fetchDatasourceList.test.ts](superset-frontend/src/features/datasets/fetchDatasourceList.test.ts)
- [superset-frontend/src/features/datasets/fetchDatasourceList.ts](superset-frontend/src/features/datasets/fetchDatasourceList.ts)
- [superset-frontend/src/features/datasets/types.ts](superset-frontend/src/features/datasets/types.ts)
- [superset-frontend/src/features/reports/ReportModal/HeaderReportDropdown/index.tsx](superset-frontend/src/features/reports/ReportModal/HeaderReportDropdown/index.tsx)
- [superset-frontend/src/filters/components/Range/controlPanel.test.ts](superset-frontend/src/filters/components/Range/controlPanel.test.ts)
- [superset-frontend/src/filters/components/Range/controlPanel.ts](superset-frontend/src/filters/components/Range/controlPanel.ts)
- [superset-frontend/src/filters/components/Select/controlPanel.test.ts](superset-frontend/src/filters/components/Select/controlPanel.test.ts)
- [superset-frontend/src/filters/components/Select/controlPanel.ts](superset-frontend/src/filters/components/Select/controlPanel.ts)
- [superset-frontend/src/filters/components/Time/controlPanel.ts](superset-frontend/src/filters/components/Time/controlPanel.ts)
- [superset-frontend/src/hooks/apiResources/dashboards.test.ts](superset-frontend/src/hooks/apiResources/dashboards.test.ts)
- [superset-frontend/src/hooks/apiResources/dashboards.ts](superset-frontend/src/hooks/apiResources/dashboards.ts)
- [superset-frontend/src/hooks/useUnsavedChangesPrompt/index.ts](superset-frontend/src/hooks/useUnsavedChangesPrompt/index.ts)
- [superset-frontend/src/hooks/useUnsavedChangesPrompt/useUnsavedChangesPrompt.test.tsx](superset-frontend/src/hooks/useUnsavedChangesPrompt/useUnsavedChangesPrompt.test.tsx)
- [superset-frontend/src/pages/Chart/Chart.test.tsx](superset-frontend/src/pages/Chart/Chart.test.tsx)
- [superset-frontend/src/pages/Chart/index.tsx](superset-frontend/src/pages/Chart/index.tsx)
- [superset-frontend/src/pages/ChartCreation/ChartCreation.test.tsx](superset-frontend/src/pages/ChartCreation/ChartCreation.test.tsx)
- [superset-frontend/src/pages/ChartCreation/index.tsx](superset-frontend/src/pages/ChartCreation/index.tsx)
- [superset-frontend/src/pages/ChartList/ChartList.cardview.test.tsx](superset-frontend/src/pages/ChartList/ChartList.cardview.test.tsx)
- [superset-frontend/src/pages/ChartList/ChartList.permissions.test.tsx](superset-frontend/src/pages/ChartList/ChartList.permissions.test.tsx)
- [superset-frontend/src/pages/ChartList/ChartList.test.tsx](superset-frontend/src/pages/ChartList/ChartList.test.tsx)
- [superset-frontend/src/pages/ChartList/ChartList.testHelpers.tsx](superset-frontend/src/pages/ChartList/ChartList.testHelpers.tsx)
- [superset-frontend/src/types/Dashboard.ts](superset-frontend/src/types/Dashboard.ts)
- [superset-frontend/src/utils/chartRegistry.test.ts](superset-frontend/src/utils/chartRegistry.test.ts)
- [superset-frontend/src/utils/urlUtils.test.ts](superset-frontend/src/utils/urlUtils.test.ts)
- [superset-frontend/src/utils/urlUtils.ts](superset-frontend/src/utils/urlUtils.ts)
- [superset/commands/chart/create.py](superset/commands/chart/create.py)
- [superset/commands/chart/update.py](superset/commands/chart/update.py)
- [superset/daos/datasource.py](superset/daos/datasource.py)
- [superset/datasource/api.py](superset/datasource/api.py)
- [superset/utils/date_parser.py](superset/utils/date_parser.py)
- [superset/versioning/api_helpers.py](superset/versioning/api_helpers.py)
- [superset/versioning/etag.py](superset/versioning/etag.py)
- [tests/integration_tests/datasource/api_tests.py](tests/integration_tests/datasource/api_tests.py)
- [tests/unit_tests/commands/chart/create_test.py](tests/unit_tests/commands/chart/create_test.py)
- [tests/unit_tests/commands/chart/update_test.py](tests/unit_tests/commands/chart/update_test.py)
- [tests/unit_tests/common/test_time_shifts.py](tests/unit_tests/common/test_time_shifts.py)
- [tests/unit_tests/datasource/dao_tests.py](tests/unit_tests/datasource/dao_tests.py)
- [tests/unit_tests/utils/date_parser_tests.py](tests/unit_tests/utils/date_parser_tests.py)

</details>



## Purpose and Scope

This document describes the Explore interface, Superset's primary user interface for creating and editing charts. The Explore view provides an interactive workspace where users select datasets, configure chart properties, preview visualizations, and save charts to dashboards.

For information about the underlying chart plugin architecture and data transformation pipeline, see [Chart Plugins and Visualization](#3.6). For details on the dashboard system where charts are displayed, see [Dashboard System](#3.3). For SQL-based data exploration, see [SQL Lab Interface](#3.5).

Sources: `[superset-frontend/src/explore/components/ControlPanelsContainer.tsx:101-116]()`, `[superset-frontend/src/explore/actions/hydrateExplore.ts:59-71]()`, `[superset-frontend/src/explore/components/ExploreViewContainer/index.tsx:1-25]()`

---

## Overview

The Explore interface is a React-based application that enables users to iteratively build visualizations. The state of the Explore view is managed via Redux, with initial data populated through the `hydrateExplore` action, which merges `form_data`, dataset metadata, and user permissions.

Key components include the `ControlPanelsContainer` for configuration, the `ExploreChartPanel` for visualization rendering, and the `DataTablesPane` for raw data and sample inspection.

Sources: `[superset-frontend/src/explore/components/ControlPanelsContainer.tsx:101-116]`, `[superset-frontend/src/explore/actions/hydrateExplore.ts:59-71]`, `[superset-frontend/src/explore/components/ExploreViewContainer/index.tsx:1-25]()`

---

## Architecture Overview

The Explore view follows a centralized state model. Redux holds the `explore` state (controls, form data, datasource) and `charts` state (query status, results).

### Explore Interface Map (Code Entity Bridge)
```mermaid
graph TB
    subgraph "Explore View Components"
        ExploreContainer["ExploreViewContainer (src/explore/components/ExploreViewContainer/index.tsx)"]
        ControlPanels["ControlPanelsContainer (src/explore/components/ControlPanelsContainer.tsx)"]
        SaveModalComp["SaveModal (src/explore/components/SaveModal.tsx)"]
        DatasourceModalComp["DatasourceModal (src/components/Datasource/DatasourceModal/index.tsx)"]
    end
    
    subgraph "Logic & State Management"
        Hydrate["hydrateExplore (src/explore/actions/hydrateExplore.ts)"]
        ExploreActions["exploreActions (src/explore/actions/exploreActions.ts)"]
    end
    
    subgraph "Backend Communication"
        SupersetClient["SupersetClient (@superset-ui/core)"]
        ExploreAPI["/api/v1/explore/"]
    end
    
    ExploreContainer --> ControlPanels
    ControlPanels --> ExploreActions
    ExploreActions --> SupersetClient
    SupersetClient --> ExploreAPI
    SaveModalComp --> SupersetClient
    DatasourceModalComp --> SupersetClient
```
Sources: `[superset-frontend/src/explore/components/ControlPanelsContainer.tsx:74-84]`, `[superset-frontend/src/explore/actions/hydrateExplore.ts:132-151]`, `[superset-frontend/src/explore/components/ExploreViewContainer/index.tsx:1-50]`, `[superset-frontend/src/explore/components/SaveModal.tsx:101-185]`, `[superset-frontend/src/components/Datasource/DatasourceModal/index.tsx:137-142]()`

---

## Chart Initialization and Hydration

When the Explore page loads, the `hydrateExplore` action creator populates the Redux store. This process handles URL parameters like `slice_id`, `dashboard_id`, and `form_data_key`.

### Initialization Sequence
1. **Hydration**: `hydrateExplore` calculates the initial `form_data` by falling back from the URL parameter to the saved slice or the dataset default `[superset-frontend/src/explore/actions/hydrateExplore.ts:76-95]()`.
2. **Control Generation**: `getControlsState` maps the `form_data` to a dynamic set of UI controls defined by the chart plugin's `controlPanel` configuration `[superset-frontend/src/explore/actions/hydrateExplore.ts:137-140]()`.
3. **Permission Check**: The system verifies the user's ability to add, download, or overwrite charts based on roles and editorship `[superset-frontend/src/explore/actions/hydrateExplore.ts:170-188]()`.
4. **Data Normalization**: Deprecated controls are migrated (e.g., matrixify flags) via `handleDeprecatedControls` to maintain consistency between legacy and modern control definitions `[superset-frontend/src/explore/actions/hydrateExplore.ts:126-130]()`.

Sources: `[superset-frontend/src/explore/actions/hydrateExplore.ts:59-166]`, `[superset-frontend/src/explore/types.ts:121-151]()`

---

## Control Panels and Configuration

The `ControlPanelsContainer` renders the sidebar where users configure the query and chart appearance `[superset-frontend/src/explore/components/ControlPanelsContainer.tsx:148-162]()`.

### Section and Tab Organization
Controls are logically grouped into tabs:
- **DATA**: Contains query-building controls like `metrics`, `groupby`, and `adhoc_filters`.
- **CUSTOMIZE**: Contains aesthetic controls like `color_scheme`, `show_legend`, or chart-specific formatting.
- **MATRIXIFY**: Available for compatible charts to enable small-multiples layouts `[superset-frontend/src/explore/components/ControlPanelsContainer.tsx:86-99]()`.

### Dynamic Rendering
The `getSectionsToRender` utility filters control sections based on the current `viz_type` and `datasource_type` `[superset-frontend/src/explore/components/ControlPanelsContainer.tsx:235-255]()`. If a datasource lacks a temporal column, the time-related sections are automatically collapsed `[superset-frontend/src/explore/components/ControlPanelsContainer.tsx:211-223]()`.

Sources: `[superset-frontend/src/explore/components/ControlPanelsContainer.tsx:101-255]`, `[superset-frontend/src/explore/controlUtils.ts:1-20]()`

---

## Adhoc Filters, Metrics, and Date Controls

### Adhoc Filters and Simple Tab Content
The adhoc filter system enables dynamic query filtering through UI components such as `AdhocFilterEditPopoverSimpleTabContent` `[superset-frontend/src/explore/components/controls/FilterControl/AdhocFilterEditPopoverSimpleTabContent/index.tsx:1-115]()`. It evaluates operators (e.g., `Operators.GreaterThan`, `Operators.In`, `Operators.LatestPartition`), validates temporal/numeric/boolean columns, and queries column values asynchronously via `SupersetClient` `[superset-frontend/src/explore/components/controls/FilterControl/AdhocFilterEditPopoverSimpleTabContent/index.tsx:45-115]()`.

### Date Filter Control
The date filter control (`DateFilterLabel`) provides human-readable time range selection, parsing expressions, and evaluating actual datetime intervals `[superset-frontend/src/explore/components/controls/DateFilterControl/DateFilterLabel.tsx:143-220]()`. 

On the backend, `superset/utils/date_parser.py` handles natural language date parsing, human timedelta normalization, and quarter rewriting `[superset/utils/date_parser.py:93-127]()`:
```python
def parse_human_datetime(human_readable: str) -> datetime:
    """Returns datetime.datetime from human readable strings"""
    x_periods = r"^\s*([0-9]+)\s+(second|minute|hour|day|week|month|quarter|year)s?\s*$"
    if re.search(x_periods, human_readable, re.IGNORECASE):
        raise TimeRangeAmbiguousError(human_readable)
    ...
```

Sources: `[superset-frontend/src/explore/components/controls/FilterControl/AdhocFilterEditPopoverSimpleTabContent/index.tsx:1-115]`, `[superset-frontend/src/explore/components/controls/DateFilterControl/DateFilterLabel.tsx:143-220]`, `[superset/utils/date_parser.py:93-127]()`

---

## Datasource Editor and Modal

The `DatasourceModal` and `DatasourceEditor` components allow users to inspect and edit dataset properties, columns, metrics, and security/access rules directly from Explore or list views `[superset-frontend/src/components/Datasource/DatasourceModal/index.tsx:94-166]`, `[superset-frontend/src/components/Datasource/components/DatasourceEditor/DatasourceEditor.tsx:1-205]()`.

### Key Operations
- **Fetching Datasource Snapshot**: Fetches fresh dataset configuration via `/api/v1/dataset/${datasource.id}` `[superset-frontend/src/components/Datasource/DatasourceModal/index.tsx:137-142]()`.
- **Payload Construction**: Prepares table definitions, schemas, SQL statements, column normalization settings, and certification metadata `[superset-frontend/src/components/Datasource/DatasourceModal/index.tsx:169-191]()`.

Sources: `[superset-frontend/src/components/Datasource/DatasourceModal/index.tsx:94-191]`, `[superset-frontend/src/components/Datasource/components/DatasourceEditor/DatasourceEditor.tsx:1-205]()`

---

## Data Preview and Tables

The bottom section of the Explore view provides transparency into the data being used for the visualization.

### DataTablesPane
The `DataTablesPane` offers three views:
1. **Results**: Shows the data returned by the current query, reusing `queriesResponse` to avoid duplicate backend requests `[superset-frontend/src/explore/components/DataTablesPane/components/useResultsPane.tsx:110-116]()`.
2. **Samples**: Displays a raw sample of the underlying dataset (typically first 1000 rows) `[superset-frontend/src/explore/components/DataTablesPane/components/SamplesPane.tsx:1-20]()`.
3. **View Query**: Shows the generated SQL that Superset sends to the database.

### Drill to Detail & Drill By
- **Drill Detail**: Allows users to view raw records for a specific point in a visualization with pagination and cell formatters `[superset-frontend/src/components/Chart/DrillDetail/DrillDetailPane.tsx:41-50]()`.
- **Drill By**: Facilitates drilling down into data by a selected column by adding new `groupby` clauses and filters `[superset-frontend/src/components/Chart/DrillBy/DrillByModal.tsx:169-184]()`.

Sources: `[superset-frontend/src/explore/components/DataTablesPane/components/useResultsPane.tsx:58-79]`, `[superset-frontend/src/components/Chart/DrillDetail/DrillDetailPane.tsx:86-102]`, `[superset-frontend/src/components/Chart/DrillBy/DrillByModal.tsx:169-184]()`

---

## Save and Persistence Workflow

Persistence is handled by `SaveModal` and backend dataset/chart APIs `[superset-frontend/src/explore/components/SaveModal.tsx:79-186]()`.

### Saving Logic
- **Redirect Params**: `createRedirectParams` formats URL search parameters when saving charts `[superset-frontend/src/explore/components/SaveModal.tsx:79-89]()`.
- **Dashboard Integration**: `addChartToDashboard` modifies target dashboard `position_json`, locating or creating a valid row layout `[superset-frontend/src/explore/components/SaveModal.tsx:95-186]()`.

### Save and Persistence Architecture
```mermaid
graph LR
    subgraph "Frontend Components"
        SM["SaveModal (src/explore/components/SaveModal.tsx)"]
        ACT["addChartToDashboard()"]
    end
    
    subgraph "Backend REST API"
        ChartPost["/api/v1/chart/"]
        DashboardPut["/api/v1/dashboard/:id"]
    end
    
    SM -- "Save / Save As" --> ChartPost
    ACT -- "Update Layout" --> DashboardPut
```
Sources: `[superset-frontend/src/explore/components/SaveModal.tsx:79-186]()`

---

## Chart Creation Flow

The `ChartCreation` component (`src/pages/ChartCreation/index.tsx`) guides users through selecting a dataset and visualization type to initiate the Explore view `[superset-frontend/src/pages/ChartCreation/index.tsx:19-75]()`.

### Steps for Chart Creation
1. **Select Dataset**: Users choose a dataset from an `AsyncSelect` component `[superset-frontend/src/pages/ChartCreation/index.tsx:58-70]()`.
2. **Choose Visualization Type**: A `VizTypeGallery` displays available chart types while enforcing deny lists `[superset-frontend/src/pages/ChartCreation/index.tsx:36-77]()`.
3. **Go to Explore**: Redirects to the Explore page with `viz_type` and `datasource` parameters.

Sources: `[superset-frontend/src/pages/ChartCreation/index.tsx:1-75]()`

---

# Page: List Views, Home, and CRUD Pages

# List Views, Home, and CRUD Pages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developer_docs/guidelines/design-guidelines.md](docs/developer_docs/guidelines/design-guidelines.md)
- [docs/docs/using-superset/recently-archived.mdx](docs/docs/using-superset/recently-archived.mdx)
- [superset-frontend/packages/superset-ui-core/src/components/Badge/index.tsx](superset-frontend/packages/superset-ui-core/src/components/Badge/index.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/Collapse/CollapseLabelInModal.tsx](superset-frontend/packages/superset-ui-core/src/components/Collapse/CollapseLabelInModal.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/DeleteModal/DeleteModal.test.tsx](superset-frontend/packages/superset-ui-core/src/components/DeleteModal/DeleteModal.test.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/DeleteModal/types.ts](superset-frontend/packages/superset-ui-core/src/components/DeleteModal/types.ts)
- [superset-frontend/packages/superset-ui-core/src/components/DropdownButton/index.tsx](superset-frontend/packages/superset-ui-core/src/components/DropdownButton/index.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/DropdownContainer/types.ts](superset-frontend/packages/superset-ui-core/src/components/DropdownContainer/types.ts)
- [superset-frontend/packages/superset-ui-core/src/components/Form/LabeledErrorBoundInput.tsx](superset-frontend/packages/superset-ui-core/src/components/Form/LabeledErrorBoundInput.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/Form/types.ts](superset-frontend/packages/superset-ui-core/src/components/Form/types.ts)
- [superset-frontend/packages/superset-ui-core/src/components/Icons/AsyncIcon.tsx](superset-frontend/packages/superset-ui-core/src/components/Icons/AsyncIcon.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/Icons/BaseIcon.tsx](superset-frontend/packages/superset-ui-core/src/components/Icons/BaseIcon.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/ListViewCard/index.tsx](superset-frontend/packages/superset-ui-core/src/components/ListViewCard/index.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/Menu/index.tsx](superset-frontend/packages/superset-ui-core/src/components/Menu/index.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/ProgressBar/ProgressBar.test.tsx](superset-frontend/packages/superset-ui-core/src/components/ProgressBar/ProgressBar.test.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/ProgressBar/index.tsx](superset-frontend/packages/superset-ui-core/src/components/ProgressBar/index.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/Table/index.tsx](superset-frontend/packages/superset-ui-core/src/components/Table/index.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/TableCollection/TableCollection.test.tsx](superset-frontend/packages/superset-ui-core/src/components/TableCollection/TableCollection.test.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/TableCollection/index.tsx](superset-frontend/packages/superset-ui-core/src/components/TableCollection/index.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/TableCollection/utils.tsx](superset-frontend/packages/superset-ui-core/src/components/TableCollection/utils.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/antdDomContract.test.tsx](superset-frontend/packages/superset-ui-core/src/components/antdDomContract.test.tsx)
- [superset-frontend/packages/superset-ui-core/src/ui-overrides/ExtensionsRegistry.ts](superset-frontend/packages/superset-ui-core/src/ui-overrides/ExtensionsRegistry.ts)
- [superset-frontend/packages/superset-ui-core/src/ui-overrides/index.tsx](superset-frontend/packages/superset-ui-core/src/ui-overrides/index.tsx)
- [superset-frontend/packages/superset-ui-core/test/components/Icons/AsyncIcon.integration.test.tsx](superset-frontend/packages/superset-ui-core/test/components/Icons/AsyncIcon.integration.test.tsx)
- [superset-frontend/playwright/components/ListView/BulkSelect.ts](superset-frontend/playwright/components/ListView/BulkSelect.ts)
- [superset-frontend/playwright/components/ListView/index.ts](superset-frontend/playwright/components/ListView/index.ts)
- [superset-frontend/playwright/components/modals/DeleteConfirmationModal.ts](superset-frontend/playwright/components/modals/DeleteConfirmationModal.ts)
- [superset-frontend/playwright/pages/ChartListPage.ts](superset-frontend/playwright/pages/ChartListPage.ts)
- [superset-frontend/playwright/pages/DashboardListPage.ts](superset-frontend/playwright/pages/DashboardListPage.ts)
- [superset-frontend/playwright/pages/DatasetListPage.ts](superset-frontend/playwright/pages/DatasetListPage.ts)
- [superset-frontend/playwright/pages/EmbeddedPage.ts](superset-frontend/playwright/pages/EmbeddedPage.ts)
- [superset-frontend/playwright/tests/chart/chart-list.spec.ts](superset-frontend/playwright/tests/chart/chart-list.spec.ts)
- [superset-frontend/playwright/tests/dashboard/dashboard-list.spec.ts](superset-frontend/playwright/tests/dashboard/dashboard-list.spec.ts)
- [superset-frontend/playwright/tests/dataset/create-dataset.spec.ts](superset-frontend/playwright/tests/dataset/create-dataset.spec.ts)
- [superset-frontend/playwright/tests/dataset/dataset-list.spec.ts](superset-frontend/playwright/tests/dataset/dataset-list.spec.ts)
- [superset-frontend/playwright/utils/constants.ts](superset-frontend/playwright/utils/constants.ts)
- [superset-frontend/spec/helpers/reducerIndex.ts](superset-frontend/spec/helpers/reducerIndex.ts)
- [superset-frontend/spec/helpers/shim.tsx](superset-frontend/spec/helpers/shim.tsx)
- [superset-frontend/src/SqlLab/components/SqlEditorLeftBar/SqlEditorLeftBar.test.tsx](superset-frontend/src/SqlLab/components/SqlEditorLeftBar/SqlEditorLeftBar.test.tsx)
- [superset-frontend/src/components/DatabaseSelector/DatabaseSelector.test.tsx](superset-frontend/src/components/DatabaseSelector/DatabaseSelector.test.tsx)
- [superset-frontend/src/components/DatabaseSelector/index.tsx](superset-frontend/src/components/DatabaseSelector/index.tsx)
- [superset-frontend/src/components/DatabaseSelector/types.ts](superset-frontend/src/components/DatabaseSelector/types.ts)
- [superset-frontend/src/components/GenericLink/index.tsx](superset-frontend/src/components/GenericLink/index.tsx)
- [superset-frontend/src/components/ListView/Filters/Search.test.tsx](superset-frontend/src/components/ListView/Filters/Search.test.tsx)
- [superset-frontend/src/components/ListView/Filters/Search.tsx](superset-frontend/src/components/ListView/Filters/Search.tsx)
- [superset-frontend/src/components/ListView/Filters/index.test.tsx](superset-frontend/src/components/ListView/Filters/index.test.tsx)
- [superset-frontend/src/components/ListView/Filters/index.tsx](superset-frontend/src/components/ListView/Filters/index.tsx)
- [superset-frontend/src/components/ListView/ListView.test.tsx](superset-frontend/src/components/ListView/ListView.test.tsx)
- [superset-frontend/src/components/ListView/ListView.tsx](superset-frontend/src/components/ListView/ListView.tsx)
- [superset-frontend/src/components/ListView/types.ts](superset-frontend/src/components/ListView/types.ts)
- [superset-frontend/src/components/ListView/utils.ts](superset-frontend/src/components/ListView/utils.ts)
- [superset-frontend/src/components/TableSelector/TableSelector.test.tsx](superset-frontend/src/components/TableSelector/TableSelector.test.tsx)
- [superset-frontend/src/components/TableSelector/index.tsx](superset-frontend/src/components/TableSelector/index.tsx)
- [superset-frontend/src/components/index.ts](superset-frontend/src/components/index.ts)
- [superset-frontend/src/features/alerts/AlertReportModal.test.tsx](superset-frontend/src/features/alerts/AlertReportModal.test.tsx)
- [superset-frontend/src/features/alerts/AlertReportModal.tsx](superset-frontend/src/features/alerts/AlertReportModal.tsx)
- [superset-frontend/src/features/alerts/components/NotificationMethod.test.tsx](superset-frontend/src/features/alerts/components/NotificationMethod.test.tsx)
- [superset-frontend/src/features/alerts/components/NotificationMethod.tsx](superset-frontend/src/features/alerts/components/NotificationMethod.tsx)
- [superset-frontend/src/features/alerts/components/NotificationMethodEmailRecipients.test.tsx](superset-frontend/src/features/alerts/components/NotificationMethodEmailRecipients.test.tsx)
- [superset-frontend/src/features/alerts/components/RecipientIcon.test.tsx](superset-frontend/src/features/alerts/components/RecipientIcon.test.tsx)
- [superset-frontend/src/features/alerts/types.ts](superset-frontend/src/features/alerts/types.ts)
- [superset-frontend/src/features/charts/ChartCard.test.tsx](superset-frontend/src/features/charts/ChartCard.test.tsx)
- [superset-frontend/src/features/charts/ChartCard.tsx](superset-frontend/src/features/charts/ChartCard.tsx)
- [superset-frontend/src/features/dashboards/DashboardCard.test.tsx](superset-frontend/src/features/dashboards/DashboardCard.test.tsx)
- [superset-frontend/src/features/dashboards/DashboardCard.tsx](superset-frontend/src/features/dashboards/DashboardCard.tsx)
- [superset-frontend/src/features/databases/DatabaseModal/DatabaseConnectionForm/CommonParameters.tsx](superset-frontend/src/features/databases/DatabaseModal/DatabaseConnectionForm/CommonParameters.tsx)
- [superset-frontend/src/features/databases/DatabaseModal/DatabaseConnectionForm/DatabaseConnectionForm.test.tsx](superset-frontend/src/features/databases/DatabaseModal/DatabaseConnectionForm/DatabaseConnectionForm.test.tsx)
- [superset-frontend/src/features/databases/DatabaseModal/DatabaseConnectionForm/EncryptedField.test.tsx](superset-frontend/src/features/databases/DatabaseModal/DatabaseConnectionForm/EncryptedField.test.tsx)
- [superset-frontend/src/features/databases/DatabaseModal/DatabaseConnectionForm/EncryptedField.tsx](superset-frontend/src/features/databases/DatabaseModal/DatabaseConnectionForm/EncryptedField.tsx)
- [superset-frontend/src/features/databases/DatabaseModal/DatabaseConnectionForm/OAuth2ClientField.test.tsx](superset-frontend/src/features/databases/DatabaseModal/DatabaseConnectionForm/OAuth2ClientField.test.tsx)
- [superset-frontend/src/features/databases/DatabaseModal/DatabaseConnectionForm/OAuth2ClientField.tsx](superset-frontend/src/features/databases/DatabaseModal/DatabaseConnectionForm/OAuth2ClientField.tsx)
- [superset-frontend/src/features/databases/DatabaseModal/DatabaseConnectionForm/TableCatalog.test.tsx](superset-frontend/src/features/databases/DatabaseModal/DatabaseConnectionForm/TableCatalog.test.tsx)
- [superset-frontend/src/features/databases/DatabaseModal/DatabaseConnectionForm/TableCatalog.tsx](superset-frontend/src/features/databases/DatabaseModal/DatabaseConnectionForm/TableCatalog.tsx)
- [superset-frontend/src/features/databases/DatabaseModal/DatabaseConnectionForm/ValidatedInputField.tsx](superset-frontend/src/features/databases/DatabaseModal/DatabaseConnectionForm/ValidatedInputField.tsx)
- [superset-frontend/src/features/databases/DatabaseModal/DatabaseConnectionForm/constants.ts](superset-frontend/src/features/databases/DatabaseModal/DatabaseConnectionForm/constants.ts)
- [superset-frontend/src/features/databases/DatabaseModal/DatabaseConnectionForm/index.tsx](superset-frontend/src/features/databases/DatabaseModal/DatabaseConnectionForm/index.tsx)
- [superset-frontend/src/features/databases/DatabaseModal/ExtraOptions.test.tsx](superset-frontend/src/features/databases/DatabaseModal/ExtraOptions.test.tsx)
- [superset-frontend/src/features/databases/DatabaseModal/ExtraOptions.tsx](superset-frontend/src/features/databases/DatabaseModal/ExtraOptions.tsx)
- [superset-frontend/src/features/databases/DatabaseModal/SSHTunnelForm.tsx](superset-frontend/src/features/databases/DatabaseModal/SSHTunnelForm.tsx)
- [superset-frontend/src/features/databases/DatabaseModal/SqlAlchemyForm.tsx](superset-frontend/src/features/databases/DatabaseModal/SqlAlchemyForm.tsx)
- [superset-frontend/src/features/databases/DatabaseModal/index.test.tsx](superset-frontend/src/features/databases/DatabaseModal/index.test.tsx)
- [superset-frontend/src/features/databases/DatabaseModal/index.tsx](superset-frontend/src/features/databases/DatabaseModal/index.tsx)
- [superset-frontend/src/features/databases/DatabaseModal/styles.ts](superset-frontend/src/features/databases/DatabaseModal/styles.ts)
- [superset-frontend/src/features/databases/types.ts](superset-frontend/src/features/databases/types.ts)
- [superset-frontend/src/features/datasets/AddDataset/LeftPanel/LeftPanel.test.tsx](superset-frontend/src/features/datasets/AddDataset/LeftPanel/LeftPanel.test.tsx)
- [superset-frontend/src/features/home/ActivityTable.test.tsx](superset-frontend/src/features/home/ActivityTable.test.tsx)
- [superset-frontend/src/features/home/ChartTable.test.tsx](superset-frontend/src/features/home/ChartTable.test.tsx)
- [superset-frontend/src/features/home/ChartTable.tsx](superset-frontend/src/features/home/ChartTable.tsx)
- [superset-frontend/src/features/home/DashboardTable.test.tsx](superset-frontend/src/features/home/DashboardTable.test.tsx)
- [superset-frontend/src/features/home/DashboardTable.tsx](superset-frontend/src/features/home/DashboardTable.tsx)
- [superset-frontend/src/features/home/EmptyState.tsx](superset-frontend/src/features/home/EmptyState.tsx)
- [superset-frontend/src/features/home/LanguagePicker.stories.tsx](superset-frontend/src/features/home/LanguagePicker.stories.tsx)
- [superset-frontend/src/features/home/LanguagePicker.test.tsx](superset-frontend/src/features/home/LanguagePicker.test.tsx)
- [superset-frontend/src/features/home/LanguagePicker.tsx](superset-frontend/src/features/home/LanguagePicker.tsx)
- [superset-frontend/src/features/home/Menu.test.tsx](superset-frontend/src/features/home/Menu.test.tsx)
- [superset-frontend/src/features/home/Menu.tsx](superset-frontend/src/features/home/Menu.tsx)
- [superset-frontend/src/features/home/RightMenu.test.tsx](superset-frontend/src/features/home/RightMenu.test.tsx)
- [superset-frontend/src/features/home/RightMenu.tsx](superset-frontend/src/features/home/RightMenu.tsx)
- [superset-frontend/src/features/home/SavedQueries.test.tsx](superset-frontend/src/features/home/SavedQueries.test.tsx)
- [superset-frontend/src/features/home/SavedQueries.tsx](superset-frontend/src/features/home/SavedQueries.tsx)
- [superset-frontend/src/features/home/SubMenu.tsx](superset-frontend/src/features/home/SubMenu.tsx)
- [superset-frontend/src/features/home/commonMenuData.ts](superset-frontend/src/features/home/commonMenuData.ts)
- [superset-frontend/src/features/tags/BulkTagModal.test.tsx](superset-frontend/src/features/tags/BulkTagModal.test.tsx)
- [superset-frontend/src/features/tags/tags.ts](superset-frontend/src/features/tags/tags.ts)
- [superset-frontend/src/hooks/apiResources/catalogs.ts](superset-frontend/src/hooks/apiResources/catalogs.ts)
- [superset-frontend/src/hooks/apiResources/schemas.test.ts](superset-frontend/src/hooks/apiResources/schemas.test.ts)
- [superset-frontend/src/hooks/apiResources/schemas.ts](superset-frontend/src/hooks/apiResources/schemas.ts)
- [superset-frontend/src/hooks/apiResources/tables.test.ts](superset-frontend/src/hooks/apiResources/tables.test.ts)
- [superset-frontend/src/hooks/apiResources/tables.ts](superset-frontend/src/hooks/apiResources/tables.ts)
- [superset-frontend/src/hooks/useThemeMenuItems.test.tsx](superset-frontend/src/hooks/useThemeMenuItems.test.tsx)
- [superset-frontend/src/hooks/useThemeMenuItems.tsx](superset-frontend/src/hooks/useThemeMenuItems.tsx)
- [superset-frontend/src/pages/ArchivedList/ArchivedList.test.tsx](superset-frontend/src/pages/ArchivedList/ArchivedList.test.tsx)
- [superset-frontend/src/pages/ArchivedList/index.tsx](superset-frontend/src/pages/ArchivedList/index.tsx)
- [superset-frontend/src/pages/ArchivedList/types.ts](superset-frontend/src/pages/ArchivedList/types.ts)
- [superset-frontend/src/pages/ChartList/ChartList.listview.test.tsx](superset-frontend/src/pages/ChartList/ChartList.listview.test.tsx)
- [superset-frontend/src/pages/ChartList/index.tsx](superset-frontend/src/pages/ChartList/index.tsx)
- [superset-frontend/src/pages/DashboardList/DashboardList.behavior.test.tsx](superset-frontend/src/pages/DashboardList/DashboardList.behavior.test.tsx)
- [superset-frontend/src/pages/DashboardList/DashboardList.cardview.test.tsx](superset-frontend/src/pages/DashboardList/DashboardList.cardview.test.tsx)
- [superset-frontend/src/pages/DashboardList/DashboardList.listview.test.tsx](superset-frontend/src/pages/DashboardList/DashboardList.listview.test.tsx)
- [superset-frontend/src/pages/DashboardList/DashboardList.permissions.test.tsx](superset-frontend/src/pages/DashboardList/DashboardList.permissions.test.tsx)
- [superset-frontend/src/pages/DashboardList/DashboardList.test.tsx](superset-frontend/src/pages/DashboardList/DashboardList.test.tsx)
- [superset-frontend/src/pages/DashboardList/DashboardList.testHelpers.tsx](superset-frontend/src/pages/DashboardList/DashboardList.testHelpers.tsx)
- [superset-frontend/src/pages/DashboardList/index.tsx](superset-frontend/src/pages/DashboardList/index.tsx)
- [superset-frontend/src/pages/DatabaseList/DatabaseList.semanticLayerDelete.test.tsx](superset-frontend/src/pages/DatabaseList/DatabaseList.semanticLayerDelete.test.tsx)
- [superset-frontend/src/pages/DatabaseList/index.tsx](superset-frontend/src/pages/DatabaseList/index.tsx)
- [superset-frontend/src/pages/DatasetList/index.tsx](superset-frontend/src/pages/DatasetList/index.tsx)
- [superset-frontend/src/pages/SavedQueryList/index.tsx](superset-frontend/src/pages/SavedQueryList/index.tsx)
- [superset-frontend/src/pages/Tags/Tags.test.tsx](superset-frontend/src/pages/Tags/Tags.test.tsx)
- [superset-frontend/src/pages/Tags/index.tsx](superset-frontend/src/pages/Tags/index.tsx)
- [superset-frontend/src/utils/common.test.tsx](superset-frontend/src/utils/common.test.tsx)
- [superset-frontend/src/views/CRUD/hooks.test.tsx](superset-frontend/src/views/CRUD/hooks.test.tsx)
- [superset-frontend/src/views/CRUD/hooks.ts](superset-frontend/src/views/CRUD/hooks.ts)
- [superset-frontend/src/views/CRUD/types.ts](superset-frontend/src/views/CRUD/types.ts)
- [superset-frontend/src/views/CRUD/utils.test.tsx](superset-frontend/src/views/CRUD/utils.test.tsx)
- [superset-frontend/src/views/CRUD/utils.tsx](superset-frontend/src/views/CRUD/utils.tsx)
- [superset-frontend/src/views/store.ts](superset-frontend/src/views/store.ts)
- [superset/commands/chart/delete.py](superset/commands/chart/delete.py)
- [superset/commands/database/test_connection.py](superset/commands/database/test_connection.py)
- [superset/commands/database/validate.py](superset/commands/database/validate.py)
- [superset/commands/purge.py](superset/commands/purge.py)
- [superset/daos/tag.py](superset/daos/tag.py)
- [superset/mcp_service/dashboard/tool/get_dashboard_datasets.py](superset/mcp_service/dashboard/tool/get_dashboard_datasets.py)
- [superset/reports/models.py](superset/reports/models.py)
- [superset/tags/api.py](superset/tags/api.py)
- [superset/tags/models.py](superset/tags/models.py)
- [superset/tags/schemas.py](superset/tags/schemas.py)
- [tests/integration_tests/charts/soft_delete_tests.py](tests/integration_tests/charts/soft_delete_tests.py)
- [tests/integration_tests/tags/api_tests.py](tests/integration_tests/tags/api_tests.py)
- [tests/integration_tests/tags/commands_tests.py](tests/integration_tests/tags/commands_tests.py)
- [tests/integration_tests/tags/dao_tests.py](tests/integration_tests/tags/dao_tests.py)
- [tests/integration_tests/tags/mysql_compatibility_test.py](tests/integration_tests/tags/mysql_compatibility_test.py)
- [tests/unit_tests/commands/chart/delete_message_test.py](tests/unit_tests/commands/chart/delete_message_test.py)
- [tests/unit_tests/commands/databases/validate_test.py](tests/unit_tests/commands/databases/validate_test.py)
- [tests/unit_tests/dao/tag_test.py](tests/unit_tests/dao/tag_test.py)
- [tests/unit_tests/mcp_service/dashboard/tool/test_get_dashboard_datasets.py](tests/unit_tests/mcp_service/dashboard/tool/test_get_dashboard_datasets.py)
- [tests/unit_tests/reports/model_test.py](tests/unit_tests/reports/model_test.py)
- [tests/unit_tests/security/test_embedded_guest_chart_access.py](tests/unit_tests/security/test_embedded_guest_chart_access.py)
- [tests/unit_tests/tags/commands/create_test.py](tests/unit_tests/tags/commands/create_test.py)
- [tests/unit_tests/tags/commands/update_test.py](tests/unit_tests/tags/commands/update_test.py)
- [tests/unit_tests/tags/models_test.py](tests/unit_tests/tags/models_test.py)
- [tests/unit_tests/tasks/test_deletion_retention.py](tests/unit_tests/tasks/test_deletion_retention.py)

</details>



This page documents Superset's frontend CRUD architecture, the generic `ListView` component engine, specific list view implementations (Charts, Dashboards, Datasets, Databases, Saved Queries, Tags, and Archived entities), the application home page, top-level navigation menus, and the shared hooks and utilities that power resource management.

---

## 1. CRUD Architecture, Hooks, and Utilities

Superset standardizes resource management across models through a set of React custom hooks and utility functions located in `superset-frontend/src/views/CRUD/`. These hook into Superset's REST APIs (typically Flask-AppBuilder model view endpoints under `/api/v1/`).

### Key Hooks

*   **`useListViewResource`**: Manages collection state, pagination, sorting, bulk selection, search filtering, and deletion for list view pages.
*   **`useSingleViewResource`**: Handles fetching, creating, updating, and deleting individual resource records for modal-driven or form-driven views.
*   **`useFavoriteStatus`**: Manages favorite/bookmark toggling for entities like charts and dashboards via Superset's favorite REST endpoints.

```typescript
// Example hook usage signature in list views
const {
  state: { loading, resourceCount, resourceCollection, bulkSelectEnabled },
  hasPerm,
  fetchData,
  toggleBulkSelect,
  refreshData,
} = useListViewResource<SavedQueryObject>(
  'saved_query',
  t('Saved queries'),
  addDangerToast,
);
```
*(Sources: `superset-frontend/src/pages/SavedQueryList/index.tsx:121-136`)*

### Utilities and Error Handlers

*   **`createErrorHandler`**: Standardizes error toast notifications from API responses.
*   **`createFetchRelated` / `createFetchEditors` / `createFetchViewers`**: Generates asynchronous lookup functions for dropdown filters, relating resource IDs to user and metadata objects [superset-frontend/src/pages/ChartList/index.tsx:34-39]().
*   **Rison Encoding**: Query parameters sent to backend list views are encoded using `rison` to serialize complex filter arrays, sorting specs, and pagination metadata safely into URI query strings [superset-frontend/src/pages/ChartList/index.tsx:30]().

```mermaid
graph TD
  A["ListView Component"] -->|Calls fetchData| B["useListViewResource Hook"]
  B -->|Encodes params via rison| C["SupersetClient GET /api/v1/{resource}"]
  C -->|JSON Response| B
  B -->|Updates resourceCollection| A
  
  sub5["CRUD Utilities"]
  B -.->|Error Handling| D["createErrorHandler"]
  B -.->|Related Lookups| E["createFetchRelated"]
```
**Figure 3.8.1:** *CRUD Data Flow and Hook Integration.*
*(Sources: `superset-frontend/src/pages/ChartList/index.tsx:30-39`, `superset-frontend/src/pages/SavedQueryList/index.tsx:121-136`)*

---

## 2. The Shared `ListView` Component Engine

The core `ListView` component (`superset-frontend/src/components/ListView/ListView.tsx`) provides a unified shell for all tabular and card-based resource lists.

### Sub-Components and Architecture

*   **`TableCollection`**: Renders a react-table-powered grid with sortable columns, custom cell renderers, and row-selection checkboxes.
*   **`CardCollection`**: Renders grid-based card views (e.g., `ChartCard`, `DashboardCard`) as an alternative to tabular lists.
*   **`FilterControls`**: Dynamic filter inputs supporting operators like `ct` (contains), `eq` (equals), and `rel_m_m`.
*   **`BulkSelectWrapper`**: An Ant Design `Alert` banner that activates when `bulkSelectEnabled` is true, supporting bulk actions such as tagging or deleting multiple rows.

```mermaid
graph TD
  A["ListView.tsx"] -->|ViewMode = Table| B["TableCollection"]
  A -->|ViewMode = Card| C["CardCollection"]
  A --> D["FilterControls"]
  A --> E["BulkSelectWrapper"]
  A --> F["Pagination & Row Count Container"]
```
**Figure 3.8.2:** *`ListView` Component Hierarchy.*
*(Sources: `superset-frontend/src/components/ListView/ListView.tsx:31-53`)*

---

## 3. Key List View Implementations

Each resource type implements a specific list view wrapper providing columns, filters, export handling, and import modals.

### Chart List (`ChartList`)
*   **File**: `superset-frontend/src/pages/ChartList/index.tsx`
*   **Features**: Displays slice name, visualization type, dataset label, tags, changed-by user, and favorite stars. Handles chart deletion checks against dependent alerts and reports via `ChartArchiveDescription` [superset-frontend/src/pages/ChartList/index.tsx:121-187]().

### Dashboard List (`DashboardList`)
*   **File**: `superset-frontend/src/pages/DashboardList/index.tsx`
*   **Features**: Manages dashboard titles, publication status (`published`), certification badges (`CertifiedBadge`), thumbnails, and editors. Includes redirect handling and bulk actions [superset-frontend/src/pages/DashboardList/index.tsx:112-180]().

### Saved Query List (`SavedQueryList`)
*   **File**: `superset-frontend/src/pages/SavedQueryList/index.tsx`
*   **Features**: Displays saved SQL queries, execution database, schema, and query descriptions. Integrates `SavedQueryPreviewModal` for quick SQL inspection and import/export workflows [superset-frontend/src/pages/SavedQueryList/index.tsx:66-145]().

---

## 4. Home Page, Navigation, and Menus

The main application shell is governed by top-level navigation components that render the brand logo, primary navigation links, global search, and user settings.

### Menu Architecture

*   **`Menu`**: The primary navigation header container (`superset-frontend/src/features/home/Menu.tsx`). It parses bootstrap menu payloads (`MenuData`), handles responsive layout breakpoints via Ant Design grid utilities, and manages frontend vs. external route rendering (`GenericLink`).
*   **`RightMenu`**: Manages the right-hand side of the navbar (`superset-frontend/src/features/home/RightMenu.tsx`), including:
    *   Database connection modals (`DatabaseModal`) [superset-frontend/src/features/home/RightMenu.tsx:73]().
    *   Data upload drawers (`UploadDataModal`) [superset-frontend/src/features/home/RightMenu.tsx:74]().
    *   Theme toggling (`useThemeContext`) [superset-frontend/src/features/home/RightMenu.tsx:76]().
    *   Permission checks via `findPermission` and `isUserAdmin` [superset-frontend/src/features/home/RightMenu.tsx:65-185]().

```mermaid
graph TD
  A["Menu.tsx (Header Shell)"] -->|Renders Brand & Links| B["StyledMainNav"]
  A --> C["RightMenu.tsx"]
  C -->|Permission Check| D["findPermission / isUserAdmin"]
  C -->|Triggers Modals| E["DatabaseModal / UploadDataModal"]
  C -->|Theme Context| F["useThemeContext"]
```
**Figure 3.8.3:** *Navigation and Menu Component Architecture.*
*(Sources: `superset-frontend/src/features/home/Menu.tsx:203-215`, `superset-frontend/src/features/home/RightMenu.tsx:123-185`)*

---

## Sources
- `superset-frontend/src/pages/ChartList/index.tsx`
- `superset-frontend/src/pages/DashboardList/index.tsx`
- `superset-frontend/src/pages/SavedQueryList/index.tsx`
- `superset-frontend/src/components/ListView/ListView.tsx`
- `superset-frontend/src/features/home/Menu.tsx`
- `superset-frontend/src/features/home/RightMenu.tsx`

---

# Page: Backend Systems

# Backend Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [RESOURCES/STANDARD_ROLES.md](RESOURCES/STANDARD_ROLES.md)
- [UPDATING.md](UPDATING.md)
- [docs/static/feature-flags.json](docs/static/feature-flags.json)
- [superset-frontend/packages/superset-ui-core/src/utils/featureFlags.ts](superset-frontend/packages/superset-ui-core/src/utils/featureFlags.ts)
- [superset-frontend/src/views/routes.tsx](superset-frontend/src/views/routes.tsx)
- [superset/charts/api.py](superset/charts/api.py)
- [superset/commands/dataset/exceptions.py](superset/commands/dataset/exceptions.py)
- [superset/commands/dataset/update.py](superset/commands/dataset/update.py)
- [superset/config.py](superset/config.py)
- [superset/daos/chart.py](superset/daos/chart.py)
- [superset/daos/dashboard.py](superset/daos/dashboard.py)
- [superset/daos/dataset.py](superset/daos/dataset.py)
- [superset/daos/report.py](superset/daos/report.py)
- [superset/dashboards/api.py](superset/dashboards/api.py)
- [superset/dashboards/schemas.py](superset/dashboards/schemas.py)
- [superset/datasets/api.py](superset/datasets/api.py)
- [superset/datasets/schemas.py](superset/datasets/schemas.py)
- [superset/initialization/__init__.py](superset/initialization/__init__.py)
- [superset/migrations/versions/2026-09-03_00-00_b3e9c1a75d24_retire_semantic_layer_views_connections_pvms.py](superset/migrations/versions/2026-09-03_00-00_b3e9c1a75d24_retire_semantic_layer_views_connections_pvms.py)
- [superset/models/dashboard.py](superset/models/dashboard.py)
- [superset/models/slice.py](superset/models/slice.py)
- [superset/queries/saved_queries/api.py](superset/queries/saved_queries/api.py)
- [superset/queries/saved_queries/filters.py](superset/queries/saved_queries/filters.py)
- [superset/security/manager.py](superset/security/manager.py)
- [superset/tasks/thumbnails.py](superset/tasks/thumbnails.py)
- [superset/views/base.py](superset/views/base.py)
- [superset/views/core.py](superset/views/core.py)
- [tests/integration_tests/charts/api_tests.py](tests/integration_tests/charts/api_tests.py)
- [tests/integration_tests/core_tests.py](tests/integration_tests/core_tests.py)
- [tests/integration_tests/dashboards/api_tests.py](tests/integration_tests/dashboards/api_tests.py)
- [tests/integration_tests/datasets/api_tests.py](tests/integration_tests/datasets/api_tests.py)
- [tests/integration_tests/queries/saved_queries/api_tests.py](tests/integration_tests/queries/saved_queries/api_tests.py)
- [tests/integration_tests/queries/saved_queries/commands_tests.py](tests/integration_tests/queries/saved_queries/commands_tests.py)
- [tests/integration_tests/security/guest_token_security_tests.py](tests/integration_tests/security/guest_token_security_tests.py)
- [tests/integration_tests/security_tests.py](tests/integration_tests/security_tests.py)
- [tests/integration_tests/superset_test_config.py](tests/integration_tests/superset_test_config.py)
- [tests/integration_tests/superset_test_config_thumbnails.py](tests/integration_tests/superset_test_config_thumbnails.py)
- [tests/unit_tests/commands/dataset/update_test.py](tests/unit_tests/commands/dataset/update_test.py)
- [tests/unit_tests/dao/dashboard_test.py](tests/unit_tests/dao/dashboard_test.py)
- [tests/unit_tests/dao/dataset_test.py](tests/unit_tests/dao/dataset_test.py)
- [tests/unit_tests/daos/test_report_dao.py](tests/unit_tests/daos/test_report_dao.py)
- [tests/unit_tests/datasets/api_tests.py](tests/unit_tests/datasets/api_tests.py)
- [tests/unit_tests/datasets/schema_tests.py](tests/unit_tests/datasets/schema_tests.py)
- [tests/unit_tests/security/manager_test.py](tests/unit_tests/security/manager_test.py)
- [tests/unit_tests/views/test_base.py](tests/unit_tests/views/test_base.py)

</details>



Apache Superset's backend provides the server-side infrastructure for data exploration, visualization, and query execution. Built on Flask and Flask-AppBuilder, the backend implements a layered architecture separating API endpoints, business logic, data access, database connectivity, caching, asynchronous task execution, and AI integration via the Model Context Protocol (MCP).

## Architecture Overview

The backend follows a strict layered architecture with clear separation of concerns. The system uses the **Command Pattern** to encapsulate business logic, ensuring that API endpoints remain thin and logic is reusable across different entry points (REST, CLI, or internal tasks).

### Backend System Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["superset/cli/"]
        WSGI["Gunicorn / Flask"]
    end
    
    subgraph "Flask Application"
        SupersetAppInitializer["SupersetAppInitializer<br/>(superset/initialization/__init__.py)"]
        appbuilder["Flask-AppBuilder Extensions<br/>(superset/extensions.py)"]
    end
    
    subgraph "API Layer"
        BaseSupersetRestApi["BaseSupersetModelRestApi<br/>(superset/views/base_api.py)"]
        ChartRestApi["ChartRestApi<br/>(superset/charts/api.py)"]
        DashboardRestApi["DashboardRestApi<br/>(superset/dashboards/api.py)"]
    end
    
    subgraph "Business Logic (Commands)"
        BaseCommand["BaseCommand<br/>(superset/commands/base.py)"]
        CreateDashboardCommand["CreateDashboardCommand<br/>(superset/commands/dashboard/create.py)"]
        ChartDataCommand["ChartDataCommand<br/>(superset/commands/chart/data/get_data_command.py)"]
    end
    
    subgraph "Data Access (DAOs)"
        BaseDAO["BaseDAO<br/>(superset/daos/base.py)"]
        ChartDAO["ChartDAO<br/>(superset/daos/chart.py)"]
        DatabaseDAO["DatabaseDAO<br/>(superset/daos/database.py)"]
    end
    
    subgraph "ORM Models"
        Dashboard["Dashboard Model<br/>(superset/models/dashboard.py)"]
        Slice["Slice Model<br/>(superset/models/slice.py)"]
        SqlaTable["SqlaTable Model<br/>(superset/connectors/sqla/models.py)"]
    end
    
    subgraph "Database Layer"
        BaseEngineSpec["BaseEngineSpec<br/>(superset/db_engine_specs/base.py)"]
        SQLAlchemy["SQLAlchemy Session<br/>(superset/extensions.py)"]
    end
    
    CLI --> SupersetAppInitializer
    WSGI --> SupersetAppInitializer
    SupersetAppInitializer --> appbuilder
    
    appbuilder --> BaseSupersetRestApi
    BaseSupersetRestApi --> ChartRestApi
    BaseSupersetRestApi --> DashboardRestApi
    
    ChartRestApi --> ChartDataCommand
    DashboardRestApi --> CreateDashboardCommand
    
    ChartDataCommand --> ChartDAO
    CreateDashboardCommand --> BaseDAO
    
    ChartDAO --> Slice
    BaseDAO --> Dashboard
    
    Slice --> SQLAlchemy
    Dashboard --> SQLAlchemy
    SqlaTable --> BaseEngineSpec
```

| Layer | Purpose | Key Components |
|-------|---------|----------------|
| **Entry Points** | Application bootstrap | CLI commands, WSGI server integration |
| **Flask Application** | App initialization and routing | `SupersetAppInitializer`, `Flask-AppBuilder` |
| **API Layer** | HTTP endpoints and request handling | `ChartRestApi`, `DashboardRestApi`, `DatasetRestApi` |
| **Business Logic** | Command pattern implementation | `BaseCommand` and specialized subclasses |
| **Data Access** | Database operations | `BaseDAO` and specialized subclasses |
| **ORM Models** | Data models | SQLAlchemy models for Dashboards, Charts, Datasets |
| **Database Layer** | Query execution | `BaseEngineSpec` plugins, SQLAlchemy sessions |

Sources: [superset/initialization/__init__.py:94-102](), [superset/views/base_api.py:127-133](), [superset/daos/base.py:1-40](), [superset/commands/base.py:1-30]()

## Configuration and Application Initialization

The `SupersetAppInitializer` class orchestrates the Flask application setup [superset/initialization/__init__.py:94-102](). It manages the lifecycle from `pre_init()` tasks like directory creation [superset/initialization/__init__.py:131-140]() to `init_views()` where all REST APIs and legacy views are registered [superset/initialization/__init__.py:173-184]().

The configuration system relies on `superset/config.py`, which defines defaults for feature flags, caching, security parameters, and themes [superset/config.py:17-100](). Users can override these defaults via a `superset_config.py` file placed in the `PYTHONPATH` [superset/config.py:19-21]().

For details, see [Configuration and Application Initialization](#4.1).

Sources: [superset/initialization/__init__.py:94-184](), [superset/config.py:17-100]()

## Database Engine Abstraction

Superset interacts with heterogeneous databases using a plugin-based system centered around `BaseEngineSpec` [superset/db_engine_specs/base.py:1-50](). This layer abstracts database-specific behaviors such as SQL dialect translation, time grain expressions, connection management, OAuth2 authentication flows, and SSH tunnels.

For details, see [Database Engine Abstraction](#4.2).

Sources: [superset/db_engine_specs/base.py:1-50](), [superset/models/core.py:1-50]()

## Query Context and Execution

The query processing pipeline uses a `QueryContext` and `QueryObject` architecture to transform frontend requests into optimized database queries. This system manages result formatting, data post-processing via pandas, caching strategies using `cache_manager` [superset/extensions.py:54-68](), and asynchronous execution via Celery [superset/initialization/__init__.py:145-172](). It also includes the Semantic Layer abstraction (`superset/semantic_layers/`) for custom dimensions and metrics.

For details, see [Query Context and Execution](#4.3).

Sources: [superset/initialization/__init__.py:145-172](), [superset/extensions.py:54-68]()

## REST APIs and Command Pattern

Superset's modern API layer is built on Flask-AppBuilder's REST framework (`BaseSupersetModelRestApi`) [superset/views/base_api.py:127-133]() and enforces the **Command Pattern** for all business logic execution. CRUD operations for dashboards, charts, datasets, and databases, as well as import/export, tagging, and versioning via `sqlalchemy-continuum`, are implemented as discrete commands.

For details, see [REST APIs and Command Pattern](#4.4).

Sources: [superset/views/base_api.py:127-133](), [superset/dashboards/api.py:50-90](), [superset/datasets/api.py:38-58]()

## Alerts, Reports, and Scheduled Tasks

The alerts and reports subsystem manages scheduled execution of dashboards and charts via Celery beat. It evaluates report rules, generates thumbnails and screenshots, and delivers rendered reports through various notification backends including email, Slack, and webhooks.

For details, see [Alerts, Reports, and Scheduled Tasks](#4.5).

Sources: [superset/reports/models.py:1-50](), [superset/tasks/thumbnails.py:1-50]()

## Database Migrations and Data Model Evolution

Superset utilizes Alembic within `superset/migrations/` to manage database schema evolution. This subsystem provides shared migration helpers, catalog and permission backfills, and the visualization migration framework (`migrate_viz`) to upgrade legacy chart form data safely.

For details, see [Database Migrations and Data Model Evolution](#4.6).

Sources: [superset/config.py:144-147]()

## WebSocket Server

To support real-time streaming and asynchronous query updates, Superset provides a Node.js WebSocket server architecture. It integrates with Redis Streams and Pub/Sub, handles JWT authentication, manages client connections, and implements backpressure control for event delivery.

For details, see [WebSocket Server](#4.7).

Sources: [UPDATING.md:27-133]()

## MCP Service

The Model Context Protocol (MCP) service enables external AI agents to interact with Superset. Built using FastMCP, it provides a Flask singleton pattern, secure authentication via API keys and JWT, a robust middleware pipeline, and comprehensive tools for exploring charts, dashboards, datasets, and SQL Lab.

For details, see [MCP Service](#4.8).

Sources: [UPDATING.md:27-40]()

## Security and Permission System

Security in Superset is managed by `SupersetSecurityManager` [superset/security/manager.py:48-55](), which extends Flask-AppBuilder's security layer to provide granular access control.

### Security and Permission Architecture

```mermaid
erDiagram
    User ||--o{ Role : "has"
    Role ||--o{ PermissionView : "contains"
    PermissionView }|--|| Permission : "is"
    PermissionView }|--|| ViewMenu : "on"
    User ||--o{ Group : "belongs to"
    Group ||--o{ Role : "has"
    SqlaTable ||--o{ RowLevelSecurityFilter : "governed by"
```

The security architecture provides:
- **Authentication**: Multiple backends including database authentication, OAuth, LDAP, and SAML [superset/views/base.py:38-42]().
- **RBAC**: Role-Based Access Control governing endpoints, views, and data access [superset/security/manager.py:48-55]().
- **Row-Level Security (RLS)**: Dynamic query filtering applied via `RowLevelSecurityFilter` [superset/security/manager.py:99-114]().
- **Embedded Analytics**: Guest token support with scoped resource permissions and strict validation [superset/security/manager.py:83-93]().
- **Audit Logging**: Comprehensive event tracking via `DBEventLogger` [superset/config.py:69-93]().

Sources: [superset/security/manager.py:48-114](), [superset/config.py:69-93](), [superset/views/base.py:38-42]()

---

# Page: Configuration and Application Initialization

# Configuration and Application Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [RESOURCES/STANDARD_ROLES.md](RESOURCES/STANDARD_ROLES.md)
- [UPDATING.md](UPDATING.md)
- [docs/admin_docs/configuration/configuring-superset.mdx](docs/admin_docs/configuration/configuring-superset.mdx)
- [docs/admin_docs/configuration/theming.mdx](docs/admin_docs/configuration/theming.mdx)
- [docs/docs/using-superset/sql-templating.mdx](docs/docs/using-superset/sql-templating.mdx)
- [docs/static/feature-flags.json](docs/static/feature-flags.json)
- [superset-frontend/packages/superset-core/src/theme/types.ts](superset-frontend/packages/superset-core/src/theme/types.ts)
- [superset-frontend/packages/superset-ui-core/src/components/ConfirmModal/ConfirmModal.test.tsx](superset-frontend/packages/superset-ui-core/src/components/ConfirmModal/ConfirmModal.test.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/ConfirmModal/index.tsx](superset-frontend/packages/superset-ui-core/src/components/ConfirmModal/index.tsx)
- [superset-frontend/packages/superset-ui-core/src/utils/featureFlags.ts](superset-frontend/packages/superset-ui-core/src/utils/featureFlags.ts)
- [superset-frontend/src/dashboard/components/EmbeddedModal/EmbeddedModal.test.tsx](superset-frontend/src/dashboard/components/EmbeddedModal/EmbeddedModal.test.tsx)
- [superset-frontend/src/dashboard/components/EmbeddedModal/index.tsx](superset-frontend/src/dashboard/components/EmbeddedModal/index.tsx)
- [superset-frontend/src/embedded/originValidation.test.ts](superset-frontend/src/embedded/originValidation.test.ts)
- [superset-frontend/src/embedded/originValidation.ts](superset-frontend/src/embedded/originValidation.ts)
- [superset-frontend/src/hooks/useConfirmModal/index.tsx](superset-frontend/src/hooks/useConfirmModal/index.tsx)
- [superset-frontend/src/pages/ThemeList/ThemeList.test.tsx](superset-frontend/src/pages/ThemeList/ThemeList.test.tsx)
- [superset-frontend/src/pages/ThemeList/index.tsx](superset-frontend/src/pages/ThemeList/index.tsx)
- [superset-frontend/src/preamble.test.ts](superset-frontend/src/preamble.test.ts)
- [superset-frontend/src/preamble.ts](superset-frontend/src/preamble.ts)
- [superset-frontend/src/theme/ThemeController.ts](superset-frontend/src/theme/ThemeController.ts)
- [superset-frontend/src/theme/ThemeProvider.tsx](superset-frontend/src/theme/ThemeProvider.tsx)
- [superset-frontend/src/theme/tests/ThemeController.test.ts](superset-frontend/src/theme/tests/ThemeController.test.ts)
- [superset-frontend/src/theme/tests/ThemeProvider.test.tsx](superset-frontend/src/theme/tests/ThemeProvider.test.tsx)
- [superset-frontend/src/views/routes.tsx](superset-frontend/src/views/routes.tsx)
- [superset/commands/chart/export.py](superset/commands/chart/export.py)
- [superset/commands/chart/importers/v1/utils.py](superset/commands/chart/importers/v1/utils.py)
- [superset/commands/dashboard/export.py](superset/commands/dashboard/export.py)
- [superset/commands/dashboard/importers/v1/utils.py](superset/commands/dashboard/importers/v1/utils.py)
- [superset/commands/database/export.py](superset/commands/database/export.py)
- [superset/commands/dataset/export.py](superset/commands/dataset/export.py)
- [superset/commands/export/models.py](superset/commands/export/models.py)
- [superset/commands/importers/v1/examples.py](superset/commands/importers/v1/examples.py)
- [superset/commands/importers/v1/utils.py](superset/commands/importers/v1/utils.py)
- [superset/commands/query/export.py](superset/commands/query/export.py)
- [superset/commands/tag/export.py](superset/commands/tag/export.py)
- [superset/commands/theme/export.py](superset/commands/theme/export.py)
- [superset/config.py](superset/config.py)
- [superset/embedded/view.py](superset/embedded/view.py)
- [superset/initialization/__init__.py](superset/initialization/__init__.py)
- [superset/migrations/versions/2026-09-03_00-00_b3e9c1a75d24_retire_semantic_layer_views_connections_pvms.py](superset/migrations/versions/2026-09-03_00-00_b3e9c1a75d24_retire_semantic_layer_views_connections_pvms.py)
- [superset/queries/saved_queries/api.py](superset/queries/saved_queries/api.py)
- [superset/queries/saved_queries/filters.py](superset/queries/saved_queries/filters.py)
- [superset/security/manager.py](superset/security/manager.py)
- [superset/templates/superset/spa.html](superset/templates/superset/spa.html)
- [superset/themes/api.py](superset/themes/api.py)
- [superset/translations/utils.py](superset/translations/utils.py)
- [superset/views/base.py](superset/views/base.py)
- [superset/views/core.py](superset/views/core.py)
- [superset/views/css_templates.py](superset/views/css_templates.py)
- [superset/views/dashboard/views.py](superset/views/dashboard/views.py)
- [superset/views/log/api.py](superset/views/log/api.py)
- [superset/views/log/schemas.py](superset/views/log/schemas.py)
- [tests/integration_tests/core_tests.py](tests/integration_tests/core_tests.py)
- [tests/integration_tests/dashboard_tests.py](tests/integration_tests/dashboard_tests.py)
- [tests/integration_tests/dashboards/security/security_dataset_tests.py](tests/integration_tests/dashboards/security/security_dataset_tests.py)
- [tests/integration_tests/embedded/test_view.py](tests/integration_tests/embedded/test_view.py)
- [tests/integration_tests/log_api_tests.py](tests/integration_tests/log_api_tests.py)
- [tests/integration_tests/queries/saved_queries/api_tests.py](tests/integration_tests/queries/saved_queries/api_tests.py)
- [tests/integration_tests/queries/saved_queries/commands_tests.py](tests/integration_tests/queries/saved_queries/commands_tests.py)
- [tests/integration_tests/security/guest_token_security_tests.py](tests/integration_tests/security/guest_token_security_tests.py)
- [tests/integration_tests/security_tests.py](tests/integration_tests/security_tests.py)
- [tests/integration_tests/superset_test_config.py](tests/integration_tests/superset_test_config.py)
- [tests/integration_tests/superset_test_config_thumbnails.py](tests/integration_tests/superset_test_config_thumbnails.py)
- [tests/integration_tests/themes/api_tests.py](tests/integration_tests/themes/api_tests.py)
- [tests/integration_tests/themes/test_theme_api_permissions.py](tests/integration_tests/themes/test_theme_api_permissions.py)
- [tests/unit_tests/charts/commands/importers/v1/import_test.py](tests/unit_tests/charts/commands/importers/v1/import_test.py)
- [tests/unit_tests/commands/dashboard/export_test.py](tests/unit_tests/commands/dashboard/export_test.py)
- [tests/unit_tests/commands/extra_asset_fields_test.py](tests/unit_tests/commands/extra_asset_fields_test.py)
- [tests/unit_tests/commands/importers/v1/utils_test.py](tests/unit_tests/commands/importers/v1/utils_test.py)
- [tests/unit_tests/dashboards/commands/importers/v1/import_test.py](tests/unit_tests/dashboards/commands/importers/v1/import_test.py)
- [tests/unit_tests/dashboards/commands/importers/v1/utils_test.py](tests/unit_tests/dashboards/commands/importers/v1/utils_test.py)
- [tests/unit_tests/extension_tests.py](tests/unit_tests/extension_tests.py)
- [tests/unit_tests/security/manager_test.py](tests/unit_tests/security/manager_test.py)
- [tests/unit_tests/translations/__init__.py](tests/unit_tests/translations/__init__.py)
- [tests/unit_tests/translations/utils_test.py](tests/unit_tests/translations/utils_test.py)
- [tests/unit_tests/views/test_base.py](tests/unit_tests/views/test_base.py)
- [tests/unit_tests/views/test_bootstrap_auth.py](tests/unit_tests/views/test_bootstrap_auth.py)

</details>



This technical document covers Superset's configuration system, the feature flag subsystem, the theme management architecture (including the backend Themes API and frontend `ThemeController`), cache configuration, and the Flask application initialization process managed by `SupersetAppInitializer`.

## Configuration Sources and Hierarchy

Superset's configuration system follows a hierarchical merge pattern where values from multiple sources are combined, with later sources overriding earlier ones.

### Configuration Merge Hierarchy

```mermaid
graph TB
    Base["superset/config.py<br/>Default Configuration"]
    UserConfig["superset_config.py<br/>User Overrides"]
    EnvVars["Environment Variables<br/>SUPERSET_*"]
    MergedConfig["Merged Application Config<br/>app.config"]

    Base -->|"Base defaults"| MergedConfig
    UserConfig -->|"from superset_config import *"| MergedConfig
    EnvVars -->|"Override specific values"| MergedConfig

    MergedConfig -->|"Used by"| Flask["Flask Application"]
    MergedConfig -->|"Accessible via"| CurrentApp["current_app.config"]

    subgraph "Key Configuration Entities"
        SecretKey["SECRET_KEY<br/>superset.constants.CHANGE_ME_SECRET_KEY"]
        DatabaseURI["SQLALCHEMY_DATABASE_URI"]
        DataDir["DATA_DIR"]
        FeatureFlags["FEATURE_FLAGS"]
    end

    MergedConfig --> SecretKey
    MergedConfig --> DatabaseURI
    MergedConfig --> DataDir
    MergedConfig --> FeatureFlags
```
Sources: [superset/config.py:17-22](), [superset/config.py:55-59](), [superset/config.py:101-106]()

### Configuration File Structure

The base configuration file `superset/config.py` defines default settings organized into logical sections:

| Section | Lines | Key Settings / Classes |
|---------|-------|--------------|
| Superset-specific | 108-203 | `VERSION_STRING`, `ROW_LIMIT`, `DEFAULT_VIZ_TYPE` [superset/config.py:108-203]() |
| Flask basics | 204-323 | `SECRET_KEY`, `DEBUG`, `WTF_CSRF_ENABLED` [superset/config.py:204-323]() |
| Flask-AppBuilder | 326-386 | `APP_NAME`, `APP_ICON`, `AUTH_TYPE` [superset/config.py:326-386]() |
| Feature flags | 494-664 | `DEFAULT_FEATURE_FLAGS`, `FEATURE_FLAGS` [superset/config.py:494-664]() |
| Theme system | 729-808 | `THEME_DEFAULT`, `THEME_DARK` [superset/config.py:729-808]() |
| Cache config | 918-1067 | `CACHE_CONFIG`, `DATA_CACHE_CONFIG` [superset/config.py:918-1067]() |
| Celery config | 1397-1560 | `CELERY_CONFIG`, `AppContextTask` [superset/config.py:1397-1560]() |
| Security | 1581-1771 | `TALISMAN_CONFIG`, `CORS_OPTIONS` [superset/config.py:1581-1771]() |

Sources: [superset/config.py:108-1771]()

### Environment Variable Overrides

Superset uses environment variables for path resolution and feature flag overrides:
- **Home Directory**: `SUPERSET_HOME` determines the `DATA_DIR` where the metadata database and local files reside [superset/config.py:102-105]().
- **Feature Flags**: Variables matching `^SUPERSET_FEATURE_\w+` are dynamically parsed and merged into `FEATURE_FLAGS` via `utils.cast_to_boolean` [superset/config.py:658-664]().

Sources: [superset/config.py:101-105](), [superset/config.py:658-664]()

---

## Feature Flag System

Feature flags provide granular control over backend capabilities and frontend user experience features.

### Feature Flag Architecture

```mermaid
graph TB
    DefaultFlags["DEFAULT_FEATURE_FLAGS<br/>(config.py)"]
    UserFlags["FEATURE_FLAGS<br/>(superset_config.py)"]
    EnvFlags["Environment Variables<br/>SUPERSET_FEATURE_*"]

    DefaultFlags -->|"Base flags"| Merge["Feature Flag Merge"]
    UserFlags -->|"User overrides"| Merge
    EnvFlags -->|"Env overrides"| Merge

    Merge -->|"Merged dict"| GetFunc["GET_FEATURE_FLAGS_FUNC"]

    GetFunc -->|"Transform flags"| FinalFlags["Final Feature Flags"]

    FinalFlags -->|"Backend Check"| BackendCheck["is_feature_enabled()"]
    FinalFlags -->|"Frontend Check"| BootstrapData["Bootstrap Data<br/>feature_flags key"]

    BootstrapData -->|"window.featureFlags"| FrontendCheck["isFeatureEnabled()"]
```
Sources: [superset/config.py:501-688](), [superset-frontend/packages/superset-ui-core/src/utils/featureFlags.ts:104-117]()

### Dynamic and Frontend Consumption

The `GET_FEATURE_FLAGS_FUNC` configuration allows runtime modification of feature flags based on request context such as the current user [superset/config.py:680-688](). On the frontend, the `FeatureFlag` enum [superset-frontend/packages/superset-ui-core/src/utils/featureFlags.ts:23-78]() defines supported flags, which are initialized into `window.featureFlags` during bootstrap [superset-frontend/packages/superset-ui-core/src/utils/featureFlags.ts:104-108]().

Sources: [superset/config.py:680-688](), [superset-frontend/packages/superset-ui-core/src/utils/featureFlags.ts:23-117]()

---

## Theme System and ThemeController

Superset provides a comprehensive theme management system supporting light and dark modes, database-persisted themes via the Themes REST API (`superset/themes/api.py`), and dynamic frontend handling via the `ThemeController`.

### Theme Configuration and Rendering Flow

```mermaid
graph TD
    ConfigDefault["THEME_DEFAULT<br/>(config.py)"]
    ConfigDark["THEME_DARK<br/>(config.py)"]
    EnableUI["ENABLE_UI_THEME_ADMINISTRATION"]

    EnableUI -- "True" --> DBCheck["ThemeDAO.find_system_default()<br/>(superset/daos/theme.py)"]
    EnableUI -- "False" --> UseConfig["Use Static Config"]

    DBCheck -- "Merge with" --> ConfigDefault
    UseConfig --> ConfigDefault

    ConfigDefault --> ProcessTheme["_process_theme()<br/>(superset/views/base.py)"]
    ProcessTheme --> ValidatedTheme["Validated Theme Object"]
    ValidatedTheme --> Bootstrap["Bootstrap Data<br/>(superset/views/base.py)"]
    Bootstrap --> Frontend["Frontend UI<br/>ThemeController & ThemeProvider"]
```
Sources: [superset/config.py:729-808](), [superset/views/base.py:366-404](), [superset/themes/api.py]()

The `get_theme_bootstrap_data` function orchestrates retrieval and merging of theme configurations from `app.config` and the metadata store via `ThemeDAO` [superset/views/base.py:366-404](). The frontend `ThemeController` and `ThemeProvider` manage the active theme state, variable injection, and component styling across the React application.

Sources: [superset/config.py:729-808](), [superset/views/base.py:366-404](), [superset/themes/api.py]()

---

## Application Initialization Process

The `SupersetAppInitializer` class in `superset/initialization/__init__.py` coordinates the complete lifecycle of the Flask application setup.

### SupersetAppInitializer Phases

```mermaid
graph TD
    InitClass["SupersetAppInitializer<br/>(initialization/__init__.py:94)"]

    InitClass -->|"Phase 1: pre_init()<br/>(line 131)"| PreInit["- wtforms_json.init()<br/>- Create DATA_DIR"]
    InitClass -->|"Phase 2: configure_celery()<br/>(line 145)"| Celery["- Setup AppContextTask<br/>(line 154)"]
    InitClass -->|"Phase 3: init_app_in_ctx()<br/>(line 440)"| AppCtx["- db.init_app()<br/>- cache_manager.init_app()<br/>- security_manager.init_app()"]
    InitClass -->|"Phase 4: init_views()<br/>(line 173)"| InitViews["- Register REST APIs<br/>- Register Flask Views"]
    InitClass -->|"Phase 5: post_init()<br/>(line 140)"| PostInit["- Custom post-initialization logic"]

    subgraph "Extension Initialization"
        DB["db (SQLAlchemy)"]
        Cache["cache_manager"]
        SM["security_manager"]
        Async["async_query_manager_factory"]
        SSH["ssh_manager_factory"]
        Manifest["manifest_processor"]
        ResultsBackend["results_backend_manager"]
        StatsLogger["stats_logger_manager"]
        FeatureFlagsExt["feature_flag_manager"]
        EncryptedField["encrypted_field_factory"]
        MachineAuth["machine_auth_provider_factory"]
        TalismanExt["talisman"]
        CSRF["csrf"]
        EventLoggerExt["_event_logger"]
        Profiling["profiling"]
    end

    AppCtx --> DB
    AppCtx --> Cache
    AppCtx --> SM
    AppCtx --> Async
    AppCtx --> SSH
    AppCtx --> Manifest
    AppCtx --> ResultsBackend
    AppCtx --> StatsLogger
    AppCtx --> FeatureFlagsExt
    AppCtx --> EncryptedField
    AppCtx --> MachineAuth
    AppCtx --> TalismanExt
    AppCtx --> CSRF
    AppCtx --> EventLoggerExt
    AppCtx --> Profiling
```
Sources: [superset/initialization/__init__.py:94-144](), [superset/initialization/__init__.py:145-172](), [superset/initialization/__init__.py:173-486]()

### View and API Registration

The `init_views` method registers a comprehensive set of REST APIs and classic views with Flask-AppBuilder [superset/initialization/__init__.py:173-438](), including chart, dashboard, database, and dataset controllers, alongside custom error handlers ensuring structured JSON responses.

Sources: [superset/initialization/__init__.py:173-438]()

---

## Bootstrap Data Generation and Cache Configuration

Bootstrap data provides initial configuration and user context embedded directly into the HTML response shell to hydrate the React application.

### Bootstrap Data & Caching
- **Bootstrap Payload**: Aggregated via `common_bootstrap_payload` [superset/views/base.py:524-525]() and memoized per user/locale [superset/views/base.py:437-440](). Includes frontend config keys (`FRONTEND_CONF_KEYS`), user bootstrap data, theme settings, and feature flags.
- **Cache Backends**: Configured via `Flask-Caching`, managing general-purpose caching (`CACHE_CONFIG`), chart data query results (`DATA_CACHE_CONFIG`), and filter states (`FILTER_STATE_CACHE_CONFIG`) [superset/config.py:918-1067]().

Sources: [superset/config.py:918-1067](), [superset/views/base.py:78-141](), [superset/views/base.py:366-525]()

---

# Page: Database Engine Abstraction

# Database Engine Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check-openapi-spec-drift.yml](.github/workflows/check-openapi-spec-drift.yml)
- [docs/scripts/extract_custom_errors.py](docs/scripts/extract_custom_errors.py)
- [docs/scripts/generate-database-docs.mjs](docs/scripts/generate-database-docs.mjs)
- [docs/sip/authenticated-encryption-at-rest.md](docs/sip/authenticated-encryption-at-rest.md)
- [docs/src/components/databases/DatabaseIndex.tsx](docs/src/components/databases/DatabaseIndex.tsx)
- [docs/src/components/databases/DatabasePage.tsx](docs/src/components/databases/DatabasePage.tsx)
- [docs/src/components/databases/types.ts](docs/src/components/databases/types.ts)
- [docs/src/data/databases.json](docs/src/data/databases.json)
- [docs/static/img/databases/cratedb.svg](docs/static/img/databases/cratedb.svg)
- [docs/static/img/databases/risingwave.svg](docs/static/img/databases/risingwave.svg)
- [docs/static/img/databases/starrocks.png](docs/static/img/databases/starrocks.png)
- [docs/static/resources/openapi.json](docs/static/resources/openapi.json)
- [docs/user_docs_versioned_docs/version-6.0.0/configuration/databases.mdx](docs/user_docs_versioned_docs/version-6.0.0/configuration/databases.mdx)
- [docs/versions-config.json](docs/versions-config.json)
- [superset-frontend/packages/superset-ui-core/src/components/assets/images/loading.svg](superset-frontend/packages/superset-ui-core/src/components/assets/images/loading.svg)
- [superset-frontend/src/assets/images/starrocks.png](superset-frontend/src/assets/images/starrocks.png)
- [superset/cli/importexport.py](superset/cli/importexport.py)
- [superset/cli/update.py](superset/cli/update.py)
- [superset/commands/database/tables.py](superset/commands/database/tables.py)
- [superset/commands/sql_lab/execute.py](superset/commands/sql_lab/execute.py)
- [superset/commands/sql_lab/permalink/get.py](superset/commands/sql_lab/permalink/get.py)
- [superset/connectors/sqla/models.py](superset/connectors/sqla/models.py)
- [superset/constants.py](superset/constants.py)
- [superset/databases/ssh_tunnel/models.py](superset/databases/ssh_tunnel/models.py)
- [superset/db_engine_specs/README.md](superset/db_engine_specs/README.md)
- [superset/db_engine_specs/base.py](superset/db_engine_specs/base.py)
- [superset/db_engine_specs/bigquery.py](superset/db_engine_specs/bigquery.py)
- [superset/db_engine_specs/clickhouse.py](superset/db_engine_specs/clickhouse.py)
- [superset/db_engine_specs/crate.py](superset/db_engine_specs/crate.py)
- [superset/db_engine_specs/d1.py](superset/db_engine_specs/d1.py)
- [superset/db_engine_specs/databend.py](superset/db_engine_specs/databend.py)
- [superset/db_engine_specs/databricks.py](superset/db_engine_specs/databricks.py)
- [superset/db_engine_specs/db2.py](superset/db_engine_specs/db2.py)
- [superset/db_engine_specs/druid.py](superset/db_engine_specs/druid.py)
- [superset/db_engine_specs/firebird.py](superset/db_engine_specs/firebird.py)
- [superset/db_engine_specs/gsheets.py](superset/db_engine_specs/gsheets.py)
- [superset/db_engine_specs/hana.py](superset/db_engine_specs/hana.py)
- [superset/db_engine_specs/hive.py](superset/db_engine_specs/hive.py)
- [superset/db_engine_specs/impala.py](superset/db_engine_specs/impala.py)
- [superset/db_engine_specs/lib.py](superset/db_engine_specs/lib.py)
- [superset/db_engine_specs/mssql.py](superset/db_engine_specs/mssql.py)
- [superset/db_engine_specs/mysql.py](superset/db_engine_specs/mysql.py)
- [superset/db_engine_specs/ocient.py](superset/db_engine_specs/ocient.py)
- [superset/db_engine_specs/oracle.py](superset/db_engine_specs/oracle.py)
- [superset/db_engine_specs/postgres.py](superset/db_engine_specs/postgres.py)
- [superset/db_engine_specs/presto.py](superset/db_engine_specs/presto.py)
- [superset/db_engine_specs/risingwave.py](superset/db_engine_specs/risingwave.py)
- [superset/db_engine_specs/snowflake.py](superset/db_engine_specs/snowflake.py)
- [superset/db_engine_specs/starrocks.py](superset/db_engine_specs/starrocks.py)
- [superset/db_engine_specs/trino.py](superset/db_engine_specs/trino.py)
- [superset/extensions/ssh.py](superset/extensions/ssh.py)
- [superset/jinja_context.py](superset/jinja_context.py)
- [superset/migrations/versions/2026-07-31_10-00_16755d4ca4ae_drop__customer_location_uc_take_2.py](superset/migrations/versions/2026-07-31_10-00_16755d4ca4ae_drop__customer_location_uc_take_2.py)
- [superset/migrations/versions/2026-08-06_00-00_c4a1b8e2d739_databend_secure_to_sslmode.py](superset/migrations/versions/2026-08-06_00-00_c4a1b8e2d739_databend_secure_to_sslmode.py)
- [superset/models/core.py](superset/models/core.py)
- [superset/models/helpers.py](superset/models/helpers.py)
- [superset/models/sql_lab.py](superset/models/sql_lab.py)
- [superset/models/sql_types/mssql_sql_types.py](superset/models/sql_types/mssql_sql_types.py)
- [superset/sql/execution/celery_task.py](superset/sql/execution/celery_task.py)
- [superset/sql/execution/executor.py](superset/sql/execution/executor.py)
- [superset/sqllab/sql_json_executer.py](superset/sqllab/sql_json_executer.py)
- [superset/utils/core.py](superset/utils/core.py)
- [superset/utils/encrypt.py](superset/utils/encrypt.py)
- [superset/utils/network.py](superset/utils/network.py)
- [superset/utils/oauth2.py](superset/utils/oauth2.py)
- [superset/utils/ssh_tunnel.py](superset/utils/ssh_tunnel.py)
- [tests/integration_tests/cache_tests.py](tests/integration_tests/cache_tests.py)
- [tests/integration_tests/cli_tests.py](tests/integration_tests/cli_tests.py)
- [tests/integration_tests/conftest.py](tests/integration_tests/conftest.py)
- [tests/integration_tests/datasource_tests.py](tests/integration_tests/datasource_tests.py)
- [tests/integration_tests/db_engine_specs/base_engine_spec_tests.py](tests/integration_tests/db_engine_specs/base_engine_spec_tests.py)
- [tests/integration_tests/db_engine_specs/bigquery_tests.py](tests/integration_tests/db_engine_specs/bigquery_tests.py)
- [tests/integration_tests/db_engine_specs/databricks_tests.py](tests/integration_tests/db_engine_specs/databricks_tests.py)
- [tests/integration_tests/db_engine_specs/hive_tests.py](tests/integration_tests/db_engine_specs/hive_tests.py)
- [tests/integration_tests/db_engine_specs/postgres_tests.py](tests/integration_tests/db_engine_specs/postgres_tests.py)
- [tests/integration_tests/db_engine_specs/presto_tests.py](tests/integration_tests/db_engine_specs/presto_tests.py)
- [tests/integration_tests/model_tests.py](tests/integration_tests/model_tests.py)
- [tests/integration_tests/sqla_models_tests.py](tests/integration_tests/sqla_models_tests.py)
- [tests/integration_tests/utils/encrypt_tests.py](tests/integration_tests/utils/encrypt_tests.py)
- [tests/integration_tests/utils_tests.py](tests/integration_tests/utils_tests.py)
- [tests/unit_tests/cli/update_test.py](tests/unit_tests/cli/update_test.py)
- [tests/unit_tests/commands/databases/tables_test.py](tests/unit_tests/commands/databases/tables_test.py)
- [tests/unit_tests/commands/sql_lab/permalink_get_test.py](tests/unit_tests/commands/sql_lab/permalink_get_test.py)
- [tests/unit_tests/commands/sql_lab/test_execute.py](tests/unit_tests/commands/sql_lab/test_execute.py)
- [tests/unit_tests/connectors/sqla/models_test.py](tests/unit_tests/connectors/sqla/models_test.py)
- [tests/unit_tests/db_engine_specs/test_base.py](tests/unit_tests/db_engine_specs/test_base.py)
- [tests/unit_tests/db_engine_specs/test_bigquery.py](tests/unit_tests/db_engine_specs/test_bigquery.py)
- [tests/unit_tests/db_engine_specs/test_cancel_query_validation.py](tests/unit_tests/db_engine_specs/test_cancel_query_validation.py)
- [tests/unit_tests/db_engine_specs/test_clickhouse.py](tests/unit_tests/db_engine_specs/test_clickhouse.py)
- [tests/unit_tests/db_engine_specs/test_crate.py](tests/unit_tests/db_engine_specs/test_crate.py)
- [tests/unit_tests/db_engine_specs/test_databend.py](tests/unit_tests/db_engine_specs/test_databend.py)
- [tests/unit_tests/db_engine_specs/test_databricks.py](tests/unit_tests/db_engine_specs/test_databricks.py)
- [tests/unit_tests/db_engine_specs/test_databricks_multi_cloud.py](tests/unit_tests/db_engine_specs/test_databricks_multi_cloud.py)
- [tests/unit_tests/db_engine_specs/test_db2.py](tests/unit_tests/db_engine_specs/test_db2.py)
- [tests/unit_tests/db_engine_specs/test_druid.py](tests/unit_tests/db_engine_specs/test_druid.py)
- [tests/unit_tests/db_engine_specs/test_gsheets.py](tests/unit_tests/db_engine_specs/test_gsheets.py)
- [tests/unit_tests/db_engine_specs/test_hive.py](tests/unit_tests/db_engine_specs/test_hive.py)
- [tests/unit_tests/db_engine_specs/test_impala.py](tests/unit_tests/db_engine_specs/test_impala.py)
- [tests/unit_tests/db_engine_specs/test_mssql.py](tests/unit_tests/db_engine_specs/test_mssql.py)
- [tests/unit_tests/db_engine_specs/test_mysql.py](tests/unit_tests/db_engine_specs/test_mysql.py)
- [tests/unit_tests/db_engine_specs/test_ocient.py](tests/unit_tests/db_engine_specs/test_ocient.py)
- [tests/unit_tests/db_engine_specs/test_oracle.py](tests/unit_tests/db_engine_specs/test_oracle.py)
- [tests/unit_tests/db_engine_specs/test_postgres.py](tests/unit_tests/db_engine_specs/test_postgres.py)
- [tests/unit_tests/db_engine_specs/test_presto.py](tests/unit_tests/db_engine_specs/test_presto.py)
- [tests/unit_tests/db_engine_specs/test_snowflake.py](tests/unit_tests/db_engine_specs/test_snowflake.py)
- [tests/unit_tests/db_engine_specs/test_starrocks.py](tests/unit_tests/db_engine_specs/test_starrocks.py)
- [tests/unit_tests/db_engine_specs/test_trino.py](tests/unit_tests/db_engine_specs/test_trino.py)
- [tests/unit_tests/extensions/ssh_test.py](tests/unit_tests/extensions/ssh_test.py)
- [tests/unit_tests/initialization/check_encryption_engine_test.py](tests/unit_tests/initialization/check_encryption_engine_test.py)
- [tests/unit_tests/jinja_context_test.py](tests/unit_tests/jinja_context_test.py)
- [tests/unit_tests/migrations/test_databend_secure_to_sslmode.py](tests/unit_tests/migrations/test_databend_secure_to_sslmode.py)
- [tests/unit_tests/models/core_test.py](tests/unit_tests/models/core_test.py)
- [tests/unit_tests/models/helpers_test.py](tests/unit_tests/models/helpers_test.py)
- [tests/unit_tests/models/sql_lab_test.py](tests/unit_tests/models/sql_lab_test.py)
- [tests/unit_tests/models/test_time_filter_timezone.py](tests/unit_tests/models/test_time_filter_timezone.py)
- [tests/unit_tests/sql/execution/conftest.py](tests/unit_tests/sql/execution/conftest.py)
- [tests/unit_tests/sql/execution/test_celery_task.py](tests/unit_tests/sql/execution/test_celery_task.py)
- [tests/unit_tests/sql/execution/test_executor.py](tests/unit_tests/sql/execution/test_executor.py)
- [tests/unit_tests/sqllab/test_sql_json_executer.py](tests/unit_tests/sqllab/test_sql_json_executer.py)
- [tests/unit_tests/test_sqllab_error_stacktrace.py](tests/unit_tests/test_sqllab_error_stacktrace.py)
- [tests/unit_tests/utils/encrypt_test.py](tests/unit_tests/utils/encrypt_test.py)
- [tests/unit_tests/utils/oauth2_tests.py](tests/unit_tests/utils/oauth2_tests.py)
- [tests/unit_tests/utils/test_core.py](tests/unit_tests/utils/test_core.py)
- [tests/unit_tests/utils/test_encrypt_cbc_iv_reuse.py](tests/unit_tests/utils/test_encrypt_cbc_iv_reuse.py)
- [tests/unit_tests/utils/test_network.py](tests/unit_tests/utils/test_network.py)

</details>



## Purpose and Scope

This document explains Superset's database engine abstraction layer, which provides a plugin system for supporting multiple database types through the `BaseEngineSpec` class and its implementations [superset/db_engine_specs/base.py:202-470](). This abstraction handles database-specific behavior including SQL dialect differences, connection parameters, type mappings, OAuth2 authentication, and SSH tunnels.

The abstraction layer ensures that Superset can interact with over 50 different database drivers while maintaining a consistent internal API for query execution and metadata retrieval.

---

## Architecture Overview

The database engine abstraction is built around the `BaseEngineSpec` class [superset/db_engine_specs/base.py:202-470](). This class defines a plugin interface that database-specific implementations extend. Each database type (PostgreSQL, BigQuery, Trino, etc.) has its own engine spec class that customizes behavior for that database.

### System Integration

```mermaid
graph TB
    subgraph "Model Space"
    Database["Database Model<br/>(superset/models/core.py)"]
    end

    subgraph "Engine Spec Space"
    BaseEngineSpec["BaseEngineSpec<br/>(superset/db_engine_specs/base.py)"]
    PostgresSpec["PostgresEngineSpec<br/>(superset/db_engine_specs/postgres.py)"]
    BigQuerySpec["BigQueryEngineSpec<br/>(superset/db_engine_specs/bigquery.py)"]
    TrinoSpec["TrinoEngineSpec<br/>(superset/db_engine_specs/trino.py)"]
    PrestoSpec["PrestoBaseEngineSpec<br/>(superset/db_engine_specs/presto.py)"]
    HiveSpec["HiveEngineSpec<br/>(superset/db_engine_specs/hive.py)"]
    DatabricksSpec["DatabricksNativeEngineSpec<br/>(superset/db_engine_specs/databricks.py)"]
    end
    
    subgraph "Logic Space"
    QueryContext["QueryContext<br/>Query Processing"]
    SQLParsing["SQLScript<br/>SQL Parsing"]
    Connection["SQLAlchemy Engine<br/>Connection Management"]
    end
    
    Database --> BaseEngineSpec
    BaseEngineSpec --> PostgresSpec
    BaseEngineSpec --> BigQuerySpec
    BaseEngineSpec --> TrinoSpec
    BaseEngineSpec --> PrestoSpec
    BaseEngineSpec --> HiveSpec
    BaseEngineSpec --> DatabricksSpec
    
    Database --> Connection
    Database --> QueryContext
    QueryContext --> BaseEngineSpec
    SQLParsing --> BaseEngineSpec
    
    BaseEngineSpec --> Connection
```

**Sources:** [superset/db_engine_specs/base.py:202-470](), [superset/models/core.py:173]()

---

## BaseEngineSpec Class

The `BaseEngineSpec` class is an abstract base class that defines the interface all database engine specs must implement. It provides default implementations for common behavior while allowing subclasses to override methods for database-specific customization.

### Core Attributes

| Attribute | Type | Purpose |
|-----------|------|---------|
| `engine` | `str` | SQLAlchemy backend name (e.g., "postgresql", "bigquery") [superset/db_engine_specs/base.py:204]() |
| `engine_name` | `str` | Human-readable name displayed in UI [superset/db_engine_specs/base.py:205]() |
| `engine_aliases` | `set[str]` | Alternative names for the engine [superset/db_engine_specs/base.py:206]() |
| `drivers` | `dict[str, str]` | Supported driver names and descriptions [superset/db_engine_specs/base.py:207]() |
| `default_driver` | `str` | Default driver to use if none specified [superset/db_engine_specs/base.py:208]() |
| `supports_dynamic_schema` | `bool` | Whether schema can be changed per-query [superset/db_engine_specs/base.py:216]() |
| `supports_catalog` | `bool` | Whether database supports catalogs [superset/db_engine_specs/base.py:218]() |
| `supports_oauth2` | `bool` | Whether OAuth2 authentication is supported [superset/db_engine_specs/base.py:226]() |

**Sources:** [superset/db_engine_specs/base.py:202-455]()

### Engine Spec Selection

Superset selects the appropriate engine spec by matching the SQLAlchemy URI against each engine spec's attributes via `get_engine_spec()` [superset/models/core.py:1671](). The matching logic resides in `supports_url()` [superset/db_engine_specs/base.py:638-658]() and `supports_backend()` [superset/db_engine_specs/base.py:660-690]().

```mermaid
graph LR
    subgraph "Input Space"
    URI["SQLAlchemy URL<br/>(sqlalchemy.engine.url.URL)"]
    end

    subgraph "Detection Logic"
    Parse["Parse URL<br/>backend + driver"]
    Match["Match Engine Spec<br/>supports_backend()"]
    end

    subgraph "Spec Space"
    Spec["PostgresEngineSpec<br/>(superset/db_engine_specs/postgres.py)"]
    end
    
    URI --> Parse
    Parse --> Match
    Match --> Spec
```

**Sources:** [superset/db_engine_specs/base.py:638-690](), [superset/models/core.py:1671]()

---

## Connection Management and Engine Parameters

Engine specs control how SQLAlchemy engines are created and configured through the `adjust_engine_params()` method [superset/db_engine_specs/base.py:820-836]() and related connection management methods.

### Connection Flow

The `Database` model [superset/models/core.py:173]() orchestrates the connection process, incorporating SSH tunnels [superset/models/core.py:444-465]() and OAuth2 tokens [superset/models/core.py:511-532]().

```mermaid
sequenceDiagram
    participant Database as Database (superset/models/core.py)
    participant EngineSpec as BaseEngineSpec (superset/db_engine_specs/base.py)
    participant SSH as SSHManager (superset/extensions/ssh.py)
    participant OAuth2 as OAuth2Utils (superset/utils/oauth2.py)
    participant SQLAlchemy as create_engine (sqlalchemy)
    
    Database->>SSH: Create SSH tunnel if configured
    Database->>EngineSpec: adjust_engine_params(uri, catalog, schema)
    EngineSpec->>EngineSpec: Modify URI for catalog/schema
    EngineSpec-->>Database: Modified URI + connect_args
    Database->>OAuth2: get_oauth2_access_token()
    Database->>EngineSpec: get_prequeries(catalog, schema)
    Database->>SQLAlchemy: create_engine(uri, **engine_kwargs)
    SQLAlchemy-->>Database: Engine instance
```

**Sources:** [superset/models/core.py:425-550](), [superset/db_engine_specs/base.py:820-836](), [superset/utils/oauth2.py:46](), [superset/extensions/ssh.py:18]()

### Catalog and Schema Support

Different databases have different hierarchies. Engine specs handle these differences via methods like `get_schema_from_engine_params` [superset/db_engine_specs/base.py:852-865]().

| Database | Hierarchy | Implementation Detail |
|----------|-----------|-----------------------|
| PostgreSQL | Database → Schema → Table | URI database = catalog, schema via search_path [superset/db_engine_specs/postgres.py:307-322]() |
| BigQuery | Project → Dataset → Table | Project in URI, dataset appended [superset/db_engine_specs/bigquery.py:142]() |
| Trino/Presto | Catalog → Schema → Table | Catalog/schema in URI path [superset/db_engine_specs/presto.py:327-352]() |
| Hive | Schema → Table | Schema in URI database field [superset/db_engine_specs/hive.py:267-278]() |

**Sources:** [superset/db_engine_specs/postgres.py:307-322](), [superset/db_engine_specs/bigquery.py:142](), [superset/db_engine_specs/presto.py:327-352](), [superset/db_engine_specs/hive.py:267-278]()

---

## SQL Dialect and Type Mappings

Engine specs handle database-specific SQL dialect differences and type mappings between database types and SQLAlchemy types.

### Column Type Mappings

Each engine spec defines `column_type_mappings` [superset/db_engine_specs/base.py:107-111]() to map database-specific type names to SQLAlchemy types:

| Engine Spec | Example Mappings |
|-------------|------------------|
| PostgreSQL | `double precision` → `DOUBLE_PRECISION()`, `json` → `JSON()` [superset/db_engine_specs/postgres.py:221-242]() |
| Trino/Presto | `tinyint` → `TinyInteger()`, `row` → `Row()`, `array` → `Array()` [superset/db_engine_specs/presto.py:175-253]() |
| MySQL | `mediumtext` → `MEDIUMTEXT()`, `bit` → `BIT()` [superset/db_engine_specs/mysql.py:79-130]() |

### Time Grain Expressions

Engine specs define SQL expressions for time-based grouping through `_time_grain_expressions` [superset/db_engine_specs/base.py:366-380]():

| Time Grain | PostgreSQL | BigQuery | Trino |
|------------|-----------|----------|-------|
| SECOND | `DATE_TRUNC('second', {col})` [superset/db_engine_specs/postgres.py:175]() | `TIMESTAMP_SECONDS(...)` [superset/db_engine_specs/bigquery.py:206]() | `date_trunc('second', {col})` [superset/db_engine_specs/databricks.py:207]() |
| HOUR | `DATE_TRUNC('hour', {col})` [superset/db_engine_specs/postgres.py:178]() | `{func}({col}, HOUR)` [superset/db_engine_specs/bigquery.py:209]() | `date_trunc('hour', {col})` [superset/db_engine_specs/databricks.py:209]() |

**Sources:** [superset/db_engine_specs/base.py:107-111](), [superset/db_engine_specs/base.py:366-380](), [superset/db_engine_specs/postgres.py:175-180](), [superset/db_engine_specs/bigquery.py:206-209](), [superset/db_engine_specs/databricks.py:207-209]()

---

## OAuth2 Support

Engine specs can support OAuth2 authentication [superset/db_engine_specs/base.py:479-622](). This is primarily used for cloud data warehouses like BigQuery, Snowflake, and Google Sheets.

### OAuth2 Implementation in Specs

- **Google Sheets:** Implements `get_oauth2_authorization_uri` with Google-specific parameters like `access_type=offline` [superset/db_engine_specs/gsheets.py:158-194]().
- **Trino:** Implements `needs_oauth2` to catch HTTP 401 errors [superset/db_engine_specs/trino.py:169-181]().

```mermaid
sequenceDiagram
    participant Database as Database (superset/models/core.py)
    participant EngineSpec as BaseEngineSpec (superset/db_engine_specs/base.py)
    participant OAuth2 as OAuth2Utils (superset/utils/oauth2.py)
    
    Database->>OAuth2: check_for_oauth2()
    OAuth2->>EngineSpec: get_oauth2_authorization_uri()
    EngineSpec-->>Database: Authorization URI
```

**Sources:** [superset/models/core.py:90-94](), [superset/db_engine_specs/gsheets.py:158-194](), [superset/utils/oauth2.py:46]()

---

## Custom Error Handling

Engine specs define `custom_errors` to provide user-friendly error messages by matching database exception strings against regex patterns [superset/db_engine_specs/base.py:1568-1656]().

### Custom Error Examples

**PostgreSQL:**
Matches `role "(?P<username>.*?)" does not exist` to `SupersetErrorType.CONNECTION_INVALID_USERNAME_ERROR` [superset/db_engine_specs/postgres.py:54-57]().

**BigQuery:**
Matches `Access Denied: Project (?P<project_name>.+?)` to `SupersetErrorType.CONNECTION_DATABASE_PERMISSIONS_ERROR` [superset/db_engine_specs/bigquery.py:86-89]().

**Sources:** [superset/db_engine_specs/base.py:1568-1656](), [superset/db_engine_specs/postgres.py:54-57](), [superset/db_engine_specs/bigquery.py:86-89]()

---

## SSH Tunnel Support

The `Database` model manages SSH tunnels through the `ssh_manager_factory` [superset/models/core.py:77](). While most databases support tunneling, some like BigQuery explicitly disable it via `disable_ssh_tunneling = True` [superset/db_engine_specs/bigquery.py:138]().

**Sources:** [superset/models/core.py:444-465](), [superset/db_engine_specs/bigquery.py:138]()

---

## Integration with Database Model

The `Database` model [superset/models/core.py:173]() is the primary consumer of engine specs.

| Method | Engine Spec Usage |
|--------|------------------|
| `get_sqla_engine()` | Calls `adjust_engine_params()` and `impersonate_user()` [superset/models/core.py:425-550]() |
| `get_df()` | Uses spec's `fetch_data()` and `column_type_mutators` [superset/models/core.py:761-801]() |
| `get_columns()` | Calls `get_columns()` from spec to fetch metadata [superset/models/core.py:927-1016]() |
| `extract_errors()` | Calls `spec.extract_errors(ex)` to format database errors [superset/models/core.py:1671]() |

**Sources:** [superset/models/core.py:425-1671]()

---

# Page: Query Context and Execution

# Query Context and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/using-superset/embedding.mdx](docs/docs/using-superset/embedding.mdx)
- [superset-core/src/superset_core/semantic_layers/types.py](superset-core/src/superset_core/semantic_layers/types.py)
- [superset/charts/client_processing.py](superset/charts/client_processing.py)
- [superset/charts/data/api.py](superset/charts/data/api.py)
- [superset/charts/data/dashboard_filter_context.py](superset/charts/data/dashboard_filter_context.py)
- [superset/charts/data/form_data.py](superset/charts/data/form_data.py)
- [superset/charts/schemas.py](superset/charts/schemas.py)
- [superset/commands/chart/data/streaming_export_command.py](superset/commands/chart/data/streaming_export_command.py)
- [superset/commands/database/ssh_tunnel/exceptions.py](superset/commands/database/ssh_tunnel/exceptions.py)
- [superset/commands/database/uploaders/columnar_reader.py](superset/commands/database/uploaders/columnar_reader.py)
- [superset/commands/sql_lab/streaming_export_command.py](superset/commands/sql_lab/streaming_export_command.py)
- [superset/commands/streaming_export/base.py](superset/commands/streaming_export/base.py)
- [superset/common/chart_data.py](superset/common/chart_data.py)
- [superset/common/query_actions.py](superset/common/query_actions.py)
- [superset/common/query_context.py](superset/common/query_context.py)
- [superset/common/query_context_processor.py](superset/common/query_context_processor.py)
- [superset/common/query_object.py](superset/common/query_object.py)
- [superset/common/tabular_query.py](superset/common/tabular_query.py)
- [superset/daos/base.py](superset/daos/base.py)
- [superset/daos/database.py](superset/daos/database.py)
- [superset/daos/exceptions.py](superset/daos/exceptions.py)
- [superset/dataframe.py](superset/dataframe.py)
- [superset/datasource/schemas.py](superset/datasource/schemas.py)
- [superset/explorables/base.py](superset/explorables/base.py)
- [superset/mcp_service/dataset/dataset_utils.py](superset/mcp_service/dataset/dataset_utils.py)
- [superset/mcp_service/dataset/tool/__init__.py](superset/mcp_service/dataset/tool/__init__.py)
- [superset/mcp_service/dataset/tool/create_dataset.py](superset/mcp_service/dataset/tool/create_dataset.py)
- [superset/mcp_service/dataset/tool/query_dataset.py](superset/mcp_service/dataset/tool/query_dataset.py)
- [superset/mcp_service/dataset/tool/update_dataset_metric.py](superset/mcp_service/dataset/tool/update_dataset_metric.py)
- [superset/mcp_service/semantic_layer/tool/get_table.py](superset/mcp_service/semantic_layer/tool/get_table.py)
- [superset/mcp_service/utils/query_utils.py](superset/mcp_service/utils/query_utils.py)
- [superset/result_set.py](superset/result_set.py)
- [superset/semantic_layers/mapper.py](superset/semantic_layers/mapper.py)
- [superset/superset_typing.py](superset/superset_typing.py)
- [superset/tasks/async_queries.py](superset/tasks/async_queries.py)
- [superset/utils/csv.py](superset/utils/csv.py)
- [superset/utils/error_sanitization.py](superset/utils/error_sanitization.py)
- [superset/utils/excel.py](superset/utils/excel.py)
- [superset/utils/json.py](superset/utils/json.py)
- [superset/utils/pandas_postprocessing/__init__.py](superset/utils/pandas_postprocessing/__init__.py)
- [superset/utils/pandas_postprocessing/boxplot.py](superset/utils/pandas_postprocessing/boxplot.py)
- [superset/utils/pandas_postprocessing/pivot.py](superset/utils/pandas_postprocessing/pivot.py)
- [superset/utils/pandas_postprocessing/resample.py](superset/utils/pandas_postprocessing/resample.py)
- [superset/utils/pandas_postprocessing/rolling.py](superset/utils/pandas_postprocessing/rolling.py)
- [superset/utils/pandas_postprocessing/select.py](superset/utils/pandas_postprocessing/select.py)
- [superset/views/error_handling.py](superset/views/error_handling.py)
- [tests/integration_tests/charts/data/api_tests.py](tests/integration_tests/charts/data/api_tests.py)
- [tests/integration_tests/dao/base_dao_test.py](tests/integration_tests/dao/base_dao_test.py)
- [tests/integration_tests/dao/conftest.py](tests/integration_tests/dao/conftest.py)
- [tests/integration_tests/query_context_tests.py](tests/integration_tests/query_context_tests.py)
- [tests/integration_tests/result_set_tests.py](tests/integration_tests/result_set_tests.py)
- [tests/unit_tests/charts/dao/dao_tests.py](tests/unit_tests/charts/dao/dao_tests.py)
- [tests/unit_tests/charts/data/form_data_test.py](tests/unit_tests/charts/data/form_data_test.py)
- [tests/unit_tests/charts/data/malformed_adhoc_metric_test.py](tests/unit_tests/charts/data/malformed_adhoc_metric_test.py)
- [tests/unit_tests/charts/test_chart_data_api.py](tests/unit_tests/charts/test_chart_data_api.py)
- [tests/unit_tests/charts/test_client_processing.py](tests/unit_tests/charts/test_client_processing.py)
- [tests/unit_tests/charts/test_dashboard_filter_context.py](tests/unit_tests/charts/test_dashboard_filter_context.py)
- [tests/unit_tests/charts/test_schemas.py](tests/unit_tests/charts/test_schemas.py)
- [tests/unit_tests/commands/chart/streaming_export_command_test.py](tests/unit_tests/commands/chart/streaming_export_command_test.py)
- [tests/unit_tests/commands/databases/columnar_reader_test.py](tests/unit_tests/commands/databases/columnar_reader_test.py)
- [tests/unit_tests/commands/sql_lab/streaming_export_command_test.py](tests/unit_tests/commands/sql_lab/streaming_export_command_test.py)
- [tests/unit_tests/common/test_query_actions.py](tests/unit_tests/common/test_query_actions.py)
- [tests/unit_tests/common/test_query_actions_drill_detail.py](tests/unit_tests/common/test_query_actions_drill_detail.py)
- [tests/unit_tests/common/test_query_context_processor.py](tests/unit_tests/common/test_query_context_processor.py)
- [tests/unit_tests/dao/base_dao_test.py](tests/unit_tests/dao/base_dao_test.py)
- [tests/unit_tests/daos/test_base_relationship_filters.py](tests/unit_tests/daos/test_base_relationship_filters.py)
- [tests/unit_tests/dashboards/dao_tests.py](tests/unit_tests/dashboards/dao_tests.py)
- [tests/unit_tests/dataframe_test.py](tests/unit_tests/dataframe_test.py)
- [tests/unit_tests/mcp_service/chart/tool/test_get_chart_info.py](tests/unit_tests/mcp_service/chart/tool/test_get_chart_info.py)
- [tests/unit_tests/mcp_service/dataset/tool/test_create_dataset.py](tests/unit_tests/mcp_service/dataset/tool/test_create_dataset.py)
- [tests/unit_tests/mcp_service/dataset/tool/test_query_dataset.py](tests/unit_tests/mcp_service/dataset/tool/test_query_dataset.py)
- [tests/unit_tests/mcp_service/dataset/tool/test_update_dataset_metric.py](tests/unit_tests/mcp_service/dataset/tool/test_update_dataset_metric.py)
- [tests/unit_tests/pandas_postprocessing/test_boxplot.py](tests/unit_tests/pandas_postprocessing/test_boxplot.py)
- [tests/unit_tests/pandas_postprocessing/test_pivot.py](tests/unit_tests/pandas_postprocessing/test_pivot.py)
- [tests/unit_tests/pandas_postprocessing/test_resample.py](tests/unit_tests/pandas_postprocessing/test_resample.py)
- [tests/unit_tests/pandas_postprocessing/test_rolling.py](tests/unit_tests/pandas_postprocessing/test_rolling.py)
- [tests/unit_tests/pandas_postprocessing/test_select.py](tests/unit_tests/pandas_postprocessing/test_select.py)
- [tests/unit_tests/queries/query_object_test.py](tests/unit_tests/queries/query_object_test.py)
- [tests/unit_tests/result_set_test.py](tests/unit_tests/result_set_test.py)
- [tests/unit_tests/semantic_layers/mapper_test.py](tests/unit_tests/semantic_layers/mapper_test.py)
- [tests/unit_tests/tasks/test_async_queries.py](tests/unit_tests/tasks/test_async_queries.py)
- [tests/unit_tests/utils/csv_tests.py](tests/unit_tests/utils/csv_tests.py)
- [tests/unit_tests/utils/excel_tests.py](tests/unit_tests/utils/excel_tests.py)
- [tests/unit_tests/utils/json_tests.py](tests/unit_tests/utils/json_tests.py)
- [tests/unit_tests/utils/test_error_sanitization.py](tests/unit_tests/utils/test_error_sanitization.py)
- [tests/unit_tests/views/test_error_handling.py](tests/unit_tests/views/test_error_handling.py)

</details>



## Purpose and Scope

This document covers the `QueryContext` and `QueryObject` system in Apache Superset (`superset/common/`), which serves as the core engine for query processing, execution, caching, and pandas-based post-processing. It also outlines result formatting, export mechanisms, and the Semantic Layer abstraction (`superset/semantic_layers/`) for custom dimensions and metrics.

For deep technical details about SQL parsing, the `sqlglot`-based `SQLScript`/`BaseSQLStatement` abstractions, custom database dialects, Jinja templating, RLS AST transformers, and SQL Lab execution, see [SQL Parsing and Dialects](#4.3.1).

Sources: [superset/common/query_context.py:1-50](), [superset/common/query_object.py:1-50]()

## Query Context Architecture

The `QueryContext` acts as the primary container for all data needed to execute a query for a visualization. It encapsulates one or more `QueryObject` instances, datasource references, and metadata for result formatting and caching.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["User Chart Request"]
        Dataset["Dataset Metadata"]
        Cache["Query Cache"]
    end

    subgraph "Code Entity Space"
        QC["QueryContext superset/common/query_context.py"]
        QCP["QueryContextProcessor superset/common/query_context_processor.py"]
        QO["QueryObject superset/common/query_object.py"]
        BD["BaseDatasource superset/connectors/sqla/models.py"]
        QCM["QueryCacheManager superset/common/utils/query_cache_manager.py"]
    end

    UserRequest --> QC
    QC --> QCP
    QCP --> QO
    QO --> BD
    QCP --> QCM
```
Sources: [superset/common/query_context.py:69-73](), [superset/common/query_context_processor.py:76-88](), [superset/common/query_object.py:70-71]()

### Query Execution Flow

The `QueryContextProcessor` orchestrates the lifecycle of a query, from cache lookup to database execution and pandas post-processing.

```mermaid
graph TD
    subgraph "Request Handling"
        API["ChartDataRestApi.data superset/charts/data/api.py"]
        Cmd["ChartDataCommand superset/commands/chart/data/get_data_command.py"]
    end

    subgraph "Processing Pipeline"
        QCP_DF["get_df_payload_result superset/common/query_context_processor.py"]
        Validate["query_obj.validate"]
        CacheCheck["QueryCacheManager.get"]
        Exec["get_query_result"]
    end

    subgraph "Data Access"
        SQLA["SqlaTable.query superset/connectors/sqla/models.py"]
        Parse["sqlglot.parse superset/sql/parse.py"]
    end

    API --> Cmd
    Cmd --> QCP_DF
    QCP_DF --> Validate
    Validate --> CacheCheck
    CacheCheck -- "Miss" --> Exec
    Exec --> SQLA
    SQLA --> Parse
```
Sources: [superset/charts/data/api.py:77-88](), [superset/common/query_context_processor.py:98-136](), [superset/sql/parse.py:29-39]()

## Query Execution and Pandas Post-Processing

Once raw query results are fetched from the database, the `QueryContextProcessor` converts them into pandas DataFrames or Arrow tables. Post-processing operations—such as pivoting, rolling up grouping sets, sorting, and contribution calculations—are applied using pandas utility modules (`superset/charts/client_processing.py`).

Sources: [superset/common/query_context_processor.py:116-150](), [superset/charts/client_processing.py:1-35]()

## Caching Strategy

Superset implements a multi-layered caching strategy managed by the `QueryCacheManager` ([superset/common/utils/query_cache_manager.py]()). 

1. **Cache Key Generation**: A unique hash is generated based on the `QueryObject` [superset/common/query_context_processor.py:106](), incorporating user impersonation details and applied filters [superset/utils/cache_keys.py:26-30]().
2. **Cache Regions**: Data is stored under `CacheRegion.DATA` [superset/common/query_context_processor.py:41]().
3. **Applied Filters**: If a cache entry is loaded but missing required applied filter metadata, it is treated as a cache miss to ensure filters are properly enforced.
4. **Timeouts**: The system respects `CACHE_DISABLED_TIMEOUT` to bypass caching when requested [superset/constants.py:41]().

Sources: [superset/common/query_context_processor.py:39-53](), [superset/constants.py:41-41](), [superset/utils/cache_keys.py:26-30]()

## Result Formatting and Export

After execution and post-processing, the result handler transforms data frames into the requested `ChartDataResultFormat` (JSON records, CSV, or XLSX). 
- **JSON**: Serializes records while handling large integer overflow (converting integers exceeding `JS_MAX_INTEGER` to strings) [superset/result_set.py:1-35]().
- **CSV/XLSX**: Escapes and encodes exports using configured options (e.g., `utf-8-sig` encoding with BOM for proper spreadsheet compatibility) [superset/common/query_context_processor.py:132-176]().

Sources: [superset/common/query_context_processor.py:132-176](), [superset/result_set.py:1-35]()

## Semantic Layer Abstraction

The Semantic Layer (`superset/semantic_layers/`) provides an abstraction for custom dimensions and metrics. The mapper module (`superset/semantic_layers/mapper.py`) translates `QueryObject` requests into semantic queries against underlying semantic views, enabling complex business logic definitions and validation.

Sources: [superset/semantic_layers/mapper.py:45-68]()

## SQL Parsing and Dialects

Superset leverages `sqlglot` for dialect-aware SQL parsing and transpilation. 

For full details on `superset/sql/`, custom dialects (Firebolt, DB2, Dremio, OpenSearch, StarRocks, Vertica), Jinja templating, and RLS AST transformers, see [SQL Parsing and Dialects](#4.3.1).

Sources: [superset/common/query_object.py:39-40]()

---

# Page: SQL Parsing and Dialects

# SQL Parsing and Dialects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [superset-frontend/src/database/actions.test.ts](superset-frontend/src/database/actions.test.ts)
- [superset-frontend/src/database/actions.ts](superset-frontend/src/database/actions.ts)
- [superset-frontend/src/database/reducers.ts](superset-frontend/src/database/reducers.ts)
- [superset-frontend/src/database/types.ts](superset-frontend/src/database/types.ts)
- [superset/commands/database/validate_sql.py](superset/commands/database/validate_sql.py)
- [superset/commands/sql_lab/estimate.py](superset/commands/sql_lab/estimate.py)
- [superset/commands/sql_lab/results.py](superset/commands/sql_lab/results.py)
- [superset/connectors/sqla/models.py](superset/connectors/sqla/models.py)
- [superset/db_engine_specs/base.py](superset/db_engine_specs/base.py)
- [superset/db_engine_specs/bigquery.py](superset/db_engine_specs/bigquery.py)
- [superset/db_engine_specs/postgres.py](superset/db_engine_specs/postgres.py)
- [superset/db_engine_specs/snowflake.py](superset/db_engine_specs/snowflake.py)
- [superset/extensions/__init__.py](superset/extensions/__init__.py)
- [superset/jinja_context.py](superset/jinja_context.py)
- [superset/migrations/versions/2026-07-31_10-00_16755d4ca4ae_drop__customer_location_uc_take_2.py](superset/migrations/versions/2026-07-31_10-00_16755d4ca4ae_drop__customer_location_uc_take_2.py)
- [superset/models/helpers.py](superset/models/helpers.py)
- [superset/models/sql_lab.py](superset/models/sql_lab.py)
- [superset/sql/dialects/__init__.py](superset/sql/dialects/__init__.py)
- [superset/sql/dialects/db2.py](superset/sql/dialects/db2.py)
- [superset/sql/dialects/dremio.py](superset/sql/dialects/dremio.py)
- [superset/sql/dialects/firebolt.py](superset/sql/dialects/firebolt.py)
- [superset/sql/dialects/opensearch.py](superset/sql/dialects/opensearch.py)
- [superset/sql/dialects/starrocks.py](superset/sql/dialects/starrocks.py)
- [superset/sql/dialects/vertica.py](superset/sql/dialects/vertica.py)
- [superset/sql/parse.py](superset/sql/parse.py)
- [superset/sql_lab.py](superset/sql_lab.py)
- [superset/sql_validators/presto_db.py](superset/sql_validators/presto_db.py)
- [superset/sqllab/api.py](superset/sqllab/api.py)
- [superset/sqllab/query_render.py](superset/sqllab/query_render.py)
- [superset/sqllab/schemas.py](superset/sqllab/schemas.py)
- [superset/utils/core.py](superset/utils/core.py)
- [superset/utils/database.py](superset/utils/database.py)
- [superset/utils/rls.py](superset/utils/rls.py)
- [superset/views/sql_lab/schemas.py](superset/views/sql_lab/schemas.py)
- [tests/integration_tests/cache_tests.py](tests/integration_tests/cache_tests.py)
- [tests/integration_tests/conftest.py](tests/integration_tests/conftest.py)
- [tests/integration_tests/datasource_tests.py](tests/integration_tests/datasource_tests.py)
- [tests/integration_tests/db_engine_specs/base_engine_spec_tests.py](tests/integration_tests/db_engine_specs/base_engine_spec_tests.py)
- [tests/integration_tests/db_engine_specs/bigquery_tests.py](tests/integration_tests/db_engine_specs/bigquery_tests.py)
- [tests/integration_tests/sql_lab/api_tests.py](tests/integration_tests/sql_lab/api_tests.py)
- [tests/integration_tests/sql_lab/commands_tests.py](tests/integration_tests/sql_lab/commands_tests.py)
- [tests/integration_tests/sql_lab/test_execute_sql_statements.py](tests/integration_tests/sql_lab/test_execute_sql_statements.py)
- [tests/integration_tests/sqla_models_tests.py](tests/integration_tests/sqla_models_tests.py)
- [tests/integration_tests/sqllab_tests.py](tests/integration_tests/sqllab_tests.py)
- [tests/integration_tests/utils_tests.py](tests/integration_tests/utils_tests.py)
- [tests/unit_tests/commands/databases/validate_sql_test.py](tests/unit_tests/commands/databases/validate_sql_test.py)
- [tests/unit_tests/commands/sql_lab/test_estimate.py](tests/unit_tests/commands/sql_lab/test_estimate.py)
- [tests/unit_tests/connectors/sqla/models_test.py](tests/unit_tests/connectors/sqla/models_test.py)
- [tests/unit_tests/db_engine_specs/test_base.py](tests/unit_tests/db_engine_specs/test_base.py)
- [tests/unit_tests/db_engine_specs/test_bigquery.py](tests/unit_tests/db_engine_specs/test_bigquery.py)
- [tests/unit_tests/db_engine_specs/test_postgres.py](tests/unit_tests/db_engine_specs/test_postgres.py)
- [tests/unit_tests/db_engine_specs/test_snowflake.py](tests/unit_tests/db_engine_specs/test_snowflake.py)
- [tests/unit_tests/jinja_context_test.py](tests/unit_tests/jinja_context_test.py)
- [tests/unit_tests/models/helpers_test.py](tests/unit_tests/models/helpers_test.py)
- [tests/unit_tests/models/sql_lab_test.py](tests/unit_tests/models/sql_lab_test.py)
- [tests/unit_tests/models/test_time_filter_timezone.py](tests/unit_tests/models/test_time_filter_timezone.py)
- [tests/unit_tests/sql/dialects/db2_tests.py](tests/unit_tests/sql/dialects/db2_tests.py)
- [tests/unit_tests/sql/dialects/dremio_tests.py](tests/unit_tests/sql/dialects/dremio_tests.py)
- [tests/unit_tests/sql/dialects/opensearch_tests.py](tests/unit_tests/sql/dialects/opensearch_tests.py)
- [tests/unit_tests/sql/dialects/vertica_tests.py](tests/unit_tests/sql/dialects/vertica_tests.py)
- [tests/unit_tests/sql/parse_tests.py](tests/unit_tests/sql/parse_tests.py)
- [tests/unit_tests/sql/test_firebolt_dialect.py](tests/unit_tests/sql/test_firebolt_dialect.py)
- [tests/unit_tests/sql_lab_test.py](tests/unit_tests/sql_lab_test.py)
- [tests/unit_tests/sqllab/api_test.py](tests/unit_tests/sqllab/api_test.py)
- [tests/unit_tests/utils/test_core.py](tests/unit_tests/utils/test_core.py)
- [tests/unit_tests/utils/test_database.py](tests/unit_tests/utils/test_database.py)

</details>



## Purpose and Scope
This document provides a deep dive into Superset's SQL parsing, translation, templating, and execution subsystems housed primarily within `superset/sql/`, `superset/jinja_context.py`, and `superset/sql_lab.py`. Superset leverages `sqlglot` for robust, cross-dialect abstract syntax tree (AST) manipulation, table extraction, row-level security (RLS) injection, and SQL validation.

Sources: [superset/sql/parse.py:28-60](), [superset/jinja_context.py:17-48]()

---

## 1. Core Parsing Infrastructure (`superset/sql/`)

Superset abstracts raw SQL text into structured representations via `SQLScript` and `BaseSQLStatement` classes defined in `superset/sql/parse.py`. Before parsing any user-submitted script, Superset enforces a strict byte-length guard using `_check_script_length` to protect parser memory and CPU resources against denial-of-service payloads [superset/sql/parse.py:68-104]().

### SQLScript and BaseSQLStatement
* **`SQLScript`**: Represents a multi-statement SQL script. It splits scripts into individual statements, manages database-specific dialects, and aggregates table references across all statements.
* **`Table`**: A frozen, hashable dataclass representing a fully qualified table reference (`catalog`, `schema`, `table`) with automatic URL-safe escaping for special characters [tests/unit_tests/sql/parse_tests.py:57-73]().

```mermaid
graph TD
    subcode["Code Entity Space"]
        A["_check_script_length"] --> B["sqlglot.parse"]
        B --> C["SQLScript"]
        C --> D["BaseSQLStatement"]
        D --> E["Table"]
    end
    
    sub_natural["Natural Language Space"]
        NL1["Byte-length Guard"] --> NL2["Dialect-aware Parsing"] --> NL3["Statement Decomposition"] --> NL4["Table Extraction"]
    end

    NL1 -.-> A
    NL2 -.-> B
    NL3 -.-> C
    NL4 -.-> E

    style subcode fill:none
    style sub_natural fill:none
```
Sources: [superset/sql/parse.py:68-104](), [tests/unit_tests/sql/parse_tests.py:57-73]()

---

## 2. Custom Dialects and Engine Mapping

Superset maps SQLAlchemy database engine specifications (`BaseEngineSpec` subclasses) to `sqlglot` dialects via the `SQLGLOT_DIALECTS` dictionary [superset/sql/parse.py:107-171](). 

While `sqlglot` provides built-in support for major engines (PostgreSQL, Snowflake, BigQuery, Presto, Trino, MySQL, etc.), Superset implements custom dialects in `superset/sql/dialects/` to handle engine-specific syntax variations, type casting rules, and tokenizers.

### Custom Dialect Implementations
* **Firebolt**: Handles Firebolt-specific DDL/DML syntax and data types (`superset/sql/dialects/firebolt.py`).
* **DB2**: Manages IBM DB2 specific identifier quoting and scalar functions (`superset/sql/dialects/db2.py`).
* **Dremio**: Accommodates Dremio's flavor of Apache Arrow Flight SQL (`superset/sql/dialects/dremio.py`).
* **OpenSearch**: Adapts SQL-to-OpenSearch query DSL mapping (`superset/sql/dialects/opensearch.py`).
* **StarRocks**: Supports StarRocks analytical extensions (`superset/sql/dialects/starrocks.py`).
* **Vertica**: Handles Vertica-specific analytic clauses and date functions (`superset/sql/dialects/vertica.py`).

```mermaid
graph TD
    DB["DatabaseEngineSpec"] --> M["SQLGLOT_DIALECTS Lookup"]
    M -->|Built-in| SGL["sqlglot.dialects.Dialects"]
    M -->|Custom| CD["superset/sql/dialects/*"]
    CD --> FB["Firebolt"]
    CD --> DB2["DB2"]
    CD --> DR["Dremio"]
    CD --> OS["OpenSearch"]
    CD --> SR["StarRocks"]
    CD --> VT["Vertica"]

    style DB fill:none
    style M fill:none
    style SGL fill:none
    style CD fill:none
    style FB fill:none
    style DB2 fill:none
    style DR fill:none
    style OS fill:none
    style SR fill:none
    style VT fill:none
```
Sources: [superset/sql/parse.py:107-171](), [superset/sql/dialects/firebolt.py](), [superset/sql/dialects/db2.py](), [superset/sql/dialects/dremio.py](), [superset/sql/dialects/opensearch.py]()

---

## 3. Jinja Templating in SQL Lab and Datasets

SQL queries in SQL Lab and virtual datasets support Jinja templating, processed via `JinjaTemplateProcessor` backed by a sandboxed Jinja environment (`SandboxedEnvironment`) [superset/jinja_context.py:32-45]().

### Security and Safe Containers
To prevent SQL injection while allowing dynamic template expansion, Superset implements safe collection wrappers:
* **`SQLSafeList`**: Joins dialect-escaped list elements with `", "` without wrapping strings in unescaped external quotation marks [superset/jinja_context.py:121-143]().
* **`SQLSafeDict`**: Mirrors `SQLSafeList` for dictionary mappings [superset/jinja_context.py:145-164]().
* **`ExtraCache`**: Exposes context macros such as `filter_values()`, `get_filters()`, and custom user attributes (`g.user`) [superset/jinja_context.py:185-]().

```mermaid
graph TD
    subcode["Code Entity Space"]
        A["JinjaTemplateProcessor"] --> B["SandboxedEnvironment"]
        B --> C["ExtraCache"]
        C --> D["SQLSafeList"]
        C --> E["SQLSafeDict"]
    end

    sub_natural["Natural Language Space"]
        NL1["Template Rendering"] --> NL2["Security Sandbox"] --> NL3["Context Macro Injection"] --> NL4["Safe SQL Interop"]
    end

    NL1 -.-> A
    NL2 -.-> B
    NL3 -.-> C
    NL4 -.-> D

    style subcode fill:none
    style sub_natural fill:none
```
Sources: [superset/jinja_context.py:32-45](), [superset/jinja_context.py:121-164]()

---

## 4. Row-Level Security (RLS) AST Transformers

Row-Level Security (RLS) filters are applied dynamically to queries via AST manipulation using `sqlglot` or SQLAlchemy visitor patterns. 

When a dataset is queried, `superset/utils/rls.py` retrieves applicable RLS rules for the current user and roles. It then parses the dataset query, injects predicate clauses into the `WHERE` (or `HAVING`) scope of the abstract syntax tree, and recompiles the query back into the target database dialect.

Sources: [superset/models/helpers.py:159](), [superset/utils/rls.py]()

---

## 5. SQL Validation and SQL Lab Execution

### SQL Validation
Superset validates clauses and expressions using `has_aggregate()` and expression validators [superset/sql/parse.py:174-197](). `has_aggregate` parses expressions like `SELECT {expression}` under the appropriate dialect to detect aggregate functions while safely ignoring windowed aggregates (`SUM(x) OVER (...)`) that do not collapse rows [superset/sql/parse.py:174-197]().

### SQL Lab Execution Dataflow
When a user executes a query in SQL Lab:
1. The request hits the SQL Lab API (`superset/sqllab/api.py`).
2. The asynchronous Celery task `get_sql_results` processes the query [superset/sql_lab.py:181-191]().
3. Jinja templating is rendered using `process_jinja_sql` [superset/models/sql_lab.py:97-104]().
4. Row-level security predicates are injected.
5. The statement blocks are built and executed against the target database via SQLAlchemy / DBAPI [superset/sql/execution/executor.py]().
6. Results are stored in the results backend (e.g., Redis, S3) and returned to the client.

```mermaid
graph TD
    API["superset/sqllab/api.py"] --> Task["sql_lab.get_sql_results"]
    Task --> Jinja["process_jinja_sql"]
    Jinja --> RLS["apply_rls Predicate Injection"]
    RLS --> Parse["SQLScript / BaseSQLStatement Validation"]
    Parse --> Exec["build_statement_blocks & Execution"]
    Exec --> DB[(Target Database)]
    DB --> RB[(Results Backend)]

    style API fill:none
    style Task fill:none
    style Jinja fill:none
    style RLS fill:none
    style Parse fill:none
    style Exec fill:none
    style DB fill:none
    style RB fill:none
```
Sources: [superset/sql/parse.py:174-197](), [superset/models/sql_lab.py:97-104](), [superset/sql_lab.py:181-191]()

---

# Page: REST APIs and Command Pattern

# REST APIs and Command Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check-openapi-spec-drift.yml](.github/workflows/check-openapi-spec-drift.yml)
- [docs/admin_docs/configuration/configuring-superset.mdx](docs/admin_docs/configuration/configuring-superset.mdx)
- [docs/admin_docs/configuration/theming.mdx](docs/admin_docs/configuration/theming.mdx)
- [docs/docs/using-superset/sql-templating.mdx](docs/docs/using-superset/sql-templating.mdx)
- [docs/sip/authenticated-encryption-at-rest.md](docs/sip/authenticated-encryption-at-rest.md)
- [docs/static/resources/openapi.json](docs/static/resources/openapi.json)
- [superset-frontend/plugins/plugin-chart-echarts/src/components/Echart.test.tsx](superset-frontend/plugins/plugin-chart-echarts/src/components/Echart.test.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/components/Echart.tsx](superset-frontend/plugins/plugin-chart-echarts/src/components/Echart.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/test/components/Echart.test.tsx](superset-frontend/plugins/plugin-chart-echarts/test/components/Echart.test.tsx)
- [superset-frontend/src/features/databases/UploadDataModel/UploadDataModal.test.tsx](superset-frontend/src/features/databases/UploadDataModel/UploadDataModal.test.tsx)
- [superset-frontend/src/features/databases/UploadDataModel/index.tsx](superset-frontend/src/features/databases/UploadDataModel/index.tsx)
- [superset/charts/api.py](superset/charts/api.py)
- [superset/cli/examples.py](superset/cli/examples.py)
- [superset/cli/importexport.py](superset/cli/importexport.py)
- [superset/cli/update.py](superset/cli/update.py)
- [superset/commands/chart/export.py](superset/commands/chart/export.py)
- [superset/commands/chart/importers/v1/utils.py](superset/commands/chart/importers/v1/utils.py)
- [superset/commands/dashboard/copy.py](superset/commands/dashboard/copy.py)
- [superset/commands/dashboard/delete.py](superset/commands/dashboard/delete.py)
- [superset/commands/dashboard/exceptions.py](superset/commands/dashboard/exceptions.py)
- [superset/commands/dashboard/export.py](superset/commands/dashboard/export.py)
- [superset/commands/dashboard/importers/v1/utils.py](superset/commands/dashboard/importers/v1/utils.py)
- [superset/commands/database/create.py](superset/commands/database/create.py)
- [superset/commands/database/exceptions.py](superset/commands/database/exceptions.py)
- [superset/commands/database/export.py](superset/commands/database/export.py)
- [superset/commands/database/importers/v1/utils.py](superset/commands/database/importers/v1/utils.py)
- [superset/commands/database/sync_permissions.py](superset/commands/database/sync_permissions.py)
- [superset/commands/database/update.py](superset/commands/database/update.py)
- [superset/commands/database/uploaders/base.py](superset/commands/database/uploaders/base.py)
- [superset/commands/database/uploaders/csv_reader.py](superset/commands/database/uploaders/csv_reader.py)
- [superset/commands/database/uploaders/excel_reader.py](superset/commands/database/uploaders/excel_reader.py)
- [superset/commands/dataset/exceptions.py](superset/commands/dataset/exceptions.py)
- [superset/commands/dataset/export.py](superset/commands/dataset/export.py)
- [superset/commands/dataset/importers/v1/utils.py](superset/commands/dataset/importers/v1/utils.py)
- [superset/commands/dataset/update.py](superset/commands/dataset/update.py)
- [superset/commands/export/models.py](superset/commands/export/models.py)
- [superset/commands/importers/v1/examples.py](superset/commands/importers/v1/examples.py)
- [superset/commands/importers/v1/utils.py](superset/commands/importers/v1/utils.py)
- [superset/commands/query/export.py](superset/commands/query/export.py)
- [superset/commands/tag/export.py](superset/commands/tag/export.py)
- [superset/commands/theme/export.py](superset/commands/theme/export.py)
- [superset/constants.py](superset/constants.py)
- [superset/daos/chart.py](superset/daos/chart.py)
- [superset/daos/dashboard.py](superset/daos/dashboard.py)
- [superset/daos/dataset.py](superset/daos/dataset.py)
- [superset/daos/report.py](superset/daos/report.py)
- [superset/dashboards/api.py](superset/dashboards/api.py)
- [superset/dashboards/schemas.py](superset/dashboards/schemas.py)
- [superset/databases/api.py](superset/databases/api.py)
- [superset/databases/schemas.py](superset/databases/schemas.py)
- [superset/databases/ssh_tunnel/models.py](superset/databases/ssh_tunnel/models.py)
- [superset/datasets/api.py](superset/datasets/api.py)
- [superset/datasets/schemas.py](superset/datasets/schemas.py)
- [superset/db_engine_specs/redshift.py](superset/db_engine_specs/redshift.py)
- [superset/examples/data_loading.py](superset/examples/data_loading.py)
- [superset/examples/generic_loader.py](superset/examples/generic_loader.py)
- [superset/exceptions.py](superset/exceptions.py)
- [superset/extensions/ssh.py](superset/extensions/ssh.py)
- [superset/models/dashboard.py](superset/models/dashboard.py)
- [superset/models/slice.py](superset/models/slice.py)
- [superset/tasks/thumbnails.py](superset/tasks/thumbnails.py)
- [superset/utils/encrypt.py](superset/utils/encrypt.py)
- [superset/utils/screenshot_utils.py](superset/utils/screenshot_utils.py)
- [superset/utils/screenshots.py](superset/utils/screenshots.py)
- [superset/utils/ssh_tunnel.py](superset/utils/ssh_tunnel.py)
- [superset/utils/webdriver.py](superset/utils/webdriver.py)
- [tests/integration_tests/charts/api_tests.py](tests/integration_tests/charts/api_tests.py)
- [tests/integration_tests/charts/commands_tests.py](tests/integration_tests/charts/commands_tests.py)
- [tests/integration_tests/cli_tests.py](tests/integration_tests/cli_tests.py)
- [tests/integration_tests/dashboards/api_tests.py](tests/integration_tests/dashboards/api_tests.py)
- [tests/integration_tests/dashboards/commands_tests.py](tests/integration_tests/dashboards/commands_tests.py)
- [tests/integration_tests/databases/api_tests.py](tests/integration_tests/databases/api_tests.py)
- [tests/integration_tests/databases/commands/upload_test.py](tests/integration_tests/databases/commands/upload_test.py)
- [tests/integration_tests/databases/commands_tests.py](tests/integration_tests/databases/commands_tests.py)
- [tests/integration_tests/datasets/api_tests.py](tests/integration_tests/datasets/api_tests.py)
- [tests/integration_tests/datasets/commands_tests.py](tests/integration_tests/datasets/commands_tests.py)
- [tests/integration_tests/fixtures/importexport.py](tests/integration_tests/fixtures/importexport.py)
- [tests/integration_tests/thumbnails_tests.py](tests/integration_tests/thumbnails_tests.py)
- [tests/integration_tests/utils/encrypt_tests.py](tests/integration_tests/utils/encrypt_tests.py)
- [tests/unit_tests/charts/commands/importers/v1/import_test.py](tests/unit_tests/charts/commands/importers/v1/import_test.py)
- [tests/unit_tests/cli/update_test.py](tests/unit_tests/cli/update_test.py)
- [tests/unit_tests/commands/dashboard/export_test.py](tests/unit_tests/commands/dashboard/export_test.py)
- [tests/unit_tests/commands/databases/conftest.py](tests/unit_tests/commands/databases/conftest.py)
- [tests/unit_tests/commands/databases/csv_reader_test.py](tests/unit_tests/commands/databases/csv_reader_test.py)
- [tests/unit_tests/commands/databases/excel_reader_test.py](tests/unit_tests/commands/databases/excel_reader_test.py)
- [tests/unit_tests/commands/databases/sync_permissions_identity_test.py](tests/unit_tests/commands/databases/sync_permissions_identity_test.py)
- [tests/unit_tests/commands/databases/sync_permissions_test.py](tests/unit_tests/commands/databases/sync_permissions_test.py)
- [tests/unit_tests/commands/databases/update_test.py](tests/unit_tests/commands/databases/update_test.py)
- [tests/unit_tests/commands/dataset/update_test.py](tests/unit_tests/commands/dataset/update_test.py)
- [tests/unit_tests/commands/extra_asset_fields_test.py](tests/unit_tests/commands/extra_asset_fields_test.py)
- [tests/unit_tests/commands/importers/v1/utils_test.py](tests/unit_tests/commands/importers/v1/utils_test.py)
- [tests/unit_tests/dao/dashboard_test.py](tests/unit_tests/dao/dashboard_test.py)
- [tests/unit_tests/dao/dataset_test.py](tests/unit_tests/dao/dataset_test.py)
- [tests/unit_tests/daos/test_report_dao.py](tests/unit_tests/daos/test_report_dao.py)
- [tests/unit_tests/dashboards/commands/importers/v1/import_test.py](tests/unit_tests/dashboards/commands/importers/v1/import_test.py)
- [tests/unit_tests/dashboards/commands/importers/v1/utils_test.py](tests/unit_tests/dashboards/commands/importers/v1/utils_test.py)
- [tests/unit_tests/databases/api_test.py](tests/unit_tests/databases/api_test.py)
- [tests/unit_tests/databases/commands/importers/v1/import_test.py](tests/unit_tests/databases/commands/importers/v1/import_test.py)
- [tests/unit_tests/databases/schema_tests.py](tests/unit_tests/databases/schema_tests.py)
- [tests/unit_tests/datasets/api_tests.py](tests/unit_tests/datasets/api_tests.py)
- [tests/unit_tests/datasets/commands/export_test.py](tests/unit_tests/datasets/commands/export_test.py)
- [tests/unit_tests/datasets/commands/importers/v1/import_test.py](tests/unit_tests/datasets/commands/importers/v1/import_test.py)
- [tests/unit_tests/datasets/schema_tests.py](tests/unit_tests/datasets/schema_tests.py)
- [tests/unit_tests/db_engine_specs/test_redshift.py](tests/unit_tests/db_engine_specs/test_redshift.py)
- [tests/unit_tests/examples/utils_test.py](tests/unit_tests/examples/utils_test.py)
- [tests/unit_tests/extensions/ssh_test.py](tests/unit_tests/extensions/ssh_test.py)
- [tests/unit_tests/initialization/check_encryption_engine_test.py](tests/unit_tests/initialization/check_encryption_engine_test.py)
- [tests/unit_tests/utils/encrypt_test.py](tests/unit_tests/utils/encrypt_test.py)
- [tests/unit_tests/utils/rls_test.py](tests/unit_tests/utils/rls_test.py)
- [tests/unit_tests/utils/screenshot_test.py](tests/unit_tests/utils/screenshot_test.py)
- [tests/unit_tests/utils/test_encrypt_cbc_iv_reuse.py](tests/unit_tests/utils/test_encrypt_cbc_iv_reuse.py)
- [tests/unit_tests/utils/test_screenshot_cache_fix.py](tests/unit_tests/utils/test_screenshot_cache_fix.py)
- [tests/unit_tests/utils/test_screenshot_utils.py](tests/unit_tests/utils/test_screenshot_utils.py)
- [tests/unit_tests/utils/webdriver_test.py](tests/unit_tests/utils/webdriver_test.py)

</details>



## Purpose and Scope

This document details the architecture and implementation of Apache Superset's REST APIs using Flask-AppBuilder (FAB) and the Command pattern. It explains how REST endpoints manage business logic delegations via Command classes; request validation with Marshmallow schemas; and specialized functionalities including CRUD operations, import/export, screenshot generation, alerts/reports management, tagging, and the versioning system for history tracking.

For thorough explanations of query execution, data retrieval, and security, refer to sections [4.3 Query Context and Execution]() and [2.3 Security Model]().

---

## REST API Architecture Overview

Superset builds its REST APIs upon Flask-AppBuilder, extending from the abstract class `BaseSupersetModelRestApi` [superset/views/base_api.py:139-139](). Each API resource class (e.g., dashboards, charts, datasets) specifies route methods, permissions, schemas, and delegates core business logic to Command objects.

### REST API Request Handling Flow

Clients interact with REST endpoints for resources such as dashboards by making HTTP requests (e.g., `POST /api/v1/dashboard/`). The API layer performs permission checks, input validation, invokes Command logic, and returns serialized responses.

**Dashboard Creation Flow**:

```mermaid
sequenceDiagram
    participant Client
    participant FlaskAPI as "DashboardRestApi"
    participant Schema as "DashboardPostSchema"
    participant Command as "CreateDashboardCommand"
    participant DAO as "DashboardDAO"
    participant DB as "SQLAlchemy Session"
    participant Security as "SupersetSecurityManager"

    Client->>FlaskAPI: POST /api/v1/dashboard/
    FlaskAPI->>FlaskAPI: @protect decorator<br/>check permissions
    FlaskAPI->>Schema: load(request.json)
    Schema->>Schema: validate fields
    Schema-->>FlaskAPI: validated item dict
    FlaskAPI->>Command: CreateDashboardCommand(item).run()
    Command->>Security: check permissions
    Security-->>Command: access granted
    Command->>DAO: create model instance
    DAO->>DB: session.add(model)
    DAO->>DB: session.commit()
    DB-->>DAO: model with ID
    DAO-->>Command: new_model
    Command-->>FlaskAPI: new_model
    FlaskAPI-->>Client: 201 Created {id: X, result: item}
```

Sources: [superset/dashboards/api.py:52](), [superset/charts/api.py:32](), [superset/views/base_api.py:139]()

---

### REST API Class Hierarchy and Key Components

- **BaseSupersetModelRestApi**: Abstract base REST API class providing CRUD methods, permission integration, route method selection, and marshmallow schema support [superset/views/base_api.py:139-144]().
- **DashboardRestApi**: Manages `/api/v1/dashboard/` endpoints; integrates related commands for dashboard handling [superset/dashboards/api.py:51-85]().
- **ChartRestApi**: Manages `/api/v1/chart/` endpoints with chart-specific commands and screenshot caching [superset/charts/api.py:32-40]().
- **DatasetRestApi**: Manages `/api/v1/dataset/` endpoints with dataset-specific commands for CRUD and cache warming [superset/datasets/api.py:38-58]().
- **DatabaseRestApi**: Manages `/api/v1/database/` endpoints for database connections, metadata, and testing [superset/databases/api.py:41-65]().

**Class Diagram: API Hierarchy**

```mermaid
classDiagram
    class BaseSupersetModelRestApi {
        +datamodel: SQLAInterface
        +include_route_methods: set
        +class_permission_name: str
        +method_permission_name: dict
        +get(pk)
        +get_list()
        +post()
        +put(pk)
        +delete(pk)
    }

    class DashboardRestApi {
        +resource_name: "dashboard"
        +add_model_schema: DashboardPostSchema
        +edit_model_schema: DashboardPutSchema
    }

    class ChartRestApi {
        +resource_name: "chart"
    }

    class DatasetRestApi {
        +resource_name: "dataset"
        +add_model_schema: DatasetPostSchema
        +edit_model_schema: DatasetPutSchema
        +refresh()
        +duplicate()
    }

    class DatabaseRestApi {
        +resource_name: "database"
        +add_model_schema: DatabasePostSchema
        +edit_model_schema: DatabasePutSchema
        +test_connection()
        +tables()
        +upload()
    }

    BaseSupersetModelRestApi <|-- DashboardRestApi
    BaseSupersetModelRestApi <|-- ChartRestApi
    BaseSupersetModelRestApi <|-- DatasetRestApi
    BaseSupersetModelRestApi <|-- DatabaseRestApi
```

Sources: [superset/views/base_api.py:139-144](), [superset/dashboards/api.py:51-135](), [superset/charts/api.py:32-40](), [superset/datasets/api.py:38-58](), [superset/databases/api.py:41-65]()

---

## Flask-AppBuilder Integration

Superset leverages FAB's API framework, including key decorators that orchestrate routing, permissions, and error handling.

### Key Decorators:

| Decorator      | Purpose                                                | Example Reference              |
|----------------|--------------------------------------------------------|-------------------------------|
| `@expose(route, methods)` | Defines API endpoint URL and HTTP methods            | [superset/databases/api.py:35-35]() |
| `@protect()`   | Enforces authentication and permission checks           | [superset/databases/api.py:35-35]() |
| `@safe`        | Handles exceptions gracefully                            | [superset/databases/api.py:35-35]() |
| `@statsd_metrics` | Gathers performance metrics                            | [superset/views/base_api.py:143-143]()  |
| `@requires_json` | Validates that request body is JSON                     | [superset/views/base_api.py:142-142]()  |
| `@parse_rison` | Parses Rison-encoded URL parameters to dict            | [superset/databases/api.py:35-35]()  |

The permission model in Superset associates REST methods with internal permissions through `MODEL_API_RW_METHOD_PERMISSION_MAP`, mapping methods like GET to `read` and POST/PUT/DELETE to `write` [superset/constants.py:93-93]().

Sources: [superset/databases/api.py:35-35](), [superset/views/base_api.py:139-144](), [superset/constants.py:93-93]()

---

## Command Pattern Implementation

Superset adopts the Command pattern to encapsulate business logic away from the REST API layer. Commands execute discrete operations and typically implement `validate()` and `run()` methods.

### Command Execution Flow

```mermaid
sequenceDiagram
    participant API as "REST API Endpoint"
    participant Cmd as "Command Instance"
    participant Validate as "validate()"
    participant Run as "run()"
    participant DAO as "DAO Layer"

    API->>Cmd: .run()
    Cmd->>Validate: validate inputs and permissions
    alt Validation Fails
        Validate-->>API: CommandException raised
    else Validation Passes
        Validate-->>DAO: perform DB operations
        DAO-->>Run: results
        Run-->>API: return results
    end
```

Sources: [superset/dashboards/api.py:51-85]()

### Common Commands per Resource

| Resource  | Create                 | Update                    | Delete                    | Special Commands                           |
|-----------|------------------------|---------------------------|---------------------------|--------------------------------------------|
| Dashboards| `CreateDashboardCommand` [superset/dashboards/api.py:52-52]() | `UpdateDashboardCommand` [superset/dashboards/api.py:83-83]() | `DeleteDashboardCommand` [superset/dashboards/api.py:53-53]() | `CopyDashboardCommand` [superset/dashboards/api.py:51-51](), `ExportDashboardsCommand` [superset/dashboards/api.py:72-72]() |
| Charts    | `CreateChartCommand`     | `UpdateChartCommand`       | `DeleteChartCommand`       | `ChartDataCommand` [superset/charts/api.py:32-32]() |
| Datasets  | `CreateDatasetCommand` [superset/datasets/api.py:38-38]() | `UpdateDatasetCommand` [superset/datasets/api.py:57-57]() | `DeleteDatasetCommand` [superset/datasets/api.py:39-39]() | `RefreshDatasetCommand` [superset/datasets/api.py:55-55](), `DuplicateDatasetCommand` [superset/datasets/api.py:40-40]() |
| Databases | `CreateDatabaseCommand` [superset/databases/api.py:41-41]() | `UpdateDatabaseCommand` [superset/databases/api.py:64-64]() | `DeleteDatabaseCommand` [superset/databases/api.py:42-42]() | `TestConnectionDatabaseCommand` [superset/databases/api.py:63-63](), `ImportDatabasesCommand` [superset/databases/api.py:54-54](), `UploadCommand` [superset/commands/database/uploaders/base.py:67-67]() |

Sources: [superset/dashboards/api.py:51-85](), [superset/charts/api.py:32-32](), [superset/datasets/api.py:38-57](), [superset/databases/api.py:41-65](), [superset/commands/database/uploaders/base.py:67-67]()

---

## Marshmallow Schema Validation

Schemas ensure required fields and types are enforced before Command execution.

| Schema                | Purpose                                | File Reference                 |
|-----------------------|--------------------------------------|-------------------------------|
| `DashboardPostSchema` | Validate dashboard creation payload  | [superset/dashboards/schemas.py:122-122]() |
| `DatasetPutSchema`    | Validate dataset update payload       | [superset/datasets/schemas.py:183-183]()   |
| `DatabasePostSchema`  | Validate database creation payload   | [superset/databases/schemas.py:91-91]()  |

Sources: [superset/dashboards/schemas.py:122-122](), [superset/datasets/schemas.py:183-183](), [superset/databases/schemas.py:91-91]()

---

## Specialized REST API Operations

### Import/Export

Superset provides import and export functionalities for various assets, typically handled by dedicated Command classes.

- **Export**: Commands like `ExportDashboardsCommand` [superset/dashboards/api.py:72-72]() serialize assets into a bundle or ZIP file.
- **Import**: Commands like `ImportDashboardsCommand` [superset/dashboards/api.py:75-75]() deserialize bundles and create/update assets. The `get_contents_from_bundle` utility [superset/dashboards/api.py:91-91]() extracts content from the bundle.

Sources: [superset/dashboards/api.py:72-91]()

### Screenshot and Thumbnail Generation

Superset supports generating dashboard and chart screenshots asynchronously using WebDriver (Playwright) [superset/utils/webdriver.py:169-169]().

- **Implementation**: Uses `DashboardScreenshot` [superset/dashboards/api.py:169-169]() and `WebDriverProxy` [superset/utils/webdriver.py:145-145]().
- **Caching**: Asynchronous tasks like `cache_dashboard_screenshot` [superset/dashboards/api.py:160-160]() store results in the metadata cache.
- **Playwright Integration**: `WebDriverPlaywright` [superset/utils/webdriver.py:169-169]() manages a long-lived Playwright browser instance per worker process to optimize screenshot generation [superset/utils/webdriver.py:91-128]().

Sources: [superset/dashboards/api.py:160-170](), [superset/utils/webdriver.py:91-169]()

### Alerts and Reports

Alerts and Reports are managed via `ReportSchedule` models [superset/databases/api.py:49-49]() and executed via dedicated execution commands.

- **Notifications**: Notifications are sent via various channels (e.g., Slack, Email) using underlying notification helper modules.

Sources: [superset/databases/api.py:49-49]()

### Tagging System

The Tags API allows associating metadata with dashboards, charts, and datasets, supported via tagging models [superset/dashboards/api.py:105-108]().

Sources: [superset/dashboards/api.py:105-108]()

---

## Versioning System (History)

Superset uses `sqlalchemy-continuum` for change history tracking on Dashboards [superset/models/dashboard.py:153-165]().

- **History Tracking**: The `__versioned__` attribute in models defines excluded columns (like audit timestamps or access metadata) to ensure version rows only capture content changes [superset/models/dashboard.py:153-165]().
- **API Helpers**: The versioning system is exposed through helpers like `current_entity_etag_uuid` [superset/dashboards/api.py:175-175](), `concurrency_token_from` [superset/datasets/api.py:111-111](), and `lock_entity_for_update` [superset/datasets/api.py:116-116]() which are integrated into the REST APIs [superset/dashboards/api.py:174-175](), [superset/datasets/api.py:110-118]().
- **ETags**: ETag utilities [superset/datasets/api.py:119-124]() facilitate browser caching and optimistic concurrency control of specific resource versions.

Sources: [superset/models/dashboard.py:153-165](), [superset/dashboards/api.py:174-175](), [superset/datasets/api.py:110-124]()

---

## Mapping Diagrams

### Code Entity Space to System Names

```mermaid
graph TB
    subgraph "API Layer (Flask-AppBuilder)"
        REST["BaseSupersetModelRestApi"]
        D_API["DashboardRestApi (superset/dashboards/api.py)"]
        C_API["ChartRestApi (superset/charts/api.py)"]
        DS_API["DatasetRestApi (superset/datasets/api.py)"]
        DB_API["DatabaseRestApi (superset/databases/api.py)"]
    end

    subgraph "Logic Layer (Command Pattern)"
        CREATE_DASH_CMD["CreateDashboardCommand (superset/commands/dashboard/create.py)"]
        UPDATE_DASH_CMD["UpdateDashboardCommand (superset/commands/dashboard/update.py)"]
        EXPORT_DASH_CMD["ExportDashboardsCommand (superset/commands/dashboard/export.py)"]
        UPLOAD_DB_CMD["UploadCommand (superset/commands/database/uploaders/base.py)"]
    end

    subgraph "Data Access & History"
        DAO_DASH["DashboardDAO (superset/daos/dashboard.py)"]
        DAO_DATASET["DatasetDAO (superset/daos/dataset.py)"]
        DAO_DB["DatabaseDAO (superset/daos/database.py)"]
        CONT["sqlalchemy-continuum (__versioned__)"]
    end

    D_API -->|delegates to| CREATE_DASH_CMD
    D_API -->|delegates to| UPDATE_DASH_CMD
    D_API -->|delegates to| EXPORT_DASH_CMD
    DB_API -->|delegates to| UPLOAD_DB_CMD
    CREATE_DASH_CMD -->|uses| DAO_DASH
    UPDATE_DASH_CMD -->|uses| DAO_DASH
    DAO_DASH -->|tracked by| CONT
    DAO_DATASET -->|tracked by| CONT
```

Sources: [superset/views/base_api.py:139-144](), [superset/dashboards/api.py:51-85](), [superset/datasets/api.py:38-58](), [superset/databases/api.py:41-65](), [superset/commands/database/uploaders/base.py:67-67](), [superset/daos/dashboard.py:94-94](), [superset/daos/dataset.py:75-75](), [superset/daos/database.py:81-81](), [superset/models/dashboard.py:153-165]()

### Screenshot Generation Flow

```mermaid
graph LR
    subgraph "REST API"
        API_SCR["DashboardRestApi (superset/dashboards/api.py)"]
    end

    subgraph "Utilities & Drivers"
        DASH_SCR_UTIL["DashboardScreenshot (superset/utils/screenshots.py)"]
        WD_PROXY["WebDriverProxy (superset/utils/webdriver.py)"]
        WD_PLAYWRIGHT["WebDriverPlaywright (superset/utils/webdriver.py)"]
        PLAYWRIGHT_BROWSER_MGR["_PlaywrightBrowserManager (superset/utils/webdriver.py)"]
    end

    subgraph "Async Tasks"
        TASK_DASH_SCR["cache_dashboard_screenshot (superset/tasks/thumbnails.py)"]
    end

    API_SCR --> DASH_SCR_UTIL
    DASH_SCR_UTIL --> WD_PROXY
    WD_PROXY --> WD_PLAYWRIGHT
    WD_PLAYWRIGHT --> PLAYWRIGHT_BROWSER_MGR
    API_SCR --> TASK_DASH_SCR
```

Sources: [superset/dashboards/api.py:160-162](), [superset/utils/webdriver.py:91-169]()

---

# Page: Alerts, Reports, and Scheduled Tasks

# Alerts, Reports, and Scheduled Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/admin_docs/configuration/alerts-reports.mdx](docs/admin_docs/configuration/alerts-reports.mdx)
- [superset-frontend/plugins/plugin-chart-echarts/src/components/Echart.test.tsx](superset-frontend/plugins/plugin-chart-echarts/src/components/Echart.test.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/components/Echart.tsx](superset-frontend/plugins/plugin-chart-echarts/src/components/Echart.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/test/components/Echart.test.tsx](superset-frontend/plugins/plugin-chart-echarts/test/components/Echart.test.tsx)
- [superset-frontend/src/features/reports/ReportModal/HeaderReportDropdown/index.test.tsx](superset-frontend/src/features/reports/ReportModal/HeaderReportDropdown/index.test.tsx)
- [superset-frontend/src/features/reports/ReportModal/ReportModal.test.tsx](superset-frontend/src/features/reports/ReportModal/ReportModal.test.tsx)
- [superset-frontend/src/features/reports/ReportModal/actions.ts](superset-frontend/src/features/reports/ReportModal/actions.ts)
- [superset-frontend/src/features/reports/ReportModal/index.tsx](superset-frontend/src/features/reports/ReportModal/index.tsx)
- [superset-frontend/src/features/reports/ReportModal/reducer.test.ts](superset-frontend/src/features/reports/ReportModal/reducer.test.ts)
- [superset-frontend/src/features/reports/ReportModal/reducer.ts](superset-frontend/src/features/reports/ReportModal/reducer.ts)
- [superset-frontend/src/features/reports/types.ts](superset-frontend/src/features/reports/types.ts)
- [superset/commands/logs/prune.py](superset/commands/logs/prune.py)
- [superset/commands/report/base.py](superset/commands/report/base.py)
- [superset/commands/report/create.py](superset/commands/report/create.py)
- [superset/commands/report/exceptions.py](superset/commands/report/exceptions.py)
- [superset/commands/report/execute.py](superset/commands/report/execute.py)
- [superset/commands/report/log_prune.py](superset/commands/report/log_prune.py)
- [superset/commands/report/update.py](superset/commands/report/update.py)
- [superset/commands/sql_lab/query.py](superset/commands/sql_lab/query.py)
- [superset/daos/log.py](superset/daos/log.py)
- [superset/daos/query.py](superset/daos/query.py)
- [superset/queries/api.py](superset/queries/api.py)
- [superset/queries/schemas.py](superset/queries/schemas.py)
- [superset/reports/api.py](superset/reports/api.py)
- [superset/reports/notifications/email.py](superset/reports/notifications/email.py)
- [superset/reports/notifications/slack.py](superset/reports/notifications/slack.py)
- [superset/reports/notifications/slackv2.py](superset/reports/notifications/slackv2.py)
- [superset/reports/notifications/webhook.py](superset/reports/notifications/webhook.py)
- [superset/reports/schemas.py](superset/reports/schemas.py)
- [superset/tasks/cron_util.py](superset/tasks/cron_util.py)
- [superset/tasks/scheduler.py](superset/tasks/scheduler.py)
- [superset/tasks/slack.py](superset/tasks/slack.py)
- [superset/utils/dates.py](superset/utils/dates.py)
- [superset/utils/screenshot_utils.py](superset/utils/screenshot_utils.py)
- [superset/utils/screenshots.py](superset/utils/screenshots.py)
- [superset/utils/slack.py](superset/utils/slack.py)
- [superset/utils/webdriver.py](superset/utils/webdriver.py)
- [tests/integration_tests/queries/api_tests.py](tests/integration_tests/queries/api_tests.py)
- [tests/integration_tests/reports/api_tests.py](tests/integration_tests/reports/api_tests.py)
- [tests/integration_tests/reports/commands/execute_dashboard_report_tests.py](tests/integration_tests/reports/commands/execute_dashboard_report_tests.py)
- [tests/integration_tests/reports/commands_tests.py](tests/integration_tests/reports/commands_tests.py)
- [tests/integration_tests/reports/scheduler_tests.py](tests/integration_tests/reports/scheduler_tests.py)
- [tests/integration_tests/reports/utils.py](tests/integration_tests/reports/utils.py)
- [tests/integration_tests/thumbnails_tests.py](tests/integration_tests/thumbnails_tests.py)
- [tests/unit_tests/commands/report/base_test.py](tests/unit_tests/commands/report/base_test.py)
- [tests/unit_tests/commands/report/execute_test.py](tests/unit_tests/commands/report/execute_test.py)
- [tests/unit_tests/commands/report/test_create_recipients.py](tests/unit_tests/commands/report/test_create_recipients.py)
- [tests/unit_tests/commands/report/update_test.py](tests/unit_tests/commands/report/update_test.py)
- [tests/unit_tests/dao/queries_test.py](tests/unit_tests/dao/queries_test.py)
- [tests/unit_tests/reports/api_test.py](tests/unit_tests/reports/api_test.py)
- [tests/unit_tests/reports/notifications/email_tests.py](tests/unit_tests/reports/notifications/email_tests.py)
- [tests/unit_tests/reports/notifications/slack_tests.py](tests/unit_tests/reports/notifications/slack_tests.py)
- [tests/unit_tests/reports/notifications/webhook_tests.py](tests/unit_tests/reports/notifications/webhook_tests.py)
- [tests/unit_tests/reports/schemas_test.py](tests/unit_tests/reports/schemas_test.py)
- [tests/unit_tests/tasks/test_cron_util.py](tests/unit_tests/tasks/test_cron_util.py)
- [tests/unit_tests/utils/screenshot_test.py](tests/unit_tests/utils/screenshot_test.py)
- [tests/unit_tests/utils/slack_test.py](tests/unit_tests/utils/slack_test.py)
- [tests/unit_tests/utils/test_screenshot_cache_fix.py](tests/unit_tests/utils/test_screenshot_cache_fix.py)
- [tests/unit_tests/utils/test_screenshot_utils.py](tests/unit_tests/utils/test_screenshot_utils.py)
- [tests/unit_tests/utils/webdriver_test.py](tests/unit_tests/utils/webdriver_test.py)

</details>



This page documents the alerts and reports subsystem within Apache Superset, detailing its architecture, database models, Celery beat scheduling, command-line execution workflows, notification backends (Email, Slack, Webhook), Playwright-based browser rendering, screenshot capture pipelines, and log pruning tasks.

---

## 1. Data Model and Architecture

The alerts and reports subsystem relies on core SQLAlchemy models defined in `superset/reports/models.py` and data access objects (DAOs) in `superset/daos/report.py`. 

### Key Database Models

* **`ReportSchedule`**: Represents an individual alert or report configuration. It stores cron schedules (`crontab`), timezones, evaluation queries (`sql`), validator configurations (`validator_type`, `validator_config_json`), target chart or dashboard relationships, and operational states (`last_state`, `last_eval_dttm`).
* **`ReportRecipients`**: Defines notification channels linked to a `ReportSchedule`. Supported types include email, Slack channels, and webhooks via `ReportRecipientType` (`superset/reports/models.py:73`).
* **`ReportExecutionLog`**: Captures an immutable audit log of every execution attempt, recording timestamps (`start_dttm`, `end_dttm`), terminal states (`ReportState`), and error messages.

### Data Access Layer

`ReportScheduleDAO` (`superset/daos/report.py`) manages persistence, lookup of active schedules via `find_active()`, and tracking execution error rates and markers such as `REPORT_SCHEDULE_ERROR_NOTIFICATION_MARKER` (`superset/daos/report.py`).

```
Sources: [superset/reports/models.py:70-80](), [superset/daos/report.py:63-65]()
```

---

## 2. Celery Beat Scheduling and Task Execution

Superset uses Celery Beat to schedule recurring report and alert evaluations.

### Celery Tasks (`superset/tasks/scheduler.py`)

1. **`scheduler`** (`reports.scheduler`): A Celery Beat periodic task that queries active report schedules, evaluates their cron windows using `cron_schedule_window`, and queues individual executions with `apply_async` (`superset/tasks/scheduler.py:87-127`).
2. **`execute`** (`reports.execute`): A worker task that receives a `report_schedule_id` and scheduled timestamp, instantiating and running `AsyncExecuteReportScheduleCommand` (`superset/tasks/scheduler.py:129-164`).

### Diagram: Scheduling and Execution Workflow

```mermaid
graph TD
    Beat[("Celery Beat")] -->|"reports.scheduler"| Scheduler[superset/tasks/scheduler.py:scheduler]
    Scheduler -->|"cron_schedule_window()"| DAO["ReportScheduleDAO.find_active()"]
    Scheduler -->|"apply_async()"| Worker[("Celery Worker Queue")]
    Worker -->|"reports.execute"| ExecuteTask[superset/tasks/scheduler.py:execute]
    ExecuteTask -->|"Instantiates & Runs"| AsyncCmd["AsyncExecuteReportScheduleCommand"]
    AsyncCmd -->|"Evaluates SQL / Screenshot"| ExecModule[superset/commands/report/execute.py]

    subgraph "Natural Language Space"
        S1["Scheduler Beat"] --> S2["Queue Task"] --> S3["Execute Report"]
    end
```

```
Sources: [superset/tasks/scheduler.py:87-175](), [superset/commands/report/execute.py:34-37]()
```

---

## 3. Notification Backends

Once a report is rendered or an alert triggers, notifications are dispatched to configured recipients via pluggable notification backends.

### Notification Framework

* **`create_notification`** (`superset/reports/notifications/__init__.py`): Factory function that instantiates the correct notification handler based on `ReportRecipientType`.
* **`EmailNotification`** (`superset/reports/notifications/email.py`): Delivers CSV, Excel, or image/PDF attachments along with rich HTML text via SMTP.
* **`SlackNotification` / Slack V2** (`superset/reports/notifications/slack.py`, `superset/reports/notifications/slackv2.py`): Uploads files and message payloads to Slack channels using the Slack SDK. Supports external file upload URLs (`files_getUploadURLExternal`) (`tests/integration_tests/reports/commands_tests.py:126-136`).
* **`WebhookNotification`** (`superset/reports/notifications/webhook.py`): Posts alert payloads and rendered metadata to custom HTTP endpoints.

```
Sources: [superset/commands/report/execute.py:80-88](), [tests/integration_tests/reports/commands_tests.py:126-136]()
```

---

## 4. WebDriver, Screenshots, and Thumbnail Generation

Delivering visual reports (PNG/PDF) or caching dashboard thumbnails requires browser automation via Playwright (`superset/utils/webdriver.py`).

### Key Components

* **`_PlaywrightBrowserManager`**: Manages a long-lived Playwright browser instance per worker process in Celery's prefork model, creating lightweight isolated browser contexts per task (`superset/utils/webdriver.py:91-128`).
* **`WebDriverPlaywright`**: Implements `WebDriverProxy`, handling user session authentication via `machine_auth_provider_factory` and page navigation (`superset/utils/webdriver.py:169-175`).
* **Tiled Screenshot Pipeline**: `take_tiled_screenshot` in `superset/utils/screenshot_utils.py` captures complex or long dashboards in tiles, validating payloads with `validate_screenshot_image` and `is_screenshot_nearly_uniform` (`superset/utils/screenshot_utils.py:129-144`).
* **ECharts Readiness Contract**: Frontend charts utilize `ECHARTS_RENDER_FINISHED_CLASS` (`Echart.tsx:147-148`) to ensure the canvas is fully painted before Playwright captures the screenshot.

### Diagram: WebDriver Screenshot & Rendering Pipeline

```mermaid
graph TD
    Task[AsyncExecuteReportScheduleCommand] -->|Triggers| WDP[WebDriverPlaywright.get_screenshot]
    WDP -->|Manages Process| BM[_PlaywrightBrowserManager]
    BM -->|Launches Chromium Context| Page[Playwright Page Object]
    Page -->|Navigates with Auth| URL[Superset Dashboard URL]
    URL -->|Executes JS Hooks| ECharts[Echart.tsx Canvas Render]
    ECharts -->|Fires 'finished' event| ReadyGate[ECHARTS_RENDER_FINISHED_CLASS]
    ReadyGate -->|Captures Image Bytes| Tiled[take_tiled_screenshot]
    Tiled -->|Validates Image| Validator[validate_screenshot_image]

    subgraph "Natural Language Space"
        N1["Render Dashboard"] --> N2["Wait for Canvas"] --> N3["Capture Image"]
    end
```

```
Sources: [superset/utils/webdriver.py:91-175](), [superset/utils/screenshot_utils.py:129-144](), [superset-frontend/plugins/plugin-chart-echarts/src/components/Echart.tsx:130-148]()
```

---

## 5. Log Pruning and Maintenance Tasks

To prevent `ReportExecutionLog` tables from growing unbounded, Superset provides automated log pruning tasks.

* **`AsyncPruneReportScheduleLogCommand`** (`superset/commands/report/log_prune.py`): Deletes execution logs older than the retention period specified by `log_retention` on each `ReportSchedule`.
* **Celery Scheduler Integration**: Invoked periodically to maintain database performance.

```
Sources: [superset/tasks/scheduler.py:36](), [tests/integration_tests/reports/commands_tests.py:70]()
```

---

## 6. REST API and Configuration

### REST API (`superset/reports/api.py`)

`ReportScheduleRestApi` (`superset/reports/api.py:81`) inherits from `BaseSupersetModelRestApi` and provides full CRUD endpoints, bulk deletion, Slack channel search (`slack_channels`), and manual execution triggers (`execute`).

```python
# Example route inclusion configuration
include_route_methods = RouteMethod.REST_MODEL_VIEW_CRUD_SET | {
    RouteMethod.RELATED,
    "bulk_delete",
    "slack_channels",
    "subscribe",
    "execute",
}
```

### Marshmallow Validation (`superset/reports/schemas.py`)

* **`validate_crontab`**: Validates cron expressions using `croniter.is_valid()` (`superset/reports/schemas.py:130-132`).
* **`ValidatorConfigJSONSchema`**: Validates comparison operators (`<`, `<=`, `>`, `>=`, `==`, `!=`) for alert threshold evaluation (`superset/reports/schemas.py:135-141`).

```
Sources: [superset/reports/api.py:81-96](), [superset/reports/schemas.py:130-141]()
```

---

# Page: Database Migrations and Data Model Evolution

# Database Migrations and Data Model Evolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytest.ini](pytest.ini)
- [superset/cli/viz_migrations.py](superset/cli/viz_migrations.py)
- [superset/commands/dataset/duplicate.py](superset/commands/dataset/duplicate.py)
- [superset/examples/helpers.py](superset/examples/helpers.py)
- [superset/extensions/metadb.py](superset/extensions/metadb.py)
- [superset/migrations/shared/catalogs.py](superset/migrations/shared/catalogs.py)
- [superset/migrations/shared/constraints.py](superset/migrations/shared/constraints.py)
- [superset/migrations/shared/migrate_viz/base.py](superset/migrations/shared/migrate_viz/base.py)
- [superset/migrations/shared/migrate_viz/processors.py](superset/migrations/shared/migrate_viz/processors.py)
- [superset/migrations/shared/utils.py](superset/migrations/shared/utils.py)
- [superset/migrations/versions/2020-01-08_01-17_e96dbf2cfef0_datasource_cluster_fk.py](superset/migrations/versions/2020-01-08_01-17_e96dbf2cfef0_datasource_cluster_fk.py)
- [superset/migrations/versions/2020-04-24_10-46_e557699a813e_add_tables_relation_to_row_level_.py](superset/migrations/versions/2020-04-24_10-46_e557699a813e_add_tables_relation_to_row_level_.py)
- [superset/migrations/versions/2020-09-15_18-22_e5ef6828ac4e_add_rls_filter_type_and_grouping_key.py](superset/migrations/versions/2020-09-15_18-22_e5ef6828ac4e_add_rls_filter_type_and_grouping_key.py)
- [superset/migrations/versions/2022-04-01_14-38_a9422eeaae74_new_dataset_models_take_2.py](superset/migrations/versions/2022-04-01_14-38_a9422eeaae74_new_dataset_models_take_2.py)
- [superset/migrations/versions/2022-07-07_00-00_cdcf3d64daf4_add_user_id_dttm_idx_to_log_model.py](superset/migrations/versions/2022-07-07_00-00_cdcf3d64daf4_add_user_id_dttm_idx_to_log_model.py)
- [superset/migrations/versions/2023-06-21_14-02_90139bf715e4_add_currency_column_to_metrics.py](superset/migrations/versions/2023-06-21_14-02_90139bf715e4_add_currency_column_to_metrics.py)
- [superset/migrations/versions/2024-01-05_16-20_65a167d4c62e_add_indexes_to_report_models.py](superset/migrations/versions/2024-01-05_16-20_65a167d4c62e_add_indexes_to_report_models.py)
- [superset/migrations/versions/2024-03-20_16-02_678eefb4ab44_add_access_token_table.py](superset/migrations/versions/2024-03-20_16-02_678eefb4ab44_add_access_token_table.py)
- [superset/migrations/versions/2024-04-01_22-44_c22cb5c2e546_user_attr_avatar_url.py](superset/migrations/versions/2024-04-01_22-44_c22cb5c2e546_user_attr_avatar_url.py)
- [superset/migrations/versions/2024-04-08_15-43_5ad7321c2169_mig_new_csv_upload_perm.py](superset/migrations/versions/2024-04-08_15-43_5ad7321c2169_mig_new_csv_upload_perm.py)
- [superset/migrations/versions/2024-04-11_15-41_5f57af97bc3f_add_catalog_column.py](superset/migrations/versions/2024-04-11_15-41_5f57af97bc3f_add_catalog_column.py)
- [superset/migrations/versions/2024-05-01_10-52_58d051681a3b_add_catalog_perm_to_tables.py](superset/migrations/versions/2024-05-01_10-52_58d051681a3b_add_catalog_perm_to_tables.py)
- [superset/migrations/versions/2024-05-02_13-40_3dfd0e78650e_add_query_sql_editor_id_index.py](superset/migrations/versions/2024-05-02_13-40_3dfd0e78650e_add_query_sql_editor_id_index.py)
- [superset/migrations/versions/2024-05-08_19-33_4081be5b6b74_enable_catalog_in_databricks.py](superset/migrations/versions/2024-05-08_19-33_4081be5b6b74_enable_catalog_in_databricks.py)
- [superset/migrations/versions/2024-05-09_18-44_87ffc36f9842_enable_catalog_in_bigquery_presto_trino_.py](superset/migrations/versions/2024-05-09_18-44_87ffc36f9842_enable_catalog_in_bigquery_presto_trino_.py)
- [superset/migrations/versions/2024-05-24_11-31_02f4f7811799_remove_sl_dataset_columns_table.py](superset/migrations/versions/2024-05-24_11-31_02f4f7811799_remove_sl_dataset_columns_table.py)
- [superset/migrations/versions/2024-08-13_15-17_39549add7bfc_remove_sl_table_columns_table.py](superset/migrations/versions/2024-08-13_15-17_39549add7bfc_remove_sl_table_columns_table.py)
- [superset/migrations/versions/2024-08-13_15-23_38f4144e8558_remove_sl_dataset_tables.py](superset/migrations/versions/2024-08-13_15-23_38f4144e8558_remove_sl_dataset_tables.py)
- [superset/migrations/versions/2024-08-13_15-27_e53fd48cc078_remove_sl_dataset_users.py](superset/migrations/versions/2024-08-13_15-27_e53fd48cc078_remove_sl_dataset_users.py)
- [superset/migrations/versions/2024-08-13_15-29_a6b32d2d07b1_remove_sl_columns.py](superset/migrations/versions/2024-08-13_15-29_a6b32d2d07b1_remove_sl_columns.py)
- [superset/migrations/versions/2024-08-13_15-31_007a1abffe7e_remove_sl_tables.py](superset/migrations/versions/2024-08-13_15-31_007a1abffe7e_remove_sl_tables.py)
- [superset/migrations/versions/2024-08-13_15-33_48cbb571fa3a_remove_sl_datasets.py](superset/migrations/versions/2024-08-13_15-33_48cbb571fa3a_remove_sl_datasets.py)
- [superset/migrations/versions/2025-12-16_12-00_f5b5f88d8526_fix_form_data_string_in_query_context.py](superset/migrations/versions/2025-12-16_12-00_f5b5f88d8526_fix_form_data_string_in_query_context.py)
- [tests/unit_tests/charts/commands/importers/v1/utils_test.py](tests/unit_tests/charts/commands/importers/v1/utils_test.py)
- [tests/unit_tests/commands/dataset/test_duplicate.py](tests/unit_tests/commands/dataset/test_duplicate.py)
- [tests/unit_tests/extensions/test_sqlalchemy.py](tests/unit_tests/extensions/test_sqlalchemy.py)
- [tests/unit_tests/migrations/shared/catalogs_test.py](tests/unit_tests/migrations/shared/catalogs_test.py)
- [tests/unit_tests/migrations/viz/dual_line_to_mixed_chart_test.py](tests/unit_tests/migrations/viz/dual_line_to_mixed_chart_test.py)
- [tests/unit_tests/migrations/viz/heatmap_v1_v2_test.py](tests/unit_tests/migrations/viz/heatmap_v1_v2_test.py)
- [tests/unit_tests/migrations/viz/histogram_v1_v2_test.py](tests/unit_tests/migrations/viz/histogram_v1_v2_test.py)
- [tests/unit_tests/migrations/viz/nvd3_area_chart_to_echarts_test.py](tests/unit_tests/migrations/viz/nvd3_area_chart_to_echarts_test.py)
- [tests/unit_tests/migrations/viz/nvd3_bar_chart_to_echarts_test.py](tests/unit_tests/migrations/viz/nvd3_bar_chart_to_echarts_test.py)
- [tests/unit_tests/migrations/viz/nvd3_bubble_chart_to_echarts_test.py](tests/unit_tests/migrations/viz/nvd3_bubble_chart_to_echarts_test.py)
- [tests/unit_tests/migrations/viz/nvd3_line_chart_to_echarts_test.py](tests/unit_tests/migrations/viz/nvd3_line_chart_to_echarts_test.py)
- [tests/unit_tests/migrations/viz/pivot_table_v1_v2_test.py](tests/unit_tests/migrations/viz/pivot_table_v1_v2_test.py)
- [tests/unit_tests/migrations/viz/time_related_fields_test.py](tests/unit_tests/migrations/viz/time_related_fields_test.py)
- [tests/unit_tests/migrations/viz/utils.py](tests/unit_tests/migrations/viz/utils.py)

</details>



## Purpose and Scope
This page details the database migration and data model evolution infrastructure in Apache Superset. It covers the Alembic migration framework located in `superset/migrations/`, shared schema and utility helpers (`superset/migrations/shared/utils.py`, `superset/migrations/shared/constraints.py`), catalog-aware permission backfills (`superset/migrations/shared/catalogs.py`), and the visualization migration framework (`migrate_viz`) used to upgrade legacy chart form data and query contexts (`superset/migrations/shared/migrate_viz/` and `superset/cli/viz_migrations.py`).

---

## 1. Alembic Migration Infrastructure (`superset/migrations/`)
Superset leverages Alembic for programmatic schema management and version control across relational database backends (PostgreSQL, MySQL, SQLite). Migration versions are stored as sequential Python scripts inside `superset/migrations/versions/`, where each script defines `upgrade()` and `downgrade()` operations.

Database upgrades are typically triggered via the Flask CLI (`superset db upgrade`), which reads the current revision metadata table (`alembic_version`) and applies incremental delta scripts.

```mermaid
graph TD
    A["User CLI: superset db upgrade"] --> B["Alembic Environment: superset/migrations/env.py"]
    B --> C["Metadata Table: alembic_version"]
    C --> D["Migration Scripts: superset/migrations/versions/"]
    D --> E["Database Schema Target"]

    sub5["Code Entities"]
    style sub5 fill:none,stroke:none
    click D "https://github.com/apache/superset/tree/master/superset/migrations/versions" "Migration Versions"
```
*Sources: `superset/migrations/versions/2024-05-01_10-52_58d051681a3b_add_catalog_perm_to_tables.py:38-51`*

---

## 2. Shared Migration Helpers and DDL Utilities
To handle complex cross-backend migrations safely (especially concerning SQLite limitations on DDL and large table row mutations), Superset implements robust shared migration primitives.

### Schema Inspection and Paginated Updates (`superset/migrations/shared/utils.py`)
`superset/migrations/shared/utils.py` provides runtime inspection routines and batch iteration wrappers:
- `get_table_column(table_name, column_name)` and `table_has_column()` inspect table metadata dynamically [superset/migrations/shared/utils.py:57-91]().
- `assign_uuids(model, session, batch_size)` handles dialect-specific native SQL UUID generation or fallback batch processing [superset/migrations/shared/utils.py:116-149]().
- `paginated_update(query, print_page_progress, batch_size)` yields objects in batches to prevent memory exhaustion on large datasets [superset/migrations/shared/utils.py:151-184]().

### Constraint Management (`superset/migrations/shared/constraints.py`)
The `redefine()` function manages foreign key constraint adjustments—such as injecting `ON DELETE` or `ON UPDATE` cascading behavior [superset/migrations/shared/constraints.py:39-73](). It utilizes an internal `ForeignKey` dataclass:
```python
@dataclass(frozen=True)
class ForeignKey:
    table: str
    referent_table: str
    local_cols: list[str]
    remote_cols: list[str]
```
[superset/migrations/shared/constraints.py:27-37]()

```mermaid
graph TD
    A["Migration Script Upgrade"] --> B["redefine() in superset/migrations/shared/constraints.py"]
    B --> C["Inspector Reflection: generic_find_fk_constraint_name()"]
    C --> D["Batch Alter Table: op.batch_alter_table()"]
    D --> E["Drop Legacy Constraint & Create New Cascade FK"]
```
*Sources: `superset/migrations/shared/constraints.py:39-74()`, `superset/migrations/shared/utils.py:57-184()`*

---

## 3. Catalog and Permission Backfills (`superset/migrations/shared/catalogs.py`)
As Superset introduced multi-catalog support across database engine specifications, existing metadata (datasets, queries, saved queries, tab states, and table schemas) required updating to populate catalog keys and scope security permissions.

`superset/migrations/shared/catalogs.py` defines lightweight declarative models representing database entities during migrations, such as `SqlaTable`, `Query`, `SavedQuery`, `TabState`, `TableSchema`, and `Slice` [superset/migrations/shared/catalogs.py:44-97]().

The core function `update_catalog_column()` iterates across these models in memory-safe batches to align catalog identifiers and permissions [superset/migrations/shared/catalogs.py:165-192]().

```mermaid
graph TD
    A["Migration: add_catalog_perm_to_tables.py"] --> B["upgrade_catalog_perms() in superset/migrations/shared/catalogs.py"]
    B --> C["Iterate MODELS: Query, SavedQuery, TabState, TableSchema, SqlaTable"]
    C --> D["Batch Processing: update_catalog_column()"]
    D --> E["Update catalog & catalog_perm columns"]
```
*Sources: `superset/migrations/shared/catalogs.py:44-192()`, `superset/migrations/versions/2024-05-01_10-52_58d051681a3b_add_catalog_perm_to_tables.py:38-46()`*

---

## 4. Visualization Migration Framework (`migrate_viz`)
When chart specifications evolve (such as transitioning legacy NVD3 or v1 chart types to modern ECharts or v2 structures), Superset provides the `migrate_viz` framework.

### Base Migration Class (`superset/migrations/shared/migrate_viz/base.py`)
The `MigrateViz` class handles form data parsing, pre-actions, renaming keys, removing deprecated keys, injecting temporal filters, and backing up original form state (`form_data_bak`) [superset/migrations/shared/migrate_viz/base.py:57-154]() inside the `slices` table (`Slice` model) [superset/migrations/shared/migrate_viz/base.py:35-43]().

```python
class Slice(Base):
    __tablename__ = "slices"

    id = Column(Integer, primary_key=True)
    slice_name = Column(String(250))
    viz_type = Column(String(250))
    params = Column(Text)
    query_context = Column(Text)
```
[superset/migrations/shared/migrate_viz/base.py:35-43]()

### Concrete Processors (`superset/migrations/shared/migrate_viz/processors.py`)
Specific chart migrations subclass `MigrateViz`. For example:
- `MigrateTreeMap`: Maps legacy `treemap` to `treemap_v2`, converting list-based metrics to a singular metric and establishing sorting objects [superset/migrations/shared/migrate_viz/processors.py:50-76]().
- `MigratePivotTable`: Maps `pivot_table` to `pivot_table_v2`, translating aggregations and rearranging grouped columns and rows [superset/migrations/shared/migrate_viz/processors.py:78-163]().
- `MigrateDualLine`: Transforms `dual_line` into `mixed_timeseries` [superset/migrations/shared/migrate_viz/processors.py:165-189]().

### CLI Commands (`superset/cli/viz_migrations.py`)
Chart upgrades and downgrades are invoked via Flask CLI commands under `migrate_viz`:
- `superset migrate_viz upgrade --viz_type <type>` or `--id <id>` [superset/cli/viz_migrations.py:91-116]()
- `superset migrate_viz downgrade --viz_type <type>` or `--id <id>` [superset/cli/viz_migrations.py:118-143]()

The `MIGRATIONS` mapping dictionary routes each `VizType` enum to its corresponding processor class [superset/cli/viz_migrations.py:51-81]().

```mermaid
graph TD
    A["CLI Command: superset migrate_viz upgrade"] --> B["migrate_by_viz_type() / migrate_by_id() in superset/cli/viz_migrations.py"]
    B --> C["Lookup MIGRATIONS map: VizType -> MigrateViz"]
    C --> D["Execute upgrade_slice() in superset/migrations/shared/migrate_viz/base.py"]
    D --> E["Load Slice.params -> _pre_action() -> _migrate() -> _post_action()"]
    E --> F["Save Migrated form_data & Write form_data_bak Backup"]
```
*Sources: `superset/cli/viz_migrations.py:51-189()`, `superset/migrations/shared/migrate_viz/base.py:57-178()`*

---

# Page: WebSocket Server

# WebSocket Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [superset-websocket/.oxfmtrc.json](superset-websocket/.oxfmtrc.json)
- [superset-websocket/README.md](superset-websocket/README.md)
- [superset-websocket/config.example.json](superset-websocket/config.example.json)
- [superset-websocket/oxlint.json](superset-websocket/oxlint.json)
- [superset-websocket/package-lock.json](superset-websocket/package-lock.json)
- [superset-websocket/package.json](superset-websocket/package.json)
- [superset-websocket/spec/index.test.ts](superset-websocket/spec/index.test.ts)
- [superset-websocket/src/config.ts](superset-websocket/src/config.ts)
- [superset-websocket/src/index.ts](superset-websocket/src/index.ts)
- [superset-websocket/tsconfig.json](superset-websocket/tsconfig.json)
- [superset-websocket/utils/README.md](superset-websocket/utils/README.md)
- [superset-websocket/utils/client-ws-app/README.md](superset-websocket/utils/client-ws-app/README.md)
- [superset-websocket/utils/client-ws-app/app.js](superset-websocket/utils/client-ws-app/app.js)
- [superset-websocket/utils/client-ws-app/bin/www](superset-websocket/utils/client-ws-app/bin/www)
- [superset-websocket/utils/client-ws-app/package-lock.json](superset-websocket/utils/client-ws-app/package-lock.json)
- [superset-websocket/utils/client-ws-app/package.json](superset-websocket/utils/client-ws-app/package.json)
- [superset-websocket/utils/loadtest.js](superset-websocket/utils/loadtest.js)

</details>



## Purpose and Scope

The WebSocket Server (`superset-websocket`) is a standalone Node.js sidecar application that provides real-time asynchronous event streaming from the Superset backend to the web frontend [superset-websocket/README.md:20-25](). It acts as a shared transport for authenticated realtime sockets, broadcasting opaque entity-change nudges and fanning out targeted task-status events using JWT-bound routing keys.

This document details the WebSocket server architecture, Redis Pub/Sub integration, JWT-based authentication, client connection management, backpressure control, and event delivery.

**Sources:** [superset-websocket/package.json:1-46](), [superset-websocket/README.md:1-36]()

---

## Architecture Overview

The WebSocket server runs as a separate Node.js process using `ws` for WebSocket management [superset-websocket/package.json:18](), `ioredis` for Redis communication [superset-websocket/package.json:14](), and `jsonwebtoken` for verification [superset-websocket/package.json:15](). It subscribes to a single Redis Pub/Sub channel and fans messages out to connected clients based on scoped routing keys.

### WebSocket Server Component Architecture

```mermaid
graph TB
    subgraph "Browser Clients"
        Client1["Browser Tab A<br/>superset-ws-token cookie"]
        Client2["Browser Tab B<br/>tab_id query param"]
    end
    
    subgraph "Node.js WebSocket Server (superset-websocket)"
        HTTPServer["http.Server<br/>src/index.ts"]
        WSS["WebSocketServer<br/>wss"]
        ConnectionManager["Connection & Routing Registry<br/>channels + sockets"]
        RedisSub["redisSubscriber<br/>Redis Pub/Sub"]
        HealthEndpoint["httpRequest()<br/>/health /ready"]
        Heartbeat["checkSockets()<br/>Ping/Pong"]
    end
    
    subgraph "Redis / Valkey"
        PubSubChannel["Redis Pub/Sub<br/>realtime"]
    end
    
    subgraph "Flask Backend"
        FlaskProducer["Superset Flask App<br/>superset/tasks/manager.py"]
    end
    
    Client1 -->|"HTTP Upgrade + Cookie"| HTTPServer
    Client2 -->|"HTTP Upgrade + Cookie + tab_id"| HTTPServer
    
    HTTPServer -->|"readSocketIdentity()"| WSS
    WSS -->|"trackClient()"| ConnectionManager
    
    FlaskProducer -->|"redis.publish()"| PubSubChannel
    PubSubChannel -->|"message event"| RedisSub
    RedisSub -->|"processMessage()"| ConnectionManager
    ConnectionManager -->|"sendToChannel()"| Client1
    ConnectionManager -->|"sendToChannel()"| Client2
    
    Heartbeat -->|"Terminate unresponsive"| ConnectionManager
```

**Sources:** [superset-websocket/src/index.ts:180-210](), [superset-websocket/README.md:40-75]()

### Core Modules and Classes

| Entity / Symbol | File Path | Role |
|----------------|-----------|------|
| `wss` | `superset-websocket/src/index.ts` | The `WebSocketServer` instance managing client upgrade handshakes [superset-websocket/src/index.ts:188-191]() |
| `redisSubscriber` | `superset-websocket/src/index.ts` | Dedicated `ioredis` client operating in subscriber mode [superset-websocket/src/index.ts:183-186]() |
| `SocketInstance` | `superset-websocket/src/index.ts` | Interface holding the `WebSocket` connection, channel, identity, and pong timestamp [superset-websocket/src/index.ts:93-100]() |
| `RealtimeEnvelope` | `superset-websocket/src/index.ts` | Interface defining the incoming Redis message structure (`topic`, `scope`, `routes`, `payload`) [superset-websocket/src/index.ts:78-83]() |
| `buildConfig()` | `superset-websocket/src/config.ts` | Configuration resolver merging defaults, `config.json`, and environment variables [superset-websocket/src/config.ts:59-194]() |

**Sources:** [superset-websocket/src/index.ts:78-100](), [superset-websocket/src/config.ts:59-194]()

---

## Authentication and Connection Establishment

### JWT Cookie-Based Authentication Flow

Clients authenticate by presenting an HTTP cookie containing a JSON Web Token (JWT) minted by the Superset Flask app. Because authentication relies on cookies, the WebSocket server must run on the same browser-visible host as the web application [superset-websocket/README.md:101-109]().

```mermaid
sequenceDiagram
    participant Browser
    participant FlaskApp as "Flask Backend"
    participant HTTPServer as "http.Server"
    participant AuthFunc as "readSocketIdentity()"
    participant WSS as "WebSocketServer (wss)"
    participant Registry as "trackClient()"
    
    Browser->>FlaskApp: Authenticated HTTP Request
    FlaskApp->>Browser: Set Cookie (superset-ws-token)
    
    Browser->>HTTPServer: WebSocket Upgrade Request<br/>Cookie: superset-ws-token=<JWT>
    HTTPServer->>AuthFunc: readSocketIdentity(request)
    AuthFunc->>AuthFunc: parseCookie() & jwt.verify()
    
    alt Invalid or Expired JWT
        AuthFunc-->>HTTPServer: Returns undefined
        HTTPServer->>Browser: Destroy Socket / 401
    else Valid JWT
        AuthFunc-->>HTTPServer: Returns SocketIdentity
        HTTPServer->>WSS: handleUpgrade()
        WSS->>Registry: trackClient(channel, socketInstance)
    end
```

**Sources:** [superset-websocket/README.md:101-125](), [superset-websocket/src/index.ts:282-350]()

### Key Authentication Functions

- **`readSocketIdentity(request)`**: Extracts the cookie name configured via `jwtCookieName` (default `superset-ws-token`), parses it with `cookie.parse`, and validates the token using `jwt.verify` against `jwtSecret` and `previousJwtSecret` [superset-websocket/src/index.ts:282-350]().
- **Claims Verification**: Validates the registered claims (`aud`, `iss`, `sub`, `exp`) and custom claims (`channel`, `principal_type`). The token channel claim establishes the principal-grain channel (`user:<id>` or `guest:<hmac>`) [superset-websocket/README.md:110-120]().
- **Per-Tab Routing**: If the browser connects with a `tab_id` query parameter (e.g., `wss://...?tab_id=<id>`), the socket is additionally bound to a per-tab channel (`<channel>:<tab_id>`) derived directly from the authorized principal channel [superset-websocket/README.md:116-123]().

**Sources:** [superset-websocket/README.md:101-125](), [superset-websocket/src/index.ts:282-350]()

---

## Event Streaming Architecture

### Redis Pub/Sub and Message Envelopes

The WebSocket server tails a single Redis Pub/Sub channel named `<REALTIME_CHANNEL_PREFIX>realtime` (default `realtime`), published to by `superset/tasks/manager.py` [superset-websocket/README.md:40-48](). Pub/Sub is fire-and-forget (at-most-once delivery); missed messages during disconnections are handled by fallback REST refetches on the frontend [superset-websocket/README.md:44-48]().

```mermaid
graph TB
    subgraph "Superset Backend"
        TaskManager["superset/tasks/manager.py<br/>Event Producer"]
    end
    
    subgraph "Redis Pub/Sub"
        PubSub["realtime channel"]
    end
    
    subgraph "superset-websocket"
        SubListener["redisSubscriber.on('message')"]
        EnvelopeParser["RealtimeEnvelope Parser"]
        ScopeRouter["Scope & Route Router"]
        SocketRegistry["sockets Registry"]
    end
    
    TaskManager -->|"redis.publish('{topic, scope, routes, payload}')"| PubSub
    PubSub -->|"Raw JSON String"| SubListener
    SubListener -->|"JSON.parse()"| EnvelopeParser
    EnvelopeParser -->|"Inspect scope"| ScopeRouter
    
    ScopeRouter -->|"authenticated_global"| SocketRegistry
    ScopeRouter -->|"principal / tab (routes)"| SocketRegistry
    SocketRegistry -->|"ws.send({topic, payload})"| BrowserClients["Connected Browsers"]
```

**Sources:** [superset-websocket/README.md:40-99](), [superset-websocket/src/index.ts:183-200]()

### Envelope Structure

Every message published to the Redis channel adheres to the `RealtimeEnvelope` structure [superset-websocket/README.md:51-76]():

```json
{
  "topic": "task.status",
  "scope": "principal",
  "routes": ["user:5"],
  "payload": { "task_id": "abc-123", "status": "SUCCESS" }
}
```

- **`topic`**: The semantic stream dispatched by the browser [superset-websocket/README.md:58-61]() (`task.status`, `entity.changed`).
- **`scope`**: Defines delivery breadth:
  - `authenticated_global`: Broadcast to every authenticated socket [superset-websocket/README.md:62-67]().
  - `principal` or `tab`: Targeted delivery using the routing keys specified in `routes` [superset-websocket/README.md:68-74]().
- **`routes`**: Server-side routing keys (e.g., `user:<id>`, `user:<id>:<tabId>`). These are never forwarded to the browser [superset-websocket/README.md:71-74]().
- **`payload`**: Feature-defined body forwarded verbatim to the browser as `{ topic, payload }` [superset-websocket/README.md:75-76]().

**Sources:** [superset-websocket/README.md:40-99](), [superset-websocket/src/index.ts:66-83]()

---

## Connection Management, Backpressure, and Health Checks

### Connection Registries and Limits

The server maintains in-memory tracking structures [superset-websocket/src/index.ts:158-160]():
- **`sockets`**: Maps unique socket UUIDs to `SocketInstance` objects [superset-websocket/src/index.ts:93-100]().
- **`channels`**: Maps channel strings to arrays of socket IDs [superset-websocket/src/index.ts:102-104]().

Configurable limits prevent resource exhaustion:
- `maxTotalConnections`: Enforces a global ceiling across all active WebSocket connections [superset-websocket/src/config.ts:56]().
- `maxConnectionsPerChannel`: Restricts the number of concurrent connections per principal channel [superset-websocket/src/config.ts:55]().

### Backpressure Control

To prevent memory bloat when a client is slow to consume messages, the server supports `maxSocketBufferBytes`:
- If set (`> 0`), the server monitors `ws.bufferedAmount` [superset-websocket/src/config.ts:54]().
- If a socket's outbound buffer exceeds the configured byte threshold, the server forcibly terminates the connection to protect server memory.

### Heartbeat System (Ping/Pong)

To detect half-open or dead TCP connections [superset-websocket/README.md:126-140]():
- **`pingSocketsIntervalMs`**: Periodically iterates through active sockets and dispatches WebSocket `ping` frames [superset-websocket/src/config.ts:52]().
- **`socketResponseTimeoutMs`**: If a client fails to respond with a `pong` within this timeout window, the connection is closed [superset-websocket/src/config.ts:51]().

**Sources:** [superset-websocket/src/config.ts:51-56](), [superset-websocket/src/index.ts:93-104]()

---

## Configuration & Redis Integration

### Configuration Hierarchy

Configuration settings are compiled by `buildConfig()` [superset-websocket/src/config.ts:1-194]() following this precedence order:
1. Environment variables (highest priority).
2. `config.json` (or `config.test.json` during test runs) [superset-websocket/src/config.ts:97-112]().
3. Hardcoded defaults [superset-websocket/src/config.ts:59-95]().

| Setting Key | Env Var Equivalent | Default | Description |
|-------------|--------------------|---------|-------------|
| `port` | `PORT` | `8080` | HTTP and WebSocket listener port [superset-websocket/src/config.ts:61]() |
| `jwtSecret` | `JWT_SECRET` | `""` | Shared secret for JWT signature verification [superset-websocket/src/config.ts:66]() |
| `jwtCookieName` | `JWT_COOKIE_NAME` | `"superset-ws-token"` | Cookie name holding the authentication JWT [superset-websocket/src/config.ts:68]() |
| `realtimeChannelPrefix` | `REALTIME_CHANNEL_PREFIX` | `""` | Prefix for the Redis Pub/Sub channel [superset-websocket/src/config.ts:69]() |
| `maxSocketBufferBytes` | `MAX_SOCKET_BUFFER_BYTES` | `0` | Outbound buffer cap for backpressure enforcement [superset-websocket/src/config.ts:76]() |
| `maxConnectionsPerChannel` | `MAX_CONNECTIONS_PER_CHANNEL` | `0` | Connection cap per channel [superset-websocket/src/config.ts:78]() |

**Sources:** [superset-websocket/src/config.ts:59-194]()

### Redis Connection Options

The `buildRedisOpts()` function configures `ioredis` instances with support for [superset-websocket/src/index.ts:149-178]():
- TCP host, port, and database selection (`db`) [superset-websocket/src/index.ts:150-154]().
- Authentication username and password credentials [superset-websocket/src/index.ts:156-160]().
- SSL/TLS encryption with configurable hostname validation via `checkServerIdentity` [superset-websocket/src/index.ts:162-175]().

**Sources:** [superset-websocket/src/index.ts:149-178](), [superset-websocket/src/config.ts:24-32]()

---

# Page: MCP Service

# MCP Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [superset/mcp_service/app.py](superset/mcp_service/app.py)
- [superset/mcp_service/chart/tool/list_charts.py](superset/mcp_service/chart/tool/list_charts.py)
- [superset/mcp_service/common/schema_discovery.py](superset/mcp_service/common/schema_discovery.py)
- [superset/mcp_service/dashboard/schemas.py](superset/mcp_service/dashboard/schemas.py)
- [superset/mcp_service/dashboard/tool/get_dashboard_info.py](superset/mcp_service/dashboard/tool/get_dashboard_info.py)
- [superset/mcp_service/dashboard/tool/list_dashboards.py](superset/mcp_service/dashboard/tool/list_dashboards.py)
- [superset/mcp_service/dataset/schemas.py](superset/mcp_service/dataset/schemas.py)
- [superset/mcp_service/dataset/tool/get_dataset_info.py](superset/mcp_service/dataset/tool/get_dataset_info.py)
- [superset/mcp_service/dataset/tool/list_datasets.py](superset/mcp_service/dataset/tool/list_datasets.py)
- [superset/mcp_service/mcp_core.py](superset/mcp_service/mcp_core.py)
- [superset/mcp_service/system/tool/get_schema.py](superset/mcp_service/system/tool/get_schema.py)
- [tests/unit_tests/mcp_service/chart/tool/test_list_charts.py](tests/unit_tests/mcp_service/chart/tool/test_list_charts.py)
- [tests/unit_tests/mcp_service/dashboard/test_dashboard_schemas.py](tests/unit_tests/mcp_service/dashboard/test_dashboard_schemas.py)
- [tests/unit_tests/mcp_service/dashboard/tool/test_dashboard_tools.py](tests/unit_tests/mcp_service/dashboard/tool/test_dashboard_tools.py)
- [tests/unit_tests/mcp_service/dataset/tool/test_dataset_tools.py](tests/unit_tests/mcp_service/dataset/tool/test_dataset_tools.py)
- [tests/unit_tests/mcp_service/system/tool/test_get_schema.py](tests/unit_tests/mcp_service/system/tool/test_get_schema.py)
- [tests/unit_tests/mcp_service/system/tool/test_mcp_core.py](tests/unit_tests/mcp_service/system/tool/test_mcp_core.py)

</details>



The Model Context Protocol (MCP) service in Apache Superset provides a standardized interface for AI agents and LLMs to interact with Superset's data visualization and exploration capabilities. By implementing the MCP specification, Superset enables external agents to programmatically discover datasets, execute SQL queries, and generate or update charts and dashboards using natural language intents. [superset/mcp_service/app.py:94-97]()

### Service Purpose
The MCP service bridges the gap between natural language prompts and Superset's internal Command-based architecture. It exposes a suite of "Tools" and "Resources" that allow an LLM to:
- **Discover**: Search for datasets, charts, and dashboards across the instance. [superset/mcp_service/app.py:126-135]()
- **Analyze**: Query the semantic layer (metrics and dimensions) or execute raw SQL. [superset/mcp_service/app.py:96-97]()
- **Visualize**: Generate interactive Explore links or save permanent charts. [superset/mcp_service/app.py:96-97]()
- **Manage**: Add charts to dashboards and update existing configurations. [superset/mcp_service/app.py:131-136]()

### Conceptual Mapping: Natural Language to Code
The following diagram illustrates how high-level user intents are mapped through the MCP Service to specific backend entities and Command patterns.

**Intent Mapping Flow**
```mermaid
graph TD
    User["User(NaturalLanguage)"] -- "Prompt" --> LLM["LLM/AIAgent"]
    LLM -- "JSON-RPC(MCP)" --> MCP_Server["MCP_Server(FastMCP)"]
    
    subgraph "MCP Service Layer"
        MCP_Server --> Tools["Tools(@tool)"]
        Tools --> Schemas["PydanticSchemas(superset/mcp_service/dashboard/schemas.py)"]
    end

    subgraph "Superset Core Logic"
        Tools -- "Calls" --> Commands["Commands(e.g.,ChartDataCommand)"]
        Commands --> DAOs["DAOs(e.g.,DatasetDAO)"]
        DAOs --> DB[("MetadataDB/Redis")]
    end

    style MCP_Server stroke-dasharray: 5 5
```
Sources: [superset/mcp_service/app.py:94-117](), [superset/mcp_service/dashboard/schemas.py:120-145]()

---

## Service Architecture

The MCP service is built on the `FastMCP` framework and integrated into the Superset Flask application as a singleton-style service. It supports both standard `stdio` communication for local agents and `SSE` (Server-Sent Events) for web-based integrations. [superset/mcp_service/app.py:19-23]()

For a comprehensive overview of the FastMCP-based server architecture, Flask singleton pattern, authentication mechanisms (API key and JWT), middleware pipeline, configuration, and deployment options including Docker and Kubernetes, see [MCP Service Architecture](#4.8.1).

Sources: [superset/mcp_service/app.py:19-23]()

---

## MCP Tools and Resources

Tools are the primary mechanism for interaction, defined using decorators from `superset_core.mcp.decorators` [superset/mcp_service/chart/tool/list_charts.py:26-29]().

### Tool Categories
| Category | Key Tools | Purpose |
| :--- | :--- | :--- |
| **Chart** | `list_charts`, `get_chart_data`, `update_chart` | Create and manipulate visualizations. [superset/mcp_service/chart/tool/list_charts.py:77-80]() |
| **Dataset** | `list_datasets`, `get_dataset_info`, `create_virtual_dataset` | Explore the semantic layer and metadata. [superset/mcp_service/dataset/tool/list_datasets.py:83-86]() |
| **Dashboard** | `list_dashboards`, `generate_dashboard`, `add_chart_to_existing_dashboard` | Manage layout and composition. [superset/mcp_service/dashboard/tool/list_dashboards.py:72-75]() |
| **SQL Lab** | `execute_sql`, `save_sql_query` | Execute raw queries against connected databases. [superset/mcp_service/app.py:116-120]() |
| **System** | `get_instance_info`, `generate_bug_report` | Monitor service status and user context. [superset/mcp_service/app.py:40-42]() |

### Code Entity Bridge: MCP Tools to Backend Commands
This diagram shows how specific MCP Tools utilize Superset's internal `Command` and `DAO` patterns to perform operations.

**Tool-to-Code Mapping**
```mermaid
graph LR
    subgraph "MCP Tools"
        T_ListCharts["list_charts(superset/mcp_service/chart/tool/list_charts.py)"]
        T_ListDatasets["list_datasets(superset/mcp_service/dataset/tool/list_datasets.py)"]
        T_ListDashboards["list_dashboards(superset/mcp_service/dashboard/tool/list_dashboards.py)"]
    end

    subgraph "Superset Backend Entities"
        D_ChartDAO["ChartDAO(superset/daos/chart.py)"]
        D_DatasetDAO["DatasetDAO(superset/daos/dataset.py)"]
        D_DashboardDAO["DashboardDAO(superset/daos/dashboard.py)"]
        MCP_Core["ModelListCore(superset/mcp_service/mcp_core.py)"]
    end

    T_ListCharts --> MCP_Core
    MCP_Core --> D_ChartDAO
    T_ListDatasets --> MCP_Core
    MCP_Core --> D_DatasetDAO
    T_ListDashboards --> MCP_Core
    MCP_Core --> D_DashboardDAO
```
Sources: [superset/mcp_service/chart/tool/list_charts.py:67-80](), [superset/mcp_service/dataset/tool/list_datasets.py:72-86](), [superset/mcp_service/dashboard/tool/list_dashboards.py:62-75](), [superset/mcp_service/mcp_core.py:156-160]()

For details on available MCP tools for charts, dashboards, datasets, SQL Lab, semantic layers, and system operations, including schema definitions, validation pipelines, and the tool search/discovery mechanism, see [MCP Tools and Resources](#4.8.2).

Sources: [superset/mcp_service/chart/tool/list_charts.py:67-80](), [superset/mcp_service/dataset/tool/list_datasets.py:72-86](), [superset/mcp_service/dashboard/tool/list_dashboards.py:62-75]()

---

## Configuration and Deployment

The service is configurable via `superset_config.py`. Key configuration settings manage Role-Based Access Control, tool suppression, debugging options, and guest authentication modes to ensure that AI agents operate under the same security constraints as human users.

Sources: [superset/mcp_service/app.py:113-122]()

---

# Page: MCP Service Architecture

# MCP Service Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [superset/cli/mcp.py](superset/cli/mcp.py)
- [superset/mcp_service/ARCHITECTURE.md](superset/mcp_service/ARCHITECTURE.md)
- [superset/mcp_service/PRODUCTION.md](superset/mcp_service/PRODUCTION.md)
- [superset/mcp_service/SECURITY.md](superset/mcp_service/SECURITY.md)
- [superset/mcp_service/__init__.py](superset/mcp_service/__init__.py)
- [superset/mcp_service/__main__.py](superset/mcp_service/__main__.py)
- [superset/mcp_service/app.py](superset/mcp_service/app.py)
- [superset/mcp_service/auth.py](superset/mcp_service/auth.py)
- [superset/mcp_service/bin/superset-mcp.js](superset/mcp_service/bin/superset-mcp.js)
- [superset/mcp_service/chart/tool/list_charts.py](superset/mcp_service/chart/tool/list_charts.py)
- [superset/mcp_service/common/__init__.py](superset/mcp_service/common/__init__.py)
- [superset/mcp_service/common/schema_discovery.py](superset/mcp_service/common/schema_discovery.py)
- [superset/mcp_service/composite_token_verifier.py](superset/mcp_service/composite_token_verifier.py)
- [superset/mcp_service/constants.py](superset/mcp_service/constants.py)
- [superset/mcp_service/dashboard/schemas.py](superset/mcp_service/dashboard/schemas.py)
- [superset/mcp_service/dashboard/tool/get_dashboard_info.py](superset/mcp_service/dashboard/tool/get_dashboard_info.py)
- [superset/mcp_service/dashboard/tool/list_dashboards.py](superset/mcp_service/dashboard/tool/list_dashboards.py)
- [superset/mcp_service/dataset/schemas.py](superset/mcp_service/dataset/schemas.py)
- [superset/mcp_service/dataset/tool/get_dataset_info.py](superset/mcp_service/dataset/tool/get_dataset_info.py)
- [superset/mcp_service/dataset/tool/list_datasets.py](superset/mcp_service/dataset/tool/list_datasets.py)
- [superset/mcp_service/jwt_verifier.py](superset/mcp_service/jwt_verifier.py)
- [superset/mcp_service/mcp_config.py](superset/mcp_service/mcp_config.py)
- [superset/mcp_service/mcp_core.py](superset/mcp_service/mcp_core.py)
- [superset/mcp_service/middleware.py](superset/mcp_service/middleware.py)
- [superset/mcp_service/server.py](superset/mcp_service/server.py)
- [superset/mcp_service/system/tool/get_schema.py](superset/mcp_service/system/tool/get_schema.py)
- [superset/mcp_service/utils/token_utils.py](superset/mcp_service/utils/token_utils.py)
- [tests/unit_tests/mcp_service/chart/tool/test_list_charts.py](tests/unit_tests/mcp_service/chart/tool/test_list_charts.py)
- [tests/unit_tests/mcp_service/dashboard/test_dashboard_schemas.py](tests/unit_tests/mcp_service/dashboard/test_dashboard_schemas.py)
- [tests/unit_tests/mcp_service/dashboard/tool/test_dashboard_tools.py](tests/unit_tests/mcp_service/dashboard/tool/test_dashboard_tools.py)
- [tests/unit_tests/mcp_service/dataset/tool/test_dataset_tools.py](tests/unit_tests/mcp_service/dataset/tool/test_dataset_tools.py)
- [tests/unit_tests/mcp_service/system/tool/test_get_schema.py](tests/unit_tests/mcp_service/system/tool/test_get_schema.py)
- [tests/unit_tests/mcp_service/system/tool/test_mcp_core.py](tests/unit_tests/mcp_service/system/tool/test_mcp_core.py)
- [tests/unit_tests/mcp_service/test_auth_api_key.py](tests/unit_tests/mcp_service/test_auth_api_key.py)
- [tests/unit_tests/mcp_service/test_auth_rbac.py](tests/unit_tests/mcp_service/test_auth_rbac.py)
- [tests/unit_tests/mcp_service/test_auth_user_resolution.py](tests/unit_tests/mcp_service/test_auth_user_resolution.py)
- [tests/unit_tests/mcp_service/test_composite_token_verifier.py](tests/unit_tests/mcp_service/test_composite_token_verifier.py)
- [tests/unit_tests/mcp_service/test_jwt_verifier.py](tests/unit_tests/mcp_service/test_jwt_verifier.py)
- [tests/unit_tests/mcp_service/test_jwt_verifier_browser_hello.py](tests/unit_tests/mcp_service/test_jwt_verifier_browser_hello.py)
- [tests/unit_tests/mcp_service/test_mcp_config.py](tests/unit_tests/mcp_service/test_mcp_config.py)
- [tests/unit_tests/mcp_service/test_mcp_e2e_smoke.py](tests/unit_tests/mcp_service/test_mcp_e2e_smoke.py)
- [tests/unit_tests/mcp_service/test_mcp_multi_issuer_identity_binding.py](tests/unit_tests/mcp_service/test_mcp_multi_issuer_identity_binding.py)
- [tests/unit_tests/mcp_service/test_mcp_server.py](tests/unit_tests/mcp_service/test_mcp_server.py)
- [tests/unit_tests/mcp_service/test_middleware.py](tests/unit_tests/mcp_service/test_middleware.py)
- [tests/unit_tests/mcp_service/test_middleware_logging.py](tests/unit_tests/mcp_service/test_middleware_logging.py)
- [tests/unit_tests/mcp_service/test_tool_search_transform.py](tests/unit_tests/mcp_service/test_tool_search_transform.py)
- [tests/unit_tests/mcp_service/utils/test_sanitization_unicode_ordering.py](tests/unit_tests/mcp_service/utils/test_sanitization_unicode_ordering.py)
- [tests/unit_tests/mcp_service/utils/test_token_utils.py](tests/unit_tests/mcp_service/utils/test_token_utils.py)
- [tests/unit_tests/test_mcp_stdio_entrypoint.py](tests/unit_tests/test_mcp_stdio_entrypoint.py)

</details>



The Model Context Protocol (MCP) service in Apache Superset enables AI agents to interact programmatically with Superset's core entities, including dashboards, charts, datasets, and SQL Lab. Built on the `FastMCP` framework, the service integrates tightly with Superset's Flask backend, security manager (`security_manager`), and database abstraction layers.

## System Overview

The MCP service acts as a bridge between the natural language space of LLMs and the code entity space of Superset. It uses an application factory pattern to initialize a server that can execute either in a standalone process (`__main__.py`) or embedded within containerized deployments.

### High-Level Component Interaction

The diagram below illustrates how requests flow from an MCP client through the middleware and authentication pipelines down to Superset backend code entities.

**Figure 1: MCP Request Flow and Code Entities**

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["MCPClient (e.g., Claude Desktop)"]
    end

    subgraph "MCP_Service_Layer"
        B["FastMCP (superset/mcp_service/app.py)"]
        C["MiddlewarePipeline (superset/mcp_service/middleware.py)"]
        D["AuthHandler (superset/mcp_service/auth.py)"]
    end

    subgraph "Code_Entity_Space"
        E["ToolFunctions (@mcp.tool decorators)"]
        F["SecurityManager (FAB validate_api_key)"]
        G["FlaskAppContext (_get_app_context_manager)"]
        H["DatabaseEngine (BaseEngineSpec)"]
    end

    A -- "JSON-RPC via stdio or Streamable-HTTP" --> B
    B --> C
    C -- "check_tool_permission()" --> D
    D -- "validate_api_key() / JWTVerifier" --> F
    C --> E
    E -- "push app context" --> G
    E -- "query execution" --> H
```
Sources: [superset/mcp_service/app.py:18-23](), [superset/mcp_service/server.py:35-48](), [superset/mcp_service/auth.py:18-45](), [superset/mcp_service/middleware.py:27-48]()

## FastMCP Server Architecture and Flask Singleton Pattern

The service leverages `FastMCP` from the `fastmcp` package to define tools and transport layers. 

### Application Factory and Initialization
The application uses the `create_mcp_app` factory function to construct and configure `FastMCP` instances `[superset/mcp_service/app.py:18-23]()`. Tool modules register their functions via the `@mcp.tool` decorator (`[superset/mcp_service/chart/tool/list_charts.py:67-76]()`), which are subsequently aggregated into the server instance. The lifecycle is coordinated with the Flask application context using a singleton pattern, ensuring that database sessions and security configurations initialized in Superset are shared across asynchronous tool executions.

Sources: [superset/mcp_service/app.py:18-23](), [superset/mcp_service/chart/tool/list_charts.py:67-76]()

## Middleware Pipeline

The MCP service executes an ordered middleware pipeline to handle cross-cutting concerns such as error handling, logging, response size limiting, visibility checks, and developer convenience helpers.

| Middleware | Role / Implementation Details | File Reference |
| :--- | :--- | :--- |
| `LoggingMiddleware` | Intercepts requests/responses, logging execution metrics and duration via Superset's `event_logger`. | [superset/mcp_service/middleware.py:41](), [superset/mcp_service/middleware.py:205-212]() |
| `GlobalErrorHandlerMiddleware` | Catches exceptions, sanitizes sensitive data (credentials, keys) using `_sanitize_error_for_logging`, and classifies user vs system errors. | [superset/mcp_service/middleware.py:44](), [superset/mcp_service/middleware.py:74-142]() |
| `ResponseSizeGuardMiddleware` | Enforces token limits (default `25,000` tokens) to prevent LLM context exhaustion, warning or blocking oversized responses. | [superset/mcp_service/middleware.py:43](), [tests/unit_tests/mcp_service/test_middleware.py:54-78]() |
| `StructuredContentStripperMiddleware` | Strips redundant nested keys from payloads to optimize token consumption. | [superset/mcp_service/server.py:47](), [superset/mcp_service/middleware.py:47]() |
| `RBACToolVisibilityMiddleware` | Filters registered tools dynamically using `is_tool_visible_to_current_user` to hide restricted tools. | [superset/mcp_service/middleware.py:46](), [superset/mcp_service/auth.py:260-262]() |
| `BrowserHelloMiddleware` | Serves an HTML configuration page (`_DEFAULT_HELLO_PAGE_CONFIG`) for browser-based inspection and client configuration snippets. | [superset/mcp_service/jwt_verifier.py:43-50](), [superset/mcp_service/jwt_verifier.py:166-176]() |

Sources: [superset/mcp_service/middleware.py:40-48](), [superset/mcp_service/server.py:35-48](), [superset/mcp_service/jwt_verifier.py:43-50](), [tests/unit_tests/mcp_service/test_middleware.py:54-78]()

## Authentication Mechanisms

Authentication is managed via `get_user_from_request` [superset/mcp_service/auth.py:203-205](), supporting multiple authorization channels:

1.  **JWT Tokens**: Processed by `DetailedJWTVerifier` and `DetailedBearerAuthBackend` [superset/mcp_service/jwt_verifier.py:18-45](). It validates claims, enforces scope restrictions (`_token_scope_allows`), and implements tiered logging (warnings for generic auth failures, debug for token claims).
2.  **API Keys**: Validated via Flask-AppBuilder's `SecurityManager.validate_api_key()` using configurable key prefixes (e.g., `sst_`) [superset/mcp_service/auth.py:35-40](). Keys inherit the underlying user's RBAC roles.
3.  **Development Mode**: Fallback configuration using `MCP_DEV_USERNAME` when authentication sources are omitted [superset/mcp_service/mcp_config.py:51-53]().

### User Context & RBAC Flow

```mermaid
graph TD
    subgraph "Authentication_Inputs"
        A["API Key (sst_...)"]
        B["JWT Access Token"]
        C["Dev Username (MCP_DEV_USERNAME)"]
    end

    subgraph "Auth_Subsystem"
        D["get_user_from_request() (superset/mcp_service/auth.py)"]
        E["DetailedJWTVerifier.load_access_token()"]
        F["SecurityManager.validate_api_key()"]
    end

    subgraph "Security_Context"
        G["load_user_with_relationships()"]
        H["MCPUser (User or GuestUser)"]
        I["Flask g.user & _mcp_user_id_var"]
    end

    A --> D
    B --> D
    C --> D
    D -- "Bearer Token" --> E
    D -- "API Key" --> F
    E --> G
    F --> G
    C --> G
    G --> H
    H --> I
```
Sources: [superset/mcp_service/auth.py:30-45](), [superset/mcp_service/auth.py:148-189](), [superset/mcp_service/jwt_verifier.py:18-45]()

## Configuration

The MCP service behavior is controlled through keys defined in `superset/mcp_service/mcp_config.py`:

*   `MCP_STATELESS_HTTP`: Boolean (default `True`). Determines whether HTTP sessions are ephemeral or tracked across requests via `Mcp-Session-Id` [superset/mcp_service/mcp_config.py:69-85]().
*   `MCP_RBAC_ENABLED`: Boolean (default `True`). Toggles whether tool access is verified against FAB permissions before execution [superset/mcp_service/mcp_config.py:87-89]().
*   `MCP_DISABLED_TOOLS`: Set of strings. Suppresses specific tool registration at startup to avoid namespace collisions [superset/mcp_service/mcp_config.py:91-102]().
*   `MCP_ERROR_HOOK`: Callable hook for external error reporting frameworks (e.g., Sentry) when system-class errors occur [superset/mcp_service/mcp_config.py:104-130]().

Sources: [superset/mcp_service/mcp_config.py:17-130]()

## Deployment Options

The MCP service supports both single-pod and distributed multi-pod topologies.

### Deployment Topologies

| Deployment Mode | Session & Event Management | Storage Architecture |
| :--- | :--- | :--- |
| **Single-Pod (Development)** | In-memory `EventStore` | Local process memory dictionaries |
| **Multi-Pod (Production)** | Redis-backed event store (`_create_redis_store`) | Redis clusters with `mcp_events_` key prefixes |

### Docker and Kubernetes Deployment
In production container environments (Docker Compose and Kubernetes Helm charts), the service runs via `uvicorn` using entrypoints defined in `superset/mcp_service/__main__.py`. For multi-pod Kubernetes setups, `MCP_STATELESS_HTTP = False` requires session-affinity routing configured at the ingress/mesh layer based on the `Mcp-Session-Id` header to ensure stateful continuity across transport reconnection events [superset/mcp_service/mcp_config.py:69-85]().

Sources: [superset/mcp_service/mcp_config.py:69-85](), [superset/mcp_service/server.py:21-51]()

---

# Page: MCP Tools and Resources

# MCP Tools and Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [superset/mcp_service/app.py](superset/mcp_service/app.py)
- [superset/mcp_service/chart/ascii_charts.py](superset/mcp_service/chart/ascii_charts.py)
- [superset/mcp_service/chart/chart_helpers.py](superset/mcp_service/chart/chart_helpers.py)
- [superset/mcp_service/chart/chart_utils.py](superset/mcp_service/chart/chart_utils.py)
- [superset/mcp_service/chart/plugins/__init__.py](superset/mcp_service/chart/plugins/__init__.py)
- [superset/mcp_service/chart/plugins/big_number.py](superset/mcp_service/chart/plugins/big_number.py)
- [superset/mcp_service/chart/plugins/box_plot.py](superset/mcp_service/chart/plugins/box_plot.py)
- [superset/mcp_service/chart/plugins/gauge.py](superset/mcp_service/chart/plugins/gauge.py)
- [superset/mcp_service/chart/plugins/histogram.py](superset/mcp_service/chart/plugins/histogram.py)
- [superset/mcp_service/chart/plugins/table.py](superset/mcp_service/chart/plugins/table.py)
- [superset/mcp_service/chart/schemas.py](superset/mcp_service/chart/schemas.py)
- [superset/mcp_service/chart/tool/generate_chart.py](superset/mcp_service/chart/tool/generate_chart.py)
- [superset/mcp_service/chart/tool/get_chart_data.py](superset/mcp_service/chart/tool/get_chart_data.py)
- [superset/mcp_service/chart/tool/get_chart_info.py](superset/mcp_service/chart/tool/get_chart_info.py)
- [superset/mcp_service/chart/tool/get_chart_preview.py](superset/mcp_service/chart/tool/get_chart_preview.py)
- [superset/mcp_service/chart/tool/get_chart_sql.py](superset/mcp_service/chart/tool/get_chart_sql.py)
- [superset/mcp_service/chart/tool/get_chart_type_schema.py](superset/mcp_service/chart/tool/get_chart_type_schema.py)
- [superset/mcp_service/chart/tool/list_charts.py](superset/mcp_service/chart/tool/list_charts.py)
- [superset/mcp_service/chart/tool/update_chart.py](superset/mcp_service/chart/tool/update_chart.py)
- [superset/mcp_service/chart/tool/update_chart_preview.py](superset/mcp_service/chart/tool/update_chart_preview.py)
- [superset/mcp_service/chart/validation/dataset_validator.py](superset/mcp_service/chart/validation/dataset_validator.py)
- [superset/mcp_service/chart/validation/pipeline.py](superset/mcp_service/chart/validation/pipeline.py)
- [superset/mcp_service/chart/validation/runtime/__init__.py](superset/mcp_service/chart/validation/runtime/__init__.py)
- [superset/mcp_service/chart/validation/runtime/chart_type_suggester.py](superset/mcp_service/chart/validation/runtime/chart_type_suggester.py)
- [superset/mcp_service/chart/validation/schema_validator.py](superset/mcp_service/chart/validation/schema_validator.py)
- [superset/mcp_service/common/schema_discovery.py](superset/mcp_service/common/schema_discovery.py)
- [superset/mcp_service/dashboard/schemas.py](superset/mcp_service/dashboard/schemas.py)
- [superset/mcp_service/dashboard/tool/add_chart_to_existing_dashboard.py](superset/mcp_service/dashboard/tool/add_chart_to_existing_dashboard.py)
- [superset/mcp_service/dashboard/tool/generate_dashboard.py](superset/mcp_service/dashboard/tool/generate_dashboard.py)
- [superset/mcp_service/dashboard/tool/get_dashboard_info.py](superset/mcp_service/dashboard/tool/get_dashboard_info.py)
- [superset/mcp_service/dashboard/tool/list_dashboards.py](superset/mcp_service/dashboard/tool/list_dashboards.py)
- [superset/mcp_service/database/__init__.py](superset/mcp_service/database/__init__.py)
- [superset/mcp_service/database/schemas.py](superset/mcp_service/database/schemas.py)
- [superset/mcp_service/database/tool/__init__.py](superset/mcp_service/database/tool/__init__.py)
- [superset/mcp_service/database/tool/get_database_info.py](superset/mcp_service/database/tool/get_database_info.py)
- [superset/mcp_service/database/tool/list_databases.py](superset/mcp_service/database/tool/list_databases.py)
- [superset/mcp_service/dataset/schemas.py](superset/mcp_service/dataset/schemas.py)
- [superset/mcp_service/dataset/tool/get_dataset_info.py](superset/mcp_service/dataset/tool/get_dataset_info.py)
- [superset/mcp_service/dataset/tool/list_datasets.py](superset/mcp_service/dataset/tool/list_datasets.py)
- [superset/mcp_service/explore/schemas.py](superset/mcp_service/explore/schemas.py)
- [superset/mcp_service/explore/tool/generate_explore_link.py](superset/mcp_service/explore/tool/generate_explore_link.py)
- [superset/mcp_service/mcp_core.py](superset/mcp_service/mcp_core.py)
- [superset/mcp_service/sql_lab/schemas.py](superset/mcp_service/sql_lab/schemas.py)
- [superset/mcp_service/sql_lab/tool/execute_sql.py](superset/mcp_service/sql_lab/tool/execute_sql.py)
- [superset/mcp_service/sql_lab/tool/open_sql_lab_with_context.py](superset/mcp_service/sql_lab/tool/open_sql_lab_with_context.py)
- [superset/mcp_service/system/tool/get_schema.py](superset/mcp_service/system/tool/get_schema.py)
- [superset/mcp_service/utils/error_builder.py](superset/mcp_service/utils/error_builder.py)
- [superset/mcp_service/utils/schema_utils.py](superset/mcp_service/utils/schema_utils.py)
- [superset/mcp_service/utils/url_utils.py](superset/mcp_service/utils/url_utils.py)
- [tests/unit_tests/mcp_service/chart/test_ascii_charts.py](tests/unit_tests/mcp_service/chart/test_ascii_charts.py)
- [tests/unit_tests/mcp_service/chart/test_big_number_chart.py](tests/unit_tests/mcp_service/chart/test_big_number_chart.py)
- [tests/unit_tests/mcp_service/chart/test_chart_helpers.py](tests/unit_tests/mcp_service/chart/test_chart_helpers.py)
- [tests/unit_tests/mcp_service/chart/test_chart_schemas.py](tests/unit_tests/mcp_service/chart/test_chart_schemas.py)
- [tests/unit_tests/mcp_service/chart/test_chart_utils.py](tests/unit_tests/mcp_service/chart/test_chart_utils.py)
- [tests/unit_tests/mcp_service/chart/test_gauge_chart.py](tests/unit_tests/mcp_service/chart/test_gauge_chart.py)
- [tests/unit_tests/mcp_service/chart/test_histogram_boxplot_charts.py](tests/unit_tests/mcp_service/chart/test_histogram_boxplot_charts.py)
- [tests/unit_tests/mcp_service/chart/test_new_chart_types.py](tests/unit_tests/mcp_service/chart/test_new_chart_types.py)
- [tests/unit_tests/mcp_service/chart/tool/test_generate_chart.py](tests/unit_tests/mcp_service/chart/tool/test_generate_chart.py)
- [tests/unit_tests/mcp_service/chart/tool/test_get_chart_data.py](tests/unit_tests/mcp_service/chart/tool/test_get_chart_data.py)
- [tests/unit_tests/mcp_service/chart/tool/test_get_chart_preview.py](tests/unit_tests/mcp_service/chart/tool/test_get_chart_preview.py)
- [tests/unit_tests/mcp_service/chart/tool/test_get_chart_sql.py](tests/unit_tests/mcp_service/chart/tool/test_get_chart_sql.py)
- [tests/unit_tests/mcp_service/chart/tool/test_get_chart_type_schema.py](tests/unit_tests/mcp_service/chart/tool/test_get_chart_type_schema.py)
- [tests/unit_tests/mcp_service/chart/tool/test_list_charts.py](tests/unit_tests/mcp_service/chart/tool/test_list_charts.py)
- [tests/unit_tests/mcp_service/chart/tool/test_update_chart.py](tests/unit_tests/mcp_service/chart/tool/test_update_chart.py)
- [tests/unit_tests/mcp_service/chart/tool/test_update_chart_preview.py](tests/unit_tests/mcp_service/chart/tool/test_update_chart_preview.py)
- [tests/unit_tests/mcp_service/chart/validation/test_column_name_normalization.py](tests/unit_tests/mcp_service/chart/validation/test_column_name_normalization.py)
- [tests/unit_tests/mcp_service/chart/validation/test_dataset_validator.py](tests/unit_tests/mcp_service/chart/validation/test_dataset_validator.py)
- [tests/unit_tests/mcp_service/chart/validation/test_pipeline_error_surface.py](tests/unit_tests/mcp_service/chart/validation/test_pipeline_error_surface.py)
- [tests/unit_tests/mcp_service/chart/validation/test_runtime_validator.py](tests/unit_tests/mcp_service/chart/validation/test_runtime_validator.py)
- [tests/unit_tests/mcp_service/dashboard/test_dashboard_schemas.py](tests/unit_tests/mcp_service/dashboard/test_dashboard_schemas.py)
- [tests/unit_tests/mcp_service/dashboard/tool/test_add_chart_to_existing_dashboard.py](tests/unit_tests/mcp_service/dashboard/tool/test_add_chart_to_existing_dashboard.py)
- [tests/unit_tests/mcp_service/dashboard/tool/test_dashboard_generation.py](tests/unit_tests/mcp_service/dashboard/tool/test_dashboard_generation.py)
- [tests/unit_tests/mcp_service/dashboard/tool/test_dashboard_tools.py](tests/unit_tests/mcp_service/dashboard/tool/test_dashboard_tools.py)
- [tests/unit_tests/mcp_service/database/__init__.py](tests/unit_tests/mcp_service/database/__init__.py)
- [tests/unit_tests/mcp_service/database/tool/test_database_tools.py](tests/unit_tests/mcp_service/database/tool/test_database_tools.py)
- [tests/unit_tests/mcp_service/dataset/tool/test_dataset_tools.py](tests/unit_tests/mcp_service/dataset/tool/test_dataset_tools.py)
- [tests/unit_tests/mcp_service/explore/tool/test_generate_explore_link.py](tests/unit_tests/mcp_service/explore/tool/test_generate_explore_link.py)
- [tests/unit_tests/mcp_service/sql_lab/tool/test_execute_sql.py](tests/unit_tests/mcp_service/sql_lab/tool/test_execute_sql.py)
- [tests/unit_tests/mcp_service/system/tool/test_get_schema.py](tests/unit_tests/mcp_service/system/tool/test_get_schema.py)
- [tests/unit_tests/mcp_service/system/tool/test_mcp_core.py](tests/unit_tests/mcp_service/system/tool/test_mcp_core.py)
- [tests/unit_tests/mcp_service/test_url_utils.py](tests/unit_tests/mcp_service/test_url_utils.py)
- [tests/unit_tests/mcp_service/utils/test_schema_utils.py](tests/unit_tests/mcp_service/utils/test_schema_utils.py)

</details>



The purpose and scope of this document is to provide a comprehensive technical specification of the Model Context Protocol (MCP) tools and resources exposed by Apache Superset's MCP service (`superset/mcp_service/`). This subsystem bridges natural language requests from AI agents to Superset's internal Command-pattern based business logic, data models, and visualization engines.

---

## 1. Overview of Tool Categories and Discovery Mechanism

The MCP service organizes tools into functional domains governed by strict Pydantic schemas for request validation and response serialization (`superset/mcp_service/app.py` [127-136]()). 

| Category | Primary Tools | Key Responsibilities |
| :--- | :--- | :--- |
| **Charts** | `generate_chart`, `get_chart_data`, `update_chart`, `list_charts`, `get_chart_info`, `get_chart_preview`, `get_chart_sql`, `update_chart_preview` | Creation, data extraction, and modification of visual components. |
| **Dashboards** | `generate_dashboard`, `list_dashboards`, `add_chart_to_existing_dashboard`, `manage_native_filters`, `duplicate_dashboard`, `restore_dashboard` | Layout management, tab orchestration, and lifecycle operations. |
| **Datasets** | `list_datasets`, `get_dataset_info` | Metadata discovery, schema inspection, and virtual dataset creation. |
| **Explore** | `generate_explore_link` | Generating transient states (permalinks) for interactive UI redirection. |
| **SQL Lab** | `execute_sql`, `save_sql_query` | Executing direct SQL queries and persisting query context. |
| **System** | `get_schema`, `get_instance_info`, `health_check` | Discovery of tool capabilities, user identity, and instance metadata. |

The tool discovery mechanism relies on `get_schema` [superset/mcp_service/system/tool/get_schema.py]() and `get_instance_info` [superset/mcp_service/app.py` [39-43]()], which dynamically inspect user permissions and render available tools while omitting suppressed or unauthorized options (`superset/mcp_service/app.py` [64-83]()).

Sources: `superset/mcp_service/app.py` [64-136](), `superset/mcp_service/chart/tool/generate_chart.py` [67-77]().

---

## 2. Chart Tools and Visualization Logic

Chart tools manage the translation of simplified, LLM-friendly configuration payloads into Superset's internal `form_data` structure, handling validation, compilation, and persistence.

### Natural Language to Code Entity Space: Chart Generation Pipeline
The following sequence diagram bridges natural language input space to exact Python functions and classes in the codebase during chart generation.

**Chart Generation Code Entity Mapping**
```mermaid
sequenceDiagram
    participant NL as "Natural Language Request"
    participant Tool as "generate_chart(request, ctx)"
    participant Validator as "validate_chart_dataset(datasource_id)"
    participant Mapper as "map_config_to_form_data(config)"
    participant Comp as "_compile_chart(form_data)"
    participant DB as "DatasetDAO.find_by_id()"

    NL->>Tool: "GenerateChartRequest"
    Tool->>Validator: "validate_chart_dataset()"
    Validator->>DB: "find_by_id(skip_base_filter)"
    DB-->>Validator: "SqlaTable model"
    Validator-->>Tool: "DatasetValidationResult"
    
    Tool->>Mapper: "map_config_to_form_data()"
    Mapper-->>Tool: "form_data dict"
    
    alt save_chart=False (Preview Mode)
        Tool->>Comp: "_compile_chart(form_data)"
        Comp-->>Tool: "CompileResult (SQL + Sample)"
        Tool-->>NL: "GenerateChartResponse"
    else save_chart=True (Persist Mode)
        Tool->>DB: "session.add(Slice)"
        DB-->>Tool: "Saved Chart ID"
        Tool-->>NL: "GenerateChartResponse (Persistent URL)"
    end
```
Sources: `superset/mcp_service/chart/tool/generate_chart.py` [67-80](), `superset/mcp_service/chart/chart_utils.py` [80-168](), `superset/mcp_service/chart/compile.py` [41-46]().

### Configuration Mapping and Table Modifications
High-level configurations such as `XYChartConfig` and `TableChartConfig` are mapped via `map_config_to_form_data` in `superset/mcp_service/chart/chart_utils.py` [35-42](). 
*   **Metric Objects:** `create_metric_object` translates `ColumnRef` models into Superset's metric JSON dictionaries or plain strings for saved metrics [tests/unit_tests/mcp_service/chart/test_chart_utils.py:78-137]().
*   **Table Column Appending:** `update_chart` supports partial updates via `_append_table_columns`, merging new columns or metrics into table configurations without breaking existing width or formatting settings (`superset/mcp_service/chart/tool/update_chart.py` [144-184]()).

Sources: `superset/mcp_service/chart/chart_utils.py` [35-56](), `superset/mcp_service/chart/tool/update_chart.py` [144-184](), `tests/unit_tests/mcp_service/chart/test_chart_utils.py` [78-137]().

---

## 3. Dashboard and Layout Management

Dashboards are assembled using structural layout trees (`GRID > ROW > COLUMN > CHART`). 

### Dashboard Layout Generation and Filters
The tool `generate_dashboard` constructs container hierarchies using unique component IDs (`generate_id("ROW")`, `generate_id("COLUMN")`). Adding charts to existing layouts is handled by `add_chart_to_existing_dashboard` using `_find_next_row_position` (`superset/mcp_service/dashboard/tool/add_chart_to_existing_dashboard.py` [33-39]()).

### Natural Language Space to Code Entity Space: Dashboard Operations
The following diagram highlights the relationship between dashboard request schemas and persistence models.

**Dashboard Entity Mapping**
```mermaid
classDiagram
    class ListDashboardsRequest {
        +str deleted_state
        +bool published
        +List~DashboardFilter~ filters
    }
    class DashboardInfo {
        +int id
        +str dashboard_title
        +bool published
        +List~TagInfo~ tags
        +List~SubjectInfo~ editors
    }
    class DashboardDAO {
        +find_by_id(id)
        +get_paginated_list(request)
    }
    class Dashboard {
        +int id
        +str position_json
        +List~Slice~ slices
    }

    ListDashboardsRequest --> DashboardDAO : "queries via"
    DashboardDAO --> Dashboard : "fetches ORM instance"
    Dashboard --> DashboardInfo : "serializes into"
```
Sources: `superset/mcp_service/dashboard/schemas.py` [152-204](), `superset/mcp_service/dashboard/tool/list_dashboards.py` [1-40]().

---

## 4. Datasets, Explore, and SQL Lab Tools

### Dataset Inspection and Access Control
Dataset tools (`list_datasets`, `get_dataset_info`) require data model metadata access permissions verified via `user_can_view_data_model_metadata` (`tests/unit_tests/mcp_service/dataset/tool/test_dataset_tools.py` [105-112]()). Restricted users receive a structured `DATA_MODEL_METADATA_ERROR_TYPE` denial payload (`tests/unit_tests/mcp_service/dataset/tool/test_dataset_tools.py` [115-130]()).

### Explore Links and SQL Execution
*   `generate_explore_link` utilizes `CreateExplorePermalinkCommand` to generate database-backed ephemeral/durable URLs (`superset/mcp_service/chart/chart_utils.py` [180-189]()).
*   `execute_sql` executes queries against permitted database backends via `SQLLab`, returning structured rows, columns with `GenericDataType` bindings, and execution metadata (`superset/mcp_service/sql_lab/tool/execute_sql.py` [1-25]()).

Sources: `superset/mcp_service/dataset/schemas.py` [66-106](), `superset/mcp_service/sql_lab/tool/execute_sql.py` [1-25](), `tests/unit_tests/mcp_service/dataset/tool/test_dataset_tools.py` [105-130]().

---

## 5. Schema Definitions, Sanitization, and Validation Pipelines

### Validation Pipeline Architecture
1.  **Schema Enforcement:** Pydantic models validate all tool requests and format responses (`ChartInfo`, `DashboardInfo`, `DatasetInfo`) (`superset/mcp_service/chart/schemas.py` [110-192](), `superset/mcp_service/dashboard/schemas.py` [120-137]()).
2.  **Dataset Validation:** `validate_chart_dataset` runs checks against `DatasetDAO` to prevent broken references or missing table states (`superset/mcp_service/chart/chart_utils.py` [80-168]()).
3.  **Sanitization & Trust Boundaries:** Tool results are treated as user-controlled data. System prompts explicitly establish instruction authority rules, ensuring data values cannot override system instructions (`superset/mcp_service/app.py` [99-112]()).

Sources: `superset/mcp_service/app.py` [99-123](), `superset/mcp_service/chart/chart_utils.py` [80-168](), `superset/mcp_service/chart/schemas.py` [110-192]().

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.envrc.example](.envrc.example)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [docker-compose-image-tag.yml](docker-compose-image-tag.yml)
- [docker-compose-light.yml](docker-compose-light.yml)
- [docker-compose-non-dev.yml](docker-compose-non-dev.yml)
- [docker-compose.yml](docker-compose.yml)
- [docker/.env](docker/.env)
- [docker/.env-local.example](docker/.env-local.example)
- [docker/docker-bootstrap.sh](docker/docker-bootstrap.sh)
- [docker/docker-frontend.sh](docker/docker-frontend.sh)
- [docker/entrypoints/docker-ci.sh](docker/entrypoints/docker-ci.sh)
- [helm/superset/Chart.lock](helm/superset/Chart.lock)
- [helm/superset/Chart.yaml](helm/superset/Chart.yaml)
- [helm/superset/README.md](helm/superset/README.md)
- [helm/superset/templates/_helpers.tpl](helm/superset/templates/_helpers.tpl)
- [helm/superset/templates/configmap-superset.yaml](helm/superset/templates/configmap-superset.yaml)
- [helm/superset/templates/deployment-beat.yaml](helm/superset/templates/deployment-beat.yaml)
- [helm/superset/templates/deployment-flower.yaml](helm/superset/templates/deployment-flower.yaml)
- [helm/superset/templates/deployment-worker.yaml](helm/superset/templates/deployment-worker.yaml)
- [helm/superset/templates/deployment-ws.yaml](helm/superset/templates/deployment-ws.yaml)
- [helm/superset/templates/deployment.yaml](helm/superset/templates/deployment.yaml)
- [helm/superset/templates/ingress.yaml](helm/superset/templates/ingress.yaml)
- [helm/superset/templates/init-job.yaml](helm/superset/templates/init-job.yaml)
- [helm/superset/templates/secret-env.yaml](helm/superset/templates/secret-env.yaml)
- [helm/superset/templates/secret-superset-config.yaml](helm/superset/templates/secret-superset-config.yaml)
- [helm/superset/templates/secret-ws.yaml](helm/superset/templates/secret-ws.yaml)
- [helm/superset/values.yaml](helm/superset/values.yaml)
- [requirements/translations.in](requirements/translations.in)
- [scripts/__init__.py](scripts/__init__.py)
- [scripts/change_detector.py](scripts/change_detector.py)
- [scripts/docker-compose-up.sh](scripts/docker-compose-up.sh)
- [superset-frontend/.gitignore](superset-frontend/.gitignore)
- [superset-frontend/tools/webpack.proxy-config.test.js](superset-frontend/tools/webpack.proxy-config.test.js)
- [superset-frontend/webpack.config.js](superset-frontend/webpack.config.js)
- [superset-frontend/webpack.proxy-config.js](superset-frontend/webpack.proxy-config.js)
- [tests/unit_tests/docker_compose_image_tag_test.py](tests/unit_tests/docker_compose_image_tag_test.py)
- [tests/unit_tests/scheduled_docker_image_refresh_test.py](tests/unit_tests/scheduled_docker_image_refresh_test.py)
- [tests/unit_tests/scripts/change_detector_test.py](tests/unit_tests/scripts/change_detector_test.py)

</details>



Apache Superset supports two primary deployment strategies: Docker Compose for local development environments and Kubernetes Helm for production deployments. Both strategies utilize the same multi-stage Docker build system and share common architectural components, but differ in orchestration, scalability, and operational complexity.

This page provides a high-level overview of deployment architecture common to both strategies. For comprehensive implementation details, refer to the child pages:
- [Docker Images and Docker Compose](#5.1) — Document the multi-stage `Dockerfile`, helper scripts in `docker/`, and Docker Compose setups for local development including hot reloading and multi-instance support.
- [Kubernetes Helm Deployment](#5.2) — Explain the Helm chart in `helm/superset/` for Kubernetes deployment, including service configuration, Celery worker/beat/flower deployments, scaling, secrets management, and initialization jobs.

## Deployment Strategy Comparison

| Aspect | Docker Compose | Kubernetes Helm |
|--------|---------------|-----------------|
| **Primary Use Case** | Local development, testing | Production, staging environments |
| **Orchestration** | `docker-compose.yml` [docker-compose.yml:1-181]() | Helm charts in `helm/superset/` [helm/superset/Chart.yaml:1-41]() |
| **Setup Complexity** | Low - single command startup | Medium - requires Kubernetes cluster |
| **Scalability** | Limited - single host | Horizontal - multi-node clusters |
| **High Availability** | No built-in HA | Pod replication, rolling updates |
| **Configuration** | Environment files, volume mounts | Values files, ConfigMaps, Secrets |
| **Service Discovery** | Docker network | Kubernetes Services |
| **Hot Reload** | Frontend and backend | Requires pod restart |

Docker Compose is explicitly not supported for production environments [docker-compose.yml:19-22]().

Sources: [docker-compose.yml:1-26](), [helm/superset/Chart.yaml:17-41](), [helm/superset/values.yaml:18-103]()

## Service Architecture Overview

All Superset deployments orchestrate a common set of services. The diagram below maps these logical services to their specific code identifiers and implementation scripts.

### Code-to-Service Mapping

```mermaid
graph TB
    subgraph External["External Access"]
        Users["Users/Browsers"]
    end
    
    subgraph ApplicationLayer["Application Layer"]
        SupersetNode["superset (supersetNode)<br/>Flask + Gunicorn on :8088<br/>Cmd: docker-bootstrap.sh app<br/>Script: run-server.sh"]
        SupersetWorker["superset-worker (supersetWorker)<br/>Celery worker process<br/>Cmd: docker-bootstrap.sh worker<br/>Concurrency: CELERYD_CONCURRENCY"]
        SupersetBeat["superset-worker-beat (supersetCeleryBeat)<br/>Celery beat scheduler<br/>Cmd: docker-bootstrap.sh beat<br/>Singleton: replicas=1"]
        SupersetWS["superset-websocket (supersetWebsockets)<br/>Node.js WebSocket server on :8080<br/>Image: superset-websocket/Dockerfile"]
        SupersetMCP["superset-mcp<br/>FastMCP AI Service on :5008<br/>Cmd: docker-bootstrap.sh mcp"]
    end
    
    subgraph DataLayer["Data Layer"]
        Postgres["db (postgresql)<br/>PostgreSQL metadata database<br/>Port: 5432<br/>Stores: dashboards, users, query history"]
        Redis["redis<br/>Redis key-value store<br/>Port: 6379<br/>Broker/Results/Cache"]
    end
    
    subgraph Init["Initialization"]
        SupersetInit["superset-init<br/>One-time database setup<br/>Script: docker-init.sh<br/>Steps: db upgrade, init, create-admin"]
    end
    
    Users --> SupersetNode
    Users -.->|"WebSocket"| SupersetWS
    
    SupersetInit -->|"superset db upgrade"| Postgres
    
    SupersetNode --> Postgres
    SupersetNode --> Redis
    SupersetWorker --> Postgres
    SupersetWorker --> Redis
    SupersetBeat --> Redis
    SupersetWS -.-> Redis
    SupersetMCP --> SupersetNode
```

### Core Service Components

*   **Web Server (`supersetNode`):** Serves the Flask application. In production, it uses `run-server.sh` [docker/entrypoints/run-server.sh:1-20]() to launch Gunicorn. In development, it uses `flask run` with the `--reload` flag [docker/docker-bootstrap.sh:101-103]().
*   **Background Worker (`supersetWorker`):** A Celery worker that processes long-running queries and reports. It is started via `celery --app=superset.tasks.celery_app:app worker` [docker/docker-bootstrap.sh:74]().
*   **Scheduler (`supersetCeleryBeat`):** Handles scheduled tasks like alert reports. It must run as a singleton [helm/superset/templates/deployment-beat.yaml:38-39]() and uses `celery beat` [docker/docker-bootstrap.sh:79]().
*   **WebSocket Server (`supersetWebsockets`):** A Node.js service in `superset-websocket/` [docker-compose.yml:138-139]() that enables real-time async query updates via Redis Streams.
*   **MCP Service:** A Model Context Protocol service for AI agent integration, started via `superset mcp run` [docker/docker-bootstrap.sh:109-112]().

Sources: [docker-compose.yml:49-188](), [docker/docker-bootstrap.sh:70-116](), [helm/superset/values.yaml:252-706]()

## Initialization Process

Before services can start, the metadata database must be initialized. This process is handled by the `superset-init` service or initialization jobs.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Init as superset-init
    participant DB as PostgreSQL
    participant Script as docker-init.sh
    
    Init->>DB: Wait for TCP connectivity
    DB-->>Init: Connection ready
    
    Init->>Script: Execute initialization logic
    
    Script->>DB: superset db upgrade
    Note over DB: Apply Alembic migrations
    
    Script->>DB: superset init
    Note over DB: Create default roles/permissions
    
    Script->>DB: superset fab create-admin
    Note over DB: Create admin user (admin/admin)
    
    alt Load Examples Enabled
        Script->>DB: superset load_examples
    end
    
    Script-->>Init: Exit 0 (Success)
```

In Kubernetes, this logic is encapsulated in the `init-db` Job [helm/superset/templates/init-job.yaml:21-24](). It utilizes Helm hooks and requires a `SECRET_KEY` for secure session signing and data encryption [helm/superset/README.md:43-48]().

Sources: [docker/docker-init.sh:1-81](), [helm/superset/templates/init-job.yaml:101-149](), [helm/superset/values.yaml:729-730]()

## Configuration Management

Superset uses a hierarchy of configuration methods to manage environment-specific settings.

### Configuration Methods

| Method | Description | Implementation |
|--------|-------------|----------------|
| **Environment Variables** | Core connectivity and secrets | `extraEnv` [helm/superset/values.yaml:99]() and `extraSecretEnv` [helm/superset/values.yaml:134]() |
| **Python Overrides** | Deep application configuration | `configOverrides` [helm/superset/values.yaml:102]() appended to `superset_config.py` |
| **Secret Management** | Encrypted keys and passwords | `SUPERSET_SECRET_KEY` [helm/superset/README.md:43-47]() and `envFromSecret` [helm/superset/values.yaml:94]() |

### Metadata Database Connection
The connection to the metadata database is defined by `SQLALCHEMY_DATABASE_URI`. In the Helm chart, this is constructed from the `postgresql` dependency [helm/superset/Chart.yaml:33-37]() or provided via the `SUPERSET__SQLALCHEMY_DATABASE_URI` environment variable [docker/docker-bootstrap.sh:41]().

Sources: [helm/superset/values.yaml:33-155](), [docker/docker-bootstrap.sh:35-55](), [docker-compose.yml:102-115]()

## Deployment Targets

The codebase supports multiple Docker build targets defined in the root `Dockerfile` [Dockerfile:1-184]():

1.  **`superset-node-ci`**: Base for building frontend assets and CI [Dockerfile:32]().
2.  **`superset-node`**: Used for compiling frontend assets via Webpack [Dockerfile:86]().
3.  **`python-base`**: The foundational Python layer using `uv` for fast dependency management [Dockerfile:134-152]().

Sources: [Dockerfile:1-184](), [docker-compose.yml:38-48](), [docker-compose-non-dev.yml:32-37]()

---

# Page: Docker Images and Docker Compose

# Docker Images and Docker Compose

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/dev-standard.mdc](.cursor/rules/dev-standard.mdc)
- [.envrc.example](.envrc.example)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [GEMINI.md](GEMINI.md)
- [GPT.md](GPT.md)
- [Makefile](Makefile)
- [SECURITY.md](SECURITY.md)
- [docker-compose-image-tag.yml](docker-compose-image-tag.yml)
- [docker-compose-light.yml](docker-compose-light.yml)
- [docker-compose-non-dev.yml](docker-compose-non-dev.yml)
- [docker-compose.yml](docker-compose.yml)
- [docker/.env](docker/.env)
- [docker/.env-local.example](docker/.env-local.example)
- [docker/docker-bootstrap.sh](docker/docker-bootstrap.sh)
- [docker/docker-frontend.sh](docker/docker-frontend.sh)
- [docker/entrypoints/docker-ci.sh](docker/entrypoints/docker-ci.sh)
- [docker/pythonpath_dev/superset_config.py](docker/pythonpath_dev/superset_config.py)
- [docs/developer_docs/guidelines/frontend/component-style-guidelines.md](docs/developer_docs/guidelines/frontend/component-style-guidelines.md)
- [requirements/translations.in](requirements/translations.in)
- [scripts/__init__.py](scripts/__init__.py)
- [scripts/change_detector.py](scripts/change_detector.py)
- [scripts/docker-compose-up.sh](scripts/docker-compose-up.sh)
- [superset-frontend/.gitignore](superset-frontend/.gitignore)
- [superset-frontend/tools/webpack.proxy-config.test.js](superset-frontend/tools/webpack.proxy-config.test.js)
- [superset-frontend/webpack.config.js](superset-frontend/webpack.config.js)
- [superset-frontend/webpack.proxy-config.js](superset-frontend/webpack.proxy-config.js)
- [superset/daos/key_value.py](superset/daos/key_value.py)
- [superset/key_value/commands/__init__.py](superset/key_value/commands/__init__.py)
- [superset/key_value/commands/prune.py](superset/key_value/commands/prune.py)
- [tests/unit_tests/docker_compose_image_tag_test.py](tests/unit_tests/docker_compose_image_tag_test.py)
- [tests/unit_tests/key_value/prune_test.py](tests/unit_tests/key_value/prune_test.py)
- [tests/unit_tests/scheduled_docker_image_refresh_test.py](tests/unit_tests/scheduled_docker_image_refresh_test.py)
- [tests/unit_tests/scripts/change_detector_test.py](tests/unit_tests/scripts/change_detector_test.py)

</details>



## Purpose and Scope

This page documents the containerization architecture of Apache Superset, covering the multi-stage `Dockerfile`, helper scripts located in the `docker/` directory (`docker-bootstrap.sh`, `docker-init.sh`, Nginx configs, and `pythonpath_dev/superset_config.py`), and the various Docker Compose orchestration profiles (`docker-compose.yml`, `docker-compose-non-dev.yml`, and `docker-compose-image-tag.yml`) used for local development, hot reloading, and multi-service deployment.

Sources: `[Dockerfile:1-331](), [docker-compose.yml:1-296]()`

---

## Multi-Stage Dockerfile Architecture

The `Dockerfile` employs a multi-stage build strategy to separate asset compilation, Python virtual environment construction (`uv`), and final production or development runtime image generation.

Title: "Dockerfile Multi-Stage Build Pipeline"
```mermaid
graph TB
    subgraph "Node Build Stages"
        supersetNodeCi["superset-node-ci<br/>Dockerfile:32"] --> supersetNode["superset-node<br/>Dockerfile:86"]
        websocketBuild["superset-websocket<br/>Dockerfile:111"]
    end
    subgraph "Python Base Stages"
        pythonBase["python-base<br/>Dockerfile:134"] --> pythonTranslation["python-translation-compiler<br/>Dockerfile:156"]
    end
    subgraph "Final Target Images"
        supersetNode --> devTarget["dev / lean / ci<br/>Dockerfile:256"]
        pythonTranslation --> devTarget
        websocketBuild --> websocketImage["superset-websocket Image"]
    end
```
Sources: `[Dockerfile:1-331]()`

### Key Build Stages

- **`superset-node-ci`**: Built from `node:24-trixie-slim` [`[Dockerfile:32]()`]. Installs build utilities (`build-essential`, `python3`, `zstd`) [`[Dockerfile:43]()`] and caches `npm ci` dependencies [`[Dockerfile:75]()`].
- **`superset-node`**: Compiles frontend assets [`[Dockerfile:86-95]()`] and processes translation files [`[Dockerfile:97-104]()`].
- **`superset-websocket`**: Bundles the TypeScript-based WebSocket server into a single self-contained CJS file using `esbuild` [`[Dockerfile:111-128]()`].
- **`python-base`**: Built from `python:3.11.14-slim-trixie` [`[Dockerfile:134]()`]. Sets up the `superset` system user and initializes a Python virtual environment at `/app/.venv` using `uv` [`[Dockerfile:140-151]()`].
- **`python-translation-compiler`**: Compiles `.po` translation files into `.mo` binaries via `pybabel` [`[Dockerfile:156-169]()`].

Sources: `[Dockerfile:1-169]()`

---

## Docker Helper Scripts and Configurations

Superset provides helper scripts and configuration files under the `docker/` directory to manage container startup, initialization, and runtime environment settings.

### Bootstrap and Initialization Scripts

- **`docker/docker-bootstrap.sh`**: Acts as the main entrypoint wrapper for application processes (`app`, `app-gunicorn`, `worker`, `beat`, and `mcp`) [`[docker/docker-bootstrap.sh:70-112]()`]. In `DEV_MODE`, it configures editable package installs for `superset-core` and the main application [`[docker/docker-bootstrap.sh:22-34]()`], installs database dialect requirements [`[docker/docker-bootstrap.sh:45-55]()`], and handles local overrides from `docker/requirements-local.txt` [`[docker/docker-bootstrap.sh:35-68]()`].
- **`docker/docker-init.sh`**: Handles database migration execution (`superset db upgrade`) and initialization seeding (`superset init`).
- **`docker/nginx/`**: Contains Nginx reverse proxy configurations and templates that orchestrate asset routing and health checks waiting for Webpack's `manifest.json` [`[docker-compose.yml:63-92]()`].

### Development Python Configuration (`pythonpath_dev`)

The `docker/pythonpath_dev/superset_config.py` file provides default configurations for local Docker environments [`[docker/pythonpath_dev/superset_config.py:18-22]()`]. It configures:
- SQLAlchemy database connection URIs using environment variables (`DATABASE_DIALECT`, `DATABASE_USER`, `DATABASE_PASSWORD`, `DATABASE_HOST`, `DATABASE_PORT`, `DATABASE_DB`) [`[docker/pythonpath_dev/superset_config.py:32-50]()`].
- Redis caching and Celery broker settings (`REDIS_HOST`, `REDIS_PORT`, `CACHE_CONFIG`, `CeleryConfig`) [`[docker/pythonpath_dev/superset_config.py:64-115]()`].
- Feature flags such as `ALERT_REPORTS`, `DATASET_FOLDERS`, and `SEMANTIC_LAYERS` [`[docker/pythonpath_dev/superset_config.py:117-123]()`].
- Fallback imports for `superset_config_docker.py` to allow local operator overrides [`[docker/pythonpath_dev/superset_config.py:155-166]()`].

Sources: `[docker/docker-bootstrap.sh:1-116](), [docker/pythonpath_dev/superset_config.py:1-166]()`

---

## Docker Compose Setups and Orchestration

Superset provides multiple Docker Compose templates tailored for different development and deployment workflows:
1. `docker-compose.yml` (`[docker-compose.yml:1-296]()`): Full local development stack with live reloading and proxying.
2. `docker-compose-non-dev.yml` (`[docker-compose-non-dev.yml:1-181]()`): Production-like stack running Gunicorn (`app-gunicorn`) [`[docker-compose-non-dev.yml:68]()`], Celery workers, and beat schedulers.
3. `docker-compose-image-tag.yml` (`[docker-compose-image-tag.yml:1-144]()`): Stack configured to pull pre-built images from the official registry (`apachesuperset.docker.scarf.sh`) [`[docker-compose-image-tag.yml:27]()`].

Title: "Docker Compose Service Orchestration and Volume Architecture"
```mermaid
graph LR
    subgraph "Core Services"
        nginxSvc["nginx<br/>docker-compose.yml:50"] --> supersetApp["superset<br/>docker-compose.yml:116"]
        supersetApp --> dbSvc["db (postgres)<br/>docker-compose.yml:102"]
        supersetApp --> redisSvc["redis<br/>docker-compose.yml:94"]
        initSvc["superset-init<br/>docker-compose.yml:170"] --> dbSvc
    end
    subgraph "Volume Mounts"
        dockerVol["docker/<br/>docker-compose.yml:30"] --> supersetApp
        codeVol["superset/<br/>docker-compose.yml:31"] --> supersetApp
        frontendVol["superset-frontend/<br/>docker-compose.yml:33"] --> supersetApp
    end
```
Sources: `[docker-compose.yml:49-181](), [docker-compose-non-dev.yml:38-174]()`

### Hot Reloading and Volume Mounts

The development stack utilizes shared volume anchors (`x-superset-volumes`) to mount source directories directly into containers [`[docker-compose.yml:28-37]()`]:
- **Python Backend**: The `superset` container runs Flask via `flask run -p $PORT --reload` [`[docker/docker-bootstrap.sh:101-103]()`]. It watches Python source files and automatically restarts on modification while ignoring virtual environments and node modules [`[docker/docker-bootstrap.sh:103]()`].
- **Frontend Assets**: The `superset-node` container runs Webpack Dev Server with Hot Module Replacement (HMR). `webpack.proxy-config.js` intercepts proxy responses and dynamically rewrites HTML asset bundles to point to the local Webpack dev server [`[superset-frontend/webpack.proxy-config.js:122-186]()`].

Sources: `[docker-compose.yml:28-37](), [docker/docker-bootstrap.sh:81-104](), [superset-frontend/webpack.proxy-config.js:122-186]()`

---

# Page: Kubernetes Helm Deployment

# Kubernetes Helm Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/showtime-trigger.yml](.github/workflows/showtime-trigger.yml)
- [.github/workflows/superset-helm-release.yml](.github/workflows/superset-helm-release.yml)
- [.github/workflows/supersetbot.yml](.github/workflows/supersetbot.yml)
- [helm/superset/Chart.lock](helm/superset/Chart.lock)
- [helm/superset/Chart.yaml](helm/superset/Chart.yaml)
- [helm/superset/README.md](helm/superset/README.md)
- [helm/superset/templates/_helpers.tpl](helm/superset/templates/_helpers.tpl)
- [helm/superset/templates/configmap-superset.yaml](helm/superset/templates/configmap-superset.yaml)
- [helm/superset/templates/deployment-beat.yaml](helm/superset/templates/deployment-beat.yaml)
- [helm/superset/templates/deployment-flower.yaml](helm/superset/templates/deployment-flower.yaml)
- [helm/superset/templates/deployment-worker.yaml](helm/superset/templates/deployment-worker.yaml)
- [helm/superset/templates/deployment-ws.yaml](helm/superset/templates/deployment-ws.yaml)
- [helm/superset/templates/deployment.yaml](helm/superset/templates/deployment.yaml)
- [helm/superset/templates/ingress.yaml](helm/superset/templates/ingress.yaml)
- [helm/superset/templates/init-job.yaml](helm/superset/templates/init-job.yaml)
- [helm/superset/templates/secret-env.yaml](helm/superset/templates/secret-env.yaml)
- [helm/superset/templates/secret-superset-config.yaml](helm/superset/templates/secret-superset-config.yaml)
- [helm/superset/templates/secret-ws.yaml](helm/superset/templates/secret-ws.yaml)
- [helm/superset/values.yaml](helm/superset/values.yaml)

</details>



## Purpose and Scope

This page documents the Helm chart for deploying Apache Superset to Kubernetes clusters. The chart orchestrates multiple service components, manages dependencies, handles initialization, and provides extensive configuration options for production deployments. For local development setup, see [Docker Images and Docker Compose](5.1). For WebSocket server architecture details, see [WebSocket Server](4.7).

The Helm chart is located at `helm/superset/` and follows semantic versioning independent of the Superset application version.

**Sources:** [helm/superset/Chart.yaml:1-41](), [helm/superset/README.md:1-49]()

---

## Chart Architecture

The Superset Helm chart deploys a multi-component architecture with separate services for web servers, background workers, schedulers, and optional monitoring/WebSocket services. It includes bundled dependencies for PostgreSQL and Redis, or supports bringing your own external instances.

Title: Superset Helm Chart Component Architecture
```mermaid
graph TB
    subgraph "External Access"
        Ingress["Ingress<br/>(ingress.yaml)"]
    end
    
    subgraph "Core Services"
        SupersetNode["supersetNode Deployment<br/>(deployment.yaml)<br/>Flask web servers"]
        Service["Service<br/>(service.yaml)<br/>ClusterIP:8088"]
    end
    
    subgraph "Background Processing"
        SupersetWorker["supersetWorker Deployment<br/>(deployment-worker.yaml)<br/>Celery workers"]
        SupersetBeat["supersetCeleryBeat Deployment<br/>(deployment-beat.yaml)<br/>Celery Beat scheduler"]
        SupersetFlower["supersetCeleryFlower Deployment<br/>(deployment-flower.yaml)<br/>Celery monitoring UI"]
    end
    
    subgraph "Real-time Services"
        SupersetWS["supersetWebsockets Deployment<br/>(deployment-ws.yaml)<br/>Node.js WebSocket server"]
        WSService["WebSocket Service"]
    end
    
    subgraph "Initialization"
        InitJob["init Job<br/>(init-job.yaml)<br/>Database migration"]
    end
    
    subgraph "Dependencies"
        PostgreSQL["PostgreSQL StatefulSet<br/>Bitnami chart"]
        Redis["Redis StatefulSet<br/>Bitnami chart"]
    end
    
    subgraph "Configuration"
        SecretEnv["Secret: envFromSecret<br/>(secret-env.yaml)<br/>DB/Redis credentials"]
        SecretConfig["Secret: configFromSecret<br/>(secret-superset-config.yaml)<br/>superset_config.py"]
        ConfigMap["ConfigMap: extraConfigs<br/>(extra-config.yaml)"]
        SecretWS["Secret: superset-ws-config<br/>(secret-ws.yaml)<br/>WebSocket config.json"]
    end
    
    Ingress --> Service
    Ingress --> WSService
    Service --> SupersetNode
    WSService --> SupersetWS
    
    SupersetNode --> SecretEnv
    SupersetNode --> SecretConfig
    SupersetNode --> ConfigMap
    SupersetWorker --> SecretEnv
    SupersetWorker --> SecretConfig
    SupersetBeat --> SecretEnv
    SupersetBeat --> SecretConfig
    SupersetFlower --> SecretEnv
    SupersetFlower --> SecretConfig
    SupersetWS --> SecretEnv
    SupersetWS --> SecretWS
    InitJob --> SecretEnv
    InitJob --> SecretConfig
    
    SupersetNode --> PostgreSQL
    SupersetNode --> Redis
    SupersetWorker --> PostgreSQL
    SupersetWorker --> Redis
    SupersetBeat --> PostgreSQL
    SupersetBeat --> Redis
    SupersetFlower --> Redis
    SupersetWS --> Redis
    InitJob --> PostgreSQL
```

**Sources:** [helm/superset/templates/deployment.yaml:20-152](), [helm/superset/templates/deployment-worker.yaml:20-150](), [helm/superset/templates/deployment-beat.yaml:20-152](), [helm/superset/templates/deployment-flower.yaml:20-125](), [helm/superset/templates/init-job.yaml:20-159]()

---

## Chart Metadata and Dependencies

The chart is defined in `Chart.yaml` with metadata and dependency specifications.

| Property | Value | Description |
|----------|-------|-------------|
| `apiVersion` | `v2` | Helm 3 chart format |
| `name` | `superset` | Chart name |
| `version` | `0.22.7` | Chart version (independent of app version) |
| `appVersion` | `6.1.0` | Superset application version |

### Bundled Dependencies

The chart includes two Bitnami sub-charts as dependencies:

| Dependency | Version | Condition | Purpose |
|------------|---------|-----------|---------|
| `postgresql` | `16.7.27` | `postgresql.enabled` | Metadata database |
| `redis` | `17.9.4` | `redis.enabled` | Cache and Celery broker |

These dependencies can be disabled by setting their respective `enabled` flags to `false` and providing external connection details in `database` and `cache` value blocks.

**Sources:** [helm/superset/Chart.yaml:17-41](), [helm/superset/README.md:64-70]()

---

## Service Components

### supersetNode - Web Server Deployment

The primary web server deployment runs Flask/Gunicorn servers to handle HTTP requests. Configured via `supersetNode` values section.

**Key Configuration:**

| Setting | Default | Description |
|---------|---------|-------------|
| `supersetNode.replicas.replicaCount` | `1` | Number of web server pods |
| `supersetNode.autoscaling.enabled` | `false` | Enable HPA |

**Command:** The pod executes the configured command defined in `values.yaml` and rendered via `deployment.yaml`:

```yaml
command: {{  tpl (toJson .Values.supersetNode.command) . }}
```

**Sources:** [helm/superset/templates/deployment.yaml:100-110](), [helm/superset/values.yaml:1-152]()

### supersetWorker - Celery Worker Deployment

Celery workers process background tasks including reports, alerts, cache warming, and SQL Lab async queries. Managed in `deployment-worker.yaml`.

**Command:** Starts a Celery worker process:

```yaml
command: {{  tpl (toJson .Values.supersetWorker.command) . }}
```

**Key Configuration:**

| Setting | Default | Description |
|---------|---------|-------------|
| `supersetWorker.replicas.replicaCount` | `1` | Number of worker pods |
| `supersetWorker.autoscaling.enabled` | `false` | Enable HPA |

**Sources:** [helm/superset/templates/deployment-worker.yaml:96-105](), [helm/superset/values.yaml:1-152]()

### supersetCeleryBeat - Scheduler Deployment

The Celery Beat scheduler triggers periodic tasks like scheduled reports and alerts. This must be a singleton deployment defined in `deployment-beat.yaml`.

**Key Configuration:**

| Setting | Default | Description |
|---------|---------|-------------|
| `supersetCeleryBeat.enabled` | `false` | Enable Celery Beat (required for alerts/reports) |
| `replicas` | `1` (hardcoded) | Always exactly one instance |

**Sources:** [helm/superset/templates/deployment-beat.yaml:32-35](), [helm/superset/values.yaml:1-152]()

### supersetCeleryFlower - Monitoring Deployment

Celery Flower provides a web interface for monitoring Celery tasks, workers, and queues, deployed via `deployment-flower.yaml`.

**Key Configuration:**

| Setting | Default | Description |
|---------|---------|-------------|
| `supersetCeleryFlower.enabled` | `false` | Enable Flower monitoring UI |
| `supersetCeleryFlower.replicaCount` | `1` | Number of Flower pods |

**Sources:** [helm/superset/templates/deployment-flower.yaml:20-35](), [helm/superset/values.yaml:1-152]()

### supersetWebsockets - Real-time Server Deployment

Optional Node.js WebSocket server enables real-time async query progress updates via Redis Streams.

**Key Configuration:**

| Setting | Default | Description |
|---------|---------|-------------|
| `supersetWebsockets.enabled` | `false` | Enable WebSocket server |
| `supersetWebsockets.replicaCount` | `1` | Number of WebSocket pods |

**Sources:** [helm/superset/values.yaml:1-152](), [helm/superset/templates/deployment-ws.yaml:1-159]()

---

## Configuration System

The Helm chart uses a layered configuration system with multiple secrets, configmaps, and environment variables.

Title: Configuration and Data Flow in Helm Deployment
```mermaid
graph TD
    subgraph "Helm Chart Inputs"
        A[".Values.yaml"] --> B{Helm Template Engine}
        C["Custom values files"] --> B
        D["--set flags"] --> B
    end

    subgraph "Configuration Generation"
        B --> E["_helpers.tpl (superset.db.host, etc.)"]
        B --> F["Template Logic"]
    end

    subgraph "Kubernetes Resources"
        F --> G["Secret: configFromSecret (superset_config.py)"]
        F --> H["Secret: envFromSecret (Connection strings)"]
        F --> I["Secret: superset-ws-config (config.json)"]
        F --> J["ConfigMap: extraConfigs (Custom files)"]
    end

    subgraph "Pod Runtime"
        H --> K["Environment Variables (SUPERSET_PORT, etc.)"]
        G --> L["Volume Mount: configMountPath (/app/pythonpath)"]
        J --> M["Volume Mount: extraConfigMountPath"]
    end

    K --> N["Superset Application Container"]
    L --> N
    M --> N
```

**Sources:** [helm/superset/templates/_helpers.tpl:128-189](), [helm/superset/values.yaml:83-102]()

### Database and Cache Resolution

The chart uses helper templates in `_helpers.tpl` to resolve connection parameters from multiple possible sources (new top-level keys, legacy `supersetNode.connections`, or derived defaults).

- `superset.db.host`: Resolves from `.Values.database.host`, legacy keys, or `.Values.cluster.databaseServiceName`. [helm/superset/templates/_helpers.tpl:128-131]()
- `superset.redis.host`: Resolves from `.Values.cache.host`, legacy keys, or `.Values.cluster.redisServiceName`. [helm/superset/templates/_helpers.tpl:162-165]()

### Environment Variables

Secrets are populated from `envFromSecret` and `envFromSecrets` lists. Extra environment variables can be provided via `extraEnv` (key-value) or `extraEnvRaw` (Kubernetes `env` spec).

**Sources:** [helm/superset/values.yaml:92-129](), [helm/superset/templates/deployment.yaml:106-119]()

---

## Initialization Job

The `init-job.yaml` template creates a Kubernetes Job that runs database migrations and initial setup before spawning web or worker pods.

### Job Logic

The job executes a command (typically database upgrade and initialization steps) defined in `init.command`:
1. Database migration (`superset db upgrade`).
2. Admin user creation.
3. Role initialization (`superset init`).

**Sources:** [helm/superset/templates/init-job.yaml:21-159](), [helm/superset/values.yaml:1-152]()

---

## Ingress Configuration

The chart supports a unified Ingress resource (`ingress.yaml`) that can route traffic to the main web service, the WebSocket service, and any auxiliary endpoints based on path matching.

**Sources:** [helm/superset/templates/ingress.yaml:1-80](), [helm/superset/values.yaml:1-152]()

---

## Resource Management and Scaling

### Resource Requests and Limits

Resources can be configured globally or per-component (e.g., `supersetNode.resources`, `supersetWorker.resources`). If component-specific resources are not provided, they fall back to the global `.Values.resources`.

**Sources:** [helm/superset/templates/deployment.yaml:145-152](), [helm/superset/templates/deployment-worker.yaml:145-150]()

### Horizontal Pod Autoscaling

HPA can be enabled for `supersetNode` and `supersetWorker` to scale pods dynamically based on resource metrics.

**Sources:** [helm/superset/values.yaml:1-152]()

---

## Security Considerations

### Critical Security Settings

**1. SECRET_KEY**

Flask uses `SECRET_KEY` for session signing and data encryption. In Helm, this is set via `extraSecretEnv.SUPERSET_SECRET_KEY` or `configOverrides.secrets`.

**2. Run as Non-Root**

The default `runAsUser` is `0` (root) to allow the bootstrap script to install packages. For production environments, it is recommended to build a custom image and set `runAsUser` to a non-privileged UID (e.g., `1000`).

**Sources:** [helm/superset/README.md:43-48](), [helm/superset/values.yaml:55-57]()

---

## Checksum Annotations

To ensure configuration changes trigger rolling restarts across deployments, template metadata includes SHA-256 checksum annotations of configuration files and parameter blocks:

```yaml
annotations:
  checksum/superset_config.py: {{ include "superset.config" . | sha256sum }}
  checksum/database: {{ .Values.database | toYaml | sha256sum }}
  checksum/redis: {{ .Values.cache | toYaml | sha256sum }}
```

**Sources:** [helm/superset/templates/deployment.yaml:45-58](), [helm/superset/templates/deployment-worker.yaml:45-56]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.rat-excludes](.rat-excludes)
- [README.md](README.md)
- [docs/.gitignore](docs/.gitignore)
- [docs/docusaurus.config.ts](docs/docusaurus.config.ts)
- [docs/package.json](docs/package.json)
- [docs/src/pages/inTheWild.tsx](docs/src/pages/inTheWild.tsx)
- [docs/src/pages/index.tsx](docs/src/pages/index.tsx)
- [docs/src/resources/data.js](docs/src/resources/data.js)
- [docs/src/styles/custom.css](docs/src/styles/custom.css)
- [docs/src/theme.d.ts](docs/src/theme.d.ts)
- [docs/src/types/yaml.d.ts](docs/src/types/yaml.d.ts)
- [docs/src/webpack.extend.ts](docs/src/webpack.extend.ts)
- [docs/static/img/databases/ibm-db2.svg](docs/static/img/databases/ibm-db2.svg)
- [docs/static/img/databases/mariadb.png](docs/static/img/databases/mariadb.png)
- [docs/static/img/databases/mysql.png](docs/static/img/databases/mysql.png)
- [docs/static/img/databases/tdengine.png](docs/static/img/databases/tdengine.png)
- [docs/static/llms.txt](docs/static/llms.txt)
- [docs/tsconfig.json](docs/tsconfig.json)
- [docs/yarn.lock](docs/yarn.lock)
- [superset-embedded-sdk/.npmrc](superset-embedded-sdk/.npmrc)
- [superset-frontend/.npmrc](superset-frontend/.npmrc)
- [superset-websocket/.npmrc](superset-websocket/.npmrc)

</details>



## Purpose and Scope

The documentation system for Apache Superset is powered by a Docusaurus 3-based static site generator configured in `docs/docusaurus.config.ts` [docs/docusaurus.config.ts:1-20](). It provides a robust, multi-track publishing pipeline that manages user guides, administrator instructions, developer tutorials, and component libraries. 

As a parent overview page, this document outlines the high-level architecture of the site infrastructure and its content processing pipeline. For deep technical details on custom Webpack extensions, theme components, and doc generation scripts, refer to [Docusaurus Site Infrastructure](#6.1). For details on the independently-versioned documentation tracks and their directory structures, refer to [Documentation Content and Versioning](#6.2).

Sources: [docs/docusaurus.config.ts:1-20](), [docs/package.json:1-45]()

---

## Site Infrastructure and Build Pipeline

The documentation infrastructure combines Docusaurus core plugins (`@docusaurus/preset-classic`, `docusaurus-plugin-openapi-docs`, and `@docusaurus/theme-mermaid`) with custom Webpack extensions defined in `docs/src/webpack.extend.ts` [docs/package.json:45-85](), [docs/src/webpack.extend.ts:24-30](). The build system leverages SWC (`swc-loader`) to transpile React components from `superset-frontend` efficiently, while shimming heavy dependencies to prevent out-of-memory errors during static generation [docs/src/webpack.extend.ts:70-140]().

The build workflow coordinates several generation scripts defined in `docs/package.json` to assemble OpenAPI specs, database engine metadata, and component documentation before invoking the Docusaurus compiler [docs/package.json:6-44]().

Title: Docusaurus Content Pipeline and Build Flow
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Documentation Source & Metadata"]
        Readme["README.md"]
        OpenApi["openapi.json"]
        DbMetadata["databases.json"]
        VersionsCfg["versions-config.json"]
    end

    subgraph CodeEntitySpace["Code Generation Scripts"]
        InitScript["_init (package.json)"]
        FixOpenApi["scripts/fix-openapi-spec.py"]
        GenDbDocs["scripts/generate-database-docs.mjs"]
        DocusaurusConfig["docs/docusaurus.config.ts"]
    end

    subgraph OutputSpace["Docusaurus Build Artifacts"]
        IntroMd["docs/intro.md"]
        ApiDocs["developer-docs/api/"]
        DbDocs["docs/databases/"]
        BuiltSite["build/"]
    end

    Readme --> InitScript --> IntroMd
    OpenApi --> FixOpenApi --> ApiDocs
    DbMetadata --> GenDbDocs --> DbDocs
    VersionsCfg --> DocusaurusConfig --> BuiltSite
    IntroMd --> BuiltSite
    ApiDocs --> BuiltSite
    DbDocs --> BuiltSite
```
Sources: [docs/package.json:6-44](), [docs/docusaurus.config.ts:32-178](), [docs/src/webpack.extend.ts:24-100]()

For complete documentation regarding custom Webpack configurations, theme swizzling, redirect rules, and asset generation scripts, see [Docusaurus Site Infrastructure](#6.1).

Sources: [docs/package.json:6-44](), [docs/docusaurus.config.ts:32-178](), [docs/src/webpack.extend.ts:24-100]()

---

## Content Organization and Versioning

Superset maintains four distinct, independently-versioned documentation sections to cater to different user personas: user guides (`user-docs`), administrator guides (`admin-docs`), developer documentation (`developer-docs`), and interactive component examples (`components`) [docs/docusaurus.config.ts:44-178](). 

Each section is mapped to its own version configuration and sidebar path via centralized version metadata (`versions-config.json`) and managed through CLI automation utilities in `docs/scripts/manage-versions.mjs` [docs/package.json:34-43](), [docs/docusaurus.config.ts:32-35]().

Title: Multi-Track Documentation Versioning Architecture
```mermaid
graph LR
    subgraph NaturalLanguageSpace["Documentation Tracks"]
        UserTrack["user_docs (docs/)"]
        AdminTrack["admin_docs (admin_docs/)"]
        DevTrack["developer_docs (developer_docs/)"]
        CompTrack["components (components/)"]
    end

    subgraph CodeEntitySpace["Versioning & Navigation Code"]
        VersionConfig["versions-config.json"]
        ManageVersions["scripts/manage-versions.mjs"]
        SidebarUser["sidebars.js"]
        SidebarAdmin["sidebarAdminDocs.js"]
        SidebarDev["sidebarTutorials.js"]
        SidebarComp["sidebarComponents.js"]
    end

    VersionConfig --> UserTrack
    VersionConfig --> AdminTrack
    VersionConfig --> DevTrack
    VersionConfig --> CompTrack
    ManageVersions --> VersionConfig
    UserTrack --> SidebarUser
    AdminTrack --> SidebarAdmin
    DevTrack --> SidebarDev
    CompTrack --> SidebarComp
```
Sources: [docs/docusaurus.config.ts:44-178](), [docs/package.json:34-43]()

For detailed instructions on structuring markdown files, configuring sidebars, managing version snapshots, and writing custom MDX extensions, see [Documentation Content and Versioning](#6.2).

Sources: [docs/docusaurus.config.ts:44-178](), [docs/package.json:34-43]()

---

# Page: Docusaurus Site Infrastructure

# Docusaurus Site Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check-openapi-spec-drift.yml](.github/workflows/check-openapi-spec-drift.yml)
- [.rat-excludes](.rat-excludes)
- [README.md](README.md)
- [docs/.gitignore](docs/.gitignore)
- [docs/docs/faq.mdx](docs/docs/faq.mdx)
- [docs/docusaurus.config.ts](docs/docusaurus.config.ts)
- [docs/i18n/en/docusaurus-theme-classic/footer.json](docs/i18n/en/docusaurus-theme-classic/footer.json)
- [docs/package.json](docs/package.json)
- [docs/sip/authenticated-encryption-at-rest.md](docs/sip/authenticated-encryption-at-rest.md)
- [docs/src/components/GetStartedSplitButton.tsx](docs/src/components/GetStartedSplitButton.tsx)
- [docs/src/components/SectionHeader.tsx](docs/src/components/SectionHeader.tsx)
- [docs/src/pages/community.tsx](docs/src/pages/community.tsx)
- [docs/src/pages/inTheWild.tsx](docs/src/pages/inTheWild.tsx)
- [docs/src/pages/index.tsx](docs/src/pages/index.tsx)
- [docs/src/resources/data.js](docs/src/resources/data.js)
- [docs/src/styles/custom.css](docs/src/styles/custom.css)
- [docs/src/styles/main.css](docs/src/styles/main.css)
- [docs/src/theme.d.ts](docs/src/theme.d.ts)
- [docs/src/theme/NavbarItem/ComponentTypes.tsx](docs/src/theme/NavbarItem/ComponentTypes.tsx)
- [docs/src/theme/NavbarItem/GetStartedSplitNavbarItem.tsx](docs/src/theme/NavbarItem/GetStartedSplitNavbarItem.tsx)
- [docs/src/theme/Root.js](docs/src/theme/Root.js)
- [docs/src/types/yaml.d.ts](docs/src/types/yaml.d.ts)
- [docs/src/webpack.extend.ts](docs/src/webpack.extend.ts)
- [docs/static/.htaccess](docs/static/.htaccess)
- [docs/static/img/calendar-icon.svg](docs/static/img/calendar-icon.svg)
- [docs/static/img/check-icon.svg](docs/static/img/check-icon.svg)
- [docs/static/img/community/reddit-symbol.svg](docs/static/img/community/reddit-symbol.svg)
- [docs/static/img/community/slack-symbol.svg](docs/static/img/community/slack-symbol.svg)
- [docs/static/img/databases/apache-hive.svg](docs/static/img/databases/apache-hive.svg)
- [docs/static/img/databases/apache-pinot.svg](docs/static/img/databases/apache-pinot.svg)
- [docs/static/img/databases/csv.svg](docs/static/img/databases/csv.svg)
- [docs/static/img/databases/ibm-db2.svg](docs/static/img/databases/ibm-db2.svg)
- [docs/static/img/databases/mariadb.png](docs/static/img/databases/mariadb.png)
- [docs/static/img/databases/mysql.png](docs/static/img/databases/mysql.png)
- [docs/static/img/databases/tdengine.png](docs/static/img/databases/tdengine.png)
- [docs/static/img/netlify.png](docs/static/img/netlify.png)
- [docs/static/llms.txt](docs/static/llms.txt)
- [docs/static/resources/openapi.json](docs/static/resources/openapi.json)
- [docs/tsconfig.json](docs/tsconfig.json)
- [docs/yarn.lock](docs/yarn.lock)
- [superset-embedded-sdk/.npmrc](superset-embedded-sdk/.npmrc)
- [superset-frontend/.npmrc](superset-frontend/.npmrc)
- [superset-websocket/.npmrc](superset-websocket/.npmrc)
- [superset/cli/importexport.py](superset/cli/importexport.py)
- [superset/cli/update.py](superset/cli/update.py)
- [superset/constants.py](superset/constants.py)
- [superset/databases/ssh_tunnel/models.py](superset/databases/ssh_tunnel/models.py)
- [superset/extensions/ssh.py](superset/extensions/ssh.py)
- [superset/utils/encrypt.py](superset/utils/encrypt.py)
- [superset/utils/ssh_tunnel.py](superset/utils/ssh_tunnel.py)
- [tests/integration_tests/cli_tests.py](tests/integration_tests/cli_tests.py)
- [tests/integration_tests/utils/encrypt_tests.py](tests/integration_tests/utils/encrypt_tests.py)
- [tests/unit_tests/cli/update_test.py](tests/unit_tests/cli/update_test.py)
- [tests/unit_tests/extensions/ssh_test.py](tests/unit_tests/extensions/ssh_test.py)
- [tests/unit_tests/initialization/check_encryption_engine_test.py](tests/unit_tests/initialization/check_encryption_engine_test.py)
- [tests/unit_tests/utils/encrypt_test.py](tests/unit_tests/utils/encrypt_test.py)
- [tests/unit_tests/utils/test_encrypt_cbc_iv_reuse.py](tests/unit_tests/utils/test_encrypt_cbc_iv_reuse.py)

</details>



This page documents the infrastructure, configuration, build pipeline, styling, theme components, and deployment mechanics of the Apache Superset documentation site, which is powered by Docusaurus v3.

---

## 1. Configuration and Multi-Instance Setup

The documentation site configuration is anchored in `docs/docusaurus.config.ts`, which imports metadata, versioning configuration from `docs/versions-config.json`, and several custom Remark plugins (such as `remarkImportPartial`, `remarkLocalizeBadges`, and `remarkTechArticleSchema`) [docs/docusaurus.config.ts:24-35](). 

Unlike standard single-instance Docusaurus sites, Superset utilizes a multi-instance documentation architecture via `@docusaurus/plugin-content-docs`. It dynamically instantiates separate document trees for user guides, component docs, administrator guides, and developer tutorials based on feature flags defined in `versions-config.json` [docs/docusaurus.config.ts:44-178]():

- **User Docs (`user_docs`)**: Served at `/user-docs`, mapping to the `docs/` directory using `docs/sidebars.js` [docs/docusaurus.config.ts:46-51]().
- **Component Docs (`components`)**: Served at `/components`, mapping to `components/` using `docs/sidebarComponents.js` [docs/docusaurus.config.ts:87-93]().
- **Admin Docs (`admin_docs`)**: Served at `/admin-docs`, mapping to `admin_docs/` using `docs/sidebarAdminDocs.js` [docs/docusaurus.config.ts:119-124]().
- **Developer Docs (`developer_docs`)**: Served at `/developer-docs`, mapping to `developer_docs/` using `docs/sidebarTutorials.js`, configured with `docItemComponent: '@theme/ApiItem'` to support OpenAPI specifications [docs/docusaurus.config.ts:150-167]().

```mermaid
graph TD
  sub5["versions-config.json"] -->|Read config flags| docusaurusConfig["docusaurus.config.ts"]
  docusaurusConfig -->|Instantiate| userPlugin["plugin-content-docs (id: user_docs)"]
  docusaurusConfig -->|Instantiate| compPlugin["plugin-content-docs (id: components)"]
  docusaurusConfig -->|Instantiate| adminPlugin["plugin-content-docs (id: admin_docs)"]
  docusaurusConfig -->|Instantiate| devPlugin["plugin-content-docs (id: developer_docs)"]

  userPlugin -->|Route /user-docs| docsDir["docs/ directory"]
  compPlugin -->|Route /components| compDir["components/ directory"]
  adminPlugin -->|Route /admin-docs| adminDir["admin_docs/ directory"]
  devPlugin -->|Route /developer-docs| devDir["developer_docs/ directory"]
```
*Figure 1: Multi-instance Docusaurus plugin initialization workflow.*

Sources: `docs/docusaurus.config.ts`

---

## 2. Build Scripts and Content Generation Pipeline

The documentation lifecycle is managed through scripts defined in `docs/package.json`. These scripts handle pre-initialization, OpenAPI specification normalization, component docs generation, and smart conditional builds [docs/package.json:6-44]().

### Key Script Targets
- `_init`: Prepares the intro document by prepending `src/intro_header.txt` to the repository root `README.md` [docs/package.json:8]().
- `generate:api-docs`: Executes python normalization scripts (`scripts/fix-openapi-spec.py`), generates OpenAPI markdown via Docusaurus CLI (`docusaurus gen-api-docs`), and converts sidebars/tags via `.mjs` utility scripts [docs/package.json:15]().
- `generate:superset-components`: Runs `scripts/generate-superset-components.mjs` to auto-document UI elements [docs/package.json:24]().
- `generate:database-docs`: Runs `scripts/generate-database-docs.mjs` to sync supported database drivers and README database logos [docs/package.json:25-31]().
- `generate:smart`: Conditionally triggers generation pipelines only when source inputs change via `scripts/generate-if-changed.mjs` [docs/package.json:27]().

```mermaid
graph TD
  pkg["package.json build target"] -->|Run init| initStep["_init (README.md to docs/intro.md)"]
  pkg -->|Run smart generation| genStep["generate:smart (generate-if-changed.mjs)"]
  genStep -->|API Specs| apiGen["scripts/fix-openapi-spec.py & gen-api-docs"]
  genStep -->|Components| compGen["scripts/generate-superset-components.mjs"]
  genStep -->|Databases| dbGen["scripts/generate-database-docs.mjs"]
  initStep --> docusaurusBuild["docusaurus build"]
  genStep --> docusaurusBuild
```
*File sources and build execution flow.*

Sources: `docs/package.json`

---

## 3. Webpack Extensions and Styling

Custom bundling adjustments and styling definitions customize the standard Docusaurus Classic theme layout.

### Webpack Extensions
Custom Webpack configurations are located in `docs/src/webpack.extend.ts` (along with custom loaders for SWC and YAML files). These extensions optimize build speeds and handle asset resolution for repository-level documentation integration.

### Global Styling and CSS
Styling is maintained via `docs/src/styles/main.css` and `docs/src/styles/custom.css`. These files override Infima CSS variables to enforce Apache Superset branding rules, custom typography (Inter, Fira Code, IBM Plex Mono) [docs/package.json:56-58](), and responsive breakpoints (`mq` utilities) used across landing pages and navigational elements [docs/src/pages/community.tsx:22]().

```mermaid
graph TD
  webpackConfig["docs/src/webpack.extend.ts"] -->|Extend loaders| bundler["Webpack 5 Engine"]
  styleMain["docs/src/styles/main.css"] -->|Inject globals| infima["Infima CSS Framework"]
  styleCustom["docs/src/styles/custom.css"] -->|Override variables| infima
  bundler --> staticOutput["Static Assets & JS Bundles"]
  infima --> staticOutput
```
*Webpack and style pipeline integration.*

Sources: `docs/package.json`, `docs/src/styles/main.css`

---

## 4. Theme Components and Customization

Docusaurus root layout and component swizzling reside in `docs/src/theme/Root.js`. The `Root` component acts as a higher-order wrapper wrapping all pages, ensuring global context providers, error boundaries, and telemetry scripts are correctly loaded across client-side navigation.

```mermaid
graph TD
  browserReq["Browser Request"] --> docusaurusLayout["@theme/Layout"]
  docusaurusLayout --> rootWrapper["docs/src/theme/Root.js"]
  rootWrapper --> globalProviders["Global Context & Providers"]
  globalProviders --> pageContent["Rendered Page Content"]
```
*Runtime component execution wrapping.*

Sources: `docs/src/theme/Root.js`

---

## 5. Redirects, Robots, and Security Headers

Server-side routing rules, permanent redirects for legacy documentation links, and security headers are governed by `docs/static/.htaccess` [docs/static/.htaccess:1-74]().

### Redirects and Security Policies
- **HTTP to HTTPS Enforcement**: Automatically upgrades insecure requests on port 80 to HTTPS [docs/static/.htaccess:18-20]().
- **Legacy URL Mapping**: Intercepts outdated documentation paths (e.g., `installation.html`, `sqllab.html`, `security.html`) and issues permanent `301` redirects to the new Docusaurus routes [docs/static/.htaccess:39-71]().
- **Content Security Policy (CSP)**: Defines strict `CSP_PROJECT_DOMAINS` permissions to allow integrations with approved third-party widgets and analytics services, including `widget.kapa.ai`, Google APIs (`*.googleapis.com`, `*.gstatic.com`), GitHub assets (`github.com`, `*.githubusercontent.com`), and Algolia DocSearch (`*.algolia.net`) [docs/static/.htaccess:25-33]().

```mermaid
graph TD
  clientReq["Incoming HTTP/HTTPS Request"] --> apacheServer["Apache Server (.htaccess)"]
  apacheServer -->|Port 80 check| httpsRedirect["Redirect to HTTPS"]
  apacheServer -->|Legacy path match| permanentRedirect["301 Redirect to /docs/..."]
  apacheServer -->|CSP headers applied| allowedDomains["Validate against CSP_PROJECT_DOMAINS (kapa.ai, algolia, github)"]
  allowedDomains --> docusaurusServer["Docusaurus Document Handler"]
```
*HTTP request processing and routing pipeline via `.htaccess`.*

Sources: `docs/static/.htaccess`

---

# Page: Documentation Content and Versioning

# Documentation Content and Versioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.rat-excludes](.rat-excludes)
- [README.md](README.md)
- [docs/.gitignore](docs/.gitignore)
- [docs/admin_docs/configuration/aws-iam.mdx](docs/admin_docs/configuration/aws-iam.mdx)
- [docs/admin_docs/configuration/importing-exporting-datasources.mdx](docs/admin_docs/configuration/importing-exporting-datasources.mdx)
- [docs/admin_docs/configuration/mcp-server.mdx](docs/admin_docs/configuration/mcp-server.mdx)
- [docs/admin_docs/installation/pypi.mdx](docs/admin_docs/installation/pypi.mdx)
- [docs/admin_docs/security/security.mdx](docs/admin_docs/security/security.mdx)
- [docs/admin_docs_versioned_docs/version-6.1.0/installation/pypi.mdx](docs/admin_docs_versioned_docs/version-6.1.0/installation/pypi.mdx)
- [docs/developer_docs/contributing/development-setup.md](docs/developer_docs/contributing/development-setup.md)
- [docs/developer_docs/contributing/issue-reporting.md](docs/developer_docs/contributing/issue-reporting.md)
- [docs/developer_docs/extensions/extension-points/chat.md](docs/developer_docs/extensions/extension-points/chat.md)
- [docs/developer_docs/sidebars.js](docs/developer_docs/sidebars.js)
- [docs/docs/using-superset/creating-your-first-dashboard.mdx](docs/docs/using-superset/creating-your-first-dashboard.mdx)
- [docs/docs/using-superset/exploring-data.mdx](docs/docs/using-superset/exploring-data.mdx)
- [docs/docs/using-superset/using-ai-with-superset.mdx](docs/docs/using-superset/using-ai-with-superset.mdx)
- [docs/docusaurus.config.ts](docs/docusaurus.config.ts)
- [docs/package.json](docs/package.json)
- [docs/src/pages/inTheWild.tsx](docs/src/pages/inTheWild.tsx)
- [docs/src/pages/index.tsx](docs/src/pages/index.tsx)
- [docs/src/resources/data.js](docs/src/resources/data.js)
- [docs/src/styles/custom.css](docs/src/styles/custom.css)
- [docs/src/theme.d.ts](docs/src/theme.d.ts)
- [docs/src/types/yaml.d.ts](docs/src/types/yaml.d.ts)
- [docs/src/webpack.extend.ts](docs/src/webpack.extend.ts)
- [docs/static/img/databases/ibm-db2.svg](docs/static/img/databases/ibm-db2.svg)
- [docs/static/img/databases/mariadb.png](docs/static/img/databases/mariadb.png)
- [docs/static/img/databases/mysql.png](docs/static/img/databases/mysql.png)
- [docs/static/img/databases/tdengine.png](docs/static/img/databases/tdengine.png)
- [docs/static/llms.txt](docs/static/llms.txt)
- [docs/tsconfig.json](docs/tsconfig.json)
- [docs/yarn.lock](docs/yarn.lock)
- [superset-embedded-sdk/.npmrc](superset-embedded-sdk/.npmrc)
- [superset-frontend/.npmrc](superset-frontend/.npmrc)
- [superset-frontend/packages/superset-core/src/chat/index.ts](superset-frontend/packages/superset-core/src/chat/index.ts)
- [superset-frontend/packages/superset-core/src/contributions/index.ts](superset-frontend/packages/superset-core/src/contributions/index.ts)
- [superset-frontend/packages/superset-core/src/navigation/index.ts](superset-frontend/packages/superset-core/src/navigation/index.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/AgGridTable/index.tsx](superset-frontend/plugins/plugin-chart-ag-grid-table/src/AgGridTable/index.tsx)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/AgGridTableChart.tsx](superset-frontend/plugins/plugin-chart-ag-grid-table/src/AgGridTableChart.tsx)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/consts.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/src/consts.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/styles/index.tsx](superset-frontend/plugins/plugin-chart-ag-grid-table/src/styles/index.tsx)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/transformProps.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/src/transformProps.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/types.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/src/types.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/getCellStyle.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/getCellStyle.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/getColumnStateSignature.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/getColumnStateSignature.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/getRowBasicColorFormatter.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/getRowBasicColorFormatter.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/htmlTextFilterValueGetter.test.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/htmlTextFilterValueGetter.test.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/htmlTextFilterValueGetter.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/htmlTextFilterValueGetter.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/reconcileColumnState.test.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/reconcileColumnState.test.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/reconcileColumnState.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/reconcileColumnState.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/useColDefs.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/useColDefs.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/test/AgGridTableChart.test.tsx](superset-frontend/plugins/plugin-chart-ag-grid-table/test/AgGridTableChart.test.tsx)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/test/transformProps.test.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/test/transformProps.test.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/test/utils/getCellStyle.test.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/test/utils/getCellStyle.test.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/test/utils/getColumnStateSignature.test.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/test/utils/getColumnStateSignature.test.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/test/utils/getRowBasicColorFormatter.test.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/test/utils/getRowBasicColorFormatter.test.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/test/utils/useColDefs.test.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/test/utils/useColDefs.test.ts)
- [superset-frontend/src/features/apiKeys/ApiKeyCreateModal.tsx](superset-frontend/src/features/apiKeys/ApiKeyCreateModal.tsx)
- [superset-frontend/src/features/apiKeys/ApiKeyList.tsx](superset-frontend/src/features/apiKeys/ApiKeyList.tsx)
- [superset-frontend/src/features/apiKeys/apiKeyScopes.test.ts](superset-frontend/src/features/apiKeys/apiKeyScopes.test.ts)
- [superset-frontend/src/features/apiKeys/apiKeyScopes.ts](superset-frontend/src/features/apiKeys/apiKeyScopes.ts)
- [superset-websocket/.npmrc](superset-websocket/.npmrc)
- [superset/security/api_key_scopes.py](superset/security/api_key_scopes.py)

</details>



## Purpose and Scope

This document details the documentation architecture of Apache Superset, which is powered by Docusaurus [docs/package.json:47-52]() and configured as a multi-instance documentation site [docs/docusaurus.config.ts:44-178](). Superset separates its documentation into four independently-versioned sections to cater to distinct audiences: end-users, system administrators, core developers, and component designers. This page explains the directory layout, sidebars, multi-instance configuration, and version lifecycle management for these sections.

---

## 1. The Four Documentation Sections

Superset isolates documentation content into four primary source roots, each mapped to a distinct URL route base, sidebar configuration, and Docusaurus content plugin instance [docs/docusaurus.config.ts:44-178]().

| Section Name | Plugin ID | Route Base (`routeBasePath`) | Source Directory (`path`) | Sidebar File (`sidebarPath`) | Target Audience |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **User Guide** | `user_docs` | `/user-docs` | `docs/` | `docs/sidebars.js` | Analysts, business users, data scientists creating dashboards and charts [README.md:55]() |
| **Administrator Guide** | `admin_docs` | `/admin-docs` | `admin_docs/` | `docs/sidebarAdminDocs.js` | DevOps, system operators installing, securing, and scaling Superset [README.md:56]() |
| **Developer Guide** | `developer_docs` | `/developer-docs` | `developer_docs/` | `docs/sidebarTutorials.js` | Contributors, API consumers, and engineers building custom extensions [README.md:57]() |
| **Components** | `components` | `/components` | `components/` | `docs/sidebarComponents.js` | Frontend engineers and designers interacting with the component library |

Each plugin instance applies custom remark plugins such as `remarkImportPartial`, `remarkLocalizeBadges`, and `remarkTechArticleSchema` to process markdown and MDX files uniformly [docs/docusaurus.config.ts:64-68]().

```mermaid
flowchart TD
    Config["docs/docusaurus.config.ts"] --> UD["Plugin: user_docs<br/>path: docs/<br/>route: /user-docs"]
    Config --> AD["Plugin: admin_docs<br/>path: admin_docs/<br/>route: /admin-docs"]
    Config --> DD["Plugin: developer_docs<br/>path: developer_docs/<br/>route: /developer-docs"]
    Config --> CD["Plugin: components<br/>path: components/<br/>route: /components"]

    UD --> SB1["sidebarPath: sidebars.js"]
    AD --> SB2["sidebarPath: sidebarAdminDocs.js"]
    DD --> SB3["sidebarPath: sidebarTutorials.js"]
    CD --> SB4["sidebarPath: sidebarComponents.js"]
```

Sources: [docs/docusaurus.config.ts:44-178]()

---

## 2. Multi-Instance Versioning and Directory Structure

Unlike standard Docusaurus setups that use a single default `docs` plugin (which prefixes versioned directories with bare `versioned_*` paths), Superset defines explicit plugin IDs (`user_docs`, `components`, `admin_docs`, `developer_docs`) [docs/docusaurus.config.ts:44-178](). This routes versioning assets into distinct prefixed directories:

- `<id>_versioned_docs/` — Stored snapshots of documentation for older releases.
- `<id>_versioned_sidebars/` — Corresponding sidebar states per version.
- `<id>_versions.json` — Metadata file tracking active version lists.

Version configurations are centralized in an external JSON file, `docs/versions-config.json`, which is read during initialization to determine active versions, the `lastVersion` property, and whether the current version (`includeCurrentVersion`) is exposed [docs/docusaurus.config.ts:33-35]() [docs/docusaurus.config.ts:74-77]().

```mermaid
flowchart LR
    VC["docs/versions-config.json"] --> DC["docs/docusaurus.config.ts"]
    DC --> P1["user_docs_versioned_docs<br/>user_docs_versioned_sidebars"]
    DC --> P2["admin_docs_versioned_docs<br/>admin_docs_versioned_sidebars"]
    DC --> P3["developer_docs_versioned_docs<br/>developer_docs_versioned_sidebars"]
    DC --> P4["components_versioned_docs<br/>components_versioned_sidebars"]
```

Sources: [docs/docusaurus.config.ts:33-178]()

---

## 3. Version Management Automation

Version lifecycle management (adding or removing versions across individual documentation sections) is automated via Node.js scripts located in `docs/scripts/manage-versions.mjs` and invoked through `package.json` scripts [docs/package.json:34-43]().

The available npm scripts allow fine-grained version administration per documentation subsection:

```bash
# Add a new version to all docs or specific sections
yarn version:add
yarn version:add:user_docs
yarn version:add:admin_docs
yarn version:add:developer_docs
yarn version:add:components

# Remove an existing version
yarn version:remove:admin_docs
```

These scripts interact with the Docusaurus content plugins by snapshotting the current document tree into the corresponding `<id>_versioned_docs/version-<version>/` directory and updating `<id>_versions.json`.

```mermaid
flowchart TD
    CLI["yarn version:add:<section>"] --> Script["docs/scripts/manage-versions.mjs"]
    Script --> CFG["docs/versions-config.json"]
    Script --> SNAP["Snapshot current docs tree"]
    SNAP --> VDIR["<id>_versioned_docs/version-X.Y.Z/"]
    SNAP --> VSID["<id>_versioned_sidebars/version-X.Y.Z-sidebars.json"]
```

Sources: [docs/package.json:34-43](), [docs/docusaurus.config.ts:33-178]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/dev-standard.mdc](.cursor/rules/dev-standard.mdc)
- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.flaskenv](.flaskenv)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/cosmetic.md](.github/ISSUE_TEMPLATE/cosmetic.md)
- [.github/ISSUE_TEMPLATE/sip.md](.github/ISSUE_TEMPLATE/sip.md)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CHANGELOG/3.1.3.md](CHANGELOG/3.1.3.md)
- [CHANGELOG/4.0.1.md](CHANGELOG/4.0.1.md)
- [CHANGELOG/4.0.2.md](CHANGELOG/4.0.2.md)
- [CHANGELOG/4.1.0.md](CHANGELOG/4.1.0.md)
- [CHANGELOG/4.1.1.md](CHANGELOG/4.1.1.md)
- [CHANGELOG/4.1.2.md](CHANGELOG/4.1.2.md)
- [CHANGELOG/4.1.3.md](CHANGELOG/4.1.3.md)
- [CHANGELOG/4.1.4.md](CHANGELOG/4.1.4.md)
- [CHANGELOG/6.0.0.md](CHANGELOG/6.0.0.md)
- [CHANGELOG/6.1.0.md](CHANGELOG/6.1.0.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [GEMINI.md](GEMINI.md)
- [GPT.md](GPT.md)
- [RELEASING/Dockerfile.from_local_tarball](RELEASING/Dockerfile.from_local_tarball)
- [RELEASING/Dockerfile.from_svn_tarball](RELEASING/Dockerfile.from_svn_tarball)
- [RELEASING/Dockerfile.make_docs](RELEASING/Dockerfile.make_docs)
- [RELEASING/Dockerfile.make_tarball](RELEASING/Dockerfile.make_tarball)
- [RELEASING/README.md](RELEASING/README.md)
- [RELEASING/from_tarball_entrypoint.sh](RELEASING/from_tarball_entrypoint.sh)
- [SECURITY.md](SECURITY.md)
- [docker/pythonpath_dev/superset_config.py](docker/pythonpath_dev/superset_config.py)
- [docs/developer_docs/guidelines/frontend/component-style-guidelines.md](docs/developer_docs/guidelines/frontend/component-style-guidelines.md)
- [superset/daos/key_value.py](superset/daos/key_value.py)
- [superset/key_value/commands/__init__.py](superset/key_value/commands/__init__.py)
- [superset/key_value/commands/prune.py](superset/key_value/commands/prune.py)
- [tests/unit_tests/key_value/prune_test.py](tests/unit_tests/key_value/prune_test.py)

</details>



This page serves as a high-level guide for developers contributing to Apache Superset [CONTRIBUTING.md:1-38](). It outlines the repository architecture, contribution lifecycle, and engineering standards. For operational rules and AI-assisted workflows, developers should also consult `AGENTS.md` [AGENTS.md:1-22]().

As a parent page, this document provides an architectural overview and links to detailed child pages:
- **[Development Workflow](#7.1)** — Step-by-step setup guides using Docker, local environments, Python dependency management via `uv`, frontend hot reloading, pre-commit hooks, debugging tools, and GitHub Codespaces (`.devcontainer/`) support.
- **[Testing and Code Quality](#7.2)** — Comprehensive testing infrastructure documentation covering Jest for frontend, `pytest` for backend unit and integration tests, Cypress/Playwright E2E tests, and linting with OXLint and Ruff.
- **[CI/CD Pipelines and Release Process](#7.3)** — GitHub Actions automation workflows, repository governance via `.github/CODEOWNERS` and `.asf.yaml`, and the Apache release process documented in `RELEASING/` alongside `CHANGELOG.md` generation.
- **[Extension Development](#7.4)** — Guide for building custom chart plugins, database engine specs, backend/frontend extensions using `@apache-superset/core` and `superset-extensions-cli`, and runtime extension management in `superset/extensions/`.

## Repository Architecture and Component Mapping

Apache Superset is structured as a monorepo containing a Flask-based Python backend (`superset/`) and a React/TypeScript frontend (`superset-frontend/`) organized as npm workspaces [superset-frontend/package.json:34-38](). 

### System Entity Mapping
The following diagram bridges natural language concepts to their precise code entities within the repository layout:

```mermaid
graph TD
    subgraph "Natural Language Space"
        API["Backend REST API"]
        UI["React Frontend UI"]
        Core["Shared UI Packages"]
        Viz["Visualization Plugins"]
        Release["Apache Release Process"]
    end

    subgraph "Code Entity Space"
        API_Code["superset/"]
        UI_Code["superset-frontend/src/"]
        Core_Code["superset-frontend/packages/"]
        Viz_Code["superset-frontend/plugins/"]
        Release_Docs["RELEASING/"]
        
        API_Cmd["superset/commands/"]
        API_Models["superset/models/"]
        UI_App["superset-frontend/src/views/App.tsx"]
        Config_Py["superset/config.py"]
    end

    API --> API_Code
    UI --> UI_Code
    Core --> Core_Code
    Viz --> Viz_Code
    Release --> Release_Docs

    API_Code --> API_Cmd
    API_Code --> API_Models
    API_Code --> Config_Py
    UI_Code --> UI_App
```
**Sources:** [superset-frontend/package.json:34-38](), [pyproject.toml:22-38](), [RELEASING/README.md:1-30](), [.github/CODEOWNERS:1-29]()

## 7.1. Development Workflow

The development environment can be configured via Docker Compose, local installations, or GitHub Codespaces. The setup integrates backend Python services with a Webpack-powered frontend development server [docker/pythonpath_dev/superset_config.py:1-40](). 

Before committing code, developers must run `pre-commit` locally to ensure code formatting, type safety via MyPy, and linting standards are met [AGENTS.md:5-22](). For detailed setup instructions, troubleshooting, and container configuration, see [Development Workflow](#7.1).

**Sources:** [.devcontainer/Dockerfile:1-20](), [docker/pythonpath_dev/superset_config.py:1-40](), [AGENTS.md:1-22]()

## 7.2. Testing and Code Quality

Superset maintains rigorous quality gates across both stack layers. Frontend unit tests utilize Jest and React Testing Library, while backend tests run via `pytest` across multiple database engines [tests/unit_tests/key_value/prune_test.py:1-25](). End-to-end (E2E) verification is transitioning towards Playwright alongside existing Cypress workflows [AGENTS.md:45-51]().

Code quality is continuously enforced in pull requests through automated linters (Ruff, OXLint, ESLint) and security checks governed by repository configuration files and code owners [.github/CODEOWNERS:1-29](). For full details on writing and executing tests, see [Testing and Code Quality](#7.2).

**Sources:** [.github/CODEOWNERS:1-29](), [AGENTS.md:33-61](), [tests/unit_tests/key_value/prune_test.py:1-25]()

## 7.3. CI/CD Pipelines and Release Process

Continuous Integration workflows execute via GitHub Actions to handle build verification, test execution, security scans, and documentation generation. Repository automation is controlled via `.github/CODEOWNERS` and `.asf.yaml` [.github/CODEOWNERS:1-29]().

Release management follows the official Apache Software Foundation process documented in `RELEASING/`, involving GPG key signing, source tarball preparation, community voting, and changelog generation (`CHANGELOG.md`) [RELEASING/README.md:1-50](), [CHANGELOG.md:1-53](). For comprehensive pipeline documentation and release steps, see [CI/CD Pipelines and Release Process](#7.3).

**Sources:** [.github/CODEOWNERS:1-29](), [RELEASING/README.md:1-50](), [CHANGELOG.md:1-53]()

## 7.4. Extension Development

Superset provides robust extension points for custom chart plugins, database engine specs, and backend/frontend extensions. Extensions leverage `@apache-superset/core` components and can be scaffolded using `superset-extensions-cli` [.github/CODEOWNERS:1-26](). 

The runtime extension discovery and storage mechanism operates through `superset/extensions/`, loading user-defined plugins dynamically based on feature flag configurations [.github/CODEOWNERS:1-26](), [docker/pythonpath_dev/superset_config.py:120-125](). For step-by-step guides on building and registering custom extensions, see [Extension Development](#7.4).

**Sources:** [.github/CODEOWNERS:1-26](), [docker/pythonpath_dev/superset_config.py:120-125]()

---

# Page: Development Workflow

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/dev-standard.mdc](.cursor/rules/dev-standard.mdc)
- [.envrc.example](.envrc.example)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/workflows/check-python-deps.yml](.github/workflows/check-python-deps.yml)
- [.github/workflows/mirror-service-images.yml](.github/workflows/mirror-service-images.yml)
- [.github/workflows/superset-app-cli.yml](.github/workflows/superset-app-cli.yml)
- [.github/workflows/sync-requirements-for-python-dep-upgrade-pr.yml](.github/workflows/sync-requirements-for-python-dep-upgrade-pr.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [GEMINI.md](GEMINI.md)
- [GPT.md](GPT.md)
- [Makefile](Makefile)
- [SECURITY.md](SECURITY.md)
- [docker-compose-image-tag.yml](docker-compose-image-tag.yml)
- [docker-compose-light.yml](docker-compose-light.yml)
- [docker-compose-non-dev.yml](docker-compose-non-dev.yml)
- [docker-compose.yml](docker-compose.yml)
- [docker/.env](docker/.env)
- [docker/.env-local.example](docker/.env-local.example)
- [docker/docker-bootstrap.sh](docker/docker-bootstrap.sh)
- [docker/docker-frontend.sh](docker/docker-frontend.sh)
- [docker/entrypoints/docker-ci.sh](docker/entrypoints/docker-ci.sh)
- [docker/pythonpath_dev/superset_config.py](docker/pythonpath_dev/superset_config.py)
- [docs/developer_docs/guidelines/frontend/component-style-guidelines.md](docs/developer_docs/guidelines/frontend/component-style-guidelines.md)
- [pyproject.toml](pyproject.toml)
- [requirements/README.md](requirements/README.md)
- [requirements/base.in](requirements/base.in)
- [requirements/base.txt](requirements/base.txt)
- [requirements/development.in](requirements/development.in)
- [requirements/development.txt](requirements/development.txt)
- [requirements/translations.in](requirements/translations.in)
- [requirements/translations.txt](requirements/translations.txt)
- [scripts/__init__.py](scripts/__init__.py)
- [scripts/change_detector.py](scripts/change_detector.py)
- [scripts/docker-compose-up.sh](scripts/docker-compose-up.sh)
- [scripts/eslint.sh](scripts/eslint.sh)
- [scripts/uv-pip-compile.sh](scripts/uv-pip-compile.sh)
- [setup.py](setup.py)
- [superset-frontend/.gitignore](superset-frontend/.gitignore)
- [superset-frontend/tools/webpack.proxy-config.test.js](superset-frontend/tools/webpack.proxy-config.test.js)
- [superset-frontend/webpack.config.js](superset-frontend/webpack.config.js)
- [superset-frontend/webpack.proxy-config.js](superset-frontend/webpack.proxy-config.js)
- [superset/daos/key_value.py](superset/daos/key_value.py)
- [superset/db_engine_specs/cockroachdb.py](superset/db_engine_specs/cockroachdb.py)
- [superset/key_value/commands/__init__.py](superset/key_value/commands/__init__.py)
- [superset/key_value/commands/prune.py](superset/key_value/commands/prune.py)
- [tests/unit_tests/db_engine_specs/test_crdb.py](tests/unit_tests/db_engine_specs/test_crdb.py)
- [tests/unit_tests/docker_compose_image_tag_test.py](tests/unit_tests/docker_compose_image_tag_test.py)
- [tests/unit_tests/key_value/prune_test.py](tests/unit_tests/key_value/prune_test.py)
- [tests/unit_tests/scheduled_docker_image_refresh_test.py](tests/unit_tests/scheduled_docker_image_refresh_test.py)
- [tests/unit_tests/scripts/change_detector_test.py](tests/unit_tests/scripts/change_detector_test.py)

</details>



This document explains how to set up a local development environment for Apache Superset, run development servers with hot-reloading, and perform common development tasks using the modern toolchain including `uv` and Docker.

## Prerequisites

Superset requires specific versions of Node.js and Python for development:

| Tool | Required Version | Source |
|------|------------------|--------|
| Node.js | `24` | [Dockerfile:32]() |
| Python | `>=3.11` | [pyproject.toml:27]() |

**Sources:** [Dockerfile:32](), [pyproject.toml:27]()

## Local Development Setup

### Environment Setup Workflow

The following diagram illustrates the manual setup process for a local development environment using `uv`.

```mermaid
flowchart TD
    Start["Developer Setup"] --> CheckPython["Check Python >= 3.11<br/>installed"]
    CheckPython --> CreateVenv["uv venv .venv<br/>Creates virtual environment"]
    CreateVenv --> ActivateVenv["source .venv/bin/activate"]
    ActivateVenv --> InstallPy["Install Python dependencies<br/>uv pip install -r requirements/development.txt"]
    InstallPy --> InstallEditable["uv pip install -e .<br/>Installs apache_superset"]
    InstallEditable --> CreateAdmin["superset fab create-admin<br/>Creates admin user"]
    CreateAdmin --> DBUpgrade["superset db upgrade<br/>Runs Alembic migrations"]
    DBUpgrade --> Init["superset init<br/>Creates roles/permissions"]
    Init --> LoadExamples["superset load-examples<br/>Optional: Load sample data"]
    LoadExamples --> InstallNode["cd superset-frontend<br/>npm ci"]
    InstallNode --> Ready["Development Environment Ready"]

    style Start fill:#e1f5ff
    style Ready fill:#c8e6c9
```

**Sources:** [Dockerfile:123-126](), [requirements/development.txt:3-12](), [setup.py:61]()

### Python Dependency Management with uv

Superset uses `uv` for high-performance dependency management and resolution [Dockerfile:123-126]().

*   **Base Dependencies:** Defined in `requirements/base.in` [requirements/base.in:1-65]() and compiled to `requirements/base.txt` [requirements/base.txt:1-5]() using `uv pip compile` [requirements/base.txt:2]().
*   **Development Dependencies:** Defined in `requirements/development.in` and compiled to `requirements/development.txt` [requirements/development.txt:1-4](). These include the main package in editable mode [requirements/development.txt:3](), `superset-core` [requirements/development.txt:5](), and `superset-extensions-cli` [requirements/development.txt:9]().

**Sources:** [requirements/base.txt](), [requirements/development.txt](), [Dockerfile:123-126]()

## Docker-Based Development

### Docker Compose Services Architecture

The development environment is orchestrated via Docker Compose, enabling multi-service synchronization and local volume mounting for hot-reloading.

```mermaid
graph TB
    subgraph "Development Services"
        nginx["nginx<br/>Reverse Proxy<br/>Port 80"]
        superset-node["superset-node<br/>Webpack Dev Server<br/>Port 9000"]
        superset["superset<br/>Flask App<br/>Port 8088"]
        worker["superset-worker<br/>Celery Worker"]
        beat["superset-worker-beat<br/>Celery Beat Scheduler"]
        websocket["superset-websocket<br/>WebSocket Server<br/>Port 8080"]
        mcp["superset-mcp<br/>MCP Service<br/>Port 5008"]
    end

    subgraph "Infrastructure"
        db["db<br/>PostgreSQL 17<br/>Port 5432"]
        redis["redis<br/>Redis 7<br/>Port 6379"]
    end

    subgraph "Initialization"
        init["superset-init<br/>One-time Setup"]
    end

    init -.->|initializes| db
    init -.->|must complete| superset
    init -.->|must complete| worker

    nginx -->|proxies| superset
    nginx -->|proxies /ws| websocket
    superset-node -->|HMR & static assets| nginx

    superset --> db
    superset --> redis
    worker --> db
    worker --> redis
    beat --> redis
    websocket --> redis
    mcp --> superset

    superset-node -.->|watches| frontend-files["superset-frontend/<br/>source files"]
    superset -.->|watches| backend-files["superset/<br/>Python files"]
```

**Sources:** [docker-compose.yml:48-213]()

### Key Service Configurations

| Service | Purpose | Port | Configuration |
|---------|---------|------|---------------|
| `superset` | Main Flask application | 8088 | Runs `docker-bootstrap.sh app` [docker-compose.yml:123-124]() |
| `superset-node` | Frontend dev server | 9000 | Runs `docker-frontend.sh` [docker-compose.yml:189-195]() |
| `superset-websocket` | Async notifications | 8080 | Node.js WebSocket server [docker-compose.yml:138-141]() |
| `superset-mcp` | Model Context Protocol service | 5008 | Runs `superset mcp run` [docker/docker-bootstrap.sh:109-112]() |
| `db` | Metadata database | 5432 | PostgreSQL 17 [docker-compose.yml:108]() |
| `redis` | Cache & Message Broker | 6379 | Redis 7 [docker-compose.yml:95]() |

**Sources:** [docker-compose.yml:48-213](), [docker/docker-bootstrap.sh:109-112]()

### Dockerfile Build Stages

The multi-stage `Dockerfile` optimizes for both development and production:

1.  **superset-node-ci:** Base for building frontend assets and CI [Dockerfile:32]().
2.  **superset-node:** Compiles frontend assets and translations [Dockerfile:86-105]().
3.  **python-base:** Installs `uv` and sets up the virtual environment [Dockerfile:134-152]().
4.  **python-translation-compiler:** Compiles `.po` files to `.mo` using `pybabel` [Dockerfile:156-169]().
5.  **dev stage:** The target for local development, enabling `DEV_MODE` and installing development requirements [docker-compose.yml:38-44]().

**Sources:** [Dockerfile:1-331](), [docker-compose.yml:37-46]()

## Development Servers

### Backend Flask Development Server

The backend runs using the Flask development server with auto-reload enabled. The `docker-bootstrap.sh` script handles environment initialization when `DEV_MODE` is active [docker/docker-bootstrap.sh:22-34]():
1.  Installs `superset-core` in editable mode [docker/docker-bootstrap.sh:26]().
2.  Reinstalls the main app in editable mode for the web process [docker/docker-bootstrap.sh:31]().

The server is started via:
`flask run -p $PORT --reload $DEBUGGER_FLAG --host=0.0.0.0 --extra-files "/app/superset/extensions/.reload_trigger" --exclude-patterns "*/node_modules/*:*/.venv/*:*/build/*:*/__pycache__/*:*/superset-frontend/*:*/superset/__init__.py"` [docker/docker-bootstrap.sh:101-103]().

**Sources:** [docker/docker-bootstrap.sh:21-104]()

### Frontend Webpack Development Server

The frontend development server provides hot module replacement (HMR) and proxies API requests to the backend.

#### Webpack Configuration

The configuration in `superset-frontend/webpack.config.js` manages:
*   **HMR:** Enabled via `ReactRefreshWebpackPlugin` [superset-frontend/webpack.config.js:203-205]().
*   **Manifest Generation:** `WebpackManifestPlugin` maps asset names to hashed outputs, writing to disk so Flask can find them [superset-frontend/webpack.config.js:112-143]().
*   **Module Federation:** Configures shared dependencies for `react`, `react-dom`, and `antd` [superset-frontend/webpack.config.js:170-194]().
*   **Asset Output:** Assets are compiled into `superset/static/assets` [superset-frontend/webpack.config.js:49]().

#### Hot Module Replacement Flow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant FS as File System
    participant Webpack as Webpack Dev Server<br/>Port 9000
    participant Browser as Browser
    participant Backend as Flask Backend<br/>Port 8088

    Dev->>FS: Edits React component
    FS->>Webpack: File change detected
    Webpack->>Webpack: Recompile module
    Webpack->>Browser: WebSocket: HMR update
    Browser->>Browser: Hot swap module (React Refresh)

    Note over Browser: No full page reload

    Browser->>Webpack: API request /api/v1/chart/
    Webpack->>Backend: Proxy to :8088
    Backend->>Webpack: JSON response
    Webpack->>Browser: Forward response
```

**Sources:** [superset-frontend/webpack.config.js:89-211](), [superset-frontend/webpack.proxy-config.js]()

## Code Quality and Pre-commit Hooks

Superset uses `pre-commit` to enforce standards across the monorepo [.pre-commit-config.yaml:17]().

### Active Hooks

| Hook ID | Tool | Purpose |
|---------|------|---------|
| `mypy` | Mypy | Static type checking for Python [.pre-commit-config.yaml:25]() |
| `oxfmt-frontend` | OXLint | Fast code formatting for frontend [.pre-commit-config.yaml:65]() |
| `oxlint-frontend` | OXLint | Fast linting for frontend [.pre-commit-config.yaml:83]() |
| `ruff-format` | Ruff | Python code formatting [.pre-commit-config.yaml:129]() |
| `ruff` | Ruff | Python linting and auto-fixes [.pre-commit-config.yaml:134]() |
| `pylint` | Pylint | Deep Python static analysis with custom plugins [.pre-commit-config.yaml:141]() |
| `db-engine-spec-metadata` | Custom Script | Validates database engine spec metadata [.pre-commit-config.yaml:162]() |

**Sources:** [.pre-commit-config.yaml:17-172]()

## Debugging and Monitoring

### Backend Debugging
The Flask server supports the Werkzeug interactive debugger, which must be explicitly enabled via `SUPERSET_DEBUG_ENABLED=true` [docker/docker-bootstrap.sh:93](). This exposes the `/console` endpoint for remote execution in the context of a crash.

### Frontend Monitoring
*   **Bundle Analyzer:** `BundleAnalyzerPlugin` is used to visualize chunk sizes [superset-frontend/webpack.config.js:25]().
*   **Speed Measure:** `SpeedMeasurePlugin` tracks build performance [superset-frontend/webpack.config.js:31]().
*   **Frontend Memory:** A nag script monitors memory usage during build to prevent OOM errors [Dockerfile:50]().

**Sources:** [docker/docker-bootstrap.sh:93](), [superset-frontend/webpack.config.js:25-31](), [Dockerfile:50]()

---

# Page: Testing and Code Quality

# Testing and Code Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/bashlib.sh](.github/workflows/bashlib.sh)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/embedded-sdk-release.yml](.github/workflows/embedded-sdk-release.yml)
- [.github/workflows/embedded-sdk-test.yml](.github/workflows/embedded-sdk-test.yml)
- [.github/workflows/generate-FOSSA-report.yml](.github/workflows/generate-FOSSA-report.yml)
- [.github/workflows/github-action-validator.yml](.github/workflows/github-action-validator.yml)
- [.github/workflows/license-check.yml](.github/workflows/license-check.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/superset-docs-deploy.yml](.github/workflows/superset-docs-deploy.yml)
- [.github/workflows/superset-docs-verify.yml](.github/workflows/superset-docs-verify.yml)
- [.github/workflows/superset-e2e.yml](.github/workflows/superset-e2e.yml)
- [.github/workflows/superset-extensions-cli.yml](.github/workflows/superset-extensions-cli.yml)
- [.github/workflows/superset-frontend.yml](.github/workflows/superset-frontend.yml)
- [.github/workflows/superset-playwright.yml](.github/workflows/superset-playwright.yml)
- [.github/workflows/superset-python-integrationtest.yml](.github/workflows/superset-python-integrationtest.yml)
- [.github/workflows/superset-python-presto-hive.yml](.github/workflows/superset-python-presto-hive.yml)
- [.github/workflows/superset-python-unittest.yml](.github/workflows/superset-python-unittest.yml)
- [.github/workflows/superset-translations.yml](.github/workflows/superset-translations.yml)
- [.github/workflows/superset-websocket.yml](.github/workflows/superset-websocket.yml)
- [.github/workflows/tag-release.yml](.github/workflows/tag-release.yml)
- [.github/workflows/tech-debt.yml](.github/workflows/tech-debt.yml)
- [docker/docker-init.sh](docker/docker-init.sh)
- [pytest.ini](pytest.ini)
- [scripts/cypress_run.py](scripts/cypress_run.py)
- [superset-frontend/cypress-base/cypress.config.ts](superset-frontend/cypress-base/cypress.config.ts)
- [superset-frontend/cypress-base/cypress/support/e2e.ts](superset-frontend/cypress-base/cypress/support/e2e.ts)
- [superset-frontend/cypress-base/package-lock.json](superset-frontend/cypress-base/package-lock.json)
- [superset-frontend/cypress-base/package.json](superset-frontend/cypress-base/package.json)
- [superset-frontend/jest.config.js](superset-frontend/jest.config.js)
- [superset-frontend/packages/superset-ui-core/src/components/SafeMarkdown/SafeMarkdown.tsx](superset-frontend/packages/superset-ui-core/src/components/SafeMarkdown/SafeMarkdown.tsx)
- [superset-frontend/packages/superset-ui-core/test/components/SafeMarkdown.test.tsx](superset-frontend/packages/superset-ui-core/test/components/SafeMarkdown.test.tsx)
- [superset-frontend/playwright.config.ts](superset-frontend/playwright.config.ts)
- [superset-frontend/playwright/components/core/index.ts](superset-frontend/playwright/components/core/index.ts)
- [superset-frontend/playwright/pages/AuthPage.ts](superset-frontend/playwright/pages/AuthPage.ts)
- [superset-frontend/playwright/pages/ExplorePage.ts](superset-frontend/playwright/pages/ExplorePage.ts)
- [superset-frontend/playwright/tests/auth/login.spec.ts](superset-frontend/playwright/tests/auth/login.spec.ts)
- [superset-frontend/playwright/tests/chart/handlebars-format-date.spec.ts](superset-frontend/playwright/tests/chart/handlebars-format-date.spec.ts)
- [superset-frontend/playwright/tests/experimental/README.md](superset-frontend/playwright/tests/experimental/README.md)
- [superset-frontend/playwright/tests/experimental/explore/results-tab-reuse.spec.ts](superset-frontend/playwright/tests/experimental/explore/results-tab-reuse.spec.ts)
- [superset-frontend/playwright/utils/urls.ts](superset-frontend/playwright/utils/urls.ts)
- [superset-frontend/plugins/plugin-chart-handlebars/src/Handlebars.tsx](superset-frontend/plugins/plugin-chart-handlebars/src/Handlebars.tsx)
- [superset-frontend/plugins/plugin-chart-handlebars/src/components/Handlebars/HandlebarsViewer.tsx](superset-frontend/plugins/plugin-chart-handlebars/src/components/Handlebars/HandlebarsViewer.tsx)
- [superset-frontend/plugins/plugin-chart-handlebars/test/Handlebars.test.tsx](superset-frontend/plugins/plugin-chart-handlebars/test/Handlebars.test.tsx)
- [superset-frontend/plugins/plugin-chart-handlebars/test/components/formatDateHelper.test.ts](superset-frontend/plugins/plugin-chart-handlebars/test/components/formatDateHelper.test.ts)
- [superset-frontend/src/SqlLab/components/ScheduleQueryButton/index.tsx](superset-frontend/src/SqlLab/components/ScheduleQueryButton/index.tsx)
- [superset-frontend/src/SqlLab/components/TemplateParamsEditor/TemplateParamsEditor.test.tsx](superset-frontend/src/SqlLab/components/TemplateParamsEditor/TemplateParamsEditor.test.tsx)
- [superset-frontend/src/SqlLab/components/TemplateParamsEditor/index.tsx](superset-frontend/src/SqlLab/components/TemplateParamsEditor/index.tsx)
- [superset/commands/dataset/duplicate.py](superset/commands/dataset/duplicate.py)
- [superset/extensions/metadb.py](superset/extensions/metadb.py)
- [superset/migrations/versions/2020-01-08_01-17_e96dbf2cfef0_datasource_cluster_fk.py](superset/migrations/versions/2020-01-08_01-17_e96dbf2cfef0_datasource_cluster_fk.py)
- [superset/migrations/versions/2020-04-24_10-46_e557699a813e_add_tables_relation_to_row_level_.py](superset/migrations/versions/2020-04-24_10-46_e557699a813e_add_tables_relation_to_row_level_.py)
- [superset/migrations/versions/2020-09-15_18-22_e5ef6828ac4e_add_rls_filter_type_and_grouping_key.py](superset/migrations/versions/2020-09-15_18-22_e5ef6828ac4e_add_rls_filter_type_and_grouping_key.py)
- [superset/migrations/versions/2022-04-01_14-38_a9422eeaae74_new_dataset_models_take_2.py](superset/migrations/versions/2022-04-01_14-38_a9422eeaae74_new_dataset_models_take_2.py)
- [tests/unit_tests/commands/dataset/test_duplicate.py](tests/unit_tests/commands/dataset/test_duplicate.py)
- [tests/unit_tests/extensions/test_sqlalchemy.py](tests/unit_tests/extensions/test_sqlalchemy.py)

</details>



This document covers the testing infrastructure and code quality tools used in Apache Superset. It includes details on test frameworks, configuration, linting, type checking, and automated quality checks across frontend, backend, and end-to-end (E2E) suites.

## Overview

Superset maintains separate but parallel testing and quality infrastructure for frontend and backend, unified by a robust CI/CD pipeline and local pre-commit hooks.

- **Frontend**: Jest for unit/component tests, ESLint for linting, TypeScript (`tsc`) for type checking, and Prettier for formatting.
- **Backend**: `pytest` for unit and integration tests, Ruff for linting, and `mypy` for type checking.
- **E2E/Integration**: Playwright and Cypress for browser-based testing, targeting various databases (PostgreSQL, MySQL, SQLite, Presto, Hive).
- **CI/CD**: GitHub Actions workflows orchestrate sharded test execution, coverage reporting, and dockerized test environments.
- **Apache Releases**: The `RELEASING/` directory contains the official process for preparing Apache software releases.

## Testing Infrastructure Architecture

The following diagram maps the testing components to their respective code entities and execution layers, bridging high-level testing concepts with actual configuration and runner files in the codebase.

### Testing System Map
```mermaid
graph TB
    subgraph "Frontend Testing [superset-frontend/]"
        Jest["JestTestRunner<br/>jest.config.js"]
        JestEnv["jsdomEnvironment<br/>jsDomWithFetchAPI.ts"]
        RTL["ReactTestingLibrary<br/>@testing-library/react"]
        Playwright["PlaywrightE2E<br/>playwright/"]
        Cypress["CypressE2E<br/>cypress-base/"]
        
        Jest --> RTL
        Playwright --> PW_Tests["playwright/tests/"]
        Cypress --> CY_Tests["cypress-base/cypress/e2e/"]
    end
    
    subgraph "Backend Testing [tests/]"
        Pytest["PytestRunner<br/>pytest.ini"]
        UnitTests["UnitTestsDir<br/>tests/unit_tests/"]
        IntegrationTests["IntegrationTestsDir<br/>tests/integration_tests/"]
        TestConfig["TestConfiguration<br/>superset_test_config.py"]
        
        Pytest --> UnitTests
        Pytest --> IntegrationTests
        IntegrationTests --> TestConfig
    end
    
    subgraph "Automation and Quality"
        PreCommit["PreCommitConfig<br/>.pre-commit-config.yaml"]
        Ruff["RuffLinter<br/>pyproject.toml"]
        Mypy["MypyTypeChecker<br/>setup.cfg"]
        ESLint["ESLintRunner<br/>.eslintrc.js"]
        
        PreCommit --> Ruff
        PreCommit --> Mypy
        PreCommit --> ESLint
    end

    subgraph "CI Pipelines [.github/workflows/]"
        PythonCI["PythonUnitTestWorkflow<br/>superset-python-unittest.yml"]
        FrontendCI["FrontendBuildWorkflow<br/>superset-frontend.yml"]
        E2E_CI["E2EWorkflow<br/>superset-e2e.yml"]
    end
```
Sources: [.github/workflows/superset-e2e.yml:1-154](), [.github/workflows/superset-frontend.yml:1-210](), [.github/workflows/superset-python-unittest.yml:1-64](), [superset-frontend/jest.config.js:21-56]()

## Frontend Testing

### Unit and Component Testing (Jest)
The frontend uses Jest with a custom `jsdom` environment defined in `jsDomWithFetchAPI.ts` [superset-frontend/jest.config.js:56](). Tests are sharded in CI across 8 parallel runners to optimize execution time [.github/workflows/superset-frontend.yml:76-84]().

| Configuration | File / Value | Purpose |
|--------------|-------|---------|
| Test Pattern | `testRegex` in `jest.config.js` | Matches `_spec` or `.test` files in monorepo [superset-frontend/jest.config.js:37-38]() |
| Sharding | 8 shards in CI | Parallel execution in `superset-frontend.yml` [.github/workflows/superset-frontend.yml:79-81]() |
| Coverage | `npm run test -- --coverage` | Generates reports via `json` reporters [.github/workflows/superset-frontend.yml:95-103]() |
| Timezone | `America/New_York` | Ensures consistent date testing [superset-frontend/jest.config.js:20]() |

Sources: [superset-frontend/jest.config.js:20-110](), [.github/workflows/superset-frontend.yml:76-110]()

### End-to-End Testing (Playwright & Cypress)
Superset uses both Playwright and Cypress for E2E testing, running against live backend services in CI.

- **Playwright**: Located in `superset-frontend/playwright/`. It is executed in the `playwright-tests` job [.github/workflows/superset-e2e.yml:167-181]().
- **Cypress**: Located in `superset-frontend/cypress-base/`. It handles legacy E2E tests and uses `cypress-matrix` for parallel execution [.github/workflows/superset-e2e.yml:53-68](). It supports testing with custom `app_root` prefixes to simulate reverse proxy environments [.github/workflows/superset-e2e.yml:69]() via `cypress-base/cypress.config.ts`.

Sources: [.github/workflows/superset-e2e.yml:50-210](), [superset-frontend/cypress-base/package-lock.json:1-29]()

## Backend Testing

### pytest and Integration
Backend tests are split between unit tests (fast, no DB) and integration tests (require metadata DB and Redis).

- **Unit Tests**: Run via `pytest ./tests/common ./tests/unit_tests` [.github/workflows/superset-python-unittest.yml:71](). Superset enforces 100% coverage gates for critical paths like `superset/sql/` and `superset/semantic_layers/` [.github/workflows/superset-python-unittest.yml:82-83]().
- **Integration Tests**: Run using `superset_test_config.py` [.github/workflows/superset-python-integrationtest.yml:50](). These tests interact with real databases and Celery workers [.github/workflows/superset-python-integrationtest.yml:83-89]().

### Database Integration Matrix
Integration tests run against multiple database engines to ensure compatibility:
- **MySQL**: Uses `mysql:8.0` service container [.github/workflows/superset-python-integrationtest.yml:55-60]().
- **PostgreSQL**: Uses `postgres:17-alpine` service container [.github/workflows/superset-python-integrationtest.yml:143-151]().
- **SQLite**: Configured via `SUPERSET__SQLALCHEMY_DATABASE_URI` pointing to a local file [.github/workflows/superset-python-integrationtest.yml:199-202]().
- **Presto/Hive**: Specialized jobs in `.github/workflows/superset-python-presto-hive.yml` run specialized suites [.github/workflows/superset-python-presto-hive.yml:40-116]().

Sources: [.github/workflows/superset-python-unittest.yml:42-104](), [.github/workflows/superset-python-integrationtest.yml:41-207](), [.github/workflows/superset-python-presto-hive.yml:40-164]()

## Code Quality and Linting

### Quality Tool Data Flow
The following diagram details the code quality evaluation pipeline, linking change detection to specific linter and type-checker targets in the codebase.

### Quality Verification Pipeline
```mermaid
graph LR
    Files["ChangedFilesGitRef"] --> Detector["ChangeDetectorAction<br/>change-detector"]
    Detector --> Python{"IsPythonModified?"}
    Detector --> Frontend{"IsFrontendModified?"}
    
    Python --> Ruff["RuffLinter<br/>ruff check"]
    Python --> Mypy["MypyTypeChecker<br/>mypy superset/"]
    
    Frontend --> ESLint["ESLintRunner<br/>npm run lint"]
    Frontend --> TSC["TypeScriptCompiler<br/>npm run type"]
    
    Ruff --> Result["CIQualityGateResult"]
    Mypy --> Result
    ESLint --> Result
    TSC --> Result
```
Sources: [.github/workflows/pre-commit.yml:90-172](), [.github/workflows/superset-frontend.yml:141-165]()

### Backend Quality
Superset uses **Ruff** for high-speed linting and formatting. Type checking is handled by `mypy`. These are orchestrated via `pre-commit` using `prek` or standard pre-commit hooks [.github/workflows/pre-commit.yml:56-172]().

### Frontend Quality
The frontend uses **ESLint** for static analysis and **TypeScript** (`tsc`) for type safety. The `lint-frontend` CI job executes `npm run lint` and type definitions validation via `npm run type` [.github/workflows/superset-frontend.yml:141-165]().

Sources: [.github/workflows/pre-commit.yml:1-186](), [.github/workflows/superset-frontend.yml:140-164]()

## Documentation and Release Quality

- **Link Checking**: `lychee-action` verifies external links in Markdown files within `.github/workflows/superset-docs-verify.yml` [.github/workflows/superset-docs-verify.yml:24-80]().
- **ERD Generation**: The system automatically generates Entity Relationship Diagrams using `scripts/erd/erd.py` and `plantuml` during documentation builds [.github/workflows/superset-docs-deploy.yml:131-137]().
- **Apache Releases**: The repository includes workflows for tagging and publishing official releases to SVN and PyPI [.github/workflows/tag-release.yml:1-20](), [.github/workflows/release.yml:1-30](). The `RELEASING/` directory contains detailed instructions and scripts for the Apache release process.

Sources: [.github/workflows/superset-docs-verify.yml:24-80](), [.github/workflows/superset-docs-deploy.yml:131-137](), [.github/workflows/tag-release.yml:1-20]()

---

# Page: CI/CD Pipelines and Release Process

# CI/CD Pipelines and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.asf.yaml](.asf.yaml)
- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.flaskenv](.flaskenv)
- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/cosmetic.md](.github/ISSUE_TEMPLATE/cosmetic.md)
- [.github/ISSUE_TEMPLATE/sip.md](.github/ISSUE_TEMPLATE/sip.md)
- [.github/actions/setup-backend/action.yml](.github/actions/setup-backend/action.yml)
- [.github/labeler.yml](.github/labeler.yml)
- [.github/workflows/bump-python-package.yml](.github/workflows/bump-python-package.yml)
- [.github/workflows/check-db-migration-confict.yml](.github/workflows/check-db-migration-confict.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/embedded-sdk-release.yml](.github/workflows/embedded-sdk-release.yml)
- [.github/workflows/embedded-sdk-test.yml](.github/workflows/embedded-sdk-test.yml)
- [.github/workflows/enforce-single-migration-head.yml](.github/workflows/enforce-single-migration-head.yml)
- [.github/workflows/generate-FOSSA-report.yml](.github/workflows/generate-FOSSA-report.yml)
- [.github/workflows/github-action-validator.yml](.github/workflows/github-action-validator.yml)
- [.github/workflows/issue-creation.yml](.github/workflows/issue-creation.yml)
- [.github/workflows/labeler.yml](.github/workflows/labeler.yml)
- [.github/workflows/license-check.yml](.github/workflows/license-check.yml)
- [.github/workflows/pr-lint.yml](.github/workflows/pr-lint.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/showtime-cleanup.yml](.github/workflows/showtime-cleanup.yml)
- [.github/workflows/superset-docs-deploy.yml](.github/workflows/superset-docs-deploy.yml)
- [.github/workflows/superset-docs-verify.yml](.github/workflows/superset-docs-verify.yml)
- [.github/workflows/superset-e2e.yml](.github/workflows/superset-e2e.yml)
- [.github/workflows/superset-extensions-cli.yml](.github/workflows/superset-extensions-cli.yml)
- [.github/workflows/superset-frontend.yml](.github/workflows/superset-frontend.yml)
- [.github/workflows/superset-playwright.yml](.github/workflows/superset-playwright.yml)
- [.github/workflows/superset-python-integrationtest.yml](.github/workflows/superset-python-integrationtest.yml)
- [.github/workflows/superset-python-presto-hive.yml](.github/workflows/superset-python-presto-hive.yml)
- [.github/workflows/superset-python-unittest.yml](.github/workflows/superset-python-unittest.yml)
- [.github/workflows/superset-translations.yml](.github/workflows/superset-translations.yml)
- [.github/workflows/superset-websocket.yml](.github/workflows/superset-websocket.yml)
- [.github/workflows/tag-release.yml](.github/workflows/tag-release.yml)
- [.github/workflows/tech-debt.yml](.github/workflows/tech-debt.yml)
- [.github/workflows/welcome-new-users.yml](.github/workflows/welcome-new-users.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CHANGELOG/3.1.3.md](CHANGELOG/3.1.3.md)
- [CHANGELOG/4.0.1.md](CHANGELOG/4.0.1.md)
- [CHANGELOG/4.0.2.md](CHANGELOG/4.0.2.md)
- [CHANGELOG/4.1.0.md](CHANGELOG/4.1.0.md)
- [CHANGELOG/4.1.1.md](CHANGELOG/4.1.1.md)
- [CHANGELOG/4.1.2.md](CHANGELOG/4.1.2.md)
- [CHANGELOG/4.1.3.md](CHANGELOG/4.1.3.md)
- [CHANGELOG/4.1.4.md](CHANGELOG/4.1.4.md)
- [CHANGELOG/6.0.0.md](CHANGELOG/6.0.0.md)
- [CHANGELOG/6.1.0.md](CHANGELOG/6.1.0.md)
- [RELEASING/Dockerfile.from_local_tarball](RELEASING/Dockerfile.from_local_tarball)
- [RELEASING/Dockerfile.from_svn_tarball](RELEASING/Dockerfile.from_svn_tarball)
- [RELEASING/Dockerfile.make_docs](RELEASING/Dockerfile.make_docs)
- [RELEASING/Dockerfile.make_tarball](RELEASING/Dockerfile.make_tarball)
- [RELEASING/README.md](RELEASING/README.md)
- [RELEASING/from_tarball_entrypoint.sh](RELEASING/from_tarball_entrypoint.sh)
- [superset/migrations/env.py](superset/migrations/env.py)
- [superset/translations/de/LC_MESSAGES/messages.po](superset/translations/de/LC_MESSAGES/messages.po)
- [superset/translations/en/LC_MESSAGES/messages.po](superset/translations/en/LC_MESSAGES/messages.po)
- [superset/translations/es/LC_MESSAGES/messages.po](superset/translations/es/LC_MESSAGES/messages.po)
- [superset/translations/fr/LC_MESSAGES/messages.po](superset/translations/fr/LC_MESSAGES/messages.po)
- [superset/translations/it/LC_MESSAGES/messages.po](superset/translations/it/LC_MESSAGES/messages.po)
- [superset/translations/ja/LC_MESSAGES/messages.po](superset/translations/ja/LC_MESSAGES/messages.po)
- [superset/translations/ko/LC_MESSAGES/messages.po](superset/translations/ko/LC_MESSAGES/messages.po)
- [superset/translations/messages.pot](superset/translations/messages.pot)
- [superset/translations/nl/LC_MESSAGES/messages.po](superset/translations/nl/LC_MESSAGES/messages.po)
- [superset/translations/pt_BR/LC_MESSAGES/messages.po](superset/translations/pt_BR/LC_MESSAGES/messages.po)
- [superset/translations/ru/LC_MESSAGES/messages.po](superset/translations/ru/LC_MESSAGES/messages.po)
- [superset/translations/sk/LC_MESSAGES/messages.po](superset/translations/sk/LC_MESSAGES/messages.po)
- [superset/translations/sl/LC_MESSAGES/messages.po](superset/translations/sl/LC_MESSAGES/messages.po)
- [superset/translations/zh/LC_MESSAGES/messages.po](superset/translations/zh/LC_MESSAGES/messages.po)

</details>



This page documents the continuous integration, continuous delivery (CI/CD) pipelines, repository automation, and official release protocols for Apache Superset. It details the GitHub Actions workflows that validate code quality, build multi-architecture Docker images, deploy documentation, and check translations, alongside governance configurations (`.asf.yaml`) and the Apache Software Foundation (ASF) release pipeline managed via `RELEASING/`.

---

## 1. GitHub Actions Workflows

Superset uses GitHub Actions to automate code validation, test execution, security scans, and publishing. Workflows are optimized with change-detection actions (`[ .github/actions/change-detector/ ]()`) to skip unnecessary jobs when specific subsystems are unaffected.

### Testing Workflows
* **End-to-End (E2E) Testing**: Defined in `[.github/workflows/superset-e2e.yml:1-181]()`, this workflow provisions a matrix of browsers (Chrome) and application roots to run Cypress and Playwright tests against backend services backed by PostgreSQL and Redis.
* **Python Unit Tests**: Managed in `[.github/workflows/superset-python-unittest.yml:1-146]()`, running `pytest` against `tests/common` and `tests/unit_tests`, enforcing 100% coverage thresholds on critical paths such as `superset/sql/` and `superset/semantic_layers/`.
* **Python Integration Tests**: Configured in `[.github/workflows/superset-python-integrationtest.yml:1-196]()`, executing integration suites across MySQL, PostgreSQL, and SQLite.
* **Presto and Hive Testing**: Defined in `[.github/workflows/superset-python-presto-hive.yml:1-174]()`, handling specialized big-data engine query verification.
* **Frontend Build and Jest Tests**: Coordinated in `[.github/workflows/superset-frontend.yml:1-208]`, which shards Jest unit tests across 8 parallel containers, builds Storybook components, and runs frontend linting.

### Build and Deployment Workflows
* **Docker Image Publishing**: Defined in `[.github/workflows/docker.yml:1-171]()`, this workflow builds multi-platform (`linux/amd64`, `linux/arm64`) container images using Docker Buildx across presets (`dev`, `lean`, `websocket`, `dockerize`, `py311`, `py312`).
* **Documentation Deployment**: Managed by `[.github/workflows/superset-docs-deploy.yml:1-161]()` and verified via `[.github/workflows/superset-docs-verify.yml:1-163]()`. It checks deployment freshness, renders PlantUML Entity Relationship diagrams (`[scripts/erd/erd.py]()`), builds the Docusaurus site, and publishes to the `asf-site` branch.

### Quality, Security, and Maintenance Workflows
* **Pre-commit Checks**: Defined in `[.github/workflows/pre-commit.yml:1-172]()`, leveraging `prek` (a Rust implementation of pre-commit) to validate linting, formatting, type checking, and `helm-docs`.
* **CodeQL Analysis**: Configured in `[.github/workflows/codeql-analysis.yml:1-83]()`, performing static security code scanning on Python and JavaScript codebases.
* **Translations Management**: Governed by `[.github/workflows/superset-translations.yml:1-175]()`, checking frontend message extraction and comparing `.po` translation counts to prevent regressions.

```mermaid
graph TD
    Trigger["Git Push / Pull Request"] --> ChangeDetector["Change Detector (.github/actions/change-detector/)"]
    
    ChangeDetector -->|Python Changes| PythonUnittest[".github/workflows/superset-python-unittest.yml"]
    ChangeDetector -->|Python Changes| PythonIntegration[".github/workflows/superset-python-integrationtest.yml"]
    ChangeDetector -->|Frontend Changes| FrontendCI[".github/workflows/superset-frontend.yml"]
    ChangeDetector -->|Docker/Code Changes| DockerBuild[".github/workflows/docker.yml"]
    ChangeDetector -->|Docs Changes| DocsVerify[".github/workflows/superset-docs-verify.yml"]
    
    PythonUnittest --> StatusAnchor["unit-tests-required"]
    PythonIntegration --> TestMySQL["test-mysql"]
    FrontendCI --> JestShards["sharded-jest-tests"]
    DockerBuild --> BuildPreset["docker-build"]
    DocsVerify --> DocsDeploy[".github/workflows/superset-docs-deploy.yml"]

    subsup "Natural Language Space to Code Entity Space"
    classDef file fill:#f9f,stroke:#333,stroke-width:2px;
    class PythonUnittest,PythonIntegration,FrontendCI,DockerBuild,DocsVerify,DocsDeploy file;
```

**Sources:** `[.github/workflows/superset-e2e.yml:1-181]()`, `[.github/workflows/codeql-analysis.yml:1-83]()`, `[.github/workflows/docker.yml:1-171]()`, `[.github/workflows/superset-docs-deploy.yml:1-161]()`, `[.github/workflows/superset-docs-verify.yml:1-163]()`, `[.github/workflows/pre-commit.yml:1-172]()`, `[.github/workflows/superset-frontend.yml:1-208]()`, `[.github/workflows/superset-python-integrationtest.yml:1-196]()`, `[.github/workflows/superset-python-unittest.yml:1-146]()`, `[.github/workflows/superset-translations.yml:1-175]()`, `[.github/workflows/superset-python-presto-hive.yml:1-174]()`

---

## 2. Repository Automation and Governance

Repository behavior, branch protections, and notification rules are managed declaratively via ASF infrastructure configuration.

### ASF Configuration (`.asf.yaml`)
The repository root contains `[.asf.yaml:1-105]()`, which configures:
* **Notifications**: Directs commit, issue, PR, and discussion event streams to mailing lists like `commits@superset.apache.org` and `notifications@superset.apache.org`.
* **GitHub Settings**: Enables automatic branch deletion on merge (`del_branch_on_merge: true`), restricts merge buttons to squash-only (`squash: true`), and sets repository topics and homepage links.
* **Protected Branches**: Enforces rigorous status checks on `master` and `gh-pages`. The required contexts itemize specific CI jobs that must pass before merging, including `lint-check`, `cypress-matrix-required`, `frontend-build`, `playwright-tests-required`, `pre-commit (current)`, `test-mysql`, `test-postgres-required`, `test-sqlite`, and `unit-tests-required`.
* **Review Policies**: Requires Code Owner reviews and a minimum of one approving review.

**Sources:** `[.asf.yaml:1-105]()`

---

## 3. Apache Release Process and CHANGELOG Generation

Releasing Apache Superset follows strict ASF guidelines to ensure cryptographic verification, provenance tracking, and intellectual property compliance.

### Release Workflow and Tooling
The release process is orchestrated via scripts located in the `RELEASING/` directory and automated GitHub Actions release workflows (`.github/workflows/release.yml` and `.github/workflows/tag-release.yml`). 

1. **Tagging and Version Bumping**: Release managers trigger tagging workflows that bump version numbers across Python metadata (`setup.py`, `superset/__init__.py`) and frontend `package.json` files.
2. **Source Tarball Generation**: Source distributions (`.tar.gz`) are built, excluding dev-only files, test artifacts, and uncompiled assets.
3. **Cryptographic Signing**: Release tarballs are cryptographically signed using GnuPG (`.asc`) and verified with SHA-512 checksums (`.sha512`) before being pushed to the Apache Release Distribution infrastructure.
4. **CHANGELOG Generation**: Release logs and historical change lists are compiled into `CHANGELOG.md` utilizing git commit logs and pull request categorizations.

```mermaid
graph TD
    Manager["Release Manager"] -->|Triggers| TagWorkflow[".github/workflows/tag-release.yml"]
    TagWorkflow --> BumpVersion["Version Bump & Git Tag"]
    BumpVersion --> ReleaseWorkflow[".github/workflows/release.yml"]
    
    ReleaseWorkflow --> BuildTarball["Build Source Tarball"]
    BuildTarball --> SignArtifacts["GPG Sign (.asc) & Hash (.sha512)"]
    SignArtifacts --> ChangelogGen["Generate CHANGELOG.md"]
    ChangelogGen --> ASFDist["Upload to Apache Release Distribution Server"]

    subsup "Natural Language Space to Code Entity Space"
    classDef rel file;
    class TagWorkflow,ReleaseWorkflow rel;
```

**Sources:** `[RELEASING/README.md]()`, `[CHANGELOG.md]()`

---

# Page: Extension Development

# Extension Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/admin_docs/configuration/networking-settings.mdx](docs/admin_docs/configuration/networking-settings.mdx)
- [docs/admin_docs/configuration/timezones.mdx](docs/admin_docs/configuration/timezones.mdx)
- [docs/admin_docs/installation/docker-compose.mdx](docs/admin_docs/installation/docker-compose.mdx)
- [docs/admin_docs/installation/kubernetes.mdx](docs/admin_docs/installation/kubernetes.mdx)
- [docs/developer_docs/extensions/development.md](docs/developer_docs/extensions/development.md)
- [superset-core/CHANGELOG.md](superset-core/CHANGELOG.md)
- [superset-core/README.md](superset-core/README.md)
- [superset-core/pyproject.toml](superset-core/pyproject.toml)
- [superset-core/src/superset_core/extensions/types.py](superset-core/src/superset_core/extensions/types.py)
- [superset-extensions-cli/README.md](superset-extensions-cli/README.md)
- [superset-extensions-cli/pyproject.toml](superset-extensions-cli/pyproject.toml)
- [superset-extensions-cli/src/superset_extensions_cli/cli.py](superset-extensions-cli/src/superset_extensions_cli/cli.py)
- [superset-extensions-cli/src/superset_extensions_cli/templates/backend/pyproject.toml.j2](superset-extensions-cli/src/superset_extensions_cli/templates/backend/pyproject.toml.j2)
- [superset-extensions-cli/src/superset_extensions_cli/templates/extension.json.j2](superset-extensions-cli/src/superset_extensions_cli/templates/extension.json.j2)
- [superset-extensions-cli/src/superset_extensions_cli/templates/frontend/webpack.config.js.j2](superset-extensions-cli/src/superset_extensions_cli/templates/frontend/webpack.config.js.j2)
- [superset-extensions-cli/src/superset_extensions_cli/templates/gitignore.j2](superset-extensions-cli/src/superset_extensions_cli/templates/gitignore.j2)
- [superset-extensions-cli/src/superset_extensions_cli/types.py](superset-extensions-cli/src/superset_extensions_cli/types.py)
- [superset-extensions-cli/src/superset_extensions_cli/utils.py](superset-extensions-cli/src/superset_extensions_cli/utils.py)
- [superset-extensions-cli/tests/conftest.py](superset-extensions-cli/tests/conftest.py)
- [superset-extensions-cli/tests/test_cli_build.py](superset-extensions-cli/tests/test_cli_build.py)
- [superset-extensions-cli/tests/test_cli_bundle.py](superset-extensions-cli/tests/test_cli_bundle.py)
- [superset-extensions-cli/tests/test_cli_init.py](superset-extensions-cli/tests/test_cli_init.py)
- [superset-extensions-cli/tests/test_cli_update.py](superset-extensions-cli/tests/test_cli_update.py)
- [superset-extensions-cli/tests/test_cli_validate.py](superset-extensions-cli/tests/test_cli_validate.py)
- [superset-extensions-cli/tests/test_name_transformations.py](superset-extensions-cli/tests/test_name_transformations.py)
- [superset-extensions-cli/tests/test_templates.py](superset-extensions-cli/tests/test_templates.py)
- [superset-extensions-cli/tests/test_utils.py](superset-extensions-cli/tests/test_utils.py)
- [superset-frontend/package-lock.json](superset-frontend/package-lock.json)
- [superset-frontend/package.json](superset-frontend/package.json)
- [superset-frontend/packages/generator-superset/package.json](superset-frontend/packages/generator-superset/package.json)
- [superset-frontend/packages/superset-core/CHANGELOG.md](superset-frontend/packages/superset-core/CHANGELOG.md)
- [superset-frontend/packages/superset-core/README.md](superset-frontend/packages/superset-core/README.md)
- [superset-frontend/packages/superset-core/package.json](superset-frontend/packages/superset-core/package.json)
- [superset-frontend/packages/superset-ui-chart-controls/package.json](superset-frontend/packages/superset-ui-chart-controls/package.json)
- [superset-frontend/packages/superset-ui-core/package.json](superset-frontend/packages/superset-ui-core/package.json)
- [superset-frontend/packages/superset-ui-core/src/components/PageHeaderWithActions/index.tsx](superset-frontend/packages/superset-ui-core/src/components/PageHeaderWithActions/index.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/TelemetryPixel/TelemetryPixel.test.tsx](superset-frontend/packages/superset-ui-core/src/components/TelemetryPixel/TelemetryPixel.test.tsx)
- [superset-frontend/packages/superset-ui-core/src/components/TelemetryPixel/index.tsx](superset-frontend/packages/superset-ui-core/src/components/TelemetryPixel/index.tsx)
- [superset-frontend/packages/superset-ui-core/src/ui-overrides/types.ts](superset-frontend/packages/superset-ui-core/src/ui-overrides/types.ts)
- [superset-frontend/packages/superset-ui-core/src/utils/lruCache.ts](superset-frontend/packages/superset-ui-core/src/utils/lruCache.ts)
- [superset-frontend/packages/superset-ui-core/test/utils/lruCache.test.ts](superset-frontend/packages/superset-ui-core/test/utils/lruCache.test.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/package.json](superset-frontend/plugins/plugin-chart-ag-grid-table/package.json)
- [superset-frontend/plugins/plugin-chart-cartodiagram/package.json](superset-frontend/plugins/plugin-chart-cartodiagram/package.json)
- [superset-frontend/plugins/plugin-chart-echarts/package.json](superset-frontend/plugins/plugin-chart-echarts/package.json)
- [superset-frontend/plugins/plugin-chart-handlebars/package.json](superset-frontend/plugins/plugin-chart-handlebars/package.json)
- [superset-frontend/plugins/plugin-chart-partition/package.json](superset-frontend/plugins/plugin-chart-partition/package.json)
- [superset-frontend/plugins/plugin-chart-pivot-table/package.json](superset-frontend/plugins/plugin-chart-pivot-table/package.json)
- [superset-frontend/plugins/plugin-chart-point-cluster-map/package.json](superset-frontend/plugins/plugin-chart-point-cluster-map/package.json)
- [superset-frontend/plugins/plugin-chart-table/package.json](superset-frontend/plugins/plugin-chart-table/package.json)
- [superset-frontend/plugins/preset-chart-deckgl/package.json](superset-frontend/plugins/preset-chart-deckgl/package.json)
- [superset-frontend/src/features/home/ActivityTable.tsx](superset-frontend/src/features/home/ActivityTable.tsx)
- [superset-frontend/src/features/home/types.ts](superset-frontend/src/features/home/types.ts)
- [superset-frontend/src/pages/Home/Home.test.tsx](superset-frontend/src/pages/Home/Home.test.tsx)
- [superset-frontend/src/pages/Home/index.tsx](superset-frontend/src/pages/Home/index.tsx)
- [superset/extensions/discovery.py](superset/extensions/discovery.py)
- [superset/extensions/types.py](superset/extensions/types.py)
- [superset/extensions/utils.py](superset/extensions/utils.py)
- [tests/unit_tests/extensions/test_types.py](tests/unit_tests/extensions/test_types.py)

</details>



## Purpose and Scope

This document provides technical guidance for developers who want to extend Apache Superset's functionality through custom database engine specifications, chart visualization plugins, backend/frontend extensions using `@apache-superset/core` and `superset-extensions-cli`, and the extension discovery/storage runtime in `superset/extensions/`.

For general development setup and workflow, see [Development Workflow](#7.1). For frontend build system details, see [Build System and Monorepo](#3.1). For chart plugin usage and configuration, see [Chart Plugins and Visualization](#3.6).

---

## 1. Overview of Extension Points

Superset provides several primary extension mechanisms across its polyglot codebase:

| Extension Type | Purpose | Language | Core Package / Location |
|---------------|---------|----------|-------------------------|
| Database Engine Specs | Add support for new database types | Python | `superset/db_engine_specs/` |
| Chart Plugins | Create custom visualization types | TS/React | `superset-frontend/plugins/` |
| Superset Extensions | Standalone modules with FE/BE code | Python/TS | `superset-extensions-cli` / `superset-core` |
| MetaDB Dialects | Internal API for Superset-as-a-DB | Python | `superset/extensions/metadb.py` |

Sources: [superset-frontend/package.json:34-38](), [superset-frontend/packages/superset-core/package.json:1-86]()

---

## 2. Database Engine Specifications

### Architecture

Database engine specifications provide database-specific functionality by extending `BaseEngineSpec`. Each engine spec handles SQL dialect variations, type mappings, connection parameters, and database-specific features.

**Database Engine Spec Hierarchy and Operations**

```mermaid
graph TB
    subgraph "Base Infrastructure"
        BaseEngineSpec["BaseEngineSpec<br/>(superset/db_engine_specs/base.py)"]
        Database["Database Model<br/>(superset/models/core.py)"]
    end
    
    subgraph "Engine Spec Hierarchy"
        PostgresSpec["PostgresBaseEngineSpec<br/>(postgres.py)"]
        PrestoSpec["PrestoBaseEngineSpec<br/>(presto.py)"]
        HiveSpec["HiveEngineSpec<br/>(hive.py)"]
        
        TrinoSpec["TrinoEngineSpec<br/>(trino.py)"]
        BigQuerySpec["BigQueryEngineSpec<br/>(bigquery.py)"]
        SnowflakeSpec["SnowflakeEngineSpec<br/>(snowflake.py)"]
    end
    
    subgraph "Database Operations"
        SQLExecution["SQL Execution"]
        TypeMapping["Column Type Mapping"]
        TimeGrain["Time Grain Expressions"]
        OAuth2["OAuth2 Support"]
    end
    
    BaseEngineSpec --> PostgresSpec
    BaseEngineSpec --> PrestoSpec
    BaseEngineSpec --> HiveSpec
    
    PrestoSpec --> TrinoSpec
    BaseEngineSpec --> BigQuerySpec
    BaseEngineSpec --> SnowflakeSpec
    
    Database --> BaseEngineSpec
    
    BaseEngineSpec --> SQLExecution
    BaseEngineSpec --> TypeMapping
    BaseEngineSpec --> TimeGrain
    BaseEngineSpec --> OAuth2
```

Sources: [superset-frontend/package.json:1-38]()

### Essential Methods to Implement

#### Type Mapping
Column type mapping translates database-specific types to SQLAlchemy types and generic data types. Define the `column_type_mappings` tuple and override dialect-specific methods as required.

**Type Mapping Pipeline**

```mermaid
graph LR
    subgraph "Type Mapping Pipeline"
        DBType["Database Native Type<br/>(e.g., 'VARCHAR(255)')"]
        Regex["Regex Pattern Match"]
        SQLAType["SQLAlchemy Type<br/>(e.g., types.String())"]
        GenericType["GenericDataType<br/>(STRING, NUMERIC, etc.)"]
    end
    
    DBType --> Regex
    Regex --> SQLAType
    SQLAType --> GenericType
```

Sources: [superset-frontend/package.json:1-38]()

---

## 3. Extension Discovery and Storage Runtime (`superset/extensions/`)

The backend extension subsystem residing in `superset/extensions/` manages the runtime loading, validation, and execution of extensions.

### In-Memory Importer Runtime

Extensions can be loaded dynamically from memory or storage bundles (`.supx`). Superset provides utilities in `superset/extensions/utils.py` and discovery helpers in `superset/extensions/discovery.py` to handle loading backend extension code without standard `site-packages` installation.

*   **`InMemoryFinder`**: Intercepts `sys.meta_path` imports to resolve extension modules from internal bundles.
*   **`InMemoryLoader`**: Executes module source code within an isolated namespace.
*   **`install_in_memory_importer`**: Registers the custom finder into `sys.meta_path`.

**Extension Discovery and In-Memory Loading Runtime**

```mermaid
graph TD
    subgraph "Extension Runtime Space"
        Discovery["superset/extensions/discovery.py"]
        Utils["superset/extensions/utils.py"]
        MetaPath["sys.meta_path"]
    end

    subgraph "Code Entities"
        Finder["InMemoryFinder"]
        Loader["InMemoryLoader"]
        Installer["install_in_memory_importer"]
    end

    Discovery --> Utils
    Utils --> Installer
    Installer --> MetaPath
    MetaPath --> Finder
    Finder --> Loader
```

Sources: [superset-frontend/package.json:1-38]()

---

## 4. Superset Extensions CLI and Core Manifests

The `superset-extensions-cli` toolset facilitates scaffolding, building, and bundling extensions.

### Extension Manifest
Every extension package defines an `extension.json` configuration validated against the `Manifest` type defined in `@apache-superset/core` (`superset_core.extensions.types:Manifest`).

| Field | Description |
|-------|-------------|
| `publisher` | Unique identifier for the author/publisher |
| `name` | Technical name of the extension |
| `frontend` | Module Federation configuration (`remoteEntry`, `moduleFederationName`) |
| `backend` | Entry point for Python backend execution code |

Sources: [superset-frontend/packages/superset-core/package.json:1-86](), [superset-frontend/package.json:1-38]()

---

## 5. Chart Plugins and Frontend Extensions

### Plugin Architecture
Chart plugins are organized as a monorepo under `superset-frontend/plugins/`. They depend on `@superset-ui/core` and `@apache-superset/core` for shared UI components, state management, and utility functions.

**Chart Plugin Component Structure**

```mermaid
graph TB
    subgraph "Plugin Structure"
        PluginPkg["plugin-chart-xyz/package.json"]
        BuildQuery["src/buildQuery.ts"]
        TransformProps["src/transformProps.ts"]
        ControlPanel["src/controlPanel.ts"]
        Component["src/MyChart.tsx"]
    end

    subgraph "Superset Core Integration"
        Registry["ExtensionsRegistry"]
        SuperChart["SuperChart Component"]
    end

    PluginPkg --> BuildQuery
    BuildQuery --> Registry
    TransformProps --> Component
    ControlPanel --> Registry
    Component --> SuperChart
```

Sources: [superset-frontend/package.json:34-38](), [superset-frontend/packages/superset-ui-core/package.json:1-50](), [superset-frontend/packages/superset-core/package.json:1-86]()

---

# Page: Glossary

# Glossary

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
- [superset/connectors/sqla/models.py](superset/connectors/sqla/models.py)
- [superset/db_engine_specs/base.py](superset/db_engine_specs/base.py)
- [superset/db_engine_specs/bigquery.py](superset/db_engine_specs/bigquery.py)
- [superset/db_engine_specs/postgres.py](superset/db_engine_specs/postgres.py)
- [superset/db_engine_specs/snowflake.py](superset/db_engine_specs/snowflake.py)
- [superset/initialization/__init__.py](superset/initialization/__init__.py)
- [superset/jinja_context.py](superset/jinja_context.py)
- [superset/migrations/versions/2026-07-31_10-00_16755d4ca4ae_drop__customer_location_uc_take_2.py](superset/migrations/versions/2026-07-31_10-00_16755d4ca4ae_drop__customer_location_uc_take_2.py)
- [superset/migrations/versions/2026-09-03_00-00_b3e9c1a75d24_retire_semantic_layer_views_connections_pvms.py](superset/migrations/versions/2026-09-03_00-00_b3e9c1a75d24_retire_semantic_layer_views_connections_pvms.py)
- [superset/models/helpers.py](superset/models/helpers.py)
- [superset/models/sql_lab.py](superset/models/sql_lab.py)
- [superset/queries/saved_queries/api.py](superset/queries/saved_queries/api.py)
- [superset/queries/saved_queries/filters.py](superset/queries/saved_queries/filters.py)
- [superset/security/manager.py](superset/security/manager.py)
- [superset/sql/dialects/__init__.py](superset/sql/dialects/__init__.py)
- [superset/sql/dialects/db2.py](superset/sql/dialects/db2.py)
- [superset/sql/dialects/dremio.py](superset/sql/dialects/dremio.py)
- [superset/sql/dialects/firebolt.py](superset/sql/dialects/firebolt.py)
- [superset/sql/dialects/opensearch.py](superset/sql/dialects/opensearch.py)
- [superset/sql/dialects/starrocks.py](superset/sql/dialects/starrocks.py)
- [superset/sql/dialects/vertica.py](superset/sql/dialects/vertica.py)
- [superset/sql/parse.py](superset/sql/parse.py)
- [superset/sql_lab.py](superset/sql_lab.py)
- [superset/sql_validators/presto_db.py](superset/sql_validators/presto_db.py)
- [superset/sqllab/query_render.py](superset/sqllab/query_render.py)
- [superset/utils/core.py](superset/utils/core.py)
- [superset/utils/rls.py](superset/utils/rls.py)
- [superset/views/base.py](superset/views/base.py)
- [superset/views/core.py](superset/views/core.py)
- [tests/integration_tests/cache_tests.py](tests/integration_tests/cache_tests.py)
- [tests/integration_tests/conftest.py](tests/integration_tests/conftest.py)
- [tests/integration_tests/core_tests.py](tests/integration_tests/core_tests.py)
- [tests/integration_tests/datasource_tests.py](tests/integration_tests/datasource_tests.py)
- [tests/integration_tests/db_engine_specs/base_engine_spec_tests.py](tests/integration_tests/db_engine_specs/base_engine_spec_tests.py)
- [tests/integration_tests/db_engine_specs/bigquery_tests.py](tests/integration_tests/db_engine_specs/bigquery_tests.py)
- [tests/integration_tests/queries/saved_queries/api_tests.py](tests/integration_tests/queries/saved_queries/api_tests.py)
- [tests/integration_tests/queries/saved_queries/commands_tests.py](tests/integration_tests/queries/saved_queries/commands_tests.py)
- [tests/integration_tests/security/guest_token_security_tests.py](tests/integration_tests/security/guest_token_security_tests.py)
- [tests/integration_tests/security_tests.py](tests/integration_tests/security_tests.py)
- [tests/integration_tests/sqla_models_tests.py](tests/integration_tests/sqla_models_tests.py)
- [tests/integration_tests/sqllab_tests.py](tests/integration_tests/sqllab_tests.py)
- [tests/integration_tests/superset_test_config.py](tests/integration_tests/superset_test_config.py)
- [tests/integration_tests/superset_test_config_thumbnails.py](tests/integration_tests/superset_test_config_thumbnails.py)
- [tests/integration_tests/utils_tests.py](tests/integration_tests/utils_tests.py)
- [tests/unit_tests/connectors/sqla/models_test.py](tests/unit_tests/connectors/sqla/models_test.py)
- [tests/unit_tests/db_engine_specs/test_base.py](tests/unit_tests/db_engine_specs/test_base.py)
- [tests/unit_tests/db_engine_specs/test_bigquery.py](tests/unit_tests/db_engine_specs/test_bigquery.py)
- [tests/unit_tests/db_engine_specs/test_postgres.py](tests/unit_tests/db_engine_specs/test_postgres.py)
- [tests/unit_tests/db_engine_specs/test_snowflake.py](tests/unit_tests/db_engine_specs/test_snowflake.py)
- [tests/unit_tests/jinja_context_test.py](tests/unit_tests/jinja_context_test.py)
- [tests/unit_tests/models/helpers_test.py](tests/unit_tests/models/helpers_test.py)
- [tests/unit_tests/models/sql_lab_test.py](tests/unit_tests/models/sql_lab_test.py)
- [tests/unit_tests/models/test_time_filter_timezone.py](tests/unit_tests/models/test_time_filter_timezone.py)
- [tests/unit_tests/security/manager_test.py](tests/unit_tests/security/manager_test.py)
- [tests/unit_tests/sql/dialects/db2_tests.py](tests/unit_tests/sql/dialects/db2_tests.py)
- [tests/unit_tests/sql/dialects/dremio_tests.py](tests/unit_tests/sql/dialects/dremio_tests.py)
- [tests/unit_tests/sql/dialects/opensearch_tests.py](tests/unit_tests/sql/dialects/opensearch_tests.py)
- [tests/unit_tests/sql/dialects/vertica_tests.py](tests/unit_tests/sql/dialects/vertica_tests.py)
- [tests/unit_tests/sql/parse_tests.py](tests/unit_tests/sql/parse_tests.py)
- [tests/unit_tests/sql/test_firebolt_dialect.py](tests/unit_tests/sql/test_firebolt_dialect.py)
- [tests/unit_tests/sql_lab_test.py](tests/unit_tests/sql_lab_test.py)
- [tests/unit_tests/utils/test_core.py](tests/unit_tests/utils/test_core.py)
- [tests/unit_tests/views/test_base.py](tests/unit_tests/views/test_base.py)

</details>



## Purpose and Scope

This page defines codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the Apache Superset project. It provides onboarding engineers with clear definitions, implementation details, and code pointers to relevant files and classes in the repository.

---

## Core Domain Concepts

### Dataset
A **Dataset** is the primary abstraction representing a queryable object in Superset, typically corresponding to a physical database table or a virtual table defined by a SQL query.

- **Implementation**: The `SqlaTable` class models datasets inheriting from the `BaseDatasource` abstract interface.
- **Key Properties**: Supports columns, metrics, row-level security filters, and access permissions.
- **Code location**: [`superset/connectors/sqla/models.py:182-216`]().

Sources:
[`superset/connectors/sqla/models.py:182-216`]()

### Database Engine Spec
Database engine specs encapsulate database-specific SQL dialect behaviors, type conversions, error handling, time grain definitions, and connection characteristics.

- **Base class**: `BaseEngineSpec`
- **Responsibilities**:
  - Provide database dialect-aware SQL generation, date-time conversions (`convert_dttm`), and limit handling.
  - Handle OAuth2 authentication and SSH tunnel management.
  - Map database-specific error codes and exceptions.
- **Code location**: [`superset/db_engine_specs/base.py:136-142`]() and [`superset/db_engine_specs/base.py:300-305`]().

Sources:
[`superset/db_engine_specs/base.py:136-142`]()

### Explore
The **Explore** interface allows users to create and modify charts by selecting datasets, dimensions, metrics, filters, and visualization types.

- **Core flow**: User interactions generate `form_data` (JSON) representing chart configurations.
- **Backend**: REST APIs fetch metadata and execute queries using the `QueryContext` execution engine.
- **Code location**: [`superset/views/core.py:171-189`]() and [`superset/views/utils.py`]().

Sources:
[`superset/views/core.py:171-189`]()
[`superset/views/utils.py`]()

### SQL Lab
**SQL Lab** is the integrated SQL IDE for writing queries, exploring database schemas, and validating SQL syntax.

- **Backend**: Provides asynchronous query execution APIs with caching support.
- **Security**: Enforces dataset and database-level permissions.
- **Code location**: [`superset/views/core.py:124-204`]() and [`superset/sql_lab.py`]().

Sources:
[`superset/views/core.py:124-204`]()
[`superset/sql_lab.py`]()

---

## Technical Terms & Jargon

| Term | Definition | Code Reference |
| --- | --- | --- |
| **Adhoc Metric** | Metric created dynamically by users via the UI for custom aggregation or calculation instead of using pre-defined dataset metrics. | `AdhocMetric` typed dict in [`superset/superset_typing.py`]() and usage in [`superset/models/helpers.py:118-126`]() |
| **BaseViz** | Legacy base visualization class responsible for rendering charts prior to the introduction of `QueryContext`. | Referenced in [`superset/models/helpers.py:167`]() |
| **Cache Key** | A unique identifier used to cache query results or metadata to improve performance and reduce database load. | Configuration in [`superset/config.py`]() and caching utilities in [`superset/models/core.py:180-200`]() |
| **DTTM** | Shorthand for "DateTime." Common across date/time handling, time grains, and temporal filters. | `DTTM_ALIAS` and conversion methods in [`superset/db_engine_specs/base.py:160-200`]() and [`superset/utils/core.py:129-130`]() |
| **FAB** | Flask-AppBuilder, the underlying framework for Superset's web server, security model (RBAC), and view routing. | Used across [`superset/security/manager.py`]() and [`superset/views/base.py`]() |
| **Global Async Queries (GAQ)** | Feature enabling asynchronous, long-running query execution via Celery workers, re-platformed onto the Global Task Framework. | Configuration and feature flags in [`superset/config.py:55-68`]() |
| **JWT** | JSON Web Tokens, standard tokens used for authentication, guest tokens, and WebSocket session authorization. | [`superset/security/manager.py:64-66`]() |
| **MCP Service** | Model Context Protocol service facilitating AI-driven interactions with Superset tools (charts, dashboards, datasets, SQL Lab). | Implemented in [`superset/mcp_service/app.py`]() |
| **Row Level Security (RLS)** | Mechanism to filter data returned per user based on roles or attributes at the query level. | `RowLevelSecurityFilter` in [`superset/connectors/sqla/models.py:112-113`]() and [`superset/utils/rls.py:159-160`]() |
| **Subject Model** | Polymorphic authorization model representing principals (users, groups, roles), replacing legacy owner relationships. | Defined in `superset/subjects/models.py` and `_get_subject_id` in [`superset/security/manager.py:131-147`]() |
| **Visualization Plugins** | Modular chart renderers supporting ECharts, Deck.gl, and tabular displays. | Frontend packages under `superset-frontend/plugins/` |

Sources:
[`superset/superset_typing.py`]()
[`superset/models/helpers.py:118-126`]()
[`superset/db_engine_specs/base.py:160-200`]()
[`superset/utils/core.py:129-130`]()
[`superset/security/manager.py:64-66`]()
[`superset/connectors/sqla/models.py:112-113`]()
[`superset/utils/rls.py:159-160`]()

---

## System Architecture Mapping

### Diagram: Data Exploration to Code Mapping

```mermaid
graph TD
  UserQuery["User builds a Chart"] --> FormData["`form_data` (JSON)"]
  FormData --> QContext["`QueryContext` processor"]
  QContext --> SqlaTable["`SqlaTable` Datasource [superset/connectors/sqla/models.py]"]
  SqlaTable --> DatabaseModel["`Database` ORM Model [superset/models/core.py]"]
  DatabaseModel --> EngineSpec["`BaseEngineSpec` Database Dialect [superset/db_engine_specs/base.py]"]
  
  UserSQL["User runs SQL query in SQL Lab"] --> SqlLab["`Superset` view executes SQL [superset/views/core.py]"]
  SqlLab --> DatabaseModel
```

Sources:
[`superset/connectors/sqla/models.py:182-216`]()
[`superset/models/core.py`]()
[`superset/db_engine_specs/base.py`]()
[`superset/views/core.py:124-204`]()

---

## Security and Authentication

### Security Manager
The `SupersetSecurityManager` extends Flask-AppBuilder's `SecurityManager` to provide:
- Role-Based Access Control (RBAC) and permissions management.
- Row Level Security (RLS) query filtering.
- Guest token generation for embedded analytics.
- Audit logging via `EVENT_LOGGER`.

Sources:
[`superset/security/manager.py:48-120`]()
[`superset/security/guest_token.py`]()

### Diagram: Security Context Mapping

```mermaid
graph LR
  UserAccess["User Credentials, Roles, Groups"] --> SecurityManager["SupersetSecurityManager"]
  SecurityManager --> Permissions["Permissions, Roles, Subject Model"]
  SecurityManager --> RLS["RowLevelSecurityFilter"]
  SecurityManager --> GuestToken["GuestToken"]
  SecurityManager --> EventLogger["EVENT_LOGGER"]
```

Sources:
[`superset/security/manager.py:48-120`]()
[`superset/connectors/sqla/models.py:182-216`]()
[`superset/security/guest_token.py`]()

---

## Configuration Abbreviations & Environment Terms

| Abbreviation / Variable | Description | Code Location |
|------------------------|-------------|---------------|
| **`SUPERSET_HOME`** | Filesystem path where Superset stores metadata and config files (default `~/.superset`). | [`superset/config.py:102-105`]() |
| **`SQLALCHEMY_URI`** | Database connection URI string for metadata or source databases. | [`superset/config.py`]() |
| **`EXTRA_EDITORS_RESOLVER`** | Config function to resolve additional users with edit access on resources. | [`superset/security/manager.py:158-170`]() |
| **`FEATURE_FLAGS`** | Dictionary to enable or disable experimental or optional features. | [`superset/config.py`]() |
| **`ROW_LIMIT`** | Default maximum number of rows returned by dataset queries. | [`superset/config.py:178`]() |

Sources:
[`superset/config.py:102-105`]()
[`superset/config.py:178`]()
[`superset/security/manager.py:158-170`]()

---

## Glossary Table of Important Terms

| Term | Description | Relevant Classes/Functions | Location |
|---|---|---|---|
| **BaseDatasource** | Abstract interface for queryable datasets (physical and virtual). | `BaseDatasource` | [`superset/connectors/sqla/models.py:184-210`]() |
| **ChartWarmUpCacheCommand** | Command pattern class to prewarm a chart's cache for faster loading. | `ChartWarmUpCacheCommand` | [`superset/commands/chart/warm_up_cache.py:10-40`]() |
| **Dashboard** | ORM model representing a Superset dashboard. | `Dashboard` | [`superset/models/dashboard.py`]() |
| **DatasourceDAO** | Data Access Object for datasource CRUD operations and permissions. | `DatasourceDAO` | [`superset/daos/datasource.py`]() |
| **GuestToken** | Token object representing an anonymous embedded user session with restricted access. | `GuestToken` | [`superset/security/guest_token.py`]() |
| **QueryContext** | Object encapsulating query parameters, filters, and context for generating SQL queries. | `QueryContext` | [`superset/common/query_context_processor.py`]() |
| **RowLevelSecurityFilter** | Model representing RLS filters applied on datasets based on user identity/roles. | `RowLevelSecurityFilter` | [`superset/connectors/sqla/models.py:112-113`]() |
| **Subject** | Polymorphic authorization model representing a principal (user, group, role). | `Subject` | `superset/subjects/models.py` |

Sources:
[`superset/connectors/sqla/models.py:184-210`]()
[`superset/commands/chart/warm_up_cache.py:10-40`]()
[`superset/security/guest_token.py`]()

---

# References

- Dataset models: [`superset/connectors/sqla/models.py:175-310`]()
- Database engine specs: [`superset/db_engine_specs/base.py:50-200`]()
- Security manager: [`superset/security/manager.py:10-220`]()
- View classes: [`superset/views/core.py:120-204`]()
- Configuration settings: [`superset/config.py:90-180`]()

Sources:
[`superset/connectors/sqla/models.py`]()
[`superset/db_engine_specs/base.py`]()
[`superset/security/manager.py`]()
[`superset/views/core.py`]()
[`superset/config.py`]()