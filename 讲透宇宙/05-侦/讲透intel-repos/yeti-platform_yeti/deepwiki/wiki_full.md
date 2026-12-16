# Page: YETI Platform Overview

# YETI Platform Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [core/events/__init__.py](core/events/__init__.py)
- [core/events/producer.py](core/events/producer.py)
- [core/logger.py](core/logger.py)
- [core/web/apiv2/bloom.py](core/web/apiv2/bloom.py)
- [core/web/webapp.py](core/web/webapp.py)
- [tests/apiv2/bloom.py](tests/apiv2/bloom.py)
- [tests/core_tests/events.py](tests/core_tests/events.py)
- [yeti.conf.sample](yeti.conf.sample)

</details>



## Introduction

YETI (Your Everyday Threat Intelligence) is a Forensics Intelligence platform designed to bridge the gap between Cyber Threat Intelligence (CTI) and Digital Forensics and Incident Response (DFIR) practitioners. This document provides a high-level overview of the YETI platform's architecture, core components, and key features.

For detailed installation instructions, refer to [Installation and Deployment](#1.1).

Sources: [README.md:1-15]()

## Purpose and Key Capabilities

YETI serves the following primary purposes:

- Bulk search observables to identify threat characteristics and detection methods
- Focus on specific threats to quickly enumerate TTPs, malware, and related forensic artifacts
- Enable CTI analysts to focus on intelligence rather than export formats
- Facilitate easy integration of custom data sources, analytics, and logic

This is accomplished through:

1. Storage of technical and tactical CTI (observables, TTPs, campaigns)
2. Backend support for DFIR-related queries (Yara signatures, Sigma rules, DFIQ)
3. Web API for automated queries and enrichment
4. Flexible data export to integrate with third-party applications (SIEM, DFIR platforms)

Sources: [README.md:16-37]()

## System Architecture

The YETI platform is built on a modular architecture that consists of several key components:

```mermaid
graph TD
    subgraph "Client Layer"
        Client["Client Browser/API Client"]
    end

    subgraph "API Layer"
        API["Web API Layer"]
        Auth["Authentication System"]
    end

    subgraph "Data Layer"
        DB["ArangoDB Database"]
    end

    subgraph "Task Layer"
        TM["Task Manager"]
        Tasks["Tasks"]
        Feeds["Feed Tasks"]
        Analytics["Analytics Tasks"]
        Export["Export Tasks"]
        Events["Event Tasks"]
    end

    subgraph "External Systems"
        Sources["External Threat Intel Sources"]
        Queue["Event Queue (Redis)"]
    end

    Client -->|"HTTP Requests"| API
    API -->|"Authentication"| Auth
    API -->|"Query/Update"| DB
    API -->|"Task Management"| TM

    TM -->|"Schedule/Execute"| Tasks
    Tasks --> Feeds
    Tasks --> Analytics
    Tasks --> Export
    Tasks --> Events

    Feeds -->|"Fetch"| Sources
    Feeds -->|"Create/Update"| DB
    Analytics -->|"Enrich"| DB
    Export -->|"Generate Reports"| DB
    Events -->|"Process Events"| Queue
    Queue -->|"Publish Events"| DB
```

Sources: [core/web/webapp.py:1-40](), [core/events/producer.py:1-20](), [yeti.conf.sample:71-97]()

### Core Components

1. **Web API Layer**: FastAPI-based RESTful API that handles client requests and routes them to the appropriate handlers.
2. **Authentication System**: Supports local authentication, API keys, and OIDC for secure access.
3. **ArangoDB Database**: Graph database that stores all YETI objects and their relationships.
4. **Task Manager**: Schedules and executes various types of tasks for data processing.
5. **Redis**: Used for task queuing and event messaging.

Sources: [core/web/webapp.py:33-136](), [yeti.conf.sample:19-34](), [yeti.conf.sample:87-98]()

## API Structure

YETI exposes a comprehensive RESTful API through which clients interact with the system:

```mermaid
graph TD
    Client["Client"] -->|"Authenticates"| Auth["/api/v2/auth"]
    Auth -->|"Issues JWT Token"| Client
    
    Client -->|"Uses JWT Token"| API["/api/v2"]
    
    API --> Observables["/observables"]
    API --> Entities["/entities"]
    API --> Indicators["/indicators"]
    API --> DFIQ["/dfiq"]
    API --> Graph["/graph"]
    API --> Tasks["/tasks"]
    API --> Tags["/tags"]
    API --> Bloom["/bloom"]
    API --> Templates["/templates"]
    API --> Users["/users"]
    API --> System["/system"]
    API --> Import["/import_data"]
    API --> Audit["/audit"]
    API --> RBAC["/rbac"]
    API --> Groups["/groups"]
    
    Auth -->|"Local Auth"| UserDB["User Database"]
    Auth -->|"OIDC Auth"| OIDCProvider["OIDC Provider"]
    Auth -->|"API Key Auth"| UserDB
```

The API is structured around the core data models and functionalities of the platform. All endpoints (except authentication) require a valid JWT token.

Sources: [core/web/webapp.py:38-136]()

## Data Model

YETI's data model revolves around four primary object types, all inheriting from a common `YetiModel` base class:

```mermaid
classDiagram
    YetiModel <|-- Observable
    YetiModel <|-- Entity
    YetiModel <|-- Indicator
    YetiModel <|-- DFIQBase
    
    Observable <|-- Hostname
    Observable <|-- IPv4
    Observable <|-- URL
    Observable <|-- File
    Observable <|-- Hash
    Observable <|-- UserAccount
    
    Entity <|-- ThreatActor
    Entity <|-- Malware
    Entity <|-- Campaign
    
    Indicator <|-- Yara
    Indicator <|-- Regex
    Indicator <|-- Sigma
    Indicator <|-- ForensicArtifact
    
    DFIQBase <|-- DFIQScenario
    DFIQBase <|-- DFIQFacet
    DFIQBase <|-- DFIQQuestion
    
    class YetiModel {
        +id: str
        +created: datetime
        +modified: datetime
        +context: list[dict]
        +tags: list[str]
    }
    
    class Observable {
        +value: str
        +type: ObservableType
    }
    
    class Entity {
        +name: str
        +type: EntityType
        +description: str
    }
    
    class Indicator {
        +name: str
        +pattern: str
        +type: IndicatorType
        +match(value) Result
    }
    
    class DFIQBase {
        +name: str
        +dfiq_id: str
        +dfiq_version: str
        +dfiq_tags: list[str]
    }
```

1. **Observables**: Represent discrete pieces of data that can be observed in the wild (IP addresses, domains, URLs, file hashes, etc.)
2. **Entities**: Represent real-world actors, software, or collections (threat actors, malware families, campaigns)
3. **Indicators**: Detection patterns or rules (YARA rules, regular expressions, Sigma rules)
4. **DFIQ Objects**: Digital Forensics Intelligence Quotient objects that represent forensic knowledge

For more detailed information about each type, see:
- [Observables](#2.1)
- [Entities](#2.2)
- [Indicators](#2.3)
- [Graph Relationships](#2.4)
- [DFIQ](#2.5)

## Task System

The YETI task system handles automation and data processing through various task types:

```mermaid
flowchart TD
    TM["TaskManager"] -->|"Registers"| Tasks["Tasks"]
    
    Tasks --> FeedTasks["Feed Tasks"]
    Tasks --> AnalyticsTasks["Analytics Tasks"]
    Tasks --> ExportTasks["Export Tasks"]
    Tasks --> EventTasks["Event Tasks"]
    
    FeedTasks -->|"Fetch from"| ExternalSources["External Threat Intelligence Sources"]
    FeedTasks -->|"Process & Store"| DB["ArangoDB"]
    
    AnalyticsTasks -->|"Enrich"| DB
    ExportTasks -->|"Generate Reports"| Templates["Template System"]
    EventTasks -->|"Process"| Redis["Redis Event Queue"]
```

The task system is built on:

1. **Feed Tasks**: Ingest data from external threat intelligence sources, process and store it
2. **Analytics Tasks**: Enrich existing data with additional context or derived information
3. **Export Tasks**: Generate reports based on templates for export to other systems
4. **Event Tasks**: Process events from the event queue for asynchronous operations

For more detailed information about tasks, see [Task Management System](#4).

Sources: [core/events/producer.py:1-115](), [tests/core_tests/events.py:1-20]()

## Event System

YETI implements an event-driven architecture for tracking and reacting to changes in the system:

```mermaid
flowchart LR
    Models["YetiModel Objects"] -->|"Generate Events"| Producer["EventProducer"]
    Producer -->|"Publish"| Redis["Redis Queue"]
    Redis -->|"Consume"| Consumer["EventConsumer"]
    Consumer -->|"Process"| Handlers["Event Handlers"]
    
    subgraph "Event Types"
        New["New Object Events"]
        Update["Update Object Events"]
        Delete["Delete Object Events"]
        Link["Link Events"]
        Tag["Tag Events"]
    end
```

Events are generated when:
- Objects are created, updated, or deleted
- Objects are linked to each other
- Objects are tagged

The event system ensures that changes in the system can trigger appropriate responses, such as alerts or automated workflows.

Sources: [tests/core_tests/events.py:27-98](), [core/events/producer.py:94-112]()

## Bloom Filter Integration

YETI incorporates a bloom filter service for efficient searching of large datasets:

```mermaid
flowchart LR
    Client["API Client"] -->|"POST /api/v2/bloom/search"| API["YETI API"]
    API -->|"Forward Request"| Bloomcheck["Bloomcheck Service"]
    Bloomcheck -->|"Check Values"| Filters["Bloom Filters"]
    Filters -->|"Return Hits"| Bloomcheck
    Bloomcheck -->|"Return Results"| API
    API -->|"Return Formatted Results"| Client
```

The bloom filter service allows for quick membership checks against large sets of indicators, improving performance for bulk lookups.

Sources: [core/web/apiv2/bloom.py:1-88](), [tests/apiv2/bloom.py:1-77]()

## Logging and Audit

YETI implements comprehensive logging and audit capabilities:

1. **Console Logging**: Standard application logs
2. **File Logging**: JSON-formatted logs for persistence
3. **Audit Logging**: Structured logging of all API actions for security and compliance
4. **Event Logging**: Tracking of object lifecycle events

The logging system supports filtering of sensitive information and configurable log destinations.

Sources: [core/logger.py:1-176](), [yeti.conf.sample:8-12]()

## Configuration System

YETI uses a configuration file (`yeti.conf`) for system settings and integrations:

| Section | Purpose |
|---------|---------|
| system | Basic system settings (paths, logging) |
| auth | Authentication settings (method, keys) |
| rbac | Role-based access control settings |
| tag | Tag-related settings |
| arangodb | Database connection settings |
| redis | Redis connection settings |
| bloom | Bloom filter service settings |
| events | Event system settings |
| misp | MISP integration settings |
| proxy | Proxy settings for external connections |
| External Services | Various API keys and settings for 3rd-party integrations |

The configuration is highly customizable to adapt to different deployment scenarios and integration requirements.

Sources: [yeti.conf.sample:1-220]()

## External Integrations

YETI can integrate with numerous external threat intelligence and analysis services:

1. **Threat Intelligence Sources**:
   - MISP
   - VirusTotal
   - OTX
   - URLhaus
   - AbuseIPDB
   - Phishtank
   - Others

2. **Analysis Services**:
   - Passive DNS services
   - SSL certificate databases
   - MAC address lookups
   - Malware repositories

3. **Export Destinations**:
   - Timesketch
   - SIEM systems
   - Custom endpoints via templated exports

For more information on threat intelligence integration, see [Threat Intelligence Integration](#5).

Sources: [yeti.conf.sample:117-220]()

## Conclusion

YETI provides a comprehensive platform for threat intelligence management and digital forensics support. Its modular architecture, extensive API, and flexible integration capabilities make it adaptable to various threat intelligence and incident response workflows.

For more information on extending YETI with custom components, see [Extending YETI](#6).

---

# Page: Installation and Deployment

# Installation and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/feedtest.yml](.github/workflows/feedtest.yml)
- [.github/workflows/ruff.yml](.github/workflows/ruff.yml)
- [.github/workflows/unittests.yml](.github/workflows/unittests.yml)
- [.gitignore](.gitignore)
- [.python-version](.python-version)
- [README.md](README.md)
- [core/clients/file_storage/classes/s3.py](core/clients/file_storage/classes/s3.py)
- [core/config/config.py](core/config/config.py)
- [extras/docker/Dockerfile](extras/docker/Dockerfile)
- [extras/docker/dev/Dockerfile](extras/docker/dev/Dockerfile)
- [extras/docker/dev/docker-compose.yaml](extras/docker/dev/docker-compose.yaml)
- [extras/docker/docker-entrypoint.sh](extras/docker/docker-entrypoint.sh)
- [extras/git/ruff-precommit-check.sh](extras/git/ruff-precommit-check.sh)
- [extras/v1migrate/README.md](extras/v1migrate/README.md)

</details>



This page provides comprehensive guidance on installing and deploying the YETI platform. It covers different deployment methods, system requirements, configuration options, and running the essential services. For detailed information about configuration parameters, see [Configuration Options](#1.2).

## System Requirements

Before installing YETI, ensure your system meets the following requirements:

| Component | Requirement |
|-----------|-------------|
| Python    | Version 3.10+ |
| Database  | ArangoDB 3.11+ |
| Message Queue | Redis |
| Operating System | Linux (recommended), macOS (for development) |
| CPU | 2+ cores (4+ recommended for production) |
| RAM | 4GB+ (8GB+ recommended for production) |
| Storage | 10GB+ (depends on the amount of threat intelligence data) |

Sources: [.python-version](), [.github/workflows/unittests.yml:26-28](), [extras/docker/dev/docker-compose.yaml:1-14]()

## Deployment Architecture

YETI is designed as a modular application with several components that work together:

**YETI Deployment Architecture**
```mermaid
flowchart TD
    subgraph "YETI Platform"
        WebServer["Web Server\n(API & UI)"]
        TaskWorker["Task Worker\n(Feeds & Analytics)"]
        TaskBeat["Celery Beat\n(Scheduler)"]
        EventConsumer["Event Consumer"]
    end
    
    subgraph "Supporting Services"
        ArangoDB["ArangoDB\n(Graph Database)"]
        Redis["Redis\n(Message Queue)"]
    end
    
    Client["Client Browser/API Client"] --> WebServer
    WebServer --> ArangoDB
    WebServer --> Redis
    TaskWorker --> ArangoDB
    TaskWorker --> Redis
    TaskBeat --> Redis
    EventConsumer --> Redis
    EventConsumer --> ArangoDB
    Redis -.-> TaskWorker
    Redis -.-> TaskBeat
    Redis -.-> EventConsumer
```

Sources: [extras/docker/docker-entrypoint.sh:1-29](), [.github/workflows/feedtest.yml:16-53]()

## Docker Deployment (Recommended)

Docker is the recommended method for deploying YETI as it simplifies the installation process and ensures consistency across environments.

### Prerequisites

1. Install Docker and Docker Compose
2. Clone the YETI repository:
   ```bash
   git clone https://github.com/yeti-platform/yeti.git
   cd yeti
   ```

### Quick Start with Docker Compose

1. Create a Docker Compose file based on the sample:

**Docker Compose Services**
```mermaid
flowchart TD
    subgraph "docker-compose.yaml"
        YetiContainer["yeti\n(YETI Container)"]
        ArangoDBContainer["arangodb\n(ArangoDB Container)"]
        RedisContainer["redis\n(Redis Container)"]
    end
    
    YetiContainer --> ArangoDBContainer
    YetiContainer --> RedisContainer
    
    YetiContainer --> |"Runs Multiple Processes"| ProcessGroup
    
    subgraph "ProcessGroup"
        WebServer["WebServer\n(uvicorn)"]
        TaskWorker["Task Worker\n(celery worker)"]
        TaskBeat["Celery Beat\n(scheduler)"]
        EventConsumer["Event Consumer"]
    end
```

Sources: [extras/docker/dev/docker-compose.yaml:1-14](), [extras/docker/docker-entrypoint.sh:1-29]()

2. Create an environment file (`.env`) with your configuration:
   ```
   YETI_ARANGODB_HOST=arangodb
   YETI_ARANGODB_PORT=8529
   YETI_ARANGODB_DATABASE=yeti
   YETI_ARANGODB_USERNAME=root
   YETI_ARANGODB_PASSWORD=yourpassword
   YETI_REDIS_HOST=redis
   YETI_REDIS_PORT=6379
   YETI_REDIS_DATABASE=0
   YETI_AUTH_SECRET_KEY=yoursecretkey
   YETI_AUTH_ALGORITHM=HS256
   YETI_AUTH_ACCESS_TOKEN_EXPIRE_MINUTES=30
   YETI_AUTH_BROWSER_TOKEN_EXPIRE_MINUTES=43200
   YETI_SYSTEM_PLUGINS_PATH=./plugins
   ```

3. Build and start the containers:
   ```bash
   docker-compose up -d
   ```

4. Create an admin user:
   ```bash
   docker-compose exec yeti create-user --admin admin@example.com password
   ```

5. Access YETI at `http://localhost:8000`

Sources: [extras/docker/Dockerfile:1-25](), [extras/docker/docker-entrypoint.sh:1-29](), [.github/workflows/unittests.yml:9-22]()

### Available Commands in Docker

The YETI Docker container provides several entry points for different services:

| Command | Description |
|---------|-------------|
| `webserver` | Start the development web server (with hot reload) |
| `webserver-prod` | Start the production web server (with multiple workers) |
| `tasks` | Start the Celery worker for processing tasks |
| `tasks-beat` | Start the Celery beat scheduler |
| `events-tasks` | Start the event consumer |
| `create-user` | Create a new user |
| `reset-password` | Reset a user's password |
| `toggle-user` | Enable/disable a user |
| `toggle-admin` | Grant/revoke admin privileges |
| `migrate-arangodb` | Run ArangoDB migration |

Example usage:
```bash
docker-compose exec yeti webserver-prod
```

Sources: [extras/docker/docker-entrypoint.sh:4-28]()

## Manual Installation

For development or custom deployments, you can install YETI manually.

### Prerequisites

1. Install Python 3.10+
2. Install Redis
3. Install ArangoDB 3.11+
4. Clone the YETI repository:
   ```bash
   git clone https://github.com/yeti-platform/yeti.git
   cd yeti
   ```

### Installation Steps

1. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install uv
   uv sync --all-groups  # Install all dependencies including plugins
   ```

3. Create a configuration file:
   ```bash
   cp yeti.conf.sample yeti.conf
   ```

4. Edit the configuration file according to your environment.

5. Start the required services (in separate terminals or using a process manager):
   ```bash
   # Start web server
   uvicorn core.web.webapp:app --reload --host 0.0.0.0 --log-level=debug
   
   # Start task worker
   celery -A core.taskscheduler worker --loglevel=INFO --purge -P threads
   
   # Start task scheduler
   celery -A core.taskscheduler beat
   
   # Start event consumer
   python -m core.events.consumers events
   ```

6. Create an admin user:
   ```bash
   python yetictl/cli.py create-user --admin admin@example.com password
   ```

Sources: [extras/docker/docker-entrypoint.sh:4-28](), [.github/workflows/unittests.yml:37-44]()

## Configuration

YETI can be configured through either a configuration file (`yeti.conf`) or environment variables.

### Configuration File

The configuration file is in INI format and can be created by copying the sample:
```bash
cp yeti.conf.sample yeti.conf
```

### Environment Variables

Environment variables override settings in the configuration file and follow the format `YETI_<SECTION>_<KEY>`. For example, `YETI_ARANGODB_HOST` sets the ArangoDB host.

**Configuration Resolution Flow**
```mermaid
flowchart TD
    Request["Configuration Request\nyeti_config.get('section', 'key')"] --> EnvVar["Check Environment Variable\nYETI_SECTION_KEY"]
    EnvVar -->|"Found"| ReturnEnv["Return Environment Value"]
    EnvVar -->|"Not Found"| ConfigFile["Check Configuration File\nyeti.conf"]
    ConfigFile -->|"Found"| ReturnConfig["Return Config Value"]
    ConfigFile -->|"Not Found"| ReturnDefault["Return Default Value"]
```

Sources: [core/config/config.py:1-74](), [.github/workflows/unittests.yml:9-22]()

### Essential Configuration Parameters

| Section | Key | Description | Default |
|---------|-----|-------------|---------|
| `arangodb` | `host` | ArangoDB host | localhost |
| `arangodb` | `port` | ArangoDB port | 8529 |
| `arangodb` | `database` | ArangoDB database name | yeti |
| `arangodb` | `username` | ArangoDB username | root |
| `arangodb` | `password` | ArangoDB password | (empty) |
| `redis` | `host` | Redis host | localhost |
| `redis` | `port` | Redis port | 6379 |
| `redis` | `database` | Redis database number | 0 |
| `auth` | `secret_key` | Secret key for JWT tokens | (required) |
| `auth` | `algorithm` | JWT algorithm | HS256 |
| `auth` | `access_token_expire_minutes` | JWT token expiration | 30 |
| `system` | `plugins_path` | Path to plugins directory | ./plugins |

Sources: [.github/workflows/unittests.yml:9-22](), [core/config/config.py:38-56]()

## Storage Configuration

YETI supports different storage backends for storing files and binary data.

### Local File Storage

The default storage method uses the local filesystem.

### S3 Storage

YETI can be configured to use Amazon S3 or compatible services for file storage.

1. Install S3 dependencies:
   ```bash
   uv sync --group s3
   ```

2. Configure S3 in your environment:
   ```
   YETI_STORAGE_METHOD=s3
   YETI_STORAGE_PATH=s3://bucket-name/prefix
   ```

   AWS credentials should be provided through the standard AWS environment variables or configuration files.

Sources: [core/clients/file_storage/classes/s3.py:1-50]()

## Healthcheck and Monitoring

To verify that your YETI installation is working correctly:

1. Check that all services are running:
   ```bash
   # For Docker deployment
   docker-compose ps
   
   # For manual deployment
   ps aux | grep yeti
   ```

2. Access the web interface at `http://your-server:8000`

3. Check the logs for any errors:
   ```bash
   # For Docker deployment
   docker-compose logs
   
   # For manual deployment
   tail -f /path/to/your/logs
   ```

Sources: [extras/docker/docker-entrypoint.sh:4-28]()

## Troubleshooting

### Common Issues

1. **Database Connection Errors**:
   - Verify that ArangoDB is running and accessible
   - Check database credentials in configuration
   - Ensure the yeti database exists in ArangoDB

2. **Redis Connection Errors**:
   - Verify that Redis is running and accessible
   - Check Redis connection parameters

3. **Web Interface Not Loading**:
   - Check that the web server is running
   - Verify network configuration and firewall settings
   - Check for errors in the web server logs

4. **Tasks Not Running**:
   - Ensure the Celery worker and beat services are running
   - Check Redis connectivity
   - Verify task configurations

Sources: [.github/workflows/unittests.yml:42-48](), [.github/workflows/feedtest.yml:52-53]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/feedtest.yml](.github/workflows/feedtest.yml)
- [.github/workflows/ruff.yml](.github/workflows/ruff.yml)
- [.github/workflows/unittests.yml](.github/workflows/unittests.yml)
- [.python-version](.python-version)
- [core/clients/file_storage/classes/s3.py](core/clients/file_storage/classes/s3.py)
- [core/config/config.py](core/config/config.py)
- [core/events/__init__.py](core/events/__init__.py)
- [core/events/producer.py](core/events/producer.py)
- [core/logger.py](core/logger.py)
- [core/web/apiv2/bloom.py](core/web/apiv2/bloom.py)
- [core/web/webapp.py](core/web/webapp.py)
- [extras/docker/Dockerfile](extras/docker/Dockerfile)
- [extras/docker/dev/Dockerfile](extras/docker/dev/Dockerfile)
- [extras/docker/dev/docker-compose.yaml](extras/docker/dev/docker-compose.yaml)
- [extras/docker/docker-entrypoint.sh](extras/docker/docker-entrypoint.sh)
- [extras/git/ruff-precommit-check.sh](extras/git/ruff-precommit-check.sh)
- [extras/v1migrate/README.md](extras/v1migrate/README.md)
- [tests/apiv2/bloom.py](tests/apiv2/bloom.py)
- [tests/core_tests/events.py](tests/core_tests/events.py)
- [yeti.conf.sample](yeti.conf.sample)

</details>



This document provides a comprehensive overview of the configuration options available in the YETI (Your Everyday Threat Intelligence) platform. It covers how to configure core system settings, authentication, database connections, integration with external services, and more. For installation instructions, refer to [Installation and Deployment](#1.1).

## Configuration File Overview

YETI uses a configuration file named `yeti.conf` to manage its settings. A sample configuration file (`yeti.conf.sample`) is provided with the distribution and should be copied to `yeti.conf` before first use. The configuration file follows an INI-style format with sections and key-value pairs.

```mermaid
graph TD
    subgraph "Configuration Sources"
        ConfigFile["yeti.conf File"]
        EnvVars["Environment Variables YETI_*"]
    end
    
    subgraph "Configuration Loading"
        ConfigClass["Config Class"]
        ConfigFile --> ConfigClass
        EnvVars --> |Override| ConfigClass
        ConfigClass --> YetiConfig["yeti_config Instance"]
    end
    
    subgraph "System Components"
        YetiConfig --> |Configures| Auth["Authentication System"]
        YetiConfig --> |Configures| DB["Database (ArangoDB)"]
        YetiConfig --> |Configures| Redis["Redis"]
        YetiConfig --> |Configures| TaskSystem["Task System"]
        YetiConfig --> |Configures| EventSystem["Event System"]
        YetiConfig --> |Configures| WebAPI["Web API"]
        YetiConfig --> |Configures| ExternalInt["External Integrations"]
    end
```

**Configuration Processing Flow**

The configuration is loaded by the `Config` class in `core/config/config.py`, which reads the settings from `yeti.conf` and makes them available through the `yeti_config` global instance. Configuration values can be overridden using environment variables.

Sources: [core/config/config.py:1-74](), [yeti.conf.sample:1-221]()

## Environment Variable Overrides

YETI supports overriding configuration values using environment variables. This is especially useful in containerized environments or when you want to change settings without modifying the configuration file.

Environment variables should follow this format:
```
YETI_<SECTION>_<KEY>
```

For example, to override the ArangoDB host, you would set:
```
YETI_ARANGODB_HOST=my-arango-server
```

The environment variables take precedence over the settings in the configuration file.

```mermaid
flowchart LR
    subgraph "Environment Variables"
        ENV1["YETI_ARANGODB_HOST=custom-host"]
        ENV2["YETI_REDIS_PORT=6380"]
        ENV3["YETI_AUTH_ENABLED=True"]
    end
    
    subgraph "yeti.conf File"
        CONF1["arangodb.host=arangodb"]
        CONF2["redis.port=6379"]
        CONF3["auth.enabled=False"]
    end
    
    ENV1 --> |Overrides| CONF1
    ENV2 --> |Overrides| CONF2
    ENV3 --> |Overrides| CONF3
    
    subgraph "Resulting Configuration"
        RES1["arangodb.host=custom-host"]
        RES2["redis.port=6380"]
        RES3["auth.enabled=True"]
    end
    
    CONF1 --> RES1
    CONF2 --> RES2
    CONF3 --> RES3
```

Sources: [core/config/config.py:38-56](), [.github/workflows/unittests.yml:9-24]()

## Configuration Sections

### System Configuration

The `system` section contains basic system settings.

| Setting | Description | Default |
|---------|-------------|---------|
| export_path | Path where exports are saved | /tmp |
| logging | Path to user activity log file | /var/log/yeti_user_activity.log |
| plugins_path | Path to plugins directory | ./plugins |
| audit_logfile | Path to audit log file | /var/log/yeti_audit.log |
| templates_dir | Path to templates directory | /opt/yeti/templates |
| webroot | Public scheme + hostname + port for YETI (used for OIDC callback) | - |

Sources: [yeti.conf.sample:1-17](), [core/logger.py:155-166]()

### Authentication Configuration

The `auth` section controls how users authenticate to YETI.

| Setting | Description | Default |
|---------|-------------|---------|
| module | Authentication module to use (local or oidc) | local |
| secret_key | Secret key for JWT tokens (generate with `openssl rand -hex 32`) | - |
| algorithm | Algorithm for JWT tokens | HS256 |
| access_token_expire_minutes | Expiration time for access tokens in minutes | 30 |
| browser_token_expire_minutes | Expiration time for browser tokens in minutes | 43200 (30 days) |
| enabled | Whether authentication is enabled | True |
| oidc_client_id | Client ID for OIDC authentication | - |
| oidc_client_secret | Client secret for OIDC authentication | - |
| oidc_discovery_url | Discovery URL for OIDC authentication | - |

The authentication system can use either local username/password authentication or OIDC (OpenID Connect) authentication, which can be integrated with services like Google.

```mermaid
graph TD
    subgraph "Authentication Configuration"
        AuthConfig["auth Section in yeti.conf"]
        AuthConfig -->|module=local| LocalAuth["Local Authentication"]
        AuthConfig -->|module=oidc| OIDCAuth["OIDC Authentication"]
        
        LocalAuth -->|"secret_key, algorithm"| JWTToken["JWT Token Generation"]
        OIDCAuth -->|"oidc_client_id, oidc_client_secret"| OIDCProvider["External OIDC Provider"]
        OIDCProvider --> JWTToken
        
        JWTToken -->|"access_token_expire_minutes"| AccessToken["Access Token"]
        JWTToken -->|"browser_token_expire_minutes"| BrowserToken["Browser Token"]
    end
    
    subgraph "API Authentication Flow"
        Client["Client"] -->|"POST /api/v2/auth"| AuthEndpoint["Authentication Endpoint"]
        AuthEndpoint --> JWTToken
        Client -->|"Uses Token"| ProtectedEndpoints["Protected API Endpoints"]
        AccessToken --> ProtectedEndpoints
        BrowserToken --> ProtectedEndpoints
    end
```

Sources: [yeti.conf.sample:19-44](), [core/web/webapp.py:29-31]()

### Role-Based Access Control (RBAC)

The `rbac` section configures the role-based access control system.

| Setting | Description | Default |
|---------|-------------|---------|
| enabled | Whether RBAC is enabled | False |
| default_global_role | Default role for new users (writer or reader) | writer |
| default_acls | Default sharing settings for new objects | All users |

When RBAC is disabled, all users have read/write/delete access to all objects. When enabled, users are assigned roles with specific permissions.

Sources: [yeti.conf.sample:46-62]()

### Tag Configuration

The `tag` section contains settings for tags management.

| Setting | Description | Default |
|---------|-------------|---------|
| default_tag_expiration | Default expiration time for tags in days | 90 |

Sources: [yeti.conf.sample:64-71]()

### Database Configuration (ArangoDB)

The `arangodb` section configures the connection to the ArangoDB database.

| Setting | Description | Default |
|---------|-------------|---------|
| host | Hostname or IP address of the ArangoDB server | arangodb |
| port | Port number for ArangoDB | 8529 |
| username | Username for ArangoDB authentication | root |
| password | Password for ArangoDB authentication | - |
| database | Database name | yeti_dev |

Sources: [yeti.conf.sample:73-86](), [extras/docker/dev/docker-compose.yaml:8-14]()

### Redis Configuration

The `redis` section configures the connection to the Redis server.

| Setting | Description | Default |
|---------|-------------|---------|
| host | Hostname or IP address of the Redis server | redis |
| port | Port number for Redis | 6379 |
| database | Redis database number | 0 |
| tls | Whether to use TLS for Redis connection | - |

Sources: [yeti.conf.sample:87-98](), [extras/docker/dev/docker-compose.yaml:3-6]()

### Bloom Filter Configuration

The `bloom` section configures integration with the bloomcheck service.

| Setting | Description | Default |
|---------|-------------|---------|
| bloomcheck_endpoint | URL of the bloomcheck service | http://bloomcheck:8100 |

Sources: [yeti.conf.sample:99-106](), [core/web/apiv2/bloom.py:21]()

### Event System Configuration

The `events` section configures the event system which is used for communicating changes across the platform.

| Setting | Description | Default |
|---------|-------------|---------|
| memory_limit | Maximum memory allocated for events queue in MiB | 64 |
| keep_ratio | Ratio of events to keep when memory limit is reached | 0.9 |
| consumers_concurrency | Number of concurrent event consumers | Number of CPUs |

```mermaid
graph TD
    subgraph "Event System Configuration"
        EvConfig["events Section in yeti.conf"]
        EvConfig -->|"memory_limit"| MemLimit["Memory Limit Control"]
        EvConfig -->|"keep_ratio"| EventTrimming["Event Queue Trimming"]
        EvConfig -->|"consumers_concurrency"| Concurrency["Consumer Thread Count"]
    end
    
    subgraph "Event System Flow"
        EventProducer["EventProducer"] -->|"publish_event()"| EventQueue["Redis Events Queue"]
        EventQueue -->|"memory usage check"| MemLimit
        MemLimit -->|"exceeds limit"| EventTrimming
        EventQueue --> EventConsumers["Event Consumers"]
        Concurrency --> EventConsumers
    end
```

Sources: [yeti.conf.sample:108-115](), [core/events/producer.py:1-116](), [tests/core_tests/events.py:1-136]()

## External Integration Configuration

YETI can integrate with various external services for threat intelligence gathering. Each integration has its own configuration section.

### MISP Integration

| Section | Setting | Description | Default |
|---------|---------|-------------|---------|
| misp | instances | Comma-separated list of MISP instances | - |
| misp_X | name | Name of the MISP instance | - |
| misp_X | url | URL of the MISP instance | - |
| misp_X | key | API key for the MISP instance | - |
| misp_X | galaxy_filter | Galaxy to filter out | - |
| misp_X | days | Days of history to fetch | 60 |
| misp_X | verifycert | Whether to verify SSL certificates | true |

Sources: [yeti.conf.sample:117-140]()

### Proxy Settings

| Setting | Description | Default |
|---------|-------------|---------|
| http | HTTP proxy URL (format: socks5://user:pass@host:port) | - |
| https | HTTPS proxy URL (format: socks5://user:pass@host:port) | - |

Sources: [yeti.conf.sample:141-146]()

### External API Keys

YETI integrates with numerous external APIs, each requiring its own API key:

| Section | Key Setting | Description |
|---------|-------------|-------------|
| github | token | GitHub API token |
| etopen | start_time | Filter rule start time for ETOpen Suricata feed |
| otx | key | AlienVault OTX API key |
| otx | days | Number of days to fetch from OTX |
| abuseIPDB | key | AbuseIPDB API key |
| phishtank | key | PhishTank API key |
| vt | key | VirusTotal API key |
| passivedns | login | PassiveDNS login |
| passivedns | password | PassiveDNS password |
| passivedns | url | PassiveDNS URL |
| circl_passivessl | username | CIRCL PassiveSSL username |
| circl_passivessl | password | CIRCL PassiveSSL password |
| circl_pdns | username | CIRCL PDNS username |
| circl_pdns | password | CIRCL PDNS password |
| dnsdb | api_key | DNSDB API key |
| macaddressio | api_key | MAC Address IO API key |
| malshare | api_key | MalShare API key |
| timesketch | endpoint | Timesketch endpoint |
| timesketch | username | Timesketch username |
| timesketch | password | Timesketch password |
| censys | api_key | Censys API key |
| censys | secret | Censys secret |
| censys | max_results | Maximum results to fetch from Censys |
| shodan | api_key | Shodan API key |
| shodan | result_limit | Result limit for Shodan (-1 for unlimited) |

Sources: [yeti.conf.sample:147-210]()

### DFIQ Configuration

| Setting | Description | Default |
|---------|-------------|---------|
| extra_dirs | Comma-separated list of additional directories to load DFIQ objects from | /dfiq |

Sources: [yeti.conf.sample:212-215]()

### File Storage Configuration

YETI supports different file storage backends, including S3:

```mermaid
graph TD
    subgraph "File Storage Configuration"
        FileStorage["File Storage Client"]
        FileStorage -->|"Local Storage"| LocalFS["Local File System"]
        FileStorage -->|"S3 Storage"| S3["S3 Client"]
        
        S3 -->|"bucket + prefix"| S3Bucket["S3 Bucket"]
    end
    
    subgraph "S3 Configuration"
        S3Config["S3 Configuration"]
        S3Config -->|"path=s3://bucket/prefix"| S3Client["S3Client"]
        S3Client -->|"AWS Credentials"| AWSS3["AWS S3 Service"]
    end
```

The S3 client is available when the boto3 package is installed. To use S3 storage, install the required dependencies with `uv sync --group s3`.

Sources: [core/clients/file_storage/classes/s3.py:1-50]()

## Docker Deployment Configuration

When deploying YETI with Docker, you can configure the system using environment variables instead of modifying the configuration file directly.

```mermaid
graph TD
    subgraph "Docker Deployment"
        DockerCompose["docker-compose.yaml"]
        DockerCompose --> YetiContainer["YETI Container"]
        DockerCompose --> ArangoDB["ArangoDB Container"]
        DockerCompose --> Redis["Redis Container"]
        
        EnvVars["Environment Variables"] -->|"Configure"| YetiContainer
    end
    
    subgraph "Container Entry Points"
        EntryScript["docker-entrypoint.sh"]
        EntryScript -->|"webserver"| WebServer["Development Web Server"]
        EntryScript -->|"webserver-prod"| ProdWebServer["Production Web Server"]
        EntryScript -->|"tasks"| TaskWorker["Task Worker"]
        EntryScript -->|"tasks-beat"| CeleryBeat["Celery Beat Scheduler"]
        EntryScript -->|"events-tasks"| EventConsumer["Event Consumer"]
        EntryScript -->|"create-user/reset-password/etc."| AdminCommands["Admin Commands"]
    end
```

The Docker entry point script provides different commands to run different components of the YETI platform:

| Command | Description |
|---------|-------------|
| webserver | Starts the development web server |
| webserver-prod | Starts the production web server with workers |
| tasks | Starts the task worker |
| tasks-beat | Starts the Celery Beat scheduler |
| events-tasks | Starts the event consumer |
| create-user | Creates a new user |
| reset-password | Resets a user's password |
| toggle-user | Enables/disables a user |
| toggle-admin | Makes a user an admin or removes admin status |
| migrate-arangodb | Migrates the ArangoDB database |

Sources: [extras/docker/docker-entrypoint.sh:1-29](), [extras/docker/Dockerfile:1-25](), [extras/docker/dev/Dockerfile:1-27]()

## Logging Configuration

YETI has a sophisticated logging system that logs both to the console and to a file if configured.

| Setting | Description | Default |
|---------|-------------|---------|
| audit_logfile | Path to the audit log file | /var/log/yeti_audit.log |

The audit log captures API requests and responses, allowing administrators to track user activities. Sensitive information like passwords is automatically redacted.

Sources: [core/logger.py:1-177](), [core/web/webapp.py:139-196]()

## Additional Configuration

### Python Version

YETI requires Python 3.10.

Sources: [.python-version:1-2]()

### Development Tools

For development purposes, YETI uses the following tools:

| Tool | Purpose |
|------|---------|
| ruff | Code linting and formatting |
| uv | Package management |

Sources: [.github/workflows/ruff.yml:1-20](), [extras/git/ruff-precommit-check.sh:1-14]()

---

# Page: Core Data Architecture

# Core Data Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/database_arango.py](core/database_arango.py)
- [core/helpers.py](core/helpers.py)
- [core/interfaces.py](core/interfaces.py)
- [core/schemas/entity.py](core/schemas/entity.py)
- [core/schemas/graph.py](core/schemas/graph.py)
- [core/schemas/model.py](core/schemas/model.py)
- [core/schemas/observable.py](core/schemas/observable.py)
- [core/web/apiv2/graph.py](core/web/apiv2/graph.py)
- [tests/schemas/entity.py](tests/schemas/entity.py)
- [tests/schemas/fixture.py](tests/schemas/fixture.py)
- [tests/schemas/graph.py](tests/schemas/graph.py)
- [tests/schemas/observable.py](tests/schemas/observable.py)

</details>



This document describes the core data architecture of the YETI (Your Everyday Threat Intelligence) platform. It covers the database backend, data models, and how relationships between objects are stored and traversed in the system. For information about using the API to interact with this data model, see [API Reference](#3).

## Database Overview

YETI uses ArangoDB as its primary database, which provides both document and graph database capabilities. This architecture enables efficient storage and querying of complex threat intelligence data and relationships.

```mermaid
graph TD
    subgraph "ArangoDB"
        DB[(ArangoDB)]
        
        subgraph "Document Collections"
            Observables[("observables\n(IPs, domains, hashes, etc.)")]
            Entities[("entities\n(actors, malware, campaigns)")]
            Indicators[("indicators\n(YARA, regex)")]
            DFIQ[("dfiq\n(forensic objects)")]
            Tags[("tags\n(classification)")]
            Users[("users\n(authentication)")]
            Groups[("groups\n(access control)")]
            Tasks[("tasks\n(feeds, analytics)")]
        end
        
        subgraph "Graph Structure"
            ThreatGraph[("threat_graph\n(relationships between objects)")]
            SystemRoles[("systemroles\n(access control)")]
            
            Links[("links\n(edge collection)")]
            ACLs[("acls\n(edge collection)")]
        end
        
        Observables --- Links
        Entities --- Links
        Indicators --- Links
        DFIQ --- Links
        
        Links --- ThreatGraph
        
        Users --- ACLs
        Groups --- ACLs
        ACLs --- SystemRoles
        
        Views[("Search Views\n(all_objects_view, etc.)")]
    end
```

Sources: [core/database_arango.py:47-348](). The database layer is implemented by `ArangoDatabase` class, which manages collections, graphs, and views.

## Core Data Models

All data in YETI inherits from a common hierarchy of models, providing consistent behavior across different data types.

```mermaid
classDiagram
    AbstractYetiConnector <|-- ArangoYetiConnector
    
    YetiBaseModel <|-- YetiModel
    YetiBaseModel <|-- YetiContextModel
    YetiBaseModel <|-- YetiAclModel
    YetiBaseModel <|-- YetiTagModel
    
    ArangoYetiConnector <|-- Observable
    ArangoYetiConnector <|-- Entity
    ArangoYetiConnector <|-- Indicator
    ArangoYetiConnector <|-- DFIQBase
    ArangoYetiConnector <|-- Relationship
    
    YetiContextModel -- Observable
    YetiAclModel -- Observable
    YetiTagModel -- Observable
    
    YetiContextModel -- Entity
    YetiAclModel -- Entity
    YetiTagModel -- Entity
    
    YetiContextModel -- Indicator
    YetiAclModel -- Indicator
    YetiTagModel -- Indicator
    
    class AbstractYetiConnector {
        +load(object)
        +save()
        +list()
        +get(key)
        +filter(query_args, offset, count, sorting)
        +link_to(target, relationship_type, description)
        +neighbors(link_types, target_types, direction)
    }
    
    class ArangoYetiConnector {
        +_insert(document_json)
        +_update(document_json)
        +save()
        +get(id)
        +link_to(target, relationship_type, description)
        +neighbors(link_types, target_types, direction)
    }
    
    class YetiBaseModel {
        +id: str
    }
    
    class YetiContextModel {
        +context: list[dict]
        +add_context(source, context)
        +delete_context(source, context)
    }
    
    class YetiAclModel {
        +acls: dict
        +get_acls()
    }
    
    class YetiTagModel {
        +tags: list[YetiTagInstance]
        +tag(tags)
        +expire_tag(name)
        +clear_tags()
    }
    
    class Observable {
        +value: str
        +type: ObservableType
        +last_analysis: dict
        +created: datetime
        +modified: datetime
    }
    
    class Entity {
        +name: str
        +type: EntityType
        +description: str
        +created: datetime
        +modified: datetime
    }
    
    class Indicator {
        +name: str
        +pattern: str
        +type: IndicatorType
        +diamond: DiamondModel
    }
    
    class Relationship {
        +source: str
        +target: str
        +type: str
        +description: str
        +count: int
        +created: datetime
        +modified: datetime
    }
```

Sources: [core/interfaces.py:16-151](), [core/schemas/model.py:17-307](), [core/schemas/observable.py:30-67](), [core/schemas/entity.py:21-56](), [core/schemas/graph.py:22-88]()

### Base Models

The core architecture is built on a set of base models that implement common functionality:

1. **YetiBaseModel**: Provides basic attributes like ID
2. **YetiContextModel**: Adds ability to associate contextual information
3. **YetiAclModel**: Implements access control functionality
4. **YetiTagModel**: Provides tagging capabilities

### Primary Object Types

YETI has four main object types that form the foundation of the threat intelligence model:

1. **Observables**: Technical indicators like IP addresses, domain names, file hashes
2. **Entities**: Real-world actors or objects like threat actors, malware, campaigns
3. **Indicators**: Detection patterns like YARA rules, regular expressions
4. **DFIQ**: Digital Forensics Intelligence Quotient objects representing forensic knowledge

## Graph Relationships

Objects in YETI are connected through a graph structure, allowing complex relationship traversals.

```mermaid
graph TD
    subgraph "Graph Database Structure"
        Observable1["Observable\n(IP: 8.8.8.8)"] 
        Observable2["Observable\n(Domain: evil.com)"]
        Entity1["Entity\n(APT Group)"]
        Indicator1["Indicator\n(YARA Rule)"]
        
        Observable1 -->|"resolves_to"| Observable2
        Entity1 -->|"uses"| Observable2
        Indicator1 -->|"detects"| Entity1
        
        subgraph "Relationship Properties"
            RelProps["Relationship\n- source\n- target\n- type\n- description\n- count\n- created\n- modified"]
        end
    end
```

Sources: [core/database_arango.py:626-713](), [core/schemas/graph.py:22-88]()

### Relationship Types

Relationships are stored as edges in the graph database, with properties that describe the nature of the connection:

- **Source**: The originating object
- **Target**: The destination object
- **Type**: The nature of the relationship (e.g., "resolves_to", "uses", "indicates")
- **Description**: Human-readable description of the relationship
- **Count**: How many times this relationship has been observed

### Graph Traversal

The system provides powerful graph traversal capabilities through the `neighbors()` method, which allows you to:

- Find direct or multi-hop connections
- Filter by relationship types
- Filter by target object types
- Apply custom filters
- Control traversal direction
- Paginate results

Example query patterns:
- Find all domains that resolve to a specific IP
- Find all malware used by a specific threat actor
- Find all indicators that detect a specific malware family

## Data Persistence

The persistence layer is implemented through the `ArangoYetiConnector` class, which provides CRUD operations for all YETI objects.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Model as "YETI Model"
    participant Connector as "ArangoYetiConnector"
    participant DB as "ArangoDB"
    participant Events as "Event System"
    
    App->>Model: Create object (e.g., new Observable)
    Model->>Connector: save()
    
    alt New Object
        Connector->>Connector: model_dump_json()
        Connector->>DB: _insert(document_json)
        DB-->>Connector: Return new document
        Connector->>Events: Publish new event
    else Update Existing
        Connector->>Connector: model_dump_json()
        Connector->>DB: _update(document_json)
        DB-->>Connector: Return updated document
        Connector->>Events: Publish update event
    end
    
    Connector-->>Model: Return updated model
    Model-->>App: Return object
```

Sources: [core/database_arango.py:513-550]()

### Key Persistence Methods

The core persistence methods provided by `ArangoYetiConnector` include:

- **save()**: Creates or updates an object in the database
- **get()**: Retrieves an object by ID
- **find()**: Finds an object by specified criteria
- **list()**: Lists all objects of a particular type
- **filter()**: Searches for objects with advanced filtering
- **link_to()**: Creates relationships between objects

## Search and Filtering

YETI implements powerful search capabilities through ArangoDB views and AQL (ArangoDB Query Language).

```mermaid
graph TD
    subgraph "Search Architecture"
        Query["Search Query"] --> Filter["Filter Processing"]
        Filter --> ViewQuery["ArangoSearch View Query"]
        Filter --> CollectionQuery["Collection Query"]
        
        ViewQuery --> View["ArangoSearch Views\n- observables_view\n- entities_view\n- indicators_view\n- dfiq_view\n- all_objects_view"]
        View --> Results["Search Results"]
        
        CollectionQuery --> Collection["Collections\n- observables\n- entities\n- indicators\n- dfiq"]
        Collection --> Results
    end
```

Sources: [core/database_arango.py:295-326](), [core/database_arango.py:995-1073]()

The search system supports:

- Full-text search
- Regular expression matching
- Field-specific filtering
- Sorting and pagination
- Tag-based filtering
- Time-based filtering

## Examples of Data Model Usage

### Creating and Linking Objects

```python
# Create an observable (IP address)
ip = ipv4.IPv4(value="192.168.1.1").save()

# Create an entity (malware)
malware = Malware(name="Evil Ransomware", description="Nasty ransomware").save()

# Link them together
ip.link_to(malware, "hosts", "This IP hosts the ransomware C2 server")

# Add tags
ip.tag(["malicious", "c2"])

# Add context
ip.add_context("sandbox_analysis", {"first_seen": "2023-01-01", "traffic": "encrypted"})
```

### Querying Related Objects

```python
# Find all objects related to the IP
vertices, paths, count = ip.neighbors()

# Find only malware entities related to the IP
vertices, paths, count = ip.neighbors(target_types=["malware"])

# Find objects related through "hosts" relationships
vertices, paths, count = ip.neighbors(link_types=["hosts"])

# Find objects with multi-hop traversal
vertices, paths, count = ip.neighbors(min_hops=1, max_hops=3)
```

## Database Schema Management

The database schema is versioned and managed through migrations. The current schema version is stored in the "system" collection and checked at startup to ensure compatibility.

Sources: [core/database_arango.py:165-177]()

## Conclusion

The YETI Core Data Architecture provides a flexible, extensible, and powerful foundation for threat intelligence management. By combining document and graph database capabilities, it enables complex relationship modeling and efficient querying of threat intelligence data.

The architecture is designed around a consistent object model where all data types inherit from common base classes, providing uniform behavior across different types of intelligence objects. The graph-based relationship system allows for sophisticated traversal and analysis of connections between different pieces of intelligence.

---

# Page: Observables

# Observables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/database_arango.py](core/database_arango.py)
- [core/interfaces.py](core/interfaces.py)
- [core/schemas/entity.py](core/schemas/entity.py)
- [core/schemas/graph.py](core/schemas/graph.py)
- [core/schemas/model.py](core/schemas/model.py)
- [core/schemas/observable.py](core/schemas/observable.py)
- [core/schemas/tag.py](core/schemas/tag.py)
- [core/web/apiv2/entities.py](core/web/apiv2/entities.py)
- [core/web/apiv2/graph.py](core/web/apiv2/graph.py)
- [core/web/apiv2/indicators.py](core/web/apiv2/indicators.py)
- [core/web/apiv2/observables.py](core/web/apiv2/observables.py)
- [tests/apiv2/entities.py](tests/apiv2/entities.py)
- [tests/apiv2/indicators.py](tests/apiv2/indicators.py)
- [tests/apiv2/observables.py](tests/apiv2/observables.py)
- [tests/schemas/entity.py](tests/schemas/entity.py)
- [tests/schemas/fixture.py](tests/schemas/fixture.py)
- [tests/schemas/graph.py](tests/schemas/graph.py)
- [tests/schemas/observable.py](tests/schemas/observable.py)

</details>



Observables represent atomic pieces of data that can be observed in the wild and are fundamental building blocks in the YETI (Your Everyday Threat Intelligence) platform. These include items such as IP addresses, domain names, file hashes, URLs, and various other types of technical indicators. This page documents the Observable data model, APIs, and operations in YETI.

For information about Entities (human actors, malware, etc.), see [Entities](#2.2).
For information about Indicators (detection patterns like YARA rules), see [Indicators](#2.3).

## Observable Data Model

Observables are a core data type in YETI's architecture, stored in the ArangoDB database. All observables share common properties inherited from the base Observable class while having type-specific fields based on their nature.

```mermaid
classDiagram
    YetiModel <|-- Observable
    Observable <|-- IPv4
    Observable <|-- Hostname
    Observable <|-- URL
    Observable <|-- File
    Observable <|-- Email
    Observable <|-- Hash
    Observable <|-- MD5
    Observable <|-- SHA1
    Observable <|-- SHA256
    Observable <|-- Registry_Key
    Observable <|-- Certificate
    Observable <|-- UserAgent
    Observable <|-- Generic
    
    class YetiModel {
        +id: str
        +created: datetime
        +modified: datetime
        +context: list[dict]
        +tags: list[TagInstance]
    }
    
    class Observable {
        +value: str
        +type: ObservableType
        +last_analysis: dict
        +created: datetime
        +modified: datetime
        +save()
        +link_to()
        +add_context()
        +tag()
    }
    
    class IPv4 {
        +value: str
        +validator: Callable
    }
    
    class Hostname {
        +value: str
        +validator: Callable
    }
    
    class URL {
        +value: str
        +validator: Callable
    }
    
    class File {
        +value: str
        +name: str
        +size: int
        +mime_type: str
        +md5: str
        +sha1: str
        +sha256: str
    }
```

**Observable Base Class**

The `Observable` class forms the foundation of all observable types in YETI. It inherits from several parent classes:
- `YetiTagModel` - Provides tagging functionality
- `YetiAclModel` - Provides access control functionality
- `YetiContextModel` - Provides context functionality
- `ArangoYetiConnector` - Provides database connectivity

Key attributes of the Observable class include:
- `value` - The string representation of the observable (e.g., "8.8.8.8" for an IPv4)
- `type` - The type of observable (e.g., "ipv4", "hostname", "url")
- `created` - Creation timestamp
- `modified` - Last modification timestamp
- `context` - List of context dictionaries with additional information about the observable
- `tags` - List of tag instances associated with the observable

Sources: [core/schemas/observable.py:30-67](), [core/schemas/model.py:146-306]()

## Observable Types

YETI has a rich type system for observables, each with specific validation rules. Some of the supported observable types include:

| Observable Type | Description | Example Value |
|----------------|-------------|--------------|
| IPv4 | IPv4 address | 8.8.8.8 |
| Hostname | Domain name | example.com |
| URL | Web URL | https://example.com/path |
| File | File metadata | FILE:SHA256 |
| MD5 | MD5 hash | d41d8cd98f00b204e9800998ecf8427e |
| SHA1 | SHA1 hash | da39a3ee5e6b4b0d3255bfef95601890afd80709 |
| SHA256 | SHA256 hash | e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 |
| Email | Email address | user@example.com |
| UserAgent | Browser user agent | Mozilla/5.0... |
| Registry Key | Windows registry key | HKEY_LOCAL_MACHINE\... |
| Certificate | Certificate hash | CERT:SHA256 |
| MAC Address | MAC address | 00:11:22:33:44:55 |
| IBAN | Bank account number | GB33BUKB20201555555555 |
| BIC | Bank identifier code | BUKBGB22XXX |
| Path | File system path | /var/log/syslog |
| Mutex | Mutex name | \BaseNamedObjects\Example |
| Generic | Any string not matching other types | SomeInterestingString |

Each observable type implements its own validator to ensure the value conforms to the expected format.

Sources: [tests/schemas/observable.py:47-568](), [core/schemas/observable.py:30-67]()

## Working with Observables

### Creating and Saving Observables

YETI provides several ways to create observables:

```python
# Create and save a single observable directly
from core.schemas.observables import hostname
hostname_obs = hostname.Hostname(value="example.com").save()

# Create observable with automatic type inference
from core.schemas import observable
observable_obj = observable.create(value="8.8.8.8")  # Will create an IPv4 
observable_obj.save()

# Create and save in one operation
from core.schemas import observable
observable_obj = observable.save(value="example.com", type="hostname")
```

When creating observables, YETI will:
1. Validate the value against the type's validator
2. Check if the observable already exists in the database
3. Save if new, or update if existing
4. Return the observable object

Sources: [core/schemas/observable.py:85-133]()

### Finding and Querying Observables

To find existing observables:

```python
# Find by value and type
from core.schemas import observable
obs = observable.find(value="example.com", type="hostname")

# Get by ID
from core.schemas.observable import Observable
obs = Observable.get("some-id")

# Filter observables
observables, total = Observable.filter(query_args={"value": "example"})
```

The filter method supports various query operators:
- `value`: Exact match or substring match
- `value__in`: List of values to match
- `value__regex`: Regular expression match
- `tags`: Filter by tags
- `created`: Filter by creation date
- `type`: Filter by observable type

Sources: [core/schemas/observable.py:136-141](), [core/database_arango.py:996-1117]()

### Relationships and Graph Operations

```mermaid
graph TD
    subgraph "Observable Graph Structure"
        Observable1["Observable\n(IPv4: 8.8.8.8)"] --> |"resolves_to"| Observable2["Observable\n(Hostname: example.com)"]
        Observable2 --> |"contains"| Observable3["Observable\n(URL: http://example.com/path)"]
        Observable2 --> |"used_by"| Entity1["Entity\n(Malware: ExampleMalware)"]
        Entity1 --> |"indicates"| Indicator1["Indicator\n(YARA Rule: example_rule)"]
        Observable1 --> |"matched_by"| Indicator1
    end
```

Observables can be linked to other objects in YETI (other observables, entities, indicators, etc.) to form a graph:

```python
# Link two observables
ip_obs = ipv4.IPv4(value="8.8.8.8").save()
hostname_obs = hostname.Hostname(value="example.com").save()
relationship = ip_obs.link_to(hostname_obs, "resolves_to", "DNS resolution")

# Get neighbors (linked objects)
vertices, paths, count = ip_obs.neighbors()
```

The `neighbors` method supports various parameters:
- `link_types`: Filter by relationship types
- `target_types`: Filter by target object types
- `direction`: Search "outbound", "inbound", or "any" connections
- `min_hops` and `max_hops`: Define the distance in the graph

Sources: [core/database_arango.py:626-713](), [core/database_arango.py:787-925]()

### Context and Tagging

Observables can be enriched with context information and tags:

```python
# Add context
observable_obj.add_context("VirusTotal", {"detection_ratio": "10/57", "scan_date": "2023-01-01"})

# Add tags
observable_obj.tag(["malicious", "phishing"])
```

Context is structured data associated with an observable, typically from a particular source.
Tags are labels used for classification, filtering, and organization.

Sources: [core/schemas/model.py:33-89](), [core/schemas/model.py:146-306]()

## Observable API

The REST API provides a comprehensive interface for working with observables.

### Key API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| /api/v2/observables/ | POST | Create a new observable |
| /api/v2/observables/extended | POST | Create with extended properties |
| /api/v2/observables/{id} | GET | Get observable by ID |
| /api/v2/observables/{id} | PATCH | Update observable |
| /api/v2/observables/{id} | DELETE | Delete observable |
| /api/v2/observables/ | GET | Get observable by value |
| /api/v2/observables/search | POST | Search for observables |
| /api/v2/observables/{id}/context | POST | Add context |
| /api/v2/observables/tag | POST | Tag observables |
| /api/v2/observables/bulk | POST | Bulk create observables |
| /api/v2/observables/import/text | POST | Import from text |
| /api/v2/observables/import/file | POST | Import from file |
| /api/v2/observables/import/url | POST | Import from URL |

Sources: [core/web/apiv2/observables.py:114-429]()

### API Request Examples

Creating a new observable:
```json
POST /api/v2/observables/
{
  "value": "example.com",
  "type": "hostname",
  "tags": ["phishing", "campaign_a"]
}
```

Searching observables:
```json
POST /api/v2/observables/search
{
  "query": {
    "value": "example",
    "tags": ["phishing"]
  },
  "type": "hostname",
  "count": 50,
  "page": 0
}
```

Importing observables from text:
```json
POST /api/v2/observables/import/text
{
  "text": "8.8.8.8\nexample.com\nhttps://evil.com/",
  "tags": ["imported", "batch_20230101"]
}
```

Sources: [core/web/apiv2/observables.py:117-429]()

## Bulk Operations

YETI provides several methods for working with multiple observables:

### Text and File Import

Observables can be extracted from text or files:

```python
# From text
observables, unknown = observable.create_from_text("8.8.8.8\nexample.com\njunk")
# Result: two observables and "junk" as unknown

# From file
observables, unknown = observable.create_from_file("path/to/iocs.txt")

# Save from text (creates and saves)
observables, unknown = observable.save_from_text("8.8.8.8\nexample.com", tags=["imported"])
```

The system automatically tries to guess the type of each line and creates an appropriate observable. Lines that cannot be matched to a known type are returned in the `unknown` list.

Sources: [core/schemas/observable.py:144-260]()

### Bulk API Operations

The API supports bulk operations:

```json
POST /api/v2/observables/bulk
{
  "observables": [
    {"value": "example.com", "type": "hostname", "tags": ["tag1"]},
    {"value": "8.8.8.8", "type": "ipv4"},
    {"value": "http://evil.com", "type": "url", "tags": ["tag2"]}
  ]
}
```

Response:
```json
{
  "added": [
    {
      "id": "12345",
      "value": "example.com",
      "type": "hostname",
      "tags": [...]
    },
    ...
  ],
  "failed": ["some-invalid-value"]
}
```

Bulk tagging is also supported:

```json
POST /api/v2/observables/tag
{
  "ids": ["id1", "id2", "id3"],
  "tags": ["campaign_a", "malicious"],
  "strict": false
}
```

Sources: [core/web/apiv2/observables.py:193-218](), [core/web/apiv2/observables.py:392-417]()

## Integration with Other Components

```mermaid
graph TD
    subgraph "YETI Platform Components"
        Observables["Observables"] <-->|links| Entities["Entities\n(Threat Actors, Malware, etc.)"]
        Observables <-->|links| Indicators["Indicators\n(YARA, Regex, etc.)"]
        Observables -->|analyzed by| Analytics["Analytics Tasks"]
        Feeds["Feed Tasks"] -->|create/update| Observables
        Observables -->|exported in| ExportTasks["Export Tasks"]
        Observables -->|enriched via| Context["Context System"]
        Observables -->|classified with| Tags["Tags System"]
        Observables <-->|stored in| ArangoDB["ArangoDB\n(observables collection)"]
        Observables <-->|accessed via| API["REST API\n(/api/v2/observables/*)"]
    end
```

Observables are a central component in YETI, interacting with:

1. **Entities and Indicators**: Through link relationships in the graph
2. **Feed Tasks**: Which ingest data and create observables
3. **Analytics Tasks**: Which enrich observables with additional context
4. **Export Tasks**: Which export observables for external use
5. **Graph API**: For querying relationships between observables and other objects

Sources: [core/web/apiv2/graph.py:132-159](), [core/database_arango.py:787-925]()

## Type Inference and Validation

YETI can automatically infer the type of an observable from its value:

```python
# Determine type from value
obs_type = observable.guess_type("8.8.8.8")  # Returns "ipv4"
obs_type = observable.guess_type("example.com")  # Returns "hostname"

# Create with automatic type detection
obs = observable.create(value="8.8.8.8")  # Creates an IPv4 object
```

Each observable type implements its own validation logic. For example:
- IPv4 validates that the string is a valid IPv4 address
- Hostname validates domain name format
- Hashes validate the correct length and character set
- URL validates the URL format

If the value doesn't match any known type, the `guess_type` function returns None and the `create` function raises a ValueError.

Sources: [core/schemas/observable.py:70-82](), [core/schemas/observable.py:85-101]()

## Database Implementation

Observables are stored in the "observables" collection in ArangoDB with unique constraints on the combination of `value` and `type`. This ensures that duplicate observables are not created.

Key database operations:

1. **Save**: If the observable doesn't exist, it's inserted; otherwise, it's updated
2. **Find**: Queries the database for observables with matching criteria
3. **Filter**: Searches for observables using various filter options
4. **Link**: Creates edge documents in the graph database to represent relationships

The `ArangoYetiConnector` class provides the database interface for observables, handling persistence, relationships, and queries.

Sources: [core/database_arango.py:395-583](), [core/database_arango.py:195-245]()

---

# Page: Entities

# Entities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/database_arango.py](core/database_arango.py)
- [core/interfaces.py](core/interfaces.py)
- [core/schemas/entity.py](core/schemas/entity.py)
- [core/schemas/graph.py](core/schemas/graph.py)
- [core/schemas/model.py](core/schemas/model.py)
- [core/schemas/observable.py](core/schemas/observable.py)
- [core/schemas/tag.py](core/schemas/tag.py)
- [core/web/apiv2/entities.py](core/web/apiv2/entities.py)
- [core/web/apiv2/graph.py](core/web/apiv2/graph.py)
- [core/web/apiv2/indicators.py](core/web/apiv2/indicators.py)
- [core/web/apiv2/observables.py](core/web/apiv2/observables.py)
- [tests/apiv2/entities.py](tests/apiv2/entities.py)
- [tests/apiv2/indicators.py](tests/apiv2/indicators.py)
- [tests/apiv2/observables.py](tests/apiv2/observables.py)
- [tests/schemas/entity.py](tests/schemas/entity.py)
- [tests/schemas/fixture.py](tests/schemas/fixture.py)
- [tests/schemas/graph.py](tests/schemas/graph.py)
- [tests/schemas/observable.py](tests/schemas/observable.py)

</details>



This document describes the Entity data model in the YETI (Your Everyday Threat Intelligence) platform. Entities represent real-world actors and objects in the threat intelligence domain, such as threat actors, malware, campaigns, and more. For information about Observables (atomic indicators like IPs, domains), see [Observables](#2.1). For information about Indicators (detection patterns), see [Indicators](#2.3).

## Entity Data Model

In YETI, the Entity data model represents higher-level threat intelligence objects. Unlike Observables, which represent concrete data points (like a specific IP address or domain), Entities represent abstract concepts or actors in the threat landscape.

```mermaid
classDiagram
    class ArangoYetiConnector {
        +save()
        +link_to()
        +neighbors()
        +get_tags()
    }
    
    class YetiTagModel {
        +tags: List[YetiTagInstance]
        +tag()
        +expire_tag()
        +get_tags()
    }
    
    class YetiAclModel {
        +acls: dict
        +get_acls()
    }
    
    class YetiContextModel {
        +context: List[dict]
        +add_context()
        +delete_context()
    }
    
    class Entity {
        +name: str
        +description: str
        +type: EntityType
        +created: datetime
        +modified: datetime
        +root_type: "entity"
        +load()
        +save()
        +is_valid()
    }
    
    class ThreatActor {
        +type: "threat-actor"
        +aliases: List[str]
    }
    
    class Malware {
        +type: "malware"
        +aliases: List[str]
    }
    
    class Campaign {
        +type: "campaign"
        +aliases: List[str]
    }
    
    class Tool {
        +type: "tool"
        +aliases: List[str]
    }
    
    class AttackPattern {
        +type: "attack-pattern"
        +kill_chain_phases: List[str]
    }
    
    class Vulnerability {
        +type: "vulnerability"
        +title: str
    }
    
    ArangoYetiConnector <|-- Entity
    YetiTagModel <|-- Entity
    YetiAclModel <|-- Entity
    YetiContextModel <|-- Entity
    
    Entity <|-- ThreatActor
    Entity <|-- Malware
    Entity <|-- Campaign
    Entity <|-- Tool
    Entity <|-- AttackPattern
    Entity <|-- Vulnerability
```

Sources: [core/schemas/entity.py:21-83](). [core/schemas/model.py:124-146](). [core/database_arango.py:438-713]().

### Basic Properties

Entities in YETI have the following base properties:

| Property     | Type                | Description                                   |
|--------------|---------------------|-----------------------------------------------|
| id           | str                 | Unique identifier                             |
| name         | str                 | Name of the entity (required, not empty)      |
| description  | str                 | Description of the entity                     |
| type         | EntityType          | Type of entity (e.g., threat-actor, malware)  |
| created      | datetime            | Creation timestamp                            |
| modified     | datetime            | Last modification timestamp                   |
| tags         | List[YetiTagInstance] | List of tags associated with the entity     |
| context      | List[dict]          | List of context dictionaries with source info |
| acls         | dict                | Access control information                    |

Sources: [core/schemas/entity.py:21-35](). [core/schemas/model.py:124-146](). [core/schemas/model.py:146-307]().

## Entity Types

YETI supports various entity types representing different concepts in the threat intelligence domain:

| Entity Type      | Description                                             | Specific Fields                    |
|------------------|---------------------------------------------------------|------------------------------------|
| ThreatActor      | Represents malicious actors/groups                      | aliases                            |
| Malware          | Represents malicious software                           | aliases                            |
| Campaign         | Represents coordinated malicious activities              | aliases                            |
| Tool             | Represents software tools used by threat actors         | aliases                            |
| AttackPattern    | Represents tactics, techniques, and procedures (TTPs)   | kill_chain_phases                  |
| Vulnerability    | Represents software/system weaknesses                   | title (subject to CVE-ID validation) |
| Investigation    | Represents an internal investigation                     | reference, relevant_tags           |

Entity types are enumerated in the `EntityType` Enum, and the actual Entity classes are registered in a `TYPE_MAPPING` dictionary that allows instantiating the correct class based on the type string.

Sources: [core/schemas/entity.py:1-47](). [tests/schemas/entity.py:1-153]().

## Creating and Working with Entities

### Creating Entities

There are two main functions for creating entities:

1. `create()` - Creates an entity without saving it to the database
2. `save()` - Creates and saves an entity to the database

```python
# Create an entity without saving to database
threat_actor = entity.create(name="APT29", type="threat-actor")

# Create and save an entity
malware = entity.save(name="Emotet", type="malware", tags=["banking-trojan", "botnet"])
```

Sources: [core/schemas/entity.py:59-82]().

### Finding Entities

Entities can be found by name and type:

```python
# Find an entity by name
entity = Entity.find(name="APT29")

# Find an entity by name and type
entity = Entity.find(name="APT29", type="threat-actor")
```

Sources: [core/schemas/entity.py:81-82]().

### Adding Context

Entities can have context information added to them:

```python
entity_obj = ThreatActor(name="APT29").save()
entity_obj.add_context("source_name", {"key1": "value1", "key2": "value2"})
```

Context is stored as a list of dictionaries, each with a `source` field indicating the origin of the information.

Sources: [core/schemas/model.py:33-90]().

## Entity Graph Relationships

Entities can be linked to other objects (Observables, other Entities, Indicators) to form a graph of relationships.

```mermaid
graph TD
    subgraph "Entity Types"
        TA["ThreatActor"]
        M["Malware"]
        C["Campaign"]
        T["Tool"]
        AP["AttackPattern"]
        V["Vulnerability"]
    end
    
    subgraph "Observable Types"
        IP["IPv4"]
        Domain["Hostname"]
        Hash["File Hash"]
        URL["URL"]
    end
    
    TA -->|"uses"| Domain
    TA -->|"operates"| C
    TA -->|"uses"| M
    M -->|"connects to"| IP
    M -->|"downloads from"| URL
    M -->|"identified by"| Hash
    C -->|"delivers"| M
    C -->|"targets"| V
    M -->|"implements"| AP
    T -->|"exploits"| V
    TA -->|"uses"| T
```

### Creating Relationships

Relationships are created using the `link_to()` method:

```python
# Link a threat actor to a malware
threat_actor.link_to(malware, "uses", "Uses this malware in campaigns")

# Link a malware to an IP
malware.link_to(ip_address, "connects-to", "C2 server")
```

Sources: [core/database_arango.py:626-713](). [tests/schemas/graph.py:37-108]().

### Querying Relationships

The `neighbors()` method is used to query relationships:

```python
# Get all neighbors of an entity
vertices, paths, count = entity.neighbors()

# Get specific relationship types
vertices, paths, count = entity.neighbors(link_types=["uses"])

# Get specific target types
vertices, paths, count = entity.neighbors(target_types=["malware", "tool"])

# Filter relationships
vertices, paths, count = entity.neighbors(
    filter=[GraphFilter(key="description", value="C2", operator="=~")]
)
```

Sources: [core/database_arango.py:785-925](). [tests/schemas/graph.py:109-223]().

## Entity API

YETI provides a RESTful API for working with entities:

```mermaid
sequenceDiagram
    participant Client
    participant API as "/api/v2/entities"
    participant DB as "ArangoDB (entities collection)"
    participant Graph as "ArangoDB (Graph)"
    
    Client->>API: POST / (Create entity)
    API->>DB: Save entity
    API->>Client: Entity object
    
    Client->>API: GET /{id} (Get entity details)
    API->>DB: Fetch entity
    API->>Client: Entity with tags & ACLs
    
    Client->>API: PATCH /{id} (Update entity)
    API->>DB: Update entity
    API->>Client: Updated entity
    
    Client->>API: POST /search (Search entities)
    API->>DB: Filter entities
    API->>Client: Matching entities
    
    Client->>API: POST /tag (Tag entities)
    API->>DB: Add tags to entities
    API->>Client: Updated tag information
    
    Client->>API: POST /{id}/context (Add context)
    API->>DB: Add context to entity
    API->>Client: Updated entity
    
    Client->>API: DELETE /{id} (Delete entity)
    API->>DB: Delete entity
    API->>Graph: Delete relationships
    API->>Client: Success response
```

Sources: [core/web/apiv2/entities.py:1-216](). [tests/apiv2/entities.py:1-264]().

### Entity API Endpoints

| Endpoint                | Method | Description                             |
|-------------------------|--------|-----------------------------------------|
| `/api/v2/entities/`     | POST   | Create a new entity                     |
| `/api/v2/entities/{id}` | GET    | Get entity details                      |
| `/api/v2/entities/{id}` | PATCH  | Update an entity                        |
| `/api/v2/entities/{id}` | DELETE | Delete an entity                        |
| `/api/v2/entities/search` | POST | Search for entities                     |
| `/api/v2/entities/tag`  | POST   | Tag entities                            |
| `/api/v2/entities/{id}/context` | POST | Add context to an entity          |
| `/api/v2/entities/{id}/context` | PUT  | Replace context in an entity      |
| `/api/v2/entities/{id}/context/delete` | POST | Remove context from an entity |

Sources: [core/web/apiv2/entities.py:58-215]().

## Searching for Entities

The entity search API supports a variety of query parameters:

```python
# Search for entities with name containing "apt"
response = client.post(
    "/api/v2/entities/search",
    json={"query": {"name": "apt"}}
)

# Search for specific entity type
response = client.post(
    "/api/v2/entities/search",
    json={"query": {"name": "apt"}, "type": "threat-actor"}
)

# Search for entities with specific tags
response = client.post(
    "/api/v2/entities/search",
    json={"query": {"tags": ["nation-state"]}}
)

# Advanced field search
response = client.post(
    "/api/v2/entities/search",
    json={"query": {"in__aliases": ["Fancy Bear"]}}
)
```

Entities can be searched by:
- Name (partial match)
- Type
- Tags
- Creation date
- Fields and sub-fields
- Regular expressions (using `~` suffix)
- List fields (using `in__` prefix)

Sources: [core/web/apiv2/entities.py:175-191](). [tests/apiv2/entities.py:98-196]().

## Entity Storage and Database Implementation

Entities are stored in the ArangoDB database in the "entities" collection. A unique constraint exists on the combination of "name" and "type" fields, ensuring that there can't be two entities of the same type with the same name.

```mermaid
graph TD
    subgraph "ArangoDB Database"
        EC["entities collection"]
        TC["tags collection"]
        GR["threat_graph (Graph)"]
        
        EC -->|"has documents"| Entity1["Entity Document"]
        EC -->|"has documents"| Entity2["Entity Document"]
        Entity1 -->|"has _key"| ID1["Unique ID"]
        Entity1 -->|"has fields"| Fields1["name, type, description, etc."]
        Entity2 -->|"has _key"| ID2["Unique ID"]
        Entity2 -->|"has fields"| Fields2["name, type, description, etc."]
        
        GR -->|"has edge collection"| Links["links (relationships)"]
        Links -->|"connects"| EC
        Links -->|"connects"| OC["observables collection"]
        Links -->|"connects"| IC["indicators collection"]
        
        EC -->|"related to"| TC
    end
```

The Entity model is implemented as a Pydantic model with ArangoDB database connector functionality. The database connector provides methods for:

- Saving entities
- Finding entities
- Creating and retrieving relationships
- Querying the graph

Sources: [core/database_arango.py:106-128](). [core/database_arango.py:214-229](). [core/schemas/entity.py:21-57]().

## Access Control and Permissions

Entities support access control through ACLs (Access Control Lists). The API endpoints use decorators like `@rbac.permission_on_target` and `@rbac.global_permission` to enforce access controls.

When an entity is created, ACLs are set for the creating user by default, allowing them to manage the entity.

Sources: [core/web/apiv2/entities.py:63-71](). [core/schemas/model.py:92-122]().

## Entity Tags

Entities can be tagged for categorization and organization. Tags are stored as instances of `YetiTagInstance` which include:

- The tag name
- Last seen timestamp
- Expiration timestamp
- Fresh status (indicating whether the tag is still valid)

Tags can be added with the `tag()` method:

```python
# Add tags to an entity
entity.tag(["apt", "nation-state", "russia"])

# Replace all tags
entity.tag(["apt", "china"], clear=True)
```

The Entity API also provides an endpoint for tagging entities in bulk.

Sources: [core/schemas/model.py:146-307](). [core/web/apiv2/entities.py:194-215]().

## Conclusion

Entities form a core part of YETI's data model, representing high-level threat intelligence concepts like threat actors, malware, and campaigns. The Entity model provides a flexible structure for storing, relating, and querying these objects, allowing for complex threat intelligence analysis.

The relationship capabilities enable sophisticated graph queries to understand connections between different threat intelligence objects, while the tagging and context features allow for enriching entities with additional metadata.

---

# Page: Indicators

# Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/database_arango.py](core/database_arango.py)
- [core/errors.py](core/errors.py)
- [core/interfaces.py](core/interfaces.py)
- [core/schemas/entity.py](core/schemas/entity.py)
- [core/schemas/graph.py](core/schemas/graph.py)
- [core/schemas/indicator.py](core/schemas/indicator.py)
- [core/schemas/indicators/yara.py](core/schemas/indicators/yara.py)
- [core/schemas/model.py](core/schemas/model.py)
- [core/schemas/observable.py](core/schemas/observable.py)
- [core/web/apiv2/graph.py](core/web/apiv2/graph.py)
- [plugins/feeds/public/artifacts.py](plugins/feeds/public/artifacts.py)
- [plugins/feeds/public/elastic.py](plugins/feeds/public/elastic.py)
- [plugins/feeds/public/signaturebase.py](plugins/feeds/public/signaturebase.py)
- [plugins/feeds/public/yaraforge.py](plugins/feeds/public/yaraforge.py)
- [pyproject.toml](pyproject.toml)
- [tests/feeds.py](tests/feeds.py)
- [tests/schemas/entity.py](tests/schemas/entity.py)
- [tests/schemas/fixture.py](tests/schemas/fixture.py)
- [tests/schemas/graph.py](tests/schemas/graph.py)
- [tests/schemas/indicator.py](tests/schemas/indicator.py)
- [tests/schemas/observable.py](tests/schemas/observable.py)
- [tests/schemas/yararule.py](tests/schemas/yararule.py)

</details>



Indicators in YETI represent detection patterns used to identify potential threats within data. Unlike [Observables](#2.1) which represent discrete data points, indicators define patterns that can match against multiple observables. For example, a regex pattern for malicious URLs or a YARA rule for detecting malware.

## Overview of Indicators

Indicators form a core component of YETI's threat intelligence platform, providing detection capabilities through pattern matching. Each indicator has a detection pattern and uses the Diamond Model of Intrusion Analysis to categorize its focus: adversary, capability, infrastructure, or victim.

```mermaid
graph TD
    subgraph "Indicator Data Model"
        I["Indicator"] --> Y["Yara"]
        I --> R["Regex"]
        I --> Q["Query"]
        I --> FA["ForensicArtifact"]

        I --> |"contains"| Pattern["Pattern"]
        I --> |"categorized as"| Diamond["Diamond Model"]
        I --> |"has validity period"| Period["Valid From/Until"]
    end
```

Sources: [core/schemas/indicator.py:19-78]()

## Indicator Base Class

All indicators in YETI inherit from the base `Indicator` class, which defines common properties and methods that all indicator types must implement.

```mermaid
classDiagram
    class Indicator {
        +name: str
        +description: str
        +pattern: str
        +location: str
        +diamond: DiamondModel
        +valid_from: datetime
        +valid_until: datetime
        +kill_chain_phases: list[str]
        +relevant_tags: list[str]
        +match(value) Any|None
        +search(observables) Generator
    }
    
    class DiamondModel {
        <<enumeration>>
        +adversary
        +capability
        +infrastructure
        +victim
    }
    
    Indicator -- DiamondModel
    Indicator <|-- Yara
    Indicator <|-- Regex
    Indicator <|-- Query
    Indicator <|-- ForensicArtifact
    
    class Yara {
        +dependencies: list[str]
        +private: bool
        +compiled_pattern: yara.Match
        +match(value) YaraMatch
        +rule_with_dependencies() str
    }
    
    class Regex {
        +compiled_pattern: Pattern
        +match(value) RegexMatch
    }
    
    class Query {
        +query_type: str
        +target_systems: list[str]
        +match(value) QueryMatch
    }
    
    class ForensicArtifact {
        +supported_os: list[str]
        +from_yaml_string(yaml_str) ForensicArtifact
        +save_indicators() list[Indicator]
    }
```

Sources: [core/schemas/indicator.py:38-94](), [core/schemas/indicators/yara.py:118-344]()

Key aspects of the `Indicator` base class:

1. **Basic Properties**:
   - `name`: A human-readable identifier for the indicator
   - `description`: Textual description of what the indicator detects
   - `pattern`: The actual detection pattern (regex string, YARA rule, etc.)
   - `location`: Where the pattern should be applied (e.g., file, memory, registry)
   - `diamond`: The classification according to the Diamond Model
   - `valid_from` and `valid_until`: Validity period for the indicator

2. **Required Methods**:
   - `match(value)`: Must be implemented by each subclass to determine if a value matches the indicator pattern
   - `search(observables)`: Searches a list of observables for matches against the indicator

3. **Diamond Model**:
   The Diamond Model categorizes indicators into four types:
   - `adversary`: Focuses on the attacker
   - `capability`: Focuses on the tools, techniques, or procedures used
   - `infrastructure`: Focuses on the delivery systems or command and control
   - `victim`: Focuses on the target of the attack

Sources: [core/schemas/indicator.py:31-94]()

## Indicator Types

YETI supports several types of indicators, each with specific capabilities for different detection scenarios.

### YARA Rules

YARA rules are powerful pattern matching rules primarily used for malware detection. They consist of rule definitions with strings to match and conditions for triggering.

Key features of YARA indicators in YETI:

1. **Rule Validation**: Ensures that YARA rules are syntactically correct and can be compiled
2. **Dependency Management**: Handles dependencies between YARA rules
3. **Rule Compilation**: Compiles rules for efficient matching
4. **Matching**: Matches compiled rules against binary or text data
5. **Metadata Overlays**: Allows modifying rule metadata through overlays

Example YARA rule indicator structure:
```
rule example {
    meta:
        description = "Example YARA rule"
    strings:
        $a = "suspicious string"
    condition:
        $a
}
```

When a YARA rule has dependencies on other rules, YETI manages these dependencies by creating relationships between the indicators and resolving them when needed.

```mermaid
graph TD
    Y1["YARA Rule: main_rule"] -->|"depends on"| Y2["YARA Rule: dependency1"]
    Y1 -->|"depends on"| Y3["YARA Rule: dependency2"]
    Y2 -->|"depends on"| Y4["YARA Rule: shared_dependency"]
    Y3 -->|"depends on"| Y4
```

Sources: [core/schemas/indicators/yara.py:118-344](), [tests/schemas/yararule.py:59-134]()

### Regex Patterns

Regex patterns provide a flexible way to match text-based patterns like malicious URLs, command strings, or other textual indicators of compromise.

Key features of Regex indicators:

1. **Pattern Compilation**: Regular expressions are compiled for efficient matching
2. **String Matching**: Matches patterns against text strings
3. **Location Context**: Specifies where the pattern should be applied (e.g., URLs, files, registry)

Sources: [tests/schemas/indicator.py:103-139]()

### Query Indicators

Query indicators represent search queries for specific systems like SIEM platforms or log management systems. They define searches that can identify suspicious or malicious activities.

Key aspects:

1. **Query Language**: The pattern uses a specific query syntax
2. **Target Systems**: Specifies which systems the query is designed for (e.g., "timesketch", "splunk")
3. **Relevant Tags**: Tags that are relevant to the query for better categorization

Sources: [tests/schemas/fixture.py:75-84]()

### Forensic Artifacts

Forensic Artifacts define digital artifacts that may be of interest in security investigations. They are often based on the ForensicArtifacts repository and define system locations like registry keys, file paths, or other forensic evidence points.

Key features:

1. **YAML Definition**: Artifacts are typically defined in YAML format
2. **OS Support**: Specifies which operating systems the artifact applies to
3. **Artifact Sources**: Defines where to look for the artifact (files, registry, etc.)
4. **Indicator Generation**: Can generate more specific indicators (like regex patterns) from artifact definitions

Example of a Forensic Artifact:
```yaml
name: WindowsRunKeys
sources:
- attributes:
    keys:
    - HKEY_LOCAL_MACHINE\Software\Microsoft\Windows\CurrentVersion\Run\*
  type: REGISTRY_KEY
supported_os:
- Windows
```

Sources: [tests/schemas/indicator.py:141-271](), [plugins/feeds/public/artifacts.py:15-61]()

## Creating and Working with Indicators

### Creating Indicators

YETI provides utility functions for creating and saving indicators:

```python
# Create a regex indicator
regex = indicator.create(
    name="malicious_url",
    type="regex",
    pattern="evil\\.com/[a-z0-9]+",
    diamond="infrastructure"
)

# Save the indicator and add tags
indicator_obj = indicator.save(
    name="malicious_url",
    type="regex",
    pattern="evil\\.com/[a-z0-9]+",
    diamond="infrastructure",
    tags=["malware", "c2"]
)
```

Sources: [core/schemas/indicator.py:97-128]()

### Matching Indicators Against Data

Indicators can be used to detect patterns in data through the `match` method that each indicator type implements:

```mermaid
sequenceDiagram
    participant User
    participant YETI
    participant Indicator
    participant MatchEngine
    
    User->>YETI: Request to match data
    YETI->>Indicator: Call match(value)
    Indicator->>MatchEngine: Execute pattern match
    MatchEngine-->>Indicator: Return match result
    Indicator-->>YETI: Format and return result
    YETI-->>User: Present match details
```

Sources: [core/schemas/indicator.py:78-94](), [core/schemas/indicators/yara.py:188-193]()

### Indicator Relationships

Indicators can have relationships with other YETI objects:

1. **Relationships with Entities**: An indicator may be associated with a specific threat actor, malware, or campaign
2. **Relationships with Observables**: An indicator may be linked to specific observables it has detected
3. **Relationships between Indicators**: Some indicators depend on others (e.g., YARA rule dependencies)

Sources: [tests/schemas/yararule.py:136-210]()

## Integration with Threat Intelligence Feeds

YETI can import indicators from various threat intelligence feeds, which is a key feature for keeping the platform up to date with the latest threat detection patterns.

### Indicator Feeds

Several feed tasks in YETI are focused on importing indicators:

1. **Neo23x0 Signature Base**: Imports YARA rules for malware detection
2. **ForensicArtifacts**: Imports forensic artifact definitions
3. **Elastic Security**: Imports protection rules from Elastic
4. **YaraForge**: Imports community YARA rules
5. **Other feeds**: Various threat intelligence sources that provide detection rules

Example feed workflow:

```mermaid
graph TD
    FT["FeedTask"] --> SB["SignatureBase"]
    FT --> FA["ForensicArtifacts"]
    FT --> ES["Elastic"]
    FT --> YF["YaraForge"]
    
    SB -->|"imports"| YR["YARA Rules"]
    FA -->|"imports"| FI["Forensic Indicators"]
    ES -->|"imports"| ER["Elastic Rules"]
    YF -->|"imports"| CF["Community Rules"]
    
    YR -->|"stored as"| IND["Indicators in YETI"]
    FI -->|"stored as"| IND
    ER -->|"stored as"| IND
    CF -->|"stored as"| IND
```

Sources: [plugins/feeds/public/signaturebase.py:13-42](), [plugins/feeds/public/artifacts.py:15-61](), [plugins/feeds/public/elastic.py:17-48](), [plugins/feeds/public/yaraforge.py:17-46]()

### Handling Indicator Imports

When importing indicators from feeds, YETI follows these general steps:

1. **Retrieve Data**: Download rule files or artifact definitions
2. **Parse Content**: Extract patterns, metadata, and other indicator information
3. **Create Indicators**: Convert the parsed data into YETI indicator objects
4. **Establish Relationships**: Create relationships between indicators and related objects
5. **Add Context**: Add context information including the source of the indicator

For example, when importing YARA rules, dependencies between rules are detected and represented as relationships in the YETI graph database.

Sources: [plugins/feeds/public/signaturebase.py:24-39](), [plugins/feeds/public/yaraforge.py:28-42]()

## Using Indicators in the API

YETI provides API endpoints for working with indicators:

1. **List Indicators**: Get a list of all indicators or filtered by type
2. **Get Indicator Details**: Retrieve details for a specific indicator
3. **Create/Update Indicators**: Add new indicators or update existing ones
4. **Search for Matches**: Find data that matches specific indicators

The graph API also supports finding relationships between indicators and other objects:

```mermaid
graph LR
    CL["Client"] -->|"POST /api/v2/graph/match"| RM["Graph Match API"]
    RM -->|"uses"| IS["Indicator.search()"]
    IS -->|"calls"| IM["indicator.match()"]
    IM -->|"returns"| MT["Match Results"]
    MT -->|"returned to"| CL
```

Sources: [core/web/apiv2/graph.py:230-314]()

## Conclusion

Indicators are a fundamental component of YETI's threat intelligence platform, providing the detection capabilities necessary to identify threats within data. By supporting various indicator types like YARA rules, regex patterns, queries, and forensic artifacts, YETI offers a comprehensive approach to threat detection across different contexts and data types.

The indicator system is designed to be extensible, allowing for the creation of custom indicator types and the integration of external threat intelligence feeds. This flexibility ensures that YETI can adapt to the evolving threat landscape and maintain effectiveness in detecting new types of threats.

---

# Page: Graph Relationships

# Graph Relationships

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/database_arango.py](core/database_arango.py)
- [core/interfaces.py](core/interfaces.py)
- [core/schemas/entity.py](core/schemas/entity.py)
- [core/schemas/graph.py](core/schemas/graph.py)
- [core/schemas/model.py](core/schemas/model.py)
- [core/schemas/observable.py](core/schemas/observable.py)
- [core/schemas/user.py](core/schemas/user.py)
- [core/web/apiv2/auth.py](core/web/apiv2/auth.py)
- [core/web/apiv2/graph.py](core/web/apiv2/graph.py)
- [core/web/apiv2/system.py](core/web/apiv2/system.py)
- [core/web/apiv2/users.py](core/web/apiv2/users.py)
- [tests/apiv2/auth.py](tests/apiv2/auth.py)
- [tests/apiv2/graph.py](tests/apiv2/graph.py)
- [tests/apiv2/system.py](tests/apiv2/system.py)
- [tests/apiv2/tags.py](tests/apiv2/tags.py)
- [tests/apiv2/tasks.py](tests/apiv2/tasks.py)
- [tests/apiv2/templates.py](tests/apiv2/templates.py)
- [tests/apiv2/users.py](tests/apiv2/users.py)
- [tests/schemas/entity.py](tests/schemas/entity.py)
- [tests/schemas/fixture.py](tests/schemas/fixture.py)
- [tests/schemas/graph.py](tests/schemas/graph.py)
- [tests/schemas/observable.py](tests/schemas/observable.py)
- [tests/schemas/user.py](tests/schemas/user.py)
- [yetictl/cli.py](yetictl/cli.py)

</details>



This document explains how relationships between objects are modeled and traversed in YETI's graph database. It covers the core data structure for relationships, how to create and manage them, and how to traverse the graph to discover connections between objects. For information about specific object types that can participate in relationships, see [Observables](#2.1), [Entities](#2.2), and [Indicators](#2.3).

## Overview

YETI uses a graph data model to represent relationships between different objects in the threat intelligence ecosystem. This allows analysts to understand connections between various threat actors, malware, observables, and other entities. The graph model is implemented using ArangoDB, a native graph database.

The primary components of the graph model are:

1. **Vertices** - The nodes in the graph, representing observables, entities, indicators, or DFIQ objects
2. **Edges** - The relationships between nodes, stored in the `links` collection
3. **Graph** - Named "threat_graph", contains all edges and vertices

Sources: [core/database_arango.py:126-146](), [core/schemas/graph.py:1-109]()

## Graph Data Model

```mermaid
classDiagram
    class Relationship {
        +str source
        +str target
        +str type
        +int count
        +str description
        +datetime created
        +datetime modified
        +id() str
        +swap_link()
    }
    
    class RoleRelationship {
        +str source
        +str target
        +Permission role
        +datetime created
        +datetime modified
        +id() str
        +has_permissions()
    }
    
    class YetiModel {
        +id() str
    }
    
    YetiModel <|-- Observable
    YetiModel <|-- Entity
    YetiModel <|-- Indicator
    
    Observable "1" --o "many" Relationship : "source/target"
    Entity "1" --o "many" Relationship : "source/target"
    Indicator "1" --o "many" Relationship : "source/target"
    
    Relationship "many" -- "many" Observable : "connects"
    Relationship "many" -- "many" Entity : "connects"
    Relationship "many" -- "many" Indicator : "connects"
```

Sources: [core/schemas/graph.py:22-86](), [core/database_arango.py:626-713]()

### Relationship Structure

The `Relationship` class is the core data model for graph relationships in YETI. Each relationship has:

| Property | Description |
|----------|-------------|
| `source` | Extended ID of the source object (format: `collection/id`) |
| `target` | Extended ID of the target object (format: `collection/id`) |
| `type` | Type of relationship (e.g., "resolves", "uses", "indicates") |
| `description` | Human-readable description of the relationship |
| `count` | Number of times this relationship has been observed |
| `created` | Creation timestamp |
| `modified` | Last modification timestamp |

Sources: [core/schemas/graph.py:22-56](), [core/database_arango.py:682-689]()

## Creating Relationships

Relationships are created using the `link_to` method available on any YETI object (Observable, Entity, or Indicator). The method takes three parameters:

1. `target`: The target YETI object
2. `relationship_type`: The type of relationship
3. `description`: A human-readable description of the relationship

```
# Code example (not to be executed)
observable1.link_to(observable2, "resolves", "DNS resolution")
entity.link_to(observable, "uses", "C2 infrastructure")
```

When a relationship with the same source, target, and type already exists, YETI updates the existing relationship by incrementing the `count` value and updating the description.

Sources: [core/database_arango.py:626-713](), [tests/schemas/observable.py:173-193]()

## Graph Traversal

The core of graph analytics in YETI is the `neighbors` method, which allows traversing the graph from any object to find connected objects. The method is flexible and supports various filtering and traversal options.

### Traversal Parameters

| Parameter | Description |
|-----------|-------------|
| `link_types` | List of relationship types to include |
| `target_types` | List of target object types to include |
| `direction` | Direction of traversal: "any", "outbound", or "inbound" |
| `graph` | Graph to traverse (default: "links") |
| `filter` | List of GraphFilter objects to filter results |
| `include_original` | Whether to include the starting object in results |
| `min_hops` | Minimum number of hops for traversal |
| `max_hops` | Maximum number of hops for traversal |
| `offset` | Number of results to skip (for pagination) |
| `count` | Maximum number of results to return |
| `sorting` | List of (field, ascending) tuples to sort by |
| `user` | User for permission checking (RBAC) |
| `include_tags` | Whether to include tags in the results |

The method returns a tuple of `(vertices, paths, total)`:
- `vertices`: Dictionary of objects, keyed by extended ID
- `paths`: List of paths (each path is a list of relationships)
- `total`: Total number of matching neighbors

Sources: [core/database_arango.py:786-926](), [tests/schemas/graph.py:126-223]()

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant API as "Graph API"
    participant YetiObj as "YetiObject"
    participant DB as "ArangoDB"
    
    Client->>API: POST /api/v2/graph/search
    API->>YetiObj: neighbors(params)
    YetiObj->>DB: AQL Query with parameters
    DB->>YetiObj: Raw vertices and edges
    YetiObj->>YetiObj: _build_vertices()
    YetiObj->>YetiObj: _build_edges()
    YetiObj->>API: vertices, paths, total
    API->>Client: GraphSearchResponse
```

Sources: [core/web/apiv2/graph.py:132-159](), [core/database_arango.py:786-926]()

### Graph Filtering

YETI provides powerful filtering capabilities for graph traversal. The `GraphFilter` class allows filtering on both vertex and edge properties.

```python
GraphFilter(key="value", value="pattern", operator="=~", pathcompare="ANY")
```

- `key`: Property name to filter on
- `value`: Value or pattern to match
- `operator`: Comparison operator ("==", "=~" (regex), "in")
- `pathcompare`: Path comparison method for multi-hop traversals ("ANY", "ALL", "NONE")

Sources: [core/schemas/graph.py:12-18](), [core/database_arango.py:855-884]()

## Graph API Endpoints

YETI provides several API endpoints for working with the graph:

### Graph Search

```
POST /api/v2/graph/search
```

This endpoint takes a `GraphSearchRequest` object and returns neighbors of a specified object.

Example request:
```json
{
  "source": "observables/123",
  "hops": 1,
  "graph": "links",
  "direction": "any",
  "include_original": false
}
```

Sources: [core/web/apiv2/graph.py:132-159](), [tests/apiv2/graph.py:44-62]()

### Add Relationship

```
POST /api/v2/graph/add
```

This endpoint creates a new relationship between two objects.

Example request:
```json
{
  "source": "observables/123",
  "target": "entities/456",
  "link_type": "uses",
  "description": "C2 infrastructure"
}
```

Sources: [core/web/apiv2/graph.py:162-183](), [tests/apiv2/graph.py:286-302]()

### Edit Relationship

```
PATCH /api/v2/graph/{relationship_id}
```

This endpoint modifies an existing relationship.

Example request:
```json
{
  "link_type": "hosts",
  "description": "Updated description"
}
```

Sources: [core/web/apiv2/graph.py:186-202]()

### Swap Relationship

```
POST /api/v2/graph/{relationship_id}/swap
```

This endpoint swaps the source and target of a relationship.

Sources: [core/web/apiv2/graph.py:205-215](), [tests/apiv2/graph.py:321-329]()

### Delete Relationship

```
DELETE /api/v2/graph/{relationship_id}
```

This endpoint deletes a relationship.

Sources: [core/web/apiv2/graph.py:218-227](), [tests/apiv2/graph.py:331-342]()

## Graph Analysis with Multiple Hops

One of the most powerful features of YETI's graph model is the ability to traverse multiple hops through the graph. This is useful for discovering indirect relationships between objects.

```mermaid
graph TD
    subgraph "Graph Traversal Example"
        A["Observable A<br/>(Start Point)"]
        B["Observable B"]
        C["Entity C"]
        D["Observable D"]
        
        A -->|"resolves<br/>(1st hop)"| B
        B -->|"used by<br/>(2nd hop)"| C
        B -->|"related to<br/>(2nd hop)"| D
    end
```

For multi-hop traversals, you can specify:
- `min_hops`: Minimum number of hops (default: 1)
- `max_hops`: Maximum number of hops (default: 1)

The result includes all paths from the source to each found vertex, allowing you to understand how objects are connected.

Sources: [core/database_arango.py:786-926](), [tests/schemas/graph.py:180-223]()

## Integration with RBAC

YETI's graph model integrates with the Role-Based Access Control (RBAC) system through the `RoleRelationship` class. This allows controlling access to objects based on user roles.

```mermaid
graph TD
    subgraph "RBAC Graph Model"
        User["User"]
        Group["Group"]
        Observable["Observable"]
        Entity["Entity"]
        
        User -->|"member<br/>(RoleRelationship)"| Group
        Group -->|"can_view<br/>(RoleRelationship)"| Observable
        Group -->|"can_edit<br/>(RoleRelationship)"| Entity
    end
```

Sources: [core/schemas/graph.py:57-108](), [core/database_arango.py:147-163]()

## Common Use Cases

### Finding Related Observables

One common use case is finding all observables related to a specific observable, such as all domains pointing to an IP address.

```python
ip = IPv4.find(value="8.8.8.8")
vertices, paths, total = ip.neighbors(
    target_types=["hostname"],
    link_types=["resolves"],
    direction="inbound"
)
```

### Identifying Infrastructure Used by Threat Actors

Another common use case is identifying infrastructure used by a threat actor.

```python
actor = ThreatActor.find(name="APT29")
vertices, paths, total = actor.neighbors(
    target_types=["observable"],
    link_types=["uses"],
    direction="outbound"
)
```

### Multi-Hop Analysis

For more complex analysis, you can use multi-hop traversal to find indirect connections.

```python
malware = Malware.find(name="Emotet")
vertices, paths, total = malware.neighbors(
    min_hops=1,
    max_hops=2,
    direction="any"
)
```

## Conclusion

YETI's graph relationship model provides a powerful tool for threat intelligence analysis. By representing connections between different types of intelligence objects, it enables analysts to understand complex relationships and discover new insights.

The flexible traversal and filtering capabilities make it possible to perform sophisticated graph analysis, while the API endpoints allow integration with other tools and workflows.

---

# Page: DFIQ (Digital Forensics Intelligence Quotient)

# DFIQ (Digital Forensics Intelligence Quotient)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/schemas/audit.py](core/schemas/audit.py)
- [core/schemas/dfiq.py](core/schemas/dfiq.py)
- [core/web/apiv2/dfiq.py](core/web/apiv2/dfiq.py)
- [plugins/feeds/public/dfiq.py](plugins/feeds/public/dfiq.py)
- [tests/apiv2/dfiq.py](tests/apiv2/dfiq.py)
- [tests/apiv2/timeline.py](tests/apiv2/timeline.py)
- [tests/dfiq_test_data/DFIQ_Scenario_no_id.yaml](tests/dfiq_test_data/DFIQ_Scenario_no_id.yaml)
- [tests/dfiq_test_data/F1005.yaml](tests/dfiq_test_data/F1005.yaml)
- [tests/dfiq_test_data/Q1020.yaml](tests/dfiq_test_data/Q1020.yaml)
- [tests/dfiq_test_data/Q1020_no_indicators.yaml](tests/dfiq_test_data/Q1020_no_indicators.yaml)
- [tests/dfiq_test_data/S1003.yaml](tests/dfiq_test_data/S1003.yaml)
- [tests/dfiq_test_data/dfiq_test_data.zip](tests/dfiq_test_data/dfiq_test_data.zip)
- [tests/schemas/dfiq.py](tests/schemas/dfiq.py)

</details>



## Purpose and Scope

This page documents the Digital Forensics Intelligence Quotient (DFIQ) system in YETI. DFIQ provides a structured approach to organizing digital forensics knowledge, enabling analysts to systematically answer forensic questions using predefined approaches and steps. The system allows for storage, retrieval, and sharing of forensic investigation methodologies in a standardized format.

This document covers the DFIQ data model, components, integration with other parts of YETI, and how to work with DFIQ objects through the API.

## DFIQ Overview

DFIQ is a hierarchical knowledge representation system specifically designed for digital forensics. It organizes forensic knowledge into three primary components: Scenarios, Facets, and Questions, each with specific relationships and attributes.

### DFIQ Components and Hierarchy

```mermaid
graph TD
    subgraph "DFIQ Hierarchy"
        Scenario["Scenario (S####)"] --> |"contains"| Facet["Facet (F####)"]
        Facet --> |"contains"| Question["Question (Q####)"]
        Question --> |"contains"| Approach["Approach"]
        Approach --> |"contains"| Step["Step"]
        Step -->|"may reference"| Indicator["Indicator"]
    end
    
    subgraph "Indicator Types"
        Indicator --> ForensicArtifact["ForensicArtifact"]
        Indicator --> Query["Query"]
    end
    
    subgraph "Step Types"
        Step --> Manual["Manual"]
        Step --> Artifact["ForensicArtifact/artifact"]
        Step --> QueryStep["opensearch-query/other queries"]
    end
```

Sources: [core/schemas/dfiq.py:148-159](core/schemas/dfiq.py:148-159), [core/schemas/dfiq.py:293-358](core/schemas/dfiq.py:293-358), [core/schemas/dfiq.py:383-402](core/schemas/dfiq.py:383-402)

## DFIQ Data Model

DFIQ is implemented as a set of classes that extend the base `YetiModel` and are stored in the ArangoDB database.

### Core DFIQ Classes

```mermaid
classDiagram
    YetiModel <|-- DFIQBase
    DFIQBase <|-- DFIQScenario
    DFIQBase <|-- DFIQFacet
    DFIQBase <|-- DFIQQuestion
    
    DFIQQuestion o-- DFIQApproach : contains
    DFIQApproach o-- DFIQApproachStep : contains
    DFIQApproach o-- DFIQApproachNotes : contains

    class DFIQBase {
        +name: str
        +uuid: str
        +dfiq_id: str
        +dfiq_version: str
        +dfiq_tags: list[str]
        +dfiq_yaml: str
        +created: datetime
        +modified: datetime
        +from_yaml(yaml_string)
        +to_yaml()
        +update_parents()
    }
    
    class DFIQScenario {
        +description: str
        +type: "scenario"
    }
    
    class DFIQFacet {
        +description: str
        +parent_ids: list[str]
        +type: "facet"
    }
    
    class DFIQQuestion {
        +description: str
        +parent_ids: list[str]
        +approaches: list[DFIQApproach]
        +type: "question"
    }
    
    class DFIQApproach {
        +name: str
        +description: str
        +tags: list[str]
        +references: list[str]
        +notes: DFIQApproachNotes
        +steps: list[DFIQApproachStep]
    }
    
    class DFIQApproachStep {
        +name: str
        +description: str
        +stage: str
        +type: str
        +value: str
    }
    
    class DFIQApproachNotes {
        +covered: list[str]
        +not_covered: list[str]
    }
```

Sources: [core/schemas/dfiq.py:154-189](core/schemas/dfiq.py:154-189), [core/schemas/dfiq.py:293-402](core/schemas/dfiq.py:293-402)

### DFIQ Object Identification

All DFIQ objects are identified by:

1. A database ID (generated by the system)
2. A UUID (optional)
3. A DFIQ ID (optional but follows specific patterns)

DFIQ IDs follow these patterns:
- Scenarios: `S[0-1]\d+` (e.g., S1001)
- Facets: `F[0-1]\d+` (e.g., F1005)
- Questions: `Q[0-1]\d+` (e.g., Q1020)

Sources: [core/schemas/dfiq.py:305-308](core/schemas/dfiq.py:305-308), [core/schemas/dfiq.py:333-336](core/schemas/dfiq.py:333-336), [core/schemas/dfiq.py:363-367](core/schemas/dfiq.py:363-367)

## DFIQ Components in Detail

### Scenarios

Scenarios represent high-level forensic scenarios or investigation contexts. They serve as the root of the DFIQ hierarchy and do not have parent objects. Scenarios are identified by IDs starting with 'S' (e.g., S1003).

Example YAML representation:

```yaml
---
name: scenario1
type: scenario
description: >
  Long description 1
id: S1003
uuid: 2ee16263-56f8-49a5-9b33-d1a2dd8b829c
dfiq_version: 1.1.0
tags:
 - Tag1
 - Tag2
 - Tag3
```

Sources: [tests/dfiq_test_data/S1003.yaml](tests/dfiq_test_data/S1003.yaml), [core/schemas/dfiq.py:293-308](core/schemas/dfiq.py:293-308)

### Facets

Facets represent specific aspects or areas of investigation within a scenario. They are children of scenarios and parents of questions. Facets are identified by IDs starting with 'F' (e.g., F1005).

Example YAML representation:

```yaml
---
name: facet1
type: facet
description: >
  Long description of facet1
id: F1005
uuid: b2bab31f-1670-4297-8cb1-685747a13468
dfiq_version: 1.1.0
tags:
 - Web Browser
parent_ids:
 - S1003
```

Sources: [tests/dfiq_test_data/F1005.yaml](tests/dfiq_test_data/F1005.yaml), [core/schemas/dfiq.py:321-348](core/schemas/dfiq.py:321-348)

### Questions

Questions represent specific investigative queries that can be answered through one or more approaches. They are children of facets and can be linked to indicators. Questions are identified by IDs starting with 'Q' (e.g., Q1020).

Example YAML representation:

```yaml
---
name: What is a question?
type: question
description:
id: Q1020
uuid: bd46ce6e-c933-46e5-960c-36945aaef401
dfiq_version: 1.1.0
tags:
 - Web Browser
parent_ids:
 - F1005
approaches:
  - name: Approach 1
    description: blah
    notes:
    references: []
    tags: []
    steps:
    - name: step1
      description: step1 description
      stage: collection
      type: ForensicArtifact
      value: NTFSUSNJournal
    - name: Run a query
      description: null
      stage: analysis
      type: opensearch-query
      value: data_type:"fs:ntfs:usn_change" RANDOM_QUERY
```

Sources: [tests/dfiq_test_data/Q1020.yaml](tests/dfiq_test_data/Q1020.yaml), [core/schemas/dfiq.py:351-380](core/schemas/dfiq.py:351-380)

### Approaches and Steps

Each question can have multiple approaches to answer it. An approach consists of:

1. Metadata (name, description, tags, references)
2. Notes (what is covered and not covered)
3. A sequence of steps to follow

Steps are the actual actions an analyst would take and include:

- Name and description
- Stage (collection, analysis, etc.)
- Type (manual, ForensicArtifact, opensearch-query, etc.)
- Value (specific artifact name, query text, etc.)

Sources: [core/schemas/dfiq.py:383-402](core/schemas/dfiq.py:383-402)

## Integration with YETI

DFIQ objects integrate with other YETI components, particularly indicators, to create a comprehensive threat intelligence and digital forensics platform.

```mermaid
graph TD
    subgraph "YETI Data Model"
        Observable["Observable"]
        Entity["Entity"]
        Indicator["Indicator"]
        DFIQ["DFIQ"]
    end
    
    subgraph "DFIQ Types"
        DFIQ --> Scenario["DFIQScenario"]
        DFIQ --> Facet["DFIQFacet"]
        DFIQ --> Question["DFIQQuestion"]
    end
    
    subgraph "Indicator Types"
        Indicator --> ForensicArtifact["ForensicArtifact"]
        Indicator --> Query["Query"]
        Indicator --> Yara["Yara"]
        Indicator --> Regex["Regex"]
    end
    
    Question -->|"links to"| ForensicArtifact
    Question -->|"links to"| Query
    
    DFIQ <-->|"stored in"| ArangoDB["ArangoDB"]
```

Sources: [core/schemas/dfiq.py:107-145](core/schemas/dfiq.py:107-145)

### Indicator Extraction

The DFIQ system can automatically extract indicators from questions, specifically:

1. ForensicArtifact references in steps
2. Query patterns in steps with query-related types

These extracted indicators are saved in the database and linked to the corresponding questions.

```mermaid
flowchart TD
    Question["DFIQQuestion"] -->|"contains"| Approach["Approach"]
    Approach -->|"contains"| Step["Step"]
    
    Step -->|"type=ForensicArtifact"| FindArtifact["Find Existing Artifact"]
    FindArtifact -->|"if exists"| LinkArtifact["Link to Question"]
    
    Step -->|"type=query"| FindQuery["Find Existing Query"]
    FindQuery -->|"if exists"| LinkQuery["Link to Question"]
    FindQuery -->|"if not exists"| CreateQuery["Create New Query"]
    CreateQuery --> LinkQuery
```

Sources: [core/schemas/dfiq.py:107-145](core/schemas/dfiq.py:107-145), [core/web/apiv2/dfiq.py:162-164](core/web/apiv2/dfiq.py:162-164), [core/web/apiv2/dfiq.py:325-326](core/web/apiv2/dfiq.py:325-326)

## Working with DFIQ

### DFIQ YAML Format

DFIQ objects are stored and exchanged in YAML format. The basic structure of a DFIQ YAML document includes:

| Field | Description |
|-------|-------------|
| `name` | Name of the DFIQ object |
| `type` | Type of the DFIQ object (scenario, facet, question) |
| `description` | Description of the object |
| `id` | The DFIQ ID (follows specific patterns) |
| `uuid` | UUID of the object |
| `dfiq_version` | Version of the DFIQ format (e.g., 1.1.0) |
| `tags` | Tags associated with the object |
| `parent_ids` | List of parent DFIQ IDs (for facets and questions) |
| `approaches` | List of approaches (for questions only) |

Sources: [core/schemas/dfiq.py:191-246](core/schemas/dfiq.py:191-246)

### Managing Parent-Child Relationships

DFIQ objects maintain parent-child relationships:

1. Facets reference their parent Scenarios through `parent_ids`
2. Questions reference their parent Facets through `parent_ids`

When a DFIQ object is updated or deleted, the system handles relationship updates:

- Updating an object's parent_ids updates graph relationships
- Deleting a parent removes parent references from children

Sources: [core/schemas/dfiq.py:248-291](core/schemas/dfiq.py:248-291), [core/web/apiv2/dfiq.py:382-402](core/web/apiv2/dfiq.py:382-402)

## DFIQ API

The DFIQ API provides endpoints for managing DFIQ objects in YETI.

```mermaid
flowchart TD
    Client["Client"] -->|"POST /api/v2/dfiq/from_yaml"| CreateDFIQ["Create DFIQ Object"]
    Client -->|"PATCH /api/v2/dfiq/{id}"| UpdateDFIQ["Update DFIQ Object"]
    Client -->|"GET /api/v2/dfiq/{id}"| GetDFIQ["Get DFIQ Details"]
    Client -->|"DELETE /api/v2/dfiq/{id}"| DeleteDFIQ["Delete DFIQ Object"]
    Client -->|"POST /api/v2/dfiq/validate"| ValidateDFIQ["Validate DFIQ YAML"]
    Client -->|"POST /api/v2/dfiq/search"| SearchDFIQ["Search DFIQ Objects"]
    Client -->|"POST /api/v2/dfiq/from_archive"| ImportArchive["Import DFIQ Archive"]
    Client -->|"POST /api/v2/dfiq/to_archive"| ExportArchive["Export DFIQ Archive"]
    Client -->|"GET /api/v2/dfiq/config"| GetConfig["Get DFIQ Configuration"]
```

Sources: [core/web/apiv2/dfiq.py:70-422](core/web/apiv2/dfiq.py:70-422)

### Key API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v2/dfiq/from_yaml` | POST | Create a new DFIQ object from YAML |
| `/api/v2/dfiq/{id}` | GET | Get details about a DFIQ object |
| `/api/v2/dfiq/{id}` | PATCH | Update a DFIQ object |
| `/api/v2/dfiq/{id}` | DELETE | Delete a DFIQ object |
| `/api/v2/dfiq/validate` | POST | Validate DFIQ YAML without creating an object |
| `/api/v2/dfiq/search` | POST | Search for DFIQ objects |
| `/api/v2/dfiq/from_archive` | POST | Import DFIQ objects from a ZIP archive |
| `/api/v2/dfiq/to_archive` | POST | Export DFIQ objects to a ZIP archive |
| `/api/v2/dfiq/config` | GET | Get DFIQ configuration (step and stage types) |

Sources: [core/web/apiv2/dfiq.py:74-422](core/web/apiv2/dfiq.py:74-422)

### Archive Import/Export

DFIQ provides functionality to import and export collections of DFIQ objects as ZIP archives. This facilitates sharing and backup of DFIQ knowledge.

```mermaid
flowchart TD
    subgraph "Export DFIQ Archive"
        SearchDFIQ["Search for DFIQ Objects"] --> SeparateObjects["Separate Public/Internal Objects"]
        SeparateObjects --> CreateStructure["Create Directory Structure"]
        CreateStructure --> WriteYAML["Write YAML Files"]
        WriteYAML --> CreateZIP["Create ZIP Archive"]
        CreateZIP --> SendFile["Send File Response"]
    end
    
    subgraph "Import DFIQ Archive"
        ReceiveZIP["Receive ZIP Archive"] --> ExtractZIP["Extract ZIP Contents"]
        ExtractZIP --> ProcessYAML["Process YAML Files"]
        ProcessYAML --> CreateDFIQ["Create DFIQ Objects"]
        CreateDFIQ --> SetACLs["Set Access Control"]
        CreateDFIQ --> ExtractIndicators["Extract Indicators"]
    end
```

Sources: [core/web/apiv2/dfiq.py:98-114](core/web/apiv2/dfiq.py:98-114), [core/web/apiv2/dfiq.py:169-242](core/web/apiv2/dfiq.py:169-242)

## DFIQ Automation

### DFIQ Feed

YETI includes a feed task to automatically import DFIQ objects from external sources. This task fetches DFIQ data from a GitHub repository and imports it into the system.

```mermaid
flowchart TD
    DFIQFeed["DFIQFeed"] -->|"scheduled"| FetchArchive["Fetch GitHub Archive"]
    FetchArchive --> ExtractArchive["Extract Archive"]
    ExtractArchive --> ReadDataDirectory["Read DFIQ Data Directory"]
    ReadDataDirectory --> ImportDFIQ["Import DFIQ Objects"]
    
    DFIQFeed -->|"if configured"| ProcessExtraDirs["Process Extra Directories"]
    ProcessExtraDirs --> ReadExtraData["Read Extra DFIQ Data"]
    ReadExtraData --> ImportDFIQ
```

Sources: [plugins/feeds/public/dfiq.py:13-47](plugins/feeds/public/dfiq.py:13-47)

## Auditing and Timeline

DFIQ operations are audited, and changes to DFIQ objects are recorded in the timeline system. This provides traceability for all DFIQ-related actions.

```mermaid
flowchart TD
    Action["DFIQ Action"] -->|"Create/Update/Delete"| LogTimeline["Log Timeline Entry"]
    LogTimeline --> TimelineDB["Timeline Collection"]
    
    ViewDFIQ["View DFIQ Object"] -->|"GET /api/v2/audit/timeline/dfiq/{id}"| FetchTimeline["Fetch Timeline"]
    FetchTimeline --> DisplayChanges["Display Changes"]
```

Sources: [core/schemas/audit.py:63-90](core/schemas/audit.py:63-90), [tests/apiv2/timeline.py:315-405](tests/apiv2/timeline.py:315-405)

## Conclusion

The DFIQ system provides a structured approach to organizing digital forensics knowledge within YETI. By modeling forensic scenarios, facets, and questions, it enables analysts to systematically document and share investigation methodologies. The integration with indicators allows for direct connection between forensic questions and the technical artifacts or queries needed to answer them.

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/events/__init__.py](core/events/__init__.py)
- [core/events/producer.py](core/events/producer.py)
- [core/logger.py](core/logger.py)
- [core/schemas/user.py](core/schemas/user.py)
- [core/web/apiv2/auth.py](core/web/apiv2/auth.py)
- [core/web/apiv2/bloom.py](core/web/apiv2/bloom.py)
- [core/web/apiv2/system.py](core/web/apiv2/system.py)
- [core/web/apiv2/users.py](core/web/apiv2/users.py)
- [core/web/webapp.py](core/web/webapp.py)
- [tests/apiv2/auth.py](tests/apiv2/auth.py)
- [tests/apiv2/bloom.py](tests/apiv2/bloom.py)
- [tests/apiv2/graph.py](tests/apiv2/graph.py)
- [tests/apiv2/system.py](tests/apiv2/system.py)
- [tests/apiv2/tags.py](tests/apiv2/tags.py)
- [tests/apiv2/tasks.py](tests/apiv2/tasks.py)
- [tests/apiv2/templates.py](tests/apiv2/templates.py)
- [tests/apiv2/users.py](tests/apiv2/users.py)
- [tests/core_tests/events.py](tests/core_tests/events.py)
- [tests/schemas/user.py](tests/schemas/user.py)
- [yeti.conf.sample](yeti.conf.sample)
- [yetictl/cli.py](yetictl/cli.py)

</details>



This document provides a comprehensive reference for the YETI Platform's REST API. The API enables programmatic access to YETI's threat intelligence data and functionality, allowing integration with other security tools and automation of threat intelligence workflows.

## API Structure and Base URL

All API endpoints are accessible under the base path `/api/v2`. The API is organized into logical modules that correspond to YETI's core data types and functionalities.

```mermaid
graph TD
    Client["Client"] -->|"HTTP Requests"| API["YETI API (/api/v2)"]
    
    API --> Auth["/auth"]
    API --> Audit["/audit"]
    API --> Observables["/observables"]
    API --> Entities["/entities"]
    API --> Indicators["/indicators"]
    API --> Tags["/tags"]
    API --> DFIQ["/dfiq"]
    API --> Tasks["/tasks"]
    API --> Graph["/graph"]
    API --> Bloom["/bloom"]
    API --> Templates["/templates"]
    API --> Users["/users"]
    API --> Groups["/groups"]
    API --> RBAC["/rbac"]
    API --> System["/system"]
    API --> Import["/import_data"]
    
    subgraph "Authentication Required"
        Observables
        Entities
        Indicators
        Tags
        DFIQ
        Tasks
        Graph
        Bloom
        Templates
        Users
        Groups
        RBAC
        Import
    end
```

Sources: [core/web/webapp.py:10-27](), [core/web/webapp.py:39-134]()

## Authentication Methods

YETI provides multiple authentication mechanisms to support different use cases:

```mermaid
graph TD
    Client["Client"] --> Login["Authentication"]
    Login -->|"Username/Password"| LocalAuth["/api/v2/auth/token"]
    Login -->|"OpenID Connect"| OIDCAuth["/api/v2/auth/oidc-login"]
    Login -->|"API Key"| APIKeyAuth["/api/v2/auth/api-token"]
    
    LocalAuth --> Token["JWT Token"]
    OIDCAuth --> Token
    APIKeyAuth --> Token
    
    Token --> AuthRequest["Authenticated Request"]
    AuthRequest -->|"Authorization: Bearer TOKEN"| API["YETI API"]
    AuthRequest -->|"Cookie: yeti_session=TOKEN"| API
```

### Local Authentication

Local authentication uses username and password stored in the YETI database.

```
POST /api/v2/auth/token
```
Request body:
```json
{
  "username": "your_username",
  "password": "your_password"
}
```
Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

The endpoint also sets a `yeti_session` cookie with the token value for browser-based authentication.

### OIDC Authentication

When configured, YETI supports OpenID Connect for authentication, allowing integration with external identity providers.

```
GET /api/v2/auth/oidc-login
```
This endpoint redirects to the configured identity provider for authentication.

```
POST /api/v2/auth/oidc-callback-token
```
Used for programmatic OIDC authentication, where you provide the ID token obtained from the identity provider.

### API Key Authentication

For automation and integration with other tools, YETI supports API key authentication.

```
POST /api/v2/auth/api-token
```
Headers:
```
x-yeti-apikey: YOUR_API_KEY
```
Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

Sources: [core/web/apiv2/auth.py:47-63](), [core/web/apiv2/auth.py:238-268](), [core/web/apiv2/auth.py:271-316](), [core/schemas/user.py:81-98]()

## Using Authentication Tokens

Once you have obtained a token, you can use it in subsequent requests in either of the following ways:

1. **Authorization Header**:
   ```
   Authorization: Bearer YOUR_JWT_TOKEN
   ```

2. **Cookie** (Browser Sessions):
   ```
   Cookie: yeti_session=YOUR_JWT_TOKEN
   ```

All API endpoints except for `/api/v2/auth` and `/api/v2/system/config` require authentication.

Sources: [core/web/webapp.py:43-134](), [core/web/apiv2/auth.py:71-101]()

## Role-Based Access Control

YETI implements role-based access control (RBAC) to manage permissions. The system can be configured to enable or disable RBAC through the configuration file.

```mermaid
graph TD
    User["User"] -->|"has"| GlobalRole["Global Role"]
    User -->|"belongs to"| Group["Group"]
    Group -->|"has permissions on"| Objects["YETI Objects"]
    
    subgraph "Role Types"
        Reader["Reader (Read-only)"]
        Writer["Writer (Create/Edit)"]
        Owner["Owner (Full Control)"]
        Admin["Admin (System Admin)"]
    end
```

When RBAC is enabled, permissions are checked at the API level, with endpoints requiring specific user roles to access resources.

Sources: [core/web/apiv2/auth.py:114-130](), [core/schemas/user.py:122-144](), [yeti.conf.sample:46-61]()

## API Endpoints Overview

### Observables API

Endpoints for managing observables (atomic threat intelligence data like IPs, domains, hashes).

```
/api/v2/observables
```

### Entities API

Endpoints for managing entities (higher-level threat intelligence concepts like threat actors, malware).

```
/api/v2/entities
```

### Indicators API

Endpoints for managing indicators (patterns that identify potential threats, like YARA rules, regex).

```
/api/v2/indicators
```

### Graph API

The Graph API allows you to query and manipulate the relationships between objects in YETI.

```
/api/v2/graph
```

Key endpoints include:

- `/api/v2/graph/search` - Search for neighbors in the graph
- `/api/v2/graph/add` - Add a relationship between objects
- `/api/v2/graph/match` - Match observables against the database

Example for graph search:

```json
{
  "source": "observable--c34a5684a8cc40259cc0d8da61b13db7",
  "hops": 2,
  "graph": "links",
  "direction": "any",
  "include_original": true
}
```

Sources: [tests/apiv2/graph.py:44-84](), [tests/apiv2/graph.py:199-242](), [tests/apiv2/graph.py:286-319]()

### DFIQ API

API for Digital Forensics Intelligence Quotient objects.

```
/api/v2/dfiq
```

### Tasks API

Endpoints for managing and executing tasks, including feeds, analytics, and exports.

```
/api/v2/tasks
```

Key endpoints include:

- `/api/v2/tasks/search` - Search for tasks
- `/api/v2/tasks/{task_name}/toggle` - Enable or disable a task
- `/api/v2/tasks/{task_name}/run` - Run a task, optionally with parameters

Example for running a task with parameters:

```json
{
  "params": {
    "value": "test"
  }
}
```

Sources: [tests/apiv2/tasks.py:45-83](), [tests/apiv2/tasks.py:110-125]()

### Templates API

API for managing and rendering templates for reports and exports.

```
/api/v2/templates
```

Key endpoints include:

- `/api/v2/templates/search` - Search for templates
- `/api/v2/templates/render` - Render a template with specified data

Sources: [tests/apiv2/templates.py:50-55](), [tests/apiv2/templates.py:75-112]()

### Users API

API for user management (admin functionality).

```
/api/v2/users
```

Key endpoints include:

- `/api/v2/users/search` - Search for users
- `/api/v2/users/toggle` - Enable/disable a user or toggle admin status
- `/api/v2/users/new-api-key` - Generate a new API key for a user
- `/api/v2/users/reset-password` - Reset a user's password

Sources: [core/web/apiv2/users.py:110-295](), [tests/apiv2/users.py:42-56](), [tests/apiv2/users.py:78-101]()

### System API

API for system-level configuration and status.

```
/api/v2/system
```

Key endpoints include:

- `/api/v2/system/config` - Get system configuration
- `/api/v2/system/workers` - Get worker status

Sources: [core/web/apiv2/system.py:36-95](), [tests/apiv2/system.py:19-25]()

### Bloom API

API for checking observables against bloom filters.

```
/api/v2/bloom
```

Key endpoints include:

- `/api/v2/bloom/search` - Check values against bloom filters
- `/api/v2/bloom/search/raw` - Check raw data against bloom filters

Sources: [core/web/apiv2/bloom.py:34-88](), [tests/apiv2/bloom.py:37-77]()

## Common Request/Response Patterns

### Pagination

Most list/search endpoints support pagination with the following parameters:

```json
{
  "page": 0,  // Zero-based page number 
  "count": 50 // Number of items per page
}
```

Sources: [tests/apiv2/templates.py:57-74](), [tests/apiv2/users.py:55-76]()

### Filtering

Most search endpoints support filtering with field-specific parameters:

```json
{
  "name": "search_term",
  "page": 0,
  "count": 50
}
```

More complex filtering is available in graph queries:

```json
{
  "filter": [
    {"key": "value", "value": "test", "operator": "=~"}
  ]
}
```

Sources: [tests/apiv2/graph.py:244-263](), [tests/apiv2/graph.py:265-283]()

### Error Handling

Error responses follow a standard format:

```json
{
  "detail": "Error message"
}
```

Common HTTP status codes:

- `200 OK`: Request successful
- `400 Bad Request`: Invalid request parameters
- `401 Unauthorized`: Authentication required or failed
- `403 Forbidden`: Insufficient permissions
- `404 Not Found`: Resource not found
- `422 Unprocessable Entity`: Validation error

Sources: [core/web/apiv2/auth.py:76-94](), [core/web/apiv2/users.py:116-122](), [tests/apiv2/graph.py:83-121]()

## Audit Logging

YETI implements comprehensive audit logging of API activity. All API requests (except sensitive endpoints) are logged, including:

- Path and method
- Username making the request
- Client IP address
- Status code
- Request body (with sensitive data redacted)

These logs are stored both in the configured log file and in the ArangoDB database for later analysis.

```mermaid
graph LR
    APIRequest["API Request"] -->|"Middleware"| LogHandler["Log Handler"]
    LogHandler -->|"Console Output"| Console["Console"]
    LogHandler -->|"JSON Format"| File["Audit Log File"]
    LogHandler -->|"Store in DB"| ArangoDB["ArangoDB (AuditLog)"]
```

Sources: [core/web/webapp.py:138-196](), [core/logger.py:17-176](), [yeti.conf.sample:9-11]()

## Command-Line API Access

In addition to the HTTP API, YETI provides a command-line interface (`yetictl`) that can perform certain API operations directly:

- User management
- Task execution
- Database migrations

Example of creating a user via CLI:

```bash
yetictl create_user username password --admin
```

Sources: [yetictl/cli.py:26-44](), [yetictl/cli.py:118-144]()

## Configuration

API behavior can be customized through the YETI configuration file, including:

- Authentication methods (local/OIDC)
- Secret key for JWT signing
- Token expiration times
- RBAC settings
- Audit logging configuration

Sources: [core/web/apiv2/auth.py:22-34](), [yeti.conf.sample:19-62]()

---

# Page: Observables API

# Observables API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/schemas/tag.py](core/schemas/tag.py)
- [core/web/apiv2/entities.py](core/web/apiv2/entities.py)
- [core/web/apiv2/indicators.py](core/web/apiv2/indicators.py)
- [core/web/apiv2/observables.py](core/web/apiv2/observables.py)
- [tests/apiv2/entities.py](tests/apiv2/entities.py)
- [tests/apiv2/indicators.py](tests/apiv2/indicators.py)
- [tests/apiv2/observables.py](tests/apiv2/observables.py)

</details>



The Observables API provides endpoints for managing observables within the YETI (Your Everyday Threat Intelligence) platform. Observables represent atomic pieces of data that might indicate malicious activity, such as IP addresses, domains, URLs, file hashes, and more. This document covers the API endpoints for creating, retrieving, updating, searching, and deleting observables, as well as managing their tags and context.

For information about observable data types and their properties, see [Observables](#2.1).

## API Overview

```mermaid
flowchart TD
    Client["Client/API Consumer"]
    Client -->|"POST /"| Create["Create Observable"]
    Client -->|"POST /extended"| CreateExt["Create Extended Observable"]
    Client -->|"PATCH /{id}"| Update["Update Observable"]
    Client -->|"DELETE /{id}"| Delete["Delete Observable"]
    Client -->|"GET /{id}"| GetDetails["Get Observable Details"]
    Client -->|"GET /?value=x&type=y"| GetByValue["Get Observable by Value"]
    
    Client -->|"POST /bulk"| BulkAdd["Bulk Add Observables"]
    Client -->|"POST /import/text"| ImportText["Import from Text"]
    Client -->|"POST /import/url"| ImportURL["Import from URL"]
    Client -->|"POST /import/file"| ImportFile["Import from File"]
    
    Client -->|"POST /search"| Search["Search Observables"]
    Client -->|"POST /tag"| Tag["Tag Observables"]
    
    Client -->|"POST /{id}/context"| AddContext["Add Context"]
    Client -->|"PUT /{id}/context"| ReplaceContext["Replace Context"]
    Client -->|"POST /{id}/context/delete"| DeleteContext["Delete Context"]
    
    AddContext --> ObservableDB["Observable Database"]
    ReplaceContext --> ObservableDB
    DeleteContext --> ObservableDB
    Create --> ObservableDB
    CreateExt --> ObservableDB
    Update --> ObservableDB
    Delete --> ObservableDB
    GetDetails --> ObservableDB
    GetByValue --> ObservableDB
    BulkAdd --> ObservableDB
    ImportText --> ObservableDB
    ImportURL --> ObservableDB
    ImportFile --> ObservableDB
    Search --> ObservableDB
    Tag --> ObservableDB
```

Sources: [core/web/apiv2/observables.py:114-429]()

## Data Model

The Observables API deals with objects of type `Observable` and its subtypes.

```mermaid
classDiagram
    class Observable {
        +value: str
        +type: ObservableType
        +tags: list
        +context: list
    }
    
    Observable <|-- IPv4
    Observable <|-- Hostname
    Observable <|-- URL
    Observable <|-- File
    Observable <|-- Hash
    Observable <|-- MD5
    Observable <|-- SHA1
    Observable <|-- SHA256
    
    class File {
        +name: str
        +size: int
        +md5: str
        +sha1: str
        +sha256: str
        +mime_type: str
    }
    
    class TagRequestMixin {
        +tags: list[str]
        +validate_tags()
    }
    
    TagRequestMixin <|-- NewObservableRequest
    TagRequestMixin <|-- NewExtendedObservableRequest
    TagRequestMixin <|-- ImportTextRequest
    TagRequestMixin <|-- ImportUrlRequest
    
    class NewObservableRequest {
        +value: str
        +type: ObservableType
    }
    
    class NewExtendedObservableRequest {
        +observable: ObservableTypes
    }
    
    class ObservableSearchRequest {
        +query: dict
        +type: ObservableType
        +sorting: list
        +count: int
        +page: int
    }
    
    class ObservableTagRequest {
        +ids: list[str]
        +tags: list[str]
        +strict: bool
    }
```

Sources: [core/web/apiv2/observables.py:18-111](), [core/schemas/tag.py:11-21]()

## Authentication and Permissions

The Observables API requires proper authentication using JWT tokens. API endpoints are protected by RBAC (Role-Based Access Control) decorators:

- `@global_permission`: Requires global permissions (e.g., for creating new observables)
- `@permission_on_target`: Requires permissions on a specific observable
- `@permission_on_ids`: Requires permissions on multiple observables

For more details on authentication and authorization, see [Authentication and Authorization](#3.6).

Sources: [core/web/apiv2/observables.py:117-130](), [core/web/apiv2/observables.py:172-184](), [core/web/apiv2/observables.py:253-263]()

## API Endpoints

### Create Observable

Creates a new observable in the database.

- **Endpoint**: `POST /api/v2/observables/`
- **Permissions**: Requires WRITE permission
- **Request Body**:
  ```json
  {
    "value": "example.com",
    "type": "hostname",
    "tags": ["malicious", "example"]
  }
  ```
- **Response**: Returns the created Observable object
- **Error Codes**:
  - 400: Observable already exists or failed to add observable
  - 422: Invalid request (e.g., tags validation failed)

Sources: [core/web/apiv2/observables.py:117-140](), [tests/apiv2/observables.py:240-260]()

### Create Extended Observable

Creates a new observable with extended properties.

- **Endpoint**: `POST /api/v2/observables/extended`
- **Permissions**: Requires WRITE permission
- **Request Body**:
  ```json
  {
    "observable": {
      "value": "test_file",
      "type": "file",
      "name": "example.exe",
      "size": 1024,
      "md5": "d41d8cd98f00b204e9800998ecf8427e",
      "sha1": "da39a3ee5e6b4b0d3255bfef95601890afd80709",
      "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
      "mime_type": "application/x-dosexec"
    },
    "tags": ["malware", "sample"]
  }
  ```
- **Response**: Returns the created Observable object with extended properties
- **Error Codes**:
  - 400: Observable already exists or failed to add observable

Sources: [core/web/apiv2/observables.py:143-169](), [tests/apiv2/observables.py:312-344]()

### Update Observable

Modifies an observable in the database.

- **Endpoint**: `PATCH /api/v2/observables/{id}`
- **Permissions**: Requires WRITE permission on the specific observable
- **Request Body**:
  ```json
  {
    "observable": {
      "value": "updated-example.com",
      "type": "hostname"
    }
  }
  ```
- **Response**: Returns the updated Observable object
- **Error Codes**:
  - 404: Observable not found
  - 400: Observable type mismatch

Sources: [core/web/apiv2/observables.py:172-190](), [tests/apiv2/observables.py:119-130]()

### Bulk Add Observables

Bulk-creates new observables in the database.

- **Endpoint**: `POST /api/v2/observables/bulk`
- **Permissions**: Requires WRITE permission
- **Request Body**:
  ```json
  {
    "observables": [
      {"value": "example1.com", "type": "hostname", "tags": ["tag1"]},
      {"value": "example2.com", "type": "hostname", "tags": ["tag2"]}
    ]
  }
  ```
- **Response**: Returns a list of successfully added observables and failed values
- **Error Codes**:
  - 400: Failed to add any observables

Sources: [core/web/apiv2/observables.py:193-218](), [tests/apiv2/observables.py:346-370]()

### Get Observable by Value

Gets an observable by its value.

- **Endpoint**: `GET /api/v2/observables/?value=<value>&type=<type>`
- **Permissions**: Requires READ permission
- **Query Parameters**:
  - `value`: The value of the observable to retrieve
  - `type` (optional): The type of the observable to retrieve
- **Response**: Returns the Observable object
- **Error Codes**:
  - 404: Observable not found
  - 403: Insufficient permissions

Sources: [core/web/apiv2/observables.py:221-250](), [tests/apiv2/observables.py:44-54]()

### Get Observable Details

Returns details about an observable.

- **Endpoint**: `GET /api/v2/observables/{id}`
- **Permissions**: Requires READ permission on the specific observable
- **Response**: Returns the Observable object with tags and ACLs
- **Error Codes**:
  - 404: Observable not found

Sources: [core/web/apiv2/observables.py:253-263](), [tests/apiv2/observables.py:56-81]()

### Search Observables

Searches for observables based on various criteria.

- **Endpoint**: `POST /api/v2/observables/search`
- **Request Body**:
  ```json
  {
    "query": {
      "value": "example",
      "tags": ["malicious"]
    },
    "type": "hostname",
    "sorting": [["created", true]],
    "count": 50,
    "page": 0
  }
  ```
- **Response**: Returns a list of matching observables and total count
- **Additional Features**:
  - Filter by tags
  - Filter by context fields
  - Pagination support
  - Sorting options

Sources: [core/web/apiv2/observables.py:294-308](), [tests/apiv2/observables.py:132-238]()

### Tag Observables

Tags a set of observables.

- **Endpoint**: `POST /api/v2/observables/tag`
- **Permissions**: Requires WRITE permission on the specific observables
- **Request Body**:
  ```json
  {
    "ids": ["observable_id_1", "observable_id_2"],
    "tags": ["tag1", "tag2"],
    "strict": false
  }
  ```
- **Response**: Returns the number of tagged observables and their tags
- **Features**:
  - `strict` mode: If true, clears existing tags before applying new ones

Sources: [core/web/apiv2/observables.py:392-417](), [tests/apiv2/observables.py:456-515]()

### Context Management

The API provides three endpoints for managing context information:

- **Add Context** (`POST /api/v2/observables/{id}/context`): Adds context to an observable
- **Replace Context** (`PUT /api/v2/observables/{id}/context`): Replaces context in an observable
- **Delete Context** (`POST /api/v2/observables/{id}/context/delete`): Removes context from an observable

Context information is structured as a source-value pair and can be used to store additional information about observables.

Sources: [core/web/apiv2/observables.py:266-290](), [tests/apiv2/observables.py:539-582]()

### Import Observables

The API provides several endpoints for importing observables:

- **Import from Text** (`POST /api/v2/observables/import/text`): Imports observables from text
- **Import from URL** (`POST /api/v2/observables/import/url`): Imports observables from a URL
- **Import from File** (`POST /api/v2/observables/import/file`): Imports observables from a file upload

These endpoints automatically attempt to identify the types of observables based on their values.

Sources: [core/web/apiv2/observables.py:325-389](), [tests/apiv2/observables.py:408-454]()

## Observable Search Capabilities

The search functionality is one of the most powerful features of the Observables API, allowing you to find observables based on various criteria.

```mermaid
flowchart TD
    Client["Client Application"]
    Client -->|"POST /api/v2/observables/search"| SearchEndpoint["Search Endpoint"]
    SearchEndpoint -->|"Filter"| ObservableCollection["Observable Collection"]
    
    subgraph "Search Request Structure"
        Query["Query Parameters"]
        Type["Observable Type Filter"]
        Sorting["Sorting Options"]
        Pagination["Pagination Controls"]
    end
    
    subgraph "Query Filters"
        ValueFilter["Value Filter"]
        TagsFilter["Tags Filter"]
        ContextFilter["Context Field Filters"]
        DateFilter["Date Filters"]
    end
    
    Query --> ValueFilter
    Query --> TagsFilter
    Query --> ContextFilter
    Query --> DateFilter
```

Sources: [core/web/apiv2/observables.py:294-308](), [tests/apiv2/observables.py:132-173](), [tests/apiv2/observables.py:174-238]()

## Comparison with Other APIs

The Observables API follows a similar pattern to other YETI APIs such as the Indicators API and Entities API, with consistent approaches to:

1. Create/read/update/delete operations
2. Search functionality
3. Context management
4. Tagging

The key differences are in the specific data models and fields that each API handles. While the Observables API deals with atomic pieces of observable data like IP addresses and domains, the Entities API handles higher-level concepts like threat actors and campaigns, and the Indicators API manages detection patterns like YARA rules and regular expressions.

```mermaid
classDiagram
    class BaseAPI {
        +create()
        +get()
        +update()
        +delete()
        +search()
        +add_context()
        +replace_context()
        +delete_context()
        +tag()
    }
    
    BaseAPI <|-- ObservablesAPI
    BaseAPI <|-- EntitiesAPI
    BaseAPI <|-- IndicatorsAPI
    
    class ObservablesAPI {
        +import_from_text()
        +import_from_url()
        +import_from_file()
        +bulk_add()
    }
    
    class EntitiesAPI {
        -entity specific methods
    }
    
    class IndicatorsAPI {
        +generate_yara_bundle()
    }
```

Sources: [core/web/apiv2/observables.py](), [core/web/apiv2/entities.py](), [core/web/apiv2/indicators.py]()

## Error Handling

The Observables API uses HTTP status codes to indicate the status of requests:

- 200: Success
- 400: Bad request (e.g., invalid observable value, observable already exists)
- 404: Resource not found
- 422: Validation error (e.g., invalid tag format)
- 403: Forbidden (insufficient permissions)

When an error occurs, the API returns a JSON object with a `detail` field containing an error message.

Sources: [core/web/apiv2/observables.py:124-129](), [core/web/apiv2/observables.py:137-139](), [core/web/apiv2/observables.py:214-216]()

## Request and Response Examples

### Example: Creating an Observable

**Request:**
```http
POST /api/v2/observables/
Content-Type: application/json

{
  "value": "example.com",
  "type": "hostname",
  "tags": ["malicious", "phishing"]
}
```

**Response:**
```json
{
  "id": "12345",
  "value": "example.com",
  "type": "hostname",
  "tags": [
    {
      "name": "malicious",
      "fresh": true
    },
    {
      "name": "phishing",
      "fresh": true
    }
  ],
  "context": [],
  "created": "2023-04-01T12:00:00Z",
  "modified": "2023-04-01T12:00:00Z"
}
```

### Example: Searching for Observables

**Request:**
```http
POST /api/v2/observables/search
Content-Type: application/json

{
  "query": {
    "value": "example",
    "tags": ["malicious"]
  },
  "type": "hostname",
  "count": 10,
  "page": 0
}
```

**Response:**
```json
{
  "observables": [
    {
      "id": "12345",
      "value": "example.com",
      "type": "hostname",
      "tags": [
        {
          "name": "malicious",
          "fresh": true
        }
      ],
      "context": [],
      "created": "2023-04-01T12:00:00Z",
      "modified": "2023-04-01T12:00:00Z"
    }
  ],
  "total": 1
}
```

Sources: [core/web/apiv2/observables.py:294-308](), [tests/apiv2/observables.py:132-238]()

---

# Page: Indicators API

# Indicators API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/errors.py](core/errors.py)
- [core/schemas/indicator.py](core/schemas/indicator.py)
- [core/schemas/indicators/yara.py](core/schemas/indicators/yara.py)
- [core/schemas/tag.py](core/schemas/tag.py)
- [core/web/apiv2/entities.py](core/web/apiv2/entities.py)
- [core/web/apiv2/indicators.py](core/web/apiv2/indicators.py)
- [core/web/apiv2/observables.py](core/web/apiv2/observables.py)
- [plugins/feeds/public/artifacts.py](plugins/feeds/public/artifacts.py)
- [plugins/feeds/public/elastic.py](plugins/feeds/public/elastic.py)
- [plugins/feeds/public/signaturebase.py](plugins/feeds/public/signaturebase.py)
- [plugins/feeds/public/yaraforge.py](plugins/feeds/public/yaraforge.py)
- [pyproject.toml](pyproject.toml)
- [tests/apiv2/entities.py](tests/apiv2/entities.py)
- [tests/apiv2/indicators.py](tests/apiv2/indicators.py)
- [tests/apiv2/observables.py](tests/apiv2/observables.py)
- [tests/feeds.py](tests/feeds.py)
- [tests/schemas/indicator.py](tests/schemas/indicator.py)
- [tests/schemas/yararule.py](tests/schemas/yararule.py)

</details>



## Introduction

The Indicators API is a core component of the YETI (Your Everyday Threat Intelligence) platform that provides endpoints for managing threat indicators. Indicators are patterns or rules that detect threats, including YARA rules, regular expressions, queries, and forensic artifacts. For information about how indicators relate to observables in YETI, see the [Observables API](#3.1).

## Indicator Types and Data Model

Indicators in YETI follow a hierarchical data model with specialized types for different detection mechanisms.

```mermaid
classDiagram
    YetiModel <|-- Indicator
    Indicator <|-- Yara
    Indicator <|-- Regex
    Indicator <|-- Query
    Indicator <|-- ForensicArtifact
    
    class YetiModel {
        +id: string
        +created: datetime
        +modified: datetime
        +context: list[dict]
        +tags: list[string]
    }
    
    class Indicator {
        +name: string
        +description: string
        +pattern: string
        +location: string
        +diamond: DiamondModel
        +kill_chain_phases: list[string]
        +relevant_tags: list[string]
        +valid_from: datetime
        +valid_until: datetime
        +match(value): Result
    }
    
    class DiamondModel {
        +adversary
        +capability
        +infrastructure
        +victim
    }
    
    class Yara {
        +dependencies: list[string]
        +private: bool
        +match(value): YaraMatch
        +rule_with_dependencies(): string
        +apply_overlays_plyara(overlays: set[string])
        +generate_yara_bundle(rules: list[Yara]): string
    }
    
    class Regex {
        +_compiled_pattern: Pattern
        +match(value): RegexMatch
    }
    
    class Query {
        +query_type: string
        +target_systems: list[string]
        +match(value): QueryMatch
    }
    
    class ForensicArtifact {
        +dfiq_id: string
        +supported_os: list[string]
        +from_yaml_string(yaml: string): list[ForensicArtifact]
        +save_indicators(create_links: bool): list[Indicator]
        +match(value): ArtifactMatch
    }
    
    Indicator -- DiamondModel
```

Sources: [core/schemas/indicator.py:38-95](), [core/schemas/indicators/yara.py:118-344]()

### Indicator Types

YETI supports the following types of indicators:

| Type | Description | Usage |
|------|-------------|-------|
| YARA Rules | Complex pattern matching rules with string detection capabilities | Primarily used for malware detection in files and memory |
| Regular Expressions (Regex) | Pattern matching expressions | Used for detecting simple patterns like IP addresses, email formats, etc. |
| Queries | Structured query statements | Used for detecting threats in structured data sources |
| Forensic Artifacts | Descriptions of artifacts of interest in forensic investigations | Used to identify locations of potential evidence |

All indicators use the Diamond Model classification system to categorize their focus area:

- **Adversary**: Related to threat actors
- **Capability**: Related to tools or techniques
- **Infrastructure**: Related to platforms used for attacks
- **Victim**: Related to targeted entities

## API Endpoints

The Indicators API provides RESTful endpoints for managing indicators:

```mermaid
flowchart TD
    Client["Client"] --> |"HTTP Requests"| API["YETI API"]
    API --> |"Authentication"| Auth["Authentication System"]
    API --> |"Query/Update"| DB["ArangoDB Database"]
    
    API --> IndicatorsAPI["Indicators API (/api/v2/indicators)"]
    IndicatorsAPI --> BasicOperations["Basic Operations"]
    IndicatorsAPI --> AdvancedOperations["Advanced Operations"]
    IndicatorsAPI --> ContextOperations["Context Operations"]
    
    BasicOperations --> CreateIndicator["POST /"]
    BasicOperations --> UpdateIndicator["PATCH /{id}"]
    BasicOperations --> GetByName["GET /?name={name}"]
    BasicOperations --> GetById["GET /{id}"]
    BasicOperations --> DeleteIndicator["DELETE /{id}"]
    
    AdvancedOperations --> SearchIndicators["POST /search"]
    AdvancedOperations --> TagIndicators["POST /tag"]
    AdvancedOperations --> YaraBundle["POST /yara/bundle"]
    
    ContextOperations --> AddContext["POST /{id}/context"]
    ContextOperations --> ReplaceContext["PUT /{id}/context"]
    ContextOperations --> DeleteContext["POST /{id}/context/delete"]
```

Sources: [core/web/apiv2/indicators.py:93-301]()

## Basic CRUD Operations

### Create Indicator (POST /api/v2/indicators/)

Creates a new indicator in the database. The name of the indicator is extracted from the pattern for certain types (e.g., YARA rules).

**Request Body:**
```json
{
  "indicator": {
    "type": "yara",
    "pattern": "rule test { strings: $a = \"test\" condition: $a }",
    "location": "filesystem", 
    "diamond": "capability"
  }
}
```

Sources: [core/web/apiv2/indicators.py:96-109]()

### Update Indicator (PATCH /api/v2/indicators/{id})

Modifies an existing indicator in the database. For forensic artifacts, the pattern field is processed to regenerate the indicator.

Sources: [core/web/apiv2/indicators.py:112-135]()

### Get Indicator (GET /api/v2/indicators/)

Gets an indicator by name, with optional type filter.

**Query Parameters:**
- `name`: The name of the indicator
- `type`: (Optional) The type of the indicator

Sources: [core/web/apiv2/indicators.py:165-195]()

### Get Indicator by ID (GET /api/v2/indicators/{id})

Gets indicator details by its unique ID. The response includes tags and ACLs.

Sources: [core/web/apiv2/indicators.py:198-207]()

### Delete Indicator (DELETE /api/v2/indicators/{id})

Removes an indicator from the database. Requires DELETE permission.

Sources: [core/web/apiv2/indicators.py:210-218]()

## Advanced Operations

### Search Indicators (POST /api/v2/indicators/search)

Searches for indicators based on various criteria, with support for pagination.

**Request Body:**
```json
{
  "query": {
    "tags": ["malware"],
    "location": "filesystem"
  },
  "type": "yara",
  "sorting": [["created", true]],
  "count": 50,
  "page": 0
}
```

**Response:**
```json
{
  "indicators": [
    {
      "id": "indicators/1234",
      "name": "test_rule",
      "type": "yara",
      "pattern": "rule test_rule { strings: $a = \"test\" condition: $a }",
      "location": "filesystem",
      "diamond": "capability",
      "tags": [{"name": "malware", "fresh": true}]
    }
  ],
  "total": 1
}
```

Sources: [core/web/apiv2/indicators.py:221-237]()

### Tag Indicators (POST /api/v2/indicators/tag)

Tags a set of indicators by their IDs. The `strict` parameter determines whether existing tags are cleared.

**Request Body:**
```json
{
  "ids": ["indicators/1234", "indicators/5678"],
  "tags": ["malware", "ransomware"],
  "strict": false
}
```

Sources: [core/web/apiv2/indicators.py:240-263]()

### Generate YARA Bundle (POST /api/v2/indicators/yara/bundle)

Generates a YARA bundle from a list of YARA rules. Supports:
- Specific rules by ID
- Rules with specific tags
- Excluding rules with specific tags
- Applying overlays to modify rule metadata

**Request Body:**
```json
{
  "ids": ["indicators/1234", "indicators/5678"],
  "tags": ["malware"],
  "exclude_tags": ["deprecated"],
  "overlays": ["test_overlay"]
}
```

**Response:**
```json
{
  "bundle": "rule test { strings: $a = \"test\" condition: $a }\n\nrule test2 { strings: $b = \"test2\" condition: $b }"
}
```

Sources: [core/web/apiv2/indicators.py:266-301]()

## Context Operations

Context operations allow you to add, replace, or delete metadata associated with an indicator.

### Add Context (POST /api/v2/indicators/{id}/context)

Adds additional context to an indicator, maintaining the source of the information.

**Request Body:**
```json
{
  "source": "source_name",
  "context": {
    "key1": "value1",
    "key2": "value2"
  }
}
```

Sources: [core/web/apiv2/indicators.py:138-143]()

### Replace Context (PUT /api/v2/indicators/{id}/context)

Completely replaces all context in an indicator.

**Request Body:**
```json
{
  "context": [
    {
      "source": "source_name",
      "key1": "value1",
      "key2": "value2"
    }
  ]
}
```

Sources: [core/web/apiv2/indicators.py:146-152]()

### Delete Context (POST /api/v2/indicators/{id}/context/delete)

Removes specific context from an indicator.

**Request Body:**
```json
{
  "source": "source_name",
  "context": {
    "key1": "value1"
  }
}
```

Sources: [core/web/apiv2/indicators.py:155-162]()

## Request and Response Models

The API uses the following models for requests and responses:

```mermaid
classDiagram
    class NewIndicatorRequest {
        +indicator: IndicatorTypes
    }

    class PatchIndicatorRequest {
        +indicator: IndicatorTypes
    }

    class IndicatorSearchRequest {
        +query: dict
        +type: IndicatorType
        +sorting: list[tuple[str, bool]]
        +filter_aliases: list[tuple[str, str]]
        +count: int
        +page: int
    }

    class IndicatorSearchResponse {
        +indicators: list[IndicatorTypes]
        +total: int
    }

    class IndicatorTagRequest {
        +ids: list[str]
        +tags: list[str]
        +strict: bool
    }

    class IndicatorTagResponse {
        +tagged: int
        +tags: dict[str, dict[str, YetiTagInstance]]
    }

    class YaraBundleRequest {
        +ids: list[str]
        +tags: list[str]
        +exclude_tags: list[str]
        +overlays: set[str]
    }

    class YaraBundleResponse {
        +bundle: str
    }
```

Sources: [core/web/apiv2/indicators.py:22-89]()

## Feed Integration

YETI automatically imports indicators from various threat intelligence feeds via scheduled tasks. These tasks leverage the Indicators API to create and update indicators in the database.

| Feed | Description | Indicator Type |
|------|-------------|----------------|
| Neo23x0 Signature Base | YARA rules from Neo23x0/signature-base repository | YARA |
| ForensicArtifacts | Forensic artifact definitions from the official repository | ForensicArtifact |
| Elastic Security | Protection rules from Elastic Security | YARA |
| YaraForge | Community-contributed YARA rules | YARA |

Examples of feed implementations:

```python
# From plugins/feeds/public/signaturebase.py
with open(file, "r") as f:
    rule = f.read()
indicator.Yara.import_bulk_rules(rule, tags=["Neo23x0", "signature-base"])

# From plugins/feeds/public/artifacts.py
forensic_indicators = indicator.ForensicArtifact.from_yaml_string(
    yaml_string, update_parents=False
)
for artifact in artifacts_dict.values():
    artifact.update_parents(artifacts_dict)
    artifact.save_indicators(create_links=True)
```

Sources: [plugins/feeds/public/signaturebase.py:32-39](), [plugins/feeds/public/artifacts.py:50-58](), [plugins/feeds/public/elastic.py:38-45](), [plugins/feeds/public/yaraforge.py:34-42]()

## Usage Examples

### Creating a YARA Rule

```http
POST /api/v2/indicators/
Content-Type: application/json
Authorization: Bearer YOUR_ACCESS_TOKEN

{
  "indicator": {
    "type": "yara",
    "pattern": "rule test { strings: $a = \"test\" condition: $a }",
    "location": "filesystem",
    "diamond": "capability"
  }
}
```

### Searching for Indicators by Tag

```http
POST /api/v2/indicators/search
Content-Type: application/json
Authorization: Bearer YOUR_ACCESS_TOKEN

{
  "query": {
    "tags": ["malware"]
  },
  "type": "yara",
  "count": 10,
  "page": 0
}
```

### Generating a YARA Bundle with Overlays

```http
POST /api/v2/indicators/yara/bundle
Content-Type: application/json
Authorization: Bearer YOUR_ACCESS_TOKEN

{
  "ids": ["indicators/1234", "indicators/5678"],
  "tags": ["malware"],
  "exclude_tags": ["deprecated"],
  "overlays": ["test_overlay"]
}
```

The overlay feature allows you to apply context-based modifications to YARA rules before bundling them, enabling dynamic rule customization without altering the original rules.

---

# Page: Entities API

# Entities API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/database_arango.py](core/database_arango.py)
- [core/interfaces.py](core/interfaces.py)
- [core/schemas/entity.py](core/schemas/entity.py)
- [core/schemas/graph.py](core/schemas/graph.py)
- [core/schemas/model.py](core/schemas/model.py)
- [core/schemas/observable.py](core/schemas/observable.py)
- [core/schemas/tag.py](core/schemas/tag.py)
- [core/web/apiv2/entities.py](core/web/apiv2/entities.py)
- [core/web/apiv2/graph.py](core/web/apiv2/graph.py)
- [core/web/apiv2/indicators.py](core/web/apiv2/indicators.py)
- [core/web/apiv2/observables.py](core/web/apiv2/observables.py)
- [tests/apiv2/entities.py](tests/apiv2/entities.py)
- [tests/apiv2/indicators.py](tests/apiv2/indicators.py)
- [tests/apiv2/observables.py](tests/apiv2/observables.py)
- [tests/schemas/entity.py](tests/schemas/entity.py)
- [tests/schemas/fixture.py](tests/schemas/fixture.py)
- [tests/schemas/graph.py](tests/schemas/graph.py)
- [tests/schemas/observable.py](tests/schemas/observable.py)

</details>



This page documents the Entities API in YETI, which allows you to interact with entity objects in the platform. Entities represent real-world actors or objects in the threat intelligence ecosystem, such as threat actors, malware, or campaigns. For information about creating relationships between entities and other objects, see [Graph API](#3.4).

## Entity Data Model

The `Entity` class is the base class for all entities in YETI and is defined in the core schemas.

```mermaid
classDiagram
    YetiModel <|-- Entity
    YetiTagModel <-- Entity
    YetiAclModel <-- Entity
    YetiContextModel <-- Entity
    ArangoYetiConnector <-- Entity
    
    Entity <|-- ThreatActor
    Entity <|-- Malware
    Entity <|-- Campaign
    Entity <|-- Tool
    Entity <|-- AttackPattern
    Entity <|-- Vulnerability
    Entity <|-- Investigation
    
    class Entity {
        +name: str
        +description: str
        +created: datetime
        +modified: datetime
        +tag(tags: list[str])
        +add_context(source: str, context: dict)
        +delete_context(source: str, context: dict)
        +link_to(target, relationship_type: str, description: str)
        +save()
    }
    
    class ThreatActor {
        +aliases: list[str]
    }
    
    class Malware {
        +capabilities: list[str]
    }
    
    class Campaign {
        +objectives: list[str]
    }
```

Sources: [core/schemas/entity.py:21-83](core/schemas/entity.py:21-83)

All entity types inherit from the base `Entity` class which provides common fields and methods. The core fields of an entity include:

| Field | Type | Description |
|-------|------|-------------|
| `name` | str | The name of the entity |
| `description` | str | A description of the entity |
| `created` | datetime | When the entity was created |
| `modified` | datetime | When the entity was last modified |

Entity objects are stored in the `entities` collection in the ArangoDB database. Each entity has a unique ID and can be tagged, have context added to it, and be linked to other objects through relationships.

## Entity Types

YETI supports several types of entities, each representing different concepts in threat intelligence:

| Entity Type | Description | API Type Value |
|-------------|-------------|----------------|
| Threat Actor | A malicious actor or group | `threat-actor` |
| Malware | Malicious software | `malware` |
| Campaign | A set of related malicious activities | `campaign` |
| Tool | Software used by threat actors | `tool` |
| Attack Pattern | A specific attack technique | `attack-pattern` |
| Vulnerability | A weakness that can be exploited | `vulnerability` |
| Investigation | An investigation into incidents | `investigation` |

Sources: [core/schemas/entity.py:14-17](core/schemas/entity.py:14-17), [tests/schemas/entity.py:47-166](tests/schemas/entity.py:47-166)

## API Endpoints

The Entities API provides the following endpoints:

```mermaid
graph LR
    Client["Client"] --> |"POST"| CreateEntity["/api/v2/entities/"]
    Client --> |"GET"| GetEntityByName["/api/v2/entities/?name=..."]
    Client --> |"GET"| GetEntityById["/api/v2/entities/{id}"]
    Client --> |"PATCH"| UpdateEntity["/api/v2/entities/{id}"]
    Client --> |"DELETE"| DeleteEntity["/api/v2/entities/{id}"]
    Client --> |"POST"| SearchEntities["/api/v2/entities/search"]
    Client --> |"POST"| TagEntities["/api/v2/entities/tag"]
    
    Client --> |"POST"| AddContext["/api/v2/entities/{id}/context"]
    Client --> |"PUT"| ReplaceContext["/api/v2/entities/{id}/context"]
    Client --> |"POST"| DeleteContext["/api/v2/entities/{id}/context/delete"]
```

Sources: [core/web/apiv2/entities.py:58-216](core/web/apiv2/entities.py:58-216)

### Create Entity

```
POST /api/v2/entities/
```

Creates a new entity in the database.

Request body:
```json
{
  "entity": {
    "name": "Entity Name",
    "type": "threat-actor",
    "description": "Description of the entity"
  },
  "tags": ["tag1", "tag2"]
}
```

Sources: [core/web/apiv2/entities.py:62-71](core/web/apiv2/entities.py:62-71)

### Update Entity

```
PATCH /api/v2/entities/{id}
```

Modifies an entity in the database.

Request body:
```json
{
  "entity": {
    "name": "Updated Name",
    "type": "threat-actor",
    "description": "Updated description"
  }
}
```

Sources: [core/web/apiv2/entities.py:74-91](core/web/apiv2/entities.py:74-91)

### Get Entity by Name

```
GET /api/v2/entities/?name=EntityName&type=entity-type
```

Gets an entity by name and optionally by type.

Sources: [core/web/apiv2/entities.py:121-149](core/web/apiv2/entities.py:121-149)

### Get Entity by ID

```
GET /api/v2/entities/{id}
```

Returns details about an entity by ID.

Sources: [core/web/apiv2/entities.py:152-161](core/web/apiv2/entities.py:152-161)

### Delete Entity

```
DELETE /api/v2/entities/{id}
```

Deletes an entity.

Sources: [core/web/apiv2/entities.py:164-172](core/web/apiv2/entities.py:164-172)

### Search Entities

```
POST /api/v2/entities/search
```

Searches for entities based on various criteria.

Request body:
```json
{
  "query": {
    "name": "search term",
    "tags": ["tag1", "tag2"],
    "type": "threat-actor"
  },
  "sorting": [["created", true]],
  "count": 50,
  "page": 0
}
```

Sources: [core/web/apiv2/entities.py:175-191](core/web/apiv2/entities.py:175-191)

### Tag Entities

```
POST /api/v2/entities/tag
```

Tags one or more entities.

Request body:
```json
{
  "ids": ["entityId1", "entityId2"],
  "tags": ["tag1", "tag2"],
  "strict": false
}
```

Sources: [core/web/apiv2/entities.py:194-215](core/web/apiv2/entities.py:194-215)

### Context Management Endpoints

These endpoints allow adding, replacing, and deleting context on an entity:

- `POST /api/v2/entities/{id}/context` - Add context to an entity
- `PUT /api/v2/entities/{id}/context` - Replace context in an entity
- `POST /api/v2/entities/{id}/context/delete` - Remove context from an entity

Sources: [core/web/apiv2/entities.py:94-118](core/web/apiv2/entities.py:94-118)

## Permissions

The Entity API endpoints are secured with Role-Based Access Control (RBAC). The following permissions are used:

- **READ**: Required to view entities
- **WRITE**: Required to create or update entities
- **DELETE**: Required to delete entities

These permissions can be assigned globally or on specific entities:

- A user with global WRITE permission can create any entity
- A user with WRITE permission on a specific entity can update that entity
- A user with DELETE permission on a specific entity can delete that entity

See [Authentication and Authorization](#3.6) for more details on YETI's RBAC system.

Sources: [core/web/apiv2/entities.py:62-216](core/web/apiv2/entities.py:62-216)

## Entity Operations

### Creating Entities

Entities can be created programmatically using the Entity API:

```python
# Create a new threat actor
from core.schemas import entity

threat_actor = entity.create(
    name="APT123",
    type="threat-actor"
).save()

# Create with tags
threat_actor = entity.save(
    name="APT123",
    type="threat-actor",
    tags=["apt", "espionage"]
)
```

Sources: [core/schemas/entity.py:59-78](core/schemas/entity.py:59-78)

### Finding Entities

Entities can be searched by various properties:

```python
# Find by name and type
from core.schemas import entity
actor = entity.find(name="APT123", type="threat-actor")

# Complex filter operations
entities, total = entity.Entity.filter(
    query_args={
        "name": "APT",  # Substring match
        "tags": ["apt"],  # Has tag
        "in__aliases": ["Fancy Bear"]  # Array field contains
    }
)
```

Sources: [core/schemas/entity.py:81-82](core/schemas/entity.py:81-82), [tests/schemas/entity.py:96-139](tests/schemas/entity.py:96-139)

### Entity Relationships

Entities can be linked to other objects in YETI, creating a graph of threat intelligence:

```mermaid
graph TD
    subgraph "YETI Intelligence Graph"
        ThreatActor["ThreatActor\n(entities)"]
        Malware["Malware\n(entities)"]
        Campaign["Campaign\n(entities)"]
        
        Hostname["Hostname\n(observables)"]
        IPv4["IPv4\n(observables)"]
        File["File\n(observables)"]
        
        Yara["Yara\n(indicators)"]
        
        ThreatActor -->|"uses"| Malware
        ThreatActor -->|"runs"| Campaign
        ThreatActor -->|"controls"| Hostname
        Malware -->|"communicates with"| IPv4
        Malware -->|"drops"| File
        Campaign -->|"targets"| Hostname
        Yara -->|"detects"| Malware
    end
```

Sources: [tests/schemas/graph.py:39-145](tests/schemas/graph.py:39-145)

To create these relationships, use the `link_to` method:

```python
from core.schemas import entity, observable

# Create a threat actor and a domain
threat_actor = entity.ThreatActor(name="APT123").save()
domain = observable.Hostname(value="example.com").save()

# Create a relationship between them
relationship = threat_actor.link_to(domain, "uses", "Uses this domain for C2")
```

Sources: [core/database_arango.py:626-713](core/database_arango.py:626-713)

### Retrieving Related Objects

To find objects related to an entity, use the `neighbors` method:

```python
# Get all objects related to the threat actor
vertices, paths, total = threat_actor.neighbors()

# Filter for specific relationship types
vertices, paths, total = threat_actor.neighbors(
    link_types=["uses", "controls"],
    direction="outbound"
)

# Filter for specific target types
vertices, paths, total = threat_actor.neighbors(
    target_types=["hostname", "ipv4"]
)
```

Sources: [core/database_arango.py:787-925](core/database_arango.py:787-925)

## Examples

### Creating and Tagging an Entity

```python
from core.schemas import entity

# Create a threat actor with basic information
threat_actor = entity.ThreatActor(
    name="APT123",
    aliases=["Fancy Bear", "APT28"],
    description="A sophisticated threat actor group"
).save()

# Tag the threat actor
threat_actor.tag(["apt", "russia", "espionage"])

# Add context information
threat_actor.add_context(
    source="MITRE",
    context={
        "url": "https://attack.mitre.org/groups/G0007/",
        "external_id": "G0007"
    }
)
```

### Search Entities by Various Criteria

```python
from core.schemas import entity

# Search for entities with specific tags
entities, total = entity.Entity.filter(
    query_args={
        "tags": ["ransomware"]
    }
)

# Search for malware with a specific name pattern
malware, total = entity.Entity.filter(
    query_args={
        "type": "malware",
        "name~": "^Lock" # Regex search for names starting with "Lock"
    }
)

# Search for threat actors with aliases containing a string
actors, total = entity.Entity.filter(
    query_args={
        "type": "threat-actor"
    },
    aliases=[["aliases", "list"]] # Search in the aliases list field
)
```

Sources: [tests/apiv2/entities.py:98-196](tests/apiv2/entities.py:98-196)

### Finding Common Associated Entities

```python
from core.schemas import observable, entity

# Find all threat actors associated with both a domain and an IP
domain = observable.Hostname.find(value="example.com")
ip = observable.IPv4.find(value="1.2.3.4")

domain_actors, _, _ = domain.neighbors(target_types=["threat-actor"])
ip_actors, _, _ = ip.neighbors(target_types=["threat-actor"])

# Convert to sets of IDs for comparison
domain_actor_ids = {v.id for k, v in domain_actors.items()}
ip_actor_ids = {v.id for k, v in ip_actors.items()}

# Find common actors
common_actor_ids = domain_actor_ids.intersection(ip_actor_ids)

# Retrieve the full entity objects
common_actors = [entity.Entity.get(id) for id in common_actor_ids]
```

---

# Page: Graph API

# Graph API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/database_arango.py](core/database_arango.py)
- [core/interfaces.py](core/interfaces.py)
- [core/schemas/entity.py](core/schemas/entity.py)
- [core/schemas/graph.py](core/schemas/graph.py)
- [core/schemas/model.py](core/schemas/model.py)
- [core/schemas/observable.py](core/schemas/observable.py)
- [core/schemas/user.py](core/schemas/user.py)
- [core/web/apiv2/auth.py](core/web/apiv2/auth.py)
- [core/web/apiv2/graph.py](core/web/apiv2/graph.py)
- [core/web/apiv2/system.py](core/web/apiv2/system.py)
- [core/web/apiv2/users.py](core/web/apiv2/users.py)
- [tests/apiv2/auth.py](tests/apiv2/auth.py)
- [tests/apiv2/graph.py](tests/apiv2/graph.py)
- [tests/apiv2/system.py](tests/apiv2/system.py)
- [tests/apiv2/tags.py](tests/apiv2/tags.py)
- [tests/apiv2/tasks.py](tests/apiv2/tasks.py)
- [tests/apiv2/templates.py](tests/apiv2/templates.py)
- [tests/apiv2/users.py](tests/apiv2/users.py)
- [tests/schemas/entity.py](tests/schemas/entity.py)
- [tests/schemas/fixture.py](tests/schemas/fixture.py)
- [tests/schemas/graph.py](tests/schemas/graph.py)
- [tests/schemas/observable.py](tests/schemas/observable.py)
- [tests/schemas/user.py](tests/schemas/user.py)
- [yetictl/cli.py](yetictl/cli.py)

</details>



The Graph API provides endpoints for querying and manipulating the relationships between objects in the YETI platform. This API allows users to traverse the graph database, search for connected objects, add new relationships, modify existing ones, and analyze threat intelligence data through graph operations.

For information about the underlying graph data model, see [Graph Relationships](#2.4).

## Overview

The YETI platform stores relationships between different objects (Observables, Entities, Indicators, and DFIQ objects) in a graph database. The Graph API provides access to these relationships, allowing users to:

1. Search for neighbors of a given object
2. Create relationships between objects
3. Update relationship properties
4. Delete relationships
5. Swap relationship directions
6. Match observables against the graph

```mermaid
graph TD
    subgraph "Graph API"
        SearchEndpoint["POST /search"]
        AddEndpoint["POST /add"]
        EditEndpoint["PATCH /{relationship_id}"]
        SwapEndpoint["POST /{relationship_id}/swap"]
        DeleteEndpoint["DELETE /{relationship_id}"]
        MatchEndpoint["POST /match"]
    end

    subgraph "Graph Database"
        ThreatGraph["threat_graph (ArangoDB)"]
        RoleGraph["systemroles (ArangoDB)"]
    end

    subgraph "Objects"
        Observables["Observables"]
        Entities["Entities"]
        Indicators["Indicators"]
        DFIQ["DFIQ Objects"]
    end

    SearchEndpoint --> ThreatGraph
    AddEndpoint --> ThreatGraph
    EditEndpoint --> ThreatGraph
    SwapEndpoint --> ThreatGraph
    DeleteEndpoint --> ThreatGraph
    MatchEndpoint --> ThreatGraph

    Observables <-- "relationships" --> Entities
    Observables <-- "relationships" --> Indicators
    Entities <-- "relationships" --> Indicators
    Entities <-- "relationships" --> DFIQ
```

Sources: [core/web/apiv2/graph.py:1-229](), [core/schemas/graph.py:1-112](), [core/database_arango.py:124-146]()

## Data Models

The Graph API relies on two primary data models for representing relationships:

### Relationship

The `Relationship` class represents connections between objects in the threat intelligence graph:

```mermaid
classDiagram
    class Relationship {
        +source: str
        +target: str
        +type: str
        +count: int
        +description: str
        +created: datetime
        +modified: datetime
        +id: str
        +swap_link()
    }
```

### GraphFilter

The `GraphFilter` class represents filters applied during graph traversal:

```mermaid
classDiagram
    class GraphFilter {
        +key: str
        +value: str
        +operator: str
        +pathcompare: str
    }
```

Sources: [core/schemas/graph.py:12-111](), [core/web/apiv2/graph.py:37-87]()

## API Endpoints

The Graph API exposes the following endpoints:

### POST /search

Search for neighbors of a specific object in the graph.

**Request Parameters:**
- `source`: Object identifier in the format "type/id"
- `link_types`: Optional list of relationship types to filter by
- `target_types`: Optional list of target object types to filter by
- `hops`: Number of hops to traverse (or min_hops/max_hops for range)
- `graph`: The graph to search (e.g., "links")
- `direction`: Direction of traversal ("outbound", "inbound", or "any")
- `filter`: Optional list of filters to apply to results
- `include_original`: Whether to include the source object in results
- `count`: Number of results to return
- `page`: Pagination offset
- `sorting`: Sort order for results

**Response:**
- `vertices`: Dictionary of neighboring objects
- `paths`: List of paths between objects
- `total`: Total count of neighbors

Example:
```json
{
  "source": "hostname/123abc",
  "hops": 1,
  "graph": "links",
  "direction": "any",
  "include_original": false
}
```

Sources: [core/web/apiv2/graph.py:132-159](), [core/database_arango.py:786-925]()

### POST /add

Adds a relationship between two objects.

**Request Parameters:**
- `source`: Source object identifier (type/id)
- `target`: Target object identifier (type/id)
- `link_type`: Type of relationship to create
- `description`: Description of the relationship

**Response:** The created relationship

Example:
```json
{
  "source": "hostname/123abc",
  "target": "ipv4/456def",
  "link_type": "resolves",
  "description": "DNS resolution"
}
```

Sources: [core/web/apiv2/graph.py:162-183](), [core/database_arango.py:626-713]()

### PATCH /{relationship_id}

Updates an existing relationship.

**Request Parameters:**
- `relationship_id`: ID of the relationship to update
- `link_type`: New relationship type
- `description`: New description

**Response:** The updated relationship

Sources: [core/web/apiv2/graph.py:186-202]()

### POST /{relationship_id}/swap

Swaps the source and target of a relationship.

**Request Parameters:**
- `relationship_id`: ID of the relationship to swap

**Response:** The updated relationship with swapped source and target

Sources: [core/web/apiv2/graph.py:205-215](), [core/database_arango.py:772-784]()

### DELETE /{relationship_id}

Deletes a relationship.

**Request Parameters:**
- `relationship_id`: ID of the relationship to delete

**Response:** None

Sources: [core/web/apiv2/graph.py:218-228]()

### POST /match

Analyzes observables against the graph to find matches and connections.

**Request Parameters:**
- `observables`: List of observable values to analyze
- `add_tags`: Optional tags to add to matched observables
- `regex_match`: Whether to use regex matching
- `add_type`: Type to assign to new observables
- `fetch_neighbors`: Whether to fetch neighboring objects
- `add_unknown`: Whether to add unknown observables to the database

**Response:**
- `entities`: List of related entities
- `observables`: List of related observables
- `known`: List of known observables
- `matches`: List of indicator matches
- `unknown`: Set of unknown observable values

Sources: [core/web/apiv2/graph.py:230-314]()

## Graph Traversal

One of the core functions of the Graph API is traversing the graph to find neighbors of a given object. This is implemented in the `neighbors` method of `ArangoYetiConnector`:

```mermaid
sequenceDiagram
    participant Client
    participant GraphAPI as "Graph API"
    participant ArangoConnector as "ArangoYetiConnector"
    participant ArangoDB as "ArangoDB"

    Client->>GraphAPI: POST /search
    GraphAPI->>ArangoConnector: neighbors()
    ArangoConnector->>ArangoDB: Execute AQL query
    ArangoDB-->>ArangoConnector: Return vertices & edges
    ArangoConnector-->>GraphAPI: Return processed results
    GraphAPI-->>Client: Return GraphSearchResponse
```

The `neighbors` method supports various filtering options:
- Filter by relationship types
- Filter by target object types
- Filter by properties using GraphFilter
- Pagination and sorting
- Multiple hop traversals

Sources: [core/database_arango.py:786-925](), [core/interfaces.py:97-140]()

## Graph Structure

YETI uses two main graphs in ArangoDB:

1. **threat_graph**: Stores relationships between threat intelligence objects
   - Edge collection: "links"
   - Vertex collections: "observables", "entities", "indicators", "dfiq"

2. **systemroles**: Stores access control relationships
   - Edge collection: "acls"
   - Vertex collections: "users", "groups", "observables", "entities", "indicators", "dfiq"

```mermaid
graph TD
    subgraph "threat_graph"
        ObservablesCollection["observables"]
        EntitiesCollection["entities"]
        IndicatorsCollection["indicators"]
        DFIQCollection["dfiq"]
        
        ObservablesCollection -- "links" --> ObservablesCollection
        ObservablesCollection -- "links" --> EntitiesCollection
        ObservablesCollection -- "links" --> IndicatorsCollection
        EntitiesCollection -- "links" --> ObservablesCollection
        EntitiesCollection -- "links" --> EntitiesCollection
        EntitiesCollection -- "links" --> IndicatorsCollection
        EntitiesCollection -- "links" --> DFIQCollection
        IndicatorsCollection -- "links" --> ObservablesCollection
        IndicatorsCollection -- "links" --> EntitiesCollection
    end

    subgraph "systemroles"
        UsersCollection["users"]
        GroupsCollection["groups"]
        
        UsersCollection -- "acls" --> GroupsCollection
        UsersCollection -- "acls" --> ObservablesCollection
        UsersCollection -- "acls" --> EntitiesCollection
        UsersCollection -- "acls" --> IndicatorsCollection
        GroupsCollection -- "acls" --> ObservablesCollection
        GroupsCollection -- "acls" --> EntitiesCollection
        GroupsCollection -- "acls" --> IndicatorsCollection
    end
```

Sources: [core/database_arango.py:124-163]()

## Common Use Cases

### Exploring Object Relationships

The Graph API allows you to explore relationships between objects. For example, finding all IP addresses that a domain name resolves to:

```
POST /api/v2/graph/search
{
  "source": "hostname/123",
  "link_types": ["resolves"],
  "target_types": ["ipv4"],
  "direction": "outbound",
  "graph": "links",
  "hops": 1,
  "include_original": false
}
```

### Creating Relationships

To establish a relationship between two objects:

```
POST /api/v2/graph/add
{
  "source": "hostname/123",
  "target": "threat-actor/456",
  "link_type": "attributed-to",
  "description": "Domain used by this threat actor"
}
```

### Analyzing New Observables

The match endpoint allows for analysis of observables against the existing graph:

```
POST /api/v2/graph/match
{
  "observables": ["evil-domain.com", "192.168.1.1"],
  "fetch_neighbors": true,
  "add_unknown": true
}
```

This returns known observables, related entities, and matches against indicators.

Sources: [core/web/apiv2/graph.py:247-314](), [tests/apiv2/graph.py:382-444]()

## Implementation Details

### Graph Filtering

The GraphFilter model supports different operators:
- `==`: Exact match
- `=~`: Regular expression match 
- `in`: Array element match

Filters can be applied to both vertices and edges in the graph traversal.

### Performance Considerations

Graph traversals can be resource-intensive, especially with large datasets. The API implements:
- Pagination (`count` and `page` parameters)
- Limiting hop count
- Filtering to reduce result set size

Sources: [core/database_arango.py:841-884](), [tests/schemas/graph.py:151-223]()

### RBAC Integration

When RBAC is enabled, graph traversals respect user permissions:
- Users can only see objects they have permission to access
- A user parameter can be passed to the `neighbors` method to filter results accordingly

```mermaid
flowchart TD
    GraphSearch["Graph Search"]
    RBACCheck["RBAC Permission Check"]
    GraphTraversal["Graph Traversal"]
    ResultFiltering["Result Filtering"]
    
    GraphSearch --> RBACCheck
    RBACCheck --> GraphTraversal
    GraphTraversal --> ResultFiltering
    ResultFiltering --> Results[("Filtered Results")]
```

Sources: [core/database_arango.py:896-901](), [core/web/apiv2/graph.py:145-157]()

## Error Handling

The Graph API returns appropriate HTTP status codes for common errors:

- 400: Invalid request parameters
- 404: Object or relationship not found
- 422: Validation error in request parameters
- 403: Forbidden (insufficient permissions)

Sources: [core/web/apiv2/graph.py:136-144](), [core/web/apiv2/graph.py:169-178]()

## Relationship to Other Components

The Graph API interacts with several other components in the YETI platform:

```mermaid
graph TD
    GraphAPI["Graph API"]
    Observables["Observables API"]
    Entities["Entities API"]
    Indicators["Indicators API"]
    DFIQ["DFIQ API"]
    ArangoDB["ArangoDB Database"]
    AuthSystem["Authentication System"]
    
    GraphAPI -- "Creates/Queries" --> ArangoDB
    GraphAPI -- "References" --> Observables
    GraphAPI -- "References" --> Entities
    GraphAPI -- "References" --> Indicators
    GraphAPI -- "References" --> DFIQ
    GraphAPI -- "Authenticates" --> AuthSystem
```

Sources: [core/web/apiv2/graph.py:9-18](), [core/database_arango.py:123-164]()

---

# Page: DFIQ API

# DFIQ API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/schemas/audit.py](core/schemas/audit.py)
- [core/schemas/dfiq.py](core/schemas/dfiq.py)
- [core/web/apiv2/dfiq.py](core/web/apiv2/dfiq.py)
- [plugins/feeds/public/dfiq.py](plugins/feeds/public/dfiq.py)
- [tests/apiv2/dfiq.py](tests/apiv2/dfiq.py)
- [tests/apiv2/timeline.py](tests/apiv2/timeline.py)
- [tests/dfiq_test_data/DFIQ_Scenario_no_id.yaml](tests/dfiq_test_data/DFIQ_Scenario_no_id.yaml)
- [tests/dfiq_test_data/F1005.yaml](tests/dfiq_test_data/F1005.yaml)
- [tests/dfiq_test_data/Q1020.yaml](tests/dfiq_test_data/Q1020.yaml)
- [tests/dfiq_test_data/Q1020_no_indicators.yaml](tests/dfiq_test_data/Q1020_no_indicators.yaml)
- [tests/dfiq_test_data/S1003.yaml](tests/dfiq_test_data/S1003.yaml)
- [tests/dfiq_test_data/dfiq_test_data.zip](tests/dfiq_test_data/dfiq_test_data.zip)
- [tests/schemas/dfiq.py](tests/schemas/dfiq.py)

</details>



The DFIQ (Digital Forensics Intelligence Quotient) API provides endpoints for managing DFIQ objects within the YETI platform. The API enables users to create, retrieve, update, and delete scenarios, facets, and questions that make up the DFIQ framework, as well as import and export DFIQ data in YAML format or as archives.

For detailed information about the DFIQ data model and its components, see [DFIQ (Digital Forensics Intelligence Quotient)](#2.5).

## DFIQ Data Model Overview

DFIQ uses a hierarchical structure to organize digital forensic knowledge:

```mermaid
classDiagram
    DFIQBase <|-- DFIQScenario
    DFIQBase <|-- DFIQFacet
    DFIQBase <|-- DFIQQuestion
    
    DFIQFacet --> DFIQScenario : parent
    DFIQQuestion --> DFIQFacet : parent
    
    class DFIQBase {
        +name: str
        +dfiq_id: str
        +uuid: str
        +dfiq_version: str
        +dfiq_tags: list[str]
        +dfiq_yaml: str
    }
    
    class DFIQScenario {
        +description: str
        +type: "scenario"
    }
    
    class DFIQFacet {
        +description: str
        +parent_ids: list[str]
        +type: "facet"
    }
    
    class DFIQQuestion {
        +description: str
        +parent_ids: list[str]
        +approaches: list[DFIQApproach]
        +type: "question"
    }
    
    class DFIQApproach {
        +name: str
        +description: str
        +tags: list[str]
        +steps: list[DFIQApproachStep]
    }
    
    class DFIQApproachStep {
        +name: str
        +description: str
        +stage: str
        +type: str
        +value: str
    }
```

Sources: [core/schemas/dfiq.py:148-189](core/schemas/dfiq.py:148-189), [core/schemas/dfiq.py:293-404](core/schemas/dfiq.py:293-404)

## API Endpoints

### DFIQ API Routes

```mermaid
graph TD
    Client["Client"] -->|"GET"| Config["/api/v2/dfiq/config"]
    Client -->|"POST"| FromArchive["/api/v2/dfiq/from_archive"]
    Client -->|"POST"| FromYAML["/api/v2/dfiq/from_yaml"]
    Client -->|"POST"| ToArchive["/api/v2/dfiq/to_archive"]
    Client -->|"POST"| Validate["/api/v2/dfiq/validate"]
    Client -->|"PATCH"| Patch["/api/v2/dfiq/{id}"]
    Client -->|"GET"| GetByName["/api/v2/dfiq/?name={name}"]
    Client -->|"GET"| GetById["/api/v2/dfiq/{id}"]
    Client -->|"DELETE"| Delete["/api/v2/dfiq/{id}"]
    Client -->|"POST"| Search["/api/v2/dfiq/search"]
    
    subgraph "DFIQ Management"
        Config
        FromArchive
        FromYAML
        ToArchive
        Validate
        Patch
        GetByName
        GetById
        Delete
        Search
    end
```

Sources: [core/web/apiv2/dfiq.py:70-422](core/web/apiv2/dfiq.py:70-422)

### DFIQ API Request/Response Models

```mermaid
classDiagram
    class NewDFIQRequest {
        +dfiq_yaml: str
        +dfiq_type: DFIQType
        +update_indicators: bool
    }
    
    class DFIQValidateRequest {
        +dfiq_yaml: str
        +dfiq_type: DFIQType
        +check_id: bool
    }
    
    class DFIQValidateResponse {
        +valid: bool
        +error: str|list[dict]
        +error_type: str
    }
    
    class PatchDFIQRequest {
        +dfiq_yaml: str|None
        +dfiq_object: DFIQTypes|None
        +dfiq_type: DFIQType
        +update_indicators: bool
    }
    
    class DFIQSearchRequest {
        +query: dict
        +type: DFIQType|None
        +sorting: list[tuple]
        +filter_aliases: list[tuple]
        +count: int
        +page: int
    }
    
    class DFIQSearchResponse {
        +dfiq: list[DFIQTypes]
        +total: int
    }
    
    class DFIQConfigResponse {
        +stage_types: list[str]
        +step_types: list[str]
    }
```

Sources: [core/web/apiv2/dfiq.py:14-68](core/web/apiv2/dfiq.py:14-68)

## API Reference

### GET /api/v2/dfiq/config

Retrieves configuration information about available DFIQ stage types and step types from question approaches.

**Response**: `DFIQConfigResponse`
- `stage_types`: List of stage types (e.g., "analysis", "collection")
- `step_types`: List of step types (e.g., "ForensicArtifact", "opensearch-query")

**Example Response**:
```json
{
  "stage_types": ["analysis", "collection"],
  "step_types": ["ForensicArtifact", "opensearch-query", "opensearch-query-second"]
}
```

Sources: [core/web/apiv2/dfiq.py:74-95](core/web/apiv2/dfiq.py:74-95)

### POST /api/v2/dfiq/from_archive

Imports DFIQ objects from a ZIP archive. The archive should have a specific structure with files organized by privacy level and type.

**Permissions Required**: `WRITE` (global)

**Request**: Form data with a file named `archive` (ZIP file)

**Response**: Dictionary with count of added objects
- `total_added`: Total number of DFIQ objects added

**Expected Archive Structure**:
```
- {public, internal}/
  - type/
    - dfiq_id.yaml
```

Sources: [core/web/apiv2/dfiq.py:98-113](core/web/apiv2/dfiq.py:98-113)

### POST /api/v2/dfiq/from_yaml

Creates a new DFIQ object from a YAML string.

**Permissions Required**: `WRITE` (global)

**Request**: `NewDFIQRequest`
- `dfiq_yaml`: YAML string containing the DFIQ object
- `dfiq_type`: Type of DFIQ object ("scenario", "facet", or "question")
- `update_indicators`: Whether to extract and create indicators from the DFIQ object (for questions)

**Response**: The created DFIQ object

**Error Responses**:
- 400: Invalid YAML, invalid DFIQ format, DFIQ with the same ID already exists, or missing parent

Sources: [core/web/apiv2/dfiq.py:116-166](core/web/apiv2/dfiq.py:116-166)

### POST /api/v2/dfiq/to_archive

Exports DFIQ objects to a ZIP archive based on search criteria.

**Request**: `DFIQSearchRequest`
- `query`: Query parameters for filtering DFIQ objects
- `type`: Filter by DFIQ type
- `sorting`: List of sorting criteria
- `filter_aliases`: List of filter aliases
- `count`: Number of objects per page
- `page`: Page number

**Response**: ZIP file with DFIQ objects in YAML format

**Archive Structure**:
```
- public/
  - scenarios/
  - facets/
  - questions/
- internal/
  - scenarios/
  - facets/
  - questions/
```

Objects are sorted into public or internal based on their tags. Questions with internal approaches have both public and internal versions.

Sources: [core/web/apiv2/dfiq.py:169-242](core/web/apiv2/dfiq.py:169-242)

### POST /api/v2/dfiq/validate

Validates a DFIQ YAML string for correct format and structure.

**Request**: `DFIQValidateRequest`
- `dfiq_yaml`: YAML string to validate
- `dfiq_type`: Expected DFIQ type
- `check_id`: Whether to check if the DFIQ ID already exists

**Response**: `DFIQValidateResponse`
- `valid`: Whether the YAML is valid
- `error`: Error message or list of validation errors
- `error_type`: Type of error ("message" or "pydantic")

Sources: [core/web/apiv2/dfiq.py:245-276](core/web/apiv2/dfiq.py:245-276)

### PATCH /api/v2/dfiq/{id}

Updates an existing DFIQ object.

**Permissions Required**: `WRITE` on target object

**Request**: `PatchDFIQRequest`
- `dfiq_yaml`: Updated YAML string (exclusive with dfiq_object)
- `dfiq_object`: Updated DFIQ object (exclusive with dfiq_yaml)
- `dfiq_type`: Type of DFIQ object
- `update_indicators`: Whether to extract and update indicators from the DFIQ object (for questions)

**Response**: The updated DFIQ object

**Error Responses**:
- 400: Cannot provide both dfiq_object and dfiq_yaml, DFIQ type mismatch, or invalid YAML
- 404: DFIQ object not found

Sources: [core/web/apiv2/dfiq.py:279-328](core/web/apiv2/dfiq.py:279-328)

### GET /api/v2/dfiq/

Gets a DFIQ object by name.

**Parameters**:
- `name`: Name of the DFIQ object (required)
- `type`: Type of DFIQ object (optional)

**Response**: The DFIQ object

**Error Responses**:
- 404: DFIQ object not found
- 403: Missing read permissions

Sources: [core/web/apiv2/dfiq.py:331-360](core/web/apiv2/dfiq.py:331-360)

### GET /api/v2/dfiq/{id}

Gets a DFIQ object by ID.

**Permissions Required**: `READ` on target object

**Response**: The DFIQ object

**Error Responses**:
- 404: DFIQ object not found
- 403: Missing read permissions

Sources: [core/web/apiv2/dfiq.py:363-371](core/web/apiv2/dfiq.py:363-371)

### DELETE /api/v2/dfiq/{id}

Deletes a DFIQ object and updates its children.

**Permissions Required**: `DELETE` on target object

**Response**: Empty object on success

**Error Responses**:
- 404: DFIQ object not found
- 403: Missing delete permissions

When a DFIQ object is deleted, all of its children's parent references are updated to remove the deleted object.

Sources: [core/web/apiv2/dfiq.py:374-406](core/web/apiv2/dfiq.py:374-406)

### POST /api/v2/dfiq/search

Searches for DFIQ objects based on criteria.

**Request**: `DFIQSearchRequest`
- `query`: Query parameters for filtering DFIQ objects
- `type`: Filter by DFIQ type
- `sorting`: List of sorting criteria
- `filter_aliases`: List of filter aliases
- `count`: Number of objects per page
- `page`: Page number

**Response**: `DFIQSearchResponse`
- `dfiq`: List of DFIQ objects matching the criteria
- `total`: Total number of matching objects

Sources: [core/web/apiv2/dfiq.py:409-422](core/web/apiv2/dfiq.py:409-422)

## DFIQ YAML Format

DFIQ objects are defined in YAML format. Each object type has its own required fields:

### Scenario YAML Format

```yaml
---
name: scenario1
type: scenario
description: Long description 1
id: S1003
uuid: 2ee16263-56f8-49a5-9b33-d1a2dd8b829c
dfiq_version: 1.1.0
tags:
 - Tag1
 - Tag2
 - Tag3
```

### Facet YAML Format

```yaml
---
name: facet1
type: facet
description: Long description of facet1
id: F1005
uuid: b2bab31f-1670-4297-8cb1-685747a13468
dfiq_version: 1.1.0
tags:
 - Web Browser
parent_ids:
 - S1003
```

### Question YAML Format

```yaml
---
name: What is a question?
type: question
description:
id: Q1020
uuid: bd46ce6e-c933-46e5-960c-36945aaef401
dfiq_version: 1.1.0
tags:
 - Web Browser
parent_ids:
 - F1005
approaches:
  - name: Approach 1
    description: blah
    notes:
    references: []
    tags: []
    steps:
    - name: step1
      description: step1 description
      stage: collection
      type: ForensicArtifact
      value: NTFSUSNJournal
    - name: Run a query
      description: null
      stage: analysis
      type: opensearch-query
      value: data_type:"fs:ntfs:usn_change" RANDOM_QUERY
```

Sources: [tests/dfiq_test_data/S1003.yaml](tests/dfiq_test_data/S1003.yaml), [tests/dfiq_test_data/F1005.yaml](tests/dfiq_test_data/F1005.yaml), [tests/dfiq_test_data/Q1020.yaml](tests/dfiq_test_data/Q1020.yaml)

## Validation and Relationships

### DFIQ ID Formats

Each DFIQ type has a specific ID format that is validated during creation:

- Scenarios: `S[0-1]\d+` (e.g., S1003)
- Facets: `F[0-1]\d+` (e.g., F1005)
- Questions: `Q[0-1]\d+` (e.g., Q1020)

Sources: [core/schemas/dfiq.py:305-308](core/schemas/dfiq.py:305-308), [core/schemas/dfiq.py:333-336](core/schemas/dfiq.py:333-336), [core/schemas/dfiq.py:364-367](core/schemas/dfiq.py:364-367)

### Parent-Child Relationships

DFIQ objects maintain hierarchical relationships:

```mermaid
graph TD
    S["Scenario (S1003)"] -->|"parent_of"| F["Facet (F1005)"]
    F -->|"parent_of"| Q["Question (Q1020)"]
    
    Q -->|"contains"| A1["Approach 1"]
    A1 -->|"contains"| Step1["ForensicArtifact Step"]
    A1 -->|"contains"| Step2["OpenSearch Query Step"]
    
    Step1 -->|"references"| FA["Forensic Artifact"]
    Step2 -->|"creates"| Query["Query Indicator"]
    
    Q -->|"link_to"| FA
    Q -->|"link_to"| Query
```

When updating or deleting DFIQ objects, their relationships are automatically maintained:

- When creating or updating a DFIQ object, parent references are validated and updated
- When deleting a DFIQ object, children's parent references are updated to remove the deleted object
- When extracting indicators from a question, links are created to the indicators

Sources: [core/schemas/dfiq.py:248-291](core/schemas/dfiq.py:248-291), [core/web/apiv2/dfiq.py:374-406](core/web/apiv2/dfiq.py:374-406)

## Indicator Extraction

Questions can have approaches with steps that reference or define indicators. The API can automatically extract these indicators when creating or updating questions:

```mermaid
sequenceDiagram
    participant Client
    participant API
    participant Question as "DFIQQuestion"
    participant Indicator as "Indicator Repository"
    
    Client->>API: POST /dfiq/from_yaml (update_indicators=true)
    API->>Question: Create from YAML
    Question->>Question: Save
    API->>Question: extract_indicators()
    
    loop For each approach
        loop For each step
            alt ForensicArtifact step
                Question->>Indicator: Find artifact
                Indicator-->>Question: Existing artifact
                Question->>Question: Link to artifact
            else Query step
                Question->>Indicator: Find query
                alt Query exists
                    Indicator-->>Question: Existing query
                else Query doesn't exist
                    Question->>Indicator: Create new query
                    Indicator-->>Question: New query
                end
                Question->>Question: Link to query
            end
        end
    end
    
    API-->>Client: Return created question
```

Sources: [core/schemas/dfiq.py:107-145](core/schemas/dfiq.py:107-145), [core/web/apiv2/dfiq.py:164-165](core/web/apiv2/dfiq.py:164-165), [core/web/apiv2/dfiq.py:325-326](core/web/apiv2/dfiq.py:325-326)

## Archive Import and Export

### Import from Archive

The API can import DFIQ objects from a ZIP archive. The archive should have a specific structure:

```
- {public, internal}/
  - type/
    - dfiq_id.yaml
```

The import process:
1. Extract the archive to a temporary directory
2. Process all YAML files
3. Create DFIQ objects in the database
4. Update parent-child relationships
5. Set proper ACLs for each object

Sources: [core/web/apiv2/dfiq.py:98-113](core/web/apiv2/dfiq.py:98-113)

### Export to Archive

The API can export DFIQ objects to a ZIP archive based on search criteria:

```mermaid
graph TD
    Filter["Filter DFIQ Objects"] --> Split["Split by Privacy"]
    Split --> Public["Public Objects"]
    Split --> Internal["Internal Objects"]
    Split --> Mixed["Mixed Privacy Questions"]
    
    Mixed --> PublicVersion["Create Public Version"]
    Mixed --> FullVersion["Keep Full Version"]
    
    Public --> ExportPublic["Export to public/"]
    PublicVersion --> ExportPublic
    
    Internal --> ExportInternal["Export to internal/"]
    FullVersion --> ExportInternal
    
    ExportPublic --> CreateZip["Create ZIP Archive"]
    ExportInternal --> CreateZip
    
    CreateZip --> ReturnFile["Return ZIP File"]
```

Objects are sorted into public or internal directories based on their tags:
- Objects with "internal" tag go to the internal directory
- Questions with internal approaches have two versions:
  - A public version without internal approaches
  - A full version with all approaches

Sources: [core/web/apiv2/dfiq.py:169-242](core/web/apiv2/dfiq.py:169-242)

## DFIQ API Authentication and Timeline Logging

The DFIQ API integrates with YETI's authentication and authorization system:

- `@global_permission(roles.Permission.WRITE)` - Required for creating new DFIQ objects
- `@permission_on_target(roles.Permission.WRITE)` - Required for updating DFIQ objects
- `@permission_on_target(roles.Permission.DELETE)` - Required for deleting DFIQ objects
- `@permission_on_target(roles.Permission.READ)` - Required for viewing DFIQ objects

All actions on DFIQ objects are logged in the timeline for auditing purposes:

- Creation of DFIQ objects
- Updates to DFIQ objects
- Deletion of DFIQ objects
- Parent relationship changes

Sources: [core/web/apiv2/dfiq.py:99](core/web/apiv2/dfiq.py:99), [core/web/apiv2/dfiq.py:117](core/web/apiv2/dfiq.py:117), [core/web/apiv2/dfiq.py:280](core/web/apiv2/dfiq.py:280), [core/web/apiv2/dfiq.py:364](core/web/apiv2/dfiq.py:364), [core/web/apiv2/dfiq.py:375](core/web/apiv2/dfiq.py:375), [core/schemas/audit.py:63-90](core/schemas/audit.py:63-90)

## Error Handling

The DFIQ API provides detailed error messages for various scenarios:

| HTTP Status | Error Situation | Example Message |
|-------------|----------------|-----------------|
| 400 | Invalid YAML | "Invalid YAML: [details]" |
| 400 | DFIQ with same ID exists | "DFIQ with id S1003 already exists" |
| 400 | DFIQ with same UUID exists | "DFIQ with uuid [uuid] already exists" |
| 400 | Missing parent | "Missing parent(s), provided ['S1003']" |
| 400 | DFIQ type mismatch | "DFIQ type mismatch: scenario != facet" |
| 404 | DFIQ not found | "DFIQ object [id] not found" |

Sources: [core/web/apiv2/dfiq.py:122-137](core/web/apiv2/dfiq.py:122-137), [core/web/apiv2/dfiq.py:245-276](core/web/apiv2/dfiq.py:245-276), [core/web/apiv2/dfiq.py:279-328](core/web/apiv2/dfiq.py:279-328)

## Integration with DFIQ Feed

YETI includes a feed task that automatically imports DFIQ objects from the official GitHub repository:

```mermaid
graph TD
    DFIQFeed["DFIQFeed Task"] -->|"Download"| GithubRepo["DFIQ GitHub Repository"]
    DFIQFeed -->|"Extract"| ZipArchive["ZIP Archive"]
    DFIQFeed -->|"Process"| YAMLFiles["YAML Files"]
    DFIQFeed -->|"Create/Update"| DFIQObjects["DFIQ Objects in Database"]
    DFIQFeed -->|"Process Extra"| ExtraDirs["Additional DFIQ Directories"]
```

The feed runs on a configurable schedule and can process both the official repository and additional directories specified in the configuration.

Sources: [plugins/feeds/public/dfiq.py:13-46](plugins/feeds/public/dfiq.py:13-46)

---

# Page: Authentication and Authorization

# Authentication and Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/events/__init__.py](core/events/__init__.py)
- [core/events/producer.py](core/events/producer.py)
- [core/logger.py](core/logger.py)
- [core/schemas/user.py](core/schemas/user.py)
- [core/web/apiv2/auth.py](core/web/apiv2/auth.py)
- [core/web/apiv2/bloom.py](core/web/apiv2/bloom.py)
- [core/web/apiv2/system.py](core/web/apiv2/system.py)
- [core/web/apiv2/users.py](core/web/apiv2/users.py)
- [core/web/webapp.py](core/web/webapp.py)
- [tests/apiv2/auth.py](tests/apiv2/auth.py)
- [tests/apiv2/bloom.py](tests/apiv2/bloom.py)
- [tests/apiv2/graph.py](tests/apiv2/graph.py)
- [tests/apiv2/system.py](tests/apiv2/system.py)
- [tests/apiv2/tags.py](tests/apiv2/tags.py)
- [tests/apiv2/tasks.py](tests/apiv2/tasks.py)
- [tests/apiv2/templates.py](tests/apiv2/templates.py)
- [tests/apiv2/users.py](tests/apiv2/users.py)
- [tests/core_tests/events.py](tests/core_tests/events.py)
- [tests/schemas/user.py](tests/schemas/user.py)
- [yeti.conf.sample](yeti.conf.sample)
- [yetictl/cli.py](yetictl/cli.py)

</details>



This document explains the authentication and authorization mechanisms in the YETI platform. It covers how users are authenticated through various methods, how tokens are managed, and how permissions are enforced through the Role-Based Access Control (RBAC) system.

## Authentication Overview

YETI provides multiple authentication methods that can be configured according to your organization's needs. Authentication is handled through a token-based system using JSON Web Tokens (JWT).

```mermaid
flowchart TD
    Client["Client"] -->|1. Authenticate| AuthEndpoint["Authentication Endpoint"]
    
    subgraph "Authentication Methods"
        LocalAuth["Local Authentication"]
        OIDCAuth["OIDC Authentication"]
        APIKeyAuth["API Key Authentication"]
    end
    
    AuthEndpoint -->|2a. Username/Password| LocalAuth
    AuthEndpoint -->|2b. Redirect to Provider| OIDCAuth
    AuthEndpoint -->|2c. API Key| APIKeyAuth
    
    LocalAuth -->|3a. Validate Credentials| UserDB[("User Database")]
    OIDCAuth -->|3b. Validate with Provider| OIDCProvider["OIDC Provider"]
    APIKeyAuth -->|3c. Validate API Key| UserDB
    
    UserDB -->|4a. Create Token| JWTToken["JWT Token"]
    OIDCProvider -->|4b. ID Token| OIDCAuth
    OIDCAuth -->|4c. Create Token| JWTToken
    
    JWTToken -->|5. Return Token| Client
    
    Client -->|6. Use Token for API Requests| ProtectedAPI["Protected API Endpoints"]
    ProtectedAPI -->|7. Validate Token| AuthMiddleware["Auth Middleware"]
    AuthMiddleware -->|8. Check Permissions| RBAC["RBAC System"]
    RBAC -->|9. Allow/Deny| ProtectedAPI
```

Sources: [core/web/apiv2/auth.py:1-328](), [core/web/webapp.py:1-197]()

### Authentication Configuration

Authentication settings are configured in the `yeti.conf` file under the `[auth]` section. The key parameters include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `module` | Authentication module to use (`local` or `oidc`) | `local` |
| `enabled` | Enable/disable authentication | `True` |
| `secret_key` | Secret key for JWT token generation | (must be set) |
| `algorithm` | Algorithm for JWT token generation | `HS256` |
| `access_token_expire_minutes` | Token expiration time for API access | `30` |
| `browser_token_expire_minutes` | Token expiration time for browser sessions | `43200` (30 days) |

For OIDC authentication, additional parameters are required:

| Parameter | Description |
|-----------|-------------|
| `oidc_client_id` | Client ID from the OIDC provider |
| `oidc_client_secret` | Client secret from the OIDC provider |
| `oidc_discovery_url` | OIDC discovery URL (e.g., for Google: `https://accounts.google.com/.well-known/openid-configuration`) |

Sources: [yeti.conf.sample:1-184](), [core/web/apiv2/auth.py:19-46]()

### Authentication Methods

YETI supports three authentication methods:

#### 1. Local Authentication

Local authentication uses username and password stored in the YETI database. Passwords are hashed using bcrypt.

Authentication flow:
1. User submits username and password to `/api/v2/auth/token`
2. System validates credentials against the database
3. If valid, a JWT token is generated and returned
4. The token is used for subsequent API requests

Sources: [core/web/apiv2/auth.py:236-268](), [core/schemas/user.py:147-158]()

#### 2. OIDC Authentication

OIDC (OpenID Connect) authentication integrates with external identity providers like Google.

Authentication flow:
1. User is redirected to the OIDC provider via `/api/v2/auth/oidc-login`
2. After authentication with the provider, the user is redirected back to YETI with an ID token
3. YETI validates the ID token with the OIDC provider
4. If valid, a JWT token is generated and returned
5. The token is used for subsequent API requests

Sources: [core/web/apiv2/auth.py:139-232]()

#### 3. API Key Authentication

API keys are long-lived tokens that can be used for API access without requiring username and password.

Authentication flow:
1. User creates an API key through the UI or command line
2. User includes the API key in the `x-yeti-apikey` header of API requests to `/api/v2/auth/api-token`
3. System validates the API key and generates a short-lived JWT token
4. The JWT token is used for subsequent API requests

Sources: [core/web/apiv2/auth.py:271-316](), [core/schemas/user.py:40-121]()

## Authorization System

YETI implements a Role-Based Access Control (RBAC) system to manage user permissions.

```mermaid
flowchart TD
    User["User"] -->|"has"| GlobalRole["Global Role"]
    User -->|"belongs to"| Groups["Groups"]
    Groups -->|"have"| GroupPermissions["Group Permissions"]
    
    User -->|"requests access to"| Resource["Resource"]
    
    AuthMiddleware["Auth Middleware"] -->|"validates"| JWT["JWT Token"]
    JWT -->|"identifies"| User
    
    AuthMiddleware -->|"checks permissions"| ACLCheck["ACL Check"]
    ACLCheck -->|"evaluates"| GlobalRole
    ACLCheck -->|"evaluates"| GroupPermissions
    
    ACLCheck -->|"allow/deny"| Resource
    
    subgraph "Permission Levels"
        Reader["Reader (1)"]
        Writer["Writer (2)"]
        Owner["Owner (4)"]
        Admin["Admin"]
    end
    
    GlobalRole -.-> Reader
    GlobalRole -.-> Writer
    GlobalRole -.-> Owner
    User -->|"may be"| Admin
```

Sources: [core/web/apiv2/auth.py:101-131](), [core/schemas/user.py:56-126]()

### RBAC Configuration

The RBAC system can be enabled or disabled in the `yeti.conf` file under the `[rbac]` section:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `enabled` | Enable/disable RBAC | `False` |
| `default_global_role` | Default role for new users | `writer` |
| `default_acls` | Default sharing settings for new objects | `All users` |

When RBAC is disabled, all users have read/write/delete access to all objects.

Sources: [yeti.conf.sample:46-62]()

### Roles and Permissions

YETI defines the following roles, which can be assigned globally or for specific resources:

| Role | Value | Permissions |
|------|-------|-------------|
| `READER` | 1 | Read objects |
| `WRITER` | 2 | Read and modify objects |
| `OWNER` | 4 | Read, modify, and delete objects, manage permissions |

Additionally, users can have the `admin` flag, which grants them system-wide administrative privileges.

Sources: [core/schemas/user.py:57-70](), [core/web/apiv2/users.py:32-48]()

## Authentication and Authorization Flow

The following diagram shows how authentication and authorization are handled in a typical API request:

```mermaid
sequenceDiagram
    participant Client
    participant AuthEndpoint as "/api/v2/auth/*"
    participant APIEndpoint as "/api/v2/*"
    participant AuthMiddleware as "get_current_active_user"
    participant RBACSystem as "RBAC Check"
    participant ArangoDB as "ArangoDB (User Storage)"
    
    Client->>AuthEndpoint: Authenticate (username/password, OIDC, or API key)
    AuthEndpoint->>ArangoDB: Validate credentials
    ArangoDB-->>AuthEndpoint: User exists and is enabled
    AuthEndpoint-->>Client: JWT token (access_token)
    
    Client->>APIEndpoint: Request with Authorization: Bearer {token}
    APIEndpoint->>AuthMiddleware: Pass request with token
    AuthMiddleware->>AuthMiddleware: Decode JWT token
    AuthMiddleware->>ArangoDB: Get user by username
    ArangoDB-->>AuthMiddleware: User object
    AuthMiddleware->>AuthMiddleware: Check if user is enabled
    
    alt User is admin
        AuthMiddleware-->>APIEndpoint: Authorized (full access)
    else RBAC is disabled
        AuthMiddleware-->>APIEndpoint: Authorized (full access)
    else RBAC enabled
        AuthMiddleware->>RBACSystem: Check permissions for resource
        RBACSystem->>RBACSystem: Evaluate global role
        RBACSystem->>RBACSystem: Evaluate group permissions
        RBACSystem-->>AuthMiddleware: Permission result
        
        alt Has permission
            AuthMiddleware-->>APIEndpoint: Authorized
            APIEndpoint-->>Client: Requested data/operation
        else No permission
            AuthMiddleware-->>APIEndpoint: Unauthorized (403 Forbidden)
            APIEndpoint-->>Client: 403 Forbidden
        end
    end
```

Sources: [core/web/apiv2/auth.py:71-131](), [core/web/webapp.py:38-136]()

## API Endpoints for Authentication and User Management

### Authentication Endpoints

| Endpoint | Method | Description | Authentication Method |
|----------|--------|-------------|----------------------|
| `/api/v2/auth/token` | POST | Obtain JWT token with username/password | Local |
| `/api/v2/auth/oidc-login` | GET | Redirect to OIDC provider | OIDC |
| `/api/v2/auth/oidc-callback` | GET | Callback from OIDC provider | OIDC |
| `/api/v2/auth/oidc-callback-token` | POST | Obtain JWT token with OIDC ID token | OIDC |
| `/api/v2/auth/api-token` | POST | Obtain JWT token with API key | API Key |
| `/api/v2/auth/me` | GET | Get current user information | JWT token |
| `/api/v2/auth/logout` | POST | Logout (delete cookie) | JWT token |

Sources: [core/web/apiv2/auth.py:133-328]()

### User Management Endpoints

| Endpoint | Method | Description | Required Role |
|----------|--------|-------------|--------------|
| `/api/v2/users/{user_id}` | GET | Get user details | Self or Admin |
| `/api/v2/users/search` | POST | Search for users | Any authenticated |
| `/api/v2/users/toggle` | POST | Toggle user enabled/admin status | Admin |
| `/api/v2/users/role` | PATCH | Update user's global role | Admin |
| `/api/v2/users/new-api-key` | POST | Create new API key | Self or Admin |
| `/api/v2/users/toggle-api-key` | POST | Enable/disable API key | Self or Admin |
| `/api/v2/users/delete-api-key` | POST | Delete API key | Self or Admin |
| `/api/v2/users/reset-password` | POST | Reset user's password | Self or Admin |
| `/api/v2/users/` | POST | Create new user | Admin |
| `/api/v2/users/{user_id}` | DELETE | Delete user | Admin |

Sources: [core/web/apiv2/users.py:110-296]()

## API Key Management

API keys are a secure way to authenticate API requests without using username and password. Each user can have multiple API keys with different scopes and expiration dates.

```mermaid
classDiagram
    class User {
        +username: str
        +enabled: bool
        +admin: bool
        +api_keys: dict[str, RegisteredApiKey]
        +create_api_key(name, scopes, expiration_delta): str
        +validate_api_key_payload(payload): RegisteredApiKey
        +delete_api_key(api_key_name): void
    }

    class RegisteredApiKey {
        +name: str
        +sub: str
        +scopes: list[str]
        +created: datetime
        +exp: datetime|None
        +last_used: datetime|None
        +enabled: bool
        +expired: bool
    }

    User "1" --o "many" RegisteredApiKey : has
```

Sources: [core/schemas/user.py:40-121]()

API keys can be created and managed through:
1. The web interface under user settings
2. The command line using `yetictl create_user` with the `--api_key` flag
3. The API endpoints for key management

When an API key is used, it is first validated, then a short-lived JWT token is generated and returned. This token is then used for subsequent API requests.

Sources: [yetictl/cli.py:26-45](), [core/schemas/user.py:81-111]()

## Audit Logging

YETI includes an audit logging system that records authentication and authorization events. This helps administrators track user activity and detect potential security issues.

The audit logs include:
- Authentication attempts (successful and failed)
- API requests with username, IP address, and request content
- Actions performed by users (create, read, update, delete)

Audit logs can be configured in the `yeti.conf` file under the `[system]` section:

```
[system]
audit_logfile = /var/log/yeti_audit.log
```

The logs are stored in JSON format and can be analyzed using standard log analysis tools.

Sources: [core/logger.py:1-177](), [yeti.conf.sample:1-16](), [core/web/webapp.py:139-196]()

## Command Line Management

YETI provides a command-line tool (`yetictl`) for managing users and authentication:

| Command | Description |
|---------|-------------|
| `yetictl list_users` | List all users |
| `yetictl create_user <username> <password> [--admin] [--api_key]` | Create a new user |
| `yetictl toggle_user <username>` | Enable/disable a user |
| `yetictl toggle_admin <username>` | Grant/revoke admin privileges |
| `yetictl delete_user <username>` | Delete a user |
| `yetictl reset_password <username> <new_password>` | Reset a user's password |

Sources: [yetictl/cli.py:14-95]()

## Security Considerations

When deploying YETI, consider the following security best practices:

1. **Use strong secrets**: Set a strong, unique `secret_key` in the configuration for JWT token generation.
2. **Enable HTTPS**: Always use HTTPS in production to protect credentials and tokens.
3. **Manage API keys carefully**: Rotate API keys regularly and revoke them when no longer needed.
4. **Set appropriate token expiration**: Adjust token expiration times based on your security requirements.
5. **Enable audit logging**: Configure audit logging to track user activity.
6. **Enable RBAC**: Use the RBAC system to restrict access to sensitive data and operations.
7. **Consider OIDC**: For larger organizations, use OIDC authentication to integrate with your existing identity provider.

Sources: [yeti.conf.sample:19-46](), [core/web/apiv2/auth.py:22-34]()

---

# Page: Task Management System

# Task Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/schemas/task.py](core/schemas/task.py)
- [core/schemas/template.py](core/schemas/template.py)
- [core/taskmanager.py](core/taskmanager.py)
- [core/web/apiv2/tag.py](core/web/apiv2/tag.py)
- [core/web/apiv2/tasks.py](core/web/apiv2/tasks.py)
- [core/web/apiv2/templates.py](core/web/apiv2/templates.py)
- [plugins/analytics/public/random_analytics.py](plugins/analytics/public/random_analytics.py)
- [plugins/feeds/public/abusech_malwarebazaar.py](plugins/feeds/public/abusech_malwarebazaar.py)
- [plugins/feeds/public/abuseipdb.py](plugins/feeds/public/abuseipdb.py)
- [plugins/feeds/public/azorult-tracker.py](plugins/feeds/public/azorult-tracker.py)
- [plugins/feeds/public/cisa_kev.py](plugins/feeds/public/cisa_kev.py)
- [plugins/feeds/public/deprecated/benkowcc.py](plugins/feeds/public/deprecated/benkowcc.py)
- [plugins/feeds/public/et_open.py](plugins/feeds/public/et_open.py)
- [plugins/feeds/public/random.py](plugins/feeds/public/random.py)
- [plugins/feeds/public/threatfox.py](plugins/feeds/public/threatfox.py)
- [tests/core_tests/tasks.py](tests/core_tests/tasks.py)

</details>



## Purpose and Scope

This document describes the Task Management System in YETI, which is responsible for scheduling, executing, and managing various types of tasks including feed tasks (data ingestion), analytics tasks (data enrichment), export tasks (data reporting), and event handling tasks. The Task Management System provides a framework for both scheduled periodic tasks and on-demand one-shot operations.

For information on specific task types like Feed Tasks, see [Feed Tasks](#4.1), and for Analytics Tasks, see [Analytics Tasks](#4.2).

## System Architecture

The Task Management System consists of several key components that work together to register, schedule, execute, and monitor tasks in the YETI platform.

```mermaid
graph TD
    subgraph "Task Management System"
        TaskManager["Task Manager<br>(Core Registry)"]
        TaskScheduler["Task Scheduler<br>(Celery Beat)"]
        TaskWorker["Task Workers<br>(Celery Workers)"]
    end
    
    Client["Client (Web UI/API)"] -->|"POST /api/v2/tasks/{task_name}/run"| API["API Layer"]
    API -->|"run_task.delay(task_name, params)"| TaskScheduler
    
    TaskManager -->|"register_task(TaskClass)"| TaskRegistry["Task Registry<br>(In-memory + Database)"]
    TaskManager <-->|"load_task(name)"| Database[(ArangoDB)]
    
    TaskScheduler -->|"Schedule periodic tasks"| TaskQueue[(Task Queue<br>(Redis))]
    TaskQueue -->|"Consume tasks"| TaskWorker
    
    TaskWorker -->|"Execute task"| TaskExecution["Task Execution"]
    TaskExecution -->|"Update task status"| Database
    
    TaskExecution -->|"FeedTask"| ExternalSources["External Threat<br>Intelligence Sources"]
    TaskExecution -->|"AnalyticsTask"| Database
    TaskExecution -->|"ExportTask"| FileStorage["File Storage<br>(Templates & Exports)"]
    TaskExecution -->|"EventTask"| EventQueue["Event Queue"]
```

Sources: [core/taskmanager.py:1-112](), [core/schemas/task.py:1-392]()

## Task Types and Hierarchy

YETI's Task Management System supports multiple task types, each serving a specific purpose within the threat intelligence ecosystem. All tasks inherit from the base `Task` class, which provides common functionality and properties.

```mermaid
classDiagram
    Task <|-- FeedTask
    Task <|-- AnalyticsTask
    Task <|-- OneShotTask
    Task <|-- ExportTask
    Task <|-- EventTask
    Task <|-- LogTask

    class Task {
        +name: str
        +enabled: bool
        +description: str
        +status: TaskStatus
        +last_run: datetime
        +frequency: timedelta
        +run(params: dict)
    }

    class FeedTask {
        +run()
        +add_feed_context(observable, context)
        +_make_request(url, ...)
    }

    class AnalyticsTask {
        +acts_on: list[str]
        +run()
        +bulk(observables)
        +each(observable)
    }

    class OneShotTask {
        +acts_on: list[str]
        +run(params)
        +each(observable)
    }

    class ExportTask {
        +include_tags: list[str]
        +exclude_tags: list[str]
        +template_name: str
        +run()
    }

    class EventTask {
        +acts_on: str
        +run(message)
    }

    class LogTask {
        +acts_on: str
        +run(message)
    }
```

Sources: [core/schemas/task.py:34-391]()

### Task Types

| Task Type | Purpose | Key Methods | Example Use Cases |
|-----------|---------|-------------|----------|
| **FeedTask** | Imports threat intelligence from external sources | `run()`, `add_feed_context()`, `_make_request()` | ThreatFox, AbuseIPDB, MalwareBazaar |
| **AnalyticsTask** | Enriches existing observables with additional data | `run()`, `bulk()`, `each()`, `analysis_done()` | Domain analysis, IP reputation |
| **OneShotTask** | Executes on-demand, one-time operations | `run(params)`, `each(observable)` | Manual enrichment of specific observables |
| **ExportTask** | Generates reports from observable data | `run()`, `get_tagged_data()` | IOC exports, reports for sharing |
| **EventTask** | Responds to system events | `run(message)` | Automating actions based on events |
| **LogTask** | Processes log messages | `run(message)` | Custom log handling |

Sources: [core/schemas/task.py:104-388](), [plugins/feeds/public/threatfox.py:11-102](), [plugins/analytics/public/random_analytics.py:10-36]()

### Task Status

Tasks can be in one of the following states:

```mermaid
stateDiagram-v2
    [*] --> idle: Task created/registered
    idle --> running: Task execution started
    running --> completed: Successful execution
    running --> failed: Execution error
    completed --> idle: Ready for next run
    failed --> idle: Ready for next run
```

Sources: [core/schemas/task.py:34-38](), [core/taskmanager.py:65-111]()

## Task Manager

The `TaskManager` class is the central component that manages task registration, retrieval, and execution. It maintains an in-memory registry of tasks and interacts with the database to persist task information.

### Key Functions

#### Task Registration

```mermaid
sequenceDiagram
    participant Plugin as Plugin Module
    participant TaskManager
    participant Database as ArangoDB
    
    Plugin->>TaskManager: register_task(TaskClass)
    TaskManager->>Database: find(name=task_name)
    
    alt Task not found in database
        TaskManager->>Database: create new task
    end
    
    TaskManager->>TaskManager: _store[task_name] = task
```

Sources: [core/taskmanager.py:11-30]()

#### Task Execution

```mermaid
sequenceDiagram
    participant API as API Endpoint
    participant TaskManager
    participant Task
    participant Database as ArangoDB
    
    API->>TaskManager: run_task(task_name, params)
    TaskManager->>TaskManager: load_task(task_name)
    TaskManager->>Database: get task from database
    
    alt Task is disabled
        TaskManager->>Task: set status = failed
        TaskManager->>Database: save task
    else Task is enabled
        TaskManager->>Task: set status = running
        TaskManager->>Database: save task
        TaskManager->>Task: run(params)
        
        alt Execution successful
            TaskManager->>Task: set status = completed
            TaskManager->>Task: update last_run time
        else Execution failed
            TaskManager->>Task: set status = failed
            TaskManager->>Task: set status_message = error
        end
        
        TaskManager->>Database: save task
    end
```

Sources: [core/taskmanager.py:64-111]()

## Task Implementation

### Base Task Class

The `Task` class is the base class for all tasks in YETI. It provides common functionality such as:

- Basic task properties (name, description, enabled status)
- Task status tracking (idle, running, completed, failed)
- Execution timing (last_run, frequency)
- Logging

Sources: [core/schemas/task.py:54-101]()

### Feed Tasks

Feed tasks are used to ingest data from external threat intelligence sources. They typically:

1. Fetch data from external sources
2. Process and transform the data
3. Create or update observables in the database
4. Add context to observables
5. Create relationships between observables

Example implementation:

```python
class ThreatFox(task.FeedTask):
    _defaults = {
        "frequency": timedelta(hours=1),
        "name": "ThreatFox",
        "description": "This feed contains malware hashes and network IOCs",
    }
    _SOURCE: ClassVar["str"] = "https://threatfox.abuse.ch/export/json/recent/"

    def run(self):
        r = self._make_request(self._SOURCE, sort=False)
        if r:
            data = r.json()
            # Process data and create observables
```

Sources: [plugins/feeds/public/threatfox.py:11-102](), [core/schemas/task.py:104-214]()

### Analytics Tasks

Analytics tasks are used to enrich existing observables with additional information. They typically:

1. Query the database for observables matching certain criteria
2. Process each observable to extract or derive new information
3. Update the observable with the new information
4. Create relationships between observables

Example implementation:

```python
class PrintDomains(task.AnalyticsTask):
    _defaults = {
        "frequency": timedelta(hours=12),
        "type": "analytics",
        "description": "Extracts a domain from a URL",
    }

    acts_on: list[str] = ["hostname"]  # act on all observables

    def each(self, observable):
        # Process each observable
```

Sources: [plugins/analytics/public/random_analytics.py:10-22](), [core/schemas/task.py:216-248]()

### Export Tasks

Export tasks are used to generate reports from observable data using templates. They typically:

1. Query the database for observables matching certain criteria
2. Filter the observables based on tags
3. Render a template with the filtered observables
4. Store the rendered template in a file

Example implementation:

```python
class MyExport(task.ExportTask):
    _defaults = {
        "frequency": timedelta(days=1),
        "name": "MyExport",
        "description": "Exports IOCs to a specific format",
    }
    
    include_tags: list[str] = ["malicious"]
    exclude_tags: list[str] = ["false_positive"]
    template_name: str = "my_template"
    
    # The run method is implemented in the base ExportTask class
```

Sources: [core/schemas/task.py:283-342](), [tests/core_tests/tasks.py:244-351]()

## Task API

The Task API provides endpoints for managing tasks through the YETI web interface.

```mermaid
graph LR
    subgraph "/api/v2/tasks"
        Run["{task_name}/run<br>POST"]
        Toggle["{task_name}/toggle<br>POST"]
        Search["search<br>POST"]
        
        subgraph "Export Tasks"
            ExportNew["export/new<br>POST"]
            ExportPatch["export/{export_name}<br>PATCH"]
            ExportContent["export/{export_id}/content<br>GET"]
            ExportDelete["export/{export_name}<br>DELETE"]
        end
    end
```

Key API endpoints:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/{task_name}/run` | POST | Runs a task asynchronously |
| `/{task_name}/toggle` | POST | Toggles the enabled status of a task |
| `/search` | POST | Searches for tasks based on criteria |
| `/export/new` | POST | Creates a new export task |
| `/export/{export_name}` | PATCH | Updates an existing export task |
| `/export/{export_id}/content` | GET | Downloads the content of an export task |
| `/export/{export_name}` | DELETE | Deletes an export task |

Sources: [core/web/apiv2/tasks.py:1-138]()

## Template System for Export Tasks

Export tasks use a template system to generate reports from observable data. Templates are rendered using the MiniJinja templating engine.

```mermaid
graph TD
    ExportTask["ExportTask"] -->|"references"| Template["Template"]
    ExportTask -->|"queries"| Database[(ArangoDB)]
    ExportTask -->|"writes to"| FileStorage[("File Storage<br>(Local/Remote)")]
    
    Template -->|"renders"| TemplateEngine["MiniJinja Engine"]
    TemplateEngine -->|"generates"| Output["Output Document"]
    
    FileStorage -->|"served via"| API["API: /export/{id}/content"]
```

Key components:

1. **Template**: Defines the format of the exported data
2. **ExportTask**: Configures which observables to include in the export
3. **File Storage**: Stores the generated export files

Sources: [core/schemas/template.py:1-64](), [core/schemas/task.py:283-342](), [core/web/apiv2/templates.py:1-114]()

## Creating Custom Tasks

To create a custom task in YETI:

1. **Create a Task Class**: Inherit from the appropriate base task class
2. **Define Task Properties**: Set name, description, frequency, etc.
3. **Implement Required Methods**: Implement the `run()` method and any other required methods
4. **Register the Task**: Register the task with the `TaskManager`

Example for a custom Feed Task:

```python
from datetime import timedelta
from core import taskmanager
from core.schemas import task

class MyCustomFeed(task.FeedTask):
    _defaults = {
        "frequency": timedelta(hours=1),
        "name": "MyCustomFeed",
        "description": "My custom threat feed",
        "enabled": True,
    }
    
    def run(self):
        # Fetch data from external source
        # Process data
        # Create/update observables
        pass

# Register the task
taskmanager.TaskManager.register_task(MyCustomFeed)
```

Sources: [plugins/feeds/public/random.py:1-30](), [core/taskmanager.py:11-30]()

---

# Page: Feed Tasks

# Feed Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/taskmanager.py](core/taskmanager.py)
- [plugins/analytics/public/random_analytics.py](plugins/analytics/public/random_analytics.py)
- [plugins/feeds/public/abusech_malwarebazaar.py](plugins/feeds/public/abusech_malwarebazaar.py)
- [plugins/feeds/public/abuseipdb.py](plugins/feeds/public/abuseipdb.py)
- [plugins/feeds/public/azorult-tracker.py](plugins/feeds/public/azorult-tracker.py)
- [plugins/feeds/public/cisa_kev.py](plugins/feeds/public/cisa_kev.py)
- [plugins/feeds/public/deprecated/benkowcc.py](plugins/feeds/public/deprecated/benkowcc.py)
- [plugins/feeds/public/et_open.py](plugins/feeds/public/et_open.py)
- [plugins/feeds/public/feodo_tracker_ip_blocklist.py](plugins/feeds/public/feodo_tracker_ip_blocklist.py)
- [plugins/feeds/public/futex_re.py](plugins/feeds/public/futex_re.py)
- [plugins/feeds/public/hybrid_analysis.py](plugins/feeds/public/hybrid_analysis.py)
- [plugins/feeds/public/openphish.py](plugins/feeds/public/openphish.py)
- [plugins/feeds/public/phishtank.py](plugins/feeds/public/phishtank.py)
- [plugins/feeds/public/random.py](plugins/feeds/public/random.py)
- [plugins/feeds/public/sslblacklist_fingerprints.py](plugins/feeds/public/sslblacklist_fingerprints.py)
- [plugins/feeds/public/sslblacklist_ip.py](plugins/feeds/public/sslblacklist_ip.py)
- [plugins/feeds/public/threatfox.py](plugins/feeds/public/threatfox.py)
- [plugins/feeds/public/urlhaus.py](plugins/feeds/public/urlhaus.py)
- [plugins/feeds/public/vxvault_url.py](plugins/feeds/public/vxvault_url.py)

</details>



The purpose of this document is to explain Feed Tasks in the YETI platform. Feed Tasks are responsible for ingesting threat intelligence data from external sources into YETI. They periodically fetch data from various feeds, process it, and create or update observable objects in the database with appropriate context and relationships.

For information about the overall Task Management System, see [Task Management System](#4). For details about other task types, see [Analytics Tasks](#4.2), [Export Tasks](#4.3), and [Event System](#4.4).

## Feed Tasks in the YETI Architecture

Feed Tasks are a specialized type of task in YETI's Task Management System. They form a critical part of YETI's threat intelligence ingestion pipeline.

```mermaid
graph TD
    TM["TaskManager class\ncore/taskmanager.py"] -->|"registers/executes"| FT["FeedTask class\ncore/schemas/task.py"]
    FT -->|"extends"| UH["UrlHaus class\nplugins/feeds/public/urlhaus.py"]
    FT -->|"extends"| MB["AbuseCHMalwareBazaaar class\nplugins/feeds/public/abusech_malwarebazaar.py"]
    FT -->|"extends"| HA["HybridAnalysis class\nplugins/feeds/public/hybrid_analysis.py"]
    FT -->|"extends"| FT_IPB["FeodoTrackerIPBlockList class\nplugins/feeds/public/feodo_tracker_ip_blocklist.py"]
    FT -->|"extends"| PT["PhishTank class\nplugins/feeds/public/phishtank.py"]
    FT -->|"extends"| TF["ThreatFox class\nplugins/feeds/public/threatfox.py"]
    
    UH -->|"creates"| URL["Url class\ncore/schemas/observables/url.py"]
    MB -->|"creates"| FILE["File class\ncore/schemas/observables/file.py"]
    MB -->|"creates"| HASH["Hash classes\nmd5, sha1, sha256, etc."]
    HA -->|"creates"| FILE
    HA -->|"creates"| HASH
    HA -->|"creates"| HOST["Hostname class\ncore/schemas/observables/hostname.py"]
    FT_IPB -->|"creates"| IPV4["IPv4 class\ncore/schemas/observables/ipv4.py"]
    PT -->|"creates"| URL
    TF -->|"creates"| HOST
    TF -->|"creates"| IPV4
    TF -->|"creates"| URL
```

This diagram shows the relationship between YETI components. The `TaskManager` registers and executes `FeedTask` instances, which extend the base `FeedTask` class to implement specific intelligence feeds. These feed tasks create various types of observable objects in the YETI database.

Sources: [core/taskmanager.py:8-111](), [plugins/feeds/public/urlhaus.py:13-92](), [plugins/feeds/public/abusech_malwarebazaar.py:21-143](), [plugins/feeds/public/hybrid_analysis.py:14-191]()

## Feed Task Workflow

Here's a sequence diagram showing how Feed Tasks operate:

```mermaid
sequenceDiagram
    participant TM as "TaskManager"
    participant FT as "FeedTask"
    participant ES as "External Source"
    participant OBS as "Observable"
    
    TM->>FT: run_task(task_name, task_params)
    activate FT
    FT->>FT: load_task(task_name)
    FT->>ES: _make_request(_SOURCE)
    activate ES
    ES->>FT: response
    deactivate ES
    
    FT->>FT: _filter_observables_by_time(data, timefield)
    
    loop For each item in filtered data
        FT->>FT: analyze(item)
        activate FT
        FT->>OBS: create/update observable
        activate OBS
        OBS->>OBS: save()
        FT->>OBS: add_context(name, context)
        FT->>OBS: tag(tags)
        deactivate OBS
        deactivate FT
    end
    
    FT->>TM: task completed (status=completed)
    deactivate FT
```

This diagram illustrates the execution flow of a Feed Task:
1. The `TaskManager` calls the `run_task` method
2. The task makes a request to the external source
3. The response data is filtered to only include new items
4. For each item, the `analyze` method processes the data and creates/updates observables
5. Context and tags are added to the observables
6. The task completes and updates its status

Sources: [core/taskmanager.py:64-111](), [plugins/feeds/public/urlhaus.py:32-89](), [plugins/feeds/public/abusech_malwarebazaar.py:46-140]()

## Feed Task Implementation Structure

All Feed Tasks in YETI extend the `task.FeedTask` class, which provides common functionality. Here's the typical structure of a Feed Task implementation:

```mermaid
classDiagram
    Task <|-- FeedTask
    FeedTask <|-- UrlHaus
    FeedTask <|-- AbuseCHMalwareBazaaar
    FeedTask <|-- HybridAnalysis
    
    class Task {
        +name: str
        +enabled: bool
        +description: str
        +status: TaskStatus
        +last_run: datetime
        +frequency: timedelta
        +run()
        +save()
    }
    
    class FeedTask {
        +_defaults: dict
        +_SOURCE: str
        +run()
        +analyze(item)
        +_make_request(url)
        +_filter_observables_by_time(df, timefield)
    }
    
    class UrlHaus {
        +_SOURCE: str = "https://urlhaus.abuse.ch/downloads/csv_recent/"
        +_NAMES: list
        +run()
        +analyze(line)
    }
```

Sources: [plugins/feeds/public/urlhaus.py:13-92](), [plugins/feeds/public/abusech_malwarebazaar.py:21-143](), [plugins/feeds/public/hybrid_analysis.py:14-191]()

### Common Feed Task Components

A typical Feed Task implementation includes:

1. **Default Properties** - Defined in the `_defaults` dictionary:
```python
_defaults = {
    "frequency": timedelta(hours=1),
    "name": "FeedTaskName",
    "description": "Description of this feed task.",
}
```

2. **Source URL** - Defined as a class variable:
```python
_SOURCE: ClassVar["str"] = "https://example.com/feed"
```

3. **The `run()` method** - Fetches and processes data:
```python
def run(self):
    response = self._make_request(self._SOURCE)
    if response:
        data = response.text  # or response.json() for JSON data
        # Process the data, often using pandas for CSV data
        for item in data:
            self.analyze(item)
```

4. **The `analyze()` method** - Processes individual items:
```python
def analyze(self, item):
    # Extract information from the item
    value = item["value"]
    
    # Create context and tags
    context = {"source": self.name, "first_seen": item["date"]}
    tags = ["tag1", "tag2"]
    
    # Create/update an observable
    observable = Observable(value=value).save()
    observable.add_context(self.name, context)
    observable.tag(tags)
```

5. **Registration with TaskManager**:
```python
taskmanager.TaskManager.register_task(FeedTaskClass)
```

Sources: [plugins/feeds/public/urlhaus.py:14-92](), [plugins/feeds/public/abusech_malwarebazaar.py:21-143](), [plugins/feeds/public/phishtank.py:13-66]()

## Available Feed Tasks

YETI includes numerous built-in Feed Tasks that ingest threat intelligence from various sources:

| Feed Task | Description | Observable Types | Source URL |
| --- | --- | --- | --- |
| UrlHaus | Malicious URLs used for malware distribution | URL | urlhaus.abuse.ch |
| AbuseCHMalwareBazaaar | Malware hashes and metadata | File, MD5, SHA1, SHA256, etc. | bazaar.abuse.ch |
| HybridAnalysis | Malware analysis data | File, Hashes, Domains | hybrid-analysis.com |
| FeodoTrackerIPBlockList | C2 server IP addresses | IPv4 | feodotracker.abuse.ch |
| PhishTank | Phishing URLs | URL | phishtank.com |
| ThreatFox | Malware hashes and network IOCs | IPv4, Hostname, URL | threatfox.abuse.ch |
| AbuseIPDB | Blocklisted IP addresses | IPv4 | abuseipdb.com |
| FutexTracker | Malicious URLs and associated data | URL, MD5, ASN | futex.re |
| SSLBlackListIP | SSL blacklist IP addresses | IPv4, URL | sslbl.abuse.ch |
| VXVaultUrl | Malicious URLs | URL | vxvault.net |
| OpenPhish | Phishing URLs | URL | openphish.com |
| AzorultTracker | Azorult malware panels | Hostname, IPv4, URL, ASN | azorult-tracker.net |
| SSLBlackListCerts | SSL fingerprints | Certificate, SHA1 | sslbl.abuse.ch |
| ETOpen | Suricata rules | Suricata rules, CVEs, Malware | emergingthreats.net |
| CisaKEV | Known exploited vulnerabilities | Vulnerability | cisa.gov |

Sources: [plugins/feeds/public/urlhaus.py:13-92](), [plugins/feeds/public/abusech_malwarebazaar.py:21-143](), [plugins/feeds/public/hybrid_analysis.py:14-191](), [plugins/feeds/public/feodo_tracker_ip_blocklist.py:12-56](), [plugins/feeds/public/phishtank.py:13-66](), [plugins/feeds/public/threatfox.py:11-102](), [plugins/feeds/public/abuseipdb.py:11-48](), [plugins/feeds/public/openphish.py:9-47]()

## Example: The UrlHaus Feed Task

Let's look at a specific example. The `UrlHaus` Feed Task fetches a CSV of malicious URLs from URLhaus:

```python
class UrlHaus(task.FeedTask):
    _defaults = {
        "frequency": timedelta(minutes=20),
        "name": "UrlHaus",
        "description": "URLhaus is a project from abuse.ch with the goal of sharing malicious URLs...",
    }
    _SOURCE: ClassVar["str"] = "https://urlhaus.abuse.ch/downloads/csv_recent/"
    _NAMES = [
        "id", "dateadded", "url", "url_status", "last_online", 
        "threat", "tags", "urlhaus_link", "reporter",
    ]

    def run(self):
        response = self._make_request(self._SOURCE, auth=None)
        if response:
            data = response.text
            # Parse CSV using pandas
            df = pd.read_csv(StringIO(data), comment="#", delimiter=",", 
                           names=self._NAMES, parse_dates=["dateadded", "last_online"],
                           header=0)
            # Filter to only new observables since last run
            df = self._filter_observables_by_time(df, "dateadded")
            # Process each row
            for _, line in df.iterrows():
                self.analyze(line)

    def analyze(self, line):
        url_str = line["url"]
        if not url_str:
            return
        # Build context dict with metadata
        context = {
            "id_urlhaus": line["id"],
            "status": line["url_status"],
            "source": self.name,
            "report": line["urlhaus_link"],
            "threat": line["threat"],
            "reporter": line["reporter"],
            "first_seen": line["dateadded"],
        }
        # Create URL observable and add context/tags
        url_obs = url.Url(value=url_str).save()
        url_obs.add_context(self.name, context)
        if line["tags"] and isinstance(line["tags"], str):
            tags = line["tags"].split(",")
            url_obs.tag(tags)
```

Sources: [plugins/feeds/public/urlhaus.py:13-92]()

## TaskManager Interaction

The `TaskManager` class is responsible for registering, scheduling, and executing Feed Tasks:

```mermaid
graph TD
    A["TaskManager.register_task(task_class)"] -->|"Store task in _store dict"| B["TaskManager._store[task_name] = task"]
    C["TaskManager.run_task(task_name, task_params)"] -->|"Get task from _store"| D["task = TaskManager.load_task(task_name)"]
    D -->|"Check if task is enabled"| E{"task.enabled?"}
    E -->|"No"| F["task.status = TaskStatus.failed\ntask.status_message = 'Task is disabled.'\ntask.save()"]
    E -->|"Yes"| G{"task.status == TaskStatus.running?"}
    G -->|"Yes"| H["task.save()\nreturn"]
    G -->|"No"| I["task.status = TaskStatus.running\ntask.save()"]
    I -->|"Try to run task"| J{"task_params.params?"}
    J -->|"Yes"| K["task.run(params=task_params.params)"]
    J -->|"No"| L["task.run()"]
    K -->|"Success"| M["task.status = TaskStatus.completed\ntask.last_run = datetime.now()\ntask.save()"]
    L -->|"Success"| M
    K -->|"Error"| N["task.status = TaskStatus.failed\ntask.status_message = str(error)\ntask.save()"]
    L -->|"Error"| N
```

The primary TaskManager methods for Feed Tasks are:

| Method | Description |
| --- | --- |
| `register_task(task_class, task_name=None)` | Registers a task class with the TaskManager |
| `run_task(task_name, task_params)` | Loads and executes a task by name |
| `load_task(task_name)` | Loads a task from the database |

Sources: [core/taskmanager.py:8-111]()

## Creating a Custom Feed Task

To create a custom Feed Task, create a Python class that extends `task.FeedTask`:

1. Create a file in `plugins/feeds/public/` or `plugins/feeds/private/`
2. Import required modules
3. Define your Feed Task class with `_defaults` and `_SOURCE`
4. Implement the `run()` and `analyze()` methods
5. Register the task with TaskManager

Example template:

```python
from datetime import timedelta
from typing import ClassVar

from core import taskmanager
from core.schemas import task
from core.schemas.observables import observable_type

class MyCustomFeed(task.FeedTask):
    _defaults = {
        "frequency": timedelta(hours=1),
        "name": "MyCustomFeed",
        "description": "Custom feed that ingests data from example.com",
    }
    
    _SOURCE: ClassVar["str"] = "https://example.com/api/feed"
    
    def run(self):
        response = self._make_request(self._SOURCE)
        if response:
            data = response.json()  # Adjust based on response format
            for item in data:
                self.analyze(item)
    
    def analyze(self, item):
        # Extract data from item
        value = item["value"]
        
        # Create context information
        context = {
            "source": self.name,
            "first_seen": item.get("timestamp"),
            # Add other relevant fields
        }
        
        # Create and tag the observable
        observable = observable_type.ObservableType(value=value).save()
        observable.add_context(self.name, context)
        observable.tag(["tag1", "tag2"])

# Register the task
taskmanager.TaskManager.register_task(MyCustomFeed)
```

Sources: [plugins/feeds/public/urlhaus.py:13-92](), [plugins/feeds/public/phishtank.py:13-66](), [plugins/feeds/public/openphish.py:9-47]()

## Common Feed Task Patterns

### Filtering by Time

Most Feed Tasks filter data to process only new items since the last run:

```python
df = self._filter_observables_by_time(df, "timestamp_field")
```

### Adding Context and Tags

Feed Tasks add metadata as context and categorize observables with tags:

```python
context = {
    "source": self.name,
    "first_seen": first_seen,
    "threat_type": threat_type,
}

tags = ["malware", "ransomware", "c2"]

observable.add_context(self.name, context)
observable.tag(tags)
```

### Creating Relationships

Some Feed Tasks create relationships between observables:

```python
file_observable.link_to(hash_observable, "hash", self.name)
ip_observable.link_to(url_observable, "url", self.name)
```

Sources: [plugins/feeds/public/abusech_malwarebazaar.py:117-140](), [plugins/feeds/public/hybrid_analysis.py:49-188](), [plugins/feeds/public/futex_re.py:72-76]()

## Conclusion

Feed Tasks are a core component of YETI's threat intelligence ingestion system. They provide an automated way to collect, process, and store threat intelligence from a wide variety of sources. By extending the `FeedTask` class, users can create custom integrations with any threat intelligence source.

For more information on creating custom Feed Tasks, see [Creating Custom Feeds](#6.1).

Sources: [core/taskmanager.py:8-111](), [plugins/feeds/public/urlhaus.py:13-92](), [plugins/feeds/public/abusech_malwarebazaar.py:21-143](), [plugins/feeds/public/hybrid_analysis.py:14-191]()

---

# Page: Analytics Tasks

# Analytics Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/taskmanager.py](core/taskmanager.py)
- [plugins/analytics/public/circl_passive_ssl.py](plugins/analytics/public/circl_passive_ssl.py)
- [plugins/analytics/public/circl_pdns.py](plugins/analytics/public/circl_pdns.py)
- [plugins/analytics/public/macaddress_io.py](plugins/analytics/public/macaddress_io.py)
- [plugins/analytics/public/malshare.py](plugins/analytics/public/malshare.py)
- [plugins/analytics/public/passive_total.py](plugins/analytics/public/passive_total.py)
- [plugins/analytics/public/random_analytics.py](plugins/analytics/public/random_analytics.py)
- [plugins/analytics/public/shodan_api.py](plugins/analytics/public/shodan_api.py)
- [plugins/analytics/public/virustotal_api.py](plugins/analytics/public/virustotal_api.py)
- [plugins/feeds/public/abusech_malwarebazaar.py](plugins/feeds/public/abusech_malwarebazaar.py)
- [plugins/feeds/public/abuseipdb.py](plugins/feeds/public/abuseipdb.py)
- [plugins/feeds/public/azorult-tracker.py](plugins/feeds/public/azorult-tracker.py)
- [plugins/feeds/public/cisa_kev.py](plugins/feeds/public/cisa_kev.py)
- [plugins/feeds/public/deprecated/benkowcc.py](plugins/feeds/public/deprecated/benkowcc.py)
- [plugins/feeds/public/et_open.py](plugins/feeds/public/et_open.py)
- [plugins/feeds/public/misp.py](plugins/feeds/public/misp.py)
- [plugins/feeds/public/random.py](plugins/feeds/public/random.py)
- [plugins/feeds/public/threatfox.py](plugins/feeds/public/threatfox.py)

</details>



Analytics Tasks in YETI (Your Everyday Threat Intelligence) are specialized components that enrich existing observables with additional context and intelligence. Unlike [Feed Tasks](#4.1) which ingest new data into the system, Analytics Tasks operate on observables already present in the database, augmenting them with new information, creating relationships between observables, and deriving new observables from existing ones.

## Task Structure and Inheritance 

Analytics Tasks in YETI follow a specific inheritance pattern and require certain components to function properly.

```mermaid
classDiagram
    class Task {
        +name: str
        +group: str
        +description: str
        +status: TaskStatus
        +enabled: bool
        +type: TaskType
        +last_run: datetime
        +_defaults: dict
        +run()
    }
    
    class OneShotTask {
        +acts_on: list[ObservableType]
        +each(observable)
        +run()
    }
    
    class AnalyticsTask {
        +frequency: timedelta
        +acts_on: list[ObservableType]
        +each(observable)
        +run()
    }
    
    Task <|-- OneShotTask
    Task <|-- AnalyticsTask
    
    AnalyticsTask <|-- CirclPassiveSSLSearchIP
    AnalyticsTask <|-- MacAddressIo
    AnalyticsTask <|-- CirclPDNSApiQuery 
    AnalyticsTask <|-- PrintDomains
    
    OneShotTask <|-- VTFileIPContacted
    OneShotTask <|-- VTFileUrlContacted
    OneShotTask <|-- VTDomainContacted
    OneShotTask <|-- VTFileReport
    OneShotTask <|-- MalshareQuery
    OneShotTask <|-- ShodanQuery
    OneShotTask <|-- PassiveTotalPassiveDNS
    OneShotTask <|-- PrintDomain
```

Sources: [plugins/analytics/public/virustotal_api.py:145-305](), [plugins/analytics/public/circl_passive_ssl.py:61-94](), [plugins/analytics/public/random_analytics.py:10-36](), [plugins/analytics/public/malshare.py:46-104](), [plugins/analytics/public/shodan_api.py:30-67](), [plugins/analytics/public/passive_total.py:83-241](), [plugins/analytics/public/macaddress_io.py:56-145]()

There are two main types of analytics tasks:

1. **OneShotTask**: Executed on-demand for immediate analysis of specific observables.
2. **AnalyticsTask**: Scheduled to run periodically (defined by a frequency) on all observables of specified types.

Both task types define which observable types they can act on using the `acts_on` attribute and implement an `each` method that processes individual observables.

## Task Registration and Execution Flow

Analytics Tasks must be registered with the TaskManager to be available for execution. The task execution flow is handled by the TaskManager.

```mermaid
sequenceDiagram
    participant User as "User/API Client"
    participant API as "API Layer"
    participant TM as "TaskManager"
    participant AT as "Analytics Task"
    participant DB as "ArangoDB"
    participant ES as "External Service"
    
    User->>API: Request Analytics Task execution
    API->>TM: run_task(task_name, params)
    TM->>TM: load_task(task_name)
    TM->>AT: run(params)
    
    alt OneShotTask
        AT->>DB: Get observables
        DB->>AT: Return observables
        loop For each observable
            AT->>AT: each(observable)
            AT->>ES: API request
            ES->>AT: Return data
            AT->>DB: Update observable (context/tags)
            AT->>DB: Create relationships
        end
    else AnalyticsTask
        AT->>DB: Get observables of type acts_on
        DB->>AT: Return observables
        loop For each observable
            AT->>AT: each(observable)
            AT->>ES: API request
            ES->>AT: Return data
            AT->>DB: Update observable (context/tags)
            AT->>DB: Create relationships
        end
    end
    
    TM->>DB: Update task status
    API->>User: Return success
```

Sources: [core/taskmanager.py:64-111](), [plugins/analytics/public/virustotal_api.py:505-516]()

## Common Analytics Tasks Pattern

Most Analytics Tasks in YETI follow a common pattern for enriching observables:

1. **API Service Integration**: Connect to external threat intelligence services
2. **Data Enrichment**: Add context to observables from the service response
3. **Relationship Creation**: Create relationships between observables
4. **Tagging**: Add relevant tags to observables

```mermaid
flowchart TD
    subgraph "Analytics Task Processing"
        Start["Start: each(observable)"]
        API["Make API request to external service"]
        Process["Process response data"]
        Context["Add context to observable"]
        Tags["Add tags to observable"]
        Relations["Create relationships"]
        End["End"]
        
        Start --> API
        API --> Process
        Process --> Context
        Process --> Tags
        Process --> Relations
        Context --> End
        Tags --> End
        Relations --> End
    end
```

Sources: [plugins/analytics/public/virustotal_api.py:158-192](), [plugins/analytics/public/shodan_api.py:39-63](), [plugins/analytics/public/malshare.py:58-100]()

## Pre-configured Analytics Tasks

YETI comes with several pre-configured Analytics Tasks for common threat intelligence services:

| Task Group | Task Name | Description | Observable Types | Source File |
|------------|-----------|-------------|------------------|-------------|
| Virustotal | VT Hash Report | Perform a Virustotal query to have a report | sha256, md5, sha1 | virustotal_api.py |
| Virustotal | VT IP Contacted | Perform a Virustotal query to contacted domains by a file | sha256, md5, sha1 | virustotal_api.py |
| Virustotal | VT Urls Contacted | Perform a Virustotal query to contacted domains by a file | sha256, md5, sha1 | virustotal_api.py |
| Virustotal | VT Domain Contacted | Perform a Virustotal query to contacted domains by a file | sha256, md5, sha1 | virustotal_api.py |
| Virustotal | VT Domain Report | Perform a Virustotal query to have a report | hostname | virustotal_api.py |
| Virustotal | VT Domain Resolution | Perform a Virustotal query to have PDNS results | hostname | virustotal_api.py |
| Virustotal | VT Subdomains | Perform a Virustotal query to have subdomains | hostname | virustotal_api.py |
| Virustotal | VT Com files domain | Perform a Virustotal query to have files reffered | hostname | virustotal_api.py |
| Virustotal | VT Referrer files domain | Perform a query to have files refferer on the domain | hostname | virustotal_api.py |
| Virustotal | VT IP Resolution | Perform a query to have domains with PDNS | ipv4 | virustotal_api.py |
| Virustotal | VT IP Com files | Perform a query to have files communicating on the IP | ipv4 | virustotal_api.py |
| Virustotal | VT IP Referrer files | Perform a Virustotal query to have refferer files | ipv4 | virustotal_api.py |
| SSL Tools | Circl.lu IP to ssl certificate lookup | Perform a lookup on ssl certificates related to an ip address | ipv4 | circl_passive_ssl.py |
| PDNS | Circl.lu PDNS | Perform passive DNS lookups on domain names or ip address | hostname, ipv4 | circl_pdns.py |
| N/A | MalShare | Perform a MalShare query | sha1, sha256, md5 | malshare.py |
| N/A | Shodan | Perform a Shodan query on the IP address and extract relevant information | ipv4 | shodan_api.py |
| PassiveTotal | PassiveTotal Passive DNS | Perform passive DNS (reverse) lookups on domain names or IP addresses | hostname, ipv4 | passive_total.py |
| PassiveTotal | Get Malware | Find malware related to domain names or IP addresses | hostname, ipv4 | passive_total.py |
| PassiveTotal | Get Subdomains | Find all known subdomains | hostname | passive_total.py |
| PassiveTotal | PassiveTotal Whois | Get Whois information for a specific domain name | hostname | passive_total.py |
| PassiveTotal | PassiveTotal Reverse Whois | Find all known domain names for a specific whois field | email | passive_total.py |
| PassiveTotal | PassiveTotal Reverse NS | Find all known domain names for a specific NS server | hostname | passive_total.py |
| MacAddress.io | MacAddress Vendor lookup | Retrieve vendor details and other information regarding a given MAC address or an OUI | mac_address | macaddress_io.py |

Sources: [plugins/analytics/public/virustotal_api.py:145-516](), [plugins/analytics/public/circl_passive_ssl.py:61-94](), [plugins/analytics/public/circl_pdns.py:35-62](), [plugins/analytics/public/malshare.py:46-104](), [plugins/analytics/public/shodan_api.py:30-67](), [plugins/analytics/public/passive_total.py:83-241](), [plugins/analytics/public/macaddress_io.py:56-145]()

## Example: VirusTotal Analytics

VirusTotal Analytics Tasks are a good example of how Analytics Tasks function in YETI. Here's a simplified overview of what they do:

```mermaid
flowchart TD
    subgraph "VirusTotal Tasks"
        direction LR
        VTFileReport["VTFileReport (Hash)"]
        VTDomainReport["VTDomainReport (Domain)"]
        VTIPResolution["VTIPResolution (IP)"]
        VTDomainRes["VTDomainResolution (Domain)"]
        VTSubdomains["VTSubdomains (Domain)"]
        VTFC["VTFileIPContacted (File Hash)"]
        VTFU["VTFileUrlContacted (File Hash)"]
        VTFD["VTDomainContacted (File Hash)"]
    end
    
    subgraph "Observables"
        direction TB
        FileHash["File Hash (SHA256/MD5/SHA1)"]
        Domain["Domain"]
        IP["IP Address"]
        URL["URL"]
    end
    
    subgraph "External Services"
        VT["VirusTotal API"]
    end
    
    FileHash --> VTFileReport
    FileHash --> VTFC
    FileHash --> VTFU
    FileHash --> VTFD
    Domain --> VTDomainReport
    Domain --> VTDomainRes
    Domain --> VTSubdomains
    IP --> VTIPResolution
    
    VTFileReport --> VT
    VTDomainReport --> VT
    VTIPResolution --> VT
    VTDomainRes --> VT
    VTSubdomains --> VT
    VTFC --> VT
    VTFU --> VT
    VTFD --> VT
    
    VT --> IP
    VT --> Domain
    VT --> URL
    VT --> FileHash
```

Sources: [plugins/analytics/public/virustotal_api.py:145-516]()

## Analytics Task Implementation

An Analytics Task must implement the following components:

1. **Class Definition**: Inherit from `task.OneShotTask` or `task.AnalyticsTask`
2. **Defaults**: Define task metadata using the `_defaults` dictionary
3. **Observable Types**: Specify which observables the task can process using `acts_on`
4. **Processing Logic**: Implement the `each` method to process each observable

Here's a simplified example of an Analytics Task implementation:

```python
class SampleAnalyticsTask(task.OneShotTask):
    _defaults = {
        "group": "Sample",
        "name": "Sample Analytics Task",
        "description": "Perform a sample analysis on observables",
    }

    acts_on: list[ObservableType] = [ObservableType.hostname, ObservableType.ipv4]

    def each(self, observable: Observable):
        # Make request to external service
        result = self.fetch_data(observable.value)
        
        # Add context to observable
        context = {"source": "Sample Service", "data": result["data"]}
        observable.add_context("Sample Service", context)
        
        # Add tags
        if "tags" in result:
            observable.tag(result["tags"])
            
        # Create relationships
        if "related" in result:
            for related_value in result["related"]:
                related_obs = Observable(value=related_value).save()
                observable.link_to(related_obs, "related to", "Sample Service")

taskmanager.TaskManager.register_task(SampleAnalyticsTask)
```

Sources: [plugins/analytics/public/shodan_api.py:30-67](), [plugins/analytics/public/malshare.py:46-104]()

## Task Execution and Status Management

Analytics Tasks are executed by the TaskManager, which handles task loading, execution, and status updates.

```mermaid
stateDiagram-v2
    [*] --> Registered: TaskManager.register_task()
    Registered --> Running: TaskManager.run_task()
    Running --> Completed: Successful execution
    Running --> Failed: Error during execution
    Completed --> Registered: Ready for next execution
    Failed --> Registered: Ready for next attempt
```

Sources: [core/taskmanager.py:8-111]()

The TaskManager handles the following aspects of task execution:

1. **Task Registration**: Tasks are registered using `TaskManager.register_task()`
2. **Task Loading**: Tasks are loaded from the database using `TaskManager.load_task()`
3. **Task Execution**: Tasks are executed using `TaskManager.run_task()`
4. **Status Management**: Task status is updated after execution (running, completed, failed)
5. **Error Handling**: Errors during task execution are caught and reported

## Creating Custom Analytics Tasks

To create a custom Analytics Task, follow these steps:

1. Create a new Python file in the `plugins/analytics/public/` directory
2. Define a class that inherits from `task.OneShotTask` or `task.AnalyticsTask`
3. Define the `_defaults` dictionary with task metadata
4. Specify which observable types the task can process using `acts_on`
5. Implement the `each` method to process each observable
6. Register the task with the TaskManager using `TaskManager.register_task()`

## Conclusion

Analytics Tasks are a powerful component of the YETI platform that allow for enriching observables with additional context and intelligence. They integrate with external threat intelligence services, add context to observables, create relationships between observables, and tag observables with relevant information. By leveraging the provided Analytics Tasks and creating custom ones, you can enhance the threat intelligence capabilities of your YETI instance.

For information on how to ingest new data into YETI, see [Feed Tasks](#4.1). For exporting data from YETI, see [Export Tasks](#4.3).

---

# Page: Export Tasks

# Export Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/schemas/task.py](core/schemas/task.py)
- [core/schemas/template.py](core/schemas/template.py)
- [core/web/apiv2/tag.py](core/web/apiv2/tag.py)
- [core/web/apiv2/tasks.py](core/web/apiv2/tasks.py)
- [core/web/apiv2/templates.py](core/web/apiv2/templates.py)
- [plugins/exports/__init__.py](plugins/exports/__init__.py)
- [tests/core_tests/tasks.py](tests/core_tests/tasks.py)

</details>



Export Tasks in YETI provide the capability to generate formatted reports from observables in the database. These tasks filter data based on observable types and tags, then apply templates to generate output files. Export Tasks serve as the primary mechanism for extracting intelligence from YETI in a formatted manner suitable for sharing with external systems or teams.

For information about other task types in YETI, see [Task Management System](#4).

## Export Task Architecture

Export Tasks operate within YETI's task management framework, functioning as one of several task types in the system. The following diagram illustrates how Export Tasks fit into the overall YETI architecture:

```mermaid
flowchart TD
    subgraph "Export Task System"
        ET["ExportTask"] -->|"uses"| TP["Template System"]
        ET -->|"filters"| DB["ArangoDB"]
        ET -->|"generates"| FS["File Storage"]
    end

    subgraph "Database Layer"
        DB -->|"contains"| OBS["Observables"]
        DB -->|"contains"| TAGS["Tags"]
    end
    
    subgraph "Template System"
        TP -->|"renders with"| MJ["MiniJinja Engine"]
        TP -->|"loads from"| TD["Template Directory"]
    end
    
    subgraph "API Layer"
        API["API Endpoints"] -->|"create/manage"| ET
        API -->|"download"| FS
    end

    subgraph "Client"
        WEB["Web UI"] -->|"requests"| API
    end
```

Sources: [core/schemas/task.py:283-341](), [core/schemas/template.py:14-64]()

## Export Task Components

### ExportTask Class

The `ExportTask` class extends the base `Task` class and is specifically designed for generating exports based on template rendering. It has the following key attributes:

| Attribute | Type | Description |
|-----------|------|-------------|
| `type` | TaskType.export | Task type identifier |
| `include_tags` | list[str] | Tags that observables must have to be included |
| `exclude_tags` | list[str] | Tags that observables must not have to be included |
| `ignore_tags` | list[str] | Tags that are ignored for filtering purposes |
| `fresh_tags` | bool | Whether to only include observables with fresh tags |
| `acts_on` | list[ObservableTypes] | Types of observables to export |
| `template_name` | str | Name of the template to use for rendering |
| `file_name` | str | Name of the output file (derived from task name) |

Sources: [core/schemas/task.py:283-299]()

### Template System

Templates are used to format the output of Export Tasks. The `Template` class provides the following functionality:

- Storage of template content in Jinja2 format
- Rendering of templates with observable data
- File system operations for template management

Templates are stored in the directory specified by the `template_dir` configuration parameter (default: `/opt/yeti/templates`).

Sources: [core/schemas/template.py:14-64]()

### File Storage

Generated exports are stored using the configured file storage client. The default path for exports is defined by the `export_path` configuration parameter (default: `/opt/yeti/exports`). The file storage system handles:

- Saving generated reports
- Retrieving reports for download via API
- Managing export file names and paths

Sources: [core/schemas/task.py:25-27](), [core/schemas/task.py:320-322]()

## Export Task Workflow

The following diagram illustrates the workflow of an Export Task from creation to execution and report generation:

```mermaid
sequenceDiagram
    participant User
    participant API as "API Layer"
    participant TM as "Task Manager"
    participant ET as "Export Task"
    participant DB as "Database"
    participant TP as "Template"
    participant FS as "File Storage"

    User->>API: Create Export Task
    API->>ET: Save Export Task definition
    
    Note over User,FS: Task Execution
    User->>API: Trigger task execution
    API->>TM: Run task
    TM->>ET: Execute run() method
    
    ET->>DB: Query observables with filters
    DB->>ET: Return filtered observables
    
    ET->>TP: Find template by name
    TP->>ET: Return template
    
    ET->>TP: Render template with observables
    TP->>ET: Return rendered output
    
    ET->>FS: Store rendered output
    
    Note over User,FS: Report Retrieval
    User->>API: Request export content
    API->>ET: Get file_contents
    ET->>FS: Retrieve file
    FS->>ET: Return file content
    ET->>API: Return content
    API->>User: Download file
```

Sources: [core/schemas/task.py:299-322](), [core/web/apiv2/tasks.py:114-126]()

## Tag Filtering System

Export Tasks provide a sophisticated filtering system that allows you to select observables based on their tags. The filtering options work as follows:

### Filter Parameters

| Parameter | Description |
|-----------|-------------|
| `acts_on` | List of observable types to include (e.g., "hostname", "ipv4") |
| `include_tags` | Observables must have ALL of these tags to be included |
| `exclude_tags` | Observables with ANY of these tags will be excluded |
| `ignore_tags` | Observables with ONLY these tags will be excluded |
| `fresh_tags` | If True, only include observables with tags that are not expired |

### Filtering Logic

1. First, filter by observable type using `acts_on`
2. If `include_tags` is provided, only include observables that have ALL those tags
3. If `exclude_tags` is provided, exclude any observables that have ANY of those tags
4. If `ignore_tags` is provided, exclude observables that ONLY have those tags (and no others)
5. If `fresh_tags` is True, only include observables whose tags are not expired

This allows for complex queries like "all hostname observables tagged with 'c2' but not with 'exclude'" or "all observable types except those only tagged with 'legit'".

Sources: [core/schemas/task.py:324-341](), [tests/core_tests/tasks.py:301-351]()

## API Endpoints for Export Tasks

YETI provides the following API endpoints for interacting with Export Tasks:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v2/tasks/export/new` | POST | Create a new Export Task |
| `/api/v2/tasks/export/{export_name}` | PATCH | Update an existing Export Task |
| `/api/v2/tasks/export/{export_id}/content` | GET | Download the latest export content |
| `/api/v2/tasks/export/{export_name}` | DELETE | Delete an Export Task |
| `/api/v2/tasks/{task_name}/run` | POST | Trigger execution of the task |
| `/api/v2/tasks/{task_name}/toggle` | POST | Toggle the enabled status of the task |
| `/api/v2/tasks/search` | POST | Search for tasks (including Export Tasks) |

Sources: [core/web/apiv2/tasks.py:43-138]()

## Template System

Templates are a crucial component of the Export system, providing the formatting for exported data. YETI uses the MiniJinja templating engine to render templates.

### Template Management

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v2/templates/search` | POST | Search for available templates |
| `/api/v2/templates/render` | POST | Render a template with specific observables |

Templates are stored as `.jinja2` files in the configured template directory and can be created, updated, or deleted through the API.

Sources: [core/web/apiv2/templates.py:47-114](), [core/schemas/template.py:22-34]()

## Export Task Creation and Execution Flow

The following diagram illustrates how Export Tasks are created and executed in YETI:

```mermaid
graph TD
    subgraph "Create Export Task"
        A["Create Template"] -->|"save()"| B["Template stored in filesystem"]
        C["Create ExportTask"] -->|"reference"| B
        C -->|"save()"| D["ExportTask stored in database"]
    end

    subgraph "Execute Export Task"
        E["Trigger task execution"] -->|"run_task()"| F["Task Manager"]
        F -->|"run()"| G["ExportTask.run()"]
        G -->|"get_tagged_data()"| H["Query observables with filters"]
        H -->|"return observables"| I["Retrieve template"]
        I -->|"render()"| J["Render template with data"]
        J -->|"put_file()"| K["Save to storage"]
    end

    subgraph "Retrieve Export"
        L["Request export content"] -->|"file_contents"| M["Retrieve from storage"]
        M -->|"return as download"| N["User receives file"]
    end
```

Sources: [core/schemas/task.py:299-322](), [core/web/apiv2/tasks.py:79-126]()

## Example Export Task Configuration

An Export Task is typically configured with the following parameters:

```
{
  "name": "Daily C2 Report",
  "acts_on": ["hostname", "ipv4", "url"],
  "template_name": "c2_report",
  "include_tags": ["c2"],
  "exclude_tags": ["benign", "false_positive"],
  "ignore_tags": ["legacy"],
  "fresh_tags": true,
  "enabled": true,
  "frequency": {"days": 1}
}
```

This configuration would create an Export Task that:
1. Runs daily (frequency of 1 day)
2. Selects hostname, IPv4, and URL observables
3. Includes only observables tagged with "c2"
4. Excludes observables tagged with "benign" or "false_positive"
5. Ignores observables that only have the "legacy" tag
6. Only includes observables with non-expired tags
7. Uses the "c2_report" template to format the output

Sources: [core/schemas/task.py:283-299](), [tests/core_tests/tasks.py:245-262]()

---

# Page: Event System

# Event System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/events/__init__.py](core/events/__init__.py)
- [core/events/consumers.py](core/events/consumers.py)
- [core/events/producer.py](core/events/producer.py)
- [core/logger.py](core/logger.py)
- [core/schemas/__init__.py](core/schemas/__init__.py)
- [core/web/apiv2/bloom.py](core/web/apiv2/bloom.py)
- [core/web/webapp.py](core/web/webapp.py)
- [plugins/analytics/public/dockerhub.py](plugins/analytics/public/dockerhub.py)
- [plugins/events/private/.gitignore](plugins/events/private/.gitignore)
- [plugins/events/private/README.md](plugins/events/private/README.md)
- [plugins/events/private/__init__.py](plugins/events/private/__init__.py)
- [plugins/events/public/__init__.py](plugins/events/public/__init__.py)
- [plugins/events/public/dockerhub.py](plugins/events/public/dockerhub.py)
- [tests/apiv2/bloom.py](tests/apiv2/bloom.py)
- [tests/core_tests/events.py](tests/core_tests/events.py)
- [yeti.conf.sample](yeti.conf.sample)

</details>



The Event System in YETI provides a real-time event-driven architecture for processing changes and actions within the platform. It enables asynchronous processing of various operations, allowing the system to react to changes in data without blocking the main application flow.

## Purpose and Scope

The Event System handles:
- Object creation, modification, and deletion events
- Relationship (link) creation events between objects
- Tag application events
- Custom event processing through task plugins

This document focuses on the event system architecture and implementation. For information about specific task types that can be triggered by events, see [Task Management System](#4).

Sources: [core/events/producer.py](), [core/events/consumers.py]()

## Event System Architecture

The YETI Event System follows a publisher-subscriber pattern with Redis as the message broker. The architecture consists of three main components: producers, a message queue, and consumers.

### Event System Overview

```mermaid
graph TD
    subgraph "YETI Application"
        YetiObject["YetiObject Operations\n(Create/Update/Delete)"]
        Producer["EventProducer"]
        EventTasks["Event Tasks"]
    end
    
    subgraph "Message Broker"
        RedisQueue["Redis Queue\n(events/logs)"]
    end
    
    subgraph "Event Processing"
        Consumer["EventConsumer"]
        Worker["Worker Process"]
    end
    
    YetiObject -->|"Triggers"| Producer
    Producer -->|"Publishes to"| RedisQueue
    RedisQueue -->|"Consumed by"| Consumer
    Consumer -->|"Runs in"| Worker
    Worker -->|"Executes"| EventTasks
    EventTasks -->|"Processes"| YetiObject
```

Sources: [core/events/producer.py](), [core/events/consumers.py]()

### Event Flow Sequence

```mermaid
sequenceDiagram
    participant YO as "YetiObject (Observable, Entity, etc.)"
    participant EP as "EventProducer"
    participant RQ as "Redis Queue"
    participant EC as "EventConsumer"
    participant ET as "EventTask"

    YO->>YO: Create/Update/Delete
    Note over YO: Object lifecycle event occurs
    YO->>EP: Trigger event
    EP->>EP: Create EventMessage
    EP->>RQ: Publish event message
    Note over RQ: Message stored in queue
    RQ->>EC: Consume event message
    EC->>EC: Parse message
    EC->>ET: Match event to task pattern
    Note over ET: Pattern matching (e.g., "new:observable:hostname")
    ET->>YO: Process event (enrichment, linking, etc.)
```

Sources: [core/events/producer.py:94-112](), [core/events/consumers.py:73-116]()

## Message Types

The Event System handles several types of messages, all encapsulated in the `EventMessage` class.

### Event Message Structure

```mermaid
classDiagram
    EventMessage --> EventTypes : contains
    EventTypes <|-- ObjectEvent
    EventTypes <|-- LinkEvent
    EventTypes <|-- TagEvent
    
    class EventMessage {
        +timestamp: datetime
        +event: EventTypes
    }
    
    class ObjectEvent {
        +type: EventType (new/update/delete)
        +yeti_object: YetiObject
        +event_message: str
    }
    
    class LinkEvent {
        +type: EventType
        +source_object: YetiObject
        +target_object: YetiObject
        +link_type: str
        +link_source_event: str
        +link_target_event: str
    }
    
    class TagEvent {
        +type: EventType
        +tagged_object: YetiObject
        +tag_object: TagObject
        +tag_message: str
    }
```

Sources: [tests/core_tests/events.py:26-98]()

## Event Configuration

The Event System has several configuration options defined in the YETI configuration file (`yeti.conf`).

### Configuration Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `memory_limit` | Maximum memory allocated for the events queue (in MiB) | 64 |
| `keep_ratio` | Percentage of events to keep when memory limit is reached | 0.9 |
| `consumers_concurrency` | Number of concurrent consumer processes | CPU count |

Example configuration from `yeti.conf`:

```
[events]
# Define in MiB the maximum allocated memory for events queue
memory_limit = 64
# When memory limit is reached, the oldest events will be dropped
# and will keep <keep_ratio> events.
keep_ratio = 0.9
# if concurrency is not defined, defaults to multiprocessing.cpu_count
consumers_concurrency = 2
```

Sources: [yeti.conf.sample:108-115](), [core/events/producer.py:10-112]()

## Event Producer

The Event Producer is responsible for creating and publishing events to the Redis queue. It's implemented in the `EventProducer` class.

### Key Features

- Publishes events to different channels (events, logs)
- Implements memory management to prevent queue overflow
- Automatically trims the oldest events when memory limits are reached

```mermaid
graph TD
    Application["Application Code"] -->|"Call to publish_event()"| Producer["EventProducer"]
    Producer -->|"Create EventMessage"| Message["EventMessage"]
    Producer -->|"Check memory usage"| Memory["Memory Management"]
    Memory -->|"Trim if needed"| Queue["Redis Queue"]
    Producer -->|"Publish message"| Queue
```

Sources: [core/events/producer.py:14-112](), [tests/core_tests/events.py:91-135]()

## Event Consumer

The Event Consumer processes events from the Redis queue. It runs as separate worker processes to handle events concurrently.

### Consumer Architecture

```mermaid
graph TD
    RedisQueue["Redis Queue"] -->|"Pull messages"| Consumer["EventConsumer"]
    Consumer -->|"Parse message"| EventMessage["EventMessage"]
    EventMessage -->|"Match pattern"| TaskMatcher["Task Pattern Matcher"]
    TaskMatcher -->|"Execute matching tasks"| EventTasks["EventTask instances"]
```

### Pattern Matching System

Event tasks register with patterns that determine which events they process. The pattern format is:

```
[event_type]:[object_type]:[object_subtype]
```

Where:
- `event_type`: "new", "update", or "delete"
- `object_type`: "observable", "entity", "indicator", etc.
- `object_subtype`: specific to the object type (e.g., "hostname", "ip", etc.)

Regular expressions can be used for flexible matching, as shown in the `DockerHubImageEvent` example: `"new:observable:(docker_image|container_image)"`.

Sources: [core/events/consumers.py:36-116](), [plugins/events/public/dockerhub.py:12-58]()

## Memory Management

The Event System implements memory management to prevent the Redis queue from consuming too much memory:

1. The system monitors memory usage of the queue
2. When the configured memory limit is reached, older events are trimmed
3. The `keep_ratio` setting determines what percentage of events to retain

```mermaid
graph TD
    NewEvent["New Event"] -->|"Added to"| Queue["Redis Queue"]
    Queue -->|"Check size"| MemCheck["Memory Check"]
    MemCheck -->|"Size > limit?"| Decision{"Exceeds Limit?"}
    Decision -->|"Yes"| Trim["Trim oldest events"]
    Decision -->|"No"| Done["No action"]
    Trim -->|"Keep ratio %"| Queue
```

Sources: [core/events/producer.py:80-91](), [tests/core_tests/events.py:113-135]()

## Creating Event Tasks

Event Tasks are created by extending the `EventTask` class from `core.schemas.task`. They must define an `acts_on` pattern and implement a `run` method.

### Example: DockerHub Image Event Task

```python
class DockerHubImageEvent(task.EventTask):
    _defaults = {
        "name": "DockerImageAnalyticsOnEvent",
        "description": "Fetch metadata from docker hub for a docker image",
        "acts_on": "new:observable:(docker_image|container_image)",
    }

    def run(self, message: EventMessage) -> None:
        # Process the container image
        container_image = message.event.yeti_object
        # Fetch metadata and update the object
        # ...
```

This task is triggered whenever a new Docker image observable is created in the system. It fetches metadata from Docker Hub and enriches the observable with additional context.

Sources: [plugins/events/public/dockerhub.py:12-58]()

## Running the Event Consumer

The event consumer service is started as a separate process using the command:

```
python -m core.events.consumers events
```

Command line options include:
- `--concurrency`: Number of worker processes
- `--debug`: Enable debug logging
- `type`: "events" or "logs"

The consumer service automatically registers all available event tasks and dispatches events to them based on pattern matching.

Sources: [core/events/consumers.py:163-212]()

## Integration with the Task System

The Event System integrates with YETI's Task Management System, allowing tasks to be triggered by events. Event tasks are registered with the Task Manager and are executed when matching events occur.

```mermaid
graph TD
    TaskManager["TaskManager"] -->|"Register"| EventTasks["Event Tasks"]
    EventConsumer["EventConsumer"] -->|"Find matching tasks"| TaskManager
    EventConsumer -->|"Execute"| EventTasks
    EventTasks -->|"Process"| YetiObjects["YETI Objects"]
```

Sources: [plugins/events/public/dockerhub.py:58](), [core/events/consumers.py:105-116]()

## Example Plugin Organization

The system provides a standard structure for organizing event task plugins:

- `plugins/events/public/`: Public event tasks included with YETI
- `plugins/events/private/`: Custom event tasks specific to your installation

This organization allows for clean separation between core and custom functionality.

Sources: [plugins/events/private/README.md](), [plugins/events/public/dockerhub.py]()

## Testing Events

The test suite includes tests for various event types:
- Object creation, update, and deletion events
- Link creation events
- Tag application events

These tests demonstrate how events are published and consumed, and can serve as examples for creating custom events.

Sources: [tests/core_tests/events.py:14-136]()

## Conclusion

The Event System is a core component of YETI's architecture, enabling real-time, asynchronous processing of data changes. By leveraging this system, YETI can perform complex operations like data enrichment, relationship creation, and external system integration without blocking the main application flow.

---

# Page: Threat Intelligence Integration

# Threat Intelligence Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/analytics/public/circl_passive_ssl.py](plugins/analytics/public/circl_passive_ssl.py)
- [plugins/analytics/public/circl_pdns.py](plugins/analytics/public/circl_pdns.py)
- [plugins/analytics/public/macaddress_io.py](plugins/analytics/public/macaddress_io.py)
- [plugins/analytics/public/malshare.py](plugins/analytics/public/malshare.py)
- [plugins/analytics/public/passive_total.py](plugins/analytics/public/passive_total.py)
- [plugins/analytics/public/shodan_api.py](plugins/analytics/public/shodan_api.py)
- [plugins/analytics/public/virustotal_api.py](plugins/analytics/public/virustotal_api.py)
- [plugins/feeds/public/feodo_tracker_ip_blocklist.py](plugins/feeds/public/feodo_tracker_ip_blocklist.py)
- [plugins/feeds/public/futex_re.py](plugins/feeds/public/futex_re.py)
- [plugins/feeds/public/hybrid_analysis.py](plugins/feeds/public/hybrid_analysis.py)
- [plugins/feeds/public/misp.py](plugins/feeds/public/misp.py)
- [plugins/feeds/public/openphish.py](plugins/feeds/public/openphish.py)
- [plugins/feeds/public/phishtank.py](plugins/feeds/public/phishtank.py)
- [plugins/feeds/public/sslblacklist_fingerprints.py](plugins/feeds/public/sslblacklist_fingerprints.py)
- [plugins/feeds/public/sslblacklist_ip.py](plugins/feeds/public/sslblacklist_ip.py)
- [plugins/feeds/public/urlhaus.py](plugins/feeds/public/urlhaus.py)
- [plugins/feeds/public/vxvault_url.py](plugins/feeds/public/vxvault_url.py)

</details>



## Overview

The Threat Intelligence Integration system in YETI (Your Everyday Threat Intelligence) enables the ingestion, processing, and leveraging of data from external threat intelligence sources. This system forms a core component of YETI's functionality, allowing users to centralize and analyze threat intelligence from diverse sources in a unified platform.

This page documents the architecture, components, and functionality of YETI's threat intelligence integration system. For information about Task Management, see [Task Management System](#4).

Sources: plugins/feeds/public/misp.py, plugins/analytics/public/virustotal_api.py

## Architecture

YETI's threat intelligence integration is built around two primary mechanisms:

1. **Feed Tasks**: Scheduled tasks that automatically fetch data from external sources at regular intervals, process it, and store it in the YETI database.
2. **Analytics Tasks**: On-demand tasks that enrich existing observables by querying external APIs for additional context and information.

### Diagram: Threat Intelligence Integration Architecture

```mermaid
graph TD
    subgraph "YETI Platform"
        API["YETI API"]
        TM["Task Manager"]
        DB["ArangoDB Database"]
        
        API -->|"Schedule Tasks"| TM
        TM -->|"Execute"| FT["Feed Tasks"]
        TM -->|"Execute"| AT["Analytics Tasks"]
        
        FT -->|"Create/Update"| DB
        AT -->|"Enrich"| DB
    end
    
    subgraph "External Feed Sources"
        MISP["MISP"]
        URLhaus["URLhaus"]
        HAnal["Hybrid Analysis"]
        Feodo["Feodo Tracker"]
        PhishT["PhishTank"]
        VXVault["VX Vault"]
        OpenP["OpenPhish"]
        SSLBL["SSL Blacklist"]
        Futex["Futex Tracker"]
    end
    
    subgraph "External API Services"
        VT["VirusTotal API"]
        Shodan["Shodan API"]
        CIRCL["CIRCL Passive SSL/DNS"]
        PT["PassiveTotal"]
        MS["MalShare"]
        MacAddr["MacAddress.io"]
    end
    
    FT -->|"Fetch Data"| MISP
    FT -->|"Fetch Data"| URLhaus
    FT -->|"Fetch Data"| HAnal
    FT -->|"Fetch Data"| Feodo
    FT -->|"Fetch Data"| PhishT
    FT -->|"Fetch Data"| VXVault
    FT -->|"Fetch Data"| OpenP
    FT -->|"Fetch Data"| SSLBL
    FT -->|"Fetch Data"| Futex
    
    AT -->|"Query"| VT
    AT -->|"Query"| Shodan
    AT -->|"Query"| CIRCL
    AT -->|"Query"| PT
    AT -->|"Query"| MS
    AT -->|"Query"| MacAddr
```

Sources: plugins/feeds/public/misp.py, plugins/feeds/public/urlhaus.py, plugins/feeds/public/hybrid_analysis.py, plugins/feeds/public/feodo_tracker_ip_blocklist.py, plugins/analytics/public/virustotal_api.py, plugins/analytics/public/shodan_api.py

### Task Type Hierarchy

```mermaid
classDiagram
    class YetiTask {
        +name: str
        +description: str
        +group: str
    }
    
    class FeedTask {
        +frequency: timedelta
        +run()
        +analyze(item)
        +_filter_observables_by_time()
    }
    
    class OneShotTask {
        +acts_on: list[ObservableType]
        +each(observable)
    }
    
    class AnalyticsTask {
        +acts_on: list[ObservableType]
        +each(observable)
    }
    
    YetiTask <|-- FeedTask
    YetiTask <|-- OneShotTask
    YetiTask <|-- AnalyticsTask
```

Sources: plugins/feeds/public/misp.py, plugins/analytics/public/virustotal_api.py

## Feed System

The Feed System is responsible for ingesting data from external threat intelligence sources. Each feed is implemented as a `FeedTask` subclass with the following key characteristics:

- **Frequency**: How often the feed is scheduled to run
- **Source**: The URL or endpoint from which data is retrieved
- **Processing Logic**: How the raw data is transformed into YETI observables

### Data Flow for Feed Tasks

```mermaid
sequenceDiagram
    participant TM as "Task Manager"
    participant FT as "Feed Task"
    participant ES as "External Source"
    participant DB as "YETI Database"
    
    TM->>FT: Schedule task (based on frequency)
    activate FT
    FT->>ES: Make HTTP request
    ES-->>FT: Return raw data (CSV, JSON, etc.)
    FT->>FT: Parse and filter data
    loop For each item
        FT->>FT: analyze(item)
        FT->>DB: Create/update observables
        FT->>DB: Add context information
        FT->>DB: Create relationships
        FT->>DB: Apply tags
    end
    deactivate FT
```

Sources: plugins/feeds/public/urlhaus.py, plugins/feeds/public/hybrid_analysis.py

### Common Feed Tasks

| Feed Name | Source | Description | Update Frequency |
|-----------|--------|-------------|------------------|
| MispFeed | MISP instances | Parses events from MISP instances | 1 hour |
| UrlHaus | URLhaus | Shares malicious URLs used for malware distribution | 20 minutes |
| HybridAnalysis | Hybrid Analysis | Free malware analysis service | 1 hour |
| FeodoTrackerIPBlockList | Feodo Tracker | C2 servers for Feodo/Emotet | 24 hours |
| PhishTank | PhishTank | Collaborative phishing site database | 1 hour |
| VXVaultUrl | VX Vault | Community malware URL list | 1 hour |
| OpenPhish | OpenPhish | Community phishing URL feed | 1 hour |
| SSLBlackListIP | SSL Blacklist | Potentially malicious IPs using SSL | 1 hour |
| FutexTracker | Futex Tracker | Tracker for malicious URLs | 1 hour |

Sources: plugins/feeds/public/misp.py, plugins/feeds/public/urlhaus.py, plugins/feeds/public/hybrid_analysis.py, plugins/feeds/public/feodo_tracker_ip_blocklist.py, plugins/feeds/public/phishtank.py, plugins/feeds/public/vxvault_url.py, plugins/feeds/public/openphish.py, plugins/feeds/public/sslblacklist_ip.py, plugins/feeds/public/futex_re.py

## Analytics System

The Analytics System enriches existing observables with additional information from external API services. Each analytics task is implemented as either an `OneShotTask` or `AnalyticsTask` subclass with the following characteristics:

- **Acts On**: Types of observables the task can process (e.g., IP addresses, domains, file hashes)
- **API Integration**: The external service queried for enrichment
- **Processing Logic**: How the API response is processed and linked to observables

### Data Flow for Analytics Tasks

```mermaid
sequenceDiagram
    participant User as "User/API"
    participant TM as "Task Manager"
    participant AT as "Analytics Task"
    participant API as "External API"
    participant DB as "YETI Database"
    
    User->>TM: Trigger analytics task
    activate TM
    TM->>DB: Fetch targeted observables
    DB-->>TM: Return observables
    
    loop For each observable
        TM->>AT: each(observable)
        activate AT
        AT->>API: Query API with observable value
        API-->>AT: Return enrichment data
        AT->>DB: Update observable with context
        AT->>DB: Create related observables
        AT->>DB: Create relationships
        AT->>DB: Apply tags
        deactivate AT
    end
    deactivate TM
```

Sources: plugins/analytics/public/virustotal_api.py, plugins/analytics/public/shodan_api.py

### Common Analytics Tasks

| Task Name | Acts On | API | Description |
|-----------|---------|-----|-------------|
| VTFileReport | SHA256, MD5, SHA1 | VirusTotal | File hash reports from VirusTotal |
| VTDomainReport | Hostname | VirusTotal | Domain information from VirusTotal |
| VTIPResolution | IPv4 | VirusTotal | IP resolution history from VirusTotal |
| ShodanQuery | IPv4 | Shodan | Host information from Shodan |
| CirclPassiveSSLSearchIP | IPv4 | CIRCL | SSL certificates associated with IP |
| PassiveTotalPassiveDNS | Hostname, IPv4 | PassiveTotal | Passive DNS records |
| MalshareQuery | SHA1, SHA256, MD5 | MalShare | Malware information from MalShare |
| MacAddressIo | MAC Address | MacAddress.io | Vendor details for MAC addresses |

Sources: plugins/analytics/public/virustotal_api.py, plugins/analytics/public/shodan_api.py, plugins/analytics/public/circl_passive_ssl.py, plugins/analytics/public/passive_total.py, plugins/analytics/public/malshare.py, plugins/analytics/public/macaddress_io.py

## Key Integration Details

### MISP Integration

The MISP integration allows YETI to ingest events from one or more MISP instances. The integration supports:

- Multiple MISP server configurations
- Filtering by event age
- Galaxy filtering
- Organization mapping

The implementation can be found in [plugins/feeds/public/misp.py](), which defines the `MispFeed` class that handles connection to MISP servers, authentication, and event processing.

Key excerpt from MISP integration:

```python
def get_instances(self):
    instances = {}
    for instance in yeti_config.get("misp", "instances", "").split(","):
        config = {
            "name": yeti_config.get(instance, "name") or instance,
            "galaxy_filter": yeti_config.get(instance, "galaxy_filter"),
            "days": yeti_config.get(instance, "days"),
            "organisations": {},
        }

        config["url"] = yeti_config.get(instance, "url")
        config["key"] = yeti_config.get(instance, "key")
        config["verifycert"] = yeti_config.get(instance, "verifycert")
        instances[instance] = config

    return instances
```

Sources: plugins/feeds/public/misp.py

### VirusTotal Integration

The VirusTotal integration provides extensive capabilities for enriching observables with data from VirusTotal. It defines the base `VirustotalApi` class and multiple task classes for specific use cases:

- File analysis (VTFileReport)
- Domain intelligence (VTDomainReport, VTDomainResolution)
- IP intelligence (VTIPResolution)
- Relationship discovery (VTFileUrlContacted, VTDomainContacted)

Example task workflow from [plugins/analytics/public/virustotal_api.py:287-307]():

```python
class VTFileReport(task.OneShotTask, VirustotalApi):
    _defaults = {
        "group": "Virustotal",
        "name": "VT Hash Report",
        "description": "Perform a Virustotal query to have a report.",
    }

    acts_on: list[ObservableType] = [
        ObservableType.sha256,
        ObservableType.md5,
        ObservableType.sha1,
    ]

    def each(self, observable: Observable):
        endpoint = "/files/%s" % observable.value

        result = VirustotalApi.fetch(endpoint)

        if result:
            VirustotalApi.process_file(observable, result["data"]["attributes"])
```

Sources: plugins/analytics/public/virustotal_api.py

## Configuration

Most threat intelligence integrations require configuration, typically through the YETI configuration system. Below are examples of common configuration sections:

### VirusTotal Configuration

```ini
[vt]
key=YOUR_VIRUSTOTAL_API_KEY
```

### MISP Configuration

```ini
[misp]
instances=instance1,instance2

[instance1]
name=MISP Instance 1
url=https://misp1.example.com
key=YOUR_MISP_API_KEY
verifycert=True
galaxy_filter=misp-galaxy:threat-actor,misp-galaxy:ransomware
days=30

[instance2]
name=MISP Instance 2
url=https://misp2.example.com
key=YOUR_MISP_API_KEY
verifycert=False
```

### Shodan Configuration

```ini
[shodan]
api_key=YOUR_SHODAN_API_KEY
```

Sources: plugins/analytics/public/virustotal_api.py, plugins/feeds/public/misp.py, plugins/analytics/public/shodan_api.py

## Observable Enrichment Process

When an observable is enriched through an analytics task, the following operations typically occur:

1. Context addition: Metadata from the external source is added to the observable's context
2. Tagging: Relevant tags are applied to the observable
3. Relationship creation: Links are established to other observables or entities
4. Derived observable creation: New observables may be created based on the enrichment data

### Example: VirusTotal Domain Processing

```mermaid
graph TD
    subgraph "VTDomainReport Task"
        Fetch["Fetch domain data from VirusTotal"] --> Process["Process domain data"]
        Process --> AddContext["Add context to domain observable"]
        Process --> AddTags["Add tags from VirusTotal"]
        Process --> CreateRelatedObs["Create related observables (IP addresses, other domains)"]
        CreateRelatedObs --> LinkRelated["Link related observables to original domain"]
    end
```

Sources: plugins/analytics/public/virustotal_api.py

## Common Data Formats

Different threat intelligence sources provide data in various formats. YETI's integrations handle parsing these formats:

| Source | Format | Parser |
|--------|--------|--------|
| MISP | JSON API | PyMISP library |
| URLhaus | CSV | pandas |
| Hybrid Analysis | JSON API | Direct JSON parsing |
| Feodo Tracker | CSV | pandas |
| PhishTank | CSV | pandas |
| VX Vault | Plain text | Line splitting |
| OpenPhish | Plain text | Line splitting |
| VirusTotal | JSON API | Direct JSON parsing |
| Shodan | JSON API | shodan library |

Sources: plugins/feeds/public/misp.py, plugins/feeds/public/urlhaus.py, plugins/feeds/public/hybrid_analysis.py, plugins/analytics/public/virustotal_api.py

## Extending Threat Intelligence Integration

For information on creating custom feeds and analytics tasks, see [Creating Custom Feeds](#6.1) and [Creating Custom Analytics](#6.2).

---

# Page: VirusTotal Integration

# VirusTotal Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/analytics/public/circl_passive_ssl.py](plugins/analytics/public/circl_passive_ssl.py)
- [plugins/analytics/public/circl_pdns.py](plugins/analytics/public/circl_pdns.py)
- [plugins/analytics/public/macaddress_io.py](plugins/analytics/public/macaddress_io.py)
- [plugins/analytics/public/malshare.py](plugins/analytics/public/malshare.py)
- [plugins/analytics/public/passive_total.py](plugins/analytics/public/passive_total.py)
- [plugins/analytics/public/shodan_api.py](plugins/analytics/public/shodan_api.py)
- [plugins/analytics/public/virustotal_api.py](plugins/analytics/public/virustotal_api.py)
- [plugins/feeds/public/misp.py](plugins/feeds/public/misp.py)

</details>



## Overview

The VirusTotal Integration in YETI provides comprehensive threat intelligence enrichment capabilities by leveraging VirusTotal's API services. This module enables automated querying of VirusTotal's database for information about observables such as file hashes, domains, URLs, and IP addresses. The integration extracts valuable context, creates relationships between entities, and provides malware analysis results to enhance the platform's threat intelligence capabilities.

This page documents the VirusTotal API integration architecture, available analytics tasks, and how data is processed within YETI. For information about other threat intelligence integrations, see [MISP Integration](#5.2) or [Other Threat Feeds](#5.3).

Sources: [plugins/analytics/public/virustotal_api.py:5-16]()

## Architecture

The VirusTotal integration in YETI is implemented as a set of analytics tasks that leverage a common API base class for interacting with the VirusTotal API v3.

### Integration Architecture

```mermaid
flowchart TD
    subgraph "YETI Platform"
        YetiConfig["yeti_config"] -->|"vt.key"| VTApi
        
        subgraph "VirustotalApi Base Class"
            VTApi["VirustotalApi"]
            VTApi -->|"fetch()"| VT_API[["VirusTotal API v3"]]
            VTApi -->|"process_domain()"| Process1["Domain Processing"]
            VTApi -->|"process_file()"| Process2["File Processing"]
        end
        
        subgraph "Analytics Tasks"
            VTFileIP["VTFileIPContacted"]
            VTFileUrl["VTFileUrlContacted"]
            VTDomainC["VTDomainContacted"]
            VTFileReport["VTFileReport"]
            VTDomainReport["VTDomainReport"]
            VTDomainResolution["VTDomainResolution"]
            VTSubdomains["VTSubdomains"]
            VTDomainComFile["VTDomainComFile"]
            VTDomainReferrerFile["VTDomainReferrerFile"]
            VTIPResolution["VTIPResolution"]
            VTIPComFile["VTIPComFile"]
            VTIPReferrerFile["VTIPReferrerFile"]
        end
        
        TaskManager["TaskManager"] -->|"register_task()"| Analytics
        
        Analytics -->|"inherit from"| VTApi
        Analytics --> VTFileIP
        Analytics --> VTFileUrl
        Analytics --> VTDomainC
        Analytics --> VTFileReport
        Analytics --> VTDomainReport
        Analytics --> VTDomainResolution
        Analytics --> VTSubdomains
        Analytics --> VTDomainComFile
        Analytics --> VTDomainReferrerFile
        Analytics --> VTIPResolution
        Analytics --> VTIPComFile
        Analytics --> VTIPReferrerFile
    end
    
    VT_API <-->|"API Requests/Responses"| VirusTotal["VirusTotal Service"]
```

Sources: [plugins/analytics/public/virustotal_api.py:13-47](), [plugins/analytics/public/virustotal_api.py:505-516]()

### Core Components

The integration consists of the following key components:

1. **VirustotalApi Base Class**: Provides common functionality for API interaction and data processing.
2. **Analytics Task Classes**: Task implementations for different VirusTotal data enrichment operations.
3. **TaskManager Registration**: Tasks are registered with YETI's TaskManager for execution.
4. **Observable Processing**: Methods for processing different types of observables and extracting relevant information.

Sources: [plugins/analytics/public/virustotal_api.py:16-143]()

## Configuration

The VirusTotal integration requires an API key to authenticate requests to the VirusTotal service.

### API Key Configuration

The VirusTotal API key must be configured in the YETI configuration under the `vt` section:

```
[vt]
key = your_virustotal_api_key
```

This key is accessed in the code through:

```python
header = {"X-Apikey": yeti_config.get("vt", "key")}
```

### Rate Limits

The integration uses VirusTotal's public API, which has a limit of up to **3 requests per minute**. The code includes a TODO note about implementing a mechanism to prevent exceeding this limit, as it could lead to API key deactivation.

Sources: [plugins/analytics/public/virustotal_api.py:16-47]()

## Analytics Tasks

The VirusTotal integration provides a comprehensive set of analytics tasks that operate on different types of observables. These tasks are implemented as OneShotTask classes that inherit from the VirustotalApi base class.

### Task Classification by Observable Type

| Observable Type | Task Name | Description |
|---|---|---|
| **File Hashes** (SHA256, MD5, SHA1) | VTFileIPContacted | Find IPs contacted by a file |
| | VTFileUrlContacted | Find URLs contacted by a file |
| | VTDomainContacted | Find domains contacted by a file |
| | VTFileReport | Get a VirusTotal report for a file hash |
| **Domains** (Hostname) | VTDomainReport | Get a VirusTotal report for a domain |
| | VTDomainResolution | Get DNS resolution history for a domain |
| | VTSubdomains | Find subdomains of a domain |
| | VTDomainComFile | Find files communicating with a domain |
| | VTDomainReferrerFile | Find files referencing a domain |
| **IP Addresses** (IPv4) | VTIPResolution | Find domains resolving to an IP |
| | VTIPComFile | Find files communicating with an IP |
| | VTIPReferrerFile | Find files referencing an IP |

Sources: [plugins/analytics/public/virustotal_api.py:145-502]()

### File Hash Analytics Tasks

```mermaid
graph TD
    subgraph "File Hash Analytics Tasks"
        FileHash["SHA256/MD5/SHA1"] --> VTFileReport["VTFileReport"]
        FileHash --> VTFileIPContacted["VTFileIPContacted"]
        FileHash --> VTFileUrlContacted["VTFileUrlContacted"]
        FileHash --> VTDomainContacted["VTDomainContacted"]
        
        VTFileReport -->|"Adds context"| FileDetails["File Details\n- Detection stats\n- First/Last seen\n- Magic\n- Names"]
        VTFileReport -->|"Creates relationships"| OtherHashes["Other Hash Formats"]
        
        VTFileIPContacted -->|"Creates relationships"| IPs["IP Addresses"]
        VTFileIPContacted -->|"Links to"| ASN["ASN Information"]
        
        VTFileUrlContacted -->|"Creates relationships"| URLs["URLs Contacted"]
        
        VTDomainContacted -->|"Creates relationships"| Domains["Domains Contacted"]
    end
```

Sources: [plugins/analytics/public/virustotal_api.py:145-306]()

### Domain Analytics Tasks

```mermaid
graph TD
    subgraph "Domain Analytics Tasks"
        Domain["Hostname"] --> VTDomainReport["VTDomainReport"]
        Domain --> VTDomainResolution["VTDomainResolution"]
        Domain --> VTSubdomains["VTSubdomains"]
        Domain --> VTDomainComFile["VTDomainComFile"]
        Domain --> VTDomainReferrerFile["VTDomainReferrerFile"]
        
        VTDomainReport -->|"Adds context"| DomainInfo["Domain Info\n- WHOIS\n- Tags\n- Reputation\n- SSL Certificate"]
        VTDomainReport -->|"Creates relationships"| DNSRecords["A/MX/SOA/NS Records"]
        
        VTDomainResolution -->|"Creates relationships"| ResolutionHistory["IP Resolution History"]
        
        VTSubdomains -->|"Creates relationships"| Subdomains["Subdomains"]
        
        VTDomainComFile -->|"Creates relationships"| ComFiles["Communicating Files"]
        
        VTDomainReferrerFile -->|"Creates relationships"| RefFiles["Referrer Files"]
    end
```

Sources: [plugins/analytics/public/virustotal_api.py:309-424]()

### IP Address Analytics Tasks

```mermaid
graph TD
    subgraph "IP Address Analytics Tasks"
        IP["IPv4"] --> VTIPResolution["VTIPResolution"]
        IP --> VTIPComFile["VTIPComFile"]
        IP --> VTIPReferrerFile["VTIPReferrerFile"]
        
        VTIPResolution -->|"Creates relationships"| ResolvingDomains["Domains Resolving to IP"]
        
        VTIPComFile -->|"Creates relationships"| CommunicatingFiles["Files Communicating with IP"]
        
        VTIPReferrerFile -->|"Creates relationships"| ReferrerFiles["Files Referencing IP"]
    end
```

Sources: [plugins/analytics/public/virustotal_api.py:426-502]()

## Data Processing

The VirusTotal integration processes different types of data returned by the VirusTotal API and enriches YETI's observables with this information.

### Domain Processing

When processing domain information, the integration:

1. Extracts WHOIS information and adds it to the domain context
2. Creates relationships with IP addresses found in DNS records
3. Creates relationships with other hostnames found in DNS records
4. Adds context information about domain reputation
5. Adds tags from VirusTotal to the domain
6. Adds context about popularity rankings
7. Adds context about analysis statistics
8. Adds context about SSL certificates

Sources: [plugins/analytics/public/virustotal_api.py:49-107]()

### File Processing

When processing file information, the integration:

1. Adds detection statistics from antivirus engines
2. Adds file magic information
3. Adds first seen and last seen dates
4. Adds file names
5. Creates relationships with other hash formats (MD5, SHA1, SHA256)
6. Adds tags from VirusTotal to the file
7. Adds context about analysis results

Sources: [plugins/analytics/public/virustotal_api.py:109-142]()

### Data Flow Example: Domain Report

```mermaid
sequenceDiagram
    participant YetiTask as "VTDomainReport Task"
    participant VTApi as "VirustotalApi"
    participant VTService as "VirusTotal API"
    participant DB as "YETI Database"
    
    YetiTask->>VTApi: fetch("/domains/{domain}")
    VTApi->>VTService: GET Request with API Key
    VTService-->>VTApi: Domain Information JSON
    VTApi->>VTApi: process_domain(domain, attributes)
    
    VTApi->>DB: Create/Update A Record Relationships
    VTApi->>DB: Create/Update MX Record Relationships
    VTApi->>DB: Create/Update SOA Record Relationships
    VTApi->>DB: Create/Update NS Record Relationships
    VTApi->>DB: Add Tags to Domain
    VTApi->>DB: Add Context to Domain (VirusTotalDomainInfo)
```

Sources: [plugins/analytics/public/virustotal_api.py:309-326]()

## Usage and Integration with YETI Tasks

The VirusTotal analytics tasks in YETI are registered with the TaskManager and can be executed on demand for specific observables or scheduled to run automatically.

### Task Registration

All VirusTotal tasks are registered with the TaskManager at the end of the module:

```python
taskmanager.TaskManager.register_task(VTFileIPContacted)
taskmanager.TaskManager.register_task(VTFileUrlContacted)
# ... and so on for all 12 tasks
```

Sources: [plugins/analytics/public/virustotal_api.py:505-516]()

### Task Execution

Tasks can be executed:

1. **On demand**: Through the YETI UI by selecting an observable and running a specific VirusTotal task
2. **Automatically**: By setting up scheduled tasks that run on matching observables

### Observable Enrichment

The primary purpose of the VirusTotal integration is to enrich observables in YETI with additional context and relationships. This enrichment improves threat intelligence capabilities by:

1. Providing malware detection statistics
2. Identifying relationships between different observables
3. Adding reputation and contextual information
4. Creating a more comprehensive view of the threat landscape

## Comparison with Other Integrations

YETI includes integrations with various threat intelligence sources besides VirusTotal. Here's how they compare:

| Integration | Focus | Data Type | YETI Implementation |
|---|---|---|---|
| VirusTotal | Malware detection, file analysis, domain/IP reputation | Files, Domains, IPs, URLs | Analytics Tasks |
| MISP | Threat sharing platform, events, attributes | Various observables | Feed Task |
| PassiveTotal | DNS records, WHOIS, infrastructure | Domains, IPs | Analytics Tasks |
| Shodan | Internet-connected devices, services | IP addresses | Analytics Task |
| Malshare | Malware samples | File hashes | Analytics Task |
| CIRCL PDNS | Passive DNS | Domains, IPs | Analytics Task |

Sources: [plugins/feeds/public/misp.py:14-187](), [plugins/analytics/public/passive_total.py:15-241](), [plugins/analytics/public/shodan_api.py:13-66](), [plugins/analytics/public/malshare.py:12-103](), [plugins/analytics/public/circl_pdns.py:12-62]()

## Conclusion

The VirusTotal Integration in YETI provides a powerful set of tools for enriching threat intelligence data with information from VirusTotal's extensive database. By implementing a variety of analytics tasks, the integration enables comprehensive analysis of different observable types and creates meaningful relationships between them. The modular architecture allows for easy extension and customization, while the standardized processing methods ensure consistent data enrichment.

This integration significantly enhances YETI's threat intelligence capabilities by providing malware detection statistics, contextual information, and relationship mapping, making it a valuable tool for security analysts and threat intelligence teams.

---

# Page: MISP Integration

# MISP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/analytics/public/circl_passive_ssl.py](plugins/analytics/public/circl_passive_ssl.py)
- [plugins/analytics/public/circl_pdns.py](plugins/analytics/public/circl_pdns.py)
- [plugins/analytics/public/macaddress_io.py](plugins/analytics/public/macaddress_io.py)
- [plugins/analytics/public/malshare.py](plugins/analytics/public/malshare.py)
- [plugins/analytics/public/passive_total.py](plugins/analytics/public/passive_total.py)
- [plugins/analytics/public/shodan_api.py](plugins/analytics/public/shodan_api.py)
- [plugins/analytics/public/virustotal_api.py](plugins/analytics/public/virustotal_api.py)
- [plugins/feeds/public/misp.py](plugins/feeds/public/misp.py)

</details>



This document provides technical details about the integration between YETI (Your Everyday Threat Intelligence) platform and MISP (Malware Information Sharing Platform & Threat Sharing). It covers the configuration, architecture, and implementation of the MISP feed in YETI, which allows for automated ingestion of threat intelligence from one or more MISP instances.

## Overview

MISP is an open-source threat intelligence platform for gathering, sharing, storing, and correlating Indicators of Compromise (IoCs) of targeted attacks, threat intelligence, financial fraud information, vulnerability information, and more. The MISP integration in YETI enables automated collection of threat intelligence from MISP instances and its incorporation into YETI's data model.

## Architecture

### MISP Integration in YETI System Context

```mermaid
graph TD
    Client["YETI Client"] -->|"Query observables"| API["YETI API"]
    API -->|"Query/Update"| DB["ArangoDB"]
    API -->|"Schedule tasks"| TM["Task Manager"]
    TM -->|"Schedule"| MispFeed["MispFeed Task"]
    MispFeed -->|"Connect via PyMISP"| MISP1["MISP Instance 1"]
    MispFeed -->|"Connect via PyMISP"| MISP2["MISP Instance 2"]
    MispFeed -->|"Connect via PyMISP"| MISP3["MISP Instance n"]
    MispFeed -->|"Create/Update"| DB
    
    subgraph "YETI Platform"
        API
        DB
        TM
        MispFeed
    end
    
    subgraph "External MISP Instances"
        MISP1
        MISP2
        MISP3
    end
```

Sources: [plugins/feeds/public/misp.py]()

### MISP Feed Implementation

```mermaid
classDiagram
    class TaskManager {
        +register_task(Task)
    }
    
    class task.FeedTask {
        +frequency: timedelta
        +name: string
        +description: string
        +source: string
        +last_run: datetime
        +run()
    }
    
    class MispFeed {
        +frequency: timedelta(hours=1)
        +name: "MispFeed"
        +description: "Parses events from a given MISP instance"
        +source: "MISP"
        +get_instances()
        +get_organisations(instance)
        +get_all_events(instance)
        +get_last_events(instance)
        +get_event(instance, from_date, to_date)
        +run()
        +analyze(event, instance)
        +_add_attribute(instance, attribute, context, tags)
        +decompose_weeks(start_day, last_day)
        +_add_tag(obs, instance, attribute)
    }
    
    class PyMISP {
        +search(date_from, date_to)
        +organisations(scope)
    }
    
    task.FeedTask <|-- MispFeed
    MispFeed --> PyMISP : uses
    TaskManager --> MispFeed : registers
```

Sources: [plugins/feeds/public/misp.py:14-187]()

## Configuration

The MISP integration is configured in YETI's main configuration file. It supports multiple MISP instances, each with its own configuration settings.

### Configuration Parameters

| Parameter | Description |
|-----------|-------------|
| `misp.instances` | Comma-separated list of MISP instance names |
| `instance.name` | Display name for the MISP instance |
| `instance.url` | URL of the MISP instance |
| `instance.key` | API key for authentication with the MISP instance |
| `instance.verifycert` | Whether to verify SSL certificates when connecting (True/False) |
| `instance.galaxy_filter` | Optional filter for MISP galaxies (comma-separated) |
| `instance.days` | Number of days to look back for events (default: 60) |

### Configuration Example

```ini
[misp]
instances = instance1,instance2

[instance1]
name = MISP Main
url = https://misp.example.org
key = YOUR_API_KEY
verifycert = True
galaxy_filter = misp-galaxy:threat-actor,misp-galaxy:tool
days = 60

[instance2]
name = MISP Secondary
url = https://misp2.example.org
key = YOUR_API_KEY_2
verifycert = False
days = 30
```

Sources: [plugins/feeds/public/misp.py:22-36]()

## Implementation Details

### Data Flow Process

```mermaid
sequenceDiagram
    participant TM as Task Manager
    participant MF as MispFeed
    participant MISP as MISP Instance
    participant DB as YETI Database
    
    TM->>MF: Schedule feed task (hourly)
    activate MF
    MF->>MF: get_instances()
    
    loop For each MISP instance
        MF->>MISP: Get organisations
        MISP-->>MF: Return organisations
        
        alt First run
            MF->>MF: get_all_events(instance)
            MF->>MF: decompose_weeks(start_date, today)
            loop For each week
                MF->>MISP: Search events (from_date, to_date)
                MISP-->>MF: Return events
            end
        else Subsequent runs
            MF->>MF: get_last_events(instance)
            MF->>MISP: Search events (last_run, now)
            MISP-->>MF: Return events
        end
        
        loop For each event
            MF->>MF: analyze(event, instance)
            loop For each attribute
                alt Attribute type in MISP_TYPES_TO_IMPORT
                    MF->>DB: observable.save(value=attribute["value"])
                    MF->>MF: _add_tag(obs, instance, attribute)
                    MF->>DB: obs.tag(tags)
                    MF->>DB: obs.add_context(instance["name"], context)
                end
            end
        end
    end
    deactivate MF
```

Sources: [plugins/feeds/public/misp.py:54-97](), [plugins/feeds/public/misp.py:100-164]()

### Key Components

1. **MispFeed Class**: A Feed Task that runs at a configured frequency (default: hourly) to fetch and process data from MISP instances.

2. **PyMISP Library**: Used to interact with the MISP API. The feed authenticates using the API key and retrieves events and organizations.

3. **Event Processing**: Events are fetched either for all time (for the first run) or since the last run (for subsequent runs).

4. **Observable Creation**: MISP attributes are converted to YETI observables if their type is in the supported types list.

5. **Context Addition**: Information from MISP events, including links back to the original event, is added as context to the observables.

6. **Tagging**: Tags from MISP events are applied to the corresponding observables in YETI.

Sources: [plugins/feeds/public/misp.py:14-187]()

### Attribute Processing

The `analyze` method processes MISP events and their attributes:

1. It extracts external analysis URLs from the event.
2. It collects tags from the event, applying any galaxy filters if configured.
3. It processes each attribute in the event and in each object of the event.

For each attribute, if its type is in `MISP_TYPES_TO_IMPORT`, it:
1. Creates or updates an observable in YETI with the attribute value.
2. Adds a tag that combines the MISP instance name and event ID.
3. Adds any event tags to the observable.
4. Adds context from the MISP event to the observable, including:
   - Event ID
   - Link to the event in MISP
   - Attribute comment
   - Date added
   - External sources (if any)

Sources: [plugins/feeds/public/misp.py:100-164]()

## Time-Based Processing

To handle potentially large data sets, the MISP feed breaks down historical queries into weekly chunks:

1. For the first run, it calculates the start date as today minus the configured number of days.
2. It breaks down the time period from the start date to today into weekly chunks.
3. It queries MISP for events in each weekly chunk.

This approach prevents timeout issues when fetching large amounts of data.

Sources: [plugins/feeds/public/misp.py:165-177]()

## Relationship to Other YETI Components

The MISP feed integrates with YETI's task system and data model:

1. It is registered with the TaskManager as a feed task.
2. It creates observables in YETI's database, which can then be enriched by analytics tasks.
3. The observables it creates can be queried through YETI's API and displayed in the web interface.
4. The additional context it adds helps analysts understand the origin and significance of the observables.

Sources: [plugins/feeds/public/misp.py:187]()

## Conclusion

The MISP integration provides YETI with a powerful capability to automatically ingest threat intelligence from MISP instances. By leveraging MISP's extensive sharing capabilities and YETI's data model, organizations can enhance their threat intelligence operations with minimal manual effort.

For information about other threat intelligence feeds available in YETI, see [Other Threat Feeds](#5.3).

---

# Page: Other Threat Feeds

# Other Threat Feeds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/feeds/public/feodo_tracker_ip_blocklist.py](plugins/feeds/public/feodo_tracker_ip_blocklist.py)
- [plugins/feeds/public/futex_re.py](plugins/feeds/public/futex_re.py)
- [plugins/feeds/public/hybrid_analysis.py](plugins/feeds/public/hybrid_analysis.py)
- [plugins/feeds/public/openphish.py](plugins/feeds/public/openphish.py)
- [plugins/feeds/public/phishtank.py](plugins/feeds/public/phishtank.py)
- [plugins/feeds/public/sslblacklist_fingerprints.py](plugins/feeds/public/sslblacklist_fingerprints.py)
- [plugins/feeds/public/sslblacklist_ip.py](plugins/feeds/public/sslblacklist_ip.py)
- [plugins/feeds/public/urlhaus.py](plugins/feeds/public/urlhaus.py)
- [plugins/feeds/public/vxvault_url.py](plugins/feeds/public/vxvault_url.py)

</details>



This document covers the various threat intelligence feeds integrated into YETI beyond the primary integrations like VirusTotal and MISP (which are covered in [VirusTotal Integration](#5.1) and [MISP Integration](#5.2) respectively). These feeds automatically ingest data from external sources, process it, and create or update observables in the YETI database.

## Feed Task Architecture

All threat feeds in YETI inherit from the `FeedTask` class, which provides common functionality for fetching, processing, and storing data from external sources. Each feed implementation focuses on a specific threat intelligence source and the types of observables it creates.

```mermaid
classDiagram
    task.FeedTask <|-- UrlHaus
    task.FeedTask <|-- HybridAnalysis
    task.FeedTask <|-- FeodoTrackerIPBlockList
    task.FeedTask <|-- PhishTank
    task.FeedTask <|-- FutexTracker
    task.FeedTask <|-- SSLBlackListIP
    task.FeedTask <|-- VXVaultUrl
    task.FeedTask <|-- OpenPhish
    task.FeedTask <|-- SSLBlackListCerts
    
    class task.FeedTask {
        +_defaults: dict
        +run()
        +analyze(item)
        +_make_request(url)
        +_filter_observables_by_time(df, column)
    }
    
    class UrlHaus {
        +_SOURCE: str = "https://urlhaus.abuse.ch/downloads/csv_recent/"
        +run()
        +analyze(line)
    }
    
    class HybridAnalysis {
        +_SOURCE: str = "https://www.hybrid-analysis.com/feed?json"
        +run()
        +analyze(item)
    }
    
    class FeodoTrackerIPBlockList {
        +_SOURCE: str = "https://feodotracker.abuse.ch/downloads/ipblocklist.csv"
        +run()
        +analyze(item)
    }
    
    UrlHaus ..> url.Url : "creates"
    HybridAnalysis ..> file.File : "creates"
    HybridAnalysis ..> sha256.SHA256 : "creates"
    HybridAnalysis ..> sha1.SHA1 : "creates"
    HybridAnalysis ..> md5.MD5 : "creates"
    HybridAnalysis ..> hostname.Hostname : "creates"
    FeodoTrackerIPBlockList ..> ipv4.IPv4 : "creates"
```

Sources: [plugins/feeds/public/urlhaus.py:13-92](), [plugins/feeds/public/hybrid_analysis.py:14-191](), [plugins/feeds/public/feodo_tracker_ip_blocklist.py:12-56]()

## Feed Task Workflow

The following diagram illustrates the typical workflow of a feed task in YETI:

```mermaid
flowchart TD
    TaskManager["TaskManager"] --> ScheduleTask["Schedule FeedTask"]
    ScheduleTask --> RunTask["Execute run() method"]
    RunTask --> FetchData["Fetch data from source URL"]
    FetchData --> ProcessData["Process data"]
    ProcessData --> FilterData["Filter by timestamp"]
    FilterData --> IterateItems["Iterate through items"]
    IterateItems --> AnalyzeItem["Call analyze() for each item"]
    AnalyzeItem --> CreateObservables["Create/update observables"]
    CreateObservables --> AddContext["Add context information"]
    AddContext --> AddTags["Add tags"]
    AddTags --> CreateRelationships["Create relationships"]
```

Sources: [plugins/feeds/public/urlhaus.py:32-52](), [plugins/feeds/public/hybrid_analysis.py:22-36](), [plugins/feeds/public/feodo_tracker_ip_blocklist.py:22-38]()

## Malware Distribution Feeds

### URLhaus

URLhaus tracks URLs used for malware distribution.

- **Source**: https://urlhaus.abuse.ch/downloads/csv_recent/
- **Observable Types**: URL
- **Update Frequency**: Every 20 minutes
- **Implementation Details**:
  - Processes CSV data with column headers: id, dateadded, url, url_status, last_online, threat, tags, urlhaus_link, reporter
  - Creates URL observables with context including status, threat type, and first seen date
  - Tags URLs based on threat information

Implementation: [plugins/feeds/public/urlhaus.py:13-92]()

### Hybrid Analysis

Hybrid Analysis provides detailed malware analysis information.

- **Source**: https://www.hybrid-analysis.com/feed?json
- **Observable Types**: File, SHA256, SHA1, MD5, Hostname
- **Update Frequency**: Every hour
- **Implementation Details**:
  - Creates file observables with relationships to hash observables
  - Extracts and creates additional observables for network domains contacted by the malware
  - Processes extracted files information and creates relationships
  - Adds rich context including threat level, malware family, and detection information

Implementation: [plugins/feeds/public/hybrid_analysis.py:14-191]()

### VXVault URL

VXVault provides a community-maintained list of malicious URLs.

- **Source**: http://vxvault.net/URL_List.php
- **Observable Types**: URL
- **Update Frequency**: Every hour
- **Implementation Details**:
  - Simple line-by-line processing of a text list
  - Creates URL observables
  - Tags with "malware" and "dropzone"

Implementation: [plugins/feeds/public/vxvault_url.py:10-42]()

## Phishing Feeds

### PhishTank

PhishTank is a collaborative clearinghouse for phishing data.

- **Source**: http://data.phishtank.com/data/%s/online-valid.csv (requires API key)
- **Observable Types**: URL
- **Update Frequency**: Every hour
- **Implementation Details**:
  - Requires API key configuration in yeti.conf
  - Creates URL observables with detailed context including verification status and target
  - Tags with "phishing" and "phishtank"

Implementation: [plugins/feeds/public/phishtank.py:13-66]()

### OpenPhish

OpenPhish provides a community feed of phishing URLs.

- **Source**: https://raw.githubusercontent.com/openphish/public_feed/refs/heads/main/feed.txt
- **Observable Types**: URL
- **Update Frequency**: Every hour
- **Implementation Details**:
  - Simple line-by-line processing of a text list
  - Creates URL observables
  - Tags with "phish"

Implementation: [plugins/feeds/public/openphish.py:9-47]()

## Command and Control (C2) Feeds

### Feodo Tracker IP Blocklist

Feodo Tracker tracks IP addresses associated with Feodo/Emotet malware C2 servers.

- **Source**: https://feodotracker.abuse.ch/downloads/ipblocklist.csv
- **Observable Types**: IPv4
- **Update Frequency**: Every 24 hours
- **Implementation Details**:
  - Processes CSV data including first_seen_utc, dst_ip, dst_port, and malware family information
  - Creates IPv4 observables with context including first seen, last online, C2 status, and port
  - Tags with "c2", "blocklist", and malware family (lowercase)

Implementation: [plugins/feeds/public/feodo_tracker_ip_blocklist.py:12-56]()

### SSL Black List IP

Tracks potentially malicious IP addresses using SSL.

- **Source**: https://sslbl.abuse.ch/blacklist/sslipblacklist.csv
- **Observable Types**: IPv4, URL
- **Update Frequency**: Every hour
- **Implementation Details**:
  - Processes CSV data including Firstseen, DstIP, and DstPort
  - Creates both IPv4 and corresponding URL observables (https://{ip}:{port}/)
  - Establishes relationships between IPv4 and URL observables
  - Tags with "potentially_malicious_infrastructure" and "c2"

Implementation: [plugins/feeds/public/sslblacklist_ip.py:12-66]()

## Certificate and SSL Fingerprint Feeds

### SSL Black List Certificates

Tracks malicious SSL certificates.

- **Source**: https://sslbl.abuse.ch/blacklist/sslblacklist.csv
- **Observable Types**: Certificate, SHA1
- **Update Frequency**: Every hour
- **Implementation Details**:
  - Processes CSV data including Listingdate, SHA1, and Listingreason
  - Creates Certificate and SHA1 observables
  - Establishes relationships between certificates and their SHA1 hashes
  - Intelligent tagging based on certificate purpose (MITM, C2, distribution, sinkhole)
  - Includes "ssl_fingerprint" tag

Implementation: [plugins/feeds/public/sslblacklist_fingerprints.py:19-82]()

## Miscellaneous Feeds

### Futex Tracker

A general threat tracker that collects data from honeypots.

- **Source**: https://futex.re/tracker/TinyTracker.csv
- **Observable Types**: URL, MD5, ASN
- **Update Frequency**: Every hour
- **Implementation Details**:
  - Processes CSV data with custom column headers
  - Creates URL, MD5, and ASN observables when available
  - Establishes relationships between related observables
  - Tags with "collected_by_honeypot"
  - Adds context including first_seen, country, and status

Implementation: [plugins/feeds/public/futex_re.py:12-79]()

## Feed Implementation Comparison

The following table compares key implementation aspects of the various feed tasks:

| Feed | Data Format | Processing Method | Observable Types | Relationship Creation |
|------|-------------|-------------------|------------------|------------------------|
| URLhaus | CSV | Pandas DataFrame | URL | No |
| Hybrid Analysis | JSON | Pandas DataFrame | File, Hashes, Hostname | Yes (complex) |
| Feodo Tracker | CSV | Pandas DataFrame | IPv4 | No |
| PhishTank | CSV | Pandas DataFrame | URL | No |
| Futex Tracker | CSV | Pandas DataFrame | URL, MD5, ASN | Yes (simple) |
| SSL Black List IP | CSV | Pandas DataFrame | IPv4, URL | Yes (simple) |
| VXVault URL | Text | Line-by-line | URL | No |
| OpenPhish | Text | Line-by-line | URL | No |
| SSL Black List Certs | CSV | Pandas DataFrame | Certificate, SHA1 | Yes (simple) |

Sources: All plugin files

## Common Feed Task Implementation Pattern

Most feed tasks follow a common implementation pattern as illustrated below:

```mermaid
flowchart TD
    DefineClass["Define class inheriting from FeedTask"] --> DefineDefaults["Define _defaults dictionary"]
    DefineDefaults --> DefineSource["Define _SOURCE class variable"]
    DefineSource --> ImplementRun["Implement run() method"]
    ImplementRun --> FetchData["Fetch data using _make_request()"]
    FetchData --> ProcessData["Process data (often with pandas)"]
    ProcessData --> FilterData["Filter data by timestamp"]
    FilterData --> IterateData["Iterate through data items"]
    IterateData --> AnalyzeItem["Pass each item to analyze() method"]
    ImplementRun --> ImplementAnalyze["Implement analyze() method"]
    ImplementAnalyze --> ExtractInfo["Extract information from item"]
    ExtractInfo --> CreateObservable["Create Observable object"]
    CreateObservable --> SaveObservable["Call .save() method"]
    SaveObservable --> AddContext["Add context with add_context()"]
    AddContext --> AddTags["Add tags with .tag()"]
    AddTags --> CreateRelationships["Create relationships if needed"]
    CreateRelationships --> RegisterTask["Register task with TaskManager"]
```

Sources: All plugin files

## Feed Data Processing Techniques

The feed tasks employ several common techniques for processing data:

1. **Pandas DataFrame Processing**: Most feeds use pandas to efficiently process structured data (CSV, JSON)
   - Example: [plugins/feeds/public/urlhaus.py:37-48]()

2. **Timestamp Filtering**: The `_filter_observables_by_time` method prevents reprocessing already ingested data
   - Example: [plugins/feeds/public/feodo_tracker_ip_blocklist.py:35-36]()

3. **Context Building**: Creating structured context dictionaries with source attribution
   - Example: [plugins/feeds/public/hybrid_analysis.py:51-85]()

4. **Intelligent Tagging**: Applying appropriate tags based on feed data
   - Example: [plugins/feeds/public/sslblacklist_fingerprints.py:55-65]()

5. **Relationship Creation**: Establishing connections between related observables
   - Example: [plugins/feeds/public/futex_re.py:72-76]()

## Adding Custom Threat Feeds

For information on creating your own custom feed tasks to integrate additional threat intelligence sources, see [Creating Custom Feeds](#6.1).

---

# Page: Extending YETI

# Extending YETI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/events/consumers.py](core/events/consumers.py)
- [core/schemas/__init__.py](core/schemas/__init__.py)
- [plugins/analytics/public/dockerhub.py](plugins/analytics/public/dockerhub.py)
- [plugins/events/private/.gitignore](plugins/events/private/.gitignore)
- [plugins/events/private/README.md](plugins/events/private/README.md)
- [plugins/events/private/__init__.py](plugins/events/private/__init__.py)
- [plugins/events/public/__init__.py](plugins/events/public/__init__.py)
- [plugins/events/public/dockerhub.py](plugins/events/public/dockerhub.py)
- [plugins/feeds/public/feodo_tracker_ip_blocklist.py](plugins/feeds/public/feodo_tracker_ip_blocklist.py)
- [plugins/feeds/public/futex_re.py](plugins/feeds/public/futex_re.py)
- [plugins/feeds/public/hybrid_analysis.py](plugins/feeds/public/hybrid_analysis.py)
- [plugins/feeds/public/openphish.py](plugins/feeds/public/openphish.py)
- [plugins/feeds/public/phishtank.py](plugins/feeds/public/phishtank.py)
- [plugins/feeds/public/sslblacklist_fingerprints.py](plugins/feeds/public/sslblacklist_fingerprints.py)
- [plugins/feeds/public/sslblacklist_ip.py](plugins/feeds/public/sslblacklist_ip.py)
- [plugins/feeds/public/urlhaus.py](plugins/feeds/public/urlhaus.py)
- [plugins/feeds/public/vxvault_url.py](plugins/feeds/public/vxvault_url.py)

</details>



This document covers how to extend YETI's functionality through custom plugins. It explains the plugin architecture and provides guidance on creating custom feed tasks, analytics tasks, and event handlers. For an overview of the Task Management System as a whole, see [Task Management System](#4).

## Extension Architecture

YETI employs a modular plugin architecture that allows users to extend functionality by creating custom task classes. These tasks are responsible for data ingestion, enrichment, and event handling.

```mermaid
classDiagram
    class TaskManager {
        +register_task(task_class)
        +tasks() List[Task]
    }
    
    class Task {
        +name: str
        +description: str
        +enabled: bool
        +run()
    }
    
    Task <|-- FeedTask
    Task <|-- OneShotTask
    Task <|-- EventTask
    
    class FeedTask {
        +frequency: timedelta
        +run()
        +analyze(item)
        +_make_request(url)
        +_filter_observables_by_time(df, column)
    }
    
    class OneShotTask {
        +acts_on: List[ObservableType]
        +each(observable)
    }
    
    class EventTask {
        +acts_on: str [regex pattern]
        +compiled_acts_on: Pattern
        +run(message: EventMessage)
    }
    
    TaskManager --> Task : "registers"
```

The key components involved in extending YETI are:

1. **Task Types**: Different types of tasks for different purposes:
   - **FeedTask**: Periodically fetches data from external sources
   - **OneShotTask**: Runs analytics on demand for specific observables
   - **EventTask**: Triggered by specific system events

2. **TaskManager**: Central registry for all tasks that handles scheduling and execution

3. **Plugins Directory**: Structured organization of custom code:
   - `/plugins/feeds/` - For data ingestion tasks
   - `/plugins/analytics/` - For data enrichment tasks
   - `/plugins/events/` - For event handling tasks
   - Each with `public/` and `private/` subdirectories

Sources: [core/schemas/task.py](), [plugins/feeds/public/urlhaus.py:13-92](), [plugins/analytics/public/dockerhub.py:155-202](), [plugins/events/public/dockerhub.py:12-58]()

## Creating Custom Feed Tasks

Feed tasks regularly fetch data from external sources and ingest it into YETI's database. They inherit from `task.FeedTask`.

### Basic Structure

```mermaid
flowchart TD
    subgraph "FeedTask Implementation"
        A["Define class inheriting<br>from task.FeedTask"] --> B["Set _defaults dict<br>(name, frequency, description)"]
        B --> C["Implement run() method<br>to fetch data"]
        C --> D["Implement analyze() method<br>to process each data item"]
        D --> E["Register task with<br>TaskManager.register_task()"]
    end
    
    subgraph "Run Method Execution"
        F["Make HTTP request<br>to external source"] --> G["Parse response<br>(JSON, CSV, etc.)"]
        G --> H["Loop through items<br>and call analyze()"]
    end
    
    subgraph "Analyze Method Execution"
        I["Extract observables<br>from data item"] --> J["Create observable object<br>and save to database"]
        J --> K["Add context to observable"] --> L["Tag observable"]
        L --> M["Create relationships<br>between observables"]
    end
    
    C --> F
    D --> I
```

### Implementation Example

Here's the basic pattern for a feed task:

1. Define a class inheriting from `task.FeedTask`
2. Define default properties in `_defaults` dictionary
3. Implement the `run()` method to fetch and process data
4. Implement the `analyze()` method to handle each item
5. Register the task

Feed tasks typically follow this pattern, as seen in the URLhaus feed implementation:

```python
class YourCustomFeed(task.FeedTask):
    _defaults = {
        "frequency": timedelta(hours=1),
        "name": "YourCustomFeed",
        "description": "Description of your custom feed",
    }
    
    _SOURCE = "https://example.com/api/data"
    
    def run(self):
        response = self._make_request(self._SOURCE)
        if response:
            # Process response data
            # Call self.analyze() for each item
            
    def analyze(self, item):
        # Create observables from item
        # Add context
        # Set tags
        # Create relationships

# Register the task
taskmanager.TaskManager.register_task(YourCustomFeed)
```

### Key Methods and Properties

| Method/Property | Description |
|-----------------|-------------|
| `_defaults` | Dictionary defining task name, description, and update frequency |
| `run()` | Main method that fetches data and processes it |
| `analyze(item)` | Processes a single item from the feed |
| `_make_request(url)` | Helper method to make HTTP requests |
| `_filter_observables_by_time(df, column)` | Helper to filter observables by timestamp |

Sources: [plugins/feeds/public/urlhaus.py:13-92](), [plugins/feeds/public/hybrid_analysis.py:14-191](), [plugins/feeds/public/feodo_tracker_ip_blocklist.py:12-56](), [plugins/feeds/public/phishtank.py:13-66]()

## Creating Custom Analytics Tasks

Analytics tasks enrich existing observables with additional information. They typically inherit from `task.OneShotTask` and are triggered on-demand.

### Basic Structure

```mermaid
flowchart TD
    subgraph "OneShotTask Implementation"
        A["Define class inheriting<br>from task.OneShotTask"] --> B["Set _defaults dict<br>(name, description)"]
        B --> C["Define acts_on list<br>of observable types"]
        C --> D["Implement each() method<br>to process each observable"]
        D --> E["Register task with<br>TaskManager.register_task()"]
    end
    
    subgraph "Each Method Execution"
        F["Check if observable<br>matches criteria"] --> G["Make API calls<br>to enrich data"]
        G --> H["Process results"] --> I["Add context<br>to observable"]
        I --> J["Create new observables<br>from enriched data"]
        J --> K["Create relationships<br>between observables"]
    end
    
    D --> F
```

### Implementation Example

Here's the basic pattern for an analytics task:

1. Define a class inheriting from `task.OneShotTask`
2. Define default properties in `_defaults` dictionary
3. Define `acts_on` list specifying which observable types to process
4. Implement the `each()` method to process each observable
5. Register the task

```python
class YourCustomAnalytics(task.OneShotTask):
    _defaults = {
        "name": "YourCustomAnalytics",
        "description": "Description of your custom analytics",
    }
    
    acts_on = [ObservableType.ipv4, ObservableType.domain]
    
    def each(self, observable_obj):
        # Skip if criteria not met
        if not self._should_process(observable_obj):
            return
            
        # Make API calls for enrichment
        enrichment_data = self._get_enrichment_data(observable_obj)
        
        # Add context to original observable
        observable_obj.add_context("your_source", enrichment_data)
        
        # Create related observables
        # Link observables together

# Register the task
taskmanager.TaskManager.register_task(YourCustomAnalytics)
```

### Key Methods and Properties

| Method/Property | Description |
|-----------------|-------------|
| `_defaults` | Dictionary defining task name and description |
| `acts_on` | List of ObservableTypes that this task can process |
| `each(observable_obj)` | Method called for each observable of the specified type |

Sources: [plugins/analytics/public/dockerhub.py:155-202](), [plugins/analytics/public/dockerhub.py:203-246]()

## Creating Custom Event Tasks

Event tasks react to specific events in the system, such as new observables being created or links being established. They inherit from `task.EventTask`.

### Basic Structure

```mermaid
flowchart TD
    subgraph "EventTask Implementation"
        A["Define class inheriting<br>from task.EventTask"] --> B["Set _defaults dict<br>(name, description)"]
        B --> C["Define acts_on pattern<br>matching event types"]
        C --> D["Implement run() method<br>to process event message"]
        D --> E["Register task with<br>TaskManager.register_task()"]
    end
    
    subgraph "Event Message Flow"
        F["System generates<br>event"] --> G["Event message<br>published to queue"]
        G --> H["EventConsumer<br>processes message"]
        H --> I["Match against<br>task.acts_on pattern"]
        I --> J["Call task.run()<br>with event message"]
    end
    
    subgraph "Run Method"
        K["Extract YETI object<br>from event message"] --> L["Process object<br>based on event type"]
        L --> M["Create/update objects<br>based on event"]
    end
    
    D --> K
    J --> D
```

### Implementation Example

Here's the basic pattern for an event task:

1. Define a class inheriting from `task.EventTask`
2. Define default properties in `_defaults` dictionary including `acts_on` pattern
3. Implement the `run()` method to process event messages
4. Register the task

```python
class YourCustomEventHandler(task.EventTask):
    _defaults = {
        "name": "YourCustomEventHandler",
        "description": "Description of your custom event handler",
        "acts_on": "new:observable:(ipv4|domain)",  # Regex pattern
    }
    
    def run(self, message: EventMessage) -> None:
        # Get the object from the event
        yeti_object = message.event.yeti_object
        
        # Process based on event type
        if isinstance(message.event, ObjectEvent):
            # Handle new/updated object
            pass
        elif isinstance(message.event, LinkEvent):
            # Handle new link
            pass
            
        # Perform actions based on the event

# Register the task
taskmanager.TaskManager.register_task(YourCustomEventHandler)
```

### Key Methods and Properties

| Method/Property | Description |
|-----------------|-------------|
| `_defaults` | Dictionary defining task name, description, and event pattern |
| `acts_on` | Regular expression pattern matching event types to handle |
| `run(message)` | Method called when a matching event is received |

Sources: [plugins/events/public/dockerhub.py:12-58](), [core/events/consumers.py:73-116]()

## Plugin Organization

YETI organizes plugins into specific directories by type and visibility:

```mermaid
graph TD
    plugins["plugins/"] --> feeds["feeds/"]
    plugins --> analytics["analytics/"]
    plugins --> events["events/"]
    
    feeds --> feeds_public["public/"]
    feeds --> feeds_private["private/"]
    
    analytics --> analytics_public["public/"]
    analytics --> analytics_private["private/"]
    
    events --> events_public["public/"]
    events --> events_private["private/"]
    
    feeds_public --> feeds_public_files["urlhaus.py<br>hybrid_analysis.py<br>phishtank.py<br>etc."]
    feeds_private --> feeds_private_files["Custom private feeds"]
    
    analytics_public --> analytics_public_files["dockerhub.py<br>etc."]
    analytics_private --> analytics_private_files["Custom private analytics"]
    
    events_public --> events_public_files["dockerhub.py<br>etc."]
    events_private --> events_private_files["Custom private events"]
```

- **Public plugins**: Included in the core codebase and available to all users
- **Private plugins**: Directory for your custom, organization-specific extensions
- **File naming**: Each plugin is a Python module with a descriptive name
- **Task registration**: All tasks must be registered with `TaskManager.register_task()`

Private plugins directories have a `.gitignore` file to prevent accidentally committing your custom code to the main repository.

Sources: [plugins/events/private/README.md](), [plugins/events/private/.gitignore]()

## Best Practices

When creating custom plugins for YETI, consider these best practices:

### Error Handling

- Use try/except blocks to handle API failures and parsing errors
- Log exceptions with appropriate context using `self.logger`
- Gracefully continue execution when possible, skipping problematic items
- Validate input data before processing

### Performance Considerations

- Use the `_filter_observables_by_time()` method to avoid re-processing old data
- Process data in batches where appropriate
- Consider pagination for large datasets
- Ensure reasonable frequency settings for feed tasks

### Integration with Core YETI

- Use standard context format for observables
- Apply consistent tagging
- Create meaningful relationships between objects
- Follow the existing plugin patterns for consistency

### Example: Proper Context and Relationships

```python
# Adding context
observable.add_context("your_source_name", {
    "source": "your_source_name",
    "first_seen": timestamp,
    "analysis_result": result,
    "score": score,
    "additional_metadata": metadata
})

# Creating relationships
source_observable.link_to(target_observable, "relationship_type", "your_source_name")
```

Sources: [plugins/feeds/public/urlhaus.py:72-86](), [plugins/analytics/public/dockerhub.py:86-100](), [plugins/feeds/public/hybrid_analysis.py:49-93]()

---

# Page: Creating Custom Feeds

# Creating Custom Feeds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/taskmanager.py](core/taskmanager.py)
- [plugins/analytics/public/random_analytics.py](plugins/analytics/public/random_analytics.py)
- [plugins/feeds/public/abusech_malwarebazaar.py](plugins/feeds/public/abusech_malwarebazaar.py)
- [plugins/feeds/public/abuseipdb.py](plugins/feeds/public/abuseipdb.py)
- [plugins/feeds/public/azorult-tracker.py](plugins/feeds/public/azorult-tracker.py)
- [plugins/feeds/public/cisa_kev.py](plugins/feeds/public/cisa_kev.py)
- [plugins/feeds/public/deprecated/benkowcc.py](plugins/feeds/public/deprecated/benkowcc.py)
- [plugins/feeds/public/et_open.py](plugins/feeds/public/et_open.py)
- [plugins/feeds/public/feodo_tracker_ip_blocklist.py](plugins/feeds/public/feodo_tracker_ip_blocklist.py)
- [plugins/feeds/public/futex_re.py](plugins/feeds/public/futex_re.py)
- [plugins/feeds/public/hybrid_analysis.py](plugins/feeds/public/hybrid_analysis.py)
- [plugins/feeds/public/openphish.py](plugins/feeds/public/openphish.py)
- [plugins/feeds/public/phishtank.py](plugins/feeds/public/phishtank.py)
- [plugins/feeds/public/random.py](plugins/feeds/public/random.py)
- [plugins/feeds/public/sslblacklist_fingerprints.py](plugins/feeds/public/sslblacklist_fingerprints.py)
- [plugins/feeds/public/sslblacklist_ip.py](plugins/feeds/public/sslblacklist_ip.py)
- [plugins/feeds/public/threatfox.py](plugins/feeds/public/threatfox.py)
- [plugins/feeds/public/urlhaus.py](plugins/feeds/public/urlhaus.py)
- [plugins/feeds/public/vxvault_url.py](plugins/feeds/public/vxvault_url.py)

</details>



This document provides a comprehensive guide on how to create custom feed tasks for the YETI platform. Feeds are a core component of YETI that allow you to ingest threat intelligence from external sources. This guide covers the architecture of feed tasks, creating basic and advanced feeds, and best practices for implementing your own custom feeds.

For information about running existing feeds, see section [5. Threat Intelligence Integration](#5). For details on creating custom analytics, see [Creating Custom Analytics](#6.2).

## Feed Task Architecture

YETI's feed system is designed to regularly fetch data from external sources, process that data into YETI observables, and store them in the database with appropriate context and relationships. 

```mermaid
flowchart TD
    subgraph "Feed Task System"
        FeedTask["FeedTask Base Class"]
        CustomFeed["Custom Feed Implementation"]
        TaskManager["TaskManager"]
        
        FeedTask --> |"extends"| CustomFeed
        CustomFeed --> |"registers with"| TaskManager
        TaskManager --> |"schedules/runs"| CustomFeed
    end
    
    subgraph "Task Execution Flow"
        RunMethod["run() method"]
        DataFetch["Fetch external data"]
        DataProcess["Process data"]
        AnalyzeMethod["analyze() method"]
        Save["Save to database"]
        
        RunMethod --> DataFetch
        DataFetch --> DataProcess
        DataProcess --> AnalyzeMethod
        AnalyzeMethod --> Save
    end
    
    CustomFeed --> RunMethod
```

Sources: [core/taskmanager.py:8-111](), [plugins/feeds/public/urlhaus.py:13-92]()

### Key Components

1. **FeedTask**: The base class for all feeds, providing common functionality and interface.
2. **TaskManager**: Manages registration, scheduling, and execution of tasks.
3. **run() method**: The entry point for the feed task, responsible for fetching and processing data.
4. **analyze() method**: Processes individual items from the fetched data, creating observables and relationships.

## Creating a Basic Feed

Creating a custom feed involves subclassing `FeedTask`, implementing required methods, and registering the task with `TaskManager`.

### Basic Structure

```mermaid
classDiagram
    class FeedTask {
        +_defaults: dict
        +run()
        +analyze(item)
        +_make_request(url, **kwargs)
        +_filter_observables_by_time(df, time_column)
    }
    
    class CustomFeed {
        +_defaults: dict
        +_SOURCE: str
        +run()
        +analyze(item)
    }
    
    FeedTask <|-- CustomFeed
```

Sources: [plugins/feeds/public/urlhaus.py:13-92](), [plugins/feeds/public/phishtank.py:13-66]()

### Implementation Steps

1. **Create a new Python file** in the `plugins/feeds/public/` directory.
2. **Define a new class** that inherits from `task.FeedTask`.
3. **Set default properties** in the `_defaults` dictionary.
4. **Implement the `run()` method** to fetch and process data.
5. **Implement the `analyze()` method** to process individual items.
6. **Register the task** with `TaskManager.register_task()`.

### Example Implementation

Let's examine a simplified structure based on the `VXVaultUrl` feed:

```python
# Define class inheriting from FeedTask
class CustomFeed(task.FeedTask):
    # Set default properties
    _defaults = {
        "frequency": timedelta(hours=1),
        "name": "CustomFeed",
        "description": "Description of your feed.",
    }
    
    # Define source URL
    _SOURCE = "https://example.com/feed"
    
    # Implement run method
    def run(self):
        response = self._make_request(self._SOURCE)
        if response:
            data = response.text
            # Process data
            for item in data.split("\n"):
                self.analyze(item.strip())
    
    # Implement analyze method
    def analyze(self, item):
        if not item:
            return
        # Process item and create observable
        # Add context and tags
        
# Register task
taskmanager.TaskManager.register_task(CustomFeed)
```

Sources: [plugins/feeds/public/vxvault_url.py:10-42]()

## Advanced Feed Techniques

### Handling Different Data Formats

YETI feeds can process various data formats such as CSV, JSON, and plain text. Here are examples of how to handle different formats:

#### CSV Processing with Pandas

```mermaid
flowchart TD
    Request["_make_request()"] --> Response["Response from API"]
    Response --> ReadCSV["Read CSV with pandas"]
    ReadCSV --> FilterByTime["Filter by time"]
    FilterByTime --> ProcessRows["Process rows"]
    ProcessRows --> Analyze["analyze() method for each row"]
```

Sources: [plugins/feeds/public/urlhaus.py:32-52](), [plugins/feeds/public/feodo_tracker_ip_blocklist.py:22-38]()

The URLhaus feed demonstrates CSV processing:

```python
def run(self):
    response = self._make_request(self._SOURCE, auth=None)
    if response:
        data = response.text
        
        df = pd.read_csv(
            StringIO(data),
            comment="#",
            delimiter=",",
            names=self._NAMES,
            quotechar='"',
            quoting=1,
            skipinitialspace=True,
            parse_dates=["dateadded", "last_online"],
            header=0,
        )
        df = self._filter_observables_by_time(df, "dateadded")
        for _, line in df.iterrows():
            self.analyze(line)
```

#### JSON Processing

```mermaid
flowchart TD
    Request["_make_request()"] --> Response["Response from API"]
    Response --> ParseJSON["Parse JSON response"]
    ParseJSON --> ProcessData["Process data"]
    ProcessData --> Analyze["analyze() method for each item"]
```

Sources: [plugins/feeds/public/threatfox.py:19-35](), [plugins/feeds/public/hybrid_analysis.py:14-36]()

The ThreatFox feed shows JSON processing:

```python
def run(self):
    r = self._make_request(self._SOURCE, sort=False)
    
    if r:
        data = r.json()
        
        values = [r[0] for r in data.values()]
        
        df = pd.DataFrame(values)
        
        df["first_seen_utc"] = pd.to_datetime(df["first_seen_utc"])
        df["last_seen_utc"] = pd.to_datetime(df["last_seen_utc"])
        
        df = self._filter_observables_by_time(df, "first_seen_utc")
        df["last_seen_utc"] = df["last_seen_utc"].replace(pd.NaT, False)
    for _, line in df.iterrows():
        self.analyze(line)
```

### Filtering Data by Time

YETI provides a helper method `_filter_observables_by_time()` that filters pandas DataFrames based on the last run time of the feed. This helps avoid processing duplicate data.

Sources: [plugins/feeds/public/abusech_malwarebazaar.py:46-69](), [plugins/feeds/public/sslblacklist_fingerprints.py:28-48]()

### Creating and Linking Observables

The `analyze()` method typically:
1. Extracts values from the data
2. Creates observable objects
3. Adds context to the observables
4. Tags the observables
5. Links related observables together

```mermaid
flowchart TD
    ExtractData["Extract data from item"] --> CreateObservables["Create observable objects"]
    CreateObservables --> AddContext["Add context to observables"]
    AddContext --> TagObservables["Tag observables"]
    TagObservables --> LinkObservables["Link related observables"]
```

Sources: [plugins/feeds/public/hybrid_analysis.py:38-189](), [plugins/feeds/public/threatfox.py:37-99]()

Example from HybridAnalysis:

```python
def analyze(self, item):
    # Extract data
    first_seen = item["analysis_start_time"]
    
    # Create observables
    sha256_obs = sha256.SHA256(value=item["sha256"]).save()
    f_hyb = file.File(value=f"FILE:{item['sha256']}").save()
    
    # Link observables
    f_hyb.link_to(sha256_obs, "sha256", self.name)
    
    # Prepare tags and context
    tags = []
    context = {
        "source": self.name,
        "date": first_seen,
    }
    
    # Add more data to context
    if "vxfamily" in item:
        context["vxfamily"] = item["vxfamily"]
    
    # Add tags
    if "tags" in item and isinstance(item["tags"], list):
        tags.extend(item["tags"])
    
    # Add context to observables
    f_hyb.add_context(self.name, context)
    f_hyb.tag(tags)
    
    sha256_obs.add_context(self.name, context)
    sha256_obs.tag(tags)
```

## Best Practices for Custom Feeds

### Handling Errors

It's important to handle errors gracefully to prevent feed tasks from failing completely. Use try/except blocks for operations that might fail.

```python
try:
    observable = ipv4.IPv4(value=ip_value).save()
    observable.add_context(self.name, context)
except Exception:
    logging.exception(f"Failed to save observable: {ip_value}")
```

Sources: [plugins/feeds/public/hybrid_analysis.py:95-101](), [plugins/feeds/public/openphish.py:40-44]()

### Filtering Data

Filter data to avoid processing items that are:
- Not relevant to your needs
- Already in the database
- Too old

The `_filter_observables_by_time()` method helps with time-based filtering:

```python
df = self._filter_observables_by_time(df, "first_seen_utc")
```

Sources: [plugins/feeds/public/abusech_malwarebazaar.py:64](), [plugins/feeds/public/feodo_tracker_ip_blocklist.py:35]()

### Using Configuration Values

For feeds that require API keys or other configuration values, use YETI's configuration system:

```python
key = yeti_config.get("section_name", "key_name")
```

Sources: [plugins/feeds/public/phishtank.py:25-26](), [plugins/feeds/public/abuseipdb.py:22-25]()

### Comprehensive Context

Add comprehensive context to observables to make them more useful:

```python
context = {
    "source": self.name,
    "first_seen": first_seen,
    "malware_family": malware_family,
    "additional_data": additional_data,
}
observable.add_context(self.name, context)
```

Sources: [plugins/feeds/public/urlhaus.py:72-86](), [plugins/feeds/public/azorult-tracker.py:41-67]()

## Feed Task Registration

All feed tasks must be registered with the `TaskManager` to be available in the YETI platform. This is typically done at the end of the feed module:

```python
taskmanager.TaskManager.register_task(YourFeedClass)
```

The `register_task` method:
1. Adds the task to the TaskManager's internal store
2. Creates a database entry for the task if it doesn't exist

Sources: [core/taskmanager.py:11-30](), [plugins/feeds/public/urlhaus.py:92]()

## Complete Example

Here's a template for a complete custom feed:

```python
from datetime import timedelta
from typing import ClassVar

from core import taskmanager
from core.schemas import task
from core.schemas.observables import ip_address  # Import relevant observable types

class MyCustomFeed(task.FeedTask):
    _defaults = {
        "frequency": timedelta(hours=1),
        "name": "MyCustomFeed",
        "description": "Description of what this feed does",
    }
    
    _SOURCE: ClassVar["str"] = "https://example.com/feed"
    
    def run(self):
        # Fetch data from source
        response = self._make_request(self._SOURCE)
        if response:
            data = response.text  # or response.json() for JSON APIs
            
            # Process data (example for line-by-line processing)
            for line in data.split("\n"):
                if line.strip():  # Skip empty lines
                    self.analyze(line.strip())
    
    def analyze(self, item):
        # Extract information from the item
        # Create observables
        # Add context
        # Add tags
        # Create relationships
        
        # Example:
        ip_value = item  # Assume item is an IP address
        context = {"source": self.name}
        tags = ["custom_feed_tag"]
        
        observable = ip_address.IPv4(value=ip_value).save()
        observable.add_context(self.name, context)
        observable.tag(tags)

# Register the task
taskmanager.TaskManager.register_task(MyCustomFeed)
```

Sources: [plugins/feeds/public/vxvault_url.py:10-42](), [plugins/feeds/public/openphish.py:9-47]()

## Task Execution Flow

When a feed task is executed, YETI follows this sequence:

```mermaid
sequenceDiagram
    participant Scheduler
    participant TaskManager
    participant FeedTask
    participant Database
    
    Scheduler->>TaskManager: run_task(task_name, params)
    TaskManager->>TaskManager: load_task(task_name)
    TaskManager->>FeedTask: update status to "running"
    TaskManager->>FeedTask: run()
    FeedTask->>FeedTask: fetch data
    loop For each item
        FeedTask->>FeedTask: analyze(item)
        FeedTask->>Database: save observables
        FeedTask->>Database: add context
        FeedTask->>Database: add tags
        FeedTask->>Database: create relationships
    end
    TaskManager->>FeedTask: update status to "completed"
```

Sources: [core/taskmanager.py:64-111]()

This diagram shows how a task is executed, from scheduler to completion, highlighting the role of the TaskManager and the FeedTask's methods.

---

# Page: Creating Custom Analytics

# Creating Custom Analytics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/events/consumers.py](core/events/consumers.py)
- [core/schemas/__init__.py](core/schemas/__init__.py)
- [plugins/analytics/public/circl_passive_ssl.py](plugins/analytics/public/circl_passive_ssl.py)
- [plugins/analytics/public/circl_pdns.py](plugins/analytics/public/circl_pdns.py)
- [plugins/analytics/public/dockerhub.py](plugins/analytics/public/dockerhub.py)
- [plugins/analytics/public/macaddress_io.py](plugins/analytics/public/macaddress_io.py)
- [plugins/analytics/public/malshare.py](plugins/analytics/public/malshare.py)
- [plugins/analytics/public/passive_total.py](plugins/analytics/public/passive_total.py)
- [plugins/analytics/public/shodan_api.py](plugins/analytics/public/shodan_api.py)
- [plugins/analytics/public/virustotal_api.py](plugins/analytics/public/virustotal_api.py)
- [plugins/events/private/.gitignore](plugins/events/private/.gitignore)
- [plugins/events/private/README.md](plugins/events/private/README.md)
- [plugins/events/private/__init__.py](plugins/events/private/__init__.py)
- [plugins/events/public/__init__.py](plugins/events/public/__init__.py)
- [plugins/events/public/dockerhub.py](plugins/events/public/dockerhub.py)
- [plugins/feeds/public/misp.py](plugins/feeds/public/misp.py)

</details>



This document explains how to create custom analytics tasks in YETI (Your Everyday Threat Intelligence) platform. Analytics tasks are a crucial component that enrich observables with additional context and establish relationships between different objects in the platform. For information on creating custom feeds, see [Creating Custom Feeds](#6.1).

## Understanding Analytics Tasks

Analytics tasks in YETI are specialized tasks that analyze existing observables and perform enrichment operations. Unlike feed tasks which import new data, analytics tasks work with data already present in the system.

```mermaid
flowchart TD
    subgraph "YETI Task System"
        TaskManager["TaskManager"] --> Register["Register Tasks"]
        Register --> Tasks["Task Types"]
        Tasks --> FeedTasks["Feed Tasks"]
        Tasks --> AnalyticsTasks["Analytics Tasks"]
        Tasks --> ExportTasks["Export Tasks"]
        Tasks --> EventTasks["Event Tasks"]
    end
    
    subgraph "Analytics Functions"
        AnalyticsTasks --> EnrichObservables["Enrich Existing Observables"]
        AnalyticsTasks --> CreateDerivedObservables["Create Derived Observables"]
        AnalyticsTasks --> EstablishRelationships["Establish Relationships"]
    end
    
    subgraph "External Services"
        EnrichObservables --> ExternalAPIs["External APIs"]
        ExternalAPIs --> VirusTotal["VirusTotal"]
        ExternalAPIs --> PassiveTotal["PassiveTotal"]
        ExternalAPIs --> Shodan["Shodan"]
        ExternalAPIs --> DockerHub["DockerHub"]
    end
```

Sources: [plugins/analytics/public/virustotal_api.py](), [plugins/analytics/public/dockerhub.py](), [plugins/analytics/public/shodan_api.py]()

## Analytics Task Types

YETI provides several task types for different analytics use cases:

```mermaid
classDiagram
    class YetiTask {
        +name: str
        +group: str
        +description: str
        +enabled: bool
        +acts_on: list[ObservableType]
        +run() None
    }
    
    YetiTask <|-- OneShotTask
    YetiTask <|-- AnalyticsTask
    YetiTask <|-- EventTask
    
    class OneShotTask {
        +each(observable) None
    }
    
    class AnalyticsTask {
        +each(observable) None
    }
    
    class EventTask {
        +run(message) None
    }
```

Sources: [core/schemas/task.py]()

1. **OneShotTask**: Executes once on-demand against a specific observable
2. **AnalyticsTask**: Similar to OneShotTask but intended for scheduled periodic runs
3. **EventTask**: Triggered by specific events in the system (e.g., new observable creation)

## Creating a Basic Analytics Task

Creating a basic analytics task involves the following steps:

1. Create a new Python file in `plugins/analytics/public/` or `plugins/analytics/private/`
2. Define a class that inherits from one of the task types (typically `OneShotTask` or `AnalyticsTask`)
3. Specify which observable types the task acts on
4. Implement the `each` method to process each observable
5. Register the task using `TaskManager.register_task`

### Basic Structure of an Analytics Task

```python
from core import taskmanager
from core.schemas import task
from core.schemas.observable import Observable, ObservableType

class MyAnalyticsTask(task.OneShotTask):
    _defaults = {
        "name": "My Analytics Task",
        "description": "Description of what this task does",
        "group": "My Group"  # Optional grouping for the UI
    }
    
    # Define which observable types this task can process
    acts_on: list[ObservableType] = [ObservableType.ipv4, ObservableType.hostname]
    
    # Process a single observable
    def each(self, observable: Observable):
        # Enrichment logic goes here
        # Add context, create relationships, etc.
        pass

# Register the task with the task manager
taskmanager.TaskManager.register_task(MyAnalyticsTask)
```

Sources: [plugins/analytics/public/shodan_api.py:30-66](), [plugins/analytics/public/circl_pdns.py:35-61]()

## Working with External APIs

Many analytics tasks interact with external APIs to retrieve additional information. Here's a pattern for creating an API client class and using it in your analytics task:

```mermaid
flowchart TD
    subgraph "Analytics Task Structure"
        Task["CustomTask"] --> APIClass["API Client Class"]
        APIClass --> ExternalAPI["External API"]
        Task --> EachMethod["each(observable)"]
        EachMethod --> ProcessData["Process Results"]
        ProcessData --> AddContext["Add Context to Observable"]
        ProcessData --> CreateLinks["Create Relationships"]
    end
```

Sources: [plugins/analytics/public/virustotal_api.py:16-47](), [plugins/analytics/public/dockerhub.py:12-79]()

### Example API Client Class

```python
class MyAPIClient:
    API_URL = "https://api.example.com/v1"
    
    @staticmethod
    def fetch(endpoint, params={}):
        url = MyAPIClient.API_URL + endpoint
        # Get API key from config
        api_key = yeti_config.get("my_service", "api_key")
        headers = {"Authorization": f"Bearer {api_key}"}
        
        response = requests.get(
            url, 
            headers=headers, 
            params=params,
            proxies=yeti_config.get("proxy")
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            # Handle errors
            logging.error(f"API request failed: {response.status_code}")
            return None
```

Sources: [plugins/analytics/public/virustotal_api.py:16-47](), [plugins/analytics/public/passive_total.py:64-80]()

## Enriching Observables

Analytics tasks can enrich observables in the following ways:

1. **Adding Context**: Attach additional data to an observable
2. **Creating Relationships**: Establish connections between observables
3. **Tagging**: Add tags to observables for classification
4. **Creating New Observables**: Generate derived observables from the original

### Adding Context to Observables

```python
# Add context to an observable
observable.add_context("My Service", {
    "source": "My Analytics Task",
    "detected": True,
    "score": 85,
    "last_seen": "2023-09-01T12:34:56Z",
    "details": {
        "key1": "value1",
        "key2": "value2"
    }
})
```

Sources: [plugins/analytics/public/virustotal_api.py:107](), [plugins/analytics/public/dockerhub.py:199]()

### Creating Relationships Between Objects

```python
# Link the observable to another object
new_observable = some_observable_type(value="some_value").save()
observable.link_to(new_observable, "relationship_type", "My Analytics Task")
```

Sources: [plugins/analytics/public/virustotal_api.py:74](), [plugins/analytics/public/dockerhub.py:133]()

### Adding Tags to Observables

```python
# Add tags to an observable
observable.tag(["malicious", "ransomware", "botnet"])
```

Sources: [plugins/analytics/public/virustotal_api.py:86](), [plugins/analytics/public/dockerhub.py:131]()

## Advanced Techniques

### Processing Events

Event tasks respond to system events rather than being executed on demand or scheduled:

```python
class MyEventTask(task.EventTask):
    _defaults = {
        "name": "My Event Task",
        "description": "Triggered when a new observable is created",
        "acts_on": "new:observable:(hostname|ipv4)"  # Event pattern
    }
    
    def run(self, message: EventMessage):
        # Process the event message
        observable = message.event.yeti_object
        # Do something with the observable
```

Sources: [plugins/events/public/dockerhub.py:12-56]()

### Error Handling

Proper error handling is crucial for analytics tasks to prevent failures:

```python
def each(self, observable):
    try:
        # API request or other operation that might fail
        result = self.fetch_data(observable.value)
        if result:
            # Process result
            self.process_result(observable, result)
    except Exception as e:
        self.logger.exception(f"Error processing {observable.value}: {str(e)}")
        # Optionally add error context to the observable
        observable.add_context("My Analytics", {
            "source": "My Analytics Task",
            "error": str(e)
        })
```

Sources: [plugins/analytics/public/virustotal_api.py:158-191](), [plugins/analytics/public/malshare.py:46-102]()

## Complete Example: Creating a Custom Analytics Task

Let's walk through creating a complete analytics task that fetches information about IP addresses from a hypothetical API:

```python
import logging
import requests

from core import taskmanager
from core.config.config import yeti_config
from core.schemas import task
from core.schemas.observable import Observable, ObservableType
from core.schemas.observables import ipv4, hostname

class ExampleAPIClient:
    API_URL = "https://api.example.com/v1"
    
    @staticmethod
    def fetch_ip_info(ip_address):
        url = f"{ExampleAPIClient.API_URL}/ip/{ip_address}"
        api_key = yeti_config.get("example_api", "api_key")
        headers = {"Authorization": f"Bearer {api_key}"}
        
        try:
            response = requests.get(
                url, 
                headers=headers,
                proxies=yeti_config.get("proxy")
            )
            if response.status_code == 200:
                return response.json()
            else:
                logging.error(f"API request failed: {response.status_code}")
                return None
        except Exception as e:
            logging.error(f"Error fetching IP info: {str(e)}")
            return None

class IPInfoAnalytics(task.OneShotTask):
    _defaults = {
        "name": "IP Information Lookup",
        "description": "Retrieves information about an IP address from Example API",
        "group": "Example Analytics"
    }
    
    acts_on: list[ObservableType] = [ObservableType.ipv4]
    
    def each(self, ip: ipv4.IPv4):
        # Fetch information from API
        result = ExampleAPIClient.fetch_ip_info(ip.value)
        
        if not result:
            self.logger.info(f"No information found for {ip.value}")
            return
        
        # Add context to the IP observable
        context = {
            "source": "Example API",
            "country": result.get("country"),
            "city": result.get("city"),
            "isp": result.get("isp"),
            "asn": result.get("asn")
        }
        ip.add_context("ExampleAPI", context)
        
        # Add tags if malicious
        if result.get("is_malicious"):
            ip.tag(["malicious", result.get("threat_type")])
        
        # Create relationships if applicable
        if result.get("hostnames"):
            for hostname_str in result.get("hostnames"):
                hostname_obj = hostname.Hostname(value=hostname_str).save()
                ip.link_to(hostname_obj, "resolves_to", "Example API")

# Register the task with the task manager
taskmanager.TaskManager.register_task(IPInfoAnalytics)
```

Sources: [plugins/analytics/public/virustotal_api.py](), [plugins/analytics/public/shodan_api.py]()

## Best Practices

1. **API Key Management**:
   - Always retrieve API keys from the YETI configuration system
   - Don't hardcode sensitive information

2. **Error Handling**:
   - Implement proper error handling for API requests
   - Log errors with sufficient information
   - Consider adding error information as context to observables

3. **Performance**:
   - Be mindful of API rate limits
   - Avoid unnecessary API requests
   - Consider batch processing where applicable

4. **Context Structure**:
   - Use consistent naming for context sources
   - Structure context data in a meaningful way
   - Include source attribution

5. **Documentation**:
   - Include detailed docstrings
   - Clearly document what the task does and how it works
   - Document required configuration parameters

Sources: [plugins/analytics/public/virustotal_api.py:17-22](), [plugins/analytics/public/dockerhub.py:156-168]()

## Deployment Considerations

After creating a custom analytics task, follow these steps to deploy it:

1. Place the Python file in one of these directories:
   - `plugins/analytics/public/` for analytics that can be shared
   - `plugins/analytics/private/` for organization-specific analytics

2. Restart the YETI workers to load the new task:
   ```
   docker-compose restart workers
   ```

3. Configure any required API keys in the YETI configuration

4. The new task will appear in the YETI web interface under Analytics

Sources: [plugins/events/private/README.md]()

## Debugging Tips

1. Use the logger to output debug information:
   ```python
   self.logger.debug(f"Processing observable: {observable.value}")
   ```

2. Check the worker logs for errors:
   ```
   docker-compose logs -f workers
   ```

3. Test the API client separately before implementing the full task

4. Use the `--debug` flag when starting consumers for more verbose logging:
   ```
   python core/events/consumers.py --debug events
   ```

Sources: [core/events/consumers.py:180-183]()