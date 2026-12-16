<!-- source: DeepWiki mcp.deepwiki.com · repo sansan0/TrendRadar · page 6 Deployment Options · fetched 2026-11-13 -->

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/crawler.yml](.github/workflows/crawler.yml)
- [README.md](README.md)
- [docker/.env](docker/.env)
- [docker/docker-compose-build.yml](docker/docker-compose-build.yml)
- [docker/docker-compose.yml](docker/docker-compose.yml)

</details>



This document provides a high-level overview of the three deployment methods supported by TrendRadar and explains how the system selects storage backends based on the detected environment. 

This is a parent page. For detailed, step-by-step setup instructions, please refer to the respective child pages:
- For GitHub Actions, see [GitHub Actions Deployment](#6.1)
- For Docker, see [Docker Deployment](#6.2)
- For local python environments, see [Local Python Deployment](#6.3)

For feature configuration after deployment, see [Main Configuration (config.yaml)](#2.2). For container management, see [Container Management](#7).

---

## Deployment Architecture Overview

TrendRadar supports three distinct deployment strategies optimized for different user requirements, ranging from zero-infrastructure cloud execution to fully self-hosted Docker containers and local development environments.

**Deployment Methods Overview**

```mermaid
graph TB
    subgraph "Deployment Methods"
        GHA["GitHub Actions<br/>Cloud Execution"]
        Docker["Docker<br/>Containerized"]
        Local["Local Python<br/>Direct Execution"]
    end
    
    subgraph "Auto Storage Selection"
        Detection["Environment Detection<br/>StorageManager.__init__"]
        Remote["RemoteStorage<br/>S3-compatible"]
        LocalStore["LocalStorage<br/>SQLite"]
    end
    
    subgraph "Configuration Sources"
        Secrets["GitHub Secrets"]
        EnvFile[".env File"]
        ConfigYAML["config/config.yaml"]
    end
    
    subgraph "Scheduling"
        Cron1["GitHub Actions<br/>cron schedule"]
        Supercronic["supercronic<br/>in container"]
        Manual["Manual/Cron<br/>on host"]
    end
    
    GHA --> Detection
    Docker --> Detection
    Local --> Detection
    
    Detection -->|"S3 credentials<br/>present"| Remote
    Detection -->|"No S3 config<br/>or local preferred"| LocalStore
    
    GHA --> Secrets
    Docker --> EnvFile
    Local --> ConfigYAML
    
    Secrets --> ConfigYAML
    EnvFile --> ConfigYAML
    
    GHA --> Cron1
    Docker --> Supercronic
    Local --> Manual
```

Sources: [.github/workflows/crawler.yml:136-170](), [docker/docker-compose.yml:10-15]()

---

## Deployment Method Comparison

The choice of deployment method depends on your infrastructure availability, desired uptime, and maintenance preferences.

| Aspect | GitHub Actions | Docker | Local Python |
|--------|---------------|--------|--------------|
| **Hosting** | GitHub cloud runners | Container on own infrastructure | Direct on host OS |
| **Storage** | Remote S3 mandatory | Local SQLite (default) | Local SQLite (default) |
| **Scheduling** | GitHub cron syntax | supercronic in container | Host cron or manual |
| **Configuration** | GitHub Secrets + config.yaml | .env file + config.yaml | config.yaml only |
| **Trial Mode** | Yes (7-day check-in) | No | No |
| **Network** | GitHub IP addresses | Container network | Host network |
| **Best For** | No infrastructure, automated | Always-on server/NAS | Development, testing |
| **Persistence** | Remote cloud storage | Docker volumes | Local filesystem |
| **Port Exposure** | N/A | 8080 (web), 3333 (MCP) | As configured |

Sources: [.github/workflows/crawler.yml:6-27](), [docker/docker-compose.yml:7-8](), [docker/.env:92-97]()

---

## Storage Backend Auto-Selection

TrendRadar features automatic storage backend selection depending on whether it runs in a cloud CI environment or a local/container setup.

**Storage Selection Flow**

```mermaid
flowchart TD
    Start["StorageManager Initialization"]
    
    CheckEnv{"GITHUB_ACTIONS<br/>environment variable?"}
    CheckS3{"S3 credentials<br/>configured?"}
    
    UseRemote["RemoteStorage<br/>S3 Backend"]
    UseLocal["LocalStorage<br/>SQLite Backend"]
    
    GHAPath["GitHub Actions Path"]
    DockerLocalPath["Docker/Local Path"]
    
    Start --> CheckEnv
    
    CheckEnv -->|"True"| GHAPath
    CheckEnv -->|"False"| DockerLocalPath
    
    GHAPath --> CheckS3
    CheckS3 -->|"All present:<br/>S3_BUCKET_NAME<br/>S3_ACCESS_KEY_ID<br/>S3_SECRET_ACCESS_KEY<br/>S3_ENDPOINT_URL"| UseRemote
    CheckS3 -->|"Missing any"| UseLocal
    
    DockerLocalPath --> UseLocal
    
    UseRemote --> End["Backend Selected"]
    UseLocal --> End
```

Sources: [.github/workflows/crawler.yml:163-170](), [docker/docker-compose.yml:47-52]()

---

## Configuration Hierarchy

Each deployment mechanism merges configuration layers differently:

*   **GitHub Actions**: Uses GitHub Secrets [.github/workflows/crawler.yml:138-168]() combined with `config/config.yaml`.
*   **Docker**: Reads from `docker/.env` [docker/.env:1-97](), `docker-compose.yml` environment blocks [docker/docker-compose.yml:14-56](), and the mounted `config/config.yaml` [docker/docker-compose.yml:11]().
*   **Local Python**: Directly consumes host environment variables and `config/config.yaml`.

Sources: [.github/workflows/crawler.yml:131-134](), [docker/docker-compose.yml:10-12](), [docker/.env:7-97]()

---

## Prerequisites by Deployment Method

### GitHub Actions Deployment
For details, see [GitHub Actions Deployment](#6.1).
- Requires a free GitHub account and an S3-compatible storage service for persistent historical data.
- Relies on GitHub Secrets for configuration [.github/workflows/crawler.yml:138-168]().
- Includes a trial mode requiring manual "Check In" actions every 7 days [.github/workflows/crawler.yml:6-13]().

### Docker Deployment
For details, see [Docker Deployment](#6.2).
- Requires Docker and Docker Compose installed on a host or NAS.
- Utilizes pre-built container images `wantcat/trendradar` and `wantcat/trendradar-mcp` [docker/docker-compose.yml:3,59]().
- Mounts local configuration and output volumes [docker/docker-compose.yml:11-12]().

### Local Python Deployment
For details, see [Local Python Deployment](#6.3).
- Requires Python 3.12+ [docker/Dockerfile:1]() and `uv` package manager [.github/workflows/crawler.yml:122]().
- Executed directly via `python -m trendradar` [.github/workflows/crawler.yml:170]().

Sources: [.github/workflows/crawler.yml:6-13](), [.github/workflows/crawler.yml:122-170](), [docker/docker-compose.yml:3-59]()

---

## Execution Modes and Scheduling

**Scheduling Comparison**

```mermaid
graph TB
    subgraph "GitHub Actions Scheduling"
        GHACron["cron: '33 * * * *'<br/>.github/workflows/crawler.yml"]
        GHAManual["workflow_dispatch<br/>manual trigger"]
        GHAExpiry["Trial Mode Check<br/>7-day cycle"]
    end
    
    subgraph "Docker Scheduling"
        DockerCron["CRON_SCHEDULE<br/>env variable"]
        Supercronic["supercronic process<br/>in container"]
        DockerOnce["RUN_MODE=once<br/>single execution"]
    end
    
    subgraph "Local Scheduling"
        LocalManual["python -m trendradar<br/>manual run"]
    end
    
    GHACron --> GHAExpiry
    GHAManual --> GHAExpiry
    DockerCron --> Supercronic
```

Sources: [.github/workflows/crawler.yml:38-40](), [docker/.env:93-97](), [docker/Dockerfile:7-51]()

---

