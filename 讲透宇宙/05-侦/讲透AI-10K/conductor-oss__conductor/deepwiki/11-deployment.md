<!-- source: DeepWiki mcp.deepwiki.com · repo conductor-oss/conductor · page 11 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/deprecate-standalone.yml](.github/workflows/deprecate-standalone.yml)
- [.github/workflows/generate_gh_pages.yml](.github/workflows/generate_gh_pages.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/publish_build.yaml](.github/workflows/publish_build.yaml)
- [.github/workflows/publish_s3.yaml](.github/workflows/publish_s3.yaml)
- [.github/workflows/ui-next-ci.yml](.github/workflows/ui-next-ci.yml)
- [.github/workflows/ui-next-integration-ci.yml](.github/workflows/ui-next-integration-ci.yml)
- [README.md](README.md)
- [deploy.gradle](deploy.gradle)
- [docker/README.md](docker/README.md)
- [docker/conductor-standalone-deprecation/Dockerfile](docker/conductor-standalone-deprecation/Dockerfile)
- [docker/conductor-standalone-deprecation/dockerhub-description.md](docker/conductor-standalone-deprecation/dockerhub-description.md)
- [docker/docker-compose.yaml](docker/docker-compose.yaml)
- [docker/server/Dockerfile](docker/server/Dockerfile)
- [docker/server/bin/startup.sh](docker/server/bin/startup.sh)
- [docker/server/config/config-mysql.properties](docker/server/config/config-mysql.properties)
- [docker/server/config/config-postgres.properties](docker/server/config/config-postgres.properties)
- [docker/server/config/config-redis.properties](docker/server/config/config-redis.properties)
- [docker/server/config/config.properties](docker/server/config/config.properties)
- [docker/ui/Dockerfile](docker/ui/Dockerfile)
- [docker/ui/README.md](docker/ui/README.md)
- [server/src/main/java/com/netflix/conductor/Conductor.java](server/src/main/java/com/netflix/conductor/Conductor.java)

</details>



This document provides an overview of deployment options and operational considerations for Conductor. The platform supports multiple deployment patterns from local development to production environments, with pluggable persistence backends configured at runtime.

**Related pages:**
- [Build System and Dependencies](#11.1) — Explain Gradle configuration, dependency version management, module composition, and build tasks
- [Docker Deployment](#11.2) — Document multi-stage Docker builds, Docker Compose configurations, environment variables, and container orchestration
- [Configuration](#11.3) — Document application.properties, conditional bean configuration, persistence/indexing selection, and Spring Boot integration
- [CI/CD Pipeline](#11.4) — Document GitHub Actions workflows: continuous integration, Maven Central publication, Docker image publishing, and release management

## Deployment Overview

Conductor can be deployed in several ways depending on operational requirements:

| Deployment Method | Use Case | Components |
|-------------------|----------|------------|
| CLI Quickstart | Evaluation, Local Testing | `conductor-cli` (npm) |
| Docker Compose | Local development, testing | Pre-configured stacks with persistence |
| Docker Container | Production / Orchestration | `conductoross/conductor:next` image |
| Source Build | Custom builds | Gradle-based compilation (Java 21) |

The primary distribution is the `conductoross/conductor` Docker image, which bundles the Spring Boot application (port 8080) and the `ui-next` React UI served by nginx (port 5000) into a single container. Persistence backends (Redis, PostgreSQL, MySQL, Cassandra) and indexing engines (Elasticsearch 7, OpenSearch 2/3) are configured through property files selected via the `CONFIG_PROP` environment variable.

Sources: [README.md:33-38](), [README.md:63-68](), [docker/server/Dockerfile:57-85](), [docker/README.md:12-31]()

### Deployment Architecture and Configuration Resolution

**Deployment Component Mapping**

```mermaid
graph TB
    subgraph "Orchestration Layer"
        CLI["conductor-cli<br/>'conductor server start'"]
        DC1["docker-compose.yaml"]
        DC2["docker-compose-postgres.yaml"]
    end
    
    subgraph "conductor:server Container"
        STARTUP["/app/startup.sh<br/>ENTRYPOINT"]
        CONFIG_SELECT{"CONFIG_PROP<br/>env variable"}
        PROPS_REDIS["config-redis.properties<br/>conductor.db.type=redis_standalone"]
        PROPS_PG["config-postgres.properties<br/>conductor.db.type=postgres"]
        JAVA["java -jar conductor-server.jar<br/>com.netflix.conductor.Conductor<br/>:8080"]
        NGINX["nginx<br/>/usr/share/nginx/html<br/>:5000"]
    end
    
    subgraph "Persistence Services"
        REDIS["conductor-redis<br/>redis:6.2.3-alpine<br/>:6379"]
        PG["conductor-postgres<br/>postgres<br/>:5432"]
        ES["conductor-elasticsearch<br/>elasticsearch:7.17.11<br/>:9200"]
    end
    
    subgraph "Build Artifacts"
        GRADLE["./gradlew build<br/>-PindexingBackend=elasticsearch"]
        BOOTJAR["conductor-server-boot.jar<br/>mainClass: com.netflix.conductor.Conductor"]
    end
    
    CLI -->|"Downloads & Runs"| BOOTJAR
    DC1 -->|"CONFIG_PROP=config-redis.properties"| STARTUP
    DC2 -->|"CONFIG_PROP=config-postgres.properties"| STARTUP
    
    STARTUP --> CONFIG_SELECT
    CONFIG_SELECT -->|Redis| PROPS_REDIS
    CONFIG_SELECT -->|Postgres| PROPS_PG
    
    PROPS_REDIS --> JAVA
    PROPS_PG --> JAVA
    STARTUP --> NGINX
    
    JAVA -->|depends_on| REDIS
    JAVA -->|depends_on| PG
    JAVA -->|depends_on| ES
    
    GRADLE --> BOOTJAR
```

This diagram shows how configuration selection flows from deployment tools through environment variables to the Spring Boot application. The `CONFIG_PROP` environment variable selects property files that configure `conductor.db.type` and other Spring properties, which activate different `@ConditionalOnProperty` beans.

Sources: [docker/docker-compose.yaml:4-10](), [docker/server/Dockerfile:70-85](), [docker/README.md:26-32](), [README.md:33-45]()

## Deployment Patterns

### Local Quickstart
For the fastest setup, use the Conductor CLI. This downloads the latest server JAR and runs it locally:

```shell
npm install -g @conductor-oss/conductor-cli
conductor server start
```

Sources: [README.md:33-36]()

### Docker Compose
Pre-configured Docker Compose stacks provide complete environments with persistence and indexing:

| Configuration File | Backend Stack |
|--------------------|---------------|
| `docker-compose.yaml` | Redis + Elasticsearch 7 |
| `docker-compose-postgres.yaml` | Postgres + Elasticsearch 7 |
| `docker-compose-redis-os2.yaml` | Redis + OpenSearch 2.x |

```bash
# Start with default stack
docker compose -f docker/docker-compose.yaml up
```

Sources: [docker/docker-compose.yaml:40-68](), [docker/README.md:47-54]()

### CI/CD Pipeline and Artifacts
Conductor utilizes GitHub Actions for continuous integration and multi-platform distribution.

**Pipeline to Code Association**

```mermaid
graph LR
    subgraph "GitHub Actions"
        CI_YML[".github/workflows/ci.yml"]
        PUB_BUILD[".github/workflows/publish_build.yaml"]
        PUB_MAVEN[".github/workflows/publish.yml"]
    end

    subgraph "Build Tasks"
        GRADLE_BUILD["./gradlew build"]
        GRADLE_PUB["./gradlew publish"]
        PNPM_BUILD["pnpm build<br/>(ui-next)"]
    end

    subgraph "Output Entities"
        DOCKER_IMG["conductoross/conductor:next"]
        MAVEN_ART["Maven Central<br/>Artifacts"]
        S3_JAR["S3: conductor-server-latest.jar"]
    end

    CI_YML --> GRADLE_BUILD
    PUB_BUILD --> PNPM_BUILD
    PNPM_BUILD --> GRADLE_BUILD
    GRADLE_BUILD --> DOCKER_IMG
    PUB_MAVEN --> GRADLE_PUB
    GRADLE_PUB --> MAVEN_ART
```

Sources: [.github/workflows/ci.yml:87-93](), [.github/workflows/publish_build.yaml:57-66](), [.github/workflows/publish.yml:35-40]()

## Operational Considerations

### Resource Management
- **Java 21**: The system requires a Java 21 runtime. CI builds use Zulu JDK 21.
- **Memory**: The UI build requires significant memory (`NODE_OPTIONS=--max-old-space-size=4096`).
- **Disk Space**: CI workflows include steps to free disk space on runners (`/usr/share/dotnet`, `/usr/local/lib/android`), indicating a substantial build footprint.

Sources: [.github/workflows/ci.yml:61-72](), [.github/workflows/publish_build.yaml:62](), [docker/server/Dockerfile:12]()

### Health and Monitoring
- **Healthcheck**: The Docker image includes a health check using `curl` against `http://localhost:8080/health`.
- **Nginx**: Used in the Docker image to serve the `ui-next` static assets and proxy API requests.

Sources: [docker/server/Dockerfile:83](), [docker/server/Dockerfile:78]()

### Persistence Configuration
The `conductor.db.type` property is the primary switch for backend selection. Supported types include `postgres`, `redis_standalone`, `mysql`, and `cassandra`.

Sources: [docker/README.md:26-31](), [docker/server/config/config.properties:10-31]()

---

