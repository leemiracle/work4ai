<!-- source: DeepWiki mcp.deepwiki.com · repo makeplane/plane · page 6 Deployment and Infrastructure · fetched 2026-11-19 -->

# Deployment and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [AGENTS.md](AGENTS.md)
- [apps/admin/Dockerfile.admin](apps/admin/Dockerfile.admin)
- [apps/api/Dockerfile.api](apps/api/Dockerfile.api)
- [apps/api/tests/RUNNING_TESTS.md](apps/api/tests/RUNNING_TESTS.md)
- [apps/live/Dockerfile.live](apps/live/Dockerfile.live)
- [apps/proxy/Dockerfile.ce](apps/proxy/Dockerfile.ce)
- [apps/space/Dockerfile.space](apps/space/Dockerfile.space)
- [apps/web/Dockerfile.web](apps/web/Dockerfile.web)
- [deployments/aio/community/Dockerfile](deployments/aio/community/Dockerfile)
- [deployments/aio/community/supervisor.conf](deployments/aio/community/supervisor.conf)
- [docker-compose-local.yml](docker-compose-local.yml)
- [docker-compose-test.yml](docker-compose-test.yml)
- [docker-compose.yml](docker-compose.yml)

</details>



## Purpose and Scope

This page provides an overview of Plane's deployment architecture, infrastructure requirements, and production setup options. It describes the containerized service topology, infrastructure dependencies (PostgreSQL, Valkey, RabbitMQ, MinIO), and the available deployment methods including Docker Compose, Docker Swarm, Kubernetes, and the All-In-One (AIO) image.

As a parent page, this section introduces high-level concepts and links to detailed child pages:

| Page | Title | Contents |
|------|-------|----------|
| [Deployment Options](#6.1) | Deployment Options | Overview of cloud vs self-hosting: Docker Compose, Swarm, Kubernetes, and AIO images |
| [CI/CD Pipeline](#6.2) | CI/CD Pipeline | Detailed documentation of GitHub Actions workflows, multi-arch builds, lint/CodeQL checks, and releases |
| [Docker Images and Proxy](#6.3) | Docker Images and Proxy | Multi-stage Dockerfiles for each app, Caddy proxy configuration, supervisor orchestration, and container architecture |
| [Self-Hosting Guide](#6.4) | Self-Hosting Guide | Complete guide to self-hosting with the CLI installer, Swarm, Kubernetes Helm chart, backups/restore, and the AIO image |
| [Environment Configuration](#6.5) | Environment Configuration | Documentation of environment variables, instance configuration variables, secrets, and settings management |

For local development setup, see page [Local Development Setup](#2.1).

**Sources**: [docker-compose.yml:1-177](), [.env.example:1-56]()

---

## Deployment Architecture Overview

Plane is deployed as a set of containerized microservices. The architecture separates frontend applications, backend API, background workers, collaboration server, and infrastructure services behind an edge proxy layer.

### Production Service Topology

**Diagram: Production container topology and routing (docker-compose.yml)**

```mermaid
graph TB
    subgraph "External Access"
        CLIENT["Client Browser"]
    end

    subgraph "Edge Layer"
        PROXY["proxy\ncontainer_name: proxy\nimage: plane-proxy\nDockerfile: apps/proxy/Dockerfile.ce\nPorts: LISTEN_HTTP_PORT:80 / LISTEN_HTTPS_PORT:443"]
    end

    subgraph "Frontend Applications"
        WEB["web\ncontainer_name: web\nimage: plane-frontend\nDockerfile: apps/web/Dockerfile.web"]
        ADMIN["admin\ncontainer_name: admin\nimage: plane-admin\nDockerfile: apps/admin/Dockerfile.admin"]
        SPACE["space\ncontainer_name: space\nimage: plane-space\nDockerfile: apps/space/Dockerfile.space"]
    end

    subgraph "Backend Services"
        API["api\ncontainer_name: api\nimage: plane-backend\nDockerfile: apps/api/Dockerfile.api\nentrypoint: docker-entrypoint-api.sh"]
        WORKER["worker\ncontainer_name: bgworker\nimage: plane-backend\nentrypoint: docker-entrypoint-worker.sh"]
        BEAT["beat-worker\ncontainer_name: beatworker\nimage: plane-backend\nentrypoint: docker-entrypoint-beat.sh"]
        MIGRATOR["migrator\ncontainer_name: plane-migrator\nimage: plane-backend\nentrypoint: docker-entrypoint-migrator.sh\nrestart: no"]
    end

    subgraph "Real-time"
        LIVE["live\ncontainer_name: plane-live\nimage: plane-live\nDockerfile: apps/live/Dockerfile.live\nHocuspocus WebSocket"]
    end

    subgraph "Infrastructure Services"
        DB["plane-db\ncontainer_name: plane-db\nimage: postgres:15.7-alpine\nvolume: pgdata"]
        REDIS["plane-redis\ncontainer_name: plane-redis\nimage: valkey/valkey:7.2.11-alpine\nvolume: redisdata"]
        MQ["plane-mq\ncontainer_name: plane-mq\nimage: rabbitmq:3.13.6-management-alpine\nvolume: rabbitmq_data"]
        MINIO["plane-minio\ncontainer_name: plane-minio\nimage: minio/minio\nvolume: uploads"]
    end

    CLIENT -->|"HTTPS"| PROXY

    PROXY -->|"/"| WEB
    PROXY -->|"/god-mode/"| ADMIN
    PROXY -->|"/spaces/"| SPACE
    PROXY -->|"/api/"| API
    PROXY -->|"/live/"| LIVE
    PROXY -->|"/uploads/"| MINIO

    WEB & ADMIN & SPACE -->|"REST"| API
    WEB & SPACE -->|"WebSocket"| LIVE

    API --> DB
    API --> REDIS
    API --> MQ
    API --> MINIO

    WORKER -->|"consume"| MQ
    WORKER --> DB
    WORKER --> REDIS

    BEAT -->|"schedule"| MQ
    BEAT --> DB
    BEAT --> REDIS

    MIGRATOR -->|"migrations"| DB
    LIVE --> REDIS
```

**Sources**: [docker-compose.yml:1-177](), [.env.example:1-56](), [apps/proxy/Dockerfile.ce:1-45]()

---

## 6.1. Deployment Options

Plane supports multiple deployment paradigms depending on scale and infrastructure preferences. For managed deployments, Plane Cloud provides a fully hosted SaaS experience. For self-hosted deployments, users can choose between standard Docker Compose setups for single-node deployments, Docker Swarm for lightweight multi-node clustering, and Kubernetes Helm charts for enterprise-grade orchestration. Additionally, All-In-One (AIO) container images combine multiple services into a single runtime for simple testing or embedded use cases.

For detailed architecture trade-offs and deployment methods, see [Deployment Options](#6.1).

**Sources**: [docker-compose.yml:1-177](), [deployments/aio/community/Dockerfile:1-100]()

---

## 6.2. CI/CD Pipeline

The Plane CI/CD infrastructure is driven by GitHub Actions workflows that automate linting, CodeQL security analysis, multi-architecture image builds (supporting `linux/amd64` and `linux/arm64`), and release tagging. Build pipelines leverage Turborepo caching and Docker Buildx to optimize build speeds across the monorepo packages and applications.

For detailed documentation of workflows, checks, and release artifacts, see [CI/CD Pipeline](#6.2).

**Sources**: [apps/web/Dockerfile.web:1-128](), [apps/admin/Dockerfile.admin:1-130]()

---

## 6.3. Docker Images and Proxy

Each application in the monorepo (`web`, `admin`, `space`, `live`, and `api`) builds from specialized multi-stage Dockerfiles designed to minimize image size and eliminate runtime vulnerabilities. Edge routing and TLS termination are handled by a Caddy-based proxy (`apps/proxy/Dockerfile.ce`). In All-In-One environments, `supervisor` orchestrates service processes within a single container boundary [deployments/aio/community/supervisor.conf:1-100]().

For detailed multi-stage builds, Caddy configurations, and supervisor setups, see [Docker Images and Proxy](#6.3).

**Sources**: [apps/web/Dockerfile.web:1-128](), [apps/admin/Dockerfile.admin:1-130](), [apps/space/Dockerfile.space:1-114](), [apps/live/Dockerfile.live:1-85](), [deployments/aio/community/supervisor.conf:1-100]()

---

## 6.4. Self-Hosting Guide

Self-hosting Plane is streamlined via the interactive CLI installer, Docker Compose templates, Swarm configurations, and Kubernetes Helm charts. Administrators can manage data persistence, perform database migrations, and execute backup and restore procedures for PostgreSQL, Valkey, and S3-compatible object storage (such as MinIO).

For complete self-hosting instructions and helm configuration, see [Self-Hosting Guide](#6.4).

**Sources**: [docker-compose.yml:1-177](), [docker-compose-test.yml:1-156]()

---

## 6.5. Environment Configuration

Plane relies on standardized environment files (such as `.env.example`) to configure database connections, Redis/Valkey endpoints, RabbitMQ message brokers, AWS S3 storage buckets, and security secrets [/.env.example:1-56](). Instance-level settings can be dynamically adjusted through environment variables or the God Mode admin console.

For comprehensive documentation of instance settings, environment variables, and secrets management, see [Environment Configuration](#6.5).

**Sources**: [.env.example:1-56]()

---

