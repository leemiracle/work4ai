<!-- source: DeepWiki mcp.deepwiki.com · repo iLearn-Lab/NovelClaw · page 2 Getting Started and Deployment · fetched 2026-11-12 -->

# Getting Started and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- DEPLOYMENT.md
- DOCKER_DEPLOYMENT.md
- RUN_LOCAL_WEB.md
- docs/DEPLOYMENT.zh-CN.md
- docs/LOCAL_RUN.zh-CN.md

</details>



This page provides a high-level overview of how to set up and run the NovelClaw ecosystem. NovelClaw consists of three primary services that must be configured and executed to provide the full long-form fiction writing experience.

## Deployment Architecture Overview

The system is designed to run as a distributed set of services, communicating via HTTP and sharing a common filesystem structure for runs and data persistence.

### Service Topology
NovelClaw operates across three distinct ports:
*   **Auth Portal (Port 8010):** The public entry point for mode selection [RUN_LOCAL_WEB.md:53]().
*   **MultiAgent (Port 8011):** An optional rapid ideation workspace [RUN_LOCAL_WEB.md:54]().
*   **NovelClaw (Port 8012):** The main writing workspace and workflow engine [RUN_LOCAL_WEB.md:55]().

### Code-to-System Mapping
The following diagram illustrates how the conceptual services map to specific code entities and deployment artifacts.

**Service Entity Mapping**
```mermaid
graph TD
    subgraph "Public Entry"
        A["Auth Portal"] -->|"port 8010"| AP["apps/auth-portal"]
    end

    subgraph "Workspaces"
        B["MultiAgent"] -->|"port 8011"| MA["apps/multiagent"]
        C["NovelClaw"] -->|"port 8012"| NC["apps/novelclaw"]
    end

    subgraph "Shared Resources"
        VENV[".venv-shared"]
        ENV[".env files"]
        RUNS["apps/novelclaw/local_web_portal/runs"]
    end

    AP -.-> VENV
    MA -.-> VENV
    NC -.-> VENV
    
    NC --> RUNS
```
Sources: [RUN_LOCAL_WEB.md:26-29](), [DOCKER_DEPLOYMENT.md:75-79](), [DEPLOYMENT.md:7-9]()

---

## Local Development Setup

For developers looking to run NovelClaw on a local machine, the project provides automated scripts to handle environment preparation and service orchestration.

The recommended local path involves starting all three services and accessing the system via the Auth Portal [RUN_LOCAL_WEB.md:9-16](). Key components of the local setup include:
*   **Shared Virtual Environment:** A single `.venv-shared` is used across all services to simplify dependency management [RUN_LOCAL_WEB.md:28]().
*   **Automated Bootstrapping:** The `START_LOCAL.bat` script automates environment variable creation from safe defaults and starts the listeners [RUN_LOCAL_WEB.md:20-30]().
*   **Manual Control:** Granular control is available via PowerShell scripts in the `scripts/` directory for environment setup and service management [RUN_LOCAL_WEB.md:37-43]().

For a step-by-step guide on environment variables and Python requirements, see **[Local Development Setup](#2.1)**.

---

## Docker Deployment

NovelClaw supports containerized deployment using Docker and Docker Compose, which encapsulates the multi-service architecture into a single command.

### Container Strategy
The Docker configuration maps local directories to container volumes to ensure data persistence for SQLite databases and generated manuscript artifacts [DOCKER_DEPLOYMENT.md:73-80]().

**Docker Component Interaction**
```mermaid
graph LR
    subgraph "Docker Host"
        DC["docker-compose.yml"]
        ENV[".env files"]
    end

    subgraph "Containers"
        NC_CONT["novelclaw-workspace"]
        MA_CONT["multiagent-workspace"]
        AP_CONT["auth-portal-workspace"]
    end

    subgraph "Volumes"
        DB_VOL["/data (SQLite)"]
        RUN_VOL["/runs (Artifacts)"]
    end

    DC --> NC_CONT
    DC --> MA_CONT
    DC --> AP_CONT
    
    NC_CONT --> DB_VOL
    NC_CONT --> RUN_VOL
    MA_CONT --> DB_VOL
```
Sources: [DOCKER_DEPLOYMENT.md:30-38](), [DOCKER_DEPLOYMENT.md:73-80](), [DOCKER_DEPLOYMENT.md:104-105]()

For details on Dockerfile structure and compose configurations, see **[Docker Deployment](#2.2)**.

---

## Production Deployment (Bare Metal)

For production environments, the system is typically deployed using a reverse proxy and systemd service managers.

### Deployment Components
*   **Nginx:** Acts as the primary ingress, routing traffic to the appropriate service based on URL paths (e.g., `/claw/` to port 8012) [DEPLOYMENT.md:109-114]().
*   **Systemd:** Manages the lifecycle of the three Python processes, ensuring they restart on failure and load the correct environment variables from `/etc/novelclaw/` [DEPLOYMENT.md:39-44]().
*   **File Layout:** The standard production layout places code in `/opt/novelclaw` and configuration in `/etc/novelclaw` [DEPLOYMENT.md:25-37]().

For Nginx configuration templates and systemd unit files, see **[Docker Deployment](#2.2)** (which also covers production infrastructure references).

Sources: [DEPLOYMENT.md:13-22](), [DEPLOYMENT.md:88-99](), [DEPLOYMENT.md:103-114]()

---

