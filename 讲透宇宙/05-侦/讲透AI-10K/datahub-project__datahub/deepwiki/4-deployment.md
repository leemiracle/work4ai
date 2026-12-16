<!-- source: DeepWiki mcp.deepwiki.com · repo datahub-project/datahub · page 4 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/ci-optimization/action.yml](.github/actions/ci-optimization/action.yml)
- [.github/actions/docker-custom-build-and-push/action.yml](.github/actions/docker-custom-build-and-push/action.yml)
- [.github/scripts/docker_helpers.sh](.github/scripts/docker_helpers.sh)
- [.github/scripts/docker_logs.sh](.github/scripts/docker_logs.sh)
- [.github/workflows/actions.yml](.github/workflows/actions.yml)
- [.github/workflows/agent-context.yml](.github/workflows/agent-context.yml)
- [.github/workflows/close-stale-issues.yml](.github/workflows/close-stale-issues.yml)
- [.github/workflows/contributor-open-pr-comment.yml](.github/workflows/contributor-open-pr-comment.yml)
- [.github/workflows/quickstart-test.yml](.github/workflows/quickstart-test.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [buildSrc/build.gradle](buildSrc/build.gradle)
- [datahub-actions/build.gradle](datahub-actions/build.gradle)
- [docker/README.md](docker/README.md)
- [docker/build.gradle](docker/build.gradle)
- [docker/datahub-actions/Dockerfile](docker/datahub-actions/Dockerfile)
- [docker/datahub-actions/README.md](docker/datahub-actions/README.md)
- [docker/datahub-actions/start.sh](docker/datahub-actions/start.sh)
- [docker/datahub-ingestion-base/Dockerfile](docker/datahub-ingestion-base/Dockerfile)
- [docker/datahub-ingestion-base/build.gradle](docker/datahub-ingestion-base/build.gradle)
- [docker/datahub-ingestion/Dockerfile](docker/datahub-ingestion/Dockerfile)
- [docker/datahub-ingestion/build.gradle](docker/datahub-ingestion/build.gradle)
- [docker/elasticsearch/env/docker.env](docker/elasticsearch/env/docker.env)
- [docker/mariadb/docker-compose.mariadb.yml](docker/mariadb/docker-compose.mariadb.yml)
- [docker/mysql/docker-compose.mysql.yml](docker/mysql/docker-compose.mysql.yml)
- [docker/profiles/README.md](docker/profiles/README.md)
- [docker/profiles/docker-compose.actions.yml](docker/profiles/docker-compose.actions.yml)
- [docker/profiles/docker-compose.frontend.yml](docker/profiles/docker-compose.frontend.yml)
- [docker/profiles/docker-compose.gms.yml](docker/profiles/docker-compose.gms.yml)
- [docker/profiles/docker-compose.prerequisites.yml](docker/profiles/docker-compose.prerequisites.yml)
- [docker/profiles/empty.env](docker/profiles/empty.env)
- [docker/profiles/empty2.env](docker/profiles/empty2.env)
- [docker/quickstart/docker-compose.quickstart-profile.yml](docker/quickstart/docker-compose.quickstart-profile.yml)
- [docker/quickstart/quickstart_version_mapping.yaml](docker/quickstart/quickstart_version_mapping.yaml)
- [docker/snippets/ingestion_base.template](docker/snippets/ingestion_base.template)
- [docker/snippets/ingestion_full_deps](docker/snippets/ingestion_full_deps)
- [docker/snippets/mssql_odbc.sh](docker/snippets/mssql_odbc.sh)
- [docker/snippets/oracle_instantclient.sh](docker/snippets/oracle_instantclient.sh)
- [docker/snippets/setup_java_runtime.sh](docker/snippets/setup_java_runtime.sh)
- [docker/snippets/ubuntu_python_base](docker/snippets/ubuntu_python_base)
- [docs-website/static/img/logos/companies/adevinta.png](docs-website/static/img/logos/companies/adevinta.png)
- [docs-website/static/img/logos/companies/udemy.png](docs-website/static/img/logos/companies/udemy.png)
- [docs-website/static/img/logos/companies/wikimedia-foundation.png](docs-website/static/img/logos/companies/wikimedia-foundation.png)
- [docs/CODE_OF_CONDUCT.md](docs/CODE_OF_CONDUCT.md)
- [docs/developers.md](docs/developers.md)
- [docs/docker/development.md](docs/docker/development.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/roadmap.md](docs/roadmap.md)
- [docs/townhall-history.md](docs/townhall-history.md)
- [docs/townhalls.md](docs/townhalls.md)
- [docs/troubleshooting/build.md](docs/troubleshooting/build.md)
- [gradle.properties](gradle.properties)
- [gradle/docker/docker.gradle](gradle/docker/docker.gradle)
- [metadata-ingestion/cli-ingestion.md](metadata-ingestion/cli-ingestion.md)
- [metadata-ingestion/datahub-skills.md](metadata-ingestion/datahub-skills.md)
- [metadata-ingestion/sink_overview.md](metadata-ingestion/sink_overview.md)
- [metadata-ingestion/src/datahub/cli/docker_check.py](metadata-ingestion/src/datahub/cli/docker_check.py)
- [metadata-ingestion/src/datahub/cli/docker_cli.py](metadata-ingestion/src/datahub/cli/docker_cli.py)
- [metadata-ingestion/src/datahub/cli/quickstart_versioning.py](metadata-ingestion/src/datahub/cli/quickstart_versioning.py)
- [metadata-ingestion/tests/unit/cli/docker/test_docker_cli.py](metadata-ingestion/tests/unit/cli/docker/test_docker_cli.py)
- [metadata-ingestion/tests/unit/cli/docker/test_quickstart_version_mapping.py](metadata-ingestion/tests/unit/cli/docker/test_quickstart_version_mapping.py)
- [metadata-io/src/test/java/io/datahubproject/test/search/OpenSearchTestContainer.java](metadata-io/src/test/java/io/datahubproject/test/search/OpenSearchTestContainer.java)
- [mise.toml](mise.toml)
- [python-build/generate_ingestion_docker.py](python-build/generate_ingestion_docker.py)
- [python-build/version_updater.py](python-build/version_updater.py)
- [repositories.gradle](repositories.gradle)
- [smoke-test/cypress-dev.sh](smoke-test/cypress-dev.sh)
- [smoke-test/run-quickstart.sh](smoke-test/run-quickstart.sh)
- [smoke-test/set-cypress-creds.sh](smoke-test/set-cypress-creds.sh)
- [smoke-test/set-test-env-vars.sh](smoke-test/set-test-env-vars.sh)

</details>



This document provides an overview of deployment options and infrastructure requirements for DataHub. It covers Docker-based deployment methods, configuration options, and infrastructure considerations for running DataHub.

- For a detailed guide to Docker Compose deployment and development workflows, see page [4.1]().
- For the authentication and authorization system configuration, see page [4.2]().
- For version-by-version upgrade instructions and breaking changes, see page [4.3]().

## Architecture Overview

DataHub operates as a distributed system. The diagram below maps logical roles to the actual Docker service and image names used in the compose files.

**DataHub Deployment Component Map**

```mermaid
graph TD
    subgraph "Infrastructure"
        broker["broker\n(cp-kafka)"]
        mysql["mysql\n(mysql:8.2)"]
        postgres["postgres\n(postgres:15-alpine)"]
        elasticsearch["search\n(opensearch / elasticsearch)"]
        neo4j["neo4j\n(neo4j:4.4.9-community)\noptional"]
    end

    subgraph "Setup Jobs (run-once)"
        datahub_upgrade["datahub-upgrade\n(datahub-upgrade -u SystemUpdate)"]
    end

    subgraph "Core Services"
        datahub_gms["datahub-gms\n:8080"]
        mae_consumer["mae-consumer-job\n(datahub-mae-consumer)"]
        mce_consumer["mce-consumer-job\n(datahub-mce-consumer)"]
        datahub_frontend["datahub-frontend\n:9002"]
        datahub_actions["datahub-actions"]
    end

    broker --> datahub_upgrade
    mysql --> datahub_upgrade
    postgres --> datahub_upgrade
    elasticsearch --> datahub_upgrade
    neo4j --> datahub_upgrade

    datahub_upgrade --> datahub_gms

    datahub_gms --> mae_consumer
    datahub_gms --> mce_consumer
    datahub_gms --> datahub_frontend
    datahub_gms --> datahub_actions
```

Sources: [docker/profiles/docker-compose.gms.yml:76-150](), [docker/profiles/docker-compose.prerequisites.yml:1-150](), [docker/build.gradle:119-160]()

## Deployment Options

| Method | Use Case | Entry Point | Complexity |
|--------|----------|-------------|------------|
| `datahub docker quickstart` CLI | Local evaluation | `datahub docker quickstart` (see page [3.1]()) | Low |
| Gradle quickstart tasks | Developer workflow | `./gradlew quickstart` / `quickstartDebug` | Low–Medium |
| Docker Compose profiles | Custom/production Docker | `docker compose --profile <name> up` | Medium |
| Kubernetes / Helm | Production | Helm charts (separate repo) | High |

Sources: [docker/build.gradle:119-212](), [docs/quickstart.md:76-133]()

## Prerequisites

Before deploying DataHub, ensure you have the following:

1. **Docker Engine** and **Docker Compose** v2 (checked by `check_docker_quickstart` in `docker_cli.py`). [docs/quickstart.md:12-20]()
2. **Python 3.10+** for the CLI and ingestion. [docs/quickstart.md:23-23]()
3. **Java 21 JDK** for building from source. [docs/developers.md:8-10]()
4. **Minimum system resources**: [docs/quickstart.md:25-30]()
   - RAM: 8 GB (16 GB+ recommended for production)
   - CPU: 2+ cores
   - Storage: 12 GB disk space

## Docker Compose Quickstart Deployment

The quickstart deployment is the fastest way to get DataHub running. It uses a pre-configured compose file downloaded by the CLI.

**Service startup dependency order (quickstart)**

```mermaid
flowchart LR
    mysql["mysql"] --> datahub_upgrade["datahub-upgrade\n(SystemUpdate)"]
    elasticsearch["opensearch"] --> datahub_upgrade
    broker["broker"] --> datahub_upgrade
    
    datahub_upgrade --> datahub_gms["datahub-gms\n(:8080)"]
    datahub_gms --> datahub_frontend["datahub-frontend\n(:9002)"]
    datahub_gms --> datahub_actions["datahub-actions"]
```

The `datahub docker quickstart` command handles environment variable interpolation, including the generation of random secrets for `DATAHUB_TOKEN_SERVICE_SIGNING_KEY` and `DATAHUB_TOKEN_SERVICE_SALT` if not provided. [metadata-ingestion/src/datahub/cli/docker_cli.py:178-222]()

Sources: [metadata-ingestion/src/datahub/cli/docker_cli.py:51-113](), [docs/quickstart.md:87-100]()

## Docker Compose Profiles

DataHub uses Docker Compose profiles to manage different configurations (storage backends, debug modes, etc.).

**Docker Compose profiles and their storage backends**

```mermaid
graph TD
    subgraph "Primary Storage"
        mysql_profile["MySQL:\nquickstart, debug"]
        postgres_profile["PostgreSQL:\nquickstart-postgres, debug-postgres"]
        cassandra_profile["Cassandra:\nquickstart-cassandra"]
    end
    subgraph "Search/Graph Storage"
        opensearch["OpenSearch:\n(default)"]
        elasticsearch_p["Elasticsearch:\ndebug-elasticsearch"]
    end
```

### Quickstart Gradle tasks and their profiles

The `docker/build.gradle` defines Gradle tasks that correspond to specific profiles:

| Gradle Task | Profile(s) | Description |
|-------------|---------|-------------|
| `./gradlew quickstart` | `quickstart-consumers` | Standard quickstart with separate consumer jobs. |
| `./gradlew quickstartCLI` | `quickstart` | Quickstart optimized for CLI-driven usage. |
| `./gradlew quickstartDebug` | `debug` | Debug mode with local build artifact mounting. |
| `./gradlew quickstartDebugAi` | `['debug', 'debug-ai']` | Debug mode with Ollama integration for AI features. |
| `./gradlew quickstartPg` | `quickstart-postgres` | Uses PostgreSQL as the primary datastore. |

Sources: [docker/build.gradle:119-170](), [docker/profiles/docker-compose.gms.yml:4-28]()

## DataHub Docker Images

**Docker image names and variants**

| Service | Image Name | Variants |
|-------|-------------|-----------------|
| Metadata Service | `acryldata/datahub-gms` | `quickstart`, `debug` |
| Frontend | `acryldata/datahub-frontend` | `quickstart`, `debug` |
| Actions Framework | `acryldata/datahub-actions` | `full`, `slim` |
| Ingestion | `acryldata/datahub-ingestion` | `full`, `slim`, `locked` |
| Upgrade Tool | `acryldata/datahub-upgrade` | `quickstart`, `debug` |

The `full` variants (e.g., for ingestion) include additional dependencies like a JRE, Oracle Instant Client, and MSSQL ODBC drivers. [docker/datahub-ingestion/Dockerfile:1-13]()

Sources: [docker/datahub-ingestion/Dockerfile:1-13](), [docker/datahub-ingestion/build.gradle:43-48](), [docker/datahub-actions/Dockerfile:1-6]()

## Configuration

### Environment Variable Reference

| Variable | Default | Description |
|----------|---------|-------------|
| `DATAHUB_SECRET` | `YouKnowNothing` | Play Framework secret (Frontend). [docker/build.gradle:48-61]() |
| `DATAHUB_TOKEN_SERVICE_SIGNING_KEY` | (Generated) | Key for signing Metadata Service tokens. [docker/build.gradle:73-110]() |
| `ENTITY_SERVICE_IMPL` | `ebean` | Primary storage implementation (`ebean`, `cassandra`). [docker/profiles/docker-compose.gms.yml:27-27]() |
| `GRAPH_SERVICE_IMPL` | `elasticsearch` | Graph service implementation (`elasticsearch`, `neo4j`). [docker/profiles/docker-compose.gms.yml:30-36]() |
| `ELASTICSEARCH_IMPLEMENTATION` | `opensearch` | Search engine type (`elasticsearch`, `opensearch`). [docker/profiles/docker-compose.gms.yml:43-43]() |

### Storage Backend Configuration

DataHub supports multiple backends via environment variables:
- **MySQL**: `EBEAN_DATASOURCE_URL=jdbc:mysql://mysql:3306/datahub` [docker/profiles/docker-compose.gms.yml:8-8]()
- **PostgreSQL**: `EBEAN_DATASOURCE_URL=jdbc:postgresql://postgres:5432/datahub` [docker/profiles/docker-compose.gms.yml:15-15]()
- **Search**: `ELASTICSEARCH_HOST=search`, `ELASTICSEARCH_PORT=9200` [docker/profiles/docker-compose.gms.yml:39-40]()

Sources: [docker/profiles/docker-compose.gms.yml:4-50](), [docker/build.gradle:23-64]()

## Operational Considerations

### Security and Secrets
For local development, secrets are persisted in `~/.datahub/quickstart/.local-secrets.env` or `docker/.local-secrets.env` to ensure stability across container restarts. [metadata-ingestion/src/datahub/cli/docker_cli.py:184-184](), [docker/build.gradle:67-67]()

### Ingestion Image Build
The ingestion image build process uses `uv` for high-performance dependency management and supports multiple variants (`slim` vs `full`) to optimize image size versus connector availability. [docker/datahub-ingestion/Dockerfile:58-72]()

Sources: [docker/datahub-ingestion/Dockerfile:58-114](), [metadata-ingestion/src/datahub/cli/docker_cli.py:178-222]()

---

