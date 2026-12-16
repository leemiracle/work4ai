<!-- source: DeepWiki mcp.deepwiki.com · repo Stonewuu/ai-fusion-video · page 7 Deployment & Infrastructure · fetched 2026-11-12 -->

# Deployment & Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- .github/workflows/docker-publish.yml
- .gitignore
- README.md
- README_EN.md
- ai-fusion-video-web/Dockerfile
- ai-fusion-video-web/lib/api/client.ts
- ai-fusion-video-web/lib/api/team.ts
- ai-fusion-video/Dockerfile
- ai-fusion-video/docker-build/.gitignore
- ai-fusion-video/docker-build/Dockerfile
- ai-fusion-video/src/main/resources/application.yaml
- docker-compose.build.yml
- docker-compose.yml

</details>



This section provides a high-level overview of the deployment strategies, infrastructure components, and CI/CD pipelines for the **融光 (AI Fusion Video)** platform. The system is designed for containerized environments, utilizing a decoupled architecture that separates the Spring Boot backend, Next.js frontend, and supporting data services.

## Infrastructure Overview

The application infrastructure consists of four primary functional layers: the Reverse Proxy (Nginx), the Application Layer (Frontend/Backend), the Data Layer (MySQL/Redis), and the Persistent Storage (Local/S3).

### Infrastructure Topology

The following diagram illustrates the relationship between infrastructure components and the code entities that define their configuration.

**System Infrastructure Map**
```mermaid
graph TD
    subgraph "Public Access"
        "UserBrowser" --> "Nginx [fusion-nginx]"
    end

    subgraph "ApplicationLayer"
        "Nginx [fusion-nginx]" -- "/api/*" --> "Backend [fusion-backend]"
        "Nginx [fusion-nginx]" -- "/*" --> "Frontend [fusion-frontend]"
    end

    subgraph "DataLayer"
        "Backend [fusion-backend]" -- "JDBC" --> "MySQL [fusion-mysql]"
        "Backend [fusion-backend]" -- "Lettuce" --> "Redis [fusion-redis]"
    end

    subgraph "StorageLayer"
        "Backend [fusion-backend]" -- "Local File System" --> "MediaData [/app/data/media]"
    end

    style "Nginx [fusion-nginx]" stroke-dasharray: 5 5
    style "Backend [fusion-backend]" stroke-width: 2px
```
**Sources:**
- [docker-compose.yml:8-99]()
- [ai-fusion-video/docker-build/Dockerfile:22-27]()
- [ai-fusion-video-web/Dockerfile:45-47]()

## Deployment Options

The project supports multiple deployment methods:

1.  **Docker Compose Unified (Recommended):** Orchestrates the entire stack including databases and proxies using pre-built images. For details, see [Docker & CI/CD](#7.1).
2.  **Docker Compose Build:** Builds images locally from source using `docker-compose.build.yml`.
3.  **Docker Compose Separated:** Deploys frontend and backend independently with custom domain names using `docker-compose.separated.yml` overrides.
4.  **Manual Build:** Involves building the Java JAR via Maven and the Next.js standalone output via pnpm.

### Component Configuration

| Component | Technology | Default Port | Configuration Source |
| :--- | :--- | :--- | :--- |
| **Backend** | Spring Boot 3.5 | `18080` | [ai-fusion-video/docker-build/Dockerfile:22-22]() |
| **Frontend** | Next.js 16 | `3000` | [ai-fusion-video-web/Dockerfile:45-45]() |
| **Proxy** | Nginx | `8080` | [docker-compose.yml:93-94]() |
| **Database** | MySQL 8.0 | `3306` | [docker-compose.yml:10-11]() |
| **Cache** | Redis 7/8.6 | `6379` | [docker-compose.yml:33-33]() |

**Sources:**
- [docker-compose.yml:10-94]()
- [ai-fusion-video/docker-build/Dockerfile:22-22]()
- [ai-fusion-video-web/Dockerfile:45-45]()

## CI/CD Pipeline

The project uses GitHub Actions to automate the build and distribution process. The pipeline is triggered by version tags (e.g., `v1.0.0`) and performs multi-architecture builds for both `linux/amd64` and `linux/arm64` platforms.

**CI/CD Build Workflow**
```mermaid
sequenceDiagram
    participant Git as "GitTag [v*]"
    participant GHA as "GitHubActions [docker-publish.yml]"
    participant Maven as "mvnw package"
    participant Pnpm as "pnpm build"
    participant Hub as "DockerHub"

    Git->>GHA: "Push Tag"
    GHA->>Maven: "Build app.jar"
    GHA->>Pnpm: "Build .next/standalone"
    Maven->>GHA: "JAR Artifact"
    Pnpm->>GHA: "Standalone Artifact"
    GHA->>Hub: "Push stonewuu/ai-fusion-video"
    GHA->>Hub: "Push stonewuu/ai-fusion-video-web"
```
**Sources:**
- [.github/workflows/docker-publish.yml:3-7]()
- [.github/workflows/docker-publish.yml:30-35]()
- [.github/workflows/docker-publish.yml:65-88]()

## Detailed Infrastructure Guides

For specific implementation details regarding deployment, reverse proxy configuration, and runtime parameters, refer to the child pages:

### [Docker & CI/CD](#7.1)
Details the multi-stage `Dockerfile` structures for backend and frontend [ai-fusion-video/Dockerfile:1-52](), [ai-fusion-video-web/Dockerfile:1-47](), the GitHub Actions publish workflow [.github/workflows/docker-publish.yml:1-88](), compose variants, and development environment settings.

### [Nginx & Reverse Proxy](#7.2)
Documents the Nginx configuration within Docker Compose deployments, routing rules between the Next.js frontend and Spring Boot backend, media serving (`/media`), CORS settings, and separated-domain deployments.

### [Runtime Configuration Profiles](#7.3)
Covers configuration properties (`application.yaml` vs `local`/`docker` profiles), `AgentScopeV2Properties` and `AgentScopeRuntimeProperties` bindings [ai-fusion-video/src/main/resources/application.yaml:68-100](), environment variables (`.env.example`) [.env.example:1-46](), time zones, virtual threads, and Flyway/MyBatis settings.

**Sources:**
- [ai-fusion-video/src/main/resources/application.yaml:1-100]()
- [.env.example:1-46]()
- [.github/workflows/docker-publish.yml:1-88]()

---

