# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/---bug_report.md](.github/ISSUE_TEMPLATE/---bug_report.md)
- [.github/ISSUE_TEMPLATE/--anything_else.md](.github/ISSUE_TEMPLATE/--anything_else.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [client/.babelrc](client/.babelrc)
- [client/.eslintrc.js](client/.eslintrc.js)
- [client/app/assets/images/db-logos/risingwave.png](client/app/assets/images/db-logos/risingwave.png)
- [client/app/assets/less/main.less](client/app/assets/less/main.less)
- [client/app/config/index.js](client/app/config/index.js)
- [package.json](package.json)
- [redash/__init__.py](redash/__init__.py)
- [redash/query_runner/risingwave.py](redash/query_runner/risingwave.py)
- [redash/settings/__init__.py](redash/settings/__init__.py)
- [redash/worker.py](redash/worker.py)
- [redash/wsgi.py](redash/wsgi.py)
- [tests/models/test_dashboards.py](tests/models/test_dashboards.py)
- [webpack.config.js](webpack.config.js)

</details>



Redash is an open-source data visualization and collaboration platform designed to enable users to query, visualize, and share data from various data sources. This document provides a high-level overview of the Redash codebase architecture, its main components, and how they interact with each other.

Sources: [README.md:8-21](), [redash/__init__.py:17-17]()

## Key Features

Redash offers a wide range of features for data exploration and visualization:

1. **Browser-based interface** - Everything runs in your browser, with shareable URLs
2. **Query editor** - Compose SQL and NoSQL queries with a schema browser and auto-complete
3. **Visualization library** - Create charts, tables, and other visualizations from query results
4. **Dashboards** - Combine multiple visualizations into interactive dashboards
5. **Scheduled refreshes** - Automatically update charts and dashboards at regular intervals
6. **Alerts** - Define conditions and receive notifications when data changes
7. **Sharing and collaboration** - Share queries, visualizations, and dashboards with others
8. **REST API** - Programmatic access to all Redash functionality
9. **Extensible data source support** - Connect to 35+ SQL and NoSQL data sources

Sources: [README.md:10-21](), [README.md:31-102]()

## System Architecture

The Redash system consists of several main components working together:

```mermaid
flowchart TB
    subgraph "Frontend"
        FEComponents["React Components"]
        FEServices["Services (Query, Dashboard, Widget)"]
        Visualizations["@redash/viz Library"]
    end

    subgraph "Backend"
        API["API Handlers"]
        Models["Data Models"]
        QueryRunners["Query Runners"]
        Workers["RQ Workers"]
        Auth["Authentication System"]
    end

    subgraph "Storage"
        Redis[(redis_connection)]
        PostgreSQL[(PostgreSQL DB)]
        RQRedis[(rq_redis_connection)]
    end

    subgraph "External"
        DataSources[(Data Sources)]
    end

    FEComponents --> FEServices
    FEServices --> API
    FEComponents --> Visualizations
    
    API --> Models
    API --> QueryRunners
    Models --> PostgreSQL
    QueryRunners --> DataSources
    
    Workers --> Models
    Workers --> QueryRunners
    Workers --> RQRedis
    
    Auth --> Models
    Auth --> Redis
```

### Frontend

The frontend is a React-based single-page application, built using Webpack. It was previously built using Angular.js but has been migrated to React. The frontend consists of:

- **React Components**: UI components for different parts of the application
- **Services**: JavaScript modules that communicate with the backend API
- **Visualization Library**: A separate package (`@redash/viz`) for rendering various types of visualizations

Sources: [package.json:1-201](), [webpack.config.js:1-294](), [client/app/config/index.js:1-54](), [client/app/assets/less/main.less:1-57]()

### Backend

The backend is built with Python and Flask. It provides:

- **API Handlers**: RESTful endpoints for frontend communication
- **Data Models**: SQLAlchemy models representing core entities
- **Query Runners**: Modules for executing queries against various data sources
- **Background Workers**: RQ (Redis Queue) workers for asynchronous tasks
- **Authentication System**: User authentication and authorization

Sources: [redash/__init__.py:1-56](), [redash/settings/__init__.py:1-462](), [redash/wsgi.py:1-4]()

### Storage

Redash uses two main storage systems:

- **PostgreSQL**: Primary database for storing queries, results, users, dashboards, etc.
- **Redis**: Used for caching, job queueing, and session management
  - Two Redis connections are used: one for general Redash usage (`redis_connection`) and another for RQ job processing (`rq_redis_connection`)

Sources: [redash/__init__.py:47-48](), [redash/settings/__init__.py:20-42]()

## Query Execution System

The query execution flow is one of the core processes in Redash:

```mermaid
sequenceDiagram
    participant User
    participant Frontend as "Frontend Services"
    participant API as "Query API"
    participant Model as "QueryResult Model"
    participant Worker as "RQ Worker"
    participant Runner as "Query Runner"
    participant DataSource as "Data Source"
    participant Redis
    participant PostgreSQL

    User->>Frontend: Execute Query
    Frontend->>API: POST /api/query_results
    API->>Model: Check for cached results
    Model->>PostgreSQL: Look for existing QueryResult
    
    alt Cached Result Available
        PostgreSQL-->>Model: Return cached result
        Model-->>API: Return cached result
        API-->>Frontend: Return result
    else No Cache or Cache Expired
        Model->>Redis: Enqueue query job
        Redis-->>API: Return job ID
        API-->>Frontend: Return job ID
        Frontend->>API: Poll job status
        
        Redis->>Worker: Execute query job
        Worker->>Runner: Run query
        Runner->>DataSource: Execute query
        DataSource-->>Runner: Return results
        Runner-->>Worker: Return formatted results
        Worker->>PostgreSQL: Store QueryResult
        Worker->>Redis: Update job status
        
        API->>Redis: Check job status
        Redis-->>API: Return completed status
        API->>PostgreSQL: Fetch QueryResult
        PostgreSQL-->>API: Return QueryResult
        API-->>Frontend: Return result
    end
    
    Frontend-->>User: Display results
```

The query execution system balances performance and freshness by:
- Caching query results to avoid redundant executions
- Tracking when results are stale and need refreshing
- Using a worker queue system to execute queries asynchronously
- Supporting scheduled query execution

Sources: [redash/worker.py:1-49](), [redash/settings/__init__.py:43-53]()

## Core Data Model

The core data model in Redash revolves around queries, visualizations, and dashboards:

```mermaid
classDiagram
    class Dashboard {
        +id: Integer
        +name: String
        +slug: String
        +layout: JSON
        +user_id: Integer
        +is_archived: Boolean
        +is_draft: Boolean
        +tags: Array
        +get_url()
        +add_widget()
    }
    
    class Widget {
        +id: Integer
        +dashboard_id: Integer
        +visualization_id: Integer
        +text: String
        +width: Integer
        +options: JSON
        +type: String
        +get_query()
    }
    
    class Visualization {
        +id: Integer
        +type: String
        +name: String
        +description: String
        +options: JSON
        +query_id: Integer
    }
    
    class Query {
        +id: Integer
        +name: String
        +description: String
        +query: String
        +data_source_id: Integer
        +latest_query_data_id: Integer
        +schedule: String
        +is_archived: Boolean
        +is_draft: Boolean
        +tags: Array
        +get_query_result()
    }
    
    class QueryResult {
        +id: Integer
        +data_source_id: Integer
        +query_hash: String
        +query: String
        +data: JSON
        +runtime: Float
        +retrieved_at: DateTime
    }
    
    Dashboard "1" *-- "many" Widget
    Widget "1" o-- "0..1" Visualization
    Visualization "1" -- "1" Query
    Query "1" -- "0..1" QueryResult
```

This data model allows for:
- Dashboards that contain multiple widgets
- Widgets that display either text or visualizations
- Visualizations that represent query results in different formats
- Queries that can be executed against different data sources
- Query results that are stored for caching and historical purposes

Sources: [tests/models/test_dashboards.py:1-85]()

## Query Runner Subsystem

The Query Runner subsystem is responsible for executing queries against various data sources:

```mermaid
graph TD
    subgraph "Query Runner Architecture"
        BaseQueryRunner["BaseQueryRunner"]
        BaseSQLQueryRunner["BaseSQLQueryRunner"]
        
        PostgreSQLRunner["PostgreSQL"]
        MySQLRunner["MySQL"]
        RedshiftRunner["Redshift"]
        BigQueryRunner["BigQuery"]
        SnowflakeRunner["Snowflake"]
        MongoDBRunner["MongoDB"]
        RisingWaveRunner["RisingWave"]
        OtherRunners["35+ Other Runners..."]
        
        QueryRunnerRegistry["import_query_runners()"]
    end
    
    BaseQueryRunner --> BaseSQLQueryRunner
    
    BaseSQLQueryRunner --> PostgreSQLRunner
    BaseSQLQueryRunner --> MySQLRunner
    BaseSQLQueryRunner --> RedshiftRunner
    BaseSQLQueryRunner --> BigQueryRunner
    BaseSQLQueryRunner --> SnowflakeRunner
    BaseSQLQueryRunner --> RisingWaveRunner
    
    BaseQueryRunner --> MongoDBRunner
    BaseQueryRunner --> OtherRunners
    
    QueryRunnerRegistry --> BaseQueryRunner
```

Key aspects of the Query Runner subsystem:
- Base classes provide common functionality for all query runners
- Specialized runners implement database-specific logic
- Registration system allows for easy extension
- Supports 35+ data sources out of the box
- Custom query runners can be added

Sources: [redash/query_runner/risingwave.py:1-46](), [redash/settings/__init__.py:277-354](), [redash/__init__.py:54-55]()

## Worker System

Redash uses Redis Queue (RQ) for background task processing:

```mermaid
graph LR
    subgraph "Worker System"
        Scheduler["Scheduler"]
        QueryWorker["Query Worker"]
        OperationsWorker["Operations Worker"]
        
        ScheduledQueries["Scheduled Queries"]
        SchemaRefresh["Schema Refresh"]
        AlertEvaluation["Alert Evaluation"]
        EmailDelivery["Email Delivery"]
        CleanupTasks["Cleanup Tasks"]
    end
    
    subgraph "Queues"
        PeriodicQueue["periodic queue"]
        EmailsQueue["emails queue"]
        DefaultQueue["default queue"]
        QueriesQueue["queries queue"]
        SchemasQueue["schemas queue"]
    end
    
    Scheduler --> ScheduledQueries
    Scheduler --> SchemaRefresh
    Scheduler --> AlertEvaluation
    
    ScheduledQueries --> QueriesQueue
    SchemaRefresh --> SchemasQueue
    AlertEvaluation --> DefaultQueue
    EmailDelivery --> EmailsQueue
    CleanupTasks --> PeriodicQueue
    
    QueriesQueue --> QueryWorker
    SchemasQueue --> QueryWorker
    PeriodicQueue --> OperationsWorker
    EmailsQueue --> OperationsWorker
    DefaultQueue --> OperationsWorker
```

The worker system handles:
- Scheduled query execution
- Schema refreshing for data sources
- Alert evaluation and notification
- Email delivery for reports and alerts
- Cleanup tasks for expired queries and results

Sources: [redash/worker.py:1-49](), [redash/settings/__init__.py:43-53]()

## Development and Deployment

Redash is designed for easy development and deployment:

- **Development Setup**: Detailed in the Development Setup section ([1.2](#1.2))
- **Docker Deployment**: The recommended method for deployment, described in Docker Deployment ([6.1](#6.1))
- **Configuration**: Environment variables for customizing behavior, detailed in Configuration Options ([6.2](#6.2))

For contribution guidelines, see the CONTRIBUTING.md file, which covers:
- Reporting bugs
- Suggesting features
- Making pull requests
- Documentation

Sources: [CONTRIBUTING.md:1-102](), [.github/PULL_REQUEST_TEMPLATE.md:1-27](), [.github/ISSUE_TEMPLATE/--anything_else.md:1-18](), [.github/ISSUE_TEMPLATE/---bug_report.md:1-35]()

## Supported Technologies

Redash is built using:

- **Frontend**:
  - React.js for UI components
  - TypeScript for type safety
  - Webpack for building and bundling
  - Ant Design for UI components
  - Less for CSS preprocessing

- **Backend**:
  - Python 3 (moving away from Python 2)
  - Flask web framework
  - SQLAlchemy ORM
  - Redis Queue (RQ) for task processing
  - Various data source connectors

Sources: [package.json:45-157](), [client/.eslintrc.js:1-72](), [client/.babelrc:1-30](), [.pre-commit-config.yaml:1-11]()

## Version History

Redash follows a regular release cycle, with new stable versions released every 3-4 months. The current version is:

- **Version**: 25.04.0-dev

For details on changes in each version, refer to the CHANGELOG.md file.

Sources: [redash/__init__.py:17-17](), [CHANGELOG.md:1-517]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/Dockerfile.cypress](.ci/Dockerfile.cypress)
- [.ci/compose.ci.yaml](.ci/compose.ci.yaml)
- [.ci/compose.cypress.yaml](.ci/compose.cypress.yaml)
- [.ci/docker_build](.ci/docker_build)
- [.ci/pack](.ci/pack)
- [.ci/update_version](.ci/update_version)
- [.dockerignore](.dockerignore)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/periodic-snapshot.yml](.github/workflows/periodic-snapshot.yml)
- [.github/workflows/preview-image.yml](.github/workflows/preview-image.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [bin/docker-entrypoint](bin/docker-entrypoint)
- [client/.babelrc](client/.babelrc)
- [client/.eslintrc.js](client/.eslintrc.js)
- [client/app/assets/less/main.less](client/app/assets/less/main.less)
- [client/app/config/index.js](client/app/config/index.js)
- [client/cypress/cypress.js](client/cypress/cypress.js)
- [compose.yaml](compose.yaml)
- [netlify.toml](netlify.toml)
- [package.json](package.json)
- [redash/__init__.py](redash/__init__.py)
- [redash/settings/__init__.py](redash/settings/__init__.py)
- [redash/worker.py](redash/worker.py)
- [redash/wsgi.py](redash/wsgi.py)
- [tests/models/test_dashboards.py](tests/models/test_dashboards.py)
- [webpack.config.js](webpack.config.js)

</details>



This document provides a comprehensive overview of the Redash system architecture, explaining how its components interact to create a data visualization and collaboration platform. It covers the high-level architecture, key components, data flow, and deployment model. For detailed development setup instructions, see [Development Setup](#1.2).

## High-Level System Architecture

Redash follows a modern web application architecture with a clear separation between frontend and backend components. The system is designed to connect to various data sources, execute queries, process results, and visualize data in dashboards.

```mermaid
flowchart TB
    subgraph "Frontend"
        FEComponents["React Components"]
        FEServices["API Services"]
        Visualizations["Visualization Library"]
    end

    subgraph "Backend"
        APIHandlers["API Handlers"]
        Models["Data Models"]
        QueryRunners["Query Runners"]
        Workers["RQ Workers"]
        AuthSystem["Authentication System"]
    end

    subgraph "Storage"
        Redis["Redis"]
        PostgreSQL["PostgreSQL"]
    end

    subgraph "External"
        DataSources["Data Sources"]
    end

    FEComponents --> FEServices
    FEServices --> APIHandlers
    FEComponents --> Visualizations
    
    APIHandlers --> Models
    APIHandlers --> QueryRunners
    Models --> PostgreSQL
    QueryRunners --> DataSources
    
    Workers --> Models
    Workers --> QueryRunners
    Workers --> Redis
    
    AuthSystem --> Models
    AuthSystem --> Redis
```

Sources: [redash/__init__.py](), [package.json](), [webpack.config.js](), [compose.yaml]()

## Component Details

### 1. Frontend

The frontend is a React-based single-page application. It was completely migrated from AngularJS to React as noted in the changelog.

```mermaid
flowchart TB
    subgraph "Frontend Client"
        App["App Entry Point"]
        Pages["Page Components"]
        Components["UI Components"]
        Services["API Services"]
        VizLib["@redash/viz Library"]
    end

    App --> Pages
    Pages --> Components
    Pages --> Services
    Components --> VizLib
    Services --> BackendAPI["Backend APIs"]
```

Key frontend technologies and structures:
- **React**: Main UI library ([package.json:70]())
- **Webpack**: Build system ([webpack.config.js]())
- **Ant Design**: UI component library ([package.json:50]())
- **Axios**: HTTP client for API calls ([package.json:51]())
- **Visualization Library**: Exported from viz-lib directory ([package.json:48]())

Sources: [package.json](), [webpack.config.js](), [client/app/config/index.js](), [client/.eslintrc.js](), [client/app/assets/less/main.less]()

### 2. Backend

The backend is a Python Flask application that provides API endpoints, handles authentication, executes queries, and manages data.

```mermaid
flowchart TB
    subgraph "Backend Application"
        FlaskApp["Flask App"]
        APIRoutes["API Routes"]
        QueryRunner["Query Runners"]
        ModelLayer["Data Models"]
        BackgroundTasks["Background Tasks"]
    end

    FlaskApp --> APIRoutes
    APIRoutes --> ModelLayer
    APIRoutes --> QueryRunner
    BackgroundTasks --> ModelLayer
    BackgroundTasks --> QueryRunner
    
    QueryRunner --> DataSources["External Data Sources"]
    ModelLayer --> Database["PostgreSQL Database"]
```

Key backend components:
- **Flask**: Web framework for the API endpoints
- **SQLAlchemy**: ORM for database access
- **Redis**: Used for caching, session management, and job queueing
- **Query Runners**: Modules that connect to various data sources (50+ supported databases and APIs)

Sources: [redash/__init__.py](), [redash/settings/__init__.py](), [redash/wsgi.py](), [redash/worker.py]()

### 3. Background Workers

Redash uses Redis Queue (RQ) for background task processing. This replaced Celery in version 9.0.0.

```mermaid
flowchart TB
    subgraph "Worker System"
        RQWorkers["RQ Workers"]
        RQScheduler["RQ Scheduler"]
        JobQueues["Job Queues"]
    end

    subgraph "Job Types"
        QueryExecution["Query Execution"]
        QueryRefresh["Query Refresh"]
        Alerts["Alert Processing"]
        SchemaRefresh["Schema Refresh"]
        Maintenance["Maintenance Tasks"]
    end

    RQWorkers --> JobQueues
    RQScheduler --> JobQueues
    JobQueues --> QueryExecution
    JobQueues --> QueryRefresh
    JobQueues --> Alerts
    JobQueues --> SchemaRefresh
    JobQueues --> Maintenance
    
    QueryExecution --> QueryRunners["Query Runners"]
    QueryRunners --> DataSources["Data Sources"]
```

Worker roles:
- **Query execution**: Running queries against data sources
- **Schema refresh**: Updating data source schema metadata
- **Scheduled queries**: Refreshing cached query results
- **Alerts**: Checking alert conditions and sending notifications
- **Maintenance**: Cleaning up stale data

Sources: [redash/worker.py](), [bin/docker-entrypoint](), [CHANGELOG.md]()

### 4. Data Storage

Redash uses two main data stores:

**PostgreSQL**: Primary database for storing:
- Queries, visualizations, and dashboards
- User accounts and organization data
- Data source configurations
- Query results

**Redis**: Used for:
- Job queuing with RQ
- Caching query results
- Session management
- Rate limiting

Sources: [redash/settings/__init__.py:30-38](), [redash/__init__.py:47-48]()

### 5. Query Runners

Query runners are modular components that enable Redash to connect to various data sources. Each query runner implements a standard interface for executing queries against a specific type of data source.

```mermaid
classDiagram
    class BaseQueryRunner {
        +name: str
        +configuration_schema: dict
        +run_query(query_string, user)
        +test_connection()
        +get_schema()
    }
    
    class BaseSQLQueryRunner {
        +name: str
        +configuration_schema: dict
        +run_query(query_string, user)
        +test_connection()
        +get_schema()
    }
    
    BaseQueryRunner <|-- BaseSQLQueryRunner
    BaseSQLQueryRunner <|-- PostgreSQL
    BaseSQLQueryRunner <|-- MySQL
    BaseSQLQueryRunner <|-- BigQuery
    BaseSQLQueryRunner <|-- ClickHouse
    BaseQueryRunner <|-- MongoDB
    BaseQueryRunner <|-- ElasticSearch
    BaseQueryRunner <|-- JSONQueryRunner
```

Redash supports 50+ data sources, including:
- SQL databases (PostgreSQL, MySQL, SQLite, etc.)
- NoSQL databases (MongoDB, Elasticsearch, etc.)
- Cloud services (Google BigQuery, AWS Athena, etc.)
- APIs and other data sources

Sources: [redash/settings/__init__.py:277-343]()

## Query Execution Flow

The query execution process is central to Redash's functionality:

```mermaid
sequenceDiagram
    participant User
    participant FrontendService as "Frontend Query Service"
    participant APIEndpoint as "Query Results API"
    participant QueryModel as "Query Model"
    participant Worker as "RQ Worker"
    participant QueryRunner as "Query Runner"
    participant DataSource as "Data Source"
    participant Redis
    participant PostgreSQL

    User->>FrontendService: Execute Query
    FrontendService->>APIEndpoint: POST /api/query_results
    APIEndpoint->>QueryModel: Check for cached results
    QueryModel->>PostgreSQL: Look for existing QueryResult
    
    alt Cached Result Available
        PostgreSQL-->>QueryModel: Return cached result
        QueryModel-->>APIEndpoint: Return cached result
        APIEndpoint-->>FrontendService: Return result
        FrontendService-->>User: Display results
    else No Cache or Cache Expired
        QueryModel->>Redis: Enqueue query job
        Redis-->>APIEndpoint: Return job ID
        APIEndpoint-->>FrontendService: Return job ID
        FrontendService->>APIEndpoint: Poll job status
        
        Redis->>Worker: Execute query job
        Worker->>QueryRunner: Run query
        QueryRunner->>DataSource: Execute query
        DataSource-->>QueryRunner: Return results
        QueryRunner-->>Worker: Return formatted results
        Worker->>PostgreSQL: Store QueryResult
        Worker->>Redis: Update job status
        
        APIEndpoint->>Redis: Check job status
        Redis-->>APIEndpoint: Return completed status
        APIEndpoint->>PostgreSQL: Fetch QueryResult
        PostgreSQL-->>APIEndpoint: Return QueryResult
        APIEndpoint-->>FrontendService: Return result
        FrontendService-->>User: Display results
    end
```

Sources: [redash/worker.py](), [redash/settings/__init__.py]()

## Deployment Architecture

Redash is designed to be deployed using Docker containers, with separate services for different components:

```mermaid
flowchart TB
    subgraph "Docker Deployment"
        Server["server (Gunicorn)"]
        Worker["worker (RQ Workers)"]
        Scheduler["scheduler (RQ Scheduler)"]
        PostgresContainer["postgres"]
        RedisContainer["redis"]
    end

    ExternalServices["External Services"]
    Nginx["Nginx/Reverse Proxy"]
    
    Nginx --> Server
    Server --> PostgresContainer
    Server --> RedisContainer
    Worker --> PostgresContainer
    Worker --> RedisContainer
    Worker --> ExternalServices
    Scheduler --> RedisContainer
    Scheduler --> Worker
```

The Docker Compose configuration defines several services:
- **server**: The web server running the Flask application with Gunicorn
- **worker**: RQ workers for background job processing
- **scheduler**: RQ scheduler for scheduled tasks
- **postgres**: PostgreSQL database
- **redis**: Redis for caching and job queuing

Sources: [Dockerfile](), [compose.yaml](), [bin/docker-entrypoint]()

## Environment Configuration

Redash uses environment variables for configuration. Key configuration areas include:

| Category | Environment Variables | Description |
|----------|----------------------|-------------|
| Database | `REDASH_DATABASE_URL` | PostgreSQL connection string |
| Redis | `REDASH_REDIS_URL` | Redis connection string |
| Authentication | `REDASH_COOKIE_SECRET`, `REDASH_SECRET_KEY` | Security keys |
| Mail | `REDASH_MAIL_SERVER`, `REDASH_MAIL_PORT` | Email configuration |
| Feature Flags | `REDASH_FEATURE_*` | Toggle specific features |
| Query Runners | `REDASH_ENABLED_QUERY_RUNNERS` | Enabled data sources |

Sources: [redash/settings/__init__.py](), [.env]()

## Authentication System

Redash supports multiple authentication methods:

```mermaid
flowchart TB
    subgraph "Authentication Methods"
        Password["Password Authentication"]
        Google["Google OAuth"]
        SAML["SAML"]
        LDAP["LDAP"]
        JWT["JWT"]
        RemoteUser["Remote User"]
    end

    User["User"] --> AuthSystem["Authentication System"]
    AuthSystem --> Password
    AuthSystem --> Google
    AuthSystem --> SAML
    AuthSystem --> LDAP
    AuthSystem --> JWT
    AuthSystem --> RemoteUser
    
    AuthSystem --> SessionManagement["Session Management"]
    SessionManagement --> Redis["Redis"]
```

Sources: [redash/settings/__init__.py:55-202]()

## Conclusion

Redash's architecture is designed to be modular, scalable, and extensible. The separation between frontend and backend, the use of background workers for query execution, and the pluggable query runner system allow the platform to connect to various data sources and handle complex data visualization needs.

The Docker-based deployment model makes it easy to deploy and scale Redash in different environments, from development setups to production deployments.

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/Dockerfile.cypress](.ci/Dockerfile.cypress)
- [.ci/compose.ci.yaml](.ci/compose.ci.yaml)
- [.ci/compose.cypress.yaml](.ci/compose.cypress.yaml)
- [.ci/docker_build](.ci/docker_build)
- [.ci/pack](.ci/pack)
- [.ci/update_version](.ci/update_version)
- [.dockerignore](.dockerignore)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/periodic-snapshot.yml](.github/workflows/periodic-snapshot.yml)
- [.github/workflows/preview-image.yml](.github/workflows/preview-image.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [bin/docker-entrypoint](bin/docker-entrypoint)
- [client/.babelrc](client/.babelrc)
- [client/.eslintrc.js](client/.eslintrc.js)
- [client/app/assets/less/main.less](client/app/assets/less/main.less)
- [client/app/config/index.js](client/app/config/index.js)
- [client/cypress/cypress.js](client/cypress/cypress.js)
- [compose.yaml](compose.yaml)
- [manage.py](manage.py)
- [netlify.toml](netlify.toml)
- [package.json](package.json)
- [redash/__init__.py](redash/__init__.py)
- [redash/settings/__init__.py](redash/settings/__init__.py)
- [redash/worker.py](redash/worker.py)
- [redash/wsgi.py](redash/wsgi.py)
- [tests/models/test_dashboards.py](tests/models/test_dashboards.py)
- [webpack.config.js](webpack.config.js)

</details>



This guide provides instructions for setting up a development environment for Redash. It covers prerequisites, configuration, and steps to run the application locally for development purposes.

## Prerequisites

Before getting started, ensure you have the following installed:

- Docker and Docker Compose
- Git
- Node.js (>16.0, <21.0) as specified in [package.json:35-38]()
- Yarn 1.22.10+ (npm is not supported)

## Setting Up the Environment

### 1. Clone the Repository

```bash
git clone https://github.com/getredash/redash.git
cd redash
```

### 2. Configure Environment Variables

Redash requires environment variables for security. Create a `.env` file in the project root:

```
REDASH_COOKIE_SECRET=<random-string>
REDASH_SECRET_KEY=<random-string>
```

You can generate these automatically using:

```bash
make env
```

This command uses `pwgen` to create secure random values as shown in [Makefile:43-44]().

### 3. Docker Environment Setup

Build and start the Docker services:

```bash
make compose_build
make up
```

This will:
1. Build the Docker images
2. Start Redis and PostgreSQL containers
3. Create the database if it doesn't exist
4. Start the Redash server, worker, and scheduler services

## Development Environment Architecture

The development environment consists of several Docker services defined in [compose.yaml]():

### Development Environment Components

```mermaid
graph TD
    subgraph "Docker Compose Services"
        Server["server<br>(redash.wsgi:app)"]
        Scheduler["scheduler<br>(dev_scheduler)"]
        Worker["worker<br>(dev_worker)"]
        Redis[(redis:7-alpine)]
        Postgres[(postgres)]
        Email["email<br>(maildev)"]
    end
    
    subgraph "Host Development"
        WebpackDevServer["webpack-dev-server<br>(localhost:5001)"]
        Browser["Web Browser"]
    end
    
    Browser -->|"HTTP Requests"| WebpackDevServer
    WebpackDevServer -->|"API Proxying<br>/api/*"| Server
    
    Server -->|"redis_connection"| Redis
    Server -->|"SQLALCHEMY_DATABASE_URI"| Postgres
    Scheduler -->|"rq_redis_connection"| Redis
    Worker -->|"rq_redis_connection"| Redis
    Worker -->|"SQLALCHEMY_DATABASE_URI"| Postgres
    Server -->|"MAIL_SERVER"| Email
```

Each service has a specific role:

| Service | Description | Command | Development Mode |
|---------|-------------|---------|------------------|
| server | Flask API server | [bin/docker-entrypoint:116-118]() | dev_server (auto-reload) |
| scheduler | RQ scheduler for periodic jobs | [bin/docker-entrypoint:10-13]() | dev_scheduler (auto-reload) |
| worker | RQ worker for background tasks | [bin/docker-entrypoint:38-42]() | dev_worker (auto-reload) |
| redis | Redis for caching and job queues | - | - |
| postgres | PostgreSQL database | - | - |
| email | MailDev for testing emails | - | - |

Sources: [compose.yaml:22-51](), [bin/docker-entrypoint]()

## Code Organization

The Redash codebase is organized into frontend and backend components:

```mermaid
graph TD
    subgraph "Frontend (client/)"
        AppEntry["client/app/index.js<br>(Application Entry)"]
        Components["client/app/components/<br>(React Components)"]
        Services["client/app/services/<br>(API Clients)"]
        Pages["client/app/pages/<br>(Routes)"]
        Visualizations["viz-lib/<br>(Visualization Library)"]
        WebpackConfig["webpack.config.js"]
    end
    
    subgraph "Backend (redash/)"
        FlaskApp["redash/app.py<br>(create_app)"]
        Models["redash/models/<br>(SQLAlchemy Models)"]
        Handlers["redash/handlers/<br>(API Routes)"]
        QueryRunners["redash/query_runner/<br>(Data Sources)"]
        Worker["redash/worker.py<br>(Job Processing)"]
        Settings["redash/settings/<br>(Configuration)"]
    end
    
    AppEntry --> Components
    AppEntry --> Services
    AppEntry --> Pages
    Components --> Visualizations
    
    Services -->|"HTTP API Requests"| Handlers
    Handlers --> Models
    Handlers --> QueryRunners
    Worker --> QueryRunners
    Worker --> Models
    FlaskApp -->|"Registers"| Handlers
    FlaskApp -->|"Uses"| Settings
```

Sources: [client/app/config/index.js](), [redash/__init__.py](), [redash/worker.py]()

## Development Workflow

### Frontend Development

Start the webpack development server:

```bash
make watch
```

This command runs the following processes from [package.json:7-14]():
1. `watch:viz` - Watches for changes in the visualization library
2. `watch:app` - Watches for changes in the React application
3. `webpack-dev-server` - Serves the frontend assets

The webpack server proxies API requests to the backend as defined in [webpack.config.js:240-279]().

### Backend Development

The backend automatically reloads when Python files change due to the `dev_server`, `dev_worker`, and `dev_scheduler` commands using watchmedo.

To run management commands:

```bash
docker compose run --rm server manage <command>
```

### Development Workflow Diagram

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Docker as Docker Compose
    participant Webpack as webpack-dev-server
    participant Flask as Flask dev_server
    
    Dev->>Docker: make up
    Docker->>Flask: Start server with auto-reload
    Docker->>Docker: Start scheduler and worker
    
    Dev->>Webpack: make watch
    
    Dev->>Dev: Edit frontend code (JS/React)
    Note over Dev,Webpack: Changes detected by webpack
    Webpack->>Browser: Hot reload components
    
    Dev->>Dev: Edit backend code (Python)
    Note over Dev,Flask: Changes detected by watchmedo
    Flask->>Flask: Auto reload server
    
    Browser->>Webpack: Request page
    Webpack->>Browser: Return frontend assets
    Browser->>Flask: API request (/api/*)
    Flask->>Browser: Return API response
```

Sources: [bin/docker-entrypoint:116-118](), [package.json:7-14](), [webpack.config.js:34-35]()

## Running Tests

### Backend Tests

Run backend tests with:

```bash
make backend-unit-tests
```

This creates a test database and runs pytest against the backend code.

### Frontend Tests

Run frontend unit tests with:

```bash
make frontend-unit-tests
```

This runs Jest tests for the React application as configured in [package.json:159-175]().

### End-to-End Tests

Run Cypress tests:

```bash
yarn cypress open
```

The Cypress configuration is defined in [client/cypress/cypress.js]().

## Common Development Tasks

### Database Management

Create/reset the database:

```bash
docker compose run --rm server create_db
```

Access PostgreSQL directly:

```bash
docker compose exec postgres psql -U postgres
```

### Shell Access

Get a bash shell in the server container:

```bash
make bash
```

### Redis CLI

Access Redis:

```bash
make redis-cli
```

### Viewing Logs

View logs from services:

```bash
docker compose logs -f server
docker compose logs -f worker
docker compose logs -f scheduler
```

## Troubleshooting

### Common Issues

1. **Port conflicts**: If ports 5001, 5432 (PostgreSQL), or 6379 (Redis) are already in use, stop conflicting services or modify port mappings in `compose.yaml`.

2. **Frontend build errors**: Ensure you have the correct Node.js version and dependencies:

   ```bash
   npm install --global --force yarn@1.22.22
   yarn --frozen-lockfile --network-concurrency 1
   ```

3. **Database connection issues**: Verify the PostgreSQL container is running:

   ```bash
   docker compose ps postgres
   ```

4. **Changes not reflecting**: If code changes aren't being detected, restart the relevant service:

   ```bash
   docker compose restart server
   ```

## Related Documentation

- For overall architecture information, see [Architecture Overview](#1.1)
- For data models documentation, see [Data Model](#2)
- For query runner details, see [Query Runner System](#3)

Sources: [Makefile](), [compose.yaml](), [bin/docker-entrypoint](), [package.json](), [webpack.config.js]()

---

# Page: Data Model

# Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/app/pages/alert/components/Criteria.jsx](client/app/pages/alert/components/Criteria.jsx)
- [client/app/pages/alert/components/Criteria.less](client/app/pages/alert/components/Criteria.less)
- [client/app/pages/alert/components/NotificationTemplate.jsx](client/app/pages/alert/components/NotificationTemplate.jsx)
- [migrations/versions/7205816877ec_change_type_of_json_fields_from_varchar_.py](migrations/versions/7205816877ec_change_type_of_json_fields_from_varchar_.py)
- [migrations/versions/98af61feea92_add_encrypted_options_to_data_sources.py](migrations/versions/98af61feea92_add_encrypted_options_to_data_sources.py)
- [migrations/versions/d7d747033183_encrypt_alert_destinations.py](migrations/versions/d7d747033183_encrypt_alert_destinations.py)
- [migrations/versions/fd4fc850d7ea_.py](migrations/versions/fd4fc850d7ea_.py)
- [redash/models/__init__.py](redash/models/__init__.py)
- [redash/models/types.py](redash/models/types.py)
- [redash/templates/emails/alert.html](redash/templates/emails/alert.html)
- [tests/__init__.py](tests/__init__.py)
- [tests/factories.py](tests/factories.py)
- [tests/models/test_alerts.py](tests/models/test_alerts.py)
- [tests/models/test_queries.py](tests/models/test_queries.py)
- [tests/test_models.py](tests/test_models.py)

</details>



This document provides a comprehensive overview of the core data models that form the backbone of Redash. It covers the primary entities such as data sources, queries, query results, visualizations, dashboards, widgets, and alerts, along with their relationships and key methods. For information about how these models are used to execute queries against data sources, see the [Query Runner System](#3) page.

## Core Data Model Overview

The Redash data model consists of several interconnected entities that enable the core functionalities of the system: data source management, query execution, visualization, dashboarding, and alerting.

### Entity Relationship Diagram

```mermaid
classDiagram
    class Organization {
        +id: primary_key
        +name: string
        +slug: string
        +settings: jsonb
    }
    
    class User {
        +id: primary_key
        +name: string
        +email: string
        +password_hash: string
        +group_ids: array
        +org_id: foreign_key
    }
    
    class Group {
        +id: primary_key
        +name: string
        +permissions: array
        +org_id: foreign_key
    }
    
    class DataSource {
        +id: primary_key
        +name: string
        +type: string
        +encrypted_options: config
        +queue_name: string
        +scheduled_queue_name: string
        +org_id: foreign_key
        +get_schema()
        +pause()
        +resume()
    }
    
    class DataSourceGroup {
        +id: primary_key
        +data_source_id: foreign_key
        +group_id: foreign_key
        +view_only: boolean
    }
    
    class Query {
        +id: primary_key
        +name: string
        +description: string
        +query_text: text
        +query_hash: string
        +api_key: string
        +user_id: foreign_key
        +is_archived: boolean
        +is_draft: boolean
        +schedule: jsonb
        +options: jsonb
        +data_source_id: foreign_key
        +latest_query_data_id: foreign_key
        +archive()
        +fork()
    }
    
    class QueryResult {
        +id: primary_key
        +org_id: foreign_key
        +data_source_id: foreign_key
        +query_hash: string
        +query_text: text
        +data: jsontext
        +runtime: double
        +retrieved_at: datetime
    }
    
    class Visualization {
        +id: primary_key
        +type: string
        +name: string
        +description: string
        +options: jsonb
        +query_id: foreign_key
    }
    
    class Widget {
        +id: primary_key
        +dashboard_id: foreign_key
        +visualization_id: foreign_key
        +text: text
        +width: integer
        +options: jsonb
        +type: string
    }
    
    class Dashboard {
        +id: primary_key
        +name: string
        +slug: string
        +layout: jsonb
        +user_id: foreign_key
        +is_archived: boolean
        +is_draft: boolean
        +tags: array
    }
    
    class Alert {
        +id: primary_key
        +name: string
        +query_id: foreign_key
        +user_id: foreign_key
        +options: jsonb
        +state: string
        +last_triggered_at: datetime
        +rearm: integer
        +evaluate()
    }
    
    Organization "1" --> "*" User : contains
    Organization "1" --> "*" Group : contains
    Organization "1" --> "*" DataSource : contains
    User "1" --> "*" Query : creates
    User "1" --> "*" Dashboard : creates
    User "1" --> "*" Alert : creates
    Group "*" --> "*" DataSource : through
    DataSourceGroup --> Group : belongs_to
    DataSourceGroup --> DataSource : belongs_to
    DataSource "1" --> "*" Query : used_by
    DataSource "1" --> "*" QueryResult : produces
    Query "1" --> "*" Visualization : has
    Query "1" --> "0..1" QueryResult : latest_result
    Query "1" --> "*" Alert : monitored_by
    Visualization "1" --> "*" Widget : displayed_as
    Dashboard "1" --> "*" Widget : contains
```

Sources: [redash/models/__init__.py:110-1041]()

## Query Execution Flow

When a user executes a query, the system follows a specific flow through the data model to check for cached results or generate new ones:

```mermaid
sequenceDiagram
    participant User
    participant Query
    participant QueryResult
    participant DataSource
    participant QueryRunner
    
    User->>Query: Execute Query
    Query->>QueryResult: Check for cached result by query_hash
    
    alt Cached result exists and is not expired
        QueryResult-->>Query: Return cached result
        Query-->>User: Display result to user
    else No valid cached result
        Query->>DataSource: Get query runner
        DataSource->>QueryRunner: Create appropriate runner
        QueryRunner->>DataSource: Connect and execute query
        DataSource-->>QueryRunner: Return raw data
        QueryRunner->>QueryResult: Process and store result
        QueryResult->>Query: Update latest_query_data_id
        Query-->>User: Display result to user
    end
```

Sources: [redash/models/__init__.py:349-366](), [redash/models/__init__.py:368-382]()

## Detailed Model Information

### Organization

The top-level entity that represents a tenant in the multi-tenant system. Each organization has its own users, groups, data sources, and other resources.

### User and Group Models

Users belong to an organization and can be members of multiple groups which determine their access to data sources. Groups control permissions for accessing data sources and executing queries.

### DataSource

The DataSource model represents a connection to an external data source from which users can query data.

```
class DataSource(BelongsToOrgMixin, db.Model):
    id = primary_key("DataSource")
    org_id = Column(key_type("Organization"), db.ForeignKey("organizations.id"))
    org = db.relationship(Organization, backref="data_sources")
    name = Column(db.String(255))
    type = Column(db.String(255))
    options = Column("encrypted_options", ConfigurationContainer.as_mutable(
                    EncryptedConfiguration(...)))
    queue_name = Column(db.String(255), default="queries")
    scheduled_queue_name = Column(db.String(255), default="scheduled_queries")
```

Key methods:
- `get_schema()`: Retrieves and caches the schema information from the data source
- `pause(reason)`: Temporarily disables the data source
- `resume()`: Re-enables a paused data source
- `query_runner`: Property that returns the appropriate query runner for this data source

Sources: [redash/models/__init__.py:110-287]()

### DataSourceGroup

Links data sources to groups, controlling which groups have access to which data sources.

```
class DataSourceGroup(db.Model):
    id = primary_key("DataSourceGroup")
    data_source_id = Column(key_type("DataSource"), db.ForeignKey("data_sources.id"))
    data_source = db.relationship(DataSource, back_populates="data_source_groups")
    group_id = Column(key_type("Group"), db.ForeignKey("groups.id"))
    group = db.relationship(Group, back_populates="data_sources")
    view_only = Column(db.Boolean, default=False)
```

Sources: [redash/models/__init__.py:296-307]()

### QueryResult

Stores the results of executed queries, including the data, runtime, and retrieval time.

```
class QueryResult(db.Model, BelongsToOrgMixin):
    id = primary_key("QueryResult")
    org_id = Column(key_type("Organization"), db.ForeignKey("organizations.id"))
    org = db.relationship(Organization)
    data_source_id = Column(key_type("DataSource"), db.ForeignKey("data_sources.id"))
    data_source = db.relationship(DataSource, backref=backref("query_results"))
    query_hash = Column(db.String(32), index=True)
    query_text = Column("query", db.Text)
    data = Column(JSONText, nullable=True)
    runtime = Column(DOUBLE_PRECISION)
    retrieved_at = Column(db.DateTime(True))
```

Key methods:
- `get_latest(data_source, query, max_age)`: Retrieves the latest QueryResult for a query and data source
- `store_result(org, data_source, query_hash, query, data, run_time, retrieved_at)`: Stores a new query result

Sources: [redash/models/__init__.py:310-386](), [redash/models/types.py:32-45]()

### Query

Represents a query to be executed against a data source. Queries have a text representation, a hash for caching purposes, and can be scheduled for regular execution.

```
class Query(ChangeTrackingMixin, TimestampMixin, BelongsToOrgMixin, db.Model):
    id = primary_key("Query")
    version = Column(db.Integer, default=1)
    org_id = Column(key_type("Organization"), db.ForeignKey("organizations.id"))
    org = db.relationship(Organization, backref="queries")
    data_source_id = Column(key_type("DataSource"), db.ForeignKey("data_sources.id"), nullable=True)
    data_source = db.relationship(DataSource, backref="queries")
    latest_query_data_id = Column(key_type("QueryResult"), db.ForeignKey("query_results.id"), nullable=True)
    latest_query_data = db.relationship(QueryResult)
    name = Column(db.String(255))
    description = Column(db.String(4096), nullable=True)
    query_text = Column("query", db.Text)
    query_hash = Column(db.String(32))
    api_key = Column(db.String(40), default=lambda: generate_token(40))
    user_id = Column(key_type("User"), db.ForeignKey("users.id"))
    user = db.relationship(User, foreign_keys=[user_id])
    last_modified_by_id = Column(key_type("User"), db.ForeignKey("users.id"), nullable=True)
    last_modified_by = db.relationship(User, backref="modified_queries", foreign_keys=[last_modified_by_id])
    is_archived = Column(db.Boolean, default=False, index=True)
    is_draft = Column(db.Boolean, default=True, index=True)
    schedule = Column(MutableDict.as_mutable(JSONB), nullable=True)
    schedule_failures = Column(db.Integer, default=0)
    visualizations = db.relationship("Visualization", cascade="all, delete-orphan")
    options = Column(MutableDict.as_mutable(JSONB), default={})
    tags = Column("tags", MutableList.as_mutable(ARRAY(db.Unicode)), nullable=True)
```

Key methods:
- `archive(user)`: Archives a query, making it unavailable for normal use
- `fork(user)`: Creates a copy of a query for a user
- `update_latest_result(query_result)`: Updates queries with the latest query result
- `all_queries(group_ids, user_id, include_drafts, include_archived)`: Retrieves queries accessible by specific groups
- `outdated_queries()`: Finds queries that need to be refreshed according to their schedule

Sources: [redash/models/__init__.py:445-810](), [tests/test_models.py:138-327]()

## Query Scheduling System

Redash supports scheduling queries to run at regular intervals. This is implemented through the `schedule` attribute on the Query model and a background worker that executes these scheduled queries.

```mermaid
classDiagram
    class Query {
        +schedule: jsonb
        +interval: int
        +schedule_failures: int
    }
    
    class ScheduledQueriesExecutions {
        +KEY_NAME: string
        +executions: dict
        +refresh()
        +update(query_id)
        +get(query_id)
    }
    
    Query -- ScheduledQueriesExecutions : tracked_by
```

The `schedule` attribute on Query can contain:
- `interval`: Time in seconds between executions
- `time`: Specific time of day to run (HH:MM format)
- `day_of_week`: Specific day of the week to run
- `until`: Date until which to run the schedule
- `disabled`: Flag to disable the schedule

The `should_schedule_next` function determines if a query is due for execution based on its schedule and last execution time.

Sources: [redash/models/__init__.py:87-107](), [redash/models/__init__.py:389-426](), [tests/test_models.py:29-135]()

## Alert System

The alert system monitors query results and triggers notifications when specified conditions are met:

```mermaid
classDiagram
    class Alert {
        +UNKNOWN_STATE: string
        +OK_STATE: string
        +TRIGGERED_STATE: string
        +TEST_STATE: string
        +id: primary_key
        +name: string
        +query_id: foreign_key
        +user_id: foreign_key
        +options: jsonb
        +state: string
        +last_triggered_at: datetime
        +rearm: integer
        +evaluate()
        +render_template(template)
    }
    
    class Query {
        +id: primary_key
        +latest_query_data: QueryResult
    }
    
    class AlertSubscription {
        +id: primary_key
        +user_id: foreign_key
        +alert_id: foreign_key
        +destination_id: foreign_key
    }
    
    Alert "1" --> "1" Query : monitors
    Alert "1" --> "*" AlertSubscription : has
```

The alert evaluation process:
1. The `evaluate` method of Alert retrieves the latest query result from the associated query
2. It extracts the value from the specified column in the query result
3. It applies the comparison operator (defined in `options["op"]`) to check if the value meets the condition
4. If the condition is met, the alert state is set to `TRIGGERED_STATE`
5. Notifications are sent to subscribers based on the alert state

The alert options include:
- `column`: Which column to check from the query result
- `op`: Comparison operator (">", ">=", "<", "<=", "==", "!=")
- `value`: Threshold value for comparison
- `selector`: Which value to use ("first", "min", "max")

Sources: [redash/models/__init__.py:892-1041](), [tests/models/test_alerts.py:8-215](), [client/app/pages/alert/components/Criteria.jsx:1-211]()

## Table Schema Migrations

Redash's data model has evolved over time, with several notable migrations including:
- Converting text fields to JSON/JSONB types for better query capabilities
- Adding encrypted options to data sources for security
- Encrypting alert destinations for sensitive notification configurations

Sources: [migrations/versions/7205816877ec_change_type_of_json_fields_from_varchar_.py:1-135](), [migrations/versions/98af61feea92_add_encrypted_options_to_data_sources.py:1-65](), [migrations/versions/d7d747033183_encrypt_alert_destinations.py:1-65]()

## Dashboard and Visualization System

```mermaid
classDiagram
    class Dashboard {
        +id: primary_key
        +name: string
        +slug: string
        +layout: jsonb
        +user_id: foreign_key
        +is_archived: boolean
        +is_draft: boolean
        +tags: array
    }
    
    class Widget {
        +id: primary_key
        +dashboard_id: foreign_key
        +visualization_id: foreign_key
        +text: text
        +width: integer
        +options: jsonb
        +type: string
    }
    
    class Visualization {
        +id: primary_key
        +type: string
        +name: string
        +description: string
        +options: jsonb
        +query_id: foreign_key
    }
    
    class Query {
        +id: primary_key
        +latest_query_data: QueryResult
    }
    
    Dashboard "1" --> "*" Widget : contains
    Widget "1" --> "0..1" Visualization : displays
    Visualization "1" --> "1" Query : based_on
    Query "1" --> "0..1" QueryResult : uses
```

Dashboards are collections of widgets arranged in a layout. Widgets can either display visualizations of query results or static text. Visualizations transform the raw data from a query result into charts, tables, or other visual representations.

Sources: [tests/test_models.py:581-683](), [tests/models/test_queries.py:362-459]()

## Favorite and Tagging System

Redash also includes a generic favorite system for users to mark queries, dashboards, and other objects as favorites:

```mermaid
classDiagram
    class Favorite {
        +id: primary_key
        +object_type: string
        +object_id: primary_key
        +user_id: foreign_key
        +org_id: foreign_key
        +is_favorite(user, object)
        +are_favorites(user, objects)
    }
    
    Favorite "*" --> "1" User : belongs_to
```

Additionally, Queries and Dashboards support a tagging system through the `tags` attribute, which stores an array of string tags.

Sources: [redash/models/__init__.py:856-888](), [tests/models/test_queries.py:20-33]()

---

# Page: Query and Query Results

# Query and Query Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/app/components/dashboards/dashboard-widget/VisualizationWidget.jsx](client/app/components/dashboards/dashboard-widget/VisualizationWidget.jsx)
- [client/app/pages/queries/QuerySource.jsx](client/app/pages/queries/QuerySource.jsx)
- [client/app/pages/queries/QueryView.jsx](client/app/pages/queries/QueryView.jsx)
- [client/app/pages/queries/components/QueryExecutionStatus.jsx](client/app/pages/queries/components/QueryExecutionStatus.jsx)
- [client/app/services/query-result.js](client/app/services/query-result.js)
- [migrations/versions/71477dadd6ef_favorites_unique_constraint.py](migrations/versions/71477dadd6ef_favorites_unique_constraint.py)
- [redash/handlers/api.py](redash/handlers/api.py)
- [redash/handlers/dashboards.py](redash/handlers/dashboards.py)
- [redash/handlers/favorites.py](redash/handlers/favorites.py)
- [redash/handlers/queries.py](redash/handlers/queries.py)
- [redash/handlers/query_results.py](redash/handlers/query_results.py)
- [redash/handlers/users.py](redash/handlers/users.py)
- [redash/models/users.py](redash/models/users.py)
- [redash/serializers/__init__.py](redash/serializers/__init__.py)
- [redash/tasks/queries/__init__.py](redash/tasks/queries/__init__.py)
- [redash/tasks/queries/execution.py](redash/tasks/queries/execution.py)
- [redash/tasks/queries/maintenance.py](redash/tasks/queries/maintenance.py)
- [redash/tasks/worker.py](redash/tasks/worker.py)
- [redash/utils/sentry.py](redash/utils/sentry.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/factories.py](tests/factories.py)
- [tests/handlers/test_dashboards.py](tests/handlers/test_dashboards.py)
- [tests/handlers/test_favorites.py](tests/handlers/test_favorites.py)
- [tests/handlers/test_queries.py](tests/handlers/test_queries.py)
- [tests/handlers/test_query_results.py](tests/handlers/test_query_results.py)
- [tests/handlers/test_users.py](tests/handlers/test_users.py)
- [tests/models/test_users.py](tests/models/test_users.py)
- [tests/tasks/test_queries.py](tests/tasks/test_queries.py)
- [tests/tasks/test_refresh_queries.py](tests/tasks/test_refresh_queries.py)
- [tests/tasks/test_refresh_schemas.py](tests/tasks/test_refresh_schemas.py)
- [tests/test_models.py](tests/test_models.py)

</details>



This document explains the core functionality of queries and query results in Redash, which together form the foundation of Redash's data querying capabilities. This page covers how queries are structured, executed, cached, and retrieved, as well as the API endpoints and frontend components that interact with them.

For information about writing queries in specific data sources, see [Query Runner System](#3).

## Models and Relationships

Queries and query results are represented by two primary data models:

### Query Model

The `Query` model represents a saved query that can be executed against a data source. It contains:

| Property | Description |
|----------|-------------|
| `id` | Unique identifier |
| `name` | User-assigned name |
| `description` | Optional user-provided description |
| `query_text` | The actual query content (SQL, etc.) |
| `query_hash` | Hash of the query text for caching purposes |
| `data_source_id` | The data source this query runs against |
| `user_id` | User who created the query |
| `latest_query_data_id` | Reference to the most recent query result |
| `schedule` | Optional scheduling information |
| `is_draft` | Whether the query is in draft mode |
| `is_archived` | Whether the query is archived (soft-deleted) |
| `options` | JSON field containing additional options |
| `tags` | Tags for organization |
| `version` | Version for optimistic concurrency control |

### QueryResult Model

The `QueryResult` model stores the output of query execution:

| Property | Description |
|----------|-------------|
| `id` | Unique identifier |
| `org_id` | Organization ID |
| `data_source_id` | Data source used for execution |
| `query_hash` | Hash of the executed query |
| `query_text` | Text of the executed query |
| `data` | The actual result data (JSON format) |
| `runtime` | Execution time in seconds |
| `retrieved_at` | Timestamp of retrieval |

Sources: [tests/test_models.py:385-394](redash/models/users.py), [tests/factories.py:123-132](tests/factories.py)

## Query Execution Flow

When a query is executed in Redash, it follows this flow:

```mermaid
sequenceDiagram
    participant User as "User"
    participant API as "Query Result API"
    participant Cache as "Query Result Cache"
    participant Queue as "Redis Job Queue"
    participant Worker as "RQ Worker"
    participant DS as "Data Source"
    participant DB as "PostgreSQL DB"
    
    User->>API: Execute Query
    API->>API: Generate query_hash
    API->>Cache: Check for cached results
    
    alt Cached result exists and is fresh
        Cache-->>API: Return cached result
        API-->>User: Display results
    else No cache or expired
        API->>Queue: Enqueue query job
        Queue-->>API: Return job ID
        API-->>User: Return job ID for polling
        
        Queue->>Worker: Worker picks up job
        Worker->>DS: Execute query
        DS-->>Worker: Return raw results
        Worker->>DB: Store results as QueryResult
        Worker->>Queue: Update job status
        
        User->>API: Poll job status
        API->>Queue: Check status
        Queue-->>API: Return status (completed)
        API->>DB: Fetch QueryResult
        DB-->>API: Return result data
        API-->>User: Display results
    end
```

Sources: [redash/handlers/query_results.py:59-113](redash/handlers/query_results.py), [redash/tasks/queries/execution.py:32-123](redash/tasks/queries/execution.py)

### Key Components:

1. **Query Hash Generation**: Each query has a hash based on its text and parameters, used for caching.
2. **Caching**: Results are cached to avoid redundant executions.
3. **Job Queue**: Asynchronous execution via Redis and RQ.
4. **Worker Process**: Executes queries and stores results.
5. **Status Polling**: Frontend polls for job completion.

## Result Caching

Query results are cached to improve performance and reduce load on data sources:

```mermaid
flowchart TD
    A["Execute Query"] --> B{"Check Cache"}
    B -->|"max_age > 0 and\ncache exists"| C["Return Cached Result"]
    B -->|"max_age = 0 or\nno cache"| D["Execute Query"]
    D --> E["Store Result in DB"]
    E --> F["Return Fresh Result"]
    
    subgraph "Cache Check Logic"
        G["models.QueryResult.get_latest(
            data_source, 
            query_text, 
            max_age
        )"]
    end
```

The caching mechanism works as follows:

1. When a query execution is requested, Redash checks for existing results using the query hash
2. If a result exists and is newer than `max_age`, it's returned immediately
3. Setting `max_age=0` forces a fresh execution, bypassing the cache
4. Results are stored in the database and associated with the query hash

Sources: [redash/handlers/query_results.py:81-84](redash/handlers/query_results.py), [redash/tasks/queries/execution.py:243-251](redash/tasks/queries/execution.py)

## Query Result Formats

Query results can be retrieved in multiple formats:

| Format | Content Type | Description |
|--------|-------------|-------------|
| JSON | `application/json` | Default format for API responses |
| CSV | `text/csv` | Comma-separated values for spreadsheet applications |
| TSV | `text/tab-separated-values` | Tab-separated values |
| Excel | `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet` | Excel spreadsheet format |

Sources: [redash/handlers/query_results.py:378-396](redash/handlers/query_results.py)

## API Endpoints

### Query Results API

```mermaid
classDiagram
    class QueryResultListResource {
        +post() Execute new query
    }
    
    class QueryResultResource {
        +get() Get result by ID
        +post() Execute saved query
    }
    
    class JobResource {
        +get() Check job status
        +delete() Cancel job
    }
    
    class QueryResultDropdownResource {
        +get() Get dropdown values
    }
    
    QueryResultListResource -- QueryResultResource
    QueryResultResource -- JobResource
```

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/query_results` | POST | Execute a new query or get cached results |
| `/api/query_results/<id>` | GET | Get result by ID |
| `/api/query_results/<id>.<filetype>` | GET | Download result in specified format |
| `/api/queries/<id>/results` | POST | Execute a saved query |
| `/api/queries/<id>/results.<filetype>` | GET | Download saved query results |
| `/api/jobs/<job_id>` | GET | Check status of running query job |
| `/api/jobs/<job_id>` | DELETE | Cancel a running query job |

Sources: [redash/handlers/query_results.py:143-213](redash/handlers/query_results.py), [redash/handlers/query_results.py:217-396](redash/handlers/query_results.py), [redash/handlers/api.py:228-247](redash/handlers/api.py)

## Execution States

A query execution can be in one of these states:

| Status | Description |
|--------|-------------|
| `waiting` | Job is in queue waiting to be processed |
| `processing` | Query is being executed |
| `done` | Execution completed successfully |
| `failed` | Execution failed with an error |
| `loading-result` | Fetching results from database |

Sources: [client/app/services/query-result.js:52-58](client/app/services/query-result.js)

## Error Handling

Redash handles various error scenarios during query execution:

```mermaid
flowchart TD
    A["Execute Query"] --> B{"Check Permissions"}
    B -->|"No access"| C["Error: No permission"]
    B -->|"Has access"| D{"Check Data Source"}
    
    D -->|"Not selected"| E["Error: Select data source"]
    D -->|"Not available"| F["Error: Data source not available"]
    D -->|"Paused"| G["Error: Data source is paused"]
    D -->|"Available"| H{"Check Parameters"}
    
    H -->|"Missing params"| I["Error: Missing parameters"]
    H -->|"Parameters OK"| J{"Safety Check"}
    
    J -->|"Unsafe on view-only"| K["Error: Unsafe parameters"]
    J -->|"Safe"| L["Execute Query"]
    
    L -->|"Timeout"| M["Error: Query timeout"]
    L -->|"Execution error"| N["Error: Execution failed"]
    L -->|"Success"| O["Return Results"]
```

Common error messages include:

1. **Permission errors**: When the user lacks access to the data source
2. **Data source errors**: When the data source is unavailable or paused
3. **Parameter errors**: When required parameters are missing
4. **Safety errors**: When unsafe parameters are used with view-only access
5. **Execution errors**: When the query fails during execution
6. **Timeout errors**: When the query takes too long to execute

Sources: [redash/handlers/query_results.py:44-56](redash/handlers/query_results.py), [redash/handlers/query_results.py:68-79](redash/handlers/query_results.py)

## Frontend Components

The query execution UI consists of these main components:

```mermaid
flowchart TD
    A["Query Page"] --> B["Query Editor"]
    A --> C["Parameter Controls"]
    A --> D["Execution Button"]
    A --> E["Status Indicator"]
    A --> F["Results Table"]
    F --> G["Visualization Options"]
    F --> H["Export Options"]
    
    subgraph "Query State"
        I["QueryExecutionStatus"]
        J["QueryExecutionMetadata"]
    end
    
    subgraph "Results Display"
        K["QueryVisualizationTabs"]
        L["VisualizationRenderer"]
    end
    
    E --> I
    F --> K
    K --> L
```

Key UI components:

1. **Query Editor**: Code editor for writing and editing queries
2. **Parameter Interface**: UI for configuring query parameters
3. **Execution Controls**: Buttons for running queries and managing results
4. **Status Indicator**: Shows current execution state and errors
5. **Results Table**: Displays tabular query results
6. **Visualization Options**: Tools for creating charts and visualizations
7. **Export Options**: Buttons for downloading results in various formats

Sources: [client/app/pages/queries/QuerySource.jsx:46-102](client/app/pages/queries/QuerySource.jsx), [client/app/services/query-result.js:120-248](client/app/services/query-result.js)

## Scheduled Queries

Queries can be scheduled to run automatically:

1. The `schedule` property on the Query model contains scheduling information
2. Background workers check for outdated scheduled queries
3. When a scheduled query is due, it's executed and results are stored
4. Cached results are then available for dashboards and visualizations

Scheduled query failures are tracked and after consecutive failures, the scheduling is automatically backed off.

Sources: [tests/test_models.py:138-192](tests/test_models.py), [redash/tasks/queries/maintenance.py:32-94](redash/tasks/queries/maintenance.py)

## Query Parameters

Queries can include parameters that are filled in at execution time:

1. Parameters in query text are defined with double curly braces: `{{parameter_name}}`
2. When executing a query, parameter values are provided
3. The `ParameterizedQuery` class handles parameter substitution
4. Parameters are checked for safety to prevent SQL injection

Sources: [redash/handlers/query_results.py:169-179](redash/handlers/query_results.py), [redash/tasks/queries/maintenance.py:54-71](redash/tasks/queries/maintenance.py)

## Query Result Data Processing

When results are returned from a data source:

1. Column types are detected based on value types
2. Dates and timestamps are converted to moment.js objects
3. JSON objects are stringified for display
4. Results are formatted for visualization

Sources: [client/app/services/query-result.js:144-185](client/app/services/query-result.js)

## Code Architecture

The query execution system is divided into the following components:

1. **API Handlers**: Process HTTP requests and trigger query execution
2. **Query Models**: Data structures for queries and results
3. **Execution Tasks**: Background workers that execute queries
4. **Frontend Services**: JavaScript services that interact with the API
5. **UI Components**: React components for displaying queries and results

This architecture allows for a clean separation of concerns while providing a responsive user experience with asynchronous query execution.

Sources: [redash/handlers/query_results.py](redash/handlers/query_results.py), [redash/tasks/queries/execution.py](redash/tasks/queries/execution.py), [client/app/services/query-result.js](client/app/services/query-result.js)

---

# Page: Dashboards and Widgets

# Dashboards and Widgets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/app/config/dashboard-grid-options.js](client/app/config/dashboard-grid-options.js)
- [client/app/services/dashboard.js](client/app/services/dashboard.js)
- [client/app/services/widget.js](client/app/services/widget.js)
- [client/cypress/integration/embed/share_embed_spec.js](client/cypress/integration/embed/share_embed_spec.js)
- [redash/handlers/widgets.py](redash/handlers/widgets.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/factories.py](tests/factories.py)
- [tests/handlers/test_widgets.py](tests/handlers/test_widgets.py)
- [tests/test_models.py](tests/test_models.py)

</details>



This document explains the Dashboard and Widget models in Redash, including their relationships, properties, and how they organize visualizations. For information about query execution and results, see [Query and Query Results](#2.1), and for details on the visualization system itself, see [Visualization System](#5.3).

## Overview

Dashboards are collections of widgets arranged in a grid layout. Widgets can display visualizations of query results or static text. The dashboard system allows users to organize and share multiple visualizations in one view, with optional parameters that can be controlled at either the dashboard or widget level.

```mermaid
classDiagram
    class Dashboard {
        +id: number
        +name: string
        +slug: string
        +layout: object
        +widgets: Widget[]
        +user_id: number
        +is_archived: boolean
        +is_draft: boolean
        +tags: string[]
        +addWidget()
        +getParametersDefs()
        +getUrl()
    }
    
    class Widget {
        +id: number
        +dashboard_id: number
        +visualization_id: number
        +text: string
        +width: number
        +options: object
        +type: enum
        +getQuery()
        +getQueryResult()
        +load()
        +delete()
        +getParametersDefs()
    }
    
    class Visualization {
        +id: number
        +type: string
        +name: string
        +description: string
        +options: object
        +query_id: number
    }
    
    class Query {
        +id: number
        +name: string
        +query_text: string
        +data_source_id: number
        +getQueryResult()
        +getParameters()
    }
    
    Dashboard "1" *-- "many" Widget
    Widget "1" o-- "0..1" Visualization
    Visualization "1" -- "1" Query
```

Sources: 
- [tests/factories.py:70-76]()
- [tests/factories.py:143-149]()
- [client/app/services/dashboard.js:126-133]()
- [client/app/services/widget.js:95-97]()

## Dashboard Model

The Dashboard model is the container for widgets and manages the layout and organization of visualizations. Dashboards have:

- Unique identifiers (ID and slug)
- Display name
- Layout information for widgets
- Association with a user (creator/owner)
- Status flags (draft, archived)
- Optional tags

Dashboards can be public (shared via URL) or private, and can be set as favorites. They can also be draft dashboards that are only visible to their creators.

Sources:
- [tests/test_models.py:13-26]()
- [tests/factories.py:70-76]()
- [tests/test_models.py:608-672]()

## Widget Model

Widgets are the building blocks of dashboards. Each widget represents a discrete piece of content, which can be either:

1. A visualization of query results
2. A text box with static content

The Widget model has these key attributes:

- Dashboard association
- Optional visualization association
- Text content (for text widgets)
- Width and position settings
- Display options

```mermaid
flowchart TB
    subgraph "Widget Types"
        VW["Visualization Widget"]
        TW["Text Widget"]
        RW["Restricted Widget"]
    end

    subgraph "Widget Components"
        Options["Options Object"]
        Position["Position Settings"]
        Parameters["Parameters"]
    end

    VW -->|"contains"| Options
    VW -->|"contains"| Position
    VW -->|"contains"| Parameters
    TW -->|"contains"| Options
    TW -->|"contains"| Position
    
    VW -->|"queries"| QueryObj["Query"]
    QueryObj -->|"executes on"| DataSource["Data Source"]
    QueryObj -->|"produces"| QueryResult["Query Result"]
    QueryResult -->|"visualized by"| VIS["Visualization"]
    VIS -->|"rendered in"| VW

    TW -->|"displays"| StaticText["Static Text"]
```

Sources:
- [client/app/services/widget.js:25-29]()
- [client/app/services/widget.js:95-124]()
- [client/app/services/widget.js:125-143]()
- [redash/handlers/widgets.py:14-81]()

## Widget Types

Redash supports three types of widgets, defined in the `WidgetTypeEnum`:

1. **Visualization Widgets**: Display query results through various visualization types (charts, tables, etc.)
2. **Text Widgets**: Display static text, useful for adding context, explanations, or headers
3. **Restricted Widgets**: Widgets for which the user doesn't have access to the underlying data source

The widget type is determined by its attributes:
```javascript
get type() {
  if (this.visualization) {
    return WidgetTypeEnum.VISUALIZATION;
  } else if (this.restricted) {
    return WidgetTypeEnum.RESTRICTED;
  }
  return WidgetTypeEnum.TEXTBOX;
}
```

Sources:
- [client/app/services/widget.js:25-29]()
- [client/app/services/widget.js:116-123]()

## Dashboard Layout System

Dashboards use a grid-based layout system with the following properties:

| Property | Value | Description |
|----------|-------|-------------|
| columns | 6 | Number of columns in the grid |
| rowHeight | 50 | Height of each row in pixels (including padding) |
| margins | 15 | Widget margins in pixels |
| defaultSizeX | 3 | Default widget width (in columns) |
| defaultSizeY | 3 | Default widget height (in rows) |
| minSizeX | 1 | Minimum widget width |
| maxSizeX | 6 | Maximum widget width |
| minSizeY | 1 | Minimum widget height |
| maxSizeY | 1000 | Maximum widget height |

Each widget has position attributes that determine its location and size in the grid:
- `col`: Starting column (0-based)
- `row`: Starting row (0-based)
- `sizeX`: Width in columns
- `sizeY`: Height in rows
- `autoHeight`: Flag for automatic height calculation

When adding a new widget to a dashboard, the `calculateNewWidgetPosition` function determines the optimal position, typically placing the widget in the first available space.

```mermaid
flowchart TB
    subgraph "Dashboard Grid System"
        Grid["6-Column Grid"]
        Widgets["Dashboard Widgets"]
        Layout["Widget Layout"]
    end
    
    subgraph "Widget Position Properties"
        Col["col: Starting Column"]
        Row["row: Starting Row"]
        SizeX["sizeX: Width in Columns"]
        SizeY["sizeY: Height in Rows"]
        AutoHeight["autoHeight: Flag"]
    end
    
    subgraph "Position Calculation"
        CalculatePosition["calculateNewWidgetPosition()"]
        PrepareWidgets["prepareWidgetsForDashboard()"]
    end
    
    Widgets -->|"arranged by"| Layout
    Layout -->|"based on"| Grid
    
    Col --> Layout
    Row --> Layout
    SizeX --> Layout
    SizeY --> Layout
    AutoHeight --> Layout
    
    CalculatePosition -->|"finds optimal"| Col
    CalculatePosition -->|"finds optimal"| Row
    PrepareWidgets -->|"organizes"| Widgets
```

Sources:
- [client/app/config/dashboard-grid-options.js:1-13]()
- [client/app/services/dashboard.js:83-124]()
- [client/app/services/dashboard.js:40-81]()
- [client/app/services/widget.js:31-87]()

## Parameter System

Redash supports a flexible parameter system that allows filtering and customization of queries displayed in dashboards. Parameters can be connected to dashboards and widgets in three different ways:

### Parameter Mapping Types

Defined in `ParameterMappingType`, there are three ways parameters can be mapped:

1. **Dashboard Level**: Parameters that apply across multiple widgets
2. **Widget Level**: Parameters that apply to a specific widget only
3. **Static Value**: Hard-coded parameter values that don't change

```mermaid
flowchart TB
    subgraph "Parameter Mappings"
        DL["Dashboard Level"]
        WL["Widget Level"]
        SV["Static Value"]
    end
    
    subgraph "Dashboard"
        DP["Dashboard Parameters"]
        W1["Widget 1"]
        W2["Widget 2"]
        W3["Widget 3"]
    end
    
    DL -->|"maps to"| DP
    DP -->|"applied to"| W1
    DP -->|"applied to"| W2
    DP -->|"applied to"| W3
    
    WL -->|"specific to"| W1
    WL -->|"specific to"| W2
    
    SV -->|"hard-coded for"| W3
```

The parameter system enables powerful dashboard interactions, allowing users to filter data across multiple visualizations simultaneously when using dashboard-level parameters.

Sources:
- [client/app/services/widget.js:89-93]()
- [client/app/services/widget.js:217-248]()
- [client/app/services/widget.js:250-284]()
- [client/app/services/dashboard.js:187-226]()

## Dashboard and Widget API

The API endpoints for managing dashboards and widgets are implemented in handler classes. The main endpoints for widgets include:

### Widget API Endpoints

1. **Create Widget** (POST `/api/widgets`):
   - Adds a widget to a dashboard
   - Requires `edit_dashboard` permission
   - Payload includes: `dashboard_id`, `visualization_id` (optional), `text` (for text widgets), `width`, and `options`

2. **Update Widget** (POST `/api/widgets/<widget_id>`):
   - Updates a text widget's content
   - Requires `edit_dashboard` permission
   - Payload includes: `text` and `options`

3. **Delete Widget** (DELETE `/api/widgets/<widget_id>`):
   - Removes a widget from a dashboard
   - Requires `edit_dashboard` permission

The Dashboard service provides methods for getting, creating, updating, and deleting dashboards, as well as methods for handling dashboard favorites, recent dashboards, and dashboard sharing.

Sources:
- [redash/handlers/widgets.py:14-81]()
- [client/app/services/dashboard.js:157-176]()
- [tests/handlers/test_widgets.py:5-66]()

## Widget Loading and Rendering

When a dashboard is loaded, its widgets are processed and loaded in the following sequence:

```mermaid
sequenceDiagram
    participant User
    participant Dashboard
    participant Widget
    participant Query
    participant DataSource
    
    User->>Dashboard: View Dashboard
    Dashboard->>Dashboard: Load configuration
    Dashboard->>Widget: Initialize widgets
    
    loop For each Visualization Widget
        Widget->>Widget: Calculate position
        Widget->>Query: getQuery()
        Query->>DataSource: Execute Query (if needed)
        DataSource-->>Query: Return Results
        Query-->>Widget: Set query result
        Widget->>Widget: Render visualization
    end
    
    loop For each Text Widget
        Widget->>Widget: Calculate position
        Widget->>Widget: Render text content
    end
    
    Dashboard-->>User: Display complete dashboard
```

Widgets handle loading their own data through the `load` method, which manages query execution and result caching. The `Widget.load()` method can take parameters like `force` (to bypass caching) and `maxAge` (to control query result freshness).

Sources:
- [client/app/services/widget.js:144-184]()
- [client/app/services/dashboard.js:135-146]()

## Embedding and Sharing

Dashboards and widgets can be embedded in external websites through iframe embedding. The embedding feature can be enabled or disabled at the organization level with the `disable_public_urls` setting.

When embedding is enabled, users can get an iframe code snippet to embed either a specific visualization or an entire dashboard. Parameters can be included in embedded visualizations, but only certain parameter types (such as numbers) are considered safe for embedding.

Sources:
- [client/cypress/integration/embed/share_embed_spec.js:1-131]()

## Dashboard and Widget Operations

Common operations include:

### Dashboard Operations
- Creating a new dashboard
- Adding widgets to a dashboard
- Setting dashboard-level parameters
- Sharing dashboards via public URLs
- Setting a dashboard as a favorite

### Widget Operations
- Creating visualization widgets
- Creating text widgets
- Updating widget content
- Resizing and repositioning widgets
- Deleting widgets

When archiving a query, any associated widgets are automatically removed from dashboards to prevent broken references:

```python
def test_removes_associated_widgets_from_dashboards(self):
    widget = self.factory.create_widget()
    query = widget.visualization.query_rel
    db.session.commit()
    query.archive()
    db.session.flush()
    self.assertEqual(models.Widget.query.get(widget.id), None)
```

Sources:
- [tests/test_models.py:360-366]()
- [tests/test_models.py:367-374]()
- [client/app/services/dashboard.js:228-260]()
- [client/app/services/widget.js:186-209]()

---

# Page: Alerts and Notifications

# Alerts and Notifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/app/pages/alert/components/Criteria.jsx](client/app/pages/alert/components/Criteria.jsx)
- [client/app/pages/alert/components/Criteria.less](client/app/pages/alert/components/Criteria.less)
- [client/app/pages/alert/components/NotificationTemplate.jsx](client/app/pages/alert/components/NotificationTemplate.jsx)
- [migrations/versions/7205816877ec_change_type_of_json_fields_from_varchar_.py](migrations/versions/7205816877ec_change_type_of_json_fields_from_varchar_.py)
- [migrations/versions/98af61feea92_add_encrypted_options_to_data_sources.py](migrations/versions/98af61feea92_add_encrypted_options_to_data_sources.py)
- [migrations/versions/d7d747033183_encrypt_alert_destinations.py](migrations/versions/d7d747033183_encrypt_alert_destinations.py)
- [migrations/versions/fd4fc850d7ea_.py](migrations/versions/fd4fc850d7ea_.py)
- [redash/models/__init__.py](redash/models/__init__.py)
- [redash/models/types.py](redash/models/types.py)
- [redash/templates/emails/alert.html](redash/templates/emails/alert.html)
- [tests/__init__.py](tests/__init__.py)
- [tests/factories.py](tests/factories.py)
- [tests/models/test_alerts.py](tests/models/test_alerts.py)
- [tests/models/test_queries.py](tests/models/test_queries.py)
- [tests/test_models.py](tests/test_models.py)

</details>



The Alerts and Notifications system in Redash enables users to monitor query results and receive notifications when specified conditions are met. This page documents the alert model, evaluation process, notification mechanisms, and how these components interact with each other in the codebase.

## Overview

Alerts in Redash are configured to monitor the results of a specific query. When query results meet certain conditions (such as a value exceeding a threshold), the alert changes state and can trigger notifications to users. This system consists of:

- Alert models for storing alert configurations and states
- Alert evaluation logic for comparing query results against thresholds 
- Notification templates for formatting alert messages
- Alert subscriptions for delivering notifications to users

```mermaid
flowchart TD
    subgraph "Alert System"
        AlertModel["Alert Model"]
        AlertEval["Alert Evaluation"]
        AlertSubs["Alert Subscriptions"]
        NotifTemp["Notification Templates"]
    end

    subgraph "Database Storage"
        PostgreSQL[(PostgreSQL)]
    end

    Query["Query"] --> QueryResult["QueryResult"]
    QueryResult --> AlertEval
    
    AlertModel <--> PostgreSQL
    AlertModel --> AlertEval
    AlertEval --> AlertSubs
    AlertSubs --> NotifTemp

    User["User"] --> AlertModel
    AlertSubs --> Notification["Notification Delivery"]
    Notification --> User
```

Sources: [redash/models/__init__.py:937-1055]()

## Alert Model

The Alert model is the core data structure that represents alert configurations and states. It's defined in the `Alert` class and contains fields for storing alert metadata, conditions, and current state.

### Key Properties

| Property | Type | Description |
|----------|------|-------------|
| `name` | String | Descriptive name for the alert |
| `query_id` | Integer | Foreign key to the query being monitored |
| `query_rel` | Relationship | Relationship to the query model |
| `user_id` | Integer | User who created the alert |
| `options` | JSON | Stores alert conditions and settings |
| `state` | String | Current alert state (UNKNOWN, OK, TRIGGERED) |
| `subscriptions` | Relationship | Alert notification subscriptions |
| `last_triggered_at` | DateTime | When the alert was last triggered |
| `rearm` | Integer | Minimum time between triggering (in seconds) |

### Alert States

The Alert model defines four possible states:

```
UNKNOWN_STATE = "unknown"  # Initial state or when evaluation fails
OK_STATE = "ok"            # Condition evaluated and not met
TRIGGERED_STATE = "triggered"  # Condition evaluated and met
TEST_STATE = "test"        # Used when testing alert functionality
```

Sources: [redash/models/__init__.py:937-955]()

## Alert Evaluation Process

When a query is executed, Redash can evaluate any associated alerts to determine if conditions are met. The evaluation process follows these steps:

```mermaid
sequenceDiagram
    participant Query as "Query Execution"
    participant QR as "Query Result"
    participant AE as "Alert.evaluate()"
    participant NS as "next_state()"
    participant AL as "Alert Model"
    
    Query->>QR: Generate result data
    QR->>AE: Pass data to alert evaluation
    
    AE->>AE: Check if data exists
    AE->>AE: Get value using selector (first/min/max)
    
    AE->>NS: Calculate new state with operator & threshold
    NS->>NS: Compare value with threshold
    NS->>AE: Return TRIGGERED, OK, or UNKNOWN state
    
    AE->>AL: Update alert state
    AL-->>Notification: Trigger notification if needed
```

### Selectors

The alert system offers three methods to select values from query results:

1. `first` - Uses the value from the first row
2. `min` - Uses the minimum value in the column
3. `max` - Uses the maximum value in the column

### Operators

Alerts support the following comparison operators:

| Operator | Symbol | Description |
|----------|--------|-------------|
| `>` | > | Greater than |
| `>=` | ≥ | Greater than or equal |
| `<` | < | Less than |
| `<=` | ≤ | Less than or equal |
| `==` | = | Equal to |
| `!=` | ≠ | Not equal to |

Note that equality operators (`==` and `!=`) work with all data types, while comparison operators work best with numeric values.

Sources: [redash/models/__init__.py:971-1005](), [tests/models/test_alerts.py:44-123]()

## Alert Notification System

When an alert changes state, it can send notifications to subscribed users. The notification system consists of alert subscriptions and notification templates.

```mermaid
classDiagram
    class Alert {
        +id: Number
        +name: String
        +query_rel: Query
        +user: User
        +options: JSON
        +state: String
        +subscriptions: List[AlertSubscription]
        +evaluate()
        +subscribers()
        +render_template()
    }
    
    class AlertSubscription {
        +user: User
        +destination: NotificationDestination
        +alert: Alert
    }
    
    class NotificationDestination {
        +id: Number
        +org_id: Number
        +user: User
        +name: String
        +type: String
        +options: EncryptedConfiguration
    }
    
    class User {
        +id: Number
        +name: String
        +email: String
    }
    
    Alert "1" -- "*" AlertSubscription
    AlertSubscription "*" -- "1" User
    AlertSubscription "*" -- "0..1" NotificationDestination
```

### Alert Subscriptions

Alert subscriptions connect alerts to users and notification destinations. Each subscription represents a delivery method for alert notifications.

### Notification Destinations

Notification destinations define where alert notifications are sent. The system supports various destination types, including:

- Email
- Slack
- Webhook
- PagerDuty
- And others

Destination configurations are stored in encrypted form for security.

Sources: [redash/models/__init__.py:952](), [tests/factories.py:115-165](), [migrations/versions/d7d747033183_encrypt_alert_destinations.py:1-65]()

## Notification Templates

Alerts can use custom or default templates for notifications. Templates control how the alert information is presented to users.

### Template Variables

The following variables are available in notification templates:

| Variable | Description |
|----------|-------------|
| `ALERT_STATUS` | Current state of the alert (TRIGGERED, OK, UNKNOWN) |
| `ALERT_SELECTOR` | The selector method used (first, min, max) |
| `ALERT_CONDITION` | The operator used for comparison |
| `ALERT_THRESHOLD` | The threshold value for the condition |
| `ALERT_NAME` | Name of the alert |
| `ALERT_URL` | URL to the alert page |
| `QUERY_NAME` | Name of the associated query |
| `QUERY_URL` | URL to the query page |
| `QUERY_RESULT_VALUE` | The selected value from query results |
| `QUERY_RESULT_ROWS` | All rows from the query results |
| `QUERY_RESULT_COLS` | Column definitions from the query results |
| `QUERY_RESULT_TABLE` | A formatted table representation of the results |

### Template Rendering

The alert system uses Mustache templating to render notification messages. This allows for flexible formatting of alert data.

```mermaid
flowchart LR
    subgraph "Template Rendering Process"
        TP["Template Text"] --> MR["Mustache Rendering"]
        AD["Alert Data"] --> MR
        QRD["Query Result Data"] --> MR
        MR --> RF["Rendered Format"]
    end
    
    subgraph "Notification Delivery"
        RF --> EM["Email"]
        RF --> SL["Slack"]
        RF --> WH["Webhook"]
        RF --> OD["Other Destinations"]
    end
```

Sources: [redash/models/__init__.py:1010-1045](), [redash/templates/emails/alert.html:1-93](), [client/app/pages/alert/components/NotificationTemplate.jsx:1-126]()

## Creating and Managing Alerts

Alerts are created and managed through the Redash web interface. The process involves:

1. Creating a query that returns the data to monitor
2. Setting up an alert with appropriate conditions
3. Configuring notification destinations and subscriptions

### Alert Options Configuration

The alert options configuration includes:

- Selecting a column to monitor
- Choosing a selection method (first, min, max)
- Setting an operator for comparison
- Setting a threshold value

The frontend component `Criteria.jsx` provides the interface for configuring these options.

```mermaid
flowchart TD
    QE["Query Execution"] --> QR["Query Results"]
    QR --> AC["Alert Criteria"]
    
    subgraph "Alert Configuration"
        AC -->|"Column Selection"| CS["Column: revenue"]
        AC -->|"Selector Method"| SM["Selector: max"]
        AC -->|"Comparison Operator"| CO["Operator: >"]
        AC -->|"Threshold Value"| TV["Threshold: 10000"]
    end
    
    subgraph "Alert Action"
        CS & SM & CO & TV --> EV["Alert.evaluate()"]
        EV -->|"If condition met"| TR["Trigger Alert"]
        TR --> NT["Send Notifications"]
    end
```

Sources: [client/app/pages/alert/components/Criteria.jsx:1-211](), [client/app/pages/alert/components/Criteria.less:1-53]()

## Working with Alert Data Models

### Retrieving Alerts

The Alert model provides class methods for retrieving alerts:

- `Alert.all(group_ids)`: Get all alerts for the specified groups
- `Alert.get_by_id_and_org(object_id, org)`: Get a specific alert by ID and organization

### Alert Evaluation

The main method for evaluating alerts is `Alert.evaluate()`, which:

1. Gets the latest query results
2. Extracts the relevant value using the specified selector
3. Compares the value against the threshold using the specified operator
4. Returns the appropriate state (TRIGGERED, OK, or UNKNOWN)

### Alert Subscribers

The `Alert.subscribers()` method returns all users subscribed to the alert. This is used when sending notifications.

### Alert Testing

A common pattern for testing alerts is:

1. Create a query result with test data
2. Create a query associated with that result
3. Create an alert with specific options
4. Call the `evaluate()` method to test the alert logic

Sources: [redash/models/__init__.py:958-1009](), [tests/models/test_alerts.py:8-123]()

## Storage and Data Types

Alerts and their related entities use several specialized data types for storage:

- `MutableDict`: For storing JSON data that can be modified
- `JSONB`: PostgreSQL's binary JSON format for efficient storage
- `EncryptedConfiguration`: For securely storing sensitive configuration data

The alert options are stored as JSON in the database, allowing for flexible configuration.

Sources: [redash/models/types.py:1-108](), [migrations/versions/7205816877ec_change_type_of_json_fields_from_varchar_.py:43-51]()

## Best Practices

### Alert Configuration

- Choose appropriate selectors and operators based on your data type
- Set reasonable thresholds to avoid alert fatigue
- Use custom templates for better context in notifications

### Alert Performance

- Be aware that alerts are evaluated when query results are updated
- For high-frequency queries, consider using less frequent alert checks
- Use the `rearm` option to prevent excessive notifications

### Troubleshooting

If alerts are not working as expected, check:

1. If the query is running successfully and returning data
2. If the column specified in the alert exists in the results
3. If the data type is compatible with the chosen operator
4. If notification destinations are correctly configured

Sources: [redash/models/__init__.py:937-1055](), [tests/models/test_alerts.py:124-146]()

---

# Page: Users, Groups, and Permissions

# Users, Groups, and Permissions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/app/components/ApplicationArea/ApplicationLayout/VersionInfo.jsx](client/app/components/ApplicationArea/ApplicationLayout/VersionInfo.jsx)
- [client/app/components/BeaconConsent.jsx](client/app/components/BeaconConsent.jsx)
- [client/app/components/HelpTrigger.jsx](client/app/components/HelpTrigger.jsx)
- [client/app/pages/home/Home.jsx](client/app/pages/home/Home.jsx)
- [client/app/pages/settings/components/GeneralSettings/BeaconConsentSettings.jsx](client/app/pages/settings/components/GeneralSettings/BeaconConsentSettings.jsx)
- [client/app/pages/settings/components/GeneralSettings/index.jsx](client/app/pages/settings/components/GeneralSettings/index.jsx)
- [redash/app.py](redash/app.py)
- [redash/handlers/authentication.py](redash/handlers/authentication.py)
- [redash/handlers/setup.py](redash/handlers/setup.py)
- [redash/settings/organization.py](redash/settings/organization.py)
- [redash/tasks/__init__.py](redash/tasks/__init__.py)
- [redash/tasks/general.py](redash/tasks/general.py)
- [redash/tasks/schedule.py](redash/tasks/schedule.py)
- [redash/templates/setup.html](redash/templates/setup.html)
- [redash/version_check.py](redash/version_check.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/factories.py](tests/factories.py)
- [tests/handlers/test_authentication.py](tests/handlers/test_authentication.py)
- [tests/test_models.py](tests/test_models.py)

</details>



This document provides a comprehensive overview of Redash's user management system, explaining how users are authenticated, organized into groups, and how permissions control access to various resources such as data sources, queries, and dashboards. For information about authentication strategies and options, see [Authentication Options](#4.2).

## System Overview

Redash implements a role-based access control (RBAC) system where users are assigned to groups, and groups have specific permissions. This organization-based model ensures proper data isolation and access control.

### Core Components Diagram

```mermaid
classDiagram
    class User {
        +id: number
        +name: string
        +email: string
        +password_hash: string
        +group_ids: number[]
        +org_id: number
        +permissions: string[]
        +is_email_verified: boolean
        +is_disabled: boolean
        +is_invitation_pending: boolean
        +verify_password(password)
        +has_permission(permission)
    }
    
    class Group {
        +id: number
        +name: string
        +permissions: string[]
        +org_id: number
        +type: string
        +BUILTIN_GROUP: string
        +ADMIN_PERMISSIONS: string[]
        +DEFAULT_PERMISSIONS: string[]
    }
    
    class Organization {
        +id: number
        +name: string
        +slug: string
        +settings: object
    }
    
    class DataSource {
        +id: number
        +name: string
        +type: string
        +org_id: number
        +options: object
    }
    
    class DataSourceGroup {
        +data_source_id: number
        +group_id: number
        +view_only: boolean
    }
    
    class AccessPermission {
        +object_id: number
        +object_type: string
        +access_type: string
        +grantor_id: number
        +grantee_id: number
    }
    
    User "many" -- "many" Group : belongs to
    User "many" -- "1" Organization : belongs to
    Group "many" -- "1" Organization : belongs to
    DataSource "many" -- "1" Organization : belongs to
    Group "many" -- "many" DataSource : access via
    DataSourceGroup -- Group : links
    DataSourceGroup -- DataSource : links
    AccessPermission -- User : grantor
    AccessPermission -- User : grantee
```

Sources: [tests/factories.py:44-51](), [tests/test_models.py:405-430](), [tests/factories.py:106-113]()

## User Model

The User model represents individual accounts in Redash. Each user is identified by their email address and can authenticate through various mechanisms.

### User Properties

| Property | Description |
|----------|-------------|
| name | Full name of the user |
| email | Email address (unique identifier) |
| password_hash | Hashed password for authentication |
| group_ids | List of groups the user belongs to |
| org_id | Organization the user belongs to |
| is_email_verified | Whether the user's email has been verified |
| is_disabled | Whether the user account is disabled |
| is_invitation_pending | Whether the user has not accepted their invitation yet |

### User Creation

Users can be created directly by administrators or through the invitation process. When a user is invited, the `is_invitation_pending` flag is set to `true`, and they receive an email with a token to set their password.

```mermaid
sequenceDiagram
    participant Admin
    participant Redash
    participant Email
    participant NewUser
    
    Admin->>Redash: Invite user (email address)
    Redash->>Redash: Create User with is_invitation_pending=true
    Redash->>Email: Send invitation email with token
    Email->>NewUser: Deliver invitation
    NewUser->>Redash: Access invitation URL with token
    Redash->>Redash: Validate token
    Redash->>NewUser: Display password creation form
    NewUser->>Redash: Submit password
    Redash->>Redash: Hash password & set is_invitation_pending=false
    Redash->>NewUser: Redirect to dashboard
```

Sources: [redash/handlers/authentication.py:84-90](), [tests/handlers/test_authentication.py:92-104]()

## Group Model

Groups in Redash are collections of users that share the same access permissions. When a user belongs to multiple groups, they inherit all permissions from all their groups.

### Built-in Groups

Redash automatically creates two built-in groups during initial setup:

| Group Name | Type | Purpose |
|------------|------|---------|
| admin | BUILTIN_GROUP | Users with full administrative capabilities |
| default | BUILTIN_GROUP | Standard users with basic permissions |

Custom groups can be created to provide more granular control over access.

Sources: [redash/handlers/setup.py:22-35](), [tests/factories.py:197-206]()

### Group Creation

When creating a new organization, default groups are created automatically:

```python
admin_group = Group(
    name="admin",
    permissions=Group.ADMIN_PERMISSIONS,
    org=default_org,
    type=Group.BUILTIN_GROUP,
)
default_group = Group(
    name="default",
    permissions=Group.DEFAULT_PERMISSIONS,
    org=default_org,
    type=Group.BUILTIN_GROUP,
)
```

Sources: [redash/handlers/setup.py:22-35]()

## Permission System

Permissions in Redash are represented as string identifiers (e.g., "admin", "create", "view") and are assigned to groups. Users inherit permissions from all groups they belong to.

### Permission Checking

The User model has a `has_permission` method that checks if a user has a specific permission either directly or through their group memberships:

```mermaid
flowchart TD
    A["has_permission(permission)"] --> B{"User in admin group?"}
    B -->|Yes| C["Return true"]
    B -->|No| D{"Check user permissions"}
    D -->|Has permission| E["Return true"]
    D -->|No permission| F["Return false"]
```

When a user logs in, their permissions are calculated and returned in the session data:

```json
{
  "user": {
    "id": 1,
    "name": "John Doe",
    "email": "john@example.com",
    "groups": [1, 2],
    "permissions": ["admin", "create", "view"]
  }
}
```

Sources: [redash/handlers/authentication.py:319-326]()

## Data Source Access Control

Data sources in Redash have a separate access control mechanism through the DataSourceGroup relationship. This determines which users can query which data sources.

### DataSourceGroup Relationship

The DataSourceGroup model establishes the many-to-many relationship between groups and data sources with an additional `view_only` property:

```mermaid
flowchart TD
    A["User"] -->|belongs to| B["Group"]
    B -->|has access to| C["DataSourceGroup"]
    C -->|references| D["DataSource"]
    C -->|has property| E["view_only"]
```

When `view_only` is `true`, users in that group can only run queries on the data source but cannot modify its configuration.

Sources: [tests/factories.py:267-268](), [tests/test_models.py:423-425]()

## Organization-level Segregation

Redash supports multi-organization deployments where each organization has its own isolated set of users, groups, data sources, and other resources. This ensures complete data isolation between organizations.

Each user, group, and data source belongs to a specific organization, and users can only access resources within their organization.

Sources: [tests/test_models.py:493-504]()

## Authentication Flow

Redash supports multiple authentication methods, with the standard password authentication flow shown below:

```mermaid
sequenceDiagram
    participant User
    participant Browser
    participant Redash
    participant Database
    
    User->>Browser: Enter credentials on login page
    Browser->>Redash: POST /login
    Redash->>Database: Find user by email
    
    alt User found and not disabled
        Redash->>Redash: verify_password()
        alt Password valid
            Redash->>Browser: Set login session
            Redash->>Browser: Redirect to dashboard
            Browser->>User: Display dashboard
        else Password invalid
            Redash->>Browser: Flash "Wrong email or password"
            Browser->>User: Show error
        end
    else User not found or disabled
        Redash->>Browser: Flash "Wrong email or password"
        Browser->>User: Show error
    end
```

Sources: [redash/handlers/authentication.py:176-206]()

## User Registration and Onboarding

### Initial Setup

When first setting up Redash, the system creates an initial organization and admin user:

```mermaid
flowchart TD
    A["First access to Redash"] --> B["Setup form"]
    B --> C["Create Organization"]
    C --> D["Create admin group"]
    C --> E["Create default group"]
    B --> F["Create admin user"]
    F --> G["Add admin to both groups"]
    G --> H["Log in admin user"]
    H --> I["Redirect to dashboard"]
```

Sources: [redash/handlers/setup.py:53-75](), [redash/templates/setup.html:1-67]()

### User Invitation Process

1. Admin invites a new user via email
2. User receives a token-based invitation link
3. User follows link and sets a password
4. User's account is activated and they're logged in

Sources: [redash/handlers/authentication.py:109-111](), [tests/handlers/test_authentication.py:19-47]()

## Managing Users and Groups

### Adding Users to Groups

Users can be added to groups by updating their `group_ids` attribute. This will give them the permissions associated with those groups.

### Creating Custom Groups

Custom groups can be created with specific permissions to provide fine-grained access control:

```python
custom_group = Group(
    name="Marketing Team",
    permissions=["create", "view"],
    org=organization,
    type="regular"
)
```

Sources: [tests/test_models.py:410-411]()

### Group-based Query Access

Queries are associated with groups for access control:

```python
groups = list(models.Group.query.filter(models.Group.id.in_(query.groups)))
self.assertIn(query, list(models.Query.all_queries([g.id for g in groups])))
```

Users can access queries that are associated with any of their groups.

Sources: [tests/test_models.py:351-358](), [tests/test_models.py:429-432]()

## Advanced Topics

### Permission Inheritance and Aggregation

When a user belongs to multiple groups, they inherit all permissions from all groups. For example, if Group A has permission "create" and Group B has permission "view", a user in both groups will have both "create" and "view" permissions.

### Draft Queries

Users can create draft queries that are only visible to themselves, regardless of group permissions:

```python
self.assertIn(
    q,
    models.Query.all_queries([self.factory.default_group.id], user_id=q.user_id),
)
```

Sources: [tests/test_models.py:440-443]()

### Rate Limiting

Redash implements rate limiting for authentication operations to prevent brute force attacks:

```python
@routes.route(org_scoped_rule("/login"), methods=["GET", "POST"])
@limiter.limit(settings.THROTTLE_LOGIN_PATTERN)
def login(org_slug=None):
    # Login handler code
```

Sources: [redash/handlers/authentication.py:176-177](), [tests/handlers/test_authentication.py:108-117]()

## Troubleshooting

### Common Issues

1. **User cannot access data source**: Ensure the user's group has access to the data source through a DataSourceGroup relationship.
2. **User cannot perform action**: Check that the user's groups have the necessary permissions.
3. **Invitation email not received**: Verify the email service is configured correctly and the email wasn't filtered.

### Permission Checking

To debug permission issues, check:
1. Which groups the user belongs to (`user.group_ids`)
2. What permissions those groups have (`group.permissions`)
3. Whether the required permission is included in those permissions

## Example: Complete User Creation and Authentication Flow

```mermaid
sequenceDiagram
    participant Admin
    participant System
    participant NewUser
    
    Admin->>System: Create user invitation
    System->>System: Generate token
    System->>NewUser: Send invitation email
    NewUser->>System: Access invitation link
    System->>System: Validate token
    NewUser->>System: Set password
    System->>System: Hash password & activate account
    System->>System: Log in user
    NewUser->>System: Regular login
    System->>System: Verify credentials
    System->>System: Check permissions
    System->>NewUser: Return allowed resources
```

Sources: [redash/handlers/authentication.py:31-106](), [tests/handlers/test_authentication.py:19-104]()

---

# Page: Query Runner System

# Query Runner System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/release_manager.py](bin/release_manager.py)
- [client/app/assets/images/db-logos/drill.png](client/app/assets/images/db-logos/drill.png)
- [client/app/assets/images/db-logos/excel.png](client/app/assets/images/db-logos/excel.png)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [redash/query_runner/__init__.py](redash/query_runner/__init__.py)
- [redash/query_runner/big_query.py](redash/query_runner/big_query.py)
- [redash/query_runner/csv.py](redash/query_runner/csv.py)
- [redash/query_runner/elasticsearch.py](redash/query_runner/elasticsearch.py)
- [redash/query_runner/excel.py](redash/query_runner/excel.py)
- [redash/query_runner/google_analytics.py](redash/query_runner/google_analytics.py)
- [redash/query_runner/google_spreadsheets.py](redash/query_runner/google_spreadsheets.py)
- [redash/query_runner/graphite.py](redash/query_runner/graphite.py)
- [redash/query_runner/jql.py](redash/query_runner/jql.py)
- [redash/query_runner/mongodb.py](redash/query_runner/mongodb.py)
- [redash/query_runner/mysql.py](redash/query_runner/mysql.py)
- [redash/query_runner/pg.py](redash/query_runner/pg.py)
- [redash/query_runner/python.py](redash/query_runner/python.py)
- [redash/query_runner/query_results.py](redash/query_runner/query_results.py)
- [redash/query_runner/script.py](redash/query_runner/script.py)
- [redash/query_runner/sqlite.py](redash/query_runner/sqlite.py)
- [redash/query_runner/url.py](redash/query_runner/url.py)
- [redash/utils/human_time.py](redash/utils/human_time.py)
- [redash/utils/requests_session.py](redash/utils/requests_session.py)
- [tests/query_runner/__init__.py](tests/query_runner/__init__.py)
- [tests/query_runner/test_drill.py](tests/query_runner/test_drill.py)
- [tests/query_runner/test_google_spreadsheets.py](tests/query_runner/test_google_spreadsheets.py)
- [tests/query_runner/test_http.py](tests/query_runner/test_http.py)
- [tests/query_runner/test_jql.py](tests/query_runner/test_jql.py)
- [tests/query_runner/test_mongodb.py](tests/query_runner/test_mongodb.py)
- [tests/query_runner/test_python.py](tests/query_runner/test_python.py)
- [tests/query_runner/test_query_results.py](tests/query_runner/test_query_results.py)
- [tests/query_runner/test_script.py](tests/query_runner/test_script.py)
- [tests/query_runner/test_utils.py](tests/query_runner/test_utils.py)

</details>



The Query Runner System is the core component of Redash that enables connections to various data sources. It provides a unified interface for executing queries against different databases, APIs, and services while standardizing the results format for the Redash frontend. This page documents the architecture, components, and extension points of the query runner system.

For information about specific query runner implementations, see [SQL Database Query Runners](#3.1) and [NoSQL and API Query Runners](#3.2).

## Architecture Overview

The Query Runner System is designed with extensibility in mind, using a class hierarchy that makes it easy to add support for new data sources while maintaining consistent behavior across all implementations.

```mermaid
classDiagram
    class BaseQueryRunner {
        +__init__(configuration)
        +run_query(query, user) abstract
        +get_schema() 
        +test_connection()
        +configuration_schema() static
        +enabled() static
        +type() static
        +name() static
    }
    
    class BaseSQLQueryRunner {
        +get_schema()
        +_get_tables() abstract
        +_get_tables_stats()
        +supports_auto_limit
        +query_is_select_no_limit()
        +add_limit_to_query()
        +apply_auto_limit()
    }
    
    class BaseHTTPQueryRunner {
        +configuration_schema() static
        +get_auth()
        +get_response()
    }
    
    class PostgreSQL
    class MySQL
    class BigQuery
    class MongoDB
    class Python
    class ElasticSearch
    class Results
    class GoogleSpreadsheet
    
    BaseQueryRunner <|-- BaseSQLQueryRunner
    BaseQueryRunner <|-- BaseHTTPQueryRunner
    BaseQueryRunner <|-- MongoDB
    BaseQueryRunner <|-- Python
    BaseQueryRunner <|-- Results
    BaseQueryRunner <|-- GoogleSpreadsheet
    BaseSQLQueryRunner <|-- PostgreSQL
    BaseSQLQueryRunner <|-- MySQL
    BaseSQLQueryRunner <|-- BigQuery
    BaseHTTPQueryRunner <|-- ElasticSearch
```

Sources: [redash/query_runner/__init__.py:116-266](). [redash/query_runner/__init__.py:269-327](). [redash/query_runner/__init__.py:330-371]().

### Core Components

1. **BaseQueryRunner**: Abstract base class that defines the interface all query runners must implement.
2. **BaseSQLQueryRunner**: Extends BaseQueryRunner with SQL-specific functionality like schema discovery and query limiting.
3. **BaseHTTPQueryRunner**: Extends BaseQueryRunner for HTTP-based data sources.
4. **Specific Implementations**: Concrete classes for various data sources (PostgreSQL, MongoDB, BigQuery, etc.).

### Registration System

The Query Runner System uses a registration mechanism to make query runners available to Redash. This allows for dynamic discovery of available data sources.

```mermaid
sequenceDiagram
    participant App as "Redash Application"
    participant Registry as "Query Runner Registry"
    participant Runner as "Query Runner Class"
    participant Instance as "Query Runner Instance"
    participant DataSource as "Data Source"
    
    App->>Registry: import_query_runners()
    Registry->>Runner: register(QueryRunnerClass)
    Runner->>Runner: enabled() check
    Runner-->>Registry: Store in query_runners dict if enabled
    
    App->>Registry: get_query_runner(type, configuration)
    Registry-->>App: query_runner_class
    App->>Instance: instantiate(configuration)
    
    App->>Instance: run_query(query, user)
    Instance->>DataSource: Execute query
    DataSource-->>Instance: Raw results
    Instance-->>App: Standardized results format
```

Sources: [redash/query_runner/__init__.py:408-446](). [redash/query_runner/__init__.py:411-425]().

## Query Runner Lifecycle

### Initialization

Every query runner is instantiated with a configuration that contains the necessary connection details and options. Each query runner class defines its own configuration schema that specifies required and optional parameters.

```mermaid
flowchart TD
    A["get_query_runner(type, configuration)"] --> B["Look up query_runner_class by type"]
    B --> C["Instantiate query_runner_class with configuration"]
    C --> D["Return query runner instance"]
```

Sources: [redash/query_runner/__init__.py:428-433]().

### Query Execution Flow

The core of the Query Runner System is the `run_query` method, which executes a query against a data source and returns standardized results.

```mermaid
flowchart TD
    A["run_query(query, user)"] --> B["Connect to data source"]
    B --> C["Execute query"]
    C --> D["Transform results"]
    D --> E["Return standardized format"]
    
    E --> F["{'columns': [...], 'rows': [...]}"]
    
    C -- "Error" --> G["Return error message"]
```

Sources: [redash/query_runner/__init__.py:212-214](). [redash/query_runner/pg.py:266-298](). [redash/query_runner/mongodb.py:293-394]().

### Result Format

All query runners return results in a standardized format with columns and rows, regardless of the data source:

```json
{
  "columns": [
    {"name": "column_name", "friendly_name": "Column Name", "type": "string"},
    ...
  ],
  "rows": [
    {"column_name": "value1", ...},
    ...
  ]
}
```

Sources: [redash/query_runner/pg.py:280-280](). [redash/query_runner/mongodb.py:391-391]().

## Data Type System

The Query Runner System provides a standardized type system to handle different data types across various data sources:

```mermaid
graph TD
    A["Data Source Types"] --> B["Redash Standard Types"]
    B --> C["Frontend Visualization"]
    
    subgraph "Standard Types"
    TYPE_STRING["TYPE_STRING"]
    TYPE_INTEGER["TYPE_INTEGER"]
    TYPE_FLOAT["TYPE_FLOAT"]
    TYPE_BOOLEAN["TYPE_BOOLEAN"]
    TYPE_DATE["TYPE_DATE"]
    TYPE_DATETIME["TYPE_DATETIME"]
    end
```

| Type Constant | Description | Used For |
|---------------|-------------|----------|
| TYPE_STRING   | Text values | Strings, IDs, complex types |
| TYPE_INTEGER  | Integer numbers | Whole numbers |
| TYPE_FLOAT    | Floating point numbers | Decimal values |
| TYPE_BOOLEAN  | Boolean values | True/false values |
| TYPE_DATE     | Date values | Date only |
| TYPE_DATETIME | Date and time values | Timestamps |

Sources: [redash/query_runner/__init__.py:40-45](). [redash/query_runner/pg.py:33-55](). [redash/query_runner/mongodb.py:35-42]().

## Schema Discovery

Many query runners implement the `get_schema()` method, which allows Redash to discover the structure of the data source for query auto-completion and data exploration.

```mermaid
sequenceDiagram
    participant Frontend as "Redash Frontend"
    participant Backend as "Redash Backend"
    participant Runner as "Query Runner"
    participant DataSource as "Data Source"
    
    Frontend->>Backend: Request schema
    Backend->>Runner: get_schema()
    Runner->>DataSource: Query metadata
    DataSource-->>Runner: Return metadata
    Runner-->>Backend: Process and format schema
    Backend-->>Frontend: Return schema
```

The schema is returned as a list of tables with their respective columns:

```json
[
  {
    "name": "table_name",
    "columns": ["column1", "column2", ...]
  },
  ...
]
```

Sources: [redash/query_runner/__init__.py:231-232](). [redash/query_runner/pg.py:206-250](). [redash/query_runner/mongodb.py:278-291]().

## SQL-based Query Runners

SQL-based query runners extend `BaseSQLQueryRunner` and provide additional functionality specific to SQL databases:

```mermaid
flowchart TD
    A["BaseSQLQueryRunner"] --> B["Schema Discovery"]
    A --> C["Auto-limiting queries"]
    A --> D["SQL syntax awareness"]
    
    B --> E["_get_tables()"]
    B --> F["_get_tables_stats()"]
    
    C --> G["query_is_select_no_limit()"]
    C --> H["add_limit_to_query()"]
    C --> I["apply_auto_limit()"]
```

Features specific to SQL query runners:
1. Schema discovery via metadata queries
2. Automatic query limiting to prevent large result sets
3. Type mapping from database-specific types to Redash standard types

Sources: [redash/query_runner/__init__.py:269-327](). [redash/query_runner/pg.py:141-185](). [redash/query_runner/big_query.py:101-142]().

## Example Query Runners

### PostgreSQL

The PostgreSQL query runner connects to PostgreSQL databases and supports custom SSL configurations.

```python
# Key features:
# - SSL configuration support
# - Async query execution
# - Advanced schema discovery
# - Type mapping for PostgreSQL types
```

Sources: [redash/query_runner/pg.py:141-298](). 

### MongoDB

The MongoDB query runner supports MongoDB-specific query syntax using JSON format.

```python
# Key features:
# - JSON query syntax
# - Support for MongoDB aggregation pipeline
# - Handling of MongoDB specific data types
# - Nested document flattening
```

Sources: [redash/query_runner/mongodb.py:145-395]().

### Python

The Python query runner allows executing Python code within Redash for data transformation or accessing APIs.

```python
# Key features:
# - Restricted Python execution environment
# - Access to predefined helper functions
# - Support for pandas DataFrames
# - Ability to execute queries against other data sources
```

Sources: [redash/query_runner/python.py:67-366]().

## Extending with Custom Query Runners

To create a custom query runner, developers need to:

1. Create a class that extends `BaseQueryRunner`, `BaseSQLQueryRunner`, or `BaseHTTPQueryRunner`
2. Implement the required methods (`run_query`, `configuration_schema`, etc.)
3. Register the query runner using the `register` function

```mermaid
flowchart TD
    A["Create new class"] --> B["Extend appropriate base class"]
    B --> C["Implement required methods"]
    C --> D["Define configuration_schema"]
    D --> E["Register with @register decorator"]
```

At minimum, a custom query runner must implement:

1. `run_query(query, user)` - Main method to execute queries
2. `configuration_schema()` - Class method returning configuration requirements
3. `enabled()` - Class method checking if required dependencies are available
4. `name()` - Class method returning a user-friendly name
5. `type()` - Class method returning a unique type identifier

Sources: [redash/query_runner/__init__.py:116-267](). [redash/query_runner/__init__.py:411-425]().

## Error Handling

The Query Runner System includes standardized error handling to provide consistent user feedback:

```mermaid
flowchart TD
    A["run_query(query, user)"] --> B{Execution successful?}
    B -- Yes --> C["Return (data, None)"]
    B -- No --> D["Return (None, error_message)"]
    
    E["test_connection()"] -- Exception --> F["Raise connection error"]
```

Common error types:
1. `InterruptException` - For handling query interruption
2. `JobTimeoutException` - For handling query timeouts
3. `NotSupported` - For unsupported operations
4. Database-specific exceptions - Handled and converted to error messages

Sources: [redash/query_runner/__init__.py:108-114](). [redash/query_runner/__init__.py:234-246]().

## Security Considerations

The Query Runner System includes several security features:

1. **Secret Configuration Values**: Password and credentials are marked as 'secret' in configuration schemas
2. **SSH Tunneling**: Support for secure connections via SSH tunnels
3. **Private Address Protection**: Optional blocking of requests to private network addresses
4. **Restricted Python Execution**: For the Python query runner

Sources: [redash/query_runner/__init__.py:487-522](). [redash/query_runner/python.py:70-96]().

---

# Page: SQL Database Query Runners

# SQL Database Query Runners

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/release_manager.py](bin/release_manager.py)
- [redash/query_runner/__init__.py](redash/query_runner/__init__.py)
- [redash/query_runner/elasticsearch.py](redash/query_runner/elasticsearch.py)
- [redash/query_runner/graphite.py](redash/query_runner/graphite.py)
- [redash/query_runner/hive_ds.py](redash/query_runner/hive_ds.py)
- [redash/query_runner/impala_ds.py](redash/query_runner/impala_ds.py)
- [redash/query_runner/influx_db.py](redash/query_runner/influx_db.py)
- [redash/query_runner/memsql_ds.py](redash/query_runner/memsql_ds.py)
- [redash/query_runner/mongodb.py](redash/query_runner/mongodb.py)
- [redash/query_runner/mssql.py](redash/query_runner/mssql.py)
- [redash/query_runner/mssql_odbc.py](redash/query_runner/mssql_odbc.py)
- [redash/query_runner/mysql.py](redash/query_runner/mysql.py)
- [redash/query_runner/oracle.py](redash/query_runner/oracle.py)
- [redash/query_runner/pg.py](redash/query_runner/pg.py)
- [redash/query_runner/presto.py](redash/query_runner/presto.py)
- [redash/query_runner/python.py](redash/query_runner/python.py)
- [redash/query_runner/script.py](redash/query_runner/script.py)
- [redash/query_runner/sqlite.py](redash/query_runner/sqlite.py)
- [redash/query_runner/treasuredata.py](redash/query_runner/treasuredata.py)
- [redash/query_runner/url.py](redash/query_runner/url.py)
- [redash/query_runner/vertica.py](redash/query_runner/vertica.py)
- [redash/utils/human_time.py](redash/utils/human_time.py)
- [tests/query_runner/__init__.py](tests/query_runner/__init__.py)
- [tests/query_runner/test_influx_db.py](tests/query_runner/test_influx_db.py)
- [tests/query_runner/test_mongodb.py](tests/query_runner/test_mongodb.py)
- [tests/query_runner/test_python.py](tests/query_runner/test_python.py)
- [tests/query_runner/test_script.py](tests/query_runner/test_script.py)

</details>



## Purpose and Scope

This document covers the SQL Database Query Runners in Redash, which are specialized modules that enable Redash to connect to and execute queries against various SQL database systems. These query runners handle connection management, query execution, schema retrieval, and result formatting for SQL databases.

For information about NoSQL and API-based query runners, see [NoSQL and API Query Runners](#3.2).

For information on creating your own custom query runners, see [Creating Custom Query Runners](#3.3).

## Query Runner Architecture

SQL Database Query Runners are built on a common architecture that provides consistent behavior while allowing for database-specific implementations.

```mermaid
classDiagram
    BaseQueryRunner <|-- BaseSQLQueryRunner
    BaseSQLQueryRunner <|-- PostgreSQL
    BaseSQLQueryRunner <|-- MySQL
    BaseSQLQueryRunner <|-- SQLite
    BaseSQLQueryRunner <|-- Redshift
    BaseSQLQueryRunner <|-- RedshiftIAM
    BaseSQLQueryRunner <|-- CockroachDB
    BaseSQLQueryRunner <|-- Oracle
    BaseSQLQueryRunner <|-- SqlServer
    BaseSQLQueryRunner <|-- Hive
    BaseSQLQueryRunner <|-- Impala
    BaseSQLQueryRunner <|-- Vertica
    BaseSQLQueryRunner <|-- MemSQL
    class BaseQueryRunner {
        +configuration
        +syntax
        +noop_query
        +run_query(query, user)
        +get_schema()
        +test_connection()
        +configuration_schema()
        +enabled()
        +type()
        +name()
    }
    class BaseSQLQueryRunner {
        +get_schema()
        +_get_tables()
        +_get_tables_stats()
        +supports_auto_limit
        +query_is_select_no_limit()
        +add_limit_to_query()
        +apply_auto_limit()
    }
```

Sources: [redash/query_runner/__init__.py:116-268](), [redash/query_runner/__init__.py:269-327]()

### Base Classes

#### BaseQueryRunner

`BaseQueryRunner` is the abstract base class for all query runners. It provides:

- Configuration management
- Type-mapping functionality
- Query annotation
- Error handling
- A common interface for query execution

#### BaseSQLQueryRunner

`BaseSQLQueryRunner` extends `BaseQueryRunner` with SQL-specific functionality:

- Schema retrieval (`get_schema()`)
- Table and column information gathering (`_get_tables()`)
- Table statistics collection (`_get_tables_stats()`)
- Automatic query limiting to prevent overwhelming responses (`apply_auto_limit()`)

Sources: [redash/query_runner/__init__.py:269-327]()

## Query Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant API as "Query API"
    participant Runner as "SQL Query Runner"
    participant DB as "SQL Database"
    
    User->>API: Execute Query
    API->>Runner: run_query(query, user)
    Runner->>DB: Establish Connection
    Note over Runner,DB: Connection parameters from configuration
    Runner->>DB: Execute Query
    DB-->>Runner: Return Results
    Runner->>Runner: Format Results (map data types)
    Runner->>Runner: Create columns and rows format
    Runner-->>API: Return formatted data or error
    API-->>User: Return Response
```

Sources: [redash/query_runner/__init__.py:212-247](), [redash/query_runner/pg.py:266-298]()

## Type System

Redash maps database-specific types to a standardized set of types for consistent handling in the UI:

| Redash Type | Description | Used For |
|-------------|-------------|----------|
| `TYPE_INTEGER` | Integer values | INT, BIGINT, etc. |
| `TYPE_FLOAT` | Floating point values | FLOAT, DOUBLE, DECIMAL, etc. |
| `TYPE_BOOLEAN` | Boolean values | BOOLEAN, BOOL, etc. |
| `TYPE_STRING` | String values | VARCHAR, CHAR, TEXT, etc. |
| `TYPE_DATETIME` | Date and time values | TIMESTAMP, DATETIME, etc. |
| `TYPE_DATE` | Date values | DATE |

Each SQL query runner implements a type mapping dictionary that converts database-specific types to these standardized types.

Sources: [redash/query_runner/__init__.py:39-47](), [redash/query_runner/pg.py:33-55](), [redash/query_runner/mysql.py:26-43]()

## Configuration and Registration

### Configuration Schema

Each query runner defines its configuration requirements through the `configuration_schema()` class method. This schema specifies:

- Required and optional parameters
- Parameter types and default values
- Secret parameters (like passwords) that should be masked
- Parameter ordering for UI display

Example configuration schema (PostgreSQL):

```python
{
    "type": "object",
    "properties": {
        "user": {"type": "string"},
        "password": {"type": "string"},
        "host": {"type": "string", "default": "127.0.0.1"},
        "port": {"type": "number", "default": 5432},
        "dbname": {"type": "string", "title": "Database Name"},
        "sslmode": {
            "type": "string",
            "title": "SSL Mode",
            "default": "prefer",
            "extendedEnum": [...]
        },
        # ... additional properties
    },
    "order": ["host", "port", "user", "password"],
    "required": ["dbname"],
    "secret": ["password", "sslrootcertFile", "sslcertFile", "sslkeyFile"]
}
```

Sources: [redash/query_runner/pg.py:144-180](), [redash/query_runner/mysql.py:54-117]()

### Registration System

Query runners are registered with the system using the `register()` function, which adds them to a global dictionary of available query runners.

```mermaid
flowchart TD
    A["Query Runner Class"] -->|"register()"| B["query_runners dictionary"]
    C["Data Source Configuration"] -->|"type: 'pg'"| D["get_query_runner()"]
    D --> B
    B -->|"Lookup type"| E["QueryRunner Class"]
    E -->|"Instantiate with config"| F["QueryRunner Instance"]
```

Sources: [redash/query_runner/__init__.py:408-425](), [redash/query_runner/__init__.py:428-433]()

## Supported SQL Databases

Redash includes query runners for many popular SQL databases:

### PostgreSQL

The PostgreSQL query runner supports:
- SSL configuration
- Custom JSON encoding for complex data types
- Schema retrieval with public/private schema distinction

Sources: [redash/query_runner/pg.py:141-298]()

### Redshift

Amazon Redshift is supported as a specialized PostgreSQL variant, with added features:
- Redshift-specific schema retrieval optimized for its catalog views
- Query group management for workload management
- Integration with AWS services

Sources: [redash/query_runner/pg.py:301-411]()

### Redshift with IAM Authentication

An extended version of Redshift that supports IAM role-based authentication, which adds:
- AWS credentials management
- Token-based authentication
- Role assumption

Sources: [redash/query_runner/pg.py:413-540]()

### CockroachDB

Implemented as a PostgreSQL variant with minimal customizations.

Sources: [redash/query_runner/pg.py:542-547]()

### MySQL

The MySQL query runner provides:
- SSL configuration
- Proper error handling with thread cancellation
- Custom schema retrieval

Sources: [redash/query_runner/mysql.py:51-267]()

### Amazon RDS MySQL

A specialized MySQL variant with AWS RDS certificate handling.

Sources: [redash/query_runner/mysql.py:270-302]()

### Microsoft SQL Server

Supports both native and ODBC connectivity with features like:
- Custom schema retrieval for SQL Server
- Transaction management
- Specialized error handling
- TDS version configuration

Sources: [redash/query_runner/mssql.py:33-170](), [redash/query_runner/mssql_odbc.py:20-182]()

### Oracle

Oracle database support with:
- Service name or connection string support
- Output type handling for LOBs and other complex types
- Proper error reporting with line numbers

Sources: [redash/query_runner/oracle.py:40-189]()

### SQLite

Lightweight SQLite support for:
- File-based database access
- Simple schema retrieval
- Basic query execution

Sources: [redash/query_runner/sqlite.py:13-79]()

### Other SQL Databases

Redash also supports:
- Hive: Apache Hive with HTTP transport option
- Presto: Fast distributed SQL query engine
- Impala: High-performance SQL on Hadoop
- Vertica: Column-oriented analytics database
- MemSQL: Memory-optimized, distributed SQL database
- TreasureData: Cloud data management platform

Sources: [redash/query_runner/hive_ds.py:48-232](), [redash/query_runner/presto.py:42-136](), [redash/query_runner/impala_ds.py:44-140](), [redash/query_runner/vertica.py:37-144](), [redash/query_runner/memsql_ds.py:47-143](), [redash/query_runner/treasuredata.py:44-124]()

## Key Features

### Schema Discovery

SQL query runners implement schema discovery through the `get_schema()` method, which:

1. Queries the database's information schema tables
2. Builds a structured representation of tables and columns
3. Optionally collects statistics about table sizes

This schema information is used in the Redash UI to:
- Provide autocomplete in the query editor
- Enable schema browsing
- Assist users in constructing queries

```mermaid
flowchart TD
    A["get_schema()"] --> B["_get_tables(schema)"]
    B --> C["Run information schema query"]
    C --> D["Extract tables and schemas"]
    D --> E["For each table, get columns"]
    E --> F["Build schema dictionary"]
    A --> G["_get_tables_stats(schema)"]
    G --> H["For each table, run COUNT(*)"]
    H --> I["Add size information to schema"]
    F --> J["Return formatted schema"]
    I --> J
```

Sources: [redash/query_runner/__init__.py:270-285](), [redash/query_runner/pg.py:206-250](), [redash/query_runner/mysql.py:149-173]()

### Auto-Limiting

To prevent overwhelming the system with large result sets, SQL query runners support automatic query limiting through:

1. Detecting queries that don't include LIMIT clauses
2. Adding appropriate LIMIT clauses based on database syntax
3. Configurable limit values

```python
# PostgreSQL implementation
limit_query = " LIMIT 1000"
```

This functionality can be enabled/disabled and is handled by:
- `supports_auto_limit` property
- `query_is_select_no_limit()` method
- `add_limit_to_query()` method
- `apply_auto_limit()` method

Sources: [redash/query_runner/__init__.py:286-327](), [redash/query_runner/pg.py:142]()

### Error Handling

SQL query runners implement consistent error handling:

1. Try to execute the query
2. Catch database-specific exceptions
3. Format error messages in a user-friendly way
4. Return both data (if available) and error information
5. Handle query cancellation for user interrupts and timeouts

```mermaid
sequenceDiagram
    participant Runner as "SQL Query Runner"
    participant DB as "Database"
    
    Runner->>DB: Execute Query
    
    alt Query Succeeds
        DB-->>Runner: Return Results
        Runner->>Runner: Format Data
        Runner-->>API: Return {data, error=None}
    else Database Error
        DB-->>Runner: Raise Database Exception
        Runner->>Runner: Format Error Message
        Runner-->>API: Return {data=None, error=message}
    else Query Timeout/Interrupt
        Runner->>DB: Cancel Query
        Runner->>Runner: Propagate Exception
    end
```

Sources: [redash/query_runner/pg.py:266-298](), [redash/query_runner/mysql.py:176-194]()

### SSL Configuration

Many SQL query runners support secure connections via SSL with options for:
- Certificate verification
- Client certificates
- Custom CA certificates
- Different SSL modes (require, verify-ca, etc.)

Sources: [redash/query_runner/pg.py:115-138](), [redash/query_runner/mysql.py:86-114]()

## Advanced Features

### Authentication Methods

Query runners support various authentication methods:

1. **Basic Authentication**: Username and password
2. **IAM Authentication**: AWS Identity and Access Management (Redshift)
3. **Certificate-Based Authentication**: Client certificates
4. **Service-Specific Authentication**: Database-specific methods

Sources: [redash/query_runner/pg.py:413-540]()

### SSH Tunneling

Redash supports connecting to databases through SSH tunnels, which is implemented at the BaseQueryRunner level and works with all SQL query runners.

Sources: [redash/query_runner/__init__.py:488-522]()

## Integration with Redash

```mermaid
flowchart TD
    A["User Interface"] -->|"Query Request"| B["API"]
    B -->|"Execute Query"| C["Query Executor"]
    C -->|"get_query_runner()"| D["Query Runner Factory"]
    D -->|"Create instance"| E["SQL Query Runner"]
    E -->|"run_query()"| F["SQL Database"]
    F -->|"Results"| E
    E -->|"Formatted Data"| C
    C -->|"Store Results"| G["Query Results"]
    G -->|"Display Results"| A
```

SQL Query Runners integrate with the larger Redash system through:

1. **Query Execution Flow**: Part of the query execution pipeline
2. **Data Source Management**: Configured through the Redash UI
3. **Result Processing**: Format results for visualization
4. **Schema Information**: Provide metadata for query editor
5. **Error Reporting**: Consistent error handling and reporting

Sources: [redash/query_runner/__init__.py:408-433]()

## Development and Extension

To create a new SQL Query Runner:

1. Subclass `BaseSQLQueryRunner`
2. Implement required methods:
   - `configuration_schema()` 
   - `type()`
   - `enabled()`
   - `_get_tables()`
   - `run_query()`
3. Define type mappings for the database
4. Register the class using `register(YourQueryRunner)`

For more details on creating custom query runners, see [Creating Custom Query Runners](#3.3).

Sources: [redash/query_runner/__init__.py:269-327](), [redash/query_runner/pg.py:141-298]()

---

# Page: NoSQL and API Query Runners

# NoSQL and API Query Runners

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/app/assets/images/db-logos/drill.png](client/app/assets/images/db-logos/drill.png)
- [client/app/assets/images/db-logos/excel.png](client/app/assets/images/db-logos/excel.png)
- [client/app/components/queries/SchemaBrowser.jsx](client/app/components/queries/SchemaBrowser.jsx)
- [client/app/components/queries/editor-components/editorComponents.js](client/app/components/queries/editor-components/editorComponents.js)
- [client/app/components/queries/editor-components/index.js](client/app/components/queries/editor-components/index.js)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [redash/handlers/data_sources.py](redash/handlers/data_sources.py)
- [redash/query_runner/athena.py](redash/query_runner/athena.py)
- [redash/query_runner/big_query.py](redash/query_runner/big_query.py)
- [redash/query_runner/csv.py](redash/query_runner/csv.py)
- [redash/query_runner/excel.py](redash/query_runner/excel.py)
- [redash/query_runner/google_analytics.py](redash/query_runner/google_analytics.py)
- [redash/query_runner/google_spreadsheets.py](redash/query_runner/google_spreadsheets.py)
- [redash/query_runner/jql.py](redash/query_runner/jql.py)
- [redash/query_runner/query_results.py](redash/query_runner/query_results.py)
- [redash/utils/configuration.py](redash/utils/configuration.py)
- [redash/utils/requests_session.py](redash/utils/requests_session.py)
- [tests/handlers/test_data_sources.py](tests/handlers/test_data_sources.py)
- [tests/models/test_data_sources.py](tests/models/test_data_sources.py)
- [tests/query_runner/test_athena.py](tests/query_runner/test_athena.py)
- [tests/query_runner/test_drill.py](tests/query_runner/test_drill.py)
- [tests/query_runner/test_google_spreadsheets.py](tests/query_runner/test_google_spreadsheets.py)
- [tests/query_runner/test_http.py](tests/query_runner/test_http.py)
- [tests/query_runner/test_jql.py](tests/query_runner/test_jql.py)
- [tests/query_runner/test_query_results.py](tests/query_runner/test_query_results.py)
- [tests/query_runner/test_utils.py](tests/query_runner/test_utils.py)
- [tests/test_configuration.py](tests/test_configuration.py)

</details>



This document explains the query runners for NoSQL databases, APIs, and file-based data sources in Redash. Unlike SQL query runners, which interact with relational databases using standard SQL syntax (see [SQL Database Query Runners](#3.1)), the query runners covered here interact with a variety of non-SQL data sources using their native query languages or APIs.

## Architecture Overview

Redash's query runner system provides a flexible framework for connecting to various data sources. NoSQL and API query runners extend the base classes defined in the core of Redash and implement specific methods to handle the unique requirements of each data source.

```mermaid
classDiagram
    class BaseQueryRunner {
        +run_query(query, user)
        +get_schema()
        +test_connection()
        +configuration_schema()
        +name()
        +type()
        +enabled()
    }
    
    class BaseSQLQueryRunner {
        +run_query(query, user)
        +fetch_columns(columns)
    }
    
    class BaseHTTPQueryRunner {
        +get_response(url, params)
        +get_auth()
        +response_error
    }
    
    BaseQueryRunner <|-- BaseSQLQueryRunner
    BaseQueryRunner <|-- BaseHTTPQueryRunner
    
    BaseQueryRunner <|-- MongoDB
    BaseQueryRunner <|-- QueryResults
    BaseSQLQueryRunner <|-- BigQuery
    BaseSQLQueryRunner <|-- GoogleAnalytics
    BaseHTTPQueryRunner <|-- JRAQJL
    BaseQueryRunner <|-- GoogleSpreadsheet
    BaseQueryRunner <|-- CSV
    BaseQueryRunner <|-- Excel
    BaseQueryRunner <|-- Athena
```

Sources: [redash/query_runner/big_query.py](file path citation), [redash/query_runner/athena.py](file path citation), [redash/query_runner/google_spreadsheets.py](file path citation), [redash/query_runner/jql.py](file path citation)

## Query Runner Registration

All query runners in Redash register themselves with the system to be discovered and used. The registration process makes them available in the UI when users add new data sources.

```mermaid
sequenceDiagram
    participant QueryRunner as "Query Runner Class"
    participant Registry as "Query Runner Registry"
    participant UI as "Redash UI"
    participant Handler as "DataSourceTypeListResource"

    QueryRunner->>Registry: register(QueryRunner)
    Note over QueryRunner,Registry: Occurs at module import time
    
    UI->>Handler: GET /api/data_sources/types
    Handler->>Registry: Get all registered query runners
    Registry-->>Handler: Return query runner metadata
    Handler-->>UI: Display available data source types
```

Sources: [redash/handlers/data_sources.py:31-34](file path citation), [redash/query_runner/csv.py:114-115](file path citation), [redash/query_runner/excel.py:113-114](file path citation)

## Document-Based NoSQL Query Runners

### MongoDB

Redash supports MongoDB as a NoSQL data source, allowing users to write MongoDB queries in JSON format.

Key features:
- Supports MongoDB's query language
- Parses and flattens document structure into tabular results
- Handles authentication and connection pooling

## API-Based Query Runners

API-based query runners connect to web services and APIs, transforming API responses into tabular data for visualization.

```mermaid
flowchart TD
    subgraph "API Query Flow"
        A["User Input (Query)"] --> B["Parse Query Parameters"]
        B --> C["Create API Request"]
        C --> D["Execute API Call"]
        D --> E["Parse API Response"]
        E --> F["Convert to Tabular Format"]
        F --> G["Return Results"]
    end
```

### Google Analytics

The Google Analytics query runner allows users to query their Google Analytics data directly from Redash.

```python
# Example Google Analytics query in Redash
{
  "ids": "ga:123456789",
  "start-date": "30daysAgo",
  "end-date": "yesterday",
  "metrics": "ga:sessions,ga:pageviews",
  "dimensions": "ga:date"
}
```

Key characteristics:
- Supports Google Analytics API query parameters
- Authenticates using Service Account credentials or Application Default Credentials (ADC)
- Automatically transforms Google Analytics date formats into standardized datetime objects
- Supports both regular analytics (ga:) and Multi-Channel Funnel (mcf:) metrics

Sources: [redash/query_runner/google_analytics.py:39-86](file path citation), [redash/query_runner/google_analytics.py:89-193](file path citation)

### Google Spreadsheets

The Google Spreadsheets query runner enables querying data from Google Sheets.

```
# Example query format
spreadsheet_key|worksheet_index
# or
spreadsheet_key|"worksheet_title"
```

Key features:
- Connects to Google Sheets using service account authentication
- Parses worksheets into columnar data
- Automatically detects data types (string, number, date, boolean)
- Supports multiple worksheets within the same spreadsheet

Sources: [redash/query_runner/google_spreadsheets.py:94-149](file path citation), [redash/query_runner/google_spreadsheets.py:190-269](file path citation)

### JIRA JQL

The JIRA JQL query runner allows users to query JIRA issues using JQL (JIRA Query Language).

```json
# Example JIRA JQL query
{
  "queryType": "select",
  "jql": "project = DEMO AND created >= -30d",
  "fieldMapping": {
    "summary": "ticket_summary",
    "status.name": "ticket_status"
  }
}
```

Key features:
- Supports JQL for filtering issues
- Provides field mapping for customizing output column names
- Handles complex nested objects in JIRA's JSON response
- Paginates through results for large result sets

Sources: [redash/query_runner/jql.py:35-144](file path citation), [redash/query_runner/jql.py:146-202](file path citation)

## File-Based Query Runners

File-based query runners allow accessing data stored in various file formats, typically located on remote servers.

### CSV

The CSV query runner enables querying data from CSV files accessible via URLs.

```yaml
# Example CSV query
url: https://example.com/data.csv
user-agent: Mozilla/5.0
delimiter: ','
encoding: utf-8
```

Key features:
- Fetches CSV files from URLs
- Handles various CSV formats and options
- Uses pandas for CSV parsing and data type detection
- Converts data into Redash's columnar format

Sources: [redash/query_runner/csv.py:23-115](file path citation)

### Excel

The Excel query runner enables querying data from Excel files accessible via URLs.

```yaml
# Example Excel query
url: https://example.com/data.xlsx
user-agent: Mozilla/5.0
sheet_name: 'Sheet1'
```

Key features:
- Fetches Excel files from URLs
- Supports various Excel formats (xls, xlsx)
- Uses pandas for Excel parsing and data type detection
- Handles multiple sheets within the same workbook

Sources: [redash/query_runner/excel.py:24-114](file path citation)

## Special Query Runners

### Query Results

The Query Results query runner allows users to query the results of previously executed queries, enabling the creation of query chains and data transformations.

```sql
-- Example query
SELECT
  a.column1,
  b.column2
FROM query_123 a
JOIN query_456 b ON a.id = b.id
```

Key features:
- Creates temporary SQLite database with query results
- Supports querying cached results with `cached_query_123`
- Enables joining multiple query results
- Supports parameterized queries with `param_query_123_{param=value}`

Sources: [redash/query_runner/query_results.py:31-216](file path citation)

## Data Type Mapping

Each query runner is responsible for mapping source-specific data types to Redash's internal type system. This enables consistent visualization and filtering across all data sources.

```mermaid
flowchart LR
    subgraph "Source Types"
        S1["String/Text Types"]
        S2["Numeric Types"]
        S3["Boolean Types"]
        S4["Date/Time Types"]
        S5["Complex Types"]
    end

    subgraph "Redash Types"
        R1["TYPE_STRING"]
        R2["TYPE_INTEGER"]
        R3["TYPE_FLOAT"]
        R4["TYPE_BOOLEAN"]
        R5["TYPE_DATETIME"]
        R6["TYPE_DATE"]
    end

    S1 --> R1
    S2 --> R2
    S2 --> R3
    S3 --> R4
    S4 --> R5
    S4 --> R6
    S5 --> R1
```

Redash defines the following standard types:
- `TYPE_STRING`: Text and string data, including serialized complex types
- `TYPE_INTEGER`: Whole numbers
- `TYPE_FLOAT`: Decimal numbers
- `TYPE_BOOLEAN`: True/false values
- `TYPE_DATETIME`: Date and time values
- `TYPE_DATE`: Date values without time

Sources: [redash/query_runner/athena.py:31-46](file path citation), [redash/query_runner/google_analytics.py:30-36](file path citation)

## Configuration and Authentication

NoSQL and API query runners typically require specific configuration for authentication and connection parameters. These configurations are defined by the `configuration_schema` method.

```mermaid
flowchart TD
    subgraph "Authentication Methods"
        A1["API Keys"]
        A2["OAuth"]
        A3["Username/Password"]
        A4["Service Account JSON"]
        A5["IAM Roles (AWS)"]
    end

    subgraph "Query Runner Configuration"
        C1["configuration_schema()"]
        C2["test_connection()"]
        C3["run_query()"]
    end

    A1 --> C1
    A2 --> C1
    A3 --> C1
    A4 --> C1
    A5 --> C1
    
    C1 --> C2
    C2 --> C3
```

For example, the Google Spreadsheets query runner supports authentication using a Service Account JSON key file:

```python
# Configuration schema from Google Spreadsheets
{
    "type": "object",
    "properties": {
        "jsonKeyFile": {
            "type": "string", 
            "title": "JSON Key File (ADC is used if omitted)"
        }
    },
    "required": [],
    "secret": ["jsonKeyFile"]
}
```

Sources: [redash/query_runner/google_spreadsheets.py:209-216](file path citation), [redash/query_runner/athena.py:62-153](file path citation)

## HTTP-Based Query Runners

Many of the API-based query runners extend the BaseHTTPQueryRunner class, which provides common functionality for making HTTP requests.

```mermaid
classDiagram
    class BaseHTTPQueryRunner {
        +get_response(url, params)
        +get_auth()
        +response_error
        +requires_authentication
        +url_title
        +username_title
        +password_title
    }
    
    BaseHTTPQueryRunner <|-- JRAQJL
    
    class JRAQJL {
        +noop_query
        +run_query(query, user)
    }
```

Key features:
- Handles HTTP errors and timeouts
- Manages authentication credentials
- Provides consistent error handling across HTTP-based data sources

Sources: [redash/query_runner/jql.py:146-202](file path citation)

## Result Processing Flow

The general flow for processing results in NoSQL and API query runners follows this pattern:

```mermaid
sequenceDiagram
    participant User
    participant FrontEnd as "Redash Frontend"
    participant QueryRunner as "Query Runner"
    participant DataSource as "Data Source"
    
    User->>FrontEnd: Execute Query
    FrontEnd->>QueryRunner: run_query(query, user)
    QueryRunner->>DataSource: Make request with parameters
    DataSource-->>QueryRunner: Return response
    
    alt Success
        QueryRunner->>QueryRunner: Transform response to tabular format
        QueryRunner-->>FrontEnd: Return {columns, rows}
    else Error
        QueryRunner-->>FrontEnd: Return error message
    end
    
    FrontEnd-->>User: Display results or error
```

Most NoSQL and API query runners need to transform complex, nested responses into the tabular format (columns and rows) required by Redash. This often involves flattening nested structures, detecting data types, and normalizing field names.

Sources: [redash/query_runner/jql.py:35-96](file path citation), [redash/query_runner/google_analytics.py:39-86](file path citation)

## Schema Discovery

Some NoSQL and API data sources support schema discovery, allowing Redash to display the available tables and fields. However, many of these sources have dynamic or flexible schemas that make discovery challenging.

For those that support it, the `get_schema` method returns a list of tables and their columns:

```python
[
    {
        "name": "collection_name",
        "columns": [
            {"name": "field1", "type": "string"},
            {"name": "field2", "type": "integer"}
        ]
    }
]
```

In the case of APIs or file-based sources that don't have a fixed schema, the `get_schema` method may raise a `NotSupported` exception.

Sources: [redash/query_runner/csv.py:111-112](file path citation), [redash/query_runner/excel.py:109-110](file path citation), [redash/query_runner/google_spreadsheets.py:128-149](file path citation)

## Conclusion

NoSQL and API query runners extend Redash's capabilities beyond traditional SQL databases, enabling users to connect to a wide variety of data sources. These query runners follow consistent patterns for configuration, execution, and result processing, but each implements specific logic to handle the unique requirements of its data source.

To create custom query runners for additional data sources, see [Creating Custom Query Runners](#3.3).

---

# Page: Creating Custom Query Runners

# Creating Custom Query Runners

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/release_manager.py](bin/release_manager.py)
- [client/app/assets/images/db-logos/drill.png](client/app/assets/images/db-logos/drill.png)
- [client/app/assets/images/db-logos/excel.png](client/app/assets/images/db-logos/excel.png)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [redash/query_runner/__init__.py](redash/query_runner/__init__.py)
- [redash/query_runner/big_query.py](redash/query_runner/big_query.py)
- [redash/query_runner/csv.py](redash/query_runner/csv.py)
- [redash/query_runner/elasticsearch.py](redash/query_runner/elasticsearch.py)
- [redash/query_runner/excel.py](redash/query_runner/excel.py)
- [redash/query_runner/google_analytics.py](redash/query_runner/google_analytics.py)
- [redash/query_runner/google_spreadsheets.py](redash/query_runner/google_spreadsheets.py)
- [redash/query_runner/graphite.py](redash/query_runner/graphite.py)
- [redash/query_runner/jql.py](redash/query_runner/jql.py)
- [redash/query_runner/mongodb.py](redash/query_runner/mongodb.py)
- [redash/query_runner/mysql.py](redash/query_runner/mysql.py)
- [redash/query_runner/pg.py](redash/query_runner/pg.py)
- [redash/query_runner/python.py](redash/query_runner/python.py)
- [redash/query_runner/query_results.py](redash/query_runner/query_results.py)
- [redash/query_runner/script.py](redash/query_runner/script.py)
- [redash/query_runner/sqlite.py](redash/query_runner/sqlite.py)
- [redash/query_runner/url.py](redash/query_runner/url.py)
- [redash/utils/human_time.py](redash/utils/human_time.py)
- [redash/utils/requests_session.py](redash/utils/requests_session.py)
- [tests/query_runner/__init__.py](tests/query_runner/__init__.py)
- [tests/query_runner/test_drill.py](tests/query_runner/test_drill.py)
- [tests/query_runner/test_google_spreadsheets.py](tests/query_runner/test_google_spreadsheets.py)
- [tests/query_runner/test_http.py](tests/query_runner/test_http.py)
- [tests/query_runner/test_jql.py](tests/query_runner/test_jql.py)
- [tests/query_runner/test_mongodb.py](tests/query_runner/test_mongodb.py)
- [tests/query_runner/test_python.py](tests/query_runner/test_python.py)
- [tests/query_runner/test_query_results.py](tests/query_runner/test_query_results.py)
- [tests/query_runner/test_script.py](tests/query_runner/test_script.py)
- [tests/query_runner/test_utils.py](tests/query_runner/test_utils.py)

</details>



This page provides a comprehensive guide to creating custom query runners in Redash. A query runner is a component that allows Redash to connect to various data sources, execute queries against them, and process the results into a standardized format for visualization. This guide covers the architecture of query runners, the base classes available, how to implement required methods, and how to register your custom query runner with Redash.

For information about existing query runners, see [SQL Database Query Runners](#3.1) and [NoSQL and API Query Runners](#3.2).

## Query Runner Architecture

Query runners are a core component of the Redash system that enable connectivity to a wide variety of data sources. Each query runner is responsible for connecting to a specific type of data source, executing queries against it, and transforming the results into a standardized format that Redash can display.

```mermaid
flowchart TB
    subgraph "Redash System"
        API["API Layer"]
        Models["Data Models"]
        QueryRunnerRegistry["Query Runner Registry"]
        Workers["Background Workers"]
        
        subgraph "Query Runners"
            BaseQueryRunner["BaseQueryRunner"]
            BaseSQLQueryRunner["BaseSQLQueryRunner"]
            BaseHTTPQueryRunner["BaseHTTPQueryRunner"]
            
            PostgreSQL["PostgreSQL"]
            MySQL["MySQL"]
            MongoDB["MongoDB"]
            Python["Python"]
            CustomRunner["Your Custom Runner"]
            
            BaseQueryRunner --> BaseSQLQueryRunner
            BaseQueryRunner --> BaseHTTPQueryRunner
            BaseSQLQueryRunner --> PostgreSQL
            BaseSQLQueryRunner --> MySQL
            BaseQueryRunner --> MongoDB
            BaseQueryRunner --> Python
            BaseQueryRunner --> CustomRunner
        end
        
        API --> QueryRunnerRegistry
        Workers --> QueryRunnerRegistry
        QueryRunnerRegistry --> QueryRunners
    end
    
    subgraph "Data Sources"
        SQLDB["SQL Databases"]
        NoSQLDB["NoSQL Databases"]
        APIs["APIs & Services"]
        CustomDS["Custom Data Source"]
    end
    
    PostgreSQL --> SQLDB
    MySQL --> SQLDB
    MongoDB --> NoSQLDB
    Python --> APIs
    CustomRunner --> CustomDS
```

Sources: [redash/query_runner/__init__.py:116-192](), [redash/query_runner/__init__.py:269-328](), [redash/query_runner/__init__.py:330-371]()

## Base Classes

Redash provides several base classes that you can extend to create your custom query runner. Each base class provides different functionality suited for different types of data sources.

### BaseQueryRunner

This is the fundamental class that all query runners inherit from. It provides the basic structure and interface that Redash expects.

Key methods and properties include:

| Method/Property | Description | Required? |
|----------------|-------------|-----------|
| `__init__(configuration)` | Constructor that initializes with configuration | Already implemented |
| `enabled()` | Class method that returns whether the runner is available | Yes |
| `configuration_schema()` | Class method that defines configuration UI | Yes |
| `name()` | Class method that returns display name | Already implemented |
| `type()` | Class method that returns type identifier | Already implemented |
| `run_query(query, user)` | Executes a query and returns results | Yes |
| `test_connection()` | Tests if the connection to data source works | Yes |
| `get_schema()` | Returns schema information about the data source | Optional |

Sources: [redash/query_runner/__init__.py:116-266]()

### BaseSQLQueryRunner

Extends `BaseQueryRunner` and provides additional functionality for SQL-based data sources.

Key additional features:

| Method/Property | Description |
|----------------|-------------|
| `get_schema()` | Implemented to fetch schema from SQL databases |
| `query_is_select_no_limit()` | Checks if a query is a SELECT without LIMIT |
| `add_limit_to_query()` | Adds a LIMIT clause to a query |
| `apply_auto_limit()` | Applies LIMIT automatically for large result sets |

Sources: [redash/query_runner/__init__.py:269-328]()

### BaseHTTPQueryRunner

Extends `BaseQueryRunner` and provides functionality for HTTP-based data sources like APIs.

Key additional features:

| Method/Property | Description |
|----------------|-------------|
| `get_response()` | Makes HTTP requests with error handling |
| `get_auth()` | Retrieves authentication configuration |

Sources: [redash/query_runner/__init__.py:330-371]()

## Query Execution Flow

The following diagram illustrates how a query flows through a query runner:

```mermaid
sequenceDiagram
    participant User
    participant Redash as Redash Frontend
    participant API as Redash API
    participant QR as Query Runner
    participant DS as Data Source
    
    User->>Redash: Submit query
    Redash->>API: POST /api/query_results
    API->>QR: run_query(query, user)
    
    QR->>QR: Parse query
    QR->>QR: Validate query
    QR->>DS: Connect and execute query
    DS-->>QR: Return raw results
    QR->>QR: Transform results to standard format
    QR-->>API: Return formatted results
    API-->>Redash: Return query results
    Redash-->>User: Display results
```

Sources: [redash/query_runner/__init__.py:212-214](), [redash/query_runner/big_query.py:332-367](), [redash/query_runner/pg.py:266-298](), [redash/query_runner/mongodb.py:293-394]()

## Creating a Custom Query Runner

### Step 1: Choose a Base Class

Select the appropriate base class for your data source:
- `BaseSQLQueryRunner` for SQL databases
- `BaseHTTPQueryRunner` for REST APIs or HTTP services
- `BaseQueryRunner` for everything else

### Step 2: Define Your Class

Create a new Python file in the `redash/query_runner` directory:

```python
from redash.query_runner import BaseQueryRunner, register

class MyCustomQueryRunner(BaseQueryRunner):
    # Implementation here
```

### Step 3: Implement Required Methods

At minimum, you need to implement the following methods:

#### `enabled()`

This class method should return `True` if all dependencies for the query runner are installed:

```python
@classmethod
def enabled(cls):
    try:
        import required_dependency
        return True
    except ImportError:
        return False
```

#### `configuration_schema()`

This class method defines the configuration UI for your query runner:

```python
@classmethod
def configuration_schema(cls):
    return {
        "type": "object",
        "properties": {
            "host": {"type": "string", "title": "Host"},
            "port": {"type": "number", "default": 1234},
            "username": {"type": "string"},
            "password": {"type": "string"},
            "database": {"type": "string"}
        },
        "required": ["host", "username", "password", "database"],
        "secret": ["password"]
    }
```

#### `run_query()`

This method executes the query and returns the results:

```python
def run_query(self, query, user):
    try:
        # Connect to your data source
        # Execute the query
        # Transform the results into the expected format
        data = {
            "columns": columns,
            "rows": rows
        }
        return data, None
    except Exception as e:
        return None, str(e)
```

#### `test_connection()`

This method tests the connection to your data source:

```python
def test_connection(self):
    try:
        # Test connection to your data source
        # If successful, return nothing
        # If unsuccessful, raise an exception
    except Exception as e:
        raise Exception(f"Connection test failed: {e}")
```

Sources: [redash/query_runner/__init__.py:204-207](), [redash/query_runner/__init__.py:127-139](), [redash/query_runner/__init__.py:192-195](), [redash/query_runner/__init__.py:212-214]()

### Step 4: Result Formatting

Query results must be returned in a specific format:

```python
{
    "columns": [
        {"name": "column_name", "friendly_name": "Column Name", "type": TYPE_STRING},
        # More columns...
    ],
    "rows": [
        {"column_name": "value1", "another_column": 123},
        # More rows...
    ]
}
```

Redash supports the following column types:

| Type Constant | Description |
|--------------|------------|
| `TYPE_INTEGER` | Integer numbers |
| `TYPE_FLOAT` | Floating point numbers |
| `TYPE_BOOLEAN` | Boolean values |
| `TYPE_STRING` | Text strings |
| `TYPE_DATETIME` | Date and time values |
| `TYPE_DATE` | Date values |

Sources: [redash/query_runner/__init__.py:40-46](), [redash/query_runner/mongodb.py:113-131](), [redash/query_runner/big_query.py:257-261]()

### Step 5: Type Mapping

You'll need to map data types from your data source to Redash types:

```python
types_map = {
    "integer": TYPE_INTEGER,
    "float": TYPE_FLOAT,
    "boolean": TYPE_BOOLEAN,
    "string": TYPE_STRING,
    "datetime": TYPE_DATETIME,
    "date": TYPE_DATE,
}
```

Sources: [redash/query_runner/pg.py:33-55](), [redash/query_runner/big_query.py:35-43](), [redash/query_runner/mongodb.py:35-42]()

### Step 6: Register Your Query Runner

Finally, register your query runner at the end of your Python file:

```python
register(MyCustomQueryRunner)
```

Sources: [redash/query_runner/__init__.py:411-425](), [redash/query_runner/big_query.py:370](), [redash/query_runner/pg.py:548-551]()

## Example: Simple API Query Runner

Below is a simplified example of a custom query runner for a JSON API:

```python
from redash.query_runner import BaseHTTPQueryRunner, register

class SimpleAPIQueryRunner(BaseHTTPQueryRunner):
    @classmethod
    def name(cls):
        return "Simple API"
        
    @classmethod
    def enabled(cls):
        return True
        
    @classmethod
    def configuration_schema(cls):
        return {
            "type": "object",
            "properties": {
                "url": {"type": "string", "title": "API URL"},
                "api_key": {"type": "string", "title": "API Key"},
            },
            "required": ["url", "api_key"],
            "secret": ["api_key"]
        }
        
    def run_query(self, query, user):
        try:
            url = f"{self.configuration['url']}{query}"
            headers = {"Authorization": f"Bearer {self.configuration['api_key']}"}
            
            response, error = self.get_response(url, http_method="get", headers=headers)
            
            if error:
                return None, error
                
            # Parse JSON response
            json_data = response.json()
            
            # Extract columns and rows
            columns = []
            for column_name in json_data[0].keys():
                columns.append({"name": column_name, "friendly_name": column_name, "type": "string"})
                
            return {"columns": columns, "rows": json_data}, None
        except Exception as e:
            return None, str(e)
            
register(SimpleAPIQueryRunner)
```

## Advanced Features

### Schema Discovery

Implementing `get_schema()` allows Redash to display the available tables and fields:

```python
def get_schema(self, get_stats=False):
    schema = {}
    
    # Query your data source for schema information
    # Fill in the schema dictionary with tables and columns
    
    return schema.values()
```

Sources: [redash/query_runner/pg.py:206-250](), [redash/query_runner/mongodb.py:278-291]()

### Query Annotations

Query runners can annotate queries with additional information:

```python
def annotate_query(self, query, metadata):
    if not self.should_annotate_query:
        return query
        
    annotation = ", ".join([f"{k}: {v}" for k, v in metadata.items()])
    return f"/* {annotation} */ {query}"
```

Sources: [redash/query_runner/__init__.py:196-202](), [redash/query_runner/pg.py:364-374]()

## Integration into Redash

This diagram shows how custom query runners are integrated into the Redash system:

```mermaid
flowchart TB
    subgraph "Query Runner Lifecycle"
        Init["Initialize Redash"]
        Import["Import query_runners module"]
        Register["Register all enabled query runners"]
        Config["User configures data source"]
        Instantiate["Instantiate query runner with config"]
        Execute["Execute query with query runner"]
        
        Init --> Import
        Import --> Register
        Register --> Config
        Config --> Instantiate
        Instantiate --> Execute
    end
    
    subgraph "Query Runner Registry"
        QRDict["query_runners dictionary"]
        GetQR["get_query_runner function"]
        
        QRDict --> GetQR
    end
    
    Register --> QRDict
    Instantiate --> GetQR
```

Sources: [redash/query_runner/__init__.py:408-433](), [redash/query_runner/__init__.py:444-446]()

## Testing a Custom Query Runner

When developing a custom query runner, you should test:

1. **Connection**: Does `test_connection()` correctly validate the connection?
2. **Query Execution**: Does `run_query()` correctly execute queries?
3. **Error Handling**: Are errors properly caught and reported?
4. **Result Formatting**: Are results correctly transformed into Redash's format?

You can use Redash's existing test classes as examples:

Sources: [tests/query_runner/test_mongodb.py:18-107](), [tests/query_runner/test_google_spreadsheets.py:25-186]()

## Best Practices

1. **Error Handling**: Always catch exceptions and return clear error messages
2. **Type Validation**: Ensure proper type mapping between your data source and Redash
3. **Configuration**: Make the configuration schema intuitive and validate inputs
4. **Performance**: Be mindful of query execution time and result set size
5. **Security**: Handle credentials securely and don't expose sensitive information in logs
6. **Dependencies**: Clearly document any required dependencies

## Conclusion

Creating a custom query runner allows you to integrate Redash with virtually any data source. By extending the appropriate base class, implementing the required methods, and registering your query runner, you can enable Redash users to query, visualize, and create dashboards with data from your custom source.

Remember to follow good software development practices when creating your query runner, including thorough testing and clear documentation. With these guidelines, you should be well-equipped to extend Redash's capabilities to meet your specific needs.

---

# Page: Backend Services

# Backend Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [client/app/components/dashboards/dashboard-widget/VisualizationWidget.jsx](client/app/components/dashboards/dashboard-widget/VisualizationWidget.jsx)
- [client/app/pages/queries/QuerySource.jsx](client/app/pages/queries/QuerySource.jsx)
- [client/app/pages/queries/QueryView.jsx](client/app/pages/queries/QueryView.jsx)
- [client/app/pages/queries/components/QueryExecutionStatus.jsx](client/app/pages/queries/components/QueryExecutionStatus.jsx)
- [client/app/services/query-result.js](client/app/services/query-result.js)
- [migrations/versions/71477dadd6ef_favorites_unique_constraint.py](migrations/versions/71477dadd6ef_favorites_unique_constraint.py)
- [redash/handlers/api.py](redash/handlers/api.py)
- [redash/handlers/dashboards.py](redash/handlers/dashboards.py)
- [redash/handlers/favorites.py](redash/handlers/favorites.py)
- [redash/handlers/queries.py](redash/handlers/queries.py)
- [redash/handlers/query_results.py](redash/handlers/query_results.py)
- [redash/handlers/users.py](redash/handlers/users.py)
- [redash/models/users.py](redash/models/users.py)
- [redash/serializers/__init__.py](redash/serializers/__init__.py)
- [redash/settings/__init__.py](redash/settings/__init__.py)
- [redash/tasks/queries/__init__.py](redash/tasks/queries/__init__.py)
- [redash/tasks/queries/execution.py](redash/tasks/queries/execution.py)
- [redash/tasks/queries/maintenance.py](redash/tasks/queries/maintenance.py)
- [redash/tasks/worker.py](redash/tasks/worker.py)
- [redash/utils/sentry.py](redash/utils/sentry.py)
- [redash/worker.py](redash/worker.py)
- [redash/wsgi.py](redash/wsgi.py)
- [tests/handlers/test_dashboards.py](tests/handlers/test_dashboards.py)
- [tests/handlers/test_favorites.py](tests/handlers/test_favorites.py)
- [tests/handlers/test_queries.py](tests/handlers/test_queries.py)
- [tests/handlers/test_query_results.py](tests/handlers/test_query_results.py)
- [tests/handlers/test_users.py](tests/handlers/test_users.py)
- [tests/models/test_users.py](tests/models/test_users.py)
- [tests/tasks/test_queries.py](tests/tasks/test_queries.py)
- [tests/tasks/test_refresh_queries.py](tests/tasks/test_refresh_queries.py)
- [tests/tasks/test_refresh_schemas.py](tests/tasks/test_refresh_schemas.py)

</details>



This page documents the core backend services that power Redash, including the API layer, worker system, query execution pipeline, and related subsystems. For information about the query runner system that connects to data sources, see [Query Runner System](#3). For details about the frontend architecture, see [Frontend Architecture](#5).

## Architecture Overview

The Redash backend consists of several interconnected services that work together to provide data querying, visualization, and collaboration capabilities.

```mermaid
flowchart TB
    subgraph "API Layer"
        APIHandlers["API Handlers"]
        AuthSystem["Authentication System"]
        QueryAPI["Query API"]
        ResultsAPI["Query Results API"]
        DashboardAPI["Dashboard API"]
        UserAPI["User API"]
    end

    subgraph "Worker System"
        RQWorkers["RQ Workers"]
        QueryWorkers["Query Execution Workers"]
        ScheduledWorkers["Scheduled Tasks Workers"]
        MaintenanceWorkers["Maintenance Workers"]
    end

    subgraph "Storage"
        Redis[(Redis)]
        PostgreSQL[(PostgreSQL)]
    end

    subgraph "External"
        DataSources[(Data Sources)]
    end

    Client[Client Applications] --> APIHandlers
    
    APIHandlers --> AuthSystem
    APIHandlers --> QueryAPI
    APIHandlers --> ResultsAPI
    APIHandlers --> DashboardAPI
    APIHandlers --> UserAPI
    
    QueryAPI --> Redis
    ResultsAPI --> Redis
    ResultsAPI --> PostgreSQL
    
    Redis --> RQWorkers
    RQWorkers --> QueryWorkers
    RQWorkers --> ScheduledWorkers
    RQWorkers --> MaintenanceWorkers
    
    QueryWorkers --> DataSources
    QueryWorkers --> PostgreSQL
    
    ScheduledWorkers --> QueryWorkers
    MaintenanceWorkers --> PostgreSQL
    
    AuthSystem --> PostgreSQL
    AuthSystem --> Redis
```

Sources: [redash/handlers/api.py](), [redash/worker.py](), [redash/tasks/queries/execution.py]()

## API Endpoints and Handlers

The Redash backend exposes a RESTful API through Flask. The API is organized into resource-based endpoints that handle different aspects of the application.

### Core API Resources

| Resource Type | Endpoint Pattern | Handler | Purpose |
|---------------|------------------|---------|---------|
| Queries | `/api/queries` | QueryListResource | List and create queries |
| Query | `/api/queries/<id>` | QueryResource | Get, update, or delete a query |
| Query Results | `/api/query_results` | QueryResultListResource | Execute queries and retrieve results |
| Jobs | `/api/jobs/<id>` | JobResource | Monitor status of asynchronous jobs |
| Dashboards | `/api/dashboards` | DashboardListResource | List and create dashboards |
| Dashboard | `/api/dashboards/<id>` | DashboardResource | Get, update, or delete a dashboard |
| Users | `/api/users` | UserListResource | List and create users |
| User | `/api/users/<id>` | UserResource | Get, update, or delete a user |

Sources: [redash/handlers/api.py](), [redash/handlers/queries.py](), [redash/handlers/query_results.py](), [redash/handlers/dashboards.py](), [redash/handlers/users.py]()

### API Registration System

Redash uses a custom Flask extension (`ApiExt`) to register API resources. The extension allows for organization-scoped routes that prepend organization slugs to routes in multi-org setups.

```python
api = ApiExt()
api.add_org_resource(QueryResource, "/api/queries/<query_id>", endpoint="query")
```

Sources: [redash/handlers/api.py:100-116]()

## Query Execution Pipeline

The query execution pipeline is a core component of Redash that manages the process of executing queries against data sources, storing results, and making them available to clients.

```mermaid
sequenceDiagram
    participant Client
    participant ResultsAPI as QueryResultListResource
    participant Redis
    participant Worker as QueryExecutor
    participant DataSource
    participant PostgreSQL

    Client->>ResultsAPI: POST /api/query_results
    ResultsAPI->>PostgreSQL: Check for cached results
    
    alt Cached result exists
        PostgreSQL-->>ResultsAPI: Return cached result
        ResultsAPI-->>Client: Return result data
    else No cache or cache expired
        ResultsAPI->>Redis: enqueue_query()
        Redis-->>ResultsAPI: Return job ID
        ResultsAPI-->>Client: Return job ID
        
        Client->>ResultsAPI: Poll /api/jobs/{job_id}
        
        Redis->>Worker: execute_query()
        Worker->>DataSource: run_query()
        DataSource-->>Worker: Return data
        Worker->>PostgreSQL: store_result()
        Worker->>Redis: Update job status
        
        ResultsAPI->>Redis: Check job status
        Redis-->>ResultsAPI: Return status
        
        alt Job completed
            ResultsAPI->>PostgreSQL: Get query results
            PostgreSQL-->>ResultsAPI: Return results
            ResultsAPI-->>Client: Return results
        else Job still running
            ResultsAPI-->>Client: Return status ("processing")
        end
    end
```

Sources: [redash/handlers/query_results.py:142-213](), [redash/tasks/queries/execution.py:32-134](), [client/app/services/query-result.js:103-114]()

### Query Result Caching

Results are cached based on:
- Query text hash
- Data source ID
- Optional max age parameter

When a query is submitted, Redash checks for a valid cached result before executing the query against the data source.

Sources: [redash/handlers/query_results.py:59-101]()

### Job Queuing System

The query execution pipeline uses Redis Queue (RQ) for job management:

1. `enqueue_query()` creates a job and places it in the appropriate queue
2. Query workers pick up the job and execute it
3. Results are stored in PostgreSQL
4. Job status is updated in Redis
5. Clients poll the job status until completion

Sources: [redash/tasks/queries/execution.py:32-124](), [redash/worker.py:15-36]()

## Worker System

Redash uses a background worker system built on RQ (Redis Queue) to handle asynchronous tasks.

### Worker Types

```mermaid
classDiagram
    class BaseWorker {
        +execute_job()
        +monitor_work_horse()
    }
    
    class StatsdRecordingWorker {
        +execute_job()
    }
    
    class HardLimitingWorker {
        +grace_period
        +soft_limit_exceeded()
        +enforce_hard_limit()
        +monitor_work_horse()
    }
    
    class RedashQueue {
        +enqueue_job()
    }
    
    BaseWorker <|-- StatsdRecordingWorker
    StatsdRecordingWorker <|-- HardLimitingWorker
    
    class Job {
        +String id
        +execute()
        +get_status()
    }
    
    class CancellableJob {
        +Boolean is_cancelled
        +cancel()
    }
    
    Job <|-- CancellableJob
```

Sources: [redash/worker.py](), [redash/tasks/worker.py]()

### Queue Structure

Redash uses several queues for different types of tasks:

| Queue Name | Purpose |
|------------|---------|
| `queries` | Ad-hoc query execution |
| `scheduled_queries` | Scheduled query refreshes |
| `schemas` | Data source schema refreshes |
| `default` | General tasks |
| `emails` | Email notifications |
| `periodic` | Periodic maintenance tasks |

Sources: [redash/worker.py:10-12]()

### Job Types

The key job types include:

1. **Query Execution**: Runs queries against data sources
2. **Query Refresh**: Periodically refreshes scheduled queries
3. **Schema Refresh**: Updates data source schemas
4. **Query Results Cleanup**: Removes old query results
5. **Alert Checking**: Evaluates alert conditions and sends notifications

Sources: [redash/tasks/queries/execution.py](), [redash/tasks/queries/maintenance.py]()

### Worker Implementation Features

#### Hard Limiting

The `HardLimitingWorker` class enforces strict time limits on query execution:

- Soft limit: Enforced by the work horse process
- Hard limit: Enforced by the parent worker
- Grace period: Extra time allowed before killing the work horse

This prevents runaway queries from blocking the worker indefinitely.

Sources: [redash/worker.py:74-187]()

#### Job Cancellation

The `CancellableJob` class extends RQ's Job to support cancellation:

- Jobs can be cancelled through the API
- Cancelled jobs are marked as such in Redis
- Workers check for cancellation and terminate the job

Sources: [redash/worker.py:25-35](), [redash/handlers/query_results.py:399-413]()

## Query Scheduling and Maintenance

Redash includes several maintenance tasks that run on a schedule to keep the system running smoothly.

### Scheduled Query Refresh

The `refresh_queries()` function identifies outdated scheduled queries and enqueues them for execution.

Key features:
- Respects data source pause status
- Applies default parameter values 
- Applies auto-limit settings
- Handles parameter validation errors

Sources: [redash/tasks/queries/maintenance.py:32-116]()

### Query Result Cleanup

The `cleanup_query_results()` function removes old query results that are no longer needed:

- Removes results not referenced by any query
- Respects configured max age for results
- Processes results in batches

Sources: [redash/tasks/queries/maintenance.py:119-145]()

### Schema Refresh

The `refresh_schemas()` function updates the schema information for all active data sources.

Sources: [redash/tasks/queries/maintenance.py:226-233]()

## Error Handling and Monitoring

Redash includes several mechanisms for error handling and monitoring:

### Job Failure Tracking

For scheduled queries:
- Failed queries are tracked in the database
- Failure count is incremented
- Success resets the failure count
- Failure notifications are sent if configured

Sources: [redash/tasks/queries/execution.py:228-241]()

### Statsd Metrics

The worker system includes Statsd integration for monitoring:

- Job creation rates
- Job execution rates
- Job success/failure rates
- Execution time

Sources: [redash/worker.py:37-71]()

### Sentry Integration

Redash supports integration with Sentry for error tracking:

- Configurable through environment variables
- Filters out expected exceptions like QueryExecutionError
- Includes context information

Sources: [redash/utils/sentry.py]()

## Configuration

Backend services are configured through environment variables, with sensible defaults defined in the settings module.

### Core Configuration Settings

| Setting | Environment Variable | Default | Purpose |
|---------|---------------------|---------|---------|
| Redis URL | `REDASH_REDIS_URL` | `redis://localhost:6379/0` | Redis connection for general use |
| RQ Redis URL | `RQ_REDIS_URL` | Same as Redis URL | Redis connection for RQ |
| Database URL | `REDASH_DATABASE_URL` | `postgresql:///postgres` | PostgreSQL connection |
| Scheduled Query Time Limit | `REDASH_SCHEDULED_QUERY_TIME_LIMIT` | -1 (no limit) | Time limit for scheduled queries |
| Ad-hoc Query Time Limit | `REDASH_ADHOC_QUERY_TIME_LIMIT` | -1 (no limit) | Time limit for ad-hoc queries |
| Job Expiry Time | `REDASH_JOB_EXPIRY_TIME` | 3600 * 12 (12 hours) | Time to keep completed jobs |
| Query Results Cleanup | `REDASH_QUERY_RESULTS_CLEANUP_ENABLED` | `true` | Enable query results cleanup |
| Query Results Max Age | `REDASH_QUERY_RESULTS_CLEANUP_MAX_AGE` | 7 (days) | Maximum age for query results |

Sources: [redash/settings/__init__.py:20-46](), [redash/settings/__init__.py:204-221]()

### Worker Configuration

| Setting | Environment Variable | Default | Purpose |
|---------|---------------------|---------|---------|
| Log Format | `REDASH_RQ_WORKER_JOB_LOG_FORMAT` | (custom format) | Log format for worker jobs |
| Log Level | `REDASH_LOG_LEVEL` | `INFO` | Log level for workers |
| Job Default Failure TTL | `REDASH_JOB_DEFAULT_FAILURE_TTL` | 7 days | How long to keep failed jobs |

Sources: [redash/settings/__init__.py:210-227]()

### Query Runner Configuration

The backend services interface with query runners, which are configured separately. The list of enabled query runners is controlled by:

- `REDASH_ENABLED_QUERY_RUNNERS`: List of enabled query runners
- `REDASH_ADDITIONAL_QUERY_RUNNERS`: Additional custom query runners
- `REDASH_DISABLED_QUERY_RUNNERS`: Query runners to disable

Sources: [redash/settings/__init__.py:277-354]()

## Authentication and Authorization

The backend services include a comprehensive authentication and authorization system.

### Authentication Methods

- Password authentication (default)
- API key authentication
- LDAP authentication (optional)
- SAML authentication (optional)
- Remote user authentication (optional)

Sources: [redash/settings/__init__.py:55-201]()

### Permission System

The permission system controls access to resources:

- Group-based permissions
- Per-object permissions
- Permission checks in API handlers

Sources: [redash/handlers/users.py](), [redash/permissions.py]()

### User Management

The UserResource and UserListResource handlers provide user management capabilities:

- User creation
- User invitation
- Password reset
- Email verification
- API key regeneration

Sources: [redash/handlers/users.py:67-322]()

## Conclusion

The backend services of Redash form a robust system for executing queries, managing results, scheduling tasks, and providing API access to the application's features. The use of Redis Queue for background processing, coupled with a well-structured API, enables the system to handle queries against diverse data sources while maintaining responsiveness and fault tolerance.

---

# Page: Query Execution API

# Query Execution API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/app/components/dashboards/dashboard-widget/VisualizationWidget.jsx](client/app/components/dashboards/dashboard-widget/VisualizationWidget.jsx)
- [client/app/pages/queries/QuerySource.jsx](client/app/pages/queries/QuerySource.jsx)
- [client/app/pages/queries/QueryView.jsx](client/app/pages/queries/QueryView.jsx)
- [client/app/pages/queries/components/QueryExecutionStatus.jsx](client/app/pages/queries/components/QueryExecutionStatus.jsx)
- [client/app/services/query-result.js](client/app/services/query-result.js)
- [migrations/versions/71477dadd6ef_favorites_unique_constraint.py](migrations/versions/71477dadd6ef_favorites_unique_constraint.py)
- [redash/handlers/api.py](redash/handlers/api.py)
- [redash/handlers/dashboards.py](redash/handlers/dashboards.py)
- [redash/handlers/favorites.py](redash/handlers/favorites.py)
- [redash/handlers/queries.py](redash/handlers/queries.py)
- [redash/handlers/query_results.py](redash/handlers/query_results.py)
- [redash/handlers/users.py](redash/handlers/users.py)
- [redash/models/users.py](redash/models/users.py)
- [redash/serializers/__init__.py](redash/serializers/__init__.py)
- [redash/tasks/queries/__init__.py](redash/tasks/queries/__init__.py)
- [redash/tasks/queries/execution.py](redash/tasks/queries/execution.py)
- [redash/tasks/queries/maintenance.py](redash/tasks/queries/maintenance.py)
- [redash/tasks/worker.py](redash/tasks/worker.py)
- [redash/utils/sentry.py](redash/utils/sentry.py)
- [tests/handlers/test_dashboards.py](tests/handlers/test_dashboards.py)
- [tests/handlers/test_favorites.py](tests/handlers/test_favorites.py)
- [tests/handlers/test_queries.py](tests/handlers/test_queries.py)
- [tests/handlers/test_query_results.py](tests/handlers/test_query_results.py)
- [tests/handlers/test_users.py](tests/handlers/test_users.py)
- [tests/models/test_users.py](tests/models/test_users.py)
- [tests/tasks/test_queries.py](tests/tasks/test_queries.py)
- [tests/tasks/test_refresh_queries.py](tests/tasks/test_refresh_queries.py)
- [tests/tasks/test_refresh_schemas.py](tests/tasks/test_refresh_schemas.py)

</details>



The Query Execution API is the core interface for executing queries and retrieving their results in Redash. This page documents the API endpoints, execution flow, and key components involved in the query execution process. For information about the query runner system that connects to data sources, see [Query Runner System](#3).

## API Endpoints

The Query Execution API exposes several endpoints for executing queries and retrieving results:

### Query Result List Resource

**Endpoint**: `POST /api/query_results`

This endpoint allows you to execute a new query or retrieve recent results for a query. It accepts the following parameters:

- `query`: The query text to execute
- `data_source_id`: The ID of the data source to execute the query against
- `max_age`: Maximum age (in seconds) of cached results to use; set to 0 to always execute
- `parameters`: Key-value pairs of parameters to apply to the query
- `apply_auto_limit`: Boolean to toggle automatic LIMIT clause for SQL queries

#### Response

- If a cached result is available and not older than `max_age`, returns the cached result immediately
- If no cached result is available, enqueues a new query job and returns the job ID

Sources: [redash/handlers/query_results.py:143-188](redash/handlers/query_results.py:143-188)

### Query Result Resource

**Endpoint**: `POST /api/queries/<query_id>/results`

Executes a saved query with the specified ID. Parameters:

- `parameters`: Parameter values to apply to the query
- `max_age`: Maximum age (in seconds) of cached results to use

**Endpoint**: `GET /api/queries/<query_id>/results[.<filetype>]`

Retrieves the latest results for a query with the specified ID. The `filetype` can be:
- `json` (default)
- `csv`
- `xlsx`
- `tsv`

**Endpoint**: `GET /api/query_results/<query_result_id>[.<filetype>]`

Retrieves a specific query result by ID.

Sources: [redash/handlers/query_results.py:217-396](redash/handlers/query_results.py:217-396)

### Job Resource

**Endpoint**: `GET /api/jobs/<job_id>`

Retrieves information about a running query job:
- Status: waiting, processing, done, failed
- Query result ID (if complete)
- Error (if failed)

**Endpoint**: `DELETE /api/jobs/<job_id>`

Cancels a running query job.

Sources: [redash/handlers/query_results.py:399-413](redash/handlers/query_results.py:399-413)

## Query Execution Flow

### Query Execution Sequence Diagram

```mermaid
sequenceDiagram
    participant Client
    participant QueryResultsAPI as "QueryResults API"
    participant QueryResultModel as "QueryResult Model"
    participant RedisQueue as "Redis Queue"
    participant Worker as "RQ Worker"
    participant QueryExecutor as "QueryExecutor"
    participant DataSource as "Data Source"
    participant DB as "PostgreSQL Database"

    Client->>QueryResultsAPI: Execute Query (POST /api/query_results)
    QueryResultsAPI->>QueryResultModel: Check for cached results
    
    alt Cache Hit
        QueryResultModel->>DB: Fetch cached result
        DB->>QueryResultsAPI: Return cached result
        QueryResultsAPI->>Client: Return query result
    else Cache Miss
        QueryResultsAPI->>RedisQueue: Enqueue query job
        RedisQueue->>QueryResultsAPI: Return job ID
        QueryResultsAPI->>Client: Return job ID
        
        Client->>QueryResultsAPI: Poll job status (GET /api/jobs/{id})
        
        RedisQueue->>Worker: Execute query job
        Worker->>QueryExecutor: Execute query
        QueryExecutor->>DataSource: Run query
        DataSource->>QueryExecutor: Return data
        QueryExecutor->>DB: Store query result
        QueryExecutor->>RedisQueue: Update job status
        
        QueryResultsAPI->>RedisQueue: Check job status
        RedisQueue->>QueryResultsAPI: Return updated status
        alt Job Complete
            QueryResultsAPI->>DB: Fetch query result
            DB->>QueryResultsAPI: Return query result
            QueryResultsAPI->>Client: Return query result
        else Job Still Running
            QueryResultsAPI->>Client: Return job status
        end
    end
```

Sources: 
- [redash/handlers/query_results.py:58-113](redash/handlers/query_results.py:58-113)
- [redash/tasks/queries/execution.py:32-124](redash/tasks/queries/execution.py:32-124)
- [redash/tasks/queries/execution.py:174-264](redash/tasks/queries/execution.py:174-264)

### Key Components

#### Query Result Caching

Redash caches query results to improve performance. When a query is executed:

1. A hash is generated for the query text and data source
2. The system checks if a result exists for this hash and is not older than `max_age`
3. If a suitable cached result exists, it's returned immediately
4. Otherwise, a new query execution job is enqueued

The caching behavior can be controlled with the `max_age` parameter:
- `max_age = 0`: Always execute the query, ignoring cached results
- `max_age = -1`: Use any cached result regardless of age
- `max_age > 0`: Use cached results not older than the specified number of seconds

Sources: 
- [redash/handlers/query_results.py:80-84](redash/handlers/query_results.py:80-84)
- [redash/handlers/query_results.py:162-165](redash/handlers/query_results.py:162-165)
- [redash/handlers/query_results.py:255-259](redash/handlers/query_results.py:255-259)

#### Query Execution Process

The query execution process involves several components:

1. **QueryExecutor**: Orchestrates the execution of a query, including:
   - Annotating the query with metadata
   - Running the query against the data source
   - Handling timeouts and errors
   - Storing results

2. **Background Workers**: Execution happens asynchronously in background workers:
   - Jobs are queued in Redis using RQ (Redis Queue)
   - Workers pick up jobs and execute them
   - Job status is updated in Redis
   - Results are stored in PostgreSQL

3. **Automatic LIMIT**: For SQL-based data sources, Redash can apply an automatic LIMIT clause to prevent accidental loading of large datasets.

Sources:
- [redash/tasks/queries/execution.py:174-264](redash/tasks/queries/execution.py:174-264)
- [redash/tasks/worker.py:52-54](redash/tasks/worker.py:52-54)
- [redash/tasks/worker.py:74-189](redash/tasks/worker.py:74-189)

### Component Architecture

```mermaid
flowchart TB
    subgraph "Frontend"
        QueryResultService["QueryResult Service"]
        QueryView["Query View"]
        QuerySource["Query Source/Editor"]
    end

    subgraph "Backend API"
        QueryResultsAPI["QueryResultListResource"]
        QueryResultAPI["QueryResultResource"]
        JobAPI["JobResource"]
    end

    subgraph "Background Processing"
        RedisQueue["Redis Queue"]
        Worker["RQ Worker"]
        QueryExecutor["QueryExecutor"]
    end

    subgraph "Data Storage"
        PostgreSQL["PostgreSQL (Query Results)"]
    end

    subgraph "Data Sources"
        SQLDatasources["SQL Databases"]
        NoSQLDatasources["NoSQL Databases"]
        APIDatasources["API Data Sources"]
    end

    QueryView -->|"Executes Query"| QueryResultService
    QuerySource -->|"Executes Query"| QueryResultService
    
    QueryResultService -->|"POST /api/query_results"| QueryResultsAPI
    QueryResultService -->|"GET/POST /api/queries/{id}/results"| QueryResultAPI
    QueryResultService -->|"GET /api/jobs/{id}"| JobAPI
    
    QueryResultsAPI -->|"Enqueue Job"| RedisQueue
    QueryResultAPI -->|"Enqueue Job"| RedisQueue
    
    RedisQueue -->|"Execute Job"| Worker
    Worker -->|"Run Query"| QueryExecutor
    
    QueryExecutor -->|"Store Results"| PostgreSQL
    QueryExecutor -->|"Execute Query"| SQLDatasources
    QueryExecutor -->|"Execute Query"| NoSQLDatasources
    QueryExecutor -->|"Execute Query"| APIDatasources
    
    QueryResultsAPI -->|"Fetch Results"| PostgreSQL
    QueryResultAPI -->|"Fetch Results"| PostgreSQL
```

Sources:
- [redash/handlers/query_results.py](redash/handlers/query_results.py)
- [client/app/services/query-result.js](client/app/services/query-result.js)
- [redash/tasks/queries/execution.py](redash/tasks/queries/execution.py)

## Error Handling and Timeouts

### Timeouts

Redash implements multiple layers of timeout handling:

1. **Job Timeout**: Set based on the data source configuration and query type (scheduled vs. ad-hoc)
2. **Hard Limit**: Enforced by the worker, which will kill the query process if it exceeds the timeout
3. **Grace Period**: Additional 15 seconds after the timeout before forcefully killing the process

If a query exceeds its timeout, it's marked as failed with a timeout message.

Sources:
- [redash/tasks/worker.py:74-189](redash/tasks/worker.py:74-189)
- [redash/tasks/queries/execution.py:207-216](redash/tasks/queries/execution.py:207-216)

### Error Handling

Various error scenarios are handled:

1. **Data Source Errors**:
   - Data source not found
   - Data source paused
   - No permission to access the data source

2. **Query Errors**:
   - Syntax errors
   - Database errors
   - Timeout errors

3. **Parameter Errors**:
   - Missing required parameters
   - Invalid parameter values

Each error type generates an appropriate response with details about the error.

Sources:
- [redash/handlers/query_results.py:40-56](redash/handlers/query_results.py:40-56)
- [redash/handlers/query_results.py:59-79](redash/handlers/query_results.py:59-79)
- [redash/tasks/queries/execution.py:207-235](redash/tasks/queries/execution.py:207-235)

### Cancellation

Query cancellation is handled through the Job resource:

1. User initiates cancellation through the frontend
2. Frontend sends a DELETE request to `/api/jobs/<job_id>`
3. Server marks the job as cancelled in Redis
4. Worker detects the cancellation and stops the query execution

Sources:
- [redash/handlers/query_results.py:407-412](redash/handlers/query_results.py:407-412)
- [redash/tasks/worker.py:25-34](redash/tasks/worker.py:25-34)
- [redash/tasks/worker.py:148-149](redash/tasks/worker.py:148-149)

## Frontend Integration

The frontend interacts with the Query Execution API through the `QueryResult` service.

### Query Result Service Methods

The service provides methods for:

1. **Executing queries**:
   - `QueryResult.get()`: Execute a new query by data source ID and query text
   - `QueryResult.getByQueryId()`: Execute a saved query by ID
   - `QueryResult.loadResult()`: Load a specific query result by ID

2. **Monitoring execution**:
   - `refreshStatus()`: Poll for updates on a running query job
   - `getStatus()`: Get the current status of a query execution

3. **Downloading results**:
   - `getLink()`: Generate a link to download query results in different formats

### Execution Status Flow

```mermaid
stateDiagram-v2
    [*] --> WAITING: Query submitted
    WAITING --> PROCESSING: Worker starts processing
    PROCESSING --> DONE: Query completed successfully
    PROCESSING --> FAILED: Query failed
    PROCESSING --> CANCELLED: User cancelled query
    WAITING --> CANCELLED: User cancelled query
    DONE --> [*]
    FAILED --> [*]
    CANCELLED --> [*]
    
    state WAITING {
        [*] --> InQueue: Query job added to queue
        InQueue --> [*]: Worker picks up job
    }
    
    state PROCESSING {
        [*] --> Executing: Sending query to data source
        Executing --> Processing: Receiving and processing data
        Processing --> [*]: Processing complete
    }
```

Sources:
- [client/app/services/query-result.js:52-58](client/app/services/query-result.js:52-58)
- [client/app/services/query-result.js:103-113](client/app/services/query-result.js:103-113)
- [client/app/services/query-result.js:333-435](client/app/services/query-result.js:333-435)
- [client/app/services/query-result.js:449-496](client/app/services/query-result.js:449-496)

### Frontend Components

Several frontend components interact with the Query Execution API:

1. **Query View**: For viewing query results and re-executing saved queries
2. **Query Source**: For writing and executing ad-hoc queries
3. **Dashboard Widgets**: For displaying query results in dashboards

These components use the `QueryResult` service to interact with the API.

Sources:
- [client/app/pages/queries/QueryView.jsx](client/app/pages/queries/QueryView.jsx)
- [client/app/pages/queries/QuerySource.jsx](client/app/pages/queries/QuerySource.jsx)
- [client/app/components/dashboards/dashboard-widget/VisualizationWidget.jsx](client/app/components/dashboards/dashboard-widget/VisualizationWidget.jsx)

## API Response Formats

The API can return query results in several formats:

| Format | Content Type | Description |
|--------|-------------|-------------|
| JSON | application/json | Default format, includes full result with metadata |
| CSV | text/csv | Comma-separated values, data only |
| TSV | text/tab-separated-values | Tab-separated values, data only |
| XLSX | application/vnd.openxmlformats-officedocument.spreadsheetml.sheet | Excel format |

To request a specific format, append the format extension to the URL:
- `/api/queries/<query_id>/results.<format>`
- `/api/query_results/<query_result_id>.<format>`

Sources:
- [redash/handlers/query_results.py:377-396](redash/handlers/query_results.py:377-396)
- [redash/serializers/__init__.py:15-19](redash/serializers/__init__.py:15-19)

## Permissions

Query execution is subject to permission checks:

1. **Data Source Access**: Users must have access to the data source to execute queries against it
2. **View-Only Access**: Users with view-only access to a data source can only execute "safe" queries (queries without text parameters)
3. **Query Access**: To execute a saved query, users must have either view or edit access to the query

The permission checks are enforced in the API endpoints:

Sources:
- [redash/handlers/query_results.py:178-180](redash/handlers/query_results.py:178-180)
- [redash/handlers/query_results.py:269-285](redash/handlers/query_results.py:269-285)
- [redash/handlers/query_results.py:331-332](redash/handlers/query_results.py:331-332)

---

# Page: Authentication and User API

# Authentication and User API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/app/components/ApplicationArea/ApplicationLayout/VersionInfo.jsx](client/app/components/ApplicationArea/ApplicationLayout/VersionInfo.jsx)
- [client/app/components/BeaconConsent.jsx](client/app/components/BeaconConsent.jsx)
- [client/app/components/HelpTrigger.jsx](client/app/components/HelpTrigger.jsx)
- [client/app/pages/home/Home.jsx](client/app/pages/home/Home.jsx)
- [client/app/pages/settings/components/GeneralSettings/BeaconConsentSettings.jsx](client/app/pages/settings/components/GeneralSettings/BeaconConsentSettings.jsx)
- [client/app/pages/settings/components/GeneralSettings/index.jsx](client/app/pages/settings/components/GeneralSettings/index.jsx)
- [redash/app.py](redash/app.py)
- [redash/handlers/authentication.py](redash/handlers/authentication.py)
- [redash/handlers/setup.py](redash/handlers/setup.py)
- [redash/settings/organization.py](redash/settings/organization.py)
- [redash/tasks/__init__.py](redash/tasks/__init__.py)
- [redash/tasks/general.py](redash/tasks/general.py)
- [redash/tasks/schedule.py](redash/tasks/schedule.py)
- [redash/templates/setup.html](redash/templates/setup.html)
- [redash/version_check.py](redash/version_check.py)
- [tests/handlers/test_authentication.py](tests/handlers/test_authentication.py)

</details>



This document describes Redash's authentication system and user-related API endpoints. It covers the authentication flow, available authentication methods, user session management, and account operations like password resets and email verification.

For information about user management, groups, and permissions, see [Users, Groups, and Permissions](#2.4).

## 1. Authentication System Overview

Redash provides a flexible authentication system that supports multiple authentication methods and integrates with the organization model to provide proper access control.

```mermaid
flowchart TD
    subgraph "Authentication System"
        AuthHandlers["Authentication Handlers"]
        TokenAuth["Token Authentication"]
        SessionMgmt["Session Management"]
        InviteSystem["Invitation System"]
        EmailVerification["Email Verification"]
    end

    subgraph "Authentication Methods"
        PasswordAuth["Password Authentication"]
        GoogleOAuth["Google OAuth"]
        SAML["SAML Integration"]
        LDAP["LDAP"]
        JWT["JWT"]
        RemoteUser["Remote User"]
    end

    subgraph "User API"
        SessionAPI["Session API"]
        ConfigAPI["Config API"]
        VerificationAPI["Verification API"]
    end

    subgraph "Storage"
        Redis[(Redis)]
        PostgreSQL[(PostgreSQL)]
    end

    User("User") --> AuthHandlers
    AuthHandlers --> PasswordAuth
    AuthHandlers --> GoogleOAuth
    AuthHandlers --> SAML
    AuthHandlers --> LDAP
    AuthHandlers --> JWT
    AuthHandlers --> RemoteUser
    
    AuthHandlers --> TokenAuth
    AuthHandlers --> SessionMgmt
    AuthHandlers --> InviteSystem
    AuthHandlers --> EmailVerification
    
    SessionMgmt --> Redis
    SessionMgmt --> PostgreSQL
    TokenAuth --> PostgreSQL
    
    AuthHandlers --> SessionAPI
    AuthHandlers --> ConfigAPI
    AuthHandlers --> VerificationAPI
```

The authentication system in Redash is initialized in the application startup process through the `authentication.init_app(app)` call in [redash/app.py:52]().

Sources:
- [redash/handlers/authentication.py]()
- [redash/settings/organization.py]()
- [redash/app.py]()

## 2. Authentication Methods

Redash supports multiple authentication methods that can be enabled or disabled in the organization settings.

| Authentication Method | Configuration Setting | Description |
|-----------------------|-----------------------|-------------|
| Password Authentication | `auth_password_login_enabled` | Standard username/password authentication |
| Google OAuth | `GOOGLE_OAUTH_ENABLED` | Authentication using Google accounts |
| SAML | `auth_saml_enabled` | Enterprise SSO via SAML |
| LDAP | `LDAP_LOGIN_ENABLED` | LDAP/Active Directory authentication |
| JWT | `auth_jwt_login_enabled` | JWT token-based authentication |
| Remote User | `REMOTE_USER_LOGIN_ENABLED` | Authentication via web server (e.g., Apache, NGINX) |

### 2.1 Password Authentication

The standard method of authentication using email and password. Users' passwords are hashed before storage.

Login route is defined at [redash/handlers/authentication.py:176-220]() and handles:
- Rate limiting through `@limiter.limit(settings.THROTTLE_LOGIN_PATTERN)`
- Email and password validation
- User lookup and verification

Sources:
- [redash/handlers/authentication.py:176-220]()
- [redash/settings/organization.py:12]()

### 2.2 External Authentication Methods

For non-password authentication methods, Redash provides integration points through various settings:

**Google OAuth**:
```mermaid
sequenceDiagram
    participant User
    participant Redash
    participant Google
    
    User->>Redash: Click Google Login
    Redash->>Google: Redirect to OAuth
    Google->>User: Present consent screen
    User->>Google: Authorize
    Google->>Redash: Return with auth code
    Redash->>Google: Exchange code for token
    Google->>Redash: Return access token
    Redash->>Redash: Create/update user
    Redash->>User: Login successful
```

**SAML Authentication**:
- Configurable through `auth_saml_enabled` and related settings
- Supports both static configuration and metadata URL configuration

**JWT Authentication**:
- Configurable through `auth_jwt_login_enabled` and related settings
- Supports multiple algorithms and can read from cookies or headers

Sources:
- [redash/handlers/authentication.py:23-28]()
- [redash/settings/organization.py:14-24]()
- [redash/settings/organization.py:32-38]()

## 3. User Authentication Flow

### 3.1 Login Process

```mermaid
sequenceDiagram
    participant User
    participant Login as Login Route
    participant AuthSystem as Authentication System
    participant Database
    participant Redis
    
    User->>Login: POST /login with credentials
    Login->>AuthSystem: Verify credentials
    AuthSystem->>Database: Query user by email
    Database-->>AuthSystem: Return user record
    
    alt Successful login
        AuthSystem->>AuthSystem: Verify password
        AuthSystem->>Redis: Store session
        AuthSystem-->>Login: Authentication successful
        Login-->>User: Redirect to index
    else Failed login
        AuthSystem-->>Login: Authentication failed
        Login-->>User: Show error
    end
```

The login handler:
1. Rate limits login attempts with `@limiter.limit(settings.THROTTLE_LOGIN_PATTERN)`
2. Checks if password authentication is enabled
3. Gets the user by email and organization
4. Verifies the password and checks if the user is not disabled
5. Sets the "remember me" cookie if requested
6. Redirects to the requested next page or index

Sources:
- [redash/handlers/authentication.py:176-220]()
- [tests/handlers/test_authentication.py:107-116]()

### 3.2 Session Management

Once authenticated, users receive a session that is stored in Redis and referenced by a client-side cookie. The session API provides current user information to the client:

```mermaid
flowchart TD
    subgraph "Session Management"
        SessionAPI["/api/session Endpoint"]
        ConfigAPI["/api/config Endpoint"]
        LogoutHandler["/logout Handler"]
    end

    subgraph "Client Side"
        FrontendApp["Frontend Application"]
        ClientConfig["Client Configuration"]
        UserSession["User Session Data"]
    end

    subgraph "Server Side"
        Redis[(Redis)]
        FlaskLogin["Flask-Login"]
        CurrentUser["current_user Object"]
    end

    SessionAPI --> FlaskLogin
    FlaskLogin --> CurrentUser
    CurrentUser --> UserSession
    
    ConfigAPI --> ClientConfig
    LogoutHandler --> FlaskLogin
    
    FlaskLogin --> Redis
```

The session API returns:
- User information (id, name, email, profile image)
- Group membership
- User permissions
- Messages (like "email not verified")
- Client configuration

Sources:
- [redash/handlers/authentication.py:313-335]()
- [redash/handlers/authentication.py:223-226]()

## 4. User Account Operations

### 4.1 New User Invitation

Redash uses a token-based invitation system:

```mermaid
sequenceDiagram
    participant Admin
    participant System
    participant Email
    participant NewUser
    
    Admin->>System: Create new user
    System->>System: Set is_invitation_pending=True
    System->>System: Generate invitation token
    System->>Email: Send invitation email
    Email->>NewUser: Deliver invitation
    NewUser->>System: Open invitation link
    System->>System: Validate token
    System->>NewUser: Show set password form
    NewUser->>System: Submit password
    System->>System: Set is_invitation_pending=False
    System->>System: Set password hash
    System->>System: Auto-login user
    System->>NewUser: Redirect to index
```

The invitation handler:
1. Validates the invitation token
2. Checks if the invitation is still pending
3. Validates the password (length ≥ 6)
4. Sets the user's password and updates invitation status
5. Automatically logs in the user

Sources:
- [redash/handlers/authentication.py:109-111]()
- [redash/handlers/authentication.py:31-106]()
- [tests/handlers/test_authentication.py:19-104]()

### 4.2 Password Reset Flow

```mermaid
sequenceDiagram
    participant User
    participant ForgotForm as Forgot Password Form
    participant ResetHandler as Reset Handler
    participant EmailSystem
    
    User->>ForgotForm: Submit email
    ForgotForm->>ResetHandler: Process request
    ResetHandler->>ResetHandler: Generate reset token
    ResetHandler->>EmailSystem: Send reset email
    EmailSystem->>User: Deliver reset link
    User->>ResetHandler: Open reset link
    ResetHandler->>User: Show password form
    User->>ResetHandler: Submit new password
    ResetHandler->>ResetHandler: Update password
    ResetHandler->>User: Redirect to login
```

Password reset is rate-limited with `@limiter.limit(settings.THROTTLE_PASS_RESET_PATTERN)` to prevent abuse.

Sources:
- [redash/handlers/authentication.py:114-116]()
- [redash/handlers/authentication.py:145-165]()
- [tests/handlers/test_authentication.py:11-17]()
- [tests/handlers/test_authentication.py:118-126]()

### 4.3 Email Verification

```mermaid
sequenceDiagram
    participant User
    participant System
    participant EmailSystem
    
    User->>System: Register/Login
    alt Email not verified
        System->>User: Show verification banner
        User->>System: Request verification email
        System->>System: Generate verification token
        System->>EmailSystem: Send verification email
        EmailSystem->>User: Deliver verification link
        User->>System: Click verification link
        System->>System: Validate token
        System->>System: Set is_email_verified=True
        System->>User: Show verification confirmation
    end
```

The verification email endpoint (`/verification_email/`) sends a verification email to unverified users.

Sources:
- [redash/handlers/authentication.py:119-142]()
- [redash/handlers/authentication.py:168-173]()
- [client/app/pages/home/Home.jsx:45-68]()

## 5. Initial Setup and Organization Creation

When first setting up a Redash instance, an initial setup page is shown:

```mermaid
flowchart TD
    SetupRoute["/setup Route"]
    SetupForm["Setup Form"]
    CreateOrg["create_org Function"]
    LoginUser["login_user"]
    Subscribe["subscribe Task"]
    
    SetupRoute --> SetupForm
    SetupForm --> CreateOrg
    CreateOrg --> LoginUser
    SetupForm --> Subscribe
    
    subgraph "Organization Setup"
        CreateOrg --> CreateDefaultOrg["Create Default Organization"]
        CreateOrg --> CreateAdminGroup["Create Admin Group"]
        CreateOrg --> CreateDefaultGroup["Create Default Group"]
        CreateOrg --> CreateAdminUser["Create Admin User"]
    end
```

The setup process:
1. Displays setup form for the first user (admin)
2. Creates a default organization with admin and default groups
3. Creates the admin user with the provided credentials
4. Optionally subscribes to newsletters and security notifications
5. Automatically logs in the new admin user

Sources:
- [redash/handlers/setup.py]()
- [redash/templates/setup.html]()

## 6. User API Endpoints

### 6.1 Session API

The `/api/session` endpoint provides information about the current user session:

```json
{
  "user": {
    "profile_image_url": "...",
    "id": 1,
    "name": "User Name",
    "email": "user@example.com",
    "groups": [1, 2],
    "permissions": ["list_of_permissions"]
  },
  "messages": ["email-not-verified"],
  "org_slug": "default",
  "client_config": { ... }
}
```

If the user is authenticated with an API key, only minimal information is returned:

```json
{
  "user": {
    "permissions": [],
    "apiKey": "api_key_value"
  },
  ...
}
```

Sources:
- [redash/handlers/authentication.py:313-335]()

### 6.2 Configuration API

The `/api/config` endpoint provides client configuration settings:

```json
{
  "org_slug": "default",
  "client_config": {
    "allowScriptsInUserInput": true,
    "dateFormat": "DD/MM/YY",
    "timeFormat": "HH:mm",
    "mailSettingsMissing": false,
    "googleLoginEnabled": true,
    "basePath": "https://redash.example.com/",
    ...
  }
}
```

This includes date/time formats, feature flags, and UI configuration options.

Sources:
- [redash/handlers/authentication.py:308-310]()
- [redash/handlers/authentication.py:238-293]()

## 7. Authentication Security Features

### 7.1 Rate Limiting

Redash implements rate limiting on authentication endpoints to prevent brute force attacks:

- Login endpoint: Limited by `settings.THROTTLE_LOGIN_PATTERN` (default: "50/day")
- Password reset: Limited by `settings.THROTTLE_PASS_RESET_PATTERN` (default: "10/hour")

Sources:
- [redash/handlers/authentication.py:146]()
- [redash/handlers/authentication.py:177]()
- [tests/handlers/test_authentication.py:107-126]()

### 7.2 Token Security

For reset and invitation tokens:
- Tokens use the itsdangerous library for cryptographic signing
- Tokens have expiration (used in password reset, invitation, email verification)
- Bad signatures are rejected with error messages

Sources:
- [redash/handlers/authentication.py:31-70]()

### 7.3 Version Check and Anonymous Data Sharing

Redash includes a version check feature that can also share anonymous usage data if the user consents:

```mermaid
flowchart TD
    VersionCheck["version_check Task"]
    BeaconConsent["Beacon Consent Setting"]
    VersionAPI["Version API"]
    Redis[(Redis)]
    
    VersionCheck --> BeaconConsent
    BeaconConsent -->|If enabled| CollectData["Collect Anonymous Data"]
    VersionCheck --> VersionAPI
    VersionAPI -->|Store latest version| Redis
    Redis -->|Read by| ClientConfig["Client Config"]
    ClientConfig -->|Display update notice| UI["User Interface"]
```

This is visible in the UI through:
- Initial beacon consent message for admins
- Update notification when a new version is available
- Settings page for managing beacon consent

Sources:
- [redash/version_check.py]()
- [client/app/components/BeaconConsent.jsx]()
- [client/app/pages/settings/components/GeneralSettings/BeaconConsentSettings.jsx]()
- [client/app/components/ApplicationArea/ApplicationLayout/VersionInfo.jsx]()

## 8. Scheduled Tasks

Several background tasks support the authentication system:

| Task | Purpose | Schedule |
|------|---------|----------|
| `sync_user_details` | Updates user activity information | Every minute |
| `version_check` | Checks for Redash updates | Daily |
| `send_mail` | Handles email delivery (includes auth emails) | On demand |

These tasks are scheduled through the Redis-based task scheduler.

Sources:
- [redash/tasks/general.py:91-92]()
- [redash/tasks/schedule.py:57-83]()
- [redash/tasks/__init__.py]()

## 9. Frontend Integration

The authentication system integrates with the frontend through various components:

```mermaid
flowchart TD
    AuthService["Auth Service"]
    SessionAPI["Session API"]
    ConfigAPI["Config API"]
    
    AuthService --> SessionAPI
    AuthService --> ConfigAPI
    
    AuthService --> Messages["Auth Messages"]
    Messages --> EmailVerification["Email Verification Banner"]
    
    AuthService --> ClientConfig["Client Configuration"]
    ClientConfig --> AuthFeatures["Authentication Features"]
    
    ClientConfig --> HelpTrigger["Help Documentation"]
    HelpTrigger -->|AUTH_OPTIONS| AuthDocumentation["Authentication Documentation"]
```

The frontend authentication service provides:
- User session information
- Client configuration
- Authentication messages (e.g., email verification)
- Helper components for authentication documentation

Sources:
- [client/app/pages/home/Home.jsx:45-68]()
- [client/app/components/HelpTrigger.jsx:23-26]()

---

# Page: Background Workers and Scheduling

# Background Workers and Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [client/app/components/ApplicationArea/ApplicationLayout/VersionInfo.jsx](client/app/components/ApplicationArea/ApplicationLayout/VersionInfo.jsx)
- [client/app/components/BeaconConsent.jsx](client/app/components/BeaconConsent.jsx)
- [client/app/components/HelpTrigger.jsx](client/app/components/HelpTrigger.jsx)
- [client/app/components/dashboards/dashboard-widget/VisualizationWidget.jsx](client/app/components/dashboards/dashboard-widget/VisualizationWidget.jsx)
- [client/app/pages/home/Home.jsx](client/app/pages/home/Home.jsx)
- [client/app/pages/queries/QuerySource.jsx](client/app/pages/queries/QuerySource.jsx)
- [client/app/pages/queries/QueryView.jsx](client/app/pages/queries/QueryView.jsx)
- [client/app/pages/queries/components/QueryExecutionStatus.jsx](client/app/pages/queries/components/QueryExecutionStatus.jsx)
- [client/app/pages/settings/components/GeneralSettings/BeaconConsentSettings.jsx](client/app/pages/settings/components/GeneralSettings/BeaconConsentSettings.jsx)
- [client/app/pages/settings/components/GeneralSettings/index.jsx](client/app/pages/settings/components/GeneralSettings/index.jsx)
- [client/app/services/query-result.js](client/app/services/query-result.js)
- [redash/app.py](redash/app.py)
- [redash/handlers/authentication.py](redash/handlers/authentication.py)
- [redash/handlers/query_results.py](redash/handlers/query_results.py)
- [redash/handlers/setup.py](redash/handlers/setup.py)
- [redash/serializers/__init__.py](redash/serializers/__init__.py)
- [redash/settings/__init__.py](redash/settings/__init__.py)
- [redash/settings/organization.py](redash/settings/organization.py)
- [redash/tasks/__init__.py](redash/tasks/__init__.py)
- [redash/tasks/general.py](redash/tasks/general.py)
- [redash/tasks/queries/__init__.py](redash/tasks/queries/__init__.py)
- [redash/tasks/queries/execution.py](redash/tasks/queries/execution.py)
- [redash/tasks/queries/maintenance.py](redash/tasks/queries/maintenance.py)
- [redash/tasks/schedule.py](redash/tasks/schedule.py)
- [redash/tasks/worker.py](redash/tasks/worker.py)
- [redash/templates/setup.html](redash/templates/setup.html)
- [redash/utils/sentry.py](redash/utils/sentry.py)
- [redash/version_check.py](redash/version_check.py)
- [redash/worker.py](redash/worker.py)
- [redash/wsgi.py](redash/wsgi.py)
- [tests/handlers/test_authentication.py](tests/handlers/test_authentication.py)
- [tests/handlers/test_query_results.py](tests/handlers/test_query_results.py)
- [tests/tasks/test_queries.py](tests/tasks/test_queries.py)
- [tests/tasks/test_refresh_queries.py](tests/tasks/test_refresh_queries.py)
- [tests/tasks/test_refresh_schemas.py](tests/tasks/test_refresh_schemas.py)

</details>



This document describes Redash's background processing system, which handles query execution, scheduled tasks, and system maintenance jobs. The background worker infrastructure is responsible for running tasks asynchronously to ensure the web interface remains responsive while potentially long-running operations complete in the background.

For information about the query execution process specifically, see [Query Execution API](#4.1).

## Architecture Overview

Redash's background processing system is built on top of Redis Queue (RQ), a Python library for job queuing that uses Redis as its backend. Redash extends RQ with custom job, queue, and worker implementations to add features like job cancellation, metrics collection, and enhanced timeout handling.

### Worker and Queue Organization

```mermaid
flowchart TD
    subgraph "Queue Types"
        direction LR
        operational["Operational Queues"]
        query["Query Queues"]
    end
    
    subgraph "Operational Queues"
        periodic["periodic"]
        emails["emails"]
        default["default"]
    end
    
    subgraph "Query Queues"
        scheduled_queries["scheduled_queries"]
        queries["queries"]
        schemas["schemas"]
    end
    
    subgraph "Components"
        worker["RedashWorker"]
        redis[(Redis)]
        scheduler["RQ Scheduler"]
    end
    
    worker --> operational
    worker --> query
    operational --- periodic & emails & default
    query --- scheduled_queries & queries & schemas
    
    redis <--> worker
    redis <--> scheduler
    scheduler --> periodic
```

Sources: [redash/worker.py:10-12](). [redash/tasks/worker.py:189-200](). [redash/settings/__init__.py:20-22]().

The background processing system organizes jobs into two main types of queues:

1. **Operational Queues**:
   - `periodic`: Used for regularly scheduled maintenance tasks
   - `emails`: Used for sending email notifications
   - `default`: Used for general tasks like event recording

2. **Query Queues**:
   - `scheduled_queries`: Used for executing queries on a schedule
   - `queries`: Used for ad-hoc query executions
   - `schemas`: Used for refreshing data source metadata

## Job and Queue Components

Redash implements several custom classes that extend RQ's functionality:

```mermaid
classDiagram
    class BaseJob {
        +fetch()
        +cancel()
    }
    class CancellableJob {
        +cancel()
        +is_cancelled
    }
    class BaseQueue {
        +enqueue_job()
    }
    class StatsdRecordingQueue {
        +enqueue_job()
    }
    class CancellableQueue {
        +job_class: CancellableJob
    }
    class RedashQueue {
    }
    class BaseWorker {
        +execute_job()
    }
    class StatsdRecordingWorker {
        +execute_job()
    }
    class HardLimitingWorker {
        +monitor_work_horse()
        +enforce_hard_limit()
    }
    class RedashWorker {
        +queue_class: RedashQueue
    }
    
    BaseJob <|-- CancellableJob
    BaseQueue <|-- StatsdRecordingQueue
    BaseQueue <|-- CancellableQueue
    StatsdRecordingQueue <|-- RedashQueue
    CancellableQueue <|-- RedashQueue
    BaseWorker <|-- StatsdRecordingWorker
    BaseWorker <|-- HardLimitingWorker
    StatsdRecordingWorker <|-- RedashWorker
    HardLimitingWorker <|-- RedashWorker
```

Sources: [redash/worker.py:15-25](). [redash/tasks/worker.py:25-201]().

- **CancellableJob**: Extends RQ's Job class to add support for cancellation
- **StatsdRecordingQueue**: Records metrics about job enqueuing
- **CancellableQueue**: Works with CancellableJob to support job cancellation
- **RedashQueue**: Combines StatsdRecordingQueue and CancellableQueue
- **StatsdRecordingWorker**: Records metrics about job execution
- **HardLimitingWorker**: Enforces timeouts on jobs
- **RedashWorker**: Combines StatsdRecordingWorker and HardLimitingWorker

## Job Execution Process

The following diagram shows the sequence of events that occur when a query is executed as a background job:

```mermaid
sequenceDiagram
    participant User
    participant API as Query API
    participant Redis as Redis
    participant Worker as RedashWorker
    participant DataSource as Data Source
    participant DB as PostgreSQL

    User->>API: Execute Query
    API->>API: enqueue_query()
    API->>Redis: Create job
    API-->>User: Return job ID
    
    Redis->>Worker: Job picked up
    Worker->>Worker: execute_query()
    Worker->>DataSource: Run query
    DataSource-->>Worker: Return results
    
    Worker->>DB: Store query result
    Worker->>Redis: Update job status
    
    User->>API: Poll job status
    API->>Redis: Check job status
    Redis-->>API: Return completed status
    API->>DB: Fetch query result
    API-->>User: Return query result
```

Sources: [redash/tasks/queries/execution.py:32-124](). [redash/handlers/query_results.py:59-113]().

When a query is submitted for execution:

1. The API handler calls `enqueue_query()` which creates a job in Redis
2. The worker picks up the job and calls `execute_query()`
3. The query is executed against the data source
4. Results are stored in the database
5. The job status is updated in Redis
6. The client polls for job completion and fetches the results

## Scheduled Tasks

The Redash scheduler is responsible for running various maintenance tasks at specified intervals:

```mermaid
flowchart TD
    subgraph "Scheduler"
        scheduler["StatsdRecordingScheduler"]
    end
    
    subgraph "Periodic Jobs"
        refresh_queries["refresh_queries (30s)"]
        remove_ghost_locks["remove_ghost_locks (1m)"]
        empty_schedules["empty_schedules (60m)"]
        refresh_schemas["refresh_schemas (configurable)"]
        sync_user_details["sync_user_details (1m)"]
        send_errors["send_aggregated_errors (configurable)"]
        version_check["version_check (daily, if enabled)"]
        cleanup_results["cleanup_query_results (5m, if enabled)"]
    end
    
    scheduler --> refresh_queries
    scheduler --> remove_ghost_locks
    scheduler --> empty_schedules
    scheduler --> refresh_schemas
    scheduler --> sync_user_details
    scheduler --> send_errors
    scheduler --> version_check
    scheduler --> cleanup_results
```

Sources: [redash/tasks/schedule.py:57-91](). [redash/tasks/queries/maintenance.py:21-58](). [redash/tasks/queries/maintenance.py:119-139]().

Key scheduled tasks include:

1. **refresh_queries()**: Executes queries that are scheduled to run and are outdated
2. **remove_ghost_locks()**: Removes stale query locks that reference non-existent jobs
3. **empty_schedules()**: Cleans up schedules of past scheduled queries
4. **refresh_schemas()**: Updates schema information for all data sources
5. **sync_user_details()**: Updates user activity timestamps
6. **send_aggregated_errors()**: Sends reports of query failures
7. **version_check()**: Checks for new Redash versions
8. **cleanup_query_results()**: Removes old, unused query results

## Query Refresh Process

The `refresh_queries()` task is responsible for executing queries that are scheduled to run periodically:

```mermaid
flowchart TD
    start["refresh_queries()"]
    get_outdated["Get outdated queries"]
    filter["Filter valid queries"]
    foreach["For each query"]
    should_refresh{"Should refresh?"}
    apply_params["Apply parameters"]
    apply_limit["Apply auto limit"]
    enqueue["enqueue_query()"]
    end_["End"]
    
    start --> get_outdated
    get_outdated --> filter
    filter --> foreach
    foreach --> should_refresh
    should_refresh -- Yes --> apply_params
    should_refresh -- No --> foreach
    apply_params --> apply_limit
    apply_limit --> enqueue
    enqueue --> foreach
    foreach --> end_
```

Sources: [redash/tasks/queries/maintenance.py:82-117](). [redash/tasks/queries/execution.py:32-124]().

The process follows these steps:

1. Get all outdated queries (queries that are scheduled and due to run)
2. Filter out queries that should not be refreshed (data source is paused, etc.)
3. For each valid query:
   - Apply default parameters 
   - Apply auto limit if configured
   - Enqueue the query for execution

## Time Limits and Error Handling

Redash implements a robust system to ensure that long-running queries don't consume excessive resources:

```mermaid
sequenceDiagram
    participant Worker as HardLimitingWorker
    participant Horse as Work Horse Process
    participant DataSource as Data Source
    
    Worker->>Horse: Fork process
    Worker->>Worker: Start monitoring
    
    Horse->>DataSource: Execute query
    
    loop Job Monitoring
        Worker->>Horse: Check status
        
        alt Soft limit exceeded
            Worker->>Horse: Kill process
            Worker-->>Worker: Report timeout error
        else Job cancelled
            Worker->>Horse: Send interrupt signal
            Worker-->>Worker: Report cancellation
        else Job completed
            Horse-->>Worker: Return result
        end
    end
```

Sources: [redash/tasks/worker.py:74-192](). [redash/settings/__init__.py:204-208]().

Redash enforces two types of timeouts:

1. **Soft time limit**: Enforced by the work horse process (the RQ default)
2. **Hard time limit**: Enforced by the parent worker via the `HardLimitingWorker` class

The timeout values are configurable through settings:
- `SCHEDULED_QUERY_TIME_LIMIT`: For scheduled queries (default: -1, no limit)
- `ADHOC_QUERY_TIME_LIMIT`: For ad-hoc queries (default: -1, no limit)

When a query fails due to a timeout or error:
1. The error is recorded in the job status
2. For scheduled queries, the failure is tracked for reporting
3. The job is marked as failed in Redis

## Job Cancellation

Redash allows users to cancel running queries:

```mermaid
sequenceDiagram
    participant User
    participant API as Job API
    participant Redis as Redis
    participant Worker as RedashWorker
    
    User->>API: Cancel Job
    API->>Redis: Mark job as cancelled
    
    loop Worker Monitoring
        Worker->>Redis: Check job status
        Redis-->>Worker: Job is cancelled
        Worker->>Worker: Stop execution
    end
    
    Worker->>Redis: Update job status
    API-->>User: Job cancelled
```

Sources: [redash/handlers/query_results.py:399-412](). [redash/tasks/worker.py:25-35](). [redash/tasks/queries/execution.py:126-128]().

The cancellation process works as follows:

1. The user requests cancellation via the Job API
2. The job is marked as cancelled in Redis
3. The worker, during its regular monitoring, detects the cancellation flag
4. The worker sends a signal to the work horse process to stop execution
5. The job status is updated to indicate cancellation

## Failure Reporting

When scheduled queries fail, Redash provides a mechanism to report these failures:

```mermaid
flowchart TD
    query_fails["Query fails"]
    track_failure["track_failure()"]
    increment["Increment schedule_failures counter"]
    should_report{"Should report?"}
    add_to_report["Add to error report"]
    send_report["send_aggregated_errors()"]
    
    query_fails --> track_failure
    track_failure --> increment
    increment --> should_report
    should_report -- Yes --> add_to_report
    add_to_report --> send_report
```

Sources: [redash/tasks/queries/execution.py:230-235](). [redash/settings/organization.py:41-43]().

When a scheduled query fails:

1. The `schedule_failures` counter for the query is incremented
2. If configured (`SEND_EMAIL_ON_FAILED_SCHEDULED_QUERIES`), the failure is added to an error report
3. The `send_aggregated_errors()` periodic task sends reports of accumulated failures

## Conclusion

Redash's background worker and scheduling system provides a robust foundation for executing queries, maintaining the system, and performing scheduled tasks. By extending RQ with custom components, it adds features like job cancellation, metrics collection, and enhanced timeout handling. This ensures that Redash can efficiently manage resources and provide a responsive user experience even when dealing with long-running operations.

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [client/.babelrc](client/.babelrc)
- [client/.eslintrc.js](client/.eslintrc.js)
- [client/app/assets/less/inc/edit-in-place.less](client/app/assets/less/inc/edit-in-place.less)
- [client/app/assets/less/inc/schema-browser.less](client/app/assets/less/inc/schema-browser.less)
- [client/app/assets/less/main.less](client/app/assets/less/main.less)
- [client/app/assets/less/redash/query.less](client/app/assets/less/redash/query.less)
- [client/app/config/index.js](client/app/config/index.js)
- [client/app/services/query.js](client/app/services/query.js)
- [client/cypress/integration/dashboard/dashboard_spec.js](client/cypress/integration/dashboard/dashboard_spec.js)
- [cypress.config.js](cypress.config.js)
- [package.json](package.json)
- [redash/__init__.py](redash/__init__.py)
- [tests/models/test_dashboards.py](tests/models/test_dashboards.py)
- [viz-lib/package.json](viz-lib/package.json)
- [viz-lib/src/lib/value-format.tsx](viz-lib/src/lib/value-format.tsx)
- [viz-lib/src/visualizations/chart/plotly/fixtures/prepareData/bar/normalized.json](viz-lib/src/visualizations/chart/plotly/fixtures/prepareData/bar/normalized.json)
- [viz-lib/src/visualizations/chart/plotly/fixtures/prepareData/line-area/normalized-stacked.json](viz-lib/src/visualizations/chart/plotly/fixtures/prepareData/line-area/normalized-stacked.json)
- [viz-lib/src/visualizations/chart/plotly/fixtures/prepareData/line-area/normalized.json](viz-lib/src/visualizations/chart/plotly/fixtures/prepareData/line-area/normalized.json)
- [viz-lib/src/visualizations/chart/plotly/updateData.ts](viz-lib/src/visualizations/chart/plotly/updateData.ts)
- [viz-lib/src/visualizations/cohort/Cornelius.tsx](viz-lib/src/visualizations/cohort/Cornelius.tsx)
- [viz-lib/src/visualizations/counter/utils.ts](viz-lib/src/visualizations/counter/utils.ts)
- [viz-lib/src/visualizations/funnel/Renderer/FunnelBar.tsx](viz-lib/src/visualizations/funnel/Renderer/FunnelBar.tsx)
- [viz-lib/src/visualizations/funnel/Renderer/index.tsx](viz-lib/src/visualizations/funnel/Renderer/index.tsx)
- [viz-lib/webpack.config.js](viz-lib/webpack.config.js)
- [viz-lib/yarn.lock](viz-lib/yarn.lock)
- [webpack.config.js](webpack.config.js)
- [yarn.lock](yarn.lock)

</details>



This document provides an overview of the Redash frontend architecture, including its structure, key components, build process, and how different parts work together. It covers the client-side application design and implementation details for developers who want to understand or contribute to the frontend codebase.

For specific information about the visualization library, see [Visualization System](#5.3).

## Overview

Redash's frontend is a React-based single-page application that communicates with the backend through HTTP APIs. It's built with modern web technologies and follows a modular architecture for maintainability and extensibility.

```mermaid
flowchart TD
    subgraph "Frontend" 
        Client["Browser Client"]
        App["Main Application (client/app)"]
        VizLib["@redash/viz Library (viz-lib)"]
        
        Client --> App
        App --> VizLib
        
        subgraph "Application Structure"
            Pages["Pages"]
            Components["Components"]
            Services["Services"]
            Assets["Assets (CSS, Images)"]
            Config["Configuration"]
        end
        
        App --> Pages
        App --> Components
        App --> Services
        App --> Assets
        App --> Config
        
        Services --> APIClient["API Client (axios)"]
        APIClient --> Backend["Backend API"]
    end
```

### Key Technologies

- **React**: UI component library
- **TypeScript/JavaScript**: Programming languages
- **Webpack**: Module bundler
- **Babel**: JavaScript compiler
- **LESS**: CSS preprocessor
- **Ant Design**: UI component framework
- **Axios**: HTTP client
- **Plotly.js**: Visualization library

Sources: [package.json:46-75](), [webpack.config.js:1-15](), [client/app/config/index.js:1-9]()

## Build System

The application uses Webpack for bundling and Babel for transpilation. The build configuration is defined in `webpack.config.js` and `.babelrc` files.

```mermaid
flowchart TD
    Source["Source Code"]
    Webpack["Webpack"]
    Babel["Babel"]
    Loaders["Loaders"]
    Plugins["Plugins"]
    Bundles["Bundled Output"]
    
    Source --> Webpack
    Webpack --> Babel
    Webpack --> Loaders
    Webpack --> Plugins
    
    Babel --> JSBundle["JavaScript Bundle"]
    Loaders --> CSSBundle["CSS Bundle"]
    Loaders --> Assets["Assets"]
    
    JSBundle --> Bundles
    CSSBundle --> Bundles
    Assets --> Bundles
```

### Key Configuration Items

| Component | Purpose |
|-----------|---------|
| Entry Points | `client/app/index.js` and `client/app/assets/less/main.less` |
| Output | `client/dist` directory |
| Loaders | Process JavaScript, TypeScript, CSS, LESS, and assets |
| Plugins | Bundle analysis, HTML generation, CSS extraction |
| Development Server | Hot reloading, proxy to backend API |

The build system supports different environments:
- **Development**: Source maps, hot reloading, and dev server
- **Production**: Optimized and minified output

Sources: [webpack.config.js:63-283](), [package.json:5-30](), [.babelrc:1-29]()

## Code Organization

The frontend codebase is organized into several key directories:

```mermaid
flowchart TD
    Root["Repository Root"]
    Client["client/"]
    VizLib["viz-lib/"]
    
    Root --> Client
    Root --> VizLib
    
    Client --> App["app/"]
    App --> Assets["assets/"]
    App --> Components["components/"]
    App --> Config["config/"]
    App --> Extensions["extensions/"]
    App --> Pages["pages/"]
    App --> Services["services/"]
    
    VizLib --> Src["src/"]
    Src --> Lib["lib/"]
    Src --> Visualizations["visualizations/"]
```

### Important Directories

| Directory | Purpose |
|-----------|---------|
| `client/app/` | Main application code |
| `client/app/components/` | Reusable UI components |
| `client/app/pages/` | Page components and routing |
| `client/app/services/` | Data fetching and business logic |
| `client/app/assets/` | Static assets (CSS, images) |
| `client/app/config/` | Application configuration |
| `client/app/extensions/` | Extension system for plugins |
| `viz-lib/` | Visualization library (published as `@redash/viz`) |

Sources: [client/app/config/index.js:1-54](), [package.json:2-5](), [viz-lib/package.json:1-10]()

## Core Services

The application uses a services layer to manage data fetching, state, and business logic. This separation helps maintain a clean architecture and improves testability.

```mermaid
flowchart LR
    App["Application"]
    
    subgraph "Services"
        QueryService["Query Service"]
        AuthService["Auth Service"]
        DashboardService["Dashboard Service"]
        ParameterService["Parameter Service"]
        LocationService["Location Service"]
    end
    
    subgraph "API Layer"
        Axios["Axios Client"]
    end
    
    App --> QueryService
    App --> AuthService
    App --> DashboardService
    
    QueryService --> Axios
    AuthService --> Axios
    DashboardService --> Axios
    
    Axios --> Backend["Backend API"]
```

### Query Service

The Query Service is one of the most critical services, responsible for:
- Executing queries and retrieving results
- Managing query parameters
- Caching query results
- Handling query operations (save, fork, etc.)

Sources: [client/app/services/query.js:1-412]()

## Query Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant UI as "User Interface"
    participant QS as "Query Service"
    participant API as "API Client"
    participant Backend

    User->>UI: Execute query
    UI->>QS: getQueryResult()
    
    alt Parameters Missing
        QS-->>UI: Return error
    else Parameters Valid
        QS->>API: POST /api/query_results
        API->>Backend: Execute query
        
        alt Cached Result Available
            Backend-->>API: Return cached result
            API-->>QS: Return result
        else No Cache
            Backend-->>API: Return job ID
            API-->>QS: Return job ID
            loop Until complete
                QS->>API: Poll job status
                API->>Backend: Check status
            end
            Backend-->>API: Return results
            API-->>QS: Return results
        end
        
        QS-->>UI: Update with results
        UI-->>User: Display results
    end
```

Sources: [client/app/services/query.js:91-150]()

## UI Framework

The UI is built with React components and uses Ant Design (Antd) as the component library. The application follows a component-based architecture with a focus on reusability.

### Page Structure

The application uses a layout system with fixed and responsive components to adapt to different screen sizes.

```mermaid
flowchart TD
    App["App"]
    Routes["Routes"]
    Layout["Layout"]
    
    App --> Routes
    Routes --> Layout
    
    Layout --> Header["Header"]
    Layout --> Sidebar["Sidebar"]
    Layout --> Content["Content"]
    Layout --> Footer["Footer"]
    
    Content --> Page["Page Component"]
    Page --> Components["UI Components"]
```

The frontend includes special layouts for different views:

| Layout Type | Purpose |
|-------------|---------|
| Standard Layout | General pages with header, sidebar, and content |
| Fixed Layout | Query and dashboard pages with optimized space |
| Embedded Layout | For embedding visualizations externally |

Sources: [client/app/assets/less/redash/query.less:1-16](), [client/app/assets/less/main.less:1-57]()

## Visualization System

Redash's visualization system is implemented as a separate library (`@redash/viz`) that's integrated into the main application. This modular approach allows for better maintainability and the ability to use the visualization components independently.

```mermaid
flowchart TD
    subgraph "Visualization Library (@redash/viz)"
        VizRegistry["Visualization Registry"]
        
        subgraph "Visualization Types"
            Chart["Chart"]
            Table["Table"]
            Cohort["Cohort"]
            Map["Map"]
            Funnel["Funnel"]
            Counter["Counter"]
            BoxPlot["Box Plot"]
            Custom["Custom"]
        end
        
        subgraph "Utilities"
            DataProcessing["Data Processing"]
            Formatting["Value Formatting"]
            ColorPalette["Color Palette"]
        end
        
        VizRegistry --> Chart
        VizRegistry --> Table
        VizRegistry --> Cohort
        VizRegistry --> Map
        VizRegistry --> Funnel
        VizRegistry --> Counter
        VizRegistry --> BoxPlot
        VizRegistry --> Custom
        
        Chart --> Plotly["Plotly.js"]
        Chart --> DataProcessing
        Chart --> Formatting
    end
    
    QueryResult["Query Result"] --> VizRegistry
    VizRegistry --> RenderedViz["Rendered Visualization"]
```

### Visualization Components Structure

Each visualization type follows a similar pattern:
1. A renderer component that handles the visualization logic
2. Data preparation functions to transform query results
3. Options editor for customization
4. Default configuration

Sources: [viz-lib/package.json:1-119](), [viz-lib/src/visualizations/funnel/Renderer/index.tsx:1-107](), [viz-lib/src/visualizations/counter/utils.ts:1-200](), [viz-lib/src/visualizations/chart/plotly/updateData.ts:1-200](), [viz-lib/src/lib/value-format.tsx:1-97]()

## Extension System

Redash supports extensions through a plugin system that allows for customization without modifying the core codebase. Extensions are loaded dynamically at runtime.

```mermaid
flowchart TD
    App["Application"]
    ExtLoader["Extension Loader"]
    Registry["Extension Registry"]
    
    App --> ExtLoader
    ExtLoader --> Registry
    
    Registry --> Ext1["Extension 1"]
    Registry --> Ext2["Extension 2"]
    Registry --> ExtN["Extension N"]
```

Extensions are discovered and registered in the application's initialization process:

```javascript
// From client/app/config/index.js
function registerExtensions() {
  const context = require.context("extensions", true, /^((?![\\/.]test[\\./]).)*\.jsx?$/);
  const modules = context
    .keys()
    .map(context)
    .map(module => module.default);

  return modules
    .filter(isFunction)
    .filter(f => f.init)
    .map(f => f());
}
```

Sources: [client/app/config/index.js:39-50]()

## Testing

The frontend uses a combination of testing tools:

| Tool | Purpose |
|------|---------|
| Jest | Unit and integration testing |
| Cypress | End-to-end testing |
| ESLint | Code quality and style checking |
| TypeScript | Static type checking |

Testing is configured in package.json and specific configuration files like cypress.config.js.

Sources: [package.json:159-175](), [cypress.config.js:1-23](), [client/.eslintrc.js:1-71]()

## Responsive Design

Redash's UI adapts to different screen sizes using media queries and responsive layouts. The application includes specific styles for mobile and tablet views.

```mermaid
flowchart TD
    UI["UI Components"]
    
    UI --> Desktop["Desktop View (> 880px)"]
    UI --> Tablet["Tablet View (768-880px)"]
    UI --> Mobile["Mobile View (< 768px)"]
    
    Desktop --> FullLayout["Full Layout"]
    Tablet --> AdaptedLayout["Adapted Layout"]
    Mobile --> CompactLayout["Compact Layout"]
```

The responsive behavior is implemented primarily through LESS styles with media queries:

```less
// Example from client/app/assets/less/redash/query.less
@media (max-width: 880px) {
  .query-fullscreen {
    flex-direction: column;
    overflow: hidden;
    
    nav {
      display: none;
    }
    
    /* ... more styles ... */
  }
}
```

Sources: [client/app/assets/less/redash/query.less:448-516](), [client/cypress/integration/dashboard/dashboard_spec.js:74-144]()

## Conclusion

Redash's frontend architecture is designed to be modular, maintainable, and extensible. Key aspects include:

1. React-based UI with Ant Design components
2. Modular service layer for data handling and business logic
3. Separate visualization library with multiple visualization types
4. Webpack-based build system with optimizations for development and production
5. Extension system for customization
6. Responsive design for different device sizes

This architecture allows for efficient development, testing, and customization while maintaining a clean separation of concerns.

Sources: [package.json:1-201](), [redash/__init__.py:1-56](), [webpack.config.js:1-294]()

---

# Page: Query Editor and Execution Interface

# Query Editor and Execution Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/app/assets/less/inc/edit-in-place.less](client/app/assets/less/inc/edit-in-place.less)
- [client/app/assets/less/inc/schema-browser.less](client/app/assets/less/inc/schema-browser.less)
- [client/app/assets/less/redash/query.less](client/app/assets/less/redash/query.less)
- [client/app/services/query.js](client/app/services/query.js)
- [client/cypress/integration/dashboard/dashboard_spec.js](client/cypress/integration/dashboard/dashboard_spec.js)
- [redash/handlers/widgets.py](redash/handlers/widgets.py)
- [tests/handlers/test_widgets.py](tests/handlers/test_widgets.py)

</details>



## Introduction

The Query Editor is the primary interface where users create, edit, and execute queries in Redash. This document describes the technical components, layout, execution flow, and frontend-backend interactions that power the Query Editor and execution system.

For information about the visualization system used to display query results, see [Visualization System](#5.3). For details about the backend query execution, see [Query Execution API](#4.1).

## Query Editor Architecture

The Query Editor is composed of several key components that work together to provide the query authoring and execution experience:

```mermaid
graph TB
    subgraph "Frontend Components"
        Editor["Query Editor UI"]
        QueryService["Query Service"]
        Parameters["Parameters System"]
        ResultDisplay["Result Display"]
    end
    
    subgraph "Backend Services"
        API["Query API"]
        QueryRunner["Query Runners"]
        Cache["Query Results Cache"]
    end
    
    Editor --> QueryService
    QueryService --> API
    API --> QueryRunner
    QueryRunner --> Cache
    Cache --> API
    API --> QueryService
    QueryService --> ResultDisplay
    Editor --> Parameters
    Parameters --> QueryService
```

Sources:
- [client/app/services/query.js:47-213]()
- [client/app/assets/less/redash/query.less]()

## Query Editor Interface Layout

The Query Editor interface is divided into several key components with a responsive design that adapts to different screen sizes:

```mermaid
graph TB
    subgraph "Query Editor Interface (.query-fullscreen)"
        subgraph "Left Panel (.editor__left)"
            DataSource[".editor__left__data-source"]
            Schema[".editor__left__schema"]
        end
        
        subgraph "Main Panel (.content)"
            TextEditor[".editor"]
            Controls["Execution Controls"]
            ResultsArea[".query__vis"]
        end
    end
    
    DataSource --> Schema
    TextEditor --> Controls
    Controls --> ResultsArea
```

Sources:
- [client/app/assets/less/redash/query.less:166-182]()
- [client/app/assets/less/redash/query.less:193-241]()
- [client/app/assets/less/redash/query.less:242-252]()

### Left Panel Components

#### Data Source Selector
The data source selector allows users to choose which data source to query. It displays an icon and name for each data source and is styled with the `.editor__left__data-source` class.

#### Schema Browser
The schema browser displays the structure of the selected data source, showing tables and columns. It provides:
- Search functionality to filter tables and columns
- Collapsible tree view for browsing tables
- Copy buttons to insert table/column names into the query editor

```mermaid
graph TD
    subgraph "Schema Browser (.schema-browser)"
        Search["Schema Search Input"]
        Tables["Table List (.schema-list-item)"]
        Columns["Column List (.table-open-item)"]
        CopyButton["Copy to Editor (.copy-to-editor)"]
    end
    
    Search --> Tables
    Tables --> Columns
    Columns --> CopyButton
```

Sources:
- [client/app/assets/less/inc/schema-browser.less:6-92]()

### Main Panel Components

#### Query Text Editor
The text editor area is where users write their SQL queries (or queries in other languages supported by the data source). It's contained within the `.editor` class in the UI.

#### Execution Controls
Controls for executing the query, saving, and managing query parameters appear below the editor.

#### Results Area
After query execution, results are displayed in the `.query__vis` container, which includes:
- Data table showing query results
- Pagination controls
- Options for different visualization types

Sources:
- [client/app/assets/less/redash/query.less:75-88]()

## Query Model and Service

The Query model is the core object that represents a query in Redash:

```mermaid
classDiagram
    class Query {
        +id: number
        +query: string
        +name: string
        +data_source_id: number
        +options: object
        +latest_query_data_id: number
        +isNew()
        +hasResult()
        +getQueryResult(maxAge)
        +getQueryResultByText(maxAge, selectedQueryText)
        +getParameters()
        +paramsRequired()
        +hasParameters()
    }
    
    class Parameters {
        +query: Query
        +get(update)
        +updateParameters(update)
        +getMissing()
        +getExecutionValues(extra)
        +isRequired()
        +toUrlParams()
    }
    
    class QueryService {
        +query(params)
        +get(data)
        +save(data)
        +resultById(data)
        +delete(data)
        +recent(params)
        +fork(id)
        +newQuery()
    }
    
    Query --> Parameters: has
    Query --> QueryService: extends
```

Sources:
- [client/app/services/query.js:47-213]() - Query class
- [client/app/services/query.js:215-341]() - Parameters class
- [client/app/services/query.js:381-412]() - QueryService

## Query Execution Flow

When a user executes a query through the Query Editor, the following sequence occurs:

```mermaid
sequenceDiagram
    participant User
    participant Editor as "Query Editor UI"
    participant QueryObj as "Query Object"
    participant QueryService as "Query Service"
    participant API as "Backend API"
    participant Cache as "Query Cache"
    participant Runner as "Query Runner"
    participant DataSource as "Data Source"
    
    User->>Editor: Executes query
    Editor->>QueryObj: getQueryResult() or getQueryResultByText()
    QueryObj->>QueryObj: prepareQueryResultExecution()
    
    alt Has parameters
        QueryObj->>QueryObj: Check for missing parameters
        alt Missing parameters
            QueryObj-->>Editor: Return error result
        end
    end
    
    alt Has cached result
        QueryObj-->>Editor: Return cached result
    else No cache or cache expired
        QueryObj->>QueryService: QueryResult.get() or getByQueryId()
        QueryService->>API: POST /api/query_results
        API->>Cache: Check for cached results
        
        alt Cached Result Available
            Cache-->>API: Return cached result
            API-->>QueryService: Return result
            QueryService-->>QueryObj: Create QueryResult object
            QueryObj-->>Editor: Return result
        else No Cache or Cache Expired
            API-->>QueryService: Return job ID
            QueryService->>API: Poll job status
            
            API->>Runner: Execute query
            Runner->>DataSource: Run query
            DataSource-->>Runner: Return data
            Runner-->>API: Save results
            
            API-->>QueryService: Return completed result
            QueryService-->>QueryObj: Create QueryResult object
            QueryObj-->>Editor: Return result
        end
    end
    
    Editor->>User: Display visualization
```

Sources:
- [client/app/services/query.js:134-150]() - Query execution methods
- [client/app/services/query.js:91-132]() - Query execution preparation

### Key Methods

The Query class provides several methods for executing queries:

1. `getQueryResult(maxAge)` - Executes a saved query and retrieves results
2. `getQueryResultByText(maxAge, selectedQueryText)` - Executes arbitrary query text
3. `prepareQueryResultExecution(execute, maxAge)` - Common execution preparation logic

The `maxAge` parameter controls caching behavior: 
- When set to `0`, it forces a new execution regardless of cache status
- Otherwise, it uses cached results if available and not expired

Sources:
- [client/app/services/query.js:134-138]() - getQueryResult
- [client/app/services/query.js:140-150]() - getQueryResultByText
- [client/app/services/query.js:91-132]() - prepareQueryResultExecution

## Query Parameters System

Redash uses Mustache syntax (`{{parameter_name}}`) for parameterized queries. The Parameters class handles parameter parsing, management, and validation:

```mermaid
flowchart TD
    QueryText["Query Text with {{parameters}}"]
    MustacheParser["Mustache Parser"]
    ParametersClass["Parameters Class"]
    ParametersList["Parameter Definitions"]
    ParameterValues["Parameter Values"]
    QueryExecution["Query Execution"]
    
    QueryText --> MustacheParser
    MustacheParser --> ParametersClass
    ParametersClass --> ParametersList
    ParametersList --> ParameterValues
    ParameterValues --> QueryExecution
```

Sources:
- [client/app/services/query.js:215-341]() - Parameters class
- [client/app/services/query.js:33-45]() - collectParams function for Mustache parsing

### Parameter Management

The Parameters class provides these key functions:

- `parseQuery()` - Extracts parameter names from query text using Mustache.parse
- `updateParameters(update)` - Updates the parameter definitions
- `getMissing()` - Returns a list of parameters that need values
- `getExecutionValues(extra)` - Gets parameter values for query execution
- `toUrlParams()` - Converts parameters to URL query string format

When a query is executed, the system validates that all required parameters have values. If any are missing, the execution fails with an error message.

Sources:
- [client/app/services/query.js:222-240]() - parseQuery
- [client/app/services/query.js:242-282]() - updateParameters
- [client/app/services/query.js:303-308]() - getMissing
- [client/app/services/query.js:314-319]() - getExecutionValues

## Responsive Design

The Query Editor adapts to different screen sizes:

| Screen Size | Behavior |
|-------------|----------|
| > 880px     | Full layout with side-by-side schema browser, editor, and results |
| 768-880px   | Stacked layout, schema browser hidden by default |
| < 768px     | Mobile layout with simplified controls |

This responsive behavior is defined in:
- [client/app/assets/less/redash/query.less:438-516]()

## Error Handling

Query execution errors are handled by the `QueryResultError` class, which provides a standardized way to represent and display errors from the query execution process.

Sources:
- [client/app/services/query.js:343-375]() - QueryResultError class

## Backend API Integration

The QueryService communicates with several backend endpoints:

| Endpoint | Purpose |
|----------|---------|
| `GET api/queries` | List queries |
| `GET api/queries/{id}` | Get a specific query |
| `POST api/queries/{id}` | Save changes to a query |
| `POST api/queries` | Create a new query |
| `POST api/query_results` | Execute a query and get results |
| `GET api/queries/recent` | Get recently executed queries |
| `POST api/queries/{id}/fork` | Create a copy of a query |

Sources:
- [client/app/services/query.js:381-397]() - QueryService API methods

## Query Results and Visualization

After execution, query results are displayed in tabular format by default in the `.query__vis` container. Users can then:

1. Browse through paginated results
2. Create visualizations based on the data
3. Add visualizations to dashboards

The query results visualization area includes:
- Data table for results
- Pagination controls
- Visualization type selector

Sources:
- [client/app/assets/less/redash/query.less:75-88]() - Query visualization styles

The visualization editor and options are accessed through a modal dialog:
- [client/app/assets/less/redash/query.less:384-408]() - Visualization editor styles

## Summary

The Query Editor and Execution Interface combines frontend components with backend services to provide the core query creation and execution functionality of Redash. It handles query authoring, parameter management, execution, result caching, and visualization preparation, presenting users with a unified interface for data exploration.

---

# Page: Dashboard System

# Dashboard System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/app/config/dashboard-grid-options.js](client/app/config/dashboard-grid-options.js)
- [client/app/services/dashboard.js](client/app/services/dashboard.js)
- [client/app/services/widget.js](client/app/services/widget.js)
- [client/cypress/integration/embed/share_embed_spec.js](client/cypress/integration/embed/share_embed_spec.js)
- [redash/handlers/widgets.py](redash/handlers/widgets.py)
- [tests/handlers/test_widgets.py](tests/handlers/test_widgets.py)

</details>



The Dashboard System in Redash provides a flexible interface for organizing and displaying visualizations and text content in a grid-based layout. This document explains the architecture, components, and interactions of the dashboard system, including widgets, layout management, and parameter handling.

For information about visualizations used in dashboards, see [Visualization System](#5.3). For details on embedding dashboards in external sites, see [Embedding and Sharing](#5.4).

## 1. Dashboard System Architecture

The dashboard system consists of several interrelated components that work together to create, display, and manage dashboards.

```mermaid
classDiagram
    class Dashboard {
        +id: number
        +name: string
        +slug: string
        +layout: object
        +widgets: Widget[]
        +options: object
        +is_archived: boolean
        +is_draft: boolean
        +getParametersDefs()
        +addWidget()
        +getUrl()
    }
    
    class Widget {
        +id: number
        +dashboard_id: number
        +visualization_id: number
        +text: string
        +width: number
        +options: object
        +type: enum
        +getQuery()
        +getParametersDefs()
        +save()
        +delete()
    }
    
    class Visualization {
        +id: number
        +type: string
        +name: string
        +options: object
        +query_id: number
    }
    
    class Query {
        +id: number
        +name: string
        +query: string
        +data_source_id: number
        +getParameters()
        +getQueryResult()
    }
    
    class DashboardService {
        +get()
        +save()
        +delete()
        +query()
        +recent()
        +favorite()
        +unfavorite()
    }
    
    class WidgetService {
        +calculatePositionOptions()
        +save()
        +delete()
        +getParameterMappings()
    }

    Dashboard "1" *-- "many" Widget
    Widget "0..1" o-- "0..1" Visualization
    Visualization --> Query
    Dashboard <-- DashboardService
    Widget <-- WidgetService
```

**Dashboard System Core Components**

Sources: [client/app/services/dashboard.js:126-272](), [client/app/services/widget.js:95-285]()

## 2. Dashboard Model and Structure

### 2.1 Dashboard Data Model

A Dashboard is a container for widgets, which can display either visualizations or text content. The dashboard model includes:

| Property | Description |
|----------|-------------|
| id | Unique identifier for the dashboard |
| name | Display name of the dashboard |
| slug | URL-friendly version of the name |
| layout | Layout information for widgets positioning |
| widgets | Array of Widget objects contained in the dashboard |
| options | Dashboard options including global parameter order |
| is_archived | Whether the dashboard is archived |
| is_draft | Whether the dashboard is a draft |

Sources: [client/app/services/dashboard.js:126-133]()

### 2.2 Dashboard Grid System

Dashboards use a grid-based layout to organize widgets. The grid configuration is defined in the dashboard-grid-options.js file:

```mermaid
graph TD
    subgraph "Dashboard Grid Options"
        columns["columns: 6"]
        rowHeight["rowHeight: 50px"]
        margins["margins: 15px"]
        defaultSizeX["defaultSizeX: 3"]
        defaultSizeY["defaultSizeY: 3"]
        minSizeX["minSizeX: 1"]
        maxSizeX["maxSizeX: 6"]
        minSizeY["minSizeY: 1"]
        maxSizeY["maxSizeY: 1000"]
    end
```

The grid system determines:
- The number of columns in the dashboard (default: 6)
- The height of each row (default: 50px)
- Default and constraint sizes for widgets

Sources: [client/app/config/dashboard-grid-options.js:1-13]()

### 2.3 Widget Positioning Algorithm

When adding a widget to a dashboard, the system calculates the optimal position using the `calculateNewWidgetPosition` function:

```mermaid
flowchart TD
    A["Start: Add widget to dashboard"] --> B["Calculate widget width"]
    B --> C["Find first free row for each column"]
    C --> D["Calculate bottom-most free row per column group"]
    D --> E["Choose column group with top-most free row"]
    E --> F["Set widget position"]
    F --> G["Save widget to dashboard"]
```

The positioning algorithm:
1. Determines the width of the new widget
2. Finds the first free row for each column
3. For each possible column position, calculates the bottom-most row used by existing widgets
4. Chooses the column position that allows the new widget to be placed highest on the dashboard
5. Sets the widget's position (col, row) properties

Sources: [client/app/services/dashboard.js:83-124](), [client/app/services/dashboard.js:228-260]()

## 3. Widget System

### 3.1 Widget Types and Structure

Widgets are the building blocks of dashboards and come in different types:

```mermaid
classDiagram
    class Widget {
        +id: number
        +dashboard_id: number
        +visualization_id: number
        +text: string
        +options: object
        +type: enum
    }
    
    class WidgetTypeEnum {
        <<enumeration>>
        TEXTBOX
        VISUALIZATION
        RESTRICTED
    }
    
    Widget --> WidgetTypeEnum: has type
    
    class TextWidget {
        +text: string
    }
    
    class VisualizationWidget {
        +visualization_id: number
        +visualization: Visualization
    }
    
    class RestrictedWidget {
        +restricted: boolean
    }
    
    Widget <|-- TextWidget
    Widget <|-- VisualizationWidget
    Widget <|-- RestrictedWidget
```

Each widget type serves a different purpose:
- **Visualization widgets**: Display query results using visualizations
- **Text widgets**: Display markdown text for annotations or explanations
- **Restricted widgets**: Widgets the user doesn't have permission to view

Sources: [client/app/services/widget.js:25-29](), [client/app/services/widget.js:116-123]()

### 3.2 Widget API

The backend provides API endpoints for managing widgets:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/widgets` | POST | Add a widget to a dashboard |
| `/api/widgets/:id` | POST | Update a widget |
| `/api/widgets/:id` | DELETE | Remove a widget from a dashboard |

The widget creation endpoint accepts:
- `dashboard_id`: ID of the dashboard to add the widget to
- `visualization_id`: ID of the visualization to display (optional)
- `text`: Text content for text widgets (optional)
- `options`: Widget options including position information
- `width`: Width of the widget

Sources: [redash/handlers/widgets.py:14-81]()

### 3.3 Widget Positioning and Sizing

Widget position is determined by:
- `col`: Column position (0-based)
- `row`: Row position (0-based)
- `sizeX`: Width in grid columns
- `sizeY`: Height in grid rows
- `autoHeight`: Whether the widget should automatically adjust its height

The system calculates appropriate sizing based on visualization type:

```mermaid
flowchart TD
    A["Widget Creation"] --> B["Get default position options"]
    B --> C{"Has Visualization?"}
    C -->|Yes| D["Get visualization configuration"]
    D --> E["Apply visualization size constraints"]
    E --> F["Set final position and size"]
    C -->|No| F
    F --> G["Create Widget"]
```

Different visualization types can specify their own default and constraint sizes, which are applied during widget creation or update.

Sources: [client/app/services/widget.js:31-87](), [client/app/services/widget.js:99-114]()

## 4. Dashboard Parameters

### 4.1 Parameter Mapping System

One of the most powerful features of the dashboard system is parameter mapping, which allows query parameters to be linked together at the dashboard level:

```mermaid
flowchart TD
    subgraph "Parameter Mapping Types"
        DL["Dashboard-Level Mapping"]
        WL["Widget-Level Mapping"]
        SV["Static Value Mapping"]
    end
    
    subgraph "Query Parameters"
        QP1["Query Parameter 1"]
        QP2["Query Parameter 2"]
        QP3["Query Parameter 3"]
    end
    
    subgraph "Dashboard Parameters"
        DP["Dashboard Global Parameter"]
    end
    
    QP1 -->|"mapped to"| DP
    QP2 -->|"mapped to"| DP
    QP3 -->|"widget-level"| WL
    
    DP -->|"controls"| QP1
    DP -->|"controls"| QP2
```

Parameter mapping types:
- **Dashboard-level**: Parameters mapped to a global dashboard parameter
- **Widget-level**: Parameters specific to a single widget
- **Static value**: Parameters with a fixed value

Sources: [client/app/services/widget.js:89-93](), [client/app/services/dashboard.js:187-226]()

### 4.2 Global Parameter Resolution

When a dashboard loads, it collects parameters from all widgets and creates global parameters based on mapping:

1. Each widget provides parameters from its query
2. Parameters mapped as "dashboard-level" are grouped by mapped name
3. A global parameter is created for each group with the mapped name
4. Changes to global parameters are reflected in all linked widget parameters

The process of resolving dashboard parameters:

```mermaid
sequenceDiagram
    participant Dashboard
    participant Widget1 as Widget 1
    participant Widget2 as Widget 2
    participant Query1 as Query 1
    participant Query2 as Query 2
    
    Dashboard->>Widget1: getParameterMappings()
    Widget1->>Query1: getParametersDefs()
    Query1-->>Widget1: Return parameters
    Widget1-->>Dashboard: Return mapped parameters
    
    Dashboard->>Widget2: getParameterMappings()
    Widget2->>Query2: getParametersDefs()
    Query2-->>Widget2: Return parameters
    Widget2-->>Dashboard: Return mapped parameters
    
    Dashboard->>Dashboard: Create global parameters
    Dashboard->>Dashboard: Apply URL parameters
    Dashboard->>Widget1: Update parameters
    Dashboard->>Widget2: Update parameters
```

Sources: [client/app/services/dashboard.js:187-226](), [client/app/services/widget.js:217-248]()

## 5. Dashboard Frontend Service

The frontend Dashboard service provides methods for managing dashboards:

| Method | Description |
|--------|-------------|
| `get` | Get a dashboard by ID or slug |
| `save` | Save a new dashboard or update an existing one |
| `delete` | Delete a dashboard |
| `query` | Query dashboards with filters |
| `recent` | Get recently accessed dashboards |
| `favorite` | Mark a dashboard as favorite |
| `unfavorite` | Remove favorite status from a dashboard |
| `addWidget` | Add a widget to the dashboard |
| `getParametersDefs` | Get dashboard parameter definitions |

The dashboard service also handles:
- Dashboard widget preparation and layout
- Parameter collection and dashboard filters
- URL parameter handling

Sources: [client/app/services/dashboard.js:157-177](), [client/app/services/dashboard.js:228-260]()

## 6. Widget Lifecycle

The complete lifecycle of a widget in the dashboard system:

```mermaid
stateDiagram-v2
    [*] --> Created: Call dashboard.addWidget()
    Created --> Positioned: Calculate position
    Positioned --> Saved: Save to backend
    Saved --> Rendered: Added to dashboard.widgets
    Rendered --> Loaded: Load query result
    Loaded --> Updated: Update widget properties
    Updated --> Saved: Save changes
    Saved --> Deleted: Delete widget
    Deleted --> [*]
```

### 6.1 Widget Creation Process

1. The `addWidget` method is called on a dashboard with either a visualization or text content
2. The system calculates the optimal position for the new widget
3. A new Widget object is created with the visualization/text and position information
4. The widget is saved to the backend via the API
5. The widget is added to the dashboard's widgets collection
6. The dashboard is re-rendered to display the new widget

### 6.2 Widget Data Loading

For visualization widgets, data loading follows this process:

1. The widget's `load` method is called
2. The widget gets its associated query
3. The query executes or returns cached results
4. The query result is stored in the widget's `data` property
5. The visualization renders the query result

Sources: [client/app/services/widget.js:144-184](), [client/app/services/dashboard.js:228-260]()

## 7. Embedding Dashboards

The dashboard system supports embedding dashboards in external websites through secure public URLs. Key considerations for embedding:

- Public URLs can be enabled/disabled at the organization level
- Dashboard parameters can be passed to embedded dashboards
- Only secure parameter types are allowed in embedded dashboards

Sources: [client/cypress/integration/embed/share_embed_spec.js:1-131]()

---

# Page: Visualization System

# Visualization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cypress.config.js](cypress.config.js)
- [redash/handlers/__init__.py](redash/handlers/__init__.py)
- [redash/handlers/embed.py](redash/handlers/embed.py)
- [redash/handlers/static.py](redash/handlers/static.py)
- [viz-lib/package.json](viz-lib/package.json)
- [viz-lib/src/lib/value-format.tsx](viz-lib/src/lib/value-format.tsx)
- [viz-lib/src/visualizations/chart/plotly/fixtures/prepareData/bar/normalized.json](viz-lib/src/visualizations/chart/plotly/fixtures/prepareData/bar/normalized.json)
- [viz-lib/src/visualizations/chart/plotly/fixtures/prepareData/line-area/normalized-stacked.json](viz-lib/src/visualizations/chart/plotly/fixtures/prepareData/line-area/normalized-stacked.json)
- [viz-lib/src/visualizations/chart/plotly/fixtures/prepareData/line-area/normalized.json](viz-lib/src/visualizations/chart/plotly/fixtures/prepareData/line-area/normalized.json)
- [viz-lib/src/visualizations/chart/plotly/updateData.ts](viz-lib/src/visualizations/chart/plotly/updateData.ts)
- [viz-lib/src/visualizations/cohort/Cornelius.tsx](viz-lib/src/visualizations/cohort/Cornelius.tsx)
- [viz-lib/src/visualizations/counter/utils.ts](viz-lib/src/visualizations/counter/utils.ts)
- [viz-lib/src/visualizations/funnel/Renderer/FunnelBar.tsx](viz-lib/src/visualizations/funnel/Renderer/FunnelBar.tsx)
- [viz-lib/src/visualizations/funnel/Renderer/index.tsx](viz-lib/src/visualizations/funnel/Renderer/index.tsx)
- [viz-lib/webpack.config.js](viz-lib/webpack.config.js)
- [viz-lib/yarn.lock](viz-lib/yarn.lock)
- [yarn.lock](yarn.lock)

</details>



This document explains Redash's visualization system, which transforms query results into visual representations like charts, tables, and other graphical formats. For information about how dashboards organize and display these visualizations, see [Dashboard System](#5.2).

## Overview

The Redash visualization system is implemented as a standalone React-based library called `@redash/viz`. This library provides a collection of visualization components that render query results in various formats. The system is designed to be modular, supporting multiple visualization types with customizable options.

### Visualization System Diagram

```mermaid
graph TD
    subgraph "Frontend Components"
        QueryResultView["QueryResultView"]
        VisualizationRenderer["VisualizationRenderer"]
        VisualizationEditor["VisualizationEditor"]
        EmbeddedView["EmbeddedVisualization"]
    end

    subgraph "Visualization Library (@redash/viz)"
        VisRegistration["Visualization Registration"]
        VisRenderer["Visualization Renderers"]
        VisEditor["Visualization Editors"]
        DataPrep["Data Preparation"]
        FormatUtils["Formatting Utilities"]
    end

    subgraph "Visualization Types"
        Chart["Chart (Plotly)"]
        Table["Table"]
        Counter["Counter"]
        Funnel["Funnel"]
        Map["Map (Leaflet)"]
        Cohort["Cohort"]
        BoxPlot["Box Plot"]
        Sankey["Sankey"]
        WordCloud["Word Cloud"]
        Sunburst["Sunburst"]
        PivotTable["Pivot Table"]
    end

    subgraph "External Libraries"
        Plotly["Plotly.js"]
        Leaflet["Leaflet"]
        D3["D3.js"]
        Numeral["Numeral.js"]
    end

    QueryResultView --> VisualizationRenderer
    VisualizationRenderer --> VisRenderer
    VisualizationEditor --> VisEditor
    EmbeddedView --> VisRenderer

    VisRegistration --> VisRenderer
    VisRegistration --> VisEditor
    
    VisRenderer --> DataPrep
    VisRenderer --> FormatUtils
    VisRenderer --> Chart
    VisRenderer --> Table
    VisRenderer --> Counter
    VisRenderer --> Funnel
    VisRenderer --> Map
    VisRenderer --> Cohort
    VisRenderer --> BoxPlot
    VisRenderer --> Sankey
    VisRenderer --> WordCloud
    VisRenderer --> Sunburst
    VisRenderer --> PivotTable

    Chart --> Plotly
    Map --> Leaflet
    WordCloud --> D3
    DataPrep --> Numeral
    FormatUtils --> Numeral
```

Sources: `viz-lib/package.json`, `viz-lib/src/lib/value-format.tsx`

## Visualization Rendering Pipeline

```mermaid
sequenceDiagram
    participant QR as "Query Result"
    participant VR as "VisualizationRenderer"
    participant DP as "Data Preparation"
    participant VT as "Visualization Type Renderer"
    participant EL as "External Library (e.g., Plotly)"
    
    QR->>VR: Raw query result data
    VR->>DP: Forward data for processing
    DP->>DP: Format values
    DP->>DP: Transform data based on visualization type
    DP->>DP: Apply visualization options
    DP->>VT: Pass prepared data
    VT->>EL: Configure external library
    EL->>VT: Render visualization
    VT->>VR: Return rendered component
```

Sources: `viz-lib/src/visualizations/chart/plotly/updateData.ts`, `viz-lib/src/lib/value-format.tsx`

## Visualization Types

Redash supports the following visualization types:

| Type | Description | Rendering Library |
|------|-------------|------------------|
| Chart | Bar, line, area, scatter, pie charts | Plotly.js |
| Table | Tabular data display | React/Antd |
| Counter | Single value with comparison | React |
| Funnel | Multi-stage conversion analysis | React/Antd |
| Map | Geographical data visualization | Leaflet |
| Cohort | Cohort analysis with retention metrics | React (Cornelius) |
| Box Plot | Statistical distribution visualization | Plotly.js |
| Pivot Table | Interactive cross-tabulation | react-pivottable |
| Word Cloud | Text frequency visualization | D3.js |
| Sunburst | Hierarchical data visualization | Plotly.js |
| Sankey | Flow diagram | Plotly.js |

Sources: `viz-lib/package.json`, `viz-lib/src/visualizations/funnel/Renderer/index.tsx`, `viz-lib/src/visualizations/cornelius.tsx`

## Data Preparation

Before visualization, query results undergo a transformation process to prepare them for rendering. This includes:

1. **Value formatting**: Converting raw values to human-readable formats
2. **Series transformation**: Reshaping data for specific visualization types
3. **Percentages calculation**: Computing relative values for stacked charts or percentages
4. **Text generation**: Creating tooltips and data labels

For example, in chart visualizations, the `updateData` function processes the data as follows:

```mermaid
flowchart TD
    A["Raw Query Result"] --> B["Filter Visible Series"]
    B --> C{"Determine Chart Type"}
    C -->|"Pie"| D["Update Pie Data"]
    C -->|"Line/Area"| E["Update Line/Area Data"]
    C -->|"Other (Bar/Scatter/etc.)"| F["Update Default Data"]
    D --> G["Update Series Text"]
    E --> H["Apply Percent Values"]
    E --> I{"Stacking Enabled?"}
    I -->|"Yes"| J["Calculate Cumulative Values"]
    I -->|"No"| K{"Unified X Axis?"}
    K -->|"Yes"| L["Update X Axis Values"]
    F --> M["Apply Percent Values"]
    F --> N{"Unified X Axis?"}
    N -->|"Yes"| O["Update X Axis Values"]
    J --> G
    L --> G
    O --> G
    M --> G
```

Sources: `viz-lib/src/visualizations/chart/plotly/updateData.ts`, `viz-lib/src/lib/value-format.tsx`

## Value Formatting

The visualization system provides utilities for formatting different types of values:

1. **Text formatting**: `createTextFormatter` for formatting text values and highlighting links
2. **Date/time formatting**: `createDateTimeFormatter` for formatting dates according to specified formats
3. **Boolean formatting**: `createBooleanFormatter` for converting boolean values to custom text representations
4. **Numeric formatting**: `createNumberFormatter` for formatting numbers with custom formats

These utilities are used across all visualization types to ensure consistent formatting.

Sources: `viz-lib/src/lib/value-format.tsx`

## Chart Visualization

Charts are one of the most complex visualization types in Redash, supporting various subtypes (bar, line, pie, etc.). The chart visualization uses Plotly.js for rendering and provides extensive customization options.

The chart data preparation process handles:

1. **Percent values**: Converting absolute values to percentages when enabled
2. **Stacking**: Calculating cumulative values for stacked charts
3. **Unified X-axis**: Ensuring all series share the same X-axis values
4. **Data labels**: Generating text for data points, including formatting

Special handling exists for different chart types:

- **Line/Area charts**: Support for stacking, percent values, and unified X-axis
- **Bar charts**: Support for grouped or stacked bars
- **Pie charts**: Special text formatting for sectors
- **Scatter plots**: Support for error bars and size-based bubbles

Sources: `viz-lib/src/visualizations/chart/plotly/updateData.ts`, `viz-lib/src/visualizations/chart/plotly/fixtures/prepareData/bar/normalized.json`, `viz-lib/src/visualizations/chart/plotly/fixtures/prepareData/line-area/normalized.json`, `viz-lib/src/visualizations/chart/plotly/fixtures/prepareData/line-area/normalized-stacked.json`

## Funnel Visualization

The Funnel visualization displays multi-stage conversion processes. It calculates:

1. The absolute value at each stage
2. The percentage of the maximum value
3. The percentage relative to the previous stage

```mermaid
graph TD
    RawData["Raw Data"] --> PrepareData["prepareData()"]
    PrepareData --> CalculatePercentages["Calculate % of Max and % of Previous"]
    CalculatePercentages --> FormatValues["Format Values"]
    FormatValues --> RenderTable["Render Funnel Table"]
    RenderTable --> FunnelBars["Render Funnel Bars"]
```

The Funnel visualization uses the Antd Table component to display the data and custom FunnelBar components to visualize the relative values.

Sources: `viz-lib/src/visualizations/funnel/Renderer/index.tsx`, `viz-lib/src/visualizations/funnel/Renderer/FunnelBar.tsx`

## Counter Visualization

The Counter visualization displays a single value, optionally with a comparison to a target value. It supports:

1. Formatting options for the displayed value
2. Optional trend indicator for comparison with target value
3. Tooltip with additional information

The Counter calculation includes special handling for:

- Row selection (which row to display)
- Value formatting with custom decimal and thousand separators
- Target value comparison and trend calculation

Sources: `viz-lib/src/visualizations/counter/utils.ts`

## Cohort Visualization

The Cohort visualization is based on the Cornelius library (ported to React) and displays cohort analysis results. It shows:

1. Retention or conversion rates across time periods
2. Absolute or percentage values
3. Color-coded cells based on value

The implementation handles:

- Time interval formatting (daily, weekly, monthly, yearly)
- Value formatting (absolute values and percentages)
- Color scale generation based on value range
- Text color selection for optimal contrast against background

Sources: `viz-lib/src/visualizations/cohort/Cornelius.tsx`

## Embedding Visualizations

Redash provides the ability to embed visualizations in external websites. This is handled by endpoints in the backend:

```mermaid
graph TD
    EmbedRoute["Embed route: /embed/query/<query_id>/visualization/<visualization_id>"]
    PublicDashboard["Public dashboard route: /public/dashboards/<token>"]
    
    EmbedRoute --> RecordEvent["Record view event"]
    PublicDashboard --> CheckToken["Check API token"]
    CheckToken --> RecordEvent
    RecordEvent --> RenderIndex["Render index page with visualization"]
```

The embedding functionality:

1. Validates authentication and permissions
2. Records view events for analytics
3. Renders the visualization in a simplified UI

Sources: `redash/handlers/embed.py`, `redash/handlers/static.py`, `redash/handlers/__init__.py`

## Integration with Redash Frontend

The visualization system integrates with the Redash frontend through:

1. The query results page, which renders visualizations based on query results
2. The dashboard page, which displays multiple visualizations
3. The query editor, which provides a preview of visualizations

The visualization library is packaged as a separate module (`@redash/viz`) and built using webpack:

```mermaid
graph TD
    SrcFiles["Source files (.js, .jsx, .ts, .tsx)"]
    LessFiles["Style files (.less)"]
    
    SrcFiles --> BabelTransform["Babel transformation"]
    LessFiles --> LessLoader["Less loader"]
    
    BabelTransform --> WebpackBundling["Webpack bundling"]
    LessLoader --> WebpackBundling
    
    WebpackBundling --> RedashVizLibrary["@redash/viz library (UMD)"]
    RedashVizLibrary --> RedashFrontend["Redash Frontend"]
```

The build process includes:

1. TypeScript compilation
2. Babel transformation for backward compatibility
3. Webpack bundling for browser use
4. Less compilation for styles

Sources: `viz-lib/webpack.config.js`, `viz-lib/package.json`

## Conclusion

The Redash Visualization System provides a flexible and extensible framework for visualizing query results. With support for multiple visualization types and extensive customization options, it can handle a wide range of data visualization needs. The system's modular architecture allows for easy addition of new visualization types and enhancement of existing ones.

---

# Page: Embedding and Sharing

# Embedding and Sharing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [migrations/versions/71477dadd6ef_favorites_unique_constraint.py](migrations/versions/71477dadd6ef_favorites_unique_constraint.py)
- [redash/handlers/__init__.py](redash/handlers/__init__.py)
- [redash/handlers/api.py](redash/handlers/api.py)
- [redash/handlers/dashboards.py](redash/handlers/dashboards.py)
- [redash/handlers/embed.py](redash/handlers/embed.py)
- [redash/handlers/favorites.py](redash/handlers/favorites.py)
- [redash/handlers/queries.py](redash/handlers/queries.py)
- [redash/handlers/static.py](redash/handlers/static.py)
- [redash/handlers/users.py](redash/handlers/users.py)
- [redash/models/users.py](redash/models/users.py)
- [tests/handlers/test_dashboards.py](tests/handlers/test_dashboards.py)
- [tests/handlers/test_favorites.py](tests/handlers/test_favorites.py)
- [tests/handlers/test_queries.py](tests/handlers/test_queries.py)
- [tests/handlers/test_users.py](tests/handlers/test_users.py)
- [tests/models/test_users.py](tests/models/test_users.py)

</details>



This document describes Redash's functionality for sharing visualizations, queries, and dashboards with users who don't have Redash accounts, as well as embedding these components in external websites or applications. For information about creating visualizations, see [Visualization System](#5.3).

## Overview

Redash provides several methods for sharing and embedding your data visualizations:

1. **Public Dashboards** - Share entire dashboards via public URLs
2. **Embedded Visualizations** - Embed individual visualizations in external websites
3. **API Access** - Access query results programmatically via API keys

These features allow you to share Redash content with stakeholders who don't have Redash accounts or to integrate visualizations into other platforms.

Sources: [redash/handlers/embed.py:1-62](), [redash/handlers/dashboards.py:273-290]()

## Sharing Workflow

The diagram below illustrates the overall workflow for sharing and embedding Redash content:

```mermaid
flowchart TD
    User["User"]
    Dashboard["Dashboard"]
    Query["Query"]
    Visualization["Visualization"]
    ApiKey["ApiKey"]
    PublicUrl["Public URL"]
    ExternalSite["External Website"]
    
    User -->|"Creates"| Dashboard
    User -->|"Creates"| Query
    Query -->|"Has"| Visualization
    Dashboard -->|"Contains"| Visualization
    
    User -->|"Shares Dashboard"| ApiKey
    User -->|"Regenerates"| ApiKey
    ApiKey -->|"Generates"| PublicUrl
    
    PublicUrl -->|"Access"| Dashboard
    Visualization -->|"Embed"| ExternalSite
```

Sources: [redash/handlers/dashboards.py:296-348](), [redash/handlers/queries.py:402-419]()

## Dashboard Sharing

Dashboards can be shared with users who don't have Redash accounts by creating a public URL.

### Sharing a Dashboard

To share a dashboard publicly:

1. The dashboard owner or an admin uses the share feature
2. The system creates an API key associated with the dashboard
3. A public URL is generated using this API key
4. This URL can be shared with anyone

The endpoint for sharing dashboards is handled by `DashboardShareResource`:

```mermaid
sequenceDiagram
    participant User
    participant DashboardShareResource as "Dashboard Share Resource"
    participant ApiKey as "API Key Model"
    participant DB as "Database"
    
    User->>DashboardShareResource: POST /api/dashboards/{id}/share
    DashboardShareResource->>ApiKey: create_for_object(dashboard, user)
    ApiKey->>DB: Save API key
    DashboardShareResource->>User: Return public_url and api_key
```

Sources: [redash/handlers/dashboards.py:296-325]()

### Disabling Public Access

To disable public access to a dashboard:

1. The dashboard owner or an admin uses the disable sharing feature
2. The system deactivates the API key associated with the dashboard

The endpoint for disabling public access is also handled by `DashboardShareResource`:

```mermaid
sequenceDiagram
    participant User
    participant DashboardShareResource as "Dashboard Share Resource"
    participant ApiKey as "API Key Model"
    participant DB as "Database"
    
    User->>DashboardShareResource: DELETE /api/dashboards/{id}/share
    DashboardShareResource->>ApiKey: get_by_object(dashboard)
    DashboardShareResource->>ApiKey: set active=False
    ApiKey->>DB: Save API key
    DashboardShareResource->>User: Return success
```

Sources: [redash/handlers/dashboards.py:327-348]()

## Query API Keys

Each query in Redash has an associated API key that can be used to access the query results programmatically.

### Regenerating Query API Key

If you need to invalidate an existing API key for a query and generate a new one:

1. The query owner or an admin can regenerate the API key
2. The system creates a new random API key for the query
3. The old API key is invalidated

This functionality is handled by `QueryRegenerateApiKeyResource`:

```mermaid
sequenceDiagram
    participant User
    participant QueryRegenerateApiKeyResource as "Query Regenerate API Key Resource"
    participant Query as "Query Model"
    participant DB as "Database"
    
    User->>QueryRegenerateApiKeyResource: POST /api/queries/{id}/regenerate_api_key
    QueryRegenerateApiKeyResource->>Query: regenerate_api_key()
    Query->>DB: Save new API key
    QueryRegenerateApiKeyResource->>User: Return updated query with new API key
```

Sources: [redash/handlers/queries.py:402-419]()

## Embedding Visualizations

Redash allows you to embed individual visualizations in external websites or applications.

### Embedding Endpoint

The endpoint for embedding visualizations is `/embed/query/<query_id>/visualization/<visualization_id>`:

```mermaid
flowchart LR
    ExternalSite["External Website"]
    EmbedEndpoint["Embed Endpoint"]
    QueryResource["Query Resource"]
    VisualizationResource["Visualization Resource"]
    QueryRunner["Query Runner"]
    
    ExternalSite -->|"Request"| EmbedEndpoint
    EmbedEndpoint -->|"Get"| QueryResource
    EmbedEndpoint -->|"Get"| VisualizationResource
    QueryResource -->|"Execute"| QueryRunner
    EmbedEndpoint -->|"Render"| ExternalSite
```

This endpoint is secured with the `@csp_allows_embeding` decorator, which modifies the Content Security Policy to allow embedding.

Sources: [redash/handlers/embed.py:17-36]()

## Authentication for Shared Resources

When resources (dashboards, queries) are shared publicly, they are accessed through API tokens rather than user credentials.

### API User Model

The `ApiUser` class handles authentication for API access:

```mermaid
classDiagram
    class ApiUser {
        +id: String
        +name: String
        +object: Object
        +group_ids: Array
        +org: Organization
        +is_api_user(): Boolean
        +org_id: Integer
        +permissions: Array
        +has_access(obj, access_type): Boolean
        +get_actual_user(): String
    }
    
    class UserMixin {
    }
    
    class PermissionsCheckMixin {
        +has_permission(permission): Boolean
        +has_permissions(permissions): Boolean
    }
    
    UserMixin <|-- ApiUser
    PermissionsCheckMixin <|-- ApiUser
```

When accessing a shared resource, the system creates an `ApiUser` instance using the API key and associates it with the requested resource.

Sources: [redash/models/users.py:387-422]()

## Public Dashboard Access

The `PublicDashboardResource` handles access to public dashboards:

```mermaid
sequenceDiagram
    participant ExternalUser as "External User"
    participant PublicDashboardResource as "Public Dashboard Resource"
    participant ApiKey as "API Key Model"
    participant Dashboard as "Dashboard Model"
    
    ExternalUser->>PublicDashboardResource: GET /public/dashboards/{token}
    alt User is ApiUser
        PublicDashboardResource->>Dashboard: Get dashboard from ApiUser.object
    else User is not ApiUser
        PublicDashboardResource->>ApiKey: get_by_api_key(token)
        ApiKey->>Dashboard: Get dashboard from ApiKey.object
    end
    PublicDashboardResource->>ExternalUser: Return dashboard content
```

Sources: [redash/handlers/dashboards.py:273-292](), [redash/handlers/embed.py:39-61]()

## Security Considerations

### Content Security Policy

Redash uses Content Security Policy (CSP) to control which resources can be loaded by embedded content. The `@csp_allows_embeding` decorator is used to modify the CSP headers for embedded content.

### API Key Permissions

API users created for shared resources have limited permissions:

```python
@property
def permissions(self):
    return ["view_query"]
```

This ensures that users accessing shared resources can only view the content but not modify it.

### Disable Public URLs

Organizations can disable the public URL feature entirely by setting the `disable_public_urls` setting:

```python
if self.current_org.get_setting("disable_public_urls"):
    abort(400, message="Public URLs are disabled.")
```

Sources: [redash/models/users.py:414-415](), [redash/handlers/dashboards.py:283-284]()

## System Architecture

The diagram below shows how embedding and sharing components interact with the rest of the Redash system:

```mermaid
flowchart TD
    subgraph "Frontend"
        FEComponents["React Components"]
        FEServices["Services"]
    end

    subgraph "API Handlers"
        EmbedHandler["Embed Handler"]
        DashboardShareHandler["Dashboard Share Handler"]
        QueryRegenerateApiKeyHandler["Query API Key Handler"]
        PublicDashboardHandler["Public Dashboard Handler"]
    end

    subgraph "Models"
        ApiKeyModel["ApiKey Model"]
        DashboardModel["Dashboard Model"]
        QueryModel["Query Model"]
        UserModel["User Model"]
        ApiUserModel["ApiUser Model"]
    end

    subgraph "External Access"
        ExternalWebsite["External Website"]
        PublicUser["Public User"]
        APIConsumer["API Consumer"]
    end

    FEComponents --> FEServices
    FEServices --> DashboardShareHandler
    FEServices --> QueryRegenerateApiKeyHandler
    
    DashboardShareHandler --> ApiKeyModel
    DashboardShareHandler --> DashboardModel
    
    QueryRegenerateApiKeyHandler --> QueryModel
    
    ExternalWebsite --> EmbedHandler
    PublicUser --> PublicDashboardHandler
    APIConsumer --> QueryModel
    
    EmbedHandler --> QueryModel
    PublicDashboardHandler --> ApiKeyModel
    PublicDashboardHandler --> DashboardModel
    PublicDashboardHandler --> ApiUserModel
    
    ApiKeyModel --> ApiUserModel
    ApiUserModel --> UserModel
```

Sources: [redash/handlers/embed.py:1-62](), [redash/handlers/dashboards.py:273-348](), [redash/handlers/queries.py:402-419](), [redash/models/users.py:387-422]()

## Common Use Cases

### Embedding a Visualization in a Website

1. Obtain the query ID and visualization ID you want to embed
2. Use the URL format: `/embed/query/<query_id>/visualization/<visualization_id>`
3. Include this URL in an iframe on your external website

### Sharing a Dashboard with External Stakeholders

1. Navigate to the dashboard you want to share
2. Click the "Share" button
3. Copy the generated public URL
4. Share this URL with your stakeholders

### Accessing Query Results via API

1. Obtain the query API key
2. Make HTTP requests to the query results endpoint with the API key
3. Process the returned data in your application

Sources: [redash/handlers/embed.py:17-36](), [redash/handlers/dashboards.py:296-325]()

## Limitations and Best Practices

### When to Use Embedding vs. Public Dashboards

- **Embedded Visualizations**: Best for integrating specific visualizations into other applications or websites
- **Public Dashboards**: Ideal for sharing complete dashboards with multiple visualizations to external stakeholders

### Performance Considerations

- Embedded visualizations and public dashboards execute queries when accessed
- For high-traffic embedded visualizations, consider using scheduled queries to prevent excessive database load

### Security Best Practices

1. Regenerate API keys periodically to limit unauthorized access
2. Disable public URLs when not needed
3. Be careful about what data is exposed in public dashboards or embedded visualizations
4. Consider setting up query-based permissions for sensitive data

Sources: [redash/handlers/queries.py:402-419](), [redash/handlers/dashboards.py:327-348]()

---

# Page: Deployment and Operations

# Deployment and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/Dockerfile.cypress](.ci/Dockerfile.cypress)
- [.ci/compose.ci.yaml](.ci/compose.ci.yaml)
- [.ci/compose.cypress.yaml](.ci/compose.cypress.yaml)
- [.ci/docker_build](.ci/docker_build)
- [.ci/pack](.ci/pack)
- [.ci/update_version](.ci/update_version)
- [.dockerignore](.dockerignore)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/periodic-snapshot.yml](.github/workflows/periodic-snapshot.yml)
- [.github/workflows/preview-image.yml](.github/workflows/preview-image.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [bin/docker-entrypoint](bin/docker-entrypoint)
- [client/cypress/cypress.js](client/cypress/cypress.js)
- [compose.yaml](compose.yaml)
- [manage.py](manage.py)
- [netlify.toml](netlify.toml)
- [redash/settings/__init__.py](redash/settings/__init__.py)
- [redash/worker.py](redash/worker.py)
- [redash/wsgi.py](redash/wsgi.py)

</details>



This page provides an overview of deployment options, configuration, and operational concerns for running Redash in production environments. For detailed information about specific deployment methods, configuration parameters, and administration commands, see the dedicated pages on [Docker Deployment](#6.1), [Configuration Options](#6.2), and [Administration CLI](#6.3).

## Deployment Architecture

Redash operates as a distributed system with several components that work together to provide data visualization and query capabilities. The following diagram illustrates the key components of a Redash deployment:

```mermaid
flowchart TB
    subgraph "Web Tier"
        server["Redash Server (gunicorn)"]
    end

    subgraph "Background Processing"
        worker["RQ Workers"]
        scheduler["RQ Scheduler"]
    end

    subgraph "Data Storage"
        redis[(Redis)]
        postgres[(PostgreSQL)]
    end

    subgraph "External"
        datasources[(Data Sources)]
        mail["Mail Server"]
    end

    server --> redis
    server --> postgres
    worker --> redis
    worker --> postgres
    worker --> datasources
    scheduler --> redis
    scheduler --> postgres
    server --> mail
```

Sources: [bin/docker-entrypoint:44-50](), [bin/docker-entrypoint:16-23](), [bin/docker-entrypoint:4-8](), [compose.yaml:24-71](), [redash/settings/__init__.py:19-37]()

### Core Components

Redash consists of three primary service components that must be deployed and maintained:

| Component | Description | Entry Point | 
|-----------|-------------|-------------|
| Server | Web application that handles HTTP requests, serves the UI, and processes API calls | `gunicorn redash.wsgi:app` |
| Workers | Background processes that execute queries against data sources and perform other asynchronous tasks | Supervisor managing RQ workers |
| Scheduler | Process that triggers scheduled queries and manages recurring tasks | `manage.py rq scheduler` |

In addition to these services, Redash requires:

- **Redis**: Used for task queues, job coordination, and caching
- **PostgreSQL**: Primary database for storing queries, dashboards, user data, and query results

Sources: [bin/docker-entrypoint:1-146](), [redash/worker.py:1-49](), [redash/wsgi.py:1-4]()

## Deployment Options

Redash can be deployed in several ways, depending on your infrastructure requirements and preferences.

### Docker-based Deployment

The recommended and most common deployment method is using Docker. Redash provides official Docker images that include all necessary components:

```mermaid
flowchart LR
    subgraph "Docker Environment"
        subgraph "redash/redash Container"
            server["Server Process"]
        end
        
        subgraph "redash/redash Container"
            worker["Worker Processes"]
        end
        
        subgraph "redash/redash Container"
            scheduler["Scheduler Process"]
        end
        
        redis["Redis Container"]
        postgres["PostgreSQL Container"]
    end
    
    server --> redis
    worker --> redis
    scheduler --> redis
    server --> postgres
    worker --> postgres
    scheduler --> postgres
```

The Docker-based deployment uses the same container image with different entry points to run each of the three main components. For detailed instructions on Docker deployment, see the [Docker Deployment](#6.1) page.

Sources: [Dockerfile:1-120](), [compose.yaml:1-72](), [bin/docker-entrypoint:1-146]()

### Manual Deployment

While less common, Redash can be deployed manually by:

1. Setting up a Python environment
2. Installing dependencies using Poetry
3. Configuring environment variables
4. Running each component with the appropriate commands

Manual deployment requires more setup and maintenance but may be preferred in certain environments where containers aren't suitable.

Sources: [pyproject.toml]() (not in the file list but referenced in Dockerfile)

## Operational Components

The following diagram shows how the different components of Redash interact during operation:

```mermaid
sequenceDiagram
    participant User
    participant Server as "Redash Server"
    participant Worker as "RQ Worker"
    participant Scheduler as "RQ Scheduler"
    participant Redis
    participant PostgreSQL
    participant DataSource as "Data Source"
    
    Note over Scheduler: Runs scheduled<br/>queries at intervals
    Scheduler->>Redis: Enqueue scheduled job
    
    User->>Server: Execute query
    Server->>Redis: Enqueue query job
    Server->>User: Return job ID
    
    Worker->>Redis: Pull job from queue
    Worker->>DataSource: Execute query
    DataSource->>Worker: Return results
    Worker->>PostgreSQL: Store query results
    Worker->>Redis: Update job status
    
    User->>Server: Poll for results
    Server->>Redis: Check job status
    Server->>PostgreSQL: Retrieve results
    Server->>User: Return query results
```

Sources: [bin/docker-entrypoint:16-36](), [redash/worker.py:1-49]()

## Starting and Managing Services

### Container Entry Points

The Docker containers use an entry point script that supports different modes of operation. The script handles starting the server, workers, and scheduler with appropriate configuration.

| Command | Description |
|---------|-------------|
| `server` | Starts the web server using gunicorn |
| `worker` | Starts RQ workers for processing background jobs |
| `scheduler` | Starts the RQ scheduler for scheduled tasks |
| `create_db` | Initializes the database schema |
| `manage` | Provides access to the administration CLI |

Sources: [bin/docker-entrypoint:44-50](), [bin/docker-entrypoint:16-23](), [bin/docker-entrypoint:4-8](), [bin/docker-entrypoint:52-54](), [bin/docker-entrypoint:131-134]()

### Managing with Docker Compose

When using Docker Compose, you can manage the entire Redash stack with standard Docker Compose commands:

```bash
# Start all services
docker compose up -d

# Check status
docker compose ps

# View logs
docker compose logs -f

# Stop all services
docker compose down
```

You can also manage individual services:

```bash
# Restart only the worker
docker compose restart worker

# Scale workers up or down
docker compose up -d --scale worker=3
```

Sources: [compose.yaml:1-72](), [Makefile:1-81]()

## Health Monitoring

Redash provides a health check for worker processes that can be used in containerized environments to ensure workers are functioning properly:

```bash
# Check if workers are healthy
docker compose exec worker workers_healthcheck
```

This command verifies that the expected number of worker processes are active and will exit with a non-zero status code if the count is below the configured threshold.

Sources: [bin/docker-entrypoint:25-36]()

## Configuration

Redash is configured primarily through environment variables. The application reads these variables at startup and applies the configuration.

Key configuration categories include:

| Category | Description | Example Variables |
|----------|-------------|-------------------|
| Database | Connection details for PostgreSQL and Redis | `REDASH_DATABASE_URL`, `REDASH_REDIS_URL` |
| Authentication | Authentication methods and settings | `REDASH_AUTH_TYPE`, `REDASH_GOOGLE_CLIENT_ID` |
| Mail | Email server configuration for notifications | `REDASH_MAIL_SERVER`, `REDASH_MAIL_PORT` |
| Security | Security-related settings | `REDASH_COOKIE_SECRET`, `REDASH_SECRET_KEY` |
| Features | Feature flags | `REDASH_FEATURE_DISABLE_REFRESH_QUERIES` |

For a complete list of configuration options, see the [Configuration Options](#6.2) page.

Sources: [redash/settings/__init__.py:1-462]()

## Administration Tools

Redash includes a command-line interface for administrative tasks. The CLI is accessed through the `manage.py` script:

```mermaid
flowchart LR
    manage["manage.py"]
    
    subgraph "Database Commands"
        create_tables["database create_tables"]
        migrate["database migrate"]
    end
    
    subgraph "User Management"
        users_list["users list"]
        reset_password["users password"]
        grant_admin["users grant_admin"]
    end
    
    subgraph "System Commands"
        rq_scheduler["rq scheduler"]
        rq_worker["rq worker"]
        run_server["runserver"]
    end
    
    manage --> create_tables
    manage --> migrate
    manage --> users_list
    manage --> reset_password
    manage --> grant_admin
    manage --> rq_scheduler
    manage --> rq_worker
    manage --> run_server
```

For a complete list of administration commands, see the [Administration CLI](#6.3) page.

Sources: [bin/docker-entrypoint:131-134](), [manage.py:1-9]()

## Backup and Recovery

Proper backup procedures are essential for Redash operations. The two primary components that require backup are:

1. **PostgreSQL database**: Contains all user data, queries, dashboards, and cached query results
2. **Configuration**: Environment variables or configuration files

Regular database backups should be performed using standard PostgreSQL backup tools such as `pg_dump`:

```bash
# Example backup command
docker compose exec postgres pg_dump -U postgres -d postgres > redash_backup.sql
```

For a complete disaster recovery plan, ensure you have:
- Regular database backups
- Configuration backups (environment variables)
- A tested restore procedure

Sources: [compose.yaml:53-66]()

## Continuous Integration and Deployment

Redash includes configuration files for CI/CD pipelines using GitHub Actions. These workflows build, test, and publish Docker images.

The key workflows include:

1. **Tests**: Runs linting and unit tests for both backend and frontend
2. **Preview Image**: Builds and publishes a Docker preview image for testing
3. **Periodic Snapshot**: Creates periodic snapshots with version bumps

These workflows can serve as a reference for implementing your own CI/CD pipelines for Redash deployments.

Sources: [.github/workflows/ci.yml:1-178](), [.github/workflows/preview-image.yml:1-185](), [.github/workflows/periodic-snapshot.yml:1-86]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/Dockerfile.cypress](.ci/Dockerfile.cypress)
- [.ci/compose.ci.yaml](.ci/compose.ci.yaml)
- [.ci/compose.cypress.yaml](.ci/compose.cypress.yaml)
- [.ci/docker_build](.ci/docker_build)
- [.ci/pack](.ci/pack)
- [.ci/update_version](.ci/update_version)
- [.dockerignore](.dockerignore)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/periodic-snapshot.yml](.github/workflows/periodic-snapshot.yml)
- [.github/workflows/preview-image.yml](.github/workflows/preview-image.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [bin/docker-entrypoint](bin/docker-entrypoint)
- [client/cypress/cypress.js](client/cypress/cypress.js)
- [compose.yaml](compose.yaml)
- [netlify.toml](netlify.toml)
- [redash/settings/__init__.py](redash/settings/__init__.py)
- [redash/worker.py](redash/worker.py)
- [redash/wsgi.py](redash/wsgi.py)

</details>



This page explains how to deploy Redash using Docker and Docker Compose. It covers configuration options, deployment strategies, and best practices for running Redash in containers. For information about general configuration options, see [Configuration Options](#6.2).

## Overview

Redash offers Docker as the primary deployment method. The official Docker image contains all necessary components to run Redash, including the web server, background workers, and scheduler. This page focuses on production Docker deployment specifically rather than development environments.

```mermaid
flowchart TD
    subgraph "Redash Docker Deployment"
        Server["Server Container"]
        Worker["Worker Container"]
        Scheduler["Scheduler Container"]
    end

    subgraph "Data Storage"
        Redis[(Redis)]
        Postgres[(PostgreSQL)]
    end

    subgraph "External"
        DataSources[(Data Sources)]
        SMTP["SMTP Server"]
    end

    Server --> Redis
    Server --> Postgres
    Worker --> Redis
    Worker --> Postgres
    Worker --> DataSources
    Scheduler --> Redis
    Server --> SMTP
```

Sources: [compose.yaml](), [Dockerfile](), [bin/docker-entrypoint]()

## Prerequisites

Before deploying Redash with Docker, ensure you have:

1. Docker and Docker Compose installed on your host system
2. Access to a PostgreSQL database (can be containerized or external)
3. Access to a Redis instance (can be containerized or external)
4. Sufficient system resources (minimum recommended: 2GB RAM, 2 CPU cores)

## Docker Image Details

The official Redash Docker image is a multi-stage build that compiles frontend assets and sets up the backend environment.

```mermaid
flowchart TD
    subgraph "Docker Build Process"
        Frontend["Frontend Build Stage<br>Node.js 18<br>Builds client assets"]
        Backend["Backend Stage<br>Python 3.10<br>Final image"]
    end

    subgraph "Contents of Final Image"
        Server["Web Server<br>(Gunicorn)"]
        API["API Handlers"]
        QueryRunners["Query Runners"]
        Models["Data Models"]
        StaticAssets["Static Assets<br>(from frontend build)"]
    end

    Frontend --> |copy dist folder| Backend
    Backend --> Server
    Backend --> API
    Backend --> QueryRunners
    Backend --> Models
    Backend --> StaticAssets
```

Sources: [Dockerfile:1-120]()

## Container Services

Redash consists of three main services when deployed with Docker:

| Service | Description | Entry Command | Purpose |
|---------|-------------|---------------|---------|
| Server | Web/API server | `server` | Handles HTTP requests, serves UI, processes API calls |
| Worker | Background processor | `worker` | Executes queries, sends alerts, handles background jobs |
| Scheduler | Task scheduler | `scheduler` | Schedules recurring queries and maintenance tasks |

Sources: [bin/docker-entrypoint:3-110](), [redash/worker.py:1-49]()

## Docker Compose Setup

A typical production Docker Compose file for Redash should contain the following services:

```yaml
version: '3'
services:
  server:
    image: redash/redash:latest
    command: server
    ports:
      - "5000:5000"
    environment:
      REDASH_DATABASE_URL: "postgresql://postgres@postgres/postgres"
      REDASH_REDIS_URL: "redis://redis:6379/0"
      REDASH_COOKIE_SECRET: "your-secret-key-here"
      REDASH_SECRET_KEY: "another-secret-key-here"
    depends_on:
      - postgres
      - redis
    restart: always

  worker:
    image: redash/redash:latest
    command: worker
    environment:
      REDASH_DATABASE_URL: "postgresql://postgres@postgres/postgres"
      REDASH_REDIS_URL: "redis://redis:6379/0"
      REDASH_COOKIE_SECRET: "your-secret-key-here"
      REDASH_SECRET_KEY: "another-secret-key-here"
    depends_on:
      - postgres
      - redis
    restart: always

  scheduler:
    image: redash/redash:latest
    command: scheduler
    environment:
      REDASH_DATABASE_URL: "postgresql://postgres@postgres/postgres"
      REDASH_REDIS_URL: "redis://redis:6379/0"
      REDASH_COOKIE_SECRET: "your-secret-key-here"
      REDASH_SECRET_KEY: "another-secret-key-here"
    depends_on:
      - postgres
      - redis
    restart: always

  redis:
    image: redis:7-alpine
    restart: always

  postgres:
    image: postgres:latest
    environment:
      POSTGRES_HOST_AUTH_METHOD: "trust"
    volumes:
      - ./postgres-data:/var/lib/postgresql/data
    restart: always
```

Sources: [compose.yaml:1-72]()

## Initial Setup

When deploying Redash for the first time, you need to create the database schema:

```bash
# Run this once to create tables
docker compose run --rm server create_db
```

This executes the `create_db` command defined in the Docker entrypoint script.

Sources: [bin/docker-entrypoint:52-54](), [Makefile:20-21]()

## Environment Variables Configuration

Redash is configured primarily through environment variables. Here are the essential variables for Docker deployment:

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `REDASH_COOKIE_SECRET` | Secret key for cookie signing | - | Yes |
| `REDASH_SECRET_KEY` | Secret key for encrypting data source options | - | Yes |
| `REDASH_DATABASE_URL` | PostgreSQL connection string | `postgresql:///postgres` | Yes |
| `REDASH_REDIS_URL` | Redis connection string | `redis://localhost:6379/0` | Yes |
| `REDASH_HOST` | Public URL of your Redash instance | - | Yes |
| `REDASH_WEB_WORKERS` | Number of web server workers | 4 | No |
| `WORKERS_COUNT` | Number of background workers | 2 | No |
| `REDASH_MAIL_SERVER` | SMTP server address | `localhost` | No |
| `REDASH_MAIL_PORT` | SMTP server port | 25 | No |
| `REDASH_MAIL_DEFAULT_SENDER` | Default sender email | - | No |

For a complete list of configuration options, see [Configuration Options](#6.2).

Sources: [redash/settings/__init__.py:20-461]()

## Production Configuration Best Practices

When deploying Redash in production with Docker, consider the following best practices:

1. **Security**:
   - Generate strong random strings for `REDASH_COOKIE_SECRET` and `REDASH_SECRET_KEY`
   - Set `REDASH_ENFORCE_HTTPS` to `true` if behind HTTPS proxy
   - Configure proper `REDASH_MAIL_*` settings to enable email notifications

2. **Performance**:
   - Adjust `REDASH_WEB_WORKERS` based on available CPU cores (usually 2-4 per core)
   - Set `WORKERS_COUNT` based on expected query workload
   - Configure appropriate database connection pool settings

3. **Persistence**:
   - Use named volumes for PostgreSQL data
   - Consider using an external PostgreSQL database for production
   - Back up the PostgreSQL database regularly

```mermaid
flowchart TD
    subgraph "Docker Host"
        Nginx["Nginx/Reverse Proxy<br>- SSL Termination<br>- Load Balancing"]
        ServerContainer["Server Containers<br>(REDASH_WEB_WORKERS=4)"]
        WorkerContainer["Worker Containers<br>(WORKERS_COUNT=2)"]
        SchedulerContainer["Scheduler Container"]
    end
    
    subgraph "Storage"
        RedisContainer["Redis Container<br>- Job Queue<br>- Caching"]
        PostgresContainer["PostgreSQL Container<br>- Persistent Data"]
        DockerVolumes["Docker Volumes<br>- postgres-data"]
    end
    
    User["User"] -->|HTTPS| Nginx
    Nginx -->|HTTP| ServerContainer
    ServerContainer -->|Database Queries| PostgresContainer
    ServerContainer -->|Cache/Session| RedisContainer
    WorkerContainer -->|Database Queries| PostgresContainer
    WorkerContainer -->|Job Processing| RedisContainer
    SchedulerContainer -->|Scheduling| RedisContainer
    PostgresContainer --> DockerVolumes
```

Sources: [bin/docker-entrypoint:44-50](), [bin/docker-entrypoint:16-23](), [redash/settings/__init__.py:20-68]()

## Health Monitoring

The Docker image provides a health check endpoint for the worker containers. This can be used to monitor the health of the Redash workers:

```yaml
services:
  worker:
    image: redash/redash:latest
    command: worker
    healthcheck:
      test: ["CMD", "/app/bin/docker-entrypoint", "workers_healthcheck"]
      interval: 30s
      timeout: 10s
      retries: 3
```

Sources: [bin/docker-entrypoint:25-36]()

## Scaling Redash

Redash can be scaled horizontally by increasing the number of server and worker containers:

1. **Server Scaling**:
   - The server component can be scaled by running multiple containers with the same configuration
   - Use a load balancer (like Nginx) to distribute traffic

2. **Worker Scaling**:
   - Multiple worker containers can process jobs in parallel
   - Use the `WORKERS_COUNT` environment variable to control concurrency within each worker container
   - Use the `QUEUES` environment variable to have workers specialized for specific task types

```yaml
services:
  worker-queries:
    image: redash/redash:latest
    command: worker
    environment:
      QUEUES: "queries,scheduled_queries"
      WORKERS_COUNT: 4
      # other env vars...
  
  worker-default:
    image: redash/redash:latest
    command: worker
    environment:
      QUEUES: "default,emails,periodic"
      WORKERS_COUNT: 2
      # other env vars...
```

Sources: [bin/docker-entrypoint:16-23](), [redash/worker.py:10-12]()

## Upgrading Redash

To upgrade Redash to a newer version when using Docker:

1. Pull the new image:
   ```bash
   docker pull redash/redash:latest  # or a specific version tag
   ```

2. Update your docker-compose.yml file if necessary

3. Restart all containers:
   ```bash
   docker compose down
   docker compose up -d
   ```

4. Monitor logs for any errors:
   ```bash
   docker compose logs -f
   ```

## Troubleshooting

Common issues with Docker deployments of Redash:

### Database Connection Issues

If Redash can't connect to the PostgreSQL database:
- Check the `REDASH_DATABASE_URL` value
- Ensure PostgreSQL is running and accessible
- Verify that the database has been initialized with `create_db`

### Redis Connection Issues

If Redash can't connect to Redis:
- Check the `REDASH_REDIS_URL` value
- Ensure Redis is running and accessible

### Worker Not Processing Jobs

If background tasks are not being processed:
- Check worker logs with `docker compose logs worker`
- Verify Redis connection is working
- Ensure the worker container is running with `docker compose ps`
- Use the workers health check to verify worker status

Sources: [bin/docker-entrypoint:25-36](), [redash/worker.py:1-49]()

## Custom Build

For specialized deployments, you may need to build a custom Docker image:

```bash
git clone https://github.com/getredash/redash.git
cd redash
docker build -t myorg/redash:custom .
```

The Dockerfile accepts several build arguments:

| Argument | Description | Default |
|----------|-------------|---------|
| `skip_frontend_build` | Skip building frontend assets | - |
| `code_coverage` | Instrument code for coverage info | - |
| `install_groups` | Poetry install groups | `main,all_ds,dev` |

Sources: [Dockerfile:6-22](), [Dockerfile:108-112]()

## Development Environment

For development purposes, use the provided Docker Compose configuration in the repository. It's optimized for development rather than production use:

```bash
# Clone the repository
git clone https://github.com/getredash/redash.git
cd redash

# Generate the .env file
make env

# Start all services
make up
```

The development setup includes hot-reloading for both backend and frontend code.

Sources: [Makefile:3-46](), [compose.yaml:1-72]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [client/.babelrc](client/.babelrc)
- [client/.eslintrc.js](client/.eslintrc.js)
- [client/app/assets/less/main.less](client/app/assets/less/main.less)
- [client/app/config/index.js](client/app/config/index.js)
- [package.json](package.json)
- [redash/__init__.py](redash/__init__.py)
- [redash/settings/__init__.py](redash/settings/__init__.py)
- [redash/worker.py](redash/worker.py)
- [redash/wsgi.py](redash/wsgi.py)
- [tests/models/test_dashboards.py](tests/models/test_dashboards.py)
- [webpack.config.js](webpack.config.js)

</details>



## Introduction

This page documents all the configuration options available in Redash. Most configuration is done through environment variables, which makes it particularly suitable for containerized deployments like Docker. Understanding these options is essential for proper deployment, operation, and troubleshooting of your Redash instance.

For information about Docker deployment, see [Docker Deployment](#6.1).
For information about the administration command-line tools, see [Administration CLI](#6.3).

## Core Configuration

### Essential Configuration Options

These are the critical configuration options that must be set for any Redash deployment:

| Variable | Description | Default | Required |
| --- | --- | --- | --- |
| `REDASH_COOKIE_SECRET` | Secret key for cookies and cryptographic features | None | Yes |
| `REDASH_SECRET_KEY` | Secret key for encrypting data source options | Value of `REDASH_COOKIE_SECRET` | No |
| `REDASH_HOST` | Base URL of your Redash instance (e.g., "https://redash.example.com") | "" | Yes for proper functionality |
| `REDASH_DATABASE_URL` | PostgreSQL connection string | "postgresql:///postgres" | No, but recommended |
| `REDASH_REDIS_URL` | Redis connection string | "redis://localhost:6379/0" | No, but recommended |

If `REDASH_COOKIE_SECRET` is not set, the application will raise an exception during startup.

Sources: [redash/settings/__init__.py:58-67](), [redash/__init__.py:16-17]()

## Database Configuration

Redash uses PostgreSQL as its primary database and provides several configuration options to fine-tune the database connection:

| Variable | Description | Default |
| --- | --- | --- |
| `REDASH_DATABASE_URL` | Connection string for the PostgreSQL database | "postgresql:///postgres" |
| `SQLALCHEMY_MAX_OVERFLOW` | Maximum number of connections to overflow from the pool | None |
| `SQLALCHEMY_POOL_SIZE` | Number of connections to keep open | None |
| `SQLALCHEMY_DISABLE_POOL` | Disable connection pooling | False |
| `SQLALCHEMY_ENABLE_POOL_PRE_PING` | Enable connection pool pre-ping | False |

Sources: [redash/settings/__init__.py:31-39]()

## Redis and Job Queue Configuration

Redash uses Redis for caching, session storage, and as a message broker for background jobs (via RQ).

| Variable | Description | Default |
| --- | --- | --- |
| `REDASH_REDIS_URL` | Redis connection string | "redis://localhost:6379/0" |
| `RQ_REDIS_URL` | Redis connection string for RQ (job queue) | Value of `REDASH_REDIS_URL` |
| `REDASH_JOB_EXPIRY_TIME` | Time in seconds after which jobs expire | 3600 * 12 (12 hours) |
| `REDASH_JOB_DEFAULT_FAILURE_TTL` | Default time-to-live for failed jobs | 7 * 24 * 60 * 60 (7 days) |

```mermaid
flowchart TD
    subgraph "Redis"
        RedisDB[("Redis Database")]
    end
    
    subgraph "Queue System"
        RQWorker1["RQ Worker (operational)"]
        RQWorker2["RQ Worker (queries)"]
        Scheduler["Scheduler"]
    end
    
    subgraph "Queues"
        PeriodicQueue["periodic queue"]
        EmailsQueue["emails queue"]
        DefaultQueue["default queue"]
        QueriesQueue["queries queue"]
        ScheduledQueue["scheduled_queries queue"]
        SchemasQueue["schemas queue"]
    end
    
    RedisDB <--> PeriodicQueue
    RedisDB <--> EmailsQueue
    RedisDB <--> DefaultQueue
    RedisDB <--> QueriesQueue
    RedisDB <--> ScheduledQueue
    RedisDB <--> SchemasQueue
    
    RQWorker1 --> PeriodicQueue
    RQWorker1 --> EmailsQueue
    RQWorker1 --> DefaultQueue
    
    RQWorker2 --> QueriesQueue
    RQWorker2 --> ScheduledQueue
    RQWorker2 --> SchemasQueue
    
    Scheduler --> ScheduledQueue
```

Sources: [redash/settings/__init__.py:20-23](), [redash/settings/__init__.py:41](), [redash/settings/__init__.py:210-211](), [redash/worker.py:10-12]()

## Authentication Settings

Redash supports multiple authentication methods, which can be configured through the following options:

| Variable | Description | Default |
| --- | --- | --- |
| `REDASH_AUTH_TYPE` | Authentication method | "api_key" |
| `REDASH_INVITATION_TOKEN_MAX_AGE` | Maximum age of invitation tokens in seconds | 60 * 60 * 24 * 7 (7 days) |
| `REDASH_MULTI_ORG` | Enable multi-organization support | False |
| `REDASH_GOOGLE_CLIENT_ID` | Google OAuth client ID | "" |
| `REDASH_GOOGLE_CLIENT_SECRET` | Google OAuth client secret | "" |
| `REDASH_REMOTE_USER_LOGIN_ENABLED` | Enable remote user authentication | False |
| `REDASH_REMOTE_USER_HEADER` | Header for remote user authentication | "X-Forwarded-Remote-User" |
| `REDASH_LDAP_LOGIN_ENABLED` | Enable LDAP authentication | False |
| `REDASH_LDAP_USE_SSL` | Enable SSL for LDAP connection | False |
| `REDASH_LDAP_AUTH_METHOD` | LDAP authentication method (SIMPLE, ANONYMOUS, NTLM) | "SIMPLE" |
| `REDASH_LDAP_URL` | LDAP server URL | None |
| `REDASH_LDAP_BIND_DN` | DN to bind with | None |
| `REDASH_LDAP_BIND_DN_PASSWORD` | Password for LDAP bind | "" |
| `REDASH_LDAP_DISPLAY_NAME_KEY` | LDAP attribute for display name | "displayName" |
| `REDASH_LDAP_EMAIL_KEY` | LDAP attribute for email | "mail" |
| `REDASH_LDAP_CUSTOM_USERNAME_PROMPT` | Custom username prompt | "LDAP/AD/SSO username:" |
| `REDASH_LDAP_SEARCH_TEMPLATE` | LDAP search template | "(cn=%(username)s)" |
| `REDASH_LDAP_SEARCH_DN` | LDAP search DN | From `REDASH_SEARCH_DN` |

Redash also supports SAML authentication with the following options:

| Variable | Description | Default |
| --- | --- | --- |
| `REDASH_SAML_SCHEME_OVERRIDE` | Override scheme in SAML redirect URL | "" |
| `REDASH_SAML_ENCRYPTION_PEM_PATH` | Path to PEM file for SAML encryption | "" |
| `REDASH_SAML_ENCRYPTION_CERT_PATH` | Path to cert file for SAML encryption | "" |

Sources: [redash/settings/__init__.py:55-200]()

## Security Settings

Redash includes various security options to protect your instance:

| Variable | Description | Default |
| --- | --- | --- |
| `REDASH_ENFORCE_HTTPS` | Redirect HTTP to HTTPS | False |
| `REDASH_ENFORCE_HTTPS_PERMANENT` | Make HTTPS redirect permanent | False |
| `REDASH_ENFORCE_FILE_SAVE` | Force file downloads | True |
| `REDASH_ENFORCE_PRIVATE_ADDRESS_BLOCK` | Block private IP addresses in URL query runner | True |
| `REDASH_COOKIES_SECURE` | Use secure cookies | Value of `REDASH_ENFORCE_HTTPS` |
| `REDASH_SESSION_COOKIE_SECURE` | Use secure session cookies | Value of `REDASH_COOKIES_SECURE` |
| `REDASH_SESSION_COOKIE_HTTPONLY` | Use HttpOnly session cookies | True |
| `REDASH_SESSION_EXPIRY_TIME` | Session expiry time in seconds | 60 * 60 * 6 (6 hours) |
| `REDASH_REMEMBER_COOKIE_SECURE` | Use secure remember cookies | Value of `REDASH_COOKIES_SECURE` |
| `REDASH_REMEMBER_COOKIE_HTTPONLY` | Use HttpOnly remember cookies | True |
| `REDASH_REMEMBER_COOKIE_DURATION` | Remember cookie duration in seconds | 60 * 60 * 24 * 31 (31 days) |
| `REDASH_FRAME_OPTIONS` | X-Frame-Options header value | "deny" |
| `REDASH_FRAME_OPTIONS_ALLOW_FROM` | Allowed origins for X-Frame-Options | "" |
| `REDASH_CONTENT_SECURITY_POLICY` | Content Security Policy header value | "default-src 'self'..." |
| `REDASH_CONTENT_SECURITY_POLICY_REPORT_URI` | URI for CSP violation reports | "" |
| `REDASH_CONTENT_SECURITY_POLICY_REPORT_ONLY` | Only report CSP violations, don't enforce | False |
| `REDASH_CONTENT_SECURITY_POLICY_NONCE_IN` | Comma separated list of directives to add nonce to | "" |
| `REDASH_REFERRER_POLICY` | Referrer-Policy header value | "strict-origin-when-cross-origin" |
| `REDASH_FEATURE_POLICY` | Feature-Policy header value | "" |
| `REDASH_ENFORCE_CSRF` | Enforce CSRF token validation on API requests | False |
| `REDASH_CSRF_TIME_LIMIT` | Time limit for CSRF tokens in seconds | 3600 * 6 (6 hours) |

Sources: [redash/settings/__init__.py:70-134](), [redash/settings/__init__.py:452-458]()

## Email Configuration

Email configuration is essential for alerts, invitations, and other notifications:

| Variable | Description | Default |
| --- | --- | --- |
| `REDASH_MAIL_SERVER` | SMTP server address | "localhost" |
| `REDASH_MAIL_PORT` | SMTP server port | 25 |
| `REDASH_MAIL_USE_TLS` | Use TLS for SMTP | False |
| `REDASH_MAIL_USE_SSL` | Use SSL for SMTP | False |
| `REDASH_MAIL_USERNAME` | SMTP username | None |
| `REDASH_MAIL_PASSWORD` | SMTP password | None |
| `REDASH_MAIL_DEFAULT_SENDER` | Default sender email address | None |
| `REDASH_MAIL_MAX_EMAILS` | Maximum number of emails to send in a batch | None |
| `REDASH_MAIL_ASCII_ATTACHMENTS` | Convert attachments to ASCII | False |
| `REDASH_SEND_FAILURE_EMAIL_INTERVAL` | Interval between failure emails (seconds) | 60 |
| `REDASH_MAX_FAILURE_REPORTS_PER_QUERY` | Maximum failure reports per query | 100 |
| `REDASH_ALERTS_DEFAULT_MAIL_SUBJECT_TEMPLATE` | Template for alert email subjects | "Alert: {alert_name} changed status to {state}" |
| `REDASH_ALERTS_DEFAULT_MAIL_BODY_TEMPLATE_FILE` | Template file for alert email bodies | "templates/emails/alert.html" |

Sources: [redash/settings/__init__.py:229-256](), [redash/__init__.py:49]()

## Query Execution Settings

These settings control how queries are executed and cached:

| Variable | Description | Default |
| --- | --- | --- |
| `REDASH_QUERY_RESULTS_CLEANUP_ENABLED` | Enable cleanup of old query results | True |
| `REDASH_QUERY_RESULTS_CLEANUP_COUNT` | Number of query results to cleanup each time | 100 |
| `REDASH_QUERY_RESULTS_CLEANUP_MAX_AGE` | Maximum age of query results to keep (in days) | 7 |
| `REDASH_QUERY_RESULTS_EXPIRED_TTL_ENABLED` | Enable TTL expiry for query results | False |
| `REDASH_QUERY_RESULTS_EXPIRED_TTL` | TTL for query results (in seconds) | 86400 (1 day) |
| `REDASH_SCHEDULED_QUERY_TIME_LIMIT` | Time limit for scheduled queries (in seconds, -1 for no limit) | -1 |
| `REDASH_ADHOC_QUERY_TIME_LIMIT` | Time limit for adhoc queries (in seconds, -1 for no limit) | -1 |
| `REDASH_SCHEMAS_REFRESH_SCHEDULE` | Schedule for refreshing data source schemas (in minutes) | 30 |
| `REDASH_SCHEMAS_REFRESH_TIMEOUT` | Timeout for schema refresh operations (in seconds) | 300 |

```mermaid
flowchart TD
    subgraph "Query Execution Flow"
        QueryObject["Query Object"]
        QueryExecutor["Query Executor"]
        CacheCheck["Cache Check"]
        RunQuery["Execute Query"]
        StoreResults["Store Results"]
        ReturnResults["Return Results"]
    end
    
    subgraph "Storage"
        RedisCache[("Redis Cache")]
        PostgresResults[("PostgreSQL Query Results")]
    end
    
    QueryObject --> QueryExecutor
    QueryExecutor --> CacheCheck
    CacheCheck --> RedisCache
    RedisCache -- "Cache Hit" --> PostgresResults
    RedisCache -- "Cache Miss" --> RunQuery
    RunQuery --> StoreResults
    StoreResults --> PostgresResults
    PostgresResults --> ReturnResults
```

Sources: [redash/settings/__init__.py:43-53](), [redash/settings/__init__.py:204-208]()

## Query Runners Configuration

Redash supports a wide range of data sources through query runners. These settings control which query runners are enabled:

| Variable | Description | Default |
| --- | --- | --- |
| `REDASH_ENABLED_QUERY_RUNNERS` | Comma-separated list of enabled query runners | [Built-in query runners] |
| `REDASH_ADDITIONAL_QUERY_RUNNERS` | Comma-separated list of additional query runners to enable | "" |
| `REDASH_DISABLED_QUERY_RUNNERS` | Comma-separated list of query runners to disable | "" |

The default query runners include support for:
- SQL databases (PostgreSQL, MySQL, Redshift, etc.)
- NoSQL databases (MongoDB, Elasticsearch, etc.)
- Cloud services (BigQuery, Athena, etc.)
- APIs and other data sources

Database-specific configuration options:
- `REDASH_BIGQUERY_HTTP_TIMEOUT`: Timeout for BigQuery requests in seconds (default: 600)
- `REDASH_SCHEMA_RUN_TABLE_SIZE_CALCULATIONS`: Enable enhanced schema fetching (default: False)
- `REDASH_KYLIN_OFFSET`: Offset for Kylin queries (default: 0)
- `REDASH_KYLIN_LIMIT`: Limit for Kylin queries (default: 50000)
- `REDASH_KYLIN_ACCEPT_PARTIAL`: Accept partial results from Kylin (default: False)

Sources: [redash/settings/__init__.py:277-354](), [redash/settings/__init__.py:425-441]()

## Alert Destinations Configuration

Redash can send alerts to various destinations:

| Variable | Description | Default |
| --- | --- | --- |
| `REDASH_ENABLED_DESTINATIONS` | Comma-separated list of enabled alert destinations | [Built-in destinations] |
| `REDASH_ADDITIONAL_DESTINATIONS` | Comma-separated list of additional destinations to enable | "" |
| `REDASH_FEATURE_EXTENDED_ALERT_OPTIONS` | Enable extended alert options | False |

Built-in alert destinations include:
- Email
- Slack
- Webhook
- Discord
- Mattermost
- PagerDuty
- Microsoft Teams
- And others

Sources: [redash/settings/__init__.py:360-379](), [redash/settings/__init__.py:423]()

## UI and Frontend Settings

These settings control the user interface and frontend behavior:

| Variable | Description | Default |
| --- | --- | --- |
| `REDASH_STATIC_ASSETS_PATH` | Path to static assets | "../client/dist/" |
| `REDASH_FLASK_TEMPLATE_PATH` | Path to Flask templates | Same as `REDASH_STATIC_ASSETS_PATH` |
| `REDASH_DASHBOARD_REFRESH_INTERVALS` | Dashboard refresh intervals in seconds | "60,300,600,1800,3600,43200,86400" |
| `REDASH_QUERY_REFRESH_INTERVALS` | Query refresh intervals in seconds | "60,300,600,900,1800,3600,..." |
| `REDASH_PAGE_SIZE` | Default page size for results | 20 |
| `REDASH_PAGE_SIZE_OPTIONS` | Available page size options | "5,10,20,50,100" |
| `REDASH_TABLE_CELL_MAX_JSON_SIZE` | Maximum JSON size for table cells | 50000 |
| `REDASH_ALLOW_SCRIPTS_IN_USER_INPUT` | Allow scripts in user input | False |
| `REDASH_FEATURE_DISABLE_REFRESH_QUERIES` | Disable automatic query refresh | False |
| `REDASH_FEATURE_SHOW_QUERY_RESULTS_COUNT` | Show query results count | True |
| `REDASH_FEATURE_ALLOW_CUSTOM_JS_VISUALIZATIONS` | Allow custom JS visualizations | True |
| `REDASH_FEATURE_AUTO_PUBLISH_NAMED_QUERIES` | Auto-publish named queries | True |
| `REDASH_VERSION_CHECK` | Enable version checking | True |
| `REDASH_ALLOW_PARAMETERS_IN_EMBEDS` | Allow parameters in embeds (deprecated) | False |

Sources: [redash/settings/__init__.py:202-203](), [redash/settings/__init__.py:388-432]()

## Logging Configuration

Redash provides several options to configure logging:

| Variable | Description | Default |
| --- | --- | --- |
| `REDASH_LOG_LEVEL` | Logging level | "INFO" |
| `REDASH_LOG_STDOUT` | Log to stdout instead of stderr | False |
| `REDASH_LOG_PREFIX` | Prefix for log messages | "" |
| `REDASH_LOG_FORMAT` | Format for log messages | "[timestamp][PID:pid][level][name] message" |
| `REDASH_RQ_WORKER_JOB_LOG_FORMAT` | Format for RQ worker job logs | Custom format with job info |

Sources: [redash/settings/__init__.py:213-227](), [redash/__init__.py:27-44](), [redash/worker.py:28-48]()

## Rate Limiting and CORS Configuration

Redash includes settings for rate limiting and CORS (Cross-Origin Resource Sharing):

| Variable | Description | Default |
| --- | --- | --- |
| `REDASH_RATELIMIT_ENABLED` | Enable rate limiting | True |
| `REDASH_THROTTLE_LOGIN_PATTERN` | Rate limit pattern for login | "50/hour" |
| `REDASH_LIMITER_STORAGE` | Storage backend for rate limiter | Value of `REDASH_REDIS_URL` |
| `REDASH_THROTTLE_PASS_RESET_PATTERN` | Rate limit pattern for password reset | "10/hour" |
| `REDASH_CORS_ACCESS_CONTROL_ALLOW_ORIGIN` | Allowed origins for CORS | "" |
| `REDASH_CORS_ACCESS_CONTROL_ALLOW_CREDENTIALS` | Allow credentials for CORS | False |
| `REDASH_CORS_ACCESS_CONTROL_REQUEST_METHOD` | Allowed methods for CORS | "GET, POST, PUT" |
| `REDASH_CORS_ACCESS_CONTROL_ALLOW_HEADERS` | Allowed headers for CORS | "Content-Type" |

Sources: [redash/settings/__init__.py:262-275](), [redash/__init__.py:52]()

## Miscellaneous Configuration Options

These options don't fit into the categories above:

| Variable | Description | Default |
| --- | --- | --- |
| `REDASH_EVENT_REPORTING_WEBHOOKS` | Webhooks for event reporting | "" |
| `REDASH_SENTRY_DSN` | Sentry DSN for error tracking | "" |
| `REDASH_SENTRY_ENVIRONMENT` | Environment name for Sentry | None |
| `REDASH_STATSD_HOST` | StatsD host | "127.0.0.1" |
| `REDASH_STATSD_PORT` | StatsD port | 8125 |
| `REDASH_STATSD_PREFIX` | StatsD metrics prefix | "redash" |
| `REDASH_STATSD_USE_TAGS` | Use tags with StatsD | False |
| `REDASH_BLOCKED_DOMAINS` | Comma-separated list of blocked email domains | "qq.com" |
| `REDASH_SQLPARSE_FORMAT_REINDENT` | Enable SQL formatter reindentation | True |
| `REDASH_SQLPARSE_FORMAT_KEYWORD_CASE` | SQL formatter keyword case | "upper" |
| `REDASH_REQUESTS_ALLOW_REDIRECTS` | Allow redirects in HTTP requests | False |
| `REDASH_PROXIES_COUNT` | Number of proxies in front of Redash | 1 |

Sources: [redash/settings/__init__.py:25-28](), [redash/settings/__init__.py:381-386](), [redash/settings/__init__.py:443-461]()

## Configuration System Architecture

The following diagram shows how configuration flows through the Redash system:

```mermaid
flowchart TB
    subgraph "Configuration Sources"
        EnvVars["Environment Variables"]
        DefaultValues["Default Values"]
    end
    
    subgraph "Configuration Processors"
        SettingsInit["redash/settings/__init__.py"]
        ConfigHelpers["redash/settings/helpers.py"]
        DynamicSettings["Dynamic Settings Module"]
    end
    
    subgraph "Redash Initialization"
        RedashInit["redash/__init__.py"]
        AppCreation["create_app()"]
        ComponentInit["Component Initialization"]
    end
    
    subgraph "System Components"
        FlaskApp["Flask App"]
        QueryRunners["Query Runners"]
        Destinations["Alert Destinations"]
        Workers["RQ Workers"]
        Redis[("Redis Connection")]
        StatsdClient["StatsD Client"]
        Limiter["Rate Limiter"]
    end
    
    EnvVars --> SettingsInit
    DefaultValues --> SettingsInit
    SettingsInit --> |uses| ConfigHelpers
    SettingsInit --> |imports| DynamicSettings
    
    SettingsInit --> RedashInit
    RedashInit --> AppCreation
    RedashInit --> ComponentInit
    
    ComponentInit --> Redis
    ComponentInit --> StatsdClient
    ComponentInit --> Limiter
    ComponentInit --> QueryRunners
    ComponentInit --> Destinations
    
    AppCreation --> FlaskApp
    ComponentInit --> Workers
```

This diagram shows how environment variables are processed by the settings module, which is then used to initialize the various components of the Redash system.

Sources: [redash/settings/__init__.py:1-16](), [redash/__init__.py:1-56]()

## Frontend Configuration

Redash's frontend is built using webpack and has its own configuration options:

| Variable | Description | Default |
| --- | --- | --- |
| `NODE_ENV` | Build mode ("production" or "development") | - |
| `REDASH_BACKEND` | Backend API URL for development | "http://localhost:5001" |
| `HOT_RELOAD` | Enable hot reloading in development | "false" |
| `BUILD_VERSION` | Version tag for the build | "dev" |
| `BUNDLE_ANALYZER` | Enable bundle analyzer | - |
| `REDASH_WEBPACK_OVERRIDES` | Path to webpack overrides file | "./scripts/webpack/overrides" |
| `EXTENSIONS_DIRECTORY` | Path to extensions directory | "client/app/extensions" |

```mermaid
flowchart TD
    subgraph "Frontend Build System"
        WebpackConfig["webpack.config.js"]
        PackageJSON["package.json"]
        BabelConfig["client/.babelrc"]
        ESLintConfig["client/.eslintrc.js"]
    end
    
    subgraph "Build Process"
        WebpackBuild["Webpack Build"]
        BabelTransform["Babel Transform"]
        ESLint["ESLint Validation"]
        StaticAssets["Static Assets"]
    end
    
    subgraph "Runtime"
        Server["Redash Server"]
        ConfigAPI["Configuration API"]
        ClientApp["Client Application"]
    end
    
    WebpackConfig --> WebpackBuild
    PackageJSON --> WebpackBuild
    BabelConfig --> BabelTransform
    ESLintConfig --> ESLint
    
    WebpackBuild --> |uses| BabelTransform
    WebpackBuild --> |uses| ESLint
    WebpackBuild --> StaticAssets
    
    Server --> ConfigAPI
    StaticAssets --> ClientApp
    ConfigAPI --> ClientApp
```

Sources: [webpack.config.js:32-41](), [webpack.config.js:63-106](), [webpack.config.js:231-279](), [client/.eslintrc.js:1-71](), [client/.babelrc:1-29]()

---

# Page: Administration CLI

# Administration CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [manage.py](manage.py)
- [redash/settings/__init__.py](redash/settings/__init__.py)
- [redash/worker.py](redash/worker.py)
- [redash/wsgi.py](redash/wsgi.py)

</details>



The Administration CLI provides command line tools for managing a Redash installation. These tools allow administrators to perform essential tasks such as database management, user administration, data source configuration, and background worker control.

## Entry Point

The CLI is accessed through the `manage.py` script in the root directory of the Redash installation:

```mermaid
graph TB
    Admin["Administrator"] -->|"Executes"| ManagePy["manage.py"]
    ManagePy -->|"Imports"| CliManager["redash.cli.manager"]
    CliManager -->|"Executes"| Commands["CLI Commands"]
    Commands -->|"Uses"| Settings["settings/__init__.py"]
    Commands -->|"Manages"| Database[("PostgreSQL Database")]
    Commands -->|"Controls"| Redis[("Redis")]
    Commands -->|"Configures"| QueryRunners["Query Runners"]
```

Sources: [manage.py:6-9](), [redash/settings/__init__.py:31-33]()

## Usage

To use the Administration CLI, navigate to your Redash installation directory and run:

```bash
python manage.py [command] [options]
```

## Worker Management

The CLI manages Redash's background processing system, which uses Redis Queue (RQ) with specific queue designations:

```mermaid
graph TB
    Commands["CLI Commands"] -->|"Manage"| Workers["RQ Workers"]
    Workers -->|"Process"| Queues["default_queues"]
    Queues -->|"Include"| OperationalQueues["default_operational_queues:
    - periodic
    - emails
    - default"]
    Queues -->|"Include"| QueryQueues["default_query_queues:
    - scheduled_queries
    - queries
    - schemas"]
    Workers -->|"Connect via"| RedisConn["rq_redis_connection"]
    Workers -->|"Use"| JobDecorator["StatsdRecordingJobDecorator"]
```

Sources: [redash/worker.py:10-12](), [redash/worker.py:15-25]()

## Database Management

The CLI can perform database operations on the PostgreSQL database configured via `SQLALCHEMY_DATABASE_URI`. Key database settings include:

| Setting | Description |
|---------|-------------|
| `SQLALCHEMY_MAX_OVERFLOW` | Maximum number of connections to overflow |
| `SQLALCHEMY_POOL_SIZE` | Size of the connection pool |
| `SQLALCHEMY_DISABLE_POOL` | Whether connection pooling is disabled |
| `SQLALCHEMY_ENABLE_POOL_PRE_PING` | Whether to use pre-ping with the connection pool |

Sources: [redash/settings/__init__.py:31-38]()

## Query Results Management

The CLI includes commands for managing query results with these configuration options:

| Setting | Description |
|---------|-------------|
| `QUERY_RESULTS_CLEANUP_ENABLED` | Enables periodic cleanup of query results |
| `QUERY_RESULTS_CLEANUP_COUNT` | Number of results to cleanup in each job |
| `QUERY_RESULTS_CLEANUP_MAX_AGE` | Maximum age of results to keep (in days) |
| `QUERY_RESULTS_EXPIRED_TTL_ENABLED` | Whether to use expiration TTL |
| `QUERY_RESULTS_EXPIRED_TTL` | Default expiration time in seconds |

Sources: [redash/settings/__init__.py:44-50]()

## Authentication Configuration

The CLI can configure various authentication methods:

| Method | Setting | Description |
|--------|---------|-------------|
| API Key | `AUTH_TYPE` | Default authentication method |
| Google OAuth | `GOOGLE_OAUTH_ENABLED` | OAuth integration with Google |
| LDAP | `LDAP_LOGIN_ENABLED` | LDAP/Active Directory integration |
| Remote User | `REMOTE_USER_LOGIN_ENABLED` | Support for externally authenticated users |
| SAML | `SAML_ENCRYPTION_ENABLED` | SAML-based single sign-on |

Sources: [redash/settings/__init__.py:55](), [redash/settings/__init__.py:138-140](), [redash/settings/__init__.py:176-181](), [redash/settings/__init__.py:149-151]()

## Data Source Management

The CLI can configure data sources using the query runners defined in settings. Redash supports numerous data sources through its modular query runner system:

```python
# Default query runners (partial list)
default_query_runners = [
    "redash.query_runner.athena",
    "redash.query_runner.big_query",
    "redash.query_runner.mysql",
    "redash.query_runner.pg",
    "redash.query_runner.mongodb",
    # Many more available
]

# Configuration through environment variables
QUERY_RUNNERS = remove(
    set(disabled_query_runners),
    distinct(enabled_query_runners + additional_query_runners),
)
```

Sources: [redash/settings/__init__.py:277-354]()

## System Component Relationships

The CLI interacts with multiple components of the Redash system:

```mermaid
graph TB
    CLI["Administration CLI"] -->|"Manages"| PostgreSQL[("PostgreSQL DB")]
    CLI -->|"Configures"| Redis[("Redis")]
    CLI -->|"Controls"| RQWorkers["RQ Workers"]
    CLI -->|"Configures"| QueryRunners["Query Runners"]
    CLI -->|"Manages"| Destinations["Alert Destinations"]
    
    RQWorkers -->|"Use"| Redis
    RQWorkers -->|"Execute"| Jobs["StatsdRecordingJobDecorator"]
    Jobs -->|"Log via"| JobLogger["get_job_logger()"]
    
    QueryRunners -->|"Connect to"| DataSources[("External Data Sources")]
    QueryRunners -->|"Store results in"| PostgreSQL
    
    Destinations -->|"Send alerts via"| ExternalServices[("External Services")]
```

Sources: [redash/worker.py:15-48](), [redash/settings/__init__.py:277-379]()

## Alert Destination Configuration

The CLI can configure alert destinations for notifications:

| Default Destinations |
|----------------------|
| Email |
| Slack |
| Webhook |
| Discord |
| Mattermost |
| PagerDuty |
| Microsoft Teams |
| And more... |

Sources: [redash/settings/__init__.py:361-379]()

## Mail Configuration

The CLI can configure email settings used for notifications and user invitations:

| Setting | Description |
|---------|-------------|
| `MAIL_SERVER` | SMTP server address |
| `MAIL_PORT` | SMTP server port |
| `MAIL_USE_TLS` | Whether to use TLS |
| `MAIL_USE_SSL` | Whether to use SSL |
| `MAIL_USERNAME` | SMTP username |
| `MAIL_PASSWORD` | SMTP password |
| `MAIL_DEFAULT_SENDER` | Default sender email address |

Sources: [redash/settings/__init__.py:230-237]()

For information about deployment options and general configuration, see [Docker Deployment](#6.1) and [Configuration Options](#6.2).

---

# Page: Extension and Customization

# Extension and Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/release_manager.py](bin/release_manager.py)
- [client/app/assets/images/db-logos/excel.png](client/app/assets/images/db-logos/excel.png)
- [cypress.config.js](cypress.config.js)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [redash/query_runner/__init__.py](redash/query_runner/__init__.py)
- [redash/query_runner/csv.py](redash/query_runner/csv.py)
- [redash/query_runner/elasticsearch.py](redash/query_runner/elasticsearch.py)
- [redash/query_runner/excel.py](redash/query_runner/excel.py)
- [redash/query_runner/graphite.py](redash/query_runner/graphite.py)
- [redash/query_runner/jql.py](redash/query_runner/jql.py)
- [redash/query_runner/mongodb.py](redash/query_runner/mongodb.py)
- [redash/query_runner/mysql.py](redash/query_runner/mysql.py)
- [redash/query_runner/pg.py](redash/query_runner/pg.py)
- [redash/query_runner/python.py](redash/query_runner/python.py)
- [redash/query_runner/script.py](redash/query_runner/script.py)
- [redash/query_runner/sqlite.py](redash/query_runner/sqlite.py)
- [redash/query_runner/url.py](redash/query_runner/url.py)
- [redash/utils/human_time.py](redash/utils/human_time.py)
- [redash/utils/requests_session.py](redash/utils/requests_session.py)
- [tests/query_runner/__init__.py](tests/query_runner/__init__.py)
- [tests/query_runner/test_http.py](tests/query_runner/test_http.py)
- [tests/query_runner/test_jql.py](tests/query_runner/test_jql.py)
- [tests/query_runner/test_mongodb.py](tests/query_runner/test_mongodb.py)
- [tests/query_runner/test_python.py](tests/query_runner/test_python.py)
- [tests/query_runner/test_script.py](tests/query_runner/test_script.py)
- [viz-lib/package.json](viz-lib/package.json)
- [viz-lib/src/lib/value-format.tsx](viz-lib/src/lib/value-format.tsx)
- [viz-lib/src/visualizations/chart/plotly/fixtures/prepareData/bar/normalized.json](viz-lib/src/visualizations/chart/plotly/fixtures/prepareData/bar/normalized.json)
- [viz-lib/src/visualizations/chart/plotly/fixtures/prepareData/line-area/normalized-stacked.json](viz-lib/src/visualizations/chart/plotly/fixtures/prepareData/line-area/normalized-stacked.json)
- [viz-lib/src/visualizations/chart/plotly/fixtures/prepareData/line-area/normalized.json](viz-lib/src/visualizations/chart/plotly/fixtures/prepareData/line-area/normalized.json)
- [viz-lib/src/visualizations/chart/plotly/updateData.ts](viz-lib/src/visualizations/chart/plotly/updateData.ts)
- [viz-lib/src/visualizations/cohort/Cornelius.tsx](viz-lib/src/visualizations/cohort/Cornelius.tsx)
- [viz-lib/src/visualizations/counter/utils.ts](viz-lib/src/visualizations/counter/utils.ts)
- [viz-lib/src/visualizations/funnel/Renderer/FunnelBar.tsx](viz-lib/src/visualizations/funnel/Renderer/FunnelBar.tsx)
- [viz-lib/src/visualizations/funnel/Renderer/index.tsx](viz-lib/src/visualizations/funnel/Renderer/index.tsx)
- [viz-lib/webpack.config.js](viz-lib/webpack.config.js)
- [viz-lib/yarn.lock](viz-lib/yarn.lock)
- [yarn.lock](yarn.lock)

</details>



This page describes the various ways you can extend and customize Redash to fit your specific needs. It covers creating custom query runners for connecting to different data sources, writing Python scripts for data transformation, using external scripts for data processing, and developing custom visualizations.

For information on contributing to the Redash project itself, see [Contributing Guidelines](#7.1).

## Extending Redash

Redash provides several mechanisms for extending its functionality:

```mermaid
flowchart TD
    subgraph "Extension Points"
        QR["Custom Query Runners"]
        PS["Python Scripting"]
        ES["External Scripts"]
        CV["Custom Visualizations"]
    end
    
    subgraph "Core Functionality"
        DP["Data Processing"]
        DV["Data Visualization"]
        DS["Data Sources Connection"]
    end
    
    QR --> DS
    PS --> DP
    ES --> DP
    CV --> DV
```

Sources: [redash/query_runner/__init__.py](), [redash/query_runner/python.py](), [redash/query_runner/script.py](), [viz-lib/package.json]()

## Custom Query Runners

Query runners are classes responsible for connecting to data sources, executing queries, and returning results in a format that Redash can process. You can extend Redash by creating custom query runners for data sources not supported out-of-the-box.

### Architecture of Query Runners

```mermaid
classDiagram
    class BaseQueryRunner {
        +should_annotate_query: bool
        +noop_query: str
        +run_query(query, user)
        +get_schema()
        +test_connection()
        +annotate_query(query, metadata)
        +fetch_columns(columns)
        +apply_auto_limit(query, should_apply)
    }
    
    class BaseSQLQueryRunner {
        +supports_auto_limit: bool
        +_get_tables(schema_dict)
        +_get_tables_stats(tables_dict)
    }
    
    class CustomQueryRunner {
        +configuration_schema()
        +type()
        +enabled()
        +run_query(query, user)
    }
    
    BaseQueryRunner <|-- BaseSQLQueryRunner
    BaseQueryRunner <|-- CustomQueryRunner
    
    class register {
        +register(query_runner_class)
    }
    
    register --> BaseQueryRunner: registers
```

Sources: [redash/query_runner/__init__.py:116-266](), [redash/query_runner/__init__.py:269-358](), [redash/query_runner/__init__.py:33-47]()

### Creating a Custom Query Runner

To create a custom query runner:

1. Create a Python class that inherits from `BaseQueryRunner` or `BaseSQLQueryRunner` (for SQL-based data sources)
2. Implement required methods:
   - `configuration_schema()` - defines the configuration options
   - `type()` - returns a unique identifier for the query runner
   - `run_query(query, user)` - executes the query and returns results
3. Register the query runner using the `register` function

Here's the basic structure of a query runner:

```python
# For BaseQueryRunner methods, see redash/query_runner/__init__.py:116-266
# For BaseSQLQueryRunner methods, see redash/query_runner/__init__.py:269-358

from redash.query_runner import BaseQueryRunner, register

class MyCustomQueryRunner(BaseQueryRunner):
    @classmethod
    def configuration_schema(cls):
        return {
            "type": "object",
            "properties": {
                "host": {"type": "string", "title": "Host"},
                "port": {"type": "number", "title": "Port"},
                # Additional configuration options
            },
            "required": ["host", "port"]
        }
    
    @classmethod
    def type(cls):
        return "my_custom_type"
    
    def run_query(self, query, user):
        # Connect to data source
        # Execute query
        # Process results
        # Return (data, error) tuple
        pass

# Register the query runner
register(MyCustomQueryRunner)
```

Sources: [redash/query_runner/__init__.py:454-525](), [redash/query_runner/pg.py:141-298](), [redash/query_runner/mongodb.py:145-292]()

### Examples from the Codebase

Studying existing query runners provides excellent references:

| Query Runner | Base Class | Purpose |
|--------------|------------|---------|
| PostgreSQL | BaseSQLQueryRunner | Connect to PostgreSQL databases |
| MongoDB | BaseQueryRunner | Connect to MongoDB databases |
| Elasticsearch | BaseQueryRunner | Connect to Elasticsearch |
| Python | BaseQueryRunner | Execute Python code |
| JQL | BaseHTTPQueryRunner | Execute JIRA JQL queries |
| Script | BaseQueryRunner | Execute external scripts |

Sources: [redash/query_runner/pg.py:141-298](), [redash/query_runner/mongodb.py:145-292](), [redash/query_runner/elasticsearch.py:52-148](), [redash/query_runner/python.py:67-443](), [redash/query_runner/jql.py:34-176](), [redash/query_runner/script.py:30-78]()

## Python Script Query Runner

The Python query runner enables you to write Python scripts directly in Redash queries, allowing for powerful data manipulation and transformation.

```mermaid
flowchart TD
    subgraph "Python Query Runner"
        PQR["Python Query Runner"]
        RPE["Restricted Python Environment"]
        CustomPrint["Custom Print"]
    end
    
    subgraph "Helper Functions"
        EQ["execute_query()"]
        ARC["add_result_column()"]
        ARR["add_result_row()"]
        GSS["get_source_schema()"]
        GQR["get_query_result()"]
    end
    
    subgraph "Other Data Sources"
        DS1["Data Source 1"]
        DS2["Data Source 2"]
    end
    
    User --> |"Writes Python Script"| PQR
    PQR --> |"Executes in"| RPE
    RPE --> |"Uses"| EQ
    RPE --> |"Uses"| ARC
    RPE --> |"Uses"| ARR
    RPE --> |"Uses"| GSS
    RPE --> |"Uses"| GQR
    RPE --> |"Writes to"| CustomPrint
    EQ --> DS1
    EQ --> DS2
    
    CustomPrint --> |"Outputs to"| User
```

Sources: [redash/query_runner/python.py:67-443]()

### Python Query Runner Features

The Python query runner:

1. Provides a restricted Python environment for security
2. Allows importing specific modules (configurable)
3. Offers helper functions for interacting with Redash
4. Enables running queries against other data sources
5. Supports pandas DataFrame operations (if pandas is installed)

### Helper Functions

The Python query runner provides several helper functions:

| Function | Description |
|----------|-------------|
| `execute_query(data_source, query, result_type=None)` | Execute a query against another data source |
| `add_result_column(result, column_name, friendly_name, column_type)` | Add a column to the results |
| `add_result_row(result, values)` | Add a row to the results |
| `get_source_schema(data_source)` | Get schema of a data source |
| `get_query_result(query_id)` | Get results of a previously executed query |

Sources: [redash/query_runner/python.py:178-297]()

### Example Python Query

```python
# Get data from PostgreSQL database
pg_data = execute_query("PostgreSQL", "SELECT * FROM users WHERE created_at > '2023-01-01'")

# Process the data
active_users = [row for row in pg_data['rows'] if row['last_login_at'] is not None]

# Create a new result set
add_result_column(result, "total_users", "Total Users", "integer")
add_result_column(result, "active_users", "Active Users", "integer")
add_result_column(result, "active_percentage", "Active %", "float")

# Calculate metrics
total = len(pg_data['rows'])
active = len(active_users)
percentage = (active / total * 100) if total > 0 else 0

# Add a row with the results
add_result_row(result, {
    "total_users": total,
    "active_users": active,
    "active_percentage": percentage
})
```

Sources: [redash/query_runner/python.py:322-550]()

## External Script Query Runner

The Script query runner allows executing external scripts and capturing their output as query results.

```mermaid
flowchart LR
    subgraph "Redash"
        SQR["Script Query Runner"]
    end
    
    subgraph "File System"
        SF["Script File"]
    end
    
    subgraph "Execution"
        SP["Subprocess"]
    end
    
    User --> |"Executes"| SQR
    SQR --> |"Reads"| SF
    SF --> |"Runs in"| SP
    SP --> |"Returns output to"| SQR
    SQR --> |"Formats and returns to"| User
```

Sources: [redash/query_runner/script.py:30-78]()

### Script Query Runner Features

1. Can execute any script accessible from the Redash server
2. Configurable script path for security
3. Option to execute through shell or directly
4. Returns script output as the query result

### Configuration

The Script query runner configuration:

```json
{
  "path": "/path/to/scripts/directory",
  "shell": true
}
```

When `path` is set to `*`, any script can be executed. Otherwise, only scripts within the specified directory can be run.

Sources: [redash/query_runner/script.py:30-50]()

### Example Usage

With the configuration above, your Redash query would simply be the name of the script to execute, with optional arguments:

```
my_script.sh arg1 arg2
```

The script should output data in a format Redash can parse (typically JSON).

Example script that outputs system information:

```bash
#!/bin/bash
# system_info.sh
echo '{"columns":[
  {"name":"metric", "type":"string"},
  {"name":"value", "type":"string"}
], "rows":[
  {"metric":"Hostname", "value":"'$(hostname)'"},
  {"metric":"Kernel", "value":"'$(uname -r)'"},
  {"metric":"Uptime", "value":"'$(uptime -p)'"}
]}'
```

Sources: [redash/query_runner/script.py:7-16](), [redash/query_runner/script.py:51-77]()

## Developing Custom Visualizations

Redash's visualization system is built using React and is designed to be extensible through the `viz-lib` package.

```mermaid
flowchart TD
    subgraph "Redash Frontend"
        QE["Query Editor"]
        QR["Query Results"]
    end
    
    subgraph "viz-lib"
        VS["Visualization System"]
        VR["Visualization Registry"]
        
        subgraph "Built-in Visualizations"
            ChartViz["Chart"]
            TableViz["Table"]
            CounterViz["Counter"]
            MapViz["Map"]
            BoxplotViz["Boxplot"]
            FunnelViz["Funnel"]
            SankeyViz["Sankey"]
            WordCloudViz["Word Cloud"]
            PivotTableViz["Pivot Table"]
        end
        
        subgraph "Custom Visualization"
            CV["Custom Viz Component"]
            CR["Renderer"]
            CE["Editor"]
            CT["TypeScript Definitions"]
        end
    end
    
    QR --> VS
    VS --> VR
    VR --> ChartViz
    VR --> TableViz
    VR --> CounterViz
    VR --> MapViz
    VR --> BoxplotViz
    VR --> FunnelViz
    VR --> SankeyViz
    VR --> WordCloudViz
    VR --> PivotTableViz
    VR --> CV
    
    CV --> CR
    CV --> CE
    CV --> CT
```

Sources: [viz-lib/package.json:1-119](), [viz-lib/src/visualizations/counter/utils.ts](), [viz-lib/src/visualizations/funnel/Renderer/index.tsx](), [viz-lib/src/visualizations/cohort/Cornelius.tsx]()

### Visualization Library Overview

The visualization library (`viz-lib`) is built with:

1. React for UI components
2. TypeScript for type definitions
3. Various libraries for specific visualizations:
   - Plotly.js for charts
   - Leaflet for maps
   - D3 for custom visualizations

### Creating a Custom Visualization

To create a custom visualization:

1. Create a new directory under `viz-lib/src/visualizations/`
2. Create the following components:
   - `index.ts` - exports the visualization components
   - `Renderer.tsx` - responsible for rendering the visualization
   - `Editor.tsx` - provides configuration UI for the visualization
   - `utils.ts` - helper functions and utilities

3. Register your visualization in the visualization registry

Each visualization has:
- A renderer component that takes query results and renders the visualization
- An editor component that allows users to configure the visualization
- A schema that defines the configuration options
- Type definitions for visualization options and data

Sources: [viz-lib/package.json:77-99](), [viz-lib/src/visualizations/counter/utils.ts](), [viz-lib/src/visualizations/funnel/Renderer/index.tsx](), [viz-lib/webpack.config.js]()

## Conclusion

Redash offers multiple extension points that allow you to customize its functionality to meet your specific needs. Whether you're connecting to a new data source, transforming data with Python, executing external scripts, or creating custom visualizations, Redash's extensible architecture provides the flexibility required for a wide range of data analytics use cases.

By understanding these extension mechanisms, you can leverage Redash beyond its out-of-the-box capabilities and build a more tailored data analytics solution for your organization.

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/Dockerfile.cypress](.ci/Dockerfile.cypress)
- [.ci/compose.ci.yaml](.ci/compose.ci.yaml)
- [.ci/compose.cypress.yaml](.ci/compose.cypress.yaml)
- [.ci/docker_build](.ci/docker_build)
- [.ci/pack](.ci/pack)
- [.ci/update_version](.ci/update_version)
- [.dockerignore](.dockerignore)
- [.github/ISSUE_TEMPLATE/---bug_report.md](.github/ISSUE_TEMPLATE/---bug_report.md)
- [.github/ISSUE_TEMPLATE/--anything_else.md](.github/ISSUE_TEMPLATE/--anything_else.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/periodic-snapshot.yml](.github/workflows/periodic-snapshot.yml)
- [.github/workflows/preview-image.yml](.github/workflows/preview-image.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [bin/docker-entrypoint](bin/docker-entrypoint)
- [client/.babelrc](client/.babelrc)
- [client/.eslintrc.js](client/.eslintrc.js)
- [client/app/assets/images/db-logos/risingwave.png](client/app/assets/images/db-logos/risingwave.png)
- [client/app/assets/less/main.less](client/app/assets/less/main.less)
- [client/app/config/index.js](client/app/config/index.js)
- [client/cypress/cypress.js](client/cypress/cypress.js)
- [compose.yaml](compose.yaml)
- [netlify.toml](netlify.toml)
- [package.json](package.json)
- [redash/__init__.py](redash/__init__.py)
- [redash/query_runner/risingwave.py](redash/query_runner/risingwave.py)
- [tests/models/test_dashboards.py](tests/models/test_dashboards.py)
- [webpack.config.js](webpack.config.js)

</details>



This document outlines the process for contributing to the Redash project. It covers how to submit bug reports, feature requests, pull requests, and explains the review process. For information about setting up a development environment, see [Development Setup](#1.2).

## Overview

Redash is an open-source project that welcomes contributions from the community. This page will guide you through the process of making effective contributions to the project.

```mermaid
flowchart TB
    subgraph "Contribution Workflow"
        Issue["Create Issue/Discussion"]
        Code["Develop Code"]
        PR["Submit Pull Request"]
        Review["PR Review Process"]
        Merge["Merge to Master"]
        
        Issue --> Code
        Code --> PR
        PR --> Review
        Review --> Merge
    end
    
    subgraph "Types of Contributions"
        Bugs["Bug Reports"]
        Features["Feature Requests"]
        Documentation["Documentation"]
        Code_Contribs["Code Contributions"]
    end
    
    Bugs --> Issue
    Features --> Issue
    Code_Contribs --> Code
    Documentation --> PR
```

Sources: [CONTRIBUTING.md:29-102](), [.github/PULL_REQUEST_TEMPLATE.md:1-27]()

## How to Contribute

### Reporting Bugs

When reporting bugs:

1. Search for existing issues first to avoid duplicates
2. If you're unsure if your issue is a bug, start a Q&A discussion 
3. Include detailed information as specified in the bug report template:
   - Issue summary
   - Steps to reproduce
   - Technical details (Redash version, browser/OS, installation method)

Security vulnerabilities should be reported directly to security@redash.io.

Sources: [CONTRIBUTING.md:31-39](), [.github/ISSUE_TEMPLATE/---bug_report.md:1-35]()

### Suggesting Features

For feature requests:

1. Check existing discussions in the "Ideas" category
2. If there's already a thread, upvote and comment on it
3. If there's no thread, create a new one with details about:
   - The problem you want to solve (not just the solution)
   - Use cases and context

Sources: [CONTRIBUTING.md:40-46](), [.github/ISSUE_TEMPLATE/--anything_else.md:1-18]()

### Code Contributions

Code contributions are welcomed. For significant changes, reach out first to discuss implementation details.

```mermaid
flowchart TB
    subgraph "Development Environment"
        direction LR
        Frontend["Frontend (React)"]
        Backend["Backend (Python)"]
        DB[(PostgreSQL)]
        Redis[(Redis)]
        Workers["RQ Workers"]
        Scheduler["RQ Scheduler"]
    end
    
    subgraph "Testing Framework"
        PyTest["pytest (Backend)"]
        Jest["Jest (Frontend)"]
        Cypress["Cypress (E2E Tests)"]
    end
    
    subgraph "Tooling"
        Docker["Docker/Docker Compose"]
        GitHub["GitHub Actions CI"]
        Linters["Black/Ruff (Python)\nESLint/Prettier (JS)"]
    end
    
    Frontend --> Backend
    Backend --> DB
    Backend --> Redis
    Redis --> Workers
    Redis --> Scheduler
    
    Docker --> Frontend
    Docker --> Backend
    Docker --> DB
    Docker --> Redis
    Docker --> Workers
    Docker --> Scheduler
    
    PyTest --> Backend
    Jest --> Frontend
    Cypress --> Frontend
    Cypress --> Backend
    
    Linters --> GitHub
    PyTest --> GitHub
    Jest --> GitHub
    Cypress --> GitHub
```

Sources: [compose.yaml:1-72](), [Dockerfile:1-121](), [.github/workflows/ci.yml:1-178]()

#### Setting Up Development Environment

The easiest way to develop Redash is using Docker:

1. Fork and clone the repository
2. Make sure you have Docker and Docker Compose installed
3. Run `make compose_build` to build the Docker images
4. Run `make up` to start the development environment
5. Access the application at http://localhost:5001

For more detailed setup instructions, see [Development Setup](#1.2).

Sources: [Makefile:1-81](), [compose.yaml:1-72](), [Dockerfile:1-121]()

#### Pull Request Workflow

When submitting pull requests:

1. Follow the PR template in the repository
2. Indicate the type of change (bug fix, feature, refactor, etc.)
3. Describe the change clearly
4. Include screenshots/GIFs for UI changes
5. Make sure code is properly tested
6. Follow existing code style:
   - Python: Uses Black for formatting
   - JavaScript: Uses Prettier for formatting

Sources: [CONTRIBUTING.md:47-64](), [.github/PULL_REQUEST_TEMPLATE.md:1-27]()

### Documentation

Redash's documentation can be found at https://redash.io/help/. The documentation sources are hosted on GitHub. To contribute edits or new pages:

1. Use the "Edit on GitHub" link on the documentation page
2. For new features, include documentation along with the code

Sources: [CONTRIBUTING.md:85-88]()

## Review Process

Redash has a structured review process for pull requests:

```mermaid
sequenceDiagram
    participant Contributor
    participant Team
    
    Contributor->>Team: Submit PR
    Note over Team: Initial Review (1 week)
    
    alt Meets Criteria
        Team->>Contributor: Apply "Team Review" label
        Note over Team: Full Review (2 weeks)
        
        alt Approved
            Team->>Contributor: PR approved
            Note over Team: Merging (1 week)
            Team->>Contributor: PR merged
        else Changes Requested
            Team->>Contributor: Request changes
            Contributor->>Team: Update PR
            Note over Team: Re-review (1 week)
        end
    else Needs More Information
        Team->>Contributor: Apply "Needs More Information" label
        Contributor->>Team: Update PR
        Note over Team: Reset initial review timer
    end
```

### Initial Review (1 week)

A team member will apply the "Team Review" label if the PR meets criteria or "Needs More Information" if not. If more information is required, you should make the requested changes and remove the "Needs More Information" label to reset the 1-week timer.

Stale PRs that remain untouched for more than 4 weeks will be closed.

### Full Review (2 weeks)

After the "Team Review" label is applied, a member of the core team will review the PR within 2 weeks. They may approve, request changes, or ask questions. After you respond, a re-review will happen within one week.

### Merging (1 week)

After your PR has been approved, a core team member will merge it within a week.

Sources: [CONTRIBUTING.md:65-84]()

## Development Guidelines

### Code Style

Redash uses automated tools to enforce code style:

- Python: Black and Ruff are used for formatting and linting
  - Run `make lint` to check Python code style
- JavaScript: Prettier and ESLint are used for formatting and linting
  - Run `yarn lint` to check JavaScript code style
  - Run `yarn lint:fix` to automatically fix issues

Sources: [Makefile:54-56](), [package.json:17-20](), [client/.eslintrc.js:1-72]()

### Testing

Redash has different types of tests:

- Backend unit tests (pytest)
  - Run `make backend-unit-tests` to execute
- Frontend unit tests (Jest)
  - Run `yarn test` to execute
- End-to-end tests (Cypress)
  - Run `yarn cypress` to execute

All PRs should include appropriate tests for new features or bug fixes.

```mermaid
flowchart LR
    subgraph "Testing Commands"
        direction TB
        BackendTests["make backend-unit-tests"]
        FrontendTests["yarn test"]
        E2ETests["yarn cypress"]
        AllTests["make test"]
    end
    
    subgraph "Test Execution"
        PyTest["pytest"]
        Jest["Jest"]
        Cypress["Cypress"]
    end
    
    BackendTests --> PyTest
    FrontendTests --> Jest
    E2ETests --> Cypress
    AllTests --> BackendTests
    AllTests --> FrontendTests
    AllTests --> E2ETests
```

Sources: [Makefile:58-66](), [package.json:21-27](), [client/cypress/cypress.js:1-113](), [.github/workflows/ci.yml:30-178]()

### Building the Frontend

The frontend uses webpack for building:

- Run `yarn build` to create a production build
- Run `yarn watch` to watch for changes during development
- Run `yarn start` to start the development server

Sources: [package.json:6-10](), [webpack.config.js:1-294]()

## Release Process

Redash follows a specific release process:

- Stable releases are published every ~3-4 months
- Every build of the master branch updates the `redash/redash:preview` Docker image
- Preview builds are generally stable but might contain regressions
- When a new stable release is published, the `latest` Docker image tag, EC2 AMIs, and GCE images are updated

Sources: [CONTRIBUTING.md:90-98](), [.github/workflows/preview-image.yml:1-186](), [.ci/docker_build:1-40]()

## Code of Conduct

Redash adheres to the Contributor Covenant code of conduct. All participants are expected to uphold this code. Unacceptable behavior should be reported to team@redash.io.

Sources: [CONTRIBUTING.md:99-102]()