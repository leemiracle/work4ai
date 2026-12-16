<!-- source: DeepWiki mcp.deepwiki.com · repo google/artemis · page 11 Cloud Playground & Container Deployment · fetched 2026-11-19 -->

# Cloud Playground & Container Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [playground/artemis_container/.dockerignore](playground/artemis_container/.dockerignore)
- [playground/artemis_container/Dockerfile](playground/artemis_container/Dockerfile)
- [playground/artemis_container/README.md](playground/artemis_container/README.md)
- [playground/artemis_container/docker-compose.yml](playground/artemis_container/docker-compose.yml)
- [playground/artemis_container/docker-entrypoint.sh](playground/artemis_container/docker-entrypoint.sh)
- [playground/backend_manager/app/auth/jwt_handler.py](playground/backend_manager/app/auth/jwt_handler.py)
- [playground/backend_manager/app/auth/otp_service.py](playground/backend_manager/app/auth/otp_service.py)
- [playground/backend_manager/app/config.py](playground/backend_manager/app/config.py)
- [playground/backend_manager/app/main.py](playground/backend_manager/app/main.py)

</details>



This page provides a high-level overview of the cloud-based playground environment for Artemis. It describes the architecture for deploying Artemis in a containerized setup, including the Artemis session container, the backend manager orchestration service, and the Nginx ingress. For detailed information on each component, please refer to the linked child pages.

## Architecture Overview

The Artemis cloud playground leverages Docker containers for session isolation and a FastAPI backend for orchestration. Nginx acts as a reverse proxy, routing requests to the appropriate Artemis session containers. This setup allows for dynamic provisioning and management of Artemis instances, each connected to a virtual Android device (Cuttlefish AVD).

### Cloud Playground Architecture Diagram

```mermaid
graph TD
    User["User (Browser)"] --> NginxProxy["Nginx Reverse Proxy"]
    NginxProxy --> BackendManager["Backend Manager Service (FastAPI)"]
    NginxProxy --> ArtemisContainer["Artemis Session Container"]

    BackendManager --> DockerSocket["Docker Socket"]
    DockerSocket --> ArtemisContainer
    BackendManager --> CloudOrchestrator["Cloud Orchestrator / Cuttlefish AVD"]
    BackendManager --> BigQuery["BigQuery Session Registry"]

    ArtemisContainer --> CuttlefishAVD["Cuttlefish AVD Emulator"]

    subgraph "COS VM Host Network"
        CuttlefishAVD
    end

    subgraph "Artemis Session Container (artemis-session-:id)"
        ArtemisContainer_Entrypoint["docker-entrypoint.sh"]
        ArtemisContainer_Server["Artemis Server (:8080)"]
    end

    ArtemisContainer_Entrypoint --> ArtemisContainer_Server
    ArtemisContainer_Entrypoint --> CuttlefishAVD
    ArtemisContainer_Server --> CuttlefishAVD

    NginxProxy --> NginxIngress["/session/:id/artemis/*"]
    NginxIngress --> ArtemisContainer_Server
    NginxProxy --> StaticHTML["Static HTML/JS UI"]

    style NginxProxy fill:#f9f,stroke:#333,stroke-width:2px
    style BackendManager fill:#bbf,stroke:#333,stroke-width:2px
    style ArtemisContainer fill:#ccf,stroke:#333,stroke-width:2px
    style CuttlefishAVD fill:#cfc,stroke:#333,stroke-width:2px
```
Sources: [playground/artemis_container/README.md:11-29](), [playground/backend_manager/app/main.py:42-46]()

## Artemis Container & Nginx Ingress

Each Artemis session runs within a dedicated Docker container. This container is built from a `Dockerfile` that includes all necessary dependencies like `adb`, `ffmpeg`, and OpenCV libraries, along with the Artemis application itself. The container's entrypoint script, `docker-entrypoint.sh`, handles the initial setup, including connecting to the target Cuttlefish AVD emulator via ADB.

Nginx acts as a reverse proxy, routing incoming requests to the appropriate Artemis session container based on the session ID in the URL. It also serves the static HTML and JavaScript for the dual-pane playground UI.

For details on the Dockerfile, entrypoint script, `docker-compose` setup, and Nginx configuration, see [Artemis Container & Nginx Ingress](#11.1).

Sources:
- [playground/artemis_container/README.md:33-46]()
- [playground/artemis_container/Dockerfile:1-59]()
- [playground/artemis_container/docker-entrypoint.sh:1-73]()
- [playground/artemis_container/docker-compose.yml:1-48]()

## Backend Manager Service

The Backend Manager is a FastAPI service responsible for orchestrating Artemis sessions. It handles user authentication using OTP and JWT, manages the lifecycle of Docker containers for each session, integrates with a cloud orchestrator (potentially for Cuttlefish AVD provisioning), and maintains a session registry in BigQuery. A session reaper watchdog is also implemented to clean up expired or inactive sessions.

The `app.main:app` FastAPI application defines the core backend manager. It includes routers for health checks (`health_router`), authentication (`auth_router`), and session management (`session_router`). The `lifespan` context manager ensures the session reaper starts on application startup. [playground/backend_manager/app/main.py:32-38]()

### Backend Manager Components

```mermaid
graph TD
    UserRequest["User Request"] --> AuthRouter["auth_router (OTP, JWT)"]
    UserRequest --> SessionRouter["session_router (Session Lifecycle)"]
    UserRequest --> HealthRouter["health_router (System Health)"]

    subgraph "FastAPI Backend Manager (app.main:app)"
        AuthRouter
        SessionRouter
        HealthRouter
        SessionManager["session_manager (Session Orchestration)"]
        Lifespan["lifespan (Startup/Shutdown)"]
    end

    AuthRouter --> OTPService["OTPService (OTP Generation/Verification)"]
    AuthRouter --> JWTHandler["jwt_handler (JWT Creation/Decoding)"]

    SessionRouter --> SessionManager
    SessionManager --> DockerSocket["Docker Socket"]
    SessionManager --> CloudOrchestrator["Cloud Orchestrator / Cuttlefish AVD"]
    SessionManager --> BigQuery["BigQuery Session Registry"]
    SessionManager --> SessionReaper["Session Reaper Watchdog"]

    Lifespan --> SessionManager

    style AuthRouter fill:#fcc,stroke:#333,stroke-width:2px
    style SessionRouter fill:#cfc,stroke:#333,stroke-width:2px
    style HealthRouter fill:#cff,stroke:#333,stroke-width:2px
    style SessionManager fill:#ffc,stroke:#333,stroke-width:2px
    style OTPService fill:#f9f,stroke:#333,stroke-width:2px
    style JWTHandler fill:#f9f,stroke:#333,stroke-width:2px
    style DockerSocket fill:#ccc,stroke:#333,stroke-width:2px
    style CloudOrchestrator fill:#ccc,stroke:#333,stroke-width:2px
    style BigQuery fill:#ccc,stroke:#333,stroke-width:2px
    style SessionReaper fill:#ccc,stroke:#333,stroke-width:2px
```
Sources:
- [playground/backend_manager/app/main.py:42-46]()
- [playground/backend_manager/app/main.py:59-61]()
- [playground/backend_manager/app/auth/otp_service.py:23-79]()
- [playground/backend_manager/app/auth/jwt_handler.py:24-70]()
- [playground/backend_manager/app/config.py:38-62]()

For a detailed breakdown of the backend manager's functionalities, including OTP authentication, JWT handling, Docker orchestration, and BigQuery integration, see [Backend Manager Service](#11.2).

---

