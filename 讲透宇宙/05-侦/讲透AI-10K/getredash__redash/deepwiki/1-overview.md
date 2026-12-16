<!-- source: DeepWiki mcp.deepwiki.com · repo getredash/redash · page 1 Overview · fetched 2026-11-19 -->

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

