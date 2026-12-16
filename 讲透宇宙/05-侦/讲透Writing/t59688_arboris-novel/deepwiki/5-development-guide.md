<!-- source: DeepWiki mcp.deepwiki.com · repo t59688/arboris-novel · page 5 Development Guide · fetched 2026-11-12 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- .gitignore
- README.md

</details>



This document provides practical guidance for developers working on the Arboris codebase. It covers local development setup, recommended workflows, project structure, and best practices for contributing to the system. The focus is on enabling efficient backend and frontend development, understanding the codebase organization, and leveraging containerization for consistent environments.

- For information about initial installation and user setup, see [Getting Started](#2).
- For details on configuration options and environment variables, see [Configuration Guide](#2.2).
- For deployment strategies and production configuration, see [Deployment](#6).

---

## Purpose and Scope

This guide is intended for developers who wish to contribute to, extend, or maintain Arboris. It covers:

- Setting up a local development environment for both backend (FastAPI) and frontend (Vue.js).
- Understanding the project structure and mapping high-level system concepts to code entities.
- Using Docker and Docker Compose for development and testing.
- Best practices for code contributions and collaboration.

---

## 1. Local Development Environment Setup

Arboris is a full-stack application with a Python FastAPI backend and a Vue.js frontend. Development can be performed natively or using Docker containers.

### Backend Setup

Requirements:

- Python 3.10+
- pip (or preferred Python dependency manager)
- (Recommended) Virtual environment tool (e.g., `venv`)

Typical setup steps:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

- The backend will run at `http://127.0.0.1:8000` by default.
- Use `--reload` for hot-reloading during development.

### Frontend Setup

Requirements:

- Node.js 18+
- npm

Typical setup steps:

```bash
cd frontend
npm install
npm run dev
```

- The frontend will run at `http://127.0.0.1:5173` by default.

### Using Docker for Development

Docker and Docker Compose can be used to run the entire stack in containers, ensuring consistency across environments.

```bash
# Copy and edit environment variables
cp .env.example .env
# Start all services
docker compose -f deploy/docker-compose.yml up -d --build
```

- See [Docker and Containerization](#5.3) for more details.

#### Sources:
- [README.md:146-174]()
- [README.md:185-187]()
- [.dockerignore:27-38]()
- [.gitignore:10-19]()

---

## 2. Project Structure

Arboris follows a modular structure, separating backend and frontend code, and further organizing backend code by functional area.

### High-Level Directory Layout

| Directory/File         | Purpose                                      |
|-----------------------|----------------------------------------------|
| `backend/`            | FastAPI backend application                  |
| `frontend/`           | Vue.js frontend application                  |
| `deploy/`             | Docker and deployment configuration          |
| `.env.example`        | Example environment variable file            |
| `README.md`           | Project overview and quickstart              |

### Backend Structure

| Subdirectory/File         | Purpose                                      |
|--------------------------|----------------------------------------------|
| `app/main.py`            | FastAPI app entry point                      |
| `app/api/routers/`       | API route definitions (modular)              |
| `app/services/`          | Business logic and service classes           |
| `app/models/`            | ORM models (SQLAlchemy)                      |
| `app/db/`                | Database session and base classes            |
| `app/core/`              | Configuration, security, dependencies        |

### Frontend Structure

| Subdirectory/File         | Purpose                                      |
|--------------------------|----------------------------------------------|
| `src/`                   | Vue.js source code                           |
| `public/`                | Static assets                                |
| `vite.config.js`         | Vite build configuration                     |

#### Sources:
- [README.md:134-141]()
- [README.md:175-180]()

---

### Diagram: Mapping System Concepts to Code Entities

**"System Concepts to Code Entities"**

```mermaid
graph TD
    "FastAPIApp[app/main.py]" --> "APIRouters[app/api/routers/]"
    "APIRouters" --> "AuthRouter[auth.py]"
    "APIRouters" --> "NovelsRouter[novels.py]"
    "APIRouters" --> "WriterRouter[writer.py]"
    "APIRouters" --> "AdminRouter[admin.py]"
    "APIRouters" --> "UpdatesRouter[updates.py]"
    "APIRouters" --> "LLMConfigRouter[llm_config.py]"
    "APIRouters" --> "Services[app/services/]"
    "Services" --> "Models[app/models/]"
    "FastAPIApp" --> "Config[app/core/config.py]"
    "FastAPIApp" --> "DB[app/db/session.py,app/db/base.py]"
    "FastAPIApp" --> "Security[app/core/security.py]"
    "FastAPIApp" --> "Dependencies[app/core/dependencies.py]"
```

#### Sources:
- [README.md:134-141]()

---

## 3. Development Workflow

### Recommended Workflow

1. **Clone the repository and set up your environment** (see above).
2. **Create a new branch** for your feature or bugfix.
3. **Edit code and add tests** as needed.
4. **Run backend and frontend locally** to verify changes.
5. **Commit and push your branch**.
6. **Open a Pull Request** for review.

### Hot Reloading

- Backend: Use `uvicorn app.main:app --reload` for automatic reload on code changes.
- Frontend: Use `npm run dev` for hot module replacement.

### Testing

- Place backend tests under `backend/tests/` (if present).
- Use standard Python testing tools (e.g., pytest).
- Frontend tests can be placed under `frontend/tests/`.

#### Sources:
- [README.md:129-131]()
- [README.md:193-201]()

---

## 4. Bridging System Architecture and Code Entities

The following diagram connects high-level system components to their corresponding code modules and files, providing a reference for navigating the codebase.

### Diagram: "System Architecture to Code Modules"

```mermaid
graph LR
    "User[Web Browser]" -- "HTTP(S)" --> "Frontend[frontend/src/]"
    "Frontend" -- "REST API" --> "Backend[backend/app/main.py]"
    "Backend" -- "APIRouter" --> "Routers[backend/app/api/routers/]"
    "Backend" -- "SQLAlchemy ORM" --> "DBSession[backend/app/db/session.py]"
    "Backend" -- "Models" --> "Models[backend/app/models/]"
    "Backend" -- "Config" --> "Config[backend/app/core/config.py]"
    "Backend" -- "Security" --> "Security[backend/app/core/security.py]"
    "Backend" -- "Dependencies" --> "Dependencies[backend/app/core/dependencies.py]"
    "Backend" -- "LLM API" --> "LLMService[backend/app/services/llm_service.py]"
    "Backend" -- "Vector DB" --> "VectorDBService[backend/app/services/vector_db_service.py]"
    "Backend" -- "SMTP" --> "EmailService[backend/app/services/email_service.py]"
    "Backend" -- "OAuth" --> "OAuthService[backend/app/services/oauth_service.py]"
```

#### Sources:
- [README.md:134-141]()

---

## 5. Docker and Containerization

Arboris uses Docker and Docker Compose for local development, testing, and production deployment. This ensures consistent environments and simplifies dependency management.

### Key Files

| File/Directory                | Purpose                                      |
|-------------------------------|----------------------------------------------|
| `deploy/Dockerfile`           | Builds backend and frontend images           |
| `deploy/docker-compose.yml`   | Orchestrates services (backend, frontend, db)|
| `.env.example`                | Example environment variables                |
| `.dockerignore`               | Excludes files from Docker build context     |

### Typical Workflow

1. Copy `.env.example` to `.env` and edit as needed.
2. Build and start all services:

   ```bash
   docker compose -f deploy/docker-compose.yml up -d --build
   ```

3. Access the application at the configured frontend URL.

### Diagram: "Docker Compose Service Orchestration"

```mermaid
graph TD
    "Dev[Developer]" -- "edits" --> "EnvFile[.env/.env.example]"
    "EnvFile" -- "configures" --> "Dockerfile[deploy/Dockerfile]"
    "EnvFile" -- "configures" --> "Compose[deploy/docker-compose.yml]"
    "Dockerfile" -- "builds" --> "Backend[backend/]"
    "Dockerfile" -- "builds" --> "Frontend[frontend/]"
    "Compose" -- "orchestrates" --> "Backend"
    "Compose" -- "orchestrates" --> "Frontend"
    "Compose" -- "orchestrates" --> "DB[Database]"
    "Compose" -- "orchestrates" --> "VectorDB[Vector DB]"
```

#### Sources:
- [README.md:185-187]()
- [.dockerignore:27-38]()
- [README.md:66-87]()

---

## 6. Best Practices for Contribution

- **Follow code style guidelines** (PEP8 for Python, Prettier/ESLint for JS).
- **Write clear commit messages** and document your changes.
- **Add or update tests** for new features or bugfixes.
- **Keep dependencies up to date** and document any new requirements.
- **Use Pull Requests** for all changes; all PRs are reviewed.

For more information on contributing, see the "参与贡献" section in [README.md:193-201]().

---

## 7. Additional Resources

- [Project Overview](#1)
- [Getting Started](#2)
- [Configuration Guide](#2.2)
- [Backend Components](#4)
- [Deployment](#6)

---

**End of Development Guide**

---

