<!-- source: DeepWiki mcp.deepwiki.com · repo mindsdb/mindshub · page 4 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/setup.html](docs/setup.html)

</details>



MindsHub Cowork is designed for flexible deployment across multiple environments, ranging from local desktop use to enterprise-grade VPC infrastructure. This flexibility ensures that users maintain full control over their data, models, and execution environment [README.md:120-123]().

The platform supports three primary deployment targets:
1.  **Desktop Application**: A cross-platform Electron-based app for macOS and Windows that bundles the frontend and backend into a single package [README.md:44-45]().
2.  **Web SPA**: A browser-based Single Page Application that connects to a remote or local `cowork-server` instance [README.md:43]().
3.  **Docker / VPC**: Containerized deployment using Docker Compose, suitable for private clouds, on-premise servers, or air-gapped environments [README.md:120-123]().

### Deployment Architecture Overview

The following diagram illustrates how the different deployment targets relate to the core code entities and the "Natural Language Space" (the user's intent to deploy).

**System Deployment Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        A["'I want a local app'"]
        B["'I want to host for my team'"]
        C["'I want to run in a browser'"]
    end

    subgraph "Code Entity Space"
        direction TB
        subgraph "Desktop Target"
            D["Electron Wrapper"]
            E["cowork-server (uv tool)"]
            F["Anton Agent"]
        end

        subgraph "Web/Docker Target"
            G["web.Dockerfile"]
            H["api.Dockerfile"]
            I["nginx.conf"]
        end

        subgraph "Shared Core"
            J["mindsdb/cowork (Frontend)"]
            K["mindsdb/cowork-server (API)"]
            L["mindsdb/anton (Agent)"]
        end
    end

    A --> D
    B --> G
    B --> H
    C --> J

    D -.-> J
    E -.-> K
    G -.-> J
    H -.-> K
    H -.-> L
```
Sources: [README.md:35-38](), [README.md:120-123]()

---

### Desktop Application (Electron)

The Desktop deployment target provides the most seamless user experience by packaging the `cowork-server` (backend) and the Electron-based frontend into a single executable. It utilizes the `uv` tool to manage the backend lifecycle and supports automated updates unless explicitly disabled via environment variables [README.md:84-89]().

Key features of the Desktop deployment include:
*   **Packaging Pipeline**: Automated builds for macOS (`.pkg`) and Windows (`.exe`) via `make dist-mac` and `make dist-win` [README.md:87-88]().
*   **Local Development Builds**: The `make pack-local` command allows developers to create a macOS `.app` bundle from uncommitted local source code, bypassing the need for remote pushes [README.md:89](), [README.md:113]().
*   **Backend Management**: The server is installed as a `uv` tool, ensuring a clean, isolated Python environment for the API and agentic reasoning [README.md:92]().

For detailed technical specifications on Electron packaging and local app building, see **[Desktop Application (Electron)](#4.1)**.

---

### Docker and Web Deployment

For team-based or cloud-hosted environments, MindsHub provides a robust Docker-based deployment strategy. This path separates the frontend (Web SPA) from the backend (API) and uses a reverse proxy to manage traffic.

**Container Interaction Model**
```mermaid
sequenceDiagram
    participant User as "Web Browser"
    participant Nginx as "nginx.conf (Reverse Proxy)"
    participant Web as "web.Dockerfile (Vite SPA)"
    participant API as "api.Dockerfile (cowork-server)"
    participant Vol as "cowork-data (Volume)"

    User->>Nginx: Request /
    Nginx->>Web: Serve Static Assets
    User->>Nginx: API Request /api/v1
    Nginx->>API: Proxy to FastAPI
    API->>Vol: Persist SQLite (cowork.db)
    API->>Vol: Store Artifacts/Memories
```
Sources: [README.md:35-37](), [README.md:92]()

Key components of the Docker/Web stack:
*   **Containerization**: Separate Dockerfiles for the `web` (Vite-built SPA) and `api` (Python 3.12-slim with `uv` and `cowork-server`) services.
*   **Orchestration**: A `docker-compose` setup that links the services, configures `nginx` as a reverse proxy, and manages the `cowork-data` volume for persistent storage of the SQLite database and artifacts [README.md:92]().
*   **Configuration**: Environment variables control model routing, API keys, and auth-skipping for private VPC deployments.

For instructions on configuring Docker Compose, Nginx, and environment variables, see **[Docker and Web Deployment](#4.2)**.

---

### Deployment Summary Table

| Target | Primary Use Case | Build Command | Key Technologies |
| :--- | :--- | :--- | :--- |
| **Desktop** | Individual local use | `make dist-mac` / `dist-win` | Electron, `uv`, Python 3.12 |
| **Web SPA** | Remote access / Cloud | `make dev-web` | Vite, TypeScript, React |
| **Docker** | VPC / On-prem / Team | N/A (Docker Compose) | Docker, Nginx, FastAPI |

Sources: [README.md:82-90](), [README.md:106-117]()

---

