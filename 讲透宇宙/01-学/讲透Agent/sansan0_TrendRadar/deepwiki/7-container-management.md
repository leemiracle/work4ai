<!-- source: DeepWiki mcp.deepwiki.com · repo sansan0/TrendRadar · page 7 Container Management · fetched 2026-11-13 -->

# Container Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/entrypoint.sh](docker/entrypoint.sh)
- [docker/manage.py](docker/manage.py)

</details>



This document covers advanced Docker configuration, build processes, and container lifecycle management for TrendRadar. It provides a high-level overview of the Docker services architecture, runtime scheduling via Supercronic, management utilities, and multi-architecture image builds. 

---

## 7.1 Docker Services and Orchestration

TrendRadar's containerized architecture consists of two primary services: `trendradar` (handling news crawling, analysis, and report generation) and `trendradar-mcp` (providing the Model Context Protocol server for interactive AI querying). Both services utilize strict volume mounts for read-only configurations and persistent output directories.

For details, see [Docker Services and Orchestration](#7.1).

```mermaid
graph TB
    subgraph "Host System"
        HostConfig["config/"]
        HostOutput["output/"]
    end
    
    subgraph "trendradar container"
        Entrypoint["/entrypoint.sh"]
        Supercronic["supercronic (PID 1)"]
        PythonApp["python -m trendradar"]
        ManagePy["manage.py start_webserver"]
        
        Entrypoint --> Supercronic
        Supercronic --> PythonApp
        Entrypoint --> ManagePy
    end
    
    subgraph "trendradar-mcp container"
        MCPServer["python -m mcp_server.server"]
    end
    
    HostConfig -->|"/app/config:ro"| Entrypoint
    HostConfig -->|"/app/config:ro"| MCPServer
    PythonApp -->|"LocalStorageBackend"| HostOutput
    MCPServer -->|"sqlite3"| HostOutput
```

Sources: [docker/Dockerfile:1-81](), [docker/entrypoint.sh:1-52]()

---

## 7.2 Container Lifecycle and Management

The container runtime is governed by `/entrypoint.sh`, which evaluates the `RUN_MODE` environment variable (`cron` or `once`) [docker/entrypoint.sh:10-15](). In `cron` mode, the script validates the `CRON_SCHEDULE` expression [docker/entrypoint.sh:17-21](), generates a temporary crontab [docker/entrypoint.sh:24](), launches the internal web server via `manage.py` [docker/entrypoint.sh:40-42](), and executes `supercronic` as PID 1 to maintain proper signal handling [docker/entrypoint.sh:45-47](). The `manage.py` utility further provides diagnostics, cron expression parsing, and server control [docker/manage.py:1-115]().

For details, see [Container Lifecycle and Management](#7.2).

```mermaid
graph LR
    Start["Container Startup"] --> CheckMode{"RUN_MODE?"}
    CheckMode -->|"once"| RunOnce["python -m trendradar"]
    CheckMode -->|"cron"| ValidateCron["Validate CRON_SCHEDULE"]
    ValidateCron --> GenCron["Generate /tmp/crontab"]
    GenCron --> StartWeb["manage.py start_webserver"]
    StartWeb --> StartSupercronic["exec supercronic"]
```

Sources: [docker/entrypoint.sh:1-52](), [docker/manage.py:1-115]()

---

## 7.3 Building Custom Images

TrendRadar images are built using multi-stage-like optimization patterns with `uv` for ultra-fast dependency resolution and layer caching [docker/Dockerfile:53-65](). The build process leverages Docker Buildx and QEMU within GitHub Actions workflows to support multi-architecture deployments (`linux/amd64` and `linux/arm64`) [.github/workflows/docker.yml:35-73]().

For details, see [Building Custom Images](#7.3).

```mermaid
graph LR
    Dockerfile["docker/Dockerfile"] --> TargetArch["Extract TARGETARCH"]
    TargetArch --> SupercronicInstall["Download Architecture-specific Supercronic"]
    SupercronicInstall --> UVInstall["Copy uv & Sync Dependencies"]
    UVInstall --> BuildImage["Build Final Image (amd64/arm64)"]
```

Sources: [docker/Dockerfile:1-81](), [.github/workflows/docker.yml:1-134]()

---

