<!-- source: DeepWiki mcp.deepwiki.com · repo open-metadata/OpenMetadata · page 5 Development and Deployment · fetched 2026-11-19 -->

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/prepare-for-docker-build-and-push/action.yml](.github/actions/prepare-for-docker-build-and-push/action.yml)
- [.github/workflows/airflow-apis-tests.yml](.github/workflows/airflow-apis-tests.yml)
- [.github/workflows/docker-openmetadata-db.yml](.github/workflows/docker-openmetadata-db.yml)
- [.github/workflows/docker-openmetadata-ingestion-base-slim.yml](.github/workflows/docker-openmetadata-ingestion-base-slim.yml)
- [.github/workflows/docker-openmetadata-ingestion-base.yml](.github/workflows/docker-openmetadata-ingestion-base.yml)
- [.github/workflows/docker-openmetadata-ingestion.yml](.github/workflows/docker-openmetadata-ingestion.yml)
- [.github/workflows/docker-openmetadata-postgres.yml](.github/workflows/docker-openmetadata-postgres.yml)
- [.github/workflows/docker-openmetadata-server.yml](.github/workflows/docker-openmetadata-server.yml)
- [.github/workflows/py-sonarcloud-nightly.yml](.github/workflows/py-sonarcloud-nightly.yml)
- [.github/workflows/python-packages-publish.yml](.github/workflows/python-packages-publish.yml)
- [.github/workflows/ui-checkstyle.yml](.github/workflows/ui-checkstyle.yml)
- [Makefile](Makefile)
- [README.md](README.md)
- [common/pom.xml](common/pom.xml)
- [docker/development/Dockerfile](docker/development/Dockerfile)
- [docker/docker-compose-quickstart/Dockerfile](docker/docker-compose-quickstart/Dockerfile)
- [docker/openmetadata-start.sh](docker/openmetadata-start.sh)
- [ingestion/README.md](ingestion/README.md)
- [ingestion/sonar-project.properties](ingestion/sonar-project.properties)
- [openmetadata-clients/openmetadata-java-client/pom.xml](openmetadata-clients/openmetadata-java-client/pom.xml)
- [openmetadata-clients/pom.xml](openmetadata-clients/pom.xml)
- [openmetadata-dist/pom.xml](openmetadata-dist/pom.xml)
- [openmetadata-service/pom.xml](openmetadata-service/pom.xml)
- [openmetadata-shaded-deps/elasticsearch-dep/pom.xml](openmetadata-shaded-deps/elasticsearch-dep/pom.xml)
- [openmetadata-shaded-deps/opensearch-dep/pom.xml](openmetadata-shaded-deps/opensearch-dep/pom.xml)
- [openmetadata-shaded-deps/pom.xml](openmetadata-shaded-deps/pom.xml)
- [openmetadata-spec/pom.xml](openmetadata-spec/pom.xml)
- [openmetadata-ui/pom.xml](openmetadata-ui/pom.xml)
- [pom.xml](pom.xml)
- [scripts/check_prerequisites.sh](scripts/check_prerequisites.sh)
- [scripts/update_version.py](scripts/update_version.py)

</details>



This page provides an overview of the development workflow, build processes, and deployment strategies for OpenMetadata. The platform uses a multi-language build system coordinating Java backend services, a React frontend, and Python ingestion components, all orchestrated through Maven and GitHub Actions.

**Key Development Components:**
- **Build System:** Maven multi-module project with frontend plugin integration ([Maven Build and Packaging](#5.1)).
- **CI/CD Pipeline:** GitHub Actions workflows with security gates and parallel testing ([CI/CD Workflows](#5.2)).
- **Testing Strategy:** Unit, integration, and E2E tests across all layers ([Testing Strategy](#5.3)).
- **Deployment:** Docker-based deployment with support for MySQL and PostgreSQL backends.

For backend service runtime configuration, see [Configuration and Deployment](#2.6). For system architecture details, see [System Architecture](#1.1).

## Development Workflow Overview

OpenMetadata follows a Git-based development workflow with automated quality gates. The development process integrates multiple technologies and build systems.

**Development Environment Setup - Java Backend**

```mermaid
graph LR
    Prerequisites["Prerequisites:<br/>- Java 21<br/>- Maven 3.8+<br/>- Docker"] --> Clone["git clone<br/>OpenMetadata repo"]
    Clone --> MavenBuild["mvn clean package"]
    MavenBuild --> RunLocal["docker/run_local_docker.sh"]
    RunLocal --> DevServer["OpenMetadataApplication<br/>localhost:8585"]
```

**Development Environment Setup - Python Ingestion**

```mermaid
graph LR
    PythonSetup["Python 3.10+"] --> VirtualEnv["python3 -m venv env"]
    VirtualEnv --> InstallDeps["make install_all"]
    InstallDeps --> RunTests["make run_python_tests"]
```

Sources: [docker/docker-compose-quickstart/Dockerfile:13-20](), [docker/development/Dockerfile:13-19](), [Makefile:10-11](), [Makefile:13-16](), [Makefile:18-20]()

### Build System Architecture

OpenMetadata uses Maven to coordinate builds across all components:

| Component | Build Tool | Entry Point |
|-----------|-----------|-------------|
| Java Backend | Maven | [openmetadata-service/pom.xml:11-13]() |
| React Frontend | Yarn via Maven | [openmetadata-ui/pom.xml:1-20]() |
| Python Ingestion | setup.py + pip | `ingestion/setup.py` |
| Distribution | Maven Assembly | [openmetadata-dist/pom.xml:1-50]() |

The root POM ([pom.xml:31-44]()) defines modules including `openmetadata-service`, `openmetadata-ui`, `openmetadata-spec`, `openmetadata-sdk`, and `openmetadata-dist`. The build system supports:
- **Parallel Module Builds:** Multi-threaded compilation.
- **Profile-Based Builds:** Support for release and packaging profiles ([openmetadata-clients/openmetadata-java-client/pom.xml:117-120]()).
- **Cross-Language Integration:** Maven frontend plugin for Node.js/Yarn execution.

**Key Build Properties:**
- Java 21 target ([pom.xml:72-75](), [openmetadata-clients/openmetadata-java-client/pom.xml:15-17]()).
- Dropwizard 5.0.0 ([pom.xml:77]()).
- React 18 with Vite build system.
- Python 3.10+ compatibility ([.github/workflows/py-sonarcloud-nightly.yml:27]()).

For detailed Maven configuration and build profiles, see [Maven Build and Packaging](#5.1).

Sources: [pom.xml:31-44](), [pom.xml:72-77](), [openmetadata-clients/openmetadata-java-client/pom.xml:15-17](), [openmetadata-clients/openmetadata-java-client/pom.xml:117-120](), [openmetadata-service/pom.xml:11-13](), [openmetadata-ui/pom.xml:1-20](), [openmetadata-dist/pom.xml:1-50](), [.github/workflows/py-sonarcloud-nightly.yml:27]()

## CI/CD Pipeline Overview

GitHub Actions orchestrates the entire CI/CD pipeline with security gates, parallel testing, and quality checks.

### CI/CD Workflow Architecture

```mermaid
graph TB
    PR["Pull Request<br/>pull_request_target"] --> SecurityGate["Security Gate:<br/>1. Team Label Check<br/>2. safe to test Label"]
    
    SecurityGate --> ParallelChecks["Parallel Validation"]
    
    ParallelChecks --> CodeStyle["Code Style:<br/>java-checkstyle.yml<br/>py-checkstyle.yml<br/>ui-checkstyle.yml"]
    ParallelChecks --> UnitTests["Unit Tests:<br/>maven-build.yml<br/>py-tests.yml<br/>airflow-apis-tests.yml"]
    ParallelChecks --> E2E["E2E Tests:<br/>playwright-mysql-e2e.yml<br/>playwright-postgresql-e2e.yml"]
    
    CodeStyle --> Quality["Quality Gates:<br/>SonarCloud Analysis"]
    UnitTests --> Quality
    E2E --> Quality
    
    Quality --> MergeGate["Merge Gate:<br/>All Checks Pass"]
```

**Security Model:** The security gate ([.github/workflows/docker-openmetadata-server.yml:48-64]()) requires:
1. Wait for `Team Label` check completion ([.github/workflows/docker-openmetadata-server.yml:53]()).
2. Verify `safe to test` label applied by a maintainer ([.github/workflows/docker-openmetadata-server.yml:62]()).

### Workflow Execution Matrix

| Workflow File | Trigger | Matrix |
|---------------|---------|--------|
| `py-tests.yml` | PR + label | Python 3.10, 3.11, 3.12 ([.github/workflows/py-sonarcloud-nightly.yml:27]()) |
| `playwright-mysql-e2e.yml` | PR + label | 2 shards ([.github/workflows/docker-openmetadata-db.yml:49-50]()) |
| `playwright-postgresql-e2e.yml` | PR + label | 6 shards ([.github/workflows/docker-openmetadata-postgres.yml:106-107]()) |

**Sharding Strategy:** Playwright E2E tests use sharding for parallelization. For example, PostgreSQL uses 6 shards where Shard 1 runs specific `DataAssetRules` and `Basic` tests, while Shards 2-6 distribute common chromium tests ([.github/workflows/docker-openmetadata-postgres.yml:152-170]()).

For detailed workflow configuration and test orchestration, see [CI/CD Workflows](#5.2).

Sources: [.github/workflows/docker-openmetadata-server.yml:48-64](), [.github/workflows/docker-openmetadata-postgres.yml:106-107](), [.github/workflows/docker-openmetadata-postgres.yml:152-170](), [.github/workflows/docker-openmetadata-db.yml:49-50](), [.github/workflows/py-sonarcloud-nightly.yml:27]()

## Testing Strategy Overview

OpenMetadata implements a multi-layered testing strategy including unit, integration, and comprehensive E2E testing.

### Testing Architecture by Layer

```mermaid
graph TB
    subgraph "Backend Testing - Java"
        JUnitTests["JUnit Jupiter 5.11.4<br/>Unit Tests"]
        Testcontainers["Testcontainers<br/>Integration Tests"]
    end
    
    subgraph "Ingestion Testing - Python"
        PyTestUnit["nox -s unit-tests<br/>Source/Sink tests"]
        PyTestIntegration["nox -s integration-tests<br/>Database connectors"]
        CLITests["CLI E2E Framework<br/>CliDBBase template"]
    end
    
    subgraph "Frontend Testing"
        PlaywrightE2E["Playwright 1.57.0<br/>E2E Tests"]
    end
    
    JUnitTests --> Sonar["SonarCloud<br/>Analysis"]
    PyTestUnit --> Sonar
    PlaywrightE2E --> Reports["Playwright HTML Reports"]
```

**Test Execution Details:**
- **Java Tests:** JUnit Jupiter 5.11.4 is the standard ([pom.xml:112-113]()).
- **Python Tests:** Uses `nox` for isolated test environments for unit and integration tests ([.github/workflows/py-sonarcloud-nightly.yml:111-193]()).
- **Frontend Tests:** Playwright 1.57.0 handles E2E scenarios ([.github/workflows/docker-openmetadata-postgres.yml:147]()).
- **Database Coverage:** Parallel testing for MySQL ([.github/workflows/docker-openmetadata-db.yml:98]()) and PostgreSQL ([.github/workflows/docker-openmetadata-postgres.yml:135]()).

For detailed test configuration, see [Testing Strategy](#5.3) and [CLI End-to-End Testing Framework](#5.4).

Sources: [pom.xml:112-113](), [.github/workflows/py-sonarcloud-nightly.yml:111-193](), [.github/workflows/docker-openmetadata-postgres.yml:147](), [.github/workflows/docker-openmetadata-db.yml:98](), [.github/workflows/docker-openmetadata-postgres.yml:135]()

## Local Development and Deployment

### Running OpenMetadata Locally

OpenMetadata provides `docker/run_local_docker.sh` for simplified local development. It utilizes Docker Compose to spin up dependencies.

**Docker Compose Configurations:**
- **MySQL Quickstart:** Uses `openmetadata_mysql` and `openmetadata_elasticsearch` ([docker/docker-compose-quickstart/docker-compose.yml:19-58]()).
- **PostgreSQL Quickstart:** Uses `openmetadata_postgresql` and `openmetadata_elasticsearch` ([docker/docker-compose-quickstart/docker-compose-postgres.yml:19-60]()).
- **Development Environment:** Includes an `execute-migrate-all` service that runs `openmetadata-ops.sh migrate` to prepare the database ([docker/development/docker-compose.yml:67-75]()).

### Configuration Files

The main configuration file is [conf/openmetadata.yaml](), which supports environment variable substitution:

```yaml
server:
  enableVirtualThreads: ${SERVER_ENABLE_VIRTUAL_THREAD:-true}
  applicationConnectors:
    - type: http
      port: ${SERVER_PORT:-8585}
```

**Key Configuration Sections:**
- **Server:** Virtual threads (Java 21+), connectors, and thread pools ([conf/openmetadata.yaml:24-83]()).
- **Quality of Service (QoS):** Request admission limits ([conf/openmetadata.yaml:157-163]()).
- **Logging:** Logback configuration with support for JSON and text formats ([conf/openmetadata.yaml:168-186]()).

Sources: [docker/docker-compose-quickstart/docker-compose.yml:19-75](), [docker/development/docker-compose.yml:67-75](), [conf/openmetadata.yaml:24-163]()

## Deployment Strategies

OpenMetadata supports various deployment strategies:
- **Bare Metal/VM:** Using the distribution tarball generated by `openmetadata-dist`.
- **Docker:** Official images for `server`, `db`, and `ingestion`.
- **Kubernetes:** Managed via the OpenMetadata Kubernetes Operator.

For detailed information on the Kubernetes controller and custom resources, see [Kubernetes Operator](#5.5). For programmatic interaction via Java, see [Java SDK](#5.6).

Sources: [pom.xml:31-44](), [docker/docker-compose-quickstart/docker-compose.yml:21-62]()

---

