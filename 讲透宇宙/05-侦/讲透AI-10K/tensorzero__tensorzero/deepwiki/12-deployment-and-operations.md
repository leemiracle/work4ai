<!-- source: DeepWiki mcp.deepwiki.com · repo tensorzero/tensorzero · page 12 Deployment and Operations · fetched 2026-11-19 -->

# Deployment and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/pipeline.yml](.buildkite/pipeline.yml)
- [ci/buildkite/test-clickhouse-cloud.sh](ci/buildkite/test-clickhouse-cloud.sh)
- [ci/check-version-consistency.sh](ci/check-version-consistency.sh)
- [ci/delete-clickhouse-dbs.sh](ci/delete-clickhouse-dbs.sh)
- [examples/production-deployment-k8s-helm/.gitignore](examples/production-deployment-k8s-helm/.gitignore)
- [examples/production-deployment-k8s-helm/.helmignore](examples/production-deployment-k8s-helm/.helmignore)
- [examples/production-deployment-k8s-helm/PUBLISHING.md](examples/production-deployment-k8s-helm/PUBLISHING.md)
- [examples/production-deployment-k8s-helm/README.md](examples/production-deployment-k8s-helm/README.md)
- [examples/production-deployment-k8s-helm/clickhouse-values.yaml](examples/production-deployment-k8s-helm/clickhouse-values.yaml)
- [examples/production-deployment-k8s-helm/templates/_helpers.tpl](examples/production-deployment-k8s-helm/templates/_helpers.tpl)
- [examples/production-deployment-k8s-helm/templates/gateway-ingress.yaml](examples/production-deployment-k8s-helm/templates/gateway-ingress.yaml)
- [examples/production-deployment-k8s-helm/templates/gateway-service.yaml](examples/production-deployment-k8s-helm/templates/gateway-service.yaml)
- [examples/production-deployment-k8s-helm/templates/gateway-servicemonitor.yaml](examples/production-deployment-k8s-helm/templates/gateway-servicemonitor.yaml)
- [examples/production-deployment-k8s-helm/templates/gateway.yaml](examples/production-deployment-k8s-helm/templates/gateway.yaml)
- [examples/production-deployment-k8s-helm/templates/ui.yaml](examples/production-deployment-k8s-helm/templates/ui.yaml)
- [examples/production-deployment-k8s-helm/values.schema.json](examples/production-deployment-k8s-helm/values.schema.json)
- [examples/production-deployment-k8s-helm/values.yaml](examples/production-deployment-k8s-helm/values.yaml)
- [ui/fixtures/check-fixtures.sh](ui/fixtures/check-fixtures.sh)
- [ui/fixtures/docker-compose.e2e.ci.yml](ui/fixtures/docker-compose.e2e.ci.yml)
- [ui/fixtures/docker-compose.e2e.yml](ui/fixtures/docker-compose.e2e.yml)
- [ui/fixtures/docker-compose.ui.yml](ui/fixtures/docker-compose.ui.yml)
- [ui/fixtures/docker-compose.unit.yml](ui/fixtures/docker-compose.unit.yml)
- [ui/fixtures/docker-compose.yml](ui/fixtures/docker-compose.yml)
- [ui/fixtures/load_fixtures.sh](ui/fixtures/load_fixtures.sh)

</details>



This page provides an overview of deploying and operating TensorZero in production and development environments. It covers the multi-container architecture, deployment patterns using Docker and Kubernetes, database setup and migrations, and configuration management strategies.

For details about the gateway service itself, see [Gateway Service](#3). For configuration file structure and validation, see [Configuration Management](#12.3). For the client libraries that connect to a deployed gateway, see [Client Libraries](#6).

## Overview

TensorZero uses a multi-container architecture that separates concerns across several services:

- **Gateway**: The main HTTP API server that handles inference requests and observability.
- **UI**: A React-based dashboard for visualizing observability data and managing datasets [ui/fixtures/docker-compose.ui.yml:2-17]().
- **ClickHouse**: Analytics and observability database for high-throughput inference logging [ui/fixtures/docker-compose.yml:5-23]().
- **PostgreSQL**: Transactional data (auth, rate limits, optimization state) [ui/fixtures/docker-compose.yml:40-40]().
- **Valkey/Redis**: Caching layer for inference responses and rate limits.

All services are orchestrated via Docker Compose for development and Kubernetes (via Helm) for production deployments.

## Architecture Components

### Multi-Container Service Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        Client["Client Applications<br/>(Rust, Python, Node.js, OpenAI SDK)"]
    end
    
    subgraph "Gateway Container"
        GatewayBinary["gateway binary<br/>(Axum HTTP Server)"]
        ConfigLoader["Configuration Loader<br/>tensorzero.toml"]
    end

    subgraph "UI Container"
        UIApp["React UI<br/>(React Router)"]
        NodeBindings["tensorzero-node<br/>(NAPI-RS Bindings)"]
    end
    
    subgraph "Data Layer Containers"
        ClickHouse["clickhouse:lts<br/>(Analytics DB)"]
        Postgres["Postgres + Extensions<br/>(pg_cron, pgvector, pg_trgm)"]
    end
    
    Client -->|HTTP/HTTPS| GatewayBinary
    UIApp -->|Internal API| NodeBindings
    NodeBindings -->|Query| ClickHouse
    NodeBindings -->|Query| Postgres
    
    GatewayBinary -->|Reads| ConfigLoader
    GatewayBinary -->|Insert/Query| ClickHouse
    GatewayBinary -->|Insert/Query| Postgres
```

**Sources**: [ui/fixtures/docker-compose.yml:24-69](), [ui/fixtures/docker-compose.ui.yml:2-17](), [examples/production-deployment-k8s-helm/templates/ui.yaml:1-75]()

### Database Migration Strategy

TensorZero requires explicit migration steps for its databases. The gateway binary is used to manage these migrations during deployment.

**Migration commands** are run via the `gateway` binary with specific flags:
- `--run-clickhouse-migrations`: Applies ClickHouse schema migrations and exits.
- `--run-postgres-migrations`: Applies PostgreSQL schema migrations and exits [ci/buildkite/test-clickhouse-cloud.sh:126-126]().

In automated environments like CI or Kubernetes, migrations are often run as an `initContainer` or a prerequisite job before the main gateway service starts [ui/fixtures/docker-compose.yml:53-54]().

## Deployment Patterns

### Docker Deployment

TensorZero provides official images for the Gateway (`tensorzero/gateway`) and the UI (`tensorzero/ui`).

- **Docker Compose**: Recommended for local development and testing. It allows linking the gateway and UI with shared environment files [ui/fixtures/docker-compose.yml:1-69]().
- **Healthchecks**: The gateway image includes a healthcheck using `wget` against `http://localhost:3000/health` [ui/fixtures/docker-compose.yml:56-68](). ClickHouse uses a similar check against its HTTP port [ui/fixtures/docker-compose.yml:18-22]().
- **Fixtures**: For testing environments, a `fixtures` service can be used to load sample data into ClickHouse using the `load_fixtures.sh` script [ui/fixtures/load_fixtures.sh:1-130]().

For details, see [Docker Deployment](#12.1).

### Kubernetes Deployment (Helm)

A reference Helm chart is provided for production-grade deployments on Kubernetes [examples/production-deployment-k8s-helm/README.md:1-5]().

- **Resources**: The gateway defaults to 2000m CPU and 4096Mi Memory [examples/production-deployment-k8s-helm/values.yaml:46-52]().
- **Ingress**: The chart supports ingress controllers for both the gateway and UI [examples/production-deployment-k8s-helm/values.yaml:66-80]().
- **Secrets**: Credentials (e.g., `OPENAI_API_KEY`) and database URLs are managed via a Kubernetes Secret named `tensorzero-secret` [examples/production-deployment-k8s-helm/README.md:40-48]().
- **Monitoring**: Supports ServiceMonitor for Prometheus scraping [examples/production-deployment-k8s-helm/values.yaml:6-15]().

For details, see [Kubernetes Deployment](#12.2).

### Configuration Management

The system behavior is primarily driven by a `tensorzero.toml` file.

- **Loading**: The gateway path to the config file is specified via the `--config-file` argument [ui/fixtures/docker-compose.yml:55-55]().
- **Environment Variables**: Sensitive credentials and database URLs are passed via environment variables like `TENSORZERO_POSTGRES_URL` and `TENSORZERO_CLICKHOUSE_URL` [ui/fixtures/docker-compose.yml:39-40]().
- **ConfigMaps**: In Kubernetes, the `tensorzero.toml` can be managed as a ConfigMap [examples/production-deployment-k8s-helm/values.yaml:156-169]().

For details, see [Configuration Management](#12.3).

## Operational Considerations

### Database Requirements

- **ClickHouse**: Used for high-volume observability data. In CI environments, ClickHouse Cloud instances can be dynamically provisioned and cleaned up [ci/buildkite/test-clickhouse-cloud.sh:1-67]().
- **Postgres**: Required for transactional integrity. Migrations must be run before the gateway starts to ensure the schema is up to date [ci/buildkite/test-clickhouse-cloud.sh:126-126]().

### Data Integrity
The system includes verification scripts to ensure that data in the observability layer (ClickHouse) matches expected counts, which is useful for validating successful deployments or migrations [ui/fixtures/check-fixtures.sh:1-130]().

**Sources**: [ui/fixtures/docker-compose.yml:1-107](), [examples/production-deployment-k8s-helm/values.yaml:1-169](), [ci/buildkite/test-clickhouse-cloud.sh:1-135]()

---

