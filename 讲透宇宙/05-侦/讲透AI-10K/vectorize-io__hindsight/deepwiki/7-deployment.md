<!-- source: DeepWiki mcp.deepwiki.com · repo vectorize-io/hindsight · page 7 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/standalone/start-all.sh](docker/standalone/start-all.sh)
- [docker/standalone/test-start-all.sh](docker/standalone/test-start-all.sh)
- [hindsight-api-slim/hindsight_api/http_probe.py](hindsight-api-slim/hindsight_api/http_probe.py)
- [hindsight-api-slim/tests/test_http_probe.py](hindsight-api-slim/tests/test_http_probe.py)
- [hindsight-control-plane/bin/cli.js](hindsight-control-plane/bin/cli.js)
- [hindsight-control-plane/tests/lib/cli-bind-host.test.ts](hindsight-control-plane/tests/lib/cli-bind-host.test.ts)
- [hindsight-docs/docs/developer/api/quickstart.mdx](hindsight-docs/docs/developer/api/quickstart.mdx)
- [hindsight-docs/docs/developer/installation.md](hindsight-docs/docs/developer/installation.md)
- [hindsight-docs/versioned_docs/version-1.2/developer/installation.md](hindsight-docs/versioned_docs/version-1.2/developer/installation.md)
- [skills/hindsight-docs/references/developer/api/quickstart.md](skills/hindsight-docs/references/developer/api/quickstart.md)
- [skills/hindsight-docs/references/developer/installation.md](skills/hindsight-docs/references/developer/installation.md)

</details>



## Purpose and Scope
This page provides a high-level overview of Hindsight’s deployment options, supporting containerized, orchestrated, bare-metal, and embedded environments. It outlines infrastructure requirements and use cases, delegating deep technical configurations to child pages: [Docker Deployment](#7.1), [Kubernetes and Helm](#7.2), [Configuration Reference](#7.3), and [Database Setup](#7.4).

Sources: [docker/standalone/Dockerfile:1-22](), [hindsight-api-slim/pyproject.toml:5-12](), [uv.lock:19-28]()

---

## Deployment Modes Comparison

Hindsight supports a range of operational footprints, from single-process embedded applications to decoupled Kubernetes clusters. The Python workspace defines workspace members such as `hindsight-api-slim`, `hindsight-api`, `hindsight-all`, and `hindsight-embed` [uv.lock:19-28]().

| Deployment Mode | Typical Use Case | Core Infrastructure Requirements | Child Page Link |
|---|---|---|---|
| **Embedded Mode** | Local development, CLI tools, personal agents | `hindsight-embed` package, local or embedded PostgreSQL (`pg0`) via `embedded-db` extra | [Configuration Reference](#7.3) |
| **Docker Standalone** | Single-host production, testing, compose stacks | Docker runtime, external or containerized LLM/embedding providers | [Docker Deployment](#7.1) |
| **Kubernetes & Helm** | Scalable enterprise deployments | Kubernetes cluster, Helm v3, PVC storage for model caches, PostgreSQL instance | [Kubernetes and Helm](#7.2) |
| **Bare-metal / pip** | Custom operator-managed Linux/macOS runtimes | Python `>=3.11`, `uv` or `pip`, external PostgreSQL with `pgvector` | [Database Setup](#7.4) |

Sources: [docker/standalone/Dockerfile:1-22](), [hindsight-api-slim/pyproject.toml:5-32](), [uv.lock:19-28]()

---

### Deployment Target Mapping

The following diagram bridges natural language deployment choices to concrete code entities, build targets, and workspace packages defined in the monorepo [docker/standalone/Dockerfile:7-9](), [uv.lock:21-27]().

Title: Deployment Target Mapping to Code Entities

```mermaid
flowchart TD
    Deployment[""Deployment Choice""] --> DockerBuild[""Docker Build Target""]
    Deployment --> PythonPkg[""Python Workspace Member""]
    Deployment --> EmbedMode[""Embedded Daemon""]

    DockerBuild --> Standalone[""standalone [docker/standalone/Dockerfile:7]""]
    DockerBuild --> ApiOnly[""api-only [docker/standalone/Dockerfile:8]""]
    DockerBuild --> CpOnly[""cp-only [docker/standalone/Dockerfile:9]""]

    PythonPkg --> SlimAPI[""hindsight-api-slim [hindsight-api-slim/pyproject.toml:6]""]
    PythonPkg --> FullAPI[""hindsight-api [uv.lock:23]""]
    PythonPkg --> AllInOne[""hindsight-all [uv.lock:21]""]

    EmbedMode --> EmbedCli[""hindsight-embed [uv.lock:27]""]
```

Sources: [docker/standalone/Dockerfile:7-9](), [hindsight-api-slim/pyproject.toml:6](), [uv.lock:21-27]()

---

## Docker Deployment

Docker is recommended for single-host deployments and standardized container runtime environments. The multi-stage build file `docker/standalone/Dockerfile` defines separate targets for the API engine (`api-only`), Control Plane UI (`cp-only`), and a unified deployment (`standalone`). Build arguments like `INCLUDE_LOCAL_MODELS` and `PRELOAD_ML_MODELS` control whether heavyweight ML packages (such as PyTorch and local transformer weights) are included in the image layers [docker/standalone/Dockerfile:1-22]().

For image tag variants, multi-stage build instructions, compose files, and volume mounting guidelines, see [Docker Deployment](#7.1).

Sources: [docker/standalone/Dockerfile:1-22]()

---

## Kubernetes and Helm

For orchestrated environments requiring high availability and horizontal scaling of ingestion workers, Hindsight provides an official Helm chart located under `helm/hindsight/`. The chart supports independent replica counts and resource scaling for API pods, dedicated background workers, and Text Embeddings Inference (TEI) sidecar services [helm/hindsight/values.yaml:1-42](), [helm/hindsight/templates/api-deployment.yaml:1-15]().

For detailed configuration of `values.yaml`, persistence PVCs for model caches, `ServiceMonitor` integration, and security best practices, see [Kubernetes and Helm](#7.2).

Sources: [helm/hindsight/values.yaml:1-42](), [helm/hindsight/templates/api-deployment.yaml:1-15]()

---

### Runtime Configuration and Ingestion Flow

The following diagram maps runtime configuration parameters and environment variables to their injection points within Kubernetes manifests and Docker orchestration layers [helm/hindsight/values.yaml:12](), [helm/hindsight/templates/api-deployment.yaml:48-100]().

Title: Runtime Configuration and Ingestion Flow

```mermaid
flowchart LR
    EnvVars[""Environment Variables""] --> DBUrl[""HINDSIGHT_API_DATABASE_URL [helm/hindsight/templates/api-deployment.yaml:75]""]
    EnvVars --> LLMKey[""HINDSIGHT_API_LLM_API_KEY [helm/hindsight/values.yaml:12]""]
    EnvVars --> WorkerEn[""HINDSIGHT_API_WORKER_ENABLED [helm/hindsight/templates/api-deployment.yaml:78]""]

    DBUrl --> APIContainer[""API Container /app/api [helm/hindsight/templates/api-deployment.yaml:48]""]
    LLMKey --> APIContainer
    WorkerEn --> APIContainer

    TEIConfig[""TEI Integration""] --> TEIRerank[""HINDSIGHT_API_RERANKER_PROVIDER=tei [helm/hindsight/templates/api-deployment.yaml:90]""]
    TEIConfig --> TEIEmbed[""HINDSIGHT_API_EMBEDDINGS_PROVIDER=tei [helm/hindsight/templates/api-deployment.yaml:96]""]
    TEIRerank --> APIContainer
    TEIEmbed --> APIContainer
```

Sources: [helm/hindsight/values.yaml:12](), [helm/hindsight/templates/api-deployment.yaml:48-100]()

---

## Configuration Reference

Hindsight uses a hierarchical configuration system spanning environment variables (`HINDSIGHT_API_*` and `HINDSIGHT_CP_*`), database-backed bank settings, and runtime overrides. Settings govern LLM routing per operation (retain, recall, reflect), embedding/reranker providers, database pooling parameters, and feature flags [hindsight-api-slim/pyproject.toml:12-32]().

For a comprehensive catalog of all available environment variables and configuration precedence rules, see [Configuration Reference](#7.3).

Sources: [hindsight-api-slim/pyproject.toml:12-32]()

---

## Database Setup

Hindsight relies on PostgreSQL as its core datastore, requiring the `pgvector` extension for vector similarity search and HNSW indexes. The core engine manages database schemas and asynchronous connection pooling via SQLAlchemy and Alembic migrations. Production deployments require tuning connection pools, memory limits, and vector index parameters [hindsight-api-slim/pyproject.toml:18-32]().

For version requirements, extension installation scripts, Alembic advisory lock handling, and pg0 embedded database setup, see [Database Setup](#7.4).

Sources: [hindsight-api-slim/pyproject.toml:18-32]()

---

For detailed instructions, configuration parameters, and operational guides, refer to the child pages:
- [Docker Deployment](#7.1)
- [Kubernetes and Helm](#7.2)
- [Configuration Reference](#7.3)
- [Database Setup](#7.4)

Sources: [docker/standalone/Dockerfile:1-22](), [helm/hindsight/values.yaml:1-30](), [hindsight-api-slim/pyproject.toml:5-32]()

---

