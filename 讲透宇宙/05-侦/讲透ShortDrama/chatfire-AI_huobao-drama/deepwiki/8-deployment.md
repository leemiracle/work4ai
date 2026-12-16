<!-- source: DeepWiki mcp.deepwiki.com · repo chatfire-AI/huobao-drama · page 8 Deployment · fetched 2026-11-12 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- Dockerfile
- backend/src/db/index.ts
- backend/src/routes/skills.ts
- configs/config.example.yaml
- data/.gitkeep
- docker-compose.yml

</details>



## Purpose and Scope

This document provides a high-level overview of the deployment strategies and architecture for the Huobao Drama system. It covers the containerized build process, data persistence mechanisms, and runtime requirements for both the TypeScript/Hono backend and the Nuxt3/Vue3 frontend.

For detailed step-by-step instructions, see the following child pages:
- **[Docker Deployment](#8.1)**: Detailed guide for multi-stage builds, `docker-compose` orchestration, and health monitoring.
- **[Binary Deployment](#8.2)**: Instructions for manual compilation, systemd service management, and dependency installation.
- **[Production Configuration](#8.3)**: Best practices for SSL/TLS, reverse proxies (Nginx), and performance tuning.

---

## Deployment Options

Huobao Drama is designed to be portable, supporting both containerized environments and bare-metal installations.

### Deployment Decision Matrix

| Deployment Mode | Use Case | Complexity | Dependencies | Best For |
|-----------------|----------|------------|--------------|----------|
| **Docker Compose** | Production / Demo | Low | Docker, Docker Compose | Most users, rapid staging |
| **Manual Binary** | Custom Infra | High | Node.js, FFmpeg, SQLite | Specialized hardware, non-Docker hosts |
| **Development** | Feature Work | Medium | Node.js, tsx, Python3 | Contributors, local testing |

### Deployment Architecture Overview

```mermaid
graph TB
    subgraph "Client Space"
        User["User Browser"]
    end

    subgraph "Code Entity Space (Container/Server)"
        Hono["Hono Server (backend/src/index.ts)"]
        Static["Static Assets (frontend/dist)"]
        FFmpeg["FFmpeg Binary"]
        SQLite["better-sqlite3 (data/huobao_drama.db)"]
        Skills["Skills System (backend/skills/)"]
    end

    User -->|"HTTP Port 5679"| Hono
    Hono -->|"Serves"| Static
    Hono -->|"Executes"| FFmpeg
    Hono -->|"Queries"| SQLite
    Hono -->|"Reads/Writes"| Skills

    subgraph "External Space"
        AI["AI Providers (OpenAI/Doubao/etc)"]
    end

    Hono -->|"API Requests"| AI
```

**Sources:** [Dockerfile:53-58](), [backend/src/index.ts:1-20](), [docker-compose.yml:1-13]()

---

## Build Architecture

The system utilizes a **three-stage Docker build** to ensure a lean production image while handling the complexities of frontend generation and native C++ module compilation for the backend.

### Multi-Stage Build Process

```mermaid
graph LR
    subgraph "Stage 1: Frontend Build"
        F_Src["frontend/"] --> F_Build["npm run generate"]
        F_Build --> F_Out[".output/public/"]
    end

    subgraph "Stage 2: Backend Native Build"
        B_Pkg["backend/package.json"] --> B_Deps["npm ci --omit=dev"]
        B_Deps --> B_Native["Native Modules (better-sqlite3)"]
    end

    subgraph "Stage 3: Production Image"
        F_Out -->|"COPY"| P_Final["/app/frontend/dist"]
        B_Native -->|"COPY"| P_Final_Node["/app/backend/node_modules"]
        B_Src["backend/src/"] -->|"COPY"| P_Final_Src["/app/backend/src"]
        SkillsDir["skills/"] -->|"COPY"| P_Final_Skills["/app/backend/skills"]
    end

    P_Final_Src -->|"Runtime"| tsx["tsx (backend/src/index.ts)"]
```

**Sources:** [Dockerfile:1-58]()

### Build Stage Details

1.  **Frontend Stage**: Uses `node:20-slim` to run `npm run generate` [Dockerfile:2-8](). This produces a static Nuxt3 output suitable for high-performance serving.
2.  **Backend Native Stage**: Installs `python3`, `make`, and `g++` to compile native dependencies like `better-sqlite3` [Dockerfile:11-21]().
3.  **Production Stage**: A lean runtime containing `ffmpeg` for video processing and `tsx` to execute the TypeScript backend directly [Dockerfile:24-30]().

---

## Data Persistence and Storage

Huobao Drama relies on local filesystem persistence for its database and media assets. In a containerized environment, these must be mapped to persistent volumes.

### Persistent Entities

| Entity | Default Path | Purpose |
|--------|--------------|---------|
| **SQLite DB** | `data/huobao_drama.db` | Stores all drama, episode, and configuration metadata [backend/src/db/index.ts:9]() |
| **Media Storage** | `data/storage/` | Stores generated images, videos, and TTS audio [configs/config.example.yaml:23]() |
| **Static Data** | `data/static/` | General purpose static asset storage [Dockerfile:50]() |
| **Config** | `configs/config.yaml` | Application settings including AI provider keys [configs/config.example.yaml:1-30]() |

### Volume Configuration (Docker)

The `docker-compose.yml` file defines two critical mount points to ensure data survives container restarts:
- `./data:/app/data` [docker-compose.yml:7]()
- `./configs/config.yaml:/app/configs/config.yaml` [docker-compose.yml:8]()

---

## Network and Ports

The application consolidates all traffic through a single entry point.

-   **Default Port**: `5679` (Container) [Dockerfile:53](), `5678` (Default Config) [configs/config.example.yaml:8]().
-   **Service Binding**: The server binds to `0.0.0.0` to allow external access [configs/config.example.yaml:9]().
-   **Static Assets**: Static files are served via the `/static` prefix, which maps to the local storage path [configs/config.example.yaml:24]().

---

## Skills System Deployment

The system includes a filesystem-based **Skills System** located in the `skills/` directory. These are Markdown-based prompts and configurations that extend the capabilities of AI agents.
- During deployment, the `skills/` directory is copied into the backend environment [Dockerfile:45]().
- The backend provides a dedicated API (`/api/v1/skills`) to list, read, and update these files at runtime [backend/src/routes/skills.ts:11-90]().

**Sources:** [Dockerfile:45-45](), [backend/src/routes/skills.ts:1-92]()

---

## Next Steps

1.  Follow the **[Docker Deployment](#8.1)** guide for the quickest setup.
2.  Review the **[Production Configuration](#8.3)** to secure your instance with SSL and custom domains.
3.  Consult the **[Configuration](#2.2)** page to finalize your AI provider settings (OpenAI, Doubao, etc.).

---

