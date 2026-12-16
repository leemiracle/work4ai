# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level overview of EMBArk, the web-based enterprise interface for the EMBA firmware security scanner. This page introduces the system architecture, core components, and primary functionality of EMBArk as a centralized firmware analysis platform.

For detailed installation instructions, see [Getting Started](#2). For information about specific subsystems like the analysis engine or worker management, see [Core Systems](#3). For user interface components and frontend development, see [User Interface](#4).

## What is EMBArk

EMBArk is a Django-based web application that serves as an enterprise interface for the EMBA (Embedded Analyzer) firmware security scanner. The system enables centralized firmware analysis with the motto "Scan, Identify, Track, Report." 

**Key Capabilities:**
- **Centralized Analysis**: Web-based interface for uploading and analyzing firmware images
- **Distributed Processing**: SSH-managed worker nodes for scalable analysis across multiple systems  
- **Real-time Monitoring**: WebSocket-based progress tracking during analysis execution
- **Enterprise Dashboard**: Aggregated reporting and visualization of security findings
- **Multi-user Support**: Role-based access control with team management
- **Data Management**: Import/export capabilities for analysis results and device tracking

Sources: [README.md:16-22]()

## System Architecture Overview

EMBArk follows a layered architecture with distinct separation between the web interface, core processing services, and data storage layers.

```mermaid
graph TB
    subgraph "Web Layer"
        WebUI["Web Interface<br/>Django Templates + JavaScript"]
        RestAPI["REST API<br/>Django REST Framework"]
        WebSockets["WebSocket Handler<br/>Daphne ASGI"]
    end
    
    subgraph "Django Applications"
        UploaderApp["uploader<br/>File management & validation"]
        DashboardApp["dashboard<br/>Analysis visualization"]
        UsersApp["users<br/>Authentication & permissions"] 
        PorterApp["porter<br/>Data import/export"]
        TrackerApp["tracker<br/>Device & version tracking"]
    end
    
    subgraph "Core Services"
        BoundedExecutor["BoundedExecutor<br/>Analysis task management"]
        WorkerOrchestrator["Worker Orchestrator<br/>Distributed execution"]
        LogReader["Log Reader<br/>Real-time progress monitoring"]
        ReportGenerator["Report Generator<br/>HTML report serving"]
    end
    
    subgraph "External Integration"
        EMBAScanner["EMBA Scanner<br/>Git submodule integration"]
        SSHWorkers["Remote Worker Nodes<br/>SSH-managed execution"]
    end
    
    subgraph "Data Storage"
        MySQLDB["MySQL Database<br/>Analysis results & metadata"]
        RedisCache["Redis<br/>Task queue & session cache"]
        FileSystem["File System<br/>Firmware files & logs"]
    end
    
    WebUI --> UploaderApp
    WebUI --> DashboardApp
    WebUI --> UsersApp
    RestAPI --> UploaderApp
    RestAPI --> PorterApp
    
    UploaderApp --> BoundedExecutor
    DashboardApp --> ReportGenerator
    PorterApp --> MySQLDB
    TrackerApp --> MySQLDB
    
    BoundedExecutor --> EMBAScanner
    BoundedExecutor --> WorkerOrchestrator
    WorkerOrchestrator --> SSHWorkers
    
    LogReader --> WebSockets
    BoundedExecutor --> LogReader
    
    UploaderApp --> FileSystem
    BoundedExecutor --> MySQLDB
    BoundedExecutor --> RedisCache
```

Sources: [README.md:18-22]()

## Core Component Relationships

This diagram shows the primary classes and modules that implement EMBArk's core functionality, mapping natural language concepts to specific code entities.

```mermaid
graph LR
    subgraph "Django Project Structure"
        EmbarkProject["embark/<br/>Django project root"]
        SettingsModule["embark.settings<br/>Configuration management"]
        UrlsModule["embark.urls<br/>URL routing"]
    end
    
    subgraph "Application Modules"
        UploaderViews["uploader.views<br/>FirmwareUploadView"]
        UploaderModels["uploader.models<br/>FirmwareAnalysis"]
        DashboardViews["dashboard.views<br/>MainDashboardView"]
        UsersViews["users.views<br/>UserManagementView"]
        PorterViews["porter.views<br/>ImportExportView"]
    end
    
    subgraph "Business Logic Classes"
        BoundedExecutorClass["BoundedExecutor<br/>Analysis execution controller"]
        WorkerManagerClass["WorkerManager<br/>SSH worker coordination"]
        LogReaderClass["LogReader<br/>Real-time log processing"]
        ReportServerClass["ReportServer<br/>HTML report serving"]
    end
    
    subgraph "Data Models"
        FirmwareModel["FirmwareAnalysis<br/>Core analysis entity"]
        UserModel["User<br/>Django auth integration"]
        WorkerModel["Worker<br/>Remote node configuration"]
        ResultModel["Result<br/>Analysis findings storage"]
    end
    
    subgraph "Infrastructure"
        DockerCompose["docker-compose.yml<br/>Service orchestration"]
        InstallerScript["installer.sh<br/>System setup automation"]
        RunServerScript["run-server.sh<br/>Server startup management"]
    end
    
    EmbarkProject --> UploaderViews
    EmbarkProject --> DashboardViews
    SettingsModule --> DockerCompose
    
    UploaderViews --> BoundedExecutorClass
    UploaderModels --> FirmwareModel
    DashboardViews --> ReportServerClass
    
    BoundedExecutorClass --> WorkerManagerClass
    BoundedExecutorClass --> LogReaderClass
    WorkerManagerClass --> WorkerModel
    
    FirmwareModel --> ResultModel
    UsersViews --> UserModel
    
    InstallerScript --> DockerCompose
    RunServerScript --> EmbarkProject
```

Sources: [README.md:32-68]()

## Technology Stack

EMBArk is built on a modern web technology stack optimized for enterprise firmware security analysis:

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Web Framework** | Django 3.x+ | Primary web application framework |
| **Database** | MySQL 8.0 | Primary data persistence |
| **Cache/Queue** | Redis 5+ | Task queuing and session caching |
| **Frontend** | Bootstrap + Chart.js | Responsive UI and data visualization |
| **WebSockets** | Daphne ASGI | Real-time progress updates |
| **Containerization** | Docker Compose | Service orchestration |
| **Analysis Backend** | EMBA Scanner | Firmware security analysis engine |
| **Worker Communication** | SSH | Remote worker node management |

Sources: [README.md:9](), [README.md:44-68]()

## Key Features

### Enterprise Web Interface
- Role-based access control with granular permissions
- Multi-user team management and collaboration
- Responsive web design for desktop and mobile access
- RESTful API with Swagger documentation

### Distributed Analysis
- Local and remote worker node support via SSH
- Automatic load balancing across available workers  
- Real-time progress monitoring with WebSocket updates
- Fault-tolerant execution with automatic retry mechanisms

### Comprehensive Reporting
- Interactive dashboards with Chart.js visualizations
- HTML report generation and serving
- Data export capabilities for integration with external tools
- Device and vendor tracking for asset management

### EMBA Integration
- Git submodule integration with EMBA scanner
- Seamless firmware analysis workflow
- Support for various firmware formats and architectures
- Automated result parsing and database storage

Sources: [README.md:18-23]()

## Deployment Architecture

EMBArk supports multiple deployment scenarios from single-node development to distributed enterprise deployments:

```mermaid
graph TB
    subgraph "Single Node Deployment"
        SingleHost["EMBArk Host Server"]
        SingleDocker["Docker Services<br/>MySQL + Redis"]
        SingleEMBA["Local EMBA Analysis"]
    end
    
    subgraph "Distributed Deployment"
        MasterNode["EMBArk Master Node<br/>Web interface + coordination"]
        WorkerNode1["Worker Node 1<br/>SSH + EMBA"]
        WorkerNode2["Worker Node 2<br/>SSH + EMBA"]
        WorkerNodeN["Worker Node N<br/>SSH + EMBA"]
        SharedStorage["Shared Storage<br/>NFS or similar"]
    end
    
    subgraph "External Access"
        WebBrowser["Web Browser<br/>HTTPS access"]
        APIClient["API Clients<br/>REST API access"]
        MobileDevice["Mobile Device<br/>Responsive UI"]
    end
    
    SingleHost --> SingleDocker
    SingleHost --> SingleEMBA
    
    MasterNode --> WorkerNode1
    MasterNode --> WorkerNode2  
    MasterNode --> WorkerNodeN
    MasterNode --> SharedStorage
    
    WebBrowser --> MasterNode
    APIClient --> MasterNode
    MobileDevice --> MasterNode
    
    WebBrowser --> SingleHost
    APIClient --> SingleHost
```

Sources: [README.md:32-68]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Pipfile](Pipfile)
- [Pipfile.lock](Pipfile.lock)
- [dev-tools/debug-server-start.sh](dev-tools/debug-server-start.sh)
- [docker-compose.yml](docker-compose.yml)
- [helper/helper_embark_general.sh](helper/helper_embark_general.sh)
- [installer.sh](installer.sh)
- [run-server.sh](run-server.sh)

</details>



This document provides step-by-step instructions for installing, configuring, and running EMBArk for the first time. It covers both deployment and development installation modes, Docker service configuration, and initial server startup.

For detailed information about individual components after installation, see [Installation and Setup](#2.1), [Docker Configuration](#2.2), [Application Settings](#2.3), and [Running the Server](#2.4). For development-specific tooling and processes, see [Development Environment](#7.1).

## Overview

EMBArk installation involves three main phases: system preparation, EMBA integration, and service deployment. The system provides two primary installation modes through the `installer.sh` script: default mode for production deployment and developer mode for local development.

## Installation Modes

EMBArk supports multiple installation modes through command-line flags passed to the main installation script.

### Installation Mode Options

| Mode | Flag | Purpose | Target Environment |
|------|------|---------|-------------------|
| Default | `-d` | Production deployment with Apache/WSGI | Production servers |
| Developer | `-F` | Development environment with Django dev server | Local development |
| EMBA Only | `-e` | Install only the EMBA scanner component | Minimal installations |
| No EMBA | `-s` | Install EMBArk without EMBA (combine with -d/-F) | Testing/specialized setups |
| Reinstall | `-r` + `-d/-F` | Reinstall while preserving user data | System updates |
| Uninstall | `-U` | Complete system removal | System cleanup |

**Installation Flow Overview**

```mermaid
graph TD
    Start["installer.sh"] --> ParseFlags["Parse Command Flags"]
    ParseFlags --> CheckMode{Installation Mode?}
    
    CheckMode -->|"-d"| DefaultMode["install_embark_default()"]
    CheckMode -->|"-F"| DevMode["install_embark_dev()"]
    CheckMode -->|"-e"| EMBAOnly["install_emba()"]
    CheckMode -->|"-U"| Uninstall["uninstall()"]
    
    DefaultMode --> InstallDebs["install_debs()"]
    DevMode --> InstallDebs
    EMBAOnly --> InstallDebs
    
    InstallDebs --> WriteEnv["write_env()"]
    WriteEnv --> CreateCA["create_ca()"]
    CreateCA --> InstallEMBA["install_emba()"]
    
    InstallEMBA --> SetupDirs["Create Directory Structure"]
    SetupDirs --> DockerSetup["Docker Compose Setup"]
    DockerSetup --> ServiceConfig["Configure Services"]
    
    ServiceConfig --> DefaultDone["Production Ready"]
    ServiceConfig --> DevDone["Development Ready"]
```

**Sources:** [installer.sh:41-53](), [installer.sh:321-418](), [installer.sh:420-507](), [installer.sh:139-155]()

## Prerequisites and System Preparation

The installation process automatically handles system dependencies through the `install_debs()` function, which installs required packages based on the target environment.

### Core Dependencies

**System Requirements**
- Ubuntu/Debian-based Linux distribution
- Root privileges for installation
- Minimum 4GB available disk space
- Git (for EMBA submodule management)
- Docker and Docker Compose
- Python 3.x with pip and pipenv

**Directory Structure Creation**

```mermaid
graph TB
    Root["/"] --> VarWww["/var/www/"]
    VarWww --> Media["/var/www/media/"]
    VarWww --> Static["/var/www/static/"]
    VarWww --> EmbarkCode["/var/www/embark/"]
    VarWww --> EmbaLogs["/var/www/emba_logs/"]
    VarWww --> Conf["/var/www/conf/"]
    
    Media --> LogZip["/var/www/media/log_zip/"]
    Media --> Active["/var/www/active/"]
    
    ProjectRoot["Project Directory"] --> EmbarkDB["./embark_db/"]
    ProjectRoot --> Cert["./cert/"]
    ProjectRoot --> Safe["./safe/"]
    ProjectRoot --> EmbaSubmodule["./emba/"]
    ProjectRoot --> EnvFile["./.env"]
```

**Sources:** [installer.sh:344-367](), [installer.sh:456-474](), [installer.sh:231-301]()

## Environment Configuration

The installation process generates a secure `.env` file containing database credentials, Django settings, and service configuration through the `write_env()` function.

### Environment Variables

**Core Configuration Variables**
- `DATABASE_*` - MySQL connection parameters
- `REDIS_*` - Redis cache configuration  
- `SECRET_KEY` - Django cryptographic key
- `DJANGO_SUPERUSER_*` - Initial admin account
- `EMBARK_INSTALL` - Installation mode marker
- `EMBA_INSTALL` - EMBA integration type

**Configuration Generation Process**

```mermaid
sequenceDiagram
    participant IS as "installer.sh"
    participant ENV as ".env file"
    participant SAFE as "./safe/ directory"
    participant DOCKER as "Docker Services"
    
    IS->>SAFE: Check for existing configurations
    SAFE-->>IS: Return saved credentials (if any)
    
    IS->>ENV: Generate new passwords with openssl
    IS->>ENV: Create Django SECRET_KEY
    IS->>ENV: Write database configuration
    IS->>ENV: Set Docker network IPs
    
    ENV->>DOCKER: Supply environment variables
    DOCKER-->>IS: Confirm service startup
    
    IS->>SAFE: Save password history
```

**Sources:** [installer.sh:83-137](), [installer.sh:74-81](), [installer.sh:143-152]()

## Docker Services Configuration

EMBArk relies on two containerized services defined in `docker-compose.yml`: a MySQL database and Redis cache server.

### Service Architecture

**Docker Network Configuration**

```mermaid
graph LR
    subgraph "embark_backend Network (172.22.0.0/16)"
        MySQL["embark_db<br/>mysql:latest<br/>172.22.0.5:3306"]
        Redis["embark_redis<br/>redis:5<br/>172.22.0.8:7777"]
    end
    
    subgraph "Host System"
        EMBArk["EMBArk Application<br/>Django + Apache/WSGI"]
        EnvFile[".env Configuration"]
    end
    
    EMBArk -->|"DATABASE_HOST=172.22.0.5"| MySQL
    EMBArk -->|"REDIS_HOST=172.22.0.8"| Redis
    EnvFile --> EMBArk
    
    subgraph "Persistent Storage"
        MySQLData["./embark_db/"]
        MySQLConfig["./mysql.cnf"]
        MySQLInit["./mysql-init/"]
    end
    
    MySQL --> MySQLData
    MySQL --> MySQLConfig
    MySQL --> MySQLInit
```

**Sources:** [docker-compose.yml:4-46](), [installer.sh:119-136](), [helper/helper_embark_general.sh:107-141]()

## Server Startup Process

After installation, EMBArk can be started using the `run-server.sh` script, which orchestrates service startup, database initialization, and web server launch.

### Startup Sequence

**Production Server Launch Flow**

```mermaid
sequenceDiagram
    participant Admin as "System Administrator"
    participant RunServer as "run-server.sh"
    participant Docker as "Docker Services"
    participant EMBA as "EMBA Scanner"
    participant Django as "Django Application"
    participant Apache as "Apache WSGI Server"
    
    Admin->>RunServer: sudo ./run-server.sh [options]
    RunServer->>Docker: docker compose up -d
    Docker-->>RunServer: embark_db + embark_redis started
    
    RunServer->>EMBA: Check EMBA installation
    EMBA-->>RunServer: ./emba -d 1 (validation)
    
    RunServer->>Django: pipenv run ./manage.py migrate
    RunServer->>Django: pipenv run ./manage.py createsuperuser
    RunServer->>Django: pipenv run ./manage.py collectstatic
    
    RunServer->>Apache: Launch mod_wsgi server on port 80
    RunServer->>Django: Start daphne ASGI server on port 8001
    RunServer->>Django: Start celery worker with beat scheduler
    
    Apache-->>Admin: HTTP server ready on embark.local
    Django-->>Admin: WebSocket server ready for real-time updates
```

**Sources:** [run-server.sh:178-404](), [run-server.sh:57-86](), [run-server.sh:216-241]()

### Development Environment Startup

For development work, use the debug server script which provides hot reloading and detailed logging.

**Development Server Launch**

```mermaid
graph TB
    DevStart["debug-server-start.sh"] --> CheckEnv["Check Development Environment"]
    CheckEnv --> StartDocker["Start Docker Services"]
    StartDocker --> ActivateVenv["Activate .venv"]
    ActivateVenv --> RunMigrations["python3 ./manage.py migrate"]
    RunMigrations --> CreateSuperuser["python3 ./manage.py createsuperuser"]
    CreateSuperuser --> LoadFixtures["python3 ./manage.py loaddata"]
    LoadFixtures --> StartScheduler["python3 ./manage.py runapscheduler"]
    StartScheduler --> StartCelery["celery -A embark worker --beat"]
    StartCelery --> StartDjango["python3 ./manage.py runserver 0.0.0.0:8001"]
```

**Sources:** [dev-tools/debug-server-start.sh:120-172](), [dev-tools/debug-server-start.sh:35-62]()

## Quick Start Commands

### Standard Installation (Production)
```bash
sudo ./installer.sh -d
sudo ./run-server.sh
```

### Developer Installation
```bash
sudo ./installer.sh -F
sudo ./dev-tools/debug-server-start.sh
```

### Installation with Custom Network Settings
```bash
sudo ./run-server.sh -a 192.168.1.100 -b 192.168.1.0/24 -i 192.168.1.100
```

The installation creates an admin user with credentials stored in the `.env` file. Access the web interface at `http://embark.local` (or your configured IP address) after startup completion.

**Sources:** [installer.sh:41-53](), [run-server.sh:92-132](), [dev-tools/debug-server-start.sh:15-30]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Pipfile](Pipfile)
- [Pipfile.lock](Pipfile.lock)
- [dev-tools/debug-server-start.sh](dev-tools/debug-server-start.sh)
- [helper/helper_embark_general.sh](helper/helper_embark_general.sh)
- [installer.sh](installer.sh)
- [run-server.sh](run-server.sh)

</details>



This document provides comprehensive instructions for installing and configuring EMBArk using the automated installer script. It covers both production (default) and development installation modes, including system prerequisites, environment configuration, and the complete setup process.

For information about Docker container configuration, see [Docker Configuration](#2.2). For details about running the EMBArk server after installation, see [Running the Server](#2.4).

## Installation Modes Overview

EMBArk supports three primary installation modes controlled by the `installer.sh` script:

| Mode | Flag | Description | Target Environment |
|------|------|-------------|-------------------|
| **Default** | `-d` | Production installation with Apache/WSGI | Production servers |
| **Developer** | `-F` | Development environment with debug tools | Development workstations |
| **EMBA Only** | `-e` | Install only the EMBA scanner component | Standalone EMBA usage |

Additional flags include `-s` (skip EMBA installation), `-U` (uninstall), and `-r` (reinstall with dependency refresh).

Sources: [installer.sh:41-53](), [installer.sh:664-705]()

## Installation Architecture

```mermaid
graph TD
    installer["installer.sh"] --> mode_check{"Installation Mode"}
    
    mode_check -->|"-d"| default_install["install_embark_default()"]
    mode_check -->|"-F"| dev_install["install_embark_dev()"]
    mode_check -->|"-e"| emba_only["install_emba()"]
    
    installer --> deps["install_debs()"]
    deps --> docker["Docker CE/Compose"]
    deps --> python["Python3 + pip + pipenv"]
    deps --> build["build-essential"]
    deps --> mysql_client["mysql-client-core-8.0"]
    
    default_install --> user_setup["www-embark user"]
    default_install --> ssl_certs["create_ca()"]
    default_install --> dns_setup["dns_resolve()"]
    default_install --> apache_dirs["/var/www/* directories"]
    default_install --> daemon_service["embark.service"]
    
    dev_install --> dev_tools["npm + geckodriver + linting"]
    dev_install --> local_dirs["./media, ./logs, etc."]
    dev_install --> dev_perms["sudo permissions"]
    
    installer --> env_config["write_env()"]
    env_config --> env_file[".env file"]
    env_file --> db_config["DATABASE_* variables"]
    env_file --> django_config["SECRET_KEY, SUPERUSER_*"]
    
    installer --> emba_setup["EMBA Installation"]
    emba_setup --> git_submodule["git submodule update"]
    emba_setup --> emba_installer["./emba/installer.sh -d"]
    
    installer --> docker_setup["Docker Containers"]
    docker_setup --> mysql_container["embark_db (MySQL 8.0)"]
    docker_setup --> redis_container["embark_redis (Redis 5)"]
```

**Installation Process Flow**
This diagram shows how the `installer.sh` script orchestrates the complete EMBArk setup process, from system dependencies through service configuration.

Sources: [installer.sh:321-418](), [installer.sh:420-507](), [installer.sh:139-178](), [installer.sh:83-137]()

## Prerequisites and System Requirements

### Hardware Requirements
- **Disk Space**: Minimum 4GB available (checked by installer)
- **Memory**: Sufficient RAM for Docker containers and EMBA analysis
- **Architecture**: Linux x86_64 (Ubuntu/Debian recommended)

### Software Prerequisites
The installer automatically installs required system packages via the `install_debs()` function:

```bash
# Core development tools
apt-get install -y git python3 python3-pip build-essential

# Python environment management  
apt-get install -y pipenv python3-dev python3-django

# Docker container orchestration
apt-get install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin

# Additional utilities
apt-get install -y ansifilter sshpass mysql-client-core-8.0
```

The installer validates that all required commands are available and installs missing packages automatically.

Sources: [installer.sh:231-301](), [installer.sh:192-198]()

## Environment Configuration System

```mermaid
graph LR
    save_env["save_old_env()"] --> env_history["./safe/*.env backups"]
    
    write_env_func["write_env()"] --> password_gen["openssl rand -base64 12"]
    write_env_func --> django_secret["get_random_secret_key()"]
    write_env_func --> dotenv_file[".env"]
    
    dotenv_file --> database_vars["DATABASE_NAME=embark<br/>DATABASE_USER=embark<br/>DATABASE_PASSWORD=<random><br/>DATABASE_HOST=172.22.0.5<br/>DATABASE_PORT=3306"]
    
    dotenv_file --> mysql_vars["MYSQL_PASSWORD=<random><br/>MYSQL_USER=embark<br/>MYSQL_DATABASE=embark"]
    
    dotenv_file --> redis_vars["REDIS_HOST=172.22.0.8<br/>REDIS_PORT=7777"]
    
    dotenv_file --> django_vars["SECRET_KEY=<generated><br/>DJANGO_SUPERUSER_USERNAME=admin<br/>DJANGO_SUPERUSER_EMAIL=admin@embark.local<br/>DJANGO_SUPERUSER_PASSWORD=<random>"]
    
    dotenv_file --> python_vars["PYTHONPATH=/pwd:/pwd/embark:/var/www:/var/www/embark"]
    
    dotenv_file --> install_mode["EMBARK_INSTALL=deploy|dev"]
```

**Environment Configuration Generation**
The installer creates a `.env` file with all necessary configuration variables, including randomly generated passwords and Django secret keys.

Sources: [installer.sh:74-137](), [installer.sh:400-402](), [installer.sh:494-497]()

## Default Installation Mode

The default installation mode (`-d` flag) configures EMBArk for production deployment with the following characteristics:

### System User and Permissions
Creates a dedicated system user `www-embark` with specific sudo permissions:
- NOPASSWD access to `/var/www/emba/emba` 
- NOPASSWD access to `/bin/pkill` for process management

### Directory Structure
Establishes the production directory layout under `/var/www/`:

```
/var/www/
├── media/           # Firmware uploads and analysis files
├── static/          # Django static files
├── emba_logs/       # EMBA analysis output logs  
├── active/          # Active analysis tracking
├── conf/            # Apache configuration files
└── embark/          # Django application code
```

### SSL Certificate Generation
The `create_ca()` function generates a complete SSL certificate chain:
- Root CA certificate (`rootCA.crt`) 
- Server certificates for `embark.local` and `embark-ws.local`
- Private keys for both HTTP and WebSocket services

### Service Integration
Installs and enables the `embark.service` systemd unit for automatic startup and process management.

Sources: [installer.sh:321-418](), [installer.sh:180-203](), [installer.sh:303-309](), [installer.sh:344-367]()

## Developer Installation Mode

Developer mode (`-F` flag) creates a local development environment with additional tools and relaxed security:

### Development Tools Installation
```bash
# JavaScript development tools
npm install -g jshint @stoplight/spectral-cli

# Browser automation for testing
wget geckodriver-v0.33.0-linux64.tar.gz
tar -xvf geckodriver-v0.33.0-linux64.tar.gz
mv geckodriver /usr/local/bin

# Python code quality tools  
apt-get install -y pylint pycodestyle bandit yamllint
```

### Local Directory Structure
Creates development directories in the project root:
```
./media/         # Local firmware storage
./logs/          # Development logs
./static/        # Static file development
./emba_logs/     # Local EMBA output
```

### Permissive Permissions
Grants the current user NOPASSWD sudo access for EMBA execution and process management, enabling easier development workflow.

Sources: [installer.sh:420-507](), [installer.sh:422-441](), [installer.sh:443-447](), [installer.sh:456-474]()

## EMBA Integration Setup

EMBArk integrates the EMBA firmware scanner either as a Git submodule or from source tarball:

### Git Submodule Method (Default)
```bash
# Initialize and update EMBA submodule
git submodule init emba
git submodule update --remote
git config --global --add safe.directory ./emba

# Install EMBA with its dependencies
cd emba && ./installer.sh -d
```

### Source Tarball Method (Fallback)
When Git is unavailable, downloads and extracts EMBA from GitHub:
```bash
wget -O emba.tar.gz https://github.com/e-m-b-a/emba/tarball/master/
tar -xf emba.tar.gz -C emba --strip-components 1
```

Both methods conclude by validating the EMBA installation with a test run.

Sources: [installer.sh:139-178](), [installer.sh:157-178](), [installer.sh:744-750]()

## Docker Container Orchestration

The installation process manages Docker containers for core services:

### Container Lifecycle Management
```bash
# Pull required images
docker compose pull

# Start database and cache services  
docker compose up -d

# Health check and initial database setup
check_db
```

### Network Configuration
Establishes the `embark_backend` Docker network with fixed IP addresses:
- MySQL: `172.22.0.5:3306`
- Redis: `172.22.0.8:7777`

### Data Persistence
Database and Redis data are persisted through Docker volumes, ensuring data survival across container restarts.

Sources: [installer.sh:408-415](), [installer.sh:499-504](), [helper/helper_embark_general.sh:107-141]()

## Installation Validation and Troubleshooting

### Automatic Validation Steps
The installer performs several validation checks:

1. **Disk Space**: Ensures minimum 4GB available storage
2. **EMBA Test**: Executes `./emba -d 1` to validate scanner installation  
3. **Database Connection**: Tests MySQL connectivity with generated credentials
4. **Docker Status**: Verifies container startup and networking

### Common Issues and Resolution

| Issue | Symptoms | Resolution |
|-------|----------|------------|
| **Docker Permission** | Container startup failures | Add user to docker group, restart Docker service |
| **Database Password** | MySQL authentication errors | Check `.env` file integrity, examine `./safe/history.env` |
| **Disk Space** | Installation aborts early | Free up storage, installer requires 4GB minimum |
| **EMBA Dependencies** | EMBA test failures | Run `./emba/installer.sh -d` manually to debug |

### Password Recovery
The installer maintains password history in `./safe/history.env` with SHA256 hashes for recovery of database credentials across reinstallations.

Sources: [installer.sh:192-198](), [installer.sh:149-152](), [helper/helper_embark_general.sh:123-140](), [installer.sh:94-135]()

---

# Page: Docker Configuration

# Docker Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [docker-compose.yml](docker-compose.yml)

</details>



This document covers the Docker containerization setup for EMBArk, including the multi-service architecture with MySQL database and Redis cache, as well as the application container configuration. For information about installation and initial setup, see [Installation and Setup](#2.1). For details about running the containerized services, see [Running the Server](#2.4).

## Service Architecture Overview

EMBArk uses a multi-container Docker architecture with separate services for the application, database, and cache layer. The system is orchestrated using Docker Compose to manage service dependencies and networking.

### Container Service Diagram

```mermaid
graph TB
    subgraph "Docker Network: embark_backend (172.22.0.0/16)"
        subgraph "embark_db Container"
            MySQL["MySQL Database<br/>mysql:latest<br/>IP: 172.22.0.5<br/>Port: 3306"]
            MySQLVol[("Volume Mounts<br/>./mysql.cnf<br/>./mysql-init<br/>./embark_db")]
        end
        
        subgraph "embark_redis Container" 
            Redis["Redis Cache<br/>redis:5<br/>IP: 172.22.0.8<br/>Port: 7777"]
        end
        
        subgraph "EMBArk App Container"
            Django["Django Application<br/>kalilinux/kali-rolling<br/>Ports: 80, 8001"]
            EMBA["EMBA Scanner<br/>/var/www/emba/"]
            AppVol[("Volume Mounts<br/>/app/media<br/>/app/static")]
        end
    end
    
    MySQL --> Django
    Redis --> Django
    MySQLVol --> MySQL
    AppVol --> Django
```

Sources: [docker-compose.yml:1-58](), [Dockerfile:1-61]()

## Database Service Configuration

The `embark_db` service provides MySQL database functionality for storing analysis results, user data, and system metadata.

### MySQL Container Specifications

| Configuration | Value |
|---------------|-------|
| Image | `mysql:latest` |
| Container Name | `embark_db` |
| Network IP | `172.22.0.5` |
| Exposed Port | `3306` |
| Restart Policy | `always` |

The MySQL service uses several volume mounts for configuration and data persistence:

- **Configuration**: [docker-compose.yml:17]() mounts `./mysql.cnf:/etc/my.cnf` for custom MySQL settings
- **Initialization**: [docker-compose.yml:18]() mounts `./mysql-init:/docker-entrypoint-initdb.d` for database setup scripts  
- **Data Persistence**: [docker-compose.yml:19]() mounts `./embark_db:/var/lib/mysql` for database storage
- **System Time**: [docker-compose.yml:20-21]() mounts timezone files for consistent timestamps

The service automatically generates a random root password via `MYSQL_RANDOM_ROOT_PASSWORD=yes` and loads environment variables from the `.env` file.

Sources: [docker-compose.yml:4-26]()

## Redis Cache Service

The `embark_redis` service provides caching and message broker functionality for task queues and session management.

### Redis Container Configuration

```mermaid
graph LR
    subgraph "embark_redis Container"
        RedisEngine["Redis Server<br/>Version 5<br/>Custom Port 7777"]
        RedisConfig["Command Options<br/>--port 7777"]
    end
    
    subgraph "Volume Mounts"
        Timezone["/etc/timezone<br/>/etc/localtime"]
    end
    
    RedisConfig --> RedisEngine
    Timezone --> RedisEngine
```

The Redis service runs on a custom port `7777` instead of the standard `6379`, configured via the command parameter [docker-compose.yml:35](). This service is assigned IP address `172.22.0.8` within the `embark_backend` network.

Sources: [docker-compose.yml:28-46]()

## Application Container Build Process

The EMBArk application container is built from a Kali Linux base image with comprehensive tooling for firmware analysis.

### Build Stages and User Configuration

```mermaid
graph TD
    subgraph "Build Process"
        Base["Base Image<br/>kalilinux/kali-rolling:latest"]
        Packages["System Packages<br/>MySQL client, Python dev, build tools"]
        User["User Creation<br/>www-embark user<br/>Sudoers configuration"]
        EMBA_Copy["EMBA Installation<br/>./emba/ → /var/www/emba/"]
        PipEnv["Python Dependencies<br/>pipenv install"]
        AppCopy["Application Code<br/>./embark → /app/embark"]
    end
    
    Base --> Packages
    Packages --> User
    User --> EMBA_Copy
    EMBA_Copy --> PipEnv  
    PipEnv --> AppCopy
```

The Dockerfile creates a dedicated `www-embark` user with limited sudo privileges specifically for running the EMBA scanner [Dockerfile:30-31]():

```bash
useradd www-embark -G sudo -c "embark-server-user" -M -r --shell=/usr/sbin/nologin -d /app/
echo 'www-embark ALL=(ALL) NOPASSWD: /app/emba/emba' | EDITOR='tee -a' visudo
```

Sources: [Dockerfile:1-61]()

### Directory Structure and Permissions

The container establishes a specific directory structure under `/app/` for application data:

| Directory | Purpose |
|-----------|---------|
| `/app/media/uploadedFirmwareImages` | Uploaded firmware file storage |
| `/app/media/emba_logs` | EMBA analysis log output |  
| `/app/static` | Static web assets |
| `/app/conf` | Configuration files |
| `/var/www/emba/` | EMBA scanner installation |

These directories are created with appropriate ownership for the `www-embark` user [Dockerfile:35-36]().

Sources: [Dockerfile:35-36]()

## Network Configuration

EMBArk uses a custom Docker bridge network for inter-service communication with static IP assignment.

### Network Topology

```mermaid
graph TB
    subgraph "embark_backend Network (172.22.0.0/16)"
        direction TB
        DB["embark_db<br/>172.22.0.5:3306"]
        Redis["embark_redis<br/>172.22.0.8:7777"] 
        App["EMBArk App<br/>Dynamic IP<br/>Ports 80, 8001"]
    end
    
    App --> DB
    App --> Redis
```

The network configuration [docker-compose.yml:49-57]() creates a bridge network with:
- **Network Name**: `embark_backend`
- **Bridge Name**: `embark_backend` 
- **Subnet**: `172.22.0.0/16`
- **Driver**: `bridge`

This provides isolated networking between EMBArk services while allowing controlled external access through exposed ports.

Sources: [docker-compose.yml:49-57]()

## Environment and Runtime Configuration

Both the database and Redis services load environment variables from a `.env` file, while the application container sets specific Django configuration through environment variables.

The application container configures:
- `DJANGO_SETTINGS_MODULE=embark.settings.deploy` for production Django settings
- Custom `PATH` including `/root/.local/bin` for Python package executables
- `DEBIAN_FRONTEND=noninteractive` for automated package installation

The container exposes two ports:
- **Port 80**: Primary HTTP interface  
- **Port 8001**: ASGI server for WebSocket functionality

Sources: [Dockerfile:4-5](), [Dockerfile:54-56](), [docker-compose.yml:9-10](), [docker-compose.yml:33-34]()

---

# Page: Application Settings

# Application Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [embark/embark/settings/deploy.py](embark/embark/settings/deploy.py)
- [embark/embark/settings/dev.py](embark/embark/settings/dev.py)

</details>



This document covers the Django application settings configuration for EMBArk, including environment-specific settings for development and deployment modes. The settings control database connections, file paths, logging, security, and integration with external components like EMBA, Redis, and distributed workers.

For information about the initial installation and setup process, see [Installation and Setup](#2.1). For details about Docker service configuration, see [Docker Configuration](#2.2).

## Settings Architecture

EMBArk uses a dual-configuration approach with separate settings files for development and production environments. The settings module automatically loads environment variables from `.env` files and configures Django accordingly.

```mermaid
graph TB
    subgraph "Settings Module Structure"
        EnvFile[".env File<br/>Environment Variables"]
        DevSettings["dev.py<br/>Development Settings"]
        DeploySettings["deploy.py<br/>Production Settings"]
    end
    
    subgraph "Configuration Components"
        Database["DATABASE_*<br/>MySQL Connection"]
        Redis["REDIS_HOST/PORT<br/>Channel Layers & Cache"]
        Secret["SECRET_KEY<br/>Django Security"]
        TimeZone["TIME_ZONE<br/>Localization"]
    end
    
    subgraph "Application Integration"
        EMBA["EMBA_ROOT<br/>Scanner Integration"]
        Workers["WORKER_*<br/>Distributed Processing"]
        Media["MEDIA_ROOT<br/>File Storage"]
        Logging["LOGGING<br/>Debug & Info Handlers"]
    end
    
    EnvFile --> DevSettings
    EnvFile --> DeploySettings
    
    DevSettings --> Database
    DevSettings --> Redis
    DeploySettings --> Database
    DeploySettings --> Redis
    
    Database --> EMBA
    Redis --> Workers
    Media --> Workers
    Logging --> EMBA
```

**Sources:** [embark/embark/settings/dev.py:13-16](), [embark/embark/settings/deploy.py:17-18](), [embark/embark/settings/dev.py:97-108](), [embark/embark/settings/deploy.py:117-130]()

## Environment Configuration

Both settings files use the `dotenv` library to load configuration from environment variables. The development settings load from a `.env` file in the parent directory, while deployment settings use system environment variables.

### Core Environment Variables

| Variable | Purpose | Dev Default | Deploy Behavior |
|----------|---------|-------------|-----------------|
| `SECRET_KEY` | Django cryptographic key | Required | Required |
| `DATABASE_NAME` | MySQL database name | From .env | From environment |
| `DATABASE_USER` | MySQL username | From .env | From environment |
| `DATABASE_PASSWORD` | MySQL password | From .env | From environment |
| `DATABASE_HOST` | MySQL host | From .env | From environment |
| `DATABASE_PORT` | MySQL port | From .env | From environment |
| `REDIS_HOST` | Redis server host | `127.0.0.1` | `127.0.0.1` |
| `REDIS_PORT` | Redis server port | `6379` | `6379` |
| `TIME_ZONE` | Application timezone | `UTC` | `UTC` |

**Sources:** [embark/embark/settings/dev.py:15-16](), [embark/embark/settings/deploy.py:26](), [embark/embark/settings/dev.py:244-245](), [embark/embark/settings/deploy.py:275-276]()

## Database and Redis Configuration

The application uses MySQL as the primary database and Redis for caching, message queuing, and WebSocket channel layers.

```mermaid
graph LR
    subgraph "Database Configuration"
        MySQL["MySQL Database<br/>django.db.backends.mysql"]
        ConnPool["Connection Pool<br/>CONN_MAX_AGE: 300"]
        TestDB["Test Database<br/>test_db (dev only)"]
    end
    
    subgraph "Redis Configuration"
        RedisCache["Redis Server<br/>Cache & Sessions"]
        ChannelLayer["Channel Layers<br/>channels_redis.core.RedisChannelLayer"]
        CeleryBroker["Celery Broker<br/>Task Queue"]
    end
    
    subgraph "Environment Variables"
        DBEnv["DATABASE_*<br/>Connection Parameters"]
        RedisEnv["REDIS_HOST/PORT<br/>Server Configuration"]
    end
    
    DBEnv --> MySQL
    MySQL --> ConnPool
    MySQL --> TestDB
    
    RedisEnv --> RedisCache
    RedisCache --> ChannelLayer
    RedisCache --> CeleryBroker
```

The database configuration includes connection pooling with a 300-second maximum age for development performance. Development settings include a dedicated test database configuration.

**Sources:** [embark/embark/settings/dev.py:97-108](), [embark/embark/settings/deploy.py:117-130](), [embark/embark/settings/dev.py:270-277](), [embark/embark/settings/deploy.py:301-308]()

## EMBA Integration Settings

EMBArk integrates with the EMBA firmware scanner through specific path configurations and directory structures.

### EMBA Path Configuration

```python
EMBA_ROOT = os.path.join(BASE_DIR.parent, 'emba')
EMBA_LOG_ROOT = os.path.join(BASE_DIR.parent, 'emba_logs')
EMBA_LOG_URL = 'emba_logs/'
```

These settings define:
- `EMBA_ROOT`: Location of the EMBA scanner installation
- `EMBA_LOG_ROOT`: Directory for analysis log storage
- `EMBA_LOG_URL`: URL path for accessing log files via HTTP

The template configuration includes `EMBA_LOG_ROOT` in the template directories, allowing Django to serve EMBA-generated HTML reports directly.

**Sources:** [embark/embark/settings/dev.py:19-21](), [embark/embark/settings/deploy.py:38-40](), [embark/embark/settings/dev.py:73](), [embark/embark/settings/deploy.py:85]()

## File System Configuration

The application manages multiple directory structures for different types of data storage.

### Directory Structure

| Setting | Purpose | Location |
|---------|---------|----------|
| `MEDIA_ROOT` | Uploaded firmware files | `../media` |
| `STATIC_ROOT` | Static web assets | `../static` |
| `ACTIVE_FW` | Active firmware analysis | `../active` (deploy) / `../media/active` (dev) |
| `WORKER_FILES_PATH` | Worker management files | `../WORKER_FILES` |
| `WORKER_KEY_LOCATION` | SSH keys for workers | `../WORKER_FILES/ssh_keys` |

```mermaid
graph TB
    subgraph "File System Layout"
        BaseDir["BASE_DIR<br/>embark/embark"]
        ParentDir["BASE_DIR.parent<br/>embark/"]
        
        Media["media/<br/>Firmware Uploads"]
        Static["static/<br/>CSS, JS, Images"]
        EmbaLogs["emba_logs/<br/>Analysis Results"]
        Active["active/<br/>Current Analysis"]
        WorkerFiles["WORKER_FILES/<br/>Worker Management"]
    end
    
    subgraph "Worker Subdirectories"
        SSHKeys["ssh_keys/<br/>Authentication"]
        UpdateCheck["update_check/<br/>Version Control"]
        SetupLogs["logs/<br/>Setup Logging"]
    end
    
    BaseDir --> ParentDir
    ParentDir --> Media
    ParentDir --> Static
    ParentDir --> EmbaLogs
    ParentDir --> Active
    ParentDir --> WorkerFiles
    
    WorkerFiles --> SSHKeys
    WorkerFiles --> UpdateCheck
    WorkerFiles --> SetupLogs
```

**Sources:** [embark/embark/settings/dev.py:238-242](), [embark/embark/settings/deploy.py:269-273](), [embark/embark/settings/dev.py:284-287](), [embark/embark/settings/deploy.py:317-320]()

## Logging Configuration

The logging system uses a multi-handler approach with different log levels and outputs for development versus production.

### Log Handler Configuration

```mermaid
graph TB
    subgraph "Log Handlers"
        Console["console_handler<br/>StreamHandler<br/>ERROR level"]
        Debug["debug_handler<br/>FileHandler<br/>DEBUG level<br/>debug.log"]
        Info["info_handler<br/>FileHandler<br/>INFO level<br/>embark.log"]
    end
    
    subgraph "Application Loggers"
        Uploader["uploader<br/>File Upload Operations"]
        Dashboard["dashboard<br/>Report Visualization"]
        Users["users<br/>Authentication"]
        Reporter["reporter<br/>Report Generation"]
        Workers["workers<br/>Distributed Processing"]
        Embark["embark<br/>Core Application"]
    end
    
    subgraph "Log Levels by Environment"
        DevLevel["Development<br/>DEBUG for all modules"]
        ProdLevel["Production<br/>INFO for most modules"]
    end
    
    Console --> Uploader
    Debug --> Uploader
    Info --> Uploader
    
    Console --> Dashboard
    Debug --> Dashboard
    Info --> Dashboard
    
    DevLevel --> Debug
    ProdLevel --> Info
```

The development configuration uses DEBUG level logging for detailed troubleshooting, while production uses INFO level to reduce log volume. The `debug_handler` only activates when `DEBUG = True`.

**Sources:** [embark/embark/settings/dev.py:157-194](), [embark/embark/settings/deploy.py:179-216](), [embark/embark/settings/dev.py:139-151](), [embark/embark/settings/deploy.py:154-173]()

## Security Configuration

EMBArk implements multiple security layers through Django's security middleware and cookie configuration.

### Security Settings Comparison

| Setting | Development | Production |
|---------|-------------|------------|
| `DEBUG` | `True` | `False` |
| `ALLOWED_HOSTS` | `['*']` | `['*']` |
| `SESSION_COOKIE_SECURE` | `False` | Commented (HTTP) |
| `CSRF_COOKIE_SECURE` | Not set | Commented (HTTP) |
| `CSRF_COOKIE_HTTPONLY` | `False` | `False` |
| `SESSION_COOKIE_HTTPONLY` | `True` | `True` |
| `CSRF_COOKIE_SAMESITE` | `'Strict'` | `'Strict'` |
| `SESSION_COOKIE_SAMESITE` | `'Strict'` | `'Strict'` |

The CSRF cookie is accessible via JavaScript (`CSRF_COOKIE_HTTPONLY = False`) for frontend integration, while session cookies remain HTTP-only for security.

**Sources:** [embark/embark/settings/dev.py:88-93](), [embark/embark/settings/deploy.py:104-109](), [embark/embark/settings/dev.py:23](), [embark/embark/settings/deploy.py:29]()

## Worker Configuration

The distributed worker system uses SSH-based communication and requires specific path and timeout configurations.

### Worker Settings

```python
WORKER_FILES_PATH = os.path.join(BASE_DIR.parent, "WORKER_FILES")
WORKER_UPDATE_CHECK = os.path.join(WORKER_FILES_PATH, "update_check")
WORKER_KEY_LOCATION = os.path.join(WORKER_FILES_PATH, "ssh_keys")
WORKER_SETUP_LOGS = os.path.join(WORKER_FILES_PATH, "logs/worker_setup_{timestamp}.log")
WORKER_EMBA_ROOT = "/root/emba/"
WORKER_FIRMWARE_DIR = "/root/firmware/"
WORKER_EMBA_LOGS = "/root/emba_logs/"
WORKER_UPDATE_QUEUE_SIZE = 50
WORKER_SSH_KEY_SIZE = 2048
WORKER_REACHABLE_TIMEOUT = 10
```

These settings define:
- Local paths for worker management files and SSH keys
- Remote paths on worker nodes for EMBA installation and data
- Queue sizes and timeout values for worker communication
- SSH key size for secure authentication

**Sources:** [embark/embark/settings/dev.py:284-293](), [embark/embark/settings/deploy.py:317-326]()

## WebSocket and Channel Configuration

EMBArk uses Django Channels for real-time communication, particularly for progress updates during firmware analysis.

```mermaid
graph LR
    subgraph "ASGI Configuration"
        ASGI_Dev["embark.asgi_dev.application<br/>Development ASGI"]
        ASGI_Deploy["embark.asgi.application<br/>Production ASGI"]
    end
    
    subgraph "Channel Layers"
        Redis_Channels["RedisChannelLayer<br/>WebSocket Backend"]
        Redis_Config["Redis Configuration<br/>REDIS_HOST:REDIS_PORT"]
    end
    
    subgraph "Task Queue"
        Celery_Broker["Celery Broker<br/>Redis Backend"]
        Celery_Result["Celery Result Backend<br/>Redis Storage"]
    end
    
    ASGI_Dev --> Redis_Channels
    ASGI_Deploy --> Redis_Channels
    Redis_Config --> Redis_Channels
    
    Redis_Config --> Celery_Broker
    Redis_Config --> Celery_Result
```

The channel layer configuration uses the same Redis instance as the Celery task queue but operates on different logical channels. Both development and production use identical channel layer settings.

**Sources:** [embark/embark/settings/dev.py:251](), [embark/embark/settings/deploy.py:112](), [embark/embark/settings/dev.py:270-277](), [embark/embark/settings/deploy.py:301-308](), [embark/embark/settings/dev.py:295-298](), [embark/embark/settings/deploy.py:329-331]()

---

# Page: Running the Server

# Running the Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev-tools/prepare.sh](dev-tools/prepare.sh)
- [embark/entrypoint.sh](embark/entrypoint.sh)
- [embark/uploader/__init__.py](embark/uploader/__init__.py)

</details>



This document explains how to start and manage the EMBArk server in both production and development environments. It covers the server startup process, process management, and graceful shutdown procedures.

For information about initial installation, see [Installation and Setup](#2.1). For Docker service configuration, see [Docker Configuration](#2.2). For Django settings configuration, see [Application Settings](#2.3).

## Server Startup Process

EMBArk uses a multi-process architecture with several server components that must be started in the correct sequence. The main entry points are `entrypoint.sh` for production deployments and `prepare.sh` for development environments.

### Production Server Startup

The production server startup follows a structured initialization sequence managed by the `entrypoint.sh` script:

```mermaid
flowchart TD
    Start["entrypoint.sh"] --> EnvVars["Set Environment Variables<br/>DJANGO_SETTINGS_MODULE<br/>HTTP_PORT, HTTPS_PORT<br/>BIND_IP, FILE_SIZE"]
    EnvVars --> VEnv["Activate Virtual Environment<br/>.venv/bin/activate"]
    VEnv --> SystemCtl["Start System Service<br/>systemctl start embark.service"]
    SystemCtl --> LogsDir["Create Logs Directory<br/>/var/www/logs"]
    LogsDir --> Migrations["Run Database Migrations<br/>makemigrations<br/>migrate"]
    Migrations --> StaticFiles["Collect Static Files<br/>collectstatic --no-input"]
    StaticFiles --> Perms["Set File Permissions<br/>chown www-embark<br/>chmod 760 media/"]
    Perms --> Scheduler["Start Background Scheduler<br/>runapscheduler"]
    Scheduler --> Apache["Start Apache mod_wsgi Server<br/>runmodwsgi"]
    Apache --> Daphne["Start Daphne ASGI Server<br/>WebSocket support"]
    Daphne --> Wait["wait for all processes"]
```

Sources: [embark/entrypoint.sh:1-66]()

### Development Server Startup

The development environment uses `prepare.sh` which includes additional setup steps for local development:

```mermaid
flowchart TD
    DevStart["prepare.sh"] --> ImportHelpers["Import Helper Scripts<br/>helper_embark_*.sh"]
    ImportHelpers --> CheckDB["check_db function<br/>Verify Docker containers"]
    CheckDB --> DockerLogs["Start Container Logging<br/>embark_redis > redis_dev.log<br/>embark_db > mysql_dev.log"]
    DockerLogs --> VEnvDev["Activate Virtual Environment<br/>.venv/bin/activate"]
    VEnvDev --> MigrationsDev["Run Migrations<br/>makemigrations<br/>migrate"]
    MigrationsDev --> SuperUser["Create Superuser<br/>createsuperuser --noinput"]
```

Sources: [dev-tools/prepare.sh:44-107]()

## Process Management Components

EMBArk runs multiple server processes that work together to provide the complete application functionality:

| Process | Purpose | Configuration | Log Location |
|---------|---------|---------------|--------------|
| Apache mod_wsgi | Main Django HTTP server | `--host 0.0.0.0 --port 80` | `/var/www/httpd80/` |
| Daphne ASGI | WebSocket server for real-time updates | `-b 0.0.0.0 -p 8001` | `/var/www/logs/daphne.log` |
| runapscheduler | Background task scheduler | Django management command | `/var/www/logs/scheduler.log` |
| systemd service | Process supervision | `embark.service` | System journal |

### Server Configuration

The production server uses specific configuration parameters set as environment variables:

```mermaid
graph LR
    EnvConfig["Environment Variables"] --> DjangoSettings["DJANGO_SETTINGS_MODULE=embark.settings.docker"]
    EnvConfig --> Debug["EMBARK_DEBUG=True"]
    EnvConfig --> HTTPPort["HTTP_PORT=80"]
    EnvConfig --> HTTPSPort["HTTPS_PORT=443"]
    EnvConfig --> BindIP["BIND_IP=0.0.0.0"]
    EnvConfig --> FileSize["FILE_SIZE=2000000000"]
    
    DjangoSettings --> Apache["Apache mod_wsgi Server"]
    HTTPPort --> Apache
    BindIP --> Apache
    FileSize --> Apache
    
    HTTPSPort --> Daphne["Daphne ASGI Server"]
    BindIP --> Daphne
```

Sources: [embark/entrypoint.sh:3-8]()

### Database Initialization

The server startup includes comprehensive database initialization with proper logging:

```mermaid
sequenceDiagram
    participant ES as "entrypoint.sh"
    participant Django as "Django Management"
    participant DB as "MySQL Database"
    participant FS as "File System"
    
    ES->>Django: "makemigrations users uploader dashboard reporter porter workers settings"
    Django->>DB: "Create/update schema"
    DB-->>Django: "Migration complete"
    Django->>FS: "Log to /var/www/logs/migration.log"
    
    ES->>Django: "migrate"
    Django->>DB: "Apply migrations"
    DB-->>Django: "Migrations applied"
    Django->>FS: "Log to /var/www/logs/migration.log"
    
    ES->>Django: "collectstatic --no-input"
    Django->>FS: "Copy static files to /var/www/static/"
    FS-->>Django: "Static files collected"
```

Sources: [embark/entrypoint.sh:33-39]()

## Signal Handling and Graceful Shutdown

EMBArk implements proper signal handling for graceful shutdown of analysis processes:

```mermaid
graph TD
    SigInt["SIGINT Signal"] --> StopHandler["_stop_handler function"]
    StopHandler --> LogShutdown["Log shutdown message"]
    LogShutdown --> SendSignal["Send finish_execution signal"]
    SendSignal --> BoundedExec["BoundedExecutor receives signal"]
    BoundedExec --> Cleanup["Clean up running analyses"]
    Cleanup --> SysExit["sys.exit(0)"]
```

The signal handling is implemented in the uploader module to ensure analysis processes are properly terminated:

- `signal.signal(signal.SIGINT, _stop_handler)` registers the handler
- `finish_execution.send(sender='system')` notifies the BoundedExecutor
- Logging captures shutdown events for debugging

Sources: [embark/uploader/__init__.py:16-23]()

### Development Environment Cleanup

The development environment includes a comprehensive cleanup function to terminate all running processes:

```mermaid
graph TD
    CleanerTrap["Trap INT Signal"] --> KillProcesses["Kill Running Processes<br/>pkill daphne<br/>pkill emba<br/>pkill runapscheduler"]
    KillProcesses --> StopContainers["Stop Docker Containers<br/>embark_db<br/>embark_redis"]
    StopContainers --> KillPorts["Kill Port Processes<br/>fuser -k PORT/tcp"]
    KillPorts --> FixPerms["Fix File Permissions<br/>chown SUDO_USER"]
    FixPerms --> Exit["exit 1"]
```

Sources: [dev-tools/prepare.sh:28-42]()

## Server Directory Structure

The server operates with a specific directory structure that supports both development and production deployments:

| Directory | Purpose | Production Path | Development Path |
|-----------|---------|-----------------|------------------|
| Application Root | Django application | `/var/www/embark/` | `./embark/` |
| Media Files | Uploaded firmware | `/var/www/media/` | `./media/` |
| Static Files | CSS/JS/Images | `/var/www/static/` | `./static/` |
| Log Files | Server logs | `/var/www/logs/` | `./logs/` |
| HTTP Server Root | Apache configuration | `/var/www/httpd80/` | N/A |

The production server changes to `/var/www/embark/` as its working directory and sets appropriate permissions for the `www-embark` user.

Sources: [embark/entrypoint.sh:25-42]()

---

# Page: Core Systems

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [embark/embark/consumers.py](embark/embark/consumers.py)
- [embark/embark/logreader.py](embark/embark/logreader.py)
- [embark/embark/urls.py](embark/embark/urls.py)
- [embark/static/scripts/serviceDashboard.js](embark/static/scripts/serviceDashboard.js)
- [embark/templates/dashboard/serviceDashboard.html](embark/templates/dashboard/serviceDashboard.html)
- [embark/uploader/boundedexecutor.py](embark/uploader/boundedexecutor.py)
- [embark/uploader/forms.py](embark/uploader/forms.py)
- [embark/uploader/models.py](embark/uploader/models.py)
- [embark/uploader/urls.py](embark/uploader/urls.py)
- [embark/uploader/views.py](embark/uploader/views.py)

</details>



This document covers the main functional components that power EMBArk's firmware analysis capabilities. These systems handle the complete workflow from firmware upload through analysis execution to result reporting.

For information about user interface components and frontend interactions, see [User Interface](#4). For details about the underlying EMBA integration, see [EMBA Integration](#6).

## Core System Architecture

The EMBArk core systems are built around several key components that work together to provide scalable firmware analysis:

### Analysis Processing Flow

```mermaid
graph TB
    subgraph "Upload System"
        UploaderViews["uploader/views.py<br/>save_file()<br/>start_analysis()"]
        FirmwareFile["FirmwareFile<br/>Model"]
        FirmwareAnalysis["FirmwareAnalysis<br/>Model"]
    end
    
    subgraph "Execution Engine"
        BoundedExecutor["BoundedExecutor<br/>Class"]
        ThreadPool["ThreadPoolExecutor<br/>max_workers=4"]
        Semaphore["BoundedSemaphore<br/>MAX_QUEUE=4"]
    end
    
    subgraph "Progress Tracking"
        LogReader["LogReader<br/>Class"]
        INotify["inotify_simple<br/>File Monitoring"]
        WebSocket["ProgressConsumer<br/>WebSocket"]
    end
    
    subgraph "Frontend Updates"
        ServiceDashboard["serviceDashboard.js<br/>Real-time UI"]
        ProgressBars["Progress Indicators"]
    end
    
    UploaderViews --> FirmwareFile
    UploaderViews --> FirmwareAnalysis
    FirmwareAnalysis --> BoundedExecutor
    BoundedExecutor --> ThreadPool
    ThreadPool --> Semaphore
    
    BoundedExecutor --> LogReader
    LogReader --> INotify
    LogReader --> WebSocket
    WebSocket --> ServiceDashboard
    ServiceDashboard --> ProgressBars
```

Sources: [uploader/views.py:1-379](), [uploader/models.py:1-487](), [uploader/boundedexecutor.py:1-469](), [embark/logreader.py:1-439](), [embark/consumers.py:1-64](), [static/scripts/serviceDashboard.js:1-266]()

### Data Flow and Component Interaction

```mermaid
sequenceDiagram
    participant User as "User/API Client"
    participant Views as "uploader.views"
    participant Models as "Models Layer"
    participant Executor as "BoundedExecutor"
    participant EMBA as "EMBA Process"
    participant LogReader as "LogReader"
    participant WebSocket as "ProgressConsumer"
    participant Frontend as "Service Dashboard"
    
    User->>Views: "POST /uploader/save/"
    Views->>Models: "FirmwareFile.objects.create()"
    
    User->>Views: "POST /uploader/start/"
    Views->>Models: "FirmwareAnalysis.objects.create()"
    Views->>Executor: "submit_firmware()"
    
    Executor->>EMBA: "run_emba_cmd()"
    EMBA->>LogReader: "Write emba.log"
    
    loop "Real-time Updates"
        LogReader->>Models: "Update analysis.status"
        LogReader->>WebSocket: "channel_layer.group_send()"
        WebSocket->>Frontend: "WebSocket Message"
        Frontend->>User: "Progress Update"
    end
    
    EMBA-->>Executor: "Analysis Complete"
    Executor->>Models: "Update finished=True"
```

Sources: [uploader/views.py:57-72](), [uploader/views.py:221-280](), [uploader/boundedexecutor.py:59-164](), [embark/logreader.py:282-324](), [embark/consumers.py:44-49]()

## Analysis Submission and Queue Management

### Firmware Upload Processing

The upload system handles firmware files through the `FirmwareFile` model and associated views. The main entry points are:

| Function | Purpose | Permission Required |
|----------|---------|-------------------|
| `save_file()` | Basic file upload | `uploader_permission_minimal` |
| `start_analysis()` | Submit analysis job | `uploader_permission_advanced` |
| `UploaderView.post()` | API endpoint | API key authentication |

The `start_analysis()` function [uploader/views.py:221-280]() performs validation and creates a `FirmwareAnalysis` instance before submitting it to the execution queue via `submit_firmware()` [uploader/executor.py]().

### Queue Management with BoundedExecutor

The `BoundedExecutor` class [uploader/boundedexecutor.py:52-238]() provides controlled execution of EMBA analysis processes:

```python
# Configuration constants
MAX_WORKERS = 4
MAX_QUEUE = MAX_WORKERS
executor = ThreadPoolExecutor(max_workers=MAX_WORKERS)  
semaphore = BoundedSemaphore(MAX_QUEUE)
```

The executor uses a `BoundedSemaphore` to limit concurrent executions and prevent system overload. When `submit()` is called [uploader/boundedexecutor.py:201-225](), it checks semaphore availability before queuing tasks.

Sources: [uploader/views.py:57-72](), [uploader/views.py:221-280](), [uploader/views.py:79-124](), [uploader/boundedexecutor.py:37-45](), [uploader/boundedexecutor.py:201-225]()

## Real-time Progress Tracking System

### Log Monitoring with LogReader

The `LogReader` class [embark/logreader.py:38-439]() provides real-time monitoring of EMBA analysis progress by watching the `emba.log` file:

```mermaid
graph LR
    subgraph "Log Processing Pipeline"
        EMBALog["emba.log<br/>File"]
        INotify["inotify_simple<br/>MODIFY events"]
        DiffProcessing["difflib.ndiff()<br/>Extract new lines"]
        RxPyStream["rx.from_iterable()<br/>Process lines"]
        StatusUpdate["update_status()<br/>update_phase()"]
        DatabaseSave["analysis.status<br/>JSON field"]
        WebSocketSend["channel_layer<br/>group_send()"]
    end
    
    EMBALog --> INotify
    INotify --> DiffProcessing
    DiffProcessing --> RxPyStream
    RxPyStream --> StatusUpdate
    StatusUpdate --> DatabaseSave
    StatusUpdate --> WebSocketSend
```

The system uses `inotify_simple` [embark/logreader.py:412-421]() to detect file modifications and `difflib.ndiff()` [embark/logreader.py:358-369]() to extract only new content since the last read.

### Progress Calculation

Progress tracking involves parsing EMBA phases and modules:

| Phase Pattern | Module Type | Purpose |
|---------------|-------------|---------|
| `"Pre-checking phase"` | P-modules | Firmware extraction |
| `"Testing phase"` | S-modules | Security analysis |
| `"System emulation phase"` | L-modules | Live testing |
| `"Reporting phase"` | F-modules | Report generation |

The `phase_identify()` method [embark/logreader.py:100-235]() calculates percentage completion based on current phase and module count.

Sources: [embark/logreader.py:38-72](), [embark/logreader.py:282-324](), [embark/logreader.py:412-421](), [embark/logreader.py:358-369](), [embark/logreader.py:100-235]()

## WebSocket Communication System

### Real-time Frontend Updates  

The `ProgressConsumer` class [embark/consumers.py:18-64]() handles WebSocket connections for live progress updates:

```mermaid
graph TB
    subgraph "WebSocket Flow"
        Connect["connect()<br/>Join room group"]
        Receive["receive()<br/>Handle 'Reload'"]
        GetMessage["get_message()<br/>Query analysis status"]
        GroupSend["group_send()<br/>Broadcast to room"]
        SendMessage["send_message()<br/>Send to frontend"]
    end
    
    subgraph "Frontend Processing" 
        ServiceJS["serviceDashboard.js<br/>WebSocket handler"]
        UpdateUI["add_container_to_running()<br/>makeProgress()"]
    end
    
    Connect --> Receive
    Receive --> GetMessage
    GetMessage --> GroupSend
    GroupSend --> SendMessage
    SendMessage --> ServiceJS
    ServiceJS --> UpdateUI
```

The WebSocket system groups users into rooms (`f"services_{user}"`) and broadcasts analysis status updates. The frontend JavaScript [static/scripts/serviceDashboard.js:195-233]() processes these messages to update progress bars and status containers.

### Frontend Dashboard Integration

Key JavaScript functions handle UI updates:

| Function | Purpose |
|----------|---------|
| `makeProgress(percent, cur_ID)` | Update progress bars |
| `add_container_to_running()` | Add analysis containers |
| `livelog_phase()` | Display phase information |
| `livelog_module()` | Display module information |

Sources: [embark/consumers.py:18-64](), [embark/consumers.py:31-49](), [static/scripts/serviceDashboard.js:195-233](), [static/scripts/serviceDashboard.js:9-46](), [static/scripts/serviceDashboard.js:121-151]()

## Analysis Data Models

### Core Model Relationships

The data layer is built around several interconnected models:

```mermaid
erDiagram
    FirmwareFile ||--o{ FirmwareAnalysis : "firmware"
    User ||--o{ FirmwareFile : "user"
    User ||--o{ FirmwareAnalysis : "user"
    User ||--o{ Device : "device_user"
    Vendor ||--o{ Device : "device_vendor" 
    Label ||--o| Device : "device_label"
    FirmwareAnalysis }o--o{ Device : "device"
    FirmwareAnalysis }o--o{ Label : "label"
    
    FirmwareFile {
        uuid id PK
        FileField file
        datetime upload_date
        boolean is_archive
    }
    
    FirmwareAnalysis {
        uuid id PK
        bigint pid
        CharField firmware_name
        JSONField status
        JSONField scan_modules
        boolean finished
        boolean failed
        datetime start_date
        datetime end_date
    }
    
    Device {
        CharField device_name
        ForeignKey device_vendor
        ForeignKey device_label
        ForeignKey device_user
    }
```

### Analysis Configuration

The `FirmwareAnalysis` model [uploader/models.py:233-455]() stores comprehensive analysis configuration:

| Field | Type | Purpose |
|-------|------|---------|
| `firmware_Architecture` | Choice field | Target architecture |
| `scan_modules` | JSONField | Selected EMBA modules |
| `user_emulation_test` | Boolean | Enable QEMU user mode |
| `system_emulation_test` | Boolean | Enable QEMU system mode |
| `status` | JSONField | Real-time progress data |

The `get_flags()` method [uploader/models.py:356-396]() constructs EMBA command-line arguments from these configuration fields.

Sources: [uploader/models.py:126-154](), [uploader/models.py:233-455](), [uploader/models.py:356-396]()

---

# Page: Firmware Upload and Analysis

# Firmware Upload and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [embark/embark/urls.py](embark/embark/urls.py)
- [embark/uploader/forms.py](embark/uploader/forms.py)
- [embark/uploader/models.py](embark/uploader/models.py)
- [embark/uploader/urls.py](embark/uploader/urls.py)
- [embark/uploader/views.py](embark/uploader/views.py)

</details>



This document covers the firmware upload and analysis system in EMBArk, which handles file uploads, validates firmware files, and submits them for security analysis using the EMBA scanner. This system serves as the primary entry point for users to analyze firmware images.

For information about the execution engine that processes these analyses, see [Analysis Execution Engine](#3.2). For details about the user interface components, see [File Upload Interface](#4.3).

## System Overview

The firmware upload and analysis system consists of several interconnected components that manage the complete lifecycle from file upload to analysis submission:

```mermaid
graph TD
    WebUI["Web Upload Interface"] --> save_file["save_file()"]
    API["REST API"] --> UploaderView["UploaderView.post()"]
    
    save_file --> FirmwareFile["FirmwareFile Model"]
    UploaderView --> FirmwareFile
    
    FirmwareFile --> FirmwareAnalysisForm["FirmwareAnalysisForm"]
    FirmwareAnalysisForm --> start_analysis["start_analysis()"]
    API --> start_analysis_serialized["start_analysis_serialized()"]
    
    start_analysis --> FirmwareAnalysis["FirmwareAnalysis Model"]
    start_analysis_serialized --> FirmwareAnalysis
    
    FirmwareAnalysis --> submit_firmware["submit_firmware()"]
    submit_firmware --> BoundedExecutor["BoundedExecutor"]
    
    DeviceForm["DeviceForm"] --> Device["Device Model"]
    VendorForm["VendorForm"] --> Vendor["Vendor Model"]
    LabelForm["LabelForm"] --> Label["Label Model"]
    
    Device --> FirmwareAnalysis
    Vendor --> Device
    Label --> Device
    Label --> FirmwareAnalysis
```

Sources: [uploader/views.py:1-379](), [uploader/models.py:1-487](), [uploader/forms.py:1-176]()

## File Upload Process

The system supports two methods for uploading firmware files: web interface and REST API.

### Web Interface Upload

The web-based upload uses the `save_file` view function:

```mermaid
sequenceDiagram
    participant User as "Web Browser"
    participant Django as "Django View"
    participant Model as "FirmwareFile"
    participant Storage as "File System"
    
    User->>Django: "POST /uploader/save/ with file"
    Django->>Django: "save_file() validation"
    Django->>Model: "FirmwareFile.objects.create()"
    Model->>Storage: "Store file in media/{uuid}/"
    Model-->>Django: "FirmwareFile instance"
    Django-->>User: "Upload successful"
```

Sources: [uploader/views.py:57-72]()

### API Upload

The REST API upload uses the `UploaderView` class:

```mermaid
sequenceDiagram
    participant API as "API Client"
    participant View as "UploaderView"
    participant Model as "FirmwareFile"
    participant Serializer as "FirmwareAnalysisSerializer"
    participant Executor as "BoundedExecutor"
    
    API->>View: "POST /api/uploader/ with file + params"
    View->>View: "validate file and API key"
    View->>Model: "FirmwareFile.objects.create()"
    View->>Serializer: "start_analysis_serialized()"
    Serializer->>Serializer: "validate analysis parameters"
    Serializer->>Executor: "submit_firmware()"
    Executor-->>View: "analysis_id or BufferFullException"
    View-->>API: "{'status': 'success', 'id': analysis_id}"
```

Sources: [uploader/views.py:79-124](), [uploader/views.py:126-156]()

## Data Models

### FirmwareFile Model

The `FirmwareFile` model manages uploaded firmware files:

| Field | Type | Description |
|-------|------|-------------|
| `id` | UUIDField | Primary key using UUID4 |
| `file` | FileField | Uploaded firmware file |
| `is_archive` | BooleanField | Whether file is an archive |
| `upload_date` | DateTimeField | Upload timestamp |
| `user` | ForeignKey | User who uploaded the file |

The model includes methods for file path management:
- `get_storage_path()` - Returns storage path pattern
- `get_abs_path()` - Returns absolute file path
- `get_abs_folder_path()` - Returns absolute folder path

Sources: [uploader/models.py:126-154]()

### FirmwareAnalysis Model

The `FirmwareAnalysis` model contains analysis configuration and metadata:

```mermaid
classDiagram
    class FirmwareAnalysis {
        +UUID id
        +ForeignKey firmware
        +CharField firmware_name
        +CharField version
        +CharField notes
        +ManyToManyField device
        +CharField firmware_Architecture
        +BooleanField user_emulation_test
        +BooleanField system_emulation_test
        +BooleanField web_report
        +BooleanField sbom_only_test
        +JSONField scan_modules
        +DateTimeField start_date
        +DateTimeField end_date
        +BooleanField finished
        +BooleanField failed
        +JSONField status
        +ManyToManyField label
        
        +get_flags() string
        +construct_emba_command() string
        +create_log_dir() void
        +set_meta_info() void
    }
    
    class Device {
        +CharField device_name
        +ForeignKey device_vendor
        +ForeignKey device_label
        +ForeignKey device_user
    }
    
    class Vendor {
        +CharField vendor_name
    }
    
    class Label {
        +CharField label_name
        +DateTimeField label_date
    }
    
    FirmwareAnalysis ||--o{ Device
    Device ||--|| Vendor
    Device ||--o| Label
    FirmwareAnalysis ||--o{ Label
```

Sources: [uploader/models.py:233-455](), [uploader/models.py:167-231]()

## Analysis Configuration

### EMBA Module Selection

The system provides a comprehensive set of EMBA modules organized by category:

| Category | Description | Example Modules |
|----------|-------------|-----------------|
| P_Modules | Pre-processing and extraction | `p50` (binwalk_extractor), `p55` (unblob_extractor) |
| S_Modules | Security analysis modules | `s100` (command_inj_check), `s12` (binary_protection) |
| L_Modules | Live testing modules | `l10` (system_emulation), `l25` (web_checks) |
| F_Modules | Final processing modules | `f20` (vul_aggregator), `f15` (cyclonedx_sbom) |
| Q_Modules | AI-assisted analysis | `q02` (openai_question) |

Sources: [uploader/forms.py:51-153]()

### Command Construction

The `get_flags()` method in `FirmwareAnalysis` constructs EMBA command-line flags:

```mermaid
graph LR
    FirmwareAnalysis --> get_flags["get_flags()"]
    get_flags --> version_flag["-X version"]
    get_flags --> device_flags["-Z device_name -Y vendor_name"]
    get_flags --> notes_flag["-N notes"]
    get_flags --> arch_flag["-a architecture"]
    get_flags --> emulation_flags["-E user_emulation -Q system_emulation"]
    get_flags --> web_flag["-W web_report"]
    get_flags --> module_flags["-m module1 -m module2"]
    
    get_flags --> construct_emba_command["construct_emba_command()"]
    construct_emba_command --> full_command["cd {emba_root} && ./emba.sh -f {firmware} -l {logs} {flags}"]
```

Sources: [uploader/models.py:356-396](), [uploader/models.py:430-454]()

## Analysis Submission Process

### Web Interface Submission

The `start_analysis` view handles form-based analysis submission:

```mermaid
graph TD
    start_analysis["start_analysis()"] --> validate_form["Validate FirmwareAnalysisForm"]
    validate_form --> check_auth["Check user authorization"]
    check_auth --> check_disk["Check disk space (20GB)"]
    check_disk --> save_analysis["Save FirmwareAnalysis"]
    save_analysis --> add_labels["Add device labels"]
    add_labels --> submit_firmware["submit_firmware()"]
    submit_firmware --> success["Redirect to dashboard"]
    submit_firmware --> error["HttpResponseServerError"]
```

Sources: [uploader/views.py:221-280]()

### API Submission

The `start_analysis_serialized` function handles API-based submission:

```mermaid
graph TD
    start_analysis_serialized["start_analysis_serialized()"] --> validate_serializer["FirmwareAnalysisSerializer.is_valid()"]
    validate_serializer --> create_analysis["serializer.save()"]
    create_analysis --> set_user["Set analysis.user from firmware.user"]
    set_user --> set_name["Set firmware_name from file basename"]
    set_name --> add_device_labels["Add labels from selected devices"]
    add_device_labels --> save_analysis["analysis.save()"]
    save_analysis --> submit_firmware["submit_firmware()"]
    submit_firmware --> return_id["Return analysis.id"]
    submit_firmware --> raise_exception["Raise BufferFullException"]
```

Sources: [uploader/views.py:126-156]()

## Permission System

The upload system implements role-based permissions:

| Permission | Required For | View Functions |
|------------|--------------|----------------|
| `uploader_permission_minimal` | Basic file upload | `save_file`, `uploader_home_minimal` |
| `uploader_permission_advanced` | Full upload features | `uploader_home`, `start_analysis`, `manage_file` |

Sources: [uploader/views.py:36](), [uploader/views.py:54](), [uploader/views.py:158]()

## URL Routing

The uploader URL patterns provide both web interface and API endpoints:

```mermaid
graph LR
    subgraph "Web Interface"
        uploader_home["/uploader/"]
        uploader_save["/uploader/save/"]
        uploader_start["/uploader/start/"]
        uploader_manage["/uploader/manage/"]
        uploader_minimal["/uploader-minimal/"]
    end
    
    subgraph "API Interface"
        api_uploader["/api/uploader/"]
    end
    
    subgraph "Management"
        device_setup["/uploader/device/"]
        vendor_setup["/uploader/vendor/"]
        label_setup["/uploader/label/"]
    end
```

Sources: [uploader/urls.py:10-28]()

## File Management Operations

The system provides complete file lifecycle management:

### File Download

The `download_firmware` view streams firmware files to users:

```mermaid
graph LR
    download_firmware["download_firmware()"] --> validate_form["Validate DownloadFirmwareForm"]
    validate_form --> check_auth["Check user authorization"]
    check_auth --> create_response["Create StreamingHttpResponse"]
    create_response --> set_headers["Set Content-Length & Content-Disposition"]
    set_headers --> stream_file["Stream file with FileWrapper"]
```

Sources: [uploader/views.py:346-378]()

### File Deletion

The `delete_fw_file` view removes firmware files and their storage:

- Validates `DeleteFirmwareForm`
- Checks user authorization
- Calls `firmware_file.delete()` which triggers `delete_fw_pre_delete_post` signal
- Removes file system directory via `shutil.rmtree`

Sources: [uploader/views.py:300-327](), [uploader/models.py:155-165]()

---

# Page: Analysis Execution Engine

# Analysis Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [embark/embark/consumers.py](embark/embark/consumers.py)
- [embark/embark/logreader.py](embark/embark/logreader.py)
- [embark/static/scripts/serviceDashboard.js](embark/static/scripts/serviceDashboard.js)
- [embark/templates/dashboard/serviceDashboard.html](embark/templates/dashboard/serviceDashboard.html)
- [embark/uploader/boundedexecutor.py](embark/uploader/boundedexecutor.py)

</details>



The Analysis Execution Engine is the core orchestration system that manages the execution of EMBA (Embedded Analyzer) firmware analysis processes within EMBArk. It provides bounded concurrency control, real-time progress tracking, and WebSocket-based status updates to the user interface. The engine handles the complete lifecycle of firmware analysis from command submission through execution monitoring to result processing.

For information about firmware upload and initial analysis setup, see [Firmware Upload and Analysis](#3.1). For details about distributed worker management, see [Worker Management System](#3.3).

## Core Architecture

The Analysis Execution Engine consists of three primary components working together to provide reliable, monitored analysis execution:

```mermaid
graph TB
    subgraph "Analysis Execution Engine"
        BoundedExecutor["BoundedExecutor<br/>embark/uploader/boundedexecutor.py"]
        LogReader["LogReader<br/>embark/embark/logreader.py"]
        ProgressConsumer["ProgressConsumer<br/>embark/embark/consumers.py"]
    end
    
    subgraph "External Systems"
        EMBA["EMBA Process<br/>Subprocess execution"]
        Database["MySQL Database<br/>FirmwareAnalysis model"]
        WebSocket["WebSocket Client<br/>Frontend Dashboard"]
        FileSystem["File System<br/>Log files & results"]
    end
    
    BoundedExecutor --> EMBA
    BoundedExecutor --> Database
    LogReader --> FileSystem
    LogReader --> Database
    LogReader --> ProgressConsumer
    ProgressConsumer --> WebSocket
    EMBA --> FileSystem
```

**Sources:** [embark/uploader/boundedexecutor.py:52-469](), [embark/embark/logreader.py:38-423](), [embark/embark/consumers.py:17-64]()

## BoundedExecutor System

The `BoundedExecutor` class provides thread pool management with queue size limitations to prevent system resource exhaustion during concurrent analysis operations.

### Queue Management Configuration

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `MAX_WORKERS` | 4 | Maximum concurrent analysis processes |
| `MAX_QUEUE` | 4 | Maximum queued analysis requests |
| ThreadPoolExecutor | `executor` | Underlying thread pool implementation |
| BoundedSemaphore | `semaphore` | Queue state tracking mechanism |

**Sources:** [embark/uploader/boundedexecutor.py:37-45]()

### Core Execution Methods

The `BoundedExecutor` provides several key methods for analysis management:

```mermaid
graph TD
    submit["submit(function_cmd, *args, **kwargs)"]
    run_emba_cmd["run_emba_cmd(cmd, analysis_id, active_analyzer_dir)"]
    kill_emba_cmd["kill_emba_cmd(analysis_id)"]
    csv_read["csv_read(analysis_id, _path, _cmd)"]
    
    submit --> semaphore_acquire["semaphore.acquire(blocking=False)"]
    semaphore_acquire -->|"Queue Available"| executor_submit["executor.submit(function_cmd)"]
    semaphore_acquire -->|"Queue Full"| return_none["return None"]
    
    run_emba_cmd --> popen_process["Popen(cmd, shell=True)"]
    popen_process --> proc_communicate["proc.communicate()"]
    proc_communicate --> csv_location["CSV log processing"]
    csv_location --> result_read_in["result_read_in(analysis_id)"]
    
    kill_emba_cmd --> pkill_cmd["sudo pkill -f {analysis_id}"]
```

**Sources:** [embark/uploader/boundedexecutor.py:201-226](), [embark/uploader/boundedexecutor.py:60-164](), [embark/uploader/boundedexecutor.py:166-188]()

## LogReader Real-Time Monitoring

The `LogReader` class provides real-time monitoring of EMBA analysis progress by watching log file changes and parsing execution phases.

### EMBA Phase Detection

The system recognizes four main EMBA execution phases:

```mermaid
graph LR
    P_Phase["P Phase<br/>Pre-checking<br/>EMBA_P_PHASE = 0"]
    S_Phase["S Phase<br/>Testing<br/>EMBA_S_PHASE = 1"]
    L_Phase["L Phase<br/>System emulation<br/>EMBA_L_PHASE = 2"]
    F_Phase["F Phase<br/>Reporting<br/>EMBA_F_PHASE = 3"]
    
    P_Phase --> S_Phase
    S_Phase --> L_Phase
    L_Phase --> F_Phase
```

**Sources:** [embark/embark/logreader.py:30-36](), [embark/embark/logreader.py:102-107]()

### Log Processing Pipeline

The `LogReader` uses inotify filesystem events and reactive programming (RxPy) to process log changes:

```mermaid
graph TD
    inotify_events["inotify_events(path)<br/>File system monitoring"]
    get_diff["get_diff(log_file)<br/>Calculate file differences"]
    input_processing["input_processing(tmp_inp)<br/>RxPy stream processing"]
    
    status_observer["Status Observer<br/>Pattern: \\[\\*\\]*"]
    phase_observer["Phase Observer<br/>Pattern: \\[\\!\\]*"]
    
    update_status["update_status(stream_item_list)<br/>Calculate percentage & module"]
    update_phase["update_phase(stream_item_list)<br/>Reset module count"]
    
    save_status["save_status()<br/>Update database & WebSocket"]
    
    inotify_events --> get_diff
    get_diff --> input_processing
    input_processing --> status_observer
    input_processing --> phase_observer
    status_observer --> update_status
    phase_observer --> update_phase
    update_status --> save_status
    update_phase --> save_status
```

**Sources:** [embark/embark/logreader.py:282-324](), [embark/embark/logreader.py:371-409](), [embark/embark/logreader.py:412-422]()

## WebSocket Progress Communication

The system provides real-time progress updates to the frontend through WebSocket connections managed by Django Channels.

### Consumer Implementation

The `ProgressConsumer` handles WebSocket communication:

```mermaid
sequenceDiagram
    participant Frontend as "serviceDashboard.js"
    participant Consumer as "ProgressConsumer"
    participant Database as "FirmwareAnalysis"
    participant LogReader as "LogReader"
    
    Frontend->>Consumer: WebSocket Connect
    Consumer->>Consumer: channel_layer.group_add("services_{user}")
    Frontend->>Consumer: "Reload" message
    Consumer->>Database: get_message() - filter by user
    Database-->>Consumer: analysis status data
    Consumer->>Frontend: JSON status update
    
    loop Real-time Updates
        LogReader->>Consumer: channel_layer.group_send()
        Consumer->>Frontend: Progress update
    end
```

**Sources:** [embark/embark/consumers.py:18-64](), [static/scripts/serviceDashboard.js:95-118]()

## Status Data Structure

The analysis status information is stored in a JSON field within the `FirmwareAnalysis` model:

| Field | Type | Purpose |
|-------|------|---------|
| `percentage` | Integer | Completion percentage (0-100) |
| `last_update` | String | Timestamp of last status change |
| `last_module` | String | Currently executing EMBA module |
| `last_phase` | String | Current analysis phase description |
| `module_list` | Array | History of executed modules |
| `phase_list` | Array | History of phase transitions |
| `finished` | Boolean | Analysis completion status |
| `work` | Boolean | Active processing indicator |

**Sources:** [embark/embark/logreader.py:60-64](), [embark/embark/logreader.py:73-97]()

## Command Execution Flow

The complete flow from analysis submission to completion follows this pattern:

```mermaid
graph TD
    submit_request["Analysis Request"]
    bounded_submit["BoundedExecutor.submit()"]
    semaphore_check{"Semaphore Available?"}
    
    queue_full["Return None<br/>Queue Full"]
    thread_execute["ThreadPoolExecutor.submit()"]
    run_emba["run_emba_cmd()"]
    
    start_subprocess["Popen(emba_command)"]
    save_pid["Save process PID"]
    log_reader_start["LogReader initialization"]
    
    monitor_loop["Log monitoring loop"]
    process_complete{"Process Complete?"}
    csv_processing["CSV result processing"]
    db_update["Database status update"]
    email_notification["Email notification"]
    cleanup["Resource cleanup"]
    
    submit_request --> bounded_submit
    bounded_submit --> semaphore_check
    semaphore_check -->|No| queue_full
    semaphore_check -->|Yes| thread_execute
    thread_execute --> run_emba
    run_emba --> start_subprocess
    start_subprocess --> save_pid
    start_subprocess --> log_reader_start
    log_reader_start --> monitor_loop
    monitor_loop --> process_complete
    process_complete -->|No| monitor_loop
    process_complete -->|Yes| csv_processing
    csv_processing --> db_update
    db_update --> email_notification
    email_notification --> cleanup
```

**Sources:** [embark/uploader/boundedexecutor.py:201-226](), [embark/uploader/boundedexecutor.py:60-164](), [embark/embark/logreader.py:39-71]()

## Error Handling and Recovery

The execution engine includes comprehensive error handling mechanisms:

### Process Termination

The `kill_emba_cmd` method provides forced termination of analysis processes:

```python
# Command structure for process termination
cmd = f"sudo pkill -f {analysis_id}"
```

**Sources:** [embark/uploader/boundedexecutor.py:166-188]()

### Shutdown Procedures

The `shutdown` method ensures graceful system termination:

1. Calls `executor.shutdown(wait=True)`
2. Sets all running analyses to failed status
3. Updates database with failure state

**Sources:** [embark/uploader/boundedexecutor.py:228-238]()

### Exception Management

The system handles various exception types:
- `BoundedException` for EMBA-specific failures
- Generic exception handling with admin email notifications
- Database connection cleanup with `close_old_connections()`

**Sources:** [embark/uploader/boundedexecutor.py:48-49](), [embark/uploader/boundedexecutor.py:126-134]()

---

# Page: Worker Management System

# Worker Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [embark/uploader/executor.py](embark/uploader/executor.py)
- [embark/workers/apps.py](embark/workers/apps.py)
- [embark/workers/models.py](embark/workers/models.py)
- [embark/workers/orchestrator.py](embark/workers/orchestrator.py)
- [embark/workers/tasks.py](embark/workers/tasks.py)
- [embark/workers/tests.py](embark/workers/tests.py)
- [embark/workers/update/dependencies.py](embark/workers/update/dependencies.py)
- [embark/workers/update/update.py](embark/workers/update/update.py)
- [embark/workers/urls.py](embark/workers/urls.py)
- [embark/workers/views.py](embark/workers/views.py)

</details>



The Worker Management System provides distributed, scalable firmware analysis execution across remote worker nodes. It manages SSH-based connections to worker machines, orchestrates task assignment, handles dependency updates, and provides a web interface for configuration and monitoring. This system enables EMBArk to scale beyond single-machine analysis by distributing EMBA firmware scans across multiple remote nodes.

For information about the analysis execution engine that coordinates with workers, see [Analysis Execution Engine](#3.2). For the web interface components that manage workers, see [Worker Configuration Interface](#3.4).

## Architecture Overview

The Worker Management System consists of several interconnected components that handle the complete lifecycle of distributed worker nodes:

```mermaid
graph TB
    subgraph "Web Interface Layer"
        WorkerViews["workers.views<br/>Worker Management Views"]
        ConfigForm["ConfigurationForm<br/>SSH Credential Input"]
    end
    
    subgraph "Core Models"
        Worker["Worker<br/>Node Representation"]
        Configuration["Configuration<br/>SSH Credentials & IP Range"]
        WorkerDependencyVersion["WorkerDependencyVersion<br/>Installed Versions"]
        DependencyVersion["DependencyVersion<br/>Available Versions"]
    end
    
    subgraph "Task Management"
        Orchestrator["Orchestrator<br/>Task Assignment Engine"]
        OrchestratorTask["OrchestratorTask<br/>Firmware Analysis Job"]
        OrchestratorState["OrchestratorState<br/>Persistence Model"]
    end
    
    subgraph "Background Tasks"
        WorkerTasks["workers.tasks<br/>Celery Task Functions"]
        UpdateWorkerInfo["update_worker_info<br/>Health Check Task"]
        StartAnalysis["start_analysis<br/>Remote Execution"]
        MonitorWorker["monitor_worker_and_fetch_logs<br/>Progress Tracking"]
    end
    
    subgraph "SSH & Updates"
        UpdateSystem["workers.update.update<br/>SSH Management"]
        DependencySystem["workers.update.dependencies<br/>Version Control"]
        DependencyLock["DependencyLock<br/>Concurrency Control"]
    end
    
    WorkerViews --> Worker
    WorkerViews --> Configuration
    WorkerViews --> WorkerTasks
    
    Worker --> Configuration
    Worker --> WorkerDependencyVersion
    
    Orchestrator --> OrchestratorTask
    Orchestrator --> OrchestratorState
    Orchestrator --> Worker
    
    WorkerTasks --> UpdateSystem
    WorkerTasks --> Orchestrator
    WorkerTasks --> Worker
    
    UpdateSystem --> DependencySystem
    DependencySystem --> DependencyLock
    DependencySystem --> DependencyVersion
```

Sources: [embark/workers/models.py:1-293](), [embark/workers/orchestrator.py:1-370](), [embark/workers/tasks.py:1-832](), [embark/workers/views.py:1-504]()

## Core Data Models

The system's data persistence layer defines the relationships between workers, configurations, and dependencies:

### Worker and Configuration Models

| Model | Purpose | Key Fields |
|-------|---------|------------|
| `Configuration` | SSH credential template for worker groups | `ssh_user`, `ssh_password`, `ssh_private_key`, `ip_range` |
| `Worker` | Individual worker node representation | `ip_address`, `system_info`, `reachable`, `analysis_id` |
| `WorkerDependencyVersion` | Tracks installed dependency versions | `emba`, `emba_head`, `nvd_head`, `deb_list` |
| `DependencyVersion` | Available dependency versions from update checks | `emba`, `emba_head`, `nvd_head`, `deb_list` |

The `Worker` model includes several status enums defined in `ConfigStatus`:

```mermaid
stateDiagram-v2
    [*] --> UNCONFIGURED: "Worker Created"
    UNCONFIGURED --> CONFIGURING: "Dependencies Installing"
    CONFIGURING --> CONFIGURED: "Setup Complete"
    CONFIGURING --> ERROR: "Setup Failed"
    ERROR --> CONFIGURING: "Retry Update"
    CONFIGURED --> CONFIGURING: "Update Triggered"
    CONFIGURED --> UNCONFIGURED: "Hard Reset"
```

Sources: [embark/workers/models.py:108-174](), [embark/workers/models.py:19-79](), [embark/workers/models.py:85-107]()

## Task Orchestration Engine

The `Orchestrator` class serves as the central task assignment engine, managing worker availability and firmware analysis job distribution:

```mermaid
graph LR
    subgraph "Orchestrator State"
        FreeWorkers["free_workers<br/>Dict[str, Worker]"]
        BusyWorkers["busy_workers<br/>Dict[str, Worker]"]
        TaskQueue["tasks<br/>deque[OrchestratorTask]"]
    end
    
    subgraph "Task Management Methods"
        QueueTask["queue_task()<br/>Add to FIFO Queue"]
        AssignTasks["assign_tasks()<br/>Distribute to Free Workers"]
        AssignWorker["assign_worker()<br/>Mark Busy & Start"]
        ReleaseWorker["release_worker()<br/>Mark Free"]
    end
    
    subgraph "Worker Management Methods"
        AddWorker["add_worker()<br/>Register as Free"]
        RemoveWorker["remove_worker()<br/>Unregister"]
        Reset["reset()<br/>Clear All State"]
    end
    
    subgraph "Persistence"
        RedisLock["REDIS_CLIENT.lock()<br/>Coordination"]
        OrchestratorStateModel["OrchestratorState Model<br/>Database Persistence"]
    end
    
    FreeWorkers --> AssignTasks
    TaskQueue --> AssignTasks
    AssignTasks --> AssignWorker
    AssignWorker --> BusyWorkers
    BusyWorkers --> ReleaseWorker
    ReleaseWorker --> FreeWorkers
    
    QueueTask --> TaskQueue
    AddWorker --> FreeWorkers
    RemoveWorker --> FreeWorkers
    RemoveWorker --> BusyWorkers
    
    Reset --> FreeWorkers
    Reset --> BusyWorkers
    Reset --> TaskQueue
    
    RedisLock --> OrchestratorStateModel
```

The orchestrator uses Redis-based distributed locking to ensure thread-safe operations across multiple EMBArk instances. Each method that modifies state acquires a lock using `REDIS_CLIENT.lock(LOCK_KEY, LOCK_TIMEOUT)`.

Sources: [embark/workers/orchestrator.py:52-370](), [embark/workers/orchestrator.py:21-24]()

## Worker Lifecycle Management

Workers progress through distinct lifecycle phases managed by Celery background tasks:

### Discovery and Registration

Workers are discovered through IP range scanning triggered by the `config_worker_scan_task`:

```mermaid
sequenceDiagram
    participant UI as "Web Interface"
    participant Task as "config_worker_scan_task"
    participant Scanner as "_scan_for_worker"
    participant SSH as "SSH Connection Test"
    participant DB as "Database"
    
    UI->>Task: "Trigger IP Range Scan"
    Task->>Task: "Parse IP Network"
    
    loop "For Each IP in Range"
        Task->>Scanner: "Test IP Address"
        Scanner->>SSH: "TCP Socket Test"
        SSH-->>Scanner: "Connection Result"
        
        alt "SSH Success"
            Scanner->>SSH: "Test sudo privileges"
            SSH-->>Scanner: "Sudo Test Result"
            Scanner->>DB: "Create/Update Worker"
        else "Connection Failed"
            Scanner->>Scanner: "Skip IP"
        end
    end
    
    Task->>UI: "Scan Complete"
```

Sources: [embark/workers/tasks.py:799-832](), [embark/workers/tasks.py:743-797]()

### Configuration and Setup

Once discovered, workers undergo dependency installation through the update queue system:

```mermaid
graph TD
    WorkerFound["Worker Discovered"] --> QueueUpdates["Queue Dependency Updates"]
    QueueUpdates --> DepsUpdate["Queue DEPS Update"]
    QueueUpdates --> RepoUpdate["Queue REPO Update"] 
    QueueUpdates --> ExternalUpdate["Queue EXTERNAL Update"]
    QueueUpdates --> DockerUpdate["Queue DOCKERIMAGE Update"]
    
    DepsUpdate --> ProcessQueue["process_update_queue()"]
    RepoUpdate --> ProcessQueue
    ExternalUpdate --> ProcessQueue
    DockerUpdate --> ProcessQueue
    
    ProcessQueue --> SSHConnect["SSH Connect to Worker"]
    SSHConnect --> CopyFiles["_copy_files() - SFTP Transfer"]
    CopyFiles --> RunInstaller["Execute installer.sh"]
    RunInstaller --> UpdateInfo["update_dependencies_info()"]
    UpdateInfo --> WorkerReady["Worker CONFIGURED"]
```

Sources: [embark/workers/tasks.py:165-178](), [embark/workers/update/update.py:121-158](), [embark/workers/update/update.py:177-207]()

## SSH Management and Security

The system handles SSH connectivity through a comprehensive credential management approach:

### SSH Key Generation and Distribution

Each `Configuration` generates RSA key pairs for passwordless authentication:

```mermaid
graph LR
    subgraph "Key Generation"
        CreateConfig["create_config() View"] --> GenerateRSA["RSA.generate()"]
        GenerateRSA --> SaveKeys["Store Private/Public Keys"]
    end
    
    subgraph "Key Distribution"
        SetupSSH["setup_ssh_key()"] --> CreateSSHDir["_create_ssh_config_dir()"]
        CreateSSHDir --> CopyID["sshpass + ssh-copy-id"]
        CopyID --> DisablePW["Disable Password Auth"]
    end
    
    subgraph "Sudoers Management"
        InitSudoers["init_sudoers_file()"] --> AddEntry["Add NOPASSWD Entry"]
        AddEntry --> RestartSSH["Restart SSH Service"]
    end
    
    SaveKeys --> SetupSSH
    DisablePW --> InitSudoers
```

The SSH key management ensures secure, automated access while maintaining proper authentication controls.

Sources: [embark/workers/views.py:111-136](), [embark/workers/update/update.py:290-325](), [embark/workers/update/update.py:209-241]()

## Dependency Management System

The system maintains dependency versions and handles updates through a sophisticated locking mechanism:

### Dependency Types and Versioning

| DependencyType | Description | Version Tracking |
|----------------|-------------|------------------|
| `DEPS` | APT packages for EMBA | SHA256 checksums of .deb files |
| `REPO` | EMBA Git repository | Git commit hash |
| `EXTERNAL` | NVD/EPSS data feeds | Commit hashes for external repos |
| `DOCKERIMAGE` | EMBA Docker container | Docker image tag |

### Dependency Lock Coordination

The `DependencyLock` class provides thread-safe access to shared dependency files:

```mermaid
stateDiagram-v2
    [*] --> UNAVAILABLE: "Initial State"
    UNAVAILABLE --> IN_PROGRESS: "Setup Started"
    IN_PROGRESS --> AVAILABLE: "Setup Complete"
    AVAILABLE --> IN_PROGRESS: "Update Started"
    AVAILABLE --> UNAVAILABLE: "Version Outdated"
    IN_PROGRESS --> UNAVAILABLE: "Setup Failed"
    
    note right of AVAILABLE: "Workers can use dependency"
    note right of IN_PROGRESS: "Blocked until complete"
    note right of UNAVAILABLE: "Requires setup"
```

Sources: [embark/workers/models.py:175-180](), [embark/workers/update/dependencies.py:99-196](), [embark/workers/models.py:284-293]()

## Health Monitoring and Reconnection

The system continuously monitors worker health through periodic tasks and handles disconnections gracefully:

### Worker Health Monitoring

The `update_worker_info` task runs every 2 minutes to check worker status:

```mermaid
sequenceDiagram
    participant Celery as "Celery Beat Scheduler"
    participant Task as "update_worker_info"
    participant Worker as "Remote Worker"
    participant Orchestrator as "Orchestrator"
    participant DB as "Database"
    
    loop "Every 2 Minutes"
        Celery->>Task: "Execute Health Check"
        
        loop "For Each Worker"
            Task->>Worker: "SSH Connect & System Info"
            
            alt "Connection Success"
                Worker-->>Task: "System Information"
                Task->>DB: "Update last_reached, reachable=True"
                
                alt "Previously Unreachable"
                    Task->>Task: "setup_reconnected_worker_task"
                    Task->>Orchestrator: "Re-add to Orchestrator"
                end
                
            else "Connection Failed"
                Task->>Task: "_handle_unreachable_worker"
                Task->>Orchestrator: "Remove from Orchestrator"
                Task->>DB: "Set reachable=False"
                
                alt "Analysis Running"
                    Task->>Task: "_new_analysis_from"
                    Task->>Task: "Reschedule Analysis"
                end
            end
        end
    end
```

Sources: [embark/workers/tasks.py:42-55](), [embark/workers/tasks.py:224-253](), [embark/workers/tasks.py:181-221]()

## Remote Analysis Execution

When firmware analysis is assigned to a worker, the system handles the complete remote execution lifecycle:

### Analysis Execution Flow

```mermaid
sequenceDiagram
    participant Orchestrator as "Orchestrator"
    participant StartTask as "start_analysis Task"
    participant Worker as "Remote Worker"
    participant Monitor as "monitor_worker_and_fetch_logs"
    participant LogSync as "Log Synchronization"
    
    Orchestrator->>StartTask: "start_analysis.delay()"
    StartTask->>Worker: "SSH Connect"
    StartTask->>Worker: "Copy Firmware File"
    StartTask->>Worker: "Start EMBA Docker Container"
    StartTask->>Monitor: "monitor_worker_and_fetch_logs.delay()"
    
    loop "Until Analysis Complete"
        Monitor->>Worker: "_fetch_analysis_logs()"
        Worker-->>Monitor: "Compressed Log Archive"
        Monitor->>Monitor: "Extract Logs Locally"
        Monitor->>Worker: "_is_emba_running()"
        Worker-->>Monitor: "Container Status"
        
        alt "Analysis Complete"
            Monitor->>Monitor: "Break Loop"
        else "Still Running"
            Monitor->>Monitor: "Sleep 2 seconds"
        end
    end
    
    Monitor->>Orchestrator: "Release Worker"
    Monitor->>StartTask: "worker_soft_reset_task"
```

The remote execution system ensures that logs are continuously synchronized and workers are properly cleaned up after analysis completion.

Sources: [embark/workers/tasks.py:255-295](), [embark/workers/tasks.py:297-354](), [embark/workers/tasks.py:355-415]()

## Web Management Interface

The worker management web interface provides comprehensive control over worker configurations and operations:

### Main Interface Components

| View Function | Route | Purpose |
|---------------|-------|---------|
| `worker_main` | `/worker/` | Display configurations and workers |
| `create_config` | `/worker/create_config/` | Create SSH configuration |
| `config_worker_scan` | `/worker/scan/<id>/` | Scan IP range for workers |
| `configure_worker` | `/worker/configure/<id>/` | Install dependencies |
| `worker_soft_reset` | `/worker/soft_reset/<id>/` | Clean worker without uninstall |
| `worker_hard_reset` | `/worker/hard_reset/<id>/` | Complete worker reinstall |

### Permission System

All worker management operations require the `users.worker_permission` permission, ensuring only authorized users can manage the distributed infrastructure.

Sources: [embark/workers/views.py:28-78](), [embark/workers/urls.py:9-36](), [embark/workers/views.py:29-30]()

The Worker Management System provides a robust foundation for distributed firmware analysis, handling the complexity of remote worker coordination while maintaining security and reliability through comprehensive monitoring and automated recovery mechanisms.

---

# Page: Worker Configuration Interface

# Worker Configuration Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codeql-config.yml](codeql-config.yml)
- [embark.service](embark.service)
- [embark/static/content/css/workerOverview.css](embark/static/content/css/workerOverview.css)
- [embark/templates/workers/overview.html](embark/templates/workers/overview.html)

</details>



This document covers the web-based interface for configuring, monitoring, and managing distributed worker nodes in EMBArk. The Worker Configuration Interface provides administrators with tools to create worker configurations, deploy EMBA to remote nodes, monitor system health, and manage updates across the distributed analysis infrastructure.

For information about the underlying worker management system and orchestration logic, see [Worker Management System](#3.3). For details about the analysis execution engine that coordinates with workers, see [Analysis Execution Engine](#3.2).

## Interface Overview

The Worker Configuration Interface is implemented as a single-page view that displays two primary sections side-by-side: worker configurations and individual worker nodes. The interface provides real-time status information and administrative controls for the distributed analysis infrastructure.

### Page Structure

```mermaid
graph TB
    subgraph "Worker Configuration Interface"
        ConfigContainer["configuration-container"]
        WorkerContainer["worker-container"]
    end
    
    subgraph ConfigContainer
        ConfigTable["Configuration Table"]
        AddConfigModal["config-modal"]
        ConfigActions["Actions: Scan, Delete, Install"]
        ConfigDropdown["actions-dropdown: Update, Reset, SSH Key"]
    end
    
    subgraph WorkerContainer
        CheckUpdatesBtn["Check updates button"]
        WorkerTable["Worker Nodes Table"]
        WorkerActions["Worker Actions Dropdown"]
        UpdateModals["update-modal-*: EMBA, APT, External"]
    end
    
    ConfigTable --> ConfigActions
    ConfigActions --> ConfigDropdown
    WorkerTable --> WorkerActions
    WorkerActions --> UpdateModals
```

Sources: [embark/templates/workers/overview.html:5-298]()

## Configuration Management

The configuration management section allows administrators to create and manage worker configuration profiles that define connection parameters and deployment targets for groups of worker nodes.

### Configuration Table Structure

The configuration table displays key information about each worker configuration:

| Field | Description | Source |
|-------|-------------|---------|
| ID | Unique configuration identifier | `config.id` |
| Name | Human-readable configuration name | `config.name` |
| Created | Configuration creation timestamp | `config.created_at` |
| IP Range | CIDR notation IP range for worker discovery | `config.ip_range` |
| SSH Username | SSH user for remote connections | `config.ssh_user` |
| Scan Status | Current scanning/discovery status | `config.scan_status` |
| Reachable | Count of reachable vs total workers | `config.reachable_workers / config.total_workers` |

### Configuration Actions

```mermaid
graph LR
    Config["Configuration Row"] --> PrimaryActions["Primary Actions"]
    Config --> DropdownActions["Dropdown Actions"]
    
    subgraph PrimaryActions
        ScanBtn["embark-worker-scan"]
        DeleteBtn["embark-delete-configuration"]
        InstallBtn["embark-worker-configure"]
    end
    
    subgraph DropdownActions
        UpdateEmba["embark-configuration-update?update=emba"]
        UpdateDeps["embark-configuration-update?update=deps"]
        UpdateExternal["embark-configuration-update?update=external"]
        HardReset["embark-configuration-hard-reset"]
        SoftReset["embark-configuration-soft-reset"]
        SSHKeyDownload["embark-configuration-sshkey-download"]
    end
```

Sources: [embark/templates/workers/overview.html:30-76]()

### Configuration Creation Modal

The interface provides a modal dialog for creating new worker configurations with the following fields:

- **Name**: Descriptive name for the configuration
- **SSH Username**: Username for SSH connections to worker nodes
- **SSH Password**: Password for SSH authentication
- **IP Range (CIDR)**: Network range to scan for available workers

The modal is controlled by JavaScript event handlers that manage display state and form submission.

Sources: [embark/templates/workers/overview.html:84-105](), [embark/templates/workers/overview.html:302-313]()

## Worker Node Management

The worker node section displays detailed information about individual worker nodes discovered and configured within each configuration profile.

### Worker Table Columns

The worker table provides comprehensive system information for each node:

```mermaid
graph TB
    subgraph "Worker Node Information"
        BasicInfo["IP Address, Status, Config IDs"]
        AnalysisInfo["Analysis ID, Config Status"]
        SystemInfo["OS Version, CPU, Memory, Disk"]
        VersionInfo["EMBA Version, External Directory"]
        Actions["Actions Dropdown"]
    end
    
    BasicInfo --> StatusIcon["🟢 Reachable / 🔴 Unreachable"]
    AnalysisInfo --> AnalysisSlice["analysis_id|slice:'-5:'"]
    SystemInfo --> SystemInfoObj["worker.system_info.*"]
    VersionInfo --> DependencyVersion["worker.dependency_version.*"]
    Actions --> UpdateDots["Update notification dots"]
```

### System Information Display

Worker nodes display detailed system information retrieved from the remote hosts:

- **OS Info**: Operating system version from `worker.system_info.os_info`
- **CPU Info**: Processor information from `worker.system_info.cpu_info`  
- **RAM Info**: Memory statistics from `worker.system_info.ram_info`
- **Disk Info**: Storage information from `worker.system_info.disk_info`

### Version Tracking

The interface tracks multiple dependency versions for each worker:

- **EMBA Version**: Current EMBA version and Git commit hash (`worker.dependency_version.emba`, `worker.dependency_version.emba_head`)
- **NVD Database**: National Vulnerability Database commit hash and timestamp
- **EPSS Database**: Exploit Prediction Scoring System data version

Sources: [embark/templates/workers/overview.html:115-143]()

## Update Management System

The interface provides a sophisticated update management system that tracks outdated dependencies and provides detailed diff information before applying updates.

### Update Status Indicators

Visual indicators show when updates are available:

```mermaid
graph LR
    Worker["Worker Node"] --> UpdateCheck["Dependency Version Check"]
    UpdateCheck --> OutdatedFlags["*_outdated flags"]
    
    OutdatedFlags --> EmbaOutdated["emba_outdated"]
    OutdatedFlags --> DebOutdated["deb_outdated"] 
    OutdatedFlags --> ExternalOutdated["external_outdated"]
    
    EmbaOutdated --> UpdateDot["update-dot span"]
    DebOutdated --> UpdateDot
    ExternalOutdated --> UpdateDot
```

### Update Modals

Each update type has a dedicated modal that shows detailed information about available updates:

#### EMBA Update Modal
- Displays current EMBA version and commit hash
- Shows available version when updates exist
- Provides update action if `worker.dependency_version.emba_outdated` is true

#### APT Dependencies Modal
- Shows detailed package differences via `worker.dependency_version.deb_list_diff`
- Displays updated packages with version changes (old → new)
- Lists new packages and removed packages
- Includes current package versions when no updates are available

#### External Directory Modal
- Shows NVD and EPSS database versions and timestamps
- Compares current versions with available updates
- Displays Git commit hashes for both databases

Sources: [embark/templates/workers/overview.html:178-291]()

## JavaScript Interface Controls

The interface uses extensive JavaScript to manage modal dialogs, dropdown menus, and user interactions.

### Event Handlers

```mermaid
graph TB
    DOMContentLoaded["DOMContentLoaded Event"] --> EventHandlers["Event Handler Registration"]
    
    EventHandlers --> ConfigModal["config-modal-toggle"]
    EventHandlers --> ActionsDropdown["toggle-actions-menu"]
    EventHandlers --> UpdateDiff["toggle-update-diff"]
    EventHandlers --> ModalClose["modal-close, modal-abort-button"]
    
    ConfigModal --> ModalDisplay["Modal display toggle"]
    ActionsDropdown --> MenuDisplay["Dropdown menu display"]
    UpdateDiff --> UpdateModalDisplay["Update modal display"]
    ModalClose --> CloseModal["Modal close handling"]
```

### Key JavaScript Functions

- **Configuration Modal Control**: Toggles display of the configuration creation modal
- **Actions Dropdown Management**: Handles the "..." button dropdown menus for configurations and workers
- **Update Modal System**: Manages update diff modals with dependency type and worker ID parameters
- **Click Outside Handling**: Closes modals and dropdowns when clicking outside their boundaries

Sources: [embark/templates/workers/overview.html:300-371]()

## CSS Styling and Layout

The interface uses a flexible layout with specialized styling for different component types.

### Layout Structure

The main container uses flexbox to create side-by-side sections:

```css
.overview-container {
    display: flex;
    gap: 2rem;
    align-items: flex-start;
}

.configuration-container, .worker-container {
    flex: 1;
    padding: 1rem;
    border: 1px solid #ccc;
    border-radius: 8px;
    background-color: rgb(91, 25, 166);
}
```

### Interactive Elements

The interface provides consistent styling for buttons, forms, and interactive elements:

- **Action Buttons**: Green primary buttons with hover effects and shadows
- **Dropdown Menus**: Positioned dropdowns with white backgrounds and borders
- **Update Indicators**: Red circular dots positioned absolutely on buttons
- **Modal Dialogs**: Fixed-position overlays with centered content and backdrop

Sources: [embark/static/content/css/workerOverview.css:1-295]()

## URL Routes and Actions

The interface integrates with Django URL routes to perform various worker management actions:

| Action | Route | Purpose |
|--------|-------|---------|
| Worker Scan | `embark-worker-scan` | Scan IP range for available workers |
| Delete Configuration | `embark-delete-configuration` | Remove a worker configuration |
| Install Configuration | `embark-worker-configure` | Deploy EMBA to workers in configuration |
| Configuration Update | `embark-configuration-update` | Update dependencies for entire configuration |
| Worker Update | `embark-worker-update` | Update individual worker dependencies |
| Hard Reset | `embark-worker-hard-reset` / `embark-configuration-hard-reset` | Complete system reset |
| Soft Reset | `embark-worker-soft-reset` / `embark-configuration-soft-reset` | Partial system reset |
| SSH Key Download | `embark-configuration-sshkey-download` | Download SSH key for configuration |
| Check Updates | `embark-worker-check-updates` | Check for available updates across all workers |

Sources: [embark/templates/workers/overview.html:30-76](), [embark/templates/workers/overview.html:168-288]()

---

# Page: Report Generation and Dashboards

# Report Generation and Dashboards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [embark/dashboard/forms.py](embark/dashboard/forms.py)
- [embark/dashboard/urls.py](embark/dashboard/urls.py)
- [embark/dashboard/views.py](embark/dashboard/views.py)
- [embark/embark/helper.py](embark/embark/helper.py)
- [embark/reporter/urls.py](embark/reporter/urls.py)
- [embark/reporter/views.py](embark/reporter/views.py)
- [embark/templates/dashboard/reportDashboard.html](embark/templates/dashboard/reportDashboard.html)

</details>



This document covers EMBArk's reporting and dashboard system, which provides visualization, data aggregation, and export capabilities for firmware analysis results. The system generates both interactive web dashboards and structured data exports from completed EMBA analysis runs.

For information about analysis execution and log monitoring, see [Analysis Execution Engine](#3.2). For details about the web interface components, see [Dashboard Components](#4.2).

## System Overview

The report generation and dashboard system consists of two main Django applications: the `reporter` module for data generation and export, and the `dashboard` module for web interface components. Together, they provide comprehensive access to analysis results through multiple presentation formats.

```mermaid
graph TB
    subgraph "Dashboard Views"
        MainDash["main_dashboard()<br/>Accumulated Statistics"]
        ReportDash["report_dashboard()<br/>Analysis Table"]
        IndividualDash["individual_report_dashboard()<br/>Single Analysis Detail"]
        ServiceDash["service_dashboard()<br/>Running Analyses"]
    end
    
    subgraph "Reporter API"
        IndividualAPI["get_individual_report()<br/>JSON Analysis Data"]
        AccumulatedAPI["get_accumulated_reports()<br/>Aggregated Statistics"]
        LoadAPI["get_load()<br/>System Metrics"]
        StatusAPI["status_report()<br/>Analysis Status"]
    end
    
    subgraph "Report Serving"
        HTMLReport["html_report()<br/>EMBA HTML Reports"]
        HTMLPath["html_report_path()<br/>Report Subdirectories"]
        HTMLResource["html_report_resource()<br/>CSS/Images"]
    end
    
    subgraph "Export Functions"
        ZipDownload["download_zipped()<br/>Log Archives"]
        MakeZip["make_zip()<br/>Archive Creation"]
        SBOMExport["get_sbom_analysis()<br/>SBOM Export"]
    end
    
    subgraph "Data Sources"
        ResultModel[("Result Model<br/>Analysis Results")]
        FirmwareModel[("FirmwareAnalysis Model<br/>Analysis Metadata")]
        SBOMModel[("SoftwareBillOfMaterial Model<br/>Component Data")]
        LogFiles[("EMBA Log Files<br/>HTML Reports & Logs")]
    end
    
    IndividualAPI --> ResultModel
    AccumulatedAPI --> ResultModel
    MainDash --> AccumulatedAPI
    IndividualDash --> IndividualAPI
    
    HTMLReport --> LogFiles
    HTMLPath --> LogFiles
    HTMLResource --> LogFiles
    
    ZipDownload --> FirmwareModel
    SBOMExport --> SBOMModel
    
    ReportDash --> FirmwareModel
```

*Sources: [embark/reporter/views.py:42-479](), [embark/dashboard/views.py:38-484]()*

## Dashboard Components

### Main Dashboard

The main dashboard aggregates statistics across all completed analyses, providing high-level insights into firmware security trends. It displays accumulated metrics including vulnerability counts, architecture distributions, and system binary analysis results.

```mermaid
graph LR
    subgraph "Main Dashboard Flow"
        MainView["main_dashboard()<br/>dashboard/views.py:41"]
        Template["mainDashboard.html<br/>Template Rendering"]
        AccumulatedAPI["get_accumulated_reports()<br/>reporter/views.py:219"]
        ResultQuery[("Result.objects.all()<br/>Database Query")]
    end
    
    subgraph "Data Processing"
        CharFields["os_verified, architecture_verified<br/>Categorization"]
        NumFields["CVE counts, Binary counts<br/>Aggregation"]
        JSONFields["strcpy_bin, system_bin<br/>JSON Parsing"]
        TopBins["Top 10 strcpy_bins<br/>Top 10 system_bins"]
    end
    
    MainView --> Template
    Template --> AccumulatedAPI
    AccumulatedAPI --> ResultQuery
    ResultQuery --> CharFields
    ResultQuery --> NumFields
    ResultQuery --> JSONFields
    
    CharFields --> TopBins
    NumFields --> TopBins
    JSONFields --> TopBins
```

*Sources: [embark/dashboard/views.py:41-45](), [embark/reporter/views.py:219-307]()*

### Report Dashboard

The report dashboard presents a searchable table of all firmware analyses, showing analysis metadata, status, and available actions. It includes filtering capabilities and bulk operations for analysis management.

| Column | Data Source | Purpose |
|--------|-------------|---------|
| ID | `FirmwareAnalysis.id` | Unique identifier |
| Name | `FirmwareAnalysis.firmware_name` | User-defined name |
| Notes | `FirmwareAnalysis.notes` | User annotations |
| Device | `FirmwareAnalysis.device.all()` | Associated devices |
| Version | `FirmwareAnalysis.version` | Firmware version |
| Start/End Date | `FirmwareAnalysis.start_date/end_date` | Execution timeline |
| Labels | `FirmwareAnalysis.label.all()` | User-defined tags |
| Actions | Dynamic | Context-sensitive operations |

*Sources: [embark/templates/dashboard/reportDashboard.html:17-29](), [embark/dashboard/views.py:120-132]()*

### Individual Report Dashboard

Individual report dashboards provide detailed visualization of single analysis results, combining structured data from the database with interactive charts and direct access to EMBA HTML reports.

```mermaid
sequenceDiagram
    participant Browser as "Web Browser"
    participant DashView as "individual_report_dashboard()"
    participant Template as "individualReportDashboard.html"
    participant ReporterAPI as "get_individual_report()"
    participant ResultModel as "Result Model"
    participant ChartJS as "Chart.js Components"
    
    Browser->>DashView: "GET /dashboard/individualReport/{uuid}"
    DashView->>Template: "Render with analysis_id"
    Template->>Browser: "HTML page with JS"
    
    Browser->>ReporterAPI: "AJAX: GET /get_individual_report/{uuid}"
    ReporterAPI->>ResultModel: "Query analysis results"
    ResultModel->>ReporterAPI: "Result data + metadata"
    ReporterAPI->>Browser: "JSON response"
    
    Browser->>ChartJS: "Generate charts from JSON"
    ChartJS->>Browser: "Interactive visualizations"
```

*Sources: [embark/dashboard/views.py:137-147](), [embark/reporter/views.py:173-213]()*

## HTML Report Serving System

EMBArk serves EMBA's generated HTML reports directly from the filesystem, providing secure access to analysis artifacts while maintaining proper access controls.

### Report File Structure

```mermaid
graph TB
    subgraph "EMBA Log Directory Structure"
        LogRoot["EMBA_LOG_ROOT/{analysis_id}/"]
        EmbaLogs["emba_logs/"]
        HTMLReport["html-report/"]
        
        IndexHTML["index.html<br/>Main Report"]
        SubReports["module-reports/*.html<br/>Individual Modules"]
        StyleDir["style/<br/>CSS, Images, SVG"]
        DataFiles["data/*.tar.gz<br/>Raw Analysis Data"]
    end
    
    subgraph "Serving Functions"
        HTMLReportView["html_report()<br/>Serves index.html"]
        HTMLPathView["html_report_path()<br/>Serves subdirectory files"]
        HTMLResourceView["html_report_resource()<br/>Serves style assets"]
    end
    
    LogRoot --> EmbaLogs
    EmbaLogs --> HTMLReport
    HTMLReport --> IndexHTML
    HTMLReport --> SubReports
    HTMLReport --> StyleDir
    HTMLReport --> DataFiles
    
    IndexHTML --> HTMLReportView
    SubReports --> HTMLPathView
    DataFiles --> HTMLPathView
    StyleDir --> HTMLResourceView
```

*Sources: [embark/reporter/views.py:53-167](), [embark/reporter/views.py:61](), [embark/reporter/views.py:86](), [embark/reporter/views.py:156]()*

### Path Security and Validation

The HTML report serving system implements multiple security layers to prevent path traversal attacks and ensure users can only access authorized analysis results.

```python
# File path validation patterns from reporter/views.py
html_file_pattern = r'^[\w,\s-]+\.html$'           # HTML files only
file_pattern = r'^[\w\.-]+\.(tar.gz|html)$'       # HTML and archives
img_file_pattern = r'^[\w,\s-]+\.+(css|svg|png)$' # Style resources

# Path traversal protection
parent_path = os.path.abspath(f'{settings.EMBA_LOG_ROOT}/{analysis_id}/emba_logs/html-report/')
if os.path.commonpath([parent_path, resource_path]) == parent_path:
    # Safe to serve file
```

*Sources: [embark/reporter/views.py:60-88](), [embark/reporter/views.py:142]()*

## Data Export and Download System

### Analysis Archive Generation

The system provides on-demand ZIP archive generation for analysis results, enabling users to download complete analysis packages for offline review or archival purposes.

```mermaid
stateDiagram-v2
    [*] --> AnalysisComplete: "Analysis finishes"
    AnalysisComplete --> ZipRequested: "User requests download"
    ZipRequested --> ZipInProgress: "BoundedExecutor.submit_zip()"
    ZipInProgress --> ZipComplete: "Archive created"
    ZipComplete --> DownloadReady: "FirmwareAnalysis.zip_file set"
    DownloadReady --> [*]: "User downloads"
    
    ZipRequested --> AlreadyZipped: "zip_file exists"
    AlreadyZipped --> DownloadReady: "Direct download"
```

*Sources: [embark/reporter/views.py:345-362](), [embark/reporter/views.py:313-339]()*

### SBOM Export Functionality

Software Bill of Materials (SBOM) export provides structured component inventory data in JSON format, supporting compliance and security tracking workflows.

| Export Function | Access Level | Response Format |
|-----------------|--------------|-----------------|
| `get_sbom_analysis()` | Web UI | JSON with Content-Disposition |
| `api_sbom_analysis()` | API Key | Raw JSON response |
| `get_sbom()` | Web UI | Direct SBOM by ID |

*Sources: [embark/dashboard/views.py:436-484]()*

## API Endpoints and Data Formats

### Individual Analysis Data

The `get_individual_report()` endpoint returns comprehensive analysis metadata and results in a structured JSON format:

```json
{
    "firmware_name": "example.bin",
    "id": "uuid-string",
    "device_list": ["Device Name (Vendor)"],
    "start_date": "2024-01-01T10:00:00Z",
    "end_date": "2024-01-01T12:00:00Z",
    "duration": "2:00:00",
    "notes": "User notes",
    "version": "1.0.0",
    "strcpy_bin": {"binary_name": count},
    "architecture_verified": "arm-linux",
    "cve_critical": [count],
    "cve_high": [count],
    // Additional analysis metrics...
}
```

*Sources: [embark/reporter/views.py:173-213]()*

### Accumulated Statistics

The accumulated reports endpoint aggregates data across all analyses, providing dashboard-ready statistics:

```json
{
    "total_firmwares": 150,
    "os_verified": {"Linux": 120, "VxWorks": 30},
    "architecture_verified": {"arm": 80, "mips": 70},
    "cve_critical": {"sum": 1500, "count": 150, "mean": 10.0},
    "top_strcpy_bins": {"strcpy": 450, "sprintf": 320},
    "top_system_bins": {"busybox": 120, "dropbear": 85}
}
```

*Sources: [embark/reporter/views.py:219-307]()*

## Access Control and Permissions

### Permission Requirements

The reporting system implements role-based access control through Django's permission framework:

| View Function | Required Permission | Additional Checks |
|---------------|-------------------|------------------|
| `reports()` | `users.reporter_permission` | Login required |
| `html_report()` | `users.reporter_permission` | User authorization |
| `get_individual_report()` | `users.reporter_permission` | Analysis ownership |
| Dashboard views | `users.dashboard_permission_minimal/advanced` | User/team membership |

*Sources: [embark/reporter/views.py:42](), [embark/dashboard/views.py:38](), [embark/embark/helper.py:152-170]()*

### User Authorization Logic

The `user_is_auth()` function implements hierarchical access control:

```python
def user_is_auth(req_user, own_user):
    if req_user.is_superuser:        # Full access
        return True
    elif req_user.is_staff:          # Staff access
        return True  
    elif req_user == own_user:       # Owner access
        return True
    elif req_user.team == own_user.team:  # Team access
        return True
    elif req_user.groups.filter(name='Administration_Group').exists():
        return True                   # Admin group access
    return False
```

*Sources: [embark/embark/helper.py:152-170]()*

---

# Page: Data Import and Export

# Data Import and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [embark/dashboard/models.py](embark/dashboard/models.py)
- [embark/lib/choice_enum.py](embark/lib/choice_enum.py)
- [embark/porter/admin.py](embark/porter/admin.py)
- [embark/porter/apps.py](embark/porter/apps.py)
- [embark/porter/exporter.py](embark/porter/exporter.py)
- [embark/porter/forms.py](embark/porter/forms.py)
- [embark/porter/importer.py](embark/porter/importer.py)
- [embark/porter/models.py](embark/porter/models.py)
- [embark/porter/urls.py](embark/porter/urls.py)
- [embark/porter/views.py](embark/porter/views.py)
- [embark/reporter/apps.py](embark/reporter/apps.py)
- [embark/templates/porter/export.html](embark/templates/porter/export.html)
- [embark/templates/porter/import.html](embark/templates/porter/import.html)
- [embark/templates/tracker/device.html](embark/templates/tracker/device.html)
- [embark/templates/tracker/results.html](embark/templates/tracker/results.html)
- [embark/templates/tracker/sbom.html](embark/templates/tracker/sbom.html)
- [embark/tracker/forms.py](embark/tracker/forms.py)
- [embark/tracker/tables.py](embark/tracker/tables.py)
- [embark/tracker/urls.py](embark/tracker/urls.py)
- [embark/tracker/views.py](embark/tracker/views.py)

</details>



## Purpose and Scope

The Data Import and Export system, implemented through the Porter module, provides functionality to import EMBA firmware analysis results from zipped log directories and export analysis data in JSON format. This system bridges the gap between EMBA's file-based output format and EMBArk's database-driven analysis storage.

For information about the underlying analysis execution that generates the data being imported, see [Analysis Execution Engine](#3.2). For information about how imported data is displayed in reports, see [Report Generation and Dashboards](#3.5).

## Import System Architecture

The import system processes EMBA analysis results through a multi-stage pipeline that handles file upload, extraction, and database population.

### Data Import Flow

```mermaid
graph TB
    subgraph "Web Interface"
        UI["import_menu view"]
        Upload["File Upload Form"]
        ImportForm["FirmwareAnalysisImportForm"]
    end
    
    subgraph "File Management"
        LogZip["LogZipFile model"]
        Storage["Media Storage"]
        BoundedExec["BoundedExecutor.submit_unzip"]
    end
    
    subgraph "Data Processing"
        ResultReadIn["result_read_in function"]
        F50CSV["f50_csv parser"]
        F20CSV["f20_csv parser"]
        SBOMJson["sbom_json parser"]
    end
    
    subgraph "Database Models"
        Result["Result model"]
        Vuln["Vulnerability model"]
        SBOM["SoftwareBillOfMaterial model"]
        SoftInfo["SoftwareInfo model"]
    end
    
    UI --> Upload
    Upload --> LogZip
    LogZip --> Storage
    ImportForm --> BoundedExec
    BoundedExec --> ResultReadIn
    ResultReadIn --> F50CSV
    ResultReadIn --> F20CSV
    ResultReadIn --> SBOMJson
    F50CSV --> Result
    F20CSV --> Vuln
    SBOMJson --> SBOM
    SBOMJson --> SoftInfo
```

Sources: [embark/porter/views.py:51-102](), [embark/porter/importer.py:24-62](), [embark/porter/models.py:20-44]()

### LogZipFile Management

The `LogZipFile` model manages uploaded zip files containing EMBA analysis results. Each zip file is associated with a user and stored in the media directory with automatic cleanup on deletion.

| Field | Type | Purpose |
|-------|------|---------|
| `id` | UUIDField | Primary key |
| `upload_date` | DateTimeField | Upload timestamp |
| `user` | ForeignKey | Owning user |
| `file` | FileField | Zip file storage |

Key methods include `get_abs_path()` for file system access and automatic file deletion via Django signals.

Sources: [embark/porter/models.py:20-56]()

### EMBA Log Processing

The import system processes three main file types from EMBA analysis logs:

#### F50 CSV Processing

```mermaid
graph LR
    subgraph "EMBA Output"
        F50CSV["f50_base_aggregator.csv"]
    end
    
    subgraph "Processing"
        ReadCSV["read_csv function"]
        ParseData["Data parsing & cleaning"]
        F50Func["f50_csv function"]
    end
    
    subgraph "Database"
        ResultModel["Result model fields"]
        EmbaCommand["emba_command"]
        Architecture["architecture_verified"]
        CVEData["cve_critical/high/medium/low"]
        BinaryData["strcpy_bin, system_bin"]
    end
    
    F50CSV --> ReadCSV
    ReadCSV --> ParseData
    ParseData --> F50Func
    F50Func --> ResultModel
    ResultModel --> EmbaCommand
    ResultModel --> Architecture
    ResultModel --> CVEData
    ResultModel --> BinaryData
```

The `f50_csv()` function processes aggregated analysis results including:
- Architecture and OS information
- File and directory counts
- Binary protection mechanisms (canary, RELRO, NX, PIE)
- Vulnerability counts by severity
- Certificate and script analysis results

Sources: [embark/porter/importer.py:99-157](), [embark/dashboard/models.py:52-110]()

#### SBOM JSON Processing

Software Bill of Materials (SBOM) data is processed from CycloneDX JSON format:

```mermaid
graph TB
    subgraph "EMBA SBOM Output"
        SBOMFile["EMBA_cyclonedx_sbom.json"]
        Components["components array"]
        Metadata["serialNumber, metadata"]
    end
    
    subgraph "Processing Functions"
        ReadCyclone["read_cyclone_dx_json"]
        SBOMFunc["sbom_json function"]
        CreateSBOM["SoftwareBillOfMaterial.objects.create"]
        CreateSoftware["SoftwareInfo.objects.create"]
    end
    
    subgraph "Database Models"
        SBOMModel["SoftwareBillOfMaterial"]
        SoftwareModel["SoftwareInfo"]
        ManyToMany["component relationship"]
    end
    
    SBOMFile --> ReadCyclone
    Components --> SBOMFunc
    Metadata --> CreateSBOM
    SBOMFunc --> CreateSoftware
    CreateSBOM --> SBOMModel
    CreateSoftware --> SoftwareModel
    SBOMModel --> ManyToMany
    SoftwareModel --> ManyToMany
```

Each SBOM component includes fields like `name`, `version`, `license`, `cpe`, `purl`, and `hashes` for comprehensive software inventory tracking.

Sources: [embark/porter/importer.py:218-271](), [embark/dashboard/models.py:23-49]()

## Import Web Interface

### Form-Based Import Process

The import interface provides multiple forms for different aspects of the import process:

| Form | Purpose | Key Fields |
|------|---------|------------|
| `FirmwareAnalysisImportForm` | Main import configuration | `zip_log_file`, `firmware`, `device`, `version`, `notes` |
| `DeleteZipForm` | Zip file cleanup | `zip_file` |
| `RetryImportForm` | Re-import failed analyses | `analysis` |

### Import Workflow Views

```mermaid
graph TD
    subgraph "Import Views"
        Menu["import_menu (GET)"]
        Save["import_save (POST)"]
        Read["import_read (POST)"]
        Delete["import_delete (POST)"]
        Retry["retry_import (POST)"]
    end
    
    subgraph "Processing Steps"
        ValidateForm["Form validation"]
        AuthCheck["User authorization check"]
        CreateAnalysis["Create FirmwareAnalysis"]
        SubmitUnzip["BoundedExecutor.submit_unzip"]
        ProcessResults["result_read_in execution"]
    end
    
    Menu --> Save
    Save --> ValidateForm
    Read --> AuthCheck
    AuthCheck --> CreateAnalysis
    CreateAnalysis --> SubmitUnzip
    SubmitUnzip --> ProcessResults
    Retry --> ProcessResults
    Delete --> AuthCheck
```

The `import_read` view creates a new `FirmwareAnalysis` object, sets up the log directory structure, and submits the unzip task to the `BoundedExecutor` for background processing.

Sources: [embark/porter/views.py:35-249](), [embark/porter/forms.py:15-34]()

## Export System

### Analysis Export Functionality

The export system provides JSON-based data export through the `export_analysis` view and `result_json` function, though the current implementation appears to be a placeholder.

```mermaid
graph LR
    subgraph "Export Interface"
        ExportMenu["export_menu view"]
        ExportForm["FirmwareAnalysisExportForm"]
        ExportView["export_analysis view"]
    end
    
    subgraph "Data Processing"
        ResultJSON["result_json function"]
        JSONResponse["JsonResponse output"]
    end
    
    subgraph "Additional Export"
        MakeZip["make_zip view"]
        SubmitZip["BoundedExecutor.submit_zip"]
    end
    
    ExportMenu --> ExportForm
    ExportForm --> ExportView
    ExportView --> ResultJSON
    ResultJSON --> JSONResponse
    MakeZip --> SubmitZip
```

The `make_zip` view provides functionality to create zip archives of analysis results for backup or transfer purposes.

Sources: [embark/porter/views.py:157-212](), [embark/porter/exporter.py:11-16]()

## Data Model Integration

### Database Relationships

The Porter system populates several interconnected database models:

```mermaid
graph TB
    subgraph "Core Models"
        FA["FirmwareAnalysis"]
        Result["Result (OneToOne)"]
    end
    
    subgraph "Vulnerability Data"
        Vuln["Vulnerability (ManyToMany)"]
        CVEInfo["cve field + info JSONField"]
    end
    
    subgraph "SBOM Data"
        SBOM["SoftwareBillOfMaterial (OneToOne)"]
        SoftInfo["SoftwareInfo (ManyToMany)"]
        Component["component relationship"]
    end
    
    subgraph "Import Tracking"
        LogZip["LogZipFile"]
        ZipRef["zip_file ForeignKey"]
    end
    
    FA --> Result
    Result --> Vuln
    Result --> SBOM
    SBOM --> Component
    Component --> SoftInfo
    FA --> ZipRef
    ZipRef --> LogZip
```

### Key Model Fields

The `Result` model stores the primary analysis data with fields organized by EMBA module:
- **Base identification**: `os_verified`, `architecture_verified`, `files`, `directories`
- **Security metrics**: `cve_critical`, `cve_high`, `cve_medium`, `cve_low`, `exploits`
- **Binary protections**: `canary`, `relro`, `no_exec`, `pie`, `stripped` (with percentage fields)
- **Additional findings**: `certificates`, `shell_scripts`, `interesting_files`

Sources: [embark/dashboard/models.py:52-110](), [embark/uploader/models.py:1-200]()

## URL Routing and Templates

The Porter system exposes its functionality through dedicated URL patterns:

| URL Pattern | View Function | Purpose |
|-------------|---------------|---------|
| `/import/` | `import_menu` | Main import interface |
| `/import/save/` | `import_save` | Zip file upload |
| `/import/read/` | `import_read` | Process import form |
| `/export/` | `export_menu` | Main export interface |
| `/export/download/` | `export_analysis` | Download analysis JSON |
| `/export/zip/<uuid>/` | `make_zip` | Create analysis zip |

Template integration includes specialized forms for import configuration and device association, with support for Bootstrap styling and validation messaging.

Sources: [embark/porter/urls.py:10-22](), [embark/templates/porter/import.html:1-30](), [embark/templates/porter/export.html:1-13]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [embark/static/content/css/globalStyle.css](embark/static/content/css/globalStyle.css)
- [embark/static/content/css/individualReportDashboard.css](embark/static/content/css/individualReportDashboard.css)
- [embark/static/content/css/login.css](embark/static/content/css/login.css)
- [embark/static/content/css/mainDashboard.css](embark/static/content/css/mainDashboard.css)
- [embark/static/content/css/navigation.css](embark/static/content/css/navigation.css)
- [embark/static/scripts/accumulatedReports.js](embark/static/scripts/accumulatedReports.js)
- [embark/static/scripts/individualReportDashboard.js](embark/static/scripts/individualReportDashboard.js)
- [embark/templates/base.html](embark/templates/base.html)
- [embark/templates/dashboard/individualReportDashboard.html](embark/templates/dashboard/individualReportDashboard.html)
- [embark/templates/navigation.html](embark/templates/navigation.html)

</details>



The EMBArk User Interface provides a web-based frontend for firmware security analysis through Django templates, JavaScript components, and CSS styling. This document covers the frontend architecture including navigation, dashboard visualizations, template structure, and styling systems. For backend API endpoints that serve UI data, see [Core Systems](#3). For user authentication and permissions that control UI access, see [User Management and Security](#5).

## Navigation System

EMBArk uses a collapsible sidebar navigation system implemented in Django templates with responsive CSS styling. The navigation provides access to all major application areas including dashboards, file upload, worker management, and user settings.

### Navigation Structure

```mermaid
graph TB
    subgraph "Navigation Template"
        nav_html["`embark/templates/navigation.html`"]
        nav_css["`embark/static/content/css/navigation.css`"]
        nav_js["`embark/static/scripts/main.js`"]
    end
    
    subgraph "Navigation Items"
        dashboard["`Dashboard Link`<br/>embark-MainDashboard"]
        tracker["`Tracker Link`<br/>embark-tracker"] 
        uploader["`Uploader Dropdown`<br/>embark-uploader-home<br/>embark-uploader-manage-file"]
        porter["`Im-/Exporter Dropdown`<br/>embark-import-menu<br/>embark-export-menu"]
        progress["`Progress Link`<br/>embark-dashboard-service"]
        reports["`Reports Link`<br/>embark-ReportDashboard"]
        updater["`Updater Link`<br/>embark-updater-home"]
        workers["`Workers Link`<br/>embark-worker-main"]
        settings["`Settings Link`<br/>embark-settings-main"]
        account["`My Account Dropdown`<br/>embark-user-main<br/>embark-password-change<br/>embark-acc-delete"]
    end
    
    subgraph "Navigation Behavior"
        toggle["`navToggle() function`"]
        active_state["`#navigation.active CSS class`"]
        responsive["`Responsive width: 80px -> 300px`"]
    end
    
    nav_html --> dashboard
    nav_html --> tracker
    nav_html --> uploader
    nav_html --> porter
    nav_html --> progress
    nav_html --> reports
    nav_html --> updater
    nav_html --> workers
    nav_html --> settings
    nav_html --> account
    
    nav_js --> toggle
    toggle --> active_state
    active_state --> responsive
```

The navigation template defines a fixed sidebar at [embark/templates/navigation.html:2-242]() with collapsible behavior controlled by the `navToggle()` JavaScript function. The sidebar contains:

- **Primary Navigation Items**: Dashboard, Tracker, Progress, Reports, Updater, Settings
- **Dropdown Menus**: Uploader (Upload/Manage), Im-/Exporter (Import/Export), My Account (User Menu/Change Password/Delete Account)  
- **Conditional Items**: Workers section only displays when `show_worker_app` context variable is true
- **User Information**: Current username display and logout functionality

**Sources**: [embark/templates/navigation.html:1-242](), [embark/static/content/css/navigation.css:1-211](), [embark/static/scripts/main.js:1-50]()

### Navigation CSS Architecture

```mermaid
graph TB
    subgraph "CSS Classes and IDs"
        nav_container["`#navigation`<br/>Fixed sidebar container"]
        nav_active["`#navigation.active`<br/>Expanded state (300px width)"]
        logo_content["`#navigation .logo-content`<br/>EMBArk logo area"]
        menu_btn["`#menuBtn`<br/>Toggle button"]
        nav_container_id["`#nav-container`<br/>Scrollable navigation area"]
        nav_item["`#navigation .nav-item`<br/>Individual navigation items"]
        nav_bottom["`#nav-bottom`<br/>User info and logout"]
        main_content["`#navigation.active~.main`<br/>Content area adjustment"]
    end
    
    subgraph "Responsive Behavior"
        collapsed["`Default: 80px width`<br/>Icons only"]
        expanded["`Active: 300px width`<br/>Icons + text labels"]
        content_shift["`Content shifts left: 300px`<br/>Maintains layout"]
    end
    
    nav_container --> collapsed
    nav_active --> expanded
    nav_active --> content_shift
    
    menu_btn --> nav_active
    nav_item --> nav_active
```

The CSS implements a two-state navigation system where the sidebar defaults to 80px width showing only icons, and expands to 300px when activated via [embark/static/content/css/navigation.css:14-16](). Key styling features include:

- **Fixed Positioning**: `position: fixed` with `z-index: 1000` for always-visible navigation
- **Background Styling**: Dark theme with `#29043f` background and `#ffcc00` hover accents
- **Responsive Layout**: Main content area automatically adjusts width and position when navigation expands
- **Icon Integration**: SVG icons with consistent sizing and hover effects

**Sources**: [embark/static/content/css/navigation.css:1-211]()

## Dashboard Components

The dashboard system uses Chart.js for data visualization with separate JavaScript modules handling individual firmware reports and accumulated analytics across all analyses.

### Dashboard Chart Architecture

```mermaid
graph TB
    subgraph "JavaScript Modules"
        individual_js["`individualReportDashboard.js`<br/>Individual firmware charts"]
        accumulated_js["`accumulatedReports.js`<br/>Accumulated analytics charts"]
        main_js["`main.js`<br/>Common utilities"]
    end
    
    subgraph "Chart.js Chart Types"
        pie_charts["`Pie Charts`<br/>CVE distribution, Binary protections"]
        doughnut_charts["`Doughnut Charts`<br/>CVE severity breakdown"]
        bar_charts["`Bar Charts`<br/>Architecture/OS distribution"]
        canvas_elements["`Canvas Elements`<br/>HTML5 rendering contexts"]
    end
    
    subgraph "Data Sources"
        individual_api["`get_individual_report()`<br/>/get_individual_report/ID"]
        accumulated_api["`get_accumulated_reports()`<br/>/get_accumulated_reports/"]
        ajax_calls["`$.getJSON() calls`<br/>jQuery AJAX requests"]
    end
    
    subgraph "Chart Configurations"
        make_chart["`make_chart() function`<br/>Generic pie chart factory"]
        makeCharts["`makeCharts() function`<br/>Accumulated charts builder"]
        getRandomColors["`getRandomColors() function`<br/>Dynamic color generation"]
    end
    
    individual_js --> individual_api
    accumulated_js --> accumulated_api
    individual_api --> ajax_calls
    accumulated_api --> ajax_calls
    
    individual_js --> make_chart
    accumulated_js --> makeCharts
    accumulated_js --> getRandomColors
    
    make_chart --> pie_charts
    makeCharts --> bar_charts
    makeCharts --> pie_charts
    individual_js --> doughnut_charts
    
    pie_charts --> canvas_elements
    doughnut_charts --> canvas_elements
    bar_charts --> canvas_elements
```

**Sources**: [embark/static/scripts/individualReportDashboard.js:1-220](), [embark/static/scripts/accumulatedReports.js:1-638]()

### Individual Report Dashboard

The individual firmware dashboard displays detailed analysis results for a single firmware sample through multiple Chart.js visualizations:

**Chart Components**:
- **CVE Doughnut Chart** (`accumulatedCveDoughnut`): Displays CVE severity distribution (Critical/High/Medium/Low) at [embark/static/scripts/individualReportDashboard.js:102-160]()
- **Binary Protection Pie Charts**: Five pie charts showing security feature adoption:
  - NX (No Execute) protection via `make_chart(nxpie, ...)` at [embark/static/scripts/individualReportDashboard.js:164-165]()  
  - PIE (Position Independent Executable) via `make_chart(piepie, ...)` at [embark/static/scripts/individualReportDashboard.js:166-167]()
  - RELRO (Read-Only Relocations) via `make_chart(relropie, ...)` at [embark/static/scripts/individualReportDashboard.js:162-163]()
  - Stack Canaries via `make_chart(canarypie, ...)` at [embark/static/scripts/individualReportDashboard.js:168-169]()
  - Debug Symbol Stripping via `make_chart(strippedpie, ...)` at [embark/static/scripts/individualReportDashboard.js:170-171]()

**Data Processing**:
The `get_individual_report()` function at [embark/static/scripts/individualReportDashboard.js:20-28]() retrieves firmware analysis data and populates a detailed information table showing firmware metadata, scan results, and security metrics at [embark/static/scripts/individualReportDashboard.js:173-219]().

**Sources**: [embark/static/scripts/individualReportDashboard.js:1-220](), [embark/templates/dashboard/individualReportDashboard.html:1-72]()

### Accumulated Reports Dashboard  

The accumulated dashboard aggregates security metrics across all analyzed firmware samples:

**Statistical Summary Cards**:
Text elements display aggregate totals at [embark/static/scripts/accumulatedReports.js:16-21]():
- `firmwareAnalysed`: Total firmware count
- `totalFiles`: Aggregate file count  
- `totalDirectories`: Aggregate directory count
- `totalBinaries`: Aggregate binary count
- `totalCve`: Combined CVE count
- `totalIssues`: Total exploit count

**Visualization Charts**:
- **CVE Pie Chart** (`accumulatedCvePie`): Severity distribution across all firmware at [embark/static/scripts/accumulatedReports.js:77-135]()
- **Architecture Bar Chart** (`accumulatedArchitecture`): Processor architecture distribution at [embark/static/scripts/accumulatedReports.js:399-448]()  
- **Operating System Bar Chart** (`accumulatedOs`): OS distribution at [embark/static/scripts/accumulatedReports.js:452-501]()
- **Binary Analysis Charts**: Aggregate security feature statistics using the same pie chart structure as individual reports at [embark/static/scripts/accumulatedReports.js:137-395]()

**Dynamic Color Generation**:
The `getRandomColors(num)` function at [embark/static/scripts/accumulatedReports.js:37-53]() generates RGB color arrays for charts with variable data series.

**Sources**: [embark/static/scripts/accumulatedReports.js:1-638]()

## Template Structure  

EMBArk uses Django's template inheritance system with a base template providing common structure and specialized templates for specific functionality.

### Template Hierarchy

```mermaid
graph TB
    subgraph "Base Template System"
        base_html["`base.html`<br/>Root template with common structure"]
        navigation_html["`navigation.html`<br/>Sidebar navigation component"]
        bootstrap_css["`Bootstrap CSS Framework`<br/>External styling library"]
        custom_css["`Custom CSS Files`<br/>EMBArk-specific styling"]
    end
    
    subgraph "JavaScript Dependencies"
        jquery["`jQuery Library`<br/>DOM manipulation and AJAX"]
        bootstrap_js["`Bootstrap JavaScript`<br/>UI component behavior"]
        charts_js["`Chart.js Library`<br/>Data visualization"]
        datatables["`DataTables Plugin`<br/>Table enhancements"]
        confirm_js["`jQuery Confirm`<br/>Modal dialogs"]
    end
    
    subgraph "Template Blocks"
        title_block["`{% block title %}`<br/>Page-specific titles"]
        style_block["`{% block style %}`<br/>Additional CSS includes"]  
        navigation_block["`{% block navigation %}`<br/>Navigation component"]
        content_block["`{% block maincontent %}`<br/>Primary page content"]
        js_block["`{% block inlinejs %}`<br/>Page-specific JavaScript"]
    end
    
    subgraph "Child Templates"
        individual_dashboard["`individualReportDashboard.html`<br/>Extends base.html"]
        other_templates["`Other Dashboard Templates`<br/>Login, settings, etc."]
    end
    
    base_html --> title_block
    base_html --> style_block  
    base_html --> navigation_block
    base_html --> content_block
    base_html --> js_block
    
    navigation_html --> navigation_block
    
    individual_dashboard --> base_html
    other_templates --> base_html
    
    base_html --> jquery
    base_html --> bootstrap_js
    base_html --> charts_js
    base_html --> datatables
    base_html --> confirm_js
    
    base_html --> bootstrap_css
    base_html --> custom_css
```

**Sources**: [embark/templates/base.html:1-88](), [embark/templates/navigation.html:1-242](), [embark/templates/dashboard/individualReportDashboard.html:1-72]()

### Base Template Structure

The base template at [embark/templates/base.html:1-88]() establishes the common HTML structure and includes all necessary dependencies:

**HTML Document Structure**:
- Standard HTML5 doctype and meta tags for responsive design at [embark/templates/base.html:4-11]()
- EMBArk favicon and branding metadata at [embark/templates/base.html:13-15]()
- Footer with project links and version information at [embark/templates/base.html:64-83]()

**CSS Dependencies** (loaded in order):
1. Bootstrap CSS framework at [embark/templates/base.html:23]()
2. jQuery Confirm modal styling at [embark/templates/base.html:27]()  
3. DataTables CSS at [embark/templates/base.html:30]()
4. Global EMBArk styles at [embark/templates/base.html:33]()
5. Page-specific styles via `{% block style %}` at [embark/templates/base.html:34]()

**JavaScript Dependencies** (loaded in order):
1. jQuery library at [embark/templates/base.html:37]()
2. jQuery Confirm plugin at [embark/templates/base.html:40]()
3. DataTables plugin at [embark/templates/base.html:43]()  
4. Chart.js visualization library at [embark/templates/base.html:46]()
5. EMBArk utilities (`main.js`, `alertBox.js`) at [embark/templates/base.html:49-50]()
6. Page-specific scripts via `{% block inlinejs %}` at [embark/templates/base.html:85]()

**Sources**: [embark/templates/base.html:1-88]()

### Individual Dashboard Template

The individual report dashboard template demonstrates the template inheritance pattern:

**Template Extension**:
Extends `base.html` at [embark/templates/dashboard/individualReportDashboard.html:1]() and overrides specific blocks:
- `title`: "EMBArk individual dashboard" at [embark/templates/dashboard/individualReportDashboard.html:5]()
- `style`: Links individual dashboard CSS at [embark/templates/dashboard/individualReportDashboard.html:4]()
- `navigation`: Includes navigation component at [embark/templates/dashboard/individualReportDashboard.html:6]()
- `maincontent`: Dashboard-specific content at [embark/templates/dashboard/individualReportDashboard.html:7-67]()
- `inlinejs`: Loads dashboard JavaScript at [embark/templates/dashboard/individualReportDashboard.html:70]()

**Layout Structure**:
Uses Bootstrap grid system with two-column layout at [embark/templates/dashboard/individualReportDashboard.html:9-64]():
- **Left Column**: Chart visualizations in card components
- **Right Column**: Action buttons, association form, and detailed data table

**Sources**: [embark/templates/dashboard/individualReportDashboard.html:1-72]()

## Styling Framework

EMBArk implements a custom styling system built on Bootstrap with specialized CSS for navigation, dashboards, and component theming.

### CSS Architecture

```mermaid
graph TB
    subgraph "CSS File Structure"
        global_css["`globalStyle.css`<br/>Base styles and theme"]
        navigation_css["`navigation.css`<br/>Sidebar navigation styles"]
        login_css["`login.css`<br/>Authentication pages"]
        main_dashboard_css["`mainDashboard.css`<br/>Dashboard-specific styles"]  
        individual_dashboard_css["`individualReportDashboard.css`<br/>Individual report styles"]
    end
    
    subgraph "Bootstrap Integration"
        bootstrap_base["`Bootstrap 5.x Framework`<br/>Component library"]
        bootstrap_override["`Custom Bootstrap Overrides`<br/>EMBArk theme application"]
        grid_system["`Bootstrap Grid System`<br/>Responsive layout"]
        components["`Bootstrap Components`<br/>Cards, buttons, forms"]
    end
    
    subgraph "Theme System"
        color_palette["`Color Palette`<br/>#29043f (primary dark)<br/>#493791 (accent purple)<br/>#ffcc00 (highlight gold)"]
        dark_theme["`Dark Background Theme`<br/>#1a1a1a base with texture"]
        typography["`Typography System`<br/>Helvetica font stack"]
        spacing["`Spacing System`<br/>Grid gaps and padding"]
    end
    
    subgraph "Component Styling"
        button_styles["`Button Variants`<br/>Submit, general, delete types"]
        card_styles["`Card Components`<br/>Dashboard cards and containers"]
        form_styles["`Form Elements`<br/>Inputs, selects, validation"]
        chart_containers["`Chart Containers`<br/>Canvas sizing and responsiveness"]
    end
    
    global_css --> color_palette
    global_css --> dark_theme  
    global_css --> typography
    global_css --> button_styles
    global_css --> form_styles
    
    navigation_css --> color_palette
    main_dashboard_css --> card_styles
    main_dashboard_css --> chart_containers
    individual_dashboard_css --> card_styles
    
    bootstrap_base --> grid_system
    bootstrap_base --> components
    bootstrap_override --> bootstrap_base
```

**Sources**: [embark/static/content/css/globalStyle.css:1-164](), [embark/static/content/css/navigation.css:1-211](), [embark/static/content/css/mainDashboard.css:1-99]()

### Global Styling System

The global stylesheet establishes EMBArk's dark theme and component styling:

**Base Theme** at [embark/static/content/css/globalStyle.css:9-15]():
- Dark background (`#1a1a1a`) with textured background image
- White text color for main content areas
- Helvetica font stack with medium weight (500)

**Button System** at [embark/static/content/css/globalStyle.css:49-104]():
- **Submit Buttons**: Purple theme (`#493791`) with hover state (`#2d2357`)
- **General Buttons**: Gray theme (`#7b919d`) with hover state (`#525d63`)  
- **Delete/Reset Buttons**: Red theme (`#e3141b`) with hover state (`#870005`)
- Consistent sizing (40px height) and no border radius for flat design

**Form Components** at [embark/static/content/css/globalStyle.css:118-127]():
- `.form-select`: Custom select styling with no borders
- Focus states remove default browser outlines
- Integration with Bootstrap form validation

**Layout Utilities** at [embark/static/content/css/globalStyle.css:134-164]():
- `.box`: White content containers with rounded corners
- `.buttonRow`: Action button grouping with Bootstrap gutter spacing
- Progress bar styling with theme colors

**Sources**: [embark/static/content/css/globalStyle.css:1-164]()

### Dashboard-Specific Styling

Dashboard CSS files provide specialized layouts for data visualization:

**Main Dashboard Grid** at [embark/static/content/css/mainDashboard.css:1-10]():
- `.cardBox`: 6-column grid system for metric cards at 125px height
- Responsive card sizing with consistent 10px grid gaps

**Chart Container Styling** at [embark/static/content/css/mainDashboard.css:37-99]():
- `.card-wide`: 400px height for wide charts
- `.card-left`/`.card-right`: 600px height for detailed dashboards  
- `.card-pie`: 350px height for pie chart containers
- Canvas responsive sizing with `width: auto !important`

**Individual Report Layout** at [embark/static/content/css/individualReportDashboard.css:1-18]():
- `.dataCardIRRow1`: Single-column grid with auto sizing for chart stacking
- `.IRReportCard`: Maximum 350px height constraint for chart cards

**Sources**: [embark/static/content/css/mainDashboard.css:1-99](), [embark/static/content/css/individualReportDashboard.css:1-18]()

---

# Page: Navigation and Layout

# Navigation and Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [embark/static/content/css/globalStyle.css](embark/static/content/css/globalStyle.css)
- [embark/static/content/css/login.css](embark/static/content/css/login.css)
- [embark/static/content/css/navigation.css](embark/static/content/css/navigation.css)
- [embark/templates/base.html](embark/templates/base.html)
- [embark/templates/navigation.html](embark/templates/navigation.html)

</details>



This document covers EMBArk's user interface navigation system and overall page layout architecture. It describes the collapsible sidebar navigation, main content area positioning, global styling framework, and the template inheritance structure that provides consistent layout across all application pages.

For information about specific dashboard components and interactive elements, see [Dashboard Components](#4.2). For details about the file upload interface implementation, see [File Upload Interface](#4.3).

## Navigation Architecture

EMBArk uses a fixed sidebar navigation system with a collapsible design that adapts between compact (80px) and expanded (300px) widths. The navigation provides access to all major application modules through icon-based menu items with optional text labels and dropdown submenus.

### Navigation Structure

```mermaid
graph TB
    subgraph "Navigation Container"
        Logo["logo-content<br/>EMBArk Logo + Toggle"]
        NavContainer["nav-container<br/>Main Menu Items"]
        NavBottom["nav-bottom<br/>User Actions"]
    end
    
    subgraph "Main Menu Items"
        Dashboard["Dashboard<br/>embark-MainDashboard"]
        Tracker["Tracker<br/>embark-tracker"]
        Uploader["Uploader Dropdown<br/>Upload + Manage"]
        Porter["Im-/Exporter Dropdown<br/>Import + Export"]
        Progress["Progress<br/>embark-dashboard-service"]
        Reports["Reports<br/>embark-ReportDashboard"]
        Updater["Updater<br/>embark-updater-home"]
        Workers["Workers<br/>embark-worker-main"]
        Settings["Settings<br/>embark-settings-main"]
        Account["My Account Dropdown<br/>User Management"]
    end
    
    subgraph "User Actions"
        Logout["Logout<br/>embark-logout"]
        UserImage["User Profile<br/>embark-user-main"]
    end
    
    Logo --> NavContainer
    NavContainer --> NavBottom
    
    NavContainer --> Dashboard
    NavContainer --> Tracker
    NavContainer --> Uploader
    NavContainer --> Porter
    NavContainer --> Progress
    NavContainer --> Reports
    NavContainer --> Updater
    NavContainer --> Workers
    NavContainer --> Settings
    NavContainer --> Account
    
    NavBottom --> Logout
    NavBottom --> UserImage
```

**Sources:** [embark/templates/navigation.html:1-242]()

### Navigation States and Behavior

The navigation system operates in two primary states controlled by the `navToggle()` JavaScript function:

| State | Width | Logo Visibility | Text Labels | Button Display |
|-------|--------|----------------|-------------|----------------|
| Collapsed | 80px | Hidden (`opacity: 0`) | Icons only | Hidden (`display: none`) |
| Expanded | 300px | Visible (`opacity: 1`) | Icons + Text | Visible (`display: inline-block`) |

The toggle mechanism uses CSS classes to control visibility and positioning:

```mermaid
stateDiagram-v2
    [*] --> Collapsed: Initial State
    Collapsed --> Expanded: navToggle() click
    Expanded --> Collapsed: navToggle() click
    
    state Collapsed {
        [*] --> width_80px
        width_80px --> logo_hidden
        logo_hidden --> buttons_hidden
    }
    
    state Expanded {
        [*] --> width_300px
        width_300px --> logo_visible
        logo_visible --> buttons_visible
        buttons_visible --> dropdowns_enabled
    }
```

**Sources:** [embark/static/content/css/navigation.css:14-16](), [embark/static/content/css/navigation.css:33-36](), [embark/static/content/css/navigation.css:121-127]()

## Menu Item Structure

### Standard Menu Items

Each standard navigation item follows a consistent template pattern with SVG icons and Django URL routing:

```mermaid
graph LR
    NavItem["nav-item"] --> Link["<a> element"]
    Link --> Icon["icon span<br/>SVG graphic"]
    Link --> Button["btn button<br/>nav-link text"]
    
    Link --> URL["Django URL<br/>{% url 'route-name' %}"]
```

**Sources:** [embark/templates/navigation.html:23-34](), [embark/templates/navigation.html:36-47]()

### Dropdown Menu Items

Complex menu items include Bootstrap dropdown functionality for submenu access:

```mermaid
graph TB
    NavItem["nav-item"] --> IconLink["Icon <a> element"]
    NavItem --> DropdownGroup["btn-group dropdown"]
    
    DropdownGroup --> DropdownToggle["dropdown-toggle button"]
    DropdownGroup --> DropdownMenu["dropdown-menu"]
    
    DropdownMenu --> MenuItem1["Upload and Start"]
    DropdownMenu --> MenuItem2["Manage Firmware"]
    
    DropdownToggle --> BSToggle["data-bs-toggle='dropdown'"]
    DropdownMenu --> BSLabel["aria-labelledby reference"]
```

**Sources:** [embark/templates/navigation.html:58-71](), [embark/templates/navigation.html:82-95](), [embark/templates/navigation.html:191-206]()

### Conditional Menu Display

The Workers menu item includes conditional visibility based on the `show_worker_app` template variable:

**Sources:** [embark/templates/navigation.html:148-165]()

## Layout System Architecture

### Base Template Structure

The layout system is built on Django's template inheritance with a base template that defines the overall page structure:

```mermaid
graph TB
    subgraph "base.html Structure"
        Head["<head><br/>Meta, CSS, JS includes"]
        Body["<body>"]
    end
    
    subgraph "Body Content"
        Container["container-fluid"]
        Navigation["{% block navigation %}"]
        Sidebar["{% block sidebar %}"]
        Main["main div<br/>{% block maincontent %}"]
        Footer["fixed-bottom footer"]
    end
    
    Head --> Body
    Body --> Container
    Container --> Navigation
    Container --> Sidebar
    Container --> Main
    Container --> Footer
    
    subgraph "CSS Includes"
        Bootstrap["bootstrap.css"]
        DataTables["datatable.css"]
        Confirm["confirm.css"]
        Global["globalStyle.css"]
        BlockStyle["{% block style %}"]
    end
    
    Head --> Bootstrap
    Head --> DataTables
    Head --> Confirm
    Head --> Global
    Head --> BlockStyle
```

**Sources:** [embark/templates/base.html:1-88]()

### Main Content Positioning

The main content area automatically adjusts its position and width based on navigation state:

| Navigation State | Main Left Position | Main Width |
|-----------------|-------------------|------------|
| Collapsed | `left: 80px` | `calc(100% - 80px)` |
| Expanded | `left: 300px` | `calc(100% - 300px)` |

**Sources:** [embark/static/content/css/navigation.css:199-211]()

### Global Styling Framework

The global style system establishes consistent theming and component behavior:

```mermaid
graph TB
    subgraph "Global Style Components"
        Reset["Universal Reset<br/>margin: 0, padding: 0"]
        Typography["Font Family<br/>Helvetica, sans-serif"]
        Background["Background<br/>#1a1a1a + bg.png pattern"]
        Layout["Layout Classes<br/>.main, .container-fluid"]
    end
    
    subgraph "Component Styles"
        Buttons["Button Styles<br/>submit, button, reset types"]
        Forms["Form Controls<br/>.form-select, input focus"]
        Progress["Progress Bars<br/>.progress-bar"]
        Boxes["Content Boxes<br/>.box, .innerBlock"]
    end
    
    Reset --> Typography
    Typography --> Background
    Background --> Layout
    
    Layout --> Buttons
    Layout --> Forms
    Layout --> Progress
    Layout --> Boxes
```

**Sources:** [embark/static/content/css/globalStyle.css:1-164]()

## Color Scheme and Theming

EMBArk uses a consistent dark theme throughout the interface:

| Element | Color | Usage |
|---------|--------|-------|
| Primary Background | `#1a1a1a` | Main content background |
| Navigation Background | `#29043f` | Sidebar navigation |
| Navigation Bottom | `#30294d` | Bottom user section |
| Accent Hover | `#ffcc00` | Interactive element highlights |
| Text Primary | `#fff` / `#eee` | Primary text content |
| Button Submit | `#493791` | Primary action buttons |
| Button General | `#7b919d` | Secondary action buttons |
| Button Danger | `#e3141b` | Delete/cancel buttons |

**Sources:** [embark/static/content/css/navigation.css:7](), [embark/static/content/css/navigation.css:148](), [embark/static/content/css/globalStyle.css:11](), [embark/static/content/css/globalStyle.css:66](), [embark/static/content/css/globalStyle.css:82](), [embark/static/content/css/globalStyle.css:95]()

## JavaScript Integration

The navigation system integrates with several JavaScript libraries and custom functions:

### Core JavaScript Dependencies

```mermaid
graph TB
    subgraph "External Libraries"
        jQuery["jQuery<br/>DOM manipulation"]
        Bootstrap["Bootstrap JS<br/>Dropdown functionality"]
        Charts["Chart.js<br/>Dashboard visualizations"]
        DataTables["DataTables<br/>Table interactions"]
        Confirm["jQuery Confirm<br/>Modal dialogs"]
    end
    
    subgraph "Custom Scripts"
        MainJS["main.js<br/>Navigation toggle logic"]
        AlertBox["alertBox.js<br/>User notifications"]
    end
    
    jQuery --> Bootstrap
    jQuery --> DataTables
    jQuery --> Confirm
    jQuery --> MainJS
    jQuery --> AlertBox
    
    MainJS --> NavToggle["navToggle() function"]
```

**Sources:** [embark/templates/base.html:37-50]()

### Template Block Structure

Child templates extend the base layout using Django's block system:

| Block Name | Purpose | Usage |
|------------|---------|-------|
| `title` | Page title | Browser tab title |
| `style` | Page-specific CSS | Additional stylesheets |
| `js` | Page-specific JavaScript | Custom script includes |
| `navigation` | Navigation override | Custom navigation (rare) |
| `sidebar` | Additional sidebar | Page-specific sidebars |
| `maincontent` | Primary content | Page-specific content |
| `inlinejs` | Inline JavaScript | Page-specific scripts |

**Sources:** [embark/templates/base.html:15](), [embark/templates/base.html:34](), [embark/templates/base.html:52](), [embark/templates/base.html:57-63](), [embark/templates/base.html:85]()

---

# Page: Dashboard Components

# Dashboard Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [embark/static/content/css/individualReportDashboard.css](embark/static/content/css/individualReportDashboard.css)
- [embark/static/content/css/mainDashboard.css](embark/static/content/css/mainDashboard.css)
- [embark/static/scripts/accumulatedReports.js](embark/static/scripts/accumulatedReports.js)
- [embark/static/scripts/individualReportDashboard.js](embark/static/scripts/individualReportDashboard.js)
- [embark/templates/dashboard/individualReportDashboard.html](embark/templates/dashboard/individualReportDashboard.html)

</details>



This document covers the client-side JavaScript components responsible for data visualization in EMBArk's web interface. The dashboard components use Chart.js to render interactive charts displaying firmware security analysis results from EMBA scans.

For information about the underlying report generation system that provides data to these components, see [Report Generation and Dashboards](#3.5). For details about the HTML templates and navigation structure, see [Navigation and Layout](#4.1).

## Dashboard Architecture Overview

EMBArk's dashboard system consists of two primary visualization modules: individual firmware report dashboards and accumulated report dashboards that aggregate data across multiple analyses.

```mermaid
graph TD
    subgraph "Dashboard Components"
        IndividualJS["individualReportDashboard.js<br/>Single firmware analysis visualization"]
        AccumulatedJS["accumulatedReports.js<br/>Multi-firmware aggregated visualization"]
    end
    
    subgraph "Data Sources"
        IndividualAPI["/get_individual_report/{id}<br/>Individual analysis data"]
        AccumulatedAPI["/get_accumulated_reports/<br/>Aggregated analysis data"]
        EmbaLogs["emba_logs/REPORT_ID/html-report/<br/>Static analysis artifacts"]
    end
    
    subgraph "Chart.js Integration"
        ChartJS["Chart.js Library<br/>Rendering engine"]
        PieCharts["Pie Charts<br/>Security metrics distribution"]
        DoughnutCharts["Doughnut Charts<br/>CVE severity visualization"] 
        BarCharts["Bar Charts<br/>Architecture & OS distribution"]
    end
    
    subgraph "UI Elements"
        CanvasElements["HTML5 Canvas Elements<br/>Chart render targets"]
        DataTables["Data Tables<br/>Detailed metrics display"]
        EntropyImages["Static Images<br/>Firmware entropy visualization"]
    end
    
    IndividualJS --> IndividualAPI
    AccumulatedJS --> AccumulatedAPI
    IndividualJS --> EmbaLogs
    
    IndividualJS --> ChartJS
    AccumulatedJS --> ChartJS
    
    ChartJS --> PieCharts
    ChartJS --> DoughnutCharts
    ChartJS --> BarCharts
    
    PieCharts --> CanvasElements
    DoughnutCharts --> CanvasElements
    BarCharts --> CanvasElements
    
    IndividualJS --> DataTables
    IndividualJS --> EntropyImages
```

Sources: [embark/static/scripts/individualReportDashboard.js:1-220](), [embark/static/scripts/accumulatedReports.js:1-638]()

## Individual Report Dashboard Components

The individual report dashboard displays detailed security analysis results for a single firmware image. The component initializes multiple Chart.js instances to visualize different security metrics.

### Core Canvas Elements

The dashboard defines several canvas elements for different chart types:

| Canvas ID | Purpose | Chart Type |
|-----------|---------|------------|
| `accumulatedCveDoughnut` | CVE severity distribution | Doughnut |
| `nxpie` | NX bit protection status | Pie |
| `piepie` | PIE (Position Independent Executable) status | Pie |
| `relropie` | RELRO protection status | Pie |
| `canarypie` | Stack canary protection status | Pie |
| `strippedpie` | Debug symbol stripping status | Pie |

```mermaid
graph LR
    subgraph "Individual Dashboard Flow"
        ReportID["report_id<br/>Extracted from URL path"]
        GetData["get_individual_report()<br/>AJAX data retrieval"]
        ProcessData["Process JSON Response<br/>Parse CVE and binary data"]
        CreateCharts["Chart Creation<br/>CVE doughnut + security pie charts"]
        PopulateTable["Populate Data Table<br/>Detailed metrics display"]
        EntropyImage["Load Entropy Image<br/>firmware_entropy.png"]
    end
    
    ReportID --> GetData
    GetData --> ProcessData
    ProcessData --> CreateCharts
    ProcessData --> PopulateTable
    ReportID --> EntropyImage
```

### Data Retrieval and Processing

The `get_individual_report()` function retrieves analysis data from the Django backend:

```javascript
// Function extracts report ID from URL and makes AJAX request
let report_index = window.location.href.substring(window.location.href.lastIndexOf('/') + 1);
let url = window.location.origin + "/get_individual_report/" + report_index;
```

The component processes the returned JSON data to extract CVE severity counts and binary protection status metrics. The data is then used to populate both charts and the detailed metrics table.

### Security Metrics Visualization

The `make_chart()` function creates standardized pie charts for binary security features:

```javascript
function make_chart(html_chart, label_1, label_2, color_1, color_2, data_cmp, data_strcpy, title)
```

This function is called for each security protection mechanism (NX, PIE, RELRO, CANARY, Stripped) to show the ratio of protected vs. unprotected binaries.

Sources: [embark/static/scripts/individualReportDashboard.js:20-28](), [embark/static/scripts/individualReportDashboard.js:41-91](), [embark/static/scripts/individualReportDashboard.js:96-220]()

## Accumulated Report Dashboard Components

The accumulated dashboard aggregates security metrics across all analyzed firmware samples, providing enterprise-wide security posture visibility.

### Chart Types and Data Sources

```mermaid
graph TD
    subgraph "Accumulated Dashboard Charts"
        CVEPie["accumulatedCvePie<br/>Aggregated CVE severity"]
        SecurityPies["Security Protection Pies<br/>NX, PIE, RELRO, CANARY, Stripped"]
        ArchBar["accumulatedArchitecture<br/>Architecture distribution"]
        OSBar["accumulatedOs<br/>Operating system distribution"]
        BinaryBar["topBinaryTypes<br/>strcpy usage analysis"]
        SystemBar["topSystemBinsTypes<br/>system() function usage"]
    end
    
    subgraph "Data Processing"
        GetAccumulated["get_accumulated_reports()<br/>Aggregate data retrieval"]
        MakeCharts["makeCharts(returnData)<br/>Chart initialization"]
        RandomColors["getRandomColors(num)<br/>Dynamic color generation"]
    end
    
    subgraph "Summary Metrics"
        TextElements["Text Elements<br/>firmwareAnalysed, totalFiles, etc."]
        NumericSummary["Numeric Summary Display<br/>Key statistics"]
    end
    
    GetAccumulated --> MakeCharts
    MakeCharts --> CVEPie
    MakeCharts --> SecurityPies
    MakeCharts --> ArchBar
    MakeCharts --> OSBar
    MakeCharts --> BinaryBar
    MakeCharts --> SystemBar
    MakeCharts --> TextElements
    RandomColors --> ArchBar
    RandomColors --> OSBar
    RandomColors --> BinaryBar
    RandomColors --> SystemBar
```

### Dynamic Color Generation

The `getRandomColors()` function generates random RGB colors for charts with variable numbers of data points:

```javascript
function getRandomColors(num) {
    var colors = [];
    for (var i = 0; i < num; i++) {
        var r = Math.round(Math.random() * 255);
        var g = Math.round(Math.random() * 255);
        var b = Math.round(Math.random() * 255);
        colors.push(`rgba(${r}, ${g}, ${b})`);
    }
    return colors;
}
```

### Summary Statistics Display

The dashboard updates several DOM elements with aggregate statistics:

| Element ID | Metric |
|------------|--------|
| `firmwareAnalysed` | Total firmware samples analyzed |
| `totalFiles` | Aggregate file count |
| `totalDirectories` | Aggregate directory count |
| `totalBinaries` | Aggregate binary count |
| `totalCve` | Total CVE count (medium + low + high) |
| `totalIssues` | Total security issues identified |

Sources: [embark/static/scripts/accumulatedReports.js:37-53](), [embark/static/scripts/accumulatedReports.js:59-613](), [embark/static/scripts/accumulatedReports.js:619-632]()

## Data Flow and API Integration

Both dashboard components follow a similar pattern for data retrieval and chart initialization:

```mermaid
sequenceDiagram
    participant Browser as "Browser JavaScript"
    participant Django as "Django Backend"
    participant Database as "Analysis Database"
    participant ChartJS as "Chart.js"
    
    Browser->>Django: AJAX Request (get_individual_report or get_accumulated_reports)
    Django->>Database: Query analysis results
    Database-->>Django: Return aggregated data
    Django-->>Browser: JSON response with metrics
    Browser->>Browser: Process data (parse CVE counts, calculate ratios)
    Browser->>ChartJS: Create Chart instances with processed data
    ChartJS-->>Browser: Render charts to canvas elements
    Browser->>Browser: Update summary statistics and tables
```

### API Endpoints

The dashboard components interact with two primary API endpoints:

- `/get_individual_report/{id}` - Returns detailed analysis data for a specific firmware
- `/get_accumulated_reports/` - Returns aggregated data across all analyzed firmware

Both endpoints return JSON responses containing security metrics, CVE counts, binary protection status, and system information.

Sources: [embark/static/scripts/individualReportDashboard.js:23](), [embark/static/scripts/accumulatedReports.js:622]()

## Chart Configuration and Styling

All charts use consistent Chart.js configuration options for visual uniformity:

### Standard Chart Options

```javascript
options: {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
        title: {
            display: true,
            text: title,
            position: 'top',
            color: 666,
            padding: { top: 15, bottom: 10 },
            font: { size: 24 }
        },
        legend: {
            display: true,
            position: 'bottom',
            labels: { fontColor: '#000' }
        }
    }
}
```

### Color Schemes

The dashboards use predefined color schemes for different chart types:

| Chart Type | Colors |
|------------|--------|
| CVE Severity | Red (`rgb(255, 99, 99)`), Orange, Yellow, Blue |
| Security Features | Various purple and blue gradients |
| Dynamic Charts | Randomly generated RGB values |

Sources: [embark/static/scripts/individualReportDashboard.js:53-89](), [embark/static/scripts/accumulatedReports.js:98-134]()

## User Interface Integration

The dashboard components integrate with Django templates through specific HTML structures and CSS classes.

### CSS Layout Classes

| Class | Purpose |
|-------|---------|
| `dataCardIRRow1` | Grid layout for individual report charts |
| `IRReportCard` | Card styling for individual charts |
| `cardBox` | Main dashboard card container |
| `card-wide`, `card-left`, `card-right` | Responsive layout classes |

### Template Integration

The dashboard JavaScript files are loaded via Django's static file system and execute after DOM load. Canvas elements are defined in the HTML templates with specific IDs that match the JavaScript chart initialization code.

Sources: [embark/templates/dashboard/individualReportDashboard.html:10-33](), [embark/static/content/css/individualReportDashboard.css:1-18](), [embark/static/content/css/mainDashboard.css:1-99]()

---

# Page: File Upload Interface

# File Upload Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [embark/static/scripts/alertBox.js](embark/static/scripts/alertBox.js)
- [embark/static/scripts/fileUpload.js](embark/static/scripts/fileUpload.js)
- [embark/static/scripts/main.js](embark/static/scripts/main.js)
- [embark/static/scripts/mainDashboard.js](embark/static/scripts/mainDashboard.js)

</details>



The File Upload Interface provides client-side functionality for uploading firmware files to EMBArk for security analysis. This system supports both traditional file selection and drag-and-drop uploads with real-time progress tracking and duplicate file handling.

For server-side file processing and analysis submission, see [Firmware Upload and Analysis](#3.1).

## Upload Components

The file upload interface consists of several key DOM elements and JavaScript functions that work together to provide a seamless upload experience.

### Core DOM Elements

| Element ID | Purpose | Location |
|------------|---------|----------|
| `#file-input` | File selection input element | Upload form |
| `#file-name` | Display area for selected filenames | Upload form |
| `#uploadFirmware-btn` | Upload trigger button | Upload form |
| `#progressBar` | Progress indication during upload | Upload form |
| `#progress-wrapper` | Container for progress display | Upload form |

### JavaScript Functions

The upload functionality is implemented through several specialized functions:

```mermaid
graph TD
    FileInput["#file-input onchange"] --> UpdateDisplay["Update #file-name display"]
    UpdateDisplay --> EnableButton["Enable #uploadFirmware-btn"]
    
    DragOver["dragOverHandler()"] --> AddHighlight["Add highlight class"]
    FileDrop["dropHandler()"] --> AddFiles["addFiles()"]
    ButtonClick["saveFiles()"] --> PostFiles["postFiles()"]
    AddFiles --> PostFiles
    
    PostFiles --> AjaxCall["AJAX POST to ./save/"]
    AjaxCall --> ProgressUpdate["Update #progressBar"]
    AjaxCall --> HandleResponse["Handle server response"]
    
    HandleResponse --> Success["Redirect on success"]
    HandleResponse --> Conflict["Handle file exists"]
    Conflict --> Rename["Prompt for new name"]
    Rename --> PostFiles
```

*File Upload Process Flow*

Sources: [embark/static/scripts/fileUpload.js:24-32](), [embark/static/scripts/fileUpload.js:42-94](), [embark/static/scripts/fileUpload.js:99-110]()

## File Selection and Display

The system monitors the `#file-input` element for changes and updates the user interface accordingly:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Input as "#file-input"
    participant Display as "#file-name"
    participant Button as "#uploadFirmware-btn"
    
    User->>Input: "Select file(s)"
    Input->>Input: "onchange event"
    Input->>Display: "Update innerHTML with filenames"
    Input->>Button: "Enable upload button"
```

*File Selection Event Flow*

The filename display logic strips the fake path prefix (`C:\fakepath\`) and escapes special characters to prevent XSS vulnerabilities.

Sources: [embark/static/scripts/fileUpload.js:24-32]()

## Drag and Drop Implementation

The drag-and-drop interface provides intuitive file upload functionality through event handlers:

### Event Handlers

| Function | Event | Purpose |
|----------|--------|---------|
| `dragOverHandler(ev)` | `dragover` | Prevents default behavior and adds visual highlighting |
| `dropHandler(ev)` | `drop` | Processes dropped files and initiates upload |

### Drop Zone Behavior

```mermaid
stateDiagram-v2
    [*] --> Normal: "Initial state"
    Normal --> Highlighted: "dragover event"
    Highlighted --> Normal: "dragleave event"
    Highlighted --> Processing: "drop event"
    Processing --> Normal: "Upload complete"
```

*Drag and Drop State Machine*

The system supports both `DataTransferItemList` and `DataTransfer` interfaces for maximum browser compatibility.

Sources: [embark/static/scripts/fileUpload.js:112-119](), [embark/static/scripts/fileUpload.js:134-157]()

## Upload Process and Progress Tracking

The core upload functionality is handled by the `postFiles()` function, which implements AJAX-based file transfer with progress monitoring:

### Progress Tracking Implementation

```mermaid
graph LR
    FormData["FormData object"] --> AjaxCall["$.ajax() call"]
    AjaxCall --> XHR["Custom XMLHttpRequest"]
    XHR --> ProgressEvent["upload.progress event"]
    ProgressEvent --> Calculate["Calculate percentage"]
    Calculate --> UpdateBar["Update #progressBar"]
    
    AjaxCall --> CSRFToken["Include X-CSRFToken header"]
    AjaxCall --> Endpoint["POST to ./save/"]
```

*Progress Tracking Architecture*

The progress bar updates are calculated using the formula: `Math.round(e.loaded / e.total * 100)` and applied to both the `aria-valuenow` attribute and CSS width property.

Sources: [embark/static/scripts/fileUpload.js:55-67]()

## File Conflict Resolution

When duplicate files are detected, the system provides an interactive resolution mechanism:

### Conflict Resolution Flow

```mermaid
flowchart TD
    Upload["File Upload"] --> Check["Server Response"]
    Check --> Success["successful upload"]
    Check --> Duplicate["File Exists"]
    
    Success --> Redirect["location.href = ''"]
    
    Duplicate --> Confirm["confirm() dialog"]
    Confirm --> Cancel["User cancels"]
    Confirm --> Proceed["User confirms"]
    
    Cancel --> Error["errorAlert()"]
    Proceed --> Prompt["prompt() for new name"]
    Prompt --> Rename["Create new File object"]
    Rename --> Retry["Recursive postFiles() call"]
```

*Duplicate File Handling Process*

The system creates a new `File` object with the user-provided name while preserving the original file data: `new File([fileData], fileName)`.

Sources: [embark/static/scripts/fileUpload.js:68-88]()

## CSRF Protection

All upload requests include CSRF protection through the `getCookie()` utility function:

### CSRF Token Implementation

The `getCookie('csrftoken')` function parses the document cookies to extract the CSRF token, which is then included in the AJAX request headers as `X-CSRFToken`.

Sources: [embark/static/scripts/fileUpload.js:4-19](), [embark/static/scripts/fileUpload.js:50-52]()

## Integration with Alert System

The file upload interface integrates with the global alert system for user feedback:

- `errorAlert()` - Used when file upload conflicts are not resolved
- Success handling - Triggers page redirect on successful upload

Sources: [embark/static/scripts/fileUpload.js:82](), [embark/static/scripts/alertBox.js:7-18]()

---

# Page: User Management and Security

# User Management and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [embark/reporter/tests.py](embark/reporter/tests.py)
- [embark/uploader/tests.py](embark/uploader/tests.py)
- [embark/users/admin.py](embark/users/admin.py)
- [embark/users/apps.py](embark/users/apps.py)
- [embark/users/decorators.py](embark/users/decorators.py)
- [embark/users/forms.py](embark/users/forms.py)
- [embark/users/models.py](embark/users/models.py)
- [embark/users/tests.py](embark/users/tests.py)
- [embark/users/urls.py](embark/users/urls.py)
- [embark/users/views.py](embark/users/views.py)

</details>



This document covers EMBArk's comprehensive user management and security systems, including authentication, authorization, API key management, and user account lifecycle management. The system provides both web-based session authentication and API key authentication for programmatic access.

For information about the overall system architecture, see [Overview](#1). For details on the web interface components, see [User Interface](#4).

## Authentication System

EMBArk implements a dual authentication system supporting both web-based session authentication and API key authentication for programmatic access.

### Web Authentication Flow

```mermaid
sequenceDiagram
    participant Browser as "Web Browser"
    participant LoginView as "embark_login"
    participant Django as "Django Auth"
    participant Database as "User Database"
    
    Browser->>LoginView: "POST /login/ with credentials"
    LoginView->>Django: "authenticate(username, password)"
    Django->>Database: "Query User model"
    Database-->>Django: "User object"
    Django-->>LoginView: "Authenticated user"
    LoginView->>Django: "login(request, user)"
    LoginView-->>Browser: "Redirect to uploader-home"
```

The web authentication system centers around the `embark_login` view which processes user credentials using Django's built-in authentication framework. Upon successful authentication, the system establishes a session and redirects users to the main application interface.

**Sources:** [embark/users/views.py:92-116](), [embark/users/urls.py:12]()

### API Key Authentication

```mermaid
sequenceDiagram
    participant Client as "API Client"
    participant Decorator as "require_api_key"
    participant Database as "User Database"
    participant View as "Protected View"
    
    Client->>Decorator: "Request with Authorization header"
    Decorator->>Database: "User.objects.get(api_key=key)"
    alt "Valid API Key"
        Database-->>Decorator: "User object"
        Decorator->>Client: "Set request.api_user"
        Decorator->>View: "Execute protected view"
        View-->>Client: "JSON response"
    else "Invalid API Key"
        Database-->>Decorator: "User.DoesNotExist"
        Decorator-->>Client: "401 Unauthorized"
    end
```

The `require_api_key` decorator provides API authentication by validating API keys sent in the `Authorization` header or as a GET parameter. This enables programmatic access to EMBArk's functionality.

**Sources:** [embark/users/decorators.py:10-29](), [embark/users/views.py:345-348]()

## User Registration and Activation

### Registration Process

The user registration system implements a multi-step process with optional email verification:

| Step | Component | Description |
|------|-----------|-------------|
| 1 | `SignUpForm` | Validates user input and password requirements |
| 2 | `User.objects.create()` | Creates inactive user account |
| 3 | `default_token_generator` | Generates activation token |
| 4 | Email dispatch | Sends activation link (if `EMAIL_ACTIVE=True`) |
| 5 | `activate_user()` | Activates account and assigns default permissions |

```mermaid
flowchart TD
    Start["User submits registration form"] 
    Validate["SignUpForm validation"]
    CreateUser["Create User with is_active=False"]
    AddToGroup["Add to New_User group"]
    GenToken["Generate activation token"]
    EmailCheck{"EMAIL_ACTIVE?"}
    SendEmail["Send activation email"]
    AutoActivate["Auto-activate user"]
    SetPermissions["Set default permissions"]
    Redirect["Redirect to login"]
    
    Start --> Validate
    Validate --> CreateUser
    CreateUser --> AddToGroup
    AddToGroup --> GenToken
    GenToken --> EmailCheck
    EmailCheck -->|True| SendEmail
    EmailCheck -->|False| AutoActivate
    SendEmail --> Redirect
    AutoActivate --> SetPermissions
    SetPermissions --> Redirect
```

**Sources:** [embark/users/views.py:46-88](), [embark/users/views.py:276-298](), [embark/users/forms.py:17-57]()

## Permission System

EMBArk implements a granular permission system with specific permissions for different functional areas:

### Permission Hierarchy

```mermaid
graph TD
    User["User Model"] --> Permissions["User Permissions"]
    
    Permissions --> UserPerm["user_permission"]
    Permissions --> TrackerPerm["tracker_permission"] 
    Permissions --> UpdaterPerm["updater_permission"]
    Permissions --> UploaderMin["uploader_permission_minimal"]
    Permissions --> UploaderAdv["uploader_permission_advanced"]
    Permissions --> PorterPerm["porter_permission"]
    Permissions --> ReporterPerm["reporter_permission"]
    Permissions --> DashMin["dashboard_permission_minimal"]
    Permissions --> DashAdv["dashboard_permission_advanced"]
    Permissions --> WorkerPerm["worker_permission"]
    Permissions --> SettingsPerm["settings_permission"]
    
    UserPerm --> BasicAccess["Basic user interface access"]
    TrackerPerm --> DeviceTracking["Device tracking functionality"]
    UploaderMin --> FileUpload["Basic firmware upload"]
    UploaderAdv --> AdvUpload["Advanced upload features"]
    DashMin --> ViewReports["View analysis reports"]
    DashAdv --> ManageAnalyses["Manage analysis lifecycle"]
    WorkerPerm --> WorkerConfig["Configure distributed workers"]
    SettingsPerm --> SystemConfig["System configuration access"]
```

The permission system controls access to specific views using Django's `@permission_required` decorator. New users automatically receive a default permission set upon activation.

**Sources:** [embark/users/models.py:24-38](), [embark/users/views.py:282-295]()

### Permission Enforcement

Views are protected using permission decorators that verify user authorization:

```python
@permission_required("users.user_permission", login_url='/')
@login_required(login_url='/' + settings.LOGIN_URL)
def protected_view(request):
    # View implementation
```

**Sources:** [embark/users/views.py:35](), [embark/users/views.py:214-216]()

## API Authentication Implementation

### API Key Generation

Users can generate API keys through the web interface, which creates a secure token for programmatic access:

```mermaid
flowchart LR
    User["Authenticated User"] --> GenerateKey["generate_api_key view"]
    GenerateKey --> CreateToken["secrets.token_urlsafe(32)"]
    CreateToken --> SaveKey["Save to user.api_key field"]
    SaveKey --> DisplayKey["Display key to user"]
    DisplayKey --> APIAccess["Enable API access"]
```

The `generate_api_key` view creates a 32-byte URL-safe token that serves as the user's API authentication credential.

**Sources:** [embark/users/views.py:336-342](), [embark/users/tests.py:56-69]()

### API Key Validation

The `require_api_key` decorator validates API keys for protected endpoints:

```python
def require_api_key(view_func):
    @wraps(view_func)
    def _wrapped_view(*args, **kwargs):
        request = args[0] if isinstance(args[0], HttpRequest) else args[1]
        api_key = request.headers.get("Authorization") or request.GET.get("api_key")
        if not api_key:
            return JsonResponse({"error": "Missing API key"}, status=401)
        try:
            user = User.objects.get(api_key=api_key)
            request.api_user = user
        except User.DoesNotExist:
            return JsonResponse({'error': 'Invalid API key'}, status=401)
        return view_func(*args, **kwargs)
    return _wrapped_view
```

**Sources:** [embark/users/decorators.py:10-29]()

## User Model and Team Management

### User Model Structure

The `User` model extends Django's `AbstractUser` with additional fields for EMBArk-specific functionality:

| Field | Type | Purpose |
|-------|------|---------|
| `timezone` | CharField | User's preferred timezone |
| `email` | EmailField | Unique email address |
| `team` | ForeignKey | Associated team membership |
| `is_active_member` | BooleanField | Team membership status |
| `api_key` | CharField | API authentication token |

**Sources:** [embark/users/models.py:17-23]()

### Team Management

The `Team` model enables group-based user organization:

```mermaid
erDiagram
    Team {
        string name PK
        boolean is_active
        datetime created
        datetime modified
    }
    
    User {
        string username
        string email
        string timezone
        string api_key
        boolean is_active_member
        int team_id FK
    }
    
    Team ||--o{ User : "has members"
```

Teams provide organizational structure and can be used for access control and resource management.

**Sources:** [embark/users/models.py:10-15]()

## Security Features

### Password Management

EMBArk provides comprehensive password management functionality:

- **Password Change**: Authenticated users can change passwords through `password_change` view
- **Password Reset**: Users can reset forgotten passwords via email using `reset_password` view
- **Password Validation**: Enforces Django's password validation rules during registration

**Sources:** [embark/users/views.py:129-172](), [embark/users/views.py:321-330]()

### Account Security

#### Account Deactivation

Users can deactivate their accounts through a secure process:

```mermaid
sequenceDiagram
    participant User as "User"
    participant AccDelete as "acc_delete view"
    participant Email as "Email System"
    participant Database as "User Database"
    
    User->>AccDelete: "Request account deletion"
    AccDelete->>Email: "Send confirmation email"
    alt "Email enabled"
        Email-->>User: "Confirmation email"
        User->>AccDelete: "Confirm via email link"
    else "Email disabled"
        AccDelete->>Database: "Deactivate immediately"
    end
    AccDelete->>Database: "Set is_active=False"
    AccDelete-->>User: "Redirect to login"
```

**Sources:** [embark/users/views.py:178-205]()

### Session Management

EMBArk leverages Django's session framework with custom enhancements:

- **Timezone Persistence**: User timezone preferences are stored in session
- **Session Security**: Sessions are managed through Django's secure session framework
- **Admin Visibility**: Session data is visible in Django admin for debugging

**Sources:** [embark/users/views.py:104](), [embark/users/admin.py:18-26]()

### Testing and Validation

The system includes comprehensive tests covering:

- API key generation and validation
- Authentication workflows
- User registration processes
- Permission enforcement
- Security boundary testing

**Sources:** [embark/users/tests.py](), [embark/uploader/tests.py:20-36](), [embark/reporter/tests.py:117-123]()

---

# Page: EMBA Integration

# EMBA Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [test/porter/f50_test.csv](test/porter/f50_test.csv)

</details>



This document covers how EMBArk integrates with the EMBA (Embedded Analyzer) firmware security scanner as its core analysis engine. This includes the Git submodule configuration, command invocation, result parsing, and execution orchestration across local and remote worker environments.

For information about the analysis execution engine that manages EMBA processes, see [Analysis Execution Engine](#3.2). For worker management and distributed analysis, see [Worker Management System](#3.3).

## Git Submodule Integration

EMBArk includes EMBA as a Git submodule, providing direct access to the latest EMBA scanner functionality without requiring separate installation or version management.

### Submodule Configuration

The EMBA scanner is configured as a Git submodule pointing to the official EMBA repository:

| Property | Value |
|----------|-------|
| Submodule Path | `emba` |
| Repository URL | `https://github.com/e-m-b-a/emba` |
| Integration Type | Git Submodule |

### EMBA Repository Integration

```mermaid
graph TB
    subgraph "EMBArk Repository"
        EMBArk[EMBArk Application<br/>Main Repository]
        GitModules[".gitmodules<br/>Submodule Configuration"]
        SubmoduleDir["emba/<br/>EMBA Submodule Directory"]
    end
    
    subgraph "EMBA Repository"
        EMBARepo["github.com/e-m-b-a/emba<br/>Official EMBA Scanner"]
        EMBAScripts["Analysis Scripts<br/>emba, modules/, helpers/"]
        EMBAProfiles["Scan Profiles<br/>scan-profiles/*.emba"]
    end
    
    GitModules --> SubmoduleDir
    SubmoduleDir --> EMBARepo
    EMBARepo --> EMBAScripts
    EMBARepo --> EMBAProfiles
    EMBArk --> GitModules
```

**Sources:** [.gitmodules:1-4]()

## Command Line Interface Integration

EMBArk invokes EMBA through its command line interface, passing firmware files, configuration parameters, and output directories to control the analysis process.

### EMBA Command Structure

The basic EMBA command structure used by EMBArk follows this pattern:

```
./emba -f <firmware_path> -l <log_directory> -p <scan_profile>
```

### Command Parameters

| Parameter | Flag | Purpose | Example Value |
|-----------|------|---------|---------------|
| Firmware File | `-f` | Path to firmware binary | `/tmp/firmware.bin` |
| Log Directory | `-l` | Output directory for analysis logs | `/emba_logs/analysis_123` |
| Scan Profile | `-p` | Analysis configuration profile | `scan-profiles/default-scan.emba` |

### Analysis Command Example

Based on the test data, a typical EMBA command executed by EMBArk looks like:

```bash
./emba -f /DIR300B5_FW214WWB01.bin -l /emba_logs/default -p scan-profiles/default-scan.emba
```

**Sources:** [test/porter/f50_test.csv:2]()

## Analysis Output Format

EMBA generates comprehensive analysis results that EMBArk parses and stores in its database. The output includes security metrics, vulnerability data, and system information.

### Core Analysis Metrics

```mermaid
graph LR
    subgraph "System Information"
        Arch["architecture_verified<br/>MIPS, ARM, x86"]
        OS["os_verified<br/>Linux versions"]
        Files["files<br/>File count"]
        Dirs["directories<br/>Directory count"]
    end
    
    subgraph "Security Analysis"
        Entropy["entropy_value<br/>Randomness measure"]
        Scripts["shell_scripts<br/>Script count"]
        Vulns["shell_script_vulns<br/>Vulnerability count"]
        Yara["yara_rules_match<br/>Pattern matches"]
    end
    
    subgraph "Binary Analysis"
        RELRO["relro<br/>Security hardening"]
        NX["nx<br/>No-execute protection"]
        PIE["pie<br/>Position independence"]
        Stripped["stripped<br/>Symbol removal"]
    end
    
    subgraph "Vulnerability Data"
        CVEHigh["cve_high<br/>Critical vulnerabilities"]
        CVEMed["cve_medium<br/>Medium severity CVEs"]
        CVELow["cve_low<br/>Low severity CVEs"]
        Exploits["exploits<br/>Available exploits"]
    end
```

### Analysis Output Structure

EMBA produces structured output that EMBArk processes into database records:

| Data Category | Fields | Description |
|---------------|--------|-------------|
| System Info | `architecture_verified`, `os_verified` | Hardware and OS identification |
| File Analysis | `files`, `directories`, `entropy_value` | Filesystem structure and entropy |
| Security Metrics | `relro`, `nx`, `pie`, `stripped` | Binary hardening measures |
| Vulnerabilities | `cve_high`, `cve_medium`, `cve_low` | CVE severity breakdown |
| Exploits | `exploits`, `metasploit_modules` | Available exploit information |
| Version Details | `version_details` | Component versions and associated risks |

**Sources:** [test/porter/f50_test.csv:3-67]()

## Integration Architecture

EMBArk integrates EMBA through multiple layers, from command execution to result processing and real-time monitoring.

### EMBA Integration Flow

```mermaid
sequenceDiagram
    participant UI as "Web Interface"
    participant BE as "BoundedExecutor"
    participant EMBA as "EMBA Scanner"
    participant FS as "File System"
    participant DB as "Database"
    participant LR as "LogReader"
    
    UI->>BE: "Submit firmware analysis"
    BE->>FS: "Prepare working directory"
    BE->>EMBA: "./emba -f firmware.bin -l logs/ -p profile.emba"
    
    loop "Analysis Progress"
        EMBA->>FS: "Write log files"
        LR->>FS: "Monitor log changes"
        LR->>UI: "Send progress updates"
    end
    
    EMBA->>FS: "Generate final reports"
    BE->>DB: "Parse and store results"
    BE->>UI: "Analysis complete"
```

### Local vs Remote Execution

```mermaid
graph TB
    subgraph "Local Execution"
        LocalBE["BoundedExecutor<br/>Local Process"]
        LocalEMBA["./emba<br/>Direct Invocation"]
        LocalFS["Local File System<br/>Firmware & Logs"]
    end
    
    subgraph "Remote Execution"
        RemoteBE["BoundedExecutor<br/>SSH Orchestrator"]
        SSHTransfer["SSH File Transfer<br/>scp/rsync"]
        RemoteWorker["Remote Worker Node<br/>SSH Connection"]
        RemoteEMBA["./emba<br/>Remote Invocation"]
        RemoteFS["Remote File System<br/>Worker Storage"]
    end
    
    LocalBE --> LocalEMBA
    LocalEMBA --> LocalFS
    
    RemoteBE --> SSHTransfer
    SSHTransfer --> RemoteWorker
    RemoteWorker --> RemoteEMBA
    RemoteEMBA --> RemoteFS
    RemoteWorker --> RemoteBE
```

### Result Processing Pipeline

The analysis results flow through EMBArk's processing pipeline:

| Stage | Component | Function |
|-------|-----------|----------|
| Execution | `BoundedExecutor` | Manages EMBA process lifecycle |
| Monitoring | `LogReader` | Tracks analysis progress |
| Collection | Result Parser | Extracts structured data |
| Storage | Database Models | Persists analysis results |
| Presentation | Report Generator | Creates web dashboards |

**Sources:** Based on system architecture from provided diagrams

## Configuration and Profiles

EMBA uses scan profiles to configure analysis depth and scope. EMBArk leverages these profiles to provide different analysis modes.

### Scan Profile Integration

```mermaid
graph LR
    subgraph "EMBA Profiles"
        DefaultProfile["scan-profiles/default-scan.emba<br/>Standard Analysis"]
        FullProfile["scan-profiles/full-scan.emba<br/>Comprehensive Analysis"]
        QuickProfile["scan-profiles/quick-scan.emba<br/>Fast Scan"]
    end
    
    subgraph "EMBArk Configuration"
        ProfileSelector["Profile Selection<br/>Web Interface"]
        CommandBuilder["Command Builder<br/>Parameter Assembly"]
        ExecutionEngine["BoundedExecutor<br/>Process Management"]
    end
    
    ProfileSelector --> CommandBuilder
    CommandBuilder --> DefaultProfile
    CommandBuilder --> FullProfile
    CommandBuilder --> QuickProfile
    CommandBuilder --> ExecutionEngine
```

### Profile-Based Analysis Options

| Profile Type | Analysis Depth | Execution Time | Use Case |
|--------------|----------------|----------------|----------|
| Quick Scan | Basic security checks | Fast | Initial assessment |
| Default Scan | Standard vulnerability analysis | Medium | Regular analysis |
| Full Scan | Comprehensive security audit | Slow | Thorough evaluation |

**Sources:** [test/porter/f50_test.csv:2]()

## Error Handling and Monitoring

EMBArk implements comprehensive monitoring and error handling for EMBA integration to ensure reliable analysis execution.

### EMBA Process Monitoring

```mermaid
graph TB
    subgraph "Process Monitoring"
        ProcessStart["EMBA Process Start<br/>Command Execution"]
        LogMonitor["Real-time Log Monitoring<br/>LogReader Component"]
        ProgressTracker["Progress Updates<br/>WebSocket Notifications"]
        ErrorDetection["Error Detection<br/>Exit Code & Log Analysis"]
    end
    
    subgraph "Error Handling"
        Timeout["Process Timeout<br/>Maximum Execution Time"]
        Retry["Retry Logic<br/>Transient Failures"]
        Cleanup["Resource Cleanup<br/>Temporary Files"]
        Notification["User Notification<br/>Error Messages"]
    end
    
    ProcessStart --> LogMonitor
    LogMonitor --> ProgressTracker
    LogMonitor --> ErrorDetection
    ErrorDetection --> Timeout
    ErrorDetection --> Retry
    ErrorDetection --> Cleanup
    Cleanup --> Notification
```

This integration provides EMBArk with comprehensive firmware analysis capabilities while maintaining clean separation between the web interface and the core EMBA scanning engine.

**Sources:** Based on system architecture and monitoring components from provided diagrams

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.jshintrc](.jshintrc)
- [dev-tools/check_project.sh](dev-tools/check_project.sh)
- [dev-tools/clean-setup.sh](dev-tools/clean-setup.sh)
- [dev-tools/test.sh](dev-tools/test.sh)
- [embark/embark/test_logreader.py](embark/embark/test_logreader.py)
- [embark/porter/tests.py](embark/porter/tests.py)
- [export-DB.sh](export-DB.sh)
- [helper/wickStrictModeFail.sh](helper/wickStrictModeFail.sh)
- [import-DB.sh](import-DB.sh)
- [supervisor.sh](supervisor.sh)
- [test/logreader/fail-log](test/logreader/fail-log)
- [test/logreader/good-log](test/logreader/good-log)

</details>



This page covers the development tools, processes, and workflows used for building and maintaining EMBArk. It provides an overview of the code quality assurance system, testing infrastructure, and development environment setup that enables collaborative development of the EMBArk firmware security scanning platform.

For detailed information about setting up the development environment and project maintenance, see [Development Environment](#7.1). For comprehensive testing procedures and framework details, see [Testing Framework](#7.2). For continuous integration and deployment processes, see [CI/CD Pipeline](#7.3).

## Development Workflow Overview

EMBArk follows a comprehensive development workflow that emphasizes code quality, automated testing, and consistent development practices across multiple programming languages and frameworks.

```mermaid
graph TD
    subgraph "Development Phase"
        Code["Code Changes<br/>Python, JavaScript, Shell, HTML"]
        Commit["Git Commit"]
    end
    
    subgraph "Quality Assurance"
        CheckScript["check_project.sh<br/>Multi-language Linting"]
        PyLint["pylint<br/>Python Code Analysis"]
        JSHint["jshint<br/>JavaScript Validation"]
        ShellCheck["shellcheck<br/>Shell Script Analysis"]
        DjLint["djlint<br/>Django Template Validation"]
        Bandit["bandit<br/>Security Analysis"]
    end
    
    subgraph "Testing Phase"
        UnitTests["Django Unit Tests<br/>test_logreader.py"]
        IntegrationTests["Integration Tests<br/>Porter, Analysis"]
        TestScript["test.sh<br/>Automated Test Runner"]
    end
    
    subgraph "Validation"
        DjangoCheck["Django Configuration<br/>manage.py check"]
        DockerValidation["Docker Compose<br/>Configuration Validation"]
        OpenAPIValidation["OpenAPI Spec<br/>Validation"]
    end
    
    Code --> Commit
    Commit --> CheckScript
    CheckScript --> PyLint
    CheckScript --> JSHint  
    CheckScript --> ShellCheck
    CheckScript --> DjLint
    CheckScript --> Bandit
    CheckScript --> DjangoCheck
    CheckScript --> DockerValidation
    CheckScript --> OpenAPIValidation
    
    PyLint --> UnitTests
    JSHint --> UnitTests
    UnitTests --> TestScript
    TestScript --> IntegrationTests
```

Sources: [dev-tools/check_project.sh:1-449](), [dev-tools/test.sh:1-73]()

## Code Quality Assurance System

The project employs a comprehensive multi-language code quality system through the `check_project.sh` script, which orchestrates various linting tools and validation processes.

### Language-Specific Quality Tools

| Language/Technology | Tool | Configuration | Purpose |
|-------------------|------|--------------|---------|
| Python | `pylint` | `.pylintrc` | Code style, error detection, Django integration |
| JavaScript | `jshint` | `.jshintrc` | Syntax validation, best practices |
| Shell Scripts | `shellcheck` | Built-in rules | Script correctness, security |
| HTML Templates | `djlint` | Default config | Django template validation |
| Python Security | `bandit` | `.banditrc` | Security vulnerability detection |
| Python Style | `pycodestyle` | `.pycodestylerc` | PEP 8 compliance |
| YAML Files | `yamllint` | Default config | YAML syntax validation |
| Docker | `docker compose` | Built-in validation | Container configuration |

Sources: [dev-tools/check_project.sh:62-73](), [.jshintrc:1-96]()

### Quality Check Process

The `check_project.sh` script implements an intelligent caching system for efficient development workflows:

```mermaid
graph LR
    subgraph "File Change Detection"
        FileModTime["File Modification Time<br/>stat -c %Y"]
        Cache["LAST_CHECKED_CACHE<br/>Cached Timestamps"]
        HasChanged["hasChanged()<br/>Comparison Logic"]
    end
    
    subgraph "Selective Processing"
        ChangedFiles["Changed Files Only<br/>--fast mode"]
        AllFiles["All Files<br/>Default mode"]
        SkipProcessing["Skip Unchanged<br/>Performance Optimization"]
    end
    
    subgraph "Quality Gates"
        LintPasses["All Lints Pass<br/>Rating 10/10"]
        ErrorFound["Errors Detected<br/>MODULES_TO_CHECK"]
        ExitSuccess["Exit 0<br/>Success"]
        ExitFailure["Exit 1<br/>Fix Required"]
    end
    
    FileModTime --> HasChanged
    Cache --> HasChanged
    HasChanged --> ChangedFiles
    HasChanged --> SkipProcessing
    ChangedFiles --> LintPasses
    AllFiles --> LintPasses
    LintPasses --> ExitSuccess
    LintPasses --> ErrorFound
    ErrorFound --> ExitFailure
```

Sources: [dev-tools/check_project.sh:49-58](), [dev-tools/check_project.sh:425-433]()

## Testing Infrastructure

EMBArk implements a multi-layered testing approach covering unit tests, integration tests, and functional validation.

### Test Framework Architecture

```mermaid
graph TB
    subgraph "Django Testing Framework"
        TestCase["django.test.TestCase<br/>Base Test Class"]
        TestDatabase["Test Database<br/>Isolated Environment"]
        Fixtures["Test Fixtures<br/>FirmwareAnalysis Models"]
    end
    
    subgraph "Log Reader Testing"
        LogReaderTest["TestLogreader<br/>test_logreader.py"]
        GoodLog["good-log<br/>Valid EMBA Output"]
        BadLog["fail-log<br/>Error Conditions"]
        PhaseValidation["Phase Progress<br/>Percentage Calculation"]
    end
    
    subgraph "Porter Testing"
        PorterTest["TestImport<br/>tests.py (disabled)"]
        ZipImport["LogZipFile Import<br/>result_read_in()"]
        CSVProcessing["CSV Data Processing<br/>f50_base_aggregator.csv"]
    end
    
    subgraph "Test Automation"
        TestScript["test.sh<br/>Environment Setup"]
        TestHelpers["helper_embark_*.sh<br/>Utility Functions"]
        DockerCleanup["Container Management<br/>Cleanup Scripts"]
    end
    
    TestCase --> LogReaderTest
    TestCase --> PorterTest
    TestDatabase --> Fixtures
    Fixtures --> LogReaderTest
    
    LogReaderTest --> GoodLog
    LogReaderTest --> BadLog
    LogReaderTest --> PhaseValidation
    
    PorterTest --> ZipImport
    PorterTest --> CSVProcessing
    
    TestScript --> TestHelpers
    TestScript --> DockerCleanup
```

Sources: [embark/embark/test_logreader.py:34-131](), [embark/porter/tests.py:1-74](), [dev-tools/test.sh:1-73]()

### EMBA Log Reader Testing

The `TestLogreader` class validates the core log processing functionality that tracks EMBA analysis progress:

**Phase Validation Logic:**
- Pre-checking Phase (`EMBA_P_PHASE`): 0-25% progress
- Testing Phase (`EMBA_S_PHASE`): 25-50% progress  
- Live Analysis (`EMBA_L_PHASE`): 50-75% progress
- Final Analysis (`EMBA_F_PHASE`): 75-100% progress

**Test Process:**
1. Creates isolated `FirmwareAnalysis` instance with UUID
2. Simulates EMBA log output line-by-line
3. Validates percentage calculations using `logreader_status_calc()`
4. Verifies file integrity through `filecmp.cmp()`

Sources: [embark/embark/test_logreader.py:65-118]()

## Development Environment Management

The development workflow integrates Docker containerization with Python virtual environments for consistent development experiences.

### Container and Environment Setup

```mermaid
graph TD
    subgraph "Environment Variables"
        DjangoSettings["DJANGO_SETTINGS_MODULE<br/>embark.settings.dev"]
        PythonPath["PYTHONPATH<br/>embark/ directories"]
        PipenvVenv["PIPENV_VENV_IN_PROJECT<br/>Local .venv"]
        EmbarkDebug["EMBARK_DEBUG<br/>Development Mode"]
    end
    
    subgraph "Docker Services"
        MySQLContainer["embark_db<br/>MySQL 8.0 Container"]
        RedisContainer["embark_redis<br/>Redis 5 Container"]
        NetworkBackend["embark_backend<br/>Docker Network"]
        NetworkFrontend["embark_frontend<br/>Docker Network"]
    end
    
    subgraph "Development Scripts"
        TestScript["test.sh<br/>Test Environment"]
        CleanScript["clean-setup.sh<br/>Environment Reset"]
        CheckScript["check_project.sh<br/>Quality Assurance"]
    end
    
    subgraph "Cleanup Operations"
        ContainerStop["Container Shutdown<br/>docker container stop"]
        NetworkRemoval["Network Cleanup<br/>docker network rm"]
        MigrationClean["Migration Reset<br/>find . -path '*/migrations/*.py'"]
        ProcessKill["Port Cleanup<br/>fuser -k 8001/tcp"]
    end
    
    DjangoSettings --> TestScript
    PythonPath --> TestScript
    PipenvVenv --> TestScript
    EmbarkDebug --> TestScript
    
    TestScript --> MySQLContainer
    TestScript --> RedisContainer
    
    CleanScript --> ContainerStop
    CleanScript --> NetworkRemoval
    CleanScript --> MigrationClean
    CleanScript --> ProcessKill
    
    CheckScript --> DjangoSettings
```

Sources: [dev-tools/test.sh:23-26](), [dev-tools/clean-setup.sh:14-87](), [dev-tools/check_project.sh:18-20]()

### Development Utilities

**Project Maintenance Scripts:**
- `clean-setup.sh`: Complete environment reset, removes Docker containers, networks, and migrations
- `test.sh`: Automated test environment setup with helper function imports
- `check_project.sh`: Comprehensive code quality validation with caching support

**Git Integration:**
- `.gitignore` excludes development artifacts: `.venv/`, `__pycache__/`, `emba_logs/`, `.last_checked`
- Migration files are ignored except `__init__.py` to prevent development database conflicts
- Docker volumes and temporary files are excluded from version control

Sources: [.gitignore:1-38](), [dev-tools/clean-setup.sh:72-86](), [dev-tools/test.sh:43-58]()

## Development Tool Integration

EMBArk integrates multiple development tools through configuration files and automated scripts to maintain consistent code quality across the entire codebase.

### Linter Exception Tracking

The quality assurance system includes exception tracking to monitor and manage necessary linter bypasses:

```mermaid
graph LR
    subgraph "Exception Detection"
        SearchPatterns["Search Patterns<br/>jshint ignore, pylint: disable"]
        FileTypes["Target Extensions<br/>.js, .py, .html, .sh"]
        FindCommand["find with grep<br/>Pattern Matching"]
    end
    
    subgraph "Tool-Specific Exceptions"
        JSHintExceptions["jshint ignore<br/>JavaScript bypasses"]
        PylintExceptions["pylint: disable<br/>Python rule bypasses"]
        ShellCheckExceptions["shellcheck disable<br/>Shell script bypasses"]
        BanditExceptions["nosec<br/>Security scan bypasses"]
        DjLintExceptions["djlint<br/>Template bypasses"]
    end
    
    subgraph "Exception Management"
        ExceptionArray["EXCEPTIONS_TO_CHECK_ARR<br/>Tracked Exceptions"]
        ReviewPrompt["Manual Review<br/>Developer Attention"]
        DocumentExceptions["Exception Documentation<br/>Justification Required"]
    end
    
    SearchPatterns --> FindCommand
    FileTypes --> FindCommand
    FindCommand --> JSHintExceptions
    FindCommand --> PylintExceptions
    FindCommand --> ShellCheckExceptions
    FindCommand --> BanditExceptions
    FindCommand --> DjLintExceptions
    
    JSHintExceptions --> ExceptionArray
    PylintExceptions --> ExceptionArray
    ShellCheckExceptions --> ExceptionArray
    BanditExceptions --> ExceptionArray
    DjLintExceptions --> ExceptionArray
    
    ExceptionArray --> ReviewPrompt
    ReviewPrompt --> DocumentExceptions
```

Sources: [dev-tools/check_project.sh:332-377](), [dev-tools/check_project.sh:408-424]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.jshintrc](.jshintrc)
- [dev-tools/check_project.sh](dev-tools/check_project.sh)
- [dev-tools/clean-setup.sh](dev-tools/clean-setup.sh)
- [export-DB.sh](export-DB.sh)
- [helper/wickStrictModeFail.sh](helper/wickStrictModeFail.sh)
- [import-DB.sh](import-DB.sh)
- [supervisor.sh](supervisor.sh)

</details>



This document covers the development environment setup, code quality tools, and maintenance scripts used for EMBArk development. It focuses on the toolchain for linting, testing, and project maintenance rather than runtime deployment.

For information about installation and deployment, see [Installation and Setup](#2.1). For testing frameworks, see [Testing Framework](#7.2). For CI/CD automation, see [CI/CD Pipeline](#7.3).

## Overview

The EMBArk development environment is built around a comprehensive code quality system that enforces standards across multiple programming languages and file types. The primary development environment uses Python with pipenv for dependency management, and includes automated tooling for maintaining code quality and project cleanliness.

## Development Tool Chain

```mermaid
graph TB
    subgraph "Code Quality Tools"
        checkProject["check_project.sh<br/>Main Quality Controller"]
        
        subgraph "Language Linters"
            pylint["pylint<br/>Python Code Analysis"]
            jshint["jshint<br/>JavaScript Validation"]
            shellcheck["shellcheck<br/>Shell Script Analysis"] 
            djlint["djlint<br/>Django Template Linting"]
        end
        
        subgraph "Style Checkers"
            pycodestyle["pycodestyle<br/>Python Style Guide"]
            bandit["bandit<br/>Security Vulnerability Scanner"]
            yamllint["yamllint<br/>YAML File Validation"]
        end
        
        subgraph "Configuration Validators"
            dockerCheck["Docker Compose Config Check"]
            djangoCheck["Django Settings Validation"]
            openapiCheck["OpenAPI Spec Linting"]
        end
    end
    
    subgraph "Project Maintenance"
        cleanSetup["clean-setup.sh<br/>Docker & Migration Cleanup"]
        supervisor["supervisor.sh<br/>Server Process Monitor"]
        importDB["import-DB.sh<br/>Database Import Utility"]
        exportDB["export-DB.sh<br/>Database Export Utility"]
    end
    
    subgraph "Development Environment"
        pipenv["Pipenv<br/>Python Environment Manager"]
        django["Django Development Server"]
        docker["Docker Services<br/>MySQL & Redis"]
    end
    
    checkProject --> pylint
    checkProject --> jshint
    checkProject --> shellcheck
    checkProject --> djlint
    checkProject --> pycodestyle
    checkProject --> bandit
    checkProject --> yamllint
    checkProject --> dockerCheck
    checkProject --> djangoCheck
    checkProject --> openapiCheck
    
    pipenv --> django
    pipenv --> pylint
    docker --> django
```

Sources: [dev-tools/check_project.sh:1-449](), [dev-tools/clean-setup.sh:1-87](), [supervisor.sh:1-29]()

## Code Quality System

The `check_project.sh` script serves as the central quality control system, implementing a comprehensive multi-language linting framework with caching capabilities for improved performance.

### Quality Check Process

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant CheckScript as "check_project.sh"
    participant Cache as "LAST_CHECKED_CACHE"
    participant Tools as "Linting Tools"
    participant Results as "Quality Results"
    
    Dev->>CheckScript: "Run quality checks"
    CheckScript->>Cache: "Load cached modification times"
    
    loop "For each file type"
        CheckScript->>Cache: "Check if file modified"
        alt "File changed or --fast not used"
            CheckScript->>Tools: "Run appropriate linter"
            Tools-->>CheckScript: "Return analysis results"
        else "File unchanged and cached"
            CheckScript->>CheckScript: "Skip analysis"
        end
    end
    
    CheckScript->>Results: "Aggregate all results"
    CheckScript->>Cache: "Update modification times"
    CheckScript->>Dev: "Display summary and exit code"
```

The main quality controller implements several key functions:

- **`hasChanged()`** - [dev-tools/check_project.sh:49-58]() - Compares file modification times against cached values for incremental checking
- **`check_tools()`** - [dev-tools/check_project.sh:61-73]() - Verifies all required linting tools are installed
- **`list_linter_exceptions()`** - [dev-tools/check_project.sh:332-377]() - Identifies and reports linter exception comments in code

Sources: [dev-tools/check_project.sh:35-58](), [dev-tools/check_project.sh:61-73]()

### Language-Specific Linters

| Language | Tool | Function | Configuration |
|----------|------|----------|--------------|
| Python | `pylint` | [pylinter():242-273]() | `.pylintrc` |
| Python | `pycodestyle` | [pycodestyle_check():185-213]() | `.pycodestylerc` |
| Python | `bandit` | [banditer():215-240]() | `.banditrc` |
| JavaScript | `jshint` | [jscheck():91-115]() | `.jshintrc` |
| Shell | `shellcheck` | [shellchecker():140-183]() | Built-in rules |
| HTML | `djlint` | [templatechecker():119-138]() | Default config |
| YAML | `yamllint` | [yamlchecker():302-317]() | Default config |
| Docker | `docker compose` | [dockerchecker():275-300]() | Compose validation |

The quality system enforces a rating requirement where Python code must achieve a pylint score of 10.0 to pass [dev-tools/check_project.sh:252-265]().

Sources: [.jshintrc:1-96](), [dev-tools/check_project.sh:242-273](), [dev-tools/check_project.sh:185-213]()

## Project Maintenance Scripts

### Docker Environment Management

The `clean-setup.sh` script provides comprehensive Docker environment cleanup:

```mermaid
graph LR
    subgraph "Docker Cleanup Process"
        Start["clean-setup.sh"] --> CheckImages["Identify Docker Images"]
        CheckImages --> RemoveNone["Remove <none> Images"]
        RemoveNone --> StopMySQL["Stop MySQL Container"]
        StopMySQL --> RemoveMySQL["Remove MySQL Image"]
        RemoveMySQL --> StopRedis["Stop Redis Container"] 
        StopRedis --> RemoveRedis["Remove Redis Image"]
        RemoveRedis --> NetworkCleanup["Remove Docker Networks"]
        NetworkCleanup --> MigrationCleanup["Clear Django Migrations"]
        MigrationCleanup --> PortCleanup["Kill Processes on Ports 8001/80/8080"]
        PortCleanup --> DatabaseCleanup["Remove embark_db Directory"]
    end
    
    subgraph "Target Resources"
        mysql_image["mysql:latest"]
        redis_image["redis:5"]
        networks["embark_dev<br/>embark_frontend<br/>embark_backend"]
        migrations["*/migrations/*.py"]
        database_dir["./embark_db"]
    end
    
    RemoveMySQL -.-> mysql_image
    RemoveRedis -.-> redis_image
    NetworkCleanup -.-> networks
    MigrationCleanup -.-> migrations
    DatabaseCleanup -.-> database_dir
```

Sources: [dev-tools/clean-setup.sh:18-87]()

### Database Management

Database backup and restore functionality is provided through dedicated scripts:

- **`export-DB.sh`** - [export-DB.sh:52-53]() - Creates timestamped backup archives of the `embark_db` directory
- **`import-DB.sh`** - [import-DB.sh:64-66]() - Extracts and restores database backups using rsync

Both scripts require root privileges and use the helper import system for shared functionality [export-DB.sh:23-39]().

### Process Supervision

The `supervisor.sh` script monitors Docker network connectivity and automatically restarts Docker services when network issues are detected:

```mermaid
stateDiagram-v2
    [*] --> CheckNetwork
    CheckNetwork --> NetworkOK : IP 172.22.0.1 found on embark_backend
    CheckNetwork --> RestartDocker : Network issue detected
    RestartDocker --> LogRestart : systemctl restart docker
    LogRestart --> CheckNetwork : sleep 2s
    NetworkOK --> CheckNetwork : sleep 2s
    
    note right of LogRestart
        Logs to /var/log/embark-supervisor.log
        with timestamp
    end note
```

Sources: [supervisor.sh:22-28]()

## Development Dependencies

### Python Environment

The development environment uses pipenv for Python dependency management with specific environment variables:

```bash
export DJANGO_SETTINGS_MODULE=embark.settings.dev
export PYTHONPATH="${PYTHONPATH}:${PWD}/embark/embark/:${PWD}/embark/"
export PIPENV_VENV_IN_PROJECT="True"
```

Key development commands executed through pipenv:
- `pipenv run python ./manage.py check` - Django configuration validation
- `pipenv run pylint --load-plugins pylint_django` - Python code analysis
- `pipenv run djlint` - Django template linting
- `pipenv run pycodestyle` - Python style checking

Sources: [dev-tools/check_project.sh:18-20](), [dev-tools/check_project.sh:79-85]()

### Required Development Tools

The development environment requires these external tools to be installed:

| Tool | Purpose | Installation Check |
|------|---------|-------------------|
| `jshint` | JavaScript linting | [check_tools():62-68]() |
| `shellcheck` | Shell script analysis | [check_tools():62-68]() |
| `pylint` | Python code analysis | [check_tools():62-68]() |
| `yamllint` | YAML file validation | [check_tools():62-68]() |
| `bandit` | Security vulnerability scanning | [banditer():217-222]() |
| `pycodestyle` | Python style guide enforcement | [pycodestyle_check():188-197]() |
| `spectral` | OpenAPI specification linting | [openapichecker():322]() |

Sources: [dev-tools/check_project.sh:62-68]()

## File Management and Git Configuration

### Ignored Files and Directories

The `.gitignore` configuration excludes development artifacts and temporary files:

```mermaid
graph TD
    subgraph "Excluded Categories"
        Python["Python Artifacts<br/>__pycache__/<br/>*.pyc"]
        Logs["Log Files<br/>*.log<br/>logs/<br/>emba_logs/"]
        Database["Database Files<br/>*.sqlite3<br/>embark_db/"]
        Environment["Environment Files<br/>.env<br/>.venv/"]
        Media["Media & Uploads<br/>media/**/*<br/>*.bin<br/>*.zip"]
        Development["Development Files<br/>.vscode/<br/>.tmp/<br/>.last_checked"]
        Certificates["SSL Certificates<br/>cert/"]
        Migrations["Django Migrations<br/>**/migrations/*.py"]
    end
    
    subgraph "Special Cases"
        KeepInit["Keep __init__.py<br/>!**/migrations/__init__.py"]
        TempDirs["Temporary Directories<br/>**/.tmp/<br/>**/*.tmp"]
    end
    
    Migrations --> KeepInit
    Development --> TempDirs
```

Notable exclusions include the cache file `.last_checked` used by the quality system for incremental checking [.gitignore:16]().

Sources: [.gitignore:1-38]()

### Copyright and Compliance

The development system includes automated copyright checking through `copy_right_check()` [dev-tools/check_project.sh:379-401](), which verifies that all shell scripts contain proper Siemens Energy AG copyright notices for the current year (2025).

Sources: [dev-tools/check_project.sh:379-401](), [dev-tools/check_project.sh:423]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev-tools/test.sh](dev-tools/test.sh)
- [embark/embark/test_logreader.py](embark/embark/test_logreader.py)
- [embark/porter/tests.py](embark/porter/tests.py)
- [test/logreader/fail-log](test/logreader/fail-log)
- [test/logreader/good-log](test/logreader/good-log)

</details>



## Purpose and Scope

The EMBArk testing framework provides automated validation of core system components, particularly the log processing pipeline and analysis workflow. The framework is built on Django's TestCase infrastructure and focuses on testing the integration between EMBArk and the EMBA firmware scanner, ensuring accurate progress tracking, log parsing, and data import functionality.

For information about development environment setup, see [Development Environment](#7.1). For CI/CD pipeline automation, see [CI/CD Pipeline](#7.3).

## Test Architecture Overview

The testing framework consists of three main components: unit tests for log processing, integration tests for data import, and development testing utilities.

```mermaid
graph TB
    subgraph "Test Execution Environment"
        DevScript["dev-tools/test.sh<br/>Development Test Runner"]
        Django["Django TestCase Framework<br/>unittest.TestCase"]
    end
    
    subgraph "Test Categories"
        LogTests["LogReader Tests<br/>test_logreader.py"]
        PorterTests["Porter Tests<br/>porter/tests.py"]
        IntegrationTests["Integration Tests<br/>EMBA Log Processing"]
    end
    
    subgraph "Test Data"
        GoodLog["test/logreader/good-log<br/>Valid EMBA Output"]
        FailLog["test/logreader/fail-log<br/>Failure Test Cases"]
        TestCSV["CSV Test Data<br/>f50_test.csv, f20_test.csv"]
    end
    
    subgraph "Testing Infrastructure"
        Database["Test Database<br/>FirmwareAnalysis Model"]
        FileSystem["Test File System<br/>EMBA_LOG_ROOT Structure"]
        EMBAIntegration["EMBA Module Detection<br/>get_emba_modules()"]
    end
    
    DevScript --> Django
    Django --> LogTests
    Django --> PorterTests
    
    LogTests --> GoodLog
    LogTests --> FailLog
    PorterTests --> TestCSV
    
    LogTests --> Database
    LogTests --> FileSystem
    LogTests --> EMBAIntegration
```

**Sources:** [embark/embark/test_logreader.py:1-131](), [dev-tools/test.sh:1-73](), [embark/porter/tests.py:1-74]()

## LogReader Testing System

The `TestLogreader` class provides comprehensive validation of the log processing pipeline that monitors EMBA analysis progress in real-time.

### Test Class Structure

```mermaid
graph TB
    subgraph "TestLogreader Class"
        Init["__init__()<br/>Test file setup"]
        SetUp["setUp()<br/>Database & filesystem preparation"]
        FileTest["file_test()<br/>Core log processing validation"]
        WriteLog["write_to_log()<br/>Log simulation"]
        TestMethod["test_logreader_with_files()<br/>Main test execution"]
    end
    
    subgraph "EMBA Integration"
        PhaseConstants["EMBA_P_PHASE<br/>EMBA_S_PHASE<br/>EMBA_L_PHASE<br/>EMBA_F_PHASE"]
        ModuleCounts["S_MODULE_CNT<br/>P_MODULE_CNT<br/>L_MODULE_CNT<br/>F_MODULE_CNT"]
        PhaseIdentify["LogReader.phase_identify()<br/>Progress calculation"]
    end
    
    subgraph "Test Validation"
        StatusCalc["logreader_status_calc()<br/>Progress percentage validation"]
        FileCompare["filecmp.cmp()<br/>Log file integrity verification"]
        Assertions["assertTrue()<br/>assertEqual()<br/>Progress bounds checking"]
    end
    
    Init --> SetUp
    SetUp --> FileTest
    FileTest --> WriteLog
    FileTest --> PhaseIdentify
    PhaseIdentify --> StatusCalc
    StatusCalc --> Assertions
    FileTest --> FileCompare
    TestMethod --> FileTest
```

**Sources:** [embark/embark/test_logreader.py:34-131]()

### Phase Progress Validation

The testing framework validates that EMBA analysis phases progress correctly and percentage calculations remain within expected bounds:

| Phase | Phase Identifier | Progress Range | Module Count Variable |
|-------|-----------------|----------------|----------------------|
| Pre-checking | `EMBA_P_PHASE` | 0-25% | `P_MODULE_CNT` |
| Testing | `EMBA_S_PHASE` | 25-50% | `S_MODULE_CNT` |
| Live Analysis | `EMBA_L_PHASE` | 50-75% | `L_MODULE_CNT` |
| Final Reporting | `EMBA_F_PHASE` | 75-100% | `F_MODULE_CNT` |

The progress calculation formula used in testing:
```
percentage = phase_number * (100 / EMBA_PHASE_CNT) + ((100 / EMBA_PHASE_CNT) / max_module) * module_count
```

**Sources:** [embark/embark/test_logreader.py:65-66](), [embark/embark/test_logreader.py:91-115]()

## Test Data and Log Parsing

The framework uses realistic EMBA log samples to validate parsing accuracy and progress tracking.

### Log Pattern Recognition

```mermaid
graph LR
    subgraph "Log Line Patterns"
        StatusPattern["STATUS_PATTERN<br/>r'\\[\\*\\]*'<br/>Module execution markers"]
        PhasePattern["PHASE_PATTERN<br/>r'\\[\\!\\]*'<br/>Phase transition markers"]
        ColorPattern["COLOR_PATTERN<br/>ANSI color code removal"]
    end
    
    subgraph "Log Processing Pipeline"
        LineRead["Read log line"]
        ColorStrip["Strip ANSI colors<br/>re.sub(COLOR_PATTERN)"]
        PatternMatch["Pattern matching<br/>STATUS or PHASE"]
        PhaseID["phase_identify()<br/>Extract progress info"]
    end
    
    subgraph "Validation Results"
        ModuleMsg["status_msg['module']<br/>Current module name"]
        PhaseMsg["status_msg['phase']<br/>Current phase info"]
        PercentCalc["Percentage calculation<br/>Progress bounds validation"]
    end
    
    LineRead --> ColorStrip
    ColorStrip --> PatternMatch
    PatternMatch --> PhaseID
    PhaseID --> ModuleMsg
    PhaseID --> PhaseMsg
    PhaseID --> PercentCalc
    
    StatusPattern -.-> PatternMatch
    PhasePattern -.-> PatternMatch
```

**Sources:** [embark/embark/test_logreader.py:22-24](), [embark/embark/test_logreader.py:76-88](), [test/logreader/good-log:1-120]()

## Test Environment Setup

The `dev-tools/test.sh` script provides automated test environment configuration and execution.

### Development Test Runner

```mermaid
graph TB
    subgraph "Environment Configuration"
        EnvVars["DJANGO_SETTINGS_MODULE=embark.settings.dev<br/>EMBARK_DEBUG=True<br/>PIPENV_VENV_IN_PROJECT=True"]
        Helper["import_helper()<br/>Load helper functions"]
        SyncEMBA["sync_emba_forward<br/>EMBA integration setup"]
    end
    
    subgraph "Docker Services Management"
        DockerStart["Start embark_db<br/>Start embark_redis"]
        DockerStop["docker container stop<br/>Container cleanup"]
        PortKill["fuser -k PORT/tcp<br/>Port cleanup"]
    end
    
    subgraph "Test Execution Flow"
        ScriptStart["test.sh execution"]
        Cleaner["cleaner() trap<br/>INT signal handling"]
        TestRun["Django test execution"]
    end
    
    ScriptStart --> EnvVars
    EnvVars --> Helper
    Helper --> SyncEMBA
    SyncEMBA --> TestRun
    
    TestRun --> DockerStart
    Cleaner --> DockerStop
    Cleaner --> PortKill
```

**Sources:** [dev-tools/test.sh:23-73]()

## Test Data Management

The framework creates isolated test environments with dedicated database entries and filesystem structures.

### Test Analysis Setup

The `setUp()` method in `TestLogreader` creates a complete test analysis environment:

```mermaid
graph TB
    subgraph "Database Setup"
        CreateAnalysis["FirmwareAnalysis.objects.create()<br/>UUID-based test analysis"]
        SetPaths["path_to_logs configuration<br/>EMBA_LOG_ROOT/{analysis_id}/emba_logs"]
        SaveAnalysis["analysis.save()<br/>Database persistence"]
    end
    
    subgraph "Filesystem Setup"
        CreateRoot["os.makedirs(EMBA_LOG_ROOT)<br/>Root log directory"]
        CreateAnalysisDir["mkdir(analysis_id)<br/>Analysis-specific directory"]
        CreateLogDir["mkdir(emba_logs)<br/>EMBA log directory structure"]
    end
    
    subgraph "EMBA Module Detection"
        GetModules["get_emba_modules(EMBA_ROOT)<br/>Module discovery"]
        CountModules["count_emba_modules()<br/>Phase module counting"]
        GlobalVars["S_MODULE_CNT, P_MODULE_CNT<br/>L_MODULE_CNT, F_MODULE_CNT"]
    end
    
    CreateAnalysis --> SetPaths
    SetPaths --> SaveAnalysis
    SaveAnalysis --> CreateRoot
    CreateRoot --> CreateAnalysisDir
    CreateAnalysisDir --> CreateLogDir
    
    GetModules --> CountModules
    CountModules --> GlobalVars
```

**Sources:** [embark/embark/test_logreader.py:42-63]()

## Porter Module Testing Infrastructure

The `porter/tests.py` file contains a comprehensive but currently commented-out testing framework for the data import functionality.

### Import Testing Framework

```mermaid
graph TB
    subgraph "Test Import Components (Commented)"
        TestImporter["test_importer()<br/>CSV data import validation"]
        TestZipImport["test_zip_import()<br/>ZIP file import testing"]
        SetUpData["setUpTestData()<br/>Test data preparation"]
    end
    
    subgraph "Test Data Files"
        TestLogZip["test-log.zip<br/>Complete EMBA log archive"]
        TestCSVs["f50_test.csv, f20_test.csv<br/>Vulnerability and base data"]
        TestJSON["f50_test.json<br/>Expected result validation"]
    end
    
    subgraph "Import Process Validation"
        ResultReadIn["result_read_in()<br/>Analysis result processing"]
        FileComparison["model_to_dict comparison<br/>Expected vs actual results"]
        WebInterface["HTTP POST to /import/save<br/>Web interface testing"]
    end
    
    SetUpData --> TestLogZip
    SetUpData --> TestCSVs
    SetUpData --> TestJSON
    
    TestImporter --> ResultReadIn
    TestImporter --> FileComparison
    TestZipImport --> WebInterface
```

**Sources:** [embark/porter/tests.py:23-74]()

## Test Execution and Validation

The testing framework employs multiple validation strategies to ensure system reliability.

### Validation Methods

| Test Type | Method | Purpose | Validation Criteria |
|-----------|--------|---------|-------------------|
| Progress Bounds | `assertTrue(0 <= percentage <= range)` | Phase progress accuracy | Percentage within expected phase range |
| File Integrity | `filecmp.cmp(original, generated)` | Log file consistency | Identical file content verification |
| Module Counting | `count_emba_modules()` | EMBA integration | Correct module enumeration |
| Phase Identification | `LogReader.phase_identify()` | Progress parsing | Accurate phase and module extraction |

### Test Patterns and Regular Expressions

The framework uses specific patterns to parse EMBA log output:

- **Status Pattern**: `r"\[\*\]*"` - Identifies module execution status lines
- **Phase Pattern**: `r"\[\!\]*"` - Identifies phase transition markers  
- **Color Pattern**: `'\033\\[([0-9]+)(;[0-9]+)*m'` - Strips ANSI color codes

**Sources:** [embark/embark/test_logreader.py:22-24](), [embark/embark/test_logreader.py:90-115]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/default-install.yml](.github/workflows/default-install.yml)
- [.github/workflows/django-tests.yml](.github/workflows/django-tests.yml)
- [.github/workflows/install-test-onpush.yml](.github/workflows/install-test-onpush.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/server-tests.yml](.github/workflows/server-tests.yml)
- [.github/workflows/shellcheck.yml](.github/workflows/shellcheck.yml)

</details>



The CI/CD pipeline provides automated testing, code quality assurance, and deployment validation for EMBArk through GitHub Actions workflows. This system ensures code reliability, security, and proper functionality across different installation scenarios before changes are merged or deployed.

For information about development environment setup and testing frameworks, see [Development Environment](#7.1) and [Testing Framework](#7.2).

## Workflow Architecture

EMBArk implements a comprehensive CI/CD pipeline using multiple GitHub Actions workflows that handle different aspects of quality assurance and testing:

```mermaid
graph TB
    subgraph "Code Quality"
        lint["lint.yml<br/>Code Quality & Standards"]
        shellcheck["shellcheck.yml<br/>Shell Script Analysis"]
        codeql["codeql-analysis.yml<br/>Security Analysis"]
    end
    
    subgraph "Testing Workflows"
        djangotest["django-tests.yml<br/>Unit & Integration Tests"]
        servertest["server-tests.yml<br/>Full Server Tests"]
    end
    
    subgraph "Installation Testing"
        defaultinstall["default-install.yml<br/>Production Install Test"]
        devtest["install-test-onpush.yml<br/>Dev Build Validation"]
    end
    
    subgraph "Triggers"
        push["Push Events"]
        pr["Pull Requests"] 
        schedule["Scheduled Runs"]
        manual["Manual Dispatch"]
    end
    
    subgraph "Shared Infrastructure"
        cache["Docker Image Cache<br/>Pipenv Cache"]
        python["Python 3.12 Setup"]
        deps["Dependency Installation"]
    end
    
    push --> lint
    push --> djangotest
    push --> devtest
    push --> shellcheck
    push --> codeql
    
    pr --> lint
    pr --> shellcheck
    pr --> codeql
    pr --> servertest
    
    schedule --> defaultinstall
    schedule --> codeql
    
    manual --> lint
    manual --> codeql
    manual --> shellcheck
    
    lint --> cache
    djangotest --> cache
    servertest --> cache
    defaultinstall --> cache
    devtest --> cache
    
    cache --> python
    python --> deps
```

Sources: [.github/workflows/lint.yml](), [.github/workflows/django-tests.yml](), [.github/workflows/default-install.yml](), [.github/workflows/install-test-onpush.yml](), [.github/workflows/server-tests.yml](), [.github/workflows/codeql-analysis.yml](), [.github/workflows/shellcheck.yml]()

## Code Quality Pipeline

The primary code quality workflow is implemented in `lint.yml`, which runs comprehensive linting and style checks across the entire codebase:

### Linting Tools and Standards

| Tool | Purpose | Files Checked |
|------|---------|---------------|
| `pycodestyle` | Python PEP 8 compliance | Python files |
| `bandit` | Security vulnerability detection | Python files |  
| `pylint` | Code quality and error detection | Python files |
| `yamllint` | YAML file syntax validation | YAML configuration files |
| `shellcheck` | Shell script analysis | Shell scripts |
| `jshint` | JavaScript code quality | JavaScript files |
| `@stoplight/spectral-cli` | API specification validation | OpenAPI specs |

The workflow installs these dependencies and executes the comprehensive check script:

- **Execution**: [`./dev-tools/check_project.sh`](.github/workflows/lint.yml:58-59)()
- **Environment Setup**: [.github/workflows/lint.yml:60-77]()
- **Python Setup**: Uses Python 3.12 with Pipenv for dependency management

### Environment Configuration

The linting workflow configures a complete Django environment for testing:

```bash
DJANGO_SECRET_KEY: $(python3 -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())')
DATABASE_NAME: "embark"
DATABASE_USER: "embark" 
DATABASE_PASSWORD: "embark"
```

Sources: [.github/workflows/lint.yml:24-29](), [.github/workflows/lint.yml:57-78]()

## Testing Pipeline

### Django Unit Tests

The `django-tests.yml` workflow provides comprehensive testing of Django components:

```mermaid
graph LR
    subgraph "Test Preparation"
        checkout["Checkout Code"]
        cache["Restore Docker/Pipenv Cache"]
        python["Setup Python 3.12"]
        deps["Install Dependencies"]
    end
    
    subgraph "Environment Setup"
        links["Create Python Symlinks"]
        install["Run installer.sh -sF"]
        docker["Start Docker Services"]
        migrate["Django Migrations"]
    end
    
    subgraph "Test Execution"
        unittest["pipenv run python manage.py test"]
    end
    
    checkout --> cache
    cache --> python
    python --> deps
    deps --> links
    links --> install
    install --> docker
    docker --> migrate
    migrate --> unittest
```

**Key Components:**
- **Installation**: [`sudo ./installer.sh -sF`](.github/workflows/django-tests.yml:64)() - Silent install with forced overwrite
- **Migrations**: Creates migrations for all Django apps: `users`, `uploader`, `reporter`, `dashboard`, `porter`, `workers`, `settings`
- **Test Runner**: [`sudo pipenv run python manage.py test`](.github/workflows/django-tests.yml:83)()

### Server Integration Tests

The `server-tests.yml` workflow runs on pull requests to the main branch and executes full server functionality tests:

- **Trigger**: Pull requests to `main` branch only for repository owner
- **Test Script**: [`sudo ./dev-tools/test.sh`](.github/workflows/server-tests.yml:89)()
- **Retry Logic**: Uses `Wandalen/wretry.action` with 3 attempt limit for reliability

Sources: [.github/workflows/django-tests.yml:63-83](), [.github/workflows/server-tests.yml:86-90]()

## Installation Testing

### Production Installation Validation

The `default-install.yml` workflow runs daily to ensure the production installation process remains functional:

```mermaid
graph TB
    subgraph "Daily Validation"
        schedule["Cron: '0 0 * * *'<br/>Daily at Midnight"]
        owner["Repository Owner Check<br/>e-m-b-a only"]
    end
    
    subgraph "System Preparation"
        freespace["Free Disk Space<br/>Remove Android, .NET, etc."]
        cache["Restore Cached Images"]
        python["Python 3.12 Setup"]
    end
    
    subgraph "Installation Test"
        install["installer.sh -sd<br/>Silent + Default mode"]
        download["Download Test Binary<br/>DIR-300 firmware"]
        validate["Run Default Tests"]
    end
    
    schedule --> owner
    owner --> freespace
    freespace --> cache
    cache --> python
    python --> install
    install --> download
    download --> validate
```

**Disk Space Management**: Uses `jlumbroso/free-disk-space@main` to clear Android, .NET, Haskell toolchains and swap storage before installation.

**Test Binary**: Downloads D-Link DIR-300 firmware for validation: [`wget https://ftp.dlink.de/dir/dir-300/archive/driver_software/DIR-300_fw_revb_214b01_ALL_de_20130206.zip`](.github/workflows/default-install.yml:98)()

### Development Build Testing

The `install-test-onpush.yml` workflow validates development builds on every push for non-owner repositories:

- **Repository Filter**: Only runs when `github.repository_owner != 'e-m-b-a'`
- **Installation Mode**: [`sudo ./installer.sh -sF`](.github/workflows/install-test-onpush.yml:78)() - Silent with force
- **Timeout**: 60-minute limit for complete installation testing

Sources: [.github/workflows/default-install.yml:4-5](), [.github/workflows/default-install.yml:84-101](), [.github/workflows/install-test-onpush.yml:8-9](), [.github/workflows/install-test-onpush.yml:77-85]()

## Security and Static Analysis

### CodeQL Security Analysis

The `codeql-analysis.yml` workflow provides automated security vulnerability detection:

**Language Coverage:**
- **JavaScript**: Frontend code analysis
- **Python**: Backend Django application analysis

**Execution Schedule:**
- **Push/PR Events**: Real-time security scanning
- **Weekly Schedule**: [`cron: '37 11 * * 6'`](.github/workflows/codeql-analysis.yml:24)() - Saturdays at 11:37
- **Manual Dispatch**: On-demand security analysis

**Configuration**: Uses custom CodeQL configuration from [`./codeql-config.yml`](.github/workflows/codeql-analysis.yml:52)()

### Shell Script Analysis

The `shellcheck.yml` workflow provides comprehensive shell script validation using `ludeeus/action-shellcheck@master`:

- **Trigger**: All pushes and pull requests to any branch
- **Coverage**: Validates all shell scripts in the repository
- **Integration**: Works with the main linting pipeline

Sources: [.github/workflows/codeql-analysis.yml:35-52](), [.github/workflows/shellcheck.yml:28-29]()

## Caching and Optimization

The CI/CD pipeline implements comprehensive caching strategies to optimize build times and resource usage:

### Docker Image Caching

All workflows that use Docker implement image caching:

```yaml
- name: Restore cached Docker images
  id: docker-cache-restore
  uses: actions/cache@v3
  with:
    path: docker-cache/images.tar
    key: embark-docker-images-${{ hashFiles('docker-compose.yml') }}
```

**Cache Strategy:**
- **Key**: Based on `docker-compose.yml` hash
- **Storage**: TAR archive format in `docker-cache/images.tar`
- **Population**: Saves images from `docker-compose.yml` if cache miss

### Python Environment Caching

Pipenv virtual environments are cached across all workflows:

```yaml
- name: Restore Pipenv cache
  id: pipenv-cache
  uses: actions/cache@v3
  with:
    path: .venv
    key: pipenv-${{ hashFiles('Pipfile.lock') }}
```

**Dependency Installation:**
- **Retry Logic**: Uses `Wandalen/wretry.action@master` with 3 attempts
- **Cache Hit**: Skips installation if cache exists
- **Deployment**: [`pipenv install --deploy --ignore-pipfile --dev`]()

### Python Symlink Management

All workflows create consistent Python symlinks for sudo operations:

```bash
sudo ln -sf $(which python) /usr/local/bin/python
sudo ln -sf $(which python) /usr/local/bin/python3  
sudo ln -sf $(which pip) /usr/local/bin/pip
sudo ln -sf $(which pipenv) /usr/local/bin/pipenv
```

Sources: [.github/workflows/django-tests.yml:13-23](), [.github/workflows/django-tests.yml:36-49](), [.github/workflows/django-tests.yml:56-61]()

## Deployment Flow

The complete CI/CD pipeline coordinates multiple validation stages before code changes are accepted:

```mermaid
flowchart TD
    subgraph "Code Submission"
        push["git push"]
        pr["Pull Request"]
    end
    
    subgraph "Immediate Validation"
        lint_check["Lint & Code Quality<br/>pycodestyle, pylint, bandit"]
        shell_check["Shell Script Analysis<br/>shellcheck"]
        security_scan["Security Analysis<br/>CodeQL"]
    end
    
    subgraph "Testing Phase"
        unit_tests["Django Unit Tests<br/>manage.py test"]
        dev_install["Development Install<br/>installer.sh -sF"]
    end
    
    subgraph "Integration Testing"
        pr_tests["PR Server Tests<br/>dev-tools/test.sh"]
        full_install["Full Installation Test<br/>installer.sh -sd"]
    end
    
    subgraph "Deployment Gates"
        all_pass["All Checks Pass"]
        merge_ready["Ready for Merge"]
    end
    
    push --> lint_check
    push --> shell_check
    push --> security_scan
    push --> unit_tests
    push --> dev_install
    
    pr --> lint_check
    pr --> shell_check  
    pr --> security_scan
    pr --> pr_tests
    
    lint_check --> all_pass
    shell_check --> all_pass
    security_scan --> all_pass
    unit_tests --> all_pass
    dev_install --> all_pass
    pr_tests --> all_pass
    
    all_pass --> merge_ready
    
    subgraph "Scheduled Validation"
        daily_install["Daily: Production Install<br/>default-install.yml"]
        weekly_security["Weekly: CodeQL Scan"]
    end
```

**Quality Gates:**
- **Code Quality**: All linting tools must pass
- **Security**: No security vulnerabilities detected
- **Functionality**: Unit tests and installation tests must succeed
- **Integration**: Full server functionality validated for PRs

**Automated Scheduling:**
- **Daily**: Production installation validation at midnight
- **Weekly**: Comprehensive security analysis on Saturdays

Sources: [.github/workflows/lint.yml:5-14](), [.github/workflows/django-tests.yml:3](), [.github/workflows/server-tests.yml:4-6](), [.github/workflows/default-install.yml:4-5](), [.github/workflows/codeql-analysis.yml:14-24]()