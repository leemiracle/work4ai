<!-- source: DeepWiki mcp.deepwiki.com · repo apache/superset · page 1 Overview · fetched 2026-11-19 -->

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

