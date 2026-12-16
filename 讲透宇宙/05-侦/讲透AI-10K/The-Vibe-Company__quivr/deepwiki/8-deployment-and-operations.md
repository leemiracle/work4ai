<!-- source: DeepWiki mcp.deepwiki.com · repo The-Vibe-Company/quivr · page 8 Deployment and Operations · fetched 2026-11-19 -->

# Deployment and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [deploy/compose/compose.yaml](deploy/compose/compose.yaml)
- [deploy/infrastructure.json](deploy/infrastructure.json)
- [deploy/infrastructure.md](deploy/infrastructure.md)
- [deploy/infrastructure.py](deploy/infrastructure.py)
- [deploy/postgres/check-settings.sql](deploy/postgres/check-settings.sql)
- [deploy/postgres/defaults.sh](deploy/postgres/defaults.sh)
- [deploy/postgres/report.sql](deploy/postgres/report.sql)
- [deploy/postgres/start.sh](deploy/postgres/start.sh)
- [deploy/railway/infrastructure.py](deploy/railway/infrastructure.py)
- [docs-site/docs.json](docs-site/docs.json)
- [docs-site/run-quivr/deploy.mdx](docs-site/run-quivr/deploy.mdx)
- [docs-site/run-quivr/scale-quivr.mdx](docs-site/run-quivr/scale-quivr.mdx)
- [docs/inventory.toml](docs/inventory.toml)
- [docs/start/contributor.md](docs/start/contributor.md)
- [docs/start/functional.md](docs/start/functional.md)
- [internal/adapters/postgres/searchable_test.go](internal/adapters/postgres/searchable_test.go)
- [scripts/test_infrastructure.py](scripts/test_infrastructure.py)
- [scripts/test_postgres_start.py](scripts/test_postgres_start.py)

</details>



The purpose of this page is to provide a high-level overview of Quivr 2's deployment architecture, infrastructure profiles, runtime operations, and runtime targets. Quivr runs a single `quivr` binary capable of acting as an API server (`quivr api`), a background processor (`quivr worker`), or a schema initializer (`quivr migrate`), operating alongside backing dependencies (PostgreSQL, Weaviate, Temporal, and S3-compatible object storage) and independent HTTP plugins [docs-site/run-quivr/deploy.mdx:8-24]().

For detailed deployment guides and runbooks, refer to the child pages:
- [Railway Deployment](#8.1) — covers `deploy/railway` configuration translation, sidecar supervision, and CLI deployment workflows.
- [Compose and Single-Machine Installs](#8.2) — covers `deploy/compose` and single-machine initialization scripts (`setup.py`), pinned digests, and `.env` generation.
- [Infrastructure Profiles and Scaling](#8.3) — covers `deploy/infrastructure.py` and `deploy/infrastructure.json` resolution, sizing profiles, and the `quivr-autoscaler` policy.
- [Observability and Runbooks](#8.4) — covers health/readiness/metrics probes, OpenTelemetry, `/v0/admin/queues`, and quarantine handling.
- [Hosted Embedding Services](#8.5) — covers `deploy/modal`, EmbeddingGemma integration, and provider tokenization/warming paths.

```mermaid
flowchart TD
    subgraph "DeploymentTargets"
        Compose["compose.yaml<br/>deploy/compose/compose.yaml"]
        Railway["railwayServices<br/>deploy/railway/"]
        Single["singleMachine<br/>deploy/single-machine/"]
    end
    subgraph "EngineAndBackingServices"
        Migrate["quivrMigrate<br/>cmd/quivr/"]
        Api["quivrApi<br/>internal/transport/httpapi"]
        Worker["quivrWorker<br/>internal/orchestration/temporal"]
        Postgres[(PostgreSQL)]
        Weaviate[(Weaviate)]
    end
    Compose --> Migrate
    Railway --> Migrate
    Single --> Migrate
    Migrate --> Postgres
    Migrate --> Weaviate
    Api --> Postgres
    Worker --> Weaviate
```
*Figure 1: Deployment targets mapping to engine commands and backing stores.*

Sources: `docs-site/run-quivr/deploy.mdx:8-24()`, `deploy/infrastructure.json:1-50()`

---

## 8.1 Railway Deployment

Railway deployments orchestrate Quivr components using automated configuration translations and sidecar supervision defined in `deploy/railway`. This target packages core API, worker, text embedding inference (TEI), SeaweedFS object storage, and PostgreSQL services into managed containers using specialized Dockerfiles and a `services.json` specification. 

For full details on service provisioning, environment translation, and public health checks, see [Railway Deployment](#8.1).

Sources: `docs-site/run-quivr/deploy.mdx:68-82()`, `docs/inventory.toml:76-77()`

---

## 8.2 Compose and Single-Machine Installs

Single-machine and local containerized installations rely on the assets under `deploy/compose` and `deploy/single-machine`. The `setup.py` utility handles initialization, environment preparation (`.env` generation), and upgrade sequencing. Services use pinned image digests for supply-chain reproducibility and enforce strict PostgreSQL connection sizing and tuning during startup [docs-site/run-quivr/single-machine.mdx]().

For step-by-step instructions on running a complete CPU evaluation stack, generating environment configs, and executing reset-and-reload workflows, see [Compose and Single-Machine Installs](#8.2).

```mermaid
flowchart LR
    SetupPy["setup.py<br/>deploy/single-machine/"] --> EnvGen["dotEnvGen<br/>deploy/compose/"]
    EnvGen --> ComposeYaml["composeYaml<br/>deploy/compose/compose.yaml"]
    ComposeYaml --> PostgresInit["postgresInit<br/>deploy/postgres/start.sh"]
    PostgresInit --> QuivrStart["quivrMigrate<br/>cmd/quivr/"]
```
*Figure 2: Single-machine setup and composition initialization pipeline.*

Sources: `docs-site/run-quivr/deploy.mdx:25-26()`, `deploy/infrastructure.json:3-18()`

---

## 8.3 Infrastructure Profiles and Scaling

Quivr resolves hardware footprints and service constraints using `deploy/infrastructure.py` and `deploy/infrastructure.json`. Two primary profiles are supported: `small` (conservative defaults) and `large` (provisioned for object-heavy ingestion with 32 vCPUs, adjusted PostgreSQL WAL/memory bounds, and Weaviate `ASYNC_INDEXING=true` with RQ-8 quantization). The built-in `quivr-autoscaler` policy dynamically scales bulk worker replicas based on queue backlog metrics.

For details on configuration validation, memory limits, `GOMEMLIMIT` tuning, and dedicated vector host architectures, see [Infrastructure Profiles and Scaling](#8.3).

```mermaid
flowchart TD
    InfraPy["resolveInfrastructure<br/>deploy/infrastructure.py"] --> InfraJson["infrastructureJson<br/>deploy/infrastructure.json"]
    InfraJson --> ProfileSmall["profileSmall<br/>small profile"]
    InfraJson --> ProfileLarge["profileLarge<br/>large profile"]
    ProfileLarge --> WeaviateCfg["weaviateConfig<br/>ASYNC_INDEXING and GOMEMLIMIT"]
    ProfileLarge --> PostgresCfg["postgresConfig<br/>QUIVR_POSTGRES_SHARED_BUFFERS"]
    ProfileLarge --> Autoscaler["autoscalerPolicy<br/>QUIVR_AUTOSCALER_QUEUE"]
```
*Figure 3: Infrastructure profile resolution and parameter mapping.*

Sources: `deploy/infrastructure.json:51-128()`, `deploy/infrastructure.py:103-128()`

---

## 8.4 Observability and Runbooks

Runtime operations rely on standard liveness and readiness probes, OpenTelemetry telemetry integration, and administrative monitoring endpoints such as `/v0/admin/queues`. Operators manage degraded states by inspecting queue backlogs, moving corrupted content versions to quarantine, and executing failure drills or large import batches.

For comprehensive operational runbooks, probe configuration, and quarantine reprocessing workflows, see [Observability and Runbooks](#8.4).

Sources: `docs-site/run-quivr/scale-quivr.mdx:1-48()`, `docs/inventory.toml:79-80()`

---

## 8.5 Hosted Embedding Services

Embedding generation can be offloaded to hosted providers such as Modal (`deploy/modal`) running EmbeddingGemma, or Azure Foundry via the `hosted-embed` plugin architecture. These integrations require strict tokenizer pinning, model weight caching, and careful management during vector model switches and index warming phases.

For procedures regarding hosted embedding deployment, corpus backfilling, and rollback strategies, see [Hosted Embedding Services](#8.5).

Sources: `docs-site/run-quivr/deploy.mdx:94-94()`, `docs/inventory.toml:74-75()`

---

