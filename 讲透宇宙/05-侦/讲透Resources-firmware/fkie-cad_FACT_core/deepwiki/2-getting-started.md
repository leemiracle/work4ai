<!-- source: DeepWiki mcp.deepwiki.com · repo fkie-cad/FACT_core · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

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



This page provides a practical guide to installing, configuring, and running FACT for the first time. It covers the essential steps from system requirements through to verifying a working installation.

For detailed information about the architecture and how components interact, see [System Architecture](#3). For information about specific analysis features, see [Backend Analysis System](#5). For web interface usage, see [Web Interface](#4).

## Overview

FACT is a multi-component system that requires:
1. Installation of dependencies and components
2. Configuration via TOML files
3. Starting three main services (Database, Backend, Frontend)

The system is designed to run on Linux distributions with Python 3.10-3.12. While FACT can be installed on a single machine, it supports distributed deployment where components run on separate servers.

## System Requirements

| Component | Minimal | Recommended |
|-----------|---------|-------------|
| CPU Cores | 4 | 16 |
| RAM | 8 GB | 64 GB |
| Disk Space | 10 GB (base) | 10+ GB (plus storage) |
| OS | Debian 12, Ubuntu 22.04/24.04 | Same |
| Python | 3.10-3.12 | 3.11+ |

Sources: [README.md:65-93]()

## Installation Workflow

The installation process consists of two phases: pre-installation setup and component installation.

```mermaid
flowchart TD
    Start["User runs installation"]
    PreInstall["pre_install.sh<br/>Install Docker, create venv"]
    Reboot["System Reboot<br/>(required for Docker)"]
    InstallPy["install.py<br/>Main installer script"]
    
    subgraph "Component Installation"
        Common["install/common.py<br/>Shared dependencies"]
        DB["install/db.py<br/>PostgreSQL 17"]
        Backend["install/backend.py<br/>Analysis plugins"]
        Frontend["install/frontend.py<br/>Web interface"]
    end
    
    subgraph "Docker Images"
        BackendDocker["Backend Docker Images<br/>Unpacker container"]
        FrontendDocker["Frontend Docker Images<br/>Radare2 container"]
        PluginDocker["Plugin Docker Images<br/>Analysis-specific containers"]
    end
    
    ConfigFile["fact-core-config.toml<br/>Configuration file"]
    Verify["Verification<br/>Check installation"]
    
    Start --> PreInstall
    PreInstall --> Reboot
    Reboot --> InstallPy
    InstallPy --> Common
    Common --> DB
    Common --> Frontend
    Common --> Backend
    Frontend --> FrontendDocker
    Backend --> BackendDocker
    Backend --> PluginDocker
    DB --> ConfigFile
    Frontend --> ConfigFile
    Backend --> ConfigFile
    ConfigFile --> Verify
```

**Sources:** [src/install.py:1-216](), [README.md:63-119]()

### Installation Entry Points

The installation system provides two main scripts:

| Script | Purpose | Location |
|--------|---------|----------|
| `pre_install.sh` | Docker setup, requires reboot | `install/pre_install.sh` |
| `install.py` | Main component installer | `src/install.py` |

The `install.py` script accepts arguments to control what gets installed:

```
# Install all components (default)
python3 src/install.py

# Install specific components
python3 src/install.py --backend
python3 src/install.py --frontend --db

# Skip common dependencies
python3 src/install.py --backend --no-common

# Install Docker images only
python3 src/install.py --backend-docker-images
```

**Sources:** [src/install.py:49-95](), [src/install.py:164-212]()

## Configuration System

FACT uses a TOML-based configuration system with Pydantic validation. The main configuration file is `fact-core-config.toml`, which is organized into three sections:

```mermaid
graph TB
    ConfigFile["fact-core-config.toml<br/>Main configuration"]
    
    subgraph "Configuration Sections"
        Common["[common]<br/>PostgreSQL, Redis,<br/>Logging settings"]
        Frontend["[frontend]<br/>Web server, Authentication,<br/>Hasura, Radare"]
        Backend["[backend]<br/>Unpacking, Analysis,<br/>Docker settings"]
    end
    
    subgraph "Python Configuration Module"
        ConfigPy["config.py<br/>Pydantic models"]
        CommonModel["CommonConfig<br/>Database credentials"]
        FrontendModel["FrontendConfig<br/>Server port, auth"]
        BackendModel["BackendConfig<br/>Worker counts, directories"]
    end
    
    ConfigFile --> Common
    ConfigFile --> Frontend
    ConfigFile --> Backend
    
    Common --> ConfigPy
    Frontend --> ConfigPy
    Backend --> ConfigPy
    
    ConfigPy --> CommonModel
    ConfigPy --> FrontendModel
    ConfigPy --> BackendModel
```

**Sources:** [src/install.py:165](), [src/fact_base.py:44]()

For detailed configuration options, see [Configuration](#2.2).

## Starting FACT

FACT provides multiple ways to start the system depending on your deployment needs.

### Standard Startup Process

The standard method uses `start_fact.py`, which orchestrates all components:

```mermaid
sequenceDiagram
    participant User
    participant StartFact as start_fact.py
    participant DB as start_fact_database.py
    participant Frontend as start_fact_frontend.py
    participant Backend as start_fact_backend.py
    participant Postgres as PostgreSQL
    participant Redis as Redis
    
    User->>StartFact: Execute script
    StartFact->>StartFact: setup_argparser()<br/>setup_logging()
    StartFact->>StartFact: config.load()
    
    StartFact->>DB: Spawn process
    DB->>Postgres: Check connection
    Postgres-->>DB: Connection OK
    
    StartFact->>Frontend: Spawn process
    Frontend->>Frontend: Start Radare container
    Frontend->>Frontend: Start UwsgiServer
    
    StartFact->>Backend: Spawn process
    Backend->>Backend: Create UnpackingLockManager
    Backend->>Backend: Start AnalysisScheduler
    Backend->>Backend: Start UnpackingScheduler
    Backend->>Backend: Start ComparisonScheduler
    Backend->>Backend: Start InterComBackEndBinding
    
    StartFact->>StartFact: Monitor loop (5s interval)
    
    User->>StartFact: Ctrl+C (SIGINT)
    StartFact->>Backend: SIGUSR1
    Backend->>Backend: Shutdown schedulers
    StartFact->>Frontend: SIGUSR1
    Frontend->>Frontend: Stop uwsgi
    StartFact->>DB: SIGUSR1
```

**Sources:** [src/start_fact.py:39-120](), [src/fact_base.py:34-133]()

### Component Startup Details

Each component inherits from `FactBase` and follows a standard initialization pattern:

```mermaid
classDiagram
    class FactBase {
        +String PROGRAM_NAME
        +String COMPONENT
        +args: Namespace
        +work_load_stat: WorkLoadStatistic
        +run: bool
        +__init__()
        +start()
        +main()
        +shutdown()
        +_update_component_workload()
    }
    
    class FactDb {
        +COMPONENT = "database"
        +_check_postgres_connection()
    }
    
    class FactFrontend {
        +COMPONENT = "frontend"
        +server: UwsgiServer
        +main()
        +shutdown()
    }
    
    class FactBackend {
        +COMPONENT = "backend"
        +analysis_service: AnalysisScheduler
        +unpacking_service: UnpackingScheduler
        +compare_service: ComparisonScheduler
        +intercom: InterComBackEndBinding
        +start()
        +shutdown()
    }
    
    FactBase <|-- FactDb
    FactBase <|-- FactFrontend
    FactBase <|-- FactBackend
```

**Sources:** [src/fact_base.py:34-133](), [src/start_fact_database.py:32-53](), [src/start_fact_frontend.py:63-93](), [src/start_fact_backend.py:40-107]()

### Starting Individual Components

For distributed deployments or debugging, components can be started individually:

```bash
# Start database service only
./start_fact_database

# Start frontend with custom config
./start_fact_frontend -C /path/to/config.toml -L DEBUG

# Start backend without radare
./start_fact_backend --no-radare
```

The component scripts accept these common arguments:

| Argument | Purpose | Example |
|----------|---------|---------|
| `-C`, `--config_file` | Custom config path | `-C config.toml` |
| `-l`, `--log_file` | Custom log file | `-l /tmp/fact.log` |
| `-L`, `--log_level` | Console log level | `-L DEBUG` |
| `-t`, `--testing` | Shutdown after one iteration | `-t` |
| `--no-radare` | Skip Radare2 container | `--no-radare` |

**Sources:** [src/helperFunctions/program_setup.py:32-56](), [src/start_fact.py:77-103]()

## First Steps After Installation

### 1. Verify Installation

After installation, verify that all components start correctly:

```bash
# Start FACT
python3 src/start_fact.py

# Expected output:
# [INFO]: Starting FACT DB-Service
# [INFO]: Starting FACT Frontend  
# [INFO]: Starting FACT Backend
# [INFO]: Successfully started FACT Backend
# [INFO]: Successfully started FACT Frontend
```

**Sources:** [src/fact_base.py:98-110]()

### 2. Access Web Interface

The web interface is available at:
- Default: `http://localhost:5000`
- With nginx: `https://localhost`

The frontend is served by uWSGI, configured via `uwsgi_config.ini`:

```mermaid
graph LR
    Browser["Web Browser"]
    Nginx["nginx<br/>(optional)"]
    Uwsgi["uWSGI Server<br/>uwsgi_config.ini"]
    Flask["Flask Application<br/>flask_app_wrapper.py"]
    WebFrontEnd["WebFrontEnd<br/>web_interface/frontend_main.py"]
    
    Browser --> Nginx
    Nginx --> Uwsgi
    Browser -.direct.-> Uwsgi
    Uwsgi --> Flask
    Flask --> WebFrontEnd
```

**Sources:** [src/start_fact_frontend.py:43-61](), [src/flask_app_wrapper.py:29-42](), [README.md:129-130]()

### 3. System Health Check

Access the system health page at `/system_health` to verify all components are running:

- Backend scheduler status
- Analysis plugin status  
- Database connection
- Redis connection
- Work load statistics

For details on monitoring, see [System Health Monitoring](#7.2).

### 4. Upload Test Firmware

To verify the analysis pipeline:

1. Navigate to `/upload`
2. Upload a firmware image
3. Select analysis plugins
4. Monitor progress on `/system_health`
5. View results when analysis completes

For details on the upload process, see [Upload and Downloads](#4.4).

## Logging and Debugging

FACT uses Python's logging module with separate log files for each component:

```mermaid
graph TB
    subgraph "Log Configuration"
        Config["fact-core-config.toml<br/>[common.logging]"]
        Level["level = 'INFO'"]
        FrontendLog["file_frontend = '/tmp/fact_frontend.log'"]
        BackendLog["file_backend = '/tmp/fact_backend.log'"]
        DatabaseLog["file_database = '/tmp/fact_database.log'"]
    end
    
    subgraph "Logging Setup"
        ProgramSetup["helperFunctions/program_setup.py<br/>setup_logging()"]
        FileHandler["FileHandler<br/>Log to file"]
        ConsoleHandler["StreamHandler<br/>ColoringFormatter"]
    end
    
    Config --> Level
    Config --> FrontendLog
    Config --> BackendLog
    Config --> DatabaseLog
    
    Level --> ProgramSetup
    FrontendLog --> ProgramSetup
    BackendLog --> ProgramSetup
    DatabaseLog --> ProgramSetup
    
    ProgramSetup --> FileHandler
    ProgramSetup --> ConsoleHandler
```

**Sources:** [src/helperFunctions/program_setup.py:58-104](), [src/install.py:98-121]()

### Adjusting Log Levels

Override log levels at runtime:

```bash
# Debug level for all output
python3 src/start_fact.py -L DEBUG

# Custom log file
python3 src/start_fact_backend.py -l /var/log/fact/backend.log
```

**Sources:** [src/helperFunctions/program_setup.py:32-56]()

## Shutdown Process

FACT handles graceful shutdown through signal handlers:

```mermaid
sequenceDiagram
    participant User
    participant StartFact as start_fact.py
    participant Backend as FactBackend
    participant Frontend as FactFrontend
    participant Database as FactDb
    
    User->>StartFact: Ctrl+C (SIGINT)
    StartFact->>StartFact: _handle_sigterm()
    StartFact->>StartFact: shutdown()
    StartFact->>StartFact: self.run = False
    
    StartFact->>Backend: os.kill(pid, SIGUSR1)
    Backend->>Backend: shutdown_listener()
    Backend->>Backend: intercom.shutdown()
    Backend->>Backend: compare_service.shutdown()
    Backend->>Backend: unpacking_service.shutdown()
    Backend->>Backend: analysis_service.shutdown()
    Backend->>Backend: work_load_stat.shutdown()
    Backend-->>StartFact: Process terminated
    
    StartFact->>Frontend: os.kill(pid, SIGUSR1)
    Frontend->>Frontend: shutdown_listener()
    Frontend->>Frontend: server.shutdown()
    Frontend->>Frontend: Stop Radare container
    Frontend-->>StartFact: Process terminated
    
    StartFact->>Database: os.kill(pid, SIGUSR1)
    Database->>Database: shutdown_listener()
    Database->>Database: work_load_stat.shutdown()
    Database-->>StartFact: Process terminated
```

**Sources:** [src/start_fact.py:106-114](), [src/fact_base.py:69-86](), [src/start_fact_backend.py:71-79](), [src/start_fact_frontend.py:83-88]()

## Testing Mode

For development and testing, FACT supports a testing mode that performs a single iteration and exits:

```bash
python3 src/start_fact.py --testing
```

This flag:
- Causes components to exit after initialization
- Skips the main monitoring loop
- Useful for CI/CD pipelines
- Used extensively in integration tests

**Sources:** [src/fact_base.py:98-110](), [src/start_fact.py:64-67]()

## Common Installation Issues

### PostgreSQL Connection Failures

If the database service fails to start with connection errors:

1. Verify PostgreSQL is running: `systemctl status postgresql`
2. Check database configuration in `fact-core-config.toml`
3. Ensure database was initialized by `install/db.py`

**Sources:** [src/start_fact_database.py:42-47]()

### Docker Permission Issues

If backend fails with Docker-related errors:

1. Ensure user is in `docker` group: `groups $USER`
2. Verify Docker daemon is running: `systemctl status docker`
3. Check Docker mount directory permissions: [src/start_fact_backend.py:88-97]()

**Sources:** [src/start_fact_backend.py:88-97]()

### Open File Limit Errors

If backend crashes with "too many open files":

1. Check current limits: `ulimit -n`
2. FACT attempts to increase soft limit automatically
3. Increase hard limit if needed: `ulimit -Hn 4096`

**Sources:** [src/start_fact_backend.py:109-159]()

## Next Steps

After successfully starting FACT:

- For detailed installation options, see [Installation](#2.1)
- For configuration customization, see [Configuration](#2.2)
- For understanding dependencies, see [Dependencies](#2.3)
- For component startup details, see [Starting the System](#2.4)
- For uploading firmware, see [Upload and Downloads](#4.4)
- For understanding the analysis process, see [Data Flow and Pipeline](#3.3)

---

