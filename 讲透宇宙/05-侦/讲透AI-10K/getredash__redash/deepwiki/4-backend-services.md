<!-- source: DeepWiki mcp.deepwiki.com · repo getredash/redash · page 4 Backend Services · fetched 2026-11-19 -->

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

