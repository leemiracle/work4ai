<!-- source: DeepWiki mcp.deepwiki.com · repo infiniflow/ragflow · page 2 Getting Started and Deployment · fetched 2026-11-13 -->

# Getting Started and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ar.md](README_ar.md)
- [README_fr.md](README_fr.md)
- [README_id.md](README_id.md)
- [README_ja.md](README_ja.md)
- [README_ko.md](README_ko.md)
- [README_pt_br.md](README_pt_br.md)
- [README_ru.md](README_ru.md)
- [README_tr.md](README_tr.md)
- [README_tzh.md](README_tzh.md)
- [README_zh.md](README_zh.md)
- [docker/.env](docker/.env)
- [docker/README.md](docker/README.md)
- [docker/docker-compose-base.yml](docker/docker-compose-base.yml)
- [docker/infinity_conf.toml](docker/infinity_conf.toml)
- [docs/quickstart.mdx](docs/quickstart.mdx)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/common/environments.go](internal/common/environments.go)
- [internal/server/config/environments.go](internal/server/config/environments.go)
- [pyproject.toml](pyproject.toml)
- [sdk/python/pyproject.toml](sdk/python/pyproject.toml)
- [sdk/python/uv.lock](sdk/python/uv.lock)
- [uv.lock](uv.lock)

</details>



This page provides a high-level overview of RAGFlow's deployment options, architecture, prerequisites, and initial setup procedures. RAGFlow is structured as a Go-native RAG engine backed by polyglot storage, modular container services, and flexible document engines. For in-depth technical details and implementation specifics, refer to the dedicated child pages:

- [Docker Compose Deployment](#2.1) — Detailed guide for deploying RAGFlow using Docker Compose (`docker/docker-compose.yml`, `docker/docker-compose-base.yml`), including service architecture, container configuration, entrypoint behavior, and port mappings.
- [Configuration Management](#2.2) — Explanation of the configuration system including `service_conf.yaml`, `docker/.env`, template rendering, and Viper parsing in `internal/server/config`.
- [Document Engine Selection](#2.3) — Guide for choosing and configuring document engines (`DOC_ENGINE` types like Elasticsearch, Infinity, OpenSearch, OceanBase, SereneDB) with their tradeoffs and index setups.
- [Build System and CI/CD](#2.4) — Explanation of the multi-stage `Dockerfile`, `build.sh`, Go module layout, CGO/ONNX Runtime linkage, the dependency download image, install scripts, and GitHub Actions workflows.

---

## Deployment Architecture Overview

RAGFlow adopts a modular containerized microservices architecture, where each core subsystem runs in its own isolated container. This decouples API serving, metadata management, asynchronous task execution, caching, object storage, and document indexing.

Title: Containerized Service Architecture
```mermaid
graph TB
    subgraph "ApplicationContainers"
        RagflowGo["bin/ragflow_server<br/>Modes: api, admin, ingestor, syncer"]
        Nginx["nginx<br/>HTTP reverse proxy"]
    end

    subgraph "DataInfrastructureContainers"
        MySQL["mysql<br/>Metadata DB rag_flow schema<br/>Port: 3306"]
        ES01["es01<br/>Elasticsearch Document Engine<br/>Port: 1200"]
        Infinity["infinity<br/>Alternative Vector DB<br/>Ports: 23817/23820"]
        MinIO["minio<br/>Object Storage S3 compatible<br/>Ports: 9000/9001"]
        Kvrocks["kvrocks<br/>Key-value cache and queues<br/>Port: 6379"]
        NATS["nats<br/>Message broker for async tasks<br/>Port: 4222"]
    end

    subgraph "OptionalServices"
        OpenSearch["opensearch01<br/>OpenSearch Document Engine<br/>Port: 1201"]
        OceanBase["oceanbase<br/>Alternative DocEngine DB<br/>Port: 2881"]
    end

    RagflowGo -->|Metadata & config| MySQL
    RagflowGo -->|DocEngine storage| ES01
    RagflowGo -->|Alternative DocEngine| Infinity
    RagflowGo -->|Alternative DocEngine| OpenSearch
    RagflowGo -->|Alternative DocEngine| OceanBase
    RagflowGo -->|Object storage| MinIO
    RagflowGo -->|Cache & queues| Kvrocks
    RagflowGo -->|Task messaging| NATS
    Nginx --> RagflowGo
```

The core backend binary `bin/ragflow_server` executes multiple runtime modes including API handling, administrative tools, background ingestion, and data synchronization [docker/README.md:1-5](). Depending on the selected `DOC_ENGINE`, RAGFlow interacts with Elasticsearch, Infinity, OpenSearch, OceanBase, or SereneDB [docker/.env:27-36](). Metadata is persisted via MySQL or PostgreSQL [docker/.env:38-40](), while MinIO handles S3 object storage [docker/README.md:104-114](), Kvrocks provides Redis-compatible caching [docker/README.md:115-125](), and NATS manages asynchronous task distributions [docker/README.md:126-136]().

Sources: [docker/docker-compose-base.yml:1-221](), [docker/.env:10-63]()

---

## Configuration Management Overview

RAGFlow leverages environment variables and YAML templates to construct runtime configuration files. For deeper coverage on Viper parsing and configuration precedence, see [Configuration Management](#2.2).

Title: Configuration Sources and Runtime Flow
```mermaid
graph LR
    EnvFile["docker/.env<br/>Environment variables<br/>DOC_ENGINE, DB_TYPE, Passwords, Ports"]
    Template["conf/service_conf.yaml.template<br/>Contains ENV_VAR placeholders"]
    RuntimeConf["conf/service_conf.yaml<br/>Rendered from template & env"]
    DockerCompose["docker-compose.yml<br/>Defines services and profiles"]

    EnvFile -->|Populate| Template
    Template -->|Create| RuntimeConf
    EnvFile -->|Consumed by| DockerCompose
    DockerCompose -->|Launch| Containers
```

The configuration lifecycle begins in `docker/.env`, which defines deployment credentials, ports, and engine flags [docker/.env:27-54](). At container startup, initialization scripts substitute these variables into `conf/service_conf.yaml.template` to yield the final `conf/service_conf.yaml` consumed by `bin/ragflow_server` [docker/.env:1-55]().

Sources: [docker/.env:1-165]()

---

## System Prerequisites

Deploying RAGFlow requires meeting specific hardware, software, and kernel requirements:

### Hardware Requirements

| Component | Minimum Specification         |
|-----------|-------------------------------|
| CPU       | x86 architecture, ≥ 4 cores   |
| RAM       | ≥ 16 GB                      |
| Disk      | ≥ 50 GB free space           |

> Note: Official prebuilt Docker images target x86_64 Linux. Apple Silicon ARM64 builds or native source executions require appropriate cross-compilation and local C++/ONNX library linkage as outlined in [Build System and CI/CD](#2.4).

Sources: [docs/quickstart.mdx:17-22]()

### Software Requirements

| Software         | Minimum Version             |
|------------------|-----------------------------|
| Docker           | 24.0.0 or newer             |
| Docker Compose   | v2.26.1 or newer            |
| Python           | 3.13+ (for SDK/tools)       |

Sources: [pyproject.toml:8-90](), [docs/quickstart.mdx:17-23]()

### Linux Kernel Parameter

To support document engines such as Elasticsearch and Infinity, configure the Linux kernel parameter `vm.max_map_count` to at least `262144` on the host machine [docs/quickstart.mdx:31-38]():

```bash
# Check current setting
sysctl vm.max_map_count

# Temporarily set (resets at reboot)
sudo sysctl -w vm.max_map_count=262144

# Make persistent in /etc/sysctl.conf:
echo "vm.max_map_count=262144" | sudo tee -a /etc/sysctl.conf
```

Sources: [docs/quickstart.mdx:31-39]()

---

## Deployment Methods

RAGFlow supports two primary deployment pathways:

1. **Docker Compose Deployment (Recommended):** Utilizes pre-built multi-container setups managed by Docker Compose profiles. For full details, see [Docker Compose Deployment](#2.1).
2. **Source-Based Build and Execution:** Suitable for developers wishing to compile Go binaries or manage Python virtual environments locally. For details, see [Build System and CI/CD](#2.4).

Sources: [docs/quickstart.mdx:25-58]()

---

## Bridging User Concepts to Code Entities

Title: Natural Language to Code Entity Mapping
```mermaid
graph LR
    NLWeb["NaturalLanguageWebAPIServer"]
    CodeApi["bin/ragflow_server<br/>Go --api mode"]
    NLExec["NaturalLanguageTaskWorkers"]
    CodeWorker["bin/ragflow_server<br/>--ingestor --syncer mode"]
    NLDoc["NaturalLanguageDocEngine"]
    CodeDoc["Dockercontainers:<br/>es01, infinity, opensearch01, oceanbase, serenedb"]
    NLMeta["NaturalLanguageMetadataDB"]
    CodeMeta["mysql container<br/>internal/dao layer"]
    NLObj["NaturalLanguageObjectStorage"]
    CodeObj["minio container<br/>S3 API"]
    NLCache["NaturalLanguageCacheQueue"]
    CodeCache["kvrocks container<br/>Redis compatible"]
    NLMsg["NaturalLanguageMessageBroker"]
    CodeMsg["nats container<br/>JetStream"]
    NLConf["NaturalLanguageConfig"]
    CodeConf["conf/service_conf.yaml.template<br/>docker/.env"]

    NLWeb --> CodeApi
    NLExec --> CodeWorker
    CodeApi --> NLMeta
    CodeApi --> NLDoc
    CodeApi --> NLObj
    CodeApi --> NLCache
    CodeApi --> NLMsg
    CodeWorker --> NLCache
    CodeWorker --> NLMsg
    NLDoc --> CodeDoc
    NLMeta --> CodeMeta
    NLObj --> CodeObj
    NLCache --> CodeCache
    NLMsg --> CodeMsg
    NLConf --> CodeConf
```

This diagram maps conceptual architecture terms to exact binary targets, container names, and configuration files in the repository.

Sources: [docker/docker-compose-base.yml:1-221](), [go.mod:1-98]()

---

