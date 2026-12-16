<!-- source: DeepWiki mcp.deepwiki.com · repo t59688/arboris-novel · page 6 Deployment · fetched 2026-11-12 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- README.md
- backend/.env.example

</details>



This document provides comprehensive technical documentation for deploying the Arboris system in production environments. It covers the deployment architecture, configuration propagation, container orchestration, and operational considerations for running Arboris at scale. The focus is on production deployment, scaling, and maintenance.

For information about initial setup, installation, and local development, see [Getting Started](#2) and [Development Guide](#5). For details on Docker Compose usage, see [Docker Compose Deployment](#6.1). For environment variable and configuration specifics, see [Configuration Guide](#2.2) and [Environment Configuration for Production](#6.2). For database backend configuration and migration, see [Database Configuration and Migration](#6.3).

---

## Purpose and Scope

This page documents:

- The deployment architecture of Arboris, including backend, frontend, and supporting services.
- How configuration and environment variables are propagated and managed in production.
- The use of Docker, Docker Compose, and related files for orchestrating the system.
- Best practices for production deployment, scaling, and operational maintenance.

It does **not** cover local development setup, code contribution workflows, or detailed configuration of individual services.

**Sources:**  
README.md:61-215  
deploy/docker-compose.yml  
deploy/Dockerfile  
backend/.env.example  
.dockerignore

---

## 1. Deployment Architecture Overview

Arboris is designed for containerized deployment using Docker and Docker Compose. The system consists of the following main components:

- **Backend**: FastAPI application, responsible for API logic, authentication, database access, and integration with external services.
- **Frontend**: Vue.js application, served as static files or via a web server.
- **Database**: SQLite (default) or MySQL, managed as a service or connected externally.
- **Vector Database**: LibSQL, for retrieval-augmented generation (RAG) and embeddings.
- **External Services**: LLM API (e.g., OpenAI), SMTP server, OAuth provider.

### Diagram: "Deployment System Overview"

```mermaid
graph TB
    "User[WebBrowser]" -- "HTTP(S)" --> "Frontend[frontend/dist]"
    "Frontend[frontend/dist]" -- "REST API" --> "Backend[app.main:app (FastAPI)]"
    "Backend[app.main:app (FastAPI)]" -- "SQLAlchemy ORM" --> "DB[db/session.py]"
    "Backend[app.main:app (FastAPI)]" -- "HTTP" --> "LLM[OpenAI/Compatible API]"
    "Backend[app.main:app (FastAPI)]" -- "SQL" --> "VectorDB[LibSQL]"
    "Backend[app.main:app (FastAPI)]" -- "SMTP" --> "Email[SMTP Server]"
    "Backend[app.main:app (FastAPI)]" -- "OAuth" --> "OAuth[Linux.do OAuth]"
    "Backend[app.main:app (FastAPI)]" -- "File I/O" --> "Storage[Persistent Storage]"
```

**Sources:**  
README.md:134-141  
deploy/docker-compose.yml  
backend/.env.example:1-50

---

## 2. Configuration and Environment Variable Propagation

Arboris uses environment variables for all critical configuration. These are defined in `.env` files and referenced in the code via the `core/config.py` module (see [Configuration Management](#4.1.1)). The deployment process ensures that these variables are available to all containers and services.

### Diagram: "Configuration Flow from .env to Code Entities"

```mermaid
graph TD
    "EnvFile[.env/.env.example]" -- "load_dotenv()" --> "core/config.py[Settings]"
    "core/config.py[Settings]" -- "import" --> "app.main:app"
    "core/config.py[Settings]" -- "DB config" --> "db/session.py"
    "core/config.py[Settings]" -- "LLM config" --> "services/llm_service.py"
    "core/config.py[Settings]" -- "SMTP config" --> "services/email_service.py"
    "core/config.py[Settings]" -- "OAuth config" --> "api/routers/auth.py"
    "core/config.py[Settings]" -- "VectorDB config" --> "services/vector_service.py"
```

**Sources:**  
backend/.env.example:1-50  
README.md:99-115  
deploy/docker-compose.env.example

---

## 3. Containerization and Orchestration

Arboris is deployed using Docker containers, orchestrated by Docker Compose. The main files involved are:

- `deploy/Dockerfile`: Defines the build process for backend and frontend images.
- `deploy/docker-compose.yml`: Orchestrates the backend, frontend, database, and vector database containers.
- `.env` and `deploy/docker-compose.env.example`: Provide environment variables to containers.

### Diagram: "Code Entities in Docker Compose Orchestration"

```mermaid
graph LR
    "DockerCompose[deploy/docker-compose.yml]" -- "builds" --> "BackendImage[deploy/Dockerfile:backend]"
    "DockerCompose[deploy/docker-compose.yml]" -- "builds" --> "FrontendImage[deploy/Dockerfile:frontend]"
    "DockerCompose[deploy/docker-compose.yml]" -- "runs" --> "DBService[mysql or sqlite]"
    "DockerCompose[deploy/docker-compose.yml]" -- "runs" --> "VectorDBService[libsql]"
    "BackendImage[deploy/Dockerfile:backend]" -- "runs" --> "app.main:app"
    "FrontendImage[deploy/Dockerfile:frontend]" -- "serves" --> "frontend/dist"
    "BackendImage[deploy/Dockerfile:backend]" -- "mounts" --> "PersistentVolume[storage/]"
    "DBService[mysql or sqlite]" -- "mounts" --> "DBVolume[data/]"
```

**Sources:**  
deploy/docker-compose.yml  
deploy/Dockerfile  
.dockerignore

---

## 4. Deployment Steps and Profiles

Arboris supports multiple deployment profiles:

- **Default (SQLite)**: Easiest to start, uses SQLite as the database.
- **MySQL (Bundled)**: Uses a MySQL container managed by Docker Compose.
- **External MySQL**: Connects to an existing MySQL server.

### Deployment Steps (Summary)

| Step | Description | Example Command |
|------|-------------|----------------|
| 1 | Copy `.env.example` to `.env` and edit required fields | `cp .env.example .env` |
| 2 | (Optional) Edit database provider in `.env` | `DB_PROVIDER=mysql` |
| 3 | Start containers (default: SQLite) | `docker compose up -d` |
| 4 | Start with MySQL profile | `DB_PROVIDER=mysql docker compose --profile mysql up -d` |
| 5 | Start with external MySQL | `DB_PROVIDER=mysql docker compose up -d` |

**Sources:**  
README.md:62-95  
backend/.env.example:1-50

---

## 5. File and Data Persistence

- **Database Data**: By default, SQLite data is stored in a Docker volume or mapped to a local directory via `SQLITE_DB_PATH` (see [backend/.env.example:19]()).
- **Uploads and Static Files**: Persistent storage is mounted to ensure user uploads and generated files are not lost on container restart.
- **Environment Files**: `.env` files are not committed to version control (see [.dockerignore:27-35]()).

**Sources:**  
backend/.env.example:18-20  
.dockerignore:27-35  
README.md:113-115

---

## 6. Production Considerations

- **Secrets Management**: Always set a strong `SECRET_KEY` and change the default admin password.
- **API Keys**: Store LLM and SMTP credentials securely in `.env`.
- **Network Security**: Expose only necessary ports, use HTTPS in production.
- **Scaling**: For high-availability, run multiple backend instances behind a load balancer and use an external database.
- **Backups**: Regularly back up database volumes and persistent storage.

**Sources:**  
README.md:70-74, 99-115, 134-141  
backend/.env.example:1-50

---

## 7. Bridging System Concepts to Code Entities

### Diagram: "Deployment Entities and Code Mapping"

```mermaid
flowchart TD
    "deploy/docker-compose.yml" -->|"service: backend"| "backend/app.main:app"
    "deploy/docker-compose.yml" -->|"service: frontend"| "frontend/dist"
    "deploy/docker-compose.yml" -->|"service: db"| "backend/db/session.py"
    "deploy/docker-compose.yml" -->|"service: vectordb"| "services/vector_service.py"
    "backend/.env.example" -->|"env: DB_PROVIDER, MYSQL_*"| "backend/db/session.py"
    "backend/.env.example" -->|"env: OPENAI_API_KEY"| "services/llm_service.py"
    "backend/.env.example" -->|"env: SMTP_SERVER"| "services/email_service.py"
    "backend/.env.example" -->|"env: LINUXDO_CLIENT_ID"| "api/routers/auth.py"
```

**Sources:**  
deploy/docker-compose.yml  
backend/.env.example  
README.md:134-141

---

## 8. Maintenance and Upgrades

- **Rebuilding Images**: After code changes, rebuild images with `docker compose build` or `docker compose up -d --build`.
- **Logs and Monitoring**: Use `docker compose logs` to view logs for each service.
- **Upgrading Database**: For schema changes, follow migration procedures as described in [Database Configuration and Migration](#6.3).
- **Static Assets**: Rebuild frontend assets with `npm run build` before deploying new frontend code.

**Sources:**  
README.md:175-190  
deploy/Dockerfile  
deploy/docker-compose.yml

---

## 9. Example: Minimal Production Deployment

```bash
# 1. Prepare environment
cp .env.example .env
# 2. Edit .env (set SECRET_KEY, OPENAI_API_KEY, etc.)
# 3. Start all services
docker compose -f deploy/docker-compose.yml up -d --build
# 4. Access at http://localhost:<configured_port>
```

**Sources:**  
README.md:62-79, 185-187  
deploy/docker-compose.yml

---

## 10. Reference: Key Deployment Files

| File | Purpose |
|------|---------|
| `.env.example` / `.env` | Main environment variable definitions |
| `deploy/docker-compose.yml` | Orchestrates all containers and services |
| `deploy/Dockerfile` | Builds backend and frontend images |
| `.dockerignore` | Excludes files from Docker build context |
| `backend/.env.example` | Backend-specific environment variables |

**Sources:**  
.dockerignore  
deploy/docker-compose.yml  
deploy/Dockerfile  
backend/.env.example

---

This page should be used as the primary reference for production deployment of Arboris. For further details on configuration, see [Configuration Guide](#2.2) and [Environment Configuration for Production](#6.2). For database-specific deployment, see [Database Configuration and Migration](#6.3).

---

