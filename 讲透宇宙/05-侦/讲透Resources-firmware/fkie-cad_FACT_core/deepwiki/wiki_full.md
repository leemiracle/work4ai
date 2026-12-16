# Page: Overview

# Overview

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



The Firmware Analysis and Comparison Tool (FACT) is an advanced system designed to automate firmware security analysis. This page introduces FACT's purpose, architecture, and major components to help new users and developers understand the system.

## Purpose and Scope

FACT enables security researchers, firmware analysts, and developers to analyze firmware packages and track the content of embedded devices by providing:

- Automated firmware unpacking and analysis
- Component identification and software composition analysis
- Vulnerability identification through CVE matching
- Comparison capabilities to identify changes between firmware versions
- Both a web interface and REST API for interacting with the system

For detailed installation instructions, see [Getting Started](#2). For a deep dive into the system architecture, see [System Architecture](#3).

## System Architecture Overview

FACT follows a modular, multi-process architecture with three main components: frontend, backend, and database service. These components communicate via an InterCom service that handles inter-process communication.

### High-Level Component Architecture

```mermaid
graph TD
    User([User]) --- WebUI["Web Interface"]
    Admin([Administrator]) --- CLI["Command Line Tools"]
    
    subgraph "Core Components"
        WebUI --> Frontend["Frontend Service"]
        CLI --> Frontend
        Frontend <--> Intercom["InterCom Service"]
        Intercom <--> Backend["Backend Service"]
        Intercom <--> DB["Database Service"]
        Backend --> Scheduler["Scheduler System"]
        
        Scheduler --> Analysis["Analysis System"]
        Scheduler --> Unpacking["Unpacking System"]
        Scheduler --> Comparison["Comparison System"]
        
        Analysis --> PluginSystem["Analysis Plugins"]
        
        FS[("File Storage")] --- Backend
        PostgreSQL[("PostgreSQL Database")] --- DB
    end
    
    REST["REST API"] --- Frontend
```

Sources: [src/start_fact.py](), [src/start_fact_backend.py:42-82](), [src/start_fact_frontend.py:63-86](), [src/start_fact_database.py:32-40]()

### Component Roles

1. **Frontend Service**:
   - Provides the web interface for users to interact with FACT
   - Exposes REST API endpoints for programmatic access
   - Handles user authentication and access control
   - Visualizes analysis results through various views

2. **Backend Service**:
   - Manages firmware analysis, unpacking, and comparison workflows
   - Coordinates scheduling of tasks through specialized schedulers
   - Handles file management and storage organization
   - Executes analysis plugins on firmware components

3. **Database Service**:
   - Stores analysis results and metadata in PostgreSQL
   - Manages physical storage of firmware files
   - Provides interfaces for frontend and backend to query data

4. **InterCom Service**:
   - Facilitates communication between frontend, backend, and database
   - Manages request routing and response handling
   - Provides a consistent interface across components

Sources: [README.md:34-59](), [src/fact_base.py:34-132](), [src/start_fact_backend.py:41-69]()

## System Startup and Operation

FACT uses a coordinated startup process through the `start_fact.py` script, which launches all components in the correct order.

```mermaid
sequenceDiagram
    participant User
    participant Start as "start_fact.py"
    participant DB as "Database Service"
    participant FE as "Frontend Service"
    participant BE as "Backend Service"
    
    User->>Start: Launch FACT
    Start->>DB: Start database service
    DB-->>Start: Running
    Start->>FE: Start frontend service
    FE-->>Start: Running
    Start->>BE: Start backend service
    BE-->>Start: Running
    BE->>BE: Initialize analysis plugins
    BE->>BE: Start schedulers
    FE->>FE: Start web server
    User->>FE: Access web interface
```

Sources: [src/start_fact.py:39-120](), [src/fact_base.py:98-110]()

## Analysis Workflow

FACT processes firmware using a multi-stage workflow that extracts and analyzes content in depth.

```mermaid
flowchart TD
    Upload["Upload Firmware"] --> Unpack["Unpack Firmware"]
    Unpack --> Extract["Extract Files"]
    Extract --> AnalyzeLoop["Analyze Each File"]
    AnalyzeLoop --> Plugins["Run Analysis Plugins"]
    Plugins --> Store["Store Results"]
    Store --> Results["View Results"]
    
    subgraph "Optional Analysis"
        Results --> Compare["Compare Firmware"]
        Results --> Search["Binary Pattern Search"]
    end
```

Sources: [src/start_fact_backend.py:52-62](), [README.md:41-55]()

## Key Components in Detail

### Scheduler System

The backend employs three specialized schedulers:

1. **Analysis Scheduler** (`AnalysisScheduler`): Coordinates and distributes analysis tasks to plugins
2. **Unpacking Scheduler** (`UnpackingScheduler`): Manages extraction of files from firmware
3. **Comparison Scheduler** (`ComparisonScheduler`): Handles firmware comparison tasks

The schedulers work together to process firmware efficiently, allocating resources according to configuration settings.

Sources: [src/start_fact_backend.py:53-62]()

### Plugin Architecture

FACT uses a plugin system to modularize analysis capabilities. Plugins include:

| Category | Examples |
|----------|----------|
| File Analysis | File type detection, printable strings extraction |
| Security Analysis | CVE lookup, exploit mitigation detection, crypto material analysis |
| Binary Analysis | Architecture detection, software component identification |
| Metadata Analysis | File system metadata, user and password detection |

All plugins derive from the `AnalysisBasePlugin` or `AnalysisPluginV0` base classes and can be configured with custom settings in the configuration file.

Sources: [src/conftest.py:182-195](), [src/config/fact-core-config.toml:107-161]()

### Configuration System

FACT's configuration is managed through a TOML-based system in `fact-core-config.toml`. The configuration is organized into three main sections:

1. **Common**: Shared settings for all components
2. **Backend**: Settings specific to the backend service
3. **Frontend**: Settings specific to the frontend service

Configuration parameters include database connections, Redis settings, plugin settings, and web interface options.

```mermaid
classDiagram
    class Common {
        +Postgres postgres
        +Redis redis
        +Logging logging
        +Dict analysis_preset
        +str temp_dir_path
        +str docker_mount_base_dir
    }
    
    class Backend {
        +Unpacking unpacking
        +BinarySearch binary_search
        +PluginDefaults plugin_defaults
        +Dict[str, Plugin] plugin
        +str firmware_file_storage_directory
        +int scheduling_worker_count
        +int collector_worker_count
    }
    
    class Frontend {
        +Authentication authentication
        +Hasura hasura
        +int results_per_page
        +int ajax_stats_reload_time
        +str radare2_url
    }
    
    Common <|-- Backend
    Common <|-- Frontend
```

Sources: [src/config.py:21-162](), [src/config/fact-core-config.toml:1-185]()

## Features and Capabilities

FACT provides a comprehensive set of features for firmware analysis:

1. **Automated Unpacking**: Extracts files from firmware containers of various formats
2. **File Analysis**: Identifies file types, extracts strings, performs code analysis
3. **Security Analysis**: Detects vulnerabilities, weak configurations, and security issues
4. **Comparison**: Compares firmware versions to identify changes and potential issues
5. **Statistics and Reporting**: Generates statistics and summaries of analysis results
6. **Search Capabilities**: Powerful search functionality across all analyzed firmware
7. **REST API**: Programmatic access to all system functionality
8. **User Management**: Optional authentication and authorization system

Sources: [README.md:32-61](), [src/web_interface/templates/about.html:7-556]()

## Technical Implementation

FACT is implemented in Python, with the following main entry points:

- `start_fact.py`: Main script to start all components
- `start_fact_backend.py`: Backend service implementation
- `start_fact_frontend.py`: Frontend service implementation
- `start_fact_database.py`: Database service implementation

All components inherit from the `FactBase` class, which provides common functionality such as signal handling, configuration loading, and logging.

Sources: [src/fact_base.py:34-132](), [src/start_fact.py:39-120]()

## Development Status

FACT is actively maintained and regularly updated with new features and improvements. The current version is 4.3-dev as indicated in the version file.

Sources: [src/version.py:19](), [src/web_interface/templates/about.html:57-62]()

---

# Page: Getting Started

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/check_signatures.py](src/check_signatures.py)
- [src/compile_yara_signatures.py](src/compile_yara_signatures.py)
- [src/fact_base.py](src/fact_base.py)
- [src/flask_app_wrapper.py](src/flask_app_wrapper.py)
- [src/helperFunctions/install.py](src/helperFunctions/install.py)
- [src/helperFunctions/program_setup.py](src/helperFunctions/program_setup.py)
- [src/install.py](src/install.py)
- [src/install/__init__.py](src/install/__init__.py)
- [src/install/backend.py](src/install/backend.py)
- [src/install/common.py](src/install/common.py)
- [src/install/db.py](src/install/db.py)
- [src/install/frontend.py](src/install/frontend.py)
- [src/install/pre_install.sh](src/install/pre_install.sh)
- [src/install/pre_install_fedora.sh](src/install/pre_install_fedora.sh)
- [src/plugins/analysis/software_components/test/test_plugin_software_components_signatures.py](src/plugins/analysis/software_components/test/test_plugin_software_components_signatures.py)
- [src/start_fact.py](src/start_fact.py)
- [src/start_fact_backend.py](src/start_fact_backend.py)
- [src/start_fact_database.py](src/start_fact_database.py)
- [src/start_fact_frontend.py](src/start_fact_frontend.py)
- [src/test/unit/helperFunctions/test_install.py](src/test/unit/helperFunctions/test_install.py)
- [src/test/unit/helperFunctions/test_pkglist.txt](src/test/unit/helperFunctions/test_pkglist.txt)
- [src/test/unit/helperFunctions/test_program_setup.py](src/test/unit/helperFunctions/test_program_setup.py)
- [src/test/yara_signature_testing.py](src/test/yara_signature_testing.py)
- [src/update_statistic.py](src/update_statistic.py)
- [src/version.py](src/version.py)
- [src/web_interface/templates/about.html](src/web_interface/templates/about.html)
- [src/web_interface/templates/base.html](src/web_interface/templates/base.html)

</details>



This page provides a comprehensive guide for installing the FACT system on supported platforms. FACT consists of multiple components that work together to analyze firmware. This guide will walk you through the installation process for all components: common dependencies, database, frontend, and backend. For configuring the system after installation, see [Configuration](#2.2).

## Prerequisites

Before installing FACT, ensure your system meets the following requirements:

### Supported Operating Systems

FACT officially supports the following Linux distributions:
- Ubuntu 20.04 LTS (Focal)
- Ubuntu 22.04 LTS (Jammy)
- Ubuntu 24.04 LTS (Noble)
- Debian 11 (Bullseye)
- Debian 12 (Bookworm)
- Kali Linux (Rolling)
- Fedora

Running FACT on other distributions may work but is not officially supported.

### Hardware Requirements

Recommended specifications:
- CPU: 4+ cores
- RAM: 8+ GB
- Disk Space: 20+ GB (depending on the firmware you plan to analyze)

### Software Prerequisites

- Python 3.8 or newer
- Docker and Docker Compose
- Git

Sources: [src/helperFunctions/install.py:224-259](), [src/install/pre_install.sh:10-22]()

## Installation Process Overview

The FACT installation process consists of two main steps:

1. Pre-installation: Installs prerequisites like Docker and basic dependencies
2. Main installation: Installs and configures all FACT components

```mermaid
flowchart TD
    Start["System Requirements Check"] --> PreInstall["Pre-Installation (pre_install.sh)"]
    PreInstall --> DockerSetup["Docker Setup"]
    PreInstall --> PythonDeps["Python Dependencies"]
    DockerSetup --> MainInstall["Main Installation (install.py)"]
    PythonDeps --> MainInstall
    
    MainInstall --> CommonComp["Common Components"]
    MainInstall --> DB["Database Setup"]
    MainInstall --> Frontend["Frontend Setup"]
    MainInstall --> Backend["Backend Setup"]
    
    CommonComp --> Symlinks["Create Startup Symlinks"]
    DB --> Symlinks
    Frontend --> Symlinks
    Backend --> Symlinks
    
    Symlinks --> Complete["Installation Complete"]
```

Sources: [src/install.py:47-195](), [src/install/pre_install.sh:1-97]()

## Pre-Installation

The pre-installation step installs Docker and other essential dependencies required before running the main installation script.

### Running Pre-Installation

For Ubuntu/Debian/Kali:
```bash
sudo apt-get update
sudo apt-get install -y git
git clone https://github.com/fkie-cad/FACT_core.git
cd FACT_core/src/install
sudo ./pre_install.sh
```

For Fedora:
```bash
sudo dnf install -y git
git clone https://github.com/fkie-cad/FACT_core.git
cd FACT_core/src/install
sudo ./pre_install_fedora.sh
```

After running the pre-installation script, a system reboot is recommended to ensure all changes take effect.

### What Pre-Installation Does

1. Installs basic packages (Python, git, libffi-dev)
2. Detects your distribution and configures appropriate repositories
3. Installs Docker from official repositories
4. Adds your user to the Docker group
5. Installs Python dependencies required for the main installation

Sources: [src/install/pre_install.sh:9-95](), [src/install/pre_install_fedora.sh:1-52](), [src/install/requirements_pre_install.txt:1-16]()

## Main Installation

The main installation script (`install.py`) handles the installation of all FACT components. You can install everything at once or select specific components.

### Installation Options

```mermaid
flowchart TD
    Install["install.py"] --> Full["Full Installation"]
    Install --> Partial["Component-Specific Installation"]
    
    Full --> Common["Common Dependencies"]
    Full --> DB["Database"]
    Full --> Frontend["Frontend"]
    Full --> Backend["Backend"]
    
    Partial --> CommonOnly["--common"]
    Partial --> DBOnly["--db"]
    Partial --> FrontendOnly["--frontend"]
    Partial --> BackendOnly["--backend"]
    Partial --> DockerOnly["--backend-docker-images\n--frontend-docker-images"]
    
    style Install fill:#f9f9f9,stroke:#333
    style Full fill:#f9f9f9,stroke:#333
    style Partial fill:#f9f9f9,stroke:#333
```

The installation script supports the following options:

| Option | Description |
| ------ | ----------- |
| `-B, --backend` | Install only the backend |
| `-F, --frontend` | Install only the frontend |
| `-D, --db` | Install only the database |
| `-C, --common` | Install only common components |
| `--no-common` | Skip common installation |
| `--backend-docker-images` | Pull/build Docker images for backend |
| `--frontend-docker-images` | Pull/build Docker images for frontend |
| `-N, --nginx` | Install and configure nginx |
| `-R, --no_radare` | Skip radare container installation |
| `-H, --no-hasura` | Skip Hasura GraphQL setup |
| `-U, --statistic_cronjob` | Install cron job for statistics updates |
| `-l, --log_file` | Specify log file path (default: ./install.log) |
| `-L, --log_level` | Set log level (DEBUG, INFO, WARNING, ERROR) |

Sources: [src/install.py:49-95]()

### Running the Main Installation

For a complete installation of all components:

```bash
cd FACT_core/src
python3 install.py
```

For specific components only:

```bash
# Install only the frontend
python3 install.py --frontend

# Install only the backend
python3 install.py --backend

# Install only database
python3 install.py --db
```

Sources: [src/install.py:192-215]()

## Component Installation Details

### Common Components

The common installation provides packages and dependencies required by all FACT components.

```mermaid
flowchart LR
    Common["common.py"] --> UpdateSources["Update Package Sources"]
    UpdateSources --> UpdateSubmodules["Update Git Submodules"]
    UpdateSubmodules --> InstallPackages["Install Common Packages"]
    InstallPackages --> InstallPip["Install pip"]
    InstallPip --> InstallPipDeps["Install Python Dependencies"]
    InstallPipDeps --> FwMagic["Install Firmware Magic DB"]
    FwMagic --> Symlinks["Create Startup Symlinks"]
```

Key operations:
1. Updates package sources
2. Updates git submodules
3. Installs common packages from `apt-pkgs-common.txt` or `dnf-pkgs-common.txt`
4. Installs firmware magic database
5. Installs Python dependencies from `requirements_common.txt`
6. Creates symlinks for startup scripts

Sources: [src/install/common.py:23-88](), [src/install/requirements_common.txt:1-27]()

### Database Installation

The database installation sets up PostgreSQL and configures it for FACT.

```mermaid
flowchart LR
    DB["db.py"] --> CheckPostgres["Check Existing PostgreSQL"]
    CheckPostgres -->|Not Installed| InstallPostgres["Install PostgreSQL"]
    CheckPostgres -->|Already Installed| ConfigurePostgres["Configure PostgreSQL"]
    InstallPostgres --> ConfigurePostgres
    ConfigurePostgres --> InitDB["Initialize Database"]
    InitDB --> Symlinks["Create Database Startup Symlink"]
```

Key operations:
1. Checks if PostgreSQL is already installed
2. Installs PostgreSQL (version 17) if needed
3. Configures PostgreSQL (connection limits, authentication)
4. Initializes the FACT database
5. Creates symlink for starting the database

Sources: [src/install/db.py:12-82]()

### Frontend Installation

The frontend installation sets up the web interface and related services.

```mermaid
flowchart TD
    Frontend["frontend.py"] --> InstallPkgs["Install Frontend Packages"]
    InstallPkgs --> InstallNodeJS["Install Node.js"]
    InstallNodeJS --> CreateAuthDir["Create Authentication Directory"]
    CreateAuthDir --> InstallNginx["Install & Configure Nginx"]
    InstallNginx --> SslCert["Generate SSL Certificate"]
    SslCert --> DockerImages["Install Docker Images"]
    DockerImages --> InitHasura["Initialize Hasura"]
    InitHasura --> MimeIcons["Copy MIME Icons"]
    MimeIcons --> Symlinks["Create Frontend Startup Symlink"]
```

Key operations:
1. Installs frontend-specific packages from `apt-pkgs-frontend.txt` or `dnf-pkgs-frontend.txt`
2. Installs Python dependencies from `requirements_frontend.txt`
3. Installs Node.js and npm packages
4. Creates directory for authentication
5. Installs and configures nginx (if requested)
6. Generates SSL certificates
7. Pulls Docker images (PDF reporting, radare)
8. Initializes Hasura for GraphQL
9. Creates symlink for starting the frontend

Sources: [src/install/frontend.py:27-231](), [src/install/requirements_frontend.txt:1-31]()

### Backend Installation

The backend installation sets up the analysis system and related components.

```mermaid
flowchart TD
    Backend["backend.py"] --> InstallPkgs["Install Backend Packages"]
    InstallPkgs --> InstallPipDeps["Install Python Dependencies"]
    InstallPipDeps --> InstallYara["Install Yara"]
    InstallYara --> InstallChecksec["Install Checksec"]
    InstallChecksec --> DockerImages["Install Docker Images"]
    DockerImages --> PluginDeps["Install Plugin Dependencies"]
    PluginDeps --> CreateFirmwareDir["Create Firmware Directory"]
    CreateFirmwareDir --> CompileYara["Compile Yara Signatures"]
    CompileYara --> Symlinks["Create Backend Startup Symlink"]
```

Key operations:
1. Installs backend-specific packages from `apt-pkgs-backend.txt` or `dnf-pkgs-backend.txt`
2. Installs Python dependencies from `requirements_backend.txt`
3. Installs yara and yara-python
4. Installs checksec.sh
5. Pulls Docker images for extraction
6. Installs plugin dependencies
7. Creates firmware directory
8. Compiles yara signatures
9. Creates symlink for starting the backend

Sources: [src/install/backend.py:26-201](), [src/install/requirements_backend.txt:1-15]()

## Docker Images

FACT relies on several Docker images for various functionalities:

| Docker Image | Purpose | Component |
| ------------ | ------- | --------- |
| `fkiecad/fact_extractor` | Firmware extraction | Backend |
| `fkiecad/fact_pdf_report` | PDF report generation | Frontend |
| Radare container | Binary analysis visualization | Frontend (optional) |
| Hasura container | GraphQL API | Frontend |

Sources: [src/install/backend.py:75-83](), [src/install/frontend.py:120-137]()

## After Installation

After successful installation, the following symlinks will be created in the FACT_core root directory:

- `start_fact_frontend`: Starts the frontend service
- `start_fact_backend`: Starts the backend service
- `start_fact_database`: Starts the database service
- `start_all_installed_fact_components`: Starts all components

To start FACT, execute:

```bash
cd FACT_core
./start_all_installed_fact_components
```

The web interface will be available at https://localhost by default, or at the IP address of your server.

### Statistics Cron Job

If you installed FACT with the `-U` or `--statistic_cronjob` option, a cron job will be set up to update statistics hourly. This helps keep the statistics on the dashboard up to date.

Sources: [src/install.py:148-161]()

## Installation Verification

To verify that the installation completed successfully:

1. Check that all components start without errors
2. Access the web interface and verify you can log in
3. Upload a small test firmware and verify it gets analyzed

## Troubleshooting

### Common Installation Issues

1. **Docker issues**: Ensure Docker is properly installed and your user is in the Docker group. You may need to log out and log back in for group changes to take effect.

2. **PostgreSQL connection errors**: Check PostgreSQL configuration in `/etc/postgresql/17/main/pg_hba.conf` and ensure the authentication method is set to `scram-sha-256` for local connections.

3. **Python version issues**: Ensure you're using Python 3.8 or newer. Check with `python3 --version`.

4. **Permission issues**: Ensure file permissions are correct for the firmware storage directory and authentication directory.

5. **Outdated distribution**: If you're using an older distribution version, you may encounter compatibility issues. Consider upgrading to a supported version.

### Diagnostic Commands

```bash
# Check Docker status
docker info

# Check PostgreSQL status
sudo service postgresql status

# Check FACT logs
tail -f FACT_core/src/logs/fact_main.log
```

If you encounter persistent issues, consult the FACT GitHub repository issues section for additional help.

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)
- [src/config.py](src/config.py)
- [src/config/fact-core-config.toml](src/config/fact-core-config.toml)
- [src/conftest.py](src/conftest.py)
- [src/test/unit/test_config.py](src/test/unit/test_config.py)

</details>



This page explains the configuration system of FACT (Firmware Analysis and Comparison Tool), including the configuration file format, structure, and how to customize FACT for specific needs. It focuses on how configuration settings are defined, loaded, and accessed throughout the system.

## Overview

FACT uses a centralized configuration system based on TOML (Tom's Obvious Minimal Language) files for structured settings. The configuration is organized into three main sections:

1. **Common** - Shared settings used by all FACT components
2. **Frontend** - Settings specific to the web interface
3. **Backend** - Settings specific to the analysis system

The configuration system is implemented using Pydantic models for validation, ensuring that all settings have the correct types and values before the system starts.

## Configuration File Location and Loading

The main configuration file is located at `src/config/fact-core-config.toml`. During installation, you should customize this file to match your environment requirements.

```mermaid
flowchart TD
    A["src/config/fact-core-config.toml"] --> B["config.load()"]
    B --> C["Parse TOML"]
    C --> D["Validate with Pydantic"]
    D --> E["Create Configuration Objects"]
    E --> F1["config.common"]
    E --> F2["config.frontend"]
    E --> F3["config.backend"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style F1 fill:#f9f9f9,stroke:#333
    style F2 fill:#f9f9f9,stroke:#333
    style F3 fill:#f9f9f9,stroke:#333
```

The configuration is loaded at system startup using the `load()` function defined in the `config` module. This function:

1. Reads the TOML file
2. Validates the configuration against Pydantic models
3. Instantiates the configuration objects
4. Makes them available through global variables

Sources: [src/config.py:171-231](), [src/test/unit/test_config.py:16-28]()

## Configuration Structure

The configuration system follows a hierarchical structure with three main Pydantic model classes:

```mermaid
classDiagram
    class Common {
        +Postgres postgres
        +Redis redis
        +Logging logging
        +Dict analysis_preset
        +str temp_dir_path
        +str docker_mount_base_dir
    }
    
    class Frontend {
        +Authentication authentication
        +int results_per_page
        +int number_of_latest_firmwares_to_display
        +int ajax_stats_reload_time
        +int max_elements_per_chart
        +str radare2_url
        +Hasura hasura
    }
    
    class Backend {
        +Unpacking unpacking
        +BinarySearch binary_search
        +PluginDefaults plugin_defaults
        +Dict plugin
        +str firmware_file_storage_directory
        +float block_delay
        +int ssdeep_ignore
        +float intercom_poll_delay
        +float analysis_status_update_interval
        +bool throw_exceptions
    }
    
    Common <|-- Frontend : inherits
    Common <|-- Backend : inherits
```

Each configuration class has nested classes for related settings. The `Frontend` and `Backend` classes inherit from `Common` to include shared settings.

Sources: [src/config.py:27-168]()

## Main Configuration Sections

### Common Configuration

The Common configuration contains settings shared across all FACT components:

```toml
[common]
temp-dir-path = "/tmp"
docker-mount-base-dir = "/tmp/fact-docker-mount-base-dir"

[common.redis]
fact-db = 3
test-db = 13
host = "localhost"
port = 6379
# password = "optional_password"

[common.postgres]
server = "localhost"
port = 5432
database = "fact_db"
test-database = "fact_test"
ro-user = "fact_user_ro"
ro-pw = "change_me_ro"
rw-user = "fact_user_rw"
rw-pw = "change_me_rw"
del-user = "fact_user_del"
del-pw = "change_me_del"
admin-user = "fact_admin"
admin-pw = "change_me_admin"

[common.logging]
level = "WARNING"
file_backend = "/tmp/fact_backend.log"
file_frontend = "/tmp/fact_frontend.log"
file_database = "/tmp/fact_database.log"
```

Key common settings include:

* **Redis configuration** - Connection details for Redis, which is used for inter-process communication
* **PostgreSQL configuration** - Database connection settings with different user roles 
* **Logging configuration** - Log levels and file paths
* **Docker mount directory** - Used for sharing data with containerized analysis tools

Sources: [src/config/fact-core-config.toml:1-58](), [src/config.py:27-87]()

### Frontend Configuration

Frontend settings control the web interface behavior:

```toml
[frontend]
results-per-page = 10
number-of-latest-firmwares-to-display = 10
ajax-stats-reload-time = 10000
max-elements-per-chart = 10
radare2-url = "http://localhost:8000"
communication-timeout = 60

[frontend.authentication]
enabled = false
user-database = "sqlite:////media/data/fact_auth_data/fact_users.db"
password-salt = "5up3r5tr0n6_p455w0rd_5417"

[frontend.hasura]
admin-secret = "4dM1n_S3cR3T_changemeplz"
```

Key frontend settings include:

* **UI settings** - Results per page, reload intervals
* **Authentication** - User database and password salting
* **External tools** - URL for the radare2 disassembler web interface
* **GraphQL/Hasura** - Admin secret for the Hasura GraphQL API

Sources: [src/config/fact-core-config.toml:164-184](), [src/config.py:89-116]()

### Backend Configuration

Backend settings control the analysis system:

```toml
[backend]
firmware-file-storage-directory = "/media/data/fact_fw_data"
block-delay = 0.1
ssdeep-ignore = 1
intercom-poll-delay = 1.0
analysis-status-update-interval = 4.5
scheduling-worker-count = 4
collector-worker-count = 2
throw-exceptions = false

[backend.plugin-defaults]
processes = 2

[backend.unpacking]
processes = 4
whitelist = ["application/x-object", "image/jpeg", "text/plain"]
max-depth = 8
memory-limit = 2048
throttle-limit = 100
base-port = 9900
delay = 0.0
```

Key backend settings include:

* **Storage** - Directory for firmware files
* **Performance tuning** - Worker counts, delays, and memory limits
* **Unpacking settings** - Process count, file whitelist, and extraction depth
* **Plugin defaults** - Default settings for analysis plugins

Sources: [src/config/fact-core-config.toml:59-101](), [src/config.py:119-162]()

## Analysis Preset Configuration

Analysis presets define groups of plugins that can be selected together when analyzing firmware:

```toml
[[common.analysis_preset]]
name = "default"
plugins = [
    "cpu_architecture",
    "crypto_material",
    "cve_lookup",
    "exploit_mitigations",
    "known_vulnerabilities",
    "software_components",
    "users_and_passwords",
]

[[common.analysis_preset]]
name = "minimal"
plugins = []
```

When configuring presets, each one needs a unique name and a list of plugins to include. These presets appear in the web interface for selection during firmware upload.

Sources: [src/config/fact-core-config.toml:42-57](), [src/config.py:73-77]()

## Plugin Configuration

Individual plugins can have their own configuration settings:

```toml
[[backend.plugin]]
name = "cpu_architecture"
processes = 4

[[backend.plugin]]
name = "cve_lookup"
processes = 4
min-critical-score = 9.0
match-any = false

[[backend.plugin]]
name = "printable_strings"
min-length = 6
```

Each plugin can override the default number of processes and add plugin-specific settings. The plugin name must match the actual plugin module name for proper association.

Sources: [src/config/fact-core-config.toml:107-162](), [src/config.py:139-143](), [src/helperFunctions/plugin.py:12-49]()

## How Configuration Is Used

The configuration system makes settings available throughout the codebase through three global proxies:

```mermaid
flowchart LR
    subgraph "Code Access"
        FA[Frontend Code] --> CP1["config.frontend"]
        BA[Backend Code] --> CP2["config.backend"]
        CA[Common Code] --> CP3["config.common"]
    end
    
    subgraph "Configuration Objects"
        CP1 --> FO["Frontend Instance"]
        CP2 --> BO["Backend Instance"]
        CP3 --> CO["Common Instance"]
    end
    
    subgraph "Configuration File"
        FO --> FS["[frontend] section"]
        BO --> BS["[backend] section"]
        CO --> CS["[common] section"]
    end
    
    style FA fill:#f9f9f9,stroke:#333
    style BA fill:#f9f9f9,stroke:#333
    style CA fill:#f9f9f9,stroke:#333
```

Code accesses configuration through `config.common`, `config.frontend`, and `config.backend`, which are proxies to the actual configuration objects. These proxies ensure that code can only access the appropriate configuration section for its role.

Each component (frontend, backend, database) should only import and use the configuration relevant to its function:

- Frontend components use `config.frontend`
- Backend components use `config.backend`
- Code common to both can use `config.common`

Sources: [src/config.py:11-24]()

## Modifying Configuration

### Important Settings to Customize

When deploying FACT, these settings should be customized:

| Setting                          | Purpose                               | Default                             | Recommendation                          |
|----------------------------------|---------------------------------------|-------------------------------------|----------------------------------------|
| `common.postgres` passwords      | Database access security              | `"change_me_*"`                     | Use strong, unique passwords            |
| `frontend.authentication.enabled`| Enable user authentication            | `false`                             | Set to `true` for production           |
| `frontend.authentication.password-salt` | Password security              | `"5up3r5tr0n6_p455w0rd_5417"`      | Change for production                  |
| `frontend.hasura.admin-secret`   | GraphQL API security                  | `"4dM1n_S3cR3T_changemeplz"`        | Use strong, unique secret              |
| `backend.firmware-file-storage-directory` | Where firmware is stored      | `"/media/data/fact_fw_data"`       | Ensure sufficient disk space           |

### File and Directory Considerations

Several paths defined in the configuration must be properly set up:

1. Create the `firmware-file-storage-directory` with appropriate permissions
2. Ensure log directories exist and are writable
3. Set up the `docker-mount-base-dir` with proper permissions (group `docker`, mode `0o770`)

Sources: [INSTALL.md:80-85]()

## Configuration for Development and Testing

The configuration system includes special support for testing:

```python
@pytest.fixture
def common_config(request, docker_mount_base_dir):
    # Load test configuration with overrides
    # ...
    return config.Common(**test_config)

@pytest.fixture
def backend_config(request, common_config, firmware_file_storage_directory):
    # Load test backend configuration
    # ...
    return config.Backend(**test_config)

@pytest.fixture
def frontend_config(request, common_config):
    # Load test frontend configuration
    # ...
    return config.Frontend(**test_config)
```

Test configurations can be overridden using pytest markers like `common_config_overwrite`, `backend_config_overwrite`, and `frontend_config_overwrite`.

Sources: [src/conftest.py:37-156](), [pyproject.toml:7-14]()

## Configuration Validation

FACT uses Pydantic models to validate configuration at load time:

```python
class Common(BaseModel):
    class Postgres(BaseModel):
        model_config = ConfigDict(extra='forbid')
        server: str
        port: int
        # ...

    class Redis(BaseModel):
        model_config = ConfigDict(extra='forbid')
        fact_db: int
        # ...

    @field_validator('level')
    @classmethod
    def _validate_level(cls, value):
        if isinstance(logging.getLevelName(value), str):
            raise ValueError(f'The "loglevel" {value} is not a valid loglevel.')
        return value
```

Key validation features:

1. Type checking (str, int, float, etc.)
2. Required vs. optional fields
3. Custom validators for specific fields (like log levels)
4. Explicit forbidding of extra fields with `model_config = ConfigDict(extra='forbid')`

If the configuration is invalid, FACT will fail to start with a detailed validation error message.

Sources: [src/config.py:27-72](), [src/test/unit/test_config.py:29-38]()

## Best Practices

1. **Security**:
   - Change all default passwords and secrets in the configuration
   - Enable authentication for production deployments
   - Use strong passwords and secrets

2. **Performance tuning**:
   - Adjust `backend.plugin-defaults.processes` based on available CPU cores
   - Configure `backend.unpacking.memory-limit` based on system memory
   - Tune `backend.unpacking.throttle-limit` to control resource usage

3. **Plugin configuration**:
   - Review plugin-specific settings, especially for resource-intensive plugins
   - Create custom analysis presets tailored to your needs

4. **Distributed setup**:
   - For distributed installations, ensure Redis and PostgreSQL are configured for remote access
   - Ensure consistent configuration across all components

Sources: [INSTALL.md:111-125]()

## Troubleshooting

If you encounter configuration-related errors:

1. Check validation errors in the logs
2. Verify that all required directories exist and have proper permissions
3. Ensure database credentials are correct
4. For distributed setups, check network connectivity between components

If the configuration file is corrupted or has syntax errors, FACT will fail to start with an error message indicating the issue in the TOML parsing.

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docsrc/conf.py](docsrc/conf.py)
- [src/install/requirements_backend.txt](src/install/requirements_backend.txt)
- [src/install/requirements_common.txt](src/install/requirements_common.txt)
- [src/install/requirements_frontend.txt](src/install/requirements_frontend.txt)
- [src/install/requirements_pre_install.txt](src/install/requirements_pre_install.txt)
- [src/plugins/analysis/binwalk/requirements.txt](src/plugins/analysis/binwalk/requirements.txt)
- [src/plugins/analysis/cve_lookup/requirements.txt](src/plugins/analysis/cve_lookup/requirements.txt)
- [src/plugins/analysis/ip_and_uri_finder/requirements.txt](src/plugins/analysis/ip_and_uri_finder/requirements.txt)
- [src/plugins/analysis/linter/requirements.txt](src/plugins/analysis/linter/requirements.txt)

</details>



## Purpose and Scope

This document describes the dependency structure of FACT, including Python package requirements for the frontend, backend, and common components, as well as plugin-specific dependencies. The dependencies are organized in a hierarchical structure where pre-installation requirements establish the foundation, common dependencies are shared across components, and specialized requirements support specific functionality.

For information about the installation process that uses these dependencies, see [Installation](#2.1). For configuration options that may affect dependency usage, see [Configuration](#2.2).

## Dependency Architecture

FACT's dependency structure is organized into four layers, each serving a distinct purpose in the installation and operation of the system. Dependencies are specified in separate requirements files that are processed in sequence during installation.

### Dependency Layer Hierarchy

```mermaid
graph TD
    PreInstall["requirements_pre_install.txt<br/>virtualenv, distro, pydantic<br/>Installation infrastructure"]
    Common["requirements_common.txt<br/>docker, sqlalchemy, redis, pytest<br/>Shared across all components"]
    Frontend["requirements_frontend.txt<br/>flask, uwsgi, matplotlib<br/>Web interface dependencies"]
    Backend["requirements_backend.txt<br/>cryptography, networkx, Pillow<br/>Analysis engine dependencies"]
    
    subgraph "Plugin Dependencies"
        IPFinder["ip_and_uri_finder/requirements.txt<br/>geoip2, aiohttp"]
        Binwalk["binwalk/requirements.txt<br/>capstone, cstruct"]
        CVE["cve_lookup/requirements.txt<br/>retry"]
        Linter["linter/requirements.txt<br/>pylint"]
        PluginN["Other plugins<br/>Plugin-specific packages"]
    end
    
    PreInstall -->|"Installed first"| Common
    Common -->|"Required by"| Frontend
    Common -->|"Required by"| Backend
    Backend -->|"Loads plugins"| IPFinder
    Backend -->|"Loads plugins"| Binwalk
    Backend -->|"Loads plugins"| CVE
    Backend -->|"Loads plugins"| Linter
    Backend -->|"Loads plugins"| PluginN
    
    style PreInstall fill:#f9f9f9
    style Common fill:#f9f9f9
    style Frontend fill:#f9f9f9
    style Backend fill:#f9f9f9
```

**Sources:** [src/install/requirements_pre_install.txt:1-16](), [src/install/requirements_common.txt:1-28](), [src/install/requirements_frontend.txt:1-32](), [src/install/requirements_backend.txt:1-12]()

## Pre-Installation Dependencies

The pre-installation phase requires a minimal set of packages needed to bootstrap the installation process itself. These dependencies are installed before any FACT components and provide the infrastructure for component installation.

| Package | Version | Purpose |
|---------|---------|---------|
| `virtualenv` | latest | Creates isolated Python environments |
| `distro` | ~1.9.0 | Linux distribution detection for platform-specific installation |
| `packaging` | ~24.2 | Version comparison and requirement parsing |
| `python-magic` | 0.4.27 | File type detection during installation |
| `requests` | 2.32.4 | HTTP client for downloading resources |
| `pydantic` | 2.10.6 | Configuration validation (required by `config.py`) |
| `werkzeug` | ~3.1.5 | WSGI utilities (dependency of Flask) |
| `toml` | 0.10.2 | Configuration file parsing |
| `ijson` | 3.4.0 | Streaming JSON parser (used by `cve_lookup` plugin installation) |

Additionally, the pre-installation phase includes Git-based dependencies:
- `common_helper_files` - File handling utilities shared across FKIE-CAD projects

**Sources:** [src/install/requirements_pre_install.txt:1-16]()

## Common Dependencies

Common dependencies are shared by both frontend and backend components. These packages provide core functionality for database access, Docker integration, testing, and file processing.

### Core Infrastructure

```mermaid
graph LR
    subgraph "Database & Storage"
        SQLAlchemy["sqlalchemy~=2.0.37<br/>ORM and query builder"]
        Psycopg2["psycopg2-binary~=2.9.10<br/>PostgreSQL adapter"]
        Redis["redis~=5.2.1<br/>Task queue & cache"]
        Alembic["alembic~=1.14.1<br/>Database migrations"]
    end
    
    subgraph "Container & Process"
        Docker["docker~=7.1.0<br/>Container management"]
        Psutil["psutil~=6.1.1<br/>Process monitoring"]
    end
    
    subgraph "File Analysis"
        LIEF["lief~=0.17.0<br/>Binary parsing"]
        TLSH["python-tlsh==4.5.0<br/>Fuzzy hashing"]
        SSDeep["python-ssdeep (git)<br/>Similarity hashing"]
        XMLtoDict["xmltodict~=0.14.2<br/>XML parsing"]
    end
    
    subgraph "Testing Infrastructure"
        Pytest["pytest~=8.3.4<br/>Test framework"]
        PytestCov["pytest-cov~=5.0.0<br/>Coverage reporting"]
        PytestTimeout["pytest-timeout~=2.3.1<br/>Test timeouts"]
        PytestRerun["pytest-rerunfailures~=14.0<br/>Flaky test handling"]
    end
    
    subgraph "Helper Libraries (Git)"
        CHFiles["common_helper_files<br/>File operations"]
        CHFilter["common_helper_filter<br/>Data filtering"]
        CHEncoder["common_helper_encoder<br/>Encoding utilities"]
    end
```

**Sources:** [src/install/requirements_common.txt:1-28]()

### Key Common Dependencies

| Category | Package | Purpose |
|----------|---------|---------|
| **Database** | `sqlalchemy~=2.0.37` | ORM for database interactions across all interfaces |
| | `psycopg2-binary~=2.9.10` | PostgreSQL driver for database connections |
| | `alembic~=1.14.1` | Database schema migration management |
| **Messaging** | `redis~=5.2.1` | Task queue and inter-process communication |
| **Container** | `docker~=7.1.0` | Docker API client for unpacking and plugin isolation |
| **Binary Analysis** | `lief~=0.17.0` | Parsing PE, ELF, Mach-O executable formats |
| | `python-tlsh==4.5.0` | Trend Micro Locality Sensitive Hash for similarity detection |
| | `python-ssdeep` (Git) | Context-triggered piecewise hashing for fuzzy matching |
| **Testing** | `pytest~=8.3.4` | Test framework with fixtures and parametrization |
| | `pytest-cov~=5.0.0` | Code coverage measurement |
| | `pytest-timeout~=2.3.1` | Timeout enforcement for long-running tests |
| | `pytest-rerunfailures~=14.0` | Retry mechanism for flaky tests |
| **Development** | `pylint~=3.2.7` | Python linting and code quality checks |
| | `rich~=13.9.4` | Terminal formatting and progress displays |
| **Utilities** | `testresources==2.0.1` | Test resource management |
| | `psutil~=6.1.1` | System and process monitoring |
| | `xmltodict~=0.14.2` | XML to dictionary conversion |

The common dependencies also include three Git-based helper libraries:
- `common_helper_files` - File system operations and temporary file management
- `common_helper_filter` - String and data filtering utilities
- `common_helper_encoder` - Encoding/decoding helpers for various formats

**Sources:** [src/install/requirements_common.txt:1-28]()

## Frontend Dependencies

Frontend dependencies support the web interface, REST API, authentication system, and data visualization components. The frontend uses Flask as its web framework with numerous extensions for security, API documentation, and user interface features.

### Frontend Dependency Map

```mermaid
graph TB
    subgraph "Web Framework Core"
        Flask["flask~=3.1.1<br/>Web application framework"]
        Werkzeug["werkzeug~=3.1.5<br/>WSGI toolkit"]
        ItsDangerous["itsdangerous~=2.2.0<br/>Secure session cookies"]
    end
    
    subgraph "Authentication & Security"
        FlaskSecurity["flask-security-too~=5.6.2<br/>User auth & roles"]
        FlaskLogin["flask-login~=0.6.3<br/>Session management"]
        FlaskSQLAlchemy["flask-sqlalchemy~=3.1.1<br/>Database integration"]
        FlaskWTF["flask-wtf~=1.2.2<br/>Form handling & CSRF"]
        Argon2["argon2_cffi~=25.1.0<br/>Password hashing"]
        Bcrypt["bcrypt~=4.3.0<br/>Legacy password support"]
        EmailValidator["email-validator~=2.2.0<br/>Email validation"]
        Bleach["bleach~=6.2.0<br/>HTML sanitization"]
    end
    
    subgraph "REST API"
        FlaskRESTX["flask-restx~=1.3.0<br/>REST API + Swagger UI"]
    end
    
    subgraph "GraphQL"
        GQL["gql~=3.5.3<br/>GraphQL client"]
    end
    
    subgraph "UI & Visualization"
        Matplotlib["matplotlib~=3.10.5<br/>Chart generation"]
        FlaskPaginate["flask-paginate~=2024.4.12<br/>Pagination widgets"]
        MoreItertools["more-itertools~=10.7.0<br/>Iterator utilities"]
    end
    
    subgraph "Utilities"
        DateUtil["python-dateutil~=2.9.0<br/>Date parsing"]
        Quantiphy["quantiphy~=2.20<br/>Physical quantity formatting"]
        PromptToolkit["prompt-toolkit~=3.0.51<br/>CLI prompts"]
        Semver["semver~=3.0.4<br/>Version comparison"]
    end
    
    subgraph "Server & NPM"
        UWSGI["uwsgi~=2.0.30<br/>WSGI server"]
        Nodeenv["nodeenv~=1.9.1<br/>Node.js environment"]
        Virtualenv["virtualenv~=20.31.2<br/>Python environments"]
    end
    
    Flask --> Werkzeug
    Flask --> ItsDangerous
    FlaskSecurity --> FlaskLogin
    FlaskSecurity --> FlaskSQLAlchemy
    FlaskSecurity --> FlaskWTF
    FlaskSecurity --> Argon2
    FlaskSecurity --> Bcrypt
    FlaskSecurity --> EmailValidator
    FlaskSecurity --> Bleach
    FlaskRESTX --> Flask
    Matplotlib --> Flask
```

**Sources:** [src/install/requirements_frontend.txt:1-32]()

### Frontend Dependency Details

| Category | Package | Version | Purpose |
|----------|---------|---------|---------|
| **Web Framework** | `flask` | ~3.1.1 | Core web application framework |
| | `werkzeug` | ~3.1.5 | WSGI toolkit (must be installed after Flask) |
| | `itsdangerous` | ~2.2.0 | Cryptographically signed session cookies |
| | `uwsgi` | ~2.0.30 | High-performance WSGI server for production |
| **Authentication** | `flask-security-too` | ~5.6.2 | User authentication, authorization, and role management |
| | `flask-login` | ~0.6.3 | User session management |
| | `flask-sqlalchemy` | ~3.1.1 | SQLAlchemy integration for user database |
| | `flask-wtf` | ~1.2.2 | WTForms integration and CSRF protection |
| | `argon2_cffi` | ~25.1.0 | Argon2 password hashing (secure default) |
| | `bcrypt` | ~4.3.0 | BCrypt password hashing (legacy support) |
| | `email-validator` | ~2.2.0 | Email address validation for user registration |
| | `bleach` | ~6.2.0 | HTML sanitization for username validation |
| **API** | `flask-restx` | ~1.3.0 | REST API with automatic Swagger/OpenAPI documentation |
| | `gql` | ~3.5.3 | GraphQL client for Hasura integration |
| **Visualization** | `matplotlib` | ~3.10.5 | Chart and graph generation for statistics |
| | `flask-paginate` | ~2024.4.12 | Pagination controls for browse interface |
| **Utilities** | `python-dateutil` | ~2.9.0 | Date/time parsing and manipulation |
| | `quantiphy` | ~2.20 | Physical quantity formatting (file sizes, frequencies) |
| | `more-itertools` | ~10.7.0 | Advanced iterator utilities |
| | `prompt-toolkit` | ~3.0.51 | Interactive CLI prompts |
| | `semver` | ~3.0.4 | Semantic version comparison for plugin outdatedness checks |
| **Environment** | `nodeenv` | ~1.9.1 | Node.js environment manager for npm package installation |
| | `virtualenv` | ~20.31.2 | Python virtual environment creation |

**Note:** The comment in [src/install/requirements_frontend.txt:24-25]() indicates that `werkzeug` must be installed after its dependent packages (`flask`, `flask-login`, `flask-restx`) to ensure version compatibility.

**Sources:** [src/install/requirements_frontend.txt:1-32]()

## Backend Dependencies

Backend dependencies support firmware unpacking, analysis plugins, cryptographic operations, and image processing. The backend has fewer dependencies than the frontend as it focuses on analysis functionality rather than user interface concerns.

### Backend Dependency Structure

```mermaid
graph LR
    subgraph "Security & Crypto"
        Cryptography["cryptography~=44.0.0<br/>Cryptographic operations"]
        PyOpenSSL["pyopenssl~=25.0.0<br/>SSL/TLS certificate parsing"]
    end
    
    subgraph "Data Processing"
        NetworkX["networkx~=3.1<br/>Graph analysis for dependencies"]
        Pillow["Pillow~=10.4.0<br/>Image processing"]
        PyYAML["pyyaml~=6.0.2<br/>YAML parsing"]
        MarkupSafe["MarkupSafe~=2.1.5<br/>String escaping"]
    end
    
    subgraph "Pattern Matching"
        YARA["common_helper_yara (git)<br/>YARA rule management"]
    end
    
    subgraph "Plugin Support"
        Semver["semver~=3.0.4<br/>Plugin version checking"]
    end
    
    Cryptography --> PyOpenSSL
```

**Sources:** [src/install/requirements_backend.txt:1-12]()

### Backend Dependency Details

| Package | Version | Purpose |
|---------|---------|---------|
| `cryptography` | ~44.0.0 | Low-level cryptographic primitives for key and certificate analysis |
| `pyopenssl` | ~25.0.0 | OpenSSL bindings for SSL/TLS certificate parsing in `crypto_material` plugin |
| `networkx` | ~3.1 | Graph data structures for dependency resolution and comparison algorithms |
| `Pillow` | ~10.4.0 | Image processing for extracting metadata and generating thumbnails |
| `pyyaml` | ~6.0.2 | YAML configuration parsing for plugin settings |
| `MarkupSafe` | ~2.1.5 | String escaping utilities for secure text handling |
| `common_helper_yara` (Git) | latest | YARA rule compilation and management for binary pattern matching |
| `semver` | ~3.0.4 | Semantic versioning for plugin version compatibility checks |

**Git Dependency:**
- `common_helper_yara` is installed from `https://github.com/fkie-cad/common_helper_yara.git` and provides utilities for managing YARA rules, compiling rule sets, and caching compiled rules for the binary search functionality.

**Sources:** [src/install/requirements_backend.txt:1-12]()

## Plugin Dependencies

Analysis plugins may declare additional dependencies specific to their functionality. Plugin requirements are installed separately and isolated to the backend component. Each plugin can have its own `requirements.txt` file located in its plugin directory.

### Plugin Dependency Examples

```mermaid
graph TB
    subgraph "ip_and_uri_finder Plugin"
        IPAnalysis["common_analysis_ip_and_uri (git)<br/>IP/URI extraction"]
        GeoIP2["geoip2==4.7.0<br/>Geolocation database"]
        AioHTTP["aiohttp~=3.13.3<br/>Async HTTP (Python >= 3.12)"]
    end
    
    subgraph "binwalk Plugin"
        Capstone["capstone==4.0.2<br/>Disassembly framework"]
        CStruct["cstruct==4.0<br/>Binary structure parsing"]
        MatplotlibBW["matplotlib==3.10.5<br/>Entropy visualization"]
    end
    
    subgraph "cve_lookup Plugin"
        Retry["retry==0.9.2<br/>Request retry logic"]
    end
    
    subgraph "linter Plugin"
        PylintPlugin["pylint==2.15.5<br/>Python linting (pinned)"]
    end
    
    IPAnalysis --> GeoIP2
    GeoIP2 --> AioHTTP
```

**Sources:** [src/plugins/analysis/ip_and_uri_finder/requirements.txt:1-5](), [src/plugins/analysis/binwalk/requirements.txt:1-4](), [src/plugins/analysis/cve_lookup/requirements.txt:1-2](), [src/plugins/analysis/linter/requirements.txt:1-2]()

### Plugin-Specific Dependencies

#### ip_and_uri_finder Plugin

Location: [src/plugins/analysis/ip_and_uri_finder/requirements.txt:1-5]()

| Package | Version | Purpose |
|---------|---------|---------|
| `common_analysis_ip_and_uri` (Git) | latest | IP address and URI extraction logic |
| `geoip2` | 4.7.0 | MaxMind GeoIP2 database integration for IP geolocation |
| `aiohttp` | ~3.13.3 | Async HTTP client (required by `geoip2` for Python >= 3.12) |

#### binwalk Plugin

Location: [src/plugins/analysis/binwalk/requirements.txt:1-4]()

| Package | Version | Purpose |
|---------|---------|---------|
| `capstone` | 4.0.2 | Multi-architecture disassembly framework for binary analysis |
| `cstruct` | 4.0 | Binary structure definition and parsing |
| `matplotlib` | 3.10.5 | Entropy graph generation |

#### cve_lookup Plugin

Location: [src/plugins/analysis/cve_lookup/requirements.txt:1-2]()

| Package | Version | Purpose |
|---------|---------|---------|
| `retry` | 0.9.2 | Automatic retry decorator for CVE database API requests |

#### linter Plugin

Location: [src/plugins/analysis/linter/requirements.txt:1-2]()

| Package | Version | Purpose |
|---------|---------|---------|
| `pylint` | 2.15.5 | Python code linting (pinned to specific version for consistent results) |

**Note:** The `linter` plugin uses a pinned version of `pylint` (2.15.5) rather than a version range, ensuring consistent linting results across different installations. This contrasts with the system-wide `pylint~=3.2.7` specified in common requirements, which is used for development.

**Sources:** [src/plugins/analysis/ip_and_uri_finder/requirements.txt:1-5](), [src/plugins/analysis/binwalk/requirements.txt:1-4](), [src/plugins/analysis/cve_lookup/requirements.txt:1-2](), [src/plugins/analysis/linter/requirements.txt:1-2]()

## Documentation Dependencies

The Sphinx documentation system requires specific packages to be mocked during documentation builds to avoid import errors when dependencies are not installed in the documentation build environment.

### Mocked Documentation Imports

The documentation configuration at [docsrc/conf.py:58-113]() defines a comprehensive list of modules to be mocked during Sphinx documentation generation. This list includes all major dependencies from the requirements files:

**Mocked Module Categories:**

| Category | Mocked Modules |
|----------|----------------|
| **Web Framework** | `flask`, `flask_login`, `flask_paginate`, `flask_restx`, `flask_security`, `flask_sqlalchemy`, `werkzeug`, `wtforms`, `itsdangerous`, `uwsgi` |
| **Authentication** | `bcrypt`, `bleach`, `email-validator`, `passlib` |
| **Database** | `psycopg2`, `sqlalchemy` |
| **Container** | `docker`, `docker-compose` |
| **Analysis** | `lief`, `magic`, `yara`, `ssdeep`, `tlsh` |
| **Cryptography** | `cryptography`, `pyopenssl` |
| **Data Processing** | `networkx`, `numpy`, `matplotlib`, `markupsafe`, `xmltodict` |
| **GraphQL** | `gql`, `graphql` |
| **Testing** | `pytest`, `pytest-cov`, `pytest-timeout`, `testresources` |
| **Utilities** | `dateutil`, `distro`, `more_itertools`, `prompt_toolkit`, `psutil`, `pydantic`, `pylint`, `quantiphy`, `redis`, `requests`, `rich`, `semver`, `si_prefix`, `toml` |
| **Helper Libraries** | `common_helper_encoder`, `common_helper_files`, `common_helper_filter`, `common_helper_yara` |

The documentation build also configures `autodoc_typehints = 'description'` to display type hints in function/method content rather than signatures, improving readability.

**Sources:** [docsrc/conf.py:58-119]()

## Dependency Installation Order

The installation process processes requirements files in a specific sequence to satisfy dependency relationships:

```mermaid
graph TD
    Start["Installation Start<br/>install.py"]
    
    PreInstall["Phase 1: Pre-Installation<br/>requirements_pre_install.txt<br/>Installs: virtualenv, distro,<br/>pydantic, requests"]
    
    Common["Phase 2: Common Dependencies<br/>requirements_common.txt<br/>Installs: docker, sqlalchemy,<br/>redis, pytest, lief"]
    
    Decision{"Component<br/>Selection"}
    
    Frontend["Phase 3a: Frontend<br/>requirements_frontend.txt<br/>Installs: flask, flask-security,<br/>uwsgi, matplotlib"]
    
    Backend["Phase 3b: Backend<br/>requirements_backend.txt<br/>Installs: cryptography,<br/>networkx, Pillow"]
    
    Plugins["Phase 4: Backend Plugins<br/>*/requirements.txt<br/>Installs: geoip2, capstone,<br/>retry, etc."]
    
    Complete["Installation Complete"]
    
    Start --> PreInstall
    PreInstall --> Common
    Common --> Decision
    Decision -->|"Frontend mode"| Frontend
    Decision -->|"Backend mode"| Backend
    Decision -->|"Simple mode"| Frontend
    Decision -->|"Simple mode"| Backend
    Frontend --> Complete
    Backend --> Plugins
    Plugins --> Complete
```

**Installation Sequence:**

1. **Pre-Installation Phase:** Installs infrastructure tools needed by the installer itself ([src/install/requirements_pre_install.txt:1-16]())
2. **Common Phase:** Installs shared dependencies required by all components ([src/install/requirements_common.txt:1-28]())
3. **Component Phase:** Installs frontend and/or backend dependencies based on deployment mode
   - Frontend: [src/install/requirements_frontend.txt:1-32]()
   - Backend: [src/install/requirements_backend.txt:1-12]()
4. **Plugin Phase:** Installs dependencies for each analysis plugin (backend only)

The `install.py` script manages this sequence and can install all components (simple mode), or only specific components (distributed mode) based on command-line arguments.

**Sources:** [src/install/requirements_pre_install.txt:1-16](), [src/install/requirements_common.txt:1-28](), [src/install/requirements_frontend.txt:1-32](), [src/install/requirements_backend.txt:1-12]()

## Version Management

FACT uses different version specification strategies for different types of dependencies:

### Version Specification Patterns

| Pattern | Example | Usage |
|---------|---------|-------|
| **Compatible Release** | `~=2.0.37` | Most dependencies; allows patch updates but not minor version changes |
| **Exact Pin** | `==4.5.0` | Critical dependencies requiring specific versions (`python-tlsh`, `capstone`) |
| **Latest** | (no version) | Infrastructure tools like `virtualenv` in pre-install |
| **Git Repository** | `git+https://...` | FKIE-CAD common libraries and development versions |

### Pinned Dependencies

Certain dependencies are pinned to exact versions to ensure consistent behavior:

- `testresources==2.0.1` - Exact version for test infrastructure
- `python-tlsh==4.5.0` - Fuzzy hashing library with specific algorithm version
- `python-magic==0.4.27` - File type detection with known behavior
- `capstone==4.0.2` - Disassembly framework version for binwalk plugin
- `cstruct==4.0` - Binary parsing library
- `pylint==2.15.5` - Linter plugin requires specific version for reproducible results

### Git-Based Dependencies

Several dependencies are installed directly from Git repositories to use the latest development versions or custom FKIE-CAD libraries:

**Common Helpers:**
- `git+https://github.com/fkie-cad/common_helper_files.git`
- `git+https://github.com/fkie-cad/common_helper_filter.git`
- `git+https://github.com/mass-project/common_helper_encoder.git`
- `git+https://github.com/fkie-cad/common_helper_yara.git`

**Plugin-Specific:**
- `git+https://github.com/DinoTools/python-ssdeep.git` - SSDeep hashing
- `git+https://github.com/fkie-cad/common_analysis_ip_and_uri.git` - IP/URI analysis

**Sources:** [src/install/requirements_common.txt:8-24](), [src/install/requirements_backend.txt:8-8](), [src/install/requirements_pre_install.txt:15-15](), [src/plugins/analysis/ip_and_uri_finder/requirements.txt:1-1]()

---

# Page: Starting the System

# Starting the System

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



This page explains how to start and stop FACT components. For installation instructions, see [Installation](#2.1). For configuration details, see [Configuration](#2.2). For monitoring system health after startup, see [System Health Monitoring](#7.2).

---

## Starting All Components

The primary method to start FACT is using the main orchestrator script `start_fact.py`, which automatically detects all installed components and starts them as separate processes.

```bash
src/start_fact.py
```

The script performs the following initialization sequence:

1. Loads configuration from the TOML file
2. Sets up logging for each component
3. Spawns the database service process
4. Spawns the frontend service process
5. Spawns the backend service process
6. Monitors all processes until shutdown is requested

After successful startup, the web interface is accessible at:
- `http://localhost:5000` (default Flask development server)
- `https://localhost` (if nginx was installed and configured)

**Sources:** [src/start_fact.py:46-75](), [README.md:122-130]()

---

## Process Architecture

### System Process Hierarchy

```mermaid
graph TB
    Start["start_fact.py<br/>(FactStarter)"]
    
    DB["start_fact_database.py<br/>(FactDb)"]
    FE["start_fact_frontend.py<br/>(FactFrontend)"]
    BE["start_fact_backend.py<br/>(FactBackend)"]
    
    DBProc["PostgreSQL Connection<br/>ReadOnlyDbInterface"]
    
    FEServer["UwsgiServer<br/>Flask App"]
    FERadare["Radare2 Docker<br/>(optional)"]
    
    BEUnpack["UnpackingScheduler"]
    BEAnalysis["AnalysisScheduler"]
    BECompare["ComparisonScheduler"]
    BEIntercom["InterComBackEndBinding"]
    
    Start -->|"spawns via Popen"| DB
    Start -->|"spawns via Popen"| FE
    Start -->|"spawns via Popen"| BE
    
    DB --> DBProc
    
    FE --> FEServer
    FE --> FERadare
    
    BE --> BEUnpack
    BE --> BEAnalysis
    BE --> BECompare
    BE --> BEIntercom
```

**Sources:** [src/start_fact.py:86-103](), [src/start_fact_database.py:32-48](), [src/start_fact_frontend.py:63-89](), [src/start_fact_backend.py:40-77]()

---

## Command-Line Options

The `start_fact.py` script and individual component scripts accept the following command-line arguments:

| Option | Long Form | Description | Default |
|--------|-----------|-------------|---------|
| `-V` | `--version` | Display program version | - |
| `-l` | `--log_file` | Path to log file | Component-specific (see below) |
| `-L` | `--log_level` | Console log level | `INFO` |
| `-C` | `--config_file` | Path to configuration file | `config/fact-core-config.toml` |
| `-t` | `--testing` | Shutdown after one iteration (for testing) | `False` |
| - | `--no-radare` | Don't start Radare2 container (frontend only) | `False` |

### Log File Paths

By default, log files are written to the following locations (configurable in TOML):

| Component | Default Log Path |
|-----------|------------------|
| Frontend | `config.common.logging.file_frontend` |
| Backend | `config.common.logging.file_backend` |
| Database | `config.common.logging.file_database` |

### Example Usage

```bash
# Start with custom config file
src/start_fact.py -C /path/to/config.toml

# Start with debug logging
src/start_fact.py -L DEBUG

# Start without Radare2 container
src/start_fact.py --no-radare
```

**Sources:** [src/helperFunctions/program_setup.py:32-55](), [src/start_fact.py:77-102]()

---

## Starting Individual Components

Components can be started independently for distributed deployments or development purposes. Each component has its own entry point script.

### Database Service

```bash
src/start_fact_database.py
```

The database service verifies PostgreSQL connectivity on startup. It inherits from `FactBase` and primarily serves as a process container for monitoring the database connection status.

**Sources:** [src/start_fact_database.py:32-52]()

### Frontend Service

```bash
src/start_fact_frontend.py
```

The frontend service starts:
1. **uWSGI server** - Serves the Flask web application
2. **Radare2 Docker container** (optional) - Provides binary analysis functionality

The uWSGI server is configured via `config/uwsgi_config.ini` and loads the Flask app from `flask_app_wrapper.py`.

**Sources:** [src/start_fact_frontend.py:43-89]()

### Backend Service

```bash
src/start_fact_backend.py
```

The backend service initializes and starts four major subsystems:

1. **UnpackingScheduler** - Extracts firmware files using Docker containers
2. **AnalysisScheduler** - Distributes analysis tasks across plugin workers
3. **ComparisonScheduler** - Handles firmware comparison operations
4. **InterComBackEndBinding** - Manages Redis-based communication with frontend

The backend also performs initialization tasks:
- Creates Docker mount base directory with appropriate permissions
- Checks and adjusts file descriptor limits (ulimit)
- Initializes `UnpackingLockManager` for resource coordination

**Sources:** [src/start_fact_backend.py:40-77]()

---

## Component Initialization Sequence

```mermaid
sequenceDiagram
    participant User
    participant FactStarter
    participant Config
    participant DB as "Database Process"
    participant FE as "Frontend Process"
    participant BE as "Backend Process"
    
    User->>FactStarter: Execute start_fact.py
    FactStarter->>Config: Load configuration
    Config-->>FactStarter: Configuration loaded
    FactStarter->>FactStarter: Setup logging
    FactStarter->>FactStarter: Register signal handlers
    
    FactStarter->>DB: Spawn process
    DB->>DB: Check PostgreSQL connection
    DB-->>FactStarter: Ready
    
    FactStarter->>FE: Spawn process
    FE->>FE: Start uWSGI server
    FE->>FE: Start Radare2 Docker (if enabled)
    FE-->>FactStarter: Ready
    
    FactStarter->>BE: Spawn process
    BE->>BE: Create docker mount directory
    BE->>BE: Check ulimit
    BE->>BE: Start schedulers and InterCom
    BE-->>FactStarter: Ready
    
    FactStarter->>FactStarter: Enter monitoring loop
    FactStarter-->>User: System ready
```

**Sources:** [src/start_fact.py:46-75](), [src/fact_base.py:39-50]()

---

## System Health Verification

### Automatic Health Checks

Each component performs automatic health monitoring during operation:

| Component | Check | Frequency |
|-----------|-------|-----------|
| All | Memory usage monitoring | Every 60 seconds |
| All | File descriptor count | Every 60 seconds |
| Backend | Worker exception detection | Continuous |
| Backend | Workload statistics | Every 5 seconds |

Memory usage warnings are logged at the following thresholds:
- **Warning**: >80% memory usage
- **Critical**: >95% memory usage

**Sources:** [src/fact_base.py:98-128]()

### Web Interface Health Endpoint

After startup, verify system health by accessing:

```
http://localhost:5000/system_health
```

This page displays:
- Analysis plugin status and worker counts
- Queue workloads (unpacking and analysis)
- Currently analyzed firmware with progress bars
- System resource usage

**Sources:** [src/web_interface/templates/base.html:104-105]()

### Manual PostgreSQL Connection Test

```bash
# Test database connectivity
src/start_fact_database.py -t
```

The `-t` (testing) flag causes the component to shutdown after initialization, confirming successful database connection.

**Sources:** [src/start_fact_database.py:42-47]()

---

## Stopping the System

### Graceful Shutdown

When started with `start_fact.py`, send one of the following signals:

```bash
# Send SIGINT (Ctrl+C in terminal)
# OR
# Send SIGTERM
kill -TERM <pid>
```

The shutdown sequence is:

```mermaid
graph LR
    Signal["Signal Received<br/>(SIGINT/SIGTERM)"]
    Starter["FactStarter<br/>shutdown()"]
    BEShut["Backend Shutdown"]
    FEShut["Frontend Shutdown"]
    DBShut["Database Shutdown"]
    
    Signal --> Starter
    Starter --> BEShut
    BEShut --> BETerminate["Terminate:<br/>InterCom, Compare,<br/>Unpacking, Analysis"]
    
    Starter --> FEShut
    FEShut --> FETerminate["Terminate:<br/>uWSGI Server,<br/>Radare2 Docker"]
    
    Starter --> DBShut
    
    BETerminate --> Complete["complete_shutdown()<br/>Kill process group"]
    FETerminate --> Complete
    DBShut --> Complete
```

**Sources:** [src/start_fact.py:69-71](), [src/start_fact.py:106-114]()

### Component-Specific Shutdown

Each component implements graceful shutdown in reverse initialization order:

#### Backend Shutdown Order
1. `InterComBackEndBinding.shutdown()` - Stop message processing
2. `ComparisonScheduler.shutdown()` - Stop comparison workers
3. `UnpackingScheduler.shutdown()` - Stop unpacking workers
4. `AnalysisScheduler.shutdown()` - Stop analysis workers
5. `UnpackingLockManager.shutdown()` - Release locks
6. `complete_shutdown()` - Kill remaining child processes

**Sources:** [src/start_fact_backend.py:71-79]()

#### Frontend Shutdown Order
1. `UwsgiServer.shutdown()` - Send SIGINT to uWSGI, wait 30s or kill
2. Stop Radare2 Docker container (if running)

**Sources:** [src/start_fact_frontend.py:83-88]()

### Shutdown Timeout Handling

| Component | Timeout | Action on Timeout |
|-----------|---------|-------------------|
| Frontend (uWSGI) | 30 seconds | `SIGKILL` |
| Start_fact (per component) | 60 seconds | `SIGKILL` |

**Sources:** [src/start_fact_frontend.py:53-60](), [src/start_fact.py:106-114]()

---

## Signal Handling

### Signal Handler Registration

FACT uses different signal handling strategies depending on whether components are started by `start_fact.py` or independently:

#### Started by start_fact.py
- `SIGUSR1` → Trigger shutdown
- `SIGINT` → Ignored (handled by parent)
- `SIGTERM` → Ignored (handled by parent)

#### Started independently
- `SIGINT` → Trigger shutdown
- `SIGTERM` → Trigger shutdown

The detection mechanism checks if the parent process command line contains `start_fact.py`:

```python
parent = ' '.join(psutil.Process(os.getppid()).cmdline())
started_by_start_fact_py = 'start_fact.py' in parent
```

**Sources:** [src/fact_base.py:69-80]()

### Signal Propagation Flow

```mermaid
graph TB
    UserSignal["User Signal<br/>(SIGINT/SIGTERM)"]
    
    StartFactHandler["start_fact.py<br/>Signal Handler"]
    
    BackendSIGUSR1["Backend Process<br/>SIGUSR1"]
    FrontendSIGUSR1["Frontend Process<br/>SIGUSR1"]
    DatabaseSIGUSR1["Database Process<br/>SIGUSR1"]
    
    BackendShutdown["Backend<br/>Shutdown Sequence"]
    FrontendShutdown["Frontend<br/>Shutdown Sequence"]
    DatabaseShutdown["Database<br/>Shutdown Sequence"]
    
    UserSignal --> StartFactHandler
    
    StartFactHandler -->|"os.kill(pid, SIGUSR1)"| BackendSIGUSR1
    StartFactHandler -->|"os.kill(pid, SIGUSR1)"| FrontendSIGUSR1
    StartFactHandler -->|"os.kill(pid, SIGUSR1)"| DatabaseSIGUSR1
    
    BackendSIGUSR1 --> BackendShutdown
    FrontendSIGUSR1 --> FrontendShutdown
    DatabaseSIGUSR1 --> DatabaseShutdown
```

**Sources:** [src/start_fact.py:49-54](), [src/start_fact.py:106-114](), [src/fact_base.py:69-86]()

---

## File Descriptor Management

### Ulimit Check

The backend service checks file descriptor limits on startup because FACT's multiprocessing architecture consumes significant file descriptors:

| Component | FD Usage |
|-----------|----------|
| `fact_base` initialization | 7 |
| `unpacking_lock_manager` | 2 |
| `analysis_service` (total) | 494 |
| `unpacking_service` | 22 |
| `compare_service` | 7 |
| `intercom` | 24 |
| **Total Backend** | **556** |

The check logic:
1. If hard limit < 1024: Log warning
2. If soft limit < hard limit: Increase soft limit to hard limit

This prevents "too many open files" errors during operation.

**Sources:** [src/start_fact_backend.py:109-159]()

---

## Environment Variables

### FACT_INSTALLER_SKIP_DOCKER

When set during installation, this environment variable skips Docker image pulling:

```bash
export FACT_INSTALLER_SKIP_DOCKER=1
```

This affects component initialization but not runtime operation.

**Sources:** [src/install.py:46]()

---

## Testing Mode

All component scripts support a testing mode that causes shutdown after one iteration:

```bash
src/start_fact.py -t
```

This mode is used in automated testing and verification scripts. When enabled:
- Components initialize fully
- Main loop executes once
- Automatic shutdown occurs
- Exit code indicates success/failure

**Sources:** [src/fact_base.py:98-110](), [src/start_fact.py:64-67]()

---

# Page: System Architecture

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

# Page: Component Overview

# Component Overview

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

This page describes the three main services that comprise FACT's distributed architecture: the **Frontend**, **Backend**, and **Database** services. It covers their individual responsibilities, how they are orchestrated by `start_fact.py`, and the common infrastructure they share through `FactBase`. For details on how these components communicate with each other, see [InterCom Communication System](#3.2). For the end-to-end firmware analysis pipeline, see [Data Flow and Pipeline](#3.3).

## Three-Component Architecture

FACT is organized as three independent services that can be deployed together on a single machine or distributed across multiple hosts. Each service is implemented as a separate Python script and can be started independently.

### Component Table

| Component | Entry Point | Primary Responsibility | Key Classes |
|-----------|-------------|------------------------|-------------|
| Frontend | [src/start_fact_frontend.py]() | Web interface, REST API, user interaction | `FactFrontend`, `UwsgiServer`, `WebFrontEnd` |
| Backend | [src/start_fact_backend.py]() | Firmware unpacking, analysis, comparison | `FactBackend`, `UnpackingScheduler`, `AnalysisScheduler`, `ComparisonScheduler` |
| Database | [src/start_fact_database.py]() | Database connection monitoring | `FactDb` |

Sources: [src/start_fact_frontend.py](), [src/start_fact_backend.py](), [src/start_fact_database.py]()

## System Orchestration

### Main Entry Point: start_fact.py

The `FactStarter` class in [src/start_fact.py]() serves as the main orchestrator. It spawns each component as a separate process and manages their lifecycle.

```mermaid
graph TB
    User["User executes<br/>start_fact.py"]
    Starter["FactStarter<br/>(start_fact.py)"]
    
    DB["Database Process<br/>start_fact_database.py"]
    FE["Frontend Process<br/>start_fact_frontend.py"]
    BE["Backend Process<br/>start_fact_backend.py"]
    
    User --> Starter
    Starter -->|"Popen(_start_component)"| DB
    Starter -->|"Popen(_start_component)"| FE
    Starter -->|"Popen(_start_component)"| BE
    
    Starter -.->|"SIGUSR1 on shutdown"| BE
    Starter -.->|"SIGUSR1 on shutdown"| FE
    Starter -.->|"SIGUSR1 on shutdown"| DB
```

The orchestration logic checks for the existence of each component's start script at [src/start_fact.py:86-103]() and spawns them with appropriate logging configuration. Component shutdown is coordinated through signal handling at [src/start_fact.py:106-114]().

**Component Detection**: The starter automatically detects which components are installed by checking for the existence of `start_fact_{component}` scripts at [src/start_fact.py:87-90](). This allows partial deployments (e.g., frontend-only or backend-only).

Sources: [src/start_fact.py]()

## Frontend Service

The frontend service provides all user-facing interfaces: the web UI, REST API, and GraphQL endpoint.

### Frontend Architecture

```mermaid
graph TB
    StartFE["start_fact_frontend.py<br/>FactFrontend"]
    UWSGI["UwsgiServer<br/>(lines 43-61)"]
    FlaskWrapper["flask_app_wrapper.py<br/>create_web_interface()"]
    WebFrontEnd["WebFrontEnd<br/>(web_interface/frontend_main.py)"]
    
    Radare["Radare2 Docker Container<br/>(docker-compose.yml)"]
    
    StartFE -->|"spawns via Popen"| UWSGI
    UWSGI -->|"loads via import"| FlaskWrapper
    FlaskWrapper -->|"instantiates"| WebFrontEnd
    
    StartFE -.->|"docker compose up -d"| Radare
    
    WebFrontEnd --> Routes["Route Components<br/>DatabaseRoutes<br/>AnalysisRoutes<br/>CompareRoutes<br/>IORoutes<br/>AjaxRoutes"]
    WebFrontEnd --> Security["Flask-Security<br/>Authentication<br/>Role-based access"]
    WebFrontEnd --> Templates["Jinja2 Templates<br/>base.html<br/>show_analysis.html"]
```

**Process Model**: The frontend uses uWSGI as an application server. `FactFrontend` at [src/start_fact_frontend.py:63-89]() spawns uWSGI, which then loads the Flask application via [src/flask_app_wrapper.py](). The separation allows uWSGI workers to be managed independently from the main process.

**Configuration Passing**: Arguments are serialized with pickle and passed to uWSGI workers at [src/start_fact_frontend.py:75-78]() to maintain consistent configuration across processes.

**Optional Services**: The Radare2 container for binary analysis is conditionally started at [src/start_fact_frontend.py:71-72]() based on the `--no-radare` flag.

Sources: [src/start_fact_frontend.py](), [src/flask_app_wrapper.py]()

## Backend Service

The backend service handles all analysis work: unpacking firmware, running analysis plugins, and comparing firmware images.

### Backend Architecture

```mermaid
graph TB
    StartBE["FactBackend<br/>(start_fact_backend.py)"]
    
    subgraph Schedulers
        US["UnpackingScheduler<br/>(scheduler/unpacking_scheduler.py)"]
        AS["AnalysisScheduler<br/>(scheduler/analysis.py)"]
        CS["ComparisonScheduler<br/>(scheduler/comparison_scheduler.py)"]
    end
    
    subgraph Support
        ULM["UnpackingLockManager<br/>(storage/unpacking_locks.py)"]
        Intercom["InterComBackEndBinding<br/>(intercom/back_end_binding.py)"]
    end
    
    StartBE -->|"instantiates (line 51)"| AS
    StartBE -->|"instantiates (line 52)"| US
    StartBE -->|"instantiates (line 57)"| CS
    StartBE -->|"instantiates (line 47)"| ULM
    StartBE -->|"instantiates (line 58)"| Intercom
    
    US -.->|"post_unpack callback"| AS
    ULM -.->|"coordinates unpacking"| US
    ULM -.->|"prevents duplicate work"| AS
    
    Intercom -.->|"receives tasks from frontend"| US
    Intercom -.->|"receives tasks from frontend"| AS
    Intercom -.->|"receives tasks from frontend"| CS
```

**Initialization Sequence**: The backend initializes components in a specific order at [src/start_fact_backend.py:45-63]():

1. `UnpackingLockManager` - Created first to coordinate unpacking operations
2. `AnalysisScheduler` - Provides callback for unpacked files
3. `UnpackingScheduler` - Receives callback from analysis scheduler
4. `ComparisonScheduler` - Independent comparison service
5. `InterComBackEndBinding` - Connects all schedulers to communication layer

**Unpacking-Analysis Pipeline**: The unpacking scheduler's `post_unpack` parameter at [src/start_fact_backend.py:53]() creates a direct callback to `analysis_service.start_analysis_of_object`, establishing the automatic flow from unpacking to analysis.

**Resource Management**: The backend checks and adjusts file descriptor limits at [src/start_fact_backend.py:109-159]() to handle the high number of concurrent processes required for parallel analysis.

Sources: [src/start_fact_backend.py]()

## Database Service

The database service is the simplest component, serving primarily as a connection monitor and health check.

### Database Responsibilities

```mermaid
graph LR
    FactDb["FactDb<br/>(start_fact_database.py)"]
    Check["Connection Check<br/>_check_postgres_connection()"]
    RO["ReadOnlyDbInterface<br/>(storage/db_interface_base.py)"]
    PG[("PostgreSQL<br/>Database")]
    
    FactDb --> Check
    Check --> RO
    RO --> PG
```

The `FactDb` class at [src/start_fact_database.py:32-48]() performs a connection check at startup to verify PostgreSQL availability. Unlike the frontend and backend, it does not spawn additional services but ensures the database is accessible before other components start.

**Connection Verification**: At [src/start_fact_database.py:42-47](), the service attempts to connect to PostgreSQL and exits with an error if the connection fails, preventing components from starting with an unavailable database.

Sources: [src/start_fact_database.py]()

## Common Infrastructure: FactBase

All three services inherit from `FactBase`, which provides shared functionality for argument parsing, logging, signal handling, and monitoring.

### FactBase Class Diagram

```mermaid
graph TB
    FactBase["FactBase<br/>(fact_base.py)"]
    
    subgraph "Initialization (lines 39-53)"
        Args["setup_argparser()<br/>Parse command line"]
        Config["config.load()<br/>Load TOML config"]
        Logging["setup_logging()<br/>Configure logging"]
        SelfTest["do_self_test()<br/>DB migration check"]
        Signals["_register_signal_handlers()<br/>SIGTERM/SIGINT/SIGUSR1"]
        WorkLoad["WorkLoadStatistic<br/>Component monitoring"]
    end
    
    subgraph "Lifecycle Methods"
        Start["start()<br/>Override in subclass"]
        Main["main()<br/>Run loop with monitoring"]
        Shutdown["shutdown()<br/>Cleanup resources"]
    end
    
    FactBase --> Args
    FactBase --> Config
    FactBase --> Logging
    FactBase --> SelfTest
    FactBase --> Signals
    FactBase --> WorkLoad
    
    FactBase --> Start
    FactBase --> Main
    FactBase --> Shutdown
    
    FrontendClass["FactFrontend"] -.->|inherits| FactBase
    BackendClass["FactBackend"] -.->|inherits| FactBase
    DbClass["FactDb"] -.->|inherits| FactBase
```

**Signal Handling Strategy**: `FactBase` implements context-aware signal handling at [src/fact_base.py:69-80](). When started by `start_fact.py`, it listens for `SIGUSR1` for coordinated shutdown. When started independently, it handles `SIGINT` and `SIGTERM` directly.

**Database Migration Check**: The `do_self_test()` method at [src/fact_base.py:113-119]() verifies that the database schema matches the code, preventing version mismatches.

**Resource Monitoring**: The main loop at [src/fact_base.py:98-110]() periodically checks system memory and file descriptor usage, logging warnings when resources run low.

Sources: [src/fact_base.py]()

## Component Lifecycle

### Startup Sequence

```mermaid
sequenceDiagram
    participant U as User
    participant SF as start_fact.py
    participant DB as Database Service
    participant FE as Frontend Service
    participant BE as Backend Service
    
    U->>SF: Execute start_fact.py
    SF->>SF: setup_argparser()<br/>config.load()<br/>setup_logging()
    
    SF->>DB: Popen(start_fact_database.py)
    activate DB
    DB->>DB: FactBase.__init__()<br/>Connect to PostgreSQL
    DB-->>SF: Process running
    
    SF->>FE: Popen(start_fact_frontend.py)
    activate FE
    FE->>FE: FactBase.__init__()<br/>Start uWSGI<br/>Start Radare2 container
    FE-->>SF: Process running
    
    SF->>BE: Popen(start_fact_backend.py)
    activate BE
    BE->>BE: FactBase.__init__()<br/>Create schedulers<br/>Start InterCom
    BE-->>SF: Process running
    
    SF->>SF: while self.run: sleep(1)
    
    Note over SF,BE: Components running independently
```

Sources: [src/start_fact.py](), [src/fact_base.py]()

### Shutdown Sequence

```mermaid
sequenceDiagram
    participant U as User
    participant SF as start_fact.py
    participant BE as Backend Service
    participant FE as Frontend Service
    participant DB as Database Service
    
    U->>SF: Ctrl+C or SIGTERM
    SF->>SF: shutdown_listener()<br/>self.run = False
    
    SF->>BE: os.kill(SIGUSR1)
    BE->>BE: shutdown_listener()<br/>self.run = False
    BE->>BE: intercom.shutdown()<br/>compare_service.shutdown()<br/>unpacking_service.shutdown()<br/>analysis_service.shutdown()
    BE-->>SF: Process exits
    deactivate BE
    
    SF->>FE: os.kill(SIGUSR1)
    FE->>FE: shutdown_listener()<br/>self.run = False
    FE->>FE: server.shutdown()<br/>Stop uWSGI<br/>Stop Radare2 container
    FE-->>SF: Process exits
    deactivate FE
    
    SF->>DB: os.kill(SIGUSR1)
    DB->>DB: shutdown_listener()<br/>self.run = False
    DB-->>SF: Process exits
    deactivate DB
    
    SF->>U: Exit
```

**Graceful Shutdown**: The backend's shutdown at [src/start_fact_backend.py:71-79]() follows a specific order: InterCom stops accepting tasks, comparison scheduler completes running comparisons, unpacking scheduler finishes extractions, analysis scheduler completes plugin execution, and finally the unpacking lock manager releases resources.

**Timeout Handling**: Both the starter and uWSGI server implement timeout mechanisms ([src/start_fact.py:110]() and [src/start_fact_frontend.py:57]()) to forcefully kill processes that don't shut down within 60 and 30 seconds respectively.

Sources: [src/start_fact.py](), [src/start_fact_backend.py:71-79](), [src/start_fact_frontend.py:53-60]()

## Installation and Deployment

The `install.py` script provides component-specific installation at [src/install.py:195-203]().

### Installation Component Mapping

| Component Flag | Installs | Dependencies |
|----------------|----------|--------------|
| `--common` or none | Shared libraries | PostgreSQL client, Redis client, Docker, YARA |
| `--db` or none | PostgreSQL 17 | Database server and initial schema |
| `--frontend` or none | Flask, uWSGI, Radare2, Hasura | Web dependencies, authentication |
| `--backend` or none | Analysis plugins, Docker images | Plugin-specific dependencies |
| `--frontend-docker-images` | Radare2 container | (Frontend must be installed) |
| `--backend-docker-images` | Unpacking container, plugin containers | (Backend must be installed) |

**Deployment Modes**: The installer supports three deployment scenarios:
- **All-in-one**: No flags installs all components (line 170: `none_chosen = True`)
- **Distributed**: Install specific components on different machines with flags
- **Docker-only**: Pull/build Docker images without full installation (line 174: `only_docker = True`)

**Environment Variable Override**: Setting `FACT_INSTALLER_SKIP_DOCKER` at [src/install.py:46]() skips Docker image pulls, useful for air-gapped installations or when images are pre-loaded.

Sources: [src/install.py]()

---

# Page: InterCom Communication System

# InterCom Communication System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/intercom/back_end_binding.py](src/intercom/back_end_binding.py)
- [src/intercom/common_redis_binding.py](src/intercom/common_redis_binding.py)
- [src/intercom/front_end_binding.py](src/intercom/front_end_binding.py)
- [src/test/integration/intercom/test_backend_scheduler.py](src/test/integration/intercom/test_backend_scheduler.py)
- [src/test/integration/intercom/test_intercom_common.py](src/test/integration/intercom/test_intercom_common.py)
- [src/test/integration/intercom/test_intercom_delete_file.py](src/test/integration/intercom/test_intercom_delete_file.py)
- [src/test/integration/intercom/test_task_communication.py](src/test/integration/intercom/test_task_communication.py)
- [src/test/unit/conftest.py](src/test/unit/conftest.py)
- [src/web_interface/static/js/show_analysis_single_update.js](src/web_interface/static/js/show_analysis_single_update.js)

</details>



The InterCom Communication System is FACT's Redis-based inter-process communication layer that enables asynchronous message passing between the frontend and backend services. It uses Redis queues for task submission and Redis key-value storage for request-response patterns, allowing the frontend and backend to operate as independent processes.

For information about the overall system architecture, see [System Architecture](#3). For details on data flows through the system, see [Data Flow and Pipeline](#3.3).

## Overview

The InterCom Communication System uses Redis as a message broker to facilitate communication between FACT's frontend and backend services. It implements two communication patterns:

1. **Fire-and-forget**: Tasks are submitted to Redis queues and processed asynchronously (e.g., `analysis_task`, `compare_task`)
2. **Request-response**: Tasks are submitted with a generated task ID, and responses are stored in Redis with that ID as the key (e.g., `raw_download_task`, `file_diff_task`)

The system consists of three main components:
- `InterComFrontEndBinding`: Frontend interface for submitting tasks and retrieving responses
- `InterComBackEndBinding`: Backend manager that initializes and coordinates 14 listener processes
- `InterComListener` / `InterComListenerAndResponder`: Base classes for implementing task-specific listeners

Sources:
- [src/intercom/back_end_binding.py:29-89]()
- [src/intercom/front_end_binding.py:12-19]()
- [src/intercom/common_redis_binding.py:28-103]()

## Architecture

### High-Level Communication Flow

```mermaid
graph TB
    subgraph FrontendService["Frontend Service"]
        WebUI["Web Interface"]
        REST["REST API"]
    end
    
    subgraph InterComSystem["InterCom System"]
        ICFEB["InterComFrontEndBinding"]
        RedisQueues["Redis Queues<br/>analysis_task, compare_task, etc."]
        RedisKV["Redis Key-Value<br/>task_id → response"]
        ICBEB["InterComBackEndBinding"]
        Listeners["14 Listener Processes<br/>InterComListener subclasses"]
    end
    
    subgraph BackendServices["Backend Services"]
        UnpackSched["UnpackingScheduler"]
        AnalysisSched["AnalysisScheduler"]
        CompareSched["ComparisonScheduler"]
    end
    
    WebUI --> ICFEB
    REST --> ICFEB
    ICFEB -->|"queue_put()"| RedisQueues
    RedisQueues -->|"queue_get()"| Listeners
    Listeners --> ICBEB
    ICBEB --> UnpackSched
    ICBEB --> AnalysisSched
    ICBEB --> CompareSched
    
    Listeners -->|"set(task_id, response)"| RedisKV
    ICFEB -->|"get(task_id)"| RedisKV
```

The InterCom System uses Redis as both a task queue and a key-value store. The `InterComFrontEndBinding` submits tasks to Redis queues, which are consumed by listener processes managed by `InterComBackEndBinding`. For request-response patterns, a unique task ID is generated and used as a Redis key to store the response.

Sources:
- [src/intercom/back_end_binding.py:29-89]()
- [src/intercom/front_end_binding.py:17-19]()
- [src/intercom/common_redis_binding.py:18-20]()
- [src/storage/redis_interface.py]()

### Component Class Structure

```mermaid
classDiagram
    class InterComListener {
        +CONNECTION_TYPE str
        +redis RedisInterface
        +process Process
        +processing_function Callable
        +stop_condition Value
        +start()
        +shutdown()
        +get_next_task()
        +pre_process(task, task_id)
        +_worker()
    }
    
    class InterComListenerAndResponder {
        +OUTGOING_CONNECTION_TYPE str
        +pre_process(task, task_id)
        +get_response(task)
        +_get_response_asynchronously(task, task_id)
    }
    
    class InterComFrontEndBinding {
        +redis RedisInterface
        +add_analysis_task(fw)
        +add_re_analyze_task(fw, unpack)
        +add_single_file_task(fw)
        +add_compare_task(compare_id, force)
        +delete_file(uid_list)
        +cancel_analysis(root_uid)
        +get_available_analysis_plugins()
        +get_binary_and_filename(uid)
        +get_file_diff(uid_pair)
        +peek_in_binary(uid, offset, length)
        +get_repacked_binary_and_file_name(uid)
        +get_yara_error(yara_rule)
        +add_binary_search_request(yara_rule, fw_uid)
        +get_binary_search_result(request_id)
        +get_backend_logs()
        -_add_to_redis_queue(key, data, task_id)
        -_request_response_listener(input, req, resp)
        -_response_listener(conn, request_id, timeout)
    }
    
    class InterComBackEndBinding {
        +analysis_service AnalysisScheduler
        +compare_service ComparisonScheduler
        +unpacking_service UnpackingScheduler
        +unpacking_locks UnpackingLockManager
        +manager Manager
        +listeners List~InterComListener~
        +start()
        +shutdown()
        -_cancel_task(root_uid)
    }
    
    class RedisInterface {
        +redis Redis
        +queue_put(key, data)
        +queue_get(key)
        +set(key, value)
        +get(key, delete)
    }
    
    InterComListener <|-- InterComListenerAndResponder
    InterComListener <|-- InterComBackEndAnalysisTask
    InterComListener <|-- InterComBackEndReAnalyzeTask
    InterComListener <|-- InterComBackEndUpdateTask
    InterComListener <|-- InterComBackEndCompareTask
    InterComListener <|-- InterComBackEndCancelTask
    InterComListener <|-- InterComBackEndDeleteFile
    InterComListenerAndResponder <|-- InterComBackEndSingleFileTask
    InterComListenerAndResponder <|-- InterComBackEndRawDownloadTask
    InterComListenerAndResponder <|-- InterComBackEndFileDiffTask
    InterComListenerAndResponder <|-- InterComBackEndPeekBinaryTask
    InterComListenerAndResponder <|-- InterComBackEndTarRepackTask
    InterComListenerAndResponder <|-- InterComBackEndBinarySearchTask
    InterComListenerAndResponder <|-- InterComBackEndLogsTask
    InterComListenerAndResponder <|-- InterComBackEndCheckYaraRuleTask
    
    InterComBackEndBinding *-- "14" InterComListener
    InterComFrontEndBinding --> RedisInterface
    InterComListener --> RedisInterface
```

The `InterComListener` base class provides core polling logic in its `_worker()` method, which runs in a separate process. Listeners requiring responses extend `InterComListenerAndResponder`, which uses threading to handle responses asynchronously without blocking the listener process.

Sources:
- [src/intercom/common_redis_binding.py:28-103]()
- [src/intercom/back_end_binding.py:29-89]()
- [src/intercom/front_end_binding.py:12-95]()
- [src/storage/redis_interface.py]()

## Frontend Binding (InterComFrontEndBinding)

The Frontend Binding provides methods for the frontend services to interact with the backend. It acts as a client that sends requests to Redis queues and waits for responses when needed.

### Key Methods

| Method | Purpose | Response Type |
|--------|---------|---------------|
| `add_analysis_task(fw)` | Adds a new firmware analysis task | None |
| `add_re_analyze_task(fw, unpack)` | Adds a re-analysis task for firmware | None |
| `add_single_file_task(fw)` | Adds analysis for a single file | Boolean |
| `add_compare_task(compare_id, force)` | Schedules firmware comparison | None |
| `delete_file(uid_list)` | Deletes specified files | None |
| `cancel_analysis(root_uid)` | Cancels ongoing analysis | None |
| `get_binary_and_filename(uid)` | Retrieves binary file content and name | Tuple (bytes, str) |
| `get_file_diff(uid_pair)` | Gets diff between two files | String |
| `peek_in_binary(uid, offset, length)` | Reads part of a binary file | Bytes |
| `get_repacked_binary_and_file_name(uid)` | Gets repacked firmware | Tuple (bytes, str) |
| `add_binary_search_request(yara_rule, firmware_uid)` | Adds binary pattern search | String (request ID) |
| `get_binary_search_result(request_id)` | Gets search results | Tuple (results, rule) |
| `get_backend_logs()` | Retrieves backend logs | List |

The methods are categorized into two types:
1. **Fire-and-forget methods**: Simply send tasks to the backend (e.g., `add_analysis_task`)
2. **Request-response methods**: Send tasks and wait for responses (e.g., `get_binary_and_filename`)

Sources:
- [src/intercom/front_end_binding.py:12-94]()
- [src/test/integration/intercom/test_task_communication.py:62-221]()

### Task Communication Patterns

**Fire-and-Forget Pattern**
```mermaid
sequenceDiagram
    participant Frontend
    participant ICFEB as InterComFrontEndBinding
    participant RedisQ as Redis Queue
    participant Listener as InterComListener
    participant Service as Backend Service
    
    Frontend->>ICFEB: "add_analysis_task(fw)"
    ICFEB->>ICFEB: "_add_to_redis_queue('analysis_task', fw)"
    ICFEB->>RedisQ: "queue_put('analysis_task', (fw, task_id))"
    Note over RedisQ: "Task stored in Redis list"
    
    loop "Poll every intercom_poll_delay"
        Listener->>RedisQ: "queue_get('analysis_task')"
        RedisQ-->>Listener: "(fw, task_id) or None"
    end
    
    Listener->>Listener: "pre_process(fw, task_id)"
    Listener->>Service: "processing_function(fw)"
    Note over Service: "Task processed asynchronously"
```

**Request-Response Pattern**
```mermaid
sequenceDiagram
    participant Frontend
    participant ICFEB as InterComFrontEndBinding
    participant RedisQ as Redis Queue
    participant RedisKV as Redis Key-Value
    participant Listener as InterComListenerAndResponder
    participant Service as Backend Service
    
    Frontend->>ICFEB: "get_binary_and_filename(uid)"
    ICFEB->>ICFEB: "generate_task_id(uid)"
    Note over ICFEB: "task_id = hash(uid)_timestamp"
    ICFEB->>RedisQ: "queue_put('raw_download_task', (uid, task_id))"
    
    Listener->>RedisQ: "queue_get('raw_download_task')"
    RedisQ-->>Listener: "(uid, task_id)"
    Listener->>Listener: "pre_process(uid, task_id)"
    Note over Listener: "Spawn thread for response"
    
    par "Async response handling"
        Listener->>Service: "get_response(uid)"
        Service-->>Listener: "(binary, filename)"
        Listener->>RedisKV: "set(task_id, (binary, filename))"
    end
    
    loop "Poll until timeout"
        ICFEB->>RedisKV: "get(task_id)"
        RedisKV-->>ICFEB: "response or None"
    end
    
    ICFEB-->>Frontend: "(binary, filename)"
```

The `generate_task_id()` function creates unique identifiers by hashing the serialized task data and appending a timestamp. The frontend polls Redis with this task ID until a response is available or a timeout occurs (configured via `frontend.communication_timeout`).

Sources:
- [src/intercom/front_end_binding.py:74-94]()
- [src/intercom/common_redis_binding.py:18-20]()
- [src/intercom/common_redis_binding.py:86-97]()

## Backend Binding (InterComBackEndBinding)

The Backend Binding consists of multiple listeners, each responsible for a specific type of task. It initializes these listeners and manages their lifecycle.

### The 14 Listener Types

The `InterComBackEndBinding` initializes 14 listener processes in its constructor. Each listener monitors a specific Redis queue and processes tasks of that type:

| Listener Class | CONNECTION_TYPE | Description | Response | Processing Function |
|----------------|-----------------|-------------|----------|---------------------|
| `InterComBackEndAnalysisTask` | `analysis_task` | Stores firmware binary and schedules unpacking/analysis | No | `UnpackingScheduler.add_task` |
| `InterComBackEndReAnalyzeTask` | `re_analyze_task` | Re-analyzes existing firmware (generates file path from UID) | No | `UnpackingScheduler.add_task` |
| `InterComBackEndUpdateTask` | `update_task` | Updates analysis without re-unpacking | No | `AnalysisScheduler.update_analysis_of_object_and_children` |
| `InterComBackEndSingleFileTask` | `single_file_task` | Analyzes single file with callback notification | Yes | `AnalysisScheduler.update_analysis_of_single_object` |
| `InterComBackEndCompareTask` | `compare_task` | Compares multiple firmware objects | No | `ComparisonScheduler.add_task` |
| `InterComBackEndRawDownloadTask` | `raw_download_task` | Retrieves binary content and filename from storage | Yes | Returns `(binary, filename)` |
| `InterComBackEndFileDiffTask` | `file_diff_task` | Generates unified diff between two files | Yes | Returns diff string |
| `InterComBackEndPeekBinaryTask` | `binary_peek_task` | Reads partial binary data (offset, length) | Yes | Returns bytes |
| `InterComBackEndTarRepackTask` | `tar_repack_task` | Repacks firmware as TAR archive | Yes | Returns `(tar_binary, filename)` |
| `InterComBackEndBinarySearchTask` | `binary_search_task` | Executes YARA binary search across firmware | Yes | Returns search results |
| `InterComBackEndDeleteFile` | `file_delete_task` | Deletes files from storage (checks locks and DB) | No | Deletes files via `FSOrganizer` |
| `InterComBackEndLogsTask` | `logs_task` | Retrieves last 100 lines of backend logs | Yes | Returns log lines list |
| `InterComBackEndCancelTask` | `cancel_task` | Cancels ongoing unpacking and analysis | No | Calls `_cancel_task` |
| `InterComBackEndCheckYaraRuleTask` | `check_yara_rules_task` | Validates YARA rule syntax | Yes | Returns error string or empty |

Sources:
- [src/intercom/back_end_binding.py:46-67]()
- [src/intercom/back_end_binding.py:91-281]()

### Listener Implementation Details

Each listener is initialized with a processing function that is called when tasks are received. Listeners that extend `InterComListenerAndResponder` provide a `get_response()` method instead.

**Example: InterComBackEndAnalysisTask**

This listener stores the firmware binary to disk before adding it to the unpacking queue:

```python
# Initialization in InterComBackEndBinding
InterComBackEndAnalysisTask(self.unpacking_service.add_task)

# Implementation
class InterComBackEndAnalysisTask(InterComListener):
    CONNECTION_TYPE = 'analysis_task'
    
    def pre_process(self, task, task_id):
        self.fs_organizer.store_file(task)  # Store binary to disk
        return task  # Passed to processing_function (add_task)
```

**Example: InterComBackEndFileDiffTask**

This listener generates file diffs using `difflib` and returns the result:

```python
# Initialization in InterComBackEndBinding
InterComBackEndFileDiffTask()

# Implementation
class InterComBackEndFileDiffTask(InterComListenerAndResponder):
    CONNECTION_TYPE = 'file_diff_task'
    OUTGOING_CONNECTION_TYPE = 'file_diff_task_resp'
    
    def get_response(self, task: tuple[str, str]) -> str | None:
        uid1, uid2 = task
        content_1, name_1 = self.binary_service.get_binary_and_file_name(uid1)
        content_2, name_2 = self.binary_service.get_binary_and_file_name(uid2)
        diff_lines = difflib.unified_diff(...)
        return ''.join(diff_lines)
```

Sources:
- [src/intercom/back_end_binding.py:91-114]()
- [src/intercom/back_end_binding.py:169-190]()

## Task Processing Mechanisms

## Base Listener Classes

### InterComListener

The `InterComListener` base class implements the core polling and processing logic. Each listener runs in a separate process spawned via `Process.start()`:

| Method | Purpose |
|--------|---------|
| `start()` | Spawns a new process running `_worker()` |
| `shutdown()` | Sets `stop_condition` to signal worker termination |
| `_worker()` | Main loop: polls Redis queue, processes tasks, sleeps if no tasks |
| `get_next_task()` | Retrieves next task from Redis queue via `redis.queue_get()` |
| `pre_process(task, task_id)` | Optional hook to transform task before processing |

The `_worker()` loop polls every `config.backend.intercom_poll_delay` seconds when no tasks are available:

```python
def _worker(self):
    while self.stop_condition.value == 0:
        task = self.get_next_task()
        if task is None:
            sleep(config.backend.intercom_poll_delay)  # Default: 0.5 seconds
        elif self.processing_function is not None:
            self.processing_function(task)
```

Sources:
- [src/intercom/common_redis_binding.py:28-77]()
- [src/intercom/common_redis_binding.py:49-58]()

### InterComListenerAndResponder

The `InterComListenerAndResponder` extends the base listener to handle request-response patterns. It overrides `pre_process()` to spawn a thread that computes and stores the response:

| Method | Purpose |
|--------|---------|
| `pre_process(task, task_id)` | Spawns thread to handle response asynchronously |
| `_get_response_asynchronously(task, task_id)` | Thread function: calls `get_response()`, stores result in Redis |
| `get_response(task)` | Must be implemented by subclasses to generate response |

The threading approach prevents the listener from blocking while generating potentially long-running responses:

```python
def pre_process(self, task, task_id):
    thread = Thread(target=self._get_response_asynchronously, args=(task, task_id))
    thread.start()
    return task  # Listener immediately polls for next task

def _get_response_asynchronously(self, task, task_id):
    response = self.get_response(task)
    self.redis.set(task_id, response)  # Store for frontend to retrieve
```

Sources:
- [src/intercom/common_redis_binding.py:79-103]()
- [src/intercom/common_redis_binding.py:86-97]()

## Key Workflows

### Firmware Analysis Submission

When a user uploads firmware through the web interface, the following InterCom workflow executes:

```mermaid
sequenceDiagram
    participant Route as "IORoutes"
    participant ICFEB as "InterComFrontEndBinding"
    participant Redis as "Redis"
    participant Listener as "InterComBackEndAnalysisTask"
    participant FSOrg as "FSOrganizer"
    participant UnpackSched as "UnpackingScheduler"
    
    Route->>ICFEB: "add_analysis_task(firmware)"
    ICFEB->>Redis: "queue_put('analysis_task', (firmware, task_id))"
    
    Listener->>Redis: "queue_get('analysis_task')"
    Redis-->>Listener: "(firmware, task_id)"
    Listener->>FSOrg: "store_file(firmware)"
    Note over FSOrg: "Binary written to firmware_file_storage_directory"
    Listener->>UnpackSched: "add_task(firmware)"
    Note over UnpackSched: "Unpacking and analysis begins"
```

The firmware binary is stored to disk by the listener before being passed to the unpacking scheduler. This ensures the binary persists even if the processing task fails.

Sources:
- [src/intercom/front_end_binding.py:20-21]()
- [src/intercom/back_end_binding.py:91-101]()
- [src/web_interface/components/io_routes.py]()

### Binary Download and Diff

The request-response pattern is used for retrieving binary data and computing diffs:

```mermaid
sequenceDiagram
    participant Route as "AnalysisRoutes"
    participant ICFEB as "InterComFrontEndBinding"
    participant Redis as "Redis"
    participant Listener as "InterComBackEndFileDiffTask"
    participant BinService as "BinaryService"
    
    Route->>ICFEB: "get_file_diff((uid1, uid2))"
    ICFEB->>ICFEB: "task_id = generate_task_id((uid1, uid2))"
    ICFEB->>Redis: "queue_put('file_diff_task', ((uid1, uid2), task_id))"
    
    par "Listener processes task"
        Listener->>Redis: "queue_get('file_diff_task')"
        Redis-->>Listener: "((uid1, uid2), task_id)"
        Listener->>BinService: "get_binary_and_file_name(uid1)"
        Listener->>BinService: "get_binary_and_file_name(uid2)"
        Listener->>Listener: "difflib.unified_diff(...)"
        Listener->>Redis: "set(task_id, diff_result)"
    end
    
    loop "Poll until timeout"
        ICFEB->>Redis: "get(task_id)"
        Redis-->>ICFEB: "None or diff_result"
    end
    
    ICFEB-->>Route: "diff_result"
```

The frontend polls Redis for the response with a timeout configured via `frontend.communication_timeout`. If the timeout expires, the method returns `None`.

Sources:
- [src/intercom/front_end_binding.py:50-51]()
- [src/intercom/front_end_binding.py:74-91]()
- [src/intercom/back_end_binding.py:169-190]()

### Task Cancellation

The `cancel_task` listener enables cancellation of in-progress analyses:

```mermaid
sequenceDiagram
    participant Route as "AnalysisRoutes"
    participant ICFEB as "InterComFrontEndBinding"
    participant Redis as "Redis"
    participant Listener as "InterComBackEndCancelTask"
    participant Backend as "InterComBackEndBinding"
    participant UnpackSched as "UnpackingScheduler"
    participant AnalysisSched as "AnalysisScheduler"
    
    Route->>ICFEB: "cancel_analysis(root_uid)"
    ICFEB->>Redis: "queue_put('cancel_task', root_uid)"
    
    Listener->>Redis: "queue_get('cancel_task')"
    Redis-->>Listener: "root_uid"
    Listener->>Backend: "_cancel_task(root_uid)"
    Backend->>UnpackSched: "cancel_unpacking(root_uid)"
    Backend->>AnalysisSched: "cancel_analysis(root_uid)"
    Note over UnpackSched,AnalysisSched: "Tasks removed from queues"
```

The cancellation mechanism removes pending tasks from the unpacking and analysis schedulers' internal queues.

Sources:
- [src/intercom/front_end_binding.py:38-39]()
- [src/intercom/back_end_binding.py:85-88]()
- [src/intercom/back_end_binding.py:153-155]()

## Integration with the FACT System

The InterCom Service integrates with the rest of the FACT system through several connections:

### Analysis Services

The Backend Binding maintains references to:
- Analysis Service
- Compare Service  
- Unpacking Service

These services perform the actual firmware analysis, with InterCom handling the communication between them and the frontend.

```python
# Backend binding integration with services
def __init__(
    self,
    analysis_service=None,
    compare_service=None,
    unpacking_service=None,
    unpacking_locks=None,
):
    self.analysis_service = analysis_service
    self.compare_service = compare_service
    self.unpacking_service = unpacking_service
    self.unpacking_locks = unpacking_locks
```

Sources:
- [src/intercom/back_end_binding.py:34-44]()
- [src/scheduler/analysis/scheduler.py:40-165]()

### Scheduler Integration

The Analysis Scheduler interacts extensively with InterCom:

1. The scheduler provides services that InterCom uses to process tasks
2. InterCom allows the scheduler to expose its plugin configuration to the frontend
3. InterCom enables cancellation of scheduled tasks

Sources:
- [src/scheduler/analysis/scheduler.py:127-164]()
- [src/scheduler/analysis/scheduler.py:214-311]()

### Plugin System Communication

InterCom helps expose the analysis plugin system to the frontend:

```python
# Publishing analysis plugins
def start(self):
    publish_available_analysis_plugins(self.analysis_service.get_plugin_dict())
    for listener in self.listeners:
        listener.start()
    logging.info('Intercom online')
```

This allows the frontend to present available plugins to users and manage analysis configurations.

Sources:
- [src/intercom/back_end_binding.py:69-73]()
- [src/intercom/common_redis_binding.py:23-25]()
- [src/test/integration/intercom/test_task_communication.py:101-110]()

## Usage Examples

### Submitting Analysis Tasks from Frontend

```python
from intercom.front_end_binding import InterComFrontEndBinding
from objects.firmware import Firmware

intercom = InterComFrontEndBinding()

# Submit new firmware for analysis
firmware = Firmware(file_path="/path/to/firmware.bin")
firmware.scheduled_analysis = ['crypto_material', 'software_components']
intercom.add_analysis_task(firmware)

# Re-analyze existing firmware
firmware_uid = 'existing_uid'
firmware = Firmware()
firmware.uid = firmware_uid
intercom.add_re_analyze_task(firmware, unpack=True)
```

The `add_analysis_task()` method stores the firmware binary and initiates unpacking. The `add_re_analyze_task()` method regenerates the file path from the UID and restarts analysis.

Sources:
- [src/intercom/front_end_binding.py:20-27]()
- [src/test/integration/intercom/test_task_communication.py:63-73]()

### Retrieving Binary Data and Metadata

```python
from intercom.front_end_binding import InterComFrontEndBinding

intercom = InterComFrontEndBinding()

# Download binary file
binary_data, filename = intercom.get_binary_and_filename(uid)
if binary_data:
    with open(filename, 'wb') as f:
        f.write(binary_data)

# Peek at first 512 bytes
preview = intercom.peek_in_binary(uid, offset=0, length=512)

# Get file diff
diff_text = intercom.get_file_diff((uid1, uid2))
```

These methods use the request-response pattern. If the backend doesn't respond within the configured timeout, they return `None`.

Sources:
- [src/intercom/front_end_binding.py:47-54]()
- [src/test/integration/intercom/test_task_communication.py:115-156]()

### Implementing a New Listener

To add a new task type:

1. **Create a listener class:**

```python
from intercom.common_redis_binding import InterComListener

class InterComBackEndNewTask(InterComListener):
    CONNECTION_TYPE = 'new_task_type'
    
    def __init__(self, processing_function):
        super().__init__(processing_function)
    
    def pre_process(self, task, task_id):
        # Optional: transform task before processing
        return task
```

2. **Add listener to InterComBackEndBinding:**

```python
# In InterComBackEndBinding.__init__
self.listeners.append(
    InterComBackEndNewTask(self.some_service.process_task)
)
```

3. **Add frontend method:**

```python
# In InterComFrontEndBinding
def add_new_task(self, data):
    self._add_to_redis_queue('new_task_type', data)
```

Sources:
- [src/intercom/common_redis_binding.py:28-77]()
- [src/intercom/back_end_binding.py:46-67]()
- [src/test/integration/intercom/test_backend_scheduler.py:25-66]()

## Performance Considerations

The InterCom Service is designed to handle high volumes of tasks with minimal overhead:

1. Each listener runs in a separate process to prevent blocking
2. Redis provides efficient queuing and message passing
3. Binary data is stored and retrieved with minimal serialization overhead
4. Response handling can be asynchronous when needed

However, there are some limitations:

1. Very large binary transfers may require special handling
2. The system relies on proper timeouts to prevent hung processes
3. Redis must be properly configured to handle the expected workload

Sources:
- [src/test/integration/intercom/test_intercom_common.py:31-34]()
- [src/intercom/front_end_binding.py:80-91]()

---

# Page: Data Flow and Pipeline

# Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/check_signatures.py](src/check_signatures.py)
- [src/compare/compare.py](src/compare/compare.py)
- [src/compile_yara_signatures.py](src/compile_yara_signatures.py)
- [src/fact_base.py](src/fact_base.py)
- [src/flask_app_wrapper.py](src/flask_app_wrapper.py)
- [src/helperFunctions/__init__.py](src/helperFunctions/__init__.py)
- [src/helperFunctions/process.py](src/helperFunctions/process.py)
- [src/helperFunctions/program_setup.py](src/helperFunctions/program_setup.py)
- [src/helperFunctions/tag.py](src/helperFunctions/tag.py)
- [src/install.py](src/install.py)
- [src/scheduler/comparison_scheduler.py](src/scheduler/comparison_scheduler.py)
- [src/start_fact.py](src/start_fact.py)
- [src/start_fact_backend.py](src/start_fact_backend.py)
- [src/start_fact_database.py](src/start_fact_database.py)
- [src/start_fact_frontend.py](src/start_fact_frontend.py)
- [src/statistic/analysis_stats.py](src/statistic/analysis_stats.py)
- [src/test/integration/common.py](src/test/integration/common.py)
- [src/test/integration/scheduler/test_cycle_with_tags.py](src/test/integration/scheduler/test_cycle_with_tags.py)
- [src/test/integration/scheduler/test_regression_virtual_file_path.py](src/test/integration/scheduler/test_regression_virtual_file_path.py)
- [src/test/integration/scheduler/test_unpack_analyse_and_compare.py](src/test/integration/scheduler/test_unpack_analyse_and_compare.py)
- [src/test/integration/scheduler/test_unpack_and_analyse.py](src/test/integration/scheduler/test_unpack_and_analyse.py)
- [src/test/integration/scheduler/test_unpack_only.py](src/test/integration/scheduler/test_unpack_only.py)
- [src/test/integration/statistic/test_update.py](src/test/integration/statistic/test_update.py)
- [src/test/integration/statistic/test_work_load.py](src/test/integration/statistic/test_work_load.py)
- [src/test/integration/web_interface/rest/base.py](src/test/integration/web_interface/rest/base.py)
- [src/test/unit/helperFunctions/test_process.py](src/test/unit/helperFunctions/test_process.py)
- [src/test/unit/helperFunctions/test_program_setup.py](src/test/unit/helperFunctions/test_program_setup.py)
- [src/test/unit/helperFunctions/test_tag.py](src/test/unit/helperFunctions/test_tag.py)
- [src/test/unit/scheduler/test_analysis.py](src/test/unit/scheduler/test_analysis.py)
- [src/update_statistic.py](src/update_statistic.py)
- [src/version.py](src/version.py)
- [src/web_interface/templates/about.html](src/web_interface/templates/about.html)
- [src/web_interface/templates/base.html](src/web_interface/templates/base.html)

</details>



This document explains how data flows through the FACT (Firmware Analysis and Comparison Tool) system, from firmware upload through analysis to result presentation. It covers the communication between system components, task processing, and data storage mechanisms. For details about the InterCom service that enables this communication, see [InterCom Service](#3.1).

## Overview of Data Flow Architecture

FACT employs a multi-process architecture where data flows between different components through an inter-process communication (InterCom) system based on Redis. The system processes firmware and files through several stages, with data passing between frontend, backend, and database services.

```mermaid
flowchart TD
    subgraph "Frontend Service"
        WebUI["Web UI"]
        REST["REST API"]
        FrontendBinding["InterCom Frontend Binding"]
    end

    subgraph "Backend Service"
        BackendBinding["InterCom Backend Binding"]
        Unpacking["Unpacking Scheduler"]
        Analysis["Analysis Scheduler"] 
        Comparison["Comparison Service"]
    end

    subgraph "Database Service"
        DB["Database Interface"]
        FS["File Storage"]
    end

    User(("User")) -->|"Upload Firmware"| WebUI
    WebUI -->|"Create Analysis Task"| FrontendBinding
    REST -->|"Create Task"| FrontendBinding
    
    FrontendBinding -->|"Queue Task"| Redis[(("Redis Queues"))]
    Redis -->|"Process Task"| BackendBinding
    
    BackendBinding -->|"Unpack Task"| Unpacking
    BackendBinding -->|"Analysis Task"| Analysis
    BackendBinding -->|"Compare Task"| Comparison
    
    Unpacking -->|"Store Binary"| FS
    Unpacking -->|"Queue for Analysis"| Analysis
    
    Analysis -->|"Store Results"| DB
    Analysis -->|"Read/Write Binary"| FS
    
    Comparison -->|"Store Results"| DB
    Comparison -->|"Read Binary"| FS
    
    DB <-->|"Query Results"| FrontendBinding
    FS <-->|"Read Binary"| FrontendBinding
    
    FrontendBinding -->|"Show Results"| WebUI
    FrontendBinding -->|"API Response"| REST
```

Sources: [src/intercom/front_end_binding.py:1-94](), [src/intercom/back_end_binding.py:1-279](), [src/test/integration/scheduler/test_unpack_analyse_and_compare.py:1-57]()

## InterCom Communication System

The InterCom system handles task distribution and result collection between FACT components through Redis queues and storage. It consists of frontend and backend bindings that facilitate communication.

### Frontend to Backend Communication

```mermaid
sequenceDiagram
    participant WebUI as "Web Interface"
    participant FrontEnd as "InterComFrontEndBinding"
    participant Redis as "Redis"
    participant BackEnd as "InterComBackEndBinding"
    participant Service as "Service (Analysis/Unpacking/Compare)"
    
    WebUI->>FrontEnd: add_analysis_task(fw)
    FrontEnd->>Redis: queue_put("analysis_task", fw)
    Redis-->>BackEnd: get_next_task()
    BackEnd->>Service: add_task(fw)
    
    Note over WebUI,Service: For response-requiring operations (e.g., binary download)
    
    WebUI->>FrontEnd: get_binary_and_filename(uid)
    FrontEnd->>FrontEnd: generate_task_id()
    FrontEnd->>Redis: queue_put("raw_download_task", uid)
    Redis-->>BackEnd: get_next_task()
    BackEnd->>Redis: set(task_id, binary_data)
    FrontEnd->>Redis: get(task_id)
    Redis-->>FrontEnd: binary_data
    FrontEnd-->>WebUI: binary_data
```

Sources: [src/intercom/front_end_binding.py:12-94](), [src/intercom/back_end_binding.py:29-89](), [src/test/integration/intercom/test_task_communication.py:30-104]()

### Task Types and Listeners

The InterCom Backend Binding initializes multiple listeners for different task types. Each listener is responsible for processing a specific type of task.

| Task Type | Description | Processing Class |
|-----------|------------|------------------|
| analysis_task | New firmware analysis | InterComBackEndAnalysisTask |
| re_analyze_task | Re-analyze existing firmware | InterComBackEndReAnalyzeTask |
| update_task | Update analysis of firmware | InterComBackEndUpdateTask |
| single_file_task | Analyze single file | InterComBackEndSingleFileTask |
| compare_task | Compare firmware | InterComBackEndCompareTask |
| raw_download_task | Download binary | InterComBackEndRawDownloadTask |
| file_diff_task | Get file differences | InterComBackEndFileDiffTask |
| tar_repack_task | Repack files as tar | InterComBackEndTarRepackTask |
| binary_search_task | Search in binaries | InterComBackEndBinarySearchTask |
| binary_peek_task | Peek at binary content | InterComBackEndPeekBinaryTask |
| logs_task | Get system logs | InterComBackEndLogsTask |
| cancel_task | Cancel analysis | InterComBackEndCancelTask |
| file_delete_task | Delete file | InterComBackEndDeleteFile |
| check_yara_rules_task | Check YARA rules | InterComBackEndCheckYaraRuleTask |

Sources: [src/intercom/back_end_binding.py:46-67](), [src/test/integration/intercom/test_backend_scheduler.py:10-11]()

## Upload and Initial Processing Flow

When a firmware is uploaded, it flows through the system as follows:

```mermaid
sequenceDiagram
    participant User as "User"
    participant WebUI as "Web Interface"
    participant Frontend as "Frontend Service"
    participant Backend as "Backend Service" 
    participant FSOrganizer as "FSOrganizer"
    participant Storage as "File Storage"
    
    User->>WebUI: Upload Firmware
    WebUI->>Frontend: Create Firmware Object
    Frontend->>Frontend: add_analysis_task(firmware)
    Frontend->>Backend: Queue "analysis_task"
    
    Backend->>FSOrganizer: store_file(firmware)
    FSOrganizer->>Storage: Write Binary to File System
    
    Backend->>Backend: add_unpacking_task(firmware)
    
    Note over Backend: Unpacking scheduler begins processing firmware
    
    Backend->>Backend: Extract Files
    Backend->>Storage: Store Extracted Files
    
    Backend->>Backend: Create FileObjects for extracted files
    Backend->>Backend: Schedule Analysis for extracted files
```

Sources: [src/intercom/back_end_binding.py:91-113](), [src/test/integration/scheduler/test_unpack_only.py:1-23]()

## Analysis Flow

After unpacking, files flow through the analysis system which processes them using various plugins.

```mermaid
flowchart TD
    subgraph "Analysis Scheduler"
        ProcessQueue["Process Queue"]
        TaskScheduler["Task Scheduler"]
        ResultCollector["Result Collector"]
    end
    
    subgraph "Plugin System"
        direction LR
        P1["Plugin 1"]
        P2["Plugin 2"]
        PN["Plugin N"]
    end
    
    FileObject[("File Object")] --> ProcessQueue
    ProcessQueue --> TaskScheduler
    
    TaskScheduler -->|"Schedule Analysis"| TaskChecker{"Needs Analysis?"}
    
    TaskChecker -->|"Yes"| PluginRunner["Plugin Runner"]
    TaskChecker -->|"No (Skip)"| ResultCollector
    
    PluginRunner --> Workers["Plugin Workers"]
    Workers --> P1
    Workers --> P2
    Workers --> PN
    
    P1 --> WorkerResults["Worker Results"]
    P2 --> WorkerResults
    PN --> WorkerResults
    
    WorkerResults --> ResultCollector
    ResultCollector --> DBInterface["Database Interface"]
    
    DBInterface --> Storage[("Database & File Storage")]
    
    ResultCollector -->|"More Analyses?"| ProcessQueue
    ResultCollector -->|"Complete"| Complete[("Analysis Complete")]
```

Sources: [src/scheduler/analysis/scheduler.py:40-645](), [src/scheduler/analysis/plugin.py:27-304](), [src/test/integration/scheduler/test_unpack_and_analyse.py:1-29]()

### Analysis Decision Process

The scheduler uses a series of checks to determine if an analysis should run or be skipped:

```mermaid
flowchart TD
    Start[("File Object")]
    CheckPlugin{"Plugin exists?"}
    CheckForced{"Is forced update?"}
    CheckVersion{"Analysis present, version unchanged?"}
    CheckMimeType{"Analysis is black/whitelisted?"}
    RunAnalysis["Start Analysis"]
    SkipAnalysis["Skip Analysis"]
    
    Start --> CheckPlugin
    CheckPlugin -->|"No"| SkipAnalysis
    CheckPlugin -->|"Yes"| CheckForced
    
    CheckForced -->|"Yes"| RunAnalysis
    CheckForced -->|"No"| CheckVersion
    
    CheckVersion -->|"Yes"| SkipAnalysis
    CheckVersion -->|"No"| CheckMimeType
    
    CheckMimeType -->|"No"| RunAnalysis
    CheckMimeType -->|"Yes"| SkipAnalysis
```

Sources: [src/scheduler/analysis/scheduler.py:350-371](), [src/scheduler/analysis/scheduler.py:392-509]()

## Comparison Flow

The comparison system allows comparing multiple firmware or files:

```mermaid
sequenceDiagram
    participant WebUI as "Web Interface"
    participant Frontend as "Frontend Service"
    participant Backend as "Backend Service"
    participant CompService as "Comparison Service"
    participant DB as "Database" 
    
    WebUI->>Frontend: Select firmwares to compare
    Frontend->>Frontend: normalize_compare_id()
    Frontend->>Backend: add_compare_task(compare_id)
    Backend->>CompService: add_task(compare_id)
    
    CompService->>DB: Get objects to compare
    CompService->>CompService: Run comparison plugins
    CompService->>DB: Store comparison results
    
    Frontend->>DB: Get comparison results
    DB->>Frontend: Return results
    Frontend->>WebUI: Display comparison
```

Sources: [src/test/integration/scheduler/test_unpack_analyse_and_compare.py:22-56](), [src/intercom/back_end_binding.py:147-149]()

## Storage Flows

FACT uses two primary storage systems: a database for metadata and analysis results, and a file system for binary data.

```mermaid
flowchart TD
    subgraph "Database Storage"
        DBInterface["Database Interface"]
        
        subgraph "Collections"
            FileObjects["File Objects"]
            Firmware["Firmware"]
            Analysis["Analysis Results"]
            Comparisons["Comparison Results"]
            Statistics["Statistics"]
        end
    end
    
    subgraph "Binary Storage"
        FSOrganizer["FSOrganizer"]
        BinaryService["Binary Service"]
        FileSystem["File System"]
    end
    
    AnalysisSystem["Analysis System"] -->|"Store Results"| DBInterface
    AnalysisSystem -->|"Read/Write Binary"| BinaryService
    
    DBInterface --> FileObjects
    DBInterface --> Firmware
    DBInterface --> Analysis
    DBInterface --> Comparisons
    DBInterface --> Statistics
    
    BinaryService -->|"Generate Path"| FSOrganizer
    FSOrganizer -->|"Organize Files"| FileSystem
    BinaryService -->|"Read/Write Files"| FileSystem
```

Sources: [src/test/integration/statistic/test_update.py:19-25](), [src/intercom/back_end_binding.py:155-211]()

## Virtual File Path Management

One critical aspect of FACT's data flow is the management of virtual file paths that show the relationship between unpacked files and their parent firmware:

```mermaid
flowchart TD
    Root1["Firmware 1 (Root)"] -->|"/path/to/file"| SharedFile["Shared File"]
    Root2["Firmware 2 (Root)"] -->|"/other/path"| SharedFile
    
    SharedFile -->|"Virtual File Path"| VFPMap["VFP Map: {
        'firmware1_uid': ['/path/to/file'],
        'firmware2_uid': ['/other/path']
    }"]
    
    Root1 -->|"contains"| File1["File 1"]
    Root1 -->|"contains"| File2["File 2"]
    Root2 -->|"contains"| File3["File 3"]
    Root2 -->|"contains"| SharedFile
```

Sources: [src/test/integration/scheduler/test_regression_virtual_file_path.py:32-52](), [src/test/integration/scheduler/test_regression_virtual_file_path.py:55-73]()

## Complete End-to-End Data Flow Example

Here's an end-to-end example of data flowing through the FACT system:

```mermaid
sequenceDiagram
    participant User as "User"
    participant WebUI as "Web Interface"
    participant FrontEnd as "Frontend Service" 
    participant BackEnd as "Backend Service"
    participant Unpacker as "Unpacking Scheduler"
    participant Analyzer as "Analysis Scheduler"
    participant Storage as "Storage (DB & FS)"
    
    User->>WebUI: Upload Firmware
    WebUI->>FrontEnd: Create Firmware Object
    FrontEnd->>BackEnd: add_analysis_task(firmware)
    BackEnd->>Unpacker: add_task(firmware)
    
    Unpacker->>Unpacker: Unpack Firmware
    Unpacker->>Storage: Store Extracted Files
    Unpacker->>Analyzer: Schedule Analysis Tasks
    
    loop For Each File
        Analyzer->>Analyzer: Process Analysis Queue
        Analyzer->>Analyzer: Run Analysis Plugins
        Analyzer->>Storage: Store Analysis Results
    end
    
    User->>WebUI: Request Analysis View
    WebUI->>FrontEnd: Get Analysis Results
    FrontEnd->>Storage: Query Results
    Storage->>FrontEnd: Return Results
    FrontEnd->>WebUI: Display Results to User
    
    User->>WebUI: Request Binary Download
    WebUI->>FrontEnd: get_binary_and_filename(uid)
    FrontEnd->>BackEnd: raw_download_task
    BackEnd->>Storage: Get Binary
    Storage->>BackEnd: Return Binary
    BackEnd->>FrontEnd: Return Binary and Filename
    FrontEnd->>WebUI: Download File
```

Sources: [src/test/integration/scheduler/test_cycle_with_tags.py:15-30](), [src/web_interface/static/js/show_analysis_single_update.js:1-48]()

## Tag Propagation Flow

During analysis, tags are generated for individual files and propagated to parent firmware:

```mermaid
flowchart TD
    Firmware["Firmware Object"]
    Container["Container File"]
    ChildFile["Child File (e.g., Key File)"]
    
    Firmware -->|"contains"| Container
    Container -->|"contains"| ChildFile
    
    ChildFile -->|"analysis generates tag"| Tag["Tag: private_key_inside"]
    Tag -->|"propagated to"| Firmware
```

Sources: [src/test/integration/scheduler/test_cycle_with_tags.py:15-30]()

## Handling Duplicate Files and Processing Optimization

The system optimizes processing by detecting duplicate files across different firmware:

```mermaid
flowchart TD
    Firmware1["Firmware 1"]
    Firmware2["Firmware 2"]
    
    Firmware1 -->|"contains"| DuplicateFile["Duplicate File (Same UID)"]
    Firmware2 -->|"contains"| DuplicateFile
    
    DuplicateFile -->|"First extraction"| Analysis["Analysis Process"]
    DuplicateFile -->|"Second occurrence"| SkipUnpacking["Skip Unpacking"]
    
    Analysis -->|"results stored once"| DB[(Database)]
    SkipUnpacking -->|"reuse analysis results"| DB
    
    DB -->|"associate with both firmwares"| VirtualPaths["Virtual File Paths
    {
      'firmware1_uid': ['/path1'],
      'firmware2_uid': ['/path2']
    }"]
```

Sources: [src/test/integration/scheduler/test_regression_virtual_file_path.py:55-73]()

## Statistics Flow

Analysis results feed into the statistics system for reporting:

```mermaid
flowchart TD
    Analysis["Analysis Results"] -->|"stored in"| DB[(Database)]
    
    subgraph "Statistics Updater"
        FileTypeStats["File Type Stats"]
        MitigationStats["Mitigation Stats"]
        VulnerabilityStats["Vulnerability Stats"]
        ArchitectureStats["Architecture Stats"]
        SoftwareComponents["Software Components"]
    end
    
    DB -->|"query"| FileTypeStats
    DB -->|"query"| MitigationStats
    DB -->|"query"| VulnerabilityStats
    DB -->|"query"| ArchitectureStats
    DB -->|"query"| SoftwareComponents
    
    FileTypeStats --> StatsResults["Statistics Results"]
    MitigationStats --> StatsResults
    VulnerabilityStats --> StatsResults
    ArchitectureStats --> StatsResults
    SoftwareComponents --> StatsResults
    
    StatsResults -->|"displayed in"| WebUI["Web Interface"]
```

Sources: [src/test/integration/statistic/test_update.py:14-332](), [src/test/integration/statistic/test_work_load.py:1-29]()

## Summary

Data flows through the FACT system in a structured pipeline, with clear separation between components:

1. **Frontend Service**: Handles user interactions and initiates tasks
2. **InterCom System**: Enables communication between components through Redis
3. **Backend Service**: Processes firmware through unpacking, analysis, and comparison
4. **Storage System**: Persists results in database and file system
5. **Reporting System**: Presents results through the web interface

This architecture allows for both parallelization of tasks and clear separation of concerns, enabling efficient firmware analysis at scale.

---

# Page: Web Interface

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test/acceptance/test_io_routes.py](src/test/acceptance/test_io_routes.py)
- [src/test/unit/web_interface/test_app_compare.py](src/test/unit/web_interface/test_app_compare.py)
- [src/test/unit/web_interface/test_app_comparison_text_files.py](src/test/unit/web_interface/test_app_comparison_text_files.py)
- [src/web_interface/components/ajax_routes.py](src/web_interface/components/ajax_routes.py)
- [src/web_interface/components/compare_routes.py](src/web_interface/components/compare_routes.py)
- [src/web_interface/components/database_routes.py](src/web_interface/components/database_routes.py)
- [src/web_interface/components/io_routes.py](src/web_interface/components/io_routes.py)
- [src/web_interface/components/miscellaneous_routes.py](src/web_interface/components/miscellaneous_routes.py)
- [src/web_interface/components/statistic_routes.py](src/web_interface/components/statistic_routes.py)

</details>



The Web Interface is the primary user interaction point of the FACT (Firmware Analysis and Comparison Tool) system. It provides a browser-based interface for uploading firmware, viewing analysis results, comparing firmware samples, searching the database, and monitoring system health.

For information about the REST API that provides programmatic access to FACT functionality, see [REST API](#8).

## Architecture Overview

The Web Interface is built using Flask, a Python web framework, with Jinja2 templating for rendering dynamic HTML content. It serves as the bridge between users and FACT's backend services.

```mermaid
graph TD
    User([User]) --- WebUI[Web Interface]
    
    subgraph "Presentation Layer"
        WebUI --- Routes[Route Components]
        Routes --- Templates[Jinja2 Templates]
        Routes --- StaticAssets[Static Assets]
    end
    
    subgraph "Application & Processing Layers"
        Routes --- FrontendService[Frontend Service]
        FrontendService <--> InterCom[InterCom Service]
        InterCom <--> BackendService[Backend Service]
        InterCom <--> DatabaseService[Database Service]
    end
    
    BackendService --- Scheduler[Scheduler]
    Scheduler --- Analysis[Analysis System]
    Scheduler --- Unpacking[Unpacking System]
    Scheduler --- Comparison[Comparison System]
```

Sources: 
- [src/web_interface/components/analysis_routes.py:42-135]()
- [src/web_interface/templates/base.html:1-244]()

## Core Route Components

The Web Interface is organized into several route components, each responsible for handling specific functionality:

```mermaid
classDiagram
    class ComponentBase {
        intercom
        db
        status
    }
    
    ComponentBase <|-- AnalysisRoutes
    ComponentBase <|-- DatabaseRoutes
    ComponentBase <|-- CompareRoutes
    ComponentBase <|-- AjaxRoutes
    ComponentBase <|-- IORoutes
    ComponentBase <|-- MiscellaneousRoutes
    ComponentBase <|-- StatisticRoutes
    
    class AnalysisRoutes {
        show_analysis()
        start_single_file_analysis()
        get_update_analysis()
        post_update_analysis()
        show_elf_dependency_graph()
    }
    
    class DatabaseRoutes {
        browse_database()
        show_basic_search()
        start_advanced_search()
        start_binary_search()
        get_binary_search_results()
        start_quick_search()
        get_graphql()
    }
    
    class CompareRoutes {
        show_compare_result()
        start_compare()
        add_to_compare_basket()
        compare_text_files()
    }
    
    class AjaxRoutes {
        ajax_get_tree_children()
        ajax_get_tree_root()
        ajax_get_binary()
        ajax_get_hex_preview()
        ajax_get_summary()
        get_system_stats()
        get_system_health_update()
        cancel_analysis()
    }
    
    class IORoutes {
        post_upload()
        get_upload()
        download_binary()
        download_tar()
        download_pdf_report()
        show_radare()
    }
    
    class MiscellaneousRoutes {
        show_home()
        show_about()
        post_comment()
        delete_comment()
        delete_firmware()
        find_missing_analyses()
        show_logs()
    }
    
    class StatisticRoutes {
        show_statistics()
        show_system_health()
        show_plugin_page()
    }
```

Sources:
- [src/web_interface/components/analysis_routes.py:42-97]()
- [src/web_interface/components/database_routes.py:48-394]()
- [src/web_interface/components/compare_routes.py:28-206]()
- [src/web_interface/components/ajax_routes.py:27-156]()
- [src/web_interface/components/io_routes.py:24-145]()
- [src/web_interface/components/miscellaneous_routes.py:22-119]()
- [src/web_interface/components/statistic_routes.py:11-77]()

## Base Template and Layout

All pages in the Web Interface extend a common base template that provides consistent navigation, styling, and functionality.

```mermaid
graph TD
    Base["base.html (Common Layout)"] --> Navigation["Navigation Bar"]
    Base --> FlashMessages["Flash Messages"]
    Base --> Content["Content Block"]
    Base --> Footer["Footer"]
    Base --> Feedback["Feedback Modal"]
    
    Navigation --> Home["Home"]
    Navigation --> Database["Database Dropdown"]
    Navigation --> Upload["Upload"]
    Navigation --> Info["Info Dropdown"]
    Navigation --> Feedback["Feedback"]
    Navigation --> Admin["Admin Dropdown"]
    Navigation --> User["User Dropdown (if logged in)"]
    Navigation --> DarkMode["Dark Mode Toggle"]
    Navigation --> QuickSearch["Quick Search"]
    
    Database --> BrowseFirmware["Browse Firmware"]
    Database --> BrowseCompares["Browse Compares"]
    Database --> BasicSearch["Basic Search"]
    Database --> AdvancedSearch["Advanced Search"]
    Database --> GraphQLSearch["GraphQL Search"]
    Database --> BinarySearch["Binary Pattern Search"]
    
    Info --> Statistics["Statistics"]
    Info --> System["System Health"]
    Info --> Plugins["Plugins"]
    Info --> RestAPI["REST API Documentation"]
    
    Admin --> ManageUsers["Manage Users"]
    Admin --> MissingAnalyses["Find Missing Analyses"]
    Admin --> Logs["Logs"]
```

Sources:
- [src/web_interface/templates/base.html:1-244]()
- [src/web_interface/static/css/base.css:1-330]()

## Key User Interfaces

### Analysis View

The Analysis View is the central interface for examining firmware analysis results. It provides a comprehensive view of a firmware or file, including its metadata, analysis results, and file structure.

```mermaid
graph TD
    subgraph "Analysis View Layout"
        Header["Header Section (UID, HID, Tags)"]
        ButtonToolbar["Button Toolbar"]
        FileTree["File Tree Navigation"]
        AnalysisPlugins["Analysis Plugins List"]
        AnalysisResults["Analysis Results Display"]
        Preview["File Preview Section"]
        Comments["Comments Section"]
    end
    
    ButtonToolbar --> DownloadButtons["Download Options"]
    ButtonToolbar --> AnalysisButtons["Analysis Actions"]
    ButtonToolbar --> AdminButtons["Admin Actions"]
    ButtonToolbar --> CompareButtons["Comparison Options"]
    
    DownloadButtons --> RawDownload["Download Raw File"]
    DownloadButtons --> TarDownload["Download as TAR"]
    DownloadButtons --> PDFDownload["Download Report as PDF"]
    
    AnalysisButtons --> RadareView["Radare View"]
    AnalysisButtons --> DependencyGraph["Dependency Graph"]
    AnalysisButtons --> UpdateAnalysis["Update Analysis"]
    AnalysisButtons --> YARASearch["YARA Search"]
    
    AdminButtons --> RedoAnalysis["Redo Analysis"]
    AdminButtons --> DeleteFirmware["Delete Firmware"]
    
    CompareButtons --> AddToComparison["Add to Comparison"]
    CompareButtons --> ViewComparisonList["View Comparison List"]
    
    FileTree --> TreeSearch["Tree Search"]
    FileTree --> FileNodes["File Nodes"]
    
    AnalysisResults --> PluginSelect["Plugin Selection"]
    AnalysisResults --> ResultDisplay["Result Content"]
    AnalysisResults --> IncludedFilesSummary["Included Files Summary"]
    
    Preview --> HexView["Hex View"]
    Preview --> TextView["Text View"]
    Preview --> ImageView["Image View"]
    
    Comments --> AddComment["Add Comment Form"]
    Comments --> CommentList["Comment List"]
```

Sources:
- [src/web_interface/templates/show_analysis.html:1-551]()
- [src/web_interface/components/analysis_routes.py:48-97]()

### Database Browsing and Searching

FACT provides multiple ways to search and browse the firmware database:

| Search Type | Description | Key Features |
|-------------|-------------|--------------|
| Basic Search | Simple search interface for common queries | Search by filename, vendor, device, hash |
| Advanced Search | JSON-based query interface for complex searches | Full MongoDB query syntax |
| Binary Pattern Search | Search for binary patterns using YARA rules | Upload YARA file or enter rules in text area |
| GraphQL Search | Advanced structured querying | Complex queries with relationships |
| Quick Search | Simple search from any page | Search by filename, vendor, device, hash, or tags |

```mermaid
flowchart TD
    User([User]) --> SearchType["Select Search Type"]
    SearchType --> BasicSearch["Basic Search"]
    SearchType --> AdvancedSearch["Advanced Search"]
    SearchType --> BinarySearch["Binary Pattern Search"]
    SearchType --> GraphQLSearch["GraphQL Search"]
    
    BasicSearch --> BasicForm["Enter search criteria"]
    BasicForm --> ExecuteBasic["Execute search"]
    
    AdvancedSearch --> AdvancedForm["Enter JSON query"]
    AdvancedForm --> ExecuteAdvanced["Execute search"]
    
    BinarySearch --> YARAForm["Enter YARA rules"]
    YARAForm --> ExecuteYARA["Execute search"]
    
    GraphQLSearch --> GraphQLForm["Enter GraphQL query"]
    GraphQLForm --> ExecuteGraphQL["Execute search"]
    
    ExecuteBasic --> Results["View Results"]
    ExecuteAdvanced --> Results
    ExecuteYARA --> Results
    ExecuteGraphQL --> Results
    
    Results --> ViewAnalysis["View Analysis"]
```

Sources:
- [src/web_interface/components/database_routes.py:66-127]()
- [src/web_interface/components/database_routes.py:236-250]()
- [src/web_interface/components/database_routes.py:252-265]()
- [src/web_interface/components/database_routes.py:267-394]()

### Firmware Comparison

The comparison feature allows users to compare multiple firmware samples or individual files:

```mermaid
flowchart TD
    Start["Start Comparison"] --> SelectItems["Select items to compare"]
    SelectItems --> AddToBasket["Add to comparison basket"]
    AddToBasket --> ViewBasket["View comparison basket"]
    ViewBasket --> StartComparison["Start comparison"]
    StartComparison --> Processing["Processing comparison"]
    Processing --> ViewResults["View comparison results"]
    
    SelectItems --> TextFileCompare["Select text files for comparison"]
    TextFileCompare --> ViewTextDiff["View text diff"]
```

Sources:
- [src/web_interface/components/compare_routes.py:32-53]()
- [src/web_interface/components/compare_routes.py:76-95]()
- [src/web_interface/components/compare_routes.py:126-168]()

### System Health Monitoring

The System Health page provides real-time monitoring of FACT system components:

```mermaid
graph TD
    SystemHealth["System Health Dashboard"] --> ComponentCards["Component Status Cards"]
    SystemHealth --> PluginStatus["Analysis Plugin Status"]
    SystemHealth --> CurrentAnalyses["Currently Analyzed Firmware"]
    
    ComponentCards --> Frontend["Frontend Status"]
    ComponentCards --> Backend["Backend Status"] 
    ComponentCards --> Database["Database Status"]
    
    Frontend --> FrontendOS["OS Info"]
    Frontend --> FrontendPython["Python Version"]
    Frontend --> FrontendVersion["FACT Version"]
    Frontend --> FrontendCPU["CPU Status"]
    Frontend --> FrontendMemory["Memory Status"]
    Frontend --> FrontendDisk["Disk Status"]
    
    Backend --> BackendQueues["Queue Status"]
    Backend --> BackendCPU["CPU Status"]
    Backend --> BackendMemory["Memory Status"]
    Backend --> BackendDisk["Disk Status"]
    
    PluginStatus --> PluginThreads["Thread Count"]
    PluginStatus --> PluginActive["Active Tasks"]
    PluginStatus --> PluginQueue["Queue Status"]
    PluginStatus --> PluginStats["Runtime Statistics"]
    
    CurrentAnalyses --> AnalysisProgress["Analysis Progress"]
    CurrentAnalyses --> UnpackProgress["Unpacking Progress"]
    CurrentAnalyses --> PluginProgress["Plugin-specific Progress"]
```

Sources:
- [src/web_interface/templates/system_health.html:1-182]()
- [src/web_interface/static/js/system_health.js:1-274]()
- [src/web_interface/components/statistic_routes.py:30-34]()
- [src/web_interface/components/ajax_routes.py:130-156]()

## Authentication and Authorization

The Web Interface supports user authentication and role-based access control. Different routes are protected by the `@roles_accepted` decorator, which verifies that the current user has the required privileges to access the functionality.

Common privilege levels include:
- `view_analysis`: Access to view analysis results
- `submit_analysis`: Ability to submit firmware for analysis
- `compare`: Access to comparison functionality
- `basic_search`: Ability to perform basic searches
- `advanced_search`: Ability to perform advanced searches
- `pattern_search`: Access to binary pattern search
- `delete`: Permission to delete firmware and comments
- `status`: Access to statistics and system health
- `comment`: Ability to add comments
- `download`: Permission to download firmware and files

Sources:
- [src/web_interface/components/analysis_routes.py:48-49]()
- [src/web_interface/components/database_routes.py:66-67]()
- [src/web_interface/components/compare_routes.py:32-33]()

## Data Flow

The Web Interface interacts with the rest of the FACT system through the following data flow:

```mermaid
sequenceDiagram
    participant User
    participant WebUI as Web Interface
    participant Frontend as Frontend Service
    participant InterCom as InterCom Service
    participant Backend as Backend Service
    participant DB as Database Service
    
    User->>WebUI: HTTP Request
    WebUI->>Frontend: Call Frontend method
    Frontend->>InterCom: Send request via InterCom
    InterCom->>Backend: Forward to Backend (if needed)
    InterCom->>DB: Forward to Database (if needed)
    
    alt Analysis Request
        Backend->>Backend: Schedule analysis task
        Backend-->>InterCom: Acknowledge request
    else Database Query
        DB->>DB: Execute query
        DB-->>InterCom: Return results
    end
    
    InterCom-->>Frontend: Return response
    Frontend-->>WebUI: Process response
    WebUI-->>User: Render HTML response
```

Sources:
- [src/web_interface/components/analysis_routes.py:105-119]()
- [src/web_interface/components/io_routes.py:30-38]()
- [src/web_interface/components/ajax_routes.py:94-107]()

## AJAX Functionality

The Web Interface uses AJAX extensively to provide dynamic content updates without requiring full page reloads:

| AJAX Endpoint | Purpose |
|---------------|---------|
| `/ajax_tree/<uid>/<root_uid>` | Get file tree children for navigation |
| `/ajax_root/<uid>/<root_uid>` | Get root node of file tree |
| `/ajax_get_binary/<mime_type>/<uid>` | Get binary content for preview |
| `/ajax_get_hex_preview/<uid>/<offset>/<length>` | Get hex preview of binary |
| `/ajax_get_summary/<uid>/<selected_analysis>` | Get summary of included files |
| `/ajax/stats/system` | Get system statistics |
| `/ajax/system_health` | Get system health update |
| `/ajax/cancel_analysis/<root_uid>` | Cancel an ongoing analysis |

These AJAX endpoints enable a responsive user experience by fetching data asynchronously and updating parts of the page without reloading.

Sources:
- [src/web_interface/components/ajax_routes.py:28-156]()
- [src/web_interface/static/js/system_health.js:1-274]()

## File Tree Navigation

The file tree navigation allows users to explore the contents of a firmware. It displays files and directories in a hierarchical structure and supports:

- Expanding/collapsing directories
- Searching within the file tree
- Clicking to select files for analysis

The file tree is implemented using jsTree with custom styling and is loaded dynamically via AJAX to improve performance with large firmware images.

Sources:
- [src/web_interface/templates/show_analysis.html:240-266]()
- [src/web_interface/components/ajax_routes.py:28-66]()

## User Journey Example

A typical user journey through the Web Interface:

```mermaid
flowchart TD
    Start["User accesses FACT"] --> Home["Home page"]
    Home --> Upload["Upload firmware"]
    Upload --> Wait["Wait for processing"]
    Wait --> Analysis["View analysis results"]
    
    Analysis --> TreeNav["Navigate file tree"]
    TreeNav --> FileAnalysis["View file analysis"]
    
    Analysis --> PluginSelection["Select analysis plugin"]
    PluginSelection --> PluginResults["View plugin results"]
    
    Analysis --> AddComparison["Add to comparison"]
    AddComparison --> SelectMore["Select more firmware"]
    SelectMore --> StartCompare["Start comparison"]
    StartCompare --> CompareResults["View comparison results"]
    
    Analysis --> BinarySearch["Perform binary search"]
    BinarySearch --> SearchResults["View search results"]
```

## Summary

The Web Interface is a comprehensive and user-friendly interface to FACT's capabilities. It provides:

1. A structured way to browse and analyze firmware
2. Multiple methods for searching the firmware database
3. Tools for comparing firmware and files
4. System health monitoring
5. Secure access through authentication and authorization

The interface is built with modern web technologies and follows a modular design that separates concerns between different route components.

Sources:
- [src/web_interface/components/analysis_routes.py:42-251]()
- [src/web_interface/components/database_routes.py:48-426]()
- [src/web_interface/components/compare_routes.py:28-238]()
- [src/web_interface/templates/show_analysis.html:1-551]()
- [src/web_interface/templates/system_health.html:1-182]()

---

# Page: Architecture and Routes

# Architecture and Routes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helperFunctions/web_interface.py](src/helperFunctions/web_interface.py)
- [src/test/acceptance/test_io_routes.py](src/test/acceptance/test_io_routes.py)
- [src/test/unit/helperFunctions/test_web_interface.py](src/test/unit/helperFunctions/test_web_interface.py)
- [src/test/unit/web_interface/test_app_compare.py](src/test/unit/web_interface/test_app_compare.py)
- [src/test/unit/web_interface/test_app_comparison_text_files.py](src/test/unit/web_interface/test_app_comparison_text_files.py)
- [src/test/unit/web_interface/test_app_jinja_filter.py](src/test/unit/web_interface/test_app_jinja_filter.py)
- [src/test/unit/web_interface/test_filter.py](src/test/unit/web_interface/test_filter.py)
- [src/web_interface/components/ajax_routes.py](src/web_interface/components/ajax_routes.py)
- [src/web_interface/components/analysis_routes.py](src/web_interface/components/analysis_routes.py)
- [src/web_interface/components/compare_routes.py](src/web_interface/components/compare_routes.py)
- [src/web_interface/components/database_routes.py](src/web_interface/components/database_routes.py)
- [src/web_interface/components/io_routes.py](src/web_interface/components/io_routes.py)
- [src/web_interface/components/jinja_filter.py](src/web_interface/components/jinja_filter.py)
- [src/web_interface/components/miscellaneous_routes.py](src/web_interface/components/miscellaneous_routes.py)
- [src/web_interface/components/statistic_routes.py](src/web_interface/components/statistic_routes.py)
- [src/web_interface/filter.py](src/web_interface/filter.py)
- [src/web_interface/templates/show_analysis.html](src/web_interface/templates/show_analysis.html)

</details>



## Purpose and Scope

This page documents the architecture of FACT's Flask-based web interface, specifically focusing on the component-based route system. It explains how route handlers are organized into component classes, how routes are registered, and how they interact with the database, backend services, and template system.

For information about specific analysis display templates and plugin views, see [4.2 Analysis Display](#4.2). For database query and search functionality, see [4.3 Database Operations](#4.3). For authentication and authorization mechanisms, see [8.1 Authentication](#8.1) and [8.3 Roles and Privileges](#8.3).

## ComponentBase Pattern

All route handler classes in FACT's web interface inherit from `ComponentBase`, which provides shared infrastructure for route registration, database access, and inter-process communication. This pattern ensures consistent initialization and access to common resources across all route components.

```mermaid
graph TB
    ComponentBase["ComponentBase<br/>(base class)"]
    
    AnalysisRoutes["AnalysisRoutes<br/>show_analysis, update_analysis"]
    DatabaseRoutes["DatabaseRoutes<br/>browse, search, GraphQL"]
    CompareRoutes["CompareRoutes<br/>comparison operations"]
    IORoutes["IORoutes<br/>upload, download"]
    AjaxRoutes["AjaxRoutes<br/>dynamic content loading"]
    MiscRoutes["MiscellaneousRoutes<br/>home, comments, admin"]
    StatRoutes["StatisticRoutes<br/>statistics display"]
    
    ComponentBase --> AnalysisRoutes
    ComponentBase --> DatabaseRoutes
    ComponentBase --> CompareRoutes
    ComponentBase --> IORoutes
    ComponentBase --> AjaxRoutes
    ComponentBase --> MiscRoutes
    ComponentBase --> StatRoutes
    
    subgraph "Shared Resources"
        DB["self.db<br/>(database interfaces)"]
        Intercom["self.intercom<br/>(backend communication)"]
        Status["self.status<br/>(analysis status)"]
    end
    
    ComponentBase -.provides.-> DB
    ComponentBase -.provides.-> Intercom
    ComponentBase -.provides.-> Status
```

**Sources:** [src/web_interface/components/analysis_routes.py:42-47](), [src/web_interface/components/database_routes.py:48-51](), [src/web_interface/components/compare_routes.py:28-30](), [src/web_interface/components/io_routes.py:24]()

### ComponentBase Resources

Each component class inheriting from `ComponentBase` automatically receives access to:

| Resource | Attribute | Purpose |
|----------|-----------|---------|
| Database Interfaces | `self.db` | Access to frontend, backend, comparison, stats, and admin database interfaces |
| Backend Communication | `self.intercom` | Submit tasks, retrieve binaries, get plugin information |
| Analysis Status | `self.status` | Query current analysis progress and system health |
| Template Database | `self.db.template` | Retrieve plugin-specific analysis view templates |

**Sources:** [src/web_interface/components/analysis_routes.py:73](), [src/web_interface/components/ajax_routes.py:134]()

## Route Registration with @AppRoute Decorator

Routes are registered using the `@AppRoute` decorator, which maps URL patterns to handler methods. The decorator syntax is:

```python
@AppRoute('/path/<parameter>', HTTP_METHOD)
```

Where `HTTP_METHOD` is either `GET` or `POST` (imported from `component_base`).

### Route Registration Example

```mermaid
graph LR
    Decorator["@AppRoute('/analysis/&lt;uid&gt;', GET)"]
    Method["show_analysis(self, uid)"]
    Flask["Flask App<br/>route registry"]
    
    Decorator -->|registers| Flask
    Method -->|decorated by| Decorator
    Flask -->|routes request to| Method
```

**Example from AnalysisRoutes:**

```python
@roles_accepted(*PRIVILEGES['view_analysis'])
@AppRoute('/analysis/<uid>', GET)
@AppRoute('/analysis/<uid>/ro/<root_uid>', GET)
@AppRoute('/analysis/<uid>/<selected_analysis>', GET)
@AppRoute('/analysis/<uid>/<selected_analysis>/ro/<root_uid>', GET)
def show_analysis(self, uid, selected_analysis=None, root_uid=None):
```

This pattern allows a single method to handle multiple related URL patterns with varying parameters.

**Sources:** [src/web_interface/components/analysis_routes.py:48-53](), [src/web_interface/components/database_routes.py:67](), [src/web_interface/components/compare_routes.py:33]()

## Route Component Classes

### Overview of Route Components

The web interface is organized into seven main route component classes, each responsible for a specific domain of functionality:

```mermaid
graph TB
    subgraph "Route Components"
        AR["AnalysisRoutes<br/>Analysis display & updates"]
        DR["DatabaseRoutes<br/>Search & browse"]
        CR["CompareRoutes<br/>Firmware comparison"]
        IR["IORoutes<br/>Upload & download"]
        AJAX["AjaxRoutes<br/>Dynamic content"]
        MR["MiscellaneousRoutes<br/>Home, admin, comments"]
        SR["StatisticRoutes<br/>Statistics & health"]
    end
    
    subgraph "Database Layers"
        FrontendDB["FrontEndDbInterface"]
        ComparisonDB["ComparisonDbInterface"]
        StatsDB["StatsDbViewer"]
        AdminDB["AdminDbInterface"]
        EditingDB["EditingDbInterface"]
    end
    
    subgraph "Backend Communication"
        InterCom["InterCom<br/>(Redis-based)"]
    end
    
    AR --> FrontendDB
    AR --> InterCom
    DR --> FrontendDB
    CR --> ComparisonDB
    IR --> FrontendDB
    IR --> InterCom
    AJAX --> FrontendDB
    AJAX --> ComparisonDB
    MR --> EditingDB
    MR --> AdminDB
    SR --> StatsDB
```

**Sources:** [src/web_interface/components/analysis_routes.py:42](), [src/web_interface/components/database_routes.py:48](), [src/web_interface/components/compare_routes.py:28](), [src/web_interface/components/io_routes.py:24](), [src/web_interface/components/ajax_routes.py:27](), [src/web_interface/components/miscellaneous_routes.py:22](), [src/web_interface/components/statistic_routes.py:11]()

### AnalysisRoutes

Handles analysis result display, plugin execution, and analysis updates.

| Route Pattern | Method | Purpose |
|---------------|--------|---------|
| `/analysis/<uid>` | GET | Display analysis results for a file or firmware |
| `/analysis/<uid>/<selected_analysis>` | GET | Display specific plugin analysis results |
| `/analysis/<uid>/ro/<root_uid>` | GET | Display analysis with specific root firmware context |
| `/analysis/<uid>` | POST | Trigger single file analysis |
| `/update-analysis/<uid>` | GET/POST | Update or re-analyze firmware |
| `/admin/re-do_analysis/<uid>` | GET/POST | Delete and re-analyze firmware |
| `/dependency-graph/<uid>/<root_uid>` | GET | Display ELF dependency visualization |

**Key Methods:**

- `show_analysis()`: Main entry point for displaying analysis results. Retrieves file object, loads analysis plugin views, and renders the appropriate template.
- `start_single_file_analysis()`: Submits a task to analyze a single file with selected plugins.
- `get_update_analysis()` / `post_update_analysis()`: Handles firmware re-analysis with updated parameters.

**Sources:** [src/web_interface/components/analysis_routes.py:48-96](), [src/web_interface/components/analysis_routes.py:105-119](), [src/web_interface/components/analysis_routes.py:136-177]()

### DatabaseRoutes

Manages all database query operations including browse, search (basic, advanced, GraphQL, YARA/binary).

| Route Pattern | Method | Purpose |
|---------------|--------|---------|
| `/database/browse` | GET | Browse firmware database with pagination |
| `/database/search` | GET/POST | Basic search form and submission |
| `/database/advanced_search` | GET/POST | Advanced JSON-based query interface |
| `/database/binary_search` | GET/POST | YARA rule-based binary search |
| `/database/binary_search_results` | GET | Display YARA search results |
| `/database/browse_binary_search_history` | GET | View cached binary searches |
| `/database/quick_search` | GET | Quick search from navigation bar |
| `/database/graphql` | GET/POST | GraphQL query interface |
| `/graphql` | GET/POST | GraphQL proxy endpoint |

**Search Flow:**

```mermaid
graph TB
    User["User Input"]
    
    subgraph "Search Types"
        Basic["Basic Search<br/>/database/search"]
        Advanced["Advanced Search<br/>/database/advanced_search"]
        GraphQL["GraphQL Search<br/>/database/graphql"]
        YARA["Binary/YARA Search<br/>/database/binary_search"]
        Quick["Quick Search<br/>/database/quick_search"]
    end
    
    BuildQuery["Build Query Dict"]
    GraphQLQuery["GraphQL Query Conversion"]
    YARAMatch["YARA Matching<br/>(Backend)"]
    
    Browse["browse_database()<br/>/database/browse"]
    
    FrontendDB["FrontEndDbInterface<br/>generic_search()"]
    GraphQLInterface["GraphQlInterface<br/>search_gql()"]
    BinarySearch["Binary Search Service<br/>(InterCom)"]
    
    User --> Basic
    User --> Advanced
    User --> GraphQL
    User --> YARA
    User --> Quick
    
    Basic --> BuildQuery
    Advanced --> BuildQuery
    Quick --> BuildQuery
    
    BuildQuery --> Browse
    
    GraphQL --> GraphQLQuery
    GraphQLQuery --> GraphQLInterface
    GraphQLInterface --> Browse
    
    YARA --> YARAMatch
    YARAMatch --> BinarySearch
    BinarySearch -->|stores in cache| FrontendDB
    BinarySearch --> Browse
    
    Browse --> FrontendDB
    FrontendDB -->|results| Browse
```

**Sources:** [src/web_interface/components/database_routes.py:66-127](), [src/web_interface/components/database_routes.py:235-270](), [src/web_interface/components/database_routes.py:272-332]()

### CompareRoutes

Handles firmware and file comparison operations.

| Route Pattern | Method | Purpose |
|---------------|--------|---------|
| `/compare` | GET | Start comparison of selected firmware |
| `/compare/<compare_id>` | GET | Display comparison results |
| `/database/browse_compare` | GET | Browse all comparisons |
| `/comparison/add/<uid>` | GET | Add firmware to comparison basket |
| `/comparison/remove/<analysis_uid>/<compare_uid>` | GET | Remove firmware from basket |
| `/comparison/remove_all/<analysis_uid>` | GET | Clear comparison basket |
| `/comparison/text_files` | GET | Start text file diff comparison |
| `/comparison/text_files/<uid_1>/<uid_2>` | GET | Display file diff results |

**Comparison Workflow:**

```mermaid
sequenceDiagram
    participant User
    participant CompareRoutes
    participant Session
    participant InterCom
    participant ComparisonDB
    
    User->>CompareRoutes: GET /comparison/add/<uid>
    CompareRoutes->>Session: Store UID in comparison basket
    CompareRoutes-->>User: Redirect to analysis page
    
    Note over User: User adds more files...
    
    User->>CompareRoutes: GET /compare
    CompareRoutes->>Session: Retrieve comparison UIDs
    CompareRoutes->>ComparisonDB: Check if comparison exists
    alt Comparison exists
        CompareRoutes-->>User: Redirect to results
    else New comparison
        CompareRoutes->>InterCom: Submit comparison task
        CompareRoutes-->>User: Show wait page
    end
    
    Note over InterCom: Backend processes comparison
    
    User->>CompareRoutes: GET /compare/<compare_id>
    CompareRoutes->>ComparisonDB: Fetch comparison result
    CompareRoutes-->>User: Render comparison view
```

**Sources:** [src/web_interface/components/compare_routes.py:32-53](), [src/web_interface/components/compare_routes.py:76-95](), [src/web_interface/components/compare_routes.py:126-167]()

### IORoutes

Manages file upload and various download formats.

| Route Pattern | Method | Purpose |
|---------------|--------|---------|
| `/upload` | GET | Display upload form |
| `/upload` | POST | Submit firmware for analysis |
| `/download/<uid>` | GET | Download binary file |
| `/tar-download/<uid>` | GET | Download repacked TAR archive |
| `/pdf-download/<uid>` | GET | Generate and download PDF report |
| `/ida-download/<compare_id>` | GET | Download IDA comparison database |
| `/radare-view/<uid>` | GET | Open file in Radare2 web interface |

**Upload Process:**

```mermaid
graph LR
    Form["Upload Form<br/>GET /upload"]
    Submit["POST /upload"]
    CreateTask["create_analysis_task()"]
    ConvertFW["convert_analysis_task_to_fw_obj()"]
    InterCom["InterCom<br/>add_analysis_task()"]
    Success["Upload Successful Page"]
    
    Form -->|User fills form| Submit
    Submit --> CreateTask
    CreateTask --> ConvertFW
    ConvertFW --> InterCom
    InterCom -->|Task queued| Success
```

**Sources:** [src/web_interface/components/io_routes.py:27-58](), [src/web_interface/components/io_routes.py:62-90](), [src/web_interface/components/io_routes.py:126-145]()

### AjaxRoutes

Provides AJAX endpoints for dynamic content loading without page refresh.

| Route Pattern | Method | Purpose |
|---------------|--------|---------|
| `/ajax_tree/<uid>/<root_uid>` | GET | Load file tree children nodes |
| `/ajax_root/<uid>/<root_uid>` | GET | Load file tree root node |
| `/ajax_get_binary/<mime_type>/<uid>` | GET | Preview text or image file |
| `/ajax_get_hex_preview/<uid>/<offset>/<length>` | GET | Load hex dump at specific offset |
| `/ajax_get_summary/<uid>/<selected_analysis>` | GET | Load analysis summary for included files |
| `/compare/ajax_tree/<compare_id>/<root_uid>/<uid>` | GET | Load tree with comparison filtering |
| `/compare/ajax_common_files/<compare_id>/<feature_id>` | GET | Load common files in comparison |
| `/ajax/stats/system` | GET | Get current system statistics |
| `/ajax/system_health` | GET | Get system health status |
| `/ajax/cancel_analysis/<root_uid>` | GET | Cancel running analysis |

**AJAX Architecture:**

```mermaid
graph TB
    subgraph "Client Side"
        JS["JavaScript<br/>(file_tree.js, show_analysis_summary.js)"]
        DOM["DOM Elements<br/>(jstree, summary divs)"]
    end
    
    subgraph "Server Side - AjaxRoutes"
        TreeChildren["ajax_get_tree_children()"]
        Binary["ajax_get_binary()"]
        HexPreview["ajax_get_hex_preview()"]
        Summary["ajax_get_summary()"]
        SystemStats["get_system_stats()"]
    end
    
    subgraph "Data Sources"
        FrontendDB["FrontendDbInterface"]
        InterCom["InterCom"]
        StatsViewer["StatsDbViewer"]
    end
    
    JS -->|AJAX request| TreeChildren
    JS -->|AJAX request| Binary
    JS -->|AJAX request| HexPreview
    JS -->|AJAX request| Summary
    JS -->|AJAX request| SystemStats
    
    TreeChildren --> FrontendDB
    Binary --> InterCom
    HexPreview --> InterCom
    Summary --> FrontendDB
    SystemStats --> StatsViewer
    
    TreeChildren -->|JSON response| DOM
    Binary -->|HTML response| DOM
    HexPreview -->|HTML response| DOM
    Summary -->|HTML response| DOM
    SystemStats -->|JSON response| DOM
```

**Sources:** [src/web_interface/components/ajax_routes.py:28-66](), [src/web_interface/components/ajax_routes.py:94-128](), [src/web_interface/components/ajax_routes.py:131-156]()

### MiscellaneousRoutes

Handles miscellaneous functionality including home page, comments, admin operations, and logs.

| Route Pattern | Method | Purpose |
|---------------|--------|---------|
| `/` | GET | Display home page with latest firmware |
| `/about` | GET | Show about page |
| `/comment/<uid>` | POST | Add comment to analysis |
| `/admin/delete_comment/<uid>/<timestamp>` | GET | Delete comment |
| `/admin/delete/<uid>` | GET | Delete firmware and all associated data |
| `/admin/missing_analyses` | GET | Find files with missing or failed analyses |
| `/admin/logs` | GET | View backend and frontend logs |
| `/favicon.ico` | GET | Serve favicon |

**Sources:** [src/web_interface/components/miscellaneous_routes.py:28-46](), [src/web_interface/components/miscellaneous_routes.py:52-75](), [src/web_interface/components/miscellaneous_routes.py:108-119]()

### StatisticRoutes

Displays system-wide statistics and plugin information.

| Route Pattern | Method | Purpose |
|---------------|--------|---------|
| `/statistic` | GET | Display statistics dashboard |
| `/system_health` | GET | Show system health and analysis status |
| `/plugins` | GET | List available analysis plugins |

**Sources:** [src/web_interface/components/statistic_routes.py:13-27](), [src/web_interface/components/statistic_routes.py:30-41]()

## Security Integration

All route methods are protected by role-based access control using the `@roles_accepted` decorator. This decorator is always placed above the `@AppRoute` decorator.

### Security Decorator Usage

```python
@roles_accepted(*PRIVILEGES['privilege_name'])
@AppRoute('/path', HTTP_METHOD)
def handler_method(self, ...):
    # Route logic
```

The `PRIVILEGES` dictionary maps logical privilege names to lists of roles that have that privilege:

| Privilege | Common Roles | Usage |
|-----------|--------------|-------|
| `view_analysis` | All authenticated users | View analysis results |
| `submit_analysis` | analyst, senior_analyst | Upload firmware, trigger analysis |
| `download` | analyst, senior_analyst | Download files and reports |
| `compare` | analyst, senior_analyst | Compare firmware |
| `delete` | superuser | Delete firmware, comments |
| `advanced_search` | analyst, senior_analyst | GraphQL and advanced queries |
| `pattern_search` | analyst, senior_analyst | YARA binary search |
| `status` | All authenticated users | View statistics and health |
| `manage_users` | superuser | User administration |

**Example from AnalysisRoutes:**

```python
@roles_accepted(*PRIVILEGES['view_analysis'])
@AppRoute('/analysis/<uid>', GET)
def show_analysis(self, uid, ...):
```

**Example from DatabaseRoutes:**

```python
@roles_accepted(*PRIVILEGES['pattern_search'])
@AppRoute('/database/binary_search', GET, POST)
def start_binary_search(self):
```

**Sources:** [src/web_interface/components/analysis_routes.py:48](), [src/web_interface/components/database_routes.py:66](), [src/web_interface/components/database_routes.py:272](), [src/web_interface/components/io_routes.py:27]()

## Request Processing Flow

### Typical Request Lifecycle

```mermaid
graph TB
    Request["HTTP Request"]
    
    subgraph "Flask Application Layer"
        FlaskSecurity["Flask-Security<br/>Authentication Check"]
        RoleDecorator["@roles_accepted<br/>Authorization Check"]
        RouteHandler["Route Handler Method"]
    end
    
    subgraph "Data Access"
        SharedSession["get_shared_session()<br/>(context manager)"]
        DBInterface["Database Interface<br/>(Frontend/Comparison/Stats)"]
        InterCom["InterCom<br/>(Backend Communication)"]
    end
    
    subgraph "Response Generation"
        Template["Jinja2 Template"]
        JinjaFilters["60+ Jinja Filters<br/>(FilterClass)"]
        Response["HTTP Response"]
    end
    
    Request --> FlaskSecurity
    FlaskSecurity -->|authenticated| RoleDecorator
    FlaskSecurity -->|not authenticated| LoginRedirect["Redirect to Login"]
    RoleDecorator -->|authorized| RouteHandler
    RoleDecorator -->|not authorized| Forbidden["403 Forbidden"]
    
    RouteHandler --> SharedSession
    SharedSession --> DBInterface
    RouteHandler --> InterCom
    
    DBInterface -->|data| RouteHandler
    InterCom -->|results| RouteHandler
    
    RouteHandler -->|render_template| Template
    Template --> JinjaFilters
    JinjaFilters --> Response
```

**Sources:** [src/web_interface/components/analysis_routes.py:48-96](), [src/helperFunctions/database.py]() (for get_shared_session), [src/web_interface/components/jinja_filter.py:25-35]()

### Detailed Example: Analysis Display Request

```mermaid
sequenceDiagram
    participant Client
    participant Flask
    participant AnalysisRoutes
    participant FrontendDB
    participant InterCom
    participant Template
    
    Client->>Flask: GET /analysis/abc123.../file_type
    Flask->>Flask: Check authentication
    Flask->>AnalysisRoutes: @roles_accepted('view_analysis')
    AnalysisRoutes->>AnalysisRoutes: show_analysis(uid, selected_analysis)
    
    AnalysisRoutes->>FrontendDB: get_shared_session(self.db.frontend)
    AnalysisRoutes->>FrontendDB: get_object(uid)
    FrontendDB-->>AnalysisRoutes: FileObject with processed_analysis
    
    AnalysisRoutes->>FrontendDB: get_file_tree_path(uid, root_uid)
    FrontendDB-->>AnalysisRoutes: Virtual file paths
    
    AnalysisRoutes->>InterCom: get_available_analysis_plugins()
    InterCom-->>AnalysisRoutes: Plugin metadata dict
    
    AnalysisRoutes->>AnalysisRoutes: _get_correct_template(selected_analysis)
    AnalysisRoutes->>Template: render_template_string(template, **context)
    Template->>Template: Apply Jinja filters (replace_uid_with_hid, etc.)
    Template-->>AnalysisRoutes: Rendered HTML
    
    AnalysisRoutes-->>Client: HTTP 200 with HTML content
```

**Sources:** [src/web_interface/components/analysis_routes.py:53-96](), [src/web_interface/components/analysis_routes.py:98-103]()

## Template and Filter Integration

Route handlers typically return rendered Jinja2 templates. These templates have access to 60+ custom filters provided by the `FilterClass`.

### Common Template Rendering Pattern

```python
# In route handler
return render_template(
    'template_name.html',
    firmware=file_obj,
    analysis_result=analysis_data,
    root_uid=root_uid,
    # ... other context variables
)
```

### Frequently Used Jinja Filters in Routes

| Filter | Purpose | Example Usage |
|--------|---------|---------------|
| `replace_uid_with_hid` | Convert UIDs to human-readable identifiers | `{{ firmware.uid \| replace_uid_with_hid(root_uid=root_uid) }}` |
| `nice_uid_list` | Render list of UIDs as expandable HTML | `{{ file_list \| nice_uid_list(root_uid) }}` |
| `data_to_chart` | Convert data to Chart.js format | `{{ stats_data \| data_to_chart }}` |
| `render_analysis_tags` | Display analysis result tags | `{{ firmware.analysis_tags \| render_analysis_tags(uid, root_uid) }}` |
| `nice_number` | Format numbers with thousand separators | `{{ file_count \| nice_number }}` |
| `number_format` | Human-readable byte sizes | `{{ size \| number_format }}` |

**Sources:** [src/web_interface/components/jinja_filter.py:147-225](), [src/web_interface/filter.py:40-692](), [src/web_interface/templates/show_analysis.html:70-78]()

## Database Interface Access Patterns

Route handlers access database interfaces through `self.db`, which provides different interfaces for different purposes:

### Database Interface Hierarchy

```mermaid
graph TB
    ComponentBase["ComponentBase<br/>self.db"]
    
    Frontend["self.db.frontend<br/>FrontEndDbInterface"]
    Comparison["self.db.comparison<br/>ComparisonDbInterface"]
    StatsViewer["self.db.stats_viewer<br/>StatsDbViewer"]
    Admin["self.db.admin<br/>AdminDbInterface"]
    Editing["self.db.editing<br/>EditingDbInterface"]
    Template["self.db.template<br/>TemplateDbInterface"]
    StatsUpdater["self.db.stats_updater<br/>StatsUpdateDbInterface"]
    
    ComponentBase --> Frontend
    ComponentBase --> Comparison
    ComponentBase --> StatsViewer
    ComponentBase --> Admin
    ComponentBase --> Editing
    ComponentBase --> Template
    ComponentBase --> StatsUpdater
    
    subgraph "Common Operations"
        FrontendOps["get_object()<br/>generic_search()<br/>get_file_tree_path()<br/>exists()"]
        ComparisonOps["get_comparison_result()<br/>objects_exist()<br/>comparison_exists()"]
        StatsOps["get_statistic()<br/>get_stats_list()"]
    end
    
    Frontend -.-> FrontendOps
    Comparison -.-> ComparisonOps
    StatsViewer -.-> StatsOps
```

### Shared Session Pattern

Most database operations use the `get_shared_session()` context manager for efficient connection pooling:

```python
with get_shared_session(self.db.frontend) as frontend_db:
    file_obj = frontend_db.get_object(uid)
    tree_paths = frontend_db.get_file_tree_path(uid, root_uid)
```

This pattern ensures:
- Connections are properly closed after use
- Transactions are managed correctly
- Database sessions are reused efficiently

**Sources:** [src/web_interface/components/analysis_routes.py:56-72](), [src/web_interface/components/database_routes.py:91-106](), [src/web_interface/components/compare_routes.py:36-39]()

## InterCom Communication

Route handlers communicate with the backend via the `InterCom` system (accessible as `self.intercom`). This provides methods for:

### InterCom Methods Used in Routes

| Method | Purpose | Route Example |
|--------|---------|---------------|
| `get_available_analysis_plugins()` | Get plugin metadata | AnalysisRoutes, IORoutes |
| `add_analysis_task()` | Submit new firmware for analysis | IORoutes.post_upload() |
| `add_single_file_task()` | Analyze single file | AnalysisRoutes.start_single_file_analysis() |
| `add_re_analyze_task()` | Re-analyze existing firmware | AnalysisRoutes.post_update_analysis() |
| `add_compare_task()` | Start comparison | CompareRoutes.start_compare() |
| `get_binary_and_filename()` | Retrieve file binary | IORoutes, AjaxRoutes |
| `get_repacked_binary_and_file_name()` | Get TAR archive | IORoutes.download_tar() |
| `add_binary_search_request()` | Submit YARA search | DatabaseRoutes.start_binary_search() |
| `get_binary_search_result()` | Get YARA results | DatabaseRoutes.get_binary_search_results() |
| `get_file_diff()` | Get text file diff | CompareRoutes.compare_text_files() |
| `peek_in_binary()` | Get binary chunk | AjaxRoutes.ajax_get_hex_preview() |
| `get_backend_logs()` | Retrieve logs | MiscellaneousRoutes.show_logs() |
| `cancel_analysis()` | Cancel analysis | AjaxRoutes.cancel_analysis() |

**Example Usage:**

```python
# Submit analysis task
fw = convert_analysis_task_to_fw_obj(analysis_task)
self.intercom.add_analysis_task(fw)

# Get available plugins
plugin_dict = self.intercom.get_available_analysis_plugins()

# Retrieve binary
binary, filename = self.intercom.get_binary_and_filename(uid)
```

**Sources:** [src/web_interface/components/io_routes.py:36-38](), [src/web_interface/components/analysis_routes.py:73](), [src/web_interface/components/analysis_routes.py:118](), [src/web_interface/components/compare_routes.py:94](), [src/web_interface/components/database_routes.py:281-283]()

## Route Parameter Patterns

### Common URL Parameter Types

Routes use several common parameter patterns:

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `<uid>` | str | File or firmware UID (SHA256_size format) | `abc123...def_1234` |
| `<root_uid>` | str | Root firmware UID for context | `/ro/abc123...def_1234` |
| `<selected_analysis>` | str | Plugin name to display | `/file_type`, `/crypto_material` |
| `<compare_id>` | str | Comparison ID (semicolon-separated UIDs) | `uid1;uid2;uid3` |
| `<offset>` | int | Byte offset for hex preview | `0`, `1024` |
| `<length>` | int | Number of bytes to retrieve | `4096` |

### Optional Parameters with Multiple Routes

Many handlers support optional parameters through multiple `@AppRoute` decorators:

```python
@AppRoute('/analysis/<uid>', GET)
@AppRoute('/analysis/<uid>/ro/<root_uid>', GET)
@AppRoute('/analysis/<uid>/<selected_analysis>', GET)
@AppRoute('/analysis/<uid>/<selected_analysis>/ro/<root_uid>', GET)
def show_analysis(self, uid, selected_analysis=None, root_uid=None):
```

This pattern allows:
- `/analysis/abc123...` - Basic analysis view
- `/analysis/abc123.../ro/def456...` - Analysis with root context
- `/analysis/abc123.../file_type` - Specific plugin view
- `/analysis/abc123.../file_type/ro/def456...` - Plugin view with context

**Sources:** [src/web_interface/components/analysis_routes.py:48-53](), [src/web_interface/components/compare_routes.py:127-133](), [src/web_interface/components/ajax_routes.py:28-30]()

## Error Handling Patterns

Routes implement several error handling strategies:

### Database Object Not Found

```python
file_obj = frontend_db.get_object(uid)
if not file_obj:
    return render_template('uid_not_found.html', uid=uid)
```

### Binary Retrieval Timeout

```python
result = self.intercom.get_binary_and_filename(uid)
if result is None:
    return render_template('error.html', message='timeout')
```

### Query Conversion Errors

```python
try:
    firmware_list = self._search_database(query, ...)
except QueryConversionException as exception:
    error_message = exception.get_message()
    return render_template('error.html', message=error_message)
```

### Authentication Errors

When a user lacks required privileges, the `@roles_accepted` decorator automatically returns a 403 Forbidden response or redirects to login.

**Sources:** [src/web_interface/components/analysis_routes.py:59-60](), [src/web_interface/components/io_routes.py:73-80](), [src/web_interface/components/database_routes.py:100-102]()

## Summary

The web interface architecture provides:

1. **Modular Organization**: Seven route component classes, each with clear responsibilities
2. **Consistent Pattern**: All components inherit from `ComponentBase`, providing shared infrastructure
3. **Declarative Routing**: `@AppRoute` decorator for clean route registration
4. **Security by Default**: `@roles_accepted` decorator for role-based access control
5. **Efficient Database Access**: Shared session pattern with connection pooling
6. **Backend Communication**: `InterCom` interface for task submission and data retrieval
7. **Template Integration**: Rich Jinja2 filter library for data transformation
8. **Multiple HTTP Methods**: Support for GET and POST with proper routing

This architecture enables maintainable, secure, and scalable web interface development while keeping route handlers focused on business logic rather than infrastructure concerns.

---

# Page: Analysis Display

# Analysis Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helperFunctions/web_interface.py](src/helperFunctions/web_interface.py)
- [src/test/common_helper.py](src/test/common_helper.py)
- [src/test/unit/helperFunctions/test_web_interface.py](src/test/unit/helperFunctions/test_web_interface.py)
- [src/test/unit/web_interface/test_app_jinja_filter.py](src/test/unit/web_interface/test_app_jinja_filter.py)
- [src/test/unit/web_interface/test_app_show_analysis.py](src/test/unit/web_interface/test_app_show_analysis.py)
- [src/test/unit/web_interface/test_dependency_graph.py](src/test/unit/web_interface/test_dependency_graph.py)
- [src/test/unit/web_interface/test_filter.py](src/test/unit/web_interface/test_filter.py)
- [src/web_interface/components/analysis_routes.py](src/web_interface/components/analysis_routes.py)
- [src/web_interface/components/dependency_graph.py](src/web_interface/components/dependency_graph.py)
- [src/web_interface/components/jinja_filter.py](src/web_interface/components/jinja_filter.py)
- [src/web_interface/filter.py](src/web_interface/filter.py)
- [src/web_interface/templates/dependency_graph.html](src/web_interface/templates/dependency_graph.html)
- [src/web_interface/templates/show_analysis.html](src/web_interface/templates/show_analysis.html)

</details>



## Purpose and Scope

This page documents the analysis display system in FACT's web interface, which renders firmware and file object analysis results. The system handles displaying analysis metadata, processed results from individual plugins, file tree navigation, and interactive preview functionality. For information about route architecture and component patterns, see [Architecture and Routes](#4.1). For details on data transformation and formatting, see [Jinja Filters and Data Transformation](#4.5).

---

## Route Handler and Template Selection

The `AnalysisRoutes` component handles requests to display analysis results. The `show_analysis` method supports multiple URL patterns with optional parameters for selected analysis plugin and root UID.

**URL Patterns:**
- `/analysis/<uid>` - Display object with no specific plugin selected
- `/analysis/<uid>/<selected_analysis>` - Display specific plugin results
- `/analysis/<uid>/ro/<root_uid>` - Display with context of root firmware
- `/analysis/<uid>/<selected_analysis>/ro/<root_uid>` - Both plugin and root context

The handler retrieves the requested object, validates the selected analysis plugin, and determines the appropriate template to render based on analysis status.

```mermaid
graph TD
    Request["HTTP Request<br/>/analysis/{uid}/{selected_analysis}"]
    Handler["AnalysisRoutes.show_analysis()<br/>src/web_interface/components/analysis_routes.py:53"]
    GetObject["FrontEndDbInterface.get_object()<br/>Retrieve FileObject or Firmware"]
    ValidateAnalysis["Validate selected_analysis<br/>exists in processed_analysis"]
    
    CheckFirmware{"Is Firmware?"}
    GetVersions["get_other_versions_of_firmware()<br/>Find alternative versions"]
    GetFilePaths["get_file_tree_path()<br/>Build virtual file paths"]
    
    GetTemplate["_get_correct_template()<br/>Select appropriate template"]
    CheckFailed{"Analysis failed?"}
    CheckSelected{"Plugin selected?"}
    
    FailTemplate["analysis_plugins/fail.html"]
    PluginTemplate["_get_analysis_view()<br/>Plugin-specific or generic"]
    BaseTemplate["show_analysis.html"]
    
    RenderTemplate["render_template_string()<br/>with context data"]
    Response["HTML Response"]
    
    Request --> Handler
    Handler --> GetObject
    GetObject --> ValidateAnalysis
    ValidateAnalysis --> CheckFirmware
    
    CheckFirmware -->|Yes| GetVersions
    CheckFirmware -->|No| GetFilePaths
    GetVersions --> GetFilePaths
    
    GetFilePaths --> GetTemplate
    GetTemplate --> CheckFailed
    CheckFailed -->|Yes| FailTemplate
    CheckFailed -->|No| CheckSelected
    CheckSelected -->|Yes| PluginTemplate
    CheckSelected -->|No| BaseTemplate
    
    FailTemplate --> RenderTemplate
    PluginTemplate --> RenderTemplate
    BaseTemplate --> RenderTemplate
    RenderTemplate --> Response
```

**Sources:** [src/web_interface/components/analysis_routes.py:48-96]()

### Template Selection Logic

The `_get_correct_template` method implements a three-tier template selection strategy:

| Condition | Template | Purpose |
|-----------|----------|---------|
| Analysis failed | `analysis_plugins/fail.html` | Display error information |
| Plugin selected | Plugin-specific or `generic.html` | Render plugin results |
| No plugin selected | `show_analysis.html` | Display overview page |

Plugin-specific templates are retrieved from the database via `TemplateDbInterface.get_view()`. If no custom template exists, the generic template is used. The unpacker plugin uses a dedicated template stored at [src/web_interface/templates/analysis_plugins/unpacker.html]().

**Sources:** [src/web_interface/components/analysis_routes.py:98-103](), [src/web_interface/components/analysis_routes.py:128-134]()

---

## Main Template Structure

The `show_analysis.html` template provides the base layout for displaying analysis results. It includes multiple sub-templates and JavaScript modules to create an interactive interface.

```mermaid
graph TB
    Base["show_analysis.html<br/>Main template"]
    
    Head["Head Section"]
    JsTree["jstree library<br/>File tree rendering"]
    Highlight["highlight.js<br/>Code syntax highlighting"]
    Scripts["JavaScript modules<br/>file_tree.js, show_analysis_single_update.js"]
    
    Body["Body Section"]
    Buttons["button_groups.j2<br/>Action buttons"]
    Header["Header<br/>HID, tags, UID display"]
    GeneralInfo["general_info_table.j2<br/>Metadata table"]
    Comparison["comparison.j2<br/>Comparison basket"]
    FileTree["file_tree.j2<br/>Hierarchical file view"]
    SelectAnalysis["select_analysis.j2<br/>Plugin selector"]
    AnalysisBlock["analysis_result block<br/>Plugin-specific content"]
    Summary["Summary section<br/>Aggregated results"]
    Preview["preview.j2<br/>Binary/text preview"]
    Comments["comments.j2<br/>User comments"]
    
    Base --> Head
    Base --> Body
    
    Head --> JsTree
    Head --> Highlight
    Head --> Scripts
    
    Body --> Buttons
    Body --> Header
    Body --> GeneralInfo
    Body --> Comparison
    Body --> FileTree
    Body --> SelectAnalysis
    Body --> AnalysisBlock
    Body --> Summary
    Body --> Preview
    Body --> Comments
```

**Sources:** [src/web_interface/templates/show_analysis.html:1-169]()

### Header Section

The header displays the object's human-readable identifier (HID), analysis tags, firmware tags, and UID. The HID is generated using the `replace_uid_with_hid` filter, which converts UIDs to descriptive names. Tags are rendered using the `render_analysis_tags` and `render_fw_tags` filters.

```html
<h3>
    {{ firmware.uid | replace_uid_with_hid(root_uid=root_uid) | safe }}
    {% if firmware.analysis_tags or firmware.tags %}
        {{ firmware.analysis_tags | render_analysis_tags(uid, root_uid) | safe }}
        {{ firmware.tags | render_fw_tags | safe }}
    {% endif %}
    <span style="font-size: 15px"><strong>UID:</strong> {{ uid | safe }}</span>
</h3>
```

If not all included files have been analyzed, a warning alert is displayed using the `all_analyzed_flag` context variable.

**Sources:** [src/web_interface/templates/show_analysis.html:68-86]()

### General Information Table

The `general_info_table.j2` sub-template displays object metadata in a structured table format. For firmware objects, this includes vendor, device name, version, release date, and file system flag. For file objects, it shows size, MIME type, and virtual file paths.

**Sources:** [src/web_interface/templates/show_analysis.html:91]()

---

## Dynamic Content Loading

The analysis display includes three main dynamic content components that load data asynchronously to improve page load performance.

```mermaid
graph LR
    Page["show_analysis.html"]
    
    FileTreeButton["File Tree<br/>Load on expand"]
    SummaryButton["Summary Button<br/>Load on click"]
    PreviewSection["Preview Section<br/>Load on tab select"]
    
    FileTreeJS["file_tree.js<br/>AJAX requests"]
    SummaryJS["show_analysis_summary.js<br/>load_summary()"]
    PreviewJS["preview.j2 template<br/>loadPreview()"]
    
    AjaxRoutes["AjaxRoutes component"]
    
    GetFileTree["GET /ajax_tree/{uid}/{root_uid}"]
    GetSummary["GET /ajax_get_summary/{uid}/{selected_analysis}"]
    GetPreview["GET /ajax_get_binary/<uid>/<offset>"]
    
    Page --> FileTreeButton
    Page --> SummaryButton
    Page --> PreviewSection
    
    FileTreeButton --> FileTreeJS
    SummaryButton --> SummaryJS
    PreviewSection --> PreviewJS
    
    FileTreeJS --> GetFileTree
    SummaryJS --> GetSummary
    PreviewJS --> GetPreview
    
    GetFileTree --> AjaxRoutes
    GetSummary --> AjaxRoutes
    GetPreview --> AjaxRoutes
```

**Sources:** [src/web_interface/templates/show_analysis.html:21-22](), [src/web_interface/templates/show_analysis.html:129](), [src/web_interface/templates/show_analysis.html:137]()

### File Tree Component

The file tree displays the hierarchical structure of files within firmware using the jsTree library. The tree is populated dynamically through AJAX requests handled by `file_tree.js`. Each node represents a file or directory, with expandable folders triggering additional requests to load child nodes.

The file tree section includes:
- jsTree JavaScript library for rendering
- Custom CSS styling with the proton theme
- AJAX endpoint `/ajax_tree/{uid}/{root_uid}` for node data
- Collapse/expand functionality for large file systems

**Sources:** [src/web_interface/templates/show_analysis.html:7-9](), [src/web_interface/templates/show_analysis.html:21](), [src/web_interface/templates/show_analysis/file_tree.j2]()

### Summary Aggregation

The summary section aggregates analysis results from all included files. When the "Load Summary for Included Files" button is clicked, the `load_summary()` JavaScript function retrieves aggregated data for the selected analysis plugin.

The summary is loaded via `/ajax_get_summary/{uid}/{selected_analysis}` and rendered in a collapsible section. A loading animation is displayed during data retrieval using the `loadLoadingAnimation()` utility function.

**URL Parameters:**
- `load_summary=true` - Automatically load summary on page load
- `focus=true` - Scroll to summary section after loading

**Sources:** [src/web_interface/templates/show_analysis.html:115-131](), [src/web_interface/templates/show_analysis.html:153-165]()

### Binary Preview

The preview section provides interactive viewing of file contents, including:
- Text file preview with syntax highlighting
- Binary hex dump with address offsets
- Image preview for supported formats
- Radare2 integration for binary analysis

Preview content is loaded through the `loadPreview()` function, which retrieves data from `/ajax_get_binary/<uid>/<offset>`. The preview supports pagination for large files and can be triggered automatically via the `load_preview=<offset>` URL parameter.

**Sources:** [src/web_interface/templates/show_analysis.html:137](), [src/web_interface/templates/show_analysis/preview.j2]()

---

## Analysis Result Rendering

Analysis results are rendered within the `analysis_result` block, which is either populated by a plugin-specific template or the generic template.

```mermaid
graph TD
    SelectPlugin["User selects analysis plugin<br/>from plugin selector"]
    
    Context["Template context variables:<br/>- analysis_result<br/>- analysis_metadata<br/>- selected_analysis"]
    
    PluginTemplate{"Plugin has<br/>custom template?"}
    
    CustomView["Plugin-specific template<br/>analysis_plugins/{plugin_name}.html"]
    GenericView["Generic template<br/>analysis_plugins/generic.html"]
    
    RenderMetadata["Render metadata table:<br/>- plugin_version<br/>- analysis_date<br/>- tags<br/>- summary"]
    
    RenderResult["Render result data:<br/>Using nice_generic filter"]
    
    DisplaySummary["Display summary section<br/>if present"]
    
    SelectPlugin --> Context
    Context --> PluginTemplate
    
    PluginTemplate -->|Yes| CustomView
    PluginTemplate -->|No| GenericView
    
    CustomView --> RenderMetadata
    GenericView --> RenderMetadata
    
    RenderMetadata --> RenderResult
    RenderResult --> DisplaySummary
```

**Sources:** [src/web_interface/components/analysis_routes.py:75-84](), [src/web_interface/templates/show_analysis.html:111-112]()

### Generic Analysis Template

The generic template (`analysis_plugins/generic.html`) provides a default rendering for plugins without custom templates. It displays:

1. **Analysis Metadata Table** - Plugin version, analysis date, tags, and summary
2. **Result Data** - Structured display of the `result` dictionary using the `nice_generic` filter
3. **Tags Display** - Color-coded tags with tooltips showing plugin name and tag key

The `nice_generic` filter applies intelligent formatting based on data type:

| Data Type | Transformation |
|-----------|---------------|
| `struct_time` | Formatted as `YYYY-MM-DD - HH:MM:SS` |
| `list` | Rendered as HTML list group |
| `dict` | Displayed as key-value pairs |
| `float`/`int` | Formatted with thousand separators |
| `str` | Underscores replaced with spaces |
| `bytes` | Converted to Unicode string |

**Sources:** [src/web_interface/filter.py:40-53](), [src/web_interface/components/analysis_routes.py:128-134]()

### Plugin-Specific Templates

Plugin-specific templates are stored in the database and retrieved via `TemplateDbInterface.get_view()`. These templates have access to the same context variables as the generic template:

- `analysis_result` - The `result` dictionary from the analysis
- `analysis_metadata` - Metadata fields (plugin_version, analysis_date, summary, tags)
- `uid` - Current object UID
- `root_uid` - Root firmware UID (if applicable)
- `firmware` - Full FileObject or Firmware instance

Custom templates can leverage specialized Jinja filters for data transformation and formatting. The unpacker plugin template is permanently stored at [src/web_interface/templates/analysis_plugins/unpacker.html]() and displays extraction metadata and file system information.

**Sources:** [src/web_interface/components/analysis_routes.py:132-133](), [src/web_interface/components/analysis_routes.py:46]()

### Failed Analysis Display

When an analysis plugin fails, the `fail.html` template renders the error information. The template checks for a `failed` key in the analysis result dictionary and displays it in a danger-styled table.

**Sources:** [src/web_interface/components/analysis_routes.py:99](), [src/test/unit/web_interface/test_app_show_analysis.py:99-103]()

---

## Analysis Plugin Selector

The `select_analysis.j2` sub-template provides a sidebar widget for selecting which analysis plugin results to display. It categorizes plugins into:

- **Used Plugins** - Plugins that have been executed on the current object
- **Unused Plugins** - Available plugins that haven't been run

The selector displays plugin names with tooltips showing plugin descriptions. Each plugin entry links to `/analysis/{uid}/{plugin_name}` or `/analysis/{uid}/{plugin_name}/ro/{root_uid}` depending on context.

The `available_plugins` context variable is constructed by `_get_used_and_unused_plugins()`, which compares the object's `processed_analysis` keys against the list of available plugins from `InterCom.get_available_analysis_plugins()`.

**Sources:** [src/web_interface/templates/show_analysis.html:105](), [src/web_interface/components/analysis_routes.py:122-126]()

---

## Tag Rendering System

Analysis tags and firmware tags are rendered using specialized Jinja filters that convert tag dictionaries into styled HTML badge elements.

```mermaid
graph LR
    TagDict["Tag Dictionary:<br/>{plugin: {key: {value, color, tooltip}}}"]
    
    AnalysisTags["render_analysis_tags filter<br/>web_interface/filter.py:298"]
    FirmwareTags["render_fw_tags filter<br/>web_interface/filter.py:290"]
    
    TagTemplate["generic_view/tags.html<br/>Badge template"]
    
    StyledBadge["HTML Badge:<br/><span class='badge badge-{color}'>"]
    
    Clickable{"Analysis tag?"}
    SearchLink["Link to tag search:<br/>/database/search?search={tag}"]
    
    TagDict --> AnalysisTags
    TagDict --> FirmwareTags
    
    AnalysisTags --> TagTemplate
    FirmwareTags --> TagTemplate
    
    TagTemplate --> StyledBadge
    StyledBadge --> Clickable
    Clickable -->|Yes| SearchLink
    Clickable -->|No| StyledBadge
```

**Analysis Tags** include:
- Color-coded badges based on `TagColor` enum
- Tooltips showing plugin name and tag key
- Clickable links to search for other objects with the same tag
- Sorting by tag value

**Firmware Tags** include:
- Simple colored badges without tooltips
- Defined at firmware upload time
- Displayed alongside analysis tags in header

**Sources:** [src/web_interface/filter.py:290-316](), [src/web_interface/templates/show_analysis.html:76]()

---

## Action Button Groups

The `button_groups.j2` sub-template provides action buttons for interacting with the displayed object:

| Button | Action | Route | Privilege Required |
|--------|--------|-------|-------------------|
| **Download** | Download binary file | `/download/{uid}` | None |
| **Add to Comparison** | Add to comparison basket | JavaScript action | None |
| **Advanced Search** | Search with object UID | `/database/advanced_search` | `advanced_search` |
| **Add New Analysis** | Schedule additional plugins | POST `/analysis/{uid}` | `submit_analysis` |
| **Update Analysis** | Re-run with new options | `/update-analysis/{uid}` | `submit_analysis` |
| **Radare View** | Open in Radare2 viewer | `/radare-view/{uid}` | `view_analysis` |
| **Dependency Graph** | Show ELF dependencies | `/dependency-graph/{uid}/{root_uid}` | `view_analysis` |
| **Re-do Analysis** | Complete re-analysis | `/admin/re-do_analysis/{uid}` | `delete` |

Buttons are conditionally displayed based on user privileges, checked via `user_has_privilege()` function and the `roles_accepted` decorator.

**Sources:** [src/web_interface/templates/show_analysis/button_groups.j2](), [src/web_interface/components/analysis_routes.py:105-119]()

---

## Single File Analysis Update

The analysis display supports scheduling additional analysis plugins on already-processed objects without re-uploading.

```mermaid
graph TD
    AddButton["'Add New Analysis' button<br/>Opens modal"]
    
    PluginCheckboxes["Plugin selection checkboxes<br/>From available_plugins.unused"]
    
    ForceUpdate["Force update checkbox<br/>Re-run even if up-to-date"]
    
    Submit["POST /analysis/{uid}"]
    
    Handler["AnalysisRoutes.start_single_file_analysis()<br/>analysis_routes.py:111"]
    
    CreateTask["Create FileObject task:<br/>- scheduled_analysis<br/>- force_update flag"]
    
    Intercom["InterCom.add_single_file_task()<br/>Queue for backend"]
    
    Response["JSON response:<br/>{success: true/false}"]
    
    UpdateUI["JavaScript updates UI:<br/>Show success message"]
    
    AddButton --> PluginCheckboxes
    PluginCheckboxes --> ForceUpdate
    ForceUpdate --> Submit
    
    Submit --> Handler
    Handler --> CreateTask
    CreateTask --> Intercom
    Intercom --> Response
    Response --> UpdateUI
```

The system also supports updating analysis with modified metadata:

1. **GET `/update-analysis/{uid}`** - Display upload form pre-filled with current metadata
2. **POST `/update-analysis/{uid}`** - Submit updated analysis task with new metadata and plugin selection
3. Plugin preset is automatically created from currently processed plugins

The `force_reanalysis` flag determines whether to update existing results or skip up-to-date analyses based on plugin version and system version.

**Sources:** [src/web_interface/components/analysis_routes.py:105-119](), [src/web_interface/components/analysis_routes.py:137-176]()

---

## Link Target Resolution

For symbolic link file objects, the system resolves the link target and displays it in the header. The `_get_link_target()` method:

1. Checks if object is a symbolic link via `file_type` analysis
2. Extracts target path from the `full` field
3. Searches for the target using `find_link_target()` based on virtual file paths
4. Returns an HTML anchor tag linking to the target's analysis page

This allows users to quickly navigate from a symlink to the linked file within the same firmware context.

**Sources:** [src/web_interface/components/analysis_routes.py:236-250](), [src/web_interface/templates/show_analysis.html:71-73]()

---

## Version Comparison Display

For firmware objects, the system displays links to other versions of the same firmware. The `get_other_versions_of_firmware()` query finds firmware with matching vendor and device name but different versions.

Version links are rendered using the `version_links` filter, which generates anchor tags pointing to:
- `/analysis/{uid}` - For general version viewing
- `/analysis/{uid}/{selected_analysis}` - To view the same plugin across versions

This enables quick comparison of how analysis results differ between firmware versions.

**Sources:** [src/web_interface/components/analysis_routes.py:66](), [src/web_interface/filter.py:407-413]()

---

## Context Variables Summary

The `show_analysis` route provides the following context variables to templates:

| Variable | Type | Description |
|----------|------|-------------|
| `uid` | `str` | Object UID |
| `firmware` | `Firmware \| FileObject` | The object being displayed |
| `file_tree_paths` | `list[list[str]]` | Virtual file path chains |
| `analysis_result` | `dict` | The `result` field from selected analysis |
| `analysis_metadata` | `dict` | Non-result fields (version, date, tags, summary) |
| `selected_analysis` | `str \| None` | Currently selected plugin name |
| `all_analyzed_flag` | `bool` | True if some included files lack analysis |
| `root_uid` | `str \| None` | Root firmware UID for context |
| `analysis_plugin_dict` | `dict` | Available plugins with metadata |
| `other_versions` | `list` | Other versions of firmware |
| `uids_for_comparison` | `dict` | UIDs in comparison basket |
| `user_has_admin_clearance` | `bool` | User has delete privilege |
| `known_comparisons` | `list` | Existing comparisons involving this object |
| `available_plugins` | `dict` | Used and unused plugins |
| `link_target` | `str \| None` | Resolved symlink target (if applicable) |

**Sources:** [src/web_interface/components/analysis_routes.py:77-96]()

---

# Page: Database Operations

# Database Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test/acceptance/test_io_routes.py](src/test/acceptance/test_io_routes.py)
- [src/test/unit/web_interface/test_app_compare.py](src/test/unit/web_interface/test_app_compare.py)
- [src/test/unit/web_interface/test_app_comparison_text_files.py](src/test/unit/web_interface/test_app_comparison_text_files.py)
- [src/web_interface/components/ajax_routes.py](src/web_interface/components/ajax_routes.py)
- [src/web_interface/components/compare_routes.py](src/web_interface/components/compare_routes.py)
- [src/web_interface/components/database_routes.py](src/web_interface/components/database_routes.py)
- [src/web_interface/components/io_routes.py](src/web_interface/components/io_routes.py)
- [src/web_interface/components/miscellaneous_routes.py](src/web_interface/components/miscellaneous_routes.py)
- [src/web_interface/components/statistic_routes.py](src/web_interface/components/statistic_routes.py)

</details>



## Purpose and Scope

This document describes the database query and search functionality exposed through the FACT web interface. It covers the various search mechanisms available to users for finding and browsing firmware and file objects, including basic searches, advanced MongoDB-style queries, binary pattern matching with YARA rules, and GraphQL queries.

For information about the underlying database schema and storage architecture, see [Database Schema](#6.1). For details on the database interface implementations used by these routes, see [Database Interfaces](#6.2). For information about file uploads and downloads, see [Upload and Downloads](#4.4).

**Sources:** [src/web_interface/components/database_routes.py:1-427]()

---

## Overview of Search Types

FACT provides five distinct search mechanisms, each suited to different query needs. All searches flow through the central `DatabaseRoutes` component and ultimately use the `FrontEndDbInterface` for database access.

### Search Type Architecture

```mermaid
graph TB
    User["User"]
    
    subgraph "DatabaseRoutes Component"
        BasicSearch["show_basic_search()<br/>start_basic_search()"]
        AdvSearch["show_advanced_search()<br/>start_advanced_search()"]
        BinSearch["start_binary_search()<br/>get_binary_search_results()"]
        GraphSearch["get_graphql()<br/>post_graphql()"]
        QuickSearch["start_quick_search()"]
        Browse["browse_database()"]
    end
    
    subgraph "Query Processing"
        BuildQuery["_build_search_query()"]
        GetParams["_get_search_parameters()"]
        SearchDB["_search_database()"]
        StoreCache["_store_binary_search_query()"]
    end
    
    subgraph "External Systems"
        GQLInterface["GraphQlInterface.search_gql()"]
        InterCom["InterCom.add_binary_search_request()"]
        FrontendDB["FrontEndDbInterface.generic_search()"]
    end
    
    User -->|"Basic Form"| BasicSearch
    User -->|"JSON Query"| AdvSearch
    User -->|"YARA Rules"| BinSearch
    User -->|"GraphQL Query"| GraphSearch
    User -->|"Search Bar"| QuickSearch
    
    BasicSearch --> BuildQuery
    BuildQuery --> Browse
    AdvSearch --> Browse
    BinSearch --> InterCom
    InterCom --> StoreCache
    StoreCache --> Browse
    GraphSearch --> GQLInterface
    GQLInterface --> Browse
    QuickSearch --> Browse
    
    Browse --> GetParams
    GetParams --> SearchDB
    SearchDB --> FrontendDB
    
    Browse -->|"Results"| User
```

**Sources:** [src/web_interface/components/database_routes.py:48-427]()

---

## Browse Interface

The browse interface is the central result display mechanism for all search types. It handles pagination, filtering, and result formatting.

### Browse Database Route

The `browse_database()` method at [src/web_interface/components/database_routes.py:67-127]() is the main entry point that consolidates all search types into a unified result view.

**Route:** `GET /database/browse`

**Query Parameters:**
- `query` - JSON-encoded search query or cached query UID
- `only_firmwares` - Boolean flag to filter only firmware objects
- `inverted` - Boolean flag for inverse firmware search (find firmwares NOT containing matched files)
- `graphql` - Boolean flag indicating GraphQL query
- `device_class` - Filter by device class
- `vendor` - Filter by vendor
- `date` - Filter by release date

### Browse Flow

```mermaid
graph TB
    Request["HTTP Request<br/>/database/browse?query=..."]
    ExtractPage["extract_pagination_from_request()"]
    GetParams["_get_search_parameters()"]
    
    subgraph "Search Parameter Processing"
        CheckGraphQL{"GraphQL Query?"}
        GraphQLSearch["gql_interface.search_gql()"]
        UpdateQuery["Update query with UIDs"]
    end
    
    subgraph "Database Query"
        SearchDB["_search_database()"]
        GenericSearch["frontend_db.generic_search()"]
        GetCount["frontend_db.get_number_of_total_matches()"]
    end
    
    subgraph "Template Data"
        GetMetadata["frontend_db.get_device_class_list()<br/>frontend_db.get_vendor_list()"]
        BuildPagination["get_pagination()"]
        RenderTemplate["render_template()<br/>database_browse.html"]
    end
    
    Request --> ExtractPage
    Request --> GetParams
    GetParams --> CheckGraphQL
    
    CheckGraphQL -->|"Yes"| GraphQLSearch
    GraphQLSearch --> UpdateQuery
    UpdateQuery --> SearchDB
    CheckGraphQL -->|"No"| SearchDB
    
    SearchDB --> GenericSearch
    GenericSearch --> GetCount
    GetCount --> GetMetadata
    GetMetadata --> BuildPagination
    BuildPagination --> RenderTemplate
    
    RenderTemplate --> Response["HTML Response"]
```

**Sources:** [src/web_interface/components/database_routes.py:67-127]()

### SearchParameters Dataclass

The `SearchParameters` dataclass [src/web_interface/components/database_routes.py:31-46]() encapsulates all search configuration:

| Field | Type | Purpose |
|-------|------|---------|
| `query` | `dict \| str` | MongoDB-style query or GraphQL where clause |
| `only_firmware` | `bool` | Restrict results to firmware objects only |
| `inverted` | `bool` | Find firmwares NOT containing matched files |
| `search_target` | `TargetType` | Enum: yara, file, firmware, graphql, inverted |
| `query_title` | `str` | Display title for query (YARA rule name or query text) |
| `yara_match_data` | `dict \| None` | Detailed YARA match information per UID |

**Sources:** [src/web_interface/components/database_routes.py:31-46]()

---

## Basic Search

Basic search provides a form-based interface for constructing queries without requiring knowledge of query syntax.

### Basic Search Routes

- **GET `/database/search`** - `show_basic_search()` [src/web_interface/components/database_routes.py:242-250]() - Displays the search form
- **POST `/database/search`** - `start_basic_search()` [src/web_interface/components/database_routes.py:236-239]() - Processes form submission

### Query Construction

The `_build_search_query()` method [src/web_interface/components/database_routes.py:212-226]() translates form fields into MongoDB-style queries:

| Form Field | Query Operator | Example |
|------------|----------------|---------|
| `device_class` | `$in` | `{"device_class": {"$in": ["Router", "Camera"]}}` |
| `vendor` | `$in` | `{"vendor": {"$in": ["Netgear", "Linksys"]}}` |
| `file_name` | `$like` | `{"file_name": {"$like": "busybox"}}` |
| `device_name` | `$like` | `{"device_name": {"$like": "WRT"}}` |
| `version` | `$like` | `{"version": {"$like": "1.2"}}` |
| `release_date` | `$like` | `{"release_date": {"$like": "2020-03"}}` |
| `hash_value` | `$or` | `{"$or": {"processed_analysis.file_hashes.sha256": "abc123", ...}}` |
| `tags` | `$overlap` | `{"firmware_tags": {"$overlap": ["IoT", "Vulnerable"]}}` |

### Hash Query Special Case

Hash searches are expanded to check multiple hash algorithms simultaneously. The `_add_hash_query_to_query()` method [src/web_interface/components/database_routes.py:228-233]() creates an `$or` clause checking: md5, sha1, sha256, sha512, ripemd160, whirlpool.

**Sources:** [src/web_interface/components/database_routes.py:212-250]()

---

## Advanced Search

Advanced search allows users to write MongoDB-style queries directly in JSON format for maximum flexibility.

### Advanced Search Routes

- **GET `/database/advanced_search`** - `show_advanced_search()` [src/web_interface/components/database_routes.py:268-270]()
- **POST `/database/advanced_search`** - `start_advanced_search()` [src/web_interface/components/database_routes.py:253-265]()

### Query Format

Advanced searches accept JSON dictionaries with MongoDB-style operators:

```json
{
  "vendor": {"$in": ["Netgear", "Linksys"]},
  "processed_analysis.file_type.mime": {"$like": "application/x-executable"},
  "$or": {
    "device_class": "Router",
    "device_class": "Camera"
  }
}
```

### Query Validation

The POST handler validates JSON syntax and type before redirecting to browse:

1. Parse JSON from `request.form['advanced_search']`
2. Verify result is a dictionary
3. Extract `only_firmwares` and `inverted` flags
4. Redirect to `browse_database()` with query parameter

**Sources:** [src/web_interface/components/database_routes.py:253-270]()

---

## Binary/YARA Search

Binary search uses YARA rules to find patterns in file content. This is a two-phase asynchronous process involving the backend binary search service.

### Binary Search Flow

```mermaid
sequenceDiagram
    participant U as User
    participant W as Web Interface<br/>start_binary_search()
    participant I as InterCom
    participant B as Backend Binary Search
    participant C as Query Cache
    participant DB as Database<br/>browse_database()
    
    U->>W: POST /database/binary_search<br/>YARA rules + firmware_uid
    W->>I: get_yara_error(yara_rules)
    I-->>W: "" (valid)
    W->>I: add_binary_search_request(rules, uid)
    I-->>W: request_id
    W->>U: Redirect to /database/binary_search_results?request_id=...
    
    Note over B: Asynchronous processing
    B->>B: Match YARA rules against binaries
    
    U->>W: GET /database/binary_search_results?request_id=...
    W->>I: get_binary_search_result(request_id)
    I-->>W: result dict, yara_rules
    W->>C: add_to_search_query_cache(query, match_data, yara_rules)
    C-->>W: cache_uid
    W->>U: Redirect to /database/browse?query=cache_uid
    
    U->>W: GET /database/browse?query=cache_uid
    W->>C: get_query_from_cache(cache_uid)
    C-->>W: CachedQuery(query, yara_rule, match_data)
    W->>DB: generic_search(query, ...)
    DB-->>W: results
    W->>U: Render results with YARA match highlights
```

**Sources:** [src/web_interface/components/database_routes.py:272-341]()

### Binary Search Routes

- **GET/POST `/database/binary_search`** - `start_binary_search()` [src/web_interface/components/database_routes.py:273-290]()
- **GET `/database/binary_search_results`** - `get_binary_search_results()` [src/web_interface/components/database_routes.py:307-332]()
- **GET `/database/browse_binary_search_history`** - `browse_searches()` [src/web_interface/components/database_routes.py:140-159]()

### YARA Rule Input

The `_get_items_from_binary_search_request()` method [src/web_interface/components/database_routes.py:292-301]() accepts YARA rules via:

1. **File Upload** - `request.files.get('file')`
2. **Text Area** - `request.form['textarea']`
3. **Firmware Scope** - Optional `firmware_uid` to limit search
4. **Only Firmware Flag** - `only_firmware` to filter results

### Query Caching

YARA search results are cached to enable result persistence and pagination. The `_store_binary_search_query()` method [src/web_interface/components/database_routes.py:334-341]() stores:

- **Query JSON** - UID list as MongoDB `$in` query
- **Match Data** - Detailed YARA match information per UID
- **YARA Rules** - Original rule text for display

The cache returns a UID that is used as the `query` parameter in subsequent browse requests.

**Sources:** [src/web_interface/components/database_routes.py:272-341]()

---

## GraphQL Search

GraphQL search provides a powerful query interface backed by Hasura, enabling complex relational queries with type checking.

### GraphQL Architecture

```mermaid
graph TB
    subgraph "Web Interface"
        GetGQL["get_graphql()<br/>GET /database/graphql"]
        PostGQL["post_graphql()<br/>POST /database/graphql"]
        ProxyGQL["proxy_graphql()<br/>GET/POST /graphql"]
    end
    
    subgraph "GraphQL Processing"
        Interface["GraphQlInterface"]
        SearchMethod["search_gql(where, table, offset, limit)"]
        Templates["TEMPLATE_QUERIES<br/>(firmware_entry, file_object_entry, analysis_entry)"]
    end
    
    subgraph "Hasura GraphQL Engine"
        HasuraPort["localhost:hasura.port/v1/graphql"]
        Schema["PostgreSQL Schema<br/>Auto-generated GraphQL types"]
    end
    
    subgraph "Result Processing"
        Browse["browse_database()"]
        ConvertUIDs["Convert result UIDs to query"]
        GenericSearch["generic_search()"]
    end
    
    GetGQL -->|"Display form with templates"| Templates
    PostGQL -->|"Parse where clause JSON"| SearchMethod
    SearchMethod --> Interface
    Interface -->|"Execute GraphQL query"| HasuraPort
    HasuraPort --> Schema
    Schema -->|"Return matching UIDs"| Interface
    Interface -->|"UIDs + total count"| ConvertUIDs
    ConvertUIDs --> Browse
    Browse --> GenericSearch
    
    ProxyGQL -->|"Authenticated proxy"| HasuraPort
```

**Sources:** [src/web_interface/components/database_routes.py:360-426](), [src/storage/graphql/interface.py:1-100]()

### GraphQL Routes

- **GET `/database/graphql`** - `get_graphql()` [src/web_interface/components/database_routes.py:361-368]() - Displays GraphQL query interface
- **POST `/database/graphql`** - `post_graphql()` [src/web_interface/components/database_routes.py:371-394]() - Processes GraphQL query
- **GET/POST `/graphql`** - `proxy_graphql()` [src/web_interface/components/database_routes.py:397-426]() - Proxies requests to Hasura

### GraphQL Query Format

GraphQL queries use a `where` clause (Hasura's boolean expression syntax) and a `table` selector:

```json
{
  "where": {
    "vendor": {"_eq": "Netgear"},
    "device_class": {"_in": ["Router", "Camera"]},
    "firmware_tags": {"_contains": ["IoT"]}
  },
  "table": "firmware_entry"
}
```

### Available Tables

The `TEMPLATE_QUERIES` constant provides example queries for three main tables:

1. **firmware_entry** - Firmware objects with metadata
2. **file_object_entry** - All file objects (firmware and extracted files)
3. **analysis_entry** - Analysis results joined with file objects

### Error Handling

GraphQL errors are caught and formatted for user display. The `_format_wrong_table_error()` method [src/web_interface/components/database_routes.py:129-137]() provides helpful error messages when users query non-existent fields:

```
Table "firmware_entry" has no field "invalid_field". Did you search in the wrong table?
```

**Sources:** [src/web_interface/components/database_routes.py:360-394]()

---

## Quick Search

Quick search provides a single search box for common queries across multiple fields.

### Quick Search Route

**GET `/database/quick_search?search_term=...`** - `start_quick_search()` [src/web_interface/components/database_routes.py:344-358]()

### Query Expansion

The search term is expanded into an `$or` query checking multiple fields:

```python
query = {
    '$or': {
        'device_name': {'$like': search_term},
        'vendor': {'$like': search_term},
        'file_name': {'$like': search_term},
        'sha256': search_term,          # exact match for hashes
        'firmware_tags': search_term,    # exact match for tags
    }
}
```

The query uses `$like` (substring match) for text fields and exact match for identifiers.

**Sources:** [src/web_interface/components/database_routes.py:344-358]()

---

## Query Processing and Conversion

All search types converge through a common query processing pipeline that normalizes inputs and applies filters.

### Search Parameter Extraction

The `_get_search_parameters()` method [src/web_interface/components/database_routes.py:161-202]() is the central query normalization point:

```mermaid
graph TB
    Input["Request Parameters"]
    
    CheckUID{"Is query a UID?"}
    CachedSearch["Get from Query Cache"]
    RegularSearch["Parse JSON Query"]
    
    subgraph "Parameter Extraction"
        GetGraphQL["graphql = request.args.get('graphql')"]
        GetFirmware["only_firmware = request.args.get('only_firmwares')"]
        GetInverted["inverted = request.args.get('inverted')"]
        ApplyFilters["apply_filters_to_query(request, query_str)"]
        AddDate["_add_date_to_query(query, date)"]
    end
    
    subgraph "Determine Search Type"
        TargetType["SearchParameters.TargetType"]
        SetYARA["TargetType.yara"]
        SetGraphQL["TargetType.graphql"]
        SetFile["TargetType.file"]
        SetFirmware["TargetType.firmware"]
        SetInverted["TargetType.inverted"]
    end
    
    Input --> CheckUID
    CheckUID -->|"Yes (cached)"| CachedSearch
    CheckUID -->|"No"| RegularSearch
    
    CachedSearch --> TargetType
    RegularSearch --> ApplyFilters
    ApplyFilters --> AddDate
    AddDate --> GetGraphQL
    GetGraphQL --> GetFirmware
    GetFirmware --> GetInverted
    GetInverted --> TargetType
    
    TargetType -->|"Has yara_match_data"| SetYARA
    TargetType -->|"graphql=True"| SetGraphQL
    TargetType -->|"only_firmware=False"| SetFile
    TargetType -->|"only_firmware=True, inverted=False"| SetFirmware
    TargetType -->|"only_firmware=True, inverted=True"| SetInverted
    
    SetYARA --> Output["SearchParameters"]
    SetGraphQL --> Output
    SetFile --> Output
    SetFirmware --> Output
    SetInverted --> Output
```

**Sources:** [src/web_interface/components/database_routes.py:161-202]()

### Filter Application

The `apply_filters_to_query()` function from [helperFunctions/web_interface.py]() adds device class and vendor filters from request arguments to the query dictionary.

### Date Filter Processing

The `_add_date_to_query()` method [src/web_interface/components/database_routes.py:54-64]() converts human-readable dates (e.g., "March 2020") to regex patterns for the `release_date` field:

```python
# Input: "March 2020"
# Output: {"release_date": {"$regex": "2020-03"}}
```

**Sources:** [src/web_interface/components/database_routes.py:54-64]()

### Database Search Execution

The `_search_database()` method [src/web_interface/components/database_routes.py:204-210]() delegates to the frontend database interface:

```python
meta_list = self.db.frontend.generic_search(
    query,
    skip,
    limit,
    only_fo_parent_firmware=only_firmwares,
    inverted=inverted,
    as_meta=True
)
```

Results are returned as metadata tuples `(uid, human_readable_name)` and sorted alphabetically by name.

**Sources:** [src/web_interface/components/database_routes.py:204-210]()

---

## AJAX Dynamic Content

Several AJAX endpoints support dynamic content loading within search results and analysis views.

### File Tree Loading

- **GET `/ajax_tree/<uid>/<root_uid>`** - `ajax_get_tree_children()` [src/web_interface/components/ajax_routes.py:29-36]()
- **GET `/ajax_root/<uid>/<root_uid>`** - `ajax_get_tree_root()` [src/web_interface/components/ajax_routes.py:59-66]()

These endpoints generate file tree nodes on-demand for the jsTree JavaScript library, enabling lazy loading of large firmware hierarchies.

### Binary Preview

- **GET `/ajax_get_binary/<mime_type>/<uid>`** - `ajax_get_binary()` [src/web_interface/components/ajax_routes.py:95-107]()
- **GET `/ajax_get_hex_preview/<uid>/<offset>/<length>`** - `ajax_get_hex_preview()` [src/web_interface/components/ajax_routes.py:110-114]()

These provide inline preview of file contents in text or hexadecimal format.

### Summary Aggregation

- **GET `/ajax_get_summary/<uid>/<selected_analysis>`** - `ajax_get_summary()` [src/web_interface/components/ajax_routes.py:117-128]()

Loads analysis summaries for included files without full page reload.

**Sources:** [src/web_interface/components/ajax_routes.py:27-157]()

---

## Result Display and Pagination

Search results are displayed using the `database_browse.html` template with pagination controls.

### Pagination Parameters

| Parameter | Source | Purpose |
|-----------|--------|---------|
| `page` | Query arg | Current page number (1-indexed) |
| `per_page` | Query arg | Results per page (default from config) |
| `offset` | Calculated | `per_page * (page - 1)` |
| `limit` | Same as `per_page` | SQL LIMIT clause |
| `total` | Database count | Total matching results |

The `extract_pagination_from_request()` function [src/web_interface/pagination.py]() extracts these parameters, while `get_pagination()` creates the pagination object for template rendering.

### Template Context

The browse template receives:

- **firmware_list** - List of `(uid, hid)` tuples for display
- **pagination** - Pagination control object
- **device_classes** - Available device classes for filtering
- **vendors** - Available vendors for filtering
- **search_parameters** - SearchParameters object with query details

**Sources:** [src/web_interface/components/database_routes.py:115-127](), [src/web_interface/pagination.py:1-50]()

---

## Comparison Browsing

The comparison browsing interface allows users to view previously executed firmware comparisons.

### Comparison Browse Route

**GET `/database/browse_compare`** - `browse_comparisons()` [src/web_interface/components/compare_routes.py:104-124]()

This route:
1. Extracts pagination parameters
2. Queries `comparison_db.page_comparison_results(skip, limit)`
3. Gets total count via `comparison_db.get_total_number_of_results()`
4. Renders `compare_browse.html` template

**Sources:** [src/web_interface/components/compare_routes.py:104-124]()

---

## Security and Access Control

All database operation routes are protected by role-based access control decorators.

### Required Privileges

| Route Type | Required Privilege | Roles with Access |
|------------|-------------------|-------------------|
| Basic Search | `basic_search` | analyst and above |
| Advanced Search | `advanced_search` | senior_analyst and above |
| Binary/YARA Search | `pattern_search` | senior_analyst and above |
| GraphQL | `advanced_search` | senior_analyst and above |
| Browse | `basic_search` | analyst and above |

The `@roles_accepted(*PRIVILEGES['privilege_name'])` decorator [src/web_interface/components/database_routes.py:66,139,235,252,272,306,343,360,370,396]() enforces these access requirements.

For more information on the privilege system, see [Roles and Privileges](#8.3).

**Sources:** [src/web_interface/components/database_routes.py:66,139,235,252,272,306,343,360,370,396](), [src/web_interface/security/privileges.py:1-50]()

---

# Page: Upload and Downloads

# Upload and Re-analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test/acceptance/test_io_routes.py](src/test/acceptance/test_io_routes.py)
- [src/test/unit/web_interface/test_app_compare.py](src/test/unit/web_interface/test_app_compare.py)
- [src/test/unit/web_interface/test_app_comparison_text_files.py](src/test/unit/web_interface/test_app_comparison_text_files.py)
- [src/web_interface/components/ajax_routes.py](src/web_interface/components/ajax_routes.py)
- [src/web_interface/components/compare_routes.py](src/web_interface/components/compare_routes.py)
- [src/web_interface/components/database_routes.py](src/web_interface/components/database_routes.py)
- [src/web_interface/components/io_routes.py](src/web_interface/components/io_routes.py)
- [src/web_interface/components/miscellaneous_routes.py](src/web_interface/components/miscellaneous_routes.py)
- [src/web_interface/components/statistic_routes.py](src/web_interface/components/statistic_routes.py)

</details>



This document covers the firmware upload process and re-analysis functionality in FACT, explaining the web interface components, workflow, and status tracking mechanisms that enable users to submit firmware files for initial analysis or update the analysis of previously uploaded firmware.

## 1. Overview

The upload and re-analysis functions are core features of FACT, allowing users to:
- Submit new firmware for analysis
- Re-analyze existing firmware with different analysis plugins
- Monitor the status of ongoing analyses
- Cancel analyses in progress

```mermaid
flowchart TD
    subgraph "User Actions"
        Upload["Upload New Firmware"]
        Reanalyze["Re-analyze Existing Firmware"]
        Monitor["Monitor Analysis Status"]
        Cancel["Cancel Analysis"]
    end

    subgraph "Internal Processing"
        Validation["Form Validation"]
        TaskCreation["Analysis Task Creation"]
        Scheduling["Task Scheduling"]
        StatusTracking["Analysis Status Tracking"]
    end

    Upload --> Validation
    Reanalyze --> Validation
    Validation --> TaskCreation
    TaskCreation --> Scheduling
    Scheduling --> StatusTracking
    StatusTracking --> Monitor
    StatusTracking --> Cancel
```

Sources: [src/web_interface/templates/upload/upload.html], [src/web_interface/templates/system_health.html], [src/scheduler/analysis_status.py]

## 2. Upload Interface

The upload interface provides a form for users to submit firmware files for analysis.

### 2.1 Form Components

The upload form contains the following fields:

| Field | Description | Required | Notes |
|-------|-------------|----------|-------|
| File | The firmware file to upload | Yes | Not shown for re-analysis |
| Device Class | Type of device (router, camera, etc.) | Yes | Autocomplete enabled |
| Vendor | Manufacturer of the device | Yes | Autocomplete enabled |
| Device Name | Specific device model | Yes | Autocomplete enabled |
| Device Part | Part of the firmware (complete, kernel, etc.) | Yes | Default: "complete" |
| Version | Firmware version | Yes | |
| Release Date | Date the firmware was released | No | Date picker available |
| Tags | Custom tags for categorization | No | Comma-separated list |
| Analysis Preset | Predefined set of analysis plugins | Yes | Affects plugin selection |

The form includes a selection of analysis plugins that can be individually toggled.

```mermaid
classDiagram
    class "UploadForm" {
        +fileInput: File
        +deviceClass: String
        +vendor: String
        +deviceName: String
        +devicePart: String
        +version: String
        +releaseDate: Date
        +tags: String
        +analysisPreset: String
        +selectedPlugins: String[]
        +submit()
    }

    class "AnalysisPlugins" {
        +mandatory: Plugin[]
        +optional: Plugin[]
        +default: Plugin[]
        +toggleSelection(plugin)
    }

    "UploadForm" --> "AnalysisPlugins"
```

Sources: [src/web_interface/templates/upload/upload.html:52-178], [src/web_interface/static/js/upload.js:35-44]

### 2.2 Autocomplete Functionality

The upload form features autocomplete for several fields to improve user experience:

- Device Class
- Vendor
- Device Name
- Device Part

The device name options are dynamically updated based on the selected device class and vendor.

```mermaid
sequenceDiagram
    participant User
    participant Form
    participant Autocomplete
    participant DeviceDB as "Device Database"

    User->>Form: Enter device class
    Form->>Autocomplete: Show matching classes
    User->>Form: Select class
    User->>Form: Enter vendor
    Form->>Autocomplete: Show matching vendors
    User->>Form: Select vendor
    Form->>DeviceDB: Request device names
    DeviceDB->>Form: Return matching names
    Form->>Autocomplete: Enable device name dropdown
    User->>Form: Click device name dropdown
    Form->>Autocomplete: Show available device names
    User->>Form: Select device name
```

Sources: [src/web_interface/static/js/upload.js:8-23], [src/web_interface/static/js/upload.js:46-168]

## 3. Upload Process

When a user submits the upload form, the following process takes place:

```mermaid
flowchart TD
    FormSubmit["Form Submission"] --> Validation["Validate Form Data"]
    Validation --> CreateFirmware["Create Firmware Object"]
    CreateFirmware --> StoreDB["Store in Database"]
    StoreDB --> StoreFS["Store File in Filesystem"]
    StoreFS --> CreateTask["Create Analysis Task"]
    CreateTask --> Queue["Add to Analysis Queue"]
    Queue --> StatusTracking["Initialize Status Tracking"]
    
    StatusTracking --> Unpacking["Start Unpacking Process"]
    Unpacking --> Analysis["Start Analysis Plugins"]
    
    Analysis --> UpdateStatus["Update Analysis Status"]
    UpdateStatus --> Complete["Complete Analysis"]
```

Sources: [src/test/unit/web_interface/test_app_upload.py:32-55]

## 4. Re-analysis Interface

The re-analysis interface allows users to update or expand the analysis of previously uploaded firmware.

### 4.1 Key Differences from Upload

The re-analysis form differs from the upload form in the following ways:

1. No file upload field (the existing file is used)
2. Pre-filled form fields based on existing firmware metadata
3. Additional "Force Analysis Update" checkbox
4. Analysis plugins that were previously run are pre-selected

```mermaid
classDiagram
    class "ReAnalysisForm" {
        +deviceClass: String (pre-filled)
        +vendor: String (pre-filled)
        +deviceName: String (pre-filled)
        +devicePart: String (pre-filled)
        +version: String (pre-filled)
        +releaseDate: Date (pre-filled)
        +tags: String (pre-filled)
        +analysisPreset: String
        +selectedPlugins: String[] (pre-selected)
        +forceReanalysis: Boolean
        +submit()
    }
```

Sources: [src/web_interface/templates/upload/upload.html:167-177], [src/test/unit/web_interface/test_app_re_analyze.py:12-23]

### 4.2 Force Analysis Update Option

The "Force Analysis Update" option allows users to:

- Bypass smart scheduling (which normally skips analyses that have already been performed)
- Force the system to re-run analysis plugins even if they have been executed before
- Useful when plugins have been updated or configurations have changed

Sources: [src/web_interface/templates/upload/upload.html:170-176]

## 5. Analysis Status Tracking

FACT provides a comprehensive system for tracking the status of ongoing analyses.

### 5.1 Status Components

The system tracks the following information for each firmware analysis:

| Component | Description |
|-----------|-------------|
| Files to Unpack | Files that have been identified but not yet unpacked |
| Files to Analyze | Files that have been unpacked and are waiting for analysis |
| Completed Files | Files that have been completely analyzed |
| Total Files Count | Total number of files (including contained files) |
| Analysis Plugins | Status of individual analysis plugins |

```mermaid
classDiagram
    class "AnalysisStatus" {
        +add_update(fw_object, included_files)
        +add_object(fw_object)
        +add_analysis(fw_object, plugin)
        +remove_object(fw_object)
        +fw_analysis_is_in_progress(fw_object)
        +cancel_analysis(root_uid)
    }

    class "FwAnalysisStatus" {
        +files_to_unpack: set[str]
        +files_to_analyze: set[str]
        +total_files_count: int
        +hid: str
        +analysis_plugins: dict
        +start_time: float
        +completed_files: set[str]
        +total_files_with_duplicates: int
        +unpacked_files_count: int
        +analyzed_files_count: int
    }

    class "AnalysisStatusWorker" {
        +currently_running: dict
        +recently_finished: dict
        +recently_canceled: dict
        +queue: Queue
        +_update_status()
        +_add_firmware()
        +_add_included_file()
        +_add_analysis()
        +_remove_object()
        +_cancel_analysis()
    }

    AnalysisStatus --> AnalysisStatusWorker
    AnalysisStatusWorker --> FwAnalysisStatus
```

Sources: [src/scheduler/analysis_status.py:34-262]

### 5.2 System Health Monitoring

The system health page provides a visual interface for monitoring ongoing analyses:

- Shows unpacking and analysis progress for each firmware
- Displays plugin-specific progress information
- Allows users to cancel analyses in progress
- Shows recently finished and recently canceled analyses

```mermaid
flowchart TD
    subgraph "System Health UI"
        Components["Component Status"] --> BackendStatus["Backend Status"]
        BackendStatus --> AnalysisQueue["Analysis Queue Information"]
        BackendStatus --> UnpackingQueue["Unpacking Queue Information"]
        BackendStatus --> PluginStatus["Analysis Plugin Status"]
        CurrentAnalyses["Current Analyses Section"]
        CurrentAnalyses --> ProgressBars["Progress Bars"]
        CurrentAnalyses --> CancelButtons["Cancel Buttons"]
    end

    subgraph "Status Data Sources"
        Redis["Redis Status Interface"]
        WorkloadStats["Work Load Statistics"]
        AnalysisTracker["Analysis Status Tracker"]
    end

    Redis --> Components
    WorkloadStats --> BackendStatus
    AnalysisTracker --> CurrentAnalyses
    AnalysisTracker --> PluginStatus
```

Sources: [src/web_interface/templates/system_health.html:92-182], [src/web_interface/static/js/system_health.js:137-251]

### 5.3 Cancelling Analysis

Users can cancel an ongoing analysis from the system health page:

```mermaid
sequenceDiagram
    participant User
    participant UI as "System Health UI"
    participant Frontend
    participant Backend
    participant AnalysisStatus

    User->>UI: Click cancel button
    UI->>Frontend: AJAX call to /ajax/cancel_analysis/{uid}
    Frontend->>Backend: Send cancel task via InterCom
    Backend->>AnalysisStatus: Cancel analysis (root_uid)
    AnalysisStatus->>AnalysisStatus: Remove from currently_running
    AnalysisStatus->>AnalysisStatus: Add to recently_canceled
    UI->>UI: Update status display
```

Sources: [src/web_interface/static/js/system_health.js:202-213], [src/scheduler/analysis_status.py:251-262], [src/test/unit/web_interface/test_app_ajax_routes.py:84-89]

## 6. Implementation Details

### 6.1 Analysis Status Implementation

The analysis status system uses a multiprocessing architecture:

- `AnalysisStatus` class: Main interface for tracking analysis status
- `FwAnalysisStatus` dataclass: Stores status information for each firmware
- `AnalysisStatusWorker` class: Handles status updates in a separate process
- Status information is stored in Redis for access across components

```mermaid
flowchart TD
    AddFW["add_object(firmware)"] --> WorkerQueue["Worker Queue"]
    WorkerQueue --> UpdateStatus["_update_status()"]
    UpdateStatus --> AddFirmware["_add_firmware()"]
    
    AddFile["add_object(file)"] --> WorkerQueue
    WorkerQueue --> UpdateStatus2["_update_status()"]
    UpdateStatus2 --> AddIncluded["_add_included_file()"]
    
    RemoveFile["remove_object(file)"] --> WorkerQueue
    WorkerQueue --> UpdateStatus3["_update_status()"]
    UpdateStatus3 --> RemoveObj["_remove_object()"]
    
    Cancel["cancel_analysis(uid)"] --> WorkerQueue
    WorkerQueue --> UpdateStatus4["_update_status()"]
    UpdateStatus4 --> CancelAnalysis["_cancel_analysis()"]
    
    AddPlugin["add_analysis(file, plugin)"] --> WorkerQueue
    WorkerQueue --> UpdateStatus5["_update_status()"]
    UpdateStatus5 --> AddAnalysis["_add_analysis()"]
    
    Store["_store_status()"] --> Redis["Redis Status Interface"]
```

Sources: [src/scheduler/analysis_status.py:100-262]

### 6.2 Workload Statistics

The system maintains workload statistics for monitoring purposes:

- CPU usage
- Memory usage
- Disk usage
- Queue sizes for unpacking and analysis
- Plugin-specific statistics

This information is used in the system health page to provide administrators with insight into system performance.

Sources: [src/statistic/work_load.py:17-73]

## 7. Common Use Cases

### 7.1 Initial Firmware Upload

1. Navigate to the Upload page (available in the navigation bar)
2. Select a firmware file
3. Fill in required metadata (device class, vendor, device name, etc.)
4. Choose an analysis preset or select specific plugins
5. Submit the form
6. Monitor analysis progress in the System Health page

### 7.2 Re-analyzing Firmware

1. Navigate to the analysis page for an existing firmware
2. Select "Update Analysis" option
3. Modify metadata if needed
4. Select additional analysis plugins
5. Choose whether to force analysis update
6. Submit the form
7. Monitor re-analysis progress in the System Health page

### 7.3 Monitoring and Managing Analysis

1. Navigate to System Health page (under Info > System)
2. View ongoing analyses and their progress
3. View plugin queue status and processing statistics
4. Cancel analyses if needed
5. Check recently finished or canceled analyses

## 8. Conclusion

The upload and re-analysis features of FACT provide a comprehensive system for submitting firmware for analysis and tracking the progress of that analysis. The interfaces are designed to be user-friendly while providing detailed information about the analysis process. The underlying implementation ensures reliable tracking of analysis status across the distributed components of the system.

---

# Page: Jinja Filters and Data Transformation

# Jinja Filters and Data Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helperFunctions/web_interface.py](src/helperFunctions/web_interface.py)
- [src/test/unit/helperFunctions/test_web_interface.py](src/test/unit/helperFunctions/test_web_interface.py)
- [src/test/unit/web_interface/test_app_jinja_filter.py](src/test/unit/web_interface/test_app_jinja_filter.py)
- [src/test/unit/web_interface/test_filter.py](src/test/unit/web_interface/test_filter.py)
- [src/web_interface/components/analysis_routes.py](src/web_interface/components/analysis_routes.py)
- [src/web_interface/components/jinja_filter.py](src/web_interface/components/jinja_filter.py)
- [src/web_interface/filter.py](src/web_interface/filter.py)
- [src/web_interface/templates/show_analysis.html](src/web_interface/templates/show_analysis.html)

</details>



This document describes the extensive set of custom Jinja2 filters used in FACT's web interface to transform raw data into user-friendly HTML representations. These filters handle UID-to-HID conversion, chart data preparation, data formatting, and template utilities. The system comprises over 60 custom filters registered through the `FilterClass` and implemented across multiple modules.

For information about the web interface architecture and route handlers, see [Web Interface Architecture and Routes](#4.1). For details on template structure and analysis display, see [Analysis Display](#4.2).

## Filter Registration System

The `FilterClass` serves as the central registration point for all custom Jinja2 filters. It is instantiated when the Flask application starts and registers filters with the Jinja environment.

```mermaid
graph TB
    FlaskApp["Flask Application<br/>create_app()"]
    FilterClass["FilterClass<br/>src/web_interface/components/jinja_filter.py"]
    JinjaEnv["Jinja Environment<br/>app.jinja_env"]
    FilterFuncs["Filter Functions<br/>src/web_interface/filter.py"]
    FrontendDB["FrontendDatabase<br/>Database access for HIDs"]
    Templates["Templates<br/>*.html, *.j2"]
    
    FlaskApp -->|"instantiates"| FilterClass
    FilterClass -->|"registers filters via<br/>_setup_filters()"| JinjaEnv
    FilterClass -->|"imports functions"| FilterFuncs
    FilterClass -->|"uses for UID/HID"| FrontendDB
    JinjaEnv -->|"provides filters to"| Templates
```

**Filter Registration Architecture**

The `FilterClass` constructor accepts the Flask app, program version, and database interface, then calls `_setup_filters()` to register all filters.

[src/web_interface/components/jinja_filter.py:25-35]()

The registration process adds over 60 filters to the Jinja environment's filter dictionary:

[src/web_interface/components/jinja_filter.py:147-225]()

Sources: [src/web_interface/components/jinja_filter.py:25-226]()

## UID/HID Transformation Filters

UID (Unique Identifier) to HID (Human-readable Identifier) transformation is one of the most frequently used filter operations. These filters convert cryptographic hash UIDs into readable names for display in the web interface.

```mermaid
graph LR
    UID["UID<br/>sha256_size format"]
    ReplaceUID["replace_uid_with_hid<br/>FilterClass method"]
    FrontendDB["FrontendDatabase.get_hid()"]
    HID["HID<br/>Readable name"]
    
    ReplaceUIDFile["replace_uid_with_file_name<br/>FilterClass method"]
    GetFileName["FrontendDatabase.get_file_name()"]
    FileName["File Name"]
    
    ReplaceLink["replace_uid_with_hid_link<br/>FilterClass method"]
    HTMLLink["HTML Link with HID"]
    
    UID -->|"filter"| ReplaceUID
    ReplaceUID -->|"queries"| FrontendDB
    FrontendDB -->|"returns"| HID
    
    UID -->|"filter"| ReplaceUIDFile
    ReplaceUIDFile -->|"queries"| GetFileName
    GetFileName -->|"returns"| FileName
    
    UID -->|"filter"| ReplaceLink
    ReplaceLink -->|"queries & formats"| FrontendDB
    FrontendDB -->|"returns"| HTMLLink
```

**UID to HID Transformation Flow**

### replace_uid_with_hid

Converts UIDs to HIDs throughout a string. Optionally accepts a `root_uid` parameter to generate HIDs relative to a specific firmware root.

[src/web_interface/components/jinja_filter.py:49-56]()

The filter extracts all UIDs using regex pattern `[a-f0-9]{64}_[0-9]+` and replaces each with its corresponding HID:

[src/web_interface/filter.py:153-157]()

### replace_uid_with_file_name

Similar to HID conversion but specifically retrieves the file name instead of the full HID:

[src/web_interface/components/jinja_filter.py:40-47]()

### replace_uid_with_hid_link

Creates HTML anchor tags with UIDs converted to HIDs, linking to the analysis page:

[src/web_interface/components/jinja_filter.py:63-71]()

### nice_uid_list

Renders a list of UIDs as an interactive HTML list with collapse functionality. This filter handles unanalyzed files gracefully and provides links to analysis pages:

[src/web_interface/components/jinja_filter.py:73-91]()

The filter uses the `nice_fo_list.html` template to render a collapsible list showing the first item prominently and hiding remaining items behind a toggle.

### nice_virtual_path_list

Converts virtual file paths (represented as lists of UIDs) into breadcrumb-style HTML with badges and links:

[src/web_interface/components/jinja_filter.py:93-104]()

Each path element is converted to a badge with appropriate styling and links:

[src/web_interface/components/jinja_filter.py:106-118]()

Sources: [src/web_interface/components/jinja_filter.py:40-118](), [src/web_interface/filter.py:145-157]()

## Chart Generation Filters

FACT uses Chart.js for visualizations. Several filters prepare data in the format required by Chart.js, which expects a dictionary with `labels` and `datasets` keys.

```mermaid
graph TB
    RawData["Raw Data<br/>List of tuples"]
    
    DataToChart["data_to_chart<br/>FilterClass method"]
    DataToChartLimited["data_to_chart_limited<br/>FilterClass method"]
    DataToChartPercent["data_to_chart_with_value_percentage_pairs<br/>filter.py function"]
    
    ChartFormat["Chart.js Format<br/>{labels: [...], datasets: [...]}"]
    ColorList["get_color_list<br/>helperFunctions.web_interface"]
    AltColorList["get_alternating_color_list<br/>helperFunctions.web_interface"]
    
    RawData --> DataToChart
    RawData --> DataToChartLimited
    RawData --> DataToChartPercent
    
    DataToChart --> ChartFormat
    DataToChartLimited --> ChartFormat
    DataToChartPercent --> ChartFormat
    
    ColorList --> DataToChartLimited
    AltColorList --> DataToChartPercent
```

**Chart Data Transformation Pipeline**

### data_to_chart

Converts data to Chart.js format without limiting the number of elements, using a single color for all bars:

[src/web_interface/components/jinja_filter.py:143-145]()

### data_to_chart_limited

The primary chart generation filter that limits the number of displayed elements and aggregates remaining items into a "rest" category:

[src/web_interface/components/jinja_filter.py:123-134]()

The limit is read from configuration with a safety cap:

[src/web_interface/components/jinja_filter.py:136-141]()

The limiting logic aggregates excess items:

[src/web_interface/filter.py:265-272]()

### data_to_chart_with_value_percentage_pairs

Specialized chart filter that handles data with value and percentage pairs, used for statistics display:

[src/web_interface/filter.py:244-262]()

### Chart Helper Filters

| Filter | Purpose | Source |
|--------|---------|--------|
| `get_canvas_height` | Calculate canvas height based on dataset size | [src/web_interface/filter.py:275-276]() |
| `sort_chart_list_by_name` | Sort chart data alphabetically by label | [src/web_interface/filter.py:217-223]() |
| `sort_chart_list_by_value` | Sort chart data by value descending | [src/web_interface/filter.py:226-232]() |

Sources: [src/web_interface/components/jinja_filter.py:123-145](), [src/web_interface/filter.py:217-276](), [src/helperFunctions/web_interface.py:23-47]()

## Data Formatting Filters

Data formatting filters transform raw data types into human-readable representations suitable for display in the web interface.

### Numeric Formatting

| Filter | Purpose | Example | Source |
|--------|---------|---------|--------|
| `nice_number` | Format numbers with thousands separators | `1234` → `1,234` | [src/web_interface/filter.py:56-63]() |
| `number_format` (byte_number_filter) | Format byte counts as human-readable sizes | `1024` → `1.00 KiB` | [src/web_interface/filter.py:66-76]() |
| `nice_unix_time` | Convert Unix timestamp to datetime string | `1459427460` → `2016-03-31 12:31:00` | [src/web_interface/filter.py:175-183]() |
| `nice_time` | Format time using common_helper_filter.time_format | - | [src/web_interface/components/jinja_filter.py:186]() |

### String Formatting

| Filter | Purpose | Example | Source |
|--------|---------|---------|--------|
| `replace_underscore` | Replace underscores with spaces | `foo_bar` → `foo bar` | [src/web_interface/filter.py:87-88]() |
| `bytes_to_str` | Convert bytes to unicode string | `b'test'` → `'test'` | [src/web_interface/filter.py:83-84]() |
| `base64_encode` | Encode string as base64 | `b'test'` → `'dGVzdA=='` | [src/web_interface/filter.py:79-80]() |
| `str_to_hex` | Convert string to hex representation | `'abc'` → `'616263'` | [src/web_interface/filter.py:651-652]() |

### Special Data Formatting

**octal_to_readable**: Converts octal file permissions to readable format (e.g., `755` → `rwxr-xr-x`):

[src/web_interface/filter.py:620-625]()

Optionally includes file type information:

[src/web_interface/filter.py:642-648]()

**format_string_list_with_offset**: Formats lists of (offset, string) tuples with aligned columns:

[src/web_interface/filter.py:361-364]()

**decompress**: Decompresses base64-encoded zlib data:

[src/web_interface/filter.py:367-371]()

Sources: [src/web_interface/filter.py:40-88](), [src/web_interface/filter.py:175-183](), [src/web_interface/filter.py:361-371](), [src/web_interface/filter.py:620-652]()

## List and Collection Filters

These filters transform lists, sets, and dictionaries into HTML representations.

```mermaid
graph TB
    InputData["Input Data<br/>list, set, dict"]
    
    ListGroup["list_group<br/>Creates HTML ul/li"]
    ListGroupCollapse["list_group_collapse<br/>Creates collapsible list"]
    ListToLineBreak["list_to_line_break_string<br/>Joins with newlines"]
    NiceGeneric["nice_generic<br/>Auto-detects type"]
    
    HTMLList["HTML List<br/>ul.list-group"]
    CollapsibleHTML["Collapsible HTML<br/>with Bootstrap"]
    PlainText["Plain Text<br/>newline-separated"]
    
    InputData --> ListGroup
    InputData --> ListGroupCollapse
    InputData --> ListToLineBreak
    InputData --> NiceGeneric
    
    ListGroup --> HTMLList
    ListGroupCollapse --> CollapsibleHTML
    ListToLineBreak --> PlainText
    NiceGeneric --> HTMLList
    NiceGeneric --> PlainText
```

**List and Collection Transformation Options**

### list_group

Creates an unordered HTML list with Bootstrap styling:

[src/web_interface/filter.py:91-99]()

### list_group_collapse

Creates a collapsible list showing only the first item initially:

[src/web_interface/filter.py:102-114]()

Uses a randomly generated collapse ID to avoid conflicts:

[src/web_interface/filter.py:403-404]()

### List Manipulation Filters

| Filter | Purpose | Source |
|--------|---------|--------|
| `list_to_line_break_string` | Sort and join list with newlines | [src/web_interface/filter.py:134-136]() |
| `list_to_line_break_string_no_sort` | Join list with newlines without sorting | [src/web_interface/filter.py:139-142]() |
| `get_unique_keys_from_list_of_dicts` | Extract all unique keys from dict list | [src/web_interface/filter.py:374-379]() |
| `group_dict_list_by_key` | Group dictionaries by key value | [src/web_interface/filter.py:382-386]() |
| `sort_dict_list` (sort_dict_list_by_key) | Sort list of dicts by key | [src/web_interface/filter.py:530-531]() |

### generic_nice_representation

Auto-detects data type and applies appropriate formatting:

[src/web_interface/filter.py:40-53]()

Sources: [src/web_interface/filter.py:40-53](), [src/web_interface/filter.py:91-142](), [src/web_interface/filter.py:374-386](), [src/web_interface/filter.py:403-404](), [src/web_interface/filter.py:530-531]()

## Tag and Annotation Filters

FACT uses tags to highlight important analysis results. These filters render tags with appropriate colors and tooltips.

### render_analysis_tags

Renders analysis tags from plugin results with tooltips showing plugin name and tag key:

[src/web_interface/filter.py:298-316]()

Tags are sorted and support multiple colors from the `TagColor` enumeration:

[src/web_interface/filter.py:319-322]()

### render_fw_tags

Renders firmware-level tags (as opposed to analysis tags):

[src/web_interface/filter.py:290-295]()

Both tag rendering functions use the `generic_view/tags.html` template.

### Example Usage in Templates

In `show_analysis.html`, tags are displayed prominently in the header:

[src/web_interface/templates/show_analysis.html:75-77]()

Sources: [src/web_interface/filter.py:290-322](), [src/web_interface/templates/show_analysis.html:75-77]()

## Security and Vulnerability Filters

Specialized filters handle security-related data transformations.

### CVE and CWE Filters

| Filter | Purpose | Example | Source |
|--------|---------|---------|--------|
| `link_cve` (replace_cve_with_link) | Convert CVE IDs to NIST links | `CVE-2021-1234` → `<a href="...">CVE-2021-1234</a>` | [src/web_interface/filter.py:492-497]() |
| `link_cwe` (replace_cwe_with_link) | Convert CWE IDs to MITRE links | `CWE-79` → `<a href="...">CWE-79</a>` | [src/web_interface/filter.py:500-505]() |
| `fix_cwe` | Extract CWE number from description | `[CWE467] (Use of sizeof...)` → `467` | [src/web_interface/filter.py:325-329]() |
| `sort_cve` (sort_cve_results) | Sort CVE results by severity score | - | [src/web_interface/filter.py:508-520]() |

The CVE sorting uses a multi-key strategy prioritizing highest scores:

[src/web_interface/filter.py:512-520]()

### vulnerability_class

Maps vulnerability severity levels to Bootstrap CSS classes for color coding:

[src/web_interface/filter.py:332-341]()

| Severity | CSS Class | Visual Color |
|----------|-----------|--------------|
| high | danger | Red |
| medium | warning | Yellow |
| low | active | Blue |
| none | success | Green |

Sources: [src/web_interface/filter.py:325-341](), [src/web_interface/filter.py:492-520]()

## Text Highlighting and Formatting

### text_highlighter

Conditionally colors text based on content matching predefined lists:

[src/web_interface/filter.py:194-214]()

### infection_color

Specialized highlighter for malware detection results, coloring "clean" or 0 as green and everything else as red:

[src/web_interface/filter.py:186-191]()

### Specialized Content Filters

| Filter | Purpose | Source |
|--------|---------|--------|
| `hide_dts_binary_data` | Hides large binary chunks in device tree files | [src/web_interface/filter.py:543-546]() |
| `get_searchable_crypto_block` | Extracts longest contiguous crypto material block | [src/web_interface/filter.py:549-552]() |
| `as_ascii_table` | Formats dict as two-column ASCII table | [src/web_interface/filter.py:615-617]() |

Sources: [src/web_interface/filter.py:186-214](), [src/web_interface/filter.py:543-552](), [src/web_interface/filter.py:615-617]()

## Comparison and File Diff Filters

### render_changed_text_files

Recursively renders a nested dictionary of changed files as a collapsible tree structure with diff buttons:

[src/web_interface/filter.py:424-471]()

The structure groups files by directory:

[src/web_interface/filter.py:389-400]()

### version_links (create_firmware_version_links)

Creates links to different firmware versions, optionally preserving the selected analysis plugin:

[src/web_interface/filter.py:407-413]()

Sources: [src/web_interface/filter.py:389-413](), [src/web_interface/filter.py:424-471]()

## User Management Filters

### user_has_role

Checks if the current user has a specific role:

[src/web_interface/filter.py:348-349]()

### Sorting Functions

| Filter | Purpose | Source |
|--------|---------|--------|
| `sort_users` (sort_users_by_name) | Sort users alphabetically by email | [src/web_interface/filter.py:344-345]() |
| `sort_roles` (sort_roles_by_number_of_privileges) | Sort roles by privilege count | [src/web_interface/filter.py:352-358]() |
| `sort_privileges` | Sort privileges by number of associated roles | [src/web_interface/components/jinja_filter.py:212-214]() |

Sources: [src/web_interface/filter.py:344-358](), [src/web_interface/components/jinja_filter.py:212-214]()

## Specialized Analysis Filters

### IP Address Sorting

`sort_ip_list` sorts IP address lists correctly handling both IPv4 and IPv6:

[src/web_interface/filter.py:680-691]()

### Linter Issue Reformatting

`_linter_reformat_issues` groups linting issues by symbol type:

[src/web_interface/filter.py:534-540]()

### Version Compatibility

`version_is_compatible` checks semantic version compatibility with optional coercion:

[src/web_interface/filter.py:555-601]()

Sources: [src/web_interface/filter.py:534-540](), [src/web_interface/filter.py:555-601](), [src/web_interface/filter.py:680-691]()

## Usage in Templates

Filters are extensively used throughout templates to transform data for display.

### Example: Analysis Display

The `show_analysis.html` template demonstrates multiple filter uses:

**UID to HID conversion with root UID:**
[src/web_interface/templates/show_analysis.html:70]()

**Tag rendering:**
[src/web_interface/templates/show_analysis.html:76]()

### Filter Composition

Filters can be chained together. For example, converting UIDs to HIDs and then marking as safe HTML:

```jinja2
{{ firmware.uid | replace_uid_with_hid(root_uid=root_uid) | safe }}
```

### Accessing Filter Methods in Templates

Some filters require database access (HID conversion) while others are pure transformation functions. The `FilterClass` instance provides access to the database interface:

[src/web_interface/components/jinja_filter.py:30-33]()

Sources: [src/web_interface/templates/show_analysis.html:70-76](), [src/web_interface/components/jinja_filter.py:30-35]()

## Filter Registration Details

The complete filter registration occurs in `_setup_filters()`:

```mermaid
graph TB
    SetupFilters["_setup_filters()<br/>Line 147"]
    
    JinjaExt["Jinja Extensions<br/>jinja2.ext.do"]
    FilterDict["Filter Dictionary<br/>jinja_env.filters"]
    
    MethodFilters["FilterClass Methods<br/>replace_uid_with_hid<br/>nice_uid_list<br/>data_to_chart_*"]
    
    ModuleFilters["Module Functions<br/>filter.py functions<br/>web_interface.filter.*"]
    
    HelperFilters["Helper Functions<br/>time_format<br/>get_md5"]
    
    SetupFilters -->|"enables"| JinjaExt
    SetupFilters -->|"updates"| FilterDict
    
    FilterDict --> MethodFilters
    FilterDict --> ModuleFilters
    FilterDict --> HelperFilters
```

**Filter Registration Process**

The registration adds the `jinja2.ext.do` extension for statement-like operations:

[src/web_interface/components/jinja_filter.py:148]()

Then updates the filter dictionary with all filter functions:

[src/web_interface/components/jinja_filter.py:149-225]()

### Filter Categories in Registration

The filters are organized by functionality:

1. **Type checking and conversion**: `all_items_equal`, `is_list`, `to_set`, `is_text_file_or_image`
2. **UID/HID transformation**: `replace_uid_*`, `nice_uid_list`, `uids_to_link`
3. **Chart generation**: `data_to_chart*`, `get_canvas_height`
4. **Formatting**: `nice_*`, `number_format`, `format_*`
5. **List operations**: `list_group*`, `list_to_line_break_string*`, `sort_*`
6. **Security**: `link_cve`, `link_cwe`, `vulnerability_class`, `user_has_role`
7. **Text operations**: `text_highlighter`, `infection_color`, `render_*`
8. **Specialized**: `decompress`, `regex_meta`, `hide_dts_binary_data`

Sources: [src/web_interface/components/jinja_filter.py:147-225]()

## Testing

Filter functionality is extensively tested in the test suite.

### Unit Tests

Filter tests verify correct transformation behavior:

[src/test/unit/web_interface/test_filter.py:14-19]()

[src/test/unit/web_interface/test_filter.py:47-57]()

### Integration Tests

Integration tests verify filters work correctly within the Flask app context:

[src/test/unit/web_interface/test_app_jinja_filter.py:13-19]()

The tests use a fixture to create a `FilterClass` instance with a test database:

[src/test/unit/web_interface/test_app_jinja_filter.py:7-9]()

Sources: [src/test/unit/web_interface/test_filter.py:1-583](), [src/test/unit/web_interface/test_app_jinja_filter.py:1-38]()

---

# Page: Comparison Interface

# Comparison Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test/acceptance/test_io_routes.py](src/test/acceptance/test_io_routes.py)
- [src/test/unit/web_interface/test_app_compare.py](src/test/unit/web_interface/test_app_compare.py)
- [src/test/unit/web_interface/test_app_comparison_text_files.py](src/test/unit/web_interface/test_app_comparison_text_files.py)
- [src/web_interface/components/ajax_routes.py](src/web_interface/components/ajax_routes.py)
- [src/web_interface/components/compare_routes.py](src/web_interface/components/compare_routes.py)
- [src/web_interface/components/database_routes.py](src/web_interface/components/database_routes.py)
- [src/web_interface/components/io_routes.py](src/web_interface/components/io_routes.py)
- [src/web_interface/components/miscellaneous_routes.py](src/web_interface/components/miscellaneous_routes.py)
- [src/web_interface/components/statistic_routes.py](src/web_interface/components/statistic_routes.py)

</details>



## Purpose and Scope

This page documents the **Comparison Interface** component of FACT's web frontend, which enables users to compare multiple firmware images or files side-by-side. The comparison system provides both firmware-level comparison through analysis plugins and file-level text diff functionality. This page covers the web interface routes, session management for comparison baskets, and result display mechanisms.

For information about the backend comparison processing and plugin execution, see [Comparison System](#5.4). For database operations related to storing and retrieving comparison results, see [Database Interfaces](#6.2).

**Sources:** [src/web_interface/components/compare_routes.py:1-239]()

---

## High-Level Comparison Workflow

The comparison process follows a multi-step workflow involving user interaction, task submission, backend processing, and result display.

### Comparison Process Flow

```mermaid
sequenceDiagram
    participant User
    participant CompareRoutes
    participant Session
    participant InterCom
    participant ComparisonScheduler
    participant ComparisonDB
    
    User->>CompareRoutes: Add firmware/file to basket
    CompareRoutes->>Session: Store in uids_for_comparison dict
    Session-->>User: Show "Added to basket" notification
    
    User->>CompareRoutes: Repeat for 2+ items
    CompareRoutes->>Session: Update uids_for_comparison
    
    User->>CompareRoutes: Click "Start Comparison"
    CompareRoutes->>Session: Get uids_for_comparison
    CompareRoutes->>CompareRoutes: Convert to comparison_id (uid1;uid2;...)
    CompareRoutes->>InterCom: add_compare_task(comparison_id, force)
    CompareRoutes-->>User: Redirect to wait page
    
    InterCom->>ComparisonScheduler: Queue comparison task
    ComparisonScheduler->>ComparisonScheduler: Execute comparison plugins
    ComparisonScheduler->>ComparisonDB: Store comparison result
    
    User->>CompareRoutes: Poll/refresh compare result page
    CompareRoutes->>ComparisonDB: get_comparison_result(comparison_id)
    alt Result ready
        ComparisonDB-->>CompareRoutes: Return comparison result
        CompareRoutes-->>User: Render comparison view
    else Not ready
        ComparisonDB-->>CompareRoutes: Return None
        CompareRoutes-->>User: Show wait page
    end
```

**Sources:** [src/web_interface/components/compare_routes.py:76-95](), [src/web_interface/components/compare_routes.py:32-53]()

---

## Session-Based Comparison Basket

The comparison basket is implemented using Flask sessions to maintain state across HTTP requests. The basket stores a dictionary mapping file/firmware UIDs to their root firmware UIDs.

### Session Storage Structure

| Session Key | Type | Description |
|-------------|------|-------------|
| `uids_for_comparison` | `dict[str, str \| None]` | Maps file UID (key) to root firmware UID (value) |

The basket maintains parent-child relationships where:
- **Key**: The UID of the file or firmware being compared
- **Value**: The UID of the root firmware containing that file (or `None` if the item itself is firmware)

### Basket Management Functions

```mermaid
graph TB
    subgraph "Session Management"
        GetBasket["get_comparison_uid_dict_from_session()<br/>Returns dict from session"]
    end
    
    subgraph "Routes That Modify Basket"
        AddRoute["/comparison/add/&lt;uid&gt;<br/>add_to_compare_basket()"]
        RemoveRoute["/comparison/remove/&lt;compare_uid&gt;<br/>remove_from_compare_basket()"]
        RemoveAllRoute["/comparison/remove_all/&lt;uid&gt;<br/>remove_all_from_compare_basket()"]
        TextCompare["/comparison/text_files<br/>start_text_file_comparison()"]
    end
    
    GetBasket --> AddRoute
    GetBasket --> RemoveRoute
    GetBasket --> RemoveAllRoute
    GetBasket --> TextCompare
    
    AddRoute -->|"basket[uid] = root_uid"| SessionUpdate["session.modified = True"]
    RemoveRoute -->|"basket.pop(uid)"| SessionUpdate
    RemoveAllRoute -->|"basket.clear()"| SessionUpdate
    TextCompare -->|"basket.clear() after use"| SessionUpdate
```

**Sources:** [src/web_interface/components/compare_routes.py:233-238](), [src/web_interface/components/compare_routes.py:126-152]()

### Implementation: `get_comparison_uid_dict_from_session()`

The function ensures the session dictionary is always properly initialized:

```python
def get_comparison_uid_dict_from_session():
    # session['uids_for_comparison'] is a dictionary where keys are FileObject-
    # uids and values are the root FirmwareObject of the corresponding key
    if 'uids_for_comparison' not in session or not isinstance(session['uids_for_comparison'], dict):
        session['uids_for_comparison'] = {}
    return session['uids_for_comparison']
```

**Sources:** [src/web_interface/components/compare_routes.py:233-238]()

---

## Core Comparison Routes

The `CompareRoutes` class in [src/web_interface/components/compare_routes.py]() implements all comparison-related HTTP endpoints.

### Route Architecture

```mermaid
graph TB
    subgraph "CompareRoutes Class"
        ShowCompare["/compare/&lt;compare_id&gt; GET<br/>show_compare_result()"]
        StartCompare["/compare GET<br/>start_compare()"]
        BrowseCompares["/database/browse_compare GET<br/>browse_comparisons()"]
        AddBasket["/comparison/add/&lt;uid&gt; GET<br/>add_to_compare_basket()"]
        RemoveBasket["/comparison/remove/&lt;uid&gt; GET<br/>remove_from_compare_basket()"]
        RemoveAll["/comparison/remove_all/&lt;uid&gt; GET<br/>remove_all_from_compare_basket()"]
        TextStart["/comparison/text_files GET<br/>start_text_file_comparison()"]
        TextShow["/comparison/text_files/&lt;uid1&gt;/&lt;uid2&gt; GET<br/>compare_text_files()"]
    end
    
    subgraph "Database Interfaces"
        ComparisonDB["ComparisonDbInterface<br/>comparison_db"]
        FrontendDB["FrontEndDbInterface<br/>frontend_db"]
    end
    
    subgraph "InterCom"
        InterComFE["InterComFrontEndBinding<br/>intercom"]
    end
    
    ShowCompare --> ComparisonDB
    StartCompare --> ComparisonDB
    StartCompare --> InterComFE
    BrowseCompares --> ComparisonDB
    TextShow --> FrontendDB
    TextShow --> InterComFE
```

**Sources:** [src/web_interface/components/compare_routes.py:28-206]()

### Main Comparison Routes

| Route | Method | Function | Privilege Required | Description |
|-------|--------|----------|-------------------|-------------|
| `/compare/<compare_id>` | GET | `show_compare_result()` | `compare` | Display comparison results |
| `/compare` | GET | `start_compare()` | `submit_analysis` | Initiate comparison from basket |
| `/database/browse_compare` | GET | `browse_comparisons()` | `compare` | Browse historical comparisons |
| `/comparison/add/<uid>` | GET | `add_to_compare_basket()` | `submit_analysis` | Add item to basket |
| `/comparison/remove/<compare_uid>` | GET | `remove_from_compare_basket()` | `submit_analysis` | Remove item from basket |
| `/comparison/remove_all/<uid>` | GET | `remove_all_from_compare_basket()` | `submit_analysis` | Clear entire basket |

**Sources:** [src/web_interface/components/compare_routes.py:32-152]()

---

## Starting a Comparison

The comparison initiation process converts basket contents into a comparison task and submits it to the backend.

### Start Comparison Logic: `start_compare()`

```mermaid
flowchart TD
    Start["start_compare() called"] --> GetBasket["Get uids_for_comparison<br/>from session"]
    GetBasket --> CheckCount{"len(uid_dict) >= 2?"}
    CheckCount -->|No| Error1["Render error:<br/>'No UIDs found'"]
    CheckCount -->|Yes| ConvertID["convert_uid_list_to_compare_id()<br/>Creates 'uid1;uid2;uid3'"]
    ConvertID --> ClearSession["session['uids_for_comparison'] = None"]
    ClearSession --> CheckForce{"request.args.get('force_recompare')?"}
    CheckForce -->|Yes| SetRedo["redo = True"]
    CheckForce -->|No| SetRedo2["redo = None"]
    SetRedo --> CheckExists
    SetRedo2 --> CheckExists
    CheckExists["comparison_db.objects_exist(comparison_id)?"]
    CheckExists -->|No| Error2["Render error:<br/>'Not all UIDs in DB'"]
    CheckExists -->|Yes| CheckCached{"!redo AND<br/>comparison_db.comparison_exists()?"}
    CheckCached -->|Yes| Redirect1["Redirect to show_compare_result"]
    CheckCached -->|No| SubmitTask["intercom.add_compare_task(<br/>comparison_id, force=redo)"]
    SubmitTask --> ShowWait["Render wait.html<br/>with comparison_id"]
```

**Sources:** [src/web_interface/components/compare_routes.py:76-95]()

### Comparison ID Format

The comparison ID is a semicolon-delimited string of UIDs:
- **Format**: `uid1;uid2;uid3;...`
- **Ordering**: Consistent ordering ensures cache hits for identical comparison sets
- **Normalization**: `normalize_compare_id()` sorts UIDs to create canonical form

**Sources:** [helperFunctions/data_conversion.py]() (imported at [src/web_interface/components/compare_routes.py:9-13]())

---

## Displaying Comparison Results

The result display system integrates plugin-specific views and general comparison data.

### Result Display Architecture: `show_compare_result()`

```mermaid
flowchart TD
    ShowResult["show_compare_result(compare_id)"] --> Normalize["normalize_compare_id()<br/>Ensures canonical form"]
    Normalize --> CheckExists["comparison_db.objects_exist()?"]
    CheckExists -->|No| Error["Render error.html:<br/>'Not all UIDs found in DB'"]
    CheckExists -->|Yes| GetResult["result = comparison_db.get_comparison_result()"]
    GetResult --> CheckReady{"result is not None?"}
    CheckReady -->|No| Wait["Render wait.html<br/>Comparison still processing"]
    CheckReady -->|Yes| ProcessResult["Process result data"]
    
    ProcessResult --> GetIDA["_create_ida_download_if_existing()<br/>Check for IDA plugin result"]
    ProcessResult --> ConvertList["convert_compare_id_to_list()<br/>Extract UIDs from ID"]
    ProcessResult --> GetViews["_get_compare_plugin_views()<br/>Load plugin templates"]
    ProcessResult --> FillEmpty["_fill_in_empty_fields()<br/>Ensure all UIDs have entries"]
    
    GetIDA --> Render
    ConvertList --> Render
    GetViews --> BuildView["_get_compare_view()<br/>Merge plugin views into template"]
    FillEmpty --> Render
    BuildView --> Render["render_template_string(<br/>compare_view, result, ...)"]
```

**Sources:** [src/web_interface/components/compare_routes.py:32-53]()

### Plugin View Integration

Comparison plugins can provide custom HTML templates for their results. The system dynamically inserts these views into the main comparison template.

```mermaid
graph TB
    subgraph "Template Assembly Process"
        BaseTemplate["compare.html<br/>Base comparison template"]
        PluginViews["Plugin-specific view templates<br/>From template_db.get_view(plugin_name)"]
        MergeViews["_add_plugin_views_to_compare_view()<br/>Inserts plugin views at marker"]
        FinalView["Complete comparison view<br/>with all plugin sections"]
    end
    
    BaseTemplate --> MergeViews
    PluginViews --> MergeViews
    MergeViews --> FinalView
    
    subgraph "View Insertion Mechanism"
        Marker["{# individual plugin views #}<br/>Insertion marker in template"]
        IfCase["{% elif plugin == 'plugin_name' %}<br/>Conditional block for each plugin"]
    end
    
    MergeViews --> Marker
    Marker --> IfCase
```

The insertion logic creates conditional blocks for each plugin:

```
{% elif plugin == 'File_Coverage' %}
[File_Coverage view content]
{% elif plugin == 'Software_Components' %}
[Software_Components view content]
```

**Sources:** [src/web_interface/components/compare_routes.py:63-74](), [src/web_interface/components/compare_routes.py:208-230]()

### Empty Field Handling

The `_fill_in_empty_fields()` method ensures all compared UIDs have entries in the result dictionary, even if they lack data for certain fields. This prevents template rendering errors.

```python
def _fill_in_empty_fields(result, compare_id):
    compare_uids = compare_id.split(';')
    for key in result['general']:
        for uid in compare_uids:
            if uid not in result['general'][key]:
                result['general'][key][uid] = ''
```

**Sources:** [src/web_interface/components/compare_routes.py:55-61]()

---

## Text File Comparison

FACT provides specialized functionality for comparing text files using unified diff format.

### Text File Comparison Workflow

```mermaid
sequenceDiagram
    participant User
    participant StartTextCompare["start_text_file_comparison()"]
    participant Session
    participant CompareTextFiles["compare_text_files()"]
    participant FrontendDB
    participant InterCom
    
    User->>StartTextCompare: GET /comparison/text_files
    StartTextCompare->>Session: Get uids_for_comparison
    StartTextCompare->>StartTextCompare: Validate exactly 2 files
    alt Not exactly 2 files
        StartTextCompare-->>User: Error message
    else Exactly 2 files
        StartTextCompare->>Session: Clear basket
        StartTextCompare-->>User: Redirect to compare_text_files(uid1, uid2)
    end
    
    User->>CompareTextFiles: GET /comparison/text_files/uid1/uid2
    CompareTextFiles->>FrontendDB: get_object(uid1)
    CompareTextFiles->>FrontendDB: get_object(uid2)
    CompareTextFiles->>CompareTextFiles: Check file_type analysis complete
    CompareTextFiles->>CompareTextFiles: Validate both are text/* mimetypes
    alt Invalid mimetypes
        CompareTextFiles-->>User: Error message
    else Valid text files
        CompareTextFiles->>InterCom: get_file_diff((uid1, uid2))
        InterCom-->>CompareTextFiles: Unified diff string
        CompareTextFiles-->>User: Render text_files.html with diff
    end
```

**Sources:** [src/web_interface/components/compare_routes.py:154-196]()

### Validation Requirements

The text file comparison enforces strict validation:

1. **Exactly 2 files**: The basket must contain precisely two items
2. **MIME type analysis complete**: Both files must have finished `file_type` analysis
3. **Text MIME types**: Both files must have MIME types starting with `text/`

### FileDiffData Structure

The comparison function uses a named tuple to organize file metadata:

```python
class FileDiffData(NamedTuple):
    uid: str          # File UID
    mime: str         # MIME type from file_type analysis
    fw_hid: str       # Human-readable ID of parent firmware
```

**Sources:** [src/web_interface/components/compare_routes.py:22-26]()

### Text Comparison Display

The diff output is rendered in `text_files.html` template with:
- Side-by-side headers showing parent firmware HIDs
- Syntax-highlighted unified diff format
- Interactive scrolling and line numbers

**Sources:** [src/web_interface/components/compare_routes.py:194-196]()

---

## AJAX Endpoints for Comparison

The comparison interface uses AJAX to dynamically load file tree data for compared firmwares.

### AJAX Tree Loading for Comparisons

```mermaid
graph LR
    subgraph "AjaxRoutes Endpoints"
        TreeChildren["/compare/ajax_tree/&lt;compare_id&gt;/&lt;root_uid&gt;/&lt;uid&gt; GET<br/>ajax_get_tree_children()"]
        CommonFiles["/compare/ajax_common_files/&lt;compare_id&gt;/&lt;feature_id&gt; GET<br/>ajax_get_common_files_for_compare()"]
    end
    
    subgraph "Exclusive File Filtering"
        GetExclusive["_get_exclusive_files(compare_id, root_uid)<br/>Gets files unique to one firmware"]
        ComparisonDB["comparison_db.get_exclusive_files()"]
        GetExclusive --> ComparisonDB
    end
    
    subgraph "Tree Generation"
        GenTree["_generate_file_tree(root_uid, uid, whitelist)<br/>Builds filtered tree"]
        FrontendDB["frontend_db.generate_file_tree_nodes_for_uid_list()"]
        GenTree --> FrontendDB
    end
    
    TreeChildren --> GetExclusive
    TreeChildren --> GenTree
    CommonFiles --> ComparisonDB
```

**Sources:** [src/web_interface/components/ajax_routes.py:29-74]()

### Exclusive File Display

When displaying comparison results, the file tree can be filtered to show only files exclusive to one firmware. This helps identify differences between compared items.

The `ajax_get_tree_children()` route accepts a `compare_id` parameter and uses it to retrieve exclusive files:

```python
def ajax_get_tree_children(self, uid, root_uid=None, compare_id=None):
    root_uid, compare_id = none_to_none(root_uid), none_to_none(compare_id)
    exclusive_files = self._get_exclusive_files(compare_id, root_uid)
    tree = self._generate_file_tree(root_uid, uid, exclusive_files)
    children = [convert_to_jstree_node(child_node) for child_node in tree.get_list_of_child_nodes()]
    return jsonify(children)
```

**Sources:** [src/web_interface/components/ajax_routes.py:29-42]()

---

## Browse Comparison History

The system maintains a history of all comparison results for later review.

### Browse Comparisons: `browse_comparisons()`

```mermaid
flowchart TD
    BrowseComp["browse_comparisons()"] --> ExtractPage["extract_pagination_from_request()<br/>Get page number and items per page"]
    ExtractPage --> CalcOffset["Calculate offset = per_page * (page - 1)"]
    CalcOffset --> Query["comparison_db.page_comparison_results(<br/>skip=offset, limit=per_page)"]
    Query --> GetTotal["comparison_db.get_total_number_of_results()"]
    GetTotal --> BuildPagination["get_pagination(page, per_page, total)"]
    BuildPagination --> Render["render_template('database/compare_browse.html')"]
```

The browse interface displays:
- **Comparison ID**: Semicolon-delimited UID list
- **Timestamp**: When comparison was performed
- **Firmware names**: Human-readable names of compared items
- **Link to results**: Direct navigation to comparison view

**Sources:** [src/web_interface/components/compare_routes.py:104-124]()

---

## Integration with Backend Comparison System

The frontend comparison interface communicates with the backend through the InterCom system.

### Task Submission Flow

```mermaid
graph TB
    subgraph "Frontend (CompareRoutes)"
        StartComp["start_compare()"]
        InterComFE["intercom.add_compare_task(comparison_id, force)"]
    end
    
    subgraph "InterCom Layer"
        RedisQueue["Redis Queue<br/>comparison_tasks"]
        TaskMessage["Task Message:<br/>{comparison_id, force_recompute}"]
    end
    
    subgraph "Backend"
        CompSched["ComparisonScheduler<br/>Processes comparison tasks"]
        CompPlugins["Comparison Plugins<br/>Generate comparison data"]
        CompDB["ComparisonDbInterface<br/>Store results"]
    end
    
    StartComp --> InterComFE
    InterComFE --> RedisQueue
    RedisQueue --> TaskMessage
    TaskMessage --> CompSched
    CompSched --> CompPlugins
    CompPlugins --> CompDB
    
    CompDB -.->|"Results available"| ShowComp["show_compare_result()"]
```

**Sources:** [src/web_interface/components/compare_routes.py:94]()

### Force Recompare

The `force_recompare` parameter bypasses cached comparison results and triggers a fresh comparison:

- **When set**: Backend recomputes comparison even if results exist
- **Use case**: Plugin versions updated, algorithm improvements, or debugging
- **Access**: Added via query parameter `?force_recompare=true`

**Sources:** [src/web_interface/components/compare_routes.py:85]()

---

## Special Features

### IDA Download Link

If a comparison includes results from the `Ida_Diff_Highlighting` plugin, a download link is automatically generated for the IDA database file.

```python
def _create_ida_download_if_existing(result, compare_id):
    if isinstance(result, dict) and result.get('plugins', {}).get('Ida_Diff_Highlighting', {}).get('idb_binary'):
        return f'/ida-download/{compare_id}'
    return None
```

The IDA download route (`/ida-download/<compare_id>`) serves the binary IDB file directly from the comparison result.

**Sources:** [src/web_interface/components/compare_routes.py:97-101](), [src/web_interface/components/io_routes.py:93-102]()

### Comparison Wait Page

While the backend processes a comparison, users are shown a wait page that can:
- Display the comparison ID
- Provide auto-refresh functionality (implementation in template)
- Show progress indicators

**Sources:** [src/web_interface/components/compare_routes.py:41](), [src/web_interface/components/compare_routes.py:95]()

---

## Testing

The comparison interface includes comprehensive unit and acceptance tests.

### Test Coverage

| Test File | Purpose |
|-----------|---------|
| `test_app_compare.py` | Tests basket operations, comparison initiation, result display |
| `test_app_comparison_text_files.py` | Tests text file diff functionality, validation, error handling |
| `test_io_routes.py` | Tests IDA download route |

### Key Test Scenarios

1. **Adding to basket**: Verifies session storage of UIDs
2. **Multiple additions**: Tests handling multiple items in basket
3. **Starting comparison**: Validates task submission to InterCom
4. **Force recompare**: Ensures force flag is correctly passed
5. **Empty basket error**: Tests validation when basket has < 2 items
6. **Result display**: Verifies rendering of comparison results
7. **Text file comparison**: Tests MIME type validation and diff generation
8. **Wrong MIME type**: Ensures error on non-text file comparison
9. **Analysis not finished**: Tests error when `file_type` analysis incomplete

**Sources:** [src/test/unit/web_interface/test_app_compare.py:1-50](), [src/test/unit/web_interface/test_app_comparison_text_files.py:1-66](), [src/test/acceptance/test_io_routes.py:37-57]()

---

## Summary

The Comparison Interface provides a comprehensive system for comparing firmware images and files in FACT:

- **Session-based basket**: Maintains comparison selections across requests
- **Flexible comparison**: Supports 2+ firmware/file comparisons
- **Plugin extensibility**: Dynamically loads plugin-specific views
- **Text diff support**: Specialized handling for text file comparisons
- **Result persistence**: Stores and browses historical comparisons
- **AJAX loading**: Dynamic file tree loading with exclusive file filtering
- **Backend integration**: Seamless task submission through InterCom

The modular design separates concerns between route handling, session management, database operations, and result rendering, making the system maintainable and extensible for new comparison types and visualization methods.

---

# Page: AJAX and Dynamic Content

# AJAX and Dynamic Content

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test/acceptance/test_io_routes.py](src/test/acceptance/test_io_routes.py)
- [src/test/unit/web_interface/test_app_compare.py](src/test/unit/web_interface/test_app_compare.py)
- [src/test/unit/web_interface/test_app_comparison_text_files.py](src/test/unit/web_interface/test_app_comparison_text_files.py)
- [src/web_interface/components/ajax_routes.py](src/web_interface/components/ajax_routes.py)
- [src/web_interface/components/compare_routes.py](src/web_interface/components/compare_routes.py)
- [src/web_interface/components/database_routes.py](src/web_interface/components/database_routes.py)
- [src/web_interface/components/io_routes.py](src/web_interface/components/io_routes.py)
- [src/web_interface/components/miscellaneous_routes.py](src/web_interface/components/miscellaneous_routes.py)
- [src/web_interface/components/statistic_routes.py](src/web_interface/components/statistic_routes.py)

</details>



## Purpose and Scope

This page documents the AJAX endpoints and dynamic content loading mechanisms in FACT's web interface. AJAX (Asynchronous JavaScript and XML) endpoints allow the frontend to load content dynamically without full page reloads, improving user experience for large datasets and interactive features.

For information about the overall web interface architecture and route components, see [Web Interface Architecture and Routes](#4.1). For details on the template system that consumes AJAX data, see [Jinja Filters and Data Transformation](#4.5).

## Overview

FACT implements AJAX functionality through the `AjaxRoutes` component class, which provides endpoints for:

- **File tree loading**: Lazy loading of nested file structures in jsTree format
- **Binary preview**: On-demand loading of file contents (text, images, hex dumps)
- **Summary aggregation**: Dynamic loading of analysis summaries for included files
- **System monitoring**: Real-time updates of system health and analysis status
- **Comparison support**: Loading common files and comparison data

All AJAX endpoints return JSON responses (using `jsonify()`) or HTML fragments (using `render_template()`) that are consumed by client-side JavaScript.

```mermaid
graph TB
    subgraph "Client-Side JavaScript"
        jsTree["jsTree Plugin<br/>(file hierarchies)"]
        StatsPoller["Stats Polling<br/>(system health)"]
        BinaryViewer["Binary Viewer<br/>(file previews)"]
        SummaryLoader["Summary Loader<br/>(analysis data)"]
    end
    
    subgraph "AjaxRoutes Component"
        TreeChildren["/ajax_tree/{uid}/{root_uid}<br/>ajax_get_tree_children"]
        TreeRoot["/ajax_root/{uid}/{root_uid}<br/>ajax_get_tree_root"]
        Binary["/ajax_get_binary/{mime}/{uid}<br/>ajax_get_binary"]
        HexPreview["/ajax_get_hex_preview/{uid}/{offset}/{length}<br/>ajax_get_hex_preview"]
        Summary["/ajax_get_summary/{uid}/{analysis}<br/>ajax_get_summary"]
        SystemStats["/ajax/stats/system<br/>get_system_stats"]
        HealthUpdate["/ajax/system_health<br/>get_system_health_update"]
        CancelAnalysis["/ajax/cancel_analysis/{root_uid}<br/>cancel_analysis"]
    end
    
    subgraph "Backend Data Access"
        FrontendDB["FrontEndDbInterface<br/>(read operations)"]
        InterCom["InterComFrontEndBinding<br/>(binary retrieval)"]
        StatsViewer["StatsDbViewer<br/>(statistics)"]
        StatusModule["AnalysisStatusInterface<br/>(analysis status)"]
    end
    
    jsTree -->|"GET requests"| TreeChildren
    jsTree -->|"GET requests"| TreeRoot
    BinaryViewer -->|"GET requests"| Binary
    BinaryViewer -->|"GET requests"| HexPreview
    SummaryLoader -->|"GET requests"| Summary
    StatsPoller -->|"GET requests"| SystemStats
    StatsPoller -->|"GET requests"| HealthUpdate
    
    TreeChildren --> FrontendDB
    TreeRoot --> FrontendDB
    Binary --> InterCom
    HexPreview --> InterCom
    Summary --> FrontendDB
    SystemStats --> StatsViewer
    SystemStats --> StatusModule
    HealthUpdate --> StatsViewer
    HealthUpdate --> StatusModule
    CancelAnalysis --> InterCom
```

**Sources**: [src/web_interface/components/ajax_routes.py:1-157]()

## AjaxRoutes Component Class

The `AjaxRoutes` class inherits from `ComponentBase` and implements all AJAX endpoints. Each endpoint is decorated with `@roles_accepted` to enforce privilege checking and `@AppRoute` to register the route.

### Component Structure

| Endpoint Pattern | Method | Purpose | Return Type |
|-----------------|--------|---------|-------------|
| `/ajax_tree/<uid>/<root_uid>` | `ajax_get_tree_children` | Load child nodes for file tree | JSON (jsTree nodes) |
| `/ajax_root/<uid>/<root_uid>` | `ajax_get_tree_root` | Load root node for file tree | JSON (jsTree node) |
| `/ajax_get_binary/<mime>/<uid>` | `ajax_get_binary` | Preview file contents | HTML fragment |
| `/ajax_get_hex_preview/<uid>/<offset>/<length>` | `ajax_get_hex_preview` | Load hex dump at offset | HTML fragment |
| `/ajax_get_summary/<uid>/<analysis>` | `ajax_get_summary` | Load analysis summary | HTML fragment |
| `/ajax/stats/system` | `get_system_stats` | Get current system stats | JSON |
| `/ajax/system_health` | `get_system_health_update` | Get system health data | JSON |
| `/ajax/cancel_analysis/<root_uid>` | `cancel_analysis` | Cancel running analysis | Empty response |

**Sources**: [src/web_interface/components/ajax_routes.py:27-157]()

## File Tree Operations

The file tree AJAX endpoints enable lazy loading of file hierarchies in the analysis view. Instead of loading the entire file tree at once (which could contain thousands of files), the tree is loaded incrementally as users expand nodes.

### Tree Children Loading

```mermaid
graph LR
    UserExpand["User expands<br/>tree node"] --> Request["GET /ajax_tree/{uid}/{root_uid}"]
    Request --> GetChildren["ajax_get_tree_children()"]
    GetChildren --> CheckExclusive["_get_exclusive_files()<br/>(for comparisons)"]
    CheckExclusive --> GenerateTree["_generate_file_tree()"]
    GenerateTree --> QueryDB["frontend_db.get_object(uid)<br/>frontend_db.generate_file_tree_nodes_for_uid_list()"]
    QueryDB --> Convert["convert_to_jstree_node()<br/>(for each child)"]
    Convert --> ReturnJSON["jsonify(children)"]
```

The `ajax_get_tree_children()` method handles requests to load child nodes:

1. **Determine context**: Check if this is a comparison view (needs exclusive files filter)
2. **Retrieve children**: Query the database for child UIDs included in the parent
3. **Generate nodes**: Create `FileTreeNode` objects with metadata (size, mime type, etc.)
4. **Convert format**: Transform to jsTree-compatible JSON format
5. **Filter whitelist**: Apply exclusive files filter if in comparison mode

**Sources**: [src/web_interface/components/ajax_routes.py:28-56]()

### Tree Root Loading

The root node is loaded separately to initialize the tree structure:

```python
# Endpoint: /ajax_root/<uid>/<root_uid>
def ajax_get_tree_root(self, uid, root_uid):
    root = []
    with get_shared_session(self.db.frontend) as frontend_db:
        for node in frontend_db.generate_file_tree_level(uid, root_uid):
            root = [convert_to_jstree_node(node)]
    root = remove_virtual_path_from_root(root)
    return jsonify(root)
```

The root is processed through `remove_virtual_path_from_root()` to strip the virtual filesystem prefix, leaving only the actual file paths visible to the user.

**Sources**: [src/web_interface/components/ajax_routes.py:58-66]()

### Comparison Tree Variations

When loading file trees in comparison views, the endpoint accepts a `compare_id` parameter:

```
/compare/ajax_tree/<compare_id>/<root_uid>/<uid>
```

This variant calls `_get_exclusive_files()` to retrieve files that are unique to specific firmware in the comparison, ensuring the tree only shows relevant files.

**Sources**: [src/web_interface/components/ajax_routes.py:30-31](), [src/web_interface/components/ajax_routes.py:38-41]()

## Binary and File Preview

AJAX endpoints provide on-demand file content previews without downloading the entire file. The system adapts the preview format based on MIME type.

### Binary Preview by MIME Type

```mermaid
graph TB
    Request["GET /ajax_get_binary/{mime_type}/{uid}"]
    Request --> GetBinary["ajax_get_binary()"]
    GetBinary --> InterCom["intercom.get_binary_and_filename(uid)"]
    InterCom --> CheckMime{"MIME type?"}
    
    CheckMime -->|"text/*"| TextPreview["bytes_to_str_filter()<br/>Return in &lt;pre&gt; tag"]
    CheckMime -->|"image/*"| ImagePreview["encode_base64_filter()<br/>Return as &lt;img&gt; data URI"]
    CheckMime -->|"other"| NullReturn["Return None"]
    
    TextPreview --> HTMLFragment["HTML fragment"]
    ImagePreview --> HTMLFragment
```

The `ajax_get_binary()` method determines preview format based on MIME type:

- **Text files** (`is_text_file()`): Rendered as HTML-escaped text in a `<pre>` tag with word wrapping
- **Image files** (`is_image()`): Rendered as Base64-encoded data URI in an `<img>` tag
- **Other types**: Returns `None`, preventing preview

**Sources**: [src/web_interface/components/ajax_routes.py:94-107]()

### Hex Dump Preview

For binary files or large files, hex dumps are loaded with pagination support:

```
GET /ajax_get_hex_preview/<uid>/<offset>/<length>
```

The implementation:
1. Calls `intercom.peek_in_binary(uid, offset, length)` to retrieve a partial binary slice
2. Uses `preview_data_as_hex()` to format the binary data as a hex dump with ASCII representation
3. Returns the formatted hex dump in a `<pre>` tag

This allows users to view specific portions of large binary files without loading the entire file into memory.

**Sources**: [src/web_interface/components/ajax_routes.py:109-114]()

## Summary Aggregation

Analysis summaries aggregate results from all files included in a firmware. These summaries are loaded dynamically to avoid blocking the initial page load.

### Summary Loading Flow

```mermaid
sequenceDiagram
    participant User
    participant JavaScript
    participant Endpoint as /ajax_get_summary/{uid}/{analysis}
    participant FrontendDB
    participant Template as summary.html
    
    User->>JavaScript: Click on analysis plugin tab
    JavaScript->>Endpoint: GET request with UID and plugin name
    Endpoint->>FrontendDB: get_object(uid, analysis_filter)
    FrontendDB-->>Endpoint: FileObject with analysis
    Endpoint->>FrontendDB: get_summary(firmware, analysis)
    FrontendDB-->>Endpoint: summary_of_included_files dict
    Endpoint->>Template: render_template('summary.html', ...)
    Template-->>Endpoint: HTML fragment
    Endpoint-->>JavaScript: HTML response
    JavaScript->>User: Update DOM with summary
```

The `ajax_get_summary()` method:
1. Retrieves the file object with the specified analysis filter
2. Calls `frontend_db.get_summary()` to aggregate analysis results across all included files
3. Determines the root UID (either the object itself if firmware, or its parent)
4. Renders the `summary.html` template with the aggregated data

**Summary Data Structure**: The summary is a dictionary where keys are analysis result values and values are lists of file UIDs that have that result. For example:
```python
{
    'ELF 32-bit LSB': ['uid1', 'uid2', ...],
    'ELF 64-bit LSB': ['uid3', 'uid4', ...],
}
```

**Sources**: [src/web_interface/components/ajax_routes.py:116-128]()

## System Monitoring Endpoints

AJAX endpoints provide real-time system health and workload information for the status dashboard and home page.

### System Statistics

```
GET /ajax/stats/system
```

Returns JSON with current system metrics:
```json
{
    "backend_cpu_percentage": "23.5%",
    "number_of_running_analyses": 5
}
```

The endpoint retrieves:
- **Backend CPU usage**: From `db.stats_viewer.get_statistic('backend')['system']['cpu_percentage']`
- **Running analyses count**: From `status.get_analysis_status()['current_analyses']`

Error handling returns `'n/a'` strings if data is unavailable.

**Sources**: [src/web_interface/components/ajax_routes.py:130-141]()

### System Health Update

```
GET /ajax/system_health
```

Returns comprehensive system health data:
```json
{
    "systemHealth": {
        "backend": {...},
        "frontend": {...},
        "database": {...}
    },
    "analysisStatus": {
        "current_analyses": [...],
        "recently_finished_analyses": [...],
        "plugins": {...}
    }
}
```

This endpoint is polled periodically by the system health dashboard to show:
- Component status (backend, frontend, database)
- Currently running analyses with progress
- Recently completed analyses
- Plugin-specific workload and queue depths

**Sources**: [src/web_interface/components/ajax_routes.py:143-149]()

### Analysis Cancellation

```
GET /ajax/cancel_analysis/<root_uid>
```

Allows users to cancel a running analysis. The endpoint:
1. Logs the cancellation request
2. Calls `intercom.cancel_analysis(root_uid)` to send cancellation signal to backend
3. Returns HTTP 200 OK with empty response

The cancellation is processed asynchronously by the backend's analysis scheduler.

**Sources**: [src/web_interface/components/ajax_routes.py:151-156]()

## Comparison Support

AJAX endpoints in comparison views enable dynamic loading of common files and exclusive file lists.

### Common Files in Comparisons

```
GET /compare/ajax_common_files/<compare_id>/<feature_id>/
```

This endpoint is used in the File Coverage comparison plugin to show which files are common across compared firmware:

1. **Parse feature ID**: Format is `{feature}___{matching_uid}`, e.g., `all___uid123`
2. **Retrieve comparison**: Get full comparison result from database
3. **Extract UID list**: From `result['plugins']['File_Coverage'][feature][matching_uid]`
4. **Render list**: Calls `_get_nice_uid_list_html()` to format the UIDs as an HTML table

The rendered list includes:
- File names with links to analysis views
- File sizes and MIME types
- Count of unanalyzed files (if any)

**Sources**: [src/web_interface/components/ajax_routes.py:68-92]()

## Implementation Patterns

### Response Format Selection

AJAX endpoints use two response strategies:

| Format | Use Case | Method |
|--------|----------|--------|
| JSON | Structured data (tree nodes, stats) | `return jsonify(data)` |
| HTML Fragment | Pre-rendered UI components (summaries, previews) | `return render_template(...)` |

The choice depends on whether client-side JavaScript needs to process the data or simply inject it into the DOM.

### Database Session Management

All AJAX endpoints use context managers for database sessions:

```python
with get_shared_session(self.db.frontend) as frontend_db:
    data = frontend_db.query_something()
return process(data)
```

This ensures sessions are properly closed even if exceptions occur, preventing connection leaks.

**Sources**: [src/web_interface/components/ajax_routes.py:48-56](), [src/web_interface/components/ajax_routes.py:62-66](), [src/web_interface/components/ajax_routes.py:119-122]()

### Privilege Enforcement

Every AJAX endpoint is decorated with `@roles_accepted(*PRIVILEGES[...])` to enforce access control:

```python
@roles_accepted(*PRIVILEGES['view_analysis'])
@AppRoute('/ajax_get_summary/<uid>/<selected_analysis>', GET)
def ajax_get_summary(self, uid, selected_analysis):
    ...
```

Common privilege requirements:
- `view_analysis`: File trees, binary previews, summaries
- `compare`: Comparison-specific endpoints
- `status`: System health and statistics
- `cancel_analysis`: Analysis cancellation

**Sources**: [src/web_interface/components/ajax_routes.py:28](), [src/web_interface/components/ajax_routes.py:58](), [src/web_interface/components/ajax_routes.py:94](), [src/web_interface/components/ajax_routes.py:109](), [src/web_interface/components/ajax_routes.py:116](), [src/web_interface/components/ajax_routes.py:130]()

### Error Handling

AJAX endpoints generally use implicit error handling:
- Database errors propagate as 500 errors
- Missing objects return empty results or None
- Privilege violations return 403 errors (handled by decorator)

The system health endpoint is an exception, implementing explicit error handling with fallback values:

```python
try:
    return {
        'backend_cpu_percentage': f"{backend_data['system']['cpu_percentage']}%",
        'number_of_running_analyses': len(analysis_status['current_analyses']),
    }
except (KeyError, TypeError):
    return {'backend_cpu_percentage': 'n/a', 'number_of_running_analyses': 'n/a'}
```

This ensures the dashboard remains functional even if backend statistics are unavailable.

**Sources**: [src/web_interface/components/ajax_routes.py:135-141]()

---

# Page: Backend Analysis System

# Backend Analysis System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/compare/compare.py](src/compare/compare.py)
- [src/helperFunctions/__init__.py](src/helperFunctions/__init__.py)
- [src/helperFunctions/process.py](src/helperFunctions/process.py)
- [src/scheduler/comparison_scheduler.py](src/scheduler/comparison_scheduler.py)
- [src/statistic/analysis_stats.py](src/statistic/analysis_stats.py)
- [src/test/unit/helperFunctions/test_process.py](src/test/unit/helperFunctions/test_process.py)
- [src/test/unit/scheduler/test_analysis.py](src/test/unit/scheduler/test_analysis.py)

</details>



The Backend Analysis System is the core processing component of FACT that handles all firmware analysis tasks. It consists of three main schedulers that work together to unpack, analyze, and compare firmware files. The backend operates as a separate service from the frontend, communicating via Redis-based message queues (InterCom).

This page provides an overview of the backend architecture. For detailed information about specific components, see:
- [Analysis Scheduler](#5.1) - Plugin-based analysis coordination
- [Unpacking System](#5.2) - Firmware extraction and file storage
- [Plugin Framework](#5.3) - Analysis plugin architecture
- [Comparison System](#5.4) - Multi-firmware comparison
- [Process Management](#5.5) - Worker processes and exception handling

## Backend Service Components

The backend service (`start_fact_backend.py`) initializes and manages three primary schedulers:

**Backend Service Architecture**
```mermaid
graph TB
    StartBackend["start_fact_backend.py"]
    
    subgraph Backend["Backend Service"]
        UnpackSched["UnpackingScheduler"]
        AnalysisSched["AnalysisScheduler"]
        CompareSched["ComparisonScheduler"]
        BinarySearch["BinarySearchService"]
    end
    
    subgraph Communication["InterCom System"]
        TaskQueues["Redis Task Queues<br/>analysis_task<br/>compare_task"]
        ResponseQueues["Redis Response Keys"]
    end
    
    subgraph Storage["Storage Layer"]
        FSOrg["FSOrganizer<br/>File storage"]
        BackendDB["BackendDbInterface<br/>Write results"]
    end
    
    StartBackend -->|"initializes"| UnpackSched
    StartBackend -->|"initializes"| AnalysisSched
    StartBackend -->|"initializes"| CompareSched
    StartBackend -->|"initializes"| BinarySearch
    
    TaskQueues -->|"unpacking tasks"| UnpackSched
    TaskQueues -->|"analysis tasks"| AnalysisSched
    TaskQueues -->|"comparison tasks"| CompareSched
    
    UnpackSched -->|"extracted files"| AnalysisSched
    UnpackSched -->|"store binaries"| FSOrg
    AnalysisSched -->|"analysis results"| BackendDB
    AnalysisSched -.->|"results feed"| CompareSched
    CompareSched -->|"comparison results"| BackendDB
```

Sources: [src/scheduler/analysis.py](), [src/scheduler/comparison_scheduler.py:16-33](), [src/compare/compare.py:17-27]()

| Scheduler | Responsibility | Input Queue | Output |
|-----------|---------------|-------------|---------|
| **UnpackingScheduler** | Extracts firmware files using Docker containers, manages file storage | `unpacking_jobs` | Extracted FileObjects → AnalysisScheduler |
| **AnalysisScheduler** | Coordinates plugin-based analysis, manages worker pools | `analysis_jobs` | Analysis results → Database |
| **ComparisonScheduler** | Compares multiple firmware objects using comparison plugins | `compare_jobs` | Comparison results → Database |
| **BinarySearchService** | Executes YARA pattern searches across firmware binaries | `binary_search_jobs` | Search results → Cache |

Sources: [src/scheduler/analysis.py](), [src/scheduler/comparison_scheduler.py:16-20]()

## Process Architecture

All backend schedulers follow a similar multi-process architecture for parallel processing:

**Worker Process Model**
```mermaid
graph TB
    subgraph Scheduler["Scheduler Process"]
        MainThread["Main Thread"]
        InputQ["Input Queue<br/>process_queue"]
        OutputQ["Output Queue<br/>post_analysis_queue"]
    end
    
    subgraph Workers["Worker Pool (ExceptionSafeProcess)"]
        Worker1["Worker Process 1<br/>Analysis-Worker-1"]
        Worker2["Worker Process 2<br/>Analysis-Worker-2"]
        WorkerN["Worker Process N<br/>Analysis-Worker-N"]
    end
    
    subgraph Monitoring["Exception Monitoring"]
        CheckExceptions["check_worker_exceptions()"]
        RestartWorker["Restart Failed Worker"]
    end
    
    MainThread -->|"add job"| InputQ
    InputQ -->|"distribute"| Worker1
    InputQ -->|"distribute"| Worker2
    InputQ -->|"distribute"| WorkerN
    
    Worker1 -->|"result"| OutputQ
    Worker2 -->|"result"| OutputQ
    WorkerN -->|"result"| OutputQ
    
    OutputQ -->|"process result"| MainThread
    
    MainThread -->|"check periodically"| CheckExceptions
    CheckExceptions -->|"exception found"| RestartWorker
    RestartWorker -->|"spawn new"| Workers
```

Sources: [src/helperFunctions/process.py:61-105](), [src/helperFunctions/process.py:147-181](), [src/test/unit/helperFunctions/test_process.py:12-27]()

### ExceptionSafeProcess

The `ExceptionSafeProcess` class extends Python's `multiprocessing.Process` to provide exception handling across process boundaries:

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| Exception Capture | Uses `Pipe` to send exceptions from subprocess to parent | Allows parent to detect and log subprocess failures |
| Stack Trace Preservation | Serializes full traceback with exception | Enables debugging of worker process crashes |
| Optional Re-raise | Configurable `reraise` parameter | Can suppress exceptions to allow worker restart |
| Graceful Termination | `terminate_process_and_children()` | Recursively stops process trees with SIGTERM then SIGKILL |

The worker monitoring system (`check_worker_exceptions()`) runs periodically to:
1. Check each worker process for exceptions
2. Log the exception and stack trace
3. Terminate the failed worker and its children
4. Optionally restart the worker if `backend.throw_exceptions` is `False`

Sources: [src/helperFunctions/process.py:61-105](), [src/helperFunctions/process.py:147-181](), [src/test/unit/helperFunctions/test_process.py:35-48]()

## Data Flow Through Backend

The complete firmware processing pipeline involves all three schedulers working in sequence:

**Complete Backend Processing Pipeline**
```mermaid
sequenceDiagram
    participant Frontend as "Frontend<br/>(InterCom)"
    participant Redis as "Redis Queues"
    participant Unpack as "UnpackingScheduler"
    participant FSOrg as "FSOrganizer"
    participant Analysis as "AnalysisScheduler"
    participant Plugins as "Analysis Plugins<br/>(Worker Pool)"
    participant Compare as "ComparisonScheduler"
    participant DB as "BackendDbInterface"
    
    Frontend->>Redis: Add firmware upload task
    Redis->>Unpack: Pull unpacking job
    Unpack->>Unpack: Extract with Docker container
    Unpack->>FSOrg: Store binary files
    Unpack->>Analysis: Add extracted files
    
    loop For each file
        Analysis->>Analysis: Check cache/version
        Analysis->>Analysis: Apply whitelist/blacklist
        Analysis->>Analysis: Resolve dependencies
        Analysis->>Plugins: Distribute to plugin workers
        Plugins->>Plugins: Execute analysis
        Plugins->>Analysis: Return results
        Analysis->>DB: Store analysis entry
    end
    
    Analysis->>Redis: Analysis complete
    
    opt Comparison requested
        Frontend->>Redis: Add comparison task
        Redis->>Compare: Pull comparison job
        Compare->>Compare: Execute comparison plugins
        Compare->>DB: Store comparison result
        Compare->>Redis: Comparison complete
    end
```

Sources: [src/scheduler/analysis.py](), [src/scheduler/comparison_scheduler.py:51-78](), [src/compare/compare.py:29-45]()

### Task Queue System

The backend receives work through Redis-based task queues managed by InterCom:

| Queue Name | Producer | Consumer | Content |
|------------|----------|----------|---------|
| `analysis_task` | Frontend (IORoutes) | AnalysisScheduler | Firmware/FileObject UIDs to analyze |
| `compare_task` | Frontend (CompareRoutes) | ComparisonScheduler | Comparison IDs (semicolon-separated UIDs) |
| `binary_search_task` | Frontend (DatabaseRoutes) | BinarySearchService | YARA rules and search parameters |

Results are written back to PostgreSQL via `BackendDbInterface` and become immediately available to the frontend through `FrontEndDbInterface`.

Sources: [src/scheduler/analysis.py](), [src/scheduler/comparison_scheduler.py:43-49]()

## Analysis Workflow

### Job Processing Flow

```mermaid
sequenceDiagram
    participant FS as Frontend Service
    participant S as Scheduler
    participant AS as AnalysisScheduler
    participant P as Plugin
    participant W as Worker
    participant DB as Database
    
    FS->>S: Upload firmware
    S->>AS: Schedule analysis
    loop For each plugin
        AS->>AS: Check dependencies
        AS->>AS: Check blacklist/whitelist
        AS->>P: Add job
        P->>W: Process object
        W->>W: Run analysis
        W->>P: Return result
        P->>AS: Return processed object
        AS->>DB: Store analysis result
    end
    AS->>S: Analysis complete
    S->>FS: Update status
```

Sources: [src/analysis/PluginBase.py:141-156](), [src/analysis/PluginBase.py:157-169](), [src/analysis/PluginBase.py:197-229]()

### Worker Processing

When a worker receives a file to analyze:

1. The worker checks if the plugin dependencies are satisfied
2. If analysis is recursive or the file is at the root level, processing continues
3. The `process_object` method (implemented by the specific plugin) is called
4. Plugin version and timestamp are added to the result
5. Results are sanitized and structured
6. Processed object is put in the output queue

If a timeout or exception occurs during processing, the error is logged and the file is marked as failed for that analysis.

Sources: [src/analysis/PluginBase.py:206-229](), [src/analysis/PluginBase.py:240-248]()

## Plugin Management

### Plugin Discovery and Loading

The Analysis Scheduler discovers and loads plugins at startup:

```mermaid
flowchart TD
    AS["AnalysisScheduler"]
    AS -->|"1. load"| AP["Available Plugins"]
    AS -->|"2. initialize"| PI["Plugin Instances"]
    AS -->|"3. start"| WP["Worker Processes"]
    
    subgraph "Plugin Initialization"
        PI --> Check["Check Required Attributes"]
        Check --> Setup["Additional Setup"]
        Setup --> Start["Start Workers"]
    end
```

Sources: [src/test/unit/scheduler/test_analysis.py:35-42](), [src/analysis/PluginBase.py:80-94](), [src/analysis/PluginBase.py:108-113]()

### Dependencies and Execution Order

Plugins specify dependencies which determine execution order. For example:

```mermaid
flowchart TD
    FT["file_type"]
    FH["file_hashes"]
    SC["software_components"]
    UP["unpacker"]
    
    FT -->|"depends on"| None
    FH -->|"depends on"| FT
    SC -->|"depends on"| FT
    UP -->|"depends on"| FT
    
    subgraph "Execution Order"
        direction LR
        1["1. file_type"] --> 2["2. file_hashes"] 
        1 --> 3["2. unpacker"]
        3 --> 4["3. software_components"]
    end
```

The scheduler ensures that all dependencies are analyzed before a plugin runs. This creates an implicit execution order based on the dependency graph.

Sources: [src/analysis/PluginBase.py:149-152](), [src/test/unit/scheduler/test_analysis.py:142-151]()

## Performance Monitoring

The Analysis System collects performance statistics for each plugin:

- Analysis duration (min, max, mean, median, standard deviation)
- Number of analyses performed
- Success and failure rates

These statistics help identify performance bottlenecks and problematic plugins.

```mermaid
flowchart TD
    AP["Analysis Plugin"]
    AP -->|"tracks"| AS["Analysis Stats"]
    AS -->|"stores"| D["Duration Data"]
    D -->|"calculates"| M["Metrics"]
    
    subgraph "Statistics"
        M --> Min["Minimum Time"]
        M --> Max["Maximum Time"]
        M --> Avg["Average Time"]
        M --> Med["Median Time"]
        M --> SD["Standard Deviation"]
    end
```

Sources: [src/analysis/PluginBase.py:78-93](), [src/analysis/PluginBase.py:230-239](), [src/statistic/analysis_stats.py:15-36]()

## Integration with Frontend

Analysis results are displayed in the web interface, allowing users to:

1. View analysis results
2. Request additional analyses
3. Compare results across firmware versions
4. Generate dependency graphs from analysis data

```mermaid
flowchart TD
    AR["Analysis Results"]
    AR -->|"displayed in"| AV["Analysis View"]
    AR -->|"used for"| DG["Dependency Graph"]
    AR -->|"feeds"| ST["Statistics"]
    
    subgraph "Web Interface"
        AV
        DG
        ST
    end
```

Sources: [src/web_interface/components/dependency_graph.py:10-86](), [src/test/unit/web_interface/test_app_show_analysis.py:46-95](), [src/web_interface/templates/dependency_graph.html:1-91]()

## Error Handling

The Analysis System includes robust error handling:

- Timeouts for analyses that take too long
- Process termination for hung analyses
- Exception capturing and reporting
- Worker process monitoring and restarting
- Result validation

When an error occurs during analysis, the system:
1. Terminates the worker process and its children
2. Logs the error with the stack trace
3. Marks the analysis as failed in the result
4. Optionally restarts the worker process

Sources: [src/analysis/PluginBase.py:240-248](), [src/helperFunctions/process.py:108-116](), [src/helperFunctions/process.py:145-178]()

## Conclusion

The Analysis System is a core component of FACT that provides an extensible framework for firmware analysis. It manages the execution of analysis plugins, handles dependencies between plugins, and ensures efficient processing through parallel worker processes. By providing a common interface for plugins, it allows for easy addition of new analysis capabilities.

---

# Page: Analysis Scheduler

# Analysis Scheduler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/compare/compare.py](src/compare/compare.py)
- [src/helperFunctions/__init__.py](src/helperFunctions/__init__.py)
- [src/helperFunctions/process.py](src/helperFunctions/process.py)
- [src/helperFunctions/tag.py](src/helperFunctions/tag.py)
- [src/scheduler/comparison_scheduler.py](src/scheduler/comparison_scheduler.py)
- [src/statistic/analysis_stats.py](src/statistic/analysis_stats.py)
- [src/test/integration/common.py](src/test/integration/common.py)
- [src/test/integration/scheduler/test_cycle_with_tags.py](src/test/integration/scheduler/test_cycle_with_tags.py)
- [src/test/integration/scheduler/test_regression_virtual_file_path.py](src/test/integration/scheduler/test_regression_virtual_file_path.py)
- [src/test/integration/scheduler/test_unpack_analyse_and_compare.py](src/test/integration/scheduler/test_unpack_analyse_and_compare.py)
- [src/test/integration/scheduler/test_unpack_and_analyse.py](src/test/integration/scheduler/test_unpack_and_analyse.py)
- [src/test/integration/scheduler/test_unpack_only.py](src/test/integration/scheduler/test_unpack_only.py)
- [src/test/integration/statistic/test_update.py](src/test/integration/statistic/test_update.py)
- [src/test/integration/statistic/test_work_load.py](src/test/integration/statistic/test_work_load.py)
- [src/test/integration/web_interface/rest/base.py](src/test/integration/web_interface/rest/base.py)
- [src/test/unit/helperFunctions/test_process.py](src/test/unit/helperFunctions/test_process.py)
- [src/test/unit/helperFunctions/test_tag.py](src/test/unit/helperFunctions/test_tag.py)
- [src/test/unit/scheduler/test_analysis.py](src/test/unit/scheduler/test_analysis.py)

</details>



The `AnalysisScheduler` class is the core component of the FACT backend that coordinates and manages the execution of analysis tasks on firmware objects. It maintains a pool of worker processes (`ExceptionSafeProcess` instances) that execute analysis plugins in parallel, manages plugin dependencies, implements intelligent caching based on plugin versions, and handles the distribution of work across multiple plugin workers.

The scheduler implements two key queues: a `process_queue` for incoming firmware/file objects and a `post_analysis_queue` for completed analysis results. Each plugin maintains its own input/output queues for work distribution.

For information about the Plugin Framework itself, see [5.3 Plugin Framework](#5.3). For details on the Unpacking System that prepares firmware for analysis, see [5.2 Unpacking System](#5.2).
</thinking>

Sources:
- [src/test/unit/scheduler/test_analysis.py:12]()
- [src/test/unit/scheduler/test_analysis.py:43-47]()

## System Architecture

The `AnalysisScheduler` class is defined in `scheduler/analysis.py` and manages the flow of firmware objects through the analysis pipeline. It works alongside `UnpackingScheduler` and `ComparisonScheduler` in the backend service scheduler subsystem.

### AnalysisScheduler Process Flow

```mermaid
flowchart TB
    subgraph "AnalysisScheduler"
        ProcessQueue["process_queue<br/>(multiprocessing.Queue)"]
        PostAnalysisQueue["post_analysis_queue<br/>(multiprocessing.Queue)"]
        AnalysisPlugins["analysis_plugins<br/>(dict[str, AnalysisBasePlugin])"]
        PluginRunners["_plugin_runners<br/>(dict[str, PluginRunner])"]
    end
    
    subgraph "Per-Plugin Queues"
        P1InQueue["file_type._in_queue"]
        P1OutQueue["file_type._out_queue"]
        P2InQueue["file_hashes._in_queue"]
        P2OutQueue["file_hashes._out_queue"]
        PNInQueue["plugin_n._in_queue"]
        PNOutQueue["plugin_n._out_queue"]
    end
    
    subgraph "Worker Processes"
        W1["ExceptionSafeProcess<br/>Worker 1"]
        W2["ExceptionSafeProcess<br/>Worker 2"]
        WN["ExceptionSafeProcess<br/>Worker N"]
    end
    
    UnpackingScheduler["UnpackingScheduler"] --> ProcessQueue
    ProcessQueue -->|"_process_next_analysis_task"| AnalysisPlugins
    AnalysisPlugins -->|"add_job"| P1InQueue
    AnalysisPlugins -->|"add_job"| P2InQueue
    AnalysisPlugins -->|"add_job"| PNInQueue
    
    P1InQueue --> W1
    P2InQueue --> W2
    PNInQueue --> WN
    
    W1 --> P1OutQueue
    W2 --> P2OutQueue
    WN --> PNOutQueue
    
    P1OutQueue --> PostAnalysisQueue
    P2OutQueue --> PostAnalysisQueue
    PNOutQueue --> PostAnalysisQueue
    
    PostAnalysisQueue -->|"BackendDbInterface"| Database[("PostgreSQL<br/>Database")]
```

Sources:
- [src/test/unit/scheduler/test_analysis.py:43-47]()
- [src/test/unit/scheduler/test_analysis.py:437-454]()
- [src/helperFunctions/process.py:61-105]()

## Core Components

### AnalysisScheduler Class Structure

The `AnalysisScheduler` class manages the analysis workflow with the following key attributes:

| Attribute | Type | Description |
|-----------|------|-------------|
| `analysis_plugins` | `dict[str, AnalysisBasePlugin]` | Loaded plugin instances indexed by plugin name |
| `_plugin_runners` | `dict[str, PluginRunner]` | Worker management objects for each plugin |
| `process_queue` | `multiprocessing.Queue` | Incoming firmware/file objects to analyze |
| `post_analysis_queue` | `multiprocessing.Queue` | Completed analysis results (uid, plugin, result) tuples |
| `db_backend_service` | `BackendDbInterface` | Database interface for checking/storing analysis results |

Key methods:

| Method | Description |
|--------|-------------|
| `start_analysis_of_object(fw_object)` | Entry point for scheduling analysis on a firmware/file object |
| `_process_next_analysis_task(fw_object)` | Processes scheduled analyses for an object |
| `_start_or_skip_analysis(plugin_name, fw_object)` | Determines if analysis should run or be skipped |
| `_analysis_is_already_in_db_and_up_to_date(plugin, uid)` | Checks cache validity based on versions |
| `get_combined_analysis_workload()` | Returns total queue depth across all plugins |
| `get_plugin_dict()` | Returns plugin metadata for frontend display |

Sources:
- [src/test/unit/scheduler/test_analysis.py:39-48]()
- [src/test/unit/scheduler/test_analysis.py:115-121]()
- [src/test/unit/scheduler/test_analysis.py:437-454]()

### AnalysisBasePlugin Class

The base class in `analysis/PluginBase.py` that all analysis plugins inherit from:

**Required Attributes:**
- `NAME`: String identifier for the plugin
- `VERSION`: `semver.Version` object for version tracking
- `DESCRIPTION`: Human-readable description
- `DEPENDENCIES`: List of plugin names that must run first
- `MIME_BLACKLIST`: MIME types to exclude (optional)
- `MIME_WHITELIST`: MIME types to include (optional)
- `TIMEOUT`: Maximum seconds per analysis task

**Worker Management:**
- Each plugin spawns multiple worker processes based on configuration
- Workers read from `_in_queue` and write to `_out_queue`
- Plugin monitors workers for exceptions via `check_exceptions()`

Sources:
- [src/test/unit/scheduler/test_analysis.py:64-79]()
- [src/test/unit/scheduler/test_analysis.py:106-113]()

### ExceptionSafeProcess Worker Processes

Each plugin uses `ExceptionSafeProcess` instances (defined in [helperFunctions/process.py:61-105]()) for worker processes:

- Subclass of `multiprocessing.Process` with exception handling
- Captures exceptions in child process and re-raises in parent
- Allows scheduler to detect and restart failed workers
- Used via `start_single_worker()` helper function

The worker lifecycle:
1. Created via `start_single_worker(process_index, label, function)`
2. Executes plugin's worker function in separate process
3. Monitored by `check_worker_exceptions(process_list, worker_label, worker_function)`
4. Automatically restarted on exception if `config.backend.throw_exceptions` is `False`

Sources:
- [helperFunctions/process.py:61-105]()
- [helperFunctions/process.py:129-146]()
- [helperFunctions/process.py:148-182]()
- [src/test/unit/helperFunctions/test_process.py:18-27]()

## Analysis Workflow

### Main Analysis Loop

```mermaid
sequenceDiagram
    participant US as "UnpackingScheduler"
    participant AS as "AnalysisScheduler"
    participant DB as "BackendDbInterface"
    participant Plugin as "AnalysisBasePlugin"
    participant Worker as "ExceptionSafeProcess"
    participant PAQ as "post_analysis_queue"
    
    US->>AS: start_analysis_of_object(fw_object)
    AS->>AS: Add MANDATORY_PLUGINS<br/>to scheduled_analysis
    AS->>AS: process_queue.put(fw_object)
    
    loop For each plugin in scheduled_analysis
        AS->>AS: _process_next_analysis_task(fw_object)
        AS->>AS: Check plugin exists
        
        alt Plugin found
            AS->>DB: get_analysis(uid, plugin)
            AS->>AS: _analysis_is_already_in_db_and_up_to_date()
            
            alt Analysis missing or outdated
                AS->>AS: _next_analysis_is_blacklisted(plugin, fw_object)
                
                alt Not blacklisted
                    AS->>Plugin: add_job(fw_object)
                    Note over Plugin: Queue item in _in_queue
                    Plugin->>Worker: Worker pulls from _in_queue
                    Worker->>Worker: process_object(fw_object)
                    Worker->>Plugin: Put result in _out_queue
                    Plugin->>PAQ: Forward to post_analysis_queue
                    PAQ->>DB: Store analysis result
                else Blacklisted by MIME type
                    AS->>PAQ: Put skipped result
                end
            else Analysis up-to-date
                Note over AS: Skip analysis (cached)
            end
        else Plugin not found
            Note over AS: Skip unknown plugin
        end
    end
```

Sources:
- [src/test/unit/scheduler/test_analysis.py:43-62]()
- [src/test/unit/scheduler/test_analysis.py:115-121]()
- [src/test/unit/scheduler/test_analysis.py:133-140]()
- [src/test/integration/scheduler/test_unpack_and_analyse.py:13-29]()

### Mandatory Plugins

The scheduler automatically adds mandatory plugins to every firmware object's `scheduled_analysis` list:

```python
MANDATORY_PLUGINS = ['file_type', 'file_hashes']
```

These plugins run regardless of user selection because other plugins depend on their results (especially `file_type` for MIME-based filtering).

Sources:
- [src/test/unit/scheduler/test_analysis.py:13]()
- [src/test/unit/scheduler/test_analysis.py:48-50]()

## Plugin Loading and Registration

### Plugin Discovery

The scheduler loads plugins from the `plugins/analysis` directory at startup:

```mermaid
flowchart LR
    Start["Scheduler.__init__()"]
    LoadPlugins["_load_plugins()"]
    RemoveExample["_remove_example_plugins()"]
    
    subgraph "Plugin Loading"
        Discover["discover_analysis_plugins()"]
        Instantiate["Instantiate plugin classes"]
        ValidateMetadata["Validate metadata attributes"]
        StartWorkers["Start worker processes"]
    end
    
    Start --> LoadPlugins
    LoadPlugins --> Discover
    Discover --> Instantiate
    Instantiate --> ValidateMetadata
    ValidateMetadata --> StartWorkers
    StartWorkers --> RemoveExample
```

Each plugin is registered in the `analysis_plugins` dictionary:

```python
self.analysis_plugins = {
    'file_type': FileTypePlugin(),
    'file_hashes': FileHashesPlugin(),
    'crypto_material': CryptoMaterialPlugin(),
    # ... other plugins
}
```

Sources:
- [src/test/unit/scheduler/test_analysis.py:39-40]()
- [src/test/unit/scheduler/test_analysis.py:70-79]()

### Plugin Metadata Dictionary

The `get_plugin_dict()` method returns plugin metadata for frontend display:

```python
{
    'plugin_name': [
        description,        # str: Plugin description
        mandatory,          # bool: True if in MANDATORY_PLUGINS or default preset
        flags,             # dict: {'default': bool} - in default preset
        version,           # semver.Version: Plugin version
        dependencies,      # list[str]: Required plugins
        mime_whitelist,    # list[str]: MIME types to analyze
        mime_blacklist,    # list[str]: MIME types to skip
    ]
}
```

Sources:
- [src/test/unit/scheduler/test_analysis.py:64-68]()
- [src/test/unit/scheduler/test_analysis.py:81-113]()

## MIME Type Filtering

The scheduler implements whitelist/blacklist filtering based on the file's MIME type (from `file_type` analysis):

### Blacklist and Whitelist Configuration

Plugins define MIME filtering in two ways:

1. **In plugin class**: `metadata.mime_blacklist` / `metadata.mime_whitelist`
2. **In config file**: `plugin.<name>.mime_blacklist` / `mime_whitelist`

Config values override plugin defaults if both are present.

### Filtering Logic

```mermaid
flowchart TD
    Start["_next_analysis_is_blacklisted(plugin, fw_object)"]
    GetMime["Get MIME type from<br/>fw_object.processed_analysis['file_type']"]
    GetLists["_get_blacklist_and_whitelist(plugin)"]
    
    CheckWhitelist{"Whitelist exists?"}
    InWhitelist{"MIME in whitelist?"}
    CheckBlacklist{"Blacklist exists?"}
    InBlacklist{"MIME in blacklist?"}
    
    NotBlacklisted["Return False<br/>(analyze file)"]
    IsBlacklisted["Return True<br/>(skip file)"]
    
    Start --> GetMime
    GetMime --> GetLists
    GetLists --> CheckWhitelist
    
    CheckWhitelist -->|Yes| InWhitelist
    CheckWhitelist -->|No| CheckBlacklist
    
    InWhitelist -->|Yes| NotBlacklisted
    InWhitelist -->|No| IsBlacklisted
    
    CheckBlacklist -->|Yes| InBlacklist
    CheckBlacklist -->|No| NotBlacklisted
    
    InBlacklist -->|Yes| IsBlacklisted
    InBlacklist -->|No| NotBlacklisted
```

**Rules:**
1. If whitelist exists: file MUST be in whitelist to be analyzed
2. If no whitelist but blacklist exists: file must NOT be in blacklist
3. Whitelist takes precedence over blacklist if both defined

Sources:
- [src/test/unit/scheduler/test_analysis.py:169-251]()
- [src/test/unit/scheduler/test_analysis.py:123-140]()

### Skipped Analysis Results

When analysis is skipped due to blacklist/whitelist, the scheduler adds a placeholder result to `post_analysis_queue`:

```python
{
    'result': {
        'skipped': 'Skipped because of whitelist/blacklist'
    }
}
```

Sources:
- [src/test/unit/scheduler/test_analysis.py:133-140]()

## Caching and Version Checking

The scheduler implements intelligent caching to avoid redundant analysis when results are already in the database and up-to-date.

### Version-Based Cache Validation

The `_analysis_is_already_in_db_and_up_to_date()` method checks if cached analysis is valid:

```mermaid
flowchart TD
    Start["_analysis_is_already_in_db_and_up_to_date(plugin, uid)"]
    GetDB["db_backend_service.get_analysis(uid, plugin)"]
    CheckExists{"Analysis exists<br/>in DB?"}
    CheckFailed{"'failed' in<br/>result?"}
    CompareVersion["Compare plugin.VERSION<br/>with db entry plugin_version"]
    CompareSystem["Compare plugin.system_version<br/>with db entry system_version"]
    CheckDeps["_analysis_is_up_to_date()<br/>Check dependency dates"]
    
    UpToDate["Return True<br/>(use cached result)"]
    NotUpToDate["Return False<br/>(run analysis)"]
    
    Start --> GetDB
    GetDB --> CheckExists
    
    CheckExists -->|No| NotUpToDate
    CheckExists -->|Yes| CheckFailed
    
    CheckFailed -->|Yes| NotUpToDate
    CheckFailed -->|No| CompareVersion
    
    CompareVersion -->|Plugin version > DB version| NotUpToDate
    CompareVersion -->|Plugin version <= DB version| CompareSystem
    
    CompareSystem -->|System version > DB version| NotUpToDate
    CompareSystem -->|System version <= DB version| CheckDeps
    
    CheckDeps -->|Dependencies updated| NotUpToDate
    CheckDeps -->|Dependencies unchanged| UpToDate
```

Sources:
- [src/test/unit/scheduler/test_analysis.py:290-323]()
- [src/test/unit/scheduler/test_analysis.py:325-344]()

### Plugin and System Versioning

Each analysis result stores three version fields:

| Field | Description |
|-------|-------------|
| `plugin_version` | `semver.Version` of the plugin when analysis ran |
| `system_version` | Optional system-level version (for external dependencies) |
| `analysis_date` | Timestamp when analysis completed |

**Version comparison logic:**
- If plugin `VERSION` increases, analysis is outdated
- If plugin `system_version` increases, analysis is outdated
- If `system_version` field is missing in DB but now exists, analysis is outdated

Sources:
- [src/test/unit/scheduler/test_analysis.py:266-269]()
- [src/test/unit/scheduler/test_analysis.py:290-323]()

### Dependency-Based Reanalysis

The scheduler checks dependency analysis dates to determine if reanalysis is needed:

```python
def _analysis_is_up_to_date(analysis_db_entry, plugin, uid):
    plugin_date = analysis_db_entry['analysis_date']
    
    for dependency in plugin.metadata.dependencies:
        dep_entry = db_backend_service.get_analysis(uid, dependency)
        dep_date = dep_entry['analysis_date']
        
        if dep_date > plugin_date:
            # Dependency was updated after this analysis
            return False
    
    return True
```

This ensures that if a dependency plugin is updated and reruns, dependent plugins also rerun.

Sources:
- [src/test/unit/scheduler/test_analysis.py:379-417]()

### Force Update

Firmware objects can have a `force_update` flag set to `True`, which bypasses all caching and forces reanalysis:

```python
def _is_forced_update(self, fw_object):
    return getattr(fw_object, 'force_update', False) is True
```

Sources:
- [src/test/unit/scheduler/test_analysis.py:346-352]()

## Worker Pool Management

### ExceptionSafeProcess Architecture

Each plugin spawns multiple worker processes using the `ExceptionSafeProcess` class:

```mermaid
flowchart TB
    subgraph "Plugin: file_type"
        FTPlugin["AnalysisBasePlugin<br/>file_type"]
        FTInQueue["_in_queue"]
        FTOutQueue["_out_queue"]
        
        subgraph "Worker Processes"
            FTW1["ExceptionSafeProcess<br/>Worker-0"]
            FTW2["ExceptionSafeProcess<br/>Worker-1"]
        end
        
        FTPlugin -->|"start_single_worker()"| FTW1
        FTPlugin -->|"start_single_worker()"| FTW2
        FTInQueue --> FTW1
        FTInQueue --> FTW2
        FTW1 --> FTOutQueue
        FTW2 --> FTOutQueue
    end
    
    Scheduler["AnalysisScheduler"] -->|"add_job()"| FTInQueue
    FTOutQueue -->|Results| Scheduler
```

**Worker creation:**
```python
from helperFunctions.process import start_single_worker

worker = start_single_worker(
    process_index=0,
    label='Analysis',
    function=self._worker_function
)
```

Sources:
- [helperFunctions/process.py:129-146]()
- [src/test/unit/scheduler/test_analysis.py:430-434]()

### Exception Monitoring and Restart

The `check_worker_exceptions()` function monitors worker health:

```mermaid
flowchart TD
    Start["check_worker_exceptions(process_list, worker_label, worker_function)"]
    Loop["For each process in process_list"]
    CheckException{"process.exception<br/>exists?"}
    LogError["Log exception and stack trace"]
    Terminate["terminate_process_and_children(process)"]
    RemoveFromList["process_list.remove(process)"]
    
    CheckThrowConfig{"config.backend<br/>.throw_exceptions?"}
    ReturnTrue["return True<br/>(shutdown)"]
    CheckFunction{"worker_function<br/>provided?"}
    RestartWorker["Restart worker:<br/>start_single_worker()"]
    ReturnFalse["return False<br/>(continue)"]
    
    Start --> Loop
    Loop --> CheckException
    CheckException -->|Yes| LogError
    CheckException -->|No| Loop
    
    LogError --> Terminate
    Terminate --> RemoveFromList
    RemoveFromList --> CheckThrowConfig
    
    CheckThrowConfig -->|True| ReturnTrue
    CheckThrowConfig -->|False| CheckFunction
    
    CheckFunction -->|Yes| RestartWorker
    CheckFunction -->|No| ReturnFalse
    RestartWorker --> ReturnFalse
```

**Configuration:**
- If `config.backend.throw_exceptions = True`: Scheduler shuts down on worker exception
- If `config.backend.throw_exceptions = False`: Worker is automatically restarted

Sources:
- [helperFunctions/process.py:148-182]()
- [src/test/unit/helperFunctions/test_process.py:35-48]()
- [src/test/unit/helperFunctions/test_process.py:57-74]()

### Exception Propagation

The `ExceptionSafeProcess` class captures exceptions from child processes:

**Implementation:**
1. Creates a `Pipe` for inter-process communication ([helperFunctions/process.py:76]())
2. In `run()`, catches exceptions and sends them through pipe ([helperFunctions/process.py:80-92]())
3. Parent process retrieves exception via `exception` property ([helperFunctions/process.py:94-104]())

**Usage:**
```python
process = ExceptionSafeProcess(target=worker_function)
process.start()
# ... later ...
if process.exception:
    exception, stack_trace = process.exception
    logging.error(f'Worker failed: {stack_trace}')
```

Sources:
- [helperFunctions/process.py:61-105]()
- [src/test/unit/helperFunctions/test_process.py:18-27]()

## Workload Statistics and Monitoring

### Combined Workload Calculation

The scheduler tracks workload across all plugins:

```python
def get_combined_analysis_workload(self):
    workload = self.process_queue.qsize()
    for plugin_runner in self._plugin_runners.values():
        workload += plugin_runner.get_queue_len()
    return workload
```

This returns the total number of items waiting in:
- The main `process_queue`
- All plugin input queues (`_in_queue`)

Sources:
- [src/test/unit/scheduler/test_analysis.py:437-454]()

### Plugin Performance Statistics

Each plugin tracks analysis duration using `statistic/analysis_stats.py`:

```python
# Shared memory array storing last N analysis durations
ANALYSIS_STATS_LIMIT = 1000

def get_plugin_stats(stats: Value, stats_count: Value):
    return {
        'min': min_duration,
        'max': max_duration,
        'mean': average_duration,
        'median': median_duration,
        'std_dev': standard_deviation,
        'count': total_analyses_run,
    }
```

Statistics are stored in shared memory (using `multiprocessing.Value` and ctypes) so workers can update them concurrently.

Sources:
- [src/statistic/analysis_stats.py:12-35]()

## Key Methods Reference

### Public API Methods

| Method | Signature | Description |
|--------|-----------|-------------|
| `start_analysis_of_object` | `(fw_object: FileObject)` | Entry point for scheduling analysis on a firmware/file object. Adds mandatory plugins and queues object. |
| `get_plugin_dict` | `() -> dict` | Returns plugin metadata dictionary for frontend display (description, version, dependencies, flags). |
| `get_combined_analysis_workload` | `() -> int` | Returns total number of items in process_queue plus all plugin input queues. |
| `check_exceptions` | `() -> bool` | Checks all worker processes for exceptions. Returns True if shutdown required. |
| `shutdown` | `()` | Gracefully stops all plugins and worker processes. |

Sources:
- [src/test/unit/scheduler/test_analysis.py:43-48]()
- [src/test/unit/scheduler/test_analysis.py:64-68]()
- [src/test/unit/scheduler/test_analysis.py:437-454]()

### Internal Scheduling Methods

| Method | Signature | Description |
|--------|-----------|-------------|
| `_process_next_analysis_task` | `(fw_object: FileObject)` | Iterates through scheduled analyses for an object, starting or skipping each plugin. |
| `_start_or_skip_analysis` | `(plugin_name: str, fw_object: FileObject)` | Determines if analysis should run based on cache validity and MIME filtering. |
| `_analysis_is_already_in_db_and_up_to_date` | `(plugin: str, uid: str) -> bool` | Checks database for existing analysis and validates version/dependencies. |
| `_next_analysis_is_blacklisted` | `(plugin: str, fw_object: FileObject) -> bool` | Checks MIME whitelist/blacklist to determine if file should be skipped. |
| `_get_file_type_from_object_or_db` | `(fw_object: FileObject) -> str` | Retrieves MIME type from object's `processed_analysis` or database. |

Sources:
- [src/test/unit/scheduler/test_analysis.py:115-121]()
- [src/test/unit/scheduler/test_analysis.py:133-140]()
- [src/test/unit/scheduler/test_analysis.py:216-251]()
- [src/test/unit/scheduler/test_analysis.py:253-261]()

### Version and Dependency Checking

| Method | Signature | Description |
|--------|-----------|-------------|
| `_analysis_is_up_to_date` | `(analysis_db_entry: dict, plugin: AnalysisBasePlugin, uid: str) -> bool` | Checks if analysis is current based on plugin version, system version, and dependency dates. |
| `_is_forced_update` | `(fw_object: FileObject) -> bool` | Returns True if `force_update` flag is set, bypassing all caching. |
| `_get_blacklist_and_whitelist` | `(plugin_name: str) -> tuple[list, list]` | Returns MIME blacklist and whitelist from config (preferred) or plugin metadata. |
| `_get_blacklist_and_whitelist_from_plugin` | `(plugin_name: str) -> tuple[list, list]` | Reads lists from plugin's metadata attributes. |
| `_get_blacklist_and_whitelist_from_config` | `(plugin_name: str) -> tuple[list, list]` | Reads lists from `config.backend.plugin.<name>` settings. |

Sources:
- [src/test/unit/scheduler/test_analysis.py:379-417]()
- [src/test/unit/scheduler/test_analysis.py:346-352]()
- [src/test/unit/scheduler/test_analysis.py:169-214]()

## Integration with Other Components

The Analysis Scheduler integrates with several other components of the FACT system:

### Database Interface

The scheduler interacts with the database to:
- Check if analysis results exist for a file
- Compare plugin versions with stored analysis versions
- Determine if dependencies are up-to-date

Sources:
- [src/test/unit/scheduler/test_analysis.py:19-23]()
- [src/test/unit/scheduler/test_analysis.py:273-280]()

### Post-Analysis Processing

After analysis is complete, results are sent to a post-analysis queue for further processing, such as:
- Updating the database
- Propagating tags from included files to containing firmware
- Updating the web interface view

Sources:
- [src/test/integration/scheduler/test_cycle_with_tags.py:1-31]()
- [src/test/integration/scheduler/test_unpack_analyse_and_compare.py:1-56]()

### Integration Tests

The test files demonstrate how the Analysis Scheduler integrates with other components:
- Unpacking Scheduler provides files to analyze
- Analysis results are stored in the database
- Results are used for firmware comparison
- Tags from analysis are propagated through the firmware tree

Sources:
- [src/test/integration/scheduler/test_unpack_and_analyse.py:1-30]()
- [src/test/integration/scheduler/test_regression_virtual_file_path.py:1-84]()
- [src/test/integration/scheduler/test_cycle_with_tags.py:1-31]()

## Summary

The Analysis Scheduler is a core component of the FACT system that manages the execution of analysis plugins on firmware objects. It handles plugin loading, dependency resolution, worker management, and result processing. Its modular design allows for easy extension with new analysis capabilities while maintaining efficient resource utilization and robust error handling.

---

# Page: Unpacking System

# Unpacking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/compare/compare.py](src/compare/compare.py)
- [src/helperFunctions/__init__.py](src/helperFunctions/__init__.py)
- [src/helperFunctions/process.py](src/helperFunctions/process.py)
- [src/helperFunctions/tag.py](src/helperFunctions/tag.py)
- [src/scheduler/comparison_scheduler.py](src/scheduler/comparison_scheduler.py)
- [src/statistic/analysis_stats.py](src/statistic/analysis_stats.py)
- [src/test/integration/common.py](src/test/integration/common.py)
- [src/test/integration/scheduler/test_cycle_with_tags.py](src/test/integration/scheduler/test_cycle_with_tags.py)
- [src/test/integration/scheduler/test_regression_virtual_file_path.py](src/test/integration/scheduler/test_regression_virtual_file_path.py)
- [src/test/integration/scheduler/test_unpack_analyse_and_compare.py](src/test/integration/scheduler/test_unpack_analyse_and_compare.py)
- [src/test/integration/scheduler/test_unpack_and_analyse.py](src/test/integration/scheduler/test_unpack_and_analyse.py)
- [src/test/integration/scheduler/test_unpack_only.py](src/test/integration/scheduler/test_unpack_only.py)
- [src/test/integration/statistic/test_update.py](src/test/integration/statistic/test_update.py)
- [src/test/integration/statistic/test_work_load.py](src/test/integration/statistic/test_work_load.py)
- [src/test/integration/web_interface/rest/base.py](src/test/integration/web_interface/rest/base.py)
- [src/test/unit/helperFunctions/test_process.py](src/test/unit/helperFunctions/test_process.py)
- [src/test/unit/helperFunctions/test_tag.py](src/test/unit/helperFunctions/test_tag.py)
- [src/test/unit/scheduler/test_analysis.py](src/test/unit/scheduler/test_analysis.py)

</details>



## Purpose and Scope

The Unpacking System is responsible for extracting firmware images and containers, managing the extracted files in storage, and tracking the hierarchical relationships between files through Virtual File Paths (VFPs). This system operates as part of the FACT backend service and is the first processing step in the firmware analysis pipeline.

For information about what happens after unpacking, see the Analysis Scheduler ([5.1](#5.1)). For details about the extraction plugins themselves, see the Plugin Framework ([5.3](#5.3)). For file storage implementation details, see File Storage ([6.5](#6.5)).

## Architecture Overview

The Unpacking System consists of several interconnected components that work together to extract, store, and track firmware files:

```mermaid
graph TB
    subgraph "Unpacking Scheduler"
        US["UnpackingScheduler<br/>Main orchestrator"]
        TaskQueue["in_queue<br/>Incoming firmware tasks"]
        WorkerPool["Worker Processes<br/>ExceptionSafeProcess[]"]
    end
    
    subgraph "File Storage"
        FSO["FSOrganizer<br/>File storage manager"]
        FirmwareDir["firmware_file_storage_directory<br/>Binary storage"]
        DockerMount["docker_mount_base_dir<br/>Extraction workspace"]
    end
    
    subgraph "Extraction Layer"
        DockerUnpacker["Docker Containers<br/>Isolated extraction"]
        Plugins["Unpacker Plugins<br/>7z, zip, tar, etc."]
    end
    
    subgraph "Virtual File Path System"
        VFPTracker["VFP Tracker<br/>Parent-child relationships"]
        VFPTable["virtual_file_path table<br/>PostgreSQL"]
    end
    
    subgraph "Output"
        PostUnpack["post_unpack_queue<br/>Extracted files"]
        AnalysisQueue["process_queue<br/>To AnalysisScheduler"]
    end
    
    TaskQueue --> US
    US --> WorkerPool
    WorkerPool --> FSO
    FSO --> FirmwareDir
    FSO --> DockerMount
    WorkerPool --> DockerUnpacker
    DockerUnpacker --> Plugins
    WorkerPool --> VFPTracker
    VFPTracker --> VFPTable
    WorkerPool --> PostUnpack
    PostUnpack --> AnalysisQueue
```

**Sources:** 
- [src/test/integration/scheduler/test_unpack_and_analyse.py:1-30]()
- [src/test/integration/scheduler/test_regression_virtual_file_path.py:1-84]()
- [src/test/integration/common.py:1-47]()

## Unpacking Scheduler

The `UnpackingScheduler` is the main orchestrator for the unpacking process. It manages a pool of worker processes that extract files from firmware images and containers.

### Key Responsibilities

| Responsibility | Description |
|---------------|-------------|
| Task Queue Management | Accepts firmware objects via `add_task()` and queues them for processing |
| Worker Pool Management | Maintains multiple extraction worker processes using `ExceptionSafeProcess` |
| Storage Coordination | Interfaces with `FSOrganizer` to store extracted files |
| VFP Management | Tracks parent-child relationships and handles file collisions |
| Pipeline Integration | Forwards extracted files to the `AnalysisScheduler` |

### Task Flow

```mermaid
graph LR
    FW["Firmware Object<br/>from InterCom"]
    AddTask["add_task(firmware)"]
    InQueue["in_queue<br/>multiprocessing.Queue"]
    Worker["Worker Process"]
    Extract["Extract Files"]
    Store["Store in FSOrganizer"]
    VFP["Update VFPs"]
    Output["post_unpack_queue"]
    
    FW --> AddTask
    AddTask --> InQueue
    InQueue --> Worker
    Worker --> Extract
    Extract --> Store
    Store --> VFP
    VFP --> Output
```

**Sources:**
- [src/test/integration/scheduler/test_unpack_and_analyse.py:13-30]()
- [src/test/integration/scheduler/test_unpack_only.py:10-24]()
- [src/test/integration/scheduler/test_unpack_analyse_and_compare.py:32-41]()

### Worker Process Management

The unpacking scheduler uses `ExceptionSafeProcess` workers from the process management system. Workers can be automatically restarted if exceptions occur (when `throw_exceptions` is set to `false` in configuration).

```mermaid
graph TB
    Scheduler["UnpackingScheduler"]
    CheckExceptions["check_worker_exceptions()"]
    WorkerList["Worker Process List"]
    Exception["Exception Detected"]
    Terminate["terminate_process_and_children()"]
    Restart["start_single_worker()"]
    Continue["Continue Processing"]
    
    Scheduler --> CheckExceptions
    CheckExceptions --> WorkerList
    WorkerList --> Exception
    WorkerList --> Continue
    Exception --> Terminate
    Terminate --> Restart
    Restart --> WorkerList
```

**Sources:**
- [src/helperFunctions/process.py:129-181]()
- [src/test/unit/helperFunctions/test_process.py:12-85]()

## File Extraction Process

Files are extracted using Docker containers to provide isolation and security. The extraction process handles various archive formats through specialized unpacker plugins.

### Docker-Based Extraction

The unpacking system uses Docker containers to isolate the extraction process. This prevents malicious firmware from affecting the host system and allows for easy cleanup after extraction.

**Key Characteristics:**

- **Isolation**: Each extraction runs in a separate container
- **Workspace**: Uses `docker_mount_base_dir` as a temporary workspace
- **Cleanup**: Containers are automatically removed after extraction
- **Security**: Limits resource usage and prevents host system access

### Extraction Metadata

During unpacking, the system collects metadata about the extraction process:

| Metadata Field | Description | Example |
|---------------|-------------|---------|
| `plugin_used` | The unpacker plugin that successfully extracted the file | `"7z"`, `"carver"` |
| `number_of_unpacked_files` | Count of files extracted | `3`, `15` |
| `entropy` | Shannon entropy of the packed file | `0.6`, `0.8` |
| `summary` | Status tags | `["unpacked", "no data lost"]` |

**Sources:**
- [src/test/integration/statistic/test_update.py:125-171]()

## File Storage System

The `FSOrganizer` manages the physical storage of firmware files and extracted contents. Files are stored in a directory structure organized by UID.

### FSOrganizer Interface

```mermaid
classDiagram
    class FSOrganizer {
        +store_file(file_object)
        +delete_file(uid)
        +generate_path(file_object)
        +generate_path_from_uid(uid)
    }
    
    class FileObject {
        +uid: str
        +binary: bytes
        +file_path: str
    }
    
    FSOrganizer --> FileObject : stores
```

### Storage Operations

**Storing a File:**
1. Generate storage path from file UID
2. Write binary content to path
3. Update file object's `file_path` attribute

**Path Generation:**
Files are stored using their UID as the path component:
```
firmware_file_storage_directory/
  └── <uid>/
```

**Sources:**
- [src/test/integration/common.py:5-30]()
- [src/test/integration/scheduler/test_unpack_analyse_and_compare.py:39-40]()

## Virtual File Path Management

Virtual File Paths (VFPs) track where a file appears within firmware images. A single file can appear in multiple firmware images (collision) or at multiple locations within the same firmware (duplication).

### VFP Structure

Each file object maintains a `virtual_file_path` dictionary mapping parent firmware UIDs to lists of paths:

```python
{
    '<parent_firmware_uid_1>': ['/path/to/file', '/another/path'],
    '<parent_firmware_uid_2>': ['/different/path']
}
```

### VFP Collision Handling

When the same file (identified by UID) is found in multiple firmware images, the unpacking system:

1. **Detects the collision** by checking if the UID already exists
2. **Skips re-extraction** to avoid redundant processing
3. **Merges VFP entries** to include all parent firmware relationships

```mermaid
graph TB
    File1["File extracted from<br/>Firmware A"]
    CheckDB["Check if UID exists<br/>in database"]
    Exists{"UID exists?"}
    NewEntry["Create new entry<br/>with VFP for Firmware A"]
    SkipExtract["Skip extraction"]
    MergeVFP["Merge VFP entry<br/>for Firmware B"]
    File2["Same file found in<br/>Firmware B"]
    
    File1 --> CheckDB
    CheckDB --> Exists
    Exists -->|No| NewEntry
    File2 --> CheckDB
    Exists -->|Yes| SkipExtract
    SkipExtract --> MergeVFP
```

**Example from Test Case:**

The test case `test_check_collision` demonstrates this behavior:

- File `TARGET_UID` (`49543bc...`) appears in both:
  - `FIRST_ROOT_ID` (`5fadb36...`) at path `/test`
  - `SECOND_ROOT_ID` (`0383cac...`) at path `/test`
- After processing both firmware images, the file has two VFP entries
- Extraction only happens once; VFP is updated for the second firmware

**Sources:**
- [src/test/integration/scheduler/test_regression_virtual_file_path.py:14-52]()

### Duplicate File Handling

When the same file appears multiple times within a single firmware image (e.g., in nested archives), the unpacking system:

1. **Extracts only once** when first encountered
2. **Adds all VFP entries** for different parent containers
3. **Maintains multiple path entries** in the VFP dictionary

**Example from Test Case:**

The test case `test_unpacking_skip` shows duplicate handling:

- File `DUPLICATE_UID` (`4d654c2...`) appears in:
  - `DUPLICATE_PARENT_1` (`b835528...`) at `/folder/inner.zip`
  - `DUPLICATE_PARENT_2` (`03acd27...`) at `/inner.zip`
- Unpacking occurs only once (confirmed by queue count)
- Both VFP entries are present in the final object

**Sources:**
- [src/test/integration/scheduler/test_regression_virtual_file_path.py:54-84]()

## Integration with Analysis Pipeline

The unpacking system feeds directly into the analysis pipeline through queue-based communication.

### Pipeline Flow

```mermaid
sequenceDiagram
    participant IC as InterCom
    participant US as UnpackingScheduler
    participant FSO as FSOrganizer
    participant PUQ as post_unpack_queue
    participant AS as AnalysisScheduler
    participant PAQ as post_analysis_queue
    
    IC->>US: add_task(firmware)
    US->>US: Extract files
    US->>FSO: store_file(file_object)
    FSO-->>US: file_path updated
    US->>PUQ: put(extracted_file)
    PUQ->>AS: get() - file for analysis
    AS->>AS: Run analysis plugins
    AS->>PAQ: put(analysis_results)
```

### Queue Communication

| Queue | Direction | Content | Purpose |
|-------|-----------|---------|---------|
| `in_queue` | → UnpackingScheduler | `Firmware` objects | Input task queue |
| `post_unpack_queue` | UnpackingScheduler → | `FileObject` objects | Extracted files output |
| `process_queue` | → AnalysisScheduler | `FileObject` objects | Analysis input |
| `post_analysis_queue` | AnalysisScheduler → | Analysis results tuple | Analysis output |

**Integration Test Example:**

The test `test_unpack_and_analyse` demonstrates the complete pipeline:

1. Firmware object added to unpacking scheduler
2. Container extracted (3 files + 1 container = 4 objects)
3. Each object analyzed with 2 mandatory plugins (`file_type`, `file_hashes`)
4. Total 8 results in `post_analysis_queue` (4 objects × 2 plugins)

**Sources:**
- [src/test/integration/scheduler/test_unpack_and_analyse.py:8-30]()
- [src/test/integration/scheduler/test_unpack_analyse_and_compare.py:14-57]()

## Unpacking Statistics

The unpacking system generates statistics that are tracked in the database for monitoring and analysis purposes.

### Tracked Metrics

| Metric | Description | Source |
|--------|-------------|--------|
| `used_unpackers` | Frequency of each unpacker plugin | `unpacker` analysis result |
| `packed_file_types` | MIME types of packed files | Files with `packed` summary |
| `data_loss_file_types` | MIME types where data was lost | Files with `data lost` summary |
| `overall_unpack_ratio` | Proportion of files successfully unpacked | Ratio calculation |
| `overall_data_loss_ratio` | Proportion of unpackings with data loss | Ratio calculation |
| `average_packed_entropy` | Mean entropy of packed files | Entropy from packed files |
| `average_unpacked_entropy` | Mean entropy of unpacked files | Entropy from unpacked files |

### Statistics Usage

Statistics are collected by the `StatsUpdater` system and displayed in the web interface to provide insights into:

- Most commonly used unpacker plugins
- File types that cause unpacking issues
- Quality of unpacking operations (data loss tracking)
- Entropy patterns indicating encryption or compression

**Sources:**
- [src/test/integration/statistic/test_update.py:125-171]()

## Process Management and Exception Handling

The unpacking system uses FACT's process management infrastructure to ensure reliable operation and automatic recovery from errors.

### Exception Handling Workflow

```mermaid
graph TB
    Worker["Unpacking Worker<br/>ExceptionSafeProcess"]
    Exception["Exception Occurs"]
    Pipe["Exception Pipe<br/>recv exception + trace"]
    CheckExceptions["check_worker_exceptions()"]
    Config{"throw_exceptions<br/>config setting?"}
    Terminate["Terminate worker<br/>and children"]
    Shutdown["Shutdown system"]
    Restart["Restart worker<br/>with same index"]
    Continue["Continue operation"]
    
    Worker --> Exception
    Exception --> Pipe
    Pipe --> CheckExceptions
    CheckExceptions --> Config
    Config -->|True| Terminate
    Terminate --> Shutdown
    Config -->|False| Terminate
    Terminate --> Restart
    Restart --> Continue
```

### Worker Lifecycle

1. **Start**: Workers are started using `start_single_worker()` with a process index
2. **Execute**: Worker processes files from the input queue
3. **Monitor**: Scheduler periodically checks for exceptions via `check_worker_exceptions()`
4. **Handle Errors**: On exception:
   - Exception and stack trace are captured via pipe
   - Worker and all child processes are terminated
   - If `throw_exceptions=false`: Worker is automatically restarted
   - If `throw_exceptions=true`: System initiates shutdown
5. **Cleanup**: Workers are gracefully stopped during scheduler shutdown

**Sources:**
- [src/helperFunctions/process.py:61-127]()
- [src/helperFunctions/process.py:148-182]()
- [src/test/unit/helperFunctions/test_process.py:1-85]()

## Unpacking Test Scenarios

The unpacking system is tested through several integration test scenarios that verify different aspects of functionality:

### Test Scenario: Basic Unpacking

**Test**: `test_unpack_only`

Verifies basic file extraction:
- Input: ZIP container (`test.zip`)
- Expected: 3 included files extracted
- Validates: Correct UIDs for all extracted files

### Test Scenario: Unpacking with Analysis Pipeline

**Test**: `test_unpack_and_analyse`

Verifies integration with analysis:
- Input: ZIP container
- Process: Unpacking → Analysis
- Expected: 4 objects (container + 3 files) × 2 plugins = 8 results
- Validates: All mandatory plugins executed

### Test Scenario: VFP Collision

**Test**: `test_check_collision`

Verifies collision handling:
- Input: Two firmware images containing the same file
- Expected: File has VFP entries for both parents
- Validates: Correct paths in both VFP entries

### Test Scenario: Duplicate File Skipping

**Test**: `test_unpacking_skip`

Verifies duplicate handling:
- Input: Firmware with nested archives containing duplicate files
- Expected: File unpacked only once, all VFPs recorded
- Validates: Single extraction with multiple VFP entries

### Test Scenario: Tag Propagation

**Test**: `test_run_analysis_with_tag`

Verifies that analysis tags propagate through the unpacking hierarchy:
- Input: Container with file requiring analysis
- Expected: Tags from child file analysis appear in parent firmware
- Validates: Tag propagation from `crypto_material` analysis

**Sources:**
- [src/test/integration/scheduler/test_unpack_only.py:1-24]()
- [src/test/integration/scheduler/test_unpack_and_analyse.py:1-30]()
- [src/test/integration/scheduler/test_regression_virtual_file_path.py:1-84]()
- [src/test/integration/scheduler/test_cycle_with_tags.py:1-31]()

---

# Page: Plugin Framework

# Plugin Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/compare/compare.py](src/compare/compare.py)
- [src/helperFunctions/__init__.py](src/helperFunctions/__init__.py)
- [src/helperFunctions/process.py](src/helperFunctions/process.py)
- [src/scheduler/comparison_scheduler.py](src/scheduler/comparison_scheduler.py)
- [src/statistic/analysis_stats.py](src/statistic/analysis_stats.py)
- [src/test/unit/helperFunctions/test_process.py](src/test/unit/helperFunctions/test_process.py)
- [src/test/unit/scheduler/test_analysis.py](src/test/unit/scheduler/test_analysis.py)

</details>



The Plugin Framework in FACT Core provides a modular architecture for extending the system with custom analysis capabilities. This document explains how to develop analysis plugins, the plugin structure, and how plugins integrate with the FACT system.

For information about the Analysis Scheduler, see [Analysis Scheduler](#5.1). For details on the Unpacking System, see [Unpacking System](#5.2).

## Overview

The Plugin Framework enables developers to create custom analysis modules that can be automatically discovered and integrated into the FACT Core system. The framework provides:

- Base classes for plugin implementation
- Automatic plugin discovery and registration
- Web interface integration
- REST API endpoints
- Result reporting and visualization

## Plugin Structure

Plugins are organized by category in the `src/plugins` directory. Currently, the main categories are 'analysis' and 'compare' as defined in [src/web_interface/components/plugin_routes.py:8]().

```mermaid
graph TD
    subgraph "Plugin Directory Structure"
        plugins["src/plugins/"]
        analysis["analysis/"]
        compare["compare/"]
        
        plugin1["plugin_name/"]
        code["code/"]
        routes["routes/"]
        view["view/"]
        test["test/"]
        
        plugins --> analysis
        plugins --> compare
        analysis --> plugin1
        
        plugin1 --> code
        plugin1 --> routes
        plugin1 --> view
        plugin1 --> test
        
        code --> codeFiles["plugin_name.py
        __init__.py"]
        
        routes --> routesFiles["routes.py
        ajax_view.html
        __init__.py"]
        
        view --> viewFiles["plugin_name.html"]
        
        test --> testFiles["test_*.py"]
    end
```

Sources: [src/web_interface/components/plugin_routes.py:1-50](), [src/plugins/analysis/qemu_exec/code/qemu_exec.py:59-214](), [src/plugins/analysis/file_system_metadata/code/file_system_metadata.py:118-237]()

## Plugin Base Classes

FACT Core provides two main base classes for analysis plugins:

```mermaid
classDiagram
    class AnalysisBasePlugin {
        +NAME: str
        +DESCRIPTION: str
        +VERSION: str
        +DEPENDENCIES: List[str]
        +FILE: str
        +process_object(file_object) FileObject
        +add_analysis_tag(file_object, tag_name, value, color, propagate)
    }
    
    class AnalysisPluginV0 {
        +NAME: str
        +Schema: BaseModel
        +MetaData(name, dependencies, description, version, Schema, timeout)
        +analyze(file_handle, virtual_file_path, analyses) Schema
        +summarize(result) List[str]
        +get_tags(result, summary) List[Tag]
    }
    
    class QemuExecPlugin {
        +NAME: "qemu_exec"
        +DESCRIPTION: str
        +VERSION: "0.5.2"
        +DEPENDENCIES: ["file_type"]
        +FILE_TYPES: List[str]
        +process_object(file_object)
        +_process_included_files(file_list, file_object)
    }
    
    class FileSystemMetadataPlugin {
        +NAME: "file_system_metadata"
        +Schema: BaseModel
        +analyze(file_handle, virtual_file_path, analyses)
        +summarize(result)
        +get_tags(result, summary)
    }
    
    AnalysisBasePlugin <|-- QemuExecPlugin
    AnalysisPluginV0 <|-- FileSystemMetadataPlugin
```

Sources: [src/plugins/analysis/qemu_exec/code/qemu_exec.py:59-214](), [src/plugins/analysis/file_system_metadata/code/file_system_metadata.py:118-237]()

### AnalysisBasePlugin

The traditional base class with the following required attributes and methods:

- **Required Attributes**:
  - `NAME`: Unique plugin identifier
  - `DESCRIPTION`: Description of the plugin's functionality
  - `VERSION`: Version string
  - `DEPENDENCIES`: List of plugins that must run before this one
  - `FILE`: Reference to the plugin's file path

- **Required Methods**:
  - `process_object(file_object)`: Main analysis method that processes a file and stores results

Example implementation from the qemu_exec plugin:

```python
class AnalysisPlugin(AnalysisBasePlugin):
    NAME = 'qemu_exec'
    DESCRIPTION = 'test binaries for executability in QEMU and display help if available'
    VERSION = '0.5.2'
    DEPENDENCIES = ['file_type']
    FILE = __file__
    
    # ... other attributes ...
    
    def process_object(self, file_object: FileObject) -> FileObject:
        # Initialize result structure
        if self.NAME not in file_object.processed_analysis:
            file_object.processed_analysis[self.NAME] = {}
        file_object.processed_analysis[self.NAME]['summary'] = []
        
        # Perform analysis
        # ...
        
        return file_object
```

Sources: [src/plugins/analysis/qemu_exec/code/qemu_exec.py:59-214]()

### AnalysisPluginV0

The newer base class that uses Pydantic models for schema validation:

- **Required Attributes**:
  - `NAME`: Unique plugin identifier
  - `Schema`: Pydantic model defining the output structure

- **Required Methods**:
  - `__init__()`: Constructor that sets up plugin metadata
  - `analyze(file_handle, virtual_file_path, analyses)`: Main analysis method

Example implementation from the file_system_metadata plugin:

```python
class AnalysisPlugin(AnalysisPluginV0):
    NAME = 'file_system_metadata'

    class Schema(BaseModel):
        files: List[FileMetadata] = Field(
            description='An array of metadata objects (each representing the results of a contained file)',
        )

    def __init__(self):
        metadata = self.MetaData(
            name=self.NAME,
            dependencies=['file_type'],
            description='extract file system metadata from firmware',
            version='1.2.0',
            Schema=self.Schema,
            timeout=30,
        )
        super().__init__(metadata=metadata)

    def analyze(self, file_handle: FileIO, virtual_file_path: dict, analyses: dict) -> Schema:
        # Perform analysis
        # ...
        return self.Schema(files=result)
```

Sources: [src/plugins/analysis/file_system_metadata/code/file_system_metadata.py:118-237]()

## Plugin Discovery and Registration

FACT Core automatically discovers and registers plugins using the `PluginRoutes` class:

```mermaid
flowchart TD
    start["PluginRoutes._init_component()"]
    find["_find_plugins()"]
    register["_register_all_plugin_endpoints()"]
    
    subgraph "For each plugin"
        checkRoutes{"_module_has_routes()"}
        importRoutes["_import_module_routes()"]
        nextPlugin["Next plugin"]
    end
    
    start --> find
    find --> register
    register --> checkRoutes
    
    checkRoutes -- Yes --> importRoutes
    checkRoutes -- No --> nextPlugin
    importRoutes --> nextPlugin
    
    nextPlugin --> checkRoutes
```

1. The `_find_plugins()` function discovers all modules in the plugin directories using Python's `pkgutil.iter_modules`
2. The `_register_all_plugin_endpoints()` method iterates through all plugins
3. For each plugin, it checks if it has routes using `_module_has_routes()`
4. If the plugin has routes, it imports them using `_import_module_routes()`

Sources: [src/web_interface/components/plugin_routes.py:1-50](), [src/test/unit/web_interface/test_plugin_routes.py:1-83]()

## Plugin Lifecycle

The following diagram illustrates the lifecycle of a plugin in the FACT system:

```mermaid
sequenceDiagram
    participant System as "FACT System"
    participant Discovery as "Plugin Discovery"
    participant Plugin as "Plugin"
    participant Web as "Web Interface"
    
    System->>Discovery: Find and register plugins
    Discovery->>Plugin: Load plugin module
    
    Note over System,Plugin: Analysis Phase
    
    System->>Plugin: process_object() or analyze()
    Plugin-->>System: Return analysis results
    
    Note over System,Web: Display Phase
    
    Web->>Plugin: Request results via routes
    Plugin-->>Web: Return formatted results
    Web->>Web: Render templates
```

Sources: [src/web_interface/components/plugin_routes.py:1-50](), [src/plugins/analysis/qemu_exec/code/qemu_exec.py:59-214](), [src/plugins/analysis/file_system_metadata/code/file_system_metadata.py:118-237]()

## Web Interface Integration

Plugins integrate with the FACT web interface by providing routes for displaying results. Each plugin can have two types of routes:

1. **Web Routes**: For rendering HTML in the web interface
2. **REST API Routes**: For programmatic access to plugin results

### Web Routes

Plugin web routes extend the `ComponentBase` class:

```python
class PluginRoutes(ComponentBase):
    def _init_component(self):
        self._app.add_url_rule(
            '/plugins/plugin_name/ajax/<uid>', 
            'plugins/plugin_name/ajax/<uid>',
            self._get_analysis_results_handler
        )

    @roles_accepted(*PRIVILEGES['view_analysis'])
    def _get_analysis_results_handler(self, uid):
        # Retrieve and process results
        return render_template_string(VIEW_PATH.read_text(), results=results)
```

Sources: [src/plugins/analysis/qemu_exec/routes/routes.py:1-67](), [src/plugins/analysis/file_system_metadata/routes/routes.py:1-87]()

### REST API Routes

Plugin REST API routes extend the `RestResourceBase` class:

```python
@api.hide
class PluginRestRoutes(RestResourceBase):
    ENDPOINTS = (('/plugins/plugin_name/rest/<uid>', ['GET']),)

    @roles_accepted(*PRIVILEGES['view_analysis'])
    def get(self, uid):
        # Retrieve and process results
        return success_message({PLUGIN_NAME: results}, self.ENDPOINTS[0][0])
```

Sources: [src/plugins/analysis/qemu_exec/routes/routes.py:1-67](), [src/plugins/analysis/file_system_metadata/routes/routes.py:1-87](), [src/web_interface/rest/rest_resource_base.py:1-28]()

### Templates

Plugins use HTML templates for displaying results:

1. **View Template**: `view/plugin_name.html` - Used for the main analysis view
2. **AJAX Template**: `routes/ajax_view.html` - Used for dynamically loaded results

Sources: [src/plugins/analysis/file_system_metadata/routes/ajax_view.html:1-53](), [src/plugins/analysis/file_system_metadata/view/file_system_metadata.html:1-67]()

## Plugin Integration Architecture

The following diagram shows how plugins integrate with the FACT Core architecture:

```mermaid
graph TD
    subgraph "FACT Core"
        Upload["Upload Firmware"]
        Unpack["Unpack System"]
        Scheduler["Analysis Scheduler"]
        Storage["Storage System"]
        WebUI["Web Interface"]
        API["REST API"]
    end
    
    subgraph "Plugin Framework"
        PluginLoader["PluginRoutes"]
        PluginRegistry["Plugin Registry"]
        
        subgraph "Analysis Plugins"
            BasePlugin["AnalysisBasePlugin/AnalysisPluginV0"]
            Plugin1["Plugin 1"]
            Plugin2["Plugin 2"]
            PluginN["Plugin N"]
        end
        
        subgraph "Plugin Routes"
            WebRoutes["Web Routes"]
            RestRoutes["REST API Routes"]
            Templates["HTML Templates"]
        end
    end
    
    Upload --> Unpack
    Unpack --> Scheduler
    Scheduler --> Plugin1
    Scheduler --> Plugin2
    Scheduler --> PluginN
    
    Plugin1 --> Storage
    Plugin2 --> Storage
    PluginN --> Storage
    
    Storage --> WebUI
    Storage --> API
    
    BasePlugin --> Plugin1
    BasePlugin --> Plugin2
    BasePlugin --> PluginN
    
    Plugin1 --> WebRoutes
    Plugin2 --> WebRoutes
    PluginN --> WebRoutes
    
    Plugin1 --> RestRoutes
    Plugin2 --> RestRoutes
    PluginN --> RestRoutes
    
    WebRoutes --> Templates
    
    WebRoutes --> WebUI
    RestRoutes --> API
    
    PluginLoader --> PluginRegistry
    PluginRegistry --> Plugin1
    PluginRegistry --> Plugin2
    PluginRegistry --> PluginN
```

Sources: [src/web_interface/components/plugin_routes.py:1-50](), [src/web_interface/rest/rest_base.py:1-55](), [src/plugins/analysis/qemu_exec/code/qemu_exec.py:59-214](), [src/plugins/analysis/file_system_metadata/code/file_system_metadata.py:118-237]()

## Creating a New Plugin

To create a new analysis plugin for FACT, follow these steps:

1. **Create Directory Structure**:
   ```
   src/plugins/analysis/my_plugin/
   ├── __init__.py
   ├── code/
   │   ├── __init__.py
   │   └── my_plugin.py
   ├── test/
   │   └── test_plugin_my_plugin.py
   ├── routes/
   │   ├── __init__.py
   │   ├── routes.py
   │   └── ajax_view.html
   └── view/
       └── my_plugin.html
   ```

2. **Implement Plugin Class**:
   - For traditional plugins, extend `AnalysisBasePlugin`
   - For schema-validated plugins, extend `AnalysisPluginV0`

3. **Implement Routes**:
   - Create a `PluginRoutes` class for web routes
   - Create a `PluginRestRoutes` class for REST API routes

4. **Create Templates**:
   - Create an HTML template for the main view
   - Create an HTML template for AJAX-loaded content

5. **Write Tests**:
   - Unit tests for the plugin functionality
   - Integration tests for the plugin routes

Sources: [src/plugins/analysis/qemu_exec/code/qemu_exec.py:59-214](), [src/plugins/analysis/file_system_metadata/code/file_system_metadata.py:118-237](), [src/plugins/analysis/dummy/routes/routes.py:1-32]()

## Example Plugins

FACT Core includes several example plugins that demonstrate different aspects of plugin development:

### 1. qemu_exec

Tests binaries for executability in QEMU and displays their help output.

Key features:
- Uses Docker for running binaries in QEMU
- Supports multiple architectures
- Parses command-line output and help text
- Adds tags based on executability

Sources: [src/plugins/analysis/qemu_exec/code/qemu_exec.py:59-214](), [src/plugins/analysis/qemu_exec/docker/Dockerfile:1-26](), [src/plugins/analysis/qemu_exec/docker/start_binary.py:1-45]()

### 2. file_system_metadata

Extracts metadata (owner, group, permissions) from file system images.

Key features:
- Uses Pydantic models for result validation
- Supports multiple file system types
- Detects security-relevant file attributes (SUID/SGID)
- Custom display of complex metadata

Sources: [src/plugins/analysis/file_system_metadata/code/file_system_metadata.py:118-237](), [src/plugins/analysis/file_system_metadata/routes/ajax_view.html:1-53]()

### 3. dummy

A minimal example plugin demonstrating basic plugin structure.

Key features:
- Simple implementation of plugin routes
- Basic REST API endpoint
- Minimal plugin functionality

Sources: [src/plugins/analysis/dummy/routes/routes.py:1-32]()

## Best Practices

When developing plugins for FACT Core, follow these best practices:

1. **Use the appropriate base class**:
   - Use `AnalysisBasePlugin` for simple plugins
   - Use `AnalysisPluginV0` for plugins with complex result structures

2. **Specify dependencies correctly**:
   - List all plugins that must run before yours in `DEPENDENCIES`
   - Access results from dependency plugins as needed

3. **Handle errors gracefully**:
   - Catch and log exceptions
   - Return meaningful error messages
   - Use appropriate timeouts

4. **Write comprehensive tests**:
   - Test normal operation
   - Test edge cases
   - Mock external dependencies

5. **Document your plugin**:
   - Provide a clear description
   - Document the result structure
   - Explain any configuration options

6. **Follow security best practices**:
   - Validate all inputs
   - Use secure default settings
   - Consider the impacts of executing or analyzing potentially malicious firmware

Sources: [src/plugins/analysis/qemu_exec/test/test_plugin_qemu_exec.py:1-479](), [src/plugins/analysis/file_system_metadata/test/test_plugin_file_system_metadata.py:1-278](), [src/plugins/analysis/file_system_metadata/test/test_file_system_metadata_routes.py:1-163]()

## Conclusion

The Plugin Framework in FACT Core provides a flexible and extensible architecture for developing custom firmware analysis capabilities. By following the patterns established in existing plugins and adhering to the best practices outlined in this document, you can create powerful analysis plugins that integrate seamlessly with the FACT system.

For more information about the Analysis System and other components, refer to the related documentation pages: [Analysis System](#5), [Analysis Scheduler](#5.1), and [Unpacking System](#5.2).

---

# Page: Comparison System

# Comparison System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/compare/compare.py](src/compare/compare.py)
- [src/helperFunctions/__init__.py](src/helperFunctions/__init__.py)
- [src/helperFunctions/process.py](src/helperFunctions/process.py)
- [src/helperFunctions/tag.py](src/helperFunctions/tag.py)
- [src/scheduler/comparison_scheduler.py](src/scheduler/comparison_scheduler.py)
- [src/statistic/analysis_stats.py](src/statistic/analysis_stats.py)
- [src/test/integration/common.py](src/test/integration/common.py)
- [src/test/integration/scheduler/test_cycle_with_tags.py](src/test/integration/scheduler/test_cycle_with_tags.py)
- [src/test/integration/scheduler/test_regression_virtual_file_path.py](src/test/integration/scheduler/test_regression_virtual_file_path.py)
- [src/test/integration/scheduler/test_unpack_analyse_and_compare.py](src/test/integration/scheduler/test_unpack_analyse_and_compare.py)
- [src/test/integration/scheduler/test_unpack_and_analyse.py](src/test/integration/scheduler/test_unpack_and_analyse.py)
- [src/test/integration/scheduler/test_unpack_only.py](src/test/integration/scheduler/test_unpack_only.py)
- [src/test/integration/statistic/test_update.py](src/test/integration/statistic/test_update.py)
- [src/test/integration/statistic/test_work_load.py](src/test/integration/statistic/test_work_load.py)
- [src/test/integration/web_interface/rest/base.py](src/test/integration/web_interface/rest/base.py)
- [src/test/unit/helperFunctions/test_process.py](src/test/unit/helperFunctions/test_process.py)
- [src/test/unit/helperFunctions/test_tag.py](src/test/unit/helperFunctions/test_tag.py)
- [src/test/unit/scheduler/test_analysis.py](src/test/unit/scheduler/test_analysis.py)

</details>



This document describes the backend comparison system in FACT, focusing on the `ComparisonScheduler`, comparison plugin execution, topological sorting for plugin dependencies, and result storage. For information on the web interface for comparisons, see section 4.6 Comparison Interface.

## Overview

The comparison system is a backend component that processes firmware comparison requests. It operates independently from the frontend and uses a worker process to execute comparison plugins on firmware objects or files. The system supports plugin-based comparisons with automatic dependency resolution through topological sorting.

Key components:
- `ComparisonScheduler` - Manages comparison task queue and worker process
- `Compare` - Executes comparison plugins in dependency order
- `ComparisonDbInterface` - Stores and retrieves comparison results
- Comparison plugins - Implement specific comparison logic

Architecture Diagram:

```mermaid
graph TB
    subgraph "Frontend"
        InterComFE["InterComFrontEndBinding"]
    end
    
    subgraph "Backend Comparison Scheduler"
        CompSched["ComparisonScheduler"]
        InQueue["in_queue<br/>(Queue)"]
        StopCond["stop_condition<br/>(Value)"]
        Worker["_comparison_scheduler_worker<br/>(Process)"]
    end
    
    subgraph "Comparison Module"
        Compare["Compare"]
        Plugins["Comparison Plugins<br/>File_Coverage, Software, etc."]
        TopSort["schedule_comparison_plugins()<br/>Topological Sort"]
    end
    
    subgraph "Database"
        CompDB["ComparisonDbInterface"]
        AdminDB["AdminDbInterface"]
    end
    
    InterComFE -->|"add_compare_task()"| InQueue
    CompSched --> InQueue
    CompSched --> StopCond
    CompSched --> Worker
    Worker -->|"compare()"| Compare
    Compare -->|"discover_compare_plugins()"| Plugins
    Compare -->|"schedule_comparison_plugins()"| TopSort
    TopSort --> Plugins
    Plugins -->|"compare()"| Compare
    Compare -->|"add_comparison_result()"| CompDB
    Worker -->|"delete_comparison(redo)"| AdminDB
    CompSched -->|"check_exceptions()"| Worker
```

Sources: [src/scheduler/comparison_scheduler.py:1-89](), [src/compare/compare.py:1-125]()

## ComparisonScheduler

The `ComparisonScheduler` class manages the comparison task queue and worker process. It receives comparison requests from the frontend via InterCom and processes them asynchronously.

### Class Structure

```mermaid
classDiagram
    class ComparisonScheduler {
        -db_interface: ComparisonDbInterface
        -db_admin_interface: AdminDbInterface
        -stop_condition: Value
        -in_queue: Queue
        -callback: Callable
        -comparison_module: Compare
        -worker: ExceptionSafeProcess
        +start()
        +shutdown()
        +add_task(comparison_task)
        +check_exceptions()
        -_comparison_scheduler_worker(worker_id)
        -_compare_single_run(comparisons_done)
        -_process_comparison(comparison_id)
        -_comparison_should_start(uid, redo, comparisons_done)
    }
    
    class Compare {
        -db_interface: ComparisonDbInterface
        -compare_plugins: dict
        +compare(uid_list)
        +compare_objects(fo_list)
        -_create_general_section_dict(object_list)
        -_execute_compare_plugins(fo_list)
    }
    
    class ComparisonDbInterface {
        +objects_exist(comparison_id)
        +get_complete_object_including_all_summaries(uid)
        +add_comparison_result(result)
        +get_comparison_result(comparison_id)
    }
    
    ComparisonScheduler --> Compare
    ComparisonScheduler --> ComparisonDbInterface
    Compare --> ComparisonDbInterface
```

| Attribute | Type | Purpose |
|-----------|------|---------|
| `db_interface` | `ComparisonDbInterface` | Queries and stores comparison results |
| `db_admin_interface` | `AdminDbInterface` | Deletes comparisons for redo operations |
| `stop_condition` | `Value` | Shared memory flag to signal worker shutdown |
| `in_queue` | `Queue` | Task queue for comparison requests |
| `callback` | `Callable` | Optional callback executed after comparison completes |
| `comparison_module` | `Compare` | Performs the actual comparison logic |
| `worker` | `ExceptionSafeProcess` | Worker process that processes comparisons |

Sources: [src/scheduler/comparison_scheduler.py:16-28]()

## Lifecycle and Task Processing

### Scheduler Lifecycle

The scheduler follows a standard lifecycle pattern:

1. **Initialization** - Creates database interfaces, queues, and the comparison module
2. **Start** - Spawns worker process and sets `stop_condition` to 0
3. **Processing** - Worker continuously polls the task queue
4. **Shutdown** - Sets `stop_condition` to 1, joins worker, closes queue

Lifecycle Diagram:

```mermaid
stateDiagram-v2
    [*] --> Initialized: __init__()
    Initialized --> Running: start()
    Running --> Processing: Worker polls in_queue
    Processing --> Processing: _compare_single_run()
    Processing --> Running: Empty queue
    Running --> Shutdown: shutdown()
    Shutdown --> [*]: Worker joined, queue closed
    
    note right of Processing
        Comparisons tracked in
        comparisons_done set
    end note
```

Sources: [src/scheduler/comparison_scheduler.py:30-41]()

### Task Queue Processing

The worker process continuously polls the `in_queue` for comparison tasks. Each task is a tuple of `(comparison_id, redo)`.

Task Processing Flow:

```mermaid
sequenceDiagram
    participant Frontend
    participant InQueue as "in_queue"
    participant Worker as "_comparison_scheduler_worker"
    participant Compare
    participant DB as "ComparisonDbInterface"
    
    Frontend->>InQueue: add_task((comparison_id, redo))
    Worker->>InQueue: get(timeout=block_delay)
    InQueue-->>Worker: (comparison_id, redo)
    Worker->>Worker: _comparison_should_start()
    alt redo is True
        Worker->>DB: delete_comparison(comparison_id)
    end
    Worker->>Worker: Add to comparisons_done set
    Worker->>Compare: compare(uid_list)
    Compare-->>Worker: comparison_result
    Worker->>DB: add_comparison_result(result)
    alt callback is set
        Worker->>Worker: callback()
    end
```

Sources: [src/scheduler/comparison_scheduler.py:51-69]()

### Duplicate Prevention

The scheduler maintains a `comparisons_done` set in the worker process to prevent duplicate comparisons within the same session. A comparison is skipped if:
- It exists in `comparisons_done` AND `redo=False`

If `redo=True`, the existing comparison is deleted from the database before reprocessing.

Sources: [src/scheduler/comparison_scheduler.py:58-66](), [src/scheduler/comparison_scheduler.py:79-81]()

## Compare Module and Plugin System

The `Compare` class is responsible for executing comparison plugins and generating comparison results. It is instantiated by the `ComparisonScheduler` and invoked for each comparison task.

### Compare Class Structure

The `Compare` class performs the following operations:

1. Discovers and initializes comparison plugins
2. Retrieves file objects from the database (including binaries)
3. Generates general comparison metadata
4. Executes comparison plugins in dependency order
5. Returns structured comparison results

Compare Module Flow:

```mermaid
graph TB
    compare["Compare.compare(uid_list)"]
    
    subgraph "Object Retrieval"
        getObjs["Get FileObject/Firmware<br/>for each UID"]
        getBin["BinaryService.get_binary_and_file_name()"]
        getObjs --> getBin
    end
    
    subgraph "Comparison Execution"
        compareObjs["compare_objects(fo_list)"]
        genSection["_create_general_section_dict()"]
        execPlugins["_execute_compare_plugins()"]
        compareObjs --> genSection
        compareObjs --> execPlugins
    end
    
    subgraph "Plugin Scheduling"
        schedule["schedule_comparison_plugins()"]
        topoSort["Topological Sort<br/>(Depth-First Search)"]
        schedule --> topoSort
    end
    
    compare --> getObjs
    getObjs --> compareObjs
    execPlugins --> schedule
    topoSort --> pluginExec["Execute plugins in order"]
    
    pluginExec --> result["Return comparison result"]
```

Sources: [src/compare/compare.py:17-96]()

### General Section Generation

The `_create_general_section_dict()` method creates metadata comparing the file objects:

| Metadata Field | Description |
|----------------|-------------|
| `device_name` | Device name (Firmware only) |
| `device_part` | Device part (Firmware only) |
| `device_class` | Device class (Firmware only) |
| `vendor` | Vendor name (Firmware only) |
| `version` | Firmware version (Firmware only) |
| `release_date` | Release date (Firmware only) |
| `firmwares_including_this_file` | Parent firmware UIDs (FileObject only) |
| `hid` | Human-readable identifier |
| `size` | File size in bytes |
| `virtual_file_path` | Paths within parent firmwares |
| `number_of_files` | Count of included files |

Sources: [src/compare/compare.py:47-65]()

## Plugin Scheduling and Topological Sort

Comparison plugins can declare dependencies on other comparison plugins. The system uses a topological sort algorithm to ensure plugins execute in the correct order, respecting these dependencies.

### Dependency Resolution Algorithm

The `schedule_comparison_plugins()` function implements a depth-first search (DFS) based topological sort:

Topological Sort Algorithm:

```mermaid
graph TB
    start["schedule_comparison_plugins(plugin_dict)"]
    init["Initialize:<br/>visited = set()<br/>temp_mark = set()<br/>sorted_plugins = []"]
    
    start --> init
    
    subgraph "For each plugin in plugin_dict"
        visit["visit(plugin)"]
        inTemp{"plugin in temp_mark?"}
        inVisited{"plugin in visited?"}
        
        visit --> inTemp
        inTemp -->|Yes| cycleError["Raise ValueError<br/>'Cyclic dependency'"]
        inTemp -->|No| inVisited
        inVisited -->|Yes| skipPlugin["Skip (already visited)"]
        inVisited -->|No| addTemp["temp_mark.add(plugin)"]
        
        addTemp --> processDeps["For each dependency:<br/>visit(dependency_plugin)"]
        processDeps --> removeTemp["temp_mark.remove(plugin)"]
        removeTemp --> addVisited["visited.add(plugin)"]
        addVisited --> appendSorted["sorted_plugins.append(plugin)"]
    end
    
    init --> visit
    appendSorted --> return["Return sorted_plugins"]
```

Sources: [src/compare/compare.py:98-124]()

### Plugin Dependencies

Each comparison plugin defines its dependencies via the `COMPARISON_DEPS` class attribute:

```python
class CompareBasePlugin:
    NAME = 'plugin_name'
    COMPARISON_DEPS = ['dependency1', 'dependency2']
```

The scheduler validates that all dependencies exist in the plugin dictionary. If a dependency is missing or a cyclic dependency is detected, an error is logged and the plugin is skipped.

Example Plugin Execution Order:

```mermaid
graph LR
    A["File_Coverage<br/>DEPS: []"]
    B["Software<br/>DEPS: []"]
    C["CustomPlugin<br/>DEPS: ['File_Coverage']"]
    
    A --> C
    B --> End["All plugins executed"]
    C --> End
    
    note["Plugins with no dependencies<br/>execute first"]
```

Sources: [src/compare/compare.py:91-124]()

### Error Handling

The topological sort handles two error conditions:

1. **Cyclic Dependencies** - If plugin A depends on plugin B, which depends on plugin A
2. **Unknown Dependencies** - If a plugin depends on a non-existent plugin

In both cases, the problematic plugin is skipped and an error is logged.

Sources: [src/compare/compare.py:106-122]()

## Viewing Comparison Results

Comparison results are displayed in a consolidated view, organized by:

1. General metadata comparing basic properties of the compared items
2. Plugin-specific results sections, showing detailed differences

Each plugin can have its own dedicated view for presenting results in the most relevant format.

For specialized comparisons like IDA database generation, additional download options may be presented.

Sources: [src/web_interface/components/compare_routes.py:42-53](), [src/web_interface/components/compare_routes.py:98-102]()

## Database of Previous Comparisons

FACT maintains a database of previous comparison results, which can be browsed through the `/database/browse_compare` route. This allows users to:

1. View all previously run comparisons
2. Access historical comparison results
3. Avoid rerunning the same comparisons repeatedly

This feature is particularly useful for teams analyzing multiple firmware versions over time.

Sources: [src/web_interface/components/compare_routes.py:103-124]()

## Text File Comparison Details

The text file comparison feature uses a specialized workflow:

```mermaid
sequenceDiagram
    participant User
    participant Web as "Web Interface"
    participant DB as "Database"
    participant IC as "InterCom"
    
    User->>Web: Select 2 text files for comparison
    User->>Web: Click "Compare text files"
    Web->>DB: Get file data for both files
    DB-->>Web: Return file metadata
    Web->>Web: Validate both are text files
    Web->>IC: Request file diff (uid_1, uid_2)
    IC-->>Web: Return diff data
    Web-->>User: Display diff in side-by-side view
```

Key aspects of text file comparison:
1. Exactly two files must be selected
2. Both files must be text files (based on mime type)
3. The comparison shows a line-by-line difference between the files
4. The system validates the file types before attempting comparison

Sources: [src/web_interface/components/compare_routes.py:154-196]()

## Best Practices for Firmware Comparison

1. **Compare related firmware**: The most insightful comparisons come from comparing related firmware versions or variants
2. **Consider file structure**: Remember that the same file in different locations may be treated as different files
3. **Use text file comparison** for detailed analysis of specific text files
4. **Examine plugin-specific results** for detailed insights beyond simple file matching
5. **Browse existing comparisons** before creating new ones to avoid duplicate work

Sources: [src/web_interface/components/compare_routes.py:32-196]()

## Error Handling

The comparison system includes several validations and error checks:

1. Verifies that at least two items are selected for comparison
2. Checks that all UIDs exist in the database before comparison
3. Validates file types for text file comparison
4. Handles cases where comparison results don't exist or are still being generated

When these validations fail, appropriate error messages are displayed to guide the user.

Sources: [src/web_interface/components/compare_routes.py:80-89](), [src/web_interface/components/compare_routes.py:158-192]()

---

# Page: Process Management

# Process Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/compare/compare.py](src/compare/compare.py)
- [src/helperFunctions/__init__.py](src/helperFunctions/__init__.py)
- [src/helperFunctions/process.py](src/helperFunctions/process.py)
- [src/scheduler/comparison_scheduler.py](src/scheduler/comparison_scheduler.py)
- [src/statistic/analysis_stats.py](src/statistic/analysis_stats.py)
- [src/test/unit/helperFunctions/test_process.py](src/test/unit/helperFunctions/test_process.py)
- [src/test/unit/scheduler/test_analysis.py](src/test/unit/scheduler/test_analysis.py)

</details>



## Purpose and Scope

This document explains FACT's process management infrastructure, which provides fault-tolerant worker process execution for the backend analysis system. The core mechanism is the `ExceptionSafeProcess` class, which enables exception handling across process boundaries, and supporting utilities for worker lifecycle management including automatic restart on failure.

For information about how these processes are used in the analysis pipeline, see [Analysis Scheduler](#5.1). For unpacking worker management, see [Unpacking System](#5.2). For comparison worker management, see [Comparison System](#5.4).

## Overview

FACT's backend uses multiple worker processes to execute analysis plugins, unpacking operations, and comparisons in parallel. The process management system ensures these workers remain operational by monitoring for exceptions and optionally restarting failed workers automatically.

```mermaid
graph TB
    subgraph "Scheduler Layer"
        AS["AnalysisScheduler"]
        US["UnpackingScheduler"]
        CS["ComparisonScheduler"]
    end
    
    subgraph "Process Management"
        Start["start_single_worker()"]
        Check["check_worker_exceptions()"]
        Terminate["terminate_process_and_children()"]
        Stop["stop_processes()"]
    end
    
    subgraph "Worker Processes"
        W1["ExceptionSafeProcess<br/>Analysis Worker 1"]
        W2["ExceptionSafeProcess<br/>Analysis Worker 2"]
        W3["ExceptionSafeProcess<br/>Unpacking Worker"]
        W4["ExceptionSafeProcess<br/>Comparison Worker"]
    end
    
    subgraph "Exception Handling"
        Pipe["Pipe Communication<br/>Exception + Stack Trace"]
        Config["config.backend.throw_exceptions"]
    end
    
    AS -->|"creates"| Start
    US -->|"creates"| Start
    CS -->|"creates"| Start
    
    Start -->|"spawns"| W1
    Start -->|"spawns"| W2
    Start -->|"spawns"| W3
    Start -->|"spawns"| W4
    
    W1 -->|"sends exception"| Pipe
    W2 -->|"sends exception"| Pipe
    W3 -->|"sends exception"| Pipe
    W4 -->|"sends exception"| Pipe
    
    AS -->|"monitors"| Check
    US -->|"monitors"| Check
    CS -->|"monitors"| Check
    
    Check -->|"reads"| Pipe
    Check -->|"checks"| Config
    Check -->|"may restart"| Start
    Check -->|"terminates on error"| Terminate
    
    AS -->|"cleanup"| Stop
    US -->|"cleanup"| Stop
    CS -->|"cleanup"| Stop
    
    Stop --> Terminate
```

**Sources:** [src/helperFunctions/process.py:1-218](), [src/scheduler/comparison_scheduler.py:1-89]()

## ExceptionSafeProcess

The `ExceptionSafeProcess` class extends Python's `multiprocessing.Process` to provide exception handling across process boundaries. Standard multiprocessing makes it difficult to detect when a subprocess fails with an exception; `ExceptionSafeProcess` solves this by capturing exceptions and making them available to the parent process.

### Architecture

```mermaid
graph LR
    subgraph "Parent Process"
        Parent["Scheduler"]
        ReceivePipe["_receive_pipe"]
        ExceptionProp["exception property"]
    end
    
    subgraph "Child Process ExceptionSafeProcess"
        Run["run() method"]
        Target["target function<br/>(plugin worker)"]
        SendPipe["_send_pipe"]
        ExceptionHandler["Exception Handler"]
    end
    
    Parent -->|"starts"| Run
    Run -->|"executes"| Target
    Target -->|"exception occurs"| ExceptionHandler
    Target -->|"success"| SendPipe
    ExceptionHandler -->|"sends (exception, trace)"| SendPipe
    
    SendPipe -.->|"multiprocessing.Pipe"| ReceivePipe
    Parent -->|"polls"| ExceptionProp
    ExceptionProp -->|"reads from"| ReceivePipe
```

**Sources:** [src/helperFunctions/process.py:61-105]()

### Implementation Details

The class uses a `multiprocessing.Pipe` to communicate exceptions from child to parent process:

| Component | Type | Purpose |
|-----------|------|---------|
| `_receive_pipe` | `Connection` | Parent process receives exception data |
| `_send_pipe` | `Connection` | Child process sends exception data |
| `_exception` | `tuple[Exception, str] \| None` | Cached exception and stack trace |
| `_reraise` | `bool` | Whether to reraise exception in child process |

The `run()` method [src/helperFunctions/process.py:80-93]() wraps the target function execution:

1. Executes `Process.run()` (calls the target function)
2. On success: sends `None` through the pipe
3. On exception: 
   - Captures exception and stack trace using `traceback.format_exc()`
   - Sends `(exception, trace)` tuple through pipe
   - Optionally reraises if `_reraise=True`

The parent process checks for exceptions using the `exception` property [src/helperFunctions/process.py:94-104]():

1. Polls the receive pipe with `poll()`
2. If data available: receives and caches the exception tuple
3. Returns cached exception or `None`

**Sources:** [src/helperFunctions/process.py:61-105]()

### Usage Example

From the comparison scheduler [src/scheduler/comparison_scheduler.py:30-33]():

```python
self.worker = start_single_worker(0, 'Comparison', self._comparison_scheduler_worker)
```

This creates an `ExceptionSafeProcess` that executes `_comparison_scheduler_worker` and can be monitored for exceptions.

**Sources:** [src/scheduler/comparison_scheduler.py:30-33](), [src/helperFunctions/process.py:129-145]()

## Worker Lifecycle Management

### Starting Workers

The `start_single_worker()` function [src/helperFunctions/process.py:129-145]() creates and starts a new worker process:

```mermaid
graph TB
    Input["start_single_worker(process_index, label, function)"]
    Create["Create ExceptionSafeProcess"]
    SetName["Set process name:<br/>'{label}-Worker-{process_index}'"]
    SetTarget["Set target function"]
    SetArgs["Set args=(process_index,) if provided"]
    Start["Call process.start()"]
    Return["Return ExceptionSafeProcess"]
    
    Input --> Create
    Create --> SetName
    SetName --> SetTarget
    SetTarget --> SetArgs
    SetArgs --> Start
    Start --> Return
```

**Parameters:**
- `process_index` (int): Index for naming and identification (passed as argument to function)
- `label` (str): Worker type label (e.g., "Analysis", "Unpacking", "Comparison")
- `function` (Callable): Worker function to execute

**Example usage** from analysis scheduler tests [src/test/unit/scheduler/test_analysis.py:52-62]():

```python
# Start multiple analysis workers
for i in range(num_workers):
    worker = start_single_worker(i, 'Analysis', self._worker_function)
    self.workers.append(worker)
```

**Sources:** [src/helperFunctions/process.py:129-145]()

### Monitoring and Exception Checking

The `check_worker_exceptions()` function [src/helperFunctions/process.py:148-181]() monitors a list of worker processes for exceptions and handles failures:

```mermaid
graph TB
    Start["check_worker_exceptions(process_list, worker_label, worker_function)"]
    Loop["Iterate over process_list"]
    CheckEx["Check worker_process.exception"]
    HasEx{Has Exception?}
    LogError["Log exception and stack trace"]
    Terminate["terminate_process_and_children(worker_process)"]
    Remove["Remove from process_list"]
    CheckConfig{throw_exceptions<br/>config?}
    SetReturn["return_value = True"]
    CheckFunc{worker_function<br/>provided?}
    ExtractIndex["Extract process_index from name"]
    LogRestart["Log restart message"]
    Restart["start_single_worker(process_index, worker_label, worker_function)"]
    Append["Append new worker to process_list"]
    Continue["Continue loop"]
    Return["Return return_value"]
    
    Start --> Loop
    Loop --> CheckEx
    CheckEx --> HasEx
    HasEx -->|"Yes"| LogError
    HasEx -->|"No"| Continue
    LogError --> Terminate
    Terminate --> Remove
    Remove --> CheckConfig
    CheckConfig -->|"True"| SetReturn
    CheckConfig -->|"False"| CheckFunc
    SetReturn --> Continue
    CheckFunc -->|"Yes"| ExtractIndex
    CheckFunc -->|"No"| Continue
    ExtractIndex --> LogRestart
    LogRestart --> Restart
    Restart --> Append
    Append --> Continue
    Continue --> Loop
    Loop -->|"Done"| Return
```

**Behavior based on configuration:**

| `config.backend.throw_exceptions` | Worker Function Provided | Behavior |
|-----------------------------------|-------------------------|----------|
| `True` | Any | Returns `True`, worker not restarted, system may shutdown |
| `False` | Not provided | Returns `False`, worker not restarted |
| `False` | Provided | Returns `False`, worker restarted automatically |

The function extracts the process index from the worker name using the pattern `{label}-Worker-{index}` [src/helperFunctions/process.py:176]().

**Sources:** [src/helperFunctions/process.py:148-181]()

### Configuration Option

The `throw_exceptions` configuration option [config/fact-core-config.toml]() controls exception handling behavior:

- **`throw_exceptions = true`**: Exceptions cause system shutdown, useful for debugging
- **`throw_exceptions = false`**: Workers automatically restart on failure, useful for production

**Sources:** [src/helperFunctions/process.py:173-180](), [src/test/unit/helperFunctions/test_process.py:29-48]()

### Worker Restart Detection

The `new_worker_was_started()` function [src/helperFunctions/process.py:184-192]() checks if a worker was successfully restarted by comparing process references:

```python
if not shutdown and new_worker_was_started(new_process=processes_to_check[0], old_process=self.worker):
    self.worker = processes_to_check.pop()
```

This pattern appears in the comparison scheduler [src/scheduler/comparison_scheduler.py:83-88]() to update the worker reference after a restart.

**Sources:** [src/helperFunctions/process.py:184-192](), [src/scheduler/comparison_scheduler.py:83-88]()

## Process Termination

### Graceful Shutdown

The `stop_processes()` function [src/helperFunctions/process.py:195-210]() attempts graceful shutdown of multiple processes in parallel:

```mermaid
graph TB
    Start["stop_processes(processes, timeout)"]
    CreateThreads["Create threads for each process"]
    ThreadTarget["Each thread calls stop_process(process, timeout)"]
    JoinProcess["process.join(timeout)"]
    CheckAlive{Still Alive?}
    Kill["process.kill()<br/>(SIGKILL)"]
    JoinThreads["Join all threads"]
    Return["Return"]
    
    Start --> CreateThreads
    CreateThreads --> ThreadTarget
    ThreadTarget --> JoinProcess
    JoinProcess --> CheckAlive
    CheckAlive -->|"No"| JoinThreads
    CheckAlive -->|"Yes"| Kill
    Kill --> JoinThreads
    JoinThreads --> Return
```

**Default timeout:** 10.0 seconds

The parallel approach using threads ensures multiple processes can shut down simultaneously without waiting sequentially.

**Sources:** [src/helperFunctions/process.py:195-218]()

### Recursive Child Termination

The `terminate_process_and_children()` function [src/helperFunctions/process.py:107-127]() handles termination of a process and all its descendants:

```mermaid
graph TB
    Start["terminate_process_and_children(process)"]
    Convert{Process type?}
    ToPsutil["Convert to psutil.Process"]
    GetChildren["Get child processes (recursive=False)"]
    Terminate["Send SIGTERM to parent"]
    Wait["Wait up to 5 seconds"]
    IterChildren["Iterate over children"]
    RecursiveCall["Recursively call for each child"]
    CheckRunning{Still Running?}
    Kill["Send SIGKILL"]
    Done["Done"]
    
    Start --> Convert
    Convert -->|"multiprocessing.Process"| ToPsutil
    Convert -->|"psutil.Process"| GetChildren
    ToPsutil --> GetChildren
    GetChildren --> Terminate
    Terminate --> Wait
    Wait --> IterChildren
    IterChildren --> RecursiveCall
    RecursiveCall --> CheckRunning
    CheckRunning -->|"Yes"| Kill
    CheckRunning -->|"No"| Done
    Kill --> Done
```

**Termination strategy:**

1. Send `SIGTERM` (graceful termination signal)
2. Wait up to 5 seconds for graceful exit
3. Recursively terminate child processes
4. If parent still running after children terminated: send `SIGKILL`

This ensures no orphaned child processes remain after termination.

**Sources:** [src/helperFunctions/process.py:107-127]()

### Complete System Shutdown

The `complete_shutdown()` function [src/helperFunctions/process.py:21-30]() performs emergency shutdown of all FACT processes:

1. Logs warning message if provided
2. Logs critical shutdown message
3. Calls `_stop_remaining_fact_processes()` [src/helperFunctions/process.py:33-45]()

The `_stop_remaining_fact_processes()` function:

1. Gets current process group ID with `os.getpgrp()`
2. Finds all processes in same process group using `psutil.process_iter()`
3. Submits termination tasks to `ThreadPoolExecutor` for parallel shutdown
4. Uses `_stop_process_by_pid()` [src/helperFunctions/process.py:48-58]() for each process:
   - Waits up to 5 seconds for process to exit
   - Kills process if timeout expires

**Sources:** [src/helperFunctions/process.py:21-58]()

## Integration with Schedulers

### Analysis Scheduler

The analysis scheduler uses process management for plugin workers. From the tests [src/test/unit/scheduler/test_analysis.py:437-454](), we can see the pattern:

```python
scheduler.analysis_plugins = {}
scheduler._plugin_runners = {}
dummy_runner = scheduler._plugin_runners['dummy_plugin'] = MockRunner()
scheduler.process_queue = Queue()
```

Each plugin runner manages its own worker processes that execute analysis plugins. The scheduler monitors these processes periodically using `check_worker_exceptions()`.

**Sources:** [src/test/unit/scheduler/test_analysis.py:437-454]()

### Comparison Scheduler

The comparison scheduler [src/scheduler/comparison_scheduler.py:16-89]() demonstrates the complete pattern:

**Initialization** [src/scheduler/comparison_scheduler.py:21-28]():
```python
self.stop_condition = Value('i', 1)
self.in_queue = Queue()
self.worker = None
```

**Starting** [src/scheduler/comparison_scheduler.py:30-33]():
```python
def start(self):
    self.stop_condition.value = 0
    self.worker = start_single_worker(0, 'Comparison', self._comparison_scheduler_worker)
```

**Exception checking** [src/scheduler/comparison_scheduler.py:83-88]():
```python
def check_exceptions(self):
    processes_to_check = [self.worker]
    shutdown = check_worker_exceptions(processes_to_check, 'Comparison', self._comparison_scheduler_worker)
    if not shutdown and new_worker_was_started(new_process=processes_to_check[0], old_process=self.worker):
        self.worker = processes_to_check.pop()
    return shutdown
```

**Shutdown** [src/scheduler/comparison_scheduler.py:35-41]():
```python
def shutdown(self):
    if self.stop_condition.value == 0:
        self.stop_condition.value = 1
        self.worker.join()
    self.in_queue.close()
```

This pattern is consistent across all schedulers in FACT's backend.

**Sources:** [src/scheduler/comparison_scheduler.py:16-89]()

## Testing

The test suite [src/test/unit/helperFunctions/test_process.py:1-85]() verifies process management functionality:

### Exception Capture Test

Tests that exceptions are properly captured [src/test/unit/helperFunctions/test_process.py:18-26]():

```python
def test_exception_safe_process():
    process = ExceptionSafeProcess(target=breaking_process)
    process.start()
    process.join()
    assert process.exception
    assert str(process.exception[0]) == "now that's annoying"
```

### Worker Exception Handling Test

Tests exception checking with `throw_exceptions=True` [src/test/unit/helperFunctions/test_process.py:35-48]():

- Initially returns `False` (no exception yet)
- After exception occurs, returns `True`
- Process removed from list

### Worker Restart Test

Tests automatic restart with `throw_exceptions=False` [src/test/unit/helperFunctions/test_process.py:57-74]():

- Exception logged
- Original process terminated
- New process started and added to list
- Process list length remains 1

### Worker Comparison Test

Tests `new_worker_was_started()` helper [src/test/unit/helperFunctions/test_process.py:77-84]():

```python
def test_new_worker_was_started():
    old, new = ExceptionSafeProcess(target=target), ExceptionSafeProcess(target=target)
    assert new_worker_was_started(old, new)
    assert not new_worker_was_started(old, old)
```

**Sources:** [src/test/unit/helperFunctions/test_process.py:1-85]()

## Summary

FACT's process management system provides robust fault tolerance for backend workers:

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| Exception capture | `ExceptionSafeProcess` with Pipe communication | Detect subprocess failures |
| Automatic restart | `check_worker_exceptions()` with worker function | Maintain service availability |
| Graceful shutdown | `stop_processes()` with timeout | Clean process termination |
| Recursive termination | `terminate_process_and_children()` | Prevent orphaned processes |
| Configuration control | `config.backend.throw_exceptions` | Debug vs production modes |

This infrastructure ensures that analysis, unpacking, and comparison operations continue even when individual workers encounter errors, providing reliable operation in production environments.

**Sources:** [src/helperFunctions/process.py:1-218](), [src/scheduler/comparison_scheduler.py:1-89]()

---

# Page: Storage System

# Storage System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/storage/db_interface_common.py](src/storage/db_interface_common.py)
- [src/storage/db_interface_frontend.py](src/storage/db_interface_frontend.py)
- [src/storage/query_conversion.py](src/storage/query_conversion.py)
- [src/test/integration/storage/helper.py](src/test/integration/storage/helper.py)
- [src/test/integration/storage/test_db_interface_common.py](src/test/integration/storage/test_db_interface_common.py)
- [src/test/integration/storage/test_db_interface_frontend.py](src/test/integration/storage/test_db_interface_frontend.py)
- [src/test/integration/storage/test_db_interface_stats.py](src/test/integration/storage/test_db_interface_stats.py)

</details>



The Storage System provides persistent storage for firmware objects, extracted files, analysis results, and metadata in FACT. It manages both structured data (PostgreSQL database) and binary file storage (filesystem). The system handles relationships between firmware and their contained files, virtual file paths, analysis plugin results, and statistics.

For information about the analysis pipeline that writes to storage, see [Backend Analysis System](#5). For details about how the web interface queries storage, see [Web Interface](#4).

## Overview

The Storage System consists of two primary components:

1. **Database Storage (PostgreSQL)**: Stores structured metadata, analysis results, and relationships
2. **Binary File Storage (Filesystem)**: Stores actual firmware and file binaries via `FSOrganizer`

All database access is mediated through specialized interface classes that provide read-only or read-write access depending on the component's role. The system uses SQLAlchemy ORM for database operations and supports complex queries through a MongoDB-style query conversion system.

**Sources**: [src/storage/db_interface_common.py:1-396](), [src/storage/db_interface_frontend.py:1-492]()

## Storage Architecture

```mermaid
graph TB
    subgraph "Backend Services"
        UnpackSched["UnpackingScheduler"]
        AnalysisSched["AnalysisScheduler"]
        BackendDB["BackendDbInterface<br/>(write operations)"]
        FSOrg["FSOrganizer<br/>(file storage)"]
    end
    
    subgraph "Frontend Services"
        WebRoutes["Web Route Components"]
        RestAPI["REST API"]
        FrontendDB["FrontEndDbInterface<br/>(read-only)"]
    end
    
    subgraph "Common Layer"
        CommonDB["DbInterfaceCommon<br/>(shared operations)"]
        ReadOnlyDB["ReadOnlyDbInterface<br/>(base class)"]
    end
    
    subgraph "Storage Layer"
        PostgreSQL[("PostgreSQL Database")]
        FileSystem[("Filesystem<br/>firmware_file_storage/<br/>docker_mount/")]
    end
    
    subgraph "Database Tables"
        FirmwareEntry["FirmwareEntry<br/>(vendor, device_name, version)"]
        FileObjectEntry["FileObjectEntry<br/>(uid, file_name, size)"]
        AnalysisEntry["AnalysisEntry<br/>(plugin, result, summary)"]
        VirtualFilePath["VirtualFilePath<br/>(parent_uid, file_path)"]
        StatsEntry["StatsEntry<br/>(aggregated statistics)"]
    end
    
    BackendDB --> CommonDB
    FrontendDB --> CommonDB
    CommonDB --> ReadOnlyDB
    
    UnpackSched --> BackendDB
    UnpackSched --> FSOrg
    AnalysisSched --> BackendDB
    WebRoutes --> FrontendDB
    RestAPI --> FrontendDB
    
    BackendDB --> PostgreSQL
    FrontendDB --> PostgreSQL
    FSOrg --> FileSystem
    
    PostgreSQL --> FirmwareEntry
    PostgreSQL --> FileObjectEntry
    PostgreSQL --> AnalysisEntry
    PostgreSQL --> VirtualFilePath
    PostgreSQL --> StatsEntry
    
    FileObjectEntry -.is_firmware flag.-> FirmwareEntry
    FileObjectEntry -.included_files_table.-> FileObjectEntry
    AnalysisEntry -.uid foreign key.-> FileObjectEntry
    VirtualFilePath -.file_uid foreign key.-> FileObjectEntry
```

The architecture enforces separation of concerns: backend components use `BackendDbInterface` for write operations, while frontend components use `FrontEndDbInterface` for optimized read-only queries. All interfaces inherit from `DbInterfaceCommon`, which provides shared functionality like object retrieval, virtual file path resolution, and summary aggregation.

**Sources**: [src/storage/db_interface_frontend.py:45-492](), [src/storage/db_interface_common.py:41-396](), [src/storage/schema.py]() (referenced in imports)

## Database Interface Hierarchy

The database interfaces form a hierarchy where each level adds functionality:

| Interface Class | Access Mode | Primary Users | Key Responsibilities |
|----------------|-------------|---------------|---------------------|
| `ReadOnlyDbInterface` | Read-only | Base class | Session management, connection pooling |
| `DbInterfaceCommon` | Read-only | All components | Object retrieval, VFP queries, summaries, tag collection |
| `FrontEndDbInterface` | Read-only | Web interface, REST API | Search, HIDs, file trees, statistics queries, browse operations |
| `BackendDbInterface` | Read-write | Backend schedulers | Insert/update objects, analysis results, firmware uploads |
| `StatsUpdateDbInterface` | Read-write | Stats updater | Aggregate statistics, count operations, distribution calculations |
| `ComparisonDbInterface` | Read-write | Comparison system | Store/retrieve comparison results |
| `AdminDbInterface` | Read-write | Admin operations | Delete firmware, remove objects |

**Sources**: [src/storage/db_interface_common.py:41-42](), [src/storage/db_interface_frontend.py:45]()

## Core Data Models

### Primary Entities

The storage system manages four primary entity types represented as database tables:

**FirmwareEntry**
- Represents uploaded firmware images
- Fields: `vendor`, `device_name`, `device_class`, `version`, `device_part`, `release_date`, `firmware_tags`, `submission_date`
- Inherits from `FileObjectEntry` (firmware is a special type of file object with `is_firmware=True`)

**FileObjectEntry**
- Represents any file in the system (firmware or extracted files)
- Fields: `uid` (primary key, SHA256 hash), `file_name`, `size`, `depth`, `comments`
- Relationships: `included_files` (files contained within), `root_firmware` (parent firmware objects), `analysis_entries`

**AnalysisEntry**
- Stores results from analysis plugins
- Fields: `uid` (foreign key to FileObjectEntry), `plugin` (plugin name), `result` (JSONB), `summary` (array), `tags` (JSONB), `plugin_version`, `analysis_date`, `system_version`
- Composite primary key: (`uid`, `plugin`)

**VirtualFilePath**
- Maps file locations within parent containers
- Fields: `file_uid` (the file's UID), `parent_uid` (container's UID), `file_path` (path string like "/bin/busybox")
- A file can have multiple VFPs if it appears in multiple containers or at multiple paths

**Sources**: [src/storage/schema.py]() (referenced), [src/storage/db_interface_common.py:67-95](), [src/storage/db_interface_frontend.py:197-208]()

### Relationships

```mermaid
erDiagram
    FirmwareEntry ||--o{ FileObjectEntry : "is_a (is_firmware flag)"
    FirmwareEntry ||--o{ FileObjectEntry : "fw_files_table (contains)"
    FileObjectEntry ||--o{ FileObjectEntry : "included_files_table (parent-child)"
    FileObjectEntry ||--o{ AnalysisEntry : "has analysis results"
    FileObjectEntry ||--o{ VirtualFilePath : "has virtual paths"
    
    FirmwareEntry {
        string uid PK
        string vendor
        string device_name
        string version
        string device_class
        date release_date
        array firmware_tags
    }
    
    FileObjectEntry {
        string uid PK
        string file_name
        int size
        int depth
        bool is_firmware
        jsonb comments
    }
    
    AnalysisEntry {
        string uid PK,FK
        string plugin PK
        jsonb result
        array summary
        jsonb tags
        string plugin_version
    }
    
    VirtualFilePath {
        string file_uid FK
        string parent_uid FK
        string file_path
    }
```

The `fw_files_table` association table tracks all files recursively contained in a firmware (flattened hierarchy), while `included_files_table` maintains the direct parent-child relationships. Virtual file paths allow a file to exist at multiple locations or in multiple parent containers.

**Sources**: [src/storage/schema.py]() (referenced in imports), [src/test/integration/storage/test_db_interface_common.py:83-92]()

## Database Operations

### Common Operations

The `DbInterfaceCommon` class provides fundamental operations used by all components:

```mermaid
graph LR
    subgraph "Object Retrieval"
        exists["exists(uid)"]
        get_object["get_object(uid)"]
        get_firmware["get_firmware(uid)"]
        get_file_object["get_file_object(uid)"]
    end
    
    subgraph "Relationship Queries"
        get_all_files_in_fw["get_all_files_in_fw(fw_uid)"]
        get_parent_fw["get_parent_fw(uid)"]
        get_objects_by_uid_list["get_objects_by_uid_list(uid_list)"]
    end
    
    subgraph "Virtual File Paths"
        get_vfps["get_vfps(uid, parent_uid, root_uid)"]
        get_vfps_for_uid_list["get_vfps_for_uid_list(uid_list)"]
        get_file_tree_path["get_file_tree_path(uid, root_uid)"]
    end
    
    subgraph "Analysis & Summary"
        get_analysis["get_analysis(uid, plugin)"]
        get_summary["get_summary(fo, plugin)"]
        get_complete_object["get_complete_object_including_all_summaries(uid)"]
    end
```

**Key Methods**:
- `exists(uid)`: Check if object exists in database
- `get_object(uid)`: Retrieve firmware or file object by UID
- `get_all_files_in_fw(fw_uid)`: Get all files recursively contained in firmware
- `get_vfps(uid, parent_uid, root_uid)`: Get virtual file paths with optional filtering
- `get_summary(fo, plugin)`: Aggregate summary data from file and all included files

**Sources**: [src/storage/db_interface_common.py:42-396](), [src/test/integration/storage/test_db_interface_common.py:17-365]()

### Frontend-Specific Operations

The `FrontEndDbInterface` extends common operations with UI-focused queries:

| Operation | Purpose | Key Features |
|-----------|---------|--------------|
| `get_hid(uid, root_uid)` | Generate human-readable identifier | Converts UIDs to paths or firmware names |
| `get_data_for_nice_list(uid_list, root_uid)` | Prepare file list for display | Includes size, mime-type, virtual paths with HIDs |
| `generic_search(search_dict, ...)` | MongoDB-style search | Supports regex, ranges, nested JSON queries |
| `generate_file_tree_level(uid, root_uid, parent_uid)` | Build file tree nodes | Creates hierarchical view with virtual folders |
| `get_file_tree_data(uid_list, parent_uid)` | Bulk fetch tree data | Optimized query for file tree rendering |
| `find_missing_analyses()` | Detect incomplete analysis | Finds files lacking parent firmware's plugins |
| `find_failed_analyses()` | Detect analysis failures | Lists files with `failed` key in results |

**Sources**: [src/storage/db_interface_frontend.py:46-492](), [src/test/integration/storage/test_db_interface_frontend.py:1-661]()

## Human-Readable Identifiers (HIDs)

FACT uses UIDs (SHA256 hashes) internally but displays human-readable identifiers (HIDs) to users:

**Firmware HID Format**: `{vendor} {device_name} -{device_part} {version} ({device_class})`
- Example: `"test_vendor test_router - 0.1 (Router)"`

**File Object HID Format**: Virtual file path from root firmware
- Example: `"test_vendor test_router - 0.1 (Router) | /bin/busybox"`

The `get_hid()` method generates HIDs dynamically, and `get_hid_dict()` efficiently generates HIDs for multiple UIDs in batch.

**Sources**: [src/storage/db_interface_frontend.py:53-75](), [src/test/integration/storage/test_db_interface_frontend.py:43-76]()

## Query System

The storage system supports MongoDB-style queries that are converted to SQL:

### Supported Query Operators

| Operator | Description | Example |
|----------|-------------|---------|
| Direct match | Exact value | `{'vendor': 'Cisco'}` |
| `$regex` | Regular expression | `{'file_name': {'$regex': '.*\\.elf'}}` |
| `$like` | Case-insensitive substring | `{'file_name': {'$like': 'kernel'}}` |
| `$lt`, `$gt` | Comparison | `{'size': {'$lt': 1000000}}` |
| `$in` | Value in list | `{'vendor': {'$in': ['Cisco', 'Netgear']}}` |
| `$ne` | Not equal | `{'device_class': {'$ne': 'Router'}}` |
| `$contains` | Array/dict contains | `{'firmware_tags': {'$contains': 'vulnerable'}}` |
| `$overlap` | Array overlap | `{'tags': {'$overlap': ['tag1', 'tag2']}}` |
| `$or` | Logical OR | `{'$or': {'vendor': 'Cisco', 'size': {'$lt': 1000}}}` |

### Nested Analysis Queries

Analysis results are stored as JSONB and support nested queries:

```python
# Query for specific analysis result value
{'processed_analysis.file_type.mime': 'application/x-executable'}

# Query nested structures
{'processed_analysis.crypto_material.keys.private': True}

# Query arrays in results
{'processed_analysis.software_components.summary': {'$contains': 'OpenSSL'}}
```

The query conversion system in `query_conversion.py` translates these MongoDB-style queries into SQLAlchemy query objects with appropriate joins and filters.

**Sources**: [src/storage/query_conversion.py:1-189](), [src/test/integration/storage/test_db_interface_frontend.py:121-358]()

## Search Caching

Binary search results (YARA scans) are cached in the `SearchCacheEntry` table to avoid re-running expensive searches:

- `uid` (primary key): Unique identifier for cached query
- `query`: Original search query string
- `yara_rule`: YARA rule that was executed
- `match_data`: JSONB containing match locations and details

The frontend can retrieve cached queries with `get_query_from_cache(query_id)` and browse all cached queries with `search_query_cache(offset, limit)`.

**Sources**: [src/storage/db_interface_frontend.py:379-401](), [src/test/integration/storage/test_db_interface_frontend.py:582-613]()

## Statistics Storage

The `StatsEntry` table stores pre-computed aggregate statistics:

- `name` (primary key): Statistic identifier (e.g., "file_type_distribution")
- `data` (JSONB): Statistic data structure

The `StatsUpdateDbInterface` provides methods to compute and store statistics:
- `get_count()`: Count firmware or file objects with optional filters
- `get_sum()`: Sum numeric fields (e.g., total storage size)
- `get_avg()`: Calculate averages
- `count_distinct_values()`: Count occurrences of distinct values
- `count_distinct_in_analysis()`: Count distinct values in analysis results
- `count_values_in_summary()`: Aggregate summary data across objects

**Sources**: [src/storage/db_interface_stats.py]() (referenced), [src/test/integration/storage/test_db_interface_stats.py:1-361]()

## File Storage System

Binary files are stored on the filesystem by `FSOrganizer` in two directories:

1. **`firmware_file_storage/`**: Permanent storage for all firmware and extracted files
   - Organized by first 2 characters of UID (e.g., `ab/abcd1234...`)
   
2. **`docker_mount/`**: Temporary storage for files being processed by Docker-based unpacking
   - Files are moved to permanent storage after unpacking completes

The `FSOrganizer` handles file storage operations, path generation, and cleanup. Binary files are referenced by their UID in the database but stored as physical files for efficient access by analysis plugins.

For detailed information, see [File Storage](#6.5).

**Sources**: Referenced from architecture context, detailed in subsection 6.5

## Related Subsections

This overview introduces the storage system's architecture and main components. For detailed information, see:

- [Database Schema](#6.1) - Detailed table structures and relationships
- [Database Interfaces](#6.2) - Complete interface documentation
- [Query System](#6.3) - Query conversion and search implementation
- [Virtual File Paths](#6.4) - VFP structure and file tree generation
- [File Storage](#6.5) - FSOrganizer and binary file management

---

# Page: Database Schema

# Database Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/storage/db_interface_common.py](src/storage/db_interface_common.py)
- [src/storage/db_interface_frontend.py](src/storage/db_interface_frontend.py)
- [src/storage/query_conversion.py](src/storage/query_conversion.py)
- [src/test/integration/storage/helper.py](src/test/integration/storage/helper.py)
- [src/test/integration/storage/test_db_interface_common.py](src/test/integration/storage/test_db_interface_common.py)
- [src/test/integration/storage/test_db_interface_frontend.py](src/test/integration/storage/test_db_interface_frontend.py)
- [src/test/integration/storage/test_db_interface_stats.py](src/test/integration/storage/test_db_interface_stats.py)

</details>



This page documents the PostgreSQL database schema used by FACT to store firmware, file objects, analysis results, and related metadata. The schema is defined using SQLAlchemy ORM models and supports complex relationships between firmware images and the files they contain.

For information about how the database interfaces query this schema, see [Database Interfaces](#6.2). For details on the file storage system that complements this database, see [File Storage](#6.5).

---

## Core Database Entities

FACT's database schema consists of five primary entity types and two association tables that manage relationships between files and firmware.

### FileObjectEntry

`FileObjectEntry` represents any file in the system, serving as the base entity for all file-related data. This includes both firmware images and extracted files.

**Key Fields:**
- `uid` (String, Primary Key): Unique identifier (typically SHA256 hash)
- `file_name` (String): Original filename
- `size` (Integer): File size in bytes
- `depth` (Integer): Nesting level within firmware
- `comments` (JSONB): User comments array
- `is_firmware` (Boolean): Flag indicating if this is a firmware root object

**Relationships:**
- `firmware`: One-to-one relationship with `FirmwareEntry` (when `is_firmware=True`)
- `root_firmware`: Many-to-many relationship to firmware UIDs this file belongs to
- `included_files`: Many-to-many relationship to child files contained within this file

Sources: [src/storage/db_interface_frontend.py:18-24](), [src/storage/db_interface_common.py:16-23]()

### FirmwareEntry

`FirmwareEntry` extends `FileObjectEntry` with firmware-specific metadata. Every firmware has a corresponding `FileObjectEntry` where `is_firmware=True`.

**Key Fields:**
- `uid` (String, Primary Key, Foreign Key to FileObjectEntry)
- `vendor` (String): Manufacturer name
- `device_name` (String): Device model name
- `device_class` (String): Device category (e.g., "Router", "Camera")
- `device_part` (String, Optional): Specific part/component
- `version` (String): Firmware version
- `release_date` (Date): Official release date
- `submission_date` (Float): Unix timestamp of upload to FACT
- `firmware_tags` (ARRAY[String]): User-assigned tags

The Human-Readable Identifier (HID) format for firmware is: `{vendor} {device_name} - {device_part} {version} ({device_class})`

Sources: [src/storage/db_interface_frontend.py:67-69](), [src/storage/db_interface_frontend.py:230-232](), [src/test/integration/storage/test_db_interface_frontend.py:43-46]()

### AnalysisEntry

`AnalysisEntry` stores results from analysis plugins executed on files or firmware.

**Key Fields:**
- `uid` (String, Foreign Key): References the analyzed FileObjectEntry
- `plugin` (String): Name of the analysis plugin
- `result` (JSONB): Plugin-specific analysis results
- `summary` (ARRAY[String]): Summary items for aggregation
- `tags` (JSONB): Analysis-generated tags
- `system_version` (String, Optional): FACT system version
- `plugin_version` (String): Version of the analysis plugin

**Composite Primary Key:** `(uid, plugin)`

The `result` field is a flexible JSONB column that can store arbitrary plugin-specific data, enabling queries like `result['mime']` or `result['nested']['key']`.

Sources: [src/storage/db_interface_frontend.py:304-308](), [src/storage/query_conversion.py:134-148]()

### VirtualFilePath

`VirtualFilePath` tracks the location of files within their parent containers, supporting files that appear in multiple locations or multiple firmware images.

**Key Fields:**
- `file_uid` (String, Foreign Key): The file's UID
- `parent_uid` (String, Foreign Key): The container's UID
- `file_path` (String): Path within the parent (e.g., "/usr/bin/busybox")

A file can have multiple VirtualFilePath entries if it appears in multiple locations or belongs to multiple firmware images. The relationship `VirtualFilePath` → `FileObjectEntry` → `FirmwareEntry` enables path resolution within specific firmware contexts.

Sources: [src/storage/db_interface_common.py:157-175](), [src/storage/db_interface_frontend.py:463-491]()

### Auxiliary Entities

**StatsEntry:**
- `name` (String, Primary Key): Statistic identifier
- `data` (JSONB): Arbitrary statistics data

**SearchCacheEntry:**
- `uid` (String, Primary Key): Cache entry identifier
- `query` (String): Original search query
- `yara_rule` (String): YARA rule used
- `match_data` (JSONB): Binary search results

**ComparisonEntry:**
- `comparison_id` (String, Primary Key): Unique comparison identifier
- `result` (JSONB): Comparison results

Sources: [src/test/integration/storage/test_db_interface_stats.py:6](), [src/storage/db_interface_frontend.py:16-24]()

---

## Schema Relationships

```mermaid
erDiagram
    FileObjectEntry ||--o| FirmwareEntry : "is_firmware=True"
    FileObjectEntry ||--o{ AnalysisEntry : "uid"
    FileObjectEntry ||--o{ VirtualFilePath : "file_uid"
    FileObjectEntry }o--o{ FileObjectEntry : "included_files_table"
    FirmwareEntry }o--o{ FileObjectEntry : "fw_files_table"
    
    FileObjectEntry {
        string uid PK
        string file_name
        int size
        int depth
        jsonb comments
        bool is_firmware
    }
    
    FirmwareEntry {
        string uid PK_FK
        string vendor
        string device_name
        string device_class
        string device_part
        string version
        date release_date
        float submission_date
        array firmware_tags
    }
    
    AnalysisEntry {
        string uid PK_FK
        string plugin PK
        jsonb result
        array summary
        jsonb tags
        string plugin_version
    }
    
    VirtualFilePath {
        string file_uid PK_FK
        string parent_uid PK_FK
        string file_path PK
    }
```

**Diagram: Core Entity-Relationship Structure**

Sources: [src/storage/db_interface_frontend.py:16-24](), [src/storage/db_interface_common.py:16-23]()

---

## Association Tables

Two association tables manage the many-to-many relationships between files:

### fw_files_table

Associates firmware with all files recursively contained within it (flattened hierarchy).

**Columns:**
- `root_uid` (String, Foreign Key): Firmware UID
- `file_uid` (String, Foreign Key): File UID

This table enables efficient queries for "all files in firmware X" without recursive traversal. When a firmware is inserted, the backend populates this table with all descendant files.

**Usage Examples:**
- Get all files in firmware: [src/storage/db_interface_common.py:291-295]()
- Filter files by root firmware: [src/storage/db_interface_frontend.py:444-450]()
- Get root firmware UID: [src/storage/db_interface_frontend.py:442-450]()

Sources: [src/storage/db_interface_common.py:96-103](), [src/storage/db_interface_frontend.py:444-450]()

### included_files_table

Represents direct parent-child relationships between files (one level of containment).

**Columns:**
- `parent_uid` (String, Foreign Key): Container UID
- `child_uid` (String, Foreign Key): Included file UID

This table captures the immediate inclusion structure, enabling file tree reconstruction. A firmware containing a TAR archive containing an ELF file would have:
- `fw_files_table`: (firmware → TAR), (firmware → ELF)
- `included_files_table`: (firmware → TAR), (TAR → ELF)

**Usage Examples:**
- Get direct children: [src/storage/db_interface_frontend.py:311-319]()
- Build file tree paths: [src/storage/db_interface_common.py:229-249]()
- Recursive file traversal: [src/storage/db_interface_common.py:302-309]()

Sources: [src/storage/db_interface_frontend.py:311-319](), [src/storage/db_interface_common.py:229-249]()

---

## Relationship Patterns

```mermaid
graph TB
    subgraph "Example: Firmware with Nested Files"
        FW["FirmwareEntry<br/>uid: fw_abc<br/>is_firmware: True"]
        FO_FW["FileObjectEntry<br/>uid: fw_abc"]
        TAR["FileObjectEntry<br/>uid: tar_123"]
        ELF["FileObjectEntry<br/>uid: elf_456"]
    end
    
    subgraph "fw_files_table<br/>(Flattened Hierarchy)"
        FW_FILES_1["(fw_abc, tar_123)"]
        FW_FILES_2["(fw_abc, elf_456)"]
    end
    
    subgraph "included_files_table<br/>(Direct Relationships)"
        INCL_1["(fw_abc, tar_123)"]
        INCL_2["(tar_123, elf_456)"]
    end
    
    subgraph "VirtualFilePath<br/>(Path Information)"
        VFP_TAR["file_uid: tar_123<br/>parent_uid: fw_abc<br/>file_path: /filesystem.tar"]
        VFP_ELF["file_uid: elf_456<br/>parent_uid: tar_123<br/>file_path: /bin/busybox"]
    end
    
    subgraph "AnalysisEntry<br/>(Analysis Results)"
        ANALYSIS_FW["uid: fw_abc<br/>plugin: file_type<br/>result: {mime: 'firmware/image'}"]
        ANALYSIS_TAR["uid: tar_123<br/>plugin: file_type<br/>result: {mime: 'application/x-tar'}"]
        ANALYSIS_ELF["uid: elf_456<br/>plugin: elf_analysis<br/>result: {libraries: [libc.so.6]}"]
    end
    
    FW -.is_a.-> FO_FW
    FO_FW --> FW_FILES_1
    FO_FW --> FW_FILES_2
    FO_FW --> INCL_1
    TAR --> INCL_2
    FO_FW --> ANALYSIS_FW
    TAR --> ANALYSIS_TAR
    ELF --> ANALYSIS_ELF
    TAR --> VFP_TAR
    ELF --> VFP_ELF
```

**Diagram: Example Data Structure for Nested Files**

This diagram shows how a firmware containing a TAR archive with an ELF binary is represented across the different tables. Note that:
- `fw_files_table` contains all files recursively (both TAR and ELF)
- `included_files_table` contains only direct containment (FW→TAR, TAR→ELF)
- Each file can have multiple `VirtualFilePath` entries
- Each file can have multiple `AnalysisEntry` records (one per plugin)

Sources: [src/test/integration/storage/helper.py:23-36](), [src/storage/db_interface_common.py:286-309]()

---

## Firmware as Specialized FileObject

FACT uses single-table inheritance where `FirmwareEntry` extends `FileObjectEntry`. This design allows firmware to be treated as files while maintaining firmware-specific metadata.

**Key Implementation Details:**

1. **Dual Representation:** Each firmware has:
   - A `FirmwareEntry` row with metadata (vendor, device_name, etc.)
   - A corresponding `FileObjectEntry` row where `is_firmware=True`
   - Both share the same `uid` (Primary Key / Foreign Key relationship)

2. **Querying:**
   - `is_firmware=True`: Identifies root firmware objects
   - Join `FileObjectEntry` with `FirmwareEntry` on `uid` to access firmware metadata
   - Example: [src/storage/db_interface_common.py:53-56]()

3. **Root Firmware Relationship:**
   - FileObjects reference firmware through `parent_firmware_uids` (many-to-many)
   - Implemented via `fw_files_table` association table
   - Enables queries like "show all files in this firmware"

Sources: [src/storage/db_interface_common.py:67-82](), [src/storage/db_interface_frontend.py:62-64]()

---

## Analysis Results Storage

Analysis results are stored in the `AnalysisEntry` table with a flexible JSONB `result` field that accommodates plugin-specific data structures.

### Result Field Structure

Each plugin defines its own schema within the `result` JSONB column. Common patterns include:

```python
# Simple key-value results
{'mime': 'application/x-executable', 'full': 'ELF 64-bit'}

# Nested structures
{'nested': {'key': 'value'}, 'list': ['item1', 'item2']}

# Complex analysis data
{'libraries': ['libc.so.6'], 'symbols': [...], 'sections': [...]}
```

### Query Capabilities

The JSONB type enables sophisticated queries:

| Query Type | Example | SQL Operation |
|------------|---------|---------------|
| Exact match | `result['mime'] = 'application/x-tar'` | Direct JSONB key access |
| Nested keys | `result['nested']['key'] = 'value'` | Chained JSONB operators |
| Regex match | `result['foo'] ~ 'pattern'` | Text regex on JSONB field |
| Contains | `result['list'] @> '["item"]'` | JSONB containment |
| Key exists | `result ? 'key_name'` | JSONB key existence |

Query conversion from MongoDB-style syntax to SQL is handled by [src/storage/query_conversion.py:169-188]().

### Summary Field

The `summary` field (ARRAY[String]) stores aggregatable values that appear across multiple files:

- Used for statistics generation
- Propagated to parent firmware
- Example: `['OpenSSL 1.1.1', 'CVE-2021-1234']`

Summary aggregation is performed by [src/storage/db_interface_common.py:327-348]().

Sources: [src/storage/db_interface_frontend.py:302-308](), [src/storage/query_conversion.py:141-188](), [src/test/integration/storage/test_db_interface_frontend.py:214-228]()

---

## Virtual File Paths

The `VirtualFilePath` table enables FACT to track where files appear within firmware, supporting several complex scenarios:

### Multiple Paths for Same File

A single file (identified by UID) may appear at multiple paths:
- Hard links in filesystems
- Same file included in multiple locations
- Duplicate files with identical content

Example:
```
file_uid: elf_abc
parent_uid: fw_123
file_path: /bin/busybox

file_uid: elf_abc
parent_uid: fw_123
file_path: /usr/bin/busybox
```

### Multiple Parent Containers

A file may belong to multiple firmware images:
- Shared libraries across firmware versions
- Common configuration files
- Reused binaries

Query with `root_uid` parameter filters paths to specific firmware: [src/storage/db_interface_common.py:157-175]()

### Path Resolution for Links

Symbolic links are resolved using the `find_link_target()` method:
1. Parse target path from link metadata
2. Resolve relative paths (e.g., `../bin/foo`)
3. Query VirtualFilePath for matching paths
4. Return target file UID

Implementation: [src/storage/db_interface_frontend.py:463-491]()

### File Tree Generation

The file tree is constructed by:
1. Loading VirtualFilePath entries for all files
2. Parsing paths into hierarchical structure
3. Creating virtual directory nodes
4. Attaching file metadata (size, MIME type)

The `VirtualPathFileTree` class performs this transformation: [src/web_interface/file_tree/file_tree.py]() (referenced in [src/storage/db_interface_frontend.py:271]())

Sources: [src/storage/db_interface_common.py:157-211](), [src/storage/db_interface_frontend.py:463-491](), [src/test/integration/storage/test_db_interface_common.py:311-346]()

---

## Query Patterns and Indexes

### Common Query Operations

**Get Object by UID:**
```python
session.get(FileObjectEntry, uid)  # Primary key lookup
```
[src/storage/db_interface_common.py:84-94]()

**Get All Files in Firmware:**
```python
select(fw_files_table.c.file_uid).where(fw_files_table.c.root_uid == fw_uid)
```
[src/storage/db_interface_common.py:291-295]()

**Get Analysis Result:**
```python
select(AnalysisEntry).filter_by(uid=uid, plugin=plugin)
```
[src/storage/db_interface_common.py:143-149]()

**Search by Analysis Result (JSONB):**
```python
AnalysisEntry.result['nested']['key'] == value
```
[src/storage/query_conversion.py:169-188]()

### Recursive Queries

File tree path generation uses PostgreSQL recursive CTEs to traverse parent-child relationships:

```mermaid
graph LR
    A["Initial Query:<br/>SELECT * FROM included_files<br/>WHERE child_uid IN (target_uids)"]
    B["Recursive Part:<br/>Join with parents<br/>until root reached"]
    C["Result:<br/>All paths from<br/>files to roots"]
    
    A --> B
    B --> C
```

**Diagram: Recursive File Tree Path Query**

Implementation: [src/storage/db_interface_common.py:229-282]()

### Performance Considerations

The schema design includes several optimizations:

1. **Flattened Hierarchy:** `fw_files_table` avoids recursive queries for "all files in firmware"
2. **JSONB Indexing:** GIN indexes on `AnalysisEntry.result` enable fast JSON queries
3. **Array Operations:** PostgreSQL array functions for `summary` aggregation
4. **Composite Keys:** `(uid, plugin)` enables efficient analysis lookups

Sources: [src/storage/db_interface_common.py:229-282](), [src/storage/db_interface_frontend.py:302-319]()

---

## Data Integrity and Constraints

### Primary Keys and Foreign Keys

- **FileObjectEntry.uid:** Primary key (String/SHA256)
- **FirmwareEntry.uid:** Foreign key to FileObjectEntry.uid (one-to-one)
- **AnalysisEntry:** Composite primary key `(uid, plugin)`
- **VirtualFilePath:** Composite primary key `(file_uid, parent_uid, file_path)`

### Cascading Deletes

When firmware is deleted:
1. Associated `fw_files_table` entries are removed
2. `included_files_table` entries are cleaned
3. `VirtualFilePath` entries are deleted
4. `AnalysisEntry` records are removed
5. The `FileObjectEntry` is deleted last

Orphaned files (files with no parent firmware) are prevented by foreign key constraints.

### NULL Handling

- Optional fields: `device_part`, `system_version` can be NULL
- Empty arrays: `summary`, `firmware_tags` default to empty arrays `[]`
- Missing JSON keys: JSONB fields return NULL for non-existent keys

Sources: [src/storage/db_interface_common.py:42-64](), [src/test/integration/storage/test_db_interface_frontend.py:550-559]()

---

## Schema Evolution and Versioning

### Plugin Version Tracking

Each `AnalysisEntry` records:
- `plugin_version`: Version of the analysis plugin
- `system_version`: FACT system version at analysis time

This enables cache invalidation when plugins are updated: [src/scheduler/analysis/analysis_scheduler.py]() checks versions before reusing cached results.

### Migration Considerations

The schema supports:
- Adding new JSONB keys without schema changes
- Evolving analysis result formats
- Backward-compatible summary structures

Old analysis results remain queryable even after plugin updates, though they may be marked for re-analysis based on version checks.

Sources: [src/storage/db_interface_common.py:143-155](), [src/test/integration/storage/test_db_interface_common.py:119-128]()

---

## Summary Table

| Entity | Purpose | Key Relationships | Special Features |
|--------|---------|-------------------|------------------|
| FileObjectEntry | Base entity for all files | Parent/child via `included_files_table` | `is_firmware` flag for type discrimination |
| FirmwareEntry | Firmware metadata | One-to-one with FileObjectEntry | Device attributes, tags, submission tracking |
| AnalysisEntry | Analysis results | Many-to-one with FileObjectEntry | JSONB result field, composite PK |
| VirtualFilePath | File path tracking | Many-to-one with FileObjectEntry | Supports multiple paths per file |
| fw_files_table | Firmware-to-files mapping | Flattened file hierarchy | Enables fast "all files in FW" queries |
| included_files_table | Direct containment | Parent-child relationships | Supports file tree reconstruction |

Sources: [src/storage/db_interface_frontend.py:16-24](), [src/storage/db_interface_common.py:16-23](), [src/test/integration/storage/test_db_interface_frontend.py:23-92]()

---

# Page: Database Interfaces

# Database Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/storage/db_interface_common.py](src/storage/db_interface_common.py)
- [src/storage/db_interface_frontend.py](src/storage/db_interface_frontend.py)
- [src/storage/query_conversion.py](src/storage/query_conversion.py)
- [src/test/integration/storage/helper.py](src/test/integration/storage/helper.py)
- [src/test/integration/storage/test_db_interface_common.py](src/test/integration/storage/test_db_interface_common.py)
- [src/test/integration/storage/test_db_interface_frontend.py](src/test/integration/storage/test_db_interface_frontend.py)
- [src/test/integration/storage/test_db_interface_stats.py](src/test/integration/storage/test_db_interface_stats.py)

</details>



## Purpose and Scope

This document describes the database interface layer that provides access to FACT's PostgreSQL database. The interface layer is organized into a hierarchy of specialized classes, each responsible for specific types of database operations. These interfaces abstract SQLAlchemy operations and provide high-level methods for querying and manipulating firmware, file objects, analysis results, and related data.

For information about the underlying database schema, see [Database Schema](#6.1). For details on query construction and search functionality, see [Query System](#6.3).

## Interface Hierarchy

The database interfaces follow a strict separation of concerns, with read-only operations at the base and increasingly specialized functionality in derived classes.

```mermaid
classDiagram
    class ReadOnlyDbInterface {
        <<abstract>>
        +get_read_only_session()
        +connection
        +engine
    }
    
    class DbInterfaceCommon {
        +exists(uid)
        +is_firmware(uid)
        +get_object(uid)
        +get_firmware(uid)
        +get_file_object(uid)
        +get_analysis(uid, plugin)
        +get_vfps(uid)
        +get_summary(fo, plugin)
        +get_all_files_in_fw(fw_uid)
        +get_firmware_number()
    }
    
    class FrontEndDbInterface {
        +get_hid(uid, root_uid)
        +generic_search(search_dict)
        +get_last_added_firmwares(limit)
        +get_device_class_list()
        +generate_file_tree_level(uid)
        +rest_get_firmware_uids()
        +find_missing_analyses()
        +get_query_from_cache(query_id)
    }
    
    class BackendDbInterface {
        +add_object(fo)
        +add_analysis(uid, plugin, analysis)
        +update_object_field(uid, field)
    }
    
    class StatsUpdateDbInterface {
        +update_statistic(name, data)
        +get_count(firmware)
        +get_sum(field, firmware)
        +get_avg(field, firmware)
        +count_distinct_values(field)
    }
    
    class ComparisonDbInterface {
        +add_comparison_result(comparison)
        +get_comparison_result(uid)
        +comparison_exists(uid)
    }
    
    class StatsDbViewer {
        +get_statistic(name)
        +get_stats_list(*names)
    }
    
    ReadOnlyDbInterface <|-- DbInterfaceCommon
    DbInterfaceCommon <|-- FrontEndDbInterface
    DbInterfaceCommon <|-- BackendDbInterface
    DbInterfaceCommon <|-- StatsUpdateDbInterface
    DbInterfaceCommon <|-- ComparisonDbInterface
    ReadOnlyDbInterface <|-- StatsDbViewer
```

**Sources:** [src/storage/db_interface_common.py:41](), [src/storage/db_interface_frontend.py:45](), [src/test/integration/storage/test_db_interface_stats.py:5]()

## ReadOnlyDbInterface (Base Class)

`ReadOnlyDbInterface` is the abstract base class that provides session management for read-only database access. All other database interfaces inherit from this class either directly or indirectly.

### Key Responsibilities

| Responsibility | Description |
|---|---|
| Session Management | Provides `get_read_only_session()` context manager for database queries |
| Connection Pooling | Maintains SQLAlchemy engine and connection instances |
| Transaction Isolation | Ensures read-only operations don't create write locks |

The base interface does not implement any query methods—it only provides the infrastructure for database access.

**Sources:** [src/storage/db_interface_common.py:41]()

## DbInterfaceCommon

`DbInterfaceCommon` provides core read operations used by both frontend and backend components. This class implements operations that are needed across all parts of the system.

### Object Retrieval Methods

The interface provides three primary methods for retrieving objects:

```mermaid
graph LR
    A["get_object(uid)"] --> B{is_firmware?}
    B -->|Yes| C["get_firmware(uid)"]
    B -->|No| D["get_file_object(uid)"]
    C --> E["Firmware object"]
    D --> F["FileObject"]
```

| Method | Returns | Description |
|---|---|---|
| `get_object(uid)` | `FileObject` or `Firmware` | Auto-detects type and returns appropriate object |
| `get_firmware(uid)` | `Firmware` | Retrieves firmware with analysis tags from children |
| `get_file_object(uid)` | `FileObject` | Retrieves file object with VFPs and parent firmware |
| `get_objects_by_uid_list(uid_list)` | `list[FileObject]` | Batch retrieval with relationships pre-loaded |

**Sources:** [src/storage/db_interface_common.py:67-141](), [src/test/integration/storage/test_db_interface_common.py:17-60]()

### Existence Checking

| Method | Returns | Description |
|---|---|---|
| `exists(uid)` | `bool` | Checks if any object with UID exists |
| `is_firmware(uid)` | `bool` | Checks if UID corresponds to firmware |
| `all_uids_found_in_database(uid_list)` | `bool` | Validates all UIDs in list exist |
| `uid_list_exists(uid_list)` | `set[str]` | Returns subset of UIDs that exist |

**Sources:** [src/storage/db_interface_common.py:42-63](), [src/test/integration/storage/test_db_interface_common.py:63-81]()

### Virtual File Path (VFP) Operations

Virtual file paths track where files appear within firmware containers. Multiple methods support different VFP query patterns:

```mermaid
graph TB
    VFP["Virtual File Path Query"]
    VFP --> M1["get_vfps(uid, parent_uid, root_uid)"]
    VFP --> M2["get_vfps_for_uid_list(uid_list, root_uid)"]
    VFP --> M3["get_vfps_in_parent(parent_uid)"]
    VFP --> M4["get_file_tree_path(uid, root_uid)"]
    
    M1 --> R1["dict[parent_uid, list[path]]"]
    M2 --> R2["dict[uid, dict[parent_uid, list[path]]]"]
    M3 --> R3["dict[uid, list[path]]"]
    M4 --> R4["list[list[uid]] (paths as uid lists)"]
```

**Sources:** [src/storage/db_interface_common.py:157-282](), [src/test/integration/storage/test_db_interface_common.py:292-365]()

### Summary and Tag Collection

Summaries aggregate analysis results across included files:

| Method | Purpose |
|---|---|
| `get_summary(fo, plugin)` | Collects summary data from object and all included files |
| `get_complete_object_including_all_summaries(uid)` | Returns object with all summaries populated |
| `_collect_analysis_tags_from_children(uid)` | Aggregates propagating tags from child files |

The summary system enables displaying aggregated statistics, such as "this firmware contains 5 files with SSL certificates" without re-analyzing every file.

**Sources:** [src/storage/db_interface_common.py:313-371](), [src/test/integration/storage/test_db_interface_common.py:130-268]()

### Included Files Operations

These methods handle the recursive file containment relationships:

| Method | Returns | Description |
|---|---|---|
| `get_all_files_in_fw(fw_uid)` | `set[str]` | All file UIDs recursively contained in firmware |
| `get_all_files_in_fo(fo)` | `set[str]` | All file UIDs recursively contained in file object |
| `get_list_of_all_included_files(fo)` | `set[str]` | Wrapper that delegates to appropriate method |

**Sources:** [src/storage/db_interface_common.py:286-309](), [src/test/integration/storage/test_db_interface_common.py:94-105]()

### Counting and Statistics

| Method | Returns | Description |
|---|---|---|
| `get_firmware_number(query)` | `int` | Count of firmware matching optional query |
| `get_file_object_number(query)` | `int` | Count of file objects matching optional query |

**Sources:** [src/storage/db_interface_common.py:375-395](), [src/test/integration/storage/test_db_interface_common.py:167-193]()

## FrontEndDbInterface

`FrontEndDbInterface` extends `DbInterfaceCommon` with read-only operations specifically for the web interface. It provides optimized queries for displaying firmware information, searching, and generating UI elements.

### Human-Readable Identifiers (HIDs)

HIDs convert UIDs into readable strings for display in the web interface:

```mermaid
graph LR
    A["get_hid(uid, root_uid)"] --> B{is_firmware?}
    B -->|Yes| C["vendor device_name - version (class)"]
    B -->|No| D["get_hid_fo(uid, root_uid)"]
    D --> E["Virtual file path"]
    E --> F{VFP exists?}
    F -->|Yes| G["Return path"]
    F -->|No| H["Return file_name"]
```

| Method | Returns | Description |
|---|---|---|
| `get_hid(uid, root_uid)` | `str` | Human-readable identifier for single UID |
| `get_hid_dict(uid_set, root_uid)` | `dict[str, str]` | HIDs for multiple UIDs (batch operation) |
| `get_file_name(uid)` | `str` | Simple file name lookup |

For firmware: `"test_vendor test_router - 0.1 (Router)"`  
For files: `"/folder/file.bin"` (virtual path in container)

**Sources:** [src/storage/db_interface_frontend.py:53-127](), [src/test/integration/storage/test_db_interface_frontend.py:43-76]()

### Generic Search System

The `generic_search()` method provides flexible querying with MongoDB-style query dicts:

| Parameter | Type | Description |
|---|---|---|
| `search_dict` | `dict` | MongoDB-style query (e.g., `{"vendor": "cisco"}`) |
| `skip` | `int` | Number of results to skip (pagination) |
| `limit` | `int` | Maximum results to return |
| `only_fo_parent_firmware` | `bool` | Return only parent firmware of matching files |
| `inverted` | `bool` | Invert the search results |
| `as_meta` | `bool` | Return `MetaEntry` objects instead of UIDs |

The method returns either UIDs or `MetaEntry` named tuples containing `(uid, hid, tags, submission_date)`.

**Sources:** [src/storage/db_interface_frontend.py:179-249](), [src/test/integration/storage/test_db_interface_frontend.py:121-392]()

### Search Query Types

The interface supports various query operators:

| Operator | Example | Description |
|---|---|---|
| Exact match | `{"vendor": "cisco"}` | Direct equality |
| `$regex` | `{"file_name": {"$regex": ".*\\.zip"}}` | Regular expression |
| `$like` | `{"file_name": {"$like": "config"}}` | Case-insensitive substring |
| `$lt`, `$gt` | `{"size": {"$lt": 1000}}` | Numeric comparison |
| `$contains` | `{"firmware_tags": {"$contains": ["encrypted"]}}` | Array contains |
| `$or` | `{"$or": {"vendor": "cisco", "size": 100}}` | Logical OR |
| `$ne` | `{"vendor": {"$ne": "cisco"}}` | Not equal |

**Sources:** [src/test/integration/storage/test_db_interface_frontend.py:127-358]()

### File Tree Generation

File tree methods generate hierarchical structures for UI display:

```mermaid
graph TB
    A["generate_file_tree_level(uid, root_uid, parent_uid)"] --> B["get_file_tree_data(uid_list, parent_uid)"]
    B --> C["_get_mime_types_for_uid_list()"]
    B --> D["_get_included_files_for_uid_list()"]
    B --> E["get_vfps_for_uid_list()"]
    C --> F["FileTreeData"]
    D --> F
    E --> F
    F --> G["VirtualPathFileTree"]
    G --> H["FileTreeNode generator"]
```

| Method | Returns | Description |
|---|---|---|
| `generate_file_tree_level(uid, root_uid, parent_uid)` | Generator of `FileTreeNode` | Generates nodes for one level of tree |
| `get_file_tree_data(uid_list, parent_uid)` | `list[FileTreeData]` | Retrieves data for file tree construction |
| `generate_file_tree_nodes_for_uid_list(uid_list, root_uid, parent_uid)` | Generator | Generates nodes for multiple UIDs |

**Sources:** [src/storage/db_interface_frontend.py:252-319](), [src/test/integration/storage/test_db_interface_frontend.py:436-475]()

### Nice List Data

The "nice list" displays file information in tables:

```mermaid
graph LR
    A["get_data_for_nice_list(uid_list, root_uid)"] --> B["Get mime types"]
    A --> C["Get file tree paths"]
    A --> D["Get basic file info"]
    B --> E["Replace UIDs with HIDs"]
    C --> E
    D --> E
    E --> F["List of dicts with:<br/>uid, size, file_name,<br/>mime-type, current_virtual_path"]
```

Each entry contains: `uid`, `size`, `file_name`, `mime-type`, `current_virtual_path` (list of HID paths)

**Sources:** [src/storage/db_interface_frontend.py:78-109](), [src/test/integration/storage/test_db_interface_frontend.py:78-92]()

### Firmware Metadata Queries

| Method | Returns | Description |
|---|---|---|
| `get_last_added_firmwares(limit)` | `list[MetaEntry]` | Most recently uploaded firmware |
| `get_device_class_list()` | `list[str]` | All distinct device classes |
| `get_vendor_list()` | `list[str]` | All distinct vendors |
| `get_tag_list()` | `list[str]` | All firmware tags used |
| `get_device_name_dict()` | `dict` | Nested dict: `{class: {vendor: [names]}}` |
| `get_other_versions_of_firmware(fw)` | `list[tuple]` | Other versions of same device |

**Sources:** [src/storage/db_interface_frontend.py:46-169](), [src/test/integration/storage/test_db_interface_frontend.py:23-118]()

### REST API Support

Methods optimized for REST API pagination:

| Method | Returns | Description |
|---|---|---|
| `rest_get_firmware_uids(offset, limit, query, recursive)` | `list[str]` | Firmware UIDs with pagination |
| `rest_get_file_object_uids(offset, limit, query)` | `list[str]` | File object UIDs with pagination |

The `recursive` parameter in `rest_get_firmware_uids()` enables searching for firmware by included file properties.

**Sources:** [src/storage/db_interface_frontend.py:323-342](), [src/test/integration/storage/test_db_interface_frontend.py:498-548]()

### Analysis Status Tracking

| Method | Returns | Description |
|---|---|---|
| `find_missing_analyses()` | `dict[fw_uid, set[fo_uid]]` | Files missing analyses that firmware has |
| `find_failed_analyses()` | `dict[plugin, set[uid]]` | Objects with failed analysis results |

These methods help identify incomplete or problematic analyses in the database.

**Sources:** [src/storage/db_interface_frontend.py:346-375](), [src/test/integration/storage/test_db_interface_frontend.py:550-567]()

### Search Cache Operations

The search cache stores YARA binary search results:

| Method | Returns | Description |
|---|---|---|
| `get_query_from_cache(query_id)` | `CachedQuery` or `None` | Retrieves cached search by ID |
| `get_total_cached_query_count()` | `int` | Total number of cached searches |
| `search_query_cache(offset, limit)` | `list[tuple]` | Paginated cache listing |

`CachedQuery` is a named tuple containing: `(query: str, yara_rule: str, match_data: dict)`

**Sources:** [src/storage/db_interface_frontend.py:379-401](), [src/test/integration/storage/test_db_interface_frontend.py:582-613]()

### Dependency Graph Data

For generating ELF library dependency graphs:

```python
get_data_for_dependency_graph(uid: str) -> list[DepGraphData]
```

Returns `DepGraphData` named tuples containing: `(uid, file_name, virtual_file_paths, mime, full_type, libraries)`

The method joins file type analysis and ELF analysis results to provide all data needed for dependency visualization.

**Sources:** [src/storage/db_interface_frontend.py:405-440](), [src/test/integration/storage/test_db_interface_frontend.py:615-631]()

### Symbolic Link Resolution

```python
find_link_target(virtual_file_path: dict, root_uid: str, target_path: str) -> str | None
```

Resolves symbolic link targets by searching for files at the target path, handling both absolute paths (starting with `/`) and relative paths (e.g., `../bin/foo`).

**Sources:** [src/storage/db_interface_frontend.py:463-491](), [src/test/integration/storage/test_db_interface_frontend.py:640-660]()

## BackendDbInterface

`BackendDbInterface` (not shown in provided files, but referenced in tests) extends `DbInterfaceCommon` with write operations. This interface is used exclusively by backend components that process firmware and generate analysis results.

### Write Operations

Based on test usage patterns:

| Method | Purpose |
|---|---|
| `add_object(fo)` | Inserts new `FileObject` or `Firmware` |
| `insert_object(fo)` | Alias for `add_object()` |
| `insert_multiple_objects(*objects)` | Batch insert optimization |
| `add_analysis(uid, plugin, analysis)` | Adds analysis results to existing object |
| `update_object_field(uid, field, value)` | Updates specific object field |

The interface ensures proper transaction management and relationship updates when inserting objects with parent-child relationships.

**Sources:** [src/test/integration/storage/test_db_interface_common.py:19-85](), [src/test/integration/storage/test_db_interface_frontend.py:23-660]()

## StatsUpdateDbInterface

`StatsUpdateDbInterface` provides methods for generating and updating statistics stored in the `StatsEntry` table.

### Statistics Storage

```python
update_statistic(name: str, data: dict) -> None
```

Stores or updates a statistic entry. The `data` dict is stored as JSONB, allowing flexible schema.

**Sources:** [src/test/integration/storage/test_db_interface_stats.py:21-41]()

### Aggregation Methods

| Method | Returns | Description |
|---|---|---|
| `get_count(firmware)` | `int` | Count firmware or file objects |
| `get_sum(field, firmware, q_filter)` | `float` | Sum numeric field |
| `get_avg(field, firmware, q_filter)` | `float` | Average of numeric field |

All methods support optional `q_filter` dict to restrict aggregation to matching objects.

**Sources:** [src/test/integration/storage/test_db_interface_stats.py:68-156]()

### Distinct Value Counting

```mermaid
graph TB
    A["Count Distinct Operations"] --> B["count_distinct_values(field)"]
    A --> C["count_distinct_in_analysis(field, plugin)"]
    A --> D["count_distinct_values_in_array(field, plugin)"]
    A --> E["count_values_in_summary(plugin, firmware)"]
    
    B --> F["Counts distinct values in table field"]
    C --> G["Counts distinct values in analysis result JSON"]
    D --> H["Counts elements in JSONB array field"]
    E --> I["Counts occurrences in summary arrays"]
```

All methods return `list[tuple[value, count]]` sorted by count descending.

**Sources:** [src/test/integration/storage/test_db_interface_stats.py:158-228]()

### Unpacker Statistics

Specialized methods for unpacker analysis:

| Method | Returns | Description |
|---|---|---|
| `get_used_unpackers(q_filter)` | `list[tuple]` | Unpacker usage counts |
| `get_unpacking_file_types(summary_item, q_filter)` | `list[tuple]` | MIME types by unpacker summary |
| `get_unpacking_entropy(summary_item, q_filter)` | `float` | Average entropy for unpacker category |

**Sources:** [src/test/integration/storage/test_db_interface_stats.py:261-317]()

## StatsDbViewer

`StatsDbViewer` provides read-only access to statistics without write capabilities. This is used by the frontend to display statistics without requiring backend database permissions.

| Method | Returns | Description |
|---|---|---|
| `get_statistic(name)` | `dict` or `None` | Retrieves single statistic by name |
| `get_stats_list(*names)` | `list[dict]` | Retrieves multiple statistics |

Retrieved statistics include an `_id` field containing the statistic name.

**Sources:** [src/test/integration/storage/test_db_interface_stats.py:16-66]()

## ComparisonDbInterface

`ComparisonDbInterface` (not shown in provided files, but referenced in overview) manages firmware comparison results.

### Expected Methods

| Method | Purpose |
|---|---|
| `add_comparison_result(comparison)` | Stores comparison result |
| `get_comparison_result(comparison_id)` | Retrieves comparison by ID |
| `comparison_exists(comparison_id)` | Checks if comparison exists |

Comparisons are stored in the `ComparisonEntry` table with results as JSONB.

**Sources:** Inferred from system architecture diagrams

## Session Management Pattern

All database interfaces use consistent session management:

```mermaid
graph LR
    A["Database Interface Method"] --> B["with self.get_read_only_session() as session:"]
    B --> C["Execute SQLAlchemy queries"]
    C --> D["Process results"]
    D --> E["Return data"]
    B --> F["Session auto-closes"]
    F --> G["Connection returned to pool"]
```

The `get_read_only_session()` context manager:
- Acquires database connection from pool
- Creates session with read-only transaction
- Automatically closes session and releases connection
- Handles exceptions and ensures cleanup

**Sources:** [src/storage/db_interface_common.py:43-395]()

## Analysis Filter Pattern

Object retrieval methods accept `analysis_filter` parameter:

```python
db.get_firmware(uid, analysis_filter=['file_type', 'crypto_material'])
```

This filters which analyses are loaded into the returned object's `processed_analysis` dict, improving performance when only specific analyses are needed.

**Sources:** [src/storage/db_interface_common.py:67-94](), [src/test/integration/storage/test_db_interface_common.py:28-36]()

## Batch Operations Optimization

Several methods provide batch alternatives to single-object queries:

| Single Operation | Batch Alternative | Benefit |
|---|---|---|
| `get_object(uid)` | `get_objects_by_uid_list(uid_list)` | Single query with joins |
| `get_vfps(uid)` | `get_vfps_for_uid_list(uid_list)` | Reduces query count |
| `get_file_tree_path(uid)` | `get_file_tree_path_for_uid_list(uid_list)` | Shared recursive query |
| `get_parent_fw(uid)` | `get_parent_fw_for_uid_list(uid_list)` | Single aggregation query |

Batch operations are critical for performance when displaying file lists or search results.

**Sources:** [src/storage/db_interface_common.py:96-249]()

## Query Conversion Integration

All search operations delegate to `query_conversion` module for translating MongoDB-style queries to SQLAlchemy:

```mermaid
graph LR
    A["generic_search(search_dict)"] --> B["build_generic_search_query()"]
    B --> C["build_query_from_dict()"]
    C --> D["SQLAlchemy Select object"]
    D --> E["Execute query"]
    E --> F["Return results"]
```

The conversion layer handles:
- Firmware vs. file object queries
- Analysis result JSON path traversal
- Array operations (`$contains`, `$overlap`)
- Logical operators (`$or`, `$ne`)

For detailed query syntax, see [Query System](#6.3).

**Sources:** [src/storage/query_conversion.py:25-189](), [src/storage/db_interface_frontend.py:179-195]()

---

# Page: Query System

# Query System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/storage/db_interface_common.py](src/storage/db_interface_common.py)
- [src/storage/db_interface_frontend.py](src/storage/db_interface_frontend.py)
- [src/storage/query_conversion.py](src/storage/query_conversion.py)
- [src/test/integration/storage/helper.py](src/test/integration/storage/helper.py)
- [src/test/integration/storage/test_db_interface_common.py](src/test/integration/storage/test_db_interface_common.py)
- [src/test/integration/storage/test_db_interface_frontend.py](src/test/integration/storage/test_db_interface_frontend.py)
- [src/test/integration/storage/test_db_interface_stats.py](src/test/integration/storage/test_db_interface_stats.py)

</details>



## Purpose and Scope

The Query System provides flexible search and retrieval capabilities across FACT's database. It translates MongoDB-style query dictionaries into optimized SQL queries that can search firmware attributes, file object properties, and analysis results stored in JSONB columns. The system supports advanced filtering, pattern matching, and hierarchical queries across the firmware file tree.

For database schema details, see [Database Schema](#6.1). For interface hierarchy and read/write operations, see [Database Interfaces](#6.2). For virtual file path resolution, see [Virtual File Paths](#6.4).

---

## System Architecture

```mermaid
graph TB
    subgraph "Query Entry Points"
        GenericSearch["generic_search()<br/>FrontEndDbInterface"]
        RESTQueries["rest_get_firmware_uids()<br/>rest_get_file_object_uids()"]
        WebSearch["Web Interface<br/>Database Routes"]
    end
    
    subgraph "Query Translation Layer"
        BuildGeneric["build_generic_search_query()"]
        BuildFromDict["build_query_from_dict()"]
        QueryParent["query_parent_firmware()"]
    end
    
    subgraph "Filter Generation"
        DictKeyToFilter["_dict_key_to_filter()<br/>Operators: $regex, $like, $lt, $gt, $in, $ne"]
        AnalysisFilter["_add_analysis_filter_to_query()<br/>JSONB queries"]
        ArrayFilter["_get_array_filter()<br/>$contains, $overlap"]
        JSONFilter["_add_json_filter()<br/>Nested key access"]
    end
    
    subgraph "Query Types"
        FWQuery["FirmwareEntry queries<br/>vendor, device_name, version"]
        FOQuery["FileObjectEntry queries<br/>file_name, size, sha256"]
        AnalysisQuery["AnalysisEntry queries<br/>processed_analysis.plugin.key"]
        TagQuery["Tag queries<br/>firmware_tags[]"]
    end
    
    subgraph "Database Execution"
        SQLAlchemy["SQLAlchemy ORM<br/>select() queries"]
        PostgreSQL[("PostgreSQL<br/>FirmwareEntry<br/>FileObjectEntry<br/>AnalysisEntry")]
    end
    
    subgraph "Search Cache System"
        CacheEntry["SearchCacheEntry<br/>yara_rule, match_data"]
        GetCached["get_query_from_cache()"]
        SearchCache["search_query_cache()"]
    end
    
    GenericSearch --> BuildGeneric
    RESTQueries --> BuildGeneric
    WebSearch --> GenericSearch
    
    BuildGeneric --> BuildFromDict
    BuildGeneric --> QueryParent
    
    BuildFromDict --> DictKeyToFilter
    BuildFromDict --> AnalysisFilter
    BuildFromDict --> ArrayFilter
    
    AnalysisFilter --> JSONFilter
    
    DictKeyToFilter --> FWQuery
    DictKeyToFilter --> FOQuery
    AnalysisFilter --> AnalysisQuery
    ArrayFilter --> TagQuery
    
    FWQuery --> SQLAlchemy
    FOQuery --> SQLAlchemy
    AnalysisQuery --> SQLAlchemy
    TagQuery --> SQLAlchemy
    
    SQLAlchemy --> PostgreSQL
    
    GenericSearch --> GetCached
    GetCached --> CacheEntry
    SearchCache --> CacheEntry
```

**Query System Architecture**: The system translates user queries into SQL through multiple layers. The `build_query_from_dict()` function parses MongoDB-style dictionaries and generates appropriate filters for firmware attributes, file objects, and analysis results. Specialized filters handle arrays, JSONB data, and nested keys. The search cache stores YARA rule results for performance.

Sources: [src/storage/db_interface_frontend.py:179-196](), [src/storage/query_conversion.py:54-106]()

---

## Generic Search Interface

### Core Method

The `generic_search()` method in `FrontEndDbInterface` is the primary query entry point:

```python
generic_search(
    search_dict: dict,
    skip: int = 0,
    limit: int = 0,
    only_fo_parent_firmware: bool = False,
    inverted: bool = False,
    as_meta: bool = False
)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `search_dict` | `dict` | MongoDB-style query dictionary |
| `skip` | `int` | Number of results to skip (pagination) |
| `limit` | `int` | Maximum results to return |
| `only_fo_parent_firmware` | `bool` | Return parent firmware instead of matching files |
| `inverted` | `bool` | Invert the query (find firmware NOT matching) |
| `as_meta` | `bool` | Return `MetaEntry` objects instead of UIDs |

Sources: [src/storage/db_interface_frontend.py:179-196]()

### Query Flow Diagram

```mermaid
graph TB
    SearchDict["search_dict = {...}"]
    
    CheckEmpty{"search_dict<br/>== {}?"}
    CheckParent{"only_fo_parent<br/>_firmware?"}
    
    FWQuery["select(FirmwareEntry)<br/>order_by vendor, device_name"]
    ParentQuery["query_parent_firmware()"]
    FOQuery["build_query_from_dict()<br/>order_by file_name"]
    
    ApplyPagination["_apply_offset_and_limit()<br/>skip, limit"]
    
    Execute["session.execute(query)"]
    
    CheckMeta{"as_meta?"}
    
    ReturnMeta["Return MetaEntry[]<br/>uid, hid, tags"]
    ReturnUID["Return uid[]"]
    
    SearchDict --> CheckEmpty
    
    CheckEmpty -->|Yes| FWQuery
    CheckEmpty -->|No| CheckParent
    
    CheckParent -->|Yes| ParentQuery
    CheckParent -->|No| FOQuery
    
    FWQuery --> ApplyPagination
    ParentQuery --> ApplyPagination
    FOQuery --> ApplyPagination
    
    ApplyPagination --> Execute
    
    Execute --> CheckMeta
    
    CheckMeta -->|Yes| ReturnMeta
    CheckMeta -->|No| ReturnUID
```

**Query Execution Flow**: Empty queries return all firmware sorted by vendor and device name. Parent firmware queries use recursive CTEs to find firmware containing matching files. Standard queries search file objects ordered by filename. Pagination and metadata extraction occur after query execution.

Sources: [src/storage/query_conversion.py:25-33](), [src/storage/db_interface_frontend.py:179-196]()

---

## Query Syntax and Operators

### MongoDB-Style Query Dictionary

The query system accepts dictionaries with MongoDB-like syntax:

```python
# Simple equality
{'file_name': 'test.zip'}

# Comparison operators
{'size': {'$lt': 1024}}
{'size': {'$gt': 1024}}

# Pattern matching
{'file_name': {'$regex': r'.*\.bin'}}
{'file_name': {'$like': 'test'}}  # case-insensitive substring

# List operations
{'device_class': {'$in': ['Router', 'Camera']}}
{'firmware_tags': {'$contains': ['OpenSSL']}}
{'firmware_tags': {'$overlap': ['tag1', 'tag2']}}

# Negation
{'vendor': {'$ne': 'test_vendor'}}

# OR queries
{'$or': {'file_name': 'test.zip', 'size': 1024}}

# Nested analysis results
{'processed_analysis.file_type.mime': 'text/plain'}
{'processed_analysis.plugin.nested.key': 'value'}
```

### Operator Support Matrix

| Operator | SQL Translation | Supported Types | Example |
|----------|----------------|-----------------|---------|
| (none) | `=` | All | `{'vendor': 'foo'}` |
| `$regex` | `~` (regex) | String | `{'file_name': {'$regex': '.*\\.zip'}}` |
| `$like` | `ILIKE` | String | `{'file_name': {'$like': 'test'}}` |
| `$lt` | `<` | Numeric | `{'size': {'$lt': 1000}}` |
| `$gt` | `>` | Numeric | `{'size': {'$gt': 1000}}` |
| `$in` | `IN` | All | `{'vendor': {'$in': ['a', 'b']}}` |
| `$ne` | `!=` | All | `{'vendor': {'$ne': 'foo'}}` |
| `$contains` | `@>` (contains) | Array, JSONB | `{'tags': {'$contains': ['tag1']}}` |
| `$overlap` | `&&` (overlap) | Array | `{'tags': {'$overlap': ['a', 'b']}}` |
| `$exists` | `?` (has key) | JSONB | `{'result': {'$exists': 'key'}}` |

Sources: [src/storage/query_conversion.py:112-132](), [src/test/integration/storage/test_db_interface_frontend.py:127-176]()

---

## Query Translation Process

```mermaid
graph TB
    QueryDict["query_dict<br/>{'file_name': 'test.zip',<br/>'processed_analysis.plugin.key': 'value'}"]
    
    SplitKeys["Split keys by category"]
    
    AnalysisKeys["analysis_search_dict<br/>{'processed_analysis.plugin.key': 'value'}"]
    FWKeys["firmware_search_dict<br/>(vendor, device_class, etc.)"]
    FOKeys["file_search_dict<br/>(file_name, size, sha256, etc.)"]
    
    JoinAnalysis["JOIN AnalysisEntry<br/>ON uid = FileObjectEntry.uid"]
    JoinFW["JOIN FirmwareEntry<br/>ON uid = FileObjectEntry.uid"]
    
    ParsePlugin["Extract plugin name<br/>and subkey from path"]
    
    CheckMetadata{"Is subkey<br/>metadata field?"}
    
    MetadataFilter["Filter on AnalysisEntry.summary<br/>or AnalysisEntry.tags"]
    JSONFilter["Filter on AnalysisEntry.result<br/>(JSONB navigation)"]
    
    GenerateFWFilter["_dict_key_to_filter()<br/>FirmwareEntry columns"]
    GenerateFOFilter["_dict_key_to_filter()<br/>FileObjectEntry columns"]
    
    CombineFilters["Combine all filters"]
    
    CheckOR{"OR query?"}
    
    ORLogic["query.filter(or_(*filters))"]
    ANDLogic["query.filter(*filters)"]
    
    AddDistinct["query.distinct()"]
    
    FinalQuery["SQLAlchemy Select object"]
    
    QueryDict --> SplitKeys
    
    SplitKeys --> AnalysisKeys
    SplitKeys --> FWKeys
    SplitKeys --> FOKeys
    
    AnalysisKeys --> JoinAnalysis
    JoinAnalysis --> ParsePlugin
    ParsePlugin --> CheckMetadata
    CheckMetadata -->|Yes| MetadataFilter
    CheckMetadata -->|No| JSONFilter
    
    FWKeys --> JoinFW
    JoinFW --> GenerateFWFilter
    
    FOKeys --> GenerateFOFilter
    
    MetadataFilter --> CombineFilters
    JSONFilter --> CombineFilters
    GenerateFWFilter --> CombineFilters
    GenerateFOFilter --> CombineFilters
    
    CombineFilters --> CheckOR
    
    CheckOR -->|Yes| ORLogic
    CheckOR -->|No| ANDLogic
    
    ORLogic --> AddDistinct
    ANDLogic --> AddDistinct
    
    AddDistinct --> FinalQuery
```

**Query Translation Architecture**: The system categorizes query keys by their target table (Firmware, FileObject, or Analysis), performs appropriate JOINs, and generates filters for each category. Analysis queries navigate JSONB structures using PostgreSQL's JSON operators. All queries are de-duplicated with `DISTINCT`.

Sources: [src/storage/query_conversion.py:54-106]()

### Key Splitting Logic

```python
# Identify analysis queries
analysis_search_dict = {
    key: value 
    for key, value in query_dict.items() 
    if key.startswith('processed_analysis')
}

# Extract firmware attributes
firmware_search_dict = get_search_keys_from_dict(
    query_dict, 
    FirmwareEntry, 
    blacklist=['uid']
)

# Extract file object attributes  
file_search_dict = get_search_keys_from_dict(
    query_dict, 
    FileObjectEntry
)
```

Sources: [src/storage/query_conversion.py:74-101]()

---

## Analysis Result Queries

### JSONB Navigation

Analysis results are stored in `AnalysisEntry.result` as JSONB. Nested keys are accessed using PostgreSQL's `->` operator:

```python
# Query structure: processed_analysis.{plugin}.{key1}.{key2}...
'processed_analysis.file_type.mime': 'text/plain'
'processed_analysis.crypto_material.results.certificates.count': 5
```

The system extracts the plugin name and navigates the remaining path:

```python
def _add_json_filter(key, value, subkey):
    column = AnalysisEntry.result
    for nested_key in subkey.split('.'):
        column = column[nested_key]
    return _dict_key_to_filter(column, key, value)
```

Sources: [src/storage/query_conversion.py:169-189](), [src/test/integration/storage/test_db_interface_frontend.py:214-229]()

### Summary Array Queries

Analysis summaries are stored as arrays and support special operations:

```python
# Single value - checks if array contains value
{'processed_analysis.plugin.summary': 'foo'}

# Regex on array elements (converted to string)
{'processed_analysis.plugin.summary': {'$regex': 'pattern'}}

# Array containment
{'processed_analysis.plugin.summary': ['foo']}
```

Sources: [src/storage/query_conversion.py:150-163](), [src/test/integration/storage/test_db_interface_frontend.py:321-333]()

### Tag Array Queries

Firmware tags are stored as arrays and support containment/overlap operations:

```python
# Single tag (array contains)
{'firmware_tags': 'OpenSSL'}

# Multiple tags (any match)
{'firmware_tags': {'$contains': ['tag1']}}

# Overlap (any of these tags)
{'firmware_tags': {'$overlap': ['tag1', 'tag2']}}
```

Sources: [src/storage/query_conversion.py:92-94](), [src/test/integration/storage/test_db_interface_frontend.py:335-345]()

---

## Parent Firmware Queries

### Recursive Firmware Discovery

The `only_fo_parent_firmware` parameter enables finding firmware that contains files matching a query:

```mermaid
graph TB
    SearchDict["File Object Query<br/>{'file_name': 'busybox'}"]
    
    Alias["Create aliased table<br/>root_fo = aliased(FileObjectEntry)"]
    
    BaseQuery["SELECT root_fo.uid<br/>FROM root_fo, FileObjectEntry"]
    
    FilterRelation["WHERE FileObjectEntry.root_firmware<br/>ANY(uid=root_fo.uid)<br/>OR FileObjectEntry.uid = root_fo.uid"]
    
    ApplySearch["Apply search filters<br/>to FileObjectEntry"]
    
    SubQuery["Subquery returns<br/>matching FW UIDs"]
    
    CheckInverted{"inverted<br/>= True?"}
    
    InvertedFilter["FirmwareEntry.uid<br/>NOT IN subquery"]
    NormalFilter["FirmwareEntry.uid<br/>IN subquery"]
    
    FinalQuery["SELECT FirmwareEntry<br/>ORDER BY vendor, device_name"]
    
    SearchDict --> Alias
    Alias --> BaseQuery
    BaseQuery --> FilterRelation
    FilterRelation --> ApplySearch
    ApplySearch --> SubQuery
    
    SubQuery --> CheckInverted
    CheckInverted -->|Yes| InvertedFilter
    CheckInverted -->|No| NormalFilter
    
    InvertedFilter --> FinalQuery
    NormalFilter --> FinalQuery
```

**Parent Firmware Query Logic**: An aliased table represents root firmware objects. The query joins this with file objects via the `root_firmware` relationship, applies file-level filters, and returns the parent firmware UIDs. The inverted flag finds firmware NOT containing matching files.

Sources: [src/storage/query_conversion.py:35-52]()

### Example Query Flow

```python
# Find firmware containing files with 'openssl' in the name
frontend_db.generic_search(
    {'file_name': {'$like': 'openssl'}},
    only_fo_parent_firmware=True
)
# Returns: ['fw_uid_1', 'fw_uid_2', ...]

# Find firmware NOT containing 'busybox'
frontend_db.generic_search(
    {'file_name': 'busybox'},
    only_fo_parent_firmware=True,
    inverted=True
)
# Returns: firmware UIDs that don't contain busybox
```

Sources: [src/test/integration/storage/test_db_interface_frontend.py:191-212](), [src/test/integration/storage/test_db_interface_frontend.py:360-371]()

---

## Search Cache System

### YARA Rule Caching

Binary search results are cached to avoid re-running expensive YARA scans:

```mermaid
graph TB
    subgraph "Cache Storage"
        CacheTable["SearchCacheEntry<br/>uid: str (primary key)<br/>query: str<br/>yara_rule: str<br/>match_data: JSONB"]
    end
    
    subgraph "Cache Operations"
        AddCache["add_to_search_query_cache()<br/>FrontEndEditingDbInterface"]
        GetCache["get_query_from_cache(query_id)<br/>FrontEndDbInterface"]
        SearchCache["search_query_cache(offset, limit)<br/>List cached queries"]
        GetCount["get_total_cached_query_count()<br/>Count cache entries"]
    end
    
    subgraph "Cache Structure"
        CachedQuery["CachedQuery NamedTuple<br/>query: str<br/>yara_rule: str<br/>match_data: dict | None"]
    end
    
    AddCache -->|INSERT/UPDATE| CacheTable
    GetCache -->|SELECT by uid| CacheTable
    SearchCache -->|SELECT with pagination| CacheTable
    GetCount -->|COUNT(*)| CacheTable
    
    GetCache --> CachedQuery
```

**Search Cache Architecture**: YARA binary search results are stored in `SearchCacheEntry` with the rule text and match details. The `match_data` field stores UID-to-matches mapping as JSONB. Cache queries support pagination for browsing saved searches.

Sources: [src/storage/db_interface_frontend.py:379-401](), [src/storage/schema.py]()

### Cache Interface

```python
# Retrieve cached query
cached = frontend_db.get_query_from_cache('cache_uid')
if cached:
    query_string = cached.query
    yara_rule = cached.yara_rule
    match_data = cached.match_data  # {uid: {rule: [match_dicts]}}

# List all cached queries
queries = frontend_db.search_query_cache(offset=0, limit=10)
# Returns: [(uid, yara_rule, [rule_names]), ...]

# Get total count
count = frontend_db.get_total_cached_query_count()
```

Sources: [src/storage/db_interface_frontend.py:379-401](), [src/test/integration/storage/test_db_interface_frontend.py:582-613]()

### YARA Rule Parsing

Cache entries extract rule names from YARA source using regex:

```python
RULE_REGEX = re.compile(r'rule\s+([a-zA-Z_]\w*)')

# In search_query_cache():
for entry in session.execute(query).scalars():
    rule_names = RULE_REGEX.findall(entry.yara_rule)
    yield (entry.uid, entry.yara_rule, rule_names)
```

Sources: [src/storage/db_interface_frontend.py:29-29](), [src/storage/db_interface_frontend.py:395-401]()

---

## Special Query Methods

### HID (Human Readable Identifier) Generation

```mermaid
graph TB
    GetHID["get_hid(uid, root_uid=None)"]
    
    CheckFW{"Is Firmware?"}
    
    FWFormat["Format:<br/>vendor device_name - part version (class)"]
    
    GetVFP["get_vfps(uid, root_uid)"]
    
    ExtractPath["Extract first VFP path"]
    
    Fallback["Fallback: file_name"]
    
    ReturnHID["Return HID string"]
    
    GetHID --> CheckFW
    
    CheckFW -->|Yes| FWFormat
    CheckFW -->|No| GetVFP
    
    GetVFP --> ExtractPath
    ExtractPath --> Fallback
    
    FWFormat --> ReturnHID
    Fallback --> ReturnHID
```

**HID Generation Flow**: Firmware HIDs combine vendor, device, and version metadata. File object HIDs use the virtual file path within a specified root firmware, falling back to the filename if no path exists.

Sources: [src/storage/db_interface_frontend.py:53-75]()

### Batch HID Retrieval

```python
def get_hid_dict(uid_set: set[str], root_uid: str) -> dict[str, str]:
    # Get firmware HIDs from metadata
    hid_dict = {fw.uid: _get_hid_firmware(fw) for fw in firmware_entries}
    
    # Get file object HIDs from VFPs
    vfp_data = get_vfps_for_uid_list(non_fw_uids, root_uid=root_uid)
    for uid, vfp_dict in vfp_data.items():
        hid_dict[uid] = get_some_vfp(vfp_dict)  # First available path
    
    return hid_dict
```

Sources: [src/storage/db_interface_frontend.py:110-117]()

### File Tree Data Retrieval

The `get_file_tree_data()` method efficiently fetches data for file tree rendering:

```python
def get_file_tree_data(uid_list: list[str], parent_uid: str | None) -> list[FileTreeData]:
    # Separate queries for performance
    included_files = _get_included_files_for_uid_list(session, uid_list)
    type_analyses = _get_mime_types_for_uid_list(session, uid_list)
    vfp_data = get_vfps_for_uid_list(uid_list)
    mode_data = _get_mode_dict(parent_uid)  # File permissions
    
    # Combine into FileTreeData objects
    return [FileTreeData(uid, file_name, size, vfp_data, mime, files, mode_data) 
            for uid, file_name, size in query]
```

This avoids N+1 queries by fetching all data in bulk, then assembling it into structured objects.

Sources: [src/storage/db_interface_frontend.py:275-300]()

### Dependency Graph Data

```python
def get_data_for_dependency_graph(uid: str) -> list[DepGraphData]:
    # Get all included files
    fo = get_object(uid)
    
    # Query ELF analysis for library dependencies
    libraries_by_uid = _get_elf_analysis_libraries(session, fo.files_included)
    
    # Get VFPs for path display
    vfp_dict = get_vfps_in_parent(uid)
    
    # Join with file_type analysis for MIME types
    return [DepGraphData(uid, file_name, vfp, mime, full_type, libraries)
            for uid, file_name, mime, full_type in query]
```

Sources: [src/storage/db_interface_frontend.py:405-427]()

---

## REST API Query Support

### Firmware Query Endpoint

```python
def rest_get_firmware_uids(
    offset: int, 
    limit: int, 
    query: dict | None = None, 
    recursive: bool = False, 
    inverted: bool = False
) -> list[str]:
    if recursive:
        # Search file objects, return parent firmware
        return generic_search(query, skip=offset, limit=limit, 
                            only_fo_parent_firmware=True, inverted=inverted)
    else:
        # Direct firmware query
        db_query = build_query_from_dict(query, query=select(FirmwareEntry.uid), fw_only=True)
        db_query = db_query.order_by(FirmwareEntry.uid.asc())
        return list(session.execute(db_query).scalars())
```

Sources: [src/storage/db_interface_frontend.py:323-334]()

### File Object Query Endpoint

```python
def rest_get_file_object_uids(
    offset: int | None, 
    limit: int | None, 
    query: dict | None = None
) -> list[str]:
    if query:
        return generic_search(query, skip=offset, limit=limit)
    # No query: return all file objects
    db_query = select(FileObjectEntry.uid)
    db_query = _apply_offset_and_limit(db_query, offset, limit)
    return list(session.execute(db_query).scalars())
```

Sources: [src/storage/db_interface_frontend.py:336-342]()

### Query Examples

| Query | Description | Result |
|-------|-------------|--------|
| `rest_get_firmware_uids(0, 10)` | First 10 firmware | UIDs ordered by UID |
| `rest_get_firmware_uids(0, 10, {'vendor': 'Linksys'})` | Linksys firmware | Filtered UIDs |
| `rest_get_firmware_uids(0, 10, {'file_name': 'busybox'}, recursive=True)` | Firmware containing busybox | Parent firmware UIDs |
| `rest_get_file_object_uids(0, 10, {'size': {'$lt': 1024}})` | Small files | File object UIDs |

Sources: [src/test/integration/storage/test_db_interface_frontend.py:498-548]()

---

## Query Optimization Patterns

### Aggregation Queries

Efficient aggregation using PostgreSQL functions:

```python
# Count included files (array aggregation)
select(
    FileObjectEntry.uid,
    func.array_agg(included_files_table.c.child_uid)
).join(included_files_table).group_by(FileObjectEntry)

# Extract MIME types from JSONB
select(
    AnalysisEntry.uid,
    AnalysisEntry.result['mime']
).filter(AnalysisEntry.plugin == 'file_type')
```

Sources: [src/storage/db_interface_frontend.py:302-319]()

### Bulk VFP Retrieval

```python
def get_vfps_for_uid_list(
    uid_list: list[str], 
    root_uid: str | None = None
) -> dict[str, dict[str, list[str]]]:
    query = select(VirtualFilePath).filter(VirtualFilePath.file_uid.in_(uid_list))
    
    if root_uid:
        # Filter by root firmware using join
        query = query.outerjoin(fw_files_table)
        query = query.filter(
            or_(
                fw_files_table.c.root_uid == root_uid,
                VirtualFilePath.parent_uid == root_uid
            )
        )
    
    # Build nested dict: {file_uid: {parent_uid: [paths]}}
    result = {}
    for vfp in session.execute(query).scalars():
        result.setdefault(vfp.file_uid, {}).setdefault(vfp.parent_uid, []).append(vfp.file_path)
    return result
```

This single query fetches all VFPs for multiple files, avoiding N database round-trips.

Sources: [src/storage/db_interface_common.py:177-200]()

### Finding Missing Analyses

Detect files missing expected analyses:

```python
def find_missing_analyses() -> dict[str, set[str]]:
    # Get plugins run on firmware
    fw_query = select(AnalysisEntry.uid, func.array_agg(AnalysisEntry.plugin))
                .join(FileObjectEntry)
                .filter(FileObjectEntry.is_firmware.is_(True))
                .group_by(AnalysisEntry.uid)
    
    for fw_uid, fw_plugin_list in fw_query:
        # Get plugins run on included files
        fo_query = select(AnalysisEntry.uid, func.array_agg(AnalysisEntry.plugin))
                    .join(FileObjectEntry)
                    .filter(FileObjectEntry.root_firmware.any(uid=fw_uid))
                    .group_by(AnalysisEntry.uid)
        
        for fo_uid, fo_plugin_list in fo_query:
            missing_plugins = set(fw_plugin_list) - set(fo_plugin_list)
            if missing_plugins:
                result[fw_uid].add(fo_uid)
    
    return result
```

Sources: [src/storage/db_interface_frontend.py:346-357]()

---

## Error Handling

### Query Conversion Exceptions

```python
class QueryConversionException(Exception):
    def get_message(self):
        if self.args:
            return self.args[0]
        return ''
```

Raised when unsupported operators are used:

```python
# Unsupported operator
{'file_name': {'$unknown_operator': 'value'}}
# Raises: QueryConversionException('Search options currently unsupported: ...')

# Invalid combination
{'processed_analysis.plugin.summary': {'$invalid': 'bar'}}
# Raises: QueryConversionException(...)
```

Sources: [src/storage/query_conversion.py:18-23](), [src/test/integration/storage/test_db_interface_frontend.py:173-176]()

---

## Summary

The Query System provides a powerful MongoDB-style interface over PostgreSQL, supporting:

- **Flexible Operators**: Regex, substring matching, comparisons, array operations
- **Nested Queries**: JSONB navigation for analysis results  
- **Hierarchical Queries**: Find parent firmware containing matching files
- **Performance Optimization**: Bulk retrieval, efficient JOINs, aggregation
- **Caching**: YARA binary search result storage
- **REST Integration**: Pagination and filtering for API endpoints

The system translates high-level query dictionaries into optimized SQL through `build_query_from_dict()`, supporting complex searches across firmware metadata, file attributes, and analysis results stored as JSONB.

Sources: [src/storage/query_conversion.py](), [src/storage/db_interface_frontend.py]()

---

# Page: Virtual File Paths

# Virtual File Paths

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helperFunctions/tag.py](src/helperFunctions/tag.py)
- [src/storage/db_interface_common.py](src/storage/db_interface_common.py)
- [src/storage/db_interface_frontend.py](src/storage/db_interface_frontend.py)
- [src/storage/query_conversion.py](src/storage/query_conversion.py)
- [src/test/integration/common.py](src/test/integration/common.py)
- [src/test/integration/scheduler/test_cycle_with_tags.py](src/test/integration/scheduler/test_cycle_with_tags.py)
- [src/test/integration/scheduler/test_regression_virtual_file_path.py](src/test/integration/scheduler/test_regression_virtual_file_path.py)
- [src/test/integration/scheduler/test_unpack_analyse_and_compare.py](src/test/integration/scheduler/test_unpack_analyse_and_compare.py)
- [src/test/integration/scheduler/test_unpack_and_analyse.py](src/test/integration/scheduler/test_unpack_and_analyse.py)
- [src/test/integration/scheduler/test_unpack_only.py](src/test/integration/scheduler/test_unpack_only.py)
- [src/test/integration/statistic/test_update.py](src/test/integration/statistic/test_update.py)
- [src/test/integration/statistic/test_work_load.py](src/test/integration/statistic/test_work_load.py)
- [src/test/integration/storage/helper.py](src/test/integration/storage/helper.py)
- [src/test/integration/storage/test_db_interface_common.py](src/test/integration/storage/test_db_interface_common.py)
- [src/test/integration/storage/test_db_interface_frontend.py](src/test/integration/storage/test_db_interface_frontend.py)
- [src/test/integration/storage/test_db_interface_stats.py](src/test/integration/storage/test_db_interface_stats.py)
- [src/test/integration/web_interface/rest/base.py](src/test/integration/web_interface/rest/base.py)
- [src/test/unit/helperFunctions/test_tag.py](src/test/unit/helperFunctions/test_tag.py)

</details>



## Purpose and Scope

Virtual File Paths (VFPs) track the location of extracted files within firmware images and their nested containers. When FACT unpacks a firmware file, it extracts a hierarchy of contained files (archives, filesystems, etc.). A single file may appear at multiple paths within the same firmware or across different firmware images (e.g., a shared library appearing in multiple locations). VFPs maintain this relationship between files and their locations within parent containers.

This document covers VFP data structures, storage, retrieval operations, file tree generation, and handling of special cases like duplicate files and symbolic links. For information about the unpacking process that creates VFPs, see [Unpacking System](#5.2). For file storage management, see [File Storage](#6.5).

---

## Data Structure and Storage

### In-Memory Representation

VFPs are stored as a nested dictionary structure in `FileObject` instances:

```python
virtual_file_path = {
    'parent_uid_1': ['/path/in/parent1', '/alternate/path/in/parent1'],
    'parent_uid_2': ['/path/in/parent2'],
}
```

The structure maps parent UIDs to lists of path strings, allowing a single file to have:
- Multiple parent containers (different firmware images or nested archives)
- Multiple paths within the same parent (hard links, duplicate extractions)

Sources: [src/test/integration/storage/test_db_interface_frontend.py:51-54]()

### Database Schema

```mermaid
erDiagram
    FileObjectEntry ||--o{ VirtualFilePath : "has paths in"
    VirtualFilePath {
        string file_uid FK
        string parent_uid FK
        string file_path
    }
    VirtualFilePath }o--|| FileObjectEntry : "parent container"
    FirmwareEntry ||--o{ FileObjectEntry : "contains"
```

**VirtualFilePath Table Structure**

The `VirtualFilePath` schema maintains the many-to-many relationship between files and their locations:

| Column | Type | Description |
|--------|------|-------------|
| `file_uid` | String (FK) | UID of the file being located |
| `parent_uid` | String (FK) | UID of the container holding this file |
| `file_path` | String | Absolute path within the parent container |

A file can have multiple `VirtualFilePath` entries for different parents or multiple paths in the same parent.

Sources: [src/storage/db_interface_frontend.py:21](), [src/storage/db_interface_common.py:20]()

---

## Core Retrieval Operations

### get_vfps: Single File VFPs

The primary method for retrieving VFPs returns all paths for a given file:

```python
def get_vfps(
    uid: str, 
    parent_uid: str | None = None, 
    root_uid: str | None = None
) -> dict[str, list[str]]
```

**Parameters:**
- `uid`: File UID to retrieve paths for
- `parent_uid`: Optional filter to return only paths in specific parent
- `root_uid`: Optional filter to return only paths within a specific firmware tree

**Query Logic:**
1. Selects from `VirtualFilePath` table where `file_uid` matches
2. If `parent_uid` specified, filters to that parent only
3. If `root_uid` specified, joins with `fw_files_table` to ensure parent is in the firmware tree
4. Aggregates paths by parent UID into nested dictionary

Sources: [src/storage/db_interface_common.py:157-175]()

### get_vfps_for_uid_list: Batch Retrieval

```python
def get_vfps_for_uid_list(
    uid_list: list[str] | set[str], 
    root_uid: str | None = None
) -> dict[str, dict[str, list[str]]]
```

Retrieves VFPs for multiple files in a single query for efficiency. Returns a nested dictionary:
```python
{
    'file_uid_1': {'parent_uid_a': ['/path1', '/path2'], 'parent_uid_b': ['/path3']},
    'file_uid_2': {'parent_uid_a': ['/path4']},
}
```

**Optimization:** When `root_uid` is provided, performs an outer join with `fw_files_table` to filter paths, ensuring only paths within the specified firmware tree are returned.

Sources: [src/storage/db_interface_common.py:177-200]()

### get_vfps_in_parent: Reverse Lookup

```python
def get_vfps_in_parent(parent_uid: str) -> dict[str, list[str]]
```

Retrieves all files contained in a specific parent, mapping child UIDs to their paths:
```python
{
    'child_uid_1': ['/bin/busybox', '/usr/bin/busybox'],
    'child_uid_2': ['/etc/config'],
}
```

Sources: [src/storage/db_interface_common.py:202-211]()

---

## File Tree Path Resolution

### Recursive Path Generation

The system generates complete paths from firmware root to any nested file using recursive SQL queries:

```mermaid
graph TD
    FW["Firmware Root<br/>(fw_uid)"]
    Container1["Container<br/>(container_uid)"]
    Archive["Nested Archive<br/>(archive_uid)"]
    File["Target File<br/>(file_uid)"]
    
    FW -->|"VFP: /filesystem.img"| Container1
    Container1 -->|"VFP: /archive.tar"| Archive
    Archive -->|"VFP: /config/file.txt"| File
    
    Result["Result:<br/>[[fw_uid, container_uid,<br/>archive_uid, file_uid]]"]
    
    File -.-> Result
```

**File Tree Path Structure**

`get_file_tree_path_for_uid_list()` generates all paths from root firmware to target files:

```python
def get_file_tree_path_for_uid_list(
    uid_list: list[str], 
    root_uid: str | None = None
) -> dict[str, list[list[str]]]
```

**Returns:**
```python
{
    "uid_1": [
        ["root_uid", "parent_uid", "uid_1"],  # Path through parent A
        ["root_uid", "other_parent", "uid_1"],  # Alternate path through parent B
    ]
}
```

**Implementation Details:**

1. **Recursive CTE Query**: Uses PostgreSQL Common Table Expression (recursive) to traverse parent-child relationships through `included_files_table`
2. **Path Assembly**: `_convert_tuples_to_path()` converts parent-child pairs into complete path lists
3. **Root Filtering**: `_remove_paths_lacking_root_uid()` filters paths to specific firmware when `root_uid` is provided
4. **Fallback**: For root firmware objects with no parents, returns `[[uid]]` as the path

Sources: [src/storage/db_interface_common.py:216-282]()

### Example: Multi-Path File

```mermaid
graph TD
    FW1["Firmware 1<br/>fw1_uid"]
    FW2["Firmware 2<br/>fw2_uid"]
    Parent["Parent Container<br/>parent_uid"]
    File["Shared Library<br/>lib_uid"]
    
    FW1 -->|"/opt/app.tar"| Parent
    FW2 -->|"/lib/libfoo.so"| File
    Parent -->|"/usr/lib/libfoo.so"| File
    
    Result["Paths:<br/>[[fw1_uid, parent_uid, lib_uid],<br/>[fw2_uid, lib_uid]]"]
    File -.-> Result
```

Sources: [src/test/integration/storage/test_db_interface_common.py:349-365]()

---

## Human-Readable Identifier (HID) Generation

### HID Concept

UIDs (SHA256 hashes) are not human-friendly. HIDs convert UIDs to readable strings using VFPs:

- **Firmware HID**: `{vendor} {device_name} - {device_part} {version} ({device_class})`
- **File Object HID**: First available virtual file path

### HID Generation Methods

```mermaid
graph LR
    UID["File UID"]
    Check{Is Firmware?}
    FwHID["Generate from<br/>FirmwareEntry metadata"]
    GetVFP["get_vfps()"]
    SelectPath["get_some_vfp()<br/>Select first path"]
    Fallback["Fallback to<br/>file_name"]
    
    UID --> Check
    Check -->|Yes| FwHID
    Check -->|No| GetVFP
    GetVFP -->|VFPs found| SelectPath
    GetVFP -->|No VFPs| Fallback
```

**get_hid Method:**

```python
def get_hid(uid: str, root_uid: str | None = None) -> str
```

**Logic:**
1. Retrieve `FileObjectEntry` from database
2. If `is_firmware` flag set, generate firmware HID from metadata
3. Otherwise, call `_get_hid_fo()` which:
   - Retrieves VFPs using `get_vfps(uid, root_uid=root_uid)`
   - Returns first available path from any parent
   - Falls back to `file_name` if no VFPs exist

**Batch HID Generation:**

`get_hid_dict()` efficiently generates HIDs for multiple UIDs by batching database queries and VFP lookups.

Sources: [src/storage/db_interface_frontend.py:53-75](), [src/storage/db_interface_frontend.py:110-117]()

### HID in Nice Lists

The "nice list" display replaces UIDs with HIDs for better readability:

```python
def get_data_for_nice_list(
    uid_list: list[str], 
    root_uid: str | None
) -> list[dict]
```

Returns enriched file data with VFPs converted to HIDs:
```python
[
    {
        'uid': 'abc123...',
        'file_name': 'config.txt',
        'size': 1024,
        'mime-type': 'text/plain',
        'current_virtual_path': ['Vendor Router - 1.0 (Router) | /etc/config.txt']
    }
]
```

The `_replace_uids_in_nice_list()` method:
1. Extracts all UIDs from VFP lists
2. Batch retrieves HIDs using `get_hid_dict()`
3. Replaces UIDs with HIDs in place
4. Joins path components with ` | ` separator

Sources: [src/storage/db_interface_frontend.py:78-108]()

---

## File Tree Visualization

### VirtualPathFileTree Class

The file tree component uses VFPs to build hierarchical displays:

```mermaid
graph TD
    Request["generate_file_tree_level()<br/>request for UID"]
    GetData["get_file_tree_data()<br/>fetch file metadata + VFPs"]
    CreateTree["VirtualPathFileTree<br/>constructor"]
    Parse["Parse VFP paths<br/>into tree structure"]
    Nodes["get_file_tree_nodes()<br/>yield FileTreeNode objects"]
    
    Request --> GetData
    GetData --> CreateTree
    CreateTree --> Parse
    Parse --> Nodes
    
    FileTreeData["FileTreeData:<br/>- uid<br/>- file_name<br/>- size<br/>- virtual_file_path<br/>- mime<br/>- included_files"]
    
    GetData -.->|returns| FileTreeData
```

**File Tree Data Retrieval:**

`get_file_tree_data()` performs optimized queries to gather all data needed for tree rendering:

1. **Included Files Query**: Uses `array_agg()` to get all child UIDs per parent in one query
2. **Analysis Query**: Retrieves `file_type` analysis for MIME types separately
3. **VFP Query**: Calls `get_vfps_for_uid_list()` for all files
4. **Mode Data**: If parent has `file_system_metadata` analysis, retrieves file permissions

Returns `FileTreeData` objects containing all information needed for tree construction.

Sources: [src/storage/db_interface_frontend.py:275-299](), [src/web_interface/file_tree/file_tree.py]() (referenced)

### Tree Node Generation

```python
def generate_file_tree_level(
    uid: str,
    root_uid: str,
    parent_uid: str | None = None,
    whitelist: list[str] | None = None,
    data: FileTreeData | None = None,
)
```

Yields `FileTreeNode` objects representing the tree structure:
- Creates virtual directory nodes for path components
- Handles files appearing at multiple paths within same container
- Filters by `whitelist` if provided (for selective tree display)

Sources: [src/storage/db_interface_frontend.py:260-273]()

---

## Special Cases and Edge Conditions

### Multiple Root Firmware

A file can be included in multiple firmware images:

```mermaid
graph TD
    FW1["Firmware A<br/>fw1_uid"]
    FW2["Firmware B<br/>fw2_uid"]
    Parent["Shared Container<br/>parent_uid"]
    File["Common File<br/>file_uid"]
    
    FW1 -->|"/system.img"| Parent
    FW2 -->|"/library.so"| File
    Parent -->|"/usr/lib/library.so"| File
    
    VFPs["VFPs for file_uid:<br/>{<br/>  parent_uid: ['/usr/lib/library.so'],<br/>  fw2_uid: ['/library.so']<br/>}"]
    
    File -.-> VFPs
```

**Handling:**
- `get_vfps()` with `root_uid` parameter filters to specific firmware tree
- File tree path resolution uses `root_uid` to show only relevant paths
- Frontend displays separate entries for each firmware context

Sources: [src/test/integration/storage/test_db_interface_common.py:323-334]()

### Duplicate Files During Unpacking

When the same file appears multiple times during extraction, unpacking is skipped but VFPs are still recorded:

**Test Case:** `test_unpacking_skip` demonstrates:
1. Archive contains `inner.zip` at two locations: `/folder/inner.zip` and `/inner.zip`
2. Second extraction detects duplicate (by UID)
3. Unpacking scheduler skips re-extraction
4. Both VFPs are recorded:
   ```python
   {
       'parent1_uid': ['/folder/inner.zip'],
       'parent2_uid': ['/inner.zip']
   }
   ```

Sources: [src/test/integration/scheduler/test_regression_virtual_file_path.py:56-74]()

### Symbolic Link Resolution

The `find_link_target()` method resolves symbolic links using VFPs:

```python
def find_link_target(
    virtual_file_path: dict[str, list[str]], 
    root_uid: str, 
    target_path: str
) -> str | None
```

**Resolution Algorithm:**

1. **Absolute Links** (`target_path` starts with `/`):
   - Search directly for `target_path` in firmware tree

2. **Relative Links** (no leading `/`):
   - For each VFP of the symlink, compute candidate paths:
     ```python
     candidate_paths = {
         os.path.normpath(Path(path).parent / target_path)
         for path in all_vfps
     }
     ```
   - Example: `/usr/sbin/link` → `../bin/busybox` becomes `/usr/bin/busybox`

3. **Database Query**:
   - Searches `VirtualFilePath` table for any file matching candidate paths
   - Filters to files within the same firmware tree (`root_uid`)
   - Returns UID of first matching file

**Special Case - Parent is Root:**

When the symlink's parent is also the root firmware, the query includes:
```python
VirtualFilePath.parent_uid == root_uid
```
to handle the case where parent UID doesn't appear in `fw_files_table`.

Sources: [src/storage/db_interface_frontend.py:463-491](), [src/test/integration/storage/test_db_interface_frontend.py:640-660]()

---

## Path Structure and Normalization

### Path Format Rules

VFPs use absolute POSIX paths within containers:
- Always start with `/`
- Use forward slashes (`/`) as separators
- Are normalized to resolve `.` and `..` components

### Path Normalization Example

```python
# Input paths from filesystem extraction
raw_paths = [
    '/sbin/../bin/busybox',
    '/usr/local/./lib/libfoo.so'
]

# Normalized VFPs stored in database
normalized_paths = [
    '/bin/busybox',
    '/usr/local/lib/libfoo.so'
]
```

The `os.path.normpath()` function is used during link resolution to ensure consistent path comparison.

Sources: [src/storage/db_interface_frontend.py:471]()

---

## Performance Considerations

### Query Optimization Techniques

1. **Batch Retrieval**: `get_vfps_for_uid_list()` retrieves VFPs for multiple files in one query rather than individual lookups

2. **Separate Queries**: `get_file_tree_data()` uses separate queries for different data types (included files, analyses, VFPs) because:
   - Joining all tables creates large result sets with duplicated data
   - Separate queries with aggregation (`array_agg()`) are faster
   - Allows handling missing analyses gracefully

3. **Recursive CTEs**: PostgreSQL's recursive Common Table Expressions efficiently traverse parent-child relationships without application-level recursion

4. **Index Usage**: VFP queries filter on `file_uid` and `parent_uid`, which should be indexed for performance

Sources: [src/storage/db_interface_frontend.py:275-319]()

### Memory Efficiency

VFPs are loaded on-demand rather than eagerly:
- `get_file_object()` retrieves VFPs only when constructing `FileObject` instances
- File tree generation loads VFPs in batches for visible tree levels
- Summary operations don't require VFP data

---

## Integration Points

### With Unpacking System

The unpacking scheduler creates VFP entries:
1. File is extracted from container
2. Extraction path is recorded relative to container root
3. `VirtualFilePath` entry created linking `(file_uid, parent_uid, file_path)`
4. For duplicate files, additional VFP entries are created without re-unpacking

See [Unpacking System](#5.2) for details on VFP creation during extraction.

### With Frontend Display

Multiple frontend components consume VFPs:

| Component | VFP Usage |
|-----------|-----------|
| Analysis View | HIDs for breadcrumb navigation |
| File Tree | `VirtualPathFileTree` for hierarchical display |
| Search Results | Nice lists with path information |
| Comparison View | Path alignment for file matching |
| Dependency Graph | Path context for library references |

Sources: [src/storage/db_interface_frontend.py:52-117]()

### With Analysis Plugins

Analysis results may reference VFPs:
- `file_system_metadata` plugin stores paths with permissions
- `elf_analysis` uses paths to identify library locations
- Symbolic link analysis requires VFP-based resolution

---

## Error Handling and Fallbacks

### Missing VFPs

**Scenario**: File exists but has no VFP entries (orphaned file)

**Handling**:
- `get_hid()` falls back to `file_name`
- File tree generation shows file with "orphan fallback" comment
- Nice list display uses `[[file_name]]` as path

Sources: [src/storage/db_interface_frontend.py:91-93]()

### Not Yet Analyzed Files

When generating file trees for files without analysis results:
```python
try:
    yield from VirtualPathFileTree(...).get_file_tree_nodes()
except (KeyError, TypeError):
    yield FileTreeNode(uid, root_uid, not_analyzed=True, 
                      name=f'{uid} (not analyzed yet)')
```

Sources: [src/storage/db_interface_frontend.py:270-273]()

### Empty Root UID

When `get_root_uid()` finds no firmware containing a file:
- Returns empty string `''` instead of `None`
- Calling code must handle empty string appropriately

Sources: [src/storage/db_interface_frontend.py:442-450]()

---

# Page: File Storage

# File Storage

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
- [src/storage/db_interface_common.py](src/storage/db_interface_common.py)
- [src/storage/db_interface_frontend.py](src/storage/db_interface_frontend.py)
- [src/storage/query_conversion.py](src/storage/query_conversion.py)
- [src/test/integration/storage/helper.py](src/test/integration/storage/helper.py)
- [src/test/integration/storage/test_db_interface_common.py](src/test/integration/storage/test_db_interface_common.py)
- [src/test/integration/storage/test_db_interface_frontend.py](src/test/integration/storage/test_db_interface_frontend.py)
- [src/test/integration/storage/test_db_interface_stats.py](src/test/integration/storage/test_db_interface_stats.py)
- [src/test/unit/helperFunctions/test_program_setup.py](src/test/unit/helperFunctions/test_program_setup.py)
- [src/update_statistic.py](src/update_statistic.py)
- [src/version.py](src/version.py)
- [src/web_interface/templates/about.html](src/web_interface/templates/about.html)
- [src/web_interface/templates/base.html](src/web_interface/templates/base.html)

</details>



This document describes how FACT stores and manages binary files on the file system. It covers the file organization structure, the storage process, and interactions with the database. For information about the database structure and interfaces, see [Database Interface](#6.1).

## Overview

The FACT file storage system provides a mechanism for efficiently storing, retrieving, and managing binary files extracted from firmware. It separates the storage of binary data (on the file system) from metadata (in the database), using UIDs as the connecting reference.

```mermaid
flowchart TD
    subgraph "Storage System"
        BinaryService["Binary Service"] 
        FSOrganizer["FS Organizer"]
        FileSystem[("File System")]
    end
    
    subgraph "Database"
        DB[("PostgreSQL Database")]
        DBInterface["DB Interface"]
    end
    
    Unpacker --> BinaryService
    Unpacker --> FSOrganizer
    BinaryService --> FSOrganizer
    FSOrganizer --> FileSystem
    BinaryService --> DBInterface
    DBInterface --> DB

    WebInterface --> BinaryService
    AnalysisPlugins --> BinaryService
```

Sources: [src/storage/binary_service.py](), [src/storage/fsorganizer.py](), [src/unpacker/unpack.py]()

## File System Organization

Files in FACT are stored using a hierarchical directory structure based on their unique identifiers (UIDs). The UID is a combination of the file's SHA256 hash and its size, ensuring uniqueness even when two files have the same hash but different sizes.

### Directory Structure

FACT organizes files in a two-level directory structure:

```mermaid
flowchart TD
    DataStorage["Data Storage Root"] --> PrefixDir["Prefix Directory (first 2 chars of hash)"]
    PrefixDir --> FileStorage["File (full UID)"]
```

For example, a file with UID `36bbe50ed96841d10443bcb670d6554f0a34b761be67ec9c4a8ad2c0c44ca42c_5` would be stored at:
`DATA_STORAGE_PATH/36/36bbe50ed96841d10443bcb670d6554f0a34b761be67ec9c4a8ad2c0c44ca42c_5`

This structure helps distribute files across multiple directories to avoid performance issues with too many files in a single directory.

Sources: [src/test/unit/storage/test_fs_organizer.py:15-43]()

## Core Components

### FSOrganizer

The `FSOrganizer` class is responsible for organizing and managing files on the file system. It provides methods for:

1. Generating paths for files based on their UIDs
2. Storing files on the file system
3. Deleting files from the file system

```mermaid
classDiagram
    class FSOrganizer {
        +data_storage_path: str
        +generate_path(file_object) str
        +generate_path_from_uid(uid) str
        +store_file(file_object) None
        +delete_file(uid) None
    }
```

When storing a file, the `FSOrganizer` determines the correct path based on the file's UID, creates necessary directories, and writes the binary data to disk.

Sources: [src/test/unit/storage/test_fs_organizer.py](), [src/unpacker/unpack.py:87-106]()

### BinaryService

The `BinaryService` class provides a high-level interface for accessing binary files. It combines file system operations with database queries to retrieve both binary data and file metadata.

```mermaid
classDiagram
    class BinaryService {
        +fs_organizer: FSOrganizer
        +db_interface: BinaryServiceDbInterface
        +get_binary_and_file_name(uid) tuple
        +read_partial_binary(uid, offset, length) bytes
        +get_repacked_binary_and_file_name(uid) tuple
    }
    
    class BinaryServiceDbInterface {
        +get_file_name(uid) str
    }
    
    BinaryService --> FSOrganizer
    BinaryService --> BinaryServiceDbInterface
```

Key methods include:
- `get_binary_and_file_name`: Retrieves the complete binary data and file name for a given UID
- `read_partial_binary`: Reads a specific portion of a binary file (used for efficiently displaying large files)
- `get_repacked_binary_and_file_name`: Repacks the binary content into a tar.gz archive (useful for downloading)

Sources: [src/storage/binary_service.py:1-48](), [src/test/integration/storage/test_binary_service.py]()

## Storage Operations

### Storing Files

When a new file is added to FACT (either through upload or extraction), the system:

1. Creates a `FileObject` with a unique ID based on the file's hash and size
2. Stores the binary data on the file system using `FSOrganizer.store_file()`
3. Adds the file metadata to the database using `BackendDbInterface.add_object()`

```mermaid
sequenceDiagram
    participant U as Unpacker
    participant FO as FileObject
    participant FS as FSOrganizer
    participant DB as BackendDbInterface
    
    U->>FO: create(binary)
    U->>FS: store_file(file_object)
    FS->>FO: set file_path
    U->>DB: add_object(file_object)
    DB->>DB: insert_file_object(file_object)
```

For extracted files, the `Unpacker` class manages this process through its `generate_objects_and_store_files` method, which creates file objects for extracted files, stores them, and updates their virtual file paths.

Sources: [src/unpacker/unpack.py:87-106](), [src/storage/db_interface_backend.py:31-47]()

### Retrieving Files

Files can be retrieved using the `BinaryService`:

```mermaid
sequenceDiagram
    participant C as Client
    participant BS as BinaryService
    participant DB as BinaryServiceDbInterface
    participant FS as FSOrganizer
    
    C->>BS: get_binary_and_file_name(uid)
    BS->>DB: get_file_name(uid)
    DB-->>BS: file_name
    BS->>FS: generate_path_from_uid(uid)
    FS-->>BS: file_path
    BS->>BS: read binary from file_path
    BS-->>C: binary, file_name
```

The service provides methods for retrieving the entire file or only specific portions, which is useful for efficiently handling large files.

Sources: [src/storage/binary_service.py:23-47]()

### Deleting Files

File deletion is handled by the `AdminDbInterface`:

```mermaid
sequenceDiagram
    participant C as Client
    participant DB as AdminDbInterface
    participant IC as InterCom
    participant FS as FSOrganizer
    
    C->>DB: delete_firmware(uid)
    DB->>DB: find included files
    DB->>DB: delete database entries
    DB->>DB: identify orphaned files
    DB->>IC: delete_file(uids_to_delete)
    IC->>FS: delete_file(uid)
```

When deleting a firmware, the system:
1. Identifies all files included in the firmware
2. Deletes the database entries for these files
3. Checks if any files are still referenced by other firmware
4. Only physically deletes files that aren't referenced anymore

Sources: [src/storage/db_interface_admin.py:27-57](), [src/test/integration/storage/test_db_interface_admin.py]()

## Virtual File Paths

Virtual File Paths (VFPs) represent the original paths of files within the firmware. Since the same file can appear in multiple locations or even in multiple firmware images, FACT maintains these paths separately.

### Structure and Storage

VFPs are stored in the database in the `virtual_file_path` table, which contains:
- The parent UID (the container from which the file was extracted)
- The file UID (the file whose path is being stored)
- The file path (the path within the parent container)

```mermaid
classDiagram
    class VirtualFilePath {
        +parent_uid: str
        +file_uid: str
        +file_path: str
    }
```

A file can have multiple VFPs if it appears in multiple locations or firmware images.

Sources: [src/storage/schema.py:380-436]()

### Creation and Management

VFPs are created during the unpacking process:

```mermaid
sequenceDiagram
    participant U as Unpacker
    participant FO as FileObject
    participant BDB as BackendDbInterface
    
    U->>FO: create
    U->>FO: set virtual_file_path
    U->>BDB: add_object(file_object)
    alt New file
        BDB->>BDB: insert_file_object(file_object)
        BDB->>BDB: create_vfp_entries(file_object)
    else Existing file
        BDB->>BDB: add_vfp(parent_uid, file_uid, paths)
    end
```

If a file is extracted multiple times (from different containers or different locations in the same container), additional VFPs are added using the `add_vfp` method.

Sources: [src/storage/db_interface_backend.py:128-141](), [src/test/integration/storage/test_db_interface_backend.py:45-106]()

## Integration with Unpacking

The file storage system integrates closely with the unpacking system in FACT. During unpacking:

1. The `Unpacker` extracts files from a container
2. For each extracted file, it creates a `FileObject`
3. Files are stored via `FSOrganizer.store_file()`
4. Virtual file paths are set to represent the location in the original container
5. File objects are added to the database with their metadata and VFPs

The `UnpackingScheduler` orchestrates this process, managing the extraction of files and scheduling them for storage and further analysis.

```mermaid
flowchart TD
    UnpackingScheduler --> Unpacker
    Unpacker --> |"extract_files_from_file()"| ExtractionContainer
    Unpacker --> |"generate_objects_and_store_files()"| FSOrganizer
    Unpacker --> |"generate_objects_and_store_files()"| BackendDbInterface
    BackendDbInterface --> |"add_object()"| DB[("Database")]
    FSOrganizer --> FileSystem[("File System")]
```

Sources: [src/unpacker/unpack.py:27-58](), [src/scheduler/unpacking_scheduler.py:193-224]()

## Special Features

### Unpacking Locks

To prevent race conditions during concurrent unpacking, FACT implements an unpacking lock system. Before storing a file, the system checks if it's already being unpacked and sets a lock if not.

```mermaid
sequenceDiagram
    participant U as Unpacker
    participant UL as UnpackingLocks
    participant FS as FSOrganizer
    
    U->>UL: unpacking_lock_is_set(uid)
    alt Lock not set
        U->>UL: set_unpacking_lock(uid)
        U->>FS: store_file(file_object)
    else Lock already set
        Note over U, FS: Skip storing (already being handled)
    end
```

This ensures that each file is only unpacked and stored once, even if it appears in multiple containers being processed concurrently.

Sources: [src/test/unit/unpacker/test_unpacker.py:47-52]()

### TAR Repacking

FACT provides functionality to repack extracted files back into a TAR archive, which is useful for downloading or further analysis:

```mermaid
sequenceDiagram
    participant BS as BinaryService
    participant TR as TarRepack
    participant UB as UnpackBase
    
    BS->>TR: tar_repack(file_path)
    TR->>UB: extract_files_from_file(file_path, dir)
    TR->>TR: _repack_extracted_files(dir, archive_path)
    TR-->>BS: tar_binary
```

The `TarRepack` class extracts all files from a container and then repacks them into a new TAR archive, providing a standardized format for downloads.

Sources: [src/unpacker/tar_repack.py](), [src/test/unit/unpacker/test_tar_repack.py]()

## Database Integration

While binary data is stored on the file system, all metadata and relationships are stored in the database. The file storage system interacts with several database tables:

| Table | Purpose |
|-------|---------|
| `file_object` | Stores basic file metadata (name, size, hash) |
| `virtual_file_path` | Stores the path of files within their parent containers |
| `included_files` | Tracks parent-child relationships between files |
| `fw_files` | Links files to their root firmware |

These tables allow FACT to maintain the complex relationships between files, their containers, and the firmware they belong to, while keeping the binary data separate for efficiency.

Sources: [src/storage/schema.py:180-283](), [src/storage/schema.py:380-436]()

## Performance Considerations

The file storage system includes several optimizations for performance:

1. **Two-level directory structure**: Prevents too many files in a single directory by distributing them based on hash prefixes
2. **Database indexes**: Indexes on UIDs and foreign keys to speed up lookups
3. **Partial binary reading**: Ability to read only portions of files to efficiently handle large files
4. **Delayed VFP updates**: During unpacking, VFP updates are sometimes delayed to handle complex extraction cases

The database schema includes GIN indexes on JSON fields to enable efficient searching within analysis results.

Sources: [src/storage/migration/versions/05d8effce8b3_add_gin_index_to_analysis_result.py](), [src/storage/migration/versions/70ae1212bc03_create_indexes.py]()

## Summary

The file storage system in FACT provides a robust foundation for storing and managing firmware files and their extracted contents. By separating binary storage from metadata storage and maintaining detailed relationship information, it enables efficient analysis while preserving the original structure of firmware images.

---

# Page: Statistics and Monitoring

# Statistics and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/plugins/analysis/file_type/test/test_plugin_file_type.py](src/plugins/analysis/file_type/test/test_plugin_file_type.py)
- [src/statistic/update.py](src/statistic/update.py)
- [src/storage/db_interface_stats.py](src/storage/db_interface_stats.py)
- [src/web_interface/templates/show_statistic.html](src/web_interface/templates/show_statistic.html)

</details>



## Purpose and Scope

This document covers FACT's statistics generation and system health monitoring capabilities. Statistics provide aggregate insights into the firmware database, including firmware metadata, file types, security properties, and vulnerability information. System health monitoring tracks the operational status of FACT components, including workload metrics and resource utilization.

For information about the database schema and storage, see [Database Schema](#6.1). For details about the analysis plugins that generate the data used in statistics, see [Plugin Framework](#5.3).

## Statistics Generation System

### Overview

The statistics generation system aggregates analysis results from the database into summary statistics that provide insights across the entire firmware collection. The system is built around the `StatsUpdater` class and supports filtering by firmware metadata (vendor, device class) to generate targeted statistics.

### StatsUpdater Architecture

```mermaid
graph TB
    UpdateTrigger["Update Trigger<br/>(periodic or manual)"]
    StatsUpdater["StatsUpdater<br/>src/statistic/update.py"]
    
    subgraph "Statistic Categories"
        General["general<br/>get_general_stats()"]
        FirmwareMeta["firmware_meta<br/>get_firmware_meta_stats()"]
        FileType["file_type<br/>get_file_type_stats()"]
        Crypto["crypto_material<br/>get_crypto_material_stats()"]
        Unpacking["unpacking<br/>get_unpacking_stats()"]
        Arch["architecture<br/>get_architecture_stats()"]
        IP["ips_and_uris<br/>get_ip_stats()"]
        Time["release_date<br/>get_time_stats()"]
        Exploits["exploit_mitigations<br/>get_exploit_mitigations_stats()"]
        Vulns["known_vulnerabilities<br/>get_known_vulnerabilities_stats()"]
        Software["software_components<br/>get_software_components_stats()"]
        ELF["elf_executable<br/>get_executable_stats()"]
    end
    
    StatsUpdateDbInterface["StatsUpdateDbInterface<br/>src/storage/db_interface_stats.py"]
    
    subgraph "Database"
        PostgresRead[("PostgreSQL<br/>(Read-Only Session)<br/>FirmwareEntry, FileObjectEntry,<br/>AnalysisEntry")]
        StatsTable[("StatsEntry Table<br/>(Read-Write Session)")]
    end
    
    UpdateTrigger --> StatsUpdater
    StatsUpdater --> General & FirmwareMeta & FileType & Crypto & Unpacking & Arch & IP & Time & Exploits & Vulns & Software & ELF
    
    General & FirmwareMeta & FileType & Crypto & Unpacking & Arch & IP & Time & Exploits & Vulns & Software & ELF --> StatsUpdateDbInterface
    
    StatsUpdateDbInterface -->|read queries| PostgresRead
    StatsUpdateDbInterface -->|update_statistic()| StatsTable
```

Sources: [src/statistic/update.py:13-42](), [src/storage/db_interface_stats.py:21-38]()

The `StatsUpdater` class coordinates the generation of all statistics through its `update_all_stats()` method, which sequentially computes each statistic category and stores the results in the database.

### Statistic Categories

FACT generates 12 distinct statistic categories, each focusing on a different aspect of the firmware database:

| Category | Method | Purpose | Data Sources |
|----------|--------|---------|--------------|
| **general** | `get_general_stats()` | Overall database metrics (firmware count, sizes) | `FirmwareEntry`, `FileObjectEntry` |
| **firmware_meta** | `get_firmware_meta_stats()` | Vendor and device class distribution | `FirmwareEntry.vendor`, `FirmwareEntry.device_class` |
| **file_type** | `get_file_type_stats()` | MIME type distribution | `AnalysisEntry` (file_type plugin) |
| **crypto_material** | `get_crypto_material_stats()` | Cryptographic artifacts found | `AnalysisEntry` (crypto_material plugin) |
| **unpacking** | `get_unpacking_stats()` | Unpacking success rates, entropy | `AnalysisEntry` (unpacker plugin) |
| **architecture** | `get_architecture_stats()` | CPU architecture distribution | `AnalysisEntry` (cpu_architecture plugin) |
| **ips_and_uris** | `get_ip_stats()` | Network indicators (IPs, URIs) | `AnalysisEntry` (ip_and_uri_finder plugin) |
| **release_date** | `get_time_stats()` | Firmware release date histogram | `FirmwareEntry.release_date` |
| **exploit_mitigations** | `get_exploit_mitigations_stats()` | Security mitigation adoption rates | `AnalysisEntry` (exploit_mitigations plugin) |
| **known_vulnerabilities** | `get_known_vulnerabilities_stats()` | CVE distribution | `AnalysisEntry` (known_vulnerabilities plugin) |
| **software_components** | `get_software_components_stats()` | Software package distribution | `AnalysisEntry` (software_components plugin) |
| **elf_executable** | `get_executable_stats()` | ELF binary properties | `AnalysisEntry` (file_type plugin) |

Sources: [src/statistic/update.py:25-41](), [src/statistic/update.py:45-210]()

#### General Statistics

The `general` statistics provide top-level metrics about the firmware database:

```python
{
    'number_of_firmwares': int,        # Total firmware count
    'total_firmware_size': int,         # Cumulative firmware size in bytes
    'average_firmware_size': float,     # Mean firmware size
    'number_of_unique_files': int,      # Total unique file objects
    'total_file_size': int,             # Cumulative file object size
    'average_file_size': float,         # Mean file object size
    'creation_time': float,             # Unix timestamp of generation
    'benchmark': float                  # Time taken to generate all stats
}
```

Sources: [src/statistic/update.py:45-63]()

#### Exploit Mitigations Statistics

Exploit mitigation statistics are computed as relative frequencies, showing the adoption rate of security features across ELF binaries:

```mermaid
graph LR
    Summary["AnalysisEntry.summary<br/>(exploit_mitigations)"]
    
    subgraph "Mitigation Categories"
        NX["NX (No-Execute)<br/>enabled/disabled"]
        Canary["Stack Canary<br/>enabled/disabled"]
        RELRO["RELRO<br/>fully/partially/disabled"]
        PIE["PIE (Position Independent)<br/>enabled/DSO/disabled"]
        Fortify["FORTIFY_SOURCE<br/>enabled/disabled"]
    end
    
    Summary --> NX & Canary & RELRO & PIE & Fortify
    
    Result["RelativeStats<br/>[(label, count, percentage)]"]
    NX & Canary & RELRO & PIE & Fortify --> Result
```

Sources: [src/statistic/update.py:70-93]()

The `get_relative_stats()` method computes relative frequencies by summing counts for related keywords and calculating percentages.

### Filtering and Match Criteria

Statistics can be filtered using the `set_match()` method, which accepts a query filter dictionary. Common filters include:

- `{'vendor': 'Linksys'}` - Statistics for a specific vendor
- `{'device_class': 'Router'}` - Statistics for a device class
- `{'vendor': 'Linksys', 'device_class': 'Router'}` - Combined filters

The filter is applied to database queries throughout the statistics generation process, allowing for targeted analysis of firmware subsets.

Sources: [src/statistic/update.py:22-24]()

### Update Process

```mermaid
sequenceDiagram
    participant Trigger as "Update Trigger"
    participant Updater as "StatsUpdater"
    participant ReadSession as "Read-Only Session"
    participant WriteSession as "Read-Write Session"
    participant DB as "PostgreSQL"
    
    Trigger->>Updater: update_all_stats()
    Updater->>ReadSession: get_read_only_session()
    
    loop For each statistic category
        Updater->>ReadSession: Query analysis data
        ReadSession->>DB: Execute aggregation queries
        DB-->>ReadSession: Raw statistics
        ReadSession-->>Updater: Processed statistics
        Updater->>WriteSession: update_statistic(name, data)
        WriteSession->>DB: INSERT or UPDATE StatsEntry
    end
    
    Updater->>Updater: Calculate benchmark time
    Updater->>WriteSession: update_statistic('general', ...)
    WriteSession->>DB: Store with benchmark
```

Sources: [src/statistic/update.py:25-42](), [src/storage/db_interface_stats.py:26-37]()

The update process uses a read-only database session for data queries to avoid locking, then uses a read-write session to persist each statistic category to the `StatsEntry` table. The `general` statistics are always updated last to include the benchmark timing for the entire process.

## Database Interfaces

### StatsUpdateDbInterface

The `StatsUpdateDbInterface` class provides methods for aggregating analysis data and storing statistics. It inherits from `ReadWriteDbInterface` and implements specialized query methods.

#### Aggregation Methods

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `get_count(q_filter, firmware)` | Count firmware or file objects | `int` |
| `get_sum(field, q_filter, firmware)` | Sum numeric field | `int` |
| `get_avg(field, q_filter, firmware)` | Average numeric field | `float` |
| `get_fo_count()` | Total unique file object count | `int` |
| `get_cumulated_fo_size()` | Total file object size | `int` |

Sources: [src/storage/db_interface_stats.py:39-84]()

#### Counting Methods

| Method | Purpose | Example Use Case |
|--------|---------|------------------|
| `count_distinct_values(key, q_filter)` | Count unique values in a column | Vendor distribution |
| `count_distinct_in_analysis(key, plugin, firmware, q_filter)` | Count unique analysis result values | MIME type distribution |
| `count_distinct_values_in_array(key, plugin, q_filter)` | Count unique array elements | IP address frequency |
| `count_values_in_summary(plugin, q_filter, firmware)` | Count all summary values | Crypto material types |

Sources: [src/storage/db_interface_stats.py:86-161]()

#### Specialized Query Methods

The interface provides several specialized methods for complex statistics:

- **`get_arch_stats(q_filter)`**: Returns architecture statistics per firmware, using `unnest()` to expand summary arrays and grouping by firmware UID
- **`get_unpacking_file_types(summary_key, q_filter)`**: Joins unpacker and file_type analysis to find MIME types of packed/unpacked files
- **`get_unpacking_entropy(summary_key, q_filter)`**: Computes average entropy for files with specific unpacking status
- **`get_used_unpackers(q_filter)`**: Counts usage of different unpacking tools
- **`get_regex_mime_match_count(regex, q_filter)`**: Counts files matching a MIME type regex pattern
- **`get_release_date_stats(q_filter)`**: Groups firmware by release year and month
- **`get_software_components(q_filter)`**: Extracts and counts software components from JSONB arrays

Sources: [src/storage/db_interface_stats.py:163-270]()

### Query Construction Patterns

The database interface uses three distinct join patterns depending on whether the query targets firmware objects, included files, or both:

```mermaid
graph TB
    subgraph "Join Pattern Selection"
        Query["Base Query"]
        
        Pattern1["_join_fw_or_fo(firmware=True)<br/>Join FirmwareEntry only"]
        Pattern2["_join_fw_or_fo(firmware=False)<br/>Join via root_firmware relationship"]
        Pattern3["_join_all()<br/>Join all FileObjects"]
    end
    
    Query --> Pattern1 & Pattern2 & Pattern3
    
    Pattern1 --> FW1["Query firmware root objects"]
    Pattern2 --> FW2["Query included files"]
    Pattern3 --> FW3["Query all files (root + included)"]
```

Sources: [src/storage/db_interface_stats.py:272-293]()

### StatsDbViewer

The `StatsDbViewer` class provides read-only access to stored statistics for the frontend:

```python
class StatsDbViewer(ReadOnlyDbInterface):
    def get_statistic(self, identifier: str) -> dict | None:
        """Retrieve a single statistic by name (e.g., 'general', 'file_type')"""
        
    def get_stats_list(self, *identifiers: str) -> list[dict]:
        """Retrieve multiple statistics efficiently"""
```

The viewer returns statistics in dictionary format with an `_id` field for backwards compatibility with the original MongoDB-based implementation.

Sources: [src/storage/db_interface_stats.py:319-341]()

## Statistics Display

### Web Interface

The statistics are displayed through the `/statistic` route, implemented in the `show_statistic.html` template. The interface provides an interactive dashboard with filtering capabilities and visualizations.

```mermaid
graph TB
    Route["/statistic route<br/>StatisticRoutes"]
    
    subgraph "Filtering Controls"
        DeviceClass["Device Class Dropdown<br/>Updates URL parameter"]
        Vendor["Vendor Dropdown<br/>Updates URL parameter"]
    end
    
    subgraph "Statistics Panels"
        General["General Stats<br/>Table format"]
        Crypto["Crypto Material<br/>Table with query links"]
        Vulns["Known Vulnerabilities<br/>Table with query links"]
        Unpacker["Unpacker Stats<br/>Ratios and entropy"]
        Charts["Pie Charts<br/>Chart.js visualizations"]
        ExploitMit["Exploit Mitigations<br/>Horizontal bar chart"]
        ELF["ELF Executables<br/>Horizontal bar chart"]
        IPs["IP Addresses & URIs<br/>Top 10 tables"]
        ReleaseDate["Release Date Histogram<br/>Time-based bar chart"]
    end
    
    Route --> DeviceClass & Vendor
    DeviceClass & Vendor -->|Filter applied| Route
    Route --> General & Crypto & Vulns & Unpacker & Charts & ExploitMit & ELF & IPs & ReleaseDate
```

Sources: [src/web_interface/templates/show_statistic.html:19-290]()

### Filtering Mechanism

The template provides dropdown menus for device class and vendor filtering. When a selection is made, JavaScript updates the URL with query parameters:

- Device class: `?device_class=Router`
- Vendor: `?vendor=Linksys`
- Combined: `?device_class=Router&vendor=Linksys`

The backend receives these parameters, constructs a match filter, and regenerates statistics for the filtered dataset.

Sources: [src/web_interface/templates/show_statistic.html:25-53]()

### Interactive Visualizations

#### Pie Charts

Pie charts are generated using Chart.js for categorical data such as vendors, device classes, file types, architectures, and software components. Each chart slice is clickable and links to a database search with the corresponding filter:

```html
<script>
    createPieChart(
        canvasId="file_types_canvas",
        chartData={{ stats | sort_chart_list_by_value | data_to_chart_limited | safe }},
        link="/database/browse?query={{ query | json_dumps | urlencode }}"
    );
</script>
```

Sources: [src/web_interface/templates/show_statistic.html:134-164]()

#### Horizontal Bar Charts

Horizontal bar charts display exploit mitigations and ELF executable properties with percentage annotations. These charts show both absolute counts and relative frequencies:

```html
<script>
    createHorizontalBarChart(
        canvasId="exploit_mitigations_canvas",
        chartData={{ stats['exploit_mitigations_stats']['exploit_mitigations'] | 
                     data_to_chart_with_value_percentage_pairs(limit=13) | safe }},
        link="{{ query_url + {...} | json_dumps | urlencode }}",
        expl_mit_flag=true
    );
</script>
```

Sources: [src/web_interface/templates/show_statistic.html:169-183]()

#### Time-Based Histogram

The release date histogram displays firmware distribution over time using a bar chart. The chart is clickable, allowing users to browse firmware released in a specific month:

```javascript
document.getElementById("release_date_canvas").onclick = function(evt){
    const points = DateBarChart.getElementsAtEvent(evt);
    const date = DateBarChart.data.labels[points[0]._index];
    if (points[0] !== undefined)
        window.location = "database/browse?date=" + date;
};
```

Sources: [src/web_interface/templates/show_statistic.html:246-270]()

### Statistics Panels

Each statistic category is displayed in a collapsible panel using Bootstrap cards. The template defines a reusable macro for consistent panel rendering:

```jinja
{% call macros.stats_panel("Title", "icon-name") %}
    <table class="table table-responsive-md table-hover">
        {{ macros.stats_table_row("Label", value, link="...") }}
    </table>
{% endcall %}
```

Tables are interactive, with rows linking to database queries that show the underlying firmware/files contributing to each statistic.

Sources: [src/web_interface/templates/show_statistic.html:60-242]()

### Data Transformation Filters

The template uses custom Jinja filters to transform raw statistics into chart-compatible formats:

| Filter | Purpose | Example |
|--------|---------|---------|
| `sort_chart_list_by_value` | Sort statistics by count descending | Display most common first |
| `data_to_chart_limited` | Limit to top N items with "rest" category | Prevent overcrowded charts |
| `data_to_chart_with_value_percentage_pairs` | Format for horizontal bar charts | Include count and percentage |
| `get_canvas_height` | Calculate canvas height based on data points | Responsive chart sizing |
| `nice_number` | Format large numbers (commas) | `1000000` → `1,000,000` |
| `number_format` | Format bytes with units | `1048576` → `1.0 MB` |
| `nice_unix_time` | Format timestamps | Unix → Human-readable |

Sources: [src/web_interface/templates/show_statistic.html:63-279]()

## System Health Monitoring

### Workload Statistics

FACT tracks system workload through queue depth monitoring. The `WorkLoadStatistic` component monitors the depth of various Redis-based task queues to provide insight into system load and processing bottlenecks.

Common workload metrics include:
- Analysis task queue depth
- Unpacking task queue depth
- Comparison task queue depth
- Plugin-specific queue depths

These metrics help administrators identify performance issues and capacity constraints.

### Component Status

System health monitoring tracks the operational status of FACT components:

- **Backend Schedulers**: Monitor the status of `UnpackingScheduler`, `AnalysisScheduler`, and `ComparisonScheduler`
- **Plugin Workers**: Track the number of active worker processes per analysis plugin
- **Database Connections**: Monitor PostgreSQL connection pool utilization
- **Redis Status**: Track Redis memory usage and connection status

### Health Endpoints

The web interface provides health check endpoints that return system status information in JSON format. These endpoints can be used for:
- Automated monitoring and alerting
- Load balancer health checks
- Integration with monitoring systems (Prometheus, Nagios, etc.)

For details on route implementation and API endpoints, see [REST API](#9).

## Performance Considerations

### Statistics Generation Performance

Statistics generation is a resource-intensive operation that queries large portions of the database. Performance optimizations include:

1. **Read-Only Sessions**: Statistics queries use read-only database sessions to avoid locking and minimize transaction overhead
2. **Sequential Processing**: Statistics are generated sequentially rather than in parallel to avoid overwhelming the database
3. **Result Caching**: Generated statistics are persisted in the `StatsEntry` table, eliminating the need for repeated expensive queries
4. **Filtering Early**: Query filters are applied at the database level using `filter_by()` clauses rather than post-processing results

Sources: [src/statistic/update.py:28-41](), [src/storage/db_interface_stats.py:64-72]()

### Benchmark Timing

The statistics generation process includes automatic benchmarking. The time required to generate all statistics is recorded in the `general` statistics:

```python
benchmark = stats['creation_time'] - start_time
stats['benchmark'] = benchmark
logging.info(f'time to create stats: {time_format(benchmark)}')
```

This benchmark is displayed in the web interface footer, providing visibility into statistics generation performance.

Sources: [src/statistic/update.py:60-62](), [src/web_interface/templates/show_statistic.html:276-279]()

### Query Optimization Techniques

The database interface employs several SQL optimization techniques:

- **Aggregation Functions**: Use of `func.count()`, `func.sum()`, `func.avg()` pushes computation to the database
- **Subqueries and CTEs**: Complex statistics use subqueries to pre-filter or transform data
- **Array Operations**: `unnest()` and `jsonb_array_elements()` efficiently process array columns
- **Aliasing**: Table aliases prevent ambiguity in multi-join queries
- **Grouping**: `GROUP BY` clauses aggregate data at the database level

Sources: [src/storage/db_interface_stats.py:163-270]()

## Usage Patterns

### Manual Statistics Update

Statistics can be manually updated using a dedicated update script or management command. This is useful after bulk imports or significant database changes.

### Periodic Updates

For production deployments, statistics should be updated on a regular schedule (e.g., daily or weekly) using cron or a similar scheduler. The update frequency depends on:
- Database size and query performance
- Freshness requirements for statistics
- System load patterns

### Filtered Analysis

Users can generate statistics for specific firmware subsets through the web interface by selecting device class and vendor filters. This enables comparative analysis:
- Security posture by vendor
- Architecture distribution by device class
- Vulnerability prevalence in specific firmware families

Sources: [src/web_interface/templates/show_statistic.html:25-53]()

## Storage Schema

Statistics are stored in the `StatsEntry` table with the following structure:

```
StatsEntry
├── name (TEXT, PRIMARY KEY) - Statistic identifier (e.g., 'general', 'file_type')
└── data (JSONB) - Statistic content as structured JSON
```

The JSONB column allows for flexible storage of nested statistics while maintaining queryability. Each statistic category has its own row identified by the `name` field.

Sources: [src/storage/db_interface_stats.py:26-37]()

---

# Page: Statistics Generation

# Statistics and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helperFunctions/tag.py](src/helperFunctions/tag.py)
- [src/plugins/analysis/file_type/test/test_plugin_file_type.py](src/plugins/analysis/file_type/test/test_plugin_file_type.py)
- [src/statistic/update.py](src/statistic/update.py)
- [src/storage/db_interface_stats.py](src/storage/db_interface_stats.py)
- [src/test/integration/common.py](src/test/integration/common.py)
- [src/test/integration/scheduler/test_cycle_with_tags.py](src/test/integration/scheduler/test_cycle_with_tags.py)
- [src/test/integration/scheduler/test_regression_virtual_file_path.py](src/test/integration/scheduler/test_regression_virtual_file_path.py)
- [src/test/integration/scheduler/test_unpack_analyse_and_compare.py](src/test/integration/scheduler/test_unpack_analyse_and_compare.py)
- [src/test/integration/scheduler/test_unpack_and_analyse.py](src/test/integration/scheduler/test_unpack_and_analyse.py)
- [src/test/integration/scheduler/test_unpack_only.py](src/test/integration/scheduler/test_unpack_only.py)
- [src/test/integration/statistic/test_update.py](src/test/integration/statistic/test_update.py)
- [src/test/integration/statistic/test_work_load.py](src/test/integration/statistic/test_work_load.py)
- [src/test/integration/web_interface/rest/base.py](src/test/integration/web_interface/rest/base.py)
- [src/test/unit/helperFunctions/test_tag.py](src/test/unit/helperFunctions/test_tag.py)
- [src/web_interface/templates/show_statistic.html](src/web_interface/templates/show_statistic.html)

</details>



The Statistics and Reporting system in FACT provides comprehensive data collection, aggregation, and visualization to help users understand analyzed firmware and monitor system health. This page describes the architecture and components responsible for collecting statistics about firmware analysis results, system performance, and work in progress.

For information about the web interface that displays these statistics, see [Web Interface](#4).

## Core Architecture

The statistics and reporting system consists of several key components that work together to collect, process, store, and visualize data.

```mermaid
graph TD
    subgraph "Data Sources"
        FirmwareAnalysis["Firmware Analysis Results"]
        SystemInfo["System Information"]
        AnalysisStatus["Analysis Status"]
    end
    
    subgraph "Collection Components"
        StatsUpdater["StatsUpdater"]
        WorkLoadStat["WorkLoadStatistic"]
        StatusWorker["AnalysisStatusWorker"]
    end
    
    subgraph "Storage"
        DBInterface["StatsUpdateDbInterface"]
        Redis["RedisStatusInterface"]
    end
    
    subgraph "Presentation"
        WebInterface["Web Interface"]
        AjaxRoutes["AJAX Routes"]
    end
    
    FirmwareAnalysis --> StatsUpdater
    SystemInfo --> WorkLoadStat
    AnalysisStatus --> StatusWorker
    
    StatsUpdater --> DBInterface
    WorkLoadStat --> DBInterface
    StatusWorker --> Redis
    
    DBInterface --> WebInterface
    Redis --> AjaxRoutes
    AjaxRoutes --> WebInterface
```

Sources: [src/statistic/update.py](), [src/statistic/work_load.py](), [src/scheduler/analysis_status.py]()

### Key Components

| Component | Description | Implementation |
|-----------|-------------|----------------|
| StatsUpdater | Collects and updates firmware-related statistics | [src/statistic/update.py]() |
| WorkLoadStatistic | Collects system health and workload information | [src/statistic/work_load.py]() |
| AnalysisStatus | Tracks and updates the status of ongoing analyses | [src/scheduler/analysis_status.py]() |
| StatsUpdateDbInterface | Stores statistical data in the database | [src/storage/db_interface_stats.py]() |
| RedisStatusInterface | Stores real-time analysis status information | [src/storage/redis_status_interface.py]() |

## Types of Statistics Collected

### Firmware Statistics

The system collects various statistics about analyzed firmware through the `StatsUpdater` class:

```mermaid
graph LR
    subgraph "StatsUpdater Methods"
        GeneralStats["get_general_stats()"]
        FileTypeStats["get_file_type_stats()"]
        CryptoStats["get_crypto_material_stats()"]
        UnpackingStats["get_unpacking_stats()"]
        ArchStats["get_architecture_stats()"]
        IPStats["get_ip_stats()"]
        TimeStats["get_time_stats()"]
        ExploitStats["get_exploit_mitigations_stats()"]
        VulnerabilityStats["get_known_vulnerabilities_stats()"]
        SoftwareStats["get_software_components_stats()"]
        ExecutableStats["get_executable_stats()"]
    end
    
    subgraph "Storage"
        DB["StatsUpdateDbInterface"]
    end

    GeneralStats --> DB
    FileTypeStats --> DB
    CryptoStats --> DB
    UnpackingStats --> DB
    ArchStats --> DB
    IPStats --> DB
    TimeStats --> DB
    ExploitStats --> DB
    VulnerabilityStats --> DB
    SoftwareStats --> DB
    ExecutableStats --> DB
```

Sources: [src/statistic/update.py:42-42]()

The following table shows the different types of firmware statistics collected:

| Statistic Type | Description | Method |
|----------------|-------------|--------|
| General | Number of firmwares, total/average sizes | `get_general_stats()` |
| File Type | Types of files found in firmware | `get_file_type_stats()` |
| Crypto Material | Cryptographic keys, certificates | `get_crypto_material_stats()` |
| Unpacking | Unpacking success rates, file types | `get_unpacking_stats()` |
| Architecture | CPU architectures found in firmware | `get_architecture_stats()` |
| IPs and URIs | IP addresses and URIs found in firmware | `get_ip_stats()` |
| Release Date | Firmware release date distribution | `get_time_stats()` |
| Exploit Mitigations | Security features (NX, ASLR, etc.) | `get_exploit_mitigations_stats()` |
| Known Vulnerabilities | CVEs and other vulnerabilities | `get_known_vulnerabilities_stats()` |
| Software Components | Third-party libraries, frameworks | `get_software_components_stats()` |
| ELF Executable | Information about ELF executables | `get_executable_stats()` |

Sources: [src/statistic/update.py:43-138]()

### System Health Statistics

System health statistics are collected by the `WorkLoadStatistic` class and provide real-time information about the system's state:

```mermaid
graph TD
    subgraph "WorkLoadStatistic"
        Update["update()"]
        GetSystemInfo["_get_system_information()"]
        GetPlatformInfo["_get_platform_information()"]
    end
    
    subgraph "System Information"
        CPU["CPU Cores & Usage"]
        Memory["Memory Usage"]
        Disk["Disk Usage"]
        LoadAvg["Load Average"]
    end
    
    subgraph "Platform Information"
        OS["Operating System"]
        Python["Python Version"]
        FACT["FACT Version"]
    end
    
    subgraph "Workload Information"
        Unpacking["Unpacking Queue"]
        Analysis["Analysis Queue"]
        Compare["Compare Queue"]
    end
    
    Update --> GetSystemInfo
    Update --> GetPlatformInfo
    
    GetSystemInfo --> CPU
    GetSystemInfo --> Memory
    GetSystemInfo --> Disk
    GetSystemInfo --> LoadAvg
    
    GetPlatformInfo --> OS
    GetPlatformInfo --> Python
    GetPlatformInfo --> FACT
    
    Unpacking --> Update
    Analysis --> Update
    Compare --> Update
```

Sources: [src/statistic/work_load.py:17-73]()

The system health monitoring collects:

- **CPU Information**: Cores, usage percentage, load average
- **Memory Information**: Total, used, usage percentage
- **Disk Information**: Total, used, usage percentage
- **Platform Information**: OS, Python version, FACT version
- **Component Status**: Online/offline status of system components
- **Queue Sizes**: Number of items in unpacking, analysis, and comparison queues

## Analysis Status Tracking

The `AnalysisStatus` class tracks the progress of ongoing firmware analyses:

```mermaid
graph TD
    subgraph "AnalysisStatus Core"
        StatusObj["AnalysisStatus"]
        Worker["AnalysisStatusWorker"]
        FwStatus["FwAnalysisStatus"]
    end
    
    subgraph "Status Operations"
        AddObject["add_object()"]
        AddUpdate["add_update()"]
        AddAnalysis["add_analysis()"]
        RemoveObject["remove_object()"]
        CancelAnalysis["cancel_analysis()"]
    end
    
    subgraph "Worker Operations"
        UpdateStatus["_update_status()"]
        AddFirmware["_add_firmware()"]
        AddFile["_add_included_file()"]
        AddAnalysisPlugin["_add_analysis()"]
        Remove["_remove_object()"]
        Cancel["_cancel_analysis()"]
        StoreStatus["_store_status()"]
    end
    
    StatusObj --> Worker
    Worker --> FwStatus
    
    AddObject --> UpdateStatus
    AddUpdate --> UpdateStatus
    AddAnalysis --> UpdateStatus
    RemoveObject --> UpdateStatus
    CancelAnalysis --> UpdateStatus
    
    UpdateStatus --> AddFirmware
    UpdateStatus --> AddFile
    UpdateStatus --> AddAnalysisPlugin
    UpdateStatus --> Remove
    UpdateStatus --> Cancel
    
    AddFirmware --> StoreStatus
    AddFile --> StoreStatus
    AddAnalysisPlugin --> StoreStatus
    Remove --> StoreStatus
    Cancel --> StoreStatus
    
    StoreStatus --> Redis["RedisStatusInterface"]
```

Sources: [src/scheduler/analysis_status.py:22-262]()

The analysis status tracking system:

- Tracks currently analyzed firmware and files
- Monitors unpacking and analysis progress
- Records recently finished and canceled analyses
- Provides real-time updates via Redis

## Web Interface Integration

Statistics and system health data are presented through the web interface:

### Statistics Page

The statistics page displays various charts and tables about analyzed firmware and is accessible via **Info > Statistics** in the navigation menu:

```mermaid
graph TD
    subgraph "Statistics Page Sections"
        Filters["Vendor/Device Class Filters"]
        General["General Statistics"]
        Materials["Crypto Materials"]
        Vulnerabilities["Known Vulnerabilities"]
        Unpacker["Unpacker Statistics"]
        Charts["Interactive Charts"]
        Exploits["Exploit Mitigations"]
        Executables["ELF Executables"]
        IPs["IP Addresses & URIs"]
        Dates["Release Date Histogram"]
    end
    
    subgraph "Interactive Chart Types"
        Vendors["Vendors"]
        DeviceClasses["Device Classes"]
        FileTypes["File Types"]
        UnpackerUsage["Unpacker Usage"]
        Architecture["Architectures"]
        Software["Software Components"]
    end
    
    Charts --> Vendors
    Charts --> DeviceClasses
    Charts --> FileTypes
    Charts --> UnpackerUsage
    Charts --> Architecture
    Charts --> Software
```

Sources: [src/web_interface/templates/show_statistic.html:1-291]()

### System Health Page

The system health page provides real-time information about the system's health and is accessible via **Info > System**:

```mermaid
graph TD
    subgraph "System Health Sections"
        Components["Component Status Cards"]
        Plugins["Analysis Plugin Status"]
        Analyses["Currently Analyzed Firmware"]
    end
    
    subgraph "Component Cards"
        Frontend["Frontend Card"]
        Backend["Backend Card"]
        Database["Database Card"]
    end
    
    subgraph "Card Information"
        Status["Status (Online/Offline)"]
        Platform["OS/Python/FACT Version"]
        CPU["CPU Usage"]
        Memory["Memory Usage Bar"]
        Disk["Disk Usage Bar"]
        Queue["Queue Sizes (Backend Only)"]
    end
    
    subgraph "Plugin Information Columns"
        PluginName["Plugin Name"]
        Threads["Thread Count"]
        Active["Active Jobs"]
        InQueue["Input Queue Size"]
        OutQueue["Output Queue Size"]
        PluginStats["Runtime Statistics"]
    end
    
    subgraph "Analysis Information"
        Progress["Progress Bars"]
        TimeElapsed["Time Elapsed"]
        UnpackingProgress["Unpacking Progress"]
        AnalysisProgress["Analysis Progress"]
        PluginProgress["Plugin Progress"]
        CancelButton["Cancel Button"]
    end
    
    Components --> Frontend
    Components --> Backend
    Components --> Database
    
    Frontend --> Status
    Frontend --> Platform
    Frontend --> CPU
    Frontend --> Memory
    Frontend --> Disk
    
    Backend --> Status
    Backend --> Platform
    Backend --> CPU
    Backend --> Memory
    Backend --> Disk
    Backend --> Queue
    
    Plugins --> PluginName
    Plugins --> Threads
    Plugins --> Active
    Plugins --> InQueue
    Plugins --> OutQueue
    Plugins --> PluginStats
    
    Analyses --> Progress
    Progress --> TimeElapsed
    Progress --> UnpackingProgress
    Progress --> AnalysisProgress
    Progress --> PluginProgress
    Analyses --> CancelButton
```

Sources: [src/web_interface/templates/system_health.html:1-183](), [src/web_interface/static/js/system_health.js:1-274]()

### AJAX Integration

The system health and statistics data are updated in real-time using AJAX requests:

| AJAX Endpoint | Description | Used By |
|---------------|-------------|---------|
| `/ajax/stats/system` | Basic system statistics | Dashboard |
| `/ajax/system_health` | Detailed system health information | System Health page |
| `/ajax/cancel_analysis/{uid}` | Cancels an ongoing analysis | System Health page |

Sources: [src/test/unit/web_interface/test_app_ajax_routes.py:59-89]()

## Statistics Update Process

The statistics update process is managed by the `StatsUpdater` class and follows this sequence:

```mermaid
sequenceDiagram
    participant StatsUpdater
    participant DB as StatsUpdateDbInterface
    participant RedisStatus
    
    StatsUpdater->>StatsUpdater: update_all_stats()
    StatsUpdater->>DB: get_read_only_session()
    
    loop For each statistic type
        StatsUpdater->>StatsUpdater: get_X_stats()
        StatsUpdater->>DB: update_statistic(type, stats)
    end
    
    StatsUpdater->>StatsUpdater: get_general_stats()
    StatsUpdater->>DB: update_statistic('general', stats)
    
    Note over RedisStatus: Separately, WorkLoadStatistic updates status
    
    loop Periodically
        StatsUpdater->>DB: get_statistic('general')
        DB-->>StatsUpdater: general_stats
    end
```

Sources: [src/statistic/update.py:25-42]()

## Integration with Analysis Workflow

The statistics and reporting system integrates with the firmware analysis workflow:

```mermaid
graph TD
    subgraph "Analysis Workflow"
        Upload["Upload Firmware"]
        Unpack["Unpack Firmware"]
        Analyze["Analyze Files"]
        Store["Store Results"]
    end
    
    subgraph "Statistics System"
        Status["AnalysisStatus"]
        Stats["StatsUpdater"]
        WorkLoad["WorkLoadStatistic"]
    end
    
    subgraph "Web Interface"
        StatsPage["Statistics Page"]
        HealthPage["System Health Page"]
    end
    
    Upload --> Status
    Unpack --> Status
    Analyze --> Status
    
    Store --> Stats
    
    Status --> HealthPage
    Stats --> StatsPage
    WorkLoad --> HealthPage
```

Sources: [src/scheduler/analysis_status.py:34-85]()

During the analysis workflow:

1. When a firmware is uploaded, `AnalysisStatus` tracks its progress
2. As files are unpacked and analyzed, the status is updated
3. After analysis, results are stored and available for statistics
4. The `StatsUpdater` aggregates data from analysis results
5. The web interface visualizes the collected statistics

## Conclusion

The Statistics and Reporting system in FACT provides valuable insights into analyzed firmware and system performance. It collects comprehensive data about firmware content, security features, and vulnerabilities, while also monitoring system health and analysis progress. This data is presented through interactive charts, tables, and real-time updates in the web interface, enabling users to understand the analyzed firmware and monitor the system's operation.

Sources: [src/web_interface/templates/base.html:101-107](), [src/statistic/update.py](), [src/statistic/work_load.py](), [src/scheduler/analysis_status.py]()

---

# Page: System Health Monitoring

# System Health Monitoring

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
- [src/plugins/analysis/file_type/test/test_plugin_file_type.py](src/plugins/analysis/file_type/test/test_plugin_file_type.py)
- [src/start_fact.py](src/start_fact.py)
- [src/start_fact_backend.py](src/start_fact_backend.py)
- [src/start_fact_database.py](src/start_fact_database.py)
- [src/start_fact_frontend.py](src/start_fact_frontend.py)
- [src/statistic/update.py](src/statistic/update.py)
- [src/storage/db_interface_stats.py](src/storage/db_interface_stats.py)
- [src/test/unit/helperFunctions/test_program_setup.py](src/test/unit/helperFunctions/test_program_setup.py)
- [src/update_statistic.py](src/update_statistic.py)
- [src/version.py](src/version.py)
- [src/web_interface/templates/about.html](src/web_interface/templates/about.html)
- [src/web_interface/templates/base.html](src/web_interface/templates/base.html)
- [src/web_interface/templates/show_statistic.html](src/web_interface/templates/show_statistic.html)

</details>



System health monitoring in FACT provides real-time visibility into the operational status of backend components, resource utilization, and processing workloads. This page documents the mechanisms used to track system health, including workload statistics, resource monitoring, and status reporting interfaces.

For information about firmware statistics and aggregate metrics, see [Statistics Generation](#7.1).

---

## Overview

FACT implements system health monitoring across three main areas:

1. **Workload Statistics** - Queue depths and task throughput for unpacking, analysis, and comparison schedulers
2. **Resource Monitoring** - Memory usage and file descriptor tracking to prevent system overload
3. **Status Reporting** - Web interface and API endpoints exposing system health metrics

All components inherit from `FactBase` which provides foundational monitoring capabilities, while specific schedulers maintain their own workload statistics.

**Sources:** [src/fact_base.py:1-133](), [src/start_fact_backend.py:40-107]()

---

## Workload Statistics Architecture

```mermaid
graph TB
    subgraph "FactBase Components"
        FB["FactBase<br/>Base class"]
        WLS["WorkLoadStatistic<br/>component='backend'/'frontend'/'database'"]
        UpdateMethod["_update_component_workload()<br/>Called every 5 seconds"]
    end
    
    subgraph "Backend Workload Tracking"
        Backend["FactBackend<br/>start_fact_backend.py"]
        UnpackSched["UnpackingScheduler<br/>get_scheduled_workload()"]
        AnalysisSched["AnalysisScheduler<br/>get_scheduled_workload()"]
        CombinedWorkload["get_combined_analysis_workload()"]
    end
    
    subgraph "Storage Layer"
        Redis[("Redis<br/>WorkLoad keys")]
    end
    
    FB -->|inherits| Backend
    FB -->|contains| WLS
    FB -->|calls periodically| UpdateMethod
    
    Backend -->|implements| UpdateMethod
    UpdateMethod -->|"update(unpacking_workload, analysis_workload)"| WLS
    
    UpdateMethod -->|queries| UnpackSched
    UpdateMethod -->|queries| AnalysisSched
    AnalysisSched -->|provides| CombinedWorkload
    
    WLS -->|stores| Redis
```

**Workload Statistics Components**

The workload tracking system monitors queue depths across all major processing components.

**Sources:** [src/fact_base.py:53-54](), [src/fact_base.py:91-92](), [src/fact_base.py:98-110](), [src/start_fact_backend.py:81-86]()

---

## WorkLoadStatistic Class

The `WorkLoadStatistic` class is instantiated by each FACT component (`FactBase`, `FactBackend`, `FactFrontend`, `FactDb`) to track component-specific workload metrics.

### Key Methods

| Method | Description | Location |
|--------|-------------|----------|
| `__init__(component)` | Initialize workload tracker for a component | statistic/work_load.py |
| `update(**kwargs)` | Update workload metrics (e.g., `unpacking_workload`, `analysis_workload`) | statistic/work_load.py |
| `shutdown()` | Clean up workload tracking resources | statistic/work_load.py |

### Backend Workload Update

The backend component tracks two primary workload metrics:

```python
# Called every 5 seconds from FactBase.main()
def _update_component_workload(self):
    self.work_load_stat.update(
        unpacking_workload=self.unpacking_service.get_scheduled_workload(),
        analysis_workload=self.analysis_service.get_scheduled_workload(),
    )
```

**Sources:** [src/start_fact_backend.py:81-86](), [src/fact_base.py:91-92]()

---

## Resource Monitoring

FACT monitors system resources to detect potential issues before they cause failures. The `FactBase` class implements periodic resource checks.

```mermaid
graph LR
    subgraph "FactBase.main() Loop"
        MainLoop["Main loop<br/>every 5 seconds"]
        Counter["Counter increment"]
        CheckInterval["Check every 60s<br/>(counter % 12 == 0)"]
    end
    
    subgraph "Resource Checks"
        CheckMethod["_check_resource_usage()"]
        MemCheck["psutil.virtual_memory().percent"]
        FDCheck["psutil.Process.num_fds()"]
    end
    
    subgraph "Thresholds"
        Critical["Memory > 95%<br/>Log CRITICAL"]
        Warning["Memory > 80%<br/>Log WARNING"]
        Info["Memory <= 80%<br/>Log INFO + FD count"]
    end
    
    MainLoop --> Counter
    Counter --> CheckInterval
    CheckInterval -->|"every minute"| CheckMethod
    
    CheckMethod --> MemCheck
    CheckMethod --> FDCheck
    
    MemCheck --> Critical
    MemCheck --> Warning
    MemCheck --> Info
```

**Resource Monitoring Implementation**

### Memory Monitoring

The system monitors memory usage with two threshold levels:

| Threshold | Action | Log Level |
|-----------|--------|-----------|
| > 95% | "System memory is critically low: X%" | CRITICAL |
| > 80% | "System memory is running low: X%" | WARNING |
| ≤ 80% | "System memory usage: X%; open file count: Y" | INFO |

### File Descriptor Tracking

FACT tracks the number of open file descriptors (`num_fds()`) to monitor file handle usage. This is particularly important because FACT uses extensive multiprocessing, which consumes many file descriptors.

**Sources:** [src/fact_base.py:121-129](), [src/fact_base.py:98-110]()

---

## File Descriptor Limits

The backend performs a critical check on system file descriptor limits during initialization to prevent "too many open files" errors.

### ULIMIT Check

```mermaid
graph TD
    Start["Backend Initialization"]
    Check["_check_ulimit()"]
    GetLimits["resource.getrlimit(RLIMIT_NOFILE)"]
    
    CheckHard{"hard_limit < 1024?"}
    CheckSoft{"soft_limit < hard_limit?"}
    
    WarnLow["Log WARNING:<br/>open file limit is low"]
    Increase["setrlimit()<br/>Set soft=hard"]
    Continue["Continue startup"]
    
    Start --> Check
    Check --> GetLimits
    GetLimits --> CheckHard
    
    CheckHard -->|Yes| WarnLow
    CheckHard -->|No| CheckSoft
    WarnLow --> CheckSoft
    
    CheckSoft -->|Yes| Increase
    CheckSoft -->|No| Continue
    Increase --> Continue
```

**File Descriptor Usage by Component**

According to the documentation in [src/start_fact_backend.py:109-149](), FACT backend uses approximately 556 file descriptors with default configuration:

| Component | Initialization | Start | Total |
|-----------|---------------|-------|-------|
| `fact_base` | 7 | - | 7 |
| `unpacking_lock_manager` | 2 | - | 2 |
| `analysis_service` | 200 | 294 | 494 |
| `unpacking_service` | 2 | 20 | 22 |
| `compare_service` | 3 | 4 | 7 |
| `intercom` | - | 24 | 24 |
| **Total** | | | **556** |

The `AnalysisScheduler` is the primary consumer due to plugin worker processes and inter-process communication queues.

**Sources:** [src/start_fact_backend.py:109-159](), [src/start_fact_backend.py:45-50]()

---

## System Health Web Interface

The web interface provides user-facing views of system health metrics through dedicated routes.

```mermaid
graph TB
    subgraph "Navigation"
        InfoMenu["Info Menu<br/>base.html navbar"]
        SystemHealthLink["'/system_health'<br/>fa-heartbeat icon"]
    end
    
    subgraph "Route Handler"
        MiscRoutes["MiscellaneousRoutes<br/>ComponentBase"]
        SystemHealthRoute["show_system_health()"]
    end
    
    subgraph "Data Sources"
        WLStats["WorkLoadStatistic<br/>Redis keys"]
        AnalysisStatus["AnalysisStatus<br/>Track progress"]
        PluginStatus["Plugin Status<br/>Per-plugin progress"]
        ResourceMetrics["Resource Metrics<br/>Memory, FDs"]
    end
    
    subgraph "Template"
        SystemHealthHTML["system_health.html<br/>Display dashboard"]
        LiveUpdates["Live updates<br/>AJAX refresh"]
        PluginCards["Plugin cards<br/>Runtime stats"]
        ProgressBars["Progress bars<br/>Current firmware"]
    end
    
    InfoMenu --> SystemHealthLink
    SystemHealthLink --> SystemHealthRoute
    SystemHealthRoute --> MiscRoutes
    
    SystemHealthRoute --> WLStats
    SystemHealthRoute --> AnalysisStatus
    SystemHealthRoute --> PluginStatus
    SystemHealthRoute --> ResourceMetrics
    
    SystemHealthRoute --> SystemHealthHTML
    SystemHealthHTML --> LiveUpdates
    SystemHealthHTML --> PluginCards
    SystemHealthHTML --> ProgressBars
```

**System Health Features by Version**

Based on the changelog in [src/web_interface/templates/about.html]():

| FACT Version | Feature Added |
|--------------|---------------|
| 4.1 | Live runtime stats for analysis plugins on system health page |
| 4.1 | Indicator when unpacking is halted |
| 4.2 | System status page with per-plugin progress |
| 3.3 | Improved system monitoring page with live updates |
| 3.2 | Currently analyzed firmware listed with progress bars |
| 3.0 | REST endpoint for system monitoring |
| 1.3 | System Health Monitoring (initial implementation) |

**Sources:** [src/web_interface/templates/base.html:104-105](), [src/web_interface/templates/about.html:287-288](), [src/web_interface/templates/about.html:186](), [src/web_interface/templates/about.html:343](), [src/web_interface/templates/about.html:384](), [src/web_interface/templates/about.html:430](), [src/web_interface/templates/about.html:616]()

---

## Analysis Status Tracking

The `AnalysisScheduler` maintains an `AnalysisStatus` object to track the progress of ongoing analyses. This provides visibility into which files are being analyzed and by which plugins.

### Status Information

The status tracking system provides:

1. **Current Analysis Tasks** - Active firmware and file objects being processed
2. **Plugin Progress** - Per-plugin queue depths and completion rates
3. **Runtime Statistics** - Time spent per plugin for performance profiling
4. **Unpacking State** - Whether unpacking is halted or active

**Sources:** [src/scheduler/analysis/__init__.py]() (referenced but not in provided files)

---

## REST API Endpoint

FACT provides a REST API endpoint for programmatic access to system health metrics, introduced in version 3.0.

### Endpoint Structure

```
GET /rest/status
```

This endpoint returns JSON with:
- Component workload statistics
- Plugin status information
- Resource usage metrics
- System version information

The REST API is documented through SwaggerUI integration, accessible at `/doc`.

**Sources:** [src/web_interface/templates/base.html:107](), [src/web_interface/templates/about.html:430]()

---

## Monitoring Workflow

```mermaid
sequenceDiagram
    participant Main as "FactBase.main()"
    participant Backend as "FactBackend"
    participant Schedulers as "Schedulers<br/>(Unpacking, Analysis)"
    participant WorkLoad as "WorkLoadStatistic"
    participant Redis as "Redis"
    participant WebUI as "Web Interface"
    
    loop Every 5 seconds
        Main->>Backend: _update_component_workload()
        Backend->>Schedulers: get_scheduled_workload()
        Schedulers-->>Backend: workload_dict
        Backend->>WorkLoad: update(**workload_dict)
        WorkLoad->>Redis: Store workload metrics
    end
    
    loop Every 60 seconds
        Main->>Main: _check_resource_usage()
        Main->>Main: psutil.virtual_memory()
        Main->>Main: psutil.Process.num_fds()
        Main->>Main: Log metrics
    end
    
    WebUI->>Redis: Read workload stats
    WebUI->>WebUI: Render system_health.html
    Note over WebUI: Live updates via AJAX
```

**Monitoring Loop Details**

1. **5-Second Interval**: Component workload updates
2. **60-Second Interval**: Resource usage checks (memory, file descriptors)
3. **On-Demand**: Web interface queries for live dashboard updates

**Sources:** [src/fact_base.py:98-110](), [src/start_fact_backend.py:81-86]()

---

## Component Health Checks

Each FACT component performs self-tests during initialization to ensure operational readiness.

### Database Schema Validation

All components verify that the database schema matches the expected version:

```python
@staticmethod
def do_self_test():
    if db_needs_migration():
        logging.error(
            'The database schema in "storage/schema.py" does not match the schema of the configured database. '
            'Please run `alembic upgrade head` from `src` to update the schema.'
        )
        raise DbInterfaceError('Schema mismatch')
```

This check prevents components from starting with an incompatible database schema, ensuring data integrity.

**Sources:** [src/fact_base.py:112-119]()

---

## Exception Detection

The backend monitors scheduler exceptions to detect failures in worker processes:

```python
def _exception_occurred(self):
    return any(
        (
            self.unpacking_service.check_exceptions(),
            self.compare_service.check_exceptions(),
            self.analysis_service.check_exceptions(),
        )
    )
```

When exceptions are detected, the backend can trigger graceful shutdown or alert administrators through logging.

**Sources:** [src/start_fact_backend.py:99-107]()

---

## Signal Handling and Shutdown

FACT components implement proper signal handling for clean shutdown, which is part of maintaining system health.

### Signal Registration

```mermaid
graph TD
    Init["Component Initialization"]
    CheckParent{"Started by<br/>start_fact.py?"}
    
    StartFact["Register SIGUSR1<br/>for shutdown"]
    Standalone["Register SIGINT<br/>& SIGTERM"]
    
    IgnoreSig["Ignore SIGINT/SIGTERM<br/>(handled by parent)"]
    ResetPGID["Reset process group ID<br/>os.setpgid()"]
    
    Init --> CheckParent
    CheckParent -->|Yes| StartFact
    CheckParent -->|No| Standalone
    
    StartFact --> IgnoreSig
    IgnoreSig --> ResetPGID
```

**Signal Handling Strategy**

- **SIGUSR1**: Used for coordinated shutdown when launched by `start_fact.py`
- **SIGINT/SIGTERM**: Direct shutdown signals when running standalone
- **Process Group Management**: Prevents signal propagation to child processes during shutdown

**Sources:** [src/fact_base.py:69-81](), [src/fact_base.py:82-86]()

---

## Logging Configuration

Health monitoring information is logged according to component-specific configuration.

### Log File Configuration

Each component uses a separate log file configured in `fact-core-config.toml`:

| Component | Config Key | Default Path |
|-----------|------------|--------------|
| Frontend | `common.logging.file_frontend` | Configured in TOML |
| Backend | `common.logging.file_backend` | Configured in TOML |
| Database | `common.logging.file_database` | Configured in TOML |

### Log Levels

Health checks use appropriate log levels:

- **CRITICAL**: System memory > 95%, database connection failures, schema mismatches
- **WARNING**: System memory > 80%, low file descriptor limits
- **INFO**: Normal resource usage reporting, startup/shutdown events

**Sources:** [src/helperFunctions/program_setup.py:58-82](), [src/fact_base.py:121-129]()

---

## Version Information

System health reporting includes version information for diagnostics:

```python
logging.info(
    f'Starting {self.PROGRAM_NAME} @ {__VERSION__} ({self._get_git_revision()}, Python {python_version})'
)
```

This logs:
- FACT version (from `version.py`)
- Git commit hash
- Python version

**Sources:** [src/fact_base.py:46-49](), [src/fact_base.py:55-67](), [src/version.py:19]()

---

## Summary

System health monitoring in FACT is implemented through a multi-layered approach:

1. **WorkLoadStatistic**: Tracks queue depths and task throughput across schedulers
2. **Resource Monitoring**: Prevents resource exhaustion through periodic checks
3. **File Descriptor Management**: Ensures adequate system resources for multiprocessing
4. **Web Interface**: Provides real-time visibility into system status
5. **Exception Detection**: Monitors worker process health
6. **Signal Handling**: Enables clean shutdown and restart operations

All monitoring functionality is built into the `FactBase` class and extended by component-specific implementations, ensuring consistent health tracking across the distributed system.

**Sources:** [src/fact_base.py:34-133](), [src/start_fact_backend.py:40-107]()

---

# Page: Security and User Management

# Security and User Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/manage_users.py](src/manage_users.py)
- [src/test/integration/web_interface/test_filter.py](src/test/integration/web_interface/test_filter.py)
- [src/test/unit/test_manage_users.py](src/test/unit/test_manage_users.py)
- [src/test/unit/web_interface/security/test_user_role_db_interface.py](src/test/unit/web_interface/security/test_user_role_db_interface.py)
- [src/web_interface/components/component_base.py](src/web_interface/components/component_base.py)
- [src/web_interface/frontend_main.py](src/web_interface/frontend_main.py)
- [src/web_interface/security/authentication.py](src/web_interface/security/authentication.py)
- [src/web_interface/security/decorator.py](src/web_interface/security/decorator.py)
- [src/web_interface/security/privileges.py](src/web_interface/security/privileges.py)
- [src/web_interface/security/user_role_db_interface.py](src/web_interface/security/user_role_db_interface.py)
- [src/web_interface/static/js/show_analysis_summary.js](src/web_interface/static/js/show_analysis_summary.js)
- [src/web_interface/templates/generic_view/tags.html](src/web_interface/templates/generic_view/tags.html)
- [src/web_interface/templates/summary.html](src/web_interface/templates/summary.html)

</details>



## Purpose and Scope

This document describes FACT's authentication and authorization system, including user management, role-based access control, and privilege enforcement. The system implements a hierarchical role model with granular permissions to control access to various FACT features.

For information about system configuration including authentication settings, see [Configuration](#2.2). For REST API authentication details, see [REST API](#9).

---

## Authentication System

FACT uses Flask-Security to provide authentication through two mechanisms: traditional form-based login and API key-based authentication for programmatic access.

### Flask-Security Integration

The authentication system is initialized in `add_flask_security_to_app()` which creates a SQLAlchemy database and user datastore:

```mermaid
graph TB
    subgraph "Authentication Flow"
        Login["Form-Based Login<br/>CustomLoginForm"]
        APIKey["API Key Auth<br/>Authorization header"]
        Security["Flask-Security<br/>Security instance"]
    end
    
    subgraph "User Storage"
        UserModel["User Model<br/>SQLAlchemy"]
        RoleModel["Role Model<br/>SQLAlchemy"]
        RolesUsers["roles_users<br/>Association table"]
    end
    
    subgraph "Validation"
        SessionMgr["Session Manager<br/>Flask session"]
        RequestLoader["Request Loader<br/>load_user_from_request"]
    end
    
    Login --> Security
    APIKey --> RequestLoader
    RequestLoader --> Security
    Security --> SessionMgr
    Security --> UserModel
    UserModel --> RolesUsers
    RoleModel --> RolesUsers
```

**Sources:** [src/web_interface/security/authentication.py:15-27](), [src/web_interface/security/authentication.py:30-52]()

### User and Role Models

The database schema defines two primary models with a many-to-many relationship:

| Model | Fields | Description |
|-------|--------|-------------|
| `User` | `id`, `api_key`, `email`, `password`, `active`, `confirmed_at`, `roles`, `fs_uniquifier` | User account with authentication credentials |
| `Role` | `id`, `name`, `description` | Named role with associated privileges |

The `User` model includes an auto-generated `api_key` field created by `_build_api_key()` using 32 bytes of random data encoded in base64.

**Sources:** [src/web_interface/security/authentication.py:30-52]()

### Form-Based Login

The system uses a `CustomLoginForm` that allows usernames instead of requiring email addresses:

```python
class CustomLoginForm(LoginForm):
    email = StringField('username', [DataRequired()])
```

This form is passed to Flask-Security during initialization at [src/web_interface/security/authentication.py:21-24]().

**Sources:** [src/web_interface/security/authentication.py:21-24]()

### API Key Authentication

API key authentication is handled through the `Authorization` HTTP header. The request loader checks for API keys in incoming requests:

```mermaid
graph LR
    Request["HTTP Request"] --> Header["Authorization header"]
    Header --> Loader["load_user_from_request"]
    Loader --> Query["user_datastore.find_user"]
    Query --> User["User object"]
    Query --> None["None"]
    User --> Authenticated["Authenticated"]
    None --> Anonymous["Anonymous"]
```

**Sources:** [src/web_interface/security/authentication.py:55-63]()

### Authentication Configuration

Authentication can be enabled or disabled via configuration. When disabled, the `roles_accepted` decorator allows all requests through:

```python
def roles_accepted(*roles, no_role_needed: bool = False):
    if not config.frontend.authentication.enabled or no_role_needed:
        return fn(*args, **kwargs)
    return original_decorator(*roles)(fn)(*args, **kwargs)
```

**Sources:** [src/web_interface/security/decorator.py:8-18]()

---

## Role-Based Access Control

FACT implements a hierarchical role system with 5 roles and 13 distinct privileges.

### Role Hierarchy

```mermaid
graph TB
    Superuser["superuser<br/>Full system access"]
    Senior["senior_analyst<br/>Analysis + submission"]
    Analyst["analyst<br/>Analysis only"]
    GuestAnalyst["guest_analyst<br/>Basic viewing"]
    Guest["guest<br/>Status only"]
    
    Superuser -->|"higher privilege"| Senior
    Senior -->|"higher privilege"| Analyst
    Analyst -->|"higher privilege"| GuestAnalyst
    GuestAnalyst -->|"higher privilege"| Guest
    
    Superuser -.->|"inherits all privileges"| All["All 13 privileges"]
    Senior -.->|"excludes"| Admin["Administrative privileges"]
    Analyst -.->|"excludes"| Submission["Submission privileges"]
    GuestAnalyst -.->|"limited to"| Basic["Basic viewing"]
    Guest -.->|"limited to"| Status["Status only"]
```

The roles are defined in `ROLES` list at [src/web_interface/security/privileges.py:1]().

**Sources:** [src/web_interface/security/privileges.py:1]()

### Privilege System

The system defines 13 privileges organized into functional categories:

| Category | Privileges | Roles |
|----------|-----------|-------|
| **Administrative** | `delete`, `manage_users`, `view_logs` | `superuser` only |
| **Analysis Submission** | `submit_analysis`, `cancel_analysis`, `download` | `superuser`, `senior_analyst` |
| **Search** | `advanced_search`, `pattern_search`, `basic_search` | `superuser`, `senior_analyst`, `analyst` (guest_analyst for basic) |
| **General** | `compare`, `comment`, `view_analysis`, `view_profile` | Varies by privilege |
| **Basic** | `status` | All roles |

The privilege mapping is defined in the `PRIVILEGES` dictionary:

**Sources:** [src/web_interface/security/privileges.py:3-18]()

### Privilege Enforcement

Privileges are enforced through two mechanisms:

#### 1. Route Decorators

The `@roles_accepted` decorator protects route handlers:

```python
@roles_accepted('superuser', 'senior_analyst')
def delete_firmware(self, uid):
    # Only superuser and senior_analyst can execute
```

**Sources:** [src/web_interface/security/decorator.py:8-18]()

#### 2. Runtime Checks

The `user_has_privilege()` function performs runtime privilege checks:

```python
def user_has_privilege(user, privilege='delete'):
    return _auth_is_disabled(user) or any(user.has_role(role) for role in PRIVILEGES[privilege])
```

This function returns `True` if authentication is disabled or if the user has any role that grants the specified privilege.

**Sources:** [src/web_interface/security/authentication.py:76-77]()

```mermaid
graph TB
    Route["Route Handler"] --> Decorator["@roles_accepted"]
    Decorator --> AuthCheck{"Authentication<br/>enabled?"}
    AuthCheck -->|"No"| Allow["Allow access"]
    AuthCheck -->|"Yes"| RoleCheck{"User has<br/>required role?"}
    RoleCheck -->|"Yes"| Allow
    RoleCheck -->|"No"| Deny["HTTP 403 Forbidden"]
    
    Runtime["Runtime Check"] --> PrivFunc["user_has_privilege"]
    PrivFunc --> AuthCheck2{"Authentication<br/>enabled?"}
    AuthCheck2 -->|"No"| ReturnTrue["Return True"]
    AuthCheck2 -->|"Yes"| PrivCheck{"User role in<br/>PRIVILEGES[privilege]?"}
    PrivCheck -->|"Yes"| ReturnTrue
    PrivCheck -->|"No"| ReturnFalse["Return False"]
```

**Sources:** [src/web_interface/security/decorator.py:8-18](), [src/web_interface/security/authentication.py:76-77]()

---

## User Management Interfaces

FACT provides two interfaces for user management: a command-line tool and a web-based interface.

### CLI Tool: manage_users.py

The `manage_users.py` script provides an interactive terminal interface for user administration:

```mermaid
graph TB
    CLI["manage_users.py"] --> ArgParse["setup_argparse<br/>-C config file"]
    ArgParse --> LoadConfig["config.load"]
    LoadConfig --> CreateApp["create_app"]
    CreateApp --> AddSecurity["add_flask_security_to_app"]
    AddSecurity --> PromptLoop["prompt_loop"]
    
    subgraph "Actions Class"
        CreateUser["create_user"]
        DeleteUser["delete_user"]
        CreateRole["create_role"]
        AddRole["add_role_to_user"]
        RemoveRole["remove_role_from_user"]
        GetAPIKey["get_apikey_for_user"]
        ListUsers["list_all_users"]
        Help["help"]
        Exit["exit"]
    end
    
    PromptLoop --> Actions["Actions instance"]
    Actions --> CreateUser
    Actions --> DeleteUser
    Actions --> CreateRole
    Actions --> AddRole
    Actions --> RemoveRole
    Actions --> GetAPIKey
    Actions --> ListUsers
    Actions --> Help
    Actions --> Exit
```

**Sources:** [src/manage_users.py:42-247]()

#### Available Actions

The `Actions` class implements the following operations:

| Action | Method | Description |
|--------|--------|-------------|
| `create_user` | `create_user()` | Create new user with password validation |
| `delete_user` | `delete_user()` | Remove existing user |
| `create_role` | `create_role()` | Create new role |
| `add_role_to_user` | `add_role_to_user()` | Assign role to user |
| `remove_role_from_user` | `remove_role_from_user()` | Remove role from user |
| `get_apikey_for_user` | `get_apikey_for_user()` | Retrieve user's API key |
| `list_all_users` | `list_all_users()` | Display all users and their roles |
| `help` | `help()` | Show available actions |
| `exit` | `exit()` | Quit application |

**Sources:** [src/manage_users.py:51-186]()

#### User Creation Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as manage_users.py
    participant Validator as ActionValidatorReverse
    participant Actions
    participant Store as user_datastore
    participant DB
    
    User->>CLI: create_user
    CLI->>Validator: Check username not exists
    Validator-->>CLI: Valid
    CLI->>User: Prompt password
    User->>CLI: Enter password
    CLI->>CLI: password_is_legal()
    CLI->>Actions: create_user()
    Actions->>Store: create_user(email, hash_password, roles=['guest'])
    Store->>DB: INSERT user
    Actions->>DB: session.commit()
    DB-->>User: User created
```

New users are automatically assigned the `guest` role by default at [src/manage_users.py:100]().

**Sources:** [src/manage_users.py:86-101](), [src/helperFunctions/web_interface.py]()

#### Role Management

The CLI uses `WordCompleter` for tab completion and validators to ensure data integrity:

- `ActionValidator`: Ensures item exists before operation (e.g., user must exist before deletion)
- `ActionValidatorReverse`: Ensures item doesn't exist (e.g., username must be unique)

**Sources:** [src/manage_users.py:86-160](), [src/web_interface/security/terminal_validators.py]()

### Web-Based User Management

The `UserManagementRoutes` component provides web interface for user administration, initialized in `WebFrontEnd._setup_app()`:

```python
UserManagementRoutes(**base_args, user_db=self.user_db, user_db_interface=self.user_datastore)
```

This component extends `ComponentBase` and uses the `@AppRoute` decorator to register endpoints.

**Sources:** [src/web_interface/frontend_main.py:46](), [src/web_interface/components/user_management_routes.py]()

---

## Database Layer

### User Role Database Interface

The `UserRoleDbInterface` class extends `SQLAlchemyUserDatastore` with additional methods:

```mermaid
graph TB
    Interface["UserRoleDbInterface"] --> BaseClass["SQLAlchemyUserDatastore<br/>Flask-Security"]
    
    subgraph "Extended Methods"
        ListUsers["list_users()<br/>Query all users"]
        ListRoles["list_roles()<br/>Query all roles"]
        PassCheck["password_is_correct()<br/>Verify password"]
        ChangePass["change_password()<br/>Update password"]
        UserExists["user_exists()<br/>Check user exists"]
        RoleExists["role_exists()<br/>Check role exists"]
    end
    
    Interface --> ListUsers
    Interface --> ListRoles
    Interface --> PassCheck
    Interface --> ChangePass
    Interface --> UserExists
    Interface --> RoleExists
    
    ListUsers --> UserModel["User.query.all()"]
    ListRoles --> RoleModel["Role.query.all()"]
    PassCheck --> VerifyPass["verify_password()"]
    ChangePass --> HashPass["hash_password()"]
```

**Sources:** [src/web_interface/security/user_role_db_interface.py:5-27]()

### Database Operations

Key database operations implemented:

#### Password Management

```python
def password_is_correct(self, user_name, password):
    user = self.find_user(email=user_name)
    return verify_password(password, user.password)

def change_password(self, user_name, password):
    user = self.find_user(email=user_name)
    user.password = hash_password(password)
    self.put(user)
```

Passwords are hashed using Flask-Security's `hash_password()` function which uses the configured salt.

**Sources:** [src/web_interface/security/user_role_db_interface.py:12-19]()

#### User and Role Queries

```python
def list_users(self):
    return self.user_model.query.all()

def user_exists(self, user_name):
    user = self.find_user(email=user_name)
    return bool(user)
```

**Sources:** [src/web_interface/security/user_role_db_interface.py:6-23]()

### Integration with Flask Application

The security system is integrated into the Flask application in two locations:

1. **Web Frontend**: Initialized in `WebFrontEnd._setup_app()` at [src/web_interface/frontend_main.py:36]()
2. **CLI Tool**: Initialized in `main()` at [src/manage_users.py:239]()

Both use the same `add_flask_security_to_app()` function to ensure consistent behavior.

```mermaid
graph TB
    subgraph "Web Frontend"
        WebMain["WebFrontEnd.__init__"] --> SetupApp["_setup_app()"]
        SetupApp --> CreateApp1["create_app()"]
        CreateApp1 --> AddSec1["add_flask_security_to_app()"]
        AddSec1 --> Routes["UserManagementRoutes"]
    end
    
    subgraph "CLI Tool"
        CLIMain["manage_users.main()"] --> LoadCfg["config.load()"]
        LoadCfg --> CreateApp2["create_app()"]
        CreateApp2 --> AddSec2["add_flask_security_to_app()"]
        AddSec2 --> Loop["prompt_loop()"]
    end
    
    AddSec1 --> SecurityFunc["add_flask_security_to_app()"]
    AddSec2 --> SecurityFunc
    SecurityFunc --> CreateDatastore["create_user_datastore()"]
    CreateDatastore --> Security["Flask-Security instance"]
```

**Sources:** [src/web_interface/frontend_main.py:34-36](), [src/manage_users.py:235-241]()

---

## Security Configuration

Authentication configuration is managed through the TOML configuration file. Key settings include:

| Setting | Location | Description |
|---------|----------|-------------|
| `authentication.enabled` | `config.frontend.authentication.enabled` | Enable/disable authentication system |
| `authentication.user_database` | Flask config `SQLALCHEMY_DATABASE_URI` | Database connection string for user storage |
| `authentication.password_salt` | Flask config `SECURITY_PASSWORD_SALT` | Salt for password hashing |

When authentication is disabled, all privilege checks pass automatically through `_auth_is_disabled()` at [src/web_interface/security/authentication.py:71-73]().

**Sources:** [src/web_interface/security/decorator.py:12](), [src/web_interface/security/authentication.py:71-77]()

---

## Testing Infrastructure

The security system includes comprehensive test coverage:

### Unit Tests

- **User Creation and Retrieval**: Verify user creation, querying, and password validation ([src/test/unit/web_interface/security/test_user_role_db_interface.py:23-29]())
- **Role Management**: Test role creation and existence checks ([src/test/unit/web_interface/security/test_user_role_db_interface.py:58-62]())
- **Password Security**: Ensure passwords are hashed, not stored in plaintext ([src/test/unit/test_manage_users.py:115-124]())

### Integration Tests

The CLI tool is tested through simulated user interactions using `PromptSession` with `create_pipe_input()`:

```python
@use_memory_db
def test_integration_try_actions(action_and_inputs, prompt):
    action_and_inputs.append('exit')
    for action in action_and_inputs:
        prompt.input.send_text(f'{action}\n')
    test_app, store, db = _setup_frontend()
    start_user_management(test_app, store, db, prompt.session)
```

The `@use_memory_db` decorator configures an in-memory SQLite database for isolated testing.

**Sources:** [src/test/unit/test_manage_users.py:56-90](), [src/test/unit/test_manage_users.py:13-21]()

---

## Summary

FACT's security system provides:

1. **Dual Authentication**: Form-based login for web users and API key authentication for programmatic access
2. **Hierarchical RBAC**: 5 roles with 13 granular privileges controlling access to system features
3. **Flexible Management**: Both CLI (`manage_users.py`) and web-based interfaces for user administration
4. **Configurable Security**: Can be enabled/disabled through configuration, with automatic bypass when disabled
5. **Database Integration**: SQLAlchemy-based storage with Flask-Security providing authentication primitives

The system ensures that destructive operations (delete, manage_users) are restricted to superusers, submission capabilities to senior_analyst and above, and provides graduated access levels for viewing and searching firmware data.

---

# Page: Authentication

# Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/manage_users.py](src/manage_users.py)
- [src/test/integration/web_interface/test_filter.py](src/test/integration/web_interface/test_filter.py)
- [src/test/unit/test_manage_users.py](src/test/unit/test_manage_users.py)
- [src/test/unit/web_interface/security/test_user_role_db_interface.py](src/test/unit/web_interface/security/test_user_role_db_interface.py)
- [src/web_interface/components/component_base.py](src/web_interface/components/component_base.py)
- [src/web_interface/frontend_main.py](src/web_interface/frontend_main.py)
- [src/web_interface/security/authentication.py](src/web_interface/security/authentication.py)
- [src/web_interface/security/decorator.py](src/web_interface/security/decorator.py)
- [src/web_interface/security/privileges.py](src/web_interface/security/privileges.py)
- [src/web_interface/security/user_role_db_interface.py](src/web_interface/security/user_role_db_interface.py)
- [src/web_interface/static/js/show_analysis_summary.js](src/web_interface/static/js/show_analysis_summary.js)
- [src/web_interface/templates/generic_view/tags.html](src/web_interface/templates/generic_view/tags.html)
- [src/web_interface/templates/summary.html](src/web_interface/templates/summary.html)

</details>



## Purpose and Scope

This document describes the authentication system in FACT, which handles user login, session management, and API key authentication. Authentication is implemented using Flask-Security and provides two methods for users to authenticate: form-based login with username and password, and API key authentication via HTTP headers.

For information about creating and managing users, see [User Management](#8.2). For information about the role-based access control system and privilege enforcement, see [Roles and Privileges](#8.3).

---

## Authentication Architecture

The authentication system integrates Flask-Security into the Flask application, providing both traditional web-based login and programmatic API access. The system can be enabled or disabled via configuration.

### High-Level Authentication Flow

```mermaid
graph TB
    subgraph "Entry Points"
        WebLogin["Web Login Form<br/>/login"]
        APIRequest["API Request<br/>with Authorization header"]
    end
    
    subgraph "Authentication Layer"
        FlaskSecurity["Flask-Security<br/>Security object"]
        CustomLoginForm["CustomLoginForm<br/>Username + Password"]
        APIKeyHandler["@login_manager.request_loader<br/>API Key Handler"]
    end
    
    subgraph "User Data Store"
        UserDatastore["UserRoleDbInterface<br/>SQLAlchemyUserDatastore"]
        UserModel["User Model<br/>email, password, api_key"]
        RoleModel["Role Model<br/>name, description"]
    end
    
    subgraph "Session Management"
        FlaskSession["Flask Session<br/>Cookie-based"]
        CurrentUser["current_user proxy<br/>LocalProxy"]
    end
    
    subgraph "Configuration"
        AuthConfig["config.frontend.authentication<br/>enabled, user_database,<br/>password_salt"]
    end
    
    WebLogin --> CustomLoginForm
    CustomLoginForm --> FlaskSecurity
    APIRequest --> APIKeyHandler
    APIKeyHandler --> FlaskSecurity
    
    FlaskSecurity --> UserDatastore
    UserDatastore --> UserModel
    UserDatastore --> RoleModel
    
    FlaskSecurity --> FlaskSession
    FlaskSession --> CurrentUser
    
    AuthConfig --> FlaskSecurity
    
    CurrentUser --> RouteHandlers["Route Handlers<br/>@roles_accepted decorator"]
```

**Sources:** [src/web_interface/security/authentication.py:1-78](), [src/web_interface/frontend_main.py:34-36]()

---

## Flask-Security Integration

The authentication system is initialized in the `add_flask_security_to_app()` function, which creates the database models, user datastore, and Flask-Security instance.

### Initialization Process

```mermaid
sequenceDiagram
    participant App as Flask App
    participant Init as add_flask_security_to_app
    participant DB as SQLAlchemy
    participant DS as UserRoleDbInterface
    participant Sec as Flask-Security
    
    App->>Init: add_flask_security_to_app(app)
    Init->>DB: SQLAlchemy(app)
    Init->>Init: create_user_datastore(db)
    Init-->>DS: UserRoleDbInterface instance
    Init->>Sec: Security(app, user_datastore, login_form)
    Init->>Init: _add_apikey_handler(security, user_datastore)
    Init-->>App: return (db, user_datastore)
```

**Sources:** [src/web_interface/security/authentication.py:15-27]()

The initialization occurs in two places:
1. **Web Frontend**: Called from `WebFrontEnd._setup_app()` [src/web_interface/frontend_main.py:34-36]()
2. **User Management CLI**: Called from `manage_users.main()` [src/manage_users.py:236-239]()

### Custom Login Form

FACT uses a custom login form that accepts arbitrary usernames instead of requiring email addresses. This is implemented by overriding Flask-Security's default `LoginForm`:

```python
class CustomLoginForm(LoginForm):
    email = StringField('username', [DataRequired()])
```

**Sources:** [src/web_interface/security/authentication.py:21-23]()

Despite the field being named `email` (required by Flask-Security's internals), it accepts any username string. This allows users to log in with simple usernames like "admin" rather than requiring email format.

---

## Authentication Methods

FACT supports two authentication methods that can be used simultaneously:

### Form-Based Authentication

Traditional web login using username and password. The flow is:

1. User navigates to `/login`
2. User submits `CustomLoginForm` with username and password
3. Flask-Security validates credentials against hashed password in database
4. On success, Flask creates a session cookie
5. Subsequent requests include the session cookie

**Sources:** [src/web_interface/security/authentication.py:21-24]()

### API Key Authentication

Programmatic authentication using a unique API key sent in the HTTP `Authorization` header. Each user has a unique API key stored in the database.

```mermaid
sequenceDiagram
    participant Client as API Client
    participant Handler as request_loader
    participant DS as UserRoleDbInterface
    participant DB as User Database
    
    Client->>Handler: HTTP Request<br/>Authorization: <api_key>
    Handler->>Handler: Extract api_key from header
    Handler->>DS: find_user(api_key=api_key)
    DS->>DB: Query User by api_key
    DB-->>DS: User object or None
    DS-->>Handler: User or None
    alt User found
        Handler-->>Client: Authenticated as user
    else User not found
        Handler-->>Client: Unauthenticated
    end
```

**Sources:** [src/web_interface/security/authentication.py:55-63]()

The API key handler is registered with Flask-Security's login manager:

[src/web_interface/security/authentication.py:56-63]()

API keys are automatically generated when users are created using 32 bytes of cryptographically secure random data, base64-encoded:

[src/web_interface/security/authentication.py:66-68]()

Users can retrieve their API key using the `manage_users.py` CLI tool with the `get_apikey_for_user` action [src/manage_users.py:162-174]().

---

## Database Schema

The authentication system uses two SQLAlchemy models: `User` and `Role`, with a many-to-many relationship.

### User Model

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | Integer | Primary Key | Unique user identifier |
| `email` | String(255) | Unique | Username (not necessarily an email) |
| `password` | String(255) | - | Hashed password using Flask-Security |
| `api_key` | String(255) | Unique, Default: `_build_api_key()` | Base64-encoded random key |
| `active` | Boolean | - | Whether user account is active |
| `confirmed_at` | DateTime | - | Account confirmation timestamp |
| `fs_uniquifier` | String(64) | Unique, Not Null | Flask-Security unique identifier |
| `roles` | Relationship | - | Many-to-many with Role model |

**Sources:** [src/web_interface/security/authentication.py:42-50]()

### Role Model

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | Integer | Primary Key | Unique role identifier |
| `name` | String(80) | Unique | Role name (e.g., 'superuser', 'analyst') |
| `description` | String(255) | - | Optional role description |

**Sources:** [src/web_interface/security/authentication.py:37-40]()

### Roles-Users Association Table

The many-to-many relationship is implemented via a `roles_users` association table:

[src/web_interface/security/authentication.py:31-35]()

```mermaid
erDiagram
    User ||--o{ roles_users : has
    Role ||--o{ roles_users : has
    
    User {
        int id PK
        string email UK
        string password
        string api_key UK
        boolean active
        datetime confirmed_at
        string fs_uniquifier UK
    }
    
    Role {
        int id PK
        string name UK
        string description
    }
    
    roles_users {
        int user_id FK
        int role_id FK
    }
```

**Sources:** [src/web_interface/security/authentication.py:31-50]()

---

## User Datastore Interface

The `UserRoleDbInterface` extends Flask-Security's `SQLAlchemyUserDatastore` with additional methods for user and role management.

### Core Methods

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `list_users()` | None | List[User] | Query all users |
| `list_roles()` | None | List[Role] | Query all roles |
| `password_is_correct()` | username, password | bool | Verify password using bcrypt |
| `change_password()` | username, password | None | Hash and update user password |
| `user_exists()` | username | bool | Check if user exists |
| `role_exists()` | role | bool | Check if role exists |

**Sources:** [src/web_interface/security/user_role_db_interface.py:1-28]()

### Inherited Flask-Security Methods

The interface also inherits standard Flask-Security methods:
- `create_user(email, password, roles, **kwargs)` - Create new user
- `find_user(**kwargs)` - Find user by any field (email, api_key, etc.)
- `create_role(name, **kwargs)` - Create new role
- `find_role(name)` - Find role by name
- `add_role_to_user(user, role)` - Add role to user
- `remove_role_from_user(user, role)` - Remove role from user
- `delete_user(user)` - Delete user from database

**Sources:** [src/web_interface/security/user_role_db_interface.py:5](), [src/manage_users.py:73-160]()

---

## Session Management

Flask-Security manages sessions automatically after successful authentication. Sessions are stored in Flask's default session implementation (signed cookies).

### Current User Proxy

Authenticated user information is accessible via Flask-Security's `current_user` proxy object, which is a `LocalProxy` that resolves to the current user for each request:

```python
from flask_security import current_user

# In a view function
if current_user.is_authenticated:
    username = current_user.email
    roles = current_user.roles
```

**Sources:** [src/web_interface/security/authentication.py:7]()

### Anonymous Users

When no user is authenticated, `current_user` resolves to an `AnonymousUser` instance. The system detects this condition to determine if authentication is disabled or the user is not logged in:

[src/web_interface/security/authentication.py:71-73]()

---

## Authentication State Checking

The authentication system provides helper functions to check authentication state and user privileges.

### Checking Authentication Status

The `_auth_is_disabled()` function determines if authentication is disabled by checking if the current user is an `AnonymousUser`:

[src/web_interface/security/authentication.py:71-73]()

This function handles both raw `AnonymousUser` instances and `LocalProxy` wrappers.

### Privilege Checking

The `user_has_privilege()` function checks if a user has a specific privilege. It returns `True` if:
1. Authentication is disabled (allowing all access), OR
2. The user has at least one role that grants the privilege

[src/web_interface/security/authentication.py:76-77]()

The function is used by route decorators and templates to enforce access control. See [Roles and Privileges](#8.3) for details on the privilege system.

---

## Configuration

Authentication behavior is controlled by the `config.frontend.authentication` section:

| Setting | Type | Description | Example |
|---------|------|-------------|---------|
| `enabled` | boolean | Enable/disable authentication system | `true` |
| `user_database` | string | SQLAlchemy database URI for user storage | `'postgresql://user:pass@host/db'` or `'sqlite:///path/to/db'` |
| `password_salt` | string | Salt for password hashing | `'random_salt_string'` |

**Sources:** [src/web_interface/security/decorator.py:12](), [src/test/unit/test_manage_users.py:14-20]()

When `enabled` is `False`, the `@roles_accepted` decorator bypasses all authentication checks, allowing unrestricted access to all routes. This is useful for development or single-user deployments.

### Configuration in Application Setup

The configuration is loaded before creating the Flask app and used to set Flask-Security parameters:

```mermaid
graph LR
    ConfigFile["fact-core-config.toml"] --> ConfigLoad["config.load()"]
    ConfigLoad --> CreateApp["create_app()"]
    CreateApp --> FlaskConfig["app.config"]
    FlaskConfig --> SecConfig["Flask-Security Config<br/>SQLALCHEMY_DATABASE_URI<br/>SECURITY_PASSWORD_SALT"]
    SecConfig --> AddSecurity["add_flask_security_to_app()"]
```

**Sources:** [src/manage_users.py:236-237](), [src/web_interface/frontend_main.py:35-36]()

---

## Password Security

### Password Hashing

All passwords are hashed using Flask-Security's `hash_password()` function, which uses bcrypt by default. Passwords are never stored in plaintext:

[src/manage_users.py:100]()

### Password Validation

The system enforces password requirements via the `password_is_legal()` helper function, which is called during user creation:

[src/manage_users.py:93-98]()

While the validation function is imported from `helperFunctions.web_interface`, the specific requirements are enforced before allowing password setting.

### Password Verification

Password verification during login uses Flask-Security's `verify_password()` function, which performs constant-time comparison to prevent timing attacks:

[src/web_interface/security/user_role_db_interface.py:12-14]()

---

## Testing Authentication

The authentication system includes comprehensive test coverage using an in-memory SQLite database:

### Test Configuration

Tests use a configuration override to create an in-memory user database:

[src/test/unit/test_manage_users.py:13-21]()

This prevents tests from modifying the production user database and ensures test isolation.

### Integration Testing

Authentication integration tests verify the complete flow including user creation, password hashing, role assignment, and API key retrieval:

[src/test/unit/test_manage_users.py:56-90]()

**Sources:** [src/test/unit/test_manage_users.py:1-125](), [src/test/unit/web_interface/security/test_user_role_db_interface.py:1-63]()

---

# Page: User Management

# User Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/manage_users.py](src/manage_users.py)
- [src/test/integration/web_interface/test_filter.py](src/test/integration/web_interface/test_filter.py)
- [src/test/unit/test_manage_users.py](src/test/unit/test_manage_users.py)
- [src/test/unit/web_interface/security/test_user_role_db_interface.py](src/test/unit/web_interface/security/test_user_role_db_interface.py)
- [src/web_interface/components/component_base.py](src/web_interface/components/component_base.py)
- [src/web_interface/frontend_main.py](src/web_interface/frontend_main.py)
- [src/web_interface/security/authentication.py](src/web_interface/security/authentication.py)
- [src/web_interface/security/decorator.py](src/web_interface/security/decorator.py)
- [src/web_interface/security/privileges.py](src/web_interface/security/privileges.py)
- [src/web_interface/security/user_role_db_interface.py](src/web_interface/security/user_role_db_interface.py)
- [src/web_interface/static/js/show_analysis_summary.js](src/web_interface/static/js/show_analysis_summary.js)
- [src/web_interface/templates/generic_view/tags.html](src/web_interface/templates/generic_view/tags.html)
- [src/web_interface/templates/summary.html](src/web_interface/templates/summary.html)

</details>



The User Management system in FACT Core handles authentication, authorization, and user privilege management. This document explains how users are created, managed, authenticated, and granted access to different system features. For information about REST API authentication with user credentials, see [REST API](#8).

## Authentication Architecture

FACT Core implements authentication using Flask-Security, which provides features for user management, role-based access control, and session management. The authentication system is optional and can be enabled or disabled through configuration.

### Authentication Flow Diagram

```mermaid
sequenceDiagram
    participant "User" as User
    participant "Web Interface" as Web
    participant "Authentication System" as Auth
    participant "User Database" as DB

    User->>Web: Request protected page
    Web->>Auth: Check authentication
    Auth->>DB: Query user credentials
    DB->>Auth: Return user data
    
    alt Authenticated
        Auth->>Web: User authorized
        Web->>User: Display requested page
    else Not Authenticated
        Auth->>Web: Not authorized
        Web->>User: Redirect to login page
        User->>Web: Submit credentials
        Web->>Auth: Validate credentials
        Auth->>DB: Verify credentials
        DB->>Auth: Validation result
        Auth->>Web: Authentication result
        
        alt Valid Credentials
            Web->>User: Redirect to requested page
        else Invalid Credentials
            Web->>User: Display error message
        end
    end
```

Sources: [src/web_interface/security/authentication.py:15-27](), [src/web_interface/frontend_main.py:35-36]()

### System Components

```mermaid
graph TD
    subgraph "User Management Components"
        UI["Web Interface"]
        CLI["Command Line Interface<br/>(manage_users.py)"]
        Auth["Authentication System<br/>(Flask-Security)"]
        DB[(User Database)]
    end
    
    UI -- "Login/Logout<br/>User Profile" --> Auth
    CLI -- "User CRUD<br/>Role Management" --> Auth
    Auth -- "Store/Retrieve<br/>User Data" --> DB
    
    subgraph "Protected Components"
        Upload["Firmware Upload"]
        Admin["Admin Functions"]
        Analysis["Analysis Features"]
    end
    
    Auth -- "Access Control" --> Upload
    Auth -- "Access Control" --> Admin
    Auth -- "Access Control" --> Analysis
```

Sources: [src/web_interface/security/authentication.py:1-78](), [src/manage_users.py:1-248]()

## User Data Model

The user management system stores user information in a database using SQLAlchemy models. The key entities are User and Role, with a many-to-many relationship between them.

```mermaid
erDiagram
    User ||--o{ roles_users : has
    Role ||--o{ roles_users : has
    
    User {
        int id PK
        string email UK
        string password
        string api_key UK
        boolean active
        datetime confirmed_at
        string fs_uniquifier UK
    }
    
    Role {
        int id PK
        string name UK
        string description
    }
    
    roles_users {
        int user_id FK
        int role_id FK
    }
```

Sources: [src/web_interface/security/authentication.py:30-52]()

## Role-Based Access Control

FACT Core implements role-based access control to restrict access to certain features. Each user can have multiple roles, and each role grants specific privileges.

### Role Hierarchy and Privileges

```mermaid
graph TD
    subgraph "Predefined Roles"
        SuperAdmin["super_admin"]
        Admin["admin"]
        GuestAnalyst["guest_analyst"]
        Guest["guest"]
    end
    
    subgraph "Privilege Categories"
        DeletePriv["delete"]
        AdminPriv["admin"]
        AnalysisPriv["analysis"]
        ComparePriv["compare"]
        ManageUsersPriv["manage_users"]
    end
    
    SuperAdmin --> AdminPriv
    SuperAdmin --> DeletePriv
    SuperAdmin --> AnalysisPriv
    SuperAdmin --> ComparePriv
    SuperAdmin --> ManageUsersPriv
    
    Admin --> AdminPriv
    Admin --> AnalysisPriv
    Admin --> ComparePriv
    
    GuestAnalyst --> AnalysisPriv
    GuestAnalyst --> ComparePriv
    
    Guest
```

Sources: [src/web_interface/security/authentication.py:76-77](), [src/web_interface/security/decorator.py:1-19]()

## Command-Line User Management

FACT Core provides a command-line interface for user management through the `manage_users.py` script. This tool allows administrators to create and manage users and roles.

### Available Commands

| Command | Description |
|---------|-------------|
| add_role_to_user | Add an existing role to an existing user |
| create_role | Create a new role |
| create_user | Create a new user |
| delete_user | Delete a user |
| get_apikey_for_user | Retrieve API key for an existing user |
| list_all_users | List all existing users and their roles |
| remove_role_from_user | Remove a role from a user |
| help | Show help information |
| exit | Close the application |

### Example Usage Flow

```mermaid
sequenceDiagram
    participant Admin as Administrator
    participant CLI as manage_users.py
    participant DB as User Database
    
    Admin->>CLI: Run script
    CLI->>Admin: Display welcome message and prompt
    
    Admin->>CLI: create_role analyst
    CLI->>DB: Create 'analyst' role
    DB->>CLI: Role created
    CLI->>Admin: Role creation successful
    
    Admin->>CLI: create_user john@example.com
    CLI->>Admin: Prompt for password
    Admin->>CLI: Enter password
    CLI->>DB: Create user with hashed password
    DB->>CLI: User created
    CLI->>Admin: User creation successful
    
    Admin->>CLI: add_role_to_user john@example.com analyst
    CLI->>DB: Assign role to user
    DB->>CLI: Role assigned
    CLI->>Admin: Role assignment successful
    
    Admin->>CLI: list_all_users
    CLI->>DB: Query all users
    DB->>CLI: Return user list
    CLI->>Admin: Display user list with roles
    
    Admin->>CLI: exit
    CLI->>Admin: Close application
```

Sources: [src/manage_users.py:51-186](), [src/manage_users.py:199-233]()

## Web Interface Integration

The user management system is integrated with the web interface to provide login, logout, and profile management functionality.

### Authentication-Related UI Elements

- Login/Logout links in the navigation bar
- User profile dropdown for authenticated users
- Admin section with user management link (for users with the manage_users role)

### User Management Routes

The `UserManagementRoutes` class handles web routes related to user management, including login, logout, and profile management. These routes are registered during application startup.

Sources: [src/web_interface/frontend_main.py:46](), [src/web_interface/templates/base.html:133-150]()

## Authentication Configuration

Authentication is configurable through the FACT Core configuration system. The relevant configuration options are in the `[authentication]` section of the configuration file.

### Key Configuration Options

- `enabled`: Enable or disable authentication
- `user_database`: Database URI for the user database
- `password_salt`: Salt for password hashing

When authentication is disabled, all users have access to all features without logging in.

Sources: [src/web_interface/security/decorator.py:8-19](), [src/web_interface/security/authentication.py:71-77]()

## API Key Authentication

In addition to traditional username/password authentication, FACT Core supports API key authentication for programmatic access to the system. API keys are automatically generated when a user is created and can be retrieved using the `get_apikey_for_user` command in the user management CLI.

```mermaid
sequenceDiagram
    participant Client as API Client
    participant API as REST API
    participant Auth as Authentication System
    participant DB as User Database
    
    Client->>API: Request with Authorization header
    API->>Auth: Check API key
    Auth->>DB: Verify API key
    DB->>Auth: Return user if key valid
    
    alt Valid API Key
        Auth->>API: User authenticated
        API->>Client: Successful response
    else Invalid API Key
        Auth->>API: Authentication failed
        API->>Client: 401 Unauthorized
    end
```

Sources: [src/web_interface/security/authentication.py:55-63](), [src/web_interface/security/authentication.py:66-68](), [src/manage_users.py:162-174]()

## Security Considerations

### Password Handling

- Passwords are hashed using Flask-Security's `hash_password` function before storage
- Password validation occurs to ensure password strength
- Password hashing is done using the configured salt value

### API Key Security

- API keys are generated using 32 bytes of random data, encoded with base64
- API keys should be treated with the same security as passwords
- API keys can be used to authenticate with the REST API

Sources: [src/manage_users.py:93-98](), [src/web_interface/security/authentication.py:66-68](), [src/web_interface/security/user_role_db_interface.py:12-19]()

## System Status Integration

The user management system affects what information is visible in system status displays. Users with appropriate roles can see more detailed information about system health and running analyses.

Sources: [src/web_interface/templates/system_health.html:122-123](), [src/web_interface/static/js/system_health.js:1-274]()

---

# Page: Roles and Privileges

# Roles and Privileges

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/manage_users.py](src/manage_users.py)
- [src/test/integration/web_interface/test_filter.py](src/test/integration/web_interface/test_filter.py)
- [src/test/unit/test_manage_users.py](src/test/unit/test_manage_users.py)
- [src/test/unit/web_interface/security/test_user_role_db_interface.py](src/test/unit/web_interface/security/test_user_role_db_interface.py)
- [src/web_interface/components/component_base.py](src/web_interface/components/component_base.py)
- [src/web_interface/frontend_main.py](src/web_interface/frontend_main.py)
- [src/web_interface/security/authentication.py](src/web_interface/security/authentication.py)
- [src/web_interface/security/decorator.py](src/web_interface/security/decorator.py)
- [src/web_interface/security/privileges.py](src/web_interface/security/privileges.py)
- [src/web_interface/security/user_role_db_interface.py](src/web_interface/security/user_role_db_interface.py)
- [src/web_interface/static/js/show_analysis_summary.js](src/web_interface/static/js/show_analysis_summary.js)
- [src/web_interface/templates/generic_view/tags.html](src/web_interface/templates/generic_view/tags.html)
- [src/web_interface/templates/summary.html](src/web_interface/templates/summary.html)

</details>



This document describes FACT's role-based access control (RBAC) system, which enforces security through a hierarchical role structure and a fine-grained privilege system. The system defines 5 user roles and 13 distinct privileges that determine what actions users can perform.

For information about authentication mechanisms (login, API keys), see [Authentication](#8.1). For details on creating and managing users, see [User Management](#8.2).

## Overview

FACT implements access control using a hierarchical role system where each role inherits all privileges of lower-priority roles. The system is defined in [src/web_interface/security/privileges.py:1-24]() and enforced through decorators and runtime checks throughout the web interface.

### Role Hierarchy

The system defines 5 roles in descending order of privileges:

```mermaid
graph TB
    superuser["superuser<br/>(ROLES[0])"]
    senior_analyst["senior_analyst<br/>(ROLES[1])"]
    analyst["analyst<br/>(ROLES[2])"]
    guest_analyst["guest_analyst<br/>(ROLES[3])"]
    guest["guest<br/>(ROLES[4])"]
    
    superuser -->|"inherits all privileges from"| senior_analyst
    senior_analyst -->|"inherits all privileges from"| analyst
    analyst -->|"inherits all privileges from"| guest_analyst
    guest_analyst -->|"inherits all privileges from"| guest
    
    superuser -.->|"exclusive access"| delete_priv["delete<br/>manage_users<br/>view_logs"]
    senior_analyst -.->|"exclusive access"| senior_priv["submit_analysis<br/>cancel_analysis<br/>download"]
    analyst -.->|"exclusive access"| analyst_priv["comment<br/>compare<br/>advanced_search<br/>pattern_search"]
    guest_analyst -.->|"exclusive access"| guest_analyst_priv["basic_search<br/>view_analysis"]
    guest -.->|"exclusive access"| guest_priv["status"]
```

**Sources:** [src/web_interface/security/privileges.py:1-2](), [src/web_interface/security/privileges.py:3-18]()

## Role Definitions

### ROLES Constant

The `ROLES` list defines all available roles in the system:

| Index | Role Name | Description |
|-------|-----------|-------------|
| 0 | `superuser` | Full system access including destructive operations |
| 1 | `senior_analyst` | Can submit analyses and download firmware |
| 2 | `analyst` | Can perform searches and comparisons |
| 3 | `guest_analyst` | Can view analyses and perform basic searches |
| 4 | `guest` | Minimal access, can only view system status |

New users are automatically assigned the `guest` role by default ([src/manage_users.py:100]()).

**Sources:** [src/web_interface/security/privileges.py:1](), [src/manage_users.py:100]()

## Privilege System

### PRIVILEGES Mapping

The `PRIVILEGES` dictionary maps each privilege to the list of roles that have access to it. The system enforces 13 distinct privileges:

```mermaid
graph LR
    subgraph "Administrative Privileges"
        delete["delete"]
        manage_users["manage_users"]
        view_logs["view_logs"]
    end
    
    subgraph "Analysis Operations"
        submit["submit_analysis"]
        cancel["cancel_analysis"]
        download["download"]
        view["view_analysis"]
    end
    
    subgraph "Search Operations"
        advanced["advanced_search"]
        pattern["pattern_search"]
        basic["basic_search"]
    end
    
    subgraph "General Operations"
        compare["compare"]
        comment["comment"]
        view_profile["view_profile"]
        status["status"]
    end
    
    superuser_role["superuser"] --> delete & manage_users & view_logs
    superuser_role --> submit & cancel & download
    superuser_role --> advanced & pattern & basic
    superuser_role --> compare & comment & view_profile & status
    
    senior_role["senior_analyst"] --> submit & cancel & download
    senior_role --> advanced & pattern & basic
    senior_role --> compare & comment & view_profile & status
    
    analyst_role["analyst"] --> advanced & pattern & basic
    analyst_role --> compare & comment & view_profile & status
    
    guest_analyst_role["guest_analyst"] --> basic & view & status
    
    guest_role["guest"] --> status
```

**Sources:** [src/web_interface/security/privileges.py:3-18]()

### Privilege Categories

#### Administrative Privileges

These privileges are restricted to `superuser` only:

- **`delete`**: Delete firmware objects and analyses from the system
- **`manage_users`**: Create, delete, and modify user accounts and roles
- **`view_logs`**: Access system logs and debugging information

#### Analysis Privileges

- **`submit_analysis`**: Upload firmware for analysis (requires `senior_analyst` or `superuser`)
- **`cancel_analysis`**: Cancel running analysis tasks (requires `senior_analyst` or `superuser`)
- **`download`**: Download firmware binaries and analysis artifacts (requires `senior_analyst` or `superuser`)
- **`view_analysis`**: View analysis results (requires `guest_analyst` or higher)

#### Search Privileges

- **`advanced_search`**: Use complex query syntax and filters (requires `analyst` or higher)
- **`pattern_search`**: Execute YARA-based binary pattern searches (requires `analyst` or higher)
- **`basic_search`**: Perform simple keyword searches (requires `guest_analyst` or higher)

#### General Privileges

- **`compare`**: Compare multiple firmware images (requires `analyst` or higher)
- **`comment`**: Add comments to firmware objects (requires `analyst` or higher)
- **`view_profile`**: View user profile information (requires `analyst` or higher)
- **`status`**: View system health status (available to all users including `guest`)

**Sources:** [src/web_interface/security/privileges.py:3-18]()

### Validation Check

The privileges module includes a validation check that ensures all roles referenced in the `PRIVILEGES` dictionary exist in the `ROLES` list. This check runs at import time and raises a `RuntimeError` if any typos or inconsistencies are detected:

```python
for privilege in PRIVILEGES:
    for role in PRIVILEGES[privilege]:
        if role not in ROLES:
            raise RuntimeError('typo or error in privilege definition')
```

**Sources:** [src/web_interface/security/privileges.py:20-23]()

## Privilege Enforcement

### Runtime Privilege Checking

The `user_has_privilege()` function provides runtime privilege checking throughout the application:

```mermaid
graph TB
    check_fn["user_has_privilege(user, privilege)"]
    
    check_disabled{"authentication<br/>disabled?"}
    check_anon{"user is<br/>AnonymousUser?"}
    check_roles{"user has any<br/>role in<br/>PRIVILEGES[privilege]?"}
    
    check_fn --> check_disabled
    check_disabled -->|"True"| return_true["return True"]
    check_disabled -->|"False"| check_anon
    check_anon -->|"True"| return_true
    check_anon -->|"False"| check_roles
    check_roles -->|"True"| return_true
    check_roles -->|"False"| return_false["return False"]
```

The function is implemented in [src/web_interface/security/authentication.py:76-77]():

```python
def user_has_privilege(user, privilege='delete'):
    return _auth_is_disabled(user) or any(user.has_role(role) for role in PRIVILEGES[privilege])
```

This function:
1. Returns `True` if authentication is disabled (for development environments)
2. Checks if the user has any role that grants the requested privilege
3. Uses the `PRIVILEGES` dictionary to determine which roles have access

**Sources:** [src/web_interface/security/authentication.py:71-77]()

### Route Protection with Decorators

The `@roles_accepted()` decorator protects routes by enforcing role requirements:

```mermaid
graph TB
    decorator["@roles_accepted(*roles)"]
    wrapper["wrapper function"]
    decorated["decorated_view(*args, **kwargs)"]
    
    check_auth{"config.frontend<br/>.authentication<br/>.enabled?"}
    check_no_role{"no_role_needed<br/>parameter?"}
    
    decorator --> wrapper
    wrapper --> decorated
    decorated --> check_auth
    check_auth -->|"False"| execute["execute fn()"]
    check_auth -->|"True"| check_no_role
    check_no_role -->|"True"| execute
    check_no_role -->|"False"| flask_security["original_decorator<br/>(Flask-Security)"]
    flask_security --> verify["verify user has<br/>one of required roles"]
    verify -->|"authorized"| execute
    verify -->|"unauthorized"| abort_403["abort with 403"]
```

The decorator is defined in [src/web_interface/security/decorator.py:8-18]():

```python
def roles_accepted(*roles, no_role_needed: bool = False):
    def wrapper(fn):
        @wraps(fn)
        def decorated_view(*args, **kwargs):
            if not config.frontend.authentication.enabled or no_role_needed:
                return fn(*args, **kwargs)
            return original_decorator(*roles)(fn)(*args, **kwargs)
        return decorated_view
    return wrapper
```

This wrapper:
1. Checks if authentication is enabled in the configuration
2. Allows bypassing checks with the `no_role_needed` parameter
3. Delegates to Flask-Security's original `@roles_accepted()` decorator when authentication is enabled

**Sources:** [src/web_interface/security/decorator.py:8-18]()

### Usage Example

Route handlers use the decorator to specify required roles:

```python
@roles_accepted('superuser', 'senior_analyst')
def submit_firmware():
    # Only superusers and senior_analysts can access this route
    pass
```

For runtime checks within a function:

```python
if user_has_privilege(current_user, 'delete'):
    # Allow deletion
    pass
```

**Sources:** [src/web_interface/security/decorator.py:1-18](), [src/web_interface/security/authentication.py:76-77]()

## Database Layer

### User and Role Models

The user and role data is stored in SQLAlchemy models created by `create_user_datastore()`:

```mermaid
classDiagram
    class User {
        +Integer id
        +String api_key
        +String email
        +String password
        +Boolean active
        +DateTime confirmed_at
        +String fs_uniquifier
        +roles: relationship
        +has_role(role) bool
    }
    
    class Role {
        +Integer id
        +String name
        +String description
        +users: relationship
    }
    
    class roles_users {
        +Integer user_id
        +Integer role_id
    }
    
    User "many" -- "many" Role : roles_users
```

The many-to-many relationship between users and roles is established through the `roles_users` association table defined in [src/web_interface/security/authentication.py:31-35]().

**Sources:** [src/web_interface/security/authentication.py:30-52]()

### UserRoleDbInterface

The `UserRoleDbInterface` class extends Flask-Security's `SQLAlchemyUserDatastore` with additional methods:

| Method | Description |
|--------|-------------|
| `list_users()` | Return all user objects |
| `list_roles()` | Return all role objects |
| `password_is_correct(user_name, password)` | Verify password matches hash |
| `change_password(user_name, password)` | Update user password with new hash |
| `user_exists(user_name)` | Check if user exists |
| `role_exists(role)` | Check if role exists |

These methods are implemented in [src/web_interface/security/user_role_db_interface.py:6-27]() and used by both the CLI tool and web interface for user management operations.

**Sources:** [src/web_interface/security/user_role_db_interface.py:1-28]()

## User Management

### Command-Line Interface

The `manage_users.py` script provides a CLI for managing users and roles. The `Actions` class defines the available operations:

```mermaid
graph TB
    Actions["Actions class"]
    
    subgraph "User Operations"
        create_user["create_user()"]
        delete_user["delete_user()"]
        list_users["list_all_users()"]
        get_apikey["get_apikey_for_user()"]
    end
    
    subgraph "Role Operations"
        create_role["create_role()"]
        add_role["add_role_to_user()"]
        remove_role["remove_role_from_user()"]
    end
    
    subgraph "Helper Operations"
        help["help()"]
        exit["exit()"]
    end
    
    Actions --> create_user & delete_user & list_users & get_apikey
    Actions --> create_role & add_role & remove_role
    Actions --> help & exit
    
    create_user -->|"assigns default role"| guest_role["'guest' role"]
    add_role -->|"validates"| role_exists{"role exists?"}
    add_role -->|"validates"| user_exists{"user exists?"}
```

The CLI uses `PromptSession` with auto-completion and validation to guide users through each operation ([src/manage_users.py:51-186]()).

**Sources:** [src/manage_users.py:51-186](), [src/manage_users.py:199-227]()

### Role Initialization

When the user management system starts, it automatically creates any missing roles from the `ROLES` list:

```python
def initialise_roles(app, interface, db):
    for role in ROLES:
        if not interface.find_role(role):
            with app.app_context():
                interface.create_role(name=role)
                db.session.commit()
```

This ensures all predefined roles exist in the database ([src/manage_users.py:191-196]()).

**Sources:** [src/manage_users.py:191-196]()

### Web-Based Management

The `UserManagementRoutes` component provides web-based user management for users with the `manage_users` privilege (superusers only). This component is initialized in [src/web_interface/frontend_main.py:46]() and inherits from `ComponentBase` to register its routes.

**Sources:** [src/web_interface/frontend_main.py:46](), [src/web_interface/components/component_base.py:49-72]()

## Integration with Flask-Security

The authentication system integrates with Flask-Security through the `add_flask_security_to_app()` function:

```mermaid
graph TB
    add_func["add_flask_security_to_app(app)"]
    
    create_db["create SQLAlchemy db"]
    create_datastore["create UserRoleDbInterface"]
    create_security["create Flask-Security instance"]
    add_apikey["add API key handler"]
    
    add_func --> create_db
    create_db --> create_datastore
    create_datastore --> create_security
    create_security --> add_apikey
    
    add_apikey --> request_loader["@security.login_manager<br/>.request_loader"]
    request_loader --> check_header["check Authorization header"]
    check_header -->|"valid API key"| return_user["return User object"]
    check_header -->|"no/invalid key"| return_none["return None"]
```

The function performs these steps ([src/web_interface/security/authentication.py:15-27]()):

1. Creates a SQLAlchemy database instance
2. Creates the `UserRoleDbInterface` with User and Role models
3. Initializes Flask-Security with a custom login form
4. Adds an API key authentication handler via `@request_loader`

The API key handler checks the `Authorization` HTTP header and authenticates users without requiring session-based login ([src/web_interface/security/authentication.py:55-63]()).

**Sources:** [src/web_interface/security/authentication.py:15-68]()

## Configuration

Authentication can be disabled for development or testing by setting the configuration option:

```toml
[frontend.authentication]
enabled = false
```

When authentication is disabled:
- All routes become accessible without login
- `user_has_privilege()` returns `True` for all checks
- The `@roles_accepted()` decorator allows all requests through

This behavior is implemented in both the decorator ([src/web_interface/security/decorator.py:12]()) and the privilege check function ([src/web_interface/security/authentication.py:76]()).

**Sources:** [src/web_interface/security/decorator.py:12](), [src/web_interface/security/authentication.py:76]()

---

# Page: REST API

# REST API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test/acceptance/test_io_routes.py](src/test/acceptance/test_io_routes.py)
- [src/test/unit/web_interface/test_app_compare.py](src/test/unit/web_interface/test_app_compare.py)
- [src/test/unit/web_interface/test_app_comparison_text_files.py](src/test/unit/web_interface/test_app_comparison_text_files.py)
- [src/web_interface/components/ajax_routes.py](src/web_interface/components/ajax_routes.py)
- [src/web_interface/components/compare_routes.py](src/web_interface/components/compare_routes.py)
- [src/web_interface/components/database_routes.py](src/web_interface/components/database_routes.py)
- [src/web_interface/components/io_routes.py](src/web_interface/components/io_routes.py)
- [src/web_interface/components/miscellaneous_routes.py](src/web_interface/components/miscellaneous_routes.py)
- [src/web_interface/components/statistic_routes.py](src/web_interface/components/statistic_routes.py)

</details>



## Purpose and Scope

The REST API provides programmatic access to FACT's firmware analysis functionality through HTTP endpoints. This document covers API endpoints, authentication mechanisms, route organization, and common usage patterns.

For information about the web-based user interface that shares many of the same routes, see [Web Interface](#4). For details about user authentication and authorization, see [Security and User Management](#8). For the underlying database query mechanisms, see [Query System](#6.3).

## API Architecture

The REST API is implemented as part of the Frontend Service using Flask. All API routes are organized into component classes that inherit from `ComponentBase`, providing a consistent structure for route registration, database access, and inter-service communication.

### Component-Based Route Organization

```mermaid
graph TB
    subgraph "Flask Application"
        FlaskApp["Flask App<br/>create_app()"]
    end
    
    subgraph "Route Components"
        ComponentBase["ComponentBase<br/>Base class for routes"]
        
        DatabaseRoutes["DatabaseRoutes<br/>/database/*"]
        IORoutes["IORoutes<br/>/upload, /download/*"]
        AnalysisRoutes["AnalysisRoutes<br/>/analysis/*"]
        CompareRoutes["CompareRoutes<br/>/compare/*"]
        AjaxRoutes["AjaxRoutes<br/>/ajax_*"]
        StatisticRoutes["StatisticRoutes<br/>/statistic, /system_health"]
        MiscRoutes["MiscellaneousRoutes<br/>/, /comment, /admin/*"]
        
        ComponentBase --> DatabaseRoutes
        ComponentBase --> IORoutes
        ComponentBase --> AnalysisRoutes
        ComponentBase --> CompareRoutes
        ComponentBase --> AjaxRoutes
        ComponentBase --> StatisticRoutes
        ComponentBase --> MiscRoutes
    end
    
    subgraph "Route Registration"
        AppRoute["@AppRoute decorator<br/>Registers Flask routes"]
        RolesAccepted["@roles_accepted decorator<br/>Enforces privileges"]
    end
    
    subgraph "Backend Communication"
        InterCom["InterComFrontEndBinding<br/>Redis-based messaging"]
        DbInterfaces["Database Interfaces<br/>FrontEndDbInterface, etc."]
    end
    
    FlaskApp --> DatabaseRoutes
    FlaskApp --> IORoutes
    FlaskApp --> AnalysisRoutes
    FlaskApp --> CompareRoutes
    FlaskApp --> AjaxRoutes
    FlaskApp --> StatisticRoutes
    FlaskApp --> MiscRoutes
    
    AppRoute --> DatabaseRoutes
    AppRoute --> IORoutes
    AppRoute --> AnalysisRoutes
    AppRoute --> CompareRoutes
    AppRoute --> AjaxRoutes
    AppRoute --> StatisticRoutes
    AppRoute --> MiscRoutes
    
    RolesAccepted --> DatabaseRoutes
    RolesAccepted --> IORoutes
    RolesAccepted --> AnalysisRoutes
    RolesAccepted --> CompareRoutes
    RolesAccepted --> AjaxRoutes
    RolesAccepted --> StatisticRoutes
    RolesAccepted --> MiscRoutes
    
    DatabaseRoutes --> InterCom
    IORoutes --> InterCom
    DatabaseRoutes --> DbInterfaces
    IORoutes --> DbInterfaces
```

**Route Registration Pattern**: Each route is defined using the `@AppRoute` decorator which specifies the URL path and HTTP method (GET or POST). The `@roles_accepted` decorator enforces role-based access control before the route handler executes.

Sources: [src/web_interface/components/database_routes.py:48-427](), [src/web_interface/components/ajax_routes.py:27-157](), [src/web_interface/components/compare_routes.py:28-239](), [src/web_interface/components/io_routes.py:24-146](), [src/web_interface/components/miscellaneous_routes.py:22-125](), [src/web_interface/components/statistic_routes.py:11-78]()

### Route Definition Pattern

Routes in FACT follow a consistent pattern:

```python
@roles_accepted(*PRIVILEGES['privilege_name'])
@AppRoute('/path/<parameter>', GET)
def route_handler(self, parameter):
    # Route implementation
    return response
```

The decorators are applied in order:
1. `@roles_accepted` - Validates user has required privileges
2. `@AppRoute` - Registers the route with Flask and specifies HTTP method

Sources: [src/web_interface/components/database_routes.py:66-68](), [src/web_interface/components/io_routes.py:27-28](), [src/web_interface/components/ajax_routes.py:28-29]()

## Authentication and Authorization

### Authentication Methods

FACT supports two authentication mechanisms for API access:

1. **API Key Authentication**: Clients include an API key in the `Authorization` HTTP header
2. **Session-Based Authentication**: Form-based login that establishes a session cookie

### Authorization with Privileges

Every API endpoint is protected by the `@roles_accepted` decorator, which checks whether the authenticated user has the required privilege. There are 13 privilege types defined in `PRIVILEGES`:

| Privilege Category | Specific Privileges | Example Endpoints |
|-------------------|-------------------|-------------------|
| Search | `basic_search`, `advanced_search`, `pattern_search` | `/database/browse`, `/database/advanced_search`, `/database/binary_search` |
| Analysis | `view_analysis`, `submit_analysis`, `cancel_analysis` | `/analysis/<uid>`, `/upload`, `/ajax/cancel_analysis/<root_uid>` |
| Download | `download` | `/download/<uid>`, `/tar-download/<uid>`, `/pdf-download/<uid>` |
| Compare | `compare` | `/compare/<compare_id>`, `/comparison/text_files` |
| Administrative | `delete`, `manage_users`, `view_logs` | `/admin/delete/<uid>`, `/admin/logs` |
| General | `status`, `comment`, `view_profile` | `/system_health`, `/comment/<uid>` |

Sources: [src/web_interface/components/database_routes.py:66](), [src/web_interface/components/io_routes.py:27](), [src/web_interface/components/ajax_routes.py:28](), [src/web_interface/components/compare_routes.py:32](), [src/web_interface/components/miscellaneous_routes.py:52]()

## API Endpoint Categories

### Database Search and Browse Operations

The `DatabaseRoutes` component provides endpoints for searching and browsing firmware objects in the database.

```mermaid
graph LR
    subgraph "Database Search Endpoints"
        Browse["/database/browse<br/>GET - Browse firmware"]
        BasicSearch["/database/search<br/>POST - Basic search"]
        AdvancedSearch["/database/advanced_search<br/>POST - Advanced search"]
        BinarySearch["/database/binary_search<br/>POST - YARA pattern search"]
        GraphQL["/database/graphql<br/>POST - GraphQL search"]
        QuickSearch["/database/quick_search<br/>GET - Quick search"]
        BrowseHistory["/database/browse_binary_search_history<br/>GET - Search history"]
    end
    
    subgraph "Search Flow"
        Query["Query Parameters"]
        FrontEndDbInterface["FrontEndDbInterface<br/>generic_search()"]
        Results["Paginated Results"]
    end
    
    Browse --> Query
    BasicSearch --> Query
    AdvancedSearch --> Query
    BinarySearch --> Query
    GraphQL --> Query
    QuickSearch --> Query
    
    Query --> FrontEndDbInterface
    FrontEndDbInterface --> Results
```

**Browse Endpoint**: The `/database/browse` endpoint [src/web_interface/components/database_routes.py:67-127]() accepts a JSON query parameter and returns paginated results. It supports:
- Generic search queries (MongoDB-style syntax)
- GraphQL queries via Hasura integration
- Binary search results (YARA pattern matches)
- Firmware-only or file-inclusive filtering
- Inverted queries (files NOT in specified firmware)

**Basic Search**: The `/database/search` endpoint [src/web_interface/components/database_routes.py:236-239]() builds a query from form parameters including `device_class`, `vendor`, `file_name`, `device_name`, `version`, `release_date`, `hash_value`, and `tags`.

**Advanced Search**: The `/database/advanced_search` endpoint [src/web_interface/components/database_routes.py:253-265]() accepts a raw JSON query with MongoDB-style operators like `$in`, `$like`, `$regex`, `$or`, and `$overlap`.

**Binary Search (YARA)**: The `/database/binary_search` endpoint [src/web_interface/components/database_routes.py:273-290]() accepts YARA rules (as file upload or textarea) and performs pattern matching across firmware binaries. Results are cached with a unique request ID.

**GraphQL Search**: The `/database/graphql` endpoints [src/web_interface/components/database_routes.py:361-394]() provide a proxy to the Hasura GraphQL engine, allowing complex queries with joins and nested filters.

**Quick Search**: The `/database/quick_search` endpoint [src/web_interface/components/database_routes.py:344-358]() performs a multi-field search across `device_name`, `vendor`, `file_name`, `sha256`, and `firmware_tags`.

Sources: [src/web_interface/components/database_routes.py:48-427]()

### Upload and Download Operations

The `IORoutes` component handles firmware upload and various download formats.

```mermaid
graph TB
    subgraph "Upload"
        PostUpload["/upload<br/>POST - Upload firmware"]
        GetUpload["/upload<br/>GET - Upload form"]
        
        PostUpload --> CreateTask["create_analysis_task()<br/>Parse form data"]
        CreateTask --> InterCom["InterComFrontEndBinding<br/>add_analysis_task()"]
    end
    
    subgraph "Download Formats"
        DownloadBinary["/download/&lt;uid&gt;<br/>GET - Raw binary"]
        DownloadTar["/tar-download/&lt;uid&gt;<br/>GET - TAR archive"]
        DownloadPDF["/pdf-download/&lt;uid&gt;<br/>GET - Analysis report PDF"]
        DownloadIDA["/ida-download/&lt;compare_id&gt;<br/>GET - IDA database"]
        RadareView["/radare-view/&lt;uid&gt;<br/>GET - Radare2 web view"]
        
        DownloadBinary --> GetBinary["InterCom<br/>get_binary_and_filename()"]
        DownloadTar --> GetRepacked["InterCom<br/>get_repacked_binary_and_file_name()"]
        DownloadPDF --> BuildPDF["build_pdf_report()<br/>Generate PDF"]
        DownloadIDA --> ComparisonDB["ComparisonDbInterface<br/>get_comparison_result()"]
        RadareView --> Radare2["Radare2 Docker Service<br/>POST /v1/retrieve"]
    end
```

**Upload**: The `/upload` POST endpoint [src/web_interface/components/io_routes.py:28-38]() accepts multipart form data containing:
- Binary file
- Metadata: `device_name`, `vendor`, `device_class`, `version`, `release_date`, `tags`
- Analysis configuration: selected plugins, unpacking depth, optional parameters

The endpoint creates an analysis task and submits it via InterCom for backend processing.

**Binary Download**: The `/download/<uid>` endpoint [src/web_interface/components/io_routes.py:63-65]() retrieves the raw binary for a given UID with appropriate MIME type detection.

**TAR Download**: The `/tar-download/<uid>` endpoint [src/web_interface/components/io_routes.py:68-70]() packages the firmware and all extracted files into a TAR archive.

**PDF Report**: The `/pdf-download/<uid>` endpoint [src/web_interface/components/io_routes.py:126-145]() generates a comprehensive analysis report in PDF format using the `build_pdf_report` function.

**Radare2 View**: The `/radare-view/<uid>` endpoint [src/web_interface/components/io_routes.py:105-123]() uploads the binary to a Radare2 Docker service and redirects to the web-based disassembler interface.

**IDA Download**: The `/ida-download/<compare_id>` endpoint [src/web_interface/components/io_routes.py:93-102]() retrieves IDA Pro database files generated by the `Ida_Diff_Highlighting` comparison plugin.

Sources: [src/web_interface/components/io_routes.py:24-146]()

### AJAX Endpoints for Dynamic Content

The `AjaxRoutes` component provides JSON endpoints for dynamic content loading in the web interface, but these can also be used programmatically.

```mermaid
graph TB
    subgraph "File Tree Operations"
        GetChildren["/ajax_tree/&lt;uid&gt;/&lt;root_uid&gt;<br/>GET - File tree children"]
        GetRoot["/ajax_root/&lt;uid&gt;/&lt;root_uid&gt;<br/>GET - File tree root"]
        GetCommonFiles["/compare/ajax_common_files/&lt;compare_id&gt;/&lt;feature_id&gt;<br/>GET - Common files"]
        
        GetChildren --> FileTreeNodes["generate_file_tree_nodes_for_uid_list()"]
        GetRoot --> FileTreeLevel["generate_file_tree_level()"]
        FileTreeNodes --> JsTree["convert_to_jstree_node()"]
        FileTreeLevel --> JsTree
        JsTree --> JSONResponse["JSON Response"]
    end
    
    subgraph "Binary Preview"
        GetBinary["/ajax_get_binary/&lt;mime_type&gt;/&lt;uid&gt;<br/>GET - Binary preview"]
        GetHex["/ajax_get_hex_preview/&lt;uid&gt;/&lt;offset&gt;/&lt;length&gt;<br/>GET - Hex dump"]
        
        GetBinary --> InterComBinary["InterCom<br/>get_binary_and_filename()"]
        GetHex --> InterComPeek["InterCom<br/>peek_in_binary()"]
        InterComBinary --> HTMLPreview["HTML Preview<br/>(text/image)"]
        InterComPeek --> HexDump["preview_data_as_hex()"]
    end
    
    subgraph "Analysis Data"
        GetSummary["/ajax_get_summary/&lt;uid&gt;/&lt;selected_analysis&gt;<br/>GET - Analysis summary"]
        GetSummary --> SummaryAgg["get_summary()<br/>Aggregate included files"]
    end
```

**File Tree Children**: The `/ajax_tree/<uid>/<root_uid>` endpoint [src/web_interface/components/ajax_routes.py:29-36]() returns child nodes for a file in the file tree as JSON. Used for lazy-loading file trees in the UI.

**Binary Preview**: The `/ajax_get_binary/<mime_type>/<uid>` endpoint [src/web_interface/components/ajax_routes.py:95-107]() returns an HTML preview of the binary:
- Text files: wrapped in `<pre>` tags with HTML escaping
- Image files: embedded as base64 data URIs
- Other files: returns None

**Hex Preview**: The `/ajax_get_hex_preview/<uid>/<offset>/<length>` endpoint [src/web_interface/components/ajax_routes.py:110-114]() retrieves a partial binary slice and returns a formatted hex dump starting at the specified offset.

**Summary Aggregation**: The `/ajax_get_summary/<uid>/<selected_analysis>` endpoint [src/web_interface/components/ajax_routes.py:117-128]() aggregates analysis results across all included files for a specific plugin.

Sources: [src/web_interface/components/ajax_routes.py:27-157]()

### System Status and Monitoring

```mermaid
graph LR
    subgraph "Status Endpoints"
        SystemStats["/ajax/stats/system<br/>GET - CPU & analysis count"]
        SystemHealth["/ajax/system_health<br/>GET - Component health"]
        CancelAnalysis["/ajax/cancel_analysis/&lt;root_uid&gt;<br/>GET - Cancel analysis"]
    end
    
    subgraph "Statistics Pages"
        Statistics["/statistic<br/>GET - System statistics"]
        SystemHealthPage["/system_health<br/>GET - Health dashboard"]
        Plugins["/plugins<br/>GET - Plugin information"]
    end
    
    subgraph "Data Sources"
        StatsViewer["StatsDbViewer<br/>get_statistic()"]
        AnalysisStatus["AnalysisStatus<br/>get_analysis_status()"]
        PluginInfo["InterCom<br/>get_available_analysis_plugins()"]
    end
    
    SystemStats --> StatsViewer
    SystemHealth --> StatsViewer
    SystemHealth --> AnalysisStatus
    SystemHealthPage --> AnalysisStatus
    Statistics --> StatsViewer
    Plugins --> PluginInfo
```

**System Stats**: The `/ajax/stats/system` endpoint [src/web_interface/components/ajax_routes.py:131-141]() returns JSON containing:
- `backend_cpu_percentage`: Backend CPU utilization
- `number_of_running_analyses`: Count of currently running analysis tasks

**System Health**: The `/ajax/system_health` endpoint [src/web_interface/components/ajax_routes.py:144-149]() returns comprehensive health status including:
- `systemHealth`: Status of backend, frontend, and database components
- `analysisStatus`: Current analysis tasks and queue depths

**Cancel Analysis**: The `/ajax/cancel_analysis/<root_uid>` endpoint [src/web_interface/components/ajax_routes.py:152-156]() sends a cancellation request for the specified firmware analysis via InterCom.

**Statistics Page**: The `/statistic` endpoint [src/web_interface/components/statistic_routes.py:13-27]() returns aggregated statistics for firmware meta-data, file types, crypto material, unpacking, architecture, vulnerabilities, etc. Supports filtering by device class and vendor.

**System Health Dashboard**: The `/system_health` endpoint [src/web_interface/components/statistic_routes.py:30-34]() displays real-time health metrics for all system components.

**Plugin Information**: The `/plugins` endpoint [src/web_interface/components/statistic_routes.py:37-41]() lists all available analysis plugins with their metadata.

Sources: [src/web_interface/components/ajax_routes.py:131-156](), [src/web_interface/components/statistic_routes.py:11-78]()

### Comparison Operations

The `CompareRoutes` component handles firmware comparison workflows.

```mermaid
graph TB
    subgraph "Comparison Workflow"
        AddToBasket["/comparison/add/&lt;uid&gt;<br/>GET - Add to comparison basket"]
        RemoveFromBasket["/comparison/remove/&lt;analysis_uid&gt;/&lt;compare_uid&gt;<br/>GET - Remove from basket"]
        RemoveAll["/comparison/remove_all/&lt;analysis_uid&gt;<br/>GET - Clear basket"]
        StartCompare["/compare<br/>GET - Start comparison"]
        ShowResult["/compare/&lt;compare_id&gt;<br/>GET - View results"]
        
        AddToBasket --> Session["Flask Session<br/>uids_for_comparison"]
        RemoveFromBasket --> Session
        RemoveAll --> Session
        Session --> StartCompare
        StartCompare --> InterComCompare["InterCom<br/>add_compare_task()"]
        InterComCompare --> ComparisonDB["ComparisonDbInterface<br/>get_comparison_result()"]
        ComparisonDB --> ShowResult
    end
    
    subgraph "Text File Comparison"
        StartTextCompare["/comparison/text_files<br/>GET - Start text diff"]
        ShowTextDiff["/comparison/text_files/&lt;uid_1&gt;/&lt;uid_2&gt;<br/>GET - Show diff"]
        
        StartTextCompare --> Session
        ShowTextDiff --> InterComDiff["InterCom<br/>get_file_diff()"]
    end
    
    subgraph "Browse Comparisons"
        BrowseCompare["/database/browse_compare<br/>GET - List comparisons"]
        BrowseCompare --> PageResults["page_comparison_results()"]
    end
```

**Comparison Basket**: The comparison workflow uses Flask session storage to maintain a basket of UIDs selected for comparison:
- `/comparison/add/<uid>` [src/web_interface/components/compare_routes.py:127-133]() - Add UID to basket
- `/comparison/remove/<analysis_uid>/<compare_uid>` [src/web_interface/components/compare_routes.py:136-143]() - Remove specific UID
- `/comparison/remove_all/<analysis_uid>` [src/web_interface/components/compare_routes.py:146-152]() - Clear basket

**Start Comparison**: The `/compare` endpoint [src/web_interface/components/compare_routes.py:77-95]() retrieves UIDs from the session, creates a `comparison_id` (semicolon-separated UID list), and submits a comparison task to the backend. Supports `force_recompare` parameter to bypass cache.

**View Results**: The `/compare/<compare_id>` endpoint [src/web_interface/components/compare_routes.py:33-53]() displays comparison results including general metadata differences and plugin-specific comparisons (e.g., File Coverage, Binary Diff).

**Text File Diff**: The `/comparison/text_files` endpoint [src/web_interface/components/compare_routes.py:155-167]() initiates text file comparison for exactly 2 UIDs from the basket. The actual diff is displayed at `/comparison/text_files/<uid_1>/<uid_2>` [src/web_interface/components/compare_routes.py:172-196]().

**Browse Comparisons**: The `/database/browse_compare` endpoint [src/web_interface/components/compare_routes.py:104-124]() lists all stored comparison results with pagination.

Sources: [src/web_interface/components/compare_routes.py:28-239]()

### Administrative Operations

Administrative endpoints require elevated privileges (typically `delete`, `manage_users`, or `view_logs`).

```mermaid
graph LR
    subgraph "Comment Management"
        PostComment["/comment/&lt;uid&gt;<br/>POST - Add comment"]
        DeleteComment["/admin/delete_comment/&lt;uid&gt;/&lt;timestamp&gt;<br/>GET - Delete comment"]
        
        PostComment --> EditingDB["EditingDbInterface<br/>add_comment_to_object()"]
        DeleteComment --> EditingDBDel["EditingDbInterface<br/>delete_comment()"]
    end
    
    subgraph "Firmware Management"
        DeleteFirmware["/admin/delete/&lt;uid&gt;<br/>GET - Delete firmware"]
        MissingAnalyses["/admin/missing_analyses<br/>GET - Find missing/failed"]
        
        DeleteFirmware --> AdminDB["AdminDbInterface<br/>delete_firmware()"]
        MissingAnalyses --> FindMissing["find_missing_analyses()<br/>find_failed_analyses()"]
    end
    
    subgraph "System Monitoring"
        ViewLogs["/admin/logs<br/>GET - View logs"]
        
        ViewLogs --> BackendLogs["InterCom<br/>get_backend_logs()"]
        ViewLogs --> FrontendLogs["Read frontend log file"]
    end
```

**Comment Operations**: 
- POST `/comment/<uid>` [src/web_interface/components/miscellaneous_routes.py:53-59]() - Add a comment with author, timestamp, and plugin context
- GET `/admin/delete_comment/<uid>/<timestamp>` [src/web_interface/components/miscellaneous_routes.py:62-65]() - Delete a comment (requires `delete` privilege)

**Firmware Deletion**: GET `/admin/delete/<uid>` [src/web_interface/components/miscellaneous_routes.py:68-75]() deletes a firmware and all associated data including virtual file paths and extracted files. Returns counts of deleted entries.

**Missing Analyses**: GET `/admin/missing_analyses` [src/web_interface/components/miscellaneous_routes.py:78-106]() identifies files with missing or failed analysis results, useful for troubleshooting.

**Log Viewing**: GET `/admin/logs` [src/web_interface/components/miscellaneous_routes.py:109-119]() displays the last 100 lines of backend and frontend logs (requires `view_logs` privilege).

Sources: [src/web_interface/components/miscellaneous_routes.py:22-125]()

## Common Request Patterns

### Pagination

Many endpoints support pagination via query parameters:

```python
page, per_page = extract_pagination_from_request(request)[0:2]
offset = per_page * (page - 1)
limit = per_page
```

Default values:
- `per_page`: 25 (configurable)
- `page`: 1

Example request: `/database/browse?query={}&page=2&per_page=50`

Sources: [src/web_interface/components/database_routes.py:69-70]()

### Error Handling

API endpoints return errors in several ways:

1. **Error Template**: Renders `error.html` with a message
2. **Flash Messages**: Uses Flask's `flash()` for user-facing errors
3. **HTTP Status Codes**: Returns appropriate status codes (404, 400, 500, etc.)
4. **JSON Error Responses**: AJAX endpoints return JSON with error details

Example error handling pattern:
```python
except QueryConversionException as exception:
    error_message = exception.get_message()
    return render_template('error.html', message=error_message)
```

Sources: [src/web_interface/components/database_routes.py:100-106]()

### UID and Root UID Parameters

Most endpoints accept two UID parameters:

- `uid`: The UID of the file object or firmware being accessed
- `root_uid`: The UID of the root firmware object (optional, for context)

The `root_uid` is used to:
- Generate proper virtual file paths
- Provide navigation context in file trees
- Link back to parent firmware in UI

When `root_uid` is not provided, the system queries the database to find the parent firmware: [src/web_interface/components/ajax_routes.py:44-46]()

Sources: [src/web_interface/components/ajax_routes.py:29-36](), [src/web_interface/components/compare_routes.py:127-133]()

## Query Formats and Syntax

### MongoDB-Style Query Syntax

FACT's advanced search uses MongoDB-style query operators that are converted to SQL internally:

| Operator | Description | Example |
|----------|-------------|---------|
| `$in` | Match any value in array | `{"device_class": {"$in": ["Router", "NAS"]}}` |
| `$like` | Partial string match (SQL LIKE) | `{"file_name": {"$like": "kernel"}}` |
| `$regex` | Regular expression match | `{"release_date": {"$regex": "2023-.*"}}` |
| `$or` | Logical OR of multiple conditions | `{"$or": {"sha256": "abc...", "file_name": "test"}}` |
| `$overlap` | Array intersection | `{"firmware_tags": {"$overlap": ["CVE", "backdoor"]}}` |

Example query:
```json
{
  "vendor": {"$in": ["D-Link", "TP-Link"]},
  "device_class": "Router",
  "processed_analysis.file_hashes.sha256": "abc123...",
  "firmware_tags": {"$overlap": ["CVE-2023-1234"]}
}
```

Sources: [src/web_interface/components/database_routes.py:212-226]()

### GraphQL Queries

GraphQL queries are submitted to `/database/graphql` with two components:

1. **where**: GraphQL-style filter conditions
2. **table**: Database table to query (`firmware_entry`, `file_object_entry`, `analysis_entry`)

Example GraphQL where clause:
```json
{
  "vendor": {"_ilike": "%cisco%"},
  "firmware_files_table": {
    "file_object": {
      "analyses": {
        "plugin": {"_eq": "cve_lookup"},
        "result": {"_contains": {"CVE-2023-1234": {}}}
      }
    }
  }
}
```

The GraphQL endpoint proxies requests to Hasura at `/graphql` [src/web_interface/components/database_routes.py:397-426](), adding authentication headers automatically.

Sources: [src/web_interface/components/database_routes.py:361-394]()

### Binary Search (YARA) Rules

YARA rules can be submitted as:
- File upload via `multipart/form-data`
- Text content in `textarea` form field

Example YARA rule:
```yara
rule find_crypto_keys {
    strings:
        $rsa_start = "-----BEGIN RSA PRIVATE KEY-----"
        $ssh_start = "-----BEGIN OPENSSH PRIVATE KEY-----"
    condition:
        any of them
}
```

The backend validates YARA syntax and returns compilation errors if invalid. Pre-compiled YARA rules are not supported.

Sources: [src/web_interface/components/database_routes.py:273-290](), [src/web_interface/components/database_routes.py:293-301]()

## Response Formats

### JSON Responses

AJAX endpoints return JSON responses using Flask's `jsonify()`:

**File Tree Children** [src/web_interface/components/ajax_routes.py:29-36]():
```json
[
  {
    "text": "lib/libc.so.6",
    "id": "abc123...",
    "type": "default",
    "children": true,
    "a_attr": {"href": "/analysis/abc123.../rootuid"}
  },
  ...
]
```

**System Stats** [src/web_interface/components/ajax_routes.py:131-141]():
```json
{
  "backend_cpu_percentage": "15.2%",
  "number_of_running_analyses": 3
}
```

**System Health** [src/web_interface/components/ajax_routes.py:144-149]():
```json
{
  "systemHealth": {
    "backend": {...},
    "frontend": {...},
    "database": {...}
  },
  "analysisStatus": {
    "current_analyses": [...],
    "recently_finished_analyses": [...]
  }
}
```

Sources: [src/web_interface/components/ajax_routes.py:27-157]()

### HTML Responses

Most non-AJAX endpoints return rendered HTML templates using `render_template()`. The templates use Jinja2 syntax with 60+ custom filters for data transformation (see [Jinja Filters and Data Transformation](#4.5)).

### Binary Responses

Download endpoints return binary data with appropriate headers:

```python
response = make_response(binary_data)
response.headers['Content-Disposition'] = f'attachment; filename={file_name}'
response.headers['Content-Type'] = mime_type
return response
```

Sources: [src/web_interface/components/io_routes.py:72-85]()

## Integration with Backend Services

### InterCom Communication

API endpoints communicate with the backend via `InterComFrontEndBinding`, which uses Redis-based message passing:

```mermaid
graph LR
    subgraph "Frontend API Routes"
        PostUpload["/upload<br/>POST endpoint"]
        DownloadBinary["/download/&lt;uid&gt;<br/>GET endpoint"]
        StartCompare["/compare<br/>GET endpoint"]
        BinarySearch["/database/binary_search<br/>POST endpoint"]
    end
    
    subgraph "InterComFrontEndBinding"
        AddTask["add_analysis_task(fw)"]
        GetBinary["get_binary_and_filename(uid)"]
        AddCompare["add_compare_task(compare_id)"]
        AddBinarySearch["add_binary_search_request(rules)"]
    end
    
    subgraph "Redis Queues"
        AnalysisQueue["analysis_task queue"]
        CompareQueue["compare_task queue"]
        BinarySearchQueue["binary_search_task queue"]
        ResponseKeys["Response keys:<br/>task_id → result"]
    end
    
    PostUpload --> AddTask
    AddTask --> AnalysisQueue
    
    DownloadBinary --> GetBinary
    GetBinary --> ResponseKeys
    
    StartCompare --> AddCompare
    AddCompare --> CompareQueue
    
    BinarySearch --> AddBinarySearch
    AddBinarySearch --> BinarySearchQueue
```

**Task Submission**: Routes submit tasks to Redis queues:
- `add_analysis_task(fw)` - Submit firmware for analysis [src/web_interface/components/io_routes.py:37]()
- `add_compare_task(comparison_id, force=False)` - Submit comparison [src/web_interface/components/compare_routes.py:94]()
- `add_binary_search_request(yara_rules, firmware_uid)` - Submit YARA search [src/web_interface/components/database_routes.py:283]()

**Result Retrieval**: Routes retrieve data from backend via InterCom:
- `get_binary_and_filename(uid)` - Get file binary [src/web_interface/components/io_routes.py:78]()
- `get_repacked_binary_and_file_name(uid)` - Get TAR archive [src/web_interface/components/io_routes.py:76]()
- `get_binary_search_result(request_id)` - Get YARA results [src/web_interface/components/database_routes.py:312]()
- `get_file_diff(uid_pair)` - Get text file diff [src/web_interface/components/compare_routes.py:190]()

**Plugin Information**: Routes query available plugins:
- `get_available_analysis_plugins()` - List plugins with metadata [src/web_interface/components/io_routes.py:48]()

Sources: [src/web_interface/components/io_routes.py:24-146](), [src/web_interface/components/database_routes.py:273-342](), [src/web_interface/components/compare_routes.py:77-95]()

### Database Interfaces

API routes access the database through specialized interfaces:

- `FrontEndDbInterface` (read-only): Generic search, file trees, HIDs, summaries
- `EditingDbInterface` (writes): Comments, search cache
- `ComparisonDbInterface`: Comparison results
- `StatsDbViewer`: Aggregated statistics
- `AdminDbInterface`: Destructive operations (delete firmware)

Each route component receives database interface instances via dependency injection in the `ComponentBase` constructor.

Sources: [src/web_interface/components/database_routes.py:91-111](), [src/web_interface/components/compare_routes.py:36-39](), [src/web_interface/components/statistic_routes.py:14-27]()

## Testing the API

### Test Examples

The codebase includes acceptance tests demonstrating API usage:

**Upload and Download**: [src/test/acceptance/test_io_routes.py:25-71]()
- Tests radare2 integration endpoint
- Tests IDA database download
- Tests PDF report generation
- Verifies proper error handling for missing UIDs

**Comparison**: [src/test/unit/web_interface/test_app_compare.py:6-50]()
- Tests adding/removing firmwares from comparison basket
- Tests comparison task submission
- Tests force re-comparison
- Verifies comparison result display

**Text File Comparison**: [src/test/unit/web_interface/test_app_comparison_text_files.py:37-65]()
- Tests text file diff generation
- Validates MIME type checking
- Ensures analysis completion before comparison

Sources: [src/test/acceptance/test_io_routes.py:1-72](), [src/test/unit/web_interface/test_app_compare.py:1-50](), [src/test/unit/web_interface/test_app_comparison_text_files.py:1-66]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)
- [src/config.py](src/config.py)
- [src/config/fact-core-config.toml](src/config/fact-core-config.toml)
- [src/conftest.py](src/conftest.py)
- [src/helperFunctions/tag.py](src/helperFunctions/tag.py)
- [src/test/common_helper.py](src/test/common_helper.py)
- [src/test/integration/common.py](src/test/integration/common.py)
- [src/test/integration/scheduler/test_cycle_with_tags.py](src/test/integration/scheduler/test_cycle_with_tags.py)
- [src/test/integration/scheduler/test_regression_virtual_file_path.py](src/test/integration/scheduler/test_regression_virtual_file_path.py)
- [src/test/integration/scheduler/test_unpack_analyse_and_compare.py](src/test/integration/scheduler/test_unpack_analyse_and_compare.py)
- [src/test/integration/scheduler/test_unpack_and_analyse.py](src/test/integration/scheduler/test_unpack_and_analyse.py)
- [src/test/integration/scheduler/test_unpack_only.py](src/test/integration/scheduler/test_unpack_only.py)
- [src/test/integration/statistic/test_update.py](src/test/integration/statistic/test_update.py)
- [src/test/integration/statistic/test_work_load.py](src/test/integration/statistic/test_work_load.py)
- [src/test/integration/web_interface/rest/base.py](src/test/integration/web_interface/rest/base.py)
- [src/test/unit/helperFunctions/test_tag.py](src/test/unit/helperFunctions/test_tag.py)
- [src/test/unit/test_config.py](src/test/unit/test_config.py)
- [src/test/unit/web_interface/test_app_show_analysis.py](src/test/unit/web_interface/test_app_show_analysis.py)
- [src/test/unit/web_interface/test_dependency_graph.py](src/test/unit/web_interface/test_dependency_graph.py)
- [src/web_interface/components/dependency_graph.py](src/web_interface/components/dependency_graph.py)
- [src/web_interface/templates/dependency_graph.html](src/web_interface/templates/dependency_graph.html)

</details>



The Testing Framework provides the infrastructure for testing FACT components through pytest fixtures, mock objects, test data factories, and integration test patterns. This system enables unit testing of individual components in isolation as well as integration testing of complete pipelines involving unpacking, analysis, and comparison workflows.

For information about specific test patterns for individual subsystems, see the relevant component documentation (e.g., [Backend Analysis System](#5) for analysis plugin testing, [Web Interface](#4) for frontend testing).

---

## Purpose and Scope

The testing framework consists of three main layers:

1. **Configuration Management**: Pytest fixtures that provide isolated test configurations and temporary directories
2. **Test Utilities and Mocks**: Helper functions for creating test objects and mock implementations of system components
3. **Integration Testing Infrastructure**: Support for testing complete workflows with event synchronization and queue management

---

## Configuration Fixture System

FACT uses pytest's fixture mechanism to provide isolated test configurations that prevent tests from interfering with the production environment or each other.

### Configuration Fixtures

```mermaid
graph TB
    subgraph "Fixture Hierarchy"
        docker["docker_mount_base_dir<br/>Temporary docker mount"]
        fw_storage["firmware_file_storage_directory<br/>Temporary firmware storage"]
        
        common["common_config<br/>Common configuration"]
        backend["backend_config<br/>Backend configuration"]
        frontend["frontend_config<br/>Frontend configuration"]
        
        patch["_patch_config<br/>Auto-applied patch"]
        plugin["analysis_plugin<br/>Plugin instance"]
    end
    
    docker --> common
    fw_storage --> backend
    common --> backend
    common --> frontend
    
    common --> patch
    backend --> patch
    frontend --> patch
    
    patch --> plugin
    
    style patch fill:#f9f9f9
    style plugin fill:#f9f9f9
```

**Configuration Fixture Architecture**: The fixture hierarchy creates temporary directories and isolated configurations for each test.

Sources: [src/conftest.py:19-179]()

The configuration system is implemented through several key fixtures defined in [src/conftest.py]():

| Fixture | Purpose | Auto-applied |
|---------|---------|--------------|
| `docker_mount_base_dir` | Creates temporary directory for docker mounts with correct permissions | No |
| `firmware_file_storage_directory` | Creates temporary directory for firmware binaries | No |
| `common_config` | Provides test-specific common configuration | No |
| `backend_config` | Provides test-specific backend configuration | No |
| `frontend_config` | Provides test-specific frontend configuration | No |
| `_patch_config` | Patches `config` module with test configurations | Yes (autouse=True) |
| `analysis_plugin` | Creates configured analysis plugin instance | No |

### Configuration Overrides

Tests can override configuration values using pytest markers:

```python
@pytest.mark.common_config_overwrite({'logging': {'level': 'DEBUG'}})
@pytest.mark.backend_config_overwrite({'throw_exceptions': False})
@pytest.mark.frontend_config_overwrite({'results_per_page': 5})
def test_with_custom_config(common_config, backend_config, frontend_config):
    assert backend_config.throw_exceptions is False
```

The marker values are merged with the default test configuration using `deep_update` [src/conftest.py:93-94]().

### Test Database Configuration

The configuration system automatically redirects database connections to test-specific databases:

- PostgreSQL: Uses `test_database` instead of `database` [src/conftest.py:70]()
- Redis: Uses `test_db` instead of `fact_db` [src/conftest.py:48]()
- Test-specific log files to prevent writing to production logs [src/conftest.py:61-64]()

Sources: [src/conftest.py:36-156]()

---

## Test Data Factories

The `common_helper` module provides factory functions for creating test objects with consistent, predictable data.

### Test Object Creation

```mermaid
graph LR
    subgraph "Factory Functions"
        get_dir["get_test_data_dir()<br/>Returns test data path"]
        create_fw["create_test_firmware()<br/>Creates Firmware object"]
        create_fo["create_test_file_object()<br/>Creates FileObject"]
        gen_analysis["generate_analysis_entry()<br/>Creates analysis result"]
    end
    
    subgraph "Pre-built Objects"
        TEST_FW["TEST_FW<br/>Standard test firmware"]
        TEST_FW_2["TEST_FW_2<br/>Second test firmware"]
        TEST_TEXT_FILE["TEST_TEXT_FILE<br/>Test file object"]
    end
    
    get_dir --> create_fw
    get_dir --> create_fo
    create_fw --> TEST_FW
    create_fw --> TEST_FW_2
    create_fo --> TEST_TEXT_FILE
    gen_analysis -.-> create_fw
    gen_analysis -.-> create_fo
```

**Test Data Factory Structure**: Factory functions and pre-built test objects for common testing scenarios.

Sources: [src/test/common_helper.py:20-128]()

### Factory Function Reference

**`get_test_data_dir() -> Path`** [src/test/common_helper.py:20-24]()
- Returns the absolute path to `src/test/data` directory
- Used as base path for loading test firmware files

**`create_test_firmware(...) -> Firmware`** [src/test/common_helper.py:27-74]()
- Creates a `Firmware` object with pre-populated analysis results
- Parameters include `device_class`, `device_name`, `vendor`, `bin_path`, `version`
- Includes dummy analysis results for `dummy`, `unpacker`, and `file_type` plugins
- Default binary: `container/test.zip`

**`create_test_file_object(...) -> FileObject`** [src/test/common_helper.py:77-110]()
- Creates a `FileObject` with pre-populated analysis results
- Parameters include `bin_path`, `uid`, `analyses`
- Default binary: `get_files_test/testfile1`

**`generate_analysis_entry(...) -> dict`** [src/test/common_helper.py:306-319]()
- Creates a properly structured analysis result dictionary
- Parameters: `plugin_version`, `analysis_date`, `summary`, `tags`, `analysis_result`
- Returns dict with `plugin_version`, `analysis_date`, `summary`, `tags`, `result` keys

### Pre-built Test Objects

The module provides several pre-instantiated test objects [src/test/common_helper.py:113-127]():

```python
TEST_FW = create_test_firmware(device_class='test class', ...)
TEST_FW_2 = create_test_firmware(device_name='test_firmware_2', bin_path='container/test.7z')
TEST_TEXT_FILE = create_test_file_object()
COMPARISON_ID = f'{TEST_FW.uid};{TEST_FW_2.uid}'
```

These objects are used throughout the test suite for consistency.

Sources: [src/test/common_helper.py:113-133]()

---

## Mock Components

The testing framework provides mock implementations of major system components to enable isolated unit testing.

### Mock Class Hierarchy

```mermaid
graph TB
    subgraph "Database Mocks"
        CommonDB["CommonDatabaseMock<br/>Simulates database operations"]
        MockDB["MockDbInterface<br/>Minimal DB interface"]
    end
    
    subgraph "Storage Mocks"
        MockFS["MockFSOrganizer<br/>Simulates file storage"]
    end
    
    subgraph "Component Mocks"
        MockFO["MockFileObject<br/>Simple file object"]
    end
    
    subgraph "Intercom Mocks"
        IntercomMock["CommonIntercomMock<br/>Simulates IPC"]
    end
    
    CommonDB -.provides.-> TEST_FW
    CommonDB -.provides.-> TEST_FW_2
    CommonDB -.provides.-> TEST_TEXT_FILE
    
    MockFS -.uses.-> TemporaryDirectory
```

**Mock Component Structure**: Mock classes simulate system components for isolated testing.

Sources: [src/test/common_helper.py:136-267](), [src/test/integration/common.py:5-47]()

### CommonDatabaseMock

The `CommonDatabaseMock` class [src/test/common_helper.py:143-267]() simulates database operations without requiring an actual database connection:

**Key Methods**:
- `get_object(uid, analysis_filter=None)`: Returns pre-built test objects based on UID
- `get_hid(uid, root_uid=None)`: Returns `'TEST_FW_HID'`
- `exists(uid)`: Checks if UID is one of the test objects
- `get_comparison_result(comparison_id)`: Returns mock comparison data
- `comparison_exists(comparison_id)`: Checks if comparison ID matches test data

**Usage Pattern**:
```python
@pytest.mark.WebInterfaceUnitTestConfig(database_mock_class=CommonDatabaseMock)
class TestMyComponent:
    def test_something(self, test_client):
        # Database operations will use CommonDatabaseMock
        result = test_client.get(f'/analysis/{TEST_FW.uid}')
```

Sources: [src/test/common_helper.py:143-267]()

### MockFSOrganizer

The `MockFSOrganizer` class [src/test/integration/common.py:5-30]() provides a temporary file storage system for integration tests:

**Key Methods**:
- `store_file(file_object)`: Stores binary in temporary directory
- `delete_file(uid)`: Removes file by UID
- `generate_path_from_uid(uid)`: Returns path for given UID
- `shutdown()`: Cleans up temporary directory

This mock uses Python's `TemporaryDirectory` to create isolated storage that is automatically cleaned up after tests complete [src/test/integration/common.py:7]().

Sources: [src/test/integration/common.py:5-30]()

### MockDbInterface

A minimal database interface mock [src/test/integration/common.py:32-47]() for integration tests that don't require full database functionality:

```python
class MockDbInterface:
    def __init__(self, *_, **__):
        self._objects = {}
    
    def add_object(self, fo_fw):
        self._objects[fo_fw.uid] = fo_fw
```

This is used when tests only need to verify that objects are being stored but don't need to query them back [src/test/integration/scheduler/test_unpack_and_analyse.py:11]().

Sources: [src/test/integration/common.py:32-47]()

---

## Test Utilities

The framework provides various utility functions to simplify common testing tasks.

### Assertion Helpers

**`assert_search_result(response, included, excluded)`** [src/test/common_helper.py:322-331]()
- Validates search results contain expected files
- Checks for proper page rendering and absence of error messages
- Used in web interface search tests

**`wait_for_event(expression, timeout, check_interval, inverted)`** [src/test/common_helper.py:333-342]()
- Polls for a condition to become true
- Supports timeout and configurable check intervals
- Can be inverted to wait for condition to become false
- Used extensively in integration tests for synchronization

### Setup and Teardown Helpers

**`setup_test_tables(db_setup)`** [src/test/common_helper.py:297-299]()
- Creates database tables for testing
- Sets appropriate privileges

**`clear_test_tables(db_setup)`** [src/test/common_helper.py:302-303]()
- Drops all tables from test database
- Ensures clean state between tests

**`store_binary_on_file_system(tmp_dir, test_object)`** [src/test/common_helper.py:291-294]()
- Stores test object binary in temporary directory
- Creates necessary subdirectories based on UID

Sources: [src/test/common_helper.py:291-342]()

---

## Integration Testing Architecture

Integration tests verify complete workflows involving multiple components working together. The framework provides special support for scheduler-based integration tests.

### Scheduler Test Configuration

Integration tests use a custom marker to configure the test environment:

```python
@pytest.mark.SchedulerTestConfig(
    items_to_analyze=15,        # Expected number of analysis operations
    items_to_unpack=4,          # Expected number of unpacking operations
    start_processes=True,       # Start worker processes
    pipeline=True,              # Test full pipeline
    backend_db_class=BackendDbInterface,  # Database class to use
)
def test_full_pipeline(
    unpacking_scheduler,
    analysis_scheduler,
    comparison_scheduler,
    analysis_finished_event,
    backend_db,
):
    # Test code here
```

The `SchedulerTestConfig` marker configures:
- Expected workload for synchronization
- Whether to start actual worker processes
- Whether to test the full pipeline or isolated components
- Which database interface implementation to use

Sources: [src/test/integration/scheduler/test_unpack_analyse_and_compare.py:15-21](), [src/test/integration/scheduler/test_cycle_with_tags.py:10-14]()

### Integration Test Fixtures

```mermaid
graph TB
    subgraph "Scheduler Fixtures"
        unpack_sched["unpacking_scheduler<br/>UnpackingScheduler instance"]
        analysis_sched["analysis_scheduler<br/>AnalysisScheduler instance"]
        compare_sched["comparison_scheduler<br/>ComparisonScheduler instance"]
    end
    
    subgraph "Database Fixtures"
        backend_db["backend_db<br/>BackendDbInterface"]
        frontend_db["frontend_db<br/>FrontEndDbInterface"]
        comparison_db["comparison_db<br/>ComparisonDbInterface"]
        stats_db["stats_update_db<br/>StatsUpdateDbInterface"]
    end
    
    subgraph "Synchronization Fixtures"
        analysis_event["analysis_finished_event<br/>Event for analysis completion"]
        compare_event["comparison_finished_event<br/>Event for comparison completion"]
        unpack_event["unpacking_finished_event<br/>Event for unpacking completion"]
        unpack_counter["unpacking_finished_counter<br/>Counter for unpacked items"]
    end
    
    subgraph "Queue Fixtures"
        post_analysis["post_analysis_queue<br/>Analyzed objects"]
        post_unpack["post_unpack_queue<br/>Unpacked objects"]
    end
    
    unpack_sched --> unpack_event
    unpack_sched --> post_unpack
    analysis_sched --> analysis_event
    analysis_sched --> post_analysis
    compare_sched --> compare_event
    
    unpack_sched -.uses.-> backend_db
    analysis_sched -.uses.-> backend_db
    compare_sched -.uses.-> comparison_db
```

**Integration Test Fixture Structure**: Fixtures provide schedulers, databases, synchronization primitives, and queues.

Sources: Inferred from integration test usage patterns

### Event Synchronization Pattern

Integration tests use threading events to synchronize with asynchronous operations:

```python
def test_unpack_analyse_and_compare(
    unpacking_scheduler,
    analysis_scheduler,
    analysis_finished_event,
    comparison_finished_event,
):
    # Add firmware for processing
    unpacking_scheduler.add_task(test_fw_1)
    unpacking_scheduler.add_task(test_fw_2)
    
    # Wait for analysis to complete
    assert analysis_finished_event.wait(timeout=20)
    
    # Add comparison task
    comparison_scheduler.add_task((compare_id, False))
    
    # Wait for comparison to complete
    assert comparison_finished_event.wait(timeout=10)
    
    # Verify results
    result = comparison_db.get_comparison_result(compare_id)
    assert result is not None
```

The events are set by the schedulers when the expected workload (configured via `SchedulerTestConfig.items_to_analyze`) is completed.

Sources: [src/test/integration/scheduler/test_unpack_analyse_and_compare.py:33-56]()

### Pipeline Testing Pattern

Full pipeline tests verify the complete flow from firmware upload through unpacking, analysis, and comparison:

```mermaid
graph LR
    subgraph "Test Setup"
        create["Create test firmware"]
        config["Configure via marker"]
    end
    
    subgraph "Execution Flow"
        submit["Submit to unpacking"]
        wait_unpack["Wait for unpacking"]
        wait_analysis["Wait for analysis"]
        submit_compare["Submit comparison"]
        wait_compare["Wait for comparison"]
    end
    
    subgraph "Verification"
        check_db["Check database"]
        check_results["Verify analysis results"]
        check_comparison["Verify comparison"]
    end
    
    create --> config
    config --> submit
    submit --> wait_unpack
    wait_unpack --> wait_analysis
    wait_analysis --> submit_compare
    submit_compare --> wait_compare
    wait_compare --> check_db
    check_db --> check_results
    check_results --> check_comparison
```

**Pipeline Test Flow**: Complete workflow testing from submission through verification.

Sources: [src/test/integration/scheduler/test_unpack_analyse_and_compare.py:14-56]()

### Queue-Based Verification

For tests that need to verify intermediate results, queues provide access to processed objects:

```python
def test_unpack_and_analyse(
    unpacking_scheduler,
    post_analysis_queue,
):
    unpacking_scheduler.add_task(test_fw)
    
    processed_container = {}
    for _ in range(4 * 2):  # 4 files * 2 plugins
        uid, plugin, analysis_result = post_analysis_queue.get(timeout=3)
        processed_container.setdefault(uid, {})[plugin] = analysis_result
    
    assert len(processed_container) == 4
    assert all(
        sorted(analyses) == ['file_hashes', 'file_type']
        for analyses in processed_container.values()
    )
```

The `post_analysis_queue` contains tuples of `(uid, plugin_name, analysis_result)` for each completed analysis [src/test/integration/scheduler/test_unpack_and_analyse.py:21-22]().

Sources: [src/test/integration/scheduler/test_unpack_and_analyse.py:8-30]()

---

## Testing Patterns by Component

### Analysis Plugin Testing

Analysis plugins are tested using the `analysis_plugin` fixture with the `AnalysisPluginTestConfig` marker:

```python
@pytest.mark.AnalysisPluginTestConfig(
    plugin_class=MyPlugin,
    start_processes=False,  # Not supported for AnalysisPluginV0
)
def test_my_plugin(analysis_plugin):
    test_file = create_test_file_object()
    result = analysis_plugin.analyze(test_file, {}, {})
    assert result['some_key'] == 'expected_value'
```

The fixture handles plugin instantiation and configuration patching [src/conftest.py:196-248]().

Sources: [src/conftest.py:181-248]()

### Web Interface Testing

Web interface tests use custom markers to configure mocks:

```python
@pytest.mark.WebInterfaceUnitTestConfig(
    intercom_mock_class=CustomIntercomMock,
    database_mock_class=CustomDbMock,
)
class TestWebComponent:
    def test_endpoint(self, test_client):
        response = test_client.get('/some/endpoint')
        assert response.status_code == 200
```

The `test_client` fixture provides a Flask test client configured with the specified mocks [src/test/unit/web_interface/test_app_show_analysis.py:50]().

Sources: [src/test/unit/web_interface/test_app_show_analysis.py:50-104]()

### Virtual File Path Testing

VFP regression tests verify correct handling of file collisions across multiple firmware images:

```python
@pytest.mark.flaky(reruns=3)  # May fail on busy CI
@pytest.mark.SchedulerTestConfig(items_to_unpack=4)
def test_check_collision(
    frontend_db,
    unpacking_scheduler,
    unpacking_finished_event,
):
    # Add first firmware
    add_test_file(unpacking_scheduler, 'regression_one')
    assert unpacking_finished_event.wait(timeout=25)
    
    # Add second firmware with same file
    add_test_file(unpacking_scheduler, 'regression_two')
    assert unpacking_finished_event.wait(timeout=25)
    
    # Verify file has VFPs from both parents
    fo = frontend_db.get_object(TARGET_UID)
    assert len(fo.virtual_file_path) == 2
```

These tests ensure files appearing in multiple firmware images are properly tracked [src/test/integration/scheduler/test_regression_virtual_file_path.py:32-52]().

Sources: [src/test/integration/scheduler/test_regression_virtual_file_path.py:1-84]()

### Statistics Testing

Statistics tests verify aggregation and filtering functionality:

```python
def test_get_mitigation_stats(stats_updater, backend_db):
    # Add test data
    _add_objects_with_summary('exploit_mitigations', summaries, backend_db)
    
    # Get statistics
    stats = stats_updater.get_exploit_mitigations_stats()
    
    # Verify aggregation
    assert stats['exploit_mitigations'] == [
        ('NX enabled', 1, 0.5),
        ('NX disabled', 1, 0.5),
        ...
    ]
```

The `stats_updater` fixture provides a `StatsUpdater` instance configured for testing [src/test/integration/statistic/test_update.py:10-13]().

Sources: [src/test/integration/statistic/test_update.py:10-50]()

---

## Configuration Testing

The configuration system itself is tested to ensure proper validation and loading:

```python
def test_load(monkeypatch):
    # Undo test config patching
    monkeypatch.undo()
    
    # Load actual config file
    load(path=CONFIG_PATH)
    
    # Verify all components loaded
    assert config.common is not None
    assert config.backend is not None
    assert config.frontend is not None
    
    # Verify defaults applied
    assert config.common.temp_dir_path == '/tmp'
```

Configuration validation is tested by creating invalid configs and verifying proper error handling [src/test/unit/test_config.py:29-38]().

Sources: [src/test/unit/test_config.py:17-38]()

---

## Test Data Directory Structure

Test data files are organized in `src/test/data/`:

- `container/` - Various container formats (ZIP, 7z) for unpacking tests
- `get_files_test/` - Simple test files for file operations
- `regression_one`, `regression_two` - Firmware images for VFP collision tests
- Various individual test files for specific plugin tests

The `get_test_data_dir()` function provides the base path for accessing these files [src/test/common_helper.py:20-24]().

Sources: [src/test/common_helper.py:20-24]()

---

# Page: Test Utilities and Mocks

# Test Utilities and Mocks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)
- [src/config.py](src/config.py)
- [src/config/fact-core-config.toml](src/config/fact-core-config.toml)
- [src/conftest.py](src/conftest.py)
- [src/test/common_helper.py](src/test/common_helper.py)
- [src/test/unit/test_config.py](src/test/unit/test_config.py)
- [src/test/unit/web_interface/test_app_show_analysis.py](src/test/unit/web_interface/test_app_show_analysis.py)
- [src/test/unit/web_interface/test_dependency_graph.py](src/test/unit/web_interface/test_dependency_graph.py)
- [src/web_interface/components/dependency_graph.py](src/web_interface/components/dependency_graph.py)
- [src/web_interface/templates/dependency_graph.html](src/web_interface/templates/dependency_graph.html)

</details>



## Purpose and Scope

This page documents the testing infrastructure provided by FACT, including mock objects, factory functions, pytest fixtures, and test utilities. These components enable isolated unit tests and provide consistent test data across the test suite. For complete firmware processing pipeline integration tests, see [Integration Testing](#10.2).

The testing infrastructure is primarily located in:
- [src/test/common_helper.py]() - Test factories, mocks, and utilities
- [src/conftest.py]() - Pytest fixtures for configuration and plugin testing
- Individual test files implementing specialized mocks (e.g., `IntercomMock`, `DbMock`)

---

## Test Data Factory Functions

The system provides factory functions for creating test objects with realistic data structures. These factories ensure consistent test data across all test files.

### Core Factory Functions

```mermaid
graph TB
    subgraph "Factory Functions"
        CreateFW["create_test_firmware()<br/>[common_helper.py:27-74]"]
        CreateFO["create_test_file_object()<br/>[common_helper.py:77-110]"]
        GenAnalysis["generate_analysis_entry()<br/>[common_helper.py:306-319]"]
        GetTestData["get_test_data_dir()<br/>[common_helper.py:20-24]"]
    end
    
    subgraph "Test Data Directory"
        TestDataDir["test/data/<br/>container/test.zip<br/>get_files_test/testfile1"]
    end
    
    subgraph "Created Objects"
        FirmwareObj["Firmware Object<br/>device_class, vendor<br/>processed_analysis"]
        FileObj["FileObject<br/>binary, uid<br/>processed_analysis"]
        AnalysisEntry["Analysis Entry<br/>plugin_version<br/>analysis_date<br/>summary, tags, result"]
    end
    
    GetTestData --> TestDataDir
    CreateFW --> TestDataDir
    CreateFW --> FirmwareObj
    CreateFO --> TestDataDir
    CreateFO --> FileObj
    GenAnalysis --> AnalysisEntry
    
    FirmwareObj --> AnalysisEntry
    FileObj --> AnalysisEntry
```

**Sources:** [src/test/common_helper.py:20-319]()

#### create_test_firmware

Creates a `Firmware` object with pre-populated metadata and analysis results.

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `device_class` | `'Router'` | Device classification |
| `device_name` | `'test_router'` | Device identifier |
| `vendor` | `'test_vendor'` | Manufacturer name |
| `bin_path` | `'container/test.zip'` | Path to binary in test data |
| `all_files_included_set` | `False` | Whether to populate `list_of_all_included_files` |
| `version` | `'0.1'` | Firmware version |

The created firmware includes three pre-populated analyses: `dummy`, `unpacker`, and `file_type`. This allows tests to verify analysis result handling without running actual analysis plugins.

**Sources:** [src/test/common_helper.py:27-74]()

#### create_test_file_object

Creates a `FileObject` with analysis results similar to `create_test_firmware`.

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `bin_path` | `'get_files_test/testfile1'` | Path to binary in test data |
| `uid` | `None` | Override automatic UID generation |
| `analyses` | `None` | Additional analysis results to merge |

**Sources:** [src/test/common_helper.py:77-110]()

#### generate_analysis_entry

Factory for creating individual analysis result entries with proper structure.

```python
generate_analysis_entry(
    plugin_version='1.0',
    analysis_date=0.0,
    summary=['item1', 'item2'],
    tags={'tag_name': TagColor.RED},
    analysis_result={'key': 'value'}
)
```

**Sources:** [src/test/common_helper.py:306-319]()

### Pre-Created Test Objects

The module provides ready-to-use test objects for common scenarios:

```mermaid
graph LR
    subgraph "Global Test Objects"
        TF["TEST_FW<br/>test class, test device"]
        TF2["TEST_FW_2<br/>test_firmware_2<br/>Different binary"]
        TTF["TEST_TEXT_FILE<br/>testfile1<br/>With virtual path"]
        TTF2["TEST_TEXT_FILE2<br/>testfile2"]
    end
    
    subgraph "Test Constants"
        NLD["NICE_LIST_DATA<br/>Display format data"]
        CID["COMPARISON_ID<br/>uid1;uid2 format"]
        TSQ["TEST_SEARCH_QUERY<br/>YARA rule search"]
    end
```

**Sources:** [src/test/common_helper.py:113-133]()

---

## Mock Objects

### CommonDatabaseMock

`CommonDatabaseMock` is the primary database mock used throughout the test suite. It implements the interface of multiple database classes (`FrontEndDbInterface`, `BackendDbInterface`, `ComparisonDbInterface`) with predefined responses for test objects.

```mermaid
graph TB
    subgraph "CommonDatabaseMock Interface"
        CDM["CommonDatabaseMock<br/>[common_helper.py:143-267]"]
    end
    
    subgraph "Object Retrieval Methods"
        GetObj["get_object(uid)<br/>Returns TEST_FW variants"]
        Exists["exists(uid)<br/>Check UID in DB"]
        GetHID["get_hid(uid)<br/>Returns 'TEST_FW_HID'"]
        GetFileName["get_file_name(uid)<br/>Lookup by UID"]
    end
    
    subgraph "Comparison Methods"
        CompExists["comparison_exists(id)<br/>Check comparison ID"]
        GetCompResult["get_comparison_result(id)<br/>Return comparison data"]
        ObjsExist["objects_exist(id)<br/>Verify comparison objects"]
    end
    
    subgraph "Metadata Methods"
        GetDevClass["get_device_class_list()"]
        GetVendor["get_vendor_list()"]
        GetDevName["get_device_name_dict()"]
    end
    
    subgraph "Search and Path Methods"
        GetSummary["get_summary(fo, analysis)"]
        GetFilePath["get_file_tree_path(uid)"]
        GetNiceList["get_data_for_nice_list()"]
    end
    
    CDM --> GetObj & Exists & GetHID & GetFileName
    CDM --> CompExists & GetCompResult & ObjsExist
    CDM --> GetDevClass & GetVendor & GetDevName
    CDM --> GetSummary & GetFilePath & GetNiceList
```

**Sources:** [src/test/common_helper.py:143-267]()

#### Key Methods

| Method | Return Value | Purpose |
|--------|-------------|---------|
| `get_object(uid)` | `TEST_FW` variants based on UID | Retrieve firmware/file objects |
| `exists(uid)` | Boolean | Check if UID is in test dataset |
| `get_hid(uid)` | `'TEST_FW_HID'` | Get human-readable identifier |
| `comparison_exists(id)` | True if `id == COMPARISON_ID` | Validate comparison request |
| `get_comparison_result(id)` | Dict with HIDs and submission date | Retrieve comparison data |

The mock recognizes three UIDs:
- `TEST_FW.uid` - Returns firmware with `file_type`, `mandatory_plugin`, `optional_plugin` analyses
- `TEST_TEXT_FILE.uid` - Returns file object with `text/plain` MIME type
- `TEST_FW_2.uid` - Returns firmware with different metadata and release date

**Sources:** [src/test/common_helper.py:159-182]()

### MockFileObject

Simple mock for file objects used in tests that don't require full `FileObject` functionality:

```python
class MockFileObject:
    def __init__(self, binary=b'test string', file_path='/bin/ls'):
        self.binary = binary
        self.file_path = file_path
        self.processed_analysis = {
            'file_type': {'result': {'mime': 'application/x-executable'}}
        }
```

**Sources:** [src/test/common_helper.py:136-140]()

### Extending Mocks for Specific Tests

Tests can extend base mocks to add specialized behavior:

```mermaid
graph TB
    subgraph "Base Mocks"
        CDM["CommonDatabaseMock"]
        CIM["CommonIntercomMock"]
    end
    
    subgraph "Test-Specific Mocks"
        DbMock["DbMock<br/>Extends CommonDatabaseMock<br/>Adds get_view()"]
        IntercomMock["IntercomMock<br/>Extends CommonIntercomMock<br/>Adds add_single_file_task()"]
    end
    
    subgraph "Test Classes"
        TestClass["@pytest.mark.WebInterfaceUnitTestConfig<br/>intercom_mock_class=IntercomMock<br/>database_mock_class=DbMock"]
    end
    
    CDM --> DbMock
    CIM --> IntercomMock
    DbMock --> TestClass
    IntercomMock --> TestClass
```

**Example from Analysis Tests:**

```python
class DbMock(CommonDatabaseMock):
    def get_object(self, uid, analysis_filter=None):
        if uid == FAILED_FO.uid:
            return FAILED_FO
        return super().get_object(uid, analysis_filter=analysis_filter)

    @staticmethod
    def get_view(plugin_name):
        return ''
```

**Sources:** [src/test/unit/web_interface/test_app_show_analysis.py:39-48]()

---

## Pytest Fixtures

FACT uses pytest fixtures to provide consistent test environments. Fixtures are defined in [src/conftest.py]() and automatically applied to all tests.

### Configuration Fixtures

```mermaid
graph TB
    subgraph "Configuration Hierarchy"
        CommonCfg["common_config fixture<br/>Returns config.Common"]
        BackendCfg["backend_config fixture<br/>Returns config.Backend"]
        FrontendCfg["frontend_config fixture<br/>Returns config.Frontend"]
    end
    
    subgraph "Temporary Directories"
        DockerMount["docker_mount_base_dir<br/>TemporaryDirectory<br/>0o770 permissions"]
        FWStorage["firmware_file_storage_directory<br/>TemporaryDirectory"]
    end
    
    subgraph "Patching"
        PatchCfg["_patch_config<br/>autouse=True<br/>Patches config module"]
    end
    
    DockerMount --> CommonCfg
    FWStorage --> BackendCfg
    CommonCfg --> BackendCfg
    CommonCfg --> FrontendCfg
    
    CommonCfg --> PatchCfg
    BackendCfg --> PatchCfg
    FrontendCfg --> PatchCfg
```

**Sources:** [src/conftest.py:19-178]()

#### common_config Fixture

Creates a test-specific `config.Common` instance with:
- Test database instead of production database
- Temporary directories for docker mounts
- Separate log files for tests
- Debug logging level

The fixture accepts `@pytest.mark.common_config_overwrite` to customize values:

```python
@pytest.mark.common_config_overwrite({'temp_dir_path': '/custom/path'})
def test_example(common_config):
    assert common_config.temp_dir_path == '/custom/path'
```

**Sources:** [src/conftest.py:36-95]()

#### backend_config Fixture

Extends `common_config` with backend-specific test settings:

| Setting | Test Value | Purpose |
|---------|-----------|---------|
| `block_delay` | 0.1 | Faster test execution |
| `intercom_poll_delay` | 0.1 | Faster test execution |
| `throw_exceptions` | True | Catch errors immediately |
| `plugin_defaults.processes` | 1 | Reduce resource usage |
| `unpacking.processes` | 2 | Minimal unpacking parallelism |
| `unpacking.delay` | 0.0 | No artificial delays |

**Sources:** [src/conftest.py:98-130]()

#### frontend_config Fixture

Extends `common_config` with frontend-specific settings:

| Setting | Test Value | Purpose |
|---------|-----------|---------|
| `authentication.enabled` | False | Disable auth for tests |
| `results_per_page` | 10 | Smaller pagination |
| `communication_timeout` | 60 | Standard timeout |

**Sources:** [src/conftest.py:133-155]()

#### _patch_config Fixture (autouse)

Automatically replaces the global `config.common`, `config.backend`, and `config.frontend` with test configurations. This fixture runs before every test without needing to be explicitly requested.

**Important:** The fixture patches `config.load()` to prevent tests from accidentally loading production configuration.

**Sources:** [src/conftest.py:158-178]()

### Temporary Directory Fixtures

#### docker_mount_base_dir

Creates a temporary directory with correct permissions for docker volume mounts:
- Sets group ownership to `docker` group (GID lookup)
- Sets permissions to `0o770`
- Automatically cleaned up after test

**Sources:** [src/conftest.py:19-26]()

#### firmware_file_storage_directory

Creates a temporary directory for storing firmware binaries during tests. Used by `backend_config` fixture.

**Sources:** [src/conftest.py:29-32]()

### Analysis Plugin Fixture

```mermaid
graph TB
    subgraph "Analysis Plugin Testing"
        APTConfig["AnalysisPluginTestConfig<br/>Configuration class"]
        APFixture["analysis_plugin fixture<br/>Returns plugin instance"]
    end
    
    subgraph "Configuration Options"
        PluginClass["plugin_class: Type[AnalysisPluginV0]"]
        StartProc["start_processes: bool"]
        InitKwargs["init_kwargs: dict"]
    end
    
    subgraph "Usage"
        Marker["@pytest.mark.AnalysisPluginTestConfig<br/>plugin_class=MyPlugin"]
        TestFunc["test_my_plugin(analysis_plugin)"]
    end
    
    APTConfig --> PluginClass & StartProc & InitKwargs
    APTConfig --> APFixture
    Marker --> TestFunc
    APFixture --> TestFunc
```

**Configuration with Marker:**

```python
@pytest.mark.AnalysisPluginTestConfig(plugin_class=MyFancyPlugin)
def test_my_plugin(analysis_plugin):
    assert isinstance(analysis_plugin, MyFancyPlugin)
    result = analysis_plugin.process_object(test_file_object)
    assert result is not None
```

**Note:** For `AnalysisPluginV0`, `start_processes` must be `False` and `init_kwargs` must be empty.

**Sources:** [src/conftest.py:181-248]()

---

## Test Utility Functions

### File System Helpers

#### store_binary_on_file_system

Stores a test object's binary in the proper directory structure expected by the backend:

```python
def store_binary_on_file_system(tmp_dir: str, test_object: FileObject | Firmware):
    binary_dir = Path(tmp_dir) / test_object.uid[:2]
    binary_dir.mkdir(parents=True)
    (binary_dir / test_object.uid).write_bytes(test_object.binary)
```

This replicates the `FSOrganizer` directory structure (first two characters of UID as subdirectory).

**Sources:** [src/test/common_helper.py:291-294]()

### Database Setup Helpers

```mermaid
graph LR
    subgraph "Database Test Utilities"
        Setup["setup_test_tables(db_setup)<br/>Create tables"]
        Clear["clear_test_tables(db_setup)<br/>Drop all tables"]
    end
    
    subgraph "Database Setup Object"
        DBSetup["db_setup.connection<br/>db_setup.set_table_privileges()"]
    end
    
    Setup --> DBSetup
    Clear --> DBSetup
```

**Sources:** [src/test/common_helper.py:297-303]()

#### setup_test_tables

Creates all database tables and sets proper privileges:

```python
def setup_test_tables(db_setup):
    db_setup.connection.create_tables()
    db_setup.set_table_privileges()
```

**Sources:** [src/test/common_helper.py:297-299]()

#### clear_test_tables

Drops all tables from the test database:

```python
def clear_test_tables(db_setup):
    db_setup.connection.base.metadata.drop_all(db_setup.connection.engine)
```

**Sources:** [src/test/common_helper.py:302-303]()

### Assertion Helpers

#### assert_search_result

Verifies that a search response contains expected firmware objects and excludes others:

```python
def assert_search_result(
    response: TestResponse, 
    included: list[FileObject], 
    excluded: list[FileObject]
):
    assert response.status_code == HTTPStatus.OK
    html = response.data.decode()
    assert 'Browse Firmware Database' in html, 'wrong page'
    assert 'Please enter a valid search request' not in html, 'error in query'
    for fo in included:
        assert f"href='/analysis/{fo.uid}'" in html
    for fo in excluded:
        assert f"href='/analysis/{fo.uid}'" not in html
```

This helper:
1. Checks HTTP 200 status
2. Verifies the browse database page is shown
3. Ensures no query errors occurred
4. Checks that included objects appear in results
5. Checks that excluded objects don't appear in results

**Sources:** [src/test/common_helper.py:322-330]()

### Wait Utilities

#### wait_for_event

Polls a condition until it becomes true or timeout is reached:

```python
def wait_for_event(
    expression: Callable[[], bool],
    timeout: float = 5.0,
    check_interval: float = 0.1,
    inverted: bool = False
) -> bool:
    """
    Returns True if condition met before timeout, False otherwise.
    Set inverted=True to wait for condition to become False.
    """
```

**Example Usage:**

```python
# Wait for queue to be empty
assert wait_for_event(lambda: scheduler.work_queue.empty(), timeout=10.0)

# Wait for processing to stop
assert wait_for_event(
    lambda: backend.is_processing(), 
    timeout=5.0, 
    inverted=True  # Wait for it to become False
)
```

**Sources:** [src/test/common_helper.py:333-342]()

### REST API Test Data

#### get_firmware_for_rest_upload_test

Creates a complete firmware upload request payload for REST API tests:

```python
def get_firmware_for_rest_upload_test():
    return {
        'binary': standard_b64encode(file_content).decode(),
        'file_name': 'test.zip',
        'device_name': 'test_device',
        'device_part': 'test_part',
        'device_class': 'test_class',
        'version': '1.0',
        'vendor': 'test_vendor',
        'release_date': '1970-01-01',
        'tags': '',
        'requested_analysis_systems': ['software_components'],
    }
```

The binary is base64-encoded as required by the REST API specification.

**Sources:** [src/test/common_helper.py:273-288]()

---

## Test Configuration Markers

FACT provides custom pytest markers for configuring test behavior:

### Configuration Overwrite Markers

```mermaid
graph TB
    subgraph "Pytest Markers"
        CommonMark["@pytest.mark.common_config_overwrite<br/>Dict of config overrides"]
        BackendMark["@pytest.mark.backend_config_overwrite<br/>Dict of config overrides"]
        FrontendMark["@pytest.mark.frontend_config_overwrite<br/>Dict of config overrides"]
    end
    
    subgraph "Applied By"
        CommonFix["common_config fixture"]
        BackendFix["backend_config fixture"]
        FrontendFix["frontend_config fixture"]
    end
    
    CommonMark --> CommonFix
    BackendMark --> BackendFix
    FrontendMark --> FrontendFix
```

**Example:**

```python
@pytest.mark.backend_config_overwrite({
    'throw_exceptions': False,
    'unpacking': {'processes': 8}
})
def test_with_custom_config(backend_config):
    assert backend_config.throw_exceptions is False
    assert backend_config.unpacking.processes == 8
```

**Sources:** [src/conftest.py:36-155]()

### Analysis Plugin Configuration Marker

```python
@pytest.mark.AnalysisPluginTestConfig(
    plugin_class=MyPlugin,
    start_processes=False,
    init_kwargs={}
)
def test_plugin(analysis_plugin):
    # analysis_plugin is an instance of MyPlugin
    pass
```

**Sources:** [src/conftest.py:181-248]()

---

## Usage Patterns

### Basic Unit Test with Mocks

```python
from test.common_helper import TEST_FW, CommonDatabaseMock

def test_firmware_display():
    db_mock = CommonDatabaseMock()
    fw = db_mock.get_object(TEST_FW.uid)
    assert fw.device_name == 'test_router'
    assert fw.vendor == 'test_vendor'
```

### Test with Temporary Storage

```python
def test_with_storage(firmware_file_storage_directory, backend_config):
    # firmware_file_storage_directory is automatically cleaned up
    binary_path = Path(firmware_file_storage_directory) / 'test.bin'
    binary_path.write_bytes(b'test data')
    
    # backend_config.firmware_file_storage_directory points to temp dir
    assert backend_config.firmware_file_storage_directory == firmware_file_storage_directory
```

### Test with Custom Configuration

```python
@pytest.mark.backend_config_overwrite({
    'block_delay': 0.5,
    'plugin': {'custom_plugin': {'processes': 10}}
})
def test_custom_timing(backend_config):
    assert backend_config.block_delay == 0.5
    assert backend_config.plugin['custom_plugin'].processes == 10
```

### Test with Analysis Plugin

```python
from analysis.MyPlugin import AnalysisPlugin

@pytest.mark.AnalysisPluginTestConfig(plugin_class=AnalysisPlugin)
def test_analysis(analysis_plugin):
    test_fo = create_test_file_object()
    result = analysis_plugin.process_object(test_fo)
    assert 'expected_key' in result.processed_analysis['my_plugin']
```

**Sources:** [src/conftest.py](), [src/test/common_helper.py]()

---

# Page: Integration Testing

# Integration Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helperFunctions/tag.py](src/helperFunctions/tag.py)
- [src/test/integration/common.py](src/test/integration/common.py)
- [src/test/integration/scheduler/test_cycle_with_tags.py](src/test/integration/scheduler/test_cycle_with_tags.py)
- [src/test/integration/scheduler/test_regression_virtual_file_path.py](src/test/integration/scheduler/test_regression_virtual_file_path.py)
- [src/test/integration/scheduler/test_unpack_analyse_and_compare.py](src/test/integration/scheduler/test_unpack_analyse_and_compare.py)
- [src/test/integration/scheduler/test_unpack_and_analyse.py](src/test/integration/scheduler/test_unpack_and_analyse.py)
- [src/test/integration/scheduler/test_unpack_only.py](src/test/integration/scheduler/test_unpack_only.py)
- [src/test/integration/statistic/test_update.py](src/test/integration/statistic/test_update.py)
- [src/test/integration/statistic/test_work_load.py](src/test/integration/statistic/test_work_load.py)
- [src/test/integration/web_interface/rest/base.py](src/test/integration/web_interface/rest/base.py)
- [src/test/unit/helperFunctions/test_tag.py](src/test/unit/helperFunctions/test_tag.py)

</details>



## Purpose and Scope

Integration testing in FACT validates the interaction between multiple system components working together, including the unpacking scheduler, analysis scheduler, comparison scheduler, and database interfaces. These tests verify complete workflows from firmware upload through unpacking, analysis execution, and result storage.

Integration tests differ from unit tests by starting actual scheduler processes, using real database connections, and testing multi-component data flows. For information about individual plugin testing and mocking utilities, see [Test Utilities and Mocks](#10.1).

---

## Test Configuration System

Integration tests use a custom pytest marker `@pytest.mark.SchedulerTestConfig` that configures the test environment with specific parameters controlling scheduler behavior, process management, and database setup.

### Configuration Parameters

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `items_to_analyze` | `int` | - | Expected number of analysis tasks to complete |
| `items_to_unpack` | `int` | - | Expected number of unpacking tasks to complete |
| `start_processes` | `bool` | `False` | Whether to start actual worker processes |
| `pipeline` | `bool` | `False` | Whether to enable full pipeline (unpacking → analysis) |
| `backend_db_class` | `class` | `None` | Database interface class to use (real or mock) |

**Example Usage:**

[src/test/integration/scheduler/test_unpack_analyse_and_compare.py:15-21]()

```python
@pytest.mark.SchedulerTestConfig(
    items_to_analyze=4 * 2 * 2,  # 2 containers × 3 files × 2 plugins
    start_processes=True,
    pipeline=True,
    backend_db_class=BackendDbInterface,
)
def test_unpack_analyse_and_compare(self, backend_db, unpacking_scheduler, ...):
```

The marker is processed by pytest fixtures that configure schedulers, create synchronization primitives, and establish database connections based on the specified parameters.

**Sources:** [src/test/integration/scheduler/test_unpack_analyse_and_compare.py:15-21]()

---

## Test Fixture Architecture

Integration tests rely on a comprehensive fixture system that provides scheduler instances, database interfaces, synchronization primitives, and queues for inter-process communication.

```mermaid
graph TB
    subgraph "Configuration Layer"
        ConfigMarker["@pytest.mark.SchedulerTestConfig<br/>Marker parameters"]
    end
    
    subgraph "Scheduler Fixtures"
        UnpackSched["unpacking_scheduler<br/>UnpackingScheduler instance"]
        AnalysisSched["analysis_scheduler<br/>AnalysisScheduler instance"]
        CompareSched["comparison_scheduler<br/>ComparisonScheduler instance"]
    end
    
    subgraph "Database Fixtures"
        BackendDB["backend_db<br/>BackendDbInterface or mock"]
        FrontendDB["frontend_db<br/>FrontEndDbInterface"]
        CompareDB["comparison_db<br/>ComparisonDbInterface"]
        StatsDB["stats_update_db<br/>StatsUpdateDbInterface"]
    end
    
    subgraph "Synchronization Fixtures"
        AnalysisEvent["analysis_finished_event<br/>multiprocessing.Event"]
        CompareEvent["comparison_finished_event<br/>multiprocessing.Event"]
        UnpackEvent["unpacking_finished_event<br/>multiprocessing.Event"]
        UnpackCounter["unpacking_finished_counter<br/>multiprocessing.Value"]
    end
    
    subgraph "Queue Fixtures"
        PostAnalysisQ["post_analysis_queue<br/>Analysis results"]
        PostUnpackQ["post_unpack_queue<br/>Unpacked file objects"]
    end
    
    subgraph "Mock Fixtures"
        MockFS["MockFSOrganizer<br/>File storage mock"]
        MockDB["MockDbInterface<br/>Database mock"]
    end
    
    ConfigMarker --> UnpackSched
    ConfigMarker --> AnalysisSched
    ConfigMarker --> CompareSched
    ConfigMarker --> AnalysisEvent
    ConfigMarker --> CompareEvent
    
    UnpackSched --> BackendDB
    AnalysisSched --> BackendDB
    CompareSched --> CompareDB
    
    UnpackSched --> PostUnpackQ
    AnalysisSched --> PostAnalysisQ
    
    UnpackSched --> UnpackEvent
    UnpackSched --> UnpackCounter
    AnalysisSched --> AnalysisEvent
    CompareSched --> CompareEvent
    
    ConfigMarker -.->|backend_db_class param| MockDB
    UnpackSched -.->|optional mock| MockFS
```

**Sources:** [src/test/integration/scheduler/test_unpack_analyse_and_compare.py:14-32](), [src/test/integration/scheduler/test_cycle_with_tags.py:9-15]()

### Core Test Fixtures

**Scheduler Fixtures:**
- `unpacking_scheduler`: `UnpackingScheduler` instance configured for test execution
- `analysis_scheduler`: `AnalysisScheduler` instance with worker processes
- `comparison_scheduler`: `ComparisonScheduler` for firmware comparison tests

**Database Fixtures:**
- `backend_db`: Write-capable database interface (real or mock based on config)
- `frontend_db`: Read-only database interface for result verification
- `comparison_db`: `ComparisonDbInterface` for comparison result storage
- `stats_update_db`: `StatsUpdateDbInterface` for statistics tests

**Synchronization Fixtures:**
- `analysis_finished_event`: `multiprocessing.Event` signaled when expected analysis count completes
- `comparison_finished_event`: `multiprocessing.Event` signaled when comparison completes
- `unpacking_finished_event`: `multiprocessing.Event` signaled when expected unpacking count completes
- `unpacking_finished_counter`: `multiprocessing.Value` tracking unpacking task completions

**Queue Fixtures:**
- `post_analysis_queue`: Output queue containing `(uid, plugin, result)` tuples after analysis
- `post_unpack_queue`: Output queue containing unpacked `FileObject` instances

**Sources:** [src/test/integration/scheduler/test_unpack_analyse_and_compare.py:22-32](), [src/test/integration/scheduler/test_regression_virtual_file_path.py:32-36]()

---

## Full Pipeline Testing

Full pipeline tests validate the complete firmware processing workflow from initial unpacking through analysis execution and comparison generation. These tests enable the `pipeline=True` configuration to connect scheduler outputs to inputs.

### Complete Pipeline Test Flow

```mermaid
graph TB
    subgraph "Test Setup"
        TestFW1["Firmware 1<br/>test.zip"]
        TestFW2["Firmware 2<br/>regression_one"]
        SetupMeta["Set metadata:<br/>version, vendor, device_name,<br/>device_class, release_date"]
    end
    
    subgraph "Unpacking Phase"
        StoreFile["unpacking_scheduler.unpacker<br/>.file_storage_system.store_file"]
        AddUnpackTask["unpacking_scheduler.add_task"]
        UnpackProcess["UnpackingScheduler<br/>Extracts files via Docker"]
        PostUnpackQ["post_unpack_queue<br/>Unpacked FileObjects"]
    end
    
    subgraph "Analysis Phase"
        AnalysisProcess["AnalysisScheduler<br/>Runs plugins on all files"]
        MandatoryPlugins["file_type + file_hashes<br/>Run on all objects"]
        ScheduledPlugins["User-scheduled plugins<br/>e.g., crypto_material"]
        PostAnalysisQ["post_analysis_queue<br/>(uid, plugin, result)"]
    end
    
    subgraph "Synchronization"
        WaitAnalysis["analysis_finished_event.wait<br/>timeout=20"]
        CheckCount["items_to_analyze parameter<br/>matches completed count"]
    end
    
    subgraph "Comparison Phase"
        CompareID["normalize_compare_id<br/>uid1;uid2"]
        AddCompareTask["comparison_scheduler.add_task"]
        CompareProcess["ComparisonScheduler<br/>Execute comparison plugins"]
        WaitCompare["comparison_finished_event.wait<br/>timeout=10"]
    end
    
    subgraph "Verification"
        GetResult["comparison_db.get_comparison_result"]
        VerifyPlugins["Verify plugin results:<br/>File_Coverage, Software"]
        VerifyDB["Backend objects in database<br/>with analysis results"]
    end
    
    TestFW1 --> SetupMeta
    TestFW2 --> SetupMeta
    SetupMeta --> StoreFile
    StoreFile --> AddUnpackTask
    AddUnpackTask --> UnpackProcess
    UnpackProcess --> PostUnpackQ
    
    PostUnpackQ -.->|pipeline=True| AnalysisProcess
    AnalysisProcess --> MandatoryPlugins
    AnalysisProcess --> ScheduledPlugins
    MandatoryPlugins --> PostAnalysisQ
    ScheduledPlugins --> PostAnalysisQ
    
    PostAnalysisQ --> WaitAnalysis
    WaitAnalysis --> CheckCount
    
    CheckCount --> CompareID
    CompareID --> AddCompareTask
    AddCompareTask --> CompareProcess
    CompareProcess --> WaitCompare
    
    WaitCompare --> GetResult
    GetResult --> VerifyPlugins
    GetResult --> VerifyDB
```

**Sources:** [src/test/integration/scheduler/test_unpack_analyse_and_compare.py:22-56]()

### Example: Complete Pipeline Test

The `test_unpack_analyse_and_compare` test demonstrates the full workflow:

[src/test/integration/scheduler/test_unpack_analyse_and_compare.py:33-40]()

```python
test_fw_1 = Firmware(file_path=f'{get_test_data_dir()}/container/test.zip')
test_fw_2 = Firmware(file_path=f'{get_test_data_dir()}/regression_one')

for fw in [test_fw_1, test_fw_2]:
    fw.version, fw.vendor, fw.device_name, fw.device_class = ['foo'] * 4
    fw.release_date = '2017-01-01'
    unpacking_scheduler.unpacker.file_storage_system.store_file(fw)
    unpacking_scheduler.add_task(fw)
```

The test then waits for analysis completion and verifies comparison results:

[src/test/integration/scheduler/test_unpack_analyse_and_compare.py:42-56]()

**Expected Results Validation:**

The test verifies specific comparison plugin outputs defined in module-level constants:

[src/test/integration/scheduler/test_unpack_analyse_and_compare.py:8-11]()

```python
_expected_result = {
    'File_Coverage': {'files_in_common': {'all': [], 'collapse': False}},
    'Software': {'Compare Skipped': {'all': 'Required analyses not present: ...'}},
}
```

**Sources:** [src/test/integration/scheduler/test_unpack_analyse_and_compare.py:22-56]()

---

## Component-Level Integration Tests

Component-level tests verify individual scheduler components in isolation or in limited pipelines, using mock database interfaces to reduce dependencies.

### Unpacking-Only Tests

Tests that verify only the unpacking scheduler without triggering analysis:

[src/test/integration/scheduler/test_unpack_only.py:8-24]()

```python
@pytest.mark.SchedulerTestConfig(backend_db_class=MockDbInterface)
class TestFileAddition:
    def test_unpack_only(self, unpacking_scheduler, post_unpack_queue):
        test_fw = Firmware(file_path=f'{get_test_data_dir()}/container/test.zip')
        unpacking_scheduler.add_task(test_fw)
        
        processed_container = post_unpack_queue.get(timeout=5)
        
        assert len(processed_container.files_included) == 3
```

The test verifies that the unpacking process correctly extracts all contained files and populates the `files_included` set with expected UIDs.

**Sources:** [src/test/integration/scheduler/test_unpack_only.py:8-24]()

### Unpacking and Analysis Tests

Tests that verify unpacking followed by analysis without comparison:

[src/test/integration/scheduler/test_unpack_and_analyse.py:8-29]()

The test configuration enables `pipeline=True` to connect unpacking output to analysis input:

```python
@pytest.mark.SchedulerTestConfig(
    pipeline=True,
    backend_db_class=MockDbInterface,
)
def test_unpack_and_analyse(self, analysis_scheduler, unpacking_scheduler, post_analysis_queue):
    # ... test implementation
```

Results are collected from `post_analysis_queue` and organized by UID and plugin:

[src/test/integration/scheduler/test_unpack_and_analyse.py:19-29]()

```python
processed_container = {}
for _ in range(4 * 2):  # 4 files × 2 mandatory plugins
    uid, plugin, analysis_result = post_analysis_queue.get(timeout=3)
    processed_container.setdefault(uid, {}).setdefault(plugin, {})
    processed_container[uid][plugin] = analysis_result
```

**Sources:** [src/test/integration/scheduler/test_unpack_and_analyse.py:8-29]()

---

## Virtual File Path Testing

Virtual file path (VFP) integration tests verify correct path tracking when files appear in multiple firmware images or at multiple locations within a single firmware.

### VFP Test Scenarios

```mermaid
graph TB
    subgraph "Scenario 1: File in Multiple Firmwares"
        FW1["Firmware 1<br/>regression_one<br/>FIRST_ROOT_ID"]
        FW2["Firmware 2<br/>regression_two<br/>SECOND_ROOT_ID"]
        SharedFile["Shared File<br/>TARGET_UID<br/>49543bc7..."]
        
        FW1 -->|"/test"| SharedFile
        FW2 -->|"/test"| SharedFile
    end
    
    subgraph "Scenario 2: Duplicate File in Single Firmware"
        FW3["Firmware<br/>vfp_test.zip"]
        DupParent1["Parent 1<br/>DUPLICATE_PARENT_1"]
        DupParent2["Parent 2<br/>DUPLICATE_PARENT_2"]
        DupFile["Duplicate File<br/>DUPLICATE_UID<br/>4d654c20..."]
        
        FW3 --> DupParent1
        FW3 --> DupParent2
        DupParent1 -->|"/folder/inner.zip"| DupFile
        DupParent2 -->|"/inner.zip"| DupFile
    end
    
    subgraph "VFP Structure Verification"
        VFPDict["virtual_file_path dict:<br/>{<br/>  root_uid_1: [paths],<br/>  root_uid_2: [paths]<br/>}"]
        DBCheck["frontend_db.get_object<br/>Retrieve from database"]
        UnpackOnce["Unpacking skipped on 2nd occurrence<br/>VFPs still updated"]
    end
    
    SharedFile --> VFPDict
    DupFile --> VFPDict
    VFPDict --> DBCheck
    DupFile --> UnpackOnce
```

**Sources:** [src/test/integration/scheduler/test_regression_virtual_file_path.py:14-20](), [src/test/integration/scheduler/test_regression_virtual_file_path.py:32-52]()

### Multi-Root VFP Test

The `test_check_collision` test verifies that a file appearing in two different firmware images has both root UIDs in its VFP mapping:

[src/test/integration/scheduler/test_regression_virtual_file_path.py:31-52]()

```python
@pytest.mark.SchedulerTestConfig(items_to_unpack=4)
def test_check_collision(frontend_db, unpacking_scheduler, ...):
    add_test_file(unpacking_scheduler, 'regression_one')
    assert unpacking_finished_event.wait(timeout=25)
    
    add_test_file(unpacking_scheduler, 'regression_two')
    assert unpacking_finished_event.wait(timeout=25)
    
    fo_from_db = frontend_db.get_object(TARGET_UID)
    assert len(fo_from_db.virtual_file_path) == 2
    assert FIRST_ROOT_ID in fo_from_db.virtual_file_path
    assert fo_from_db.virtual_file_path[FIRST_ROOT_ID] == ['/test']
```

**Sources:** [src/test/integration/scheduler/test_regression_virtual_file_path.py:31-52]()

### Unpacking Skip with VFP Update

The `test_unpacking_skip` test verifies that when a duplicate file is encountered, unpacking is skipped but VFPs are still correctly updated:

[src/test/integration/scheduler/test_regression_virtual_file_path.py:55-74]()

The test collects all unpacked objects from the queue and verifies the duplicate appears only once:

```python
unpacked_objects = _collect_unpacked_files(post_unpack_queue)
assert unpacked_objects.count(DUPLICATE_UID) == 1, 'unpacking should be skipped'
```

But both parent paths are present in the VFP structure:

```python
fo_from_db = frontend_db.get_object(DUPLICATE_UID)
assert fo_from_db.virtual_file_path == {
    DUPLICATE_PARENT_1: ['/folder/inner.zip'],
    DUPLICATE_PARENT_2: ['/inner.zip'],
}
```

**Sources:** [src/test/integration/scheduler/test_regression_virtual_file_path.py:55-74](), [src/test/integration/scheduler/test_regression_virtual_file_path.py:76-83]()

---

## Tag Propagation Testing

Tag propagation tests verify that analysis tags set on child files are correctly aggregated and propagated to parent firmware objects.

### Tag Propagation Flow

[src/test/integration/scheduler/test_cycle_with_tags.py:9-31]()

```python
@pytest.mark.SchedulerTestConfig(
    items_to_analyze=15,  # 5 objects × 3 analyses
    pipeline=True,
)
def test_run_analysis_with_tag(self, analysis_finished_event, unpacking_scheduler, ...):
    test_fw = Firmware(file_path=f'{get_test_data_dir()}/container/with_key.7z')
    test_fw.scheduled_analysis = ['crypto_material']
    
    unpacking_scheduler.add_task(test_fw)
    assert analysis_finished_event.wait(timeout=20)
```

The test verifies two levels of tag storage:

1. **Analysis-level tags** on the child file containing the key:
   [src/test/integration/scheduler/test_cycle_with_tags.py:25-26]()
   ```python
   processed_fo = backend_db.get_object(uid_of_key_file, analysis_filter=['crypto_material'])
   assert processed_fo.processed_analysis['crypto_material']['tags']
   ```

2. **Propagated tags** on the parent firmware:
   [src/test/integration/scheduler/test_cycle_with_tags.py:28-30]()
   ```python
   processed_fw = backend_db.get_object(test_fw.uid, analysis_filter=['crypto_material'])
   assert processed_fw.analysis_tags
   assert processed_fw.analysis_tags['crypto_material']['private_key_inside']
   ```

**Sources:** [src/test/integration/scheduler/test_cycle_with_tags.py:6-31]()

---

## Statistics Integration Testing

Statistics integration tests verify the `StatsUpdater` component's ability to aggregate data from database entries and compute statistics across multiple firmware and file objects.

### Statistics Test Pattern

```mermaid
graph TB
    subgraph "Test Data Setup"
        CreateFW["create_test_firmware<br/>create_test_file_object"]
        SetAnalysis["Set processed_analysis<br/>with plugin summaries"]
        InsertDB["backend_db.add_object<br/>Store in database"]
    end
    
    subgraph "Statistics Generation"
        StatsUpdater["StatsUpdater instance<br/>stats_updater fixture"]
        SetMatch["stats_updater.set_match<br/>Optional query filter"]
        GetStats["get_*_stats methods:<br/>- get_general_stats<br/>- get_mitigation_stats<br/>- get_vulnerability_stats<br/>- get_file_type_stats<br/>- get_unpacking_stats"]
    end
    
    subgraph "Query Execution"
        JoinFW["JOIN firmware_entry<br/>Filter by metadata"]
        JoinAnalysis["JOIN analysis_entry<br/>Aggregate summaries"]
        CountDistinct["COUNT DISTINCT<br/>Group by categories"]
    end
    
    subgraph "Verification"
        CheckCounts["Verify counts:<br/>[(label, count), ...]"]
        CheckPercentages["Verify percentages:<br/>[(label, count, pct), ...]"]
        CheckFiltering["Verify query filters<br/>work correctly"]
    end
    
    CreateFW --> SetAnalysis
    SetAnalysis --> InsertDB
    InsertDB --> StatsUpdater
    
    StatsUpdater --> SetMatch
    SetMatch --> GetStats
    GetStats --> JoinFW
    GetStats --> JoinAnalysis
    JoinFW --> CountDistinct
    JoinAnalysis --> CountDistinct
    
    CountDistinct --> CheckCounts
    CountDistinct --> CheckPercentages
    CountDistinct --> CheckFiltering
```

**Sources:** [src/test/integration/statistic/test_update.py:10-26](), [src/test/integration/statistic/test_update.py:28-49]()

### Example: Mitigation Statistics Test

[src/test/integration/statistic/test_update.py:28-49]()

The test creates file objects with specific mitigation summary data:

```python
mitigation_plugin_summaries = [
    [
        ['RELRO disabled', 'NX disabled', 'CANARY disabled', ...],
        ['RELRO disabled', 'NX enabled', 'CANARY enabled', ...],
    ]
]
_add_objects_with_summary('exploit_mitigations', mitigation_plugin_summaries, backend_db)
```

Then verifies the aggregated statistics with counts and percentages:

```python
stats = stats_updater.get_exploit_mitigations_stats().get('exploit_mitigations')
expected = [
    ('NX enabled', 1, 0.5),
    ('NX disabled', 1, 0.5),
    ('Canary enabled', 1, 0.5),
    # ...
]
```

### Common Statistics Test Patterns

| Test | Plugin | Verified Aggregation |
|------|--------|---------------------|
| `test_get_general_stats` | - | Firmware count, unique file count |
| `test_get_mitigation_stats` | `exploit_mitigations` | Security feature counts and percentages |
| `test_get_vulnerability_stats` | `known_vulnerabilities` | CVE occurrence counts |
| `test_fw_meta_stats` | - | Vendor and device class distributions |
| `test_file_type_stats` | `file_type` | MIME type distributions |
| `test_get_unpacking_stats` | `unpacker` | Unpacker usage, data loss ratios, entropy |
| `test_get_architecture_stats` | `cpu_architecture` | Architecture frequency analysis |
| `test_get_executable_stats` | `file_type` | ELF property distributions |
| `test_get_ip_stats` | `ip_and_uri_finder` | IP address and URI extraction |
| `test_get_software_components_stats` | `software_components` | Software component occurrence |

**Sources:** [src/test/integration/statistic/test_update.py:15-339]()

### Query Filter Testing

Statistics tests verify that query filters correctly limit results to matching firmware:

[src/test/integration/statistic/test_update.py:61-63]()

```python
stats_updater.set_match({'vendor': 'test_vendor'})
stats = stats_updater.get_known_vulnerabilities_stats().get('known_vulnerabilities')
assert sorted(stats) == [('Heartbleed', 2), ('WPA_Key_Hardcoded', 1)]
```

[src/test/integration/statistic/test_update.py:91-93]()

```python
stats_updater.set_match({'device_class': 'class1'})
stats = stats_updater.get_firmware_meta_stats()
assert stats['vendor'] == [('vendor1', 1), ('vendor2', 1)]
```

**Sources:** [src/test/integration/statistic/test_update.py:61-93]()

---

## Mock Components for Testing

Integration tests use mock implementations of resource-intensive components to reduce dependencies while maintaining interface compatibility.

### MockDbInterface

The `MockDbInterface` provides an in-memory dictionary-based database replacement:

[src/test/integration/common.py:32-46]()

```python
class MockDbInterface:
    def __init__(self, *_, **__):
        self._objects = {}
    
    def add_object(self, fo_fw):
        self._objects[fo_fw.uid] = fo_fw
    
    def get_analysis(self, *_):
        pass
    
    def add_analysis(self, *_):
        pass
```

This mock is used when tests don't require real database persistence:

[src/test/integration/scheduler/test_unpack_only.py:8]()

```python
@pytest.mark.SchedulerTestConfig(backend_db_class=MockDbInterface)
```

**Sources:** [src/test/integration/common.py:32-46]()

### MockFSOrganizer

The `MockFSOrganizer` provides a temporary directory-based file storage system:

[src/test/integration/common.py:5-29]()

```python
class MockFSOrganizer:
    def __init__(self, *_, **__):
        self._data_folder = TemporaryDirectory()
    
    def store_file(self, file_object):
        destination_path = Path(self.generate_path_from_uid(file_object.uid))
        destination_path.write_bytes(file_object.binary)
        file_object.file_path = str(destination_path)
    
    def generate_path_from_uid(self, uid):
        return str(Path(self._data_folder.name) / uid)
    
    def shutdown(self):
        self._data_folder.cleanup()
```

The mock automatically cleans up temporary files on test completion through the `__del__` method.

**Sources:** [src/test/integration/common.py:5-29]()

---

## Synchronization and Timing

Integration tests use multiprocessing synchronization primitives to coordinate between test code and scheduler processes running in separate workers.

### Event-Based Synchronization

```mermaid
graph LR
    subgraph "Test Process"
        SubmitTask["Submit firmware<br/>to scheduler"]
        WaitEvent["event.wait<br/>timeout=20"]
        Verify["Verify results<br/>from database/queue"]
    end
    
    subgraph "Worker Processes"
        ProcessTasks["Process tasks<br/>in parallel"]
        IncrementCounter["Increment completion<br/>counter"]
        CheckThreshold["Counter >= expected?"]
        SetEvent["event.set<br/>Signal completion"]
    end
    
    SubmitTask --> ProcessTasks
    ProcessTasks --> IncrementCounter
    IncrementCounter --> CheckThreshold
    CheckThreshold -->|Yes| SetEvent
    CheckThreshold -->|No| ProcessTasks
    SetEvent --> WaitEvent
    WaitEvent --> Verify
```

**Sources:** [src/test/integration/scheduler/test_unpack_analyse_and_compare.py:42](), [src/test/integration/scheduler/test_cycle_with_tags.py:23]()

### Event Wait Pattern

Tests wait for completion events with timeouts to prevent hanging on failures:

[src/test/integration/scheduler/test_unpack_analyse_and_compare.py:42]()
```python
assert analysis_finished_event.wait(timeout=20)
```

[src/test/integration/scheduler/test_unpack_analyse_and_compare.py:48]()
```python
assert comparison_finished_event.wait(timeout=10)
```

The assertion fails if the timeout expires, clearly indicating that expected processing did not complete.

**Sources:** [src/test/integration/scheduler/test_unpack_analyse_and_compare.py:42-48]()

### Counter-Based Tracking

The `unpacking_finished_counter` tracks progress and can be reset between test phases:

[src/test/integration/scheduler/test_regression_virtual_file_path.py:38-41]()

```python
add_test_file(unpacking_scheduler, 'regression_one')
assert unpacking_finished_event.wait(timeout=25)
unpacking_finished_counter.value = 0
unpacking_finished_event.clear()
```

This allows testing sequential firmware processing while verifying each stage completes before starting the next.

**Sources:** [src/test/integration/scheduler/test_regression_virtual_file_path.py:38-44]()

### Queue-Based Result Collection

Tests collect results from output queues with timeouts to detect missing expected results:

[src/test/integration/scheduler/test_unpack_and_analyse.py:21]()
```python
uid, plugin, analysis_result = post_analysis_queue.get(timeout=3)
```

The helper function `_collect_unpacked_files` demonstrates complete queue draining:

[src/test/integration/scheduler/test_regression_virtual_file_path.py:76-83]()

```python
def _collect_unpacked_files(queue: Queue) -> list[str]:
    result = []
    while True:
        try:
            fo = queue.get(timeout=0)
            result.append(fo.uid)
        except Empty:
            return result
```

**Sources:** [src/test/integration/scheduler/test_unpack_and_analyse.py:21](), [src/test/integration/scheduler/test_regression_virtual_file_path.py:76-83]()

### Flaky Test Handling

Tests that depend on timing or system load use the `@pytest.mark.flaky` decorator:

[src/test/integration/scheduler/test_regression_virtual_file_path.py:30-31]()

```python
@pytest.mark.flaky(reruns=3)  # test may fail when the CI is very busy
@pytest.mark.SchedulerTestConfig(items_to_unpack=4)
def test_check_collision(...):
```

This automatically retries failed tests up to 3 times, reducing false failures from resource contention in CI environments.

**Sources:** [src/test/integration/scheduler/test_regression_virtual_file_path.py:30](), [src/test/integration/scheduler/test_regression_virtual_file_path.py:54]()

---

## Test Data Management

Integration tests use structured test data located in the test data directory, accessed through helper functions.

### Test Data Location

Test firmware files are stored under the path returned by `get_test_data_dir()`:

[src/test/integration/scheduler/test_unpack_analyse_and_compare.py:33-34]()
```python
test_fw_1 = Firmware(file_path=f'{get_test_data_dir()}/container/test.zip')
test_fw_2 = Firmware(file_path=f'{get_test_data_dir()}/regression_one')
```

### Common Test Files

| Test File | Purpose | Used In |
|-----------|---------|---------|
| `container/test.zip` | Standard container with 3 files | Unpacking, analysis pipeline tests |
| `container/with_key.7z` | Container with cryptographic material | Tag propagation tests |
| `regression_one` | Reference firmware for VFP collision | VFP multi-root tests |
| `regression_two` | Second firmware sharing files | VFP multi-root tests |
| `vfp_test.zip` | Container with duplicate files | VFP duplicate handling tests |

**Sources:** [src/test/integration/scheduler/test_unpack_analyse_and_compare.py:33-34](), [src/test/integration/scheduler/test_cycle_with_tags.py:16](), [src/test/integration/scheduler/test_regression_virtual_file_path.py:38-62]()

### Firmware Metadata Setup

Tests set required metadata fields before submitting firmware for processing:

[src/test/integration/scheduler/test_unpack_analyse_and_compare.py:36-38]()
```python
fw.version, fw.vendor, fw.device_name, fw.device_class = ['foo'] * 4
fw.release_date = '2017-01-01'
```

[src/test/integration/scheduler/test_regression_virtual_file_path.py:24-26]()
```python
firmware.release_date = '1990-01-16'
firmware.version, firmware.vendor, firmware.device_name, firmware.device_class = ['foo'] * 4
```

These fields are required by the database schema but typically use placeholder values in integration tests since the tests focus on processing logic rather than metadata accuracy.

**Sources:** [src/test/integration/scheduler/test_unpack_analyse_and_compare.py:36-39](), [src/test/integration/scheduler/test_regression_virtual_file_path.py:24-27]()