<!-- source: DeepWiki mcp.deepwiki.com · repo fkie-cad/FACT_core · page 3 System Architecture · fetched 2026-11-16 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/check_signatures.py](src/check_signatures.py)
- [src/compile_yara_signatures.py](src/compile_yara_signatures.py)
- [src/fact_base.py](src/fact_base.py)
- [src/flask_app_wrapper.py](src/flask_app_wrapper.py)
- [src/helperFunctions/program_setup.py](src/helperFunctions/program_setup.py)
- [src/install.py](src/install.py)
- [src/start_fact.py](src/start_fact.py)
- [src/start_fact_backend.py](src/start_fact_backend.py)
- [src/start_fact_database.py](src/start_fact_database.py)
- [src/start_fact_frontend.py](src/start_fact_frontend.py)
- [src/test/unit/helperFunctions/test_program_setup.py](src/test/unit/helperFunctions/test_program_setup.py)
- [src/update_statistic.py](src/update_statistic.py)
- [src/version.py](src/version.py)
- [src/web_interface/templates/about.html](src/web_interface/templates/about.html)
- [src/web_interface/templates/base.html](src/web_interface/templates/base.html)

</details>



## Purpose and Scope

This page provides an overview of FACT's distributed architecture and how the main components interact. FACT is designed as a multi-service system with three primary services that communicate through a Redis-based message broker. The architecture emphasizes process isolation, parallel execution, and scalability.

For detailed information about individual components, see [Component Overview](#3.1). For details about the communication system, see [InterCom Communication System](#3.2). For the complete firmware processing flow, see [Data Flow and Pipeline](#3.3).

## Distributed Three-Service Architecture

FACT implements a distributed architecture consisting of three independent services:

| Service | Entry Point | Primary Responsibility |
|---------|-------------|------------------------|
| **Frontend** | `start_fact_frontend.py` | Web interface, REST API, GraphQL endpoint, user interaction |
| **Backend** | `start_fact_backend.py` | Unpacking, analysis execution, comparison processing |
| **Database** | `start_fact_database.py` | PostgreSQL connection management, health monitoring |

### System Orchestration

The `start_fact.py` script serves as the main orchestrator, spawning and managing all three services as independent processes. It handles lifecycle management, signal propagation, and graceful shutdown.

```mermaid
graph TB
    StartFact["start_fact.py<br/>Main Orchestrator"]
    
    subgraph "Service Processes"
        Frontend["start_fact_frontend.py<br/>FactFrontend"]
        Backend["start_fact_backend.py<br/>FactBackend"]
        Database["start_fact_database.py<br/>FactDb"]
    end
    
    subgraph "Shared Infrastructure"
        Postgres[("PostgreSQL<br/>Port 5432")]
        Redis[("Redis<br/>Port 6379")]
    end
    
    StartFact -->|"_start_component('frontend')"| Frontend
    StartFact -->|"_start_component('backend')"| Backend
    StartFact -->|"_start_component('database')"| Database
    
    Frontend --> Postgres
    Frontend --> Redis
    Backend --> Postgres
    Backend --> Redis
    Database --> Postgres
    
    StartFact -.->|"SIGTERM/SIGINT<br/>shutdown"| Frontend
    StartFact -.->|"SIGTERM/SIGINT<br/>shutdown"| Backend
    StartFact -.->|"SIGTERM/SIGINT<br/>shutdown"| Database
```

**Sources:** [src/start_fact.py:39-121](), [src/start_fact_frontend.py:63-89](), [src/start_fact_backend.py:40-107](), [src/start_fact_database.py:32-48]()

### Service Lifecycle Management

Each service inherits from `FactBase`, which provides common functionality for initialization, signal handling, and shutdown coordination. The orchestrator uses Unix signals to control component lifecycle:

```mermaid
sequenceDiagram
    participant User
    participant StartFact as start_fact.py
    participant Frontend as FactFrontend
    participant Backend as FactBackend
    participant Database as FactDb
    
    User->>StartFact: Execute start_fact.py
    StartFact->>Database: Popen(start_fact_database)
    Database->>Database: _check_postgres_connection()
    StartFact->>Frontend: Popen(start_fact_frontend)
    Frontend->>Frontend: UwsgiServer.start()
    StartFact->>Backend: Popen(start_fact_backend)
    Backend->>Backend: Initialize schedulers
    
    Note over StartFact,Database: Services run independently
    
    User->>StartFact: Ctrl+C (SIGINT)
    StartFact->>Backend: SIGUSR1
    Backend->>Backend: shutdown()
    StartFact->>Frontend: SIGUSR1
    Frontend->>Frontend: shutdown()
    StartFact->>Database: SIGUSR1
    Database->>Database: shutdown()
```

**Sources:** [src/start_fact.py:86-103](), [src/start_fact.py:106-114](), [src/fact_base.py:34-96]()

## Process Architecture

FACT employs an extensive multiprocess architecture to achieve parallelism and fault isolation. The backend service manages multiple worker pools for different tasks:

```mermaid
graph TB
    subgraph "FactBackend Main Process"
        BackendMain["FactBackend<br/>Main Thread"]
        UnpackSched["UnpackingScheduler"]
        AnalysisSched["AnalysisScheduler"]
        CompareSched["ComparisonScheduler"]
        Intercom["InterComBackEndBinding"]
        LockMgr["UnpackingLockManager"]
    end
    
    subgraph "Unpacking Workers"
        UW1["Worker 1"]
        UW2["Worker 2"]
        UWN["Worker N"]
    end
    
    subgraph "Analysis Workers"
        AW1["Plugin Runner 1<br/>ExceptionSafeProcess"]
        AW2["Plugin Runner 2<br/>ExceptionSafeProcess"]
        AW3["Plugin Runner 3<br/>ExceptionSafeProcess"]
        AWN["Plugin Runner N<br/>ExceptionSafeProcess"]
    end
    
    subgraph "Comparison Workers"
        CW1["Comparison Worker 1"]
        CW2["Comparison Worker 2"]
    end
    
    BackendMain --> UnpackSched
    BackendMain --> AnalysisSched
    BackendMain --> CompareSched
    BackendMain --> Intercom
    BackendMain --> LockMgr
    
    UnpackSched --> UW1 & UW2 & UWN
    AnalysisSched --> AW1 & AW2 & AW3 & AWN
    CompareSched --> CW1 & CW2
```

**Sources:** [src/start_fact_backend.py:45-63](), [src/scheduler/analysis/__init__.py](), [src/scheduler/unpacking_scheduler.py](), [src/scheduler/comparison_scheduler.py]()

### Resource Management

The backend monitors system resources and file descriptor usage. FACT processes can open hundreds of file descriptors due to multiprocessing queues and Redis connections:

| Component | File Descriptors (Init) | File Descriptors (Running) |
|-----------|-------------------------|----------------------------|
| `FactBase` | 7 | 7 |
| `UnpackingLockManager` | 2 | 2 |
| `AnalysisScheduler` | 200 | 494 |
| `UnpackingScheduler` | 2 | 22 |
| `ComparisonScheduler` | 3 | 7 |
| `InterComBackEndBinding` | 0 | 24 |
| **Total Backend** | **214** | **556** |

The system automatically adjusts the soft ulimit if needed to prevent "too many open files" errors.

**Sources:** [src/start_fact_backend.py:109-159]()

## Frontend Architecture

The frontend service wraps a Flask application with uWSGI for production deployment:

```mermaid
graph TB
    subgraph "FactFrontend Process"
        FrontendMain["FactFrontend<br/>start_fact_frontend.py"]
        UwsgiServer["UwsgiServer"]
    end
    
    subgraph "uWSGI Application Server"
        FlaskApp["flask_app_wrapper.py<br/>create_web_interface()"]
        WebFrontEnd["WebFrontEnd<br/>Flask application"]
    end
    
    subgraph "Flask Routes"
        DBRoutes["DatabaseRoutes"]
        AnalysisRoutes["AnalysisRoutes"]
        CompareRoutes["CompareRoutes"]
        IORoutes["IORoutes"]
        AjaxRoutes["AjaxRoutes"]
    end
    
    subgraph "Supporting Services"
        Radare["Radare2 Docker<br/>docker-compose.yml"]
        Hasura["Hasura GraphQL"]
    end
    
    FrontendMain -->|"UwsgiServer.start()"| UwsgiServer
    UwsgiServer -->|"import flask_app_wrapper"| FlaskApp
    FlaskApp -->|"WebFrontEnd()"| WebFrontEnd
    WebFrontEnd --> DBRoutes & AnalysisRoutes & CompareRoutes & IORoutes & AjaxRoutes
    
    FrontendMain -.->|"docker compose up"| Radare
```

**Sources:** [src/start_fact_frontend.py:43-89](), [src/flask_app_wrapper.py:29-42](), [src/web_interface/frontend_main.py]()

## Inter-Service Communication

Services communicate through a Redis-based InterCom system that provides task queues and request-response patterns. The system uses Redis data structures (lists for queues, key-value pairs for responses) to implement 14 different listener types.

```mermaid
graph LR
    subgraph "Frontend"
        FEBinding["InterComFrontEndBinding"]
    end
    
    subgraph "Redis Queues"
        AnalysisQueue["analysis_task"]
        CompareQueue["compare_task"]
        UpdateQueue["update_task"]
        ResponseKeys["response:<task_id>"]
    end
    
    subgraph "Backend"
        BEBinding["InterComBackEndBinding"]
        AS["AnalysisScheduler"]
        CS["ComparisonScheduler"]
        US["UnpackingScheduler"]
    end
    
    FEBinding -->|"add_analysis_task()"| AnalysisQueue
    FEBinding -->|"add_compare_task()"| CompareQueue
    FEBinding -->|"add_re_analyze_task()"| UpdateQueue
    
    AnalysisQueue --> BEBinding
    CompareQueue --> BEBinding
    UpdateQueue --> BEBinding
    
    BEBinding --> AS
    BEBinding --> CS
    BEBinding --> US
    
    BEBinding -->|"set response"| ResponseKeys
    ResponseKeys -->|"blocking wait"| FEBinding
```

For comprehensive details about the InterCom system, see [InterCom Communication System](#3.2).

**Sources:** [src/intercom/front_end_binding.py](), [src/intercom/back_end_binding.py]()

## Configuration and Deployment

### Configuration Management

FACT uses a centralized TOML-based configuration system managed through Pydantic models:

```mermaid
graph TB
    ConfigFile["fact-core-config.toml"]
    
    subgraph "Configuration Module"
        ConfigLoad["config.load()"]
        Common["config.common<br/>CommonConfig"]
        Frontend["config.frontend<br/>FrontendConfig"]
        Backend["config.backend<br/>BackendConfig"]
    end
    
    subgraph "Service Usage"
        FactFrontend["FactFrontend"]
        FactBackend["FactBackend"]
        FactDb["FactDb"]
    end
    
    ConfigFile --> ConfigLoad
    ConfigLoad --> Common
    ConfigLoad --> Frontend
    ConfigLoad --> Backend
    
    Common --> FactFrontend & FactBackend & FactDb
    Frontend --> FactFrontend
    Backend --> FactBackend
```

**Sources:** [src/config/__init__.py](), [src/fact_base.py:44]()

### Deployment Models

FACT supports two primary deployment models:

#### Simple Deployment (Single Machine)

All three services run on the same host, sharing the same PostgreSQL and Redis instances. This is the default installation mode.

```mermaid
graph TB
    subgraph "Single Host Machine"
        subgraph "FACT Services"
            Frontend[Frontend Service<br/>Port 5000]
            Backend[Backend Service]
            Database[Database Service]
        end
        
        subgraph "Data Stores"
            Postgres[PostgreSQL<br/>Port 5432]
            Redis[Redis<br/>Port 6379]
        end
        
        subgraph "File System"
            FirmwareStorage["/data_storage/firmware_file_storage"]
            DockerMount["/data_storage/docker_mount_base_dir"]
        end
        
        Frontend --> Postgres
        Frontend --> Redis
        Backend --> Postgres
        Backend --> Redis
        Backend --> FirmwareStorage
        Backend --> DockerMount
        Database --> Postgres
    end
```

#### Distributed Deployment (Multiple Machines)

Services can be deployed on separate machines by configuring PostgreSQL and Redis connection strings. This allows horizontal scaling of analysis capacity.

```mermaid
graph TB
    subgraph "Frontend Machine"
        FE[Frontend Service]
    end
    
    subgraph "Backend Machine 1"
        BE1[Backend Service 1]
    end
    
    subgraph "Backend Machine 2"
        BE2[Backend Service 2]
    end
    
    subgraph "Database Machine"
        DB[Database Service]
        PG[(PostgreSQL)]
        RD[(Redis)]
    end
    
    subgraph "Shared Storage"
        NFS[NFS/Shared Filesystem<br/>firmware_file_storage]
    end
    
    FE --> PG
    FE --> RD
    BE1 --> PG
    BE1 --> RD
    BE1 --> NFS
    BE2 --> PG
    BE2 --> RD
    BE2 --> NFS
    DB --> PG
```

In distributed mode:
- Multiple backend instances can process analyses in parallel
- All backends must have access to shared firmware storage (e.g., via NFS)
- PostgreSQL and Redis must be network-accessible to all services
- The database service can run anywhere with PostgreSQL access

**Sources:** [src/config/common.py](), [src/config/backend.py](), [src/config/frontend.py]()

## Component Dependencies

The three services have distinct dependency profiles:

| Dependency Type | Frontend | Backend | Database |
|-----------------|----------|---------|----------|
| **Python Packages** | Flask, uWSGI, Jinja2 | Analysis plugins, Docker SDK | SQLAlchemy, psycopg2 |
| **External Services** | PostgreSQL, Redis, Hasura, Radare2 | PostgreSQL, Redis, Docker daemon | PostgreSQL |
| **File System Access** | Read-only firmware storage | Read-write firmware storage, Docker mounts | None |
| **Network Ports** | 5000 (HTTP), 8008 (Hasura) | None (client only) | None (client only) |

**Sources:** [src/install/frontend.py](), [src/install/backend.py](), [src/install/db.py]()

## Installation and Startup

The installation process configures all three components:

```mermaid
graph TB
    PreInstall["pre_install.sh<br/>Docker setup"]
    InstallPy["install.py<br/>Main installer"]
    
    subgraph "Installation Steps"
        Common["common.py<br/>Shared dependencies"]
        DbInstall["db.py<br/>PostgreSQL 17"]
        FeInstall["frontend.py<br/>Web dependencies"]
        BeInstall["backend.py<br/>Analysis plugins"]
    end
    
    subgraph "Startup"
        StartFact["start_fact.py"]
        FeStart["start_fact_frontend"]
        BeStart["start_fact_backend"]
        DbStart["start_fact_database"]
    end
    
    PreInstall --> InstallPy
    InstallPy --> Common --> DbInstall
    InstallPy --> FeInstall
    InstallPy --> BeInstall
    
    DbInstall --> DbStart
    FeInstall --> FeStart
    BeInstall --> BeStart
    
    StartFact -->|"spawns"| DbStart
    StartFact -->|"spawns"| FeStart
    StartFact -->|"spawns"| BeStart
```

**Sources:** [src/install.py:164-204](), [src/start_fact.py:86-103]()

## Health Monitoring

Each service implements health monitoring through the `WorkLoadStatistic` system:

```mermaid
graph TB
    subgraph "Frontend Monitoring"
        FEStat["WorkLoadStatistic<br/>component='frontend'"]
        FEMetrics["Request counts<br/>Response times"]
    end
    
    subgraph "Backend Monitoring"
        BEStat["WorkLoadStatistic<br/>component='backend'"]
        BeMetrics["unpacking_workload<br/>analysis_workload"]
    end
    
    subgraph "Database Monitoring"
        DbStat["WorkLoadStatistic<br/>component='database'"]
        DbMetrics["Connection status"]
    end
    
    subgraph "Redis Storage"
        WorkloadKeys["Workload Keys<br/>Updated every 5s"]
    end
    
    FEStat --> WorkloadKeys
    BEStat --> WorkloadKeys
    DbStat --> WorkloadKeys
    
    FEStat --> FEMetrics
    BEStat --> BeMetrics
    DbStat --> DbMetrics
```

The workload statistics are updated every 5 seconds and stored in Redis, making them accessible to the web interface for real-time system monitoring.

**Sources:** [src/fact_base.py:53](), [src/fact_base.py:91-109](), [src/start_fact_backend.py:81-85](), [src/statistic/work_load.py]()

---

