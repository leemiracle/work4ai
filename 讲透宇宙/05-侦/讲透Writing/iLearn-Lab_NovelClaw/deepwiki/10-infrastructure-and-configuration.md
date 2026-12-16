<!-- source: DeepWiki mcp.deepwiki.com · repo iLearn-Lab/NovelClaw · page 10 Infrastructure and Configuration · fetched 2026-11-12 -->

# Infrastructure and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- DOCKER_DEPLOYMENT.md

</details>



This section provides a high-level overview of the NovelClaw infrastructure layer. The system is designed as a distributed three-service architecture that can be deployed via Docker, systemd, or local scripts. It utilizes a centralized configuration strategy based on environment variables and maintains data persistence through a structured filesystem layout.

## System Topology and Service Orchestration

NovelClaw operates across three primary services, typically coordinated via a reverse proxy or Docker Compose. Each service runs on a dedicated port and manages its own runtime environment while sharing a common configuration philosophy.

| Service | Default Port | Role |
| :--- | :--- | :--- |
| **Auth Portal** | `8010` | Public gateway for mode selection and user authentication. |
| **MultiAgent** | `8011` | Rapid ideation workspace using a subprocess-based execution model. |
| **NovelClaw** | `8012` | Core long-form writing workspace with the OpenClaw ReAct loop. |

### Code-to-Infrastructure Mapping
The following diagram illustrates how infrastructure components map to specific service entry points and configuration files.

**Infrastructure Entity Mapping**
```mermaid
graph TD
    subgraph "Public Space"
        Nginx["Nginx (infra/nginx/novelclaw.current.conf)"]
    end

    subgraph "Service Space (Systemd/Docker)"
        Portal["Auth Portal (:8010)"]
        Multi["MultiAgent (:8011)"]
        NC["NovelClaw (:8012)"]
    end

    subgraph "Config Space (Code Entities)"
        EnvPortal[".env.auth-portal"]
        EnvMulti[".env.multiagent"]
        EnvNC[".env.novelclaw"]
        ConfigClass["apps/novelclaw/config.py:Config"]
    end

    Nginx -->|Proxy Pass| Portal
    Nginx -->|Proxy Pass| Multi
    Nginx -->|Proxy Pass| NC

    Portal -.->|Reads| EnvPortal
    Multi -.->|Reads| EnvMulti
    NC -.->|Reads| EnvNC
    NC -.->|Parses| ConfigClass
```
**Sources:** [DOCKER_DEPLOYMENT.md:35-39](), [DOCKER_DEPLOYMENT.md:111-111]()

---

## Environment Configuration
The system relies heavily on `.env` files for runtime behavior. Each service has a corresponding `.example` file that defines required keys, including API credentials for LLM providers (OpenAI, Anthropic), execution modes, and database URLs. In the `novelclaw` service, these variables are parsed and validated by a central `Config` class.

For details, see [Environment Configuration](#10.1).

**Sources:** [DOCKER_DEPLOYMENT.md:19-28]()

---

## Nginx and Systemd Configuration
For production deployments outside of Docker, NovelClaw provides templates for Nginx and systemd. 
- **Nginx**: Acts as a reverse proxy, routing incoming traffic to the appropriate service port based on the URL path or subdomain.
- **Systemd**: Manages the lifecycle of the three Python processes (`novelclaw.service`, `novelclaw-multiagent.service`, and `novelclaw-portal.service`), ensuring they start on boot and restart upon failure.

For details, see [Nginx and Systemd Configuration](#10.2).

**Sources:** [DOCKER_DEPLOYMENT.md:109-117](), [.dockerignore:56-58]()

---

## Data Persistence and File Artifacts
NovelClaw maintains state across restarts using a combination of SQLite databases and a structured directory for "Runs." 

### Runtime Directory Structure
The system distinguishes between persistent database state and ephemeral (but resumable) execution artifacts.

**Data Flow and Storage Mapping**
```mermaid
graph LR
    subgraph "Database Entities"
        DB_Auth["auth-portal/data/app.db"]
        DB_NC["novelclaw/data/app.db"]
    end

    subgraph "Filesystem Artifacts"
        RunDir["runs/run_id/"]
        Status["status.json"]
        Log["worker.log"]
        ClawIPC["claw_ask.json / claw_reply.json"]
    end

    subgraph "Version Control Strategy"
        Ignore[".dockerignore / .gitignore"]
    end

    NC_Service["novelclaw service"] --> DB_NC
    NC_Service --> RunDir
    RunDir --> Status
    RunDir --> Log
    RunDir --> ClawIPC

    Ignore -.->|Excludes| DB_Auth
    Ignore -.->|Excludes| RunDir
    Ignore -.->|Excludes| Log
```

### GitHub-Safe Bundle Strategy
To prevent sensitive information (API keys, user data, and SQLite journals) from being committed to version control, the project employs a strict `.dockerignore` and `.gitignore` strategy. Only template files (`.env.example`) are tracked, while actual runtime data in `apps/*/local_web_portal/data/` and `runs/` is excluded.

For details, see [Data Persistence and File Artifacts](#10.3).

**Sources:** [DOCKER_DEPLOYMENT.md:73-80](), [.dockerignore:33-45]()

---

