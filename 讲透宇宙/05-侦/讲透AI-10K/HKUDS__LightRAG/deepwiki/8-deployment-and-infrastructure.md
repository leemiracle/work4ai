<!-- source: DeepWiki mcp.deepwiki.com · repo HKUDS/LightRAG · page 8 Deployment and Infrastructure · fetched 2026-11-19 -->

# Deployment and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Dockerfile.lite](Dockerfile.lite)
- [docker-compose-full.yml](docker-compose-full.yml)
- [docker-compose.yml](docker-compose.yml)
- [docker-entrypoint.sh](docker-entrypoint.sh)
- [docs/UserDefinedUI-zh.md](docs/UserDefinedUI-zh.md)
- [docs/UserDefinedUI.md](docs/UserDefinedUI.md)
- [k8s-deploy/K8S-README-zh.md](k8s-deploy/K8S-README-zh.md)
- [k8s-deploy/K8S-README.md](k8s-deploy/K8S-README.md)
- [k8s-deploy/lightrag/Chart.yaml](k8s-deploy/lightrag/Chart.yaml)
- [k8s-deploy/lightrag/templates/NOTES.txt](k8s-deploy/lightrag/templates/NOTES.txt)
- [k8s-deploy/lightrag/templates/_helpers.tpl](k8s-deploy/lightrag/templates/_helpers.tpl)
- [k8s-deploy/lightrag/templates/deployment.yaml](k8s-deploy/lightrag/templates/deployment.yaml)
- [k8s-deploy/lightrag/templates/pvc.yaml](k8s-deploy/lightrag/templates/pvc.yaml)
- [k8s-deploy/lightrag/templates/service.yaml](k8s-deploy/lightrag/templates/service.yaml)
- [k8s-deploy/lightrag/templates/statefulset.yaml](k8s-deploy/lightrag/templates/statefulset.yaml)
- [k8s-deploy/lightrag/values.yaml](k8s-deploy/lightrag/values.yaml)
- [tests/setup/test_generate.py](tests/setup/test_generate.py)
- [tests/workspace/README_WORKSPACE_ISOLATION_TESTS.md](tests/workspace/README_WORKSPACE_ISOLATION_TESTS.md)

</details>



This section provides a high-level overview of the deployment options available for LightRAG. The system is designed to be flexible, supporting everything from local host-based execution to containerized orchestration via Docker Compose and production cloud-native deployments using Kubernetes and Helm.

For detailed instructions, environment configurations, and setup scripts, consult the child pages:
- [Docker Compose Deployment](#8.1)
- [Kubernetes / Helm Deployment](#8.2)
- [Multi-Site and Offline Deployment](#8.3)

---

## Deployment Overview

LightRAG supports multiple deployment topologies tailored to different operational requirements:

1. **Host-based Deployment**: Direct execution of `lightrag-server` via standard Python package managers (`uv`, `pip`).
2. **Containerized Deployment**: Container orchestration using Docker Compose (`docker-compose.yml`, `Dockerfile`) alongside modular database services [Dockerfile:1-146](), [docker-compose.yml:1-44]().
3. **Cloud-Native Deployment**: Declarative orchestration via Kubernetes manifests and Helm charts (`k8s-deploy/lightrag`) [k8s-deploy/lightrag/Chart.yaml:1-10]() [k8s-deploy/lightrag/values.yaml:1-60]().

### Diagram: Orchestration and Containerization Code Mapping
The diagram below maps deployment orchestration scripts and configuration entrypoints to concrete execution entrypoints and code entities in the codebase.

```mermaid
graph TD
  subgraph Orchestration_Space ["Orchestration & Setup Space"]
    Makefile["Makefile"] -->|"invokes targets"| SetupScript["scripts/setup/setup.sh"]
    SetupScript -->|"generates"| DotEnv[".env"]
    SetupScript -->|"generates"| ComposeFile["docker-compose.yml"]
  end

  subgraph Container_Runtime_Space ["Container Runtime Space"]
    Dockerfile["Dockerfile"] -->|"builds image"| ImageRef["ghcr.io/hkuds/lightrag:latest"]
    ImageRef -->|"executes"| Entrypoint["docker-entrypoint.sh"]
    Entrypoint -->|"launches"| ServerModule["lightrag.api.lightrag_server"]
    ServerModule -->|"initializes"| GlobalProxy["_GlobalArgsProxy"]
  end

  DotEnv -.->|"injects env vars"| ServerModule
```

**Sources:**  
[Dockerfile:1-146](), [docker-compose.yml:1-44](), [scripts/setup/setup.sh:1-50]()

---

## Interactive Setup Wizard

LightRAG includes an interactive setup wizard to streamline environment configuration and container orchestration generation.

- **Access & Targets**: Invoked via `make` targets (`env-base`, `env-storage`, `env-server`) which execute `scripts/setup/setup.sh` [Makefile:20-60](), [scripts/setup/setup.sh:1-100]().
- **Environment Normalization**: Automatically converts host URLs (e.g., `localhost`) to container-compatible gateways (`host.docker.internal`) [tests/setup/test_generate.py:70-108]().
- **Validation**: Performs strict URI format checks for storage backends such as PostgreSQL, Neo4j, Milvus, Qdrant, and Redis [scripts/setup/lib/validation.sh:1-100]().
- **SSL Staging**: Manages certificate and key paths (`SSL_CERTFILE`, `SSL_KEYFILE`) for secure server staging [tests/setup/test_generate.py:76-85]().

For detailed configuration steps and wizard workflows, see [Docker Compose Deployment](#8.1).

**Sources:**  
[Makefile:20-60](), [scripts/setup/setup.sh:1-100](), [tests/setup/test_generate.py:70-108](), [scripts/setup/lib/validation.sh:1-100]()

---

## Deployment Options

### 1. Docker Compose Deployment
The containerized deployment option uses a multi-stage `Dockerfile` and `Dockerfile.lite` built with Bun and Python `uv`, ensuring optimized layer caching and reproducible dependencies [Dockerfile:1-60](), [Dockerfile.lite:1-60](). 
- Supports multi-service setups with local embedding/reranking sidecars (`vllm-embed`, `vllm-rerank`) [docker-compose-full.yml:1-75]().
- Runs as a non-root user (`lightrag`, UID 1000) for enhanced container isolation [Dockerfile:117-130]().

For detailed service templates and setup instructions, see [Docker Compose Deployment](#8.1).

**Sources:**  
[Dockerfile:1-146](), [Dockerfile.lite:1-137](), [docker-compose.yml:1-44](), [docker-compose-full.yml:1-75]()

### 2. Kubernetes / Helm Deployment
Cloud-native deployments leverage the `k8s-deploy/lightrag` Helm chart, supporting two primary operational modes:
- **Lightweight Mode**: Uses built-in JSON and NetworkX storage backends for small-scale testing and local development [k8s-deploy/K8S-README.md:28-60]().
- **Production Mode**: Integrates with KubeBlocks database operators to provision enterprise-grade external stateful backends like PostgreSQL (`pgvector`) and Neo4j [k8s-deploy/K8S-README.md:72-115]().

For replica policies, StatefulSet configurations, and installation scripts, see [Kubernetes / Helm Deployment](#8.2).

**Sources:**  
[k8s-deploy/K8S-README.md:1-145](), [k8s-deploy/lightrag/values.yaml:1-65](), [k8s-deploy/lightrag/templates/statefulset.yaml:1-40]()

### 3. Multi-Site and Offline Deployment
LightRAG accommodates restricted and multi-tenant environments:
- **Offline Air-Gapped Bundles**: Pre-downloaded Python wheel packages (`uv sync --extra offline`) and cached tokenizers (`TIKTOKEN_CACHE_DIR`) [Dockerfile:62-68]().
- **Reverse Proxy Integration**: Path prefix adjustments and runtime configuration injection for multi-site routing.
- **Embedded WebUI**: Integrated React/Vite frontend assets bundled directly into the API package [Dockerfile:10-18]().

For offline wheel requirements and air-gapped WebUI builds, see [Multi-Site and Offline Deployment](#8.3).

**Sources:**  
[Dockerfile:47-68](), [Dockerfile.lite:47-67]()

---

## Infrastructure Configuration Mapping

The diagram below connects system initialization routines and runtime configuration variables to code execution paths within the Python package.

```mermaid
graph LR
  subgraph "Runtime Initialization Space"
    ServerEntry["lightrag_server.py"] -->|"invokes FastAPI lifespan"| InitStorages["initialize_storages()"]
    InitStorages -->|"executes"| CheckMigrate["check_and_migrate_data()"]
  end

  subgraph "Storage & Backend Space"
    CheckMigrate -->|"binds KV"| KVStorage["BaseKVStorage"]
    CheckMigrate -->|"binds Vector"| VDBStorage["BaseVectorStorage"]
    CheckMigrate -->|"binds Graph"| GraphStorage["BaseGraphStorage"]
  end
```

**Sources:**  
[k8s-deploy/lightrag/templates/_helpers.tpl:75-95](), [docker-compose.yml:10-44]()

### Configuration Parameters Reference

| Requirement                 | Code Variable / Entity            | Relevant File & Lines                         |
|----------------------------|---------------------------------|----------------------------------------------|
| Server API Port             | `PORT` (default 9621)            | [docker-compose.yml:10]()                    |
| Data Persistence Directory  | `WORKING_DIR`, `INPUT_DIR`      | [Dockerfile:106-116](), [docker-compose.yml:11-18]() |
| Storage Backends            | `LIGHTRAG_KV_STORAGE`, etc.     | [k8s-deploy/lightrag/values.yaml:102-107]()  |
| SSL Certificate & Key       | `SSL_CERTFILE`, `SSL_KEYFILE`   | [tests/setup/test_generate.py:76-85]()       |

**Sources:**  
[Dockerfile:106-116](), [docker-compose.yml:10-18](), [k8s-deploy/lightrag/values.yaml:102-107](), [tests/setup/test_generate.py:76-85]()

---

For detailed implementation guidelines, refer to the child pages:
- **[Docker Compose Deployment](#8.1)**
- **[Kubernetes / Helm Deployment](#8.2)**
- **[Multi-Site and Offline Deployment](#8.3)**

---

