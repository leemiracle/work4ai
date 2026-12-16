<!-- source: DeepWiki mcp.deepwiki.com · repo e-m-b-a/embark · page 2 Getting Started · fetched 2026-11-16 -->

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

