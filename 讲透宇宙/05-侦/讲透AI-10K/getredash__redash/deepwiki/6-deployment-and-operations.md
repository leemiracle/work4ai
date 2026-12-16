<!-- source: DeepWiki mcp.deepwiki.com · repo getredash/redash · page 6 Deployment and Operations · fetched 2026-11-19 -->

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

